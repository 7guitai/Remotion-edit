"""detect ステージ: カット境界候補を検出する。

既定は依存の少ない内蔵検出器（FFmpeg で縮小グレースケールを全フレームデコードし、
フレーム差分を近傍平均で正規化する適応型。PySceneDetect AdaptiveDetector と同じ考え方）。
`--detector pyscenedetect` で PySceneDetect を使える（任意依存）。

時刻はすべて PTS 基準（VFR でも fps から逆算しない）。
カット区間は整数 ms の半開区間 [start, end)。
"""
from __future__ import annotations

import re
import subprocess
import threading
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .common import StageError, require_tool

SHOWINFO_RE = re.compile(r"\bn:\s*(\d+)\s+pts:\s*(-?\d+)\s+pts_time:(-?[0-9.]+)")

DEFAULT_SETTINGS = {
    "detector": "builtin",
    "analysis_width": 96,
    "adaptive_threshold": 3.0,  # 近傍平均に対する倍率
    "min_content": 0.06,  # 平均輝度差（0-1）の下限
    "window": 2,  # 近傍フレーム数（片側）
    "min_cut_frames": 1,  # これ未満の長さのカットを作らない（短いカットを一律に消さないため既定 1）
    "black_threshold": 0.04,  # フェード判定: 平均輝度がこれ未満を黒とみなす
    "fade_ramp_frames": 4,  # 黒区間の前後でこのフレーム数かけて明るさが変化していればフェード
}


@dataclass
class FrameFeatures:
    pts: list[float] = field(default_factory=list)  # 入力先頭からの相対秒
    diff: list[float] = field(default_factory=list)  # 直前フレームとの平均絶対差 (0-1)
    hist: list[float] = field(default_factory=list)  # 直前フレームとのヒストグラム差 (0-1)
    luma: list[float] = field(default_factory=list)  # 平均輝度 (0-1)


def analysis_size(width: int, height: int, target_w: int) -> tuple[int, int]:
    w = max(2, int(target_w) // 2 * 2)
    h = max(2, int(round(height * w / width / 2.0)) * 2)
    return w, h


def decode_features(input_path: Path, width: int, height: int) -> FrameFeatures:
    """全フレームを縮小グレースケールでデコードし、フレーム特徴量と PTS を得る。"""
    require_tool("ffmpeg")
    vf = f"scale={width}:{height}:flags=area,format=gray,showinfo"
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-v", "info", "-i", str(input_path), "-map", "0:v:0",
           "-vf", vf, "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "gray", "pipe:1"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stderr_lines: list[str] = []

    def _read_err():
        assert proc.stderr is not None
        for line in iter(proc.stderr.readline, b""):
            stderr_lines.append(line.decode("utf-8", "replace"))

    t = threading.Thread(target=_read_err, daemon=True)
    t.start()
    feats = FrameFeatures()
    prev = None
    prev_hist = None
    frame_size = width * height
    assert proc.stdout is not None
    while True:
        buf = proc.stdout.read(frame_size)
        if len(buf) < frame_size:
            break
        frame = np.frombuffer(buf, dtype=np.uint8).astype(np.float32) / 255.0
        hist = np.histogram(frame, bins=32, range=(0.0, 1.0))[0].astype(np.float32)
        hist /= max(hist.sum(), 1.0)
        feats.luma.append(float(frame.mean()))
        if prev is None:
            feats.diff.append(0.0)
            feats.hist.append(0.0)
        else:
            feats.diff.append(float(np.abs(frame - prev).mean()))
            feats.hist.append(float(0.5 * np.abs(hist - prev_hist).sum()))
        prev, prev_hist = frame, hist
    proc.stdout.close()
    proc.wait()
    t.join(timeout=10)
    if proc.stderr is not None:
        proc.stderr.close()
    if proc.returncode != 0:
        raise StageError("ffmpeg のデコードに失敗しました（破損ファイルの可能性）: " + "".join(stderr_lines[-6:]).strip())
    pts = []
    for line in stderr_lines:
        m = SHOWINFO_RE.search(line)
        if m:
            pts.append(float(m.group(3)))
    n = len(feats.luma)
    if n == 0:
        raise StageError("フレームを1枚もデコードできませんでした")
    if len(pts) != n:
        raise StageError(f"PTS 数({len(pts)})とフレーム数({n})が一致しません")
    t0 = pts[0]
    feats.pts = [p - t0 for p in pts]
    return feats


def frame_interval_stats(pts: list[float]) -> dict:
    d = np.diff(np.asarray(pts, dtype=np.float64))
    if d.size == 0:
        return {"median_s": None, "min_s": None, "max_s": None, "vfr": None}
    med = float(np.median(d))
    vfr = bool(np.any(np.abs(d - med) > max(med * 0.1, 0.0015)))
    return {"median_s": med, "min_s": float(d.min()), "max_s": float(d.max()), "vfr": vfr}


def builtin_boundaries(feats: FrameFeatures, s: dict) -> list[dict]:
    """境界候補（新しいカットの最初のフレーム index）を返す。"""
    n = len(feats.diff)
    score = np.maximum(np.asarray(feats.diff), np.asarray(feats.hist) * 0.5)
    w = int(s["window"])
    cands: list[dict] = []
    for i in range(1, n):
        lo, hi = max(1, i - w), min(n, i + w + 1)
        neigh = [score[j] for j in range(lo, hi) if j != i]
        base = max(float(np.mean(neigh)) if neigh else 0.0, 0.004)
        ratio = float(score[i]) / base
        if score[i] >= s["min_content"] and ratio >= s["adaptive_threshold"]:
            conf = float(min(1.0, 0.5 + 0.5 * min(1.0, (ratio - s["adaptive_threshold"]) / (2 * s["adaptive_threshold"]))
                             * min(1.0, score[i] / (3 * s["min_content"]))))
            cands.append({"index": i, "type": "hard-cut", "score": float(score[i]), "ratio": round(ratio, 3),
                          "confidence": round(conf, 3), "method": "builtin adaptive frame difference"})
    # 隣接候補は強い方だけ残す
    kept: list[dict] = []
    for c in cands:
        if kept and c["index"] - kept[-1]["index"] <= 1:
            if c["score"] > kept[-1]["score"]:
                kept[-1] = c
            continue
        kept.append(c)

    # フェード（黒を経由する）境界
    luma = np.asarray(feats.luma)
    black = luma < s["black_threshold"]
    i = 0
    ramp = int(s["fade_ramp_frames"])
    while i < n:
        if not black[i]:
            i += 1
            continue
        j = i
        while j < n and black[j]:
            j += 1
        # 黒区間 [i, j)。先頭・末尾に接するもの（フェードイン開始/フェードアウト終了）は境界にしない
        if i > 0 and j < n:
            before = luma[max(0, i - ramp):i]
            after = luma[j:min(n, j + ramp)]
            gradual = before.size > 1 and after.size > 1 and np.all(np.diff(before) <= 0.02) and np.all(np.diff(after) >= -0.02)
            seg = luma[i:j]
            mins = np.flatnonzero(seg <= seg.min() + 1e-4) + i
            idx = int(mins[len(mins) // 2]) if len(mins) else i
            idx = max(idx, 1)
            if not any(abs(k["index"] - idx) <= ramp for k in kept):
                kept.append({"index": idx, "type": "fade" if gradual else "other", "score": float(1 - seg.min()),
                             "ratio": None, "confidence": 0.7 if gradual else 0.5,
                             "method": "builtin black-frame fade detection"})
        i = j
    kept.sort(key=lambda c: c["index"])
    # 最短カット長
    mcf = max(1, int(s["min_cut_frames"]))
    out: list[dict] = []
    last = 0
    for c in kept:
        if c["index"] - last >= mcf and n - c["index"] >= mcf:
            out.append(c)
            last = c["index"]
    return out


def pyscenedetect_boundaries(input_path: Path, feats: FrameFeatures) -> list[dict]:
    try:
        from scenedetect import AdaptiveDetector, detect  # type: ignore
    except Exception as exc:  # pragma: no cover - 任意依存
        raise StageError(f"PySceneDetect が使えません: {exc}")
    scenes = detect(str(input_path), AdaptiveDetector())
    pts = np.asarray(feats.pts)
    out = []
    for start, _end in scenes[1:]:
        t = start.get_seconds()
        idx = int(np.argmin(np.abs(pts - t)))
        if idx > 0:
            out.append({"index": idx, "type": "hard-cut", "score": None, "ratio": None, "confidence": 0.7,
                        "method": "PySceneDetect AdaptiveDetector"})
    return out


def apply_overrides(cands: list[dict], feats: FrameFeatures, overrides: dict | None) -> list[dict]:
    """手動修正を優先する。{"add_ms": [...], "remove_ms": [...], "tolerance_ms": 50, "types": {"2000": "fade"}}"""
    if not overrides:
        return cands
    pts_ms = np.asarray(feats.pts) * 1000.0
    tol = float(overrides.get("tolerance_ms", 50))
    out = list(cands)
    for t in overrides.get("remove_ms", []):
        out = [c for c in out if abs(pts_ms[c["index"]] - float(t)) > tol]
    for t in overrides.get("add_ms", []):
        idx = int(np.argmin(np.abs(pts_ms - float(t))))
        if idx == 0:
            continue
        out = [c for c in out if c["index"] != idx]
        out.append({"index": idx, "type": "hard-cut", "score": None, "ratio": None, "confidence": None,
                    "method": "manual override", "manual": True})
    types = overrides.get("types", {})
    for c in out:
        for k, v in types.items():
            if abs(pts_ms[c["index"]] - float(k)) <= tol:
                c["type"] = v
                c["manual"] = True
    out.sort(key=lambda c: c["index"])
    return out


def to_ms(sec: float) -> int:
    return int(round(sec * 1000.0))


def build_cuts(cands: list[dict], feats: FrameFeatures, duration_ms: int) -> list[dict]:
    """境界候補から [start, end) の連続したカット列を作る。"""
    starts = [0] + [c["index"] for c in cands]
    cuts = []
    for k, idx in enumerate(starts):
        end_idx = starts[k + 1] if k + 1 < len(starts) else len(feats.pts)
        start_ms = 0 if k == 0 else to_ms(feats.pts[idx])
        end_ms = to_ms(feats.pts[end_idx]) if end_idx < len(feats.pts) else duration_ms
        c = cands[k - 1] if k > 0 else None
        cuts.append({
            "id": f"C{k + 1:03d}",
            "start_ms": start_ms,
            "end_ms": end_ms,
            "first_frame": idx,
            "last_frame": end_idx - 1,
            "boundary": c,
        })
    return cuts


def detect_stage(input_path: Path, settings: dict, overrides: dict | None, probe_info: dict) -> dict:
    s = {**DEFAULT_SETTINGS, **settings}
    aw, ah = analysis_size(probe_info["width"], probe_info["height"], int(s["analysis_width"]))
    feats = decode_features(input_path, aw, ah)
    stats = frame_interval_stats(feats.pts)
    last_dur = stats["median_s"] or (probe_info["fps_den"] / probe_info["fps_num"])
    duration_ms = to_ms(feats.pts[-1] + last_dur)
    if s["detector"] == "pyscenedetect":
        cands = pyscenedetect_boundaries(input_path, feats)
    else:
        cands = builtin_boundaries(feats, s)
    cands = apply_overrides(cands, feats, overrides)
    cuts = build_cuts(cands, feats, duration_ms)
    # ms 丸めで空になったカットを除外（極端な VFR 対策）
    cuts = [c for c in cuts if c["end_ms"] > c["start_ms"]]
    for k, c in enumerate(cuts):
        c["id"] = f"C{k + 1:03d}"
        if k > 0:
            c["start_ms"] = cuts[k - 1]["end_ms"]
    return {
        "settings": s,
        "analysis_size": [aw, ah],
        "frame_count": len(feats.pts),
        "pts_s": feats.pts,
        "diff": feats.diff,
        "hist": feats.hist,
        "luma": feats.luma,
        "interval": stats,
        "duration_ms": duration_ms,
        "cuts": cuts,
        "overrides_applied": bool(overrides),
    }
