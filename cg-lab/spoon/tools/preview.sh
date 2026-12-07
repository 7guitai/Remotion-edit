#!/bin/bash
# プレビュー: シーンを作り直して、指定フレームの静止画とコンタクトシートを書く
#   bash tools/preview.sh OUTDIR f1 f2 ...
set -e
cd "$(dirname "$0")/.."
OUT=${1:?}; shift
mkdir -p "$OUT" && find "$OUT" -name 's*.png' -delete
python3 tools/assemble.py >/dev/null
blender -b -P blender/build_scene.py -- --preview 2>&1 | grep -E "front|bowl|Error|doll" || true
blender -b data/spoon_preview.blend -P blender/still.py -- "$OUT" "$@" 2>&1 | grep -cE "STILL"
python3 - "$OUT" <<'PY'
import sys, glob
from PIL import Image
o = sys.argv[1]
fs = sorted(glob.glob(f'{o}/s*.png')); ims = [Image.open(f) for f in fs]
w, h = ims[0].size; n = 5
sheet = Image.new('RGB', (w * n, h * ((len(ims) + n - 1) // n)))
for i, im in enumerate(ims): sheet.paste(im, ((i % n) * w, (i // n) * h))
sheet.save(f'{o}/sheet.png')
PY
