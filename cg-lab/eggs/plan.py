"""時間軸: ナレーションの長さ → 本を置く時刻・割れる時刻・ショット。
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
# 本が板（または下の本）に着く時刻
LAND = []
LAND += [L["n03"][0] + 2.2]                                   # 1冊目
LAND += spread(4, L["n03"][1] + 0.1, L["n04"][0] + 0.5)       # 2-5
LAND += spread(5, L["n04"][1] + 0.1, L["n05"][0] + 0.3)       # 6-10
LAND += spread(5, L["n05"][1] + 0.1, L["n06"][1] + 2.2)       # 11-15
LAND += spread(3, L["n06"][1] + 2.3, L["n07"][0] + 0.4)       # 16-18
LAND += [L["n08"][1] + 0.25]                                  # 19
T_CRACK = LAND[-1] + 0.12
DROP = 0.55  # 上から下ろすのにかかる時間

BOOK = (0.26, 0.19, 0.034)
EGG_H, EGG_D = 0.057, 0.043
CUP_T = 0.004
BOARD_T = 0.012
BOARD_Z = TABLE_Z + CUP_T + EGG_H        # 板の下面
STACK_Z0 = BOARD_Z + BOARD_T              # 1冊目の下面
EGGS = [(-0.10, -0.065), (0.10, -0.065), (-0.10, 0.065), (0.10, 0.065)]

def books_at(tv):
    return sum(1 for a in LAND if tv >= a)

SHOTS = [
    ("A_hook", 0.0, L["n02"][0]),
    ("B_eggs", L["n02"][0], L["n03"][0] + 1.0),
    ("C_stack", L["n03"][0] + 1.0, L["n07"][1] + 0.4),
    ("D_crack", L["n07"][1] + 0.4, T_CRACK + 2.2),
    ("E_explain", T_CRACK + 2.2, L["n10"][1] + 0.3),
    ("F_end", L["n10"][1] + 0.3, DURATION),
]

def export():
    out = {"fps": FPS, "duration": DURATION, "nfr": NFR, "lines": L, "land": LAND, "t_crack": T_CRACK,
           "book_kg": EDIT["physics"]["book_kg"], "shots": SHOTS}
    (ROOT / "data").mkdir(exist_ok=True)
    json.dump(out, open(ROOT / "data/timeline.json", "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    export()
    print("duration", DURATION, "frames", NFR, "crack", round(T_CRACK, 2), "books", len(LAND))
    for s in SHOTS: print(s[0], round(s[1], 2), round(s[2], 2))
