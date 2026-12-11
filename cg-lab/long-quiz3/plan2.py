"""コミカル版の時間軸 → data/timeline2.json（行の開始/終了、口パク、効果音の時刻）"""
import json, math
from pathlib import Path
import numpy as np, soundfile as sf
ROOT = Path(__file__).resolve().parent
S = json.load(open(ROOT / "script2.json"))
D = json.load(open(ROOT / "audio/voice2/durations.json"))
FPS = 24
t = 0.15
L = []
for i, l in enumerate(S["lines"]):
    nxt = S["lines"][i + 1] if i + 1 < len(S["lines"]) else None
    gap = 0.18
    if any(s.startswith("@end:") for s in l["se"]): gap = 0.7
    if l["pop"]: gap = max(gap, 0.4)
    if nxt and nxt["who"] == "z" and nxt["emo"] == "wink": gap = max(gap, 0.45)   # ボケの前の間
    if nxt and "tsukkomi" in nxt["se"]: gap = 0.12                                # ツッコミは食い気味に
    if nxt and ("shock" in nxt["se"] or "odoroku" in nxt["se"]): gap = max(gap, 0.5)  # 驚きの効果音を声の前に置く
    if nxt and nxt["slide"] and nxt["slide"]["type"] in ("chapter", "title"): gap = 0.9
    x, sr = sf.read(ROOT / f"audio/voice2/{l['id']}.wav"); x = x if x.ndim == 1 else x.mean(1)
    hop = sr // FPS
    rms = np.array([np.sqrt(np.mean(x[k:k + hop] ** 2)) for k in range(0, len(x), hop)])
    mouth = "".join("1" if r > 0.02 else "0" for r in rms)
    L.append({"id": l["id"], "a": round(t, 3), "b": round(t + D[l["id"]], 3), "mouth": mouth})
    t += D[l["id"]] + gap
DURATION = math.ceil((t + 1.2) * 10) / 10
json.dump({"fps": FPS, "duration": DURATION, "nfr": int(round(DURATION * FPS)), "lines": L},
          open(ROOT / "data/timeline2.json", "w"), ensure_ascii=False)
seen = set()
for l, s in zip(L, S["lines"]):
    if s["chapter"] not in seen:
        seen.add(s["chapter"]); print(f"{int(l['a'])//60}:{int(l['a'])%60:02d} {s['chapter']}")
print("duration", DURATION)
