"""Remotion 用のデータ（毎フレームの先端のズレ [mm]）を data/sep.json に書き出す。"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan  # noqa: E402
json.dump(plan.export(), open(R / "data" / "sep.json", "w"))
print("ok", len(plan.export()))
