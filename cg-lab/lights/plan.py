"""キネティック・ライト彫刻（21×21 = 441 個の光る玉・24 秒ループ）の動きと色。すべて式で決める。

各玉は天井からワイヤーで吊られ、高さ h(x, y, t) だけが動く。h は 4 つの模様を時間で切り替えて混ぜたもの:
  0 秒前後: 中心から広がる波紋 → 6 秒: 斜めに進む波 → 12 秒: 回る 2 本腕のらせん → 18 秒: 4 つの源の干渉 → 24 秒: 波紋に戻る
どの模様も周期が 24 秒の約数なので、24 秒後に完全に元に戻る（色もカメラも同じ）。
"""
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
LOOP = EDIT["duration"]
NG = 21
SP = 0.06                       # 玉の間隔
RB = 0.014                      # 玉の半径
CEIL = 2.7                      # 天井（ワイヤーの上端）
H0 = 0.62                       # 平均の高さ
AMP = 0.21                      # 上下の振れ幅
FLOOR = 0.0

_u = np.linspace(-1, 1, NG)
U, V = np.meshgrid(_u, _u, indexing="ij")
X, Y = U * SP * (NG - 1) / 2, V * SP * (NG - 1) / 2
RAD = np.sqrt(U ** 2 + V ** 2)
TH = np.arctan2(V, U)
W1 = 2 * math.pi / LOOP          # ループ 1 周の角速度


def patterns(t):
    w = W1 * 12                  # 2 秒周期で進む
    ripple = np.cos(2 * math.pi * 1.6 * RAD - w * t)
    plane = np.cos(2 * math.pi * 1.1 * (U * 0.8 + V * 0.6) - w * t)
    spiral = np.cos(2 * math.pi * 1.2 * RAD + 2 * TH - W1 * 6 * t)
    srcs = [(0.6, 0.6), (-0.6, 0.6), (-0.6, -0.6), (0.6, -0.6)]
    interf = sum(np.cos(2 * math.pi * 1.3 * np.sqrt((U - a) ** 2 + (V - b) ** 2) - w * t) for a, b in srcs) / 2.2
    # 端を少し抑えて、中央を大きく動かす
    edge = 1 - 0.35 * np.clip(RAD, 0, 1.41) ** 2 / 2
    return [ripple * edge, plane * edge, spiral * edge, interf * edge]


def weights(t):
    """4 つの模様の重み（各 6 秒、つなぎは 1.6 秒かけて混ぜる。24 秒で周期的）"""
    out = []
    for k in range(4):
        c = 6.0 * k                           # 区間の中心（0 秒＝波紋のまん中から始める）
        d = (t - c + LOOP / 2) % LOOP - LOOP / 2
        x = (abs(d) - 3.0 + 0.8) / 1.6         # 中心から 2.2 秒までは 1、そこから 1.6 秒で 0 に
        x = min(1.0, max(0.0, x))
        out.append(1 - x * x * (3 - 2 * x))
    s = sum(out)
    return [o / s for o in out]


def height(t):
    """[NG, NG] 玉の中心の高さ（m）と正規化した値 (-1〜1)"""
    P = patterns(t)
    wt = weights(t)
    n = sum(w * p for w, p in zip(wt, P))
    return H0 + AMP * n, n


def color(t, n):
    """色相: ループで1周するベース + 高さで少しずらす。高い玉ほど明るい"""
    import colorsys
    base = (t / LOOP) % 1.0
    hue = (base + 0.22 * n + 0.30 * RAD) % 1.0
    rgb = np.zeros(n.shape + (3,))
    for i in range(NG):
        for j in range(NG):
            rgb[i, j] = colorsys.hsv_to_rgb(hue[i, j], 0.85, 1.0)
    bright = 0.55 + 0.45 * (n + 1) / 2
    return rgb, bright


if __name__ == "__main__":
    for t in np.arange(0, LOOP + 0.01, 3):
        h, n = height(t)
        print(f"t={t:5.1f} w={[round(x, 2) for x in weights(t)]} h {h.min():.3f}..{h.max():.3f}")
    h0, _ = height(0)
    h1, _ = height(LOOP)
    print("loop err", float(np.abs(h0 - h1).max()))
