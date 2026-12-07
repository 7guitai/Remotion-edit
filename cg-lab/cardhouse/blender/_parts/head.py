"""「トランプタワーは何枚抜いたら崩れる？」の Blender シーンを組み立てて data/cardhouse.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

155枚のカード（絵柄は make_textures.py のオリジナル）、緑のフェルトのカードテーブル、真鍮のピンセット。
カードの動きは plan.py（積み上げ＝手付け、引き抜き・崩壊＝MuJoCo の再生）を毎フレームのキーフレームとして焼き込む。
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
SPP = int(arg("spp", 12))

EDIT = plan.EDIT
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
CW, CH, CT = plan.CW, plan.CH, plan.CT
TABLE_Z = plan.TABLE_Z

