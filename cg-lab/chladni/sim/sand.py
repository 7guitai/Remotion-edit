"""クラドニ図形の砂のシミュレーション（板は辺 1 の正方形、座標 0〜1）。
板のゆれ: W = [cos(nπx)cos(mπy) + cos(mπx)cos(nπy)]/2（四辺が自由な正方形板の近似モード）。
砂: 毎ステップ、その場所のゆれ |W|·A に応じた強さでランダムにはねる。はねるたびに、ゆれの小さい側へ少しずつずれる。
その結果、ゆれない線（節線）に集まる。Blender の中でも同じコードを動かす（numpy だけを使う）。"""
import numpy as np

def mode_wg(n, m, x, y):
    P = np.pi
    cnx, snx, cmx, smx = np.cos(n*P*x), np.sin(n*P*x), np.cos(m*P*x), np.sin(m*P*x)
    cny, sny, cmy, smy = np.cos(n*P*y), np.sin(n*P*y), np.cos(m*P*y), np.sin(m*P*y)
    w = (cnx*cmy + cmx*cny) / 2
    gx = (-n*P*snx*cmy - m*P*smx*cny) / 2
    gy = (-m*P*cnx*smy - n*P*cmx*sny) / 2
    return w, gx, gy

def field(modes, x, y):
    w = np.zeros_like(x); gx = np.zeros_like(x); gy = np.zeros_like(x); lam = 0.0
    for n, m, k in modes:
        if k > 1e-4:
            a, b, c = mode_wg(n, m, x, y)
            w += k*a; gx += k*b; gy += k*c
            lam += k * 2.0 / np.sqrt(n*n + m*m)   # 模様の細かさ
    return w, gx, gy, lam

class Sand:
    SIG = 0.045      # 最大ゆれのときの 1 ステップのはね幅（模様の細かさ 1 あたり）
    POW = 0.8
    DRIFT = 0.012    # 節線へ向かうずれ
    FLOOR = 0.0006   # 節線上でも少しだけ動く（線の太さを決める）
    SUB = 6          # 1 フレームあたりのステップ数

    def __init__(self, n=60000, seed=1):
        self.rng = np.random.default_rng(seed)
        self.p = self.rng.random((n, 2))
        self.a = np.zeros(n)        # 直前のゆれの強さ（はねる高さに使う）

    def step(self, modes, A):
        x, y = self.p[:, 0], self.p[:, 1]
        w, gx, gy, lam = field(modes, x, y)
        a = A * np.abs(w)
        self.a = a
        if A < 1e-3:
            return
        d = (self.SIG * lam * a**self.POW + self.FLOOR)[:, None] * self.rng.standard_normal(self.p.shape)
        g2 = gx*gx + gy*gy + 0.18 / (lam*lam)
        u = -self.DRIFT * A * w / g2
        mv = np.stack([u*gx, u*gy], 1)
        L = np.sqrt((mv*mv).sum(1))[:, None]; cap = 0.006 * lam
        mv *= np.minimum(1.0, cap / (L + 1e-12))
        self.p += d + mv
        self.p = np.where(self.p < 0, -self.p, self.p)
        self.p = np.where(self.p > 1, 2 - self.p, self.p)
        np.clip(self.p, 0, 1, out=self.p)

    def frame(self, modes, A):
        for _ in range(self.SUB):
            self.step(modes, A)
        return self.p
