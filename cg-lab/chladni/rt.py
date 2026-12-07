"""実行時の砂と板（Blender のレンダリング中も、プレビューの図でも使う）。
フレーム f の砂の状態 = フレーム 2〜f で 1 フレームずつ進めたもの（乱数の種が同じなら、どのマシンでも同じ）。"""
import sys, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "sim"))
import plan
from sand import Sand, field

N_GRAIN = 120000
PLATE = 0.30          # 板の一辺 [m]
R = 0.00034           # 砂粒の半径 [m]
HOP = 0.0028          # いちばんゆれる場所ではねる高さ [m]

class Runtime:
    def __init__(self):
        self.sand = Sand(N_GRAIN)
        self.f = 1
        rng = np.random.default_rng(7)
        self.rf = rng.random(N_GRAIN)            # 山の中での高さの位置
        self.hop_rng = np.random.default_rng(11)

    def goto(self, f):
        if f < self.f:
            self.__init__()
        while self.f < f:
            self.f += 1
            st = plan.at((self.f - 1) / plan.FPS)
            self.sand.frame(st["modes"], st["A"])
        return self.f

    def grains(self):
        """→ (N,3) 板の中心を原点とした砂粒の位置 [m]（板の上面 z=0）と、はねている強さ"""
        st = plan.at((self.f - 1) / plan.FPS)
        p = self.sand.p
        # 山の高さ: 2mm 角のマスの粒の数から
        G = 150
        ix = np.minimum((p[:, 0] * G).astype(int), G - 1); iy = np.minimum((p[:, 1] * G).astype(int), G - 1)
        cnt = np.zeros((G, G)); np.add.at(cnt, (ix, iy), 1)
        k = np.array([0.25, 0.5, 0.25])
        for ax in (0, 1):
            cnt = np.apply_along_axis(lambda v: np.convolve(v, k, mode="same"), ax, cnt)
        cap = (PLATE / G) ** 2 / (np.pi * R * R)
        h = 0.55 * 2 * R * np.maximum(0.0, cnt / cap - 0.35)
        z = R + self.rf * h[ix, iy]
        a = np.abs(self.sand.a) if st["A"] > 1e-3 else np.zeros(len(p))
        hop = HOP * np.minimum(1.0, a) ** 1.2 * np.abs(self.hop_rng.standard_normal(len(p)))
        z = z + hop
        # 説明用に板を大きく曲げて見せるとき、砂も板に乗って動く
        if st["deform"] > 0:
            w, _, _, _ = field(st["modes"], p[:, 0], p[:, 1])
            z = z + st["deform"] * st["dphase"] * w
        xyz = np.stack([(p[:, 0] - 0.5) * PLATE, (p[:, 1] - 0.5) * PLATE, z], 1)
        return xyz, a
