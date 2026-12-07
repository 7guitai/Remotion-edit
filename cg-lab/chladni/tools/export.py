"""Remotion と音のためのデータ → data/timeline.json
毎フレーム: hz（音の高さ）、vol（音の大きさ）、act（砂がどれだけはねているか。シミュレーションから）"""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan, rt
R = rt.Runtime()
out = []
for f in range(1, plan.NF + 1):
    R.goto(f)
    st = plan.at((f - 1) / plan.FPS)
    a = R.sand.a if st["A"] > 1e-3 else np.zeros(1)
    out.append(dict(hz=round(st["hz"], 1), vol=round(st["vol"], 3), act=round(float(np.mean(np.minimum(a, 1) ** 1.2)), 4),
                    dk=round(st["dk"], 3)))
json.dump(out, open(ROOT / "data" / "timeline.json", "w"))
print("frames", len(out), "act max", max(o["act"] for o in out))
