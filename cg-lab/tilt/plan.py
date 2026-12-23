"""時間軸と物の動き（無声版）。机の上の板を手前の端を支点にだんだん傾ける。
板の上に 氷・スマホ・木の積み木・消しゴム。静止摩擦の角度を超えたものから順にすべり落ちる。
すべっている間の加速度 a = g(sinθ − μk cosθ)。Blender・音・Remotion で共有。python3 plan.py で data/timeline.json。"""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
TABLE_Z = 0.75
G = 9.8
# 板: 支点（低い端）は x=HINGE_X、板は -x 側へのびる
HINGE_X = 0.24
BOARD_L, BOARD_W, BOARD_T = 0.47, 0.34, 0.016
HINGE_Z = TABLE_Z + 0.022          # 支点の軸の高さ（板の下面）
POST_X = HINGE_X - 0.36            # 横棒が上下する柱の位置
STOP_T = 0.018                     # 低い端の止め板の厚み
D0 = 0.30                          # 物を置く位置（支点からの距離）
# name, 表示名, すべり出す角度(°), 動摩擦 μk, 長さ(板に沿う), 幅, 高さ, レーン y
ITEMS = [
    ("ice",    "氷",       3.0,  0.03, 0.040, 0.040, 0.036, 0.122),
    ("phone",  "スマホ",   16.0, 0.22, 0.146, 0.071, 0.008, 0.043),
    ("wood",   "積み木",   24.0, 0.38, 0.050, 0.040, 0.030, -0.045),
    ("eraser", "消しゴム", 37.0, 0.66, 0.055, 0.023, 0.012, -0.118),
]
# 板の角度のキー（秒, 度）。最初から上がっている。最後は37°の手前でじりじり
KEYS = [(0.0, 0.0), (1.2, 4.0), (5.2, 16.6), (9.8, 24.6), (13.8, 32.0), (16.0, 35.4), (18.0, 37.2), (21.5, 38.0)]
DURATION = 21.5
NFR = int(round(DURATION * FPS))


def theta_deg(t):
    """区分ごとにエルミート補間（キーの間をなめらかに）"""
    if t <= KEYS[0][0]:
        return KEYS[0][1]
    if t >= KEYS[-1][0]:
        return KEYS[-1][1]
    n = len(KEYS)
    sl = []
    for k in range(n):
        if k == 0:
            m = (KEYS[1][1] - KEYS[0][1]) / (KEYS[1][0] - KEYS[0][0])
        elif k == n - 1:
            m = 0.0
        else:
            m0 = (KEYS[k][1] - KEYS[k - 1][1]) / (KEYS[k][0] - KEYS[k - 1][0])
            m1 = (KEYS[k + 1][1] - KEYS[k][1]) / (KEYS[k + 1][0] - KEYS[k][0])
            m = 0.0 if m0 * m1 <= 0 else 2 / (1 / m0 + 1 / m1)
        sl.append(m)
    for k in range(n - 1):
        (t0, a0), (t1, a1) = KEYS[k], KEYS[k + 1]
        if t0 <= t <= t1:
            h = t1 - t0; u = (t - t0) / h
            h00 = 2 * u**3 - 3 * u**2 + 1; h10 = u**3 - 2 * u**2 + u
            h01 = -2 * u**3 + 3 * u**2; h11 = u**3 - u**2
            return h00 * a0 + h10 * h * sl[k] + h01 * a1 + h11 * h * sl[k + 1]


def theta(t):
    return math.radians(theta_deg(t))


def t_release(i):
    th = ITEMS[i][2]
    t = 0.0
    while t < DURATION:
        if theta_deg(t) >= th:
            return t
        t += 1 / 960
    return None


def _sim(i):
    """支点からの距離 d(t) を 1/960 秒刻みで積分。止めに当たったら小さく跳ねて止まる"""
    name, _, _, mu, ln, *_ = ITEMS[i]
    dstop = STOP_T + ln / 2 + 0.002
    tr = t_release(i)
    out = []
    d, v = D0, 0.0
    t = 0.0; dt = 1 / 960
    hit = None
    while t <= DURATION + 1e-6:
        if tr is not None and t >= tr and hit is None:
            th = theta(t)
            a = G * (math.sin(th) - mu * math.cos(th))
            a = max(a, 0.6 if t - tr < 0.3 else 0.0)   # すべり出しの一押し
            v += a * dt
            d -= v * dt
            if d <= dstop:
                d = dstop; hit = (t, v)
        elif hit is not None:
            u = t - hit[0]
            d = dstop + 0.006 * min(1, hit[1] / 1.2) * math.exp(-u * 12) * abs(math.sin(u * 26))
        out.append(d)
        t += dt
    return out, hit


_CACHE = {}


def dist(i, t):
    if i not in _CACHE:
        _CACHE[i] = _sim(i)
    arr = _CACHE[i][0]
    k = min(len(arr) - 1, max(0, int(round(t * 960))))
    return arr[k]


def t_hit(i):
    if i not in _CACHE:
        _CACHE[i] = _sim(i)
    h = _CACHE[i][1]
    return (h[0], h[1]) if h else (None, None)


T_ANS = 18.6
SHOTS = [("A", 0.0, DURATION)]


def export():
    out = {"fps": FPS, "duration": DURATION, "nfr": NFR,
           "items": [{"name": it[1], "deg": it[2], "t_rel": t_release(i), "t_hit": t_hit(i)[0]} for i, it in enumerate(ITEMS)],
           "theta": [round(theta_deg(f / FPS), 3) for f in range(NFR + 1)], "t_ans": T_ANS, "shots": SHOTS}
    (ROOT / "data").mkdir(exist_ok=True)
    json.dump(out, open(ROOT / "data/timeline.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    export()
    for i, it in enumerate(ITEMS):
        print(it[0], "release", round(t_release(i) or -1, 2), "hit", t_hit(i))
    print([round(theta_deg(t), 1) for t in range(0, 22)])
