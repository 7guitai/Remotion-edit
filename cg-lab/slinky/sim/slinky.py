"""スリンキーを落とす計算（1次元の質点＋ばね、コイルどうしの接触、床）。numpy だけで計算する。

  python3 sim/slinky.py [--save]   → data/sim.npz, data/sim.json

- コイル NP 個（上端=0）を質点にして、となりどうしをばねでつなぐ。ばねは「すき間が D より広い」ときだけ引っぱる
  （プラスチックのスリンキーはコイルどうしが接するまで縮み、それ以上は押し返す）。
- 接触は硬いばね＋減衰（ほぼ完全非弾性: 落ちてきたコイルは下のコイルに乗って一緒に動く）。
- 最初は上端をクリップで止めて、つり合いの形（下ほどすき間が狭い）で静止。t=0 で離す。
- 横には同じ高さから鉄の玉も落とす（解析的に計算、床で小さく跳ねる）。
"""
import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
G = 9.81
NP = 49                  # コイル（質点）の数。巻き数は NP-1 = 48
M = 0.045                # スリンキーの重さ [kg]
D = 0.0026               # コイル1巻きの厚さ（縮みきったときの間隔）[m]
STRETCH = 1.00           # ぶら下げたときの伸び [m]
H_BOTTOM = 0.60          # ぶら下げたときの下端（いちばん下のコイル）の床からの高さ [m]
RB = 0.025               # 鉄の玉の半径
m = M / NP
KS = m * G * NP * (NP - 1) / (2 * STRETCH)   # となりどうしのばね定数（これで伸びがちょうど STRETCH）
KC = 3.0e4               # 接触のばね
CC = 2 * np.sqrt(KC * m / 2) * 0.9
KF, CF = 4.0e4, 2 * np.sqrt(4.0e4 * m) * 0.7  # 床
CINT = 0.0006            # ばねの内部減衰（プラスチック）
DT = 1e-5
T_END = 2.0
REC = 2000               # 記録の頻度 [Hz]


def hanging():
    T = (NP - 1 - np.arange(NP - 1)) * m * G           # 各すき間のばねにかかる張力（その下の重さ）
    gaps = D + T / KS
    z = np.zeros(NP)
    z[0] = H_BOTTOM + gaps.sum()
    z[1:] = z[0] - np.cumsum(gaps)
    return z


def simulate():
    z = hanging()
    v = np.zeros(NP)
    rec_t, rec_z, hits, floor_hits = [], [], [], []
    contact = np.zeros(NP - 1, bool)
    on_floor = np.zeros(NP, bool)
    step_rec = int(round(1 / (REC * DT)))
    n = int(T_END / DT)
    for s in range(n + 1):
        if s % step_rec == 0:
            rec_t.append(s * DT)
            rec_z.append(z.copy())
        gap = z[:-1] - z[1:]
        dv = v[:-1] - v[1:]                     # すき間の広がる速さ
        f = np.where(gap > D, KS * (gap - D), 0.0) + CINT * KS * dv / 1.0 * 0.0
        f = f + np.where(gap > D, 0.002 * dv, 0.0)
        pen = D - gap
        fc = np.where(pen > 0, KC * pen - CC * dv, 0.0)
        fc = np.maximum(fc, 0.0)
        F = np.full(NP, -m * G)
        # ばね（引っぱる）: 上のコイルは下へ、下のコイルは上へ
        F[:-1] -= f
        F[1:] += f
        # 接触（押す）
        F[:-1] += fc
        F[1:] -= fc
        # 床（コイルの下面 = z - D/2）
        pf = D / 2 - z
        ff = np.where(pf > 0, KF * pf - CF * v, 0.0)
        F += np.maximum(ff, 0.0)
        # 接触が始まった瞬間を記録（音用）
        c_now = pen > 0
        new = c_now & ~contact
        if new.any():
            for j in np.nonzero(new)[0]:
                hits.append((s * DT, int(j), float(-dv[j])))
        contact = c_now
        fl = pf > 0
        newf = fl & ~on_floor
        if newf.any():
            for j in np.nonzero(newf)[0]:
                floor_hits.append((s * DT, int(j), float(-v[j])))
        on_floor = fl
        a = F / m
        v += a * DT
        z += v * DT
    return np.array(rec_t), np.array(rec_z), hits, floor_hits


def ball(t):
    """鉄の玉の中心の高さ（床で反発係数 0.3 で跳ねる）"""
    z0, vz, tt = H_BOTTOM, 0.0, 0.0
    e = 0.3
    out = np.empty_like(t)
    events = []
    # 区間ごとに解析的に
    segs = []
    while len(segs) < 8:
        # z0 + vz s - g s^2/2 = RB
        a, b, c = -G / 2, vz, z0 - RB
        s = (-b - np.sqrt(b * b - 4 * a * c)) / (2 * a)
        segs.append((tt, z0, vz, tt + s))
        vimp = vz - G * s
        events.append((tt + s, float(-vimp)))
        tt += s
        z0, vz = RB, -vimp * e
        if vz < 0.05:
            break
    for i, ti in enumerate(t):
        if ti <= 0:
            out[i] = H_BOTTOM
            continue
        for (t0, z0, vz, t1) in segs:
            if ti <= t1:
                s = ti - t0
                out[i] = z0 + vz * s - G * s * s / 2
                break
        else:
            out[i] = RB
    return out, events


if __name__ == "__main__":
    t, Z, hits, fhits = simulate()
    bz, bev = ball(t)
    vb = np.gradient(Z[:, -1], t)
    t_move = float(t[np.argmax(np.abs(vb) > 0.02)])
    t_floor = float(fhits[0][0]) if fhits else None
    print(f"KS={KS:.2f} N/m  top z={Z[0,0]:.3f}  bottom z={Z[0,-1]:.3f}")
    print(f"bottom starts moving at {t_move:.3f}s  (sqrt(2S/g)={np.sqrt(2*STRETCH/G):.3f})")
    print("ball lands", [round(e[0], 3) for e in bev][:3], "slinky floor", t_floor)
    for tt in (0.1, 0.2, 0.3, 0.4, t_move, 0.5, 0.6):
        i = int(tt * REC)
        print(f"t={tt:.3f} top={Z[i,0]:.3f} bottom={Z[i,-1]:.4f} nfront={int(np.sum(np.diff(-Z[i])<D*1.05))}")
    if "--save" in sys.argv:
        np.savez_compressed(ROOT / "data" / "sim.npz", t=t, z=Z, ball=bz)
        json.dump(dict(NP=NP, M=M, D=D, STRETCH=STRETCH, H_BOTTOM=H_BOTTOM, RB=RB, REC=REC, t_move=t_move,
                       t_floor=t_floor, ball_hits=bev, hits=hits, floor_hits=fhits),
                  open(ROOT / "data" / "sim.json", "w"))
        print("saved", len(hits), "hits", len(fhits), "floor hits")
