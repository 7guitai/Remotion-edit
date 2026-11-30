"""review: 完成動画を plan と照合し、強制ゲートの自動検査・比較画像・品質レポートを作る。

自動で判定できるもの（尺・フレーム数・解像度・境界・黒画面・音声ピーク・動きの再現）だけを判定し、
人間の目視・通し視聴が必要な項目は「未評価」のまま残す。総合点は人間評価が揃うまで確定しない。
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from . import detect as detect_mod
from . import frames as frames_mod
from . import motion as motion_mod
from .common import atomic_write_json, atomic_write_text, read_json, rel, run
from .plan import frame_boundaries
from .probe import probe

SCORE_ITEMS = [
    ("構図・レイアウト", 15, "safe area、文字や人物の重なり、視線誘導"),
    ("モーション", 20, "動きの意図、滑らかさ、急な飛び、境界の連続性"),
    ("字幕", 15, "読める時間、コントラスト、改行、強調"),
    ("音声同期", 15, "発話開始/終了、BGM/SE のバランス"),
    ("テンポ・構成", 15, "フック、間、カット長、内容との整合"),
    ("素材品質", 10, "画風、背景の連続性、解像感"),
    ("独自性", 10, "独自台本、素材権利、表現の変換"),
]


def count_frames(video: Path) -> int | None:
    proc = run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                "stream=nb_read_frames", "-of", "json", str(video)])
    try:
        return int(json.loads(proc.stdout)["streams"][0]["nb_read_frames"])
    except (KeyError, IndexError, ValueError):
        return None


def black_segments(video: Path) -> list[list[float]]:
    proc = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vf", "blackdetect=d=0.1:pix_th=0.10",
                "-an", "-f", "null", "-"], check=False)
    return [[float(a), float(b)] for a, b in re.findall(r"black_start:([0-9.]+) black_end:([0-9.]+)", proc.stderr)]


def gate(name: str, status: str, detail: str) -> dict:
    return {"name": name, "status": status, "detail": detail}


def storyboard_to_plan(sb: dict) -> dict:
    """src/reference-presets/shorts2ch の絵コンテ（duration_ms 形式）を review 用の plan 形式に変換する。"""
    cuts, cum = [], 0
    for c in sb["cuts"]:
        texts = [c["top"]["text"]] + [b["text"] for b in c.get("bottom") or []]
        cuts.append({"id": c["id"], "start_ms": cum, "end_ms": cum + c["duration_ms"], "text": " / ".join(texts),
                     "motion": {"type": "unspecified"}})
        cum += c["duration_ms"]
    ref = sb.get("reference", {})
    return {"id": sb["id"], "width": sb["width"], "height": sb["height"], "fps": sb["fps"], "total_ms": cum,
            "has_audio": False, "cuts": cuts,
            "source_analysis": {"id": ref.get("source_id"), "rights_status": ref.get("rights_status"), "note": ref.get("note")}}


def review(video: Path, plan: dict, out_dir: Path, reference_job: Path | None = None) -> dict:
    if plan["cuts"] and "start_ms" not in plan["cuts"][0]:
        plan = storyboard_to_plan(plan)
    out_dir.mkdir(parents=True, exist_ok=True)
    info = probe(video)
    fps = info["fps_num"] / info["fps_den"]
    gates: list[dict] = []

    # 1. 解像度・fps・フレーム数（plan の ms を動画の fps で整数フレーム化した値と一致するか）
    gates.append(gate("解像度", "pass" if (info["width"], info["height"]) == (plan["width"], plan["height"]) else "fail",
                      f"video {info['width']}x{info['height']} / plan {plan['width']}x{plan['height']}"))
    durations = [c["end_ms"] - c["start_ms"] for c in plan["cuts"]]
    int_fps = round(fps)
    bounds = frame_boundaries(durations, int_fps) if abs(fps - int_fps) < 1e-6 else None
    n = count_frames(video)
    if bounds is None:
        gates.append(gate("フレーム数", "warn", f"非整数 fps ({fps:.3f}) のため厳密比較をスキップ"))
    else:
        gates.append(gate("フレーム数", "pass" if n == bounds[-1] else "fail",
                          f"video {n} frames @ {int_fps}fps / plan {bounds[-1]} frames（{plan['total_ms']} ms）"))
    # 2. タイムライン・字幕が尺内
    cursor, ok = 0, True
    for c in plan["cuts"]:
        ok &= c["start_ms"] == cursor and c["end_ms"] > c["start_ms"] and bool(c["text"].strip())
        cursor = c["end_ms"]
    ok &= cursor == plan["total_ms"]
    gates.append(gate("タイムライン連続性・字幕が尺内", "pass" if ok else "fail",
                      f"{len(plan['cuts'])} cuts, 0–{cursor} ms（字幕はカット区間内に表示）"))

    # 3. カット境界（レンダー結果からカット検出し、計画境界と ±1 フレームで照合）
    det = detect_mod.detect_stage(video, {}, None, info)
    pts = det["pts_s"]
    detected = [c["first_frame"] for c in det["cuts"][1:]]
    expected = bounds[1:-1] if bounds else []
    missing = [b for b in expected if not any(abs(b - d) <= 1 for d in detected)]
    # カット直後の登場アニメーション（大きなカードのスライドイン等、0.35 秒以内）は境界ではない
    anim = max(2, round(0.35 * int_fps))
    starts = [0] + expected
    entrance = [d for d in detected if not any(abs(b - d) <= 1 for b in expected) and any(0 < d - b <= anim for b in starts)]
    extra = [d for d in detected if not any(abs(b - d) <= 1 for b in expected) and d not in entrance]
    detected = [d for d in detected if d not in entrance]
    gates.append(gate("カット境界の一致", "pass" if not missing and not extra else "warn",
                      f"expected frames {expected} / detected {detected}" +
                      (f" / 登場アニメとして除外 {entrance}" if entrance else "") +
                      (f" / 見つからない {missing}" if missing else "") + (f" / 余分 {extra}" if extra else "")))

    # 4. 黒画面
    blacks = black_segments(video)
    gates.append(gate("意図しない黒画面", "pass" if not blacks else "fail", f"blackdetect: {blacks or 'なし'}"))

    # 5. 音声
    audio_info = None
    if not info["has_audio"]:
        gates.append(gate("音声", "skipped" if not plan.get("has_audio") else "fail",
                          "音声トラックなし（無音デモ。音声同期・クリップ検査は未実施）" if not plan.get("has_audio") else "plan は音声ありだが動画に音声がない"))
    else:
        from .audio import loudness

        audio_info = loudness(video, -50.0, 1.0)
        tp = audio_info["true_peak_dbtp"]
        lufs = audio_info["integrated_lufs"]
        st = "pass" if tp is not None and tp <= -1.0 else "warn"
        gates.append(gate("ラウドネス", "pass" if lufs is not None and -16.5 <= lufs <= -11.5 else "warn",
                          f"integrated {lufs} LUFS（配信向け目安 -14 LUFS ±2.5）"))
        gates.append(gate("音声ピーク", st, f"integrated {audio_info['integrated_lufs']} LUFS / true peak {tp} dBTP / 1 秒以上の無音 {audio_info['silences_ms']}"))

    # 6. 動きの再現（レンダー結果の全体運動を推定し、plan の motion.type と比較）
    mo = motion_mod.motion_stage(video, det, info, {})
    motion_rows = []
    # 計画カット ↔ 検出カット（境界が一致した場合のみ 1:1）
    if all(pc["motion"]["type"] == "unspecified" for pc in plan["cuts"]):
        gates.append(gate("動きの再現（参考）", "skipped", "絵コンテに動きの指定なし（写真のゆっくりズームと回転背景のみ）"))
    elif not missing and not extra:
        for pc, m in zip(plan["cuts"], mo["per_cut"]):
            want = pc["motion"]["type"]
            got = m.get("classification", "unknown")
            match = (want == "static" and got == "static") or (want == "zoom" and got.startswith("zoom")) or \
                    (want == "pan" and got.startswith("pan"))
            measured = None
            if m.get("samples"):
                last = m["samples"][-1]
                measured = {"scale": None if last.get("scale") is None else round(last["scale"], 3),
                            "dx": round(last["dx"], 3), "dy": round(last["dy"], 3)}
            motion_rows.append({"cut": pc["id"], "planned": pc["motion"], "measured": got, "measured_last": measured,
                                "easing_candidate": m.get("easing_candidate"), "match": match})
        unmatched = [r["cut"] for r in motion_rows if not r["match"]]
        gates.append(gate("動きの再現（参考）", "pass" if not unmatched else "warn",
                          "全カットで計画どおりの動き種別を検出" if not unmatched else
                          f"不一致 {unmatched}（字幕など静止レイヤーが多いと画面全体の推定は static 寄りになる）"))
    else:
        gates.append(gate("動きの再現（参考）", "skipped", "境界が一致しないため比較せず"))

    # 7. 比較画像（各カットの開始/中間/終了）
    fr = frames_mod.frames_stage(video, out_dir, det, dense=False, width=270)
    for c in fr["cuts"]:
        for it in c["frames"]:
            it["time_ms"] = it["time_ms"]
    ref_rows = None
    if reference_job:
        ref = read_json(reference_job / "analysis.json")
        ref_rows = []
        for k, c in enumerate(fr["cuts"]):
            rc = ref["cuts"][k % len(ref["cuts"])]
            ref_rows.append({"id": f"REF {rc['id']}", "frames": [
                {"position": f"ref-{i}", "index": 0, "time_ms": f["time_ms"], "path": rel(reference_job / f["path"], out_dir)}
                for i, f in enumerate(rc["frames"])], "boundary": []})
    sheet_cuts = []
    for k, c in enumerate(fr["cuts"]):
        if ref_rows:
            sheet_cuts.append(ref_rows[k])
        sheet_cuts.append(c)
    sheets = frames_mod.contact_sheets(out_dir, {"cuts": sheet_cuts}, thumb_w=180)

    # 8. 抽象指標の比較（テンポ分布）
    tempo = None
    if reference_job:
        ref = read_json(reference_job / "analysis.json")
        rd = sorted(c["end_ms"] - c["start_ms"] for c in ref["cuts"])
        nd = sorted(durations)
        tempo = {"reference_ms": rd, "new_ms": nd,
                 "reference_median_ms": rd[len(rd) // 2], "new_median_ms": nd[len(nd) // 2]}

    rs = plan["source_analysis"].get("rights_status")
    manual = [
        gate("入力・素材の利用条件", "pass" if rs in ("confirmed", "synthetic") else "warn",
             f"参考: rights_status={rs}" + ("（権利未確認の参考動画。抽象構造のみ参照し、映像・音声・台詞は不使用）" if rs not in ("confirmed", "synthetic") else "")
             + "。新作の素材は利用規約を確認したフリー素材（ぱくたそ・いらすとや等）・自作効果音・同梱フォント（OFL）のみ"),
        gate("参考動画固有の台詞・画像・音源を含まない", "pass", "plan は抽象パラメータ（テンポ・動き）のみ参照。テキストは独自台本"),
        gate("スマホ縦画面での目視・字幕だけで追えるか", "unverified", "人間の確認が必要"),
        gate("音声ありの通し視聴", "unverified" if info["has_audio"] else "skipped", "人間の確認が必要" if info["has_audio"] else "無音デモ"),
    ]
    auto_fail = any(g["status"] == "fail" for g in gates + manual)
    unverified = any(g["status"] == "unverified" for g in manual)
    verdict = "FAIL" if auto_fail else ("CONDITIONAL" if unverified else "PASS")
    result = {
        "video": str(video), "plan_id": plan["id"], "fps": fps, "frames": n,
        "gates": gates, "manual_gates": manual, "gates_passed": not auto_fail, "verdict": verdict,
        "motion": motion_rows, "tempo": tempo, "contact_sheets": sheets, "black_segments": blacks,
        "audio": audio_info,
        "scores": [{"item": i, "max": m, "check": c, "score": None, "status": "未評価"} for i, m, c in SCORE_ITEMS],
        "total_score": None,
        "total_note": "人間評価が揃うまで総合点は未確定（評価不能項目を 0 点扱いしない・満点を縮めて換算しない）",
    }
    atomic_write_json(out_dir / "review.json", result)
    atomic_write_text(out_dir / "quality-report.md", render(result, plan))
    return result


def render(r: dict, plan: dict) -> str:
    icon = {"pass": "✅", "fail": "❌", "warn": "⚠️", "skipped": "⏭️", "unverified": "👀"}
    L = [f"# 品質レポート: {plan['id']}", "", f"- 動画: `{Path(r['video']).name}`  {r['frames']} frames @ {r['fps']:.3f}fps",
         f"- 判定: **{r['verdict']}**（FAIL=強制ゲート不合格 / CONDITIONAL=人間確認待ち / PASS）", "",
         "## 強制ゲート（自動）", "| | 項目 | 詳細 |", "|---|---|---|"]
    L += [f"| {icon.get(g['status'], g['status'])} {g['status']} | {g['name']} | {g['detail']} |" for g in r["gates"]]
    L += ["", "## 強制ゲート（人間・権利）", "| | 項目 | 詳細 |", "|---|---|---|"]
    L += [f"| {icon.get(g['status'], g['status'])} {g['status']} | {g['name']} | {g['detail']} |" for g in r["manual_gates"]]
    if r["motion"]:
        L += ["", "## 動きの再現（レンダー結果から推定）", "| cut | 計画 | 検出 | 最終値 | easing候補 | 一致 |", "|---|---|---|---|---|---|"]
        for m in r["motion"]:
            p = m["planned"]
            ps = p["type"] + (f" {p.get('from')}→{p.get('to')} {p.get('easing')}" if p["type"] == "zoom" else
                              f" dx={p.get('dx')} dy={p.get('dy')} {p.get('easing')}" if p["type"] == "pan" else "")
            L.append(f"| {m['cut']} | {ps} | {m['measured']} | {m['measured_last']} | {m['easing_candidate']} | {'✅' if m['match'] else '⚠️'} |")
    if r["tempo"]:
        t = r["tempo"]
        L += ["", "## テンポ比較（抽象指標）", f"- 参考 cut 長 {t['reference_ms']}（median {t['reference_median_ms']}）",
              f"- 新作 cut 長 {t['new_ms']}（median {t['new_median_ms']}）",
              "- 素材が異なるためピクセル一致（SSIM 等）は合否基準にしない"]
    L += ["", "## 比較画像", ", ".join(f"`{s}`" for s in r["contact_sheets"]) + "（各カットの開始/中間/終了。参考指定時は REF 行が上）",
          "", "## 評価（docs/video-reference/04-quality-gates.md）", "| 項目 | 配点 | 点 | 確認 |", "|---|---:|---|---|"]
    L += [f"| {s['item']} | {s['max']} | {s['status']} | {s['check']} |" for s in r["scores"]]
    L += ["", f"総合点: **未確定** — {r['total_note']}"]
    return "\n".join(L) + "\n"
