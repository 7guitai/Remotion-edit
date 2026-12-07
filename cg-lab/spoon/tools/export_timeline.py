"""毎フレームの「目とスプーンの距離」「スプーンの向き」を data/timeline.json に書く（Remotion の表示用）。"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan
fr = [(f - 1) / plan.FPS for f in range(1, plan.NFR + 1)]
json.dump({"dist": [round(plan.eye_dist(t) * 100, 2) for t in fr], "spin": [round(plan.spin(t), 1) for t in fr]},
          open(R / "data" / "timeline.json", "w"))
print("ok", len(fr))
