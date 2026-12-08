"""Remotion 用データ: 毎フレームのシミュレーションの時刻と、100本の先端の広がり [mm] → data/overlay.json"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan  # noqa: E402
ts = [plan.sim_time(f / plan.FPS) for f in range(plan.NFR)]
out = dict(ts=[round(t, 4) for t in ts], spread=[float(f"{plan.spread(t) * 1000:.4g}") for t in ts])
json.dump(out, open(R / "data" / "overlay.json", "w"))
print("ok", len(ts))
