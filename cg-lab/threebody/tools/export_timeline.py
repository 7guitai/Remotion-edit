"""Remotion 用: 毎フレームの場面と経過年数 → data/timeline.json"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan
d = plan.export()
json.dump(dict(sc=[x["sc"] for x in d], years=[x["years"] for x in d]), open(R / "data/timeline.json", "w"))
print("frames", len(d), "years at end of pyth", [x["years"] for x in d][int(48.3 * 24) - 1])
