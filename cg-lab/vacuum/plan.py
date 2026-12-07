"""時間軸: 動画の時刻 tv → 2本の筒（空気あり air／空気なし vac）それぞれのシミュレーションの時刻 → 玉・羽の位置。
Blender・音・Remotion で共有する。"""
import json
import math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
LANDED = 3.9
_S = None


def sim():
    global _S
    if _S is None:
        S = json.load(open(ROOT / "data" / "sim.json"))
        A = np.load(ROOT / "data" / "sim.npz")
        S.update({k: A[k] for k in A.files})
        _S = S
    return _S


def shot_at(tv):
    for s in EDIT["shots"]:
        if s["start"] <= tv < s["end"]:
            return s
    return EDIT["shots"][-1]


def sim_time(tv, tube):
    """動画の時刻 → その筒のシミュレーションの時刻（負なら手を離す前）"""
    s = shot_at(tv)
    k = s[tube]
    if k == "static":
        return -1.0
    if k == "landed":
        return LANDED
    if k == "freeze":
        return s["sim"]
    if k == "drop":
        return tv - s["release"]
    return (tv - s["release"]) * s["speed"]


def _interp(arr, ts):
    S = sim()
    if ts <= 0:
        return arr[0].copy() if np.ndim(arr[0]) else float(arr[0])
    x = min(ts * S["REC"], len(arr) - 1.001)
    i = int(x)
    u = x - i
    return arr[i] * (1 - u) + arr[i + 1] * u


def state(ts, tube):
    """(玉の中心の高さ, 羽 [x, y, z, yaw, 傾きの軸の向き, 傾き])"""
    S = sim()
    b = S["ball_air"] if tube == "air" else S["ball_vac"]
    f = S["feather_air"] if tube == "air" else S["feather_vac"]
    return float(_interp(b, ts)), np.array(_interp(f, ts))


def door_angle(ts):
    """扉の開き [rad]: 0〜DOOR_OPEN 秒で 0 → 100°（はじめが速い）"""
    if ts <= 0:
        return 0.0
    u = min(1.0, ts / sim()["DOOR_OPEN"])
    return math.radians(100) * (1 - (1 - u) ** 2)


def pressure(tv):
    """空気なしの筒の中の気圧 [hPa]（ポンプで抜く前は 1013）"""
    p = EDIT["pump"]
    if tv < p["start"]:
        return p["p0"]
    return p["floor"] + (p["p0"] - p["floor"]) * math.exp(-(tv - p["start"]) / p["tau"])


if __name__ == "__main__":
    for tv in np.arange(0, EDIT["duration"], 0.5):
        out = []
        for tube in ("air", "vac"):
            ts = sim_time(tv, tube)
            zb, fz = state(ts, tube)
            out.append(f"{tube} ts={ts:6.3f} ball={zb:.3f} feather={fz[2]:.3f}")
        print(f"{tv:5.1f} {shot_at(tv)['id']:7s}", " | ".join(out), f"p={pressure(tv):.2f}")
