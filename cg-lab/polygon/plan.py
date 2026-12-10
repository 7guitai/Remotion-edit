"""時間軸と形の動き（無声版）。傾き12°の板に、真ちゅうの正n角柱を1つずつ落とす。
180/n < 12° になる16角形から、ひとりでに転がり出す。n=0 は円板。
Blender（build_scene）・音（make_audio）・Remotion（data/timeline.json）で共有する。python3 plan.py で書き出し。"""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
TABLE_Z = 0.75
SLOPE = math.radians(EDIT["slope_deg"])
SIDES = EDIT["sides"]
R = 0.04          # 外接円の半径
THICK = 0.018
RAMP_L, RAMP_W, RAMP_T = 0.50, 0.44, 0.018
RAMP_X0 = -0.25   # 坂の上端（板の上面の x）
RAMP_Z0 = TABLE_Z + 0.02 + RAMP_L * math.sin(SLOPE)   # 上端の高さ
DROP_H = 0.10     # 落とす高さ（板から）
FALL = math.sqrt(2 * DROP_H / 9.8)

# 段階の時刻（0秒目にはもう三角形が落ちている）
T_DROP = [-0.25, 2.0, 3.9, 5.6, 7.3, 9.2, 14.4, 16.6]
LANES = [0.17, 0.12, 0.07, 0.02, -0.03, -0.08, -0.12, -0.16]   # 奥→手前
S_START = 0.08    # 落とす位置（坂の上端からの距離）
S_END = RAMP_L - 0.065
DURATION = 20.0
NFR = int(round(DURATION * FPS))


def rolls(n):
    return n == 0 or 180.0 / n < EDIT["slope_deg"]


def apothem(n):
    return R if n == 0 else R * math.cos(math.pi / n)


def side_len(n):
    return 2 * R * math.sin(math.pi / n)


def roll_theta(n, u):
    """転がり始めてから u 秒後の回転角（rad）。重い多角形ほどゆっくり加速"""
    if u <= 0:
        return 0.0
    if n == 0:
        a = 9.8 * math.sin(SLOPE) / 1.5 / R          # 円板: a = g sinθ / (1 + 1/2)
        return 0.5 * a * u * u
    k = {16: 0.13, 36: 0.5}.get(n, 1.0)
    a = 9.8 * math.sin(SLOPE) / 1.5 / R * k
    return 0.35 + 0.5 * a * u * u if n == 16 else 0.5 * a * u * u


def state(i, tv):
    """段階 i の形の状態: (見えるか, 坂に沿った距離 s, 板からの高さ h, 回転角)"""
    n = SIDES[i]
    t0 = T_DROP[i]
    if tv < t0 - 0.4:
        return None
    u = tv - t0
    a = apothem(n)
    if u < FALL:   # 落ちている
        f = 1 - (u / FALL) ** 2 if u > 0 else 1.0
        return (S_START, a + DROP_H * f, 0.0, "fall")
    u2 = u - FALL
    if not rolls(n):
        # 着地して前にぐらっと傾き、戻って止まる
        rock = math.radians(180.0 / n + EDIT["slope_deg"]) * 0.5 * math.exp(-u2 * 3.5) * max(0.0, math.sin(u2 * 8.0))
        bounce = 0.004 * math.exp(-u2 * 18) * abs(math.sin(u2 * 30))
        L_ = side_len(n); piv = S_START + L_ / 2
        cs, sn = math.cos(rock), math.sin(rock)
        return (piv - L_ / 2 * cs + a * sn, -(-L_ / 2) * sn + a * cs + bounce, rock, "rock")
    th = roll_theta(n, u2 - 0.15)
    if n == 0:
        s = S_START + R * th
        return (min(s, S_END), a, th, "roll")
    al = 2 * math.pi / n
    k = math.floor(th / al)
    ph = th - k * al
    # 1ステップの中は「コトッ」と見えるよう少しため気味に
    e = ph / al
    e = e * e * (3 - 2 * e) * 0.6 + e * 0.4
    ph = e * al
    L_ = side_len(n)
    piv = S_START + L_ / 2 + k * L_
    cs, sn = math.cos(ph), math.sin(ph)
    rx, rz = -L_ / 2, a
    s = piv + rx * cs + rz * sn
    h = -rx * sn + rz * cs
    return (min(s, S_END), h, th, "roll")


def t_end(i):
    """転がって坂の下に着いた時刻"""
    n = SIDES[i]
    if not rolls(n):
        return None
    t = T_DROP[i]
    while t < DURATION + 5:
        st = state(i, t)
        if st and st[0] >= S_END - 1e-4:
            return t
        t += 1 / FPS
    return None


def ticks(i):
    """多角形の角が板に当たる時刻（音用）"""
    n = SIDES[i]
    out = []
    if n == 0 or not rolls(n):
        return out
    al = 2 * math.pi / n
    t = T_DROP[i] + FALL; last = 0
    te = t_end(i) or DURATION
    while t < te:
        k = int(math.floor(roll_theta(n, t - T_DROP[i] - FALL - 0.15) / al))
        if k > last:
            out.append(t); last = k
        t += 1 / 240
    return out


SHOTS = [("A", 0.0, DURATION)]


def export():
    out = {"fps": FPS, "duration": DURATION, "nfr": NFR, "sides": SIDES, "t_drop": T_DROP,
           "t_land": [t + FALL for t in T_DROP], "rolls": [rolls(n) for n in SIDES],
           "t_end": [t_end(i) for i in range(len(SIDES))], "slope": EDIT["slope_deg"],
           "lines": {"q": [0.0, DURATION]}, "shots": SHOTS}
    (ROOT / "data").mkdir(exist_ok=True)
    json.dump(out, open(ROOT / "data/timeline.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    export()
    for i, n in enumerate(SIDES):
        print(n, "rolls" if rolls(n) else "stays", "end", t_end(i), "ticks", len(ticks(i)))
