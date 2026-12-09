"""Remotion と音のためのデータ → data/overlay.json
- frames: 毎フレームの板の高さ・3本のコロの重心の高さ [cm]、コロの回る速さ、円・ルーローの回った量、ドリルの回る速さ
- 画面の座標（真上からの正投影カメラ）: 作図の頂点、定規の内側の線、正方形の穴"""
import json, math, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan

W = plan.W
fr = []
prev = None
for f in range(1, plan.NF + 1):
    t = (f - 1) / plan.FPS
    bx, rs, phi = plan.rollers_at(t)
    (ccx, _), (rcx, rcz, _) = plan.race_at(t)
    _, _, dang = plan.drill_at(t)
    _, _, cang = plan.caliper_at(t)
    cur = dict(phi=phi, ccx=ccx, rcx=rcx, dang=dang, cang=cang)
    sp = {k: 0.0 for k in cur} if prev is None else {k: (cur[k] - prev[k]) * plan.FPS for k in cur}
    prev = cur
    fr.append(dict(board=round(W * 100, 3), c=[round(z * 100, 3) for _, z, _ in rs],
                   roll=round(abs(sp["phi"]), 4), race_c=round(abs(sp["ccx"]), 4), race_r=round(abs(sp["rcx"]), 4),
                   race_h=round(rcz * 100, 3), drill=round(abs(sp["dang"]), 4), cal=round(abs(sp["cang"]), 4),
                   dist_c=round(ccx * 100, 2), dist_r=round(rcx * 100, 2), cal_deg=round(math.degrees(cang), 1)))

# 作図（D）: 定規の間で回し終えた向き
_, y, ang = plan.caliper_at(plan.E["caliper"]["spin"][1] + 1)
V = [plan.rot(v[None], ang)[0] for v in plan.verts()]
cx, cy = plan.RIG_C
verts = [plan.to_px("D_build", cx + v[0], cy + y + v[1]) for v in V]
cent = plan.to_px("D_build", cx, cy + y)
rad = W * 1920 / plan.ORTHO["D_build"][2]
ruler_C = [plan.to_px("C_width", cx, cy + s * W / 2)[1] for s in (1, -1)]
ruler_D = [plan.to_px("D_build", cx, cy + s * W / 2)[1] for s in (1, -1)]
fx, fy = plan.RIG_F
sq = [plan.to_px("F_drill", fx + sx * W / 2, fy + sy * W / 2) for sx, sy in ((-1, 1), (1, -1))]
out = dict(frames=fr, build=dict(verts=verts, center=cent, r=rad, ruler=ruler_D), caliper=dict(ruler=ruler_C, x=plan.to_px("C_width", cx, 0)[0],
           half=W / 2 * 1920 / plan.ORTHO["C_width"][2]), drill=dict(square=sq), W_cm=W * 100, perimeter_cm=round(math.pi * W * 100, 1))
json.dump(out, open(ROOT / "data" / "overlay.json", "w"))
cs = np.array([o["c"] for o in fr])
print("frames", len(fr), "center h range", cs.min(), cs.max(), "verts", [tuple(round(a) for a in v) for v in verts], "ruler", ruler_C)
