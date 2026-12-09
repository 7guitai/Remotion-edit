#!/bin/bash
# プレビュー静止画と一覧: bash tools/preview.sh OUTDIR f1 f2 ...
set -e
cd "$(dirname "$0")/.."
OUT=$1; shift
mkdir -p "$OUT"
find "$OUT" -name 's*.png' -delete
blender -b data/resonance_preview.blend -P blender/still.py -- "$OUT" "$@" 2>&1 | grep -E "STILL|Error" || true
python3 - "$OUT" <<'PY'
import sys, glob
from PIL import Image
fs = sorted(glob.glob(sys.argv[1] + "/s*.png"))
ims = [Image.open(f) for f in fs]
w, h = ims[0].size
n = len(ims); cols = min(n, 6); rows = (n + cols - 1) // cols
sheet = Image.new("RGB", (w * cols, h * rows))
for i, im in enumerate(ims):
    sheet.paste(im, ((i % cols) * w, (i // cols) * h))
sheet.save(sys.argv[1] + "/sheet.jpg", quality=88)
print("sheet", len(ims))
PY
