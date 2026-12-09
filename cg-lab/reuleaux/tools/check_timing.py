"""ナレーションの長さ（audio/voice/durations.json）と edit.json の時刻を突き合わせ、重なりや場面からのはみ出しを表示する"""
import json
from pathlib import Path
R = Path(__file__).resolve().parent.parent
E = json.load(open(R / "edit.json"))
D = json.load(open(R / "audio/voice/durations.json"))
nar = E["narration"]
ok = True
for i, n in enumerate(nar):
    end = n["at"] + D[n["id"]]
    nxt = nar[i + 1]["at"] if i + 1 < len(nar) else E["duration"] - 0.6
    gap = nxt - end
    flag = "" if gap >= 0.25 else "  <-- 重なる/近すぎる"
    ok &= gap >= 0.25
    print(f"{n['id']} {n['at']:5.1f} → {end:5.2f}  next {nxt:5.1f}  gap {gap:+.2f}{flag}")
print("OK" if ok else "NG: edit.json の narration の時刻を直す")
