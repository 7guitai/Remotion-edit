"""アリストテレスの車輪（大小同軸車輪）の厳密な運動学シミュレーション。
  python3 sim/wheel.py → data/sim.json, data/metrics.json
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402

R = 1.0          # 大輪（青）半径 = 10 cm (1 BU = 10 cm)
r = 0.5          # 小輪（銅）半径 = 5 cm
L_BIG = 2.0 * math.pi * R     # 6.283185 BU = 62.83 cm
L_SMALL = 2.0 * math.pi * r   # 3.141593 BU = 31.42 cm
X0 = -L_BIG / 2.0


def smooth(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def linear_ramp(t: float, t0: float, t1: float) -> float:
    if t <= t0:
        return 0.0
    if t >= t1:
        return 1.0
    return (t - t0) / (t1 - t0)


def eval_state(t: float) -> dict:
    # 各ショットの運動定義（52.5s タイムライン）
    if t < 15.2:
        shot = "A_hook"
        u = smooth(linear_ramp(t, 0.8, 13.5))
        mode = "coupled"
        blue_x = X0 + L_BIG * u
        blue_theta = 2.0 * math.pi * u
        copper_x = blue_x
        copper_theta = blue_theta
        blue_trail = L_BIG * u
        copper_trail = L_BIG * u
        slip_trail = L_BIG * u
        blue_roll_cm = L_BIG * 10.0 * u
        blue_slip_cm = 0.0
        copper_roll_cm = L_SMALL * 10.0 * u
        copper_slip_cm = (L_BIG - L_SMALL) * 10.0 * u
        blue_vis = 1.0
    elif t < 21.2:
        shot = "B_alone"
        u = smooth(linear_ramp(t, 15.8, 20.2))
        mode = "alone"
        blue_x = X0
        blue_theta = 0.0
        copper_x = X0 + L_SMALL * u
        copper_theta = 2.0 * math.pi * u
        blue_trail = 0.0
        copper_trail = L_SMALL * u
        slip_trail = 0.0
        blue_roll_cm = 0.0
        blue_slip_cm = 0.0
        copper_roll_cm = L_SMALL * 10.0 * u
        copper_slip_cm = 0.0
        blue_vis = 0.18
    elif t < 34.4:
        shot = "C_closeup"
        u = smooth(linear_ramp(t, 21.8, 33.6))
        mode = "coupled"
        blue_x = X0 + L_BIG * u
        blue_theta = 2.0 * math.pi * u
        copper_x = blue_x
        copper_theta = blue_theta
        blue_trail = L_BIG * u
        copper_trail = L_BIG * u
        slip_trail = L_BIG * u
        blue_roll_cm = L_BIG * 10.0 * u
        blue_slip_cm = 0.0
        copper_roll_cm = L_SMALL * 10.0 * u
        copper_slip_cm = (L_BIG - L_SMALL) * 10.0 * u
        blue_vis = 1.0
    elif t < 41.6:
        shot = "D_proof"
        u = smooth(linear_ramp(t, 34.8, 40.6))
        mode = "coupled"
        blue_x = X0 + L_BIG * u
        blue_theta = 2.0 * math.pi * u
        copper_x = blue_x
        copper_theta = blue_theta
        blue_trail = L_BIG * u
        copper_trail = L_BIG * u
        slip_trail = L_BIG * u
        blue_roll_cm = L_BIG * 10.0 * u
        blue_slip_cm = 0.0
        copper_roll_cm = L_SMALL * 10.0 * u
        copper_slip_cm = (L_BIG - L_SMALL) * 10.0 * u
        blue_vis = 1.0
    else:
        shot = "E_sound"
        # 等速回転で「一定の刻み」（0.50s 間隔 × 12）を聴覚的に体感させる
        u = linear_ramp(t, 42.2, 48.2)
        mode = "coupled"
        blue_x = X0 + L_BIG * u
        blue_theta = 2.0 * math.pi * u
        copper_x = blue_x
        copper_theta = blue_theta
        blue_trail = L_BIG * u
        copper_trail = L_BIG * u
        slip_trail = L_BIG * u
        blue_roll_cm = L_BIG * 10.0 * u
        blue_slip_cm = 0.0
        copper_roll_cm = L_SMALL * 10.0 * u
        copper_slip_cm = (L_BIG - L_SMALL) * 10.0 * u
        blue_vis = 1.0

    return {
        "t": round(t, 4),
        "shot": shot,
        "mode": mode,
        "u": round(u, 5),
        "blue_x": round(blue_x, 5),
        "blue_theta": round(blue_theta, 5),
        "copper_x": round(copper_x, 5),
        "copper_theta": round(copper_theta, 5),
        "blue_trail": round(blue_trail, 5),
        "copper_trail": round(copper_trail, 5),
        "slip_trail": round(slip_trail, 5),
        "blue_roll_cm": round(blue_roll_cm, 2),
        "blue_slip_cm": round(blue_slip_cm, 2),
        "copper_roll_cm": round(copper_roll_cm, 2),
        "copper_slip_cm": round(copper_slip_cm, 2),
        "blue_vis": blue_vis,
    }


def main():
    fps = plan.FPS
    n = plan.N_FRAMES
    frames = []
    tick_events = []  # {"t", "kind": "blue"|"copper", "shot"}
    slip_segments = [
        {"t0": 0.8, "t1": 13.5, "gain": 0.25, "shot": "A_hook"},
        {"t0": 21.8, "t1": 33.6, "gain": 0.45, "shot": "C_closeup"},
        {"t0": 34.8, "t1": 40.6, "gain": 0.35, "shot": "D_proof"},
        {"t0": 42.2, "t1": 48.2, "gain": 0.90, "shot": "E_sound"},
    ]

    # 高分解能で目盛り通過イベント（12目盛り/周 = 30°刻み）を抽出
    dt = 0.002
    prev_b_idx = 0
    prev_c_idx = 0
    prev_shot = "A_hook"
    steps = int(plan.EDIT["duration"] / dt)
    for i in range(steps):
        t = i * dt
        st = eval_state(t)
        if st["shot"] != prev_shot:
            prev_b_idx = int(st["blue_theta"] / (2.0 * math.pi / 12.0))
            prev_c_idx = int(st["copper_theta"] / (2.0 * math.pi / 6.0))
            prev_shot = st["shot"]
        b_idx = int(st["blue_theta"] / (2.0 * math.pi / 12.0))
        c_idx = int(st["copper_theta"] / (2.0 * math.pi / 6.0))
        if b_idx > prev_b_idx and st["mode"] == "coupled":
            tick_events.append({"t": round(t, 4), "kind": "blue", "shot": st["shot"]})
            prev_b_idx = b_idx
        if c_idx > prev_c_idx:
            tick_events.append({"t": round(t, 4), "kind": "copper", "shot": st["shot"]})
            prev_c_idx = c_idx

    for f in range(n):
        t = f / fps
        frames.append(eval_state(t))

    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    sim = {
        "fps": fps,
        "n_frames": n,
        "R": R,
        "r": r,
        "L_big": L_BIG,
        "L_small": L_SMALL,
        "X0": X0,
        "frames": frames,
        "tick_events": tick_events,
        "slip_segments": slip_segments,
    }
    (out_dir / "sim.json").write_text(json.dumps(sim), encoding="utf-8")

    # Remotion 用の軽量データ（毎フレームのメーター数値のみ）
    metrics = [
        [
            fr["shot"],
            fr["blue_theta"],
            fr["copper_theta"],
            fr["blue_roll_cm"],
            fr["copper_roll_cm"],
            fr["copper_slip_cm"],
        ]
        for fr in frames
    ]
    (out_dir / "metrics.json").write_text(json.dumps(metrics), encoding="utf-8")
    print(f"sim OK: {n} frames, {len(tick_events)} ticks")


if __name__ == "__main__":
    main()
