"""時間軸: ナレーションの長さ → 10円玉を入れる時刻・本が動く時刻・ショット。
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


def spread(n, a, b):
    return [a + (b - a) * (i + 0.5) / n for i in range(n)]


# 1回目（本をそのまま机に置く）: 10円玉がカップに入る時刻
COIN1 = [L["n03"][0] + 0.9]
COIN1 += spread(9, L["n03"][0] + 1.3, L["n04"][0] + 0.15)        # 2-10
COIN1 += spread(20, L["n04"][1] + 0.05, L["n05"][0] + 0.15)      # 11-30
COIN1 += spread(20, L["n05"][1] + 0.05, L["n06"][0] + 0.1)       # 31-50
COIN1 += spread(19, L["n06"][1] + 0.05, L["n07"][0] + 0.3)       # 51-69
COIN1 += [L["n07"][1] + 0.45]                                    # 70
T_SLIDE = COIN1[-1] + 0.06
SLIDE_T, SLIDE_D = 0.55, 0.15   # 0.15m 動いてカップが下の木箱に着く
T_RESET = L["n08"][1] + 0.25    # 台車の場面へ
# 2回目（車輪つきの台）
COIN2 = spread(3, L["n09"][1] - 0.5, L["n09"][1] + 1.1) + [L["n09"][1] + 1.75]
T_ROLL = COIN2[-1] + 0.06
ROLL_A = 0.17                    # m/s^2（4枚 18g で約1kg を引く）
ROLL_T = math.sqrt(2 * SLIDE_D / ROLL_A)
FALL = 0.24                      # 10円玉が落ちる時間

COIN_G = EDIT["physics"]["coin_g"]
BOOK = (0.26, 0.19, 0.034)
BOOK_X0 = 0.50                   # 本の中心 x（机の右端は x=0.85）
EDGE_X = 0.85
PULLEY_R = 0.016
PULLEY_X = EDGE_X + 0.012
STR_Z = TABLE_Z + 0.017          # 糸の高さ
PULLEY_Z = STR_Z - PULLEY_R
HANG_X = PULLEY_X + PULLEY_R
CUP_H, CUP_R0, CUP_R1 = 0.09, 0.026, 0.036
HB = 0.05                        # つり手の高さ
CUP_Z0 = PULLEY_Z - 0.08 - HB - CUP_H   # カップの底（始め）
CRATE_Z = CUP_Z0 - SLIDE_D       # 下の木箱の上面
CART_H = 0.03                    # 台車の上面（車輪こみ）


def coins_in(tv):
    """(場面, カップの中の枚数)"""
    if tv < T_RESET:
        return 1, sum(1 for a in COIN1 if tv >= a)
    return 2, sum(1 for a in COIN2 if tv >= a)


def disp(tv):
    """本（または台車）の動いた距離"""
    if tv < T_RESET:
        u = tv - T_SLIDE
        if u <= 0: return 0.0
        return min(SLIDE_D, SLIDE_D * (u / SLIDE_T) ** 2)
    u = tv - T_ROLL
    if u <= 0: return 0.0
    if u < ROLL_T: return 0.5 * ROLL_A * u * u
    v = ROLL_A * ROLL_T; w = u - ROLL_T; k = 6.5   # カップが床に着いたあとは少し転がって止まる
    return SLIDE_D + v / k * (1 - math.exp(-k * w))


SHOTS = [
    ("A_hook", 0.0, L["n02"][0]),
    ("B_setup", L["n02"][0], L["n03"][0] + 0.4),
    ("C_cup", L["n03"][0] + 0.4, L["n05"][0]),
    ("C2_wait", L["n05"][0], L["n07"][0]),
    ("D_slide", L["n07"][0], T_RESET),
    ("E_cart", T_RESET, L["n10"][1] + 0.3),
    ("F_wheel", L["n10"][1] + 0.3, L["n11"][1] + 0.3),
    ("G_end", L["n11"][1] + 0.3, DURATION),
]


def export():
    out = {"fps": FPS, "duration": DURATION, "nfr": NFR, "lines": L, "coin1": COIN1, "coin2": COIN2,
           "t_slide": T_SLIDE, "t_reset": T_RESET, "t_roll": T_ROLL, "roll_t": ROLL_T, "slide_t": SLIDE_T,
           "coin_g": COIN_G, "book_kg": EDIT["physics"]["book_kg"], "shots": SHOTS}
    (ROOT / "data").mkdir(exist_ok=True)
    json.dump(out, open(ROOT / "data/timeline.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    export()
    print("duration", DURATION, "frames", NFR, "slide", round(T_SLIDE, 2), "reset", round(T_RESET, 2), "roll", round(T_ROLL, 2), round(ROLL_T, 2))
    for s in SHOTS: print(s[0], round(s[1], 2), round(s[2], 2))
