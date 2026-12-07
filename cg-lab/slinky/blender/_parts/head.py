"""「スリンキーを落とすと、下の端は空中で止まる？」の Blender シーンを組み立てて data/slinky.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

部屋の床に、スタンド2台（左: スリンキーを2本のフックで吊る、右: 鉄の玉を電磁石で吊る）と、10cm 目盛りの白い板。
スリンキーのコイルの高さは sim/slinky.py の結果を毎フレーム data/slinky.pc2 に書き、Mesh Cache で点に読み込んで
ジオメトリノードでらせんの帯にする。このファイルは _parts/ と cardhouse の共通部分から tools/assemble.py で組み立てる。
"""
import bpy
import bmesh
import json
import math
import random
import struct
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
SPP = int(arg("spp", 24))

EDIT = plan.EDIT
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
TABLE_Z = 0.0
