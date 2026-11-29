"""plan: 分析で得た抽象プリセット + 独自台本 → Remotion 用タイムライン JSON。

- analysis.json は読み取り専用。既存の episode JSON（src/episodes）には書き込まない
- 秒(ms)ベースで尺を決め、整数フレーム境界は累積時刻の丸めで作る（端点が連続し、合計が目標尺に一致）
- 元動画の台詞・画像・音源は一切使わない。テキストは台本側（独自）のもの
"""
from __future__ import annotations

from itertools import cycle

PLAN_VERSION = "1.0.0"
PAN_LIMIT = 0.15  # src/reference-presets/MotionLayer.tsx と同じ。画面端が見えないよう移動量を制限


def frame_boundaries(durations_ms: list[int], fps: int) -> list[int]:
    """各カットの開始フレームと末尾（len+1 要素）。累積 ms を丸めるので誤差が蓄積しない。"""
    out, cum = [0], 0
    for d in durations_ms:
        if d <= 0:
            raise ValueError("カットの長さは正の値が必要です")
        cum += d
        out.append(int(round(cum * fps / 1000)))
    return out


def _motion_from_preset(p: dict) -> dict:
    prm = p["parameters"]
    t = p["id"]
    if "zoom" in t:
        return {"type": "zoom", "from": prm.get("start_scale", 1.0), "to": prm["end_scale"],
                "easing": prm.get("easing") or "linear", "duration_ms": prm.get("duration_ms"), "preset_id": p["id"]}
    if "pan" in t:
        dx = max(-PAN_LIMIT, min(PAN_LIMIT, prm["dx"]))
        dy = max(-PAN_LIMIT, min(PAN_LIMIT, prm["dy"]))
        out = {"type": "pan", "dx": round(dx, 4), "dy": round(dy, 4), "easing": prm.get("easing") or "linear",
               "duration_ms": prm.get("duration_ms"), "preset_id": p["id"]}
        if (dx, dy) != (prm["dx"], prm["dy"]):
            out["clamped_from"] = {"dx": prm["dx"], "dy": prm["dy"]}
        return out
    return {"type": "static", "preset_id": p["id"]}


def make_plan(analysis: dict, script: dict, fps: int | None = None) -> dict:
    fps = int(fps or script.get("fps", 30))
    cuts_in = script["cuts"]
    if not cuts_in:
        raise ValueError("台本にカットがありません")
    tempo = next((p for p in analysis["presets"] if p["type"] == "tempo"), None)
    default_ms = tempo["parameters"]["median_ms"] if tempo else 2000
    durations = [int(c.get("duration_ms") or default_ms) for c in cuts_in]
    target = script.get("target_duration_ms")
    if target and not all(c.get("duration_ms") for c in cuts_in):
        # 台本で尺未指定のカットに残りを配分（ms 整数、合計を厳密に一致させる）
        fixed = sum(int(c["duration_ms"]) for c in cuts_in if c.get("duration_ms"))
        free = [i for i, c in enumerate(cuts_in) if not c.get("duration_ms")]
        rest = int(target) - fixed
        if rest < len(free):
            raise ValueError("target_duration_ms が短すぎます")
        for k, i in enumerate(free):
            durations[i] = rest // len(free) + (1 if k < rest % len(free) else 0)

    motion_presets = [p for p in analysis["presets"] if p["type"] == "motion"]
    by_id = {p["id"]: p for p in analysis["presets"]}
    auto = cycle(motion_presets) if motion_presets else None
    bounds = frame_boundaries(durations, fps)
    cuts = []
    cum = 0
    for k, (c, d) in enumerate(zip(cuts_in, durations)):
        m = c.get("motion", "auto")
        if isinstance(m, dict):
            motion = m
        elif m == "auto":
            motion = _motion_from_preset(next(auto)) if auto else {"type": "static"}
        elif m in by_id:
            motion = _motion_from_preset(by_id[m])
        else:
            motion = {"type": m}
        if bounds[k + 1] - bounds[k] <= 0:
            raise ValueError(f"cut {k + 1}: {d}ms は {fps}fps で 1 フレーム未満です")
        cuts.append({
            "id": f"N{k + 1:03d}",
            "start_ms": cum,
            "end_ms": cum + d,
            "from_frame": bounds[k],
            "duration_frames": bounds[k + 1] - bounds[k],
            "text": c["text"],
            "title": c.get("title"),
            "mark": c.get("mark"),
            "palette": c.get("palette", k),
            "enter": c.get("enter", "pop" if k == 0 else "slide-up"),
            "motion": motion,
            "shake": bool(c.get("shake", False)),
        })
        cum += d
    return {
        "plan_version": PLAN_VERSION,
        "id": script.get("id", "reference-demo"),
        "title": script.get("title", ""),
        "fps": fps,
        "width": int(script.get("width", 1080)),
        "height": int(script.get("height", 1920)),
        "total_ms": cum,
        "total_frames": bounds[-1],
        "has_audio": False,
        "subtitle_style": script.get("subtitle_style", {"position": "lower", "max_chars_per_line": 12, "outline": True}),
        "source_analysis": {
            "id": analysis["source"]["id"],
            "sha256": analysis["source"]["sha256"],
            "rights_status": analysis["source"]["rights_status"],
            "presets_used": sorted({c["motion"].get("preset_id") for c in cuts if c["motion"].get("preset_id")}),
            "note": "参考動画からは抽象パラメータ（テンポ・動き）のみ使用。台詞・画像・音源は使用していない",
        },
        "cuts": cuts,
    }
