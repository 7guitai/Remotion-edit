"""時間軸: ナレーションの長さ → 各行の表示時間 → data/timeline.json（Remotion と音で共有）"""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent
S = json.load(open(ROOT / "script.json"))
D = json.load(open(ROOT / "audio/voice/durations.json"))
FPS = 24
START = 0.6
t = START
L = []
for l in S["lines"]:
    gap = 0.5
    if l["slide"] and l["slide"]["type"] in ("chapter", "title"):
        gap = 0.9
    L.append({"id": l["id"], "a": round(t, 3), "b": round(t + D[l["id"]], 3)})
    t += D[l["id"]] + gap
DURATION = math.ceil((t + 1.0) * 10) / 10
NFR = int(round(DURATION * FPS))
if __name__ == "__main__":
    json.dump({"fps": FPS, "duration": DURATION, "nfr": NFR, "lines": L}, open(ROOT / "data/timeline.json", "w"), ensure_ascii=False, indent=1)
    chap = [(l["a"], s["chapter"]) for l, s in zip(L, S["lines"])]
    seen = set()
    for a, c in chap:
        if c not in seen:
            seen.add(c); print(f"{int(a)//60}:{int(a)%60:02d} {c}")
    print("duration", DURATION, "frames", NFR)
