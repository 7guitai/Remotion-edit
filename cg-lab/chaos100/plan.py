"""時間軸: 動画の時刻 tv → シミュレーションの時刻 ts → 100本の振り子の角度・先端の位置・広がり。
ts < 0 は放す前（留め具で止めてある）。Blender（キーフレーム・光の軌跡）・音・Remotion で共有する。"""
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
AXLE_Z = 1.15
_S = None


def sim():
    global _S
    if _S is None:
        S = json.load(open(ROOT / "data" / "sim.json"))
        A = np.load(ROOT / "data" / "sim.npz")
        S.update(TH=A["theta"].astype(np.float64), SEP=A["sep"].astype(np.float64))
        _S = S
    return _S


def shot_at(tv):
    for s in EDIT["shots"]:
        if s["start"] <= tv < s["end"]:
            return s
    return EDIT["shots"][-1]


def sim_time(tv):
    s = shot_at(tv)
    if s["kind"] == "static":
        return -1.0
    if s["kind"] == "drop":
        return tv - s["release"]
    return s["t0"] + (tv - s["start"]) * s["speed"]


def _idx(ts):
    S = sim()
    x = min(max(ts, 0.0), (S["TH"].shape[1] - 1) / S["rec_hz"]) * S["rec_hz"]
    i = min(int(x), S["TH"].shape[1] - 2)
    return i, x - i


def theta(ts):
    """[n, 2] 腕1・腕2の角度（真下から、正面から見て反時計回り、ラジアン）"""
    i, u = _idx(ts)
    T = sim()["TH"]
    return T[:, i] * (1 - u) + T[:, i + 1] * u


def spread(ts):
    """100本の先端の広がり [m]"""
    i, u = _idx(ts)
    S = sim()["SEP"]
    return float(S[i] * (1 - u) + S[i + 1] * u)


def tip_xz(th):
    S = sim()
    x = S["L1"] * np.sin(th[..., 0]) + S["L2"] * np.sin(th[..., 1])
    z = -S["L1"] * np.cos(th[..., 0]) - S["L2"] * np.cos(th[..., 1])
    return x, z


if __name__ == "__main__":
    for tv in np.arange(0, EDIT["duration"], 1.0):
        ts = sim_time(tv)
        print(f"{tv:5.1f} {shot_at(tv)['id']:9s} ts={ts:6.2f} spread={spread(ts) * 1000:9.3f} mm")
