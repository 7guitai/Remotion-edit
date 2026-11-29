"""motion ステージ: カットごとの画面全体の動き（ズーム・パン・回転）候補を推定する。

- OpenCV があれば ORB 特徴点 + RANSAC の相似変換 (estimateAffinePartial2D) で倍率・回転・移動を推定
- なければ numpy の位相相関で平行移動のみ推定（倍率は null）
画面全体の見かけの動きであり、カメラ移動と個別レイヤーの動きは分離していない（layer_separation=unknown）。
easing は 5 点のサンプルから linear / ease-in / ease-out / ease-in-out の残差最小を候補とする（推定）。
"""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

import numpy as np

from .common import StageError

SAMPLE_FRACTIONS = [0.0, 0.25, 0.5, 0.75, 1.0]
EASINGS = {
    "linear": lambda t: t,
    "ease-in": lambda t: t * t,
    "ease-out": lambda t: 1 - (1 - t) ** 2,
    "ease-in-out": lambda t: t * t * (3 - 2 * t),
}


def have_cv2() -> bool:
    try:
        import cv2  # noqa: F401
        return True
    except Exception:
        return False


def read_gray_frames(input_path: Path, indices: list[int], w: int, h: int) -> dict[int, np.ndarray]:
    out: dict[int, np.ndarray] = {}
    order = sorted(set(indices))
    for k in range(0, len(order), 200):
        chunk = order[k:k + 200]
        expr = "+".join(f"eq(n\\,{i})" for i in chunk)
        proc = subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-i", str(input_path), "-map", "0:v:0", "-vf",
                               f"select={expr},scale={w}:{h}:flags=area,format=gray", "-fps_mode", "passthrough",
                               "-f", "rawvideo", "-pix_fmt", "gray", "pipe:1"], capture_output=True)
        if proc.returncode != 0:
            raise StageError("動き解析用フレームの取得に失敗しました")
        size = w * h
        if len(proc.stdout) != size * len(chunk):
            raise StageError("動き解析用フレーム数が一致しません")
        for j, idx in enumerate(chunk):
            out[idx] = np.frombuffer(proc.stdout[j * size:(j + 1) * size], dtype=np.uint8).reshape(h, w)
    return out


def similarity_cv2(a: np.ndarray, b: np.ndarray) -> dict | None:
    import cv2

    orb = cv2.ORB_create(nfeatures=1500)
    ka, da = orb.detectAndCompute(a, None)
    kb, db_ = orb.detectAndCompute(b, None)
    if da is None or db_ is None or len(ka) < 12 or len(kb) < 12:
        return None
    matches = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db_)
    if len(matches) < 12:
        return None
    pa = np.float32([ka[m.queryIdx].pt for m in matches])
    pb = np.float32([kb[m.trainIdx].pt for m in matches])
    M, inliers = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=2.0)
    if M is None or inliers is None:
        return None
    h, w = a.shape
    s = float(math.hypot(M[0, 0], M[1, 0]))
    rot = float(math.degrees(math.atan2(M[1, 0], M[0, 0])))
    c = np.array([w / 2.0, h / 2.0, 1.0])
    moved = M @ c
    inl = inliers.ravel().astype(bool)
    resid = float(np.mean(np.linalg.norm((pa[inl] @ M[:, :2].T + M[:, 2]) - pb[inl], axis=1))) if inl.any() else None
    return {"scale": s, "rotation_deg": rot, "dx": float((moved[0] - c[0]) / w), "dy": float((moved[1] - c[1]) / h),
            "inlier_ratio": float(inl.mean()), "residual_px": resid}


def translation_phase(a: np.ndarray, b: np.ndarray) -> dict:
    fa = np.fft.fft2(a.astype(np.float32) - a.mean())
    fb = np.fft.fft2(b.astype(np.float32) - b.mean())
    r = fb * np.conj(fa)
    r /= np.abs(r) + 1e-9
    corr = np.abs(np.fft.ifft2(r))
    y, x = np.unravel_index(int(np.argmax(corr)), corr.shape)
    h, w = a.shape
    if y > h // 2:
        y -= h
    if x > w // 2:
        x -= w
    peak = float(corr.max() / (corr.mean() + 1e-9))
    return {"scale": None, "rotation_deg": None, "dx": float(x / w), "dy": float(y / h), "inlier_ratio": None,
            "residual_px": None, "peak_ratio": peak}


def fit_easing(ts: list[float], values: list[float]) -> tuple[str | None, float | None]:
    v0, v1 = values[0], values[-1]
    if abs(v1 - v0) < 1e-6:
        return None, None
    prog = [(v - v0) / (v1 - v0) for v in values]
    best, best_r = None, None
    for name, f in EASINGS.items():
        r = math.sqrt(sum((p - f(t)) ** 2 for t, p in zip(ts, prog)) / len(ts))
        if best_r is None or r < best_r:
            best, best_r = name, r
    return best, round(best_r, 4)


def classify(last: dict, thresholds: dict) -> str:
    if last.get("scale") is not None and abs(last["scale"] - 1) >= thresholds["zoom"]:
        return "zoom-in" if last["scale"] > 1 else "zoom-out"
    if math.hypot(last["dx"], last["dy"]) >= thresholds["pan"]:
        horiz = abs(last["dx"]) >= abs(last["dy"])
        # 画像内容の移動方向（カメラの向きとは逆）
        return ("pan-content-right" if last["dx"] > 0 else "pan-content-left") if horiz else \
               ("pan-content-down" if last["dy"] > 0 else "pan-content-up")
    if last.get("rotation_deg") is not None and abs(last["rotation_deg"]) >= thresholds["rotate_deg"]:
        return "rotate"
    return "static"


def motion_stage(input_path: Path, detect: dict, probe_info: dict, settings: dict) -> dict:
    s = {"width": 320, "zoom": 0.03, "pan": 0.03, "rotate_deg": 2.0, "min_frames": 5, **settings}
    w = s["width"] // 2 * 2
    h = max(2, int(round(probe_info["height"] * w / probe_info["width"] / 2.0)) * 2)
    use_cv2 = have_cv2()
    method = "opencv ORB + RANSAC estimateAffinePartial2D (global similarity)" if use_cv2 else "numpy phase correlation (translation only)"
    pts = detect["pts_s"]
    diffs = detect["diff"]
    plans = {}
    for c in detect["cuts"]:
        first, last = c["first_frame"] + 1, c["last_frame"] - 1  # 境界直後/直前を避ける
        if last - first + 1 < s["min_frames"]:
            continue
        plans[c["id"]] = sorted({first + round((last - first) * f) for f in SAMPLE_FRACTIONS})
    frames = read_gray_frames(input_path, [i for v in plans.values() for i in v], w, h) if plans else {}
    per_cut = []
    for c in detect["cuts"]:
        inner = diffs[c["first_frame"] + 1:c["last_frame"] + 1]
        energy = round(float(np.mean(inner)), 5) if inner else None
        if c["id"] not in plans:
            per_cut.append({"id": c["id"], "status": "unknown", "reason": f"カットが短すぎる（{s['min_frames']}フレーム未満）",
                            "motion_energy": energy})
            continue
        idxs = plans[c["id"]]
        ref = frames[idxs[0]]
        samples = []
        ok = True
        for idx in idxs:
            if idx == idxs[0]:
                r = {"scale": 1.0 if use_cv2 else None, "rotation_deg": 0.0 if use_cv2 else None, "dx": 0.0, "dy": 0.0,
                     "inlier_ratio": 1.0 if use_cv2 else None, "residual_px": 0.0 if use_cv2 else None}
            else:
                r = similarity_cv2(ref, frames[idx]) if use_cv2 else translation_phase(ref, frames[idx])
                if r is None:
                    ok = False
                    break
            r["time_ms"] = int(round(pts[idx] * 1000))
            samples.append(r)
        if not ok:
            per_cut.append({"id": c["id"], "status": "unknown", "reason": "特徴点が不足し推定できない", "motion_energy": energy})
            continue
        lastr = samples[-1]
        kind = classify(lastr, s)
        ts = [(x["time_ms"] - samples[0]["time_ms"]) / max(1, samples[-1]["time_ms"] - samples[0]["time_ms"]) for x in samples]
        if kind.startswith("zoom"):
            easing, resid = fit_easing(ts, [x["scale"] for x in samples])
        elif kind.startswith("pan"):
            key = "dx" if abs(lastr["dx"]) >= abs(lastr["dy"]) else "dy"
            easing, resid = fit_easing(ts, [x[key] for x in samples])
        else:
            easing, resid = None, None
        inl = [x["inlier_ratio"] for x in samples[1:] if x.get("inlier_ratio") is not None]
        conf = round(min(inl), 3) if inl else 0.4
        per_cut.append({"id": c["id"], "status": "estimated", "classification": kind, "samples": samples,
                        "easing_candidate": easing, "easing_residual": resid, "confidence": conf,
                        "motion_energy": energy, "method": method})
    return {"settings": s, "method": method, "cv2": use_cv2, "per_cut": per_cut}
