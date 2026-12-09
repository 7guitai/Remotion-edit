"""Remotion 用データ: 毎フレームの揺れの大きさ・スピーカーの周波数と音の大きさ → data/overlay.json"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan  # noqa: E402
A, HZ, DB = [], [], []
for f in range(plan.NFR):
    tv = f / plan.FPS
    A.append(round(plan.glass_amp(tv), 4))
    db, hz = plan.volume_db(plan.glass_time(tv))
    HZ.append(hz or 0)
    DB.append(round(db, 1) if db else 0)
json.dump(dict(amp=A, hz=HZ, db=DB), open(R / "data" / "overlay.json", "w"))
print("ok", len(A))
