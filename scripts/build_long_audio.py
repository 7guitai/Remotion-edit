"""ロング用：public/voice/<id>/NNN.wav をタイミングどおりに1本の narration.wav にまとめ、timing.json を書く。
timeline.ts の LEAD_IN=1.0 / GAP=0.45 / TAIL=4.0 と同じ規則。
使い方: python3 scripts/build_long_audio.py <id>
"""
import json, sys, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEAD_IN, GAP, TAIL = 1.0, 0.45, 4.0
eid = sys.argv[1]
ep = json.loads((ROOT / "src" / "math-long" / f"{eid}.json").read_text(encoding="utf-8"))
vdir = ROOT / "public" / "voice" / eid
starts, durs, chunks = [], [], []
rate = None
t = LEAD_IN
for i, line in enumerate(ep["slides"]):
    with wave.open(str(vdir / f"{i:03d}.wav")) as w:
        rate = rate or w.getframerate()
        assert w.getframerate() == rate and w.getnchannels() == 1 and w.getsampwidth() == 2
        frames = w.readframes(w.getnframes())
        d = w.getnframes() / rate
    starts.append(round(t, 4)); durs.append(round(d, 4)); chunks.append((t, frames))
    t += d + line.get("pause", GAP)
total = t + TAIL
buf = bytearray(int(total * rate) * 2)
for st, fr in chunks:
    o = int(st * rate) * 2
    buf[o:o + len(fr)] = fr
with wave.open(str(vdir / "narration.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(bytes(buf))
(vdir / "timing.json").write_text(json.dumps({"starts": starts, "durs": durs, "total": round(total, 3)}))
print(f"{len(starts)} lines, {total/60:.1f} min")
