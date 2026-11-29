"""report.md の生成。実測 / 推定 / 未測定 を明示する。"""
from __future__ import annotations


def _fmt_ms(ms) -> str:
    return "—" if ms is None else f"{ms / 1000:.3f}s"


def render_report(manifest: dict, analysis: dict | None, det: dict | None, au: dict | None, mo: dict | None,
                  errs: list[str] | None) -> str:
    L: list[str] = []
    inp = manifest.get("input", {})
    src = manifest.get("source", {})
    L.append("# 参考動画 分析レポート")
    L.append("")
    L.append("> 分析用の内部資料。抽出フレーム・コンタクトシートを公開・再配布しない。元動画固有の台詞・画像・音源は新作に使わない。")
    L.append("")
    L.append(f"- 入力: `{inp.get('file_name')}`  SHA-256: `{inp.get('sha256')}`")
    L.append(f"- 出典 URL（メタデータのみ）: {src.get('url') or '—'}")
    L.append(f"- 権利状況: **{src.get('rights_status')}**（本人の申告記録であり法的判断ではない）")
    L.append(f"- 結果: **{'失敗' if errs or analysis is None else '成功'}**")
    L.append("")
    L.append("## ステージ")
    L.append("| stage | status | cached | 所要(s) | 理由 |")
    L.append("|---|---|---|---:|---|")
    for name, st in manifest.get("stages", {}).items():
        L.append(f"| {name} | {st.get('status')} | {'yes' if st.get('cached') else ''} | {st.get('elapsed_s', '')} | {st.get('reason') or ''} |")
    if errs:
        L.append("")
        L.append("## 検証エラー")
        L += [f"- {e}" for e in errs]
    if analysis is None:
        L.append("")
        L.append("分析 JSON は生成されていません（上流ステージの失敗）。`manifest.json` と `logs/` を確認してください。")
        return "\n".join(L) + "\n"

    v = analysis["video"]
    L.append("")
    L.append("## 動画情報（実測: ffprobe / PTS）")
    L.append(f"- 解像度 {v['width']}x{v['height']}、fps {v['fps_num']}/{v['fps_den']}（≈{v['fps_num'] / v['fps_den']:.3f}）、"
             f"VFR: {v['vfr']}、尺 {_fmt_ms(v['duration_ms'])}、音声: {v['has_audio']}")
    if det:
        iv = det["interval"]
        L.append(f"- フレーム数 {det['frame_count']}、フレーム間隔 median {iv['median_s']}s / min {iv['min_s']} / max {iv['max_s']}")
        L.append(f"- 検出設定: `{det['settings']}`" + ("、手動オーバーライド適用" if det.get("overrides_applied") else ""))

    L.append("")
    L.append("## カット（[start, end) 整数 ms）")
    L.append("| ID | start | end | 長さ | 境界 | 状態 | 信頼度 | 動き(推定) | easing候補 | RMS dBFS |")
    L.append("|---|---:|---:|---:|---|---|---:|---|---|---:|")
    for c in analysis["cuts"]:
        gm = next((o for o in c["observations"] if o["kind"] == "global-motion"), None)
        al = next((o for o in c["observations"] if o["kind"] == "audio-level"), None)
        motion = "未測定"
        easing = ""
        if gm:
            a = gm["attributes"]
            last = gm["keyframes"][-1]
            motion = a["classification"]
            if last["scale"] is not None and motion.startswith("zoom"):
                motion += f" ×{last['scale']:.3f}"
            elif motion.startswith("pan"):
                t = a["translation_norm"][-1]
                motion += f" ({t['dx']:+.3f},{t['dy']:+.3f})"
            easing = a["easing_candidate"] or ""
        conf = c["evidence"]["confidence"]
        L.append(f"| {c['id']} | {c['start_ms']} | {c['end_ms']} | {c['end_ms'] - c['start_ms']} | {c['boundary_type']} | "
                 f"{c['evidence']['status']} | {'' if conf is None else conf} | {motion} | {easing} | "
                 f"{al['attributes']['rms_dbfs'] if al else '—'} |")

    L.append("")
    L.append("## 音声")
    a = analysis["audio_summary"]
    if a is None:
        L.append("- 未測定（音声なし、または audio ステージがスキップ/失敗）")
    else:
        L.append(f"- integrated {a['integrated_lufs']} LUFS / true peak {a['true_peak_dbtp']} dBTP（実測: ffmpeg ebur128）")
        if au:
            L.append(f"- 無音区間（実測 silencedetect）: {au['silences_ms'] or 'なし'}")
            L.append(f"- 音の立ち上がり候補（推定・種別未判定）: {au['onsets_ms'][:30]}{' …' if len(au['onsets_ms']) > 30 else ''}")

    L.append("")
    L.append("## 動き")
    if mo:
        L.append(f"- 方法: {mo['method']}")
        unk = [m["id"] for m in mo["per_cut"] if m["status"] != "estimated"]
        if unk:
            L.append(f"- 推定できなかったカット（unknown）: {', '.join(unk)}")
    else:
        L.append("- 未測定")

    L.append("")
    L.append("## 抽出した汎用プリセット")
    for p in analysis["presets"]:
        L.append(f"- `{p['id']}` ({p['type']}): {p['description']} — `{p['parameters']}` ← {', '.join(p['source_cut_ids'][:8])}"
                 + (" …" if len(p["source_cut_ids"]) > 8 else ""))

    L.append("")
    L.append("## 未測定・制限")
    L += [f"- {x}" for x in analysis["limitations"]]
    L.append("")
    L.append("## 人が確認すること")
    sheets = ", ".join(f"`{s}`" for s in (manifest.get("stages", {}).get("frames", {}).get("outputs", []) or []) if s.startswith("contact-sheet"))
    L.append(f"- コンタクトシート {sheets or '（未生成）'} で各境界の前後（|<before / |<after）を確認し、誤検出・見逃しは "
             "`--overrides` で修正して再実行する")
    L.append("- 字幕・人物配置・ストーリー（フック/転換/オチ）は自動測定していない。必要なカットだけ代表フレームを見て記録する")
    return "\n".join(L) + "\n"
