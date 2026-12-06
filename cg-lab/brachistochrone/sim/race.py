"""最速降下曲線（サイクロイド）＋等時性（タウトクロン）の厳密な剛体球転がりシミュレーション。
  python3 sim/race.py → data/sim.json, data/metrics.json
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402

# 物理パラメータ（実寸メートル単位）
R_CYC = 0.28                       # サイクロイド生成円半径 (m)
H = 2.0 * R_CYC                    # 高低差 = 0.56 m
W = math.pi * R_CYC                # 水平距離 = 0.87965 m
L_STR = math.hypot(W, H)           # 直線レール長 = 1.0427 m
L_CYC = 4.0 * R_CYC                # サイクロイド弧長 = 1.1200 m
G_EFF = (5.0 / 7.0) * 9.81         # 中実球の転がり有効重力 = 7.0071 m/s^2
OMEGA = math.sqrt(G_EFF / (4.0 * R_CYC))
T_CYC = math.pi / (2.0 * OMEGA)    # 0.6280 s（始点によらず一定！）
A_STR = G_EFF * (H / L_STR)        # 3.7632 m/s^2
T_STR = math.sqrt(2.0 * L_STR / A_STR)  # 0.7444 s
BALL_R = 0.024                     # 鋼球半径 2.4 cm（直径 4.8 cm）
THETA_GOLD0 = 0.48 * math.pi       # 金の玉（等時性テスト）のスタート角（途中の位置）

# ワールド配置（X: -W/2 .. +W/2, Z: 0.06 .. 0.06+H）
X_START = -W / 2.0
Z_GOAL = 0.06


def cycloid_point(theta: float):
    """サイクロイド上の点 (x, z) と接線単位ベクトル (tx, tz) および法線 (nx, nz)。"""
    x = X_START + R_CYC * (theta - math.sin(theta))
    z = Z_GOAL + H - R_CYC * (1.0 - math.cos(theta))
    dx = R_CYC * (1.0 - math.cos(theta))
    dz = -R_CYC * math.sin(theta)
    mag = math.hypot(dx, dz)
    if mag < 1e-6:
        tx, tz = 0.0, -1.0
    else:
        tx, tz = dx / mag, dz / mag
    # 上向き法線（右向き接線 (tx, tz) に対し (-tz, tx)）
    nx, nz = -tz, tx
    return x, z, tx, tz, nx, nz


def straight_point(s_frac: float):
    """直線レール上の点 (x, z) と法線。"""
    s_frac = max(0.0, min(1.0, s_frac))
    x = X_START + W * s_frac
    z = Z_GOAL + H * (1.0 - s_frac)
    tx, tz = W / L_STR, -H / L_STR
    nx, nz = -tz, tx
    return x, z, tx, tz, nx, nz


def eval_cycloid_ball(tau: float, theta0: float = 0.0):
    """サイクロイド上を時刻 tau (s) で転がる球の厳密解（単振動解）。"""
    if tau <= 0.0:
        x, z, tx, tz, nx, nz = cycloid_point(theta0)
        return dict(x=x + nx * BALL_R, z=z + nz * BALL_R, v=0.0, dist=0.0, theta=theta0, finished=False, rot=0.0)
    if tau >= T_CYC:
        x, z, tx, tz, nx, nz = cycloid_point(math.pi)
        total_dist = 4.0 * R_CYC * math.cos(theta0 / 2.0)
        return dict(x=x + nx * BALL_R, z=z + nz * BALL_R, v=0.0, dist=total_dist, theta=math.pi, finished=True, rot=total_dist / BALL_R)
    u = math.cos(theta0 / 2.0) * math.cos(OMEGA * tau)
    u = max(-1.0, min(1.0, u))
    th = 2.0 * math.acos(u)
    dist = 4.0 * R_CYC * (math.cos(theta0 / 2.0) - u)
    v = 4.0 * R_CYC * OMEGA * math.cos(theta0 / 2.0) * math.sin(OMEGA * tau)
    x, z, tx, tz, nx, nz = cycloid_point(th)
    return dict(x=x + nx * BALL_R, z=z + nz * BALL_R, v=v, dist=dist, theta=th, finished=False, rot=dist / BALL_R)


def eval_straight_ball(tau: float):
    """直線レール上を時刻 tau (s) で転がる球の厳密解。"""
    if tau <= 0.0:
        x, z, tx, tz, nx, nz = straight_point(0.0)
        return dict(x=x + nx * BALL_R, z=z + nz * BALL_R, v=0.0, dist=0.0, finished=False, rot=0.0)
    if tau >= T_STR:
        x, z, tx, tz, nx, nz = straight_point(1.0)
        return dict(x=x + nx * BALL_R, z=z + nz * BALL_R, v=0.0, dist=L_STR, finished=True, rot=L_STR / BALL_R)
    dist = 0.5 * A_STR * tau * tau
    v = A_STR * tau
    x, z, tx, tz, nx, nz = straight_point(dist / L_STR)
    return dict(x=x + nx * BALL_R, z=z + nz * BALL_R, v=v, dist=dist, finished=False, rot=dist / BALL_R)


def map_video_time_to_physics(t: float):
    """動画時刻 t (s) から (shot_id, run_kind, tau, gate_open, show_gold) を返す。"""
    shots = plan.EDIT["shots"]
    s_map = {s["id"]: (s["start"], s["end"]) for s in shots}

    # Run 1: B_gate でリリース → C_drop (0.22x) → D_overtake (0.22x) → E_finish (0.22x〜ゴール)
    t_rel1 = s_map["B_gate"][0] + 2.4
    if t < s_map["B_gate"][0]:
        return "A_hook", "idle", 0.0, 0.0, False
    if t < s_map["C_drop"][0]:
        gate = max(0.0, min(1.0, (t - t_rel1) / 0.22))
        tau = max(0.0, (t - t_rel1) * 0.14)  # 飛び出し直後をじわっと見せる
        return "B_gate", "race1", tau, gate, False
    # B_gate 終了時点の tau を引き継ぐ
    tau_b_end = max(0.0, (s_map["C_drop"][0] - t_rel1) * 0.14)
    if t < s_map["F_compare"][0]:
        # C_drop -> D_overtake -> E_finish を滑らかなスローモーションで完走
        dt_slow = t - s_map["C_drop"][0]
        # ゴール時刻が E_finish の開始 + 1.0s 付近になるようタイムスケール設計
        t_c0 = s_map["C_drop"][0]
        t_e0 = s_map["E_finish"][0]
        rate = (T_CYC - tau_b_end) / (t_e0 + 0.9 - t_c0)
        tau = tau_b_end + dt_slow * rate
        shot = "C_drop" if t < s_map["D_overtake"][0] else ("D_overtake" if t < s_map["E_finish"][0] else "E_finish")
        return shot, "race1", tau, 1.0, False
    if t < s_map["G_tautochrone"][0]:
        # Run 2: 横からの比較リプレイ（0.18x スローで全区間を1ショットで完走）
        t0 = s_map["F_compare"][0] + 0.45
        gate = max(0.0, min(1.0, (t - t0) / 0.18))
        tau = max(0.0, (t - t0) * 0.165)
        return "F_compare", "race2", tau, gate, False
    if t < s_map["H_end"][0]:
        # Run 3: 等時性テスト（銅の玉＋途中の金の玉が同時ゴール！）
        t0 = s_map["G_tautochrone"][0] + 1.6
        gate = max(0.0, min(1.0, (t - t0) / 0.18))
        tau = max(0.0, (t - t0) * 0.145)
        return "G_tautochrone", "tautochrone", tau, gate, True
    # H_end: 静かなフィナーレ（ゴール位置で銅・金が並んだまま引きのカット＋光の曲線）
    return "H_end", "finale", T_STR + 0.2, 1.0, True


def main():
    fps = plan.FPS
    n = plan.N_FRAMES
    frames = []
    bell_events = []  # {"t", "kind": "copper"|"blue"|"gold_sync"}
    gate_events = []

    prev_c_fin = False
    prev_b_fin = False
    prev_gate = 0.0
    prev_run = "idle"

    for f in range(n):
        t = f / fps
        shot, run, tau, gate, show_gold = map_video_time_to_physics(t)
        blue = eval_straight_ball(tau if run in ("race1", "race2", "finale") else 0.0)
        copper = eval_cycloid_ball(tau, 0.0)
        gold = eval_cycloid_ball(tau, THETA_GOLD0) if show_gold else eval_cycloid_ball(0.0, THETA_GOLD0)

        if run != prev_run:
            prev_c_fin = False
            prev_b_fin = False
            prev_gate = 0.0
            prev_run = run

        if gate > 0.05 and prev_gate <= 0.05:
            gate_events.append({"t": round(t, 4), "run": run})
        prev_gate = gate

        if copper["finished"] and not prev_c_fin and run != "finale":
            kind = "gold_sync" if run == "tautochrone" else "copper"
            bell_events.append({"t": round(t, 4), "kind": kind, "run": run})
            prev_c_fin = True
        if blue["finished"] and not prev_b_fin and run in ("race1", "race2"):
            bell_events.append({"t": round(t, 4), "kind": "blue", "run": run})
            prev_b_fin = True

        frames.append({
            "t": round(t, 4),
            "shot": shot,
            "run": run,
            "tau": round(tau, 4),
            "gate": round(gate, 4),
            "show_gold": show_gold,
            "blue": {k: round(v, 5) if isinstance(v, float) else v for k, v in blue.items()},
            "copper": {k: round(v, 5) if isinstance(v, float) else v for k, v in copper.items()},
            "gold": {k: round(v, 5) if isinstance(v, float) else v for k, v in gold.items()},
        })

    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    sim = {
        "fps": fps,
        "n_frames": n,
        "R_cyc": R_CYC,
        "H": H,
        "W": W,
        "L_str": L_STR,
        "L_cyc": L_CYC,
        "T_cyc": T_CYC,
        "T_str": T_STR,
        "BALL_R": BALL_R,
        "X_START": X_START,
        "Z_GOAL": Z_GOAL,
        "THETA_GOLD0": THETA_GOLD0,
        "frames": frames,
        "bell_events": bell_events,
        "gate_events": gate_events,
    }
    (out_dir / "sim.json").write_text(json.dumps(sim), encoding="utf-8")

    # Remotion 用軽量メトリクス
    metrics = [
        [
            fr["shot"],
            fr["tau"],
            fr["blue"]["v"],
            fr["copper"]["v"],
            fr["blue"]["dist"],
            fr["copper"]["dist"],
            fr["gold"]["v"] if fr["show_gold"] else 0.0,
            1 if fr["blue"]["finished"] else 0,
            1 if fr["copper"]["finished"] else 0,
        ]
        for fr in frames
    ]
    (out_dir / "metrics.json").write_text(json.dumps(metrics), encoding="utf-8")
    print(f"sim OK: {n} frames, T_cyc={T_CYC:.3f}s, T_str={T_STR:.3f}s, bells={bell_events}, gates={gate_events}")


if __name__ == "__main__":
    main()
