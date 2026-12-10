"""時間軸とボールの動き（無声版）。床から20cmの高さで、重ねたボールを落とす。
1段（バスケットボール）→2段（+テニスボール）→3段（+スーパーボール）→4段（+ピンポン玉）。
床で跳ね返った下のボールが上のボールに順にぶつかり、いちばん上が速くなる（1次元の連続衝突、反発係数つき）。
4段で天井（3.0m）に当たる。そこはスローモーション。Blender・音・Remotion で共有。python3 plan.py で data/timeline.json。"""
import json, math, random
from pathlib import Path
ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
G = 9.8
TABLE_Z = 0.75
CEIL = 3.0
H0 = 0.20                     # 落とす高さ（いちばん下のボールの下面）
E_FLOOR, E_BALL, E_CEIL = 0.85, 0.75, 0.5
# name, 表示名, 質量kg, 半径m
BALLS = [("basket", "バスケットボール", 0.62, 0.12), ("tennis", "テニスボール", 0.058, 0.033),
         ("super", "スーパーボール", 0.012, 0.016), ("pingpong", "ピンポン玉", 0.0027, 0.02)]
LANE_X = [-0.45, -0.15, 0.15, 0.45]
LANE_Y = -0.95
T_DROP = [-0.08, 3.4, 7.4, 12.2]       # シミュレーション時刻で、各段を離す時刻
FALL = math.sqrt(2 * H0 / G)
T_COL = [t + FALL for t in T_DROP]
APPEAR = 0.55                             # 離す何秒前に出てくるか
SLOW = 0.12                               # 4段目の天井まわりのスロー倍率
DT = 1 / 2000


def chain(n):
    """衝突直後の上向き速度（下から順に）"""
    v = math.sqrt(2 * G * H0)
    u = [-v] * n
    u[0] = E_FLOOR * v
    for k in range(1, n):
        m1, m2 = BALLS[k - 1][2], BALLS[k][2]
        a, b = u[k - 1], u[k]
        u[k] = (m1 * a + m2 * b + m1 * E_BALL * (a - b)) / (m1 + m2)
        u[k - 1] = (m1 * a + m2 * b + m2 * E_BALL * (b - a)) / (m1 + m2)
    return u


def stack_z(n):
    """重ねたときの各ボールの中心の高さ（下面が床に触れた瞬間）"""
    z, out = 0.0, []
    for k in range(n):
        r = BALLS[k][3]
        out.append(z + r); z += 2 * r
    return out


def _sim(s):
    """段 s（ボール s+1 個）の各ボールの軌跡。戻り値 traj[k] = list of (x,y,z,rx,ry), events"""
    n = s + 1
    rnd = random.Random(10 + s)
    u = chain(n)
    zc = stack_z(n)
    t0 = T_COL[s]
    t_end = 26.0
    trajs, events = [], []
    for k in range(n):
        r = BALLS[k][3]
        x, y, z = LANE_X[s], LANE_Y, zc[k]
        vz = u[k]
        if k == 0:
            vx = vy = 0.0
        else:
            vx = rnd.uniform(-0.06, 0.06)
            vy = -rnd.uniform(0.18, 0.30) * (1 + 0.3 * k)
        spin = rnd.uniform(-6, 6) if k else 0.0
        ang = 0.0
        out = []
        t = t0
        on_floor = False
        while t <= t_end:
            out.append((x, y, z, ang))
            vz -= G * DT
            x += vx * DT; y += vy * DT; z += vz * DT
            if z - r <= 0 and vz < 0:
                z = r
                if abs(vz) > 0.25:
                    events.append(("floor", t, k, abs(vz)))
                vz = -vz * (E_FLOOR if k == 0 else 0.7)
                vx *= 0.85; vy *= 0.85
                if abs(vz) < 0.15:
                    vz = 0.0; on_floor = True
            if z + r >= CEIL and vz > 0:
                z = CEIL - r
                events.append(("ceil", t, k, vz))
                vz = -vz * E_CEIL
            if on_floor:
                vx *= math.exp(-1.2 * DT); vy *= math.exp(-1.2 * DT)
                ang += math.hypot(vx, vy) / r * DT
            else:
                ang += spin * DT
            t += DT
        trajs.append(out)
    return trajs, events


_C = {}


def sim(s):
    if s not in _C:
        _C[s] = _sim(s)
    return _C[s]


def ball_state(s, k, ts):
    """シミュレーション時刻 ts での段 s・ボール k: (x, y, z, ang, scale) / 見えないなら None"""
    n = s + 1
    if ts < T_DROP[s] - APPEAR:
        return None
    sc = min(1.0, (ts - (T_DROP[s] - APPEAR)) / 0.22)
    sc = 1 - (1 - sc) ** 3 if sc < 1 else 1.0
    zc = stack_z(n)
    if ts < T_COL[s]:
        u = ts - T_DROP[s]
        dz = H0 - (0.5 * G * u * u if u > 0 else 0.0)
        return (LANE_X[s], LANE_Y, zc[k] + dz, 0.0, sc)
    tr = sim(s)[0][k]
    i = min(len(tr) - 1, int((ts - T_COL[s]) / DT))
    x, y, z, a = tr[i]
    return (x, y, z, a, 1.0)


def events(s):
    return sim(s)[1]


def apex(s):
    """いちばん上のボールの最高点（ボールの上端、m）"""
    tr = sim(s)[0][-1]
    r = BALLS[s][3]
    return max(p[2] for p in tr) + r


def t_ceil():
    ev = [e for e in events(3) if e[0] == "ceil"]
    return ev[0][1] if ev else None


# ---- 時間の写像（動画の時刻 tv → シミュレーション時刻 ts）。4段目の天井のところだけスロー
TS_A = t_ceil() - 0.12
TS_B = t_ceil() + 0.22
TV_A = TS_A
TV_B = TV_A + (TS_B - TS_A) / SLOW


def ts_of(tv):
    if tv <= TV_A:
        return tv
    if tv <= TV_B:
        return TS_A + (tv - TV_A) * SLOW
    return TS_B + (tv - TV_B)


def tv_of_ts(ts):
    if ts <= TS_A:
        return ts
    if ts <= TS_B:
        return TV_A + (ts - TS_A) / SLOW
    return TV_B + (ts - TS_B)


DURATION = round(tv_of_ts(TS_B + 4.2), 2)
NFR = int(round(DURATION * FPS))
SHOTS = [("A", 0.0, TV_A), ("B", TV_A, TV_B + 0.4), ("C", TV_B + 0.4, DURATION)]


def export():
    ev = []
    for s in range(4):
        for e in events(s):
            ev.append({"kind": e[0], "tv": tv_of_ts(e[1]), "stage": s, "ball": e[2], "v": e[3]})
    hts = []
    for f in range(NFR + 1):
        ts = ts_of(f / FPS)
        row = []
        for s in range(4):
            st = ball_state(s, s, ts)
            row.append(None if st is None else round(st[2] + BALLS[s][3], 3))
        hts.append(row)
    out = {"fps": FPS, "duration": DURATION, "nfr": NFR, "ceil": CEIL, "h0": H0,
           "t_drop": [tv_of_ts(t) for t in T_DROP], "t_col": [tv_of_ts(t) for t in T_COL],
           "apex": [round(apex(s), 3) for s in range(4)], "t_apex": [tv_of_ts(T_COL[s] + chain(s + 1)[-1] / G) for s in range(4)], "t_ceil": tv_of_ts(t_ceil()),
           "slow": [TV_A, TV_B], "top_h": hts, "events": ev, "shots": SHOTS,
           "balls": [b[1] for b in BALLS]}
    (ROOT / "data").mkdir(exist_ok=True)
    json.dump(out, open(ROOT / "data/timeline.json", "w"), ensure_ascii=False, indent=0)


if __name__ == "__main__":
    export()
    for s in range(4):
        print(s + 1, "段", [round(v, 2) for v in chain(s + 1)], "apex", round(apex(s), 2))
    print("ceil", t_ceil(), "slow", TV_A, TV_B, "dur", DURATION, NFR)
