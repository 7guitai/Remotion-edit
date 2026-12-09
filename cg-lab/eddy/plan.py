"""時間軸: 動画の時刻 tv → 3本のパイプの磁石の高さ。Blender・音・Remotion で共有する。
磁石の高さは「パイプの上 = 0」の z（磁石の下端、下が負）。"""
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
KINDS = ("acrylic", "alu", "copper")
_S = None


def sim():
    global _S
    if _S is None:
        S = json.load(open(ROOT / "data" / "sim.json"))
        for k in KINDS:
            S[k + "_z"] = np.array(S[k + "_z"])
        _S = S
    return _S


def shot_at(tv):
    for s in EDIT["shots"]:
        if s["start"] <= tv < s["end"]:
            return s
    return EDIT["shots"][-1]


def ts_of(tv, kind):
    """その磁石の落ち始めからの時刻（None は台の上、inf は落ちきった）"""
    s = shot_at(tv)
    st = s["pipes"][kind]
    if st[0] == "top":
        return None
    if st[0] == "rest":
        return float("inf")
    if st[0] == "drop":
        return max(tv - st[1], -1.0) if tv >= st[1] else None
    return st[1] + (tv - s["start"]) * st[2]          # slow: [t0, speed]


def mag_z(tv, kind):
    S = sim()
    ts = ts_of(tv, kind)
    zs = S[kind + "_z"]
    if ts is None:
        return float(zs[0])
    if ts == float("inf"):
        return float(zs[-1])
    x = min(ts * S["REC"], len(zs) - 1.001)
    i = int(x)
    u = x - i
    return float(zs[i] * (1 - u) + zs[i + 1] * u)


def speed(tv, kind, h=1 / 240):
    return (mag_z(tv + h, kind) - mag_z(tv - h, kind)) / (2 * h)


if __name__ == "__main__":
    for tv in np.arange(0, EDIT["duration"], 1.0):
        print(f"{tv:5.1f} {shot_at(tv)['id']:10s}", " ".join(f"{k}={mag_z(tv, k):7.3f}" for k in KINDS))
