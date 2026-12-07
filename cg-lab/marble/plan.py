"""ビー玉マシン（12個・24秒ループ）の寸法と、ビー玉の通り道・時刻。すべて解析的に決める。

ビー玉はみな同じ道を PERIOD 秒で1周し、i 番目は i * PERIOD / NM 秒ずつずれて走る → 動画の LOOP 秒で元に戻る。
道: らせんの昇降機で上る → 上でレール0へ出る → 6段のレールをジグザグに転がる（段の端で音程のあるバーに当たって
真下の段へ落ちる）→ 最後は昇降機の下へ戻る。
座標（ローカル）: x=横, y=奥行き（背板が +y）, z=高さ（台の上面が 0）
"""
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
LOOP = EDIT["duration"]
PERIOD = 12.0                 # 1周の時間（LOOP の約数）
NM = 12                       # ビー玉の数 → 1秒おき
G = 9.81
R = 0.011                     # ビー玉の半径
ROD_R = 0.0016                # レールの棒の半径
ROD_GAP = 0.013               # 2本の棒の中心間隔
ROD_DZ = math.sqrt((R + ROD_R) ** 2 - (ROD_GAP / 2) ** 2)   # 棒の高さ → 玉の中心までの高さ
NR = 6                        # レールの段数
LR = 0.24                     # レールの長さ
SLOPE = math.radians(3.0)
DROP = 0.066                  # 段の端から下の段の始まりまで（玉の中心）
OVER = 0.013                  # レールの端からバーに当たるまでの横の距離
A = -0.10                     # 偶数段の始まりの x
XL = A - 0.045                # 昇降機の軸
TABLE_Z = 0.75
BASE_H = 0.03
TABLE_TOP = TABLE_Z + BASE_H   # ローカル z=0 のワールド高さ
CRR = 0.06                    # 転がり抵抗（減速 m/s^2）

# G メジャー・ペンタトニックを上の段から下へ
BAR_NOTES = [86, 83, 81, 79, 76]   # D6 B5 A5 G5 E5


def hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def build():
    segs = []         # dict(kind, t0, t1, p0, p1, ...)
    events = []       # (t, kind, info)
    rails = []
    z_end_last = 0.05
    # 下の段から高さを決める
    zs = []
    z = z_end_last
    for k in reversed(range(NR)):
        z_start = z + LR * math.sin(SLOPE)
        zs.append((z_start, z))
        z = z_start + DROP
    zs = list(reversed(zs))
    x = A
    for k in range(NR):
        d = 1 if k % 2 == 0 else -1
        xs = A if d > 0 else A + LR + OVER
        rails.append(dict(k=k, dir=d, x0=xs, x1=xs + d * LR, z0=zs[k][0], z1=zs[k][1]))
    ZL0 = rails[-1]["z1"] - 0.022        # 昇降機の下（玉の中心）
    ZL1 = rails[0]["z0"] + 0.012         # 昇降機の上
    return rails, ZL0, ZL1


RAILS, ZL0, ZL1 = build()
BARS = [dict(k=r["k"], x=r["x1"] + r["dir"] * (OVER + R + 0.004), z=r["z1"], note=BAR_NOTES[r["k"]]) for r in RAILS[:-1]]


def rail_motion(v0, L):
    """坂を転がる: 中実球 a = 5/7 g sinθ - 抵抗。(時間, 終速, s(t) 関数)"""
    a = 5 / 7 * G * math.sin(SLOPE) - CRR
    T = (-v0 + math.sqrt(v0 * v0 + 2 * a * L)) / a
    return T, v0 + a * T, (lambda t: v0 * t + 0.5 * a * t * t)


def path():
    """1周の区間表。各区間: (t0, t1, f(t)->(x,z), kind)"""
    segs = []
    events = []
    t = 0.0
    # 昇降機（あとで時間を合わせる）→ 先に線路側の時間を計算
    track = []
    # 上の出口: 昇降機の上から レール0 の始まりへ（短い下り）
    T_exit = 0.32
    p_a, p_b = (XL, ZL1), (RAILS[0]["x0"], RAILS[0]["z0"])
    track.append((T_exit, lambda u, p_a=p_a, p_b=p_b: (p_a[0] + (p_b[0] - p_a[0]) * (u * u * (3 - 2 * u)) ,
                                                     p_a[1] + (p_b[1] - p_a[1]) * u), "exit"))
    v = 0.10
    for r in RAILS:
        L = LR / math.cos(SLOPE)
        T, v1, s = rail_motion(v, L)
        track.append((T, lambda u, r=r, T=T, s=s, L=L: (r["x0"] + r["dir"] * s(u * T) / L * LR, r["z0"] + (r["z1"] - r["z0"]) * s(u * T) / L), f"rail{r['k']}"))
        if r["k"] < NR - 1:
            # 端からバーまで（水平）→ バーに当たる → 真下の段へ落ちる
            Th = OVER / v1
            track.append((Th, lambda u, r=r: (r["x1"] + r["dir"] * OVER * u, r["z1"]), f"over{r['k']}"))
            nxt = RAILS[r["k"] + 1]
            H = r["z1"] - nxt["z0"]
            Tf = math.sqrt(2 * H / G)
            track.append((Tf, lambda u, r=r, H=H: (r["x1"] + r["dir"] * OVER, r["z1"] - H * u * u), f"fall{r['k']}"))
            v = 0.12            # 落ちて、跳ねがおさまってから転がり出す速さ
        else:
            # 最後: 昇降機の下へ（少し下りながら横へ）
            Tf = 0.45
            p_a, p_b = (r["x1"], r["z1"]), (XL, ZL0)
            track.append((Tf, lambda u, p_a=p_a, p_b=p_b: (p_a[0] + (p_b[0] - p_a[0]) * u, p_a[1] + (p_b[1] - p_a[1]) * (1 - (1 - u) ** 2)), "home"))
    T_track = sum(s[0] for s in track)
    T_lift = PERIOD - T_track
    segs.append((0.0, T_lift, lambda u: (XL, ZL0 + (ZL1 - ZL0) * u), "lift"))
    t = T_lift
    for T, f, kind in track:
        segs.append((t, t + T, f, kind))
        t += T
    return segs, T_lift


SEGS, T_LIFT = path()
LIFT_V = (ZL1 - ZL0) / T_LIFT
SCREW_PITCH = LIFT_V * PERIOD / NM / 2  # ビー玉どうしの間にねじ山2本
SCREW_RPS = 2.0 * NM / PERIOD          # 1秒に2回転
XS = XL - 0.012                        # ねじの軸（玉の中心の 12mm 左）


def pos(tau):
    """1周の中の時刻 tau → (x, z, 区間の種類)"""
    tau = tau % PERIOD
    for t0, t1, f, kind in SEGS:
        if tau < t1 or kind == "home":
            u = min(1.0, max(0.0, (tau - t0) / (t1 - t0)))
            x, z = f(u)
            return x, z, kind
    raise ValueError


def marble_tau(i, t):
    return (t + i * PERIOD / NM) % PERIOD


def events_one_cycle():
    """(tau, kind, info) 1周の中で鳴る音"""
    ev = []
    for t0, t1, f, kind in SEGS:
        if kind.startswith("over"):
            k = int(kind[4:])
            ev.append((t1, "bar", k))
        elif kind.startswith("fall"):
            ev.append((t1, "land", int(kind[4:]) + 1))
        elif kind == "home":
            ev.append((t1, "home", 0))
        elif kind == "exit":
            ev.append((t0, "exit", 0))
        elif kind.startswith("rail"):
            ev.append((t0, "rail_on", int(kind[4:])))
    return ev


def events(loops=1):
    out = []
    base = events_one_cycle()
    for i in range(NM):
        for tau, kind, info in base:
            # 時刻 t でビー玉 i が tau にいる: t = tau - i*P/NM (mod P)
            t = (tau - i * PERIOD / NM) % PERIOD
            for rep in range(int(round(loops * LOOP / PERIOD))):
                out.append((t + rep * PERIOD, kind, info, i))
    return sorted(out)


if __name__ == "__main__":
    for r in RAILS:
        print(r)
    print("lift", round(ZL0, 3), "->", round(ZL1, 3), "T_lift", round(T_LIFT, 2), "v", round(LIFT_V, 3), "pitch", round(SCREW_PITCH, 3))
    for t0, t1, f, kind in SEGS:
        print(f"{kind:7s} {t0:6.2f} {t1:6.2f}")
    print("events/loop", len(events()))
