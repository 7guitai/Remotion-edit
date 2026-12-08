"""時間軸: 動画の時刻 tv → シミュレーションの時刻 ts → 玉の位置。Blender・音・Remotion で共有する。
ts < 0 は最初の玉がスタートの坂（6.4mm 下がる）を転がっているあいだ（ts = -1 で静かに動き出す）。"""
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
RAMP_L = 0.15
RAMP_H = 0.0064
_S = None


def sim():
    global _S
    if _S is None:
        S = json.load(open(ROOT / "data" / "sim.json"))
        A = np.load(ROOT / "data" / "sim.npz")
        S.update(t=A["t"], x=A["x"], z=A["z"])
        _S = S
    return _S


def shot_at(tv):
    for s in EDIT["shots"]:
        if s["start"] <= tv < s["end"]:
            return s
    return EDIT["shots"][-1]


def sim_time(tv):
    s = shot_at(tv)
    k = s["kind"]
    if k == "static":
        return -1.0
    if k == "freeze":
        return s["sim"]
    if k == "drop":
        return tv - s["release"]
    return s["t0"] + (tv - s["start"]) * s["speed"]


def state(ts):
    """(玉の x [17], z [17])（シミュレーションの座標）"""
    S = sim()
    x0, z0 = S["x"][0].copy(), S["z"][0].copy()
    if ts <= -1:
        x0[0] = -RAMP_L
        z0[0] += RAMP_H
        return x0, z0
    if ts < 0:
        u = ts + 1
        x0[0] = -RAMP_L + RAMP_L * u * u
        z0[0] += RAMP_H * (1 - u * u)
        return x0, z0
    f = min(ts * S["REC"], len(S["t"]) - 1.001)
    i = int(f)
    w = f - i
    return S["x"][i] * (1 - w) + S["x"][i + 1] * w, S["z"][i] * (1 - w) + S["z"][i + 1] * w


def active(ts):
    """いま動いている玉の番号と、その速さ [m/s]（水平）と、通りすぎた段の数"""
    S = sim()
    ev = S["events"]
    k = sum(1 for e in ev if e[0] <= ts)
    idx = 0 if k == 0 else 2 * k
    h = 1e-3
    xa, _ = state(ts - h)
    xb, _ = state(ts + h)
    v = (xb[idx] - xa[idx]) / (2 * h)
    if ts <= -1:
        v = 0.0
    return idx, float(v), k


if __name__ == "__main__":
    for tv in np.arange(0, EDIT["duration"], 0.5):
        ts = sim_time(tv)
        i, v, k = active(ts)
        x, z = state(ts)
        print(f"{tv:5.1f} {shot_at(tv)['id']:9s} ts={ts:7.4f} ball{i:2d} x={x[i]:.3f} z={z[i]:.3f} v={v:5.2f} stage={k}")
