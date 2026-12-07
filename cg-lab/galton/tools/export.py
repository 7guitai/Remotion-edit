"""Remotion 用のデータ（毎フレームのビンに入った玉の数）を data/landed.json に書き出す。"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan  # noqa: E402
d = plan.export()
json.dump(d, open(R / "data" / "landed.json", "w"))
print("ok", len(d), d[-1])
