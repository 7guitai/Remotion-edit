"""レンダリングするフレームの一覧を出す。
動きのあるカット（物理が動く）は全フレーム、カメラだけが動く静止シーンのカットは1フレームおき
（間はオプティカルフローで補間: tools/interpolate.py）。各カットの最終フレームは必ず含める。"""
import json
from pathlib import Path
E = json.load(open(Path(__file__).resolve().parent.parent / "edit.json"))
fps = E["fps"]
out = []
for s in E["shots"]:
    f0 = int(round(s["start"] * fps)) + 1
    f1 = int(round(s["end"] * fps))
    step = 1 if s["sim"] in ("chain", "replay") else 2
    fr = list(range(f0, f1 + 1, step))
    if fr[-1] != f1:
        fr.append(f1)
    out += fr
# 補間の検証用に、静止カット A1 の真のフレームを1枚だけ足す
out.append(2)
print(" ".join(map(str, sorted(set(out)))))
