"""時間軸: 動画の時刻 → カット・スプーンの回転・人形の目とスプーンの距離。Blender・音・Remotion で共有する。"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))


def smoother(u):
    u = max(0.0, min(1.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def shot_at(tv):
    for s in EDIT["shots"]:
        if s["start"] <= tv < s["end"]:
            return s
    return EDIT["shots"][-1]


def spin(tv):
    """スプーンの回転角 [度]（0: 内側が人形を向く、180: 裏側）"""
    a = 0.0
    for s in EDIT["spins"]:
        if tv >= s["end"]:
            a = s["to"]
        elif tv > s["start"]:
            u = smoother((tv - s["start"]) / (s["end"] - s["start"]))
            a = a + (s["to"] - a) * u
            break
        else:
            break
    return a


def eye_dist(tv):
    """人形の目とスプーンの中心の距離 [m]"""
    k = EDIT["approach"]["keys"]
    if tv <= k[0][0]:
        return k[0][1]
    for (t0, d0), (t1, d1) in zip(k, k[1:]):
        if tv <= t1:
            u = (tv - t0) / (t1 - t0)
            # 区間ごとに ease（最初はゆっくり出て、最後はゆっくり止まる）
            if t0 == k[0][0]:
                u = 0.55 * u * u + 0.45 * u
            elif t1 == k[-1][0]:
                u = 1 - (1 - u) ** 2
            # 距離は対数で補間（近づくほどゆっくり）
            return math.exp(math.log(d0) + (math.log(d1) - math.log(d0)) * u)
    return k[-1][1]
