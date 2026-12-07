"""時間軸: 動画の時刻 tv → どの場面か・シミュレーション時刻 τ・星の位置。
Blender（キーフレーム・光の軌跡）・音・Remotion 用データ（export）で共有する。
three-body（pyth）は、星どうしが近づいて速くなる所ほどゆっくり再生する（画面上の速さが上がりすぎないように）。"""
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
YEAR = 2 * np.pi          # G=1・太陽質量・AU の単位で、1年 = 2π
_S = {}


def sim(name):
    if name not in _S:
        d = json.load(open(ROOT / "data" / f"{name}.json"))
        _S[name] = dict(m=np.array(d["m"]), rec=d["rec"], P=np.array(d["p"]), V=np.array(d["v"]))
    return _S[name]


def scene_at(tv):
    for k in ("two", "pyth", "eight"):
        if EDIT[k]["from"] <= tv < EDIT[k]["to"]:
            return k
    return "eight"


# ---- pyth の再生速度: 動画の秒 / τ = A·(1 + vmax/VC)
VC = 2.2
_warp = None


def _pyth_warp():
    global _warp
    if _warp is None:
        s = sim("pyth")
        vmax = np.linalg.norm(s["V"], axis=2).max(1)
        tau = np.arange(len(vmax)) / s["rec"]
        w = 1 + vmax / VC
        cum = np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2 / s["rec"])])
        p = EDIT["pyth"]
        k = int(round(p["eject_tau"] * s["rec"]))
        A = (p["eject_v"] - p["release"]) / cum[k]
        _warp = (tau, p["release"] + A * cum, k)
    return _warp


def tau_of(tv):
    sc = scene_at(tv)
    e = EDIT[sc]
    if sc == "pyth":
        if tv <= e["release"]:
            return 0.0
        tau, vt, k = _pyth_warp()
        if tv <= vt[k]:
            return float(np.interp(tv, vt, tau))
        return float(tau[k] + (tv - vt[k]) * e["post_rate"])
    return e["tau0"] + (tv - e["from"]) * e["rate"]


def state(name, tau):
    """位置 [n,2]・速度 [n,2]（線形補間）"""
    s = sim(name)
    x = min(max(tau, 0.0), (len(s["P"]) - 1) / s["rec"]) * s["rec"]
    i = min(int(x), len(s["P"]) - 2)
    u = x - i
    return s["P"][i] * (1 - u) + s["P"][i + 1] * u, s["V"][i] * (1 - u) + s["V"][i + 1] * u


def at(tv):
    sc = scene_at(tv)
    t = tau_of(tv)
    p, v = state(sc, t)
    return sc, t, p, v


def speed(tv):
    """再生速度（τ / 動画の秒）"""
    return (tau_of(tv + 1 / 96) - tau_of(tv - 1 / 96)) * 48


def export():
    n = int(round(EDIT["duration"] * FPS))
    out = []
    for f in range(n):
        tv = f / FPS
        sc, t, p, v = at(tv)
        out.append(dict(sc=sc, years=round(t / YEAR, 4), rate=round(speed(tv) / YEAR, 4)))
    return out


if __name__ == "__main__":
    for tv in np.arange(0, EDIT["duration"], 1.0):
        sc, t, p, v = at(tv)
        print(f"{tv:5.1f} {sc:5s} tau {t:7.3f} rate {speed(tv):6.3f} vmax {np.linalg.norm(v, axis=1).max():6.2f}")
