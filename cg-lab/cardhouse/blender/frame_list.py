"""レンダリングするフレームの一覧。カードが動くカットは全フレーム、
カメラだけが動く静止したカット（still / still_end）は1フレームおき（間は tools/interpolate.py で補間）。"""
import json
from pathlib import Path
E = json.load(open(Path(__file__).resolve().parent.parent / "edit.json"))
fps = E["fps"]
out = []
for s in E["shots"]:
    f0 = int(round(s["start"] * fps)) + 1
    f1 = int(round(s["end"] * fps))
    step = 2 if s["kind"] in ("still", "still_end") else 1
    fr = list(range(f0, f1 + 1, step))
    if fr[-1] != f1:
        fr.append(f1)
    out += fr
print(" ".join(map(str, sorted(set(out)))))
