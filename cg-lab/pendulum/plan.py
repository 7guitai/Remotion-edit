"""時間軸: 動画の時刻 tv → 3本の振り子の角度、先端の位置、先端どうしのズレ。
シミュレーション（sim/chaos.py → data/sim.json）を実時間で再生する。tv = release で放す。
Blender（キーフレーム・光の軌跡）・音（make_audio.py）・Remotion 用データ（export）で共有する。
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
RELEASE = EDIT["release"]
TABLE_Z = 0.75
AXLE_Z = TABLE_Z + 0.62

_sim = None


def sim():
    global _sim
    if _sim is None:
        S = json.load(open(ROOT / "data" / "sim.json"))
        _sim = dict(TH=np.array(S["theta"]), SEP=np.array(S["sep"]), rec=S["rec_hz"], n=S["n"],
                    L1=S["L1"], L2=S["L2"], delta=S["delta_deg"])
    return _sim


def _idx(tv):
    s = sim()
    x = min(max(tv - RELEASE, 0.0), (s["TH"].shape[1] - 1) / s["rec"]) * s["rec"]
    i = min(int(x), s["TH"].shape[1] - 2)
    return i, x - i


def theta(tv):
    """[n, 2]: 腕1・腕2の角度（真下から、正面から見て反時計回り、ラジアン）"""
    i, u = _idx(tv)
    T = sim()["TH"]
    return T[:, i] * (1 - u) + T[:, i + 1] * u


def sep(tv):
    """先端どうしのズレの最大 [m]"""
    i, u = _idx(tv)
    S = sim()["SEP"]
    return float(S[i] * (1 - u) + S[i + 1] * u)


def tip_xz(th):
    s = sim()
    x = s["L1"] * np.sin(th[..., 0]) + s["L2"] * np.sin(th[..., 1])
    z = -s["L1"] * np.cos(th[..., 0]) - s["L2"] * np.cos(th[..., 1])
    return x, z


def omega(tv, dt=1 / 240):
    return (theta(tv + dt) - theta(tv - dt)) / (2 * dt)


def export():
    """Remotion 用: 毎フレームの先端のズレ [mm]"""
    n = int(round(EDIT["duration"] * FPS))
    return [float(f"{sep(f / FPS) * 1000:.4g}") for f in range(n)]


if __name__ == "__main__":
    for tv in np.arange(0, EDIT["duration"] + 0.01, 2):
        print(round(tv, 1), f"{sep(tv) * 1000:.4g} mm", np.round(np.degrees(theta(tv)[1]), 1))
