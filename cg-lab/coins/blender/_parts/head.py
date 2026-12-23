"""「本1冊を引っぱるのに、10円玉は何枚いる？」の Blender シーンを組み立てて data/coins.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

机の上の本に糸をつけ、机のはしの滑車ごしにカップをつるし、10円玉を1枚ずつ入れる。後半は同じ本を車輪つきの台にのせる。plan.py の時刻を毎フレームのキーにする。
このファイルは _parts/ と cardhouse の共通部分（部屋・マテリアル・ライト）から tools/assemble.py で組み立てる。
"""
import bpy
import bmesh
import json
import math
import random
import sys
from pathlib import Path
from mathutils import Vector, Quaternion, Matrix, noise

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in ARGS


def arg(name, default):
    for a in ARGS:
        if a.startswith(f"--{name}="):
            return float(a.split("=", 1)[1])
    return default


WINDOW_W = arg("window", 380.0)
FILL_W = arg("fill", 110.0)
SUN_W = arg("sun", 6.0)
EXPOSURE = arg("exposure", 0.0)
SPP = int(arg("spp", 24))

EDIT = plan.EDIT
FPS = EDIT["fps"]
NFR = plan.NFR
TABLE_Z = plan.TABLE_Z

