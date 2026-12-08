"""地球・太陽系から超巨大ブラックホール TON 618 への連続対数ズームアウト計算。
  python3 sim/scale.py → data/sim.json, data/metrics.json
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402

VIEW_BU = 5.6  # 画面基準幅に対応する Blender 単位

# キーフレームとなる対数スケール p(t) = log10(W_km)
KEY_P = [
    (0.0, 1.85),    # 71 km（恒星質量ブラックホール 30km）
    (4.0, 2.05),    # 112 km
    (9.0, 4.42),    # 26,300 km（地球 12,742 km）
    (16.0, 6.48),   # 302万 km（太陽 139万 km）
    (23.5, 10.18),  # 151億 km（太陽系・海王星軌道 90億 km）
    (31.0, 10.90),  # 794億 km（M87* 380億 km）
    (39.5, 11.88),  # 7,580億 km（TON 618 3,900億 km）
    (52.0, 12.18),  # 1兆5,100億 km（TON 618＋ジェット全体）
]


def smooth(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def eval_log_w(t: float) -> float:
    if t <= KEY_P[0][0]:
        return KEY_P[0][1]
    if t >= KEY_P[-1][0]:
        return KEY_P[-1][1]
    for i in range(len(KEY_P) - 1):
        t0, p0 = KEY_P[i]
        t1, p1 = KEY_P[i + 1]
        if t0 <= t <= t1:
            u = smooth((t - t0) / (t1 - t0))
            return p0 + (p1 - p0) * u
    return KEY_P[-1][1]


def label_for(w_km: float) -> tuple[str, str]:
    if w_km < 500:
        return "恒星質量ブラックホール", "直径 約 30 km"
    if w_km < 150_000:
        return "地球", "直径 12,742 km"
    if w_km < 80_000_000:
        return "太陽", "直径 139万 km"
    if w_km < 2.8e10:
        return "太陽系（海王星軌道）", "直径 約 90億 km"
    if w_km < 1.8e11:
        return "M87*", "直径 約 380億 km"
    return "TON 618（観測史上最大級）", "直径 約 3,900億 km"


def format_light_time(w_km: float) -> str:
    sec = w_km / 299792.458
    if sec < 1.0:
        return f"光で {sec * 1000:.0f} ミリ秒"
    if sec < 60.0:
        return f"光で {sec:.1f} 秒"
    if sec < 3600.0:
        return f"光で {sec / 60.0:.1f} 分"
    if sec < 86400.0:
        return f"光で {sec / 3600.0:.1f} 時間"
    return f"光で {sec / 86400.0:.1f} 日"


def main():
    fps = plan.FPS
    n = plan.N_FRAMES
    frames = []
    metrics = []

    # 各天体の実直径 (km)
    D_BH_STELLAR = 30.0
    D_EARTH = 12742.0
    D_SUN = 1_392_700.0
    D_SOLAR = 9.0e9
    D_M87 = 3.8e10
    D_TON = 3.9e11

    for f in range(n):
        t = f / fps
        p = eval_log_w(t)
        w_km = 10.0 ** p

        def bu_scale(d_km):
            s = VIEW_BU * (d_km / w_km)
            if s < 0.002 or s > 15.0:
                return 0.0
            return s

        s_bh_st = bu_scale(D_BH_STELLAR)
        s_earth = bu_scale(D_EARTH)
        s_sun = bu_scale(D_SUN)
        s_solar = bu_scale(D_SOLAR)
        s_m87 = bu_scale(D_M87)
        s_ton = bu_scale(D_TON)

        name, sub = label_for(w_km)
        lt = format_light_time(w_km)

        frames.append({
            "t": round(t, 4),
            "log_w": round(p, 5),
            "w_km": w_km,
            "s_bh_st": round(s_bh_st, 6),
            "s_earth": round(s_earth, 6),
            "s_sun": round(s_sun, 6),
            "s_solar": round(s_solar, 6),
            "s_m87": round(s_m87, 6),
            "s_ton": round(s_ton, 6),
        })
        metrics.append([
            round(p, 4),
            name,
            sub,
            lt,
        ])

    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "sim.json").write_text(json.dumps({
        "fps": fps,
        "n_frames": n,
        "view_bu": VIEW_BU,
        "frames": frames,
    }), encoding="utf-8")
    (out_dir / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False), encoding="utf-8")
    print(f"sim OK: {n} frames, log_w {KEY_P[0][1]} -> {KEY_P[-1][1]}")


if __name__ == "__main__":
    main()
