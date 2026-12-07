"""ゴルトンボード（くぎの並んだ板に玉を落とす）を MuJoCo で計算して data/sim.json に書き出す。

  python3 sim/board.py [--save] [--quick]

板は x が横、z が上、y が奥行き（前のガラスと奥の板の間は玉1個ぶん＋すき間）。
上のじょうごに鉄の玉 NB 個をためておき、ゲートを開けると首から1列に流れ落ちる。
その前に赤い玉を3個、1個ずつ落とす（どこに落ちるかは毎回違う）。
"""
import json
import math
import sys
import time
from pathlib import Path

import mujoco
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

R = 0.0025              # 玉の半径（鉄、直径 5mm）
NB = 500                # 黒い（鉄の）玉の数
P = 0.010               # くぎの間隔（横）＝ 受け皿（ビン）の幅
V = P * math.sqrt(3) / 2
RP = 0.0015             # くぎの半径
NR = 18                 # くぎの段数
NBIN = 21               # ビンの数（中心 x = k*P、k = -10..10）
HB = 0.30               # ビンの仕切りの高さ
Z_LAST = HB + 0.012     # いちばん下のくぎの段
Z_FIRST = Z_LAST + (NR - 1) * V
Z_NECK = Z_FIRST + 0.022      # じょうごの首（出口）
NECK = 0.0055           # 首の半幅（かき混ぜ棒で詰まりを防ぐ）
FUN_H = 0.085           # じょうごの高さ
HOP_W = 0.21            # ためておく所の幅
HOP_H = 0.20
WALL_X = (NBIN / 2) * P
GAP_Y = 0.0004
YW = R + GAP_Y          # 前後の壁の内側
FPS_REC = 120
REDS = [(4.0, 0.002), (6.2, -0.002), (8.4, -0.001)]   # 赤い玉: (動画の時刻, 首での x のずれ) → ビン +2, -2, +1
GATE_OPEN = 11.6        # 動画の時刻: ゲートを開ける
T_END = 48.0
STIR_Z, STIR_R = 0.008, 0.0012   # 首の上で左右に小さくゆれる棒（玉のアーチを崩して詰まりを防ぐ）
STIR_A, STIR_HZ = 0.0025, 6.0


def peg_xs(r):
    """r 段目（上から）のくぎの x。偶数段は整数位置、奇数段は半分ずれた位置"""
    off = 0.0 if (NR - 1 - r) % 2 == 1 else 0.5
    off = 0.5 if r % 2 == 1 else 0.0
    xs = []
    k = -12
    while k <= 12:
        x = (k + off) * P
        if abs(x) < WALL_X - RP - 0.0005:
            xs.append(x)
        k += 1
    return xs


def stir_x(tv):
    return STIR_A * math.sin(2 * math.pi * STIR_HZ * tv) if tv >= GATE_OPEN else 0.0


def peg_z(r):
    return Z_FIRST - r * V


def build_xml():
    g = []
    # 前のガラスと奥の板（ふた）
    H_ALL = Z_NECK + FUN_H + HOP_H + 0.02
    g.append(f'<geom name="glass" type="box" size="0.2 0.002 {H_ALL/2}" pos="0 {-YW-0.002} {H_ALL/2}" class="wall"/>')
    g.append(f'<geom name="back" type="box" size="0.2 0.002 {H_ALL/2}" pos="0 {YW+0.002} {H_ALL/2}" class="wall"/>')
    # 床と左右の壁（ビンの外側）
    g.append(f'<geom name="floor" type="box" size="0.2 0.01 0.005" pos="0 0 -0.005" class="wall"/>')
    for s in (-1, 1):
        g.append(f'<geom type="box" size="0.002 0.01 {(Z_FIRST + 0.01)/2}" pos="{s*(WALL_X+0.002)} 0 {(Z_FIRST+0.01)/2}" class="wall"/>')
    # ビンの仕切り（k+0.5）
    for k in range(-10, 10):
        x = (k + 0.5) * P
        g.append(f'<geom type="box" size="0.0006 0.01 {HB/2}" pos="{x} 0 {HB/2}" class="wall"/>')
    # くぎ（y 方向の円柱）
    for r in range(NR):
        for x in peg_xs(r):
            g.append(f'<geom type="cylinder" size="{RP} 0.006" pos="{x} 0 {peg_z(r)}" euler="90 0 0" class="peg"/>')
    # じょうご: 首から斜めに広がる2枚の板
    x1, z1 = HOP_W / 2, Z_NECK + FUN_H
    for s in (-1, 1):
        dx, dz = x1 - NECK, FUN_H
        L = math.hypot(dx, dz)
        ang = math.degrees(math.atan2(dz, dx))
        cx, cz = s * (NECK + dx / 2), Z_NECK + dz / 2
        # 板の内側の面が首と上端を結ぶ線になるように、厚みぶん外へ
        nx, nz = s * math.sin(math.radians(ang)), -math.cos(math.radians(ang))
        t = 0.002
        g.append(f'<geom type="box" size="{L/2 + 0.002} 0.01 {t}" pos="{cx + nx*t*0 + s*t*math.sin(math.radians(ang))} 0 {cz - t*math.cos(math.radians(ang))}" '
                 f'euler="0 {-s*ang} 0" class="wall"/>')
        g.append(f'<geom type="box" size="0.002 0.01 {HOP_H/2}" pos="{s*(x1+0.002)} 0 {z1 + HOP_H/2}" class="wall"/>')
    # 首の短い筒
    for s in (-1, 1):
        g.append(f'<geom type="box" size="0.002 0.01 0.006" pos="{s*(NECK+0.002)} 0 {Z_NECK-0.006}" class="wall"/>')
    bodies = []
    rng = np.random.default_rng(7)
    # 鉄の玉をためておく所に格子状に並べる（少しずらす）
    pos = []
    row = 0
    z = Z_NECK + 0.012
    while len(pos) < NB:
        # じょうごの中ではその高さの幅に収まる分だけ
        half = NECK + (z - Z_NECK) / FUN_H * (HOP_W / 2 - NECK) if z < Z_NECK + FUN_H else HOP_W / 2
        half -= R + 0.0015
        n = int(2 * half / (2 * R + 0.0006))
        for i in range(n):
            if len(pos) >= NB:
                break
            x = -half + (i + 0.5) * (2 * half / n) + (R * 0.5 if row % 2 else 0)
            if abs(x) <= half:
                pos.append((x + rng.uniform(-2e-4, 2e-4), z))
        z += 2 * R * 0.98
        row += 1
    for i, (x, z) in enumerate(pos):
        bodies.append(f'<body name="b{i}" pos="{x} 0 {z}"><freejoint/><geom class="ball"/></body>')
    for j in range(len(REDS)):
        bodies.append(f'<body name="red{j}" pos="{0.5 + j*0.02} 0 -1"><freejoint/><geom class="ball"/></body>')
    gate = (f'<body name="gate" mocap="true" pos="0 0 {Z_NECK + 0.001}">'
            f'<geom type="box" size="0.012 0.01 0.001" class="wall"/></body>'
            f'<body name="stir" mocap="true" pos="0 0 {Z_NECK + STIR_Z}">'
            f'<geom type="cylinder" size="{STIR_R} 0.006" euler="90 0 0" class="wall"/></body>')
    xml = f"""
<mujoco>
  <option timestep="0.0004" gravity="0 0 -9.81" integrator="implicitfast" solver="PGS" iterations="20">
    <flag energy="disable"/>
  </option>
  <size memory="400M"/>
  <default>
    <geom solref="0.0025 0.45" solimp="0.95 0.99 0.0002" friction="0.25 0.002 0.0002" condim="3"/>
    <default class="wall"><geom contype="1" conaffinity="1" rgba="0.5 0.5 0.6 0.2"/></default>
    <default class="peg"><geom contype="1" conaffinity="1" rgba="0.8 0.7 0.3 1"/></default>
    <default class="ball"><geom type="sphere" size="{R}" density="7850" contype="1" conaffinity="1"/></default>
  </default>
  <worldbody>
    {''.join(g)}
    {gate}
    {''.join(bodies)}
  </worldbody>
</mujoco>"""
    return xml, len(pos)


def run(save=False, quick=False):
    xml, nb = build_xml()
    m = mujoco.MjModel.from_xml_string(xml)
    d = mujoco.MjData(m)
    names = [f"b{i}" for i in range(nb)] + [f"red{j}" for j in range(len(REDS))]
    bid = [m.body(n).id for n in names]
    qadr = [m.jnt_qposadr[m.body_jntadr[b]] for b in bid]
    dadr = [m.jnt_dofadr[m.body_jntadr[b]] for b in bid]
    peg_geoms = set(i for i in range(m.ngeom) if m.geom_type[i] == mujoco.mjtGeom.mjGEOM_CYLINDER)
    ball_geom = {m.body_geomadr[b]: k for k, b in enumerate(bid)}
    red_idx = [nb + j for j in range(len(REDS))]

    def park_reds(t_video):
        for j, (tr, dx) in enumerate(REDS):
            if t_video < tr:
                a = qadr[red_idx[j]]
                d.qpos[a:a + 3] = (0.3 + 0.02 * j, 0, -0.5)
                d.qpos[a + 3:a + 7] = (1, 0, 0, 0)
                d.qvel[dadr[red_idx[j]]:dadr[red_idx[j]] + 6] = 0

    def drop_red(j):
        tr, dx = REDS[j]
        a = qadr[red_idx[j]]
        d.qpos[a:a + 3] = (dx, 0, Z_NECK - 0.004)
        d.qvel[dadr[red_idx[j]]:dadr[red_idx[j]] + 6] = 0
        d.qvel[dadr[red_idx[j]] + 2] = -0.25

    # 落ち着かせる（記録しない）
    t0 = time.time()
    for _ in range(int(1.5 / m.opt.timestep)):
        park_reds(-1)
        mujoco.mj_step(m, d)
    print("settled", round(time.time() - t0, 1), "s", flush=True)

    t_end = 20.0 if quick else T_END
    nrec = int(t_end * FPS_REC) + 1
    traj = np.zeros((nrec, len(bid), 3), np.float32)
    rot = np.zeros((nrec, len(bid), 4), np.float32)
    hits = []
    prev = set()
    steps_per = int(round(1 / FPS_REC / m.opt.timestep))
    dropped = [False] * len(REDS)
    t0 = time.time()
    for f in range(nrec):
        tv = f / FPS_REC
        for j, (tr, _) in enumerate(REDS):
            if not dropped[j] and tv >= tr:
                drop_red(j)
                dropped[j] = True
        d.mocap_pos[0][0] = min(0.03, max(0.0, (tv - GATE_OPEN) / 0.15 * 0.03))
        d.mocap_pos[1][0] = stir_x(tv)
        for k, a in enumerate(qadr):
            traj[f, k] = d.qpos[a:a + 3]
            rot[f, k] = d.qpos[a + 3:a + 7]
        for _ in range(steps_per):
            park_reds(tv)
            mujoco.mj_step(m, d)
            cur = set()
            for c in d.contact[:d.ncon]:
                g1, g2 = c.geom1, c.geom2
                if g1 in peg_geoms and g2 in ball_geom:
                    g1, g2 = g2, g1
                if g1 in ball_geom and g2 in peg_geoms:
                    key = (g1, g2)
                    cur.add(key)
                    if key not in prev:
                        k = ball_geom[g1]
                        v = np.linalg.norm(d.qvel[dadr[k]:dadr[k] + 3])
                        if v > 0.15:
                            hits.append((round(d.time, 4), round(float(c.pos[0]), 4), round(float(c.pos[2]), 4), round(float(v), 3), int(k >= nb)))
            prev = cur
        if f % (FPS_REC * 2) == 0:
            below = int(np.sum(traj[f, :, 2] < HB))
            print(f"t={tv:.1f} wall={time.time()-t0:.0f}s in_bins={below} hits={len(hits)}", flush=True)
    # 時刻を動画の時刻にそろえる（settle の 1.5 秒を引く）
    hits = [(round(t - 1.5, 4), x, z, v, red) for t, x, z, v, red in hits]
    final = traj[-1]
    k = np.round(final[:, 0] / P).astype(int)
    inb = final[:, 2] < HB
    counts = [int(np.sum((k == b) & inb)) for b in range(-10, 11)]
    print("counts", counts, "sum", sum(counts))
    print("reds bins", [int(k[i]) for i in red_idx])
    xs = final[inb, 0]
    print("mean bins", round(float(xs.mean() / P), 3), "sd bins", round(float(xs.std() / P), 3), "binomial sd", round(math.sqrt(NR) / 2, 3))
    if save:
        np.savez_compressed(ROOT / "data" / "traj.npz", pos=traj, rot=rot)
        json.dump(dict(fps=FPS_REC, n=len(bid), nb=nb, reds=red_idx, R=R, P=P, V=V, RP=RP, NR=NR, NBIN=NBIN, HB=HB,
                       Z_FIRST=Z_FIRST, Z_LAST=Z_LAST, Z_NECK=Z_NECK, NECK=NECK, FUN_H=FUN_H, HOP_W=HOP_W, HOP_H=HOP_H,
                       YW=YW, gate_open=GATE_OPEN, red_times=[r[0] for r in REDS], counts=counts,
                       pegs=[[x, peg_z(r)] for r in range(NR) for x in peg_xs(r)], hits=hits),
                  open(ROOT / "data" / "sim.json", "w"))
        print("saved")


if __name__ == "__main__":
    run(save="--save" in sys.argv, quick="--quick" in sys.argv)
