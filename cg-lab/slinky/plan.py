"""時間軸: 動画の時刻 tv → シミュレーションの時刻 → コイルの高さ・玉の高さ。Blender・音・Remotion で共有する。"""
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
_S = None


def sim():
    global _S
    if _S is None:
        S = json.load(open(ROOT / "data" / "sim.json"))
        A = np.load(ROOT / "data" / "sim.npz")
        S.update(t=A["t"], z=A["z"], ball=A["ball"])
        _S = S
    return _S


def shot_at(tv):
    for s in EDIT["shots"]:
        if s["start"] <= tv < s["end"]:
            return s
    return EDIT["shots"][-1]


def sim_time(tv):
    """動画の時刻 → シミュレーションの時刻（負なら手を離す前）"""
    s = shot_at(tv)
    k = s["kind"]
    if k == "static":
        return -1.0
    if k == "freeze":
        return s["sim"]
    if k == "drop":
        return tv - s["release"]
    return (tv - s["release"]) * s["speed"]


def state(ts):
    """シミュレーションの時刻 → (コイルの高さ [NP], 玉の中心の高さ)"""
    S = sim()
    if ts <= 0:
        return S["z"][0].copy(), float(S["ball"][0])
    x = min(ts * S["REC"], len(S["t"]) - 1.001)
    i = int(x)
    u = x - i
    return S["z"][i] * (1 - u) + S["z"][i + 1] * u, float(S["ball"][i] * (1 - u) + S["ball"][i + 1] * u)


def front(z):
    """「知らせ」の位置: 縮みきったコイルの下端（なければ上端）"""
    D = sim()["D"]
    gaps = z[:-1] - z[1:]
    k = 0
    while k < len(gaps) and gaps[k] < D * 1.25:
        k += 1
    return float(z[k]), k


if __name__ == "__main__":
    for tv in np.arange(0, EDIT["duration"], 1.0):
        ts = sim_time(tv)
        z, b = state(ts)
        print(f"{tv:5.1f} {shot_at(tv)['id']:9s} sim={ts:7.3f} top={z[0]:.3f} bot={z[-1]:.3f} ball={b:.3f} front={front(z)}")
