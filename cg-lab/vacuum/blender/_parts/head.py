"""「空気のない筒で、羽と鉄の玉を落とすと？」の Blender シーンを組み立てて data/vacuum.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

部屋の床に、アクリルの筒が2本（左: 空気あり、右: 空気なし＝真空ポンプと真空計つき）。
筒の上の扉（2枚の半円、外側のちょうつがいで下へ開く）に、鉄の玉と羽をのせて同時に落とす。
後ろに 10cm 目盛りの黒い板。玉・羽・扉の動きは sim/fall.py の結果を plan.py 経由で毎フレームのキーにする。
このファイルは _parts/ と cardhouse の共通部分（ユーティリティ・部屋・照明・レンダー設定）から tools/assemble.py で組み立てる。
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
SPP = int(arg("spp", 24))

EDIT = plan.EDIT
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
TABLE_Z = 0.0

