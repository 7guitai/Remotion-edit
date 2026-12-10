"""時間軸: ナレーションの長さ → 回し始め・立ち上がり・止めて離す時刻・ショット。
Blender（build_scene）・音（make_audio）・Remotion（data/timeline.json）で共有する。python3 plan.py で書き出し。"""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
S = json.load(open(ROOT / "script.json"))
D = json.load(open(ROOT / "audio/voice/durations.json"))
FPS = EDIT["fps"]
TABLE_Z = 0.75
t = EDIT["start"]; L = {}
for l in S["lines"]:
    L[l["id"]] = (round(t, 3), round(t + D[l["id"]], 3)); t += D[l["id"]] + EDIT["gaps"][l["id"]]
DURATION = math.ceil((t + 0.3) * 10) / 10
EDIT["duration"] = DURATION
NFR = int(round(DURATION * FPS))

EGG_H, EGG_D = 0.057, 0.043
BOILED_X, RAW_X = -0.07, 0.07
TAU = 2 * math.pi

T_SPIN = L["n03"][1] + 0.15
RAW_W0, RAW_TAU = 2.2 * TAU, 0.9        # rad/s, s
BOIL_W0, BOIL_TAU = 2.8 * TAU, 25.0
T_RISE = L["n06"][0] - 1.0
RISE_D = 0.9
T_RESPIN = L["n09"][0] + 0.1
RESPIN_W0, RESPIN_TAU = 1.6 * TAU, 2.0
T_STOP = L["n09"][1] - 0.75
STOP_D = 0.45
T_GO = T_STOP + STOP_D
GO_W, GO_TAU = 0.55 * TAU, 1.6


def raw_angle(tv):
    """生卵の回転角（rad）"""
    if tv < T_SPIN:
        return 0.0
    if tv < T_RESPIN:
        return RAW_W0 * RAW_TAU * (1 - math.exp(-(tv - T_SPIN) / RAW_TAU))
    a0 = RAW_W0 * RAW_TAU
    if tv < T_STOP:
        return a0 + RESPIN_W0 * RESPIN_TAU * (1 - math.exp(-(tv - T_RESPIN) / RESPIN_TAU))
    a1 = a0 + RESPIN_W0 * RESPIN_TAU * (1 - math.exp(-(T_STOP - T_RESPIN) / RESPIN_TAU))
    if tv < T_GO:
        return a1
    u = tv - T_GO
    # ω = GO_W (1 - e^{-u/0.12}) e^{-u/GO_TAU} を数値積分
    n = max(1, int(u / 0.005)); h = u / n; s = 0.0
    for k in range(n):
        x = (k + 0.5) * h
        s += GO_W * (1 - math.exp(-x / 0.12)) * math.exp(-x / GO_TAU) * h
    return a1 + s


def raw_speed(tv, dt=1 / 48):
    return (raw_angle(tv + dt) - raw_angle(tv - dt)) / (2 * dt)


def boil_angle(tv):
    if tv < T_SPIN:
        return 0.0
    u = tv - T_SPIN
    a = BOIL_W0 * BOIL_TAU * (1 - math.exp(-u / BOIL_TAU))
    # 立ち上がると細い軸のまわりになって速く見える（角運動量）
    r = rise(tv)
    return a + 0.6 * BOIL_W0 * max(0.0, tv - T_RISE) * r


def rise(tv):
    u = (tv - T_RISE) / RISE_D
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


SHOTS = [
    ("A_hook", 0.0, L["n02"][0]),
    ("B_intro", L["n02"][0], L["n03"][0]),
    ("C_spin", L["n03"][0], L["n05"][1] + 0.2),
    ("D_rise", L["n05"][1] + 0.2, L["n06"][1] + 0.6),
    ("E_explain", L["n06"][1] + 0.6, L["n09"][0]),
    ("F_trick", L["n09"][0], L["n10"][1] + 0.3),
    ("G_end", L["n10"][1] + 0.3, DURATION),
]


def export():
    out = {"fps": FPS, "duration": DURATION, "nfr": NFR, "lines": L, "t_spin": T_SPIN, "t_rise": T_RISE,
           "t_respin": T_RESPIN, "t_stop": T_STOP, "t_go": T_GO, "shots": SHOTS}
    (ROOT / "data").mkdir(exist_ok=True)
    json.dump(out, open(ROOT / "data/timeline.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    export()
    print("duration", DURATION, "frames", NFR, "spin", round(T_SPIN, 2), "rise", round(T_RISE, 2), "stop", round(T_STOP, 2))
    for s in SHOTS: print(s[0], round(s[1], 2), round(s[2], 2))
    for tv in (T_SPIN + 1, T_SPIN + 3, T_RESPIN - 0.1, T_STOP + 0.2, T_GO + 0.5, T_GO + 2):
        print(round(tv, 2), "raw rev/s", round(raw_speed(tv) / TAU, 2))
