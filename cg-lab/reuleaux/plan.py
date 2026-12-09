"""ルーローの三角形の形と、時間軸ごとの動き。Blender・音・Remotion 用データの共通の元。

形: はば W の正三角形の各頂点を中心に、半径 W の弧（60°）を3本つないだもの（反時計回りに並べた輪郭）。
- 床を滑らずに転がる: 床との接点は輪郭の弧長ぶん進む（1回転で πW、円と同じ。バルビエの定理）。
- 板をのせたコロ: 上下の接点はいつも同じ鉛直線上（はばが一定なので）→ 板の速さ = W × 角速度、高さはいつも W。
- 正方形（一辺 W）の中で回す: 左の壁と下の壁に触れる位置に置けば、右と上の壁にも自動で触れる。
2D の (x, y) は、立てたコロ・円板では世界の (x, z)、寝かせた板では (x, y)。
"""
import json
import math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
E = json.load(open(ROOT / "edit.json"))
FPS = E["fps"]
NF = int(round(E["duration"] * FPS))
W = E["width_m"]
RV = W / math.sqrt(3)          # 重心から頂点まで
NARC = 2400


def verts():
    return [np.array([RV * math.cos(math.radians(90 + 120 * k)), RV * math.sin(math.radians(90 + 120 * k))]) for k in range(3)]


def outline(n=NARC):
    """反時計回りの輪郭 → (pts (3n,2), 弧長 s (3n,))。弧 k は頂点 k を中心に、頂点 k+1 → k+2。"""
    V = verts()
    pts = []
    for k in range(3):
        a0 = math.atan2(*(V[(k + 1) % 3] - V[k])[::-1])
        a = a0 + np.linspace(0, math.pi / 3, n, endpoint=False)
        pts.append(V[k] + W * np.stack([np.cos(a), np.sin(a)], 1))
    p = np.concatenate(pts)
    s = np.arange(len(p)) * (W * math.pi / 3 / n)
    return p, s


P, S = outline()
L = math.pi * W                 # まわりの長さ


def rot(p, a):
    c, s_ = math.cos(a), math.sin(a)
    return p @ np.array([[c, s_], [-s_, c]])


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def ease(u):
    """ゆっくり動き出して、ゆっくり止まる（速さの山がなめらか）"""
    u = clamp(u)
    return u * u * u * (u * (6 * u - 15) + 10)


class Roller:
    """床の上を時計回り（+x へ）に転がる。phi = 回った角度。→ (重心の x, 重心の高さ, 回転角 -phi-phase)"""

    def __init__(self, phase=0.0, steps=6000, max_phi=40.0):
        self.phase = phase
        self.phi = np.linspace(-max_phi, max_phi, steps * 2 + 1)
        xs, ys, sc = [], [], []
        prev = None
        acc = 0.0
        for ph in self.phi:
            q = rot(P, -ph - phase)
            i = int(np.argmin(q[:, 1]))
            s = S[i]
            if prev is not None:
                d = (s - prev + L / 2) % L - L / 2
                acc += d
            prev = s
            xs.append(acc - q[i, 0])
            ys.append(-q[i, 1])
        xs = np.array(xs)
        self.x = xs - np.interp(0.0, self.phi, xs)
        self.y = np.array(ys)

    def at(self, phi):
        return float(np.interp(phi, self.phi, self.x)), float(np.interp(phi, self.phi, self.y)), -phi - self.phase


def push_of(t, push):
    """板の進み具合（0〜1 の位置）"""
    val = push[0][2]
    for a, b, p0, p1 in push:
        if t >= a:
            val = p0 + (p1 - p0) * ease((t - a) / (b - a))
    return val


R = E["rollers"]
TRAVEL = 1.0                     # 位置 0 → 1 で板が進む距離 [m]（コロは半分）
ROLLERS = [Roller(math.radians(d), max_phi=TRAVEL / W + 1) for d in R["phases_deg"]]


def rollers_at(t):
    """→ 板の中心 x、各コロの (x, 高さ, 角度)。位置 0 でコロは板の前寄り、1 で後ろ寄り"""
    pos = push_of(t, R["push"])
    D = pos * TRAVEL
    phi = D / W
    board_x = -TRAVEL / 2 + D
    out = []
    for j, ro in enumerate(ROLLERS):
        x0 = -TRAVEL / 4 + (j - 1) * R["spacing"]
        cx, cy, ang = ro.at(phi)
        out.append((x0 + cx, cy, ang))
    return board_x, out, phi


def caliper_at(t):
    """2本の定規の間で回す（定規は y = ±W/2）→ 重心 (x, y)、角度"""
    a, b = E["caliper"]["spin"]
    ang = 2 * math.pi * E["caliper"]["turns"] * ease((t - a) / (b - a))
    q = rot(P, ang)
    return 0.0, -W / 2 - q[:, 1].min(), ang


RACE = Roller(0.0, max_phi=8)


def race_at(t):
    """1回転ずつ転がす → (円の重心 x, 円の角度), (ルーローの重心 x, 高さ, 角度)。接点は x=0 から"""
    a, b = E["race"]["roll"]
    phi = 2 * math.pi * ease((t - a) / (b - a))
    cx, cy, ang = RACE.at(phi)
    return (W / 2 * phi, -phi), (cx, cy, ang)


def drill_at(t):
    """一辺 W の正方形（中心が原点）の中で反時計回りに回す → 重心 (x, y)、角度"""
    a, b = E["drill"]["spin"]
    ang = 2 * math.pi * E["drill"]["turns"] * smooth((t - a) / (b - a)) ** 1.0
    q = rot(P, ang)
    return -W / 2 - q[:, 0].min(), -W / 2 - q[:, 1].min(), ang


def shot_at(t):
    for s in E["shots"]:
        if s["t0"] <= t < s["t1"]:
            return s
    return E["shots"][-1]


if __name__ == "__main__":
    print("perimeter", round(S[-1] + S[1], 6), "pi*W", round(L, 6))
    # はばが一定か
    ws = [np.ptp(rot(P, a)[:, 1]) for a in np.linspace(0, 2 * math.pi, 721)]
    print("width min/max", min(ws), max(ws))
    ro = Roller(0.0, max_phi=8)
    x1, _, _ = ro.at(2 * math.pi)
    print("1 turn travel", x1, "vs", L)
    ys = ro.y
    print("center height min/max", ys.min(), ys.max(), "(W-RV, RV)", W - RV, RV)


# ---------------------------------------------------------------- 場所とカメラ（Blender と Remotion の図で共有）
RIG_A = (0.0, 0.0)      # コロと板
RIG_C = (3.0, 0.0)      # 定規の間で回す・作図
RIG_E = (6.0, 0.0)      # 円と転がりくらべ
RIG_F = (9.0, 0.0)      # 正方形の中で回す
LANE_E = {"circle": 0.10, "reuleaux": -0.10}
# 真上からの正投影カメラ: 中心 (x, y) と、画面の縦 1920px に映る長さ [m]
ORTHO = {"C_width": (RIG_C[0], -0.004, 0.40), "D_build": (RIG_C[0], -0.004, 0.36), "F_drill": (RIG_F[0], -0.004, 0.32)}


def to_px(shot, x, y):
    cx, cy, s = ORTHO[shot]
    k = 1920 / s
    return 540 + (x - cx) * k, 960 - (y - cy) * k
