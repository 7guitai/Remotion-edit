"""動画の時間軸と、球・ゲートの動きをまとめたモジュール（build_scene.py と audio/make_audio.py から読む）。
bpy・numpy に依存しない。

  state(tv) -> {"balls": {name: (loc, quat_wxyz, visible)}, "gate": 開き具合 0..1, "props": {"scales": bool, "cut": bool}}
  events()  -> 効果音のイベント [{t, kind, ...}]
  race_time(tv) -> (race, シミュレーションの時刻) or None
球の名前: R1S（レース1・中身あり）, R1H（レース1・中空）, R2S（レース2・中身あり）, R2H（レース2・中空）
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
SHOTS = {s["id"]: s for s in EDIT["shots"]}
SIM = {r: json.load(open(ROOT / "data" / f"sim_{r}.json")) for r in ("race1", "race2")}
S1 = SIM["race1"]
THETA = math.radians(S1["theta_deg"])
RF, ZF, XF = S1["RF"], S1["ZF"], S1["XF"]
P0, P1 = S1["P0"], S1["P1"]
X_END, X_FINISH, LANE = S1["X_END"], S1["X_FINISH"], S1["LANE"]
X_FELT = 1.30
BALL = {"R1S": ("race1", 0), "R1H": ("race1", 1), "R2S": ("race2", 0), "R2H": ("race2", 1)}
RADIUS = {k: SIM[r]["balls"][i]["R"] for k, (r, i) in BALL.items()}
MASS = {k: SIM[r]["balls"][i]["m"] for k, (r, i) in BALL.items()}
RIN = {k: SIM[r]["balls"][i]["r_in"] for k, (r, i) in BALL.items()}
KFAC = {k: SIM[r]["balls"][i]["k"] for k, (r, i) in BALL.items()}

# 脇机（はかり・断面を見せる）
TABLE = dict(cx=-2.55, cy=1.05, w=0.95, d=0.6, top=0.74, t=0.03)
SCALE = dict(w=0.15, d=0.17, h=0.026, dx=0.12)         # はかり（2台、机の中心から ±dx）
RING = dict(r=0.0225, tube=0.005)                      # 球を載せるゴムの輪（トーラス: 輪の半径・太さ）


def ring_center_z(z0, R):
    """高さ z0 の面に置いたゴムの輪に載せた、半径 R の球の中心の高さ"""
    return z0 + RING["tube"] + math.sqrt((R + RING["tube"]) ** 2 - RING["r"] ** 2)
HIDDEN = ((0.0, 4.0, -5.0), (1.0, 0.0, 0.0, 0.0), False)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def shot_at(tv):
    for s in EDIT["shots"]:
        if s["start"] <= tv < s["end"]:
            return s
    return EDIT["shots"][-1]


def surface_z(x):
    if x >= XF:
        return ZF
    if x >= P1[0]:
        return ZF + RF - math.sqrt(max(0.0, RF * RF - (x - XF) ** 2))
    return P1[1] + (P1[0] - x) * math.tan(THETA)


# ---------------------------------------------------------------- シミュレーションの再生
def _qslerp(a, b, u):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0:
        b, d = [-x for x in b], -d
    if d > 0.9995:
        q = [x + (y - x) * u for x, y in zip(a, b)]
    else:
        th = math.acos(d)
        s = math.sin(th)
        wa, wb = math.sin((1 - u) * th) / s, math.sin(u * th) / s
        q = [wa * x + wb * y for x, y in zip(a, b)]
    n = math.sqrt(sum(x * x for x in q))
    return tuple(x / n for x in q)


def sim_pose(race, ts, idx):
    """シミュレーションの時刻 ts の球の (loc, quat, 速さ)"""
    S = SIM[race]
    fr = S["frames"]
    name = S["balls"][idx]["name"]
    x = clamp(ts * S["hz"], 0, len(fr) - 1)
    i = min(int(x), len(fr) - 2)
    u = x - i
    a, b = fr[i][name], fr[i + 1][name]
    loc = tuple(a[k] + (b[k] - a[k]) * u for k in range(3))
    q = _qslerp(a[3:7], b[3:7], u)
    return loc, q, a[7] + (b[7] - a[7]) * u


def race_time(tv):
    s = shot_at(tv)
    if s["kind"] == "race":
        if "release" in s:
            return s["race"], (tv - s["release"]) * s["speed"]
        if "sim1" in s:
            u = (tv - s["start"]) / (s["end"] - s["start"])
            return s["race"], s["sim0"] + (s["sim1"] - s["sim0"]) * u
        return s["race"], s["sim0"] + (tv - s["start"]) * s["speed"]
    if s["id"] in ("A_hook", "F_intro"):
        return ("race1" if s["id"] == "A_hook" else "race2"), -1.0
    if s["id"] == "G_end":
        return "race2", 99.0
    return None


# はかりの上の球（B のカット）。模様が見えるよう少し傾ける
def scale_pose(j):
    R = RADIUS["R1S"]
    x = TABLE["cx"] + (-1 if j == 0 else 1) * SCALE["dx"]
    z = ring_center_z(TABLE["top"] + SCALE["h"], R)
    ang = math.radians(28 if j == 0 else -22)
    q1 = (math.cos(ang / 2), 0.0, 0.0, math.sin(ang / 2))          # Z まわり
    a2 = math.radians(18)
    q2 = (math.cos(a2 / 2), math.sin(a2 / 2), 0.0, 0.0)            # X まわり
    w1, x1, y1, z1 = q1
    w2, x2, y2, z2 = q2
    q = (w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2, w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
         w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2)
    return (x, TABLE["cy"], z), q


def gate_open(tv):
    """スタートのゲートの開き具合（0: 閉じている, 1: 上がりきった）"""
    s = shot_at(tv)
    if "release" in s:
        return smooth((tv - (s["release"] - 0.10)) / 0.16)
    if s["kind"] == "race" or s["id"] == "G_end":
        return 1.0
    return 0.0


def state(tv):
    s = shot_at(tv)
    balls = {k: HIDDEN for k in BALL}
    rt = race_time(tv)
    if s["id"] == "B_scale":
        for j, k in enumerate(("R1S", "R1H")):
            loc, q = scale_pose(j)
            balls[k] = (loc, q, True)
    elif rt is not None:
        race, ts = rt
        for k, (r, i) in BALL.items():
            if r == race:
                loc, q, _ = sim_pose(race, max(ts, 0.0), i)
                balls[k] = (loc, q, True)
    return {"balls": balls, "gate": gate_open(tv),
            "props": {"scales": s["id"] == "B_scale", "cut": s["id"] == "C_cut"}}


# ---------------------------------------------------------------- 効果音のイベント
def events():
    """転がる音は make_audio.py が race_time と速さから連続的に作る。ここでは単発の音"""
    ev = []
    for s in EDIT["shots"]:
        if s["kind"] != "race":
            continue
        race = s["race"]
        S = SIM[race]
        # シミュレーションの時刻 → 映像の時刻
        if "release" in s:
            to_tv = lambda ts, s=s: s["release"] + ts / s["speed"]
            ev.append({"t": s["release"] - 0.10, "kind": "gate"})
        elif "sim1" in s:
            to_tv = lambda ts, s=s: s["start"] + (ts - s["sim0"]) / (s["sim1"] - s["sim0"]) * (s["end"] - s["start"])
        else:
            to_tv = lambda ts, s=s: s["start"] + (ts - s["sim0"]) / s["speed"]
        slow = "release" not in s
        for h in S["hits"]:
            t = to_tv(h["t"])
            if s["start"] <= t < s["end"]:
                ev.append({"t": t, "kind": "stop", "ball": h["ball"], "race": race, "v": h["v"], "slow": slow})
        for nm, tc in S["cross"].items():
            t = to_tv(tc)
            if s["start"] <= t < s["end"]:
                ev.append({"t": t, "kind": "cross", "ball": nm, "race": race, "slow": slow, "shot": s["id"]})
    return sorted(ev, key=lambda e: e["t"])


if __name__ == "__main__":
    for e in events():
        print(e)
    for k in BALL:
        print(k, "R", RADIUS[k], "m", round(MASS[k], 3), "k", round(KFAC[k], 3))
