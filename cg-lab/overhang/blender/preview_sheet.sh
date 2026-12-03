#!/bin/bash
# 使い方: bash blender/preview_sheet.sh OUT.jpg FRAME...   （プレビュー blend で指定フレームを並べた画像を作る）
set -e
cd "$(dirname "$0")/.."
OUT=$1; shift
D=$(mktemp -d)
blender -b data/overhang_preview.blend -P blender/render_frames.py -- "$D" "$@" 2>&1 | grep -E "RENDERED" | tr '\n' ' '
python3 - "$D" "$OUT" <<'PY'
import sys, glob
from PIL import Image
fs = sorted(glob.glob(sys.argv[1] + "/f*.png")); ims = [Image.open(f) for f in fs]
w, h = ims[0].size; cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
c = Image.new("RGB", (w * cols, h * rows), "black")
for k, im in enumerate(ims): c.paste(im, ((k % cols) * w, (k // cols) * h))
c.save(sys.argv[2], quality=90)
PY
