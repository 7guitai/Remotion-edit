"""レンダリングの各フレームの直前に呼ぶ: 砂のシミュレーション（rt.py）を進め、砂粒の位置と板の曲がりを書き込む。
リポジトリの中でも、持ち出し用 bundle（bundle/rt/ に rt.py・plan.py・edit.json・sim/）でも動く。"""
import sys
from pathlib import Path
import numpy as np
import bpy

HERE = Path(__file__).resolve().parent
for d in (HERE / "rt", HERE.parent):
    if (d / "rt.py").exists():
        sys.path.insert(0, str(d))
        break
import rt     # noqa: E402
import plan   # noqa: E402
from sand import field  # noqa: E402

_R = None
_base = None


def update(sc, f):
    global _R, _base
    if _R is None:
        _R = rt.Runtime()
    _R.goto(f)
    st = plan.at((f - 1) / plan.FPS)
    xyz, a = _R.grains()
    # ナットのまわりの粒は外へ
    rr = np.hypot(xyz[:, 0], xyz[:, 1])
    k = rr < 0.0095
    if k.any():
        s = 0.0095 / np.maximum(rr[k], 1e-6)
        xyz[k, 0] *= s
        xyz[k, 1] *= s
    me = bpy.data.objects["Sand"].data
    me.vertices.foreach_set("co", xyz.astype(np.float32).ravel())
    me.update()
    # 板
    pm = bpy.data.objects["Plate"].data
    nv = len(pm.vertices)
    if _base is None:
        co = np.empty(nv * 3, np.float32)
        pm.vertices.foreach_get("co", co)
        _base = co.reshape(-1, 3).copy()
    u = _base[:, 0] / rt.PLATE + 0.5
    v = _base[:, 1] / rt.PLATE + 0.5
    w, _, _, _ = field(st["modes"], u, v)
    co = _base.copy()
    co[:, 2] = st["deform"] * st["dphase"] * w
    pm.vertices.foreach_set("co", co.ravel())
    pm.attributes["w"].data.foreach_set("value", w.astype(np.float32))
    pm.update()
    # 中心の軸・ナットも板の中心といっしょに動かす
    wc, _, _, _ = field(st["modes"], np.array([0.5]), np.array([0.5]))
    dz = float(st["deform"] * st["dphase"] * wc[0])
    for name in ("Washer", "Nut", "BoltTip", "Rod"):
        o = bpy.data.objects[name]
        if "z0" not in o:
            o["z0"] = o.location.z
        o.location.z = o["z0"] + dz
