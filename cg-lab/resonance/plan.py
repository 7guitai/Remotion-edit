"""時間軸と、グラスの揺れのモデル。Blender・音・Remotion で共有する。

- 揺れの大きさ A（割れる限界 = 1）:
  - たたいたとき: 0.25 から指数で減る（見やすさのため 0.6 秒）。
  - 400Hz: 共振からずれているので、同じ 100dB でも 520Hz のときの約1/245 → ほとんど 0。
  - 520Hz: 音の大きさ（dB）を 7 秒で 78 → 104dB に上げる。揺れは音圧に比例し、0.37 秒の遅れでついていく（Q≈600）。
- 画面の揺れ: ストロボで見たように、1.6Hz でゆっくりゆがむ（20倍に拡大）。
- 割れたあと: 破片は Bullet の計算（data/shards.npy、240Hz）を、カットごとの時刻 ts で引く。
"""
import json
import math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
F0 = EDIT["f0"]
Q = 600.0
TAU = Q / (math.pi * F0)
TBREAK = EDIT["break"]


def shot_at(tv):
    for s in EDIT["shots"]:
        if s["start"] <= tv < s["end"]:
            return s
    return EDIT["shots"][-1]


def broken_time(tv):
    """割れてからの時刻 ts（割れる前は負。'rest' は十分あと）"""
    s = shot_at(tv)
    k = s.get("kind")
    if k == "drop":
        return tv - s["release"]
    if k == "slow":
        return s["t0"] + (tv - s["start"]) * s["speed"]
    if k == "rest":
        return 99.0
    return tv - TBREAK


def volume_db(tv):
    """スピーカーの音の大きさ [dB]（鳴っていないとき None）と周波数"""
    w, m = EDIT["wrong"], EDIT["match"]
    if w["from"] <= tv < w["to"]:
        e = min(1, (tv - w["from"]) / 0.3) * min(1, (w["to"] - tv) / 0.2)
        return 100.0 if e > 0.5 else 60 + 40 * e, w["hz"]
    if m["from"] <= tv < TBREAK + 0.15:
        u = min(1.0, (tv - m["from"]) / (TBREAK - m["from"]))
        u = u * u * (3 - 2 * u) * 0.7 + 0.3 * u
        return m["db0"] + (m["db1"] - m["db0"]) * u, m["hz"]
    return None, None


def amplitude(tv):
    """揺れの大きさ（割れる限界 = 1）。割れたあとは 0"""
    if tv >= TBREAK and shot_at(tv).get("kind") in ("drop", "rest"):
        return 0.0
    a = 0.0
    t_tap = EDIT["tap"]
    if tv >= t_tap:
        a += 0.25 * math.exp(-(tv - t_tap) / 0.6)
    w = EDIT["wrong"]
    if w["from"] <= tv < w["to"] + 0.5:
        a += 0.0026 * min(1, (tv - w["from"]) / 0.4) * (1 if tv < w["to"] else math.exp(-(tv - w["to"]) / 0.15))
    m = EDIT["match"]
    if tv >= m["from"]:
        # 音圧に比例する目標へ、TAU の遅れでついていく（数値で積分）
        steps = int((min(tv, TBREAK) - m["from"]) * 200) + 1
        x = 0.0
        for i in range(steps):
            t = m["from"] + i / 200
            db, _ = volume_db(t)
            target = 10 ** ((db - m["db1"]) / 20) if db else 0.0
            x += (target - x) * (1 / 200) / TAU
        a += x / 0.92
    return min(a, 1.05)


def glass_amp(tv):
    """そのフレームで見せる揺れ（スローのカットは、割れる直前の時刻の揺れ）"""
    s = shot_at(tv)
    if s.get("kind") == "slow":
        ts = broken_time(tv)
        return amplitude(TBREAK + ts) if ts < 0 else 0.0
    return amplitude(tv)


def glass_time(tv):
    """ストロボ・スピーカーの時刻（スローのカットは割れる直前の時刻）"""
    s = shot_at(tv)
    if s.get("kind") == "slow":
        return TBREAK + broken_time(tv)
    return tv


def strobe(tv):
    """ストロボで見たゆがみの向き（-1〜1）"""
    return math.cos(2 * math.pi * EDIT["strobe_hz"] * tv)


if __name__ == "__main__":
    for tv in np.arange(0, 26, 0.5):
        db, hz = volume_db(tv)
        print(f"{tv:5.1f} {shot_at(tv)['id']:8s} A={amplitude(tv):.3f} db={db} hz={hz} ts={broken_time(tv):.2f}")
