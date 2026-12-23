"""ビー玉が1秒ごとに2倍に増えたら、何秒でコップからあふれる？（無声版）
0秒 1個 → 1秒 2個 → … → 7秒 128個（あふれる）→ 8秒 256個。
コップ 内径6.8cm・高さ11cm（約400ml）、ビー玉 直径16mm。すき間を入れて約100個でいっぱい。
6秒（64個）ではまだ半分ちょっと、その1秒後にあふれる。
剛体の動きは sim/sim_rb.py（bpy）で計算 → data/sim.npz。python3 plan.py で data/timeline.json。"""
import json, math, random
from pathlib import Path
ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
TABLE_Z = 0.75
SFPS = 48
SIM_T = 12.2
GL_RI, GL_W, GL_H, GL_B = 0.034, 0.003, 0.115, 0.006
MR = 0.008
TRAY = (0.40, 0.30, 0.008, 0.012, 0.032)   # お盆: 幅, 奥行, 底の厚み, ふちの厚み, ふちの高さ
SPAWN_Z = 0.30          # 机から（画面の上の外）
SEC = list(range(9))    # 0〜8秒
T_OFF = 0.20            # 映像0秒 = シミュ0.20秒（1個目はもう落ちている）
SLOWS = [(6.95, 7.85, 0.30), (8.05, 8.65, 0.5)]   # シミュ時間 [a, b], 速さ
T_OVER = 7.0
T_ANS_SIM = 7.85


def count_at(k):
    return 1 if k == 0 else 2 ** (k - 1)


def total_at(k):
    return 2 ** k


def spawns():
    """[(時刻, x, y, z)] 机の上面からの高さ z"""
    rnd = random.Random(5)
    pts = [(0.0, 0.0)] + [(0.0178 * math.cos(a * math.pi / 3 + 0.3), 0.0178 * math.sin(a * math.pi / 3 + 0.3)) for a in range(6)] + [(0.0178 * math.sqrt(3) * math.cos(a * math.pi / 3 + 0.3 + math.pi / 6), 0.0178 * math.sqrt(3) * math.sin(a * math.pi / 3 + 0.3 + math.pi / 6)) for a in range(6)]
    out = []
    for k in SEC:
        c = count_at(k)
        for i in range(c):
            layer, j = divmod(i, len(pts))
            x, y = pts[(j + layer * 3) % len(pts)]
            x += rnd.uniform(-0.0006, 0.0006)
            y += rnd.uniform(-0.0006, 0.0006)
            z = SPAWN_Z + layer * 0.0185 + rnd.uniform(0, 0.002)
            if c == 1:
                x, y = 0.003, -0.002
            out.append((float(k), x, y, z))
    return out


def sim_of_video(t):
    """映像時間 → シミュ時間"""
    s = T_OFF
    left = t
    for a, b, r in SLOWS:
        if s < a:
            d = min(left, a - s)
            s += d
            left -= d
        if left <= 0:
            return s
        if s < b:
            d = min(left * r, b - s)
            s += d
            left -= d / r
        if left <= 0:
            return s
    return s + left


def video_of_sim(s):
    lo, hi = 0.0, 30.0
    for _ in range(60):
        m = (lo + hi) / 2
        if sim_of_video(m) < s:
            lo = m
        else:
            hi = m
    return hi


DURATION = round(video_of_sim(SIM_T - 0.05), 3)
NFR = int(DURATION * FPS)
T_ANS = video_of_sim(T_ANS_SIM)
SHOTS = [("A", 0.0, video_of_sim(6.9)), ("B", video_of_sim(6.9), video_of_sim(8.75)), ("C", video_of_sim(8.75), DURATION)]


def export():
    secs = [dict(k=k, n=total_at(k), add=count_at(k), t=video_of_sim(k) if k > 0 else 0.0) for k in SEC]
    out = {"fps": FPS, "duration": DURATION, "nfr": NFR, "t_ans": T_ANS, "secs": secs, "shots": SHOTS,
           "t_over": video_of_sim(T_OVER + 0.45),
           "slow": [[video_of_sim(a), video_of_sim(b)] for a, b, r in SLOWS if r < 0.45]}
    (ROOT / "data").mkdir(exist_ok=True)
    json.dump(out, open(ROOT / "data/timeline.json", "w"), ensure_ascii=False, indent=1)
    return out


if __name__ == "__main__":
    o = export()
    for s in o["secs"]:
        print(s)
    print("dur", DURATION, "nfr", NFR, "t_ans", round(T_ANS, 2), "shots", [(a, round(b, 2), round(c, 2)) for a, b, c in SHOTS],
          "glass vol ml", round(math.pi * GL_RI ** 2 * (GL_H - GL_B) * 1e6), "cap≈", round(math.pi * GL_RI ** 2 * (GL_H - GL_B) * 0.6 / (4 / 3 * math.pi * MR ** 3)))
