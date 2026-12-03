"""レンダリングするフレームの一覧を出す。
ビー玉が動くカットは全フレーム、カメラだけが動く最後のカット（still）は1フレームおき
（間はオプティカルフローで補間: tools/interpolate.py）。各カットの最終フレームは必ず含める。"""
import json
from pathlib import Path
E = json.load(open(Path(__file__).resolve().parent.parent / "edit.json"))
fps = E["fps"]
out = []
for s in E["shots"]:
    f0 = int(round(s["start"] * fps)) + 1
    f1 = int(round(s["end"] * fps))
    step = 2 if s["kind"] == "still" else 1
    fr = list(range(f0, f1 + 1, step))
    if fr[-1] != f1:
        fr.append(f1)
    out += fr
print(" ".join(map(str, sorted(set(out)))))
