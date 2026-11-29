"""ステージ出力から schema 準拠の analysis.json を組み立て、汎用プリセットを抽出する。

presets には元動画固有の素材（台詞・画像・音源）を入れず、テンポ・動き・音量などの抽象パラメータだけを入れる。
"""
from __future__ import annotations

import statistics

from .common import SCHEMA_VERSION


def ev(status: str, confidence, method: str, note=None, frame_paths=None) -> dict:
    if status == "unknown":
        confidence = None
    return {"status": status, "confidence": confidence, "method": method, "note": note, "frame_paths": frame_paths or []}


def build_analysis(*, source: dict, probe_info: dict, detect: dict, frames: dict | None, audio: dict | None,
                   audio_status: str, motion: dict | None) -> dict:
    vfr = detect["interval"]["vfr"]
    video = {
        "width": probe_info["width"],
        "height": probe_info["height"],
        "fps_num": probe_info["fps_num"],
        "fps_den": probe_info["fps_den"],
        "vfr": vfr,
        "duration_ms": detect["duration_ms"],
        "has_audio": probe_info["has_audio"],
    }
    frames_by_cut = {c["id"]: c for c in (frames or {}).get("cuts", [])}
    motion_by_cut = {m["id"]: m for m in (motion or {}).get("per_cut", [])}
    audio_by_cut = {a["id"]: a for a in (audio or {}).get("per_cut", [])}
    cuts = []
    for c in detect["cuts"]:
        fr = frames_by_cut.get(c["id"], {"frames": [], "boundary": []})
        b = c["boundary"]
        if b is None:
            evidence = ev("measured", 1.0, "first frame of the video (PTS 基準)", "先頭カット")
            btype = "start"
        else:
            manual = b.get("manual", False)
            evidence = ev("measured" if manual else "estimated", b["confidence"] if not manual else None,
                          b["method"],
                          ("人手で指定した境界" if manual else
                           (f"score={b['score']:.3f}" if b.get("score") is not None else "score=n/a")
                           + (f", ratio={b['ratio']}" if b.get("ratio") else "") + "。境界前後の画像で要確認"),
                          [x["path"] for x in fr["boundary"]])
            btype = b["type"]
        observations = []
        m = motion_by_cut.get(c["id"])
        if m and m["status"] == "estimated":
            samples = m["samples"]
            kfs = [{"time_ms": x["time_ms"], "bbox": None,
                    "scale": round(x["scale"], 4) if x.get("scale") is not None else None,
                    "rotation_deg": round(x["rotation_deg"], 3) if x.get("rotation_deg") is not None else None,
                    "opacity": None} for x in samples]
            observations.append({
                "kind": "global-motion",
                "start_ms": samples[0]["time_ms"],
                "end_ms": samples[-1]["time_ms"],
                "evidence": ev("estimated", m["confidence"], m["method"],
                               "画面全体の見かけの動き。カメラと個別レイヤーは分離していない"),
                "bbox": None,
                "keyframes": kfs,
                "attributes": {
                    "classification": m["classification"],
                    "translation_norm": [{"time_ms": x["time_ms"], "dx": round(x["dx"], 4), "dy": round(x["dy"], 4)} for x in samples],
                    "easing_candidate": m["easing_candidate"],
                    "easing_residual": m["easing_residual"],
                    "motion_energy": m["motion_energy"],
                    "layer_separation": "unknown",
                },
            })
        a = audio_by_cut.get(c["id"])
        if a and a["rms_dbfs"] is not None and c["end_ms"] > c["start_ms"]:
            observations.append({
                "kind": "audio-level",
                "start_ms": c["start_ms"],
                "end_ms": c["end_ms"],
                "evidence": ev("measured", 1.0, "PCM 16kHz mono RMS/peak (ffmpeg downmix)", "混合音声。BGM/SE/発話は分離していない"),
                "attributes": {"rms_dbfs": a["rms_dbfs"], "peak_dbfs": a["peak_dbfs"]},
            })
        for s0, s1 in (audio or {}).get("silences_ms", []):
            lo, hi = max(s0, c["start_ms"]), min(s1, c["end_ms"])
            if hi > lo:
                observations.append({"kind": "audio-silence", "start_ms": lo, "end_ms": hi,
                                     "evidence": ev("measured", 1.0, f"ffmpeg silencedetect n={audio['settings']['silence_db']}dB d={audio['settings']['silence_min_s']}s"),
                                     "attributes": {}})
        cuts.append({
            "id": c["id"], "start_ms": c["start_ms"], "end_ms": c["end_ms"], "boundary_type": btype,
            "evidence": evidence,
            "frames": [{"time_ms": x["time_ms"], "path": x["path"]} for x in fr["frames"]],
            "observations": observations,
        })

    if audio and audio_status == "success":
        audio_summary = {"integrated_lufs": audio["integrated_lufs"], "true_peak_dbtp": audio["true_peak_dbtp"],
                         "evidence": ev("measured", 1.0, "ffmpeg ebur128 peak=true", None)}
    else:
        audio_summary = None

    limitations = [
        "カット境界は自動検出の候補。ディゾルブ・ワイプ等の段階的トランジションは未検出の可能性がある。contact-sheet で境界前後を目視確認すること",
        "動きは画面全体の相似変換（倍率・回転・平行移動）の推定であり、カメラと個別レイヤー（人物・字幕）を分離していない",
        "字幕・OCR、人物/字幕の bbox（layout）、文字起こし（ASR）、ストーリー構造は自動測定していない（未測定）",
        "BGM・効果音・発話は混合音声のまま。立ち上がり候補は種別を判定していない",
    ]
    if not probe_info["has_audio"]:
        limitations.append("音声ストリームなし。音声指標は null")
    if vfr:
        limitations.append("VFR。時刻は PTS 基準で、fps からの逆算はしていない")
    if motion and not motion["cv2"]:
        limitations.append("OpenCV 未導入のため倍率・回転は未測定（平行移動のみ位相相関で推定）")

    analysis = {
        "schema_version": SCHEMA_VERSION,
        "source": source,
        "video": video,
        "cuts": cuts,
        "audio_summary": audio_summary,
        "story_beats": [],
        "presets": [],
        "limitations": limitations,
    }
    analysis["presets"] = derive_presets(analysis, motion)
    return analysis


def _pct(values: list[int], q: float) -> int:
    v = sorted(values)
    if len(v) == 1:
        return v[0]
    k = (len(v) - 1) * q
    lo = int(k)
    hi = min(lo + 1, len(v) - 1)
    return int(round(v[lo] + (v[hi] - v[lo]) * (k - lo)))


def derive_presets(analysis: dict, motion: dict | None) -> list[dict]:
    presets = []
    cuts = analysis["cuts"]
    durs = [c["end_ms"] - c["start_ms"] for c in cuts]
    presets.append({
        "id": "cut-tempo",
        "type": "tempo",
        "description": "カット長の分布（ms）。新規台本の尺配分の目安",
        "source_cut_ids": [c["id"] for c in cuts],
        "parameters": {
            "cut_count": len(cuts),
            "median_ms": int(statistics.median(durs)),
            "mean_ms": int(round(statistics.mean(durs))),
            "p10_ms": _pct(durs, 0.1),
            "p90_ms": _pct(durs, 0.9),
            "min_ms": min(durs),
            "max_ms": max(durs),
            "cuts_per_minute": round(len(cuts) * 60000 / analysis["video"]["duration_ms"], 2),
        },
    })
    groups: dict[tuple, dict] = {}
    for c in cuts:
        for o in c["observations"]:
            if o["kind"] != "global-motion":
                continue
            a = o["attributes"]
            kind = a["classification"]
            if kind == "static":
                continue
            dur = o["end_ms"] - o["start_ms"]
            if kind.startswith("zoom"):
                end_scale = o["keyframes"][-1]["scale"]
                key = (kind, round(end_scale / 0.05) * 0.05, a["easing_candidate"])
                params = {"start_scale": 1.0, "end_scale": round(end_scale, 3), "duration_ms": dur, "easing": a["easing_candidate"]}
            elif kind.startswith("pan"):
                last = a["translation_norm"][-1]
                key = (kind, round(last["dx"], 1), round(last["dy"], 1), a["easing_candidate"])
                params = {"dx": last["dx"], "dy": last["dy"], "duration_ms": dur, "easing": a["easing_candidate"],
                          "unit": "画面幅/高さに対する比率（内容の移動量）"}
            else:
                key = (kind,)
                params = {"end_rotation_deg": o["keyframes"][-1]["rotation_deg"], "duration_ms": dur}
            g = groups.setdefault(key, {"kind": kind, "params": params, "cuts": [], "durs": []})
            g["cuts"].append(c["id"])
            g["durs"].append(dur)
    for i, g in enumerate(groups.values()):
        g["params"]["duration_ms"] = int(statistics.median(g["durs"]))
        g["params"]["occurrences"] = len(g["cuts"])
        presets.append({
            "id": f"motion-{g['kind']}-{i + 1}",
            "type": "motion",
            "description": {"zoom-in": "画面全体をゆっくり拡大する", "zoom-out": "画面全体を縮小する", "rotate": "画面全体の回転"}.get(
                g["kind"], "画面内容の平行移動（パン）") + "（推定値から一般化）",
            "source_cut_ids": g["cuts"],
            "parameters": g["params"],
        })
    a = analysis["audio_summary"]
    if a and a["integrated_lufs"] is not None:
        presets.append({
            "id": "loudness-reference",
            "type": "audio",
            "description": "参考動画の全体ラウドネス（混合音声の実測）。新作のミックス目標の参考",
            "source_cut_ids": [c["id"] for c in cuts],
            "parameters": {"integrated_lufs": a["integrated_lufs"], "true_peak_dbtp": a["true_peak_dbtp"]},
        })
    return presets
