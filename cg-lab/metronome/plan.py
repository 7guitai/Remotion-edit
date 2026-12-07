"""時間軸: 動画の時刻 tv → 各メトロノームの振れ角、板の位置、そろい度、カチッという音の時刻。
シミュレーション（sim/sync.py → data/sim.json）をそのまま実時間で再生する（tv = sim の時刻 + OFFSET）。
Blender（キーフレームの焼き込み）・音（make_audio.py）・Remotion 用データ（export）で共有する。
"""
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
SHOTS = {s["id"]: s for s in EDIT["shots"]}
OFFSET = EDIT["sim_offset"]
TABLE_Z = 0.75

_sim = None


def sim():
    global _sim
    if _sim is None:
        S = json.load(open(ROOT / "data" / "sim.json"))
        _sim = dict(TH=np.array(S["theta"]), X=np.array(S["x"]), R=np.array(S["R"]), rec=S["rec_hz"],
                    ticks=S["ticks"], n=S["n"])
    return _sim


def _at(arr, tv):
    s = sim()
    x = min(max(tv - OFFSET, 0.0), (len(arr) - 1) / s["rec"]) * s["rec"]
    i = min(int(x), len(arr) - 2)
    u = x - i
    return arr[i] * (1 - u) + arr[i + 1] * u


def theta(tv):
    return _at(sim()["TH"], tv)


def board_x(tv):
    return float(_at(sim()["X"], tv))


def order(tv):
    return float(_at(sim()["R"], tv))


def ticks():
    """[(tv, i, 角速度)]: 振り子が真ん中を通るたびにカチッ"""
    return [(t + OFFSET, i, w) for t, i, w in sim()["ticks"] if t + OFFSET < EDIT["duration"]]


# 並べ方: 8列 × 4行。シミュレーションの番号 i → 盤上の位置（列, 行）
COLS, ROWS = 8, 4
PITCH_X, PITCH_Y = 0.13, 0.135


def slot(i):
    c, r = i % COLS, i // COLS
    return ((c - (COLS - 1) / 2) * PITCH_X, (r - (ROWS - 1) / 2) * PITCH_Y)


def export():
    """Remotion 用: 毎フレームのそろい度"""
    n = int(round(EDIT["duration"] * FPS))
    return [round(order(f / FPS), 4) for f in range(n)]


if __name__ == "__main__":
    print("duration", EDIT["duration"], "ticks", len(ticks()))
    for tv in range(0, int(EDIT["duration"]) + 1, 4):
        print(tv, round(order(tv), 3), round(board_x(tv) * 1000, 2), "mm")
