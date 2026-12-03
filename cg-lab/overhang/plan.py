"""動画の時間軸と、積み木・鉛筆の動き（物理シミュレーション＋手付けの動き）をまとめたモジュール。

build_scene.py（Blender）と audio/make_audio.py の両方から読む。bpy・numpy に依存しない。
  state(tv)  -> {"blocks": [(loc, quat_wxyz, visible) x 32], "pencil": (tip_loc, visible)}
  events()   -> 効果音のイベント [{t, kind, ...}]
tv は映像の時刻（秒）。積み木は 32 個のオブジェクトを使い回す（Blk_00 が一番下）。
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
SIM1 = json.load(open(ROOT / "data" / "sim_one.json"))
SIMC = json.load(open(ROOT / "data" / "sim_collapse.json"))
L, W, H, TZ = SIM1["L"], SIM1["W"], SIM1["H"], SIM1["TZ"]
NB = 32
NSTACK = 31
HIDDEN = ((0.0, 3.0, -5.0), (1.0, 0.0, 0.0, 0.0), False)
Q0 = (1.0, 0.0, 0.0, 0.0)
SHOTS = {s["id"]: s for s in EDIT["shots"]}


def shot_at(tv):
    for s in EDIT["shots"]:
        if s["start"] <= tv < s["end"]:
            return s
    return EDIT["shots"][-1]


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def harmonic(n, f=1.0):
    """n 段の積み方。上から j 段目（j=1..n）の中心 (x, z)"""
    out = []
    for j in range(1, n + 1):
        x = sum(f * L / (2 * i) for i in range(j, n + 1)) - L / 2
        out.append((x, TZ + H * (n - j) + H / 2))
    return out


STACK = list(reversed(harmonic(NSTACK)))   # STACK[0] が一番下
TOP_X, TOP_Z = STACK[-1]
OVERHANG31 = TOP_X + L / 2


# ---------------------------------------------------------------- シミュレーションの再生
def _qslerp(a, b, u):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0:
        b, d = [-x for x in b], -d
    if d > 0.9995:
        q = [x + (y - x) * u for x, y in zip(a, b)]
    else:
        th = math.acos(d)
        s = math.sin(th)
        q = [(math.sin((1 - u) * th) * x + math.sin(u * th) * y) / s for x, y in zip(a, b)]
    n = math.sqrt(sum(x * x for x in q))
    return tuple(x / n for x in q)


def sim_sample(S, ts, k):
    fr = S["frames"]
    R = S["rec_hz"]
    ts = clamp(ts, 0.0, (len(fr) - 1) / R)
    f = ts * R
    i = int(f)
    a = f - i
    j = min(i + 1, len(fr) - 1)
    p0, p1 = fr[i][k], fr[j][k]
    loc = tuple(p0[c] + (p1[c] - p0[c]) * a for c in range(3))
    return loc, _qslerp(p0[3:], p1[3:], a)


# ---------------------------------------------------------------- 手付けの押し出し（2個・4個）
class Pushes:
    """積み木を鉛筆で順に押す。moves: (開始, 終了, 押す段 k（0=下）, 押す量)。k より上の段も一緒に動く"""

    def __init__(self, n, x0, moves, t_enter, t_exit):
        self.n, self.x0, self.moves = n, x0, moves
        self.t_enter, self.t_exit = t_enter, t_exit

    def xs(self, tv):
        xs = [self.x0] * self.n
        for (t0, t1, k, d) in self.moves:
            u = smooth((tv - t0) / (t1 - t0))
            for j in range(k, self.n):
                xs[j] += d * u
        return xs

    def pencil(self, tv):
        """鉛筆の先端の位置。押している段の後ろの面に触れ、次の段へ移るときは一度引いて下がる"""
        xs = self.xs(tv)
        back = 0.022
        ms = self.moves
        # どの押しに向かっているか
        idx = 0
        for i, (t0, t1, k, d) in enumerate(ms):
            if tv >= t1:
                idx = i + 1
        if idx >= len(ms):
            # 最後の押しのあと、引いて画面の外へ
            t0, t1, k, d = ms[-1]
            u = smooth((tv - t1 - 0.15) / (self.t_exit - t1 - 0.15))
            x = xs[k] - L / 2 - 0.0005 - back * smooth(u * 4) - 0.25 * u * u
            return (x, 0.0, TZ + H * k + H / 2 + 0.03 * u), True
        t0, t1, k, d = ms[idx]
        contact = xs[k] - L / 2 - 0.0005
        z = TZ + H * k + H / 2
        if tv >= t0:
            return (contact, 0.0, z), True
        # 前の押しの終わり（または登場）から、この押しの開始までに移動する
        if idx == 0:
            ts, xs_, zs = self.t_enter, contact - 0.30, z + 0.03
        else:
            pt0, pt1, pk, pd = ms[idx - 1]
            ts, xs_, zs = pt1, xs[pk] - L / 2 - 0.0005, TZ + H * pk + H / 2
        u = clamp((tv - ts) / max(1e-6, t0 - ts))
        if idx == 0:
            e = 1 - (1 - u) ** 3
            return (xs_ + (contact - xs_) * e, 0.0, zs + (z - zs) * e), True
        # 引いて（back）、下がって、また近づく
        a = smooth(u / 0.3) - smooth((u - 0.65) / 0.35)
        x = xs_ + (contact - xs_) * smooth((u - 0.2) / 0.6) - back * a
        return (x, 0.0, zs + (z - zs) * smooth((u - 0.25) / 0.45)), True


def pushes_two():
    s = SHOTS["C_two"]
    m = s["moves"]
    return Pushes(2, -L / 2, [(m[0], m[1], 1, L / 2), (m[2], m[3], 0, L / 4)], s["start"] + 0.05, s["end"])


def pushes_four():
    s = SHOTS["D_four"]
    m = s["moves"]
    return Pushes(4, -L / 2, [(m[0], m[1], 3, L / 2), (m[2], m[3], 2, L / 4), (m[4], m[5], 1, L / 6),
                              (m[6], m[7], 0, L / 8)], s["start"] + 0.05, s["end"])


P2, P4 = pushes_two(), pushes_four()


# ---------------------------------------------------------------- 31段を積む（タイムラプス）
def build_times():
    s = SHOTS["E_build"]
    t0, t1 = s["build"]
    return [t0 + (t1 - t0) * (j / (NSTACK - 1)) ** 0.72 for j in range(NSTACK)]


BUILD_T = build_times()
DROP_T = 0.085   # 積み木が落ちてくる時間
DROP_H = 0.035


# ---------------------------------------------------------------- 32個目
def extra_pose(tv):
    s = SHOTS["H_collapse"]
    t0, t1 = s["lower"]
    sc = SIMC
    x = TOP_X + sc["top_offset"]
    z1 = TOP_Z + H + sc["drop"]
    z0 = z1 + 0.42
    u = clamp((tv - t0) / (t1 - t0))
    e = 1 - (1 - u) ** 3
    return (x, 0.0, z0 + (z1 - z0) * e), Q0, tv >= t0 - 0.2


# ---------------------------------------------------------------- 状態
def state(tv):
    s = shot_at(tv)
    kind = s["kind"]
    blocks = [HIDDEN] * NB
    pencil = ((0.0, 3.0, -5.0), False)
    if kind == "stack":
        for j, (x, z) in enumerate(STACK):
            blocks[j] = ((x, 0.0, z), Q0, True)
    elif kind == "one":
        ts = tv - s["start"]
        loc, q = sim_sample(SIM1, ts, 0)
        blocks[0] = (loc, q, True)
        ploc, _ = sim_sample(SIM1, ts, 1)
        pencil = (ploc, True)
    elif kind in ("two", "four"):
        P = P2 if kind == "two" else P4
        for j, x in enumerate(P.xs(tv)):
            blocks[j] = ((x, 0.0, TZ + H * j + H / 2), Q0, True)
        pencil = P.pencil(tv)
    elif kind == "build":
        for j, (x, z) in enumerate(STACK):
            tj = BUILD_T[j]
            if tv < tj - DROP_T:
                continue
            u = clamp((tv - (tj - DROP_T)) / DROP_T)
            blocks[j] = ((x, 0.0, z + DROP_H * (1 - u * u)), Q0, True)
    elif kind == "collapse":
        ts = tv - s["release"]
        if ts < 0:
            for j, (x, z) in enumerate(STACK):
                blocks[j] = ((x, 0.0, z), Q0, True)
            blocks[NSTACK] = extra_pose(tv)
        else:
            # sim の並び: s01（てっぺん）… s31（一番下）, extra
            for j in range(NSTACK):
                loc, q = sim_sample(SIMC, ts, NSTACK - 1 - j)
                blocks[j] = (loc, q, True)
            loc, q = sim_sample(SIMC, ts, NSTACK)
            blocks[NSTACK] = (loc, q, True)
    return dict(blocks=blocks, pencil=pencil, shot=s["id"])


# ---------------------------------------------------------------- 効果音のイベント
def events():
    ev = []
    # 1個: 鉛筆が触れる・滑る・落ちる
    s = SHOTS["B_one"]
    for e in SIM1["events"]:
        t = s["start"] + e["t"]
        if t >= s["end"]:
            continue
        pair = {e["a"], e["b"]}
        if pair == {"b0", "pencil"}:
            ev.append(dict(t=t, kind="tap", v=max(0.02, e["v"]), size=0.5))
        elif pair == {"world", "b0"} and e["t"] > 0.1:
            z = sim_sample(SIM1, e["t"], 0)[0][2]
            ev.append(dict(t=t, kind="floor" if z < 0.3 else "table", v=e["v"]))
    ks = SIM1["pencil_keys"]
    for (t0, x0), (t1, x1) in zip(ks, ks[1:]):
        if abs(x1 - x0) > 0.01 and x1 > x0 and t0 > 0.3:
            ev.append(dict(t=s["start"] + t0, kind="slide", dur=t1 - t0, n=1))
    # 2個・4個: 押すたびに「コツ」と滑る音
    for P in (P2, P4):
        for (t0, t1, k, d) in P.moves:
            ev.append(dict(t=t0, kind="tap", v=0.05, size=0.6))
            ev.append(dict(t=t0, kind="slide", dur=t1 - t0, n=P.n - k))
    # 積む
    for j, tj in enumerate(BUILD_T):
        ev.append(dict(t=tj, kind="place", v=0.8, j=j))
    # 32個目を置く・崩れる
    s = SHOTS["H_collapse"]
    ev.append(dict(t=s["release"] + 0.01, kind="place", v=0.35, j=31))
    names = SIMC["names"]
    for e in SIMC["events"]:
        t = s["release"] + e["t"]
        if e["t"] < 0.05 or e["v"] < 0.08 or t >= s["end"]:
            continue
        floor = "world" in (e["a"], e["b"])
        z = 0.0
        if floor:
            b = e["b"] if e["a"] == "world" else e["a"]
            z = sim_sample(SIMC, e["t"], names.index(b))[0][2]
        ev.append(dict(t=t, kind="floor" if (floor and z < 0.3) else "clack", v=e["v"]))
    return sorted(ev, key=lambda e: e["t"])


if __name__ == "__main__":
    for tv in (0.5, 6.0, 9.0, 12.0, 20.0, 28.0, 49.5, 52.0):
        st = state(tv)
        vis = [i for i, b in enumerate(st["blocks"]) if b[2]]
        print(tv, st["shot"], "visible", len(vis), "pencil", [round(c, 3) for c in st["pencil"][0]], st["pencil"][1])
    ev = events()
    print(len(ev), "events;", "overhang31 = %.4f L" % (OVERHANG31 / L))
