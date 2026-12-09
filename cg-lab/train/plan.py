"""時間軸と物理（remotion/src/plan.ts と同じ計算）。python3 plan.py → data/timeline.json（1フレームごと）"""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
S = json.load(open(ROOT / "script.json"))
D = json.load(open(ROOT / "audio/voice/durations.json"))
FPS = EDIT["fps"]
t = EDIT["start"]; L = {}
for l in S["lines"]:
    L[l["id"]] = (t, t + D[l["id"]]); t += D[l["id"]] + EDIT["gaps"][l["id"]]
DURATION = math.ceil((t + 0.4) * 10) / 10
NFR = round(DURATION * FPS)
P = EDIT["physics"]
PERSON = P["person_kgf"]; START = P["mass_t"] * P["start_kgf_per_t"]; RUN = P["mass_t"] * P["run_kgf_per_t"]
M = P["mass_t"] * 1000; g = 9.81
JOIN = [L["n02"][0] + 0.3, L["n05"][0], L["n06"][0]]
LEAVE = [1e9, 1e9, L["n10"][0]]
T_MOVE = L["n07"][0] - 0.25
COUPLER_X, ROPE_Y = 10.7, 1.0
sm = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)
lerp = lambda a, b, u: a + (b - a) * u

def pull(tt):
    if tt < JOIN[0]: return 0.0
    f = 0.0
    for i, a in enumerate(JOIN):
        if tt >= a: f = PERSON * (i + 1) - PERSON * (1 - min(1, (tt - a) / 0.5))
    if tt >= L["n10"][0]: f = PERSON * 3 - PERSON * min(1, (tt - L["n10"][0]) / 0.4)
    return f

DT = 1 / 600
xs = []; x = v = 0.0
for i in range(int(math.ceil(DURATION / DT)) + 2):
    tt = i * DT; xs.append((x, v))
    if tt >= T_MOVE:
        v = max(0.0, v + (pull(tt) - RUN) * g / M * DT); x += v * DT
motion = lambda tt: xs[min(len(xs) - 1, max(0, round(tt / DT)))]

def frame(fr):
    tt = (fr - 1) / FPS
    x, v = motion(tt)
    ppl = []
    for i in range(3):
        fade = min(sm((tt - JOIN[i]) / 0.35), 1 - sm((tt - LEAVE[i]) / 0.5))
        strain = sm((tt - JOIN[i]) / 0.5) * (1 if tt < LEAVE[i] else 0)
        jit = math.sin(tt * 13 + i * 2) * 0.012 * (1 if tt < T_MOVE else 0.4)
        ppl.append({"fade": fade, "x": COUPLER_X + 1.6 + i * 1.3 + x, "lean": 0.12 + strain * 0.32 + jit,
                    "walk": x / 0.55 * math.pi + i})
    k = sm((tt - L["n02"][0]) / 2.5)
    orbit = lerp(0.95, 0.72, k) + math.sin(tt * 0.15) * 0.03
    dist = lerp(26, 12.5, k)
    look = [lerp(4, 12.4, k) + x, 0, lerp(2.2, 1.55, k)]            # Blender 座標（z が上、線路は x、横は y）
    cam = [look[0] + math.sin(orbit) * dist * lerp(0.55, 1.0, k), -math.cos(orbit) * dist, lerp(5.5, 3.2, k)]
    return {"t": round(tt, 4), "x": x, "v": v, "pull": pull(tt), "people": ppl, "cam": cam, "look": look}

if __name__ == "__main__":
    (ROOT / "data").mkdir(exist_ok=True)
    tl = [frame(f) for f in range(1, NFR + 1)]
    json.dump({"fps": FPS, "nfr": NFR, "duration": DURATION, "t_move": T_MOVE, "lines": L, "frames": tl}, open(ROOT / "data/timeline.json", "w"))
    print("frames", NFR, "duration", DURATION, "end x", round(tl[-1]["x"], 2), "m  v", round(tl[-1]["v"] * 3.6, 2), "km/h")
