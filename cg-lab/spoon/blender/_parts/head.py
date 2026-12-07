"""「スプーンに映る顔は、なぜ逆さま？」の Blender シーンを組み立てて data/spoon.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

窓ぎわのテーブルに、陶器のカトラリー立てにさしたステンレスのスプーンと、本の上に立つ木の人形（こけし風）。
人形の目の位置にカメラを置く「人形の目線」のカットでは、人形をカメラには見えなくして（反射には映る）
スプーンをのぞきこんだ景色を撮る。このファイルは _parts/ と cardhouse の共通部分から tools/assemble.py で組み立てる。
"""
import bpy
import bmesh
import json
import math
import random
import sys
from pathlib import Path
from mathutils import Vector, Quaternion, Matrix, noise

import numpy as np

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
SPP = int(arg("spp", 48))

EDIT = plan.EDIT
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
