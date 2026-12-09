"""edit.json / script.json の共通ヘルパー"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EDIT = json.loads((ROOT / "edit.json").read_text(encoding="utf-8"))
SCRIPT = json.loads((ROOT / "script.json").read_text(encoding="utf-8"))
FPS = EDIT["fps"]
N_FRAMES = int(round(EDIT["duration"] * FPS))
