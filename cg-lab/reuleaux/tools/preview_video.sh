#!/bin/bash
# 低解像度のプレビュー動画（Colab を使わずに流れを確かめる）:
#   blender -b data/reuleaux_preview.blend -P <25%・8サンプルにする設定> -P blender/render_batch.py -- render/pv render/pv_list.txt
#   のあと bash tools/preview_video.sh → out/preview-overlay.mp4（間のフレームは前のフレームで埋める）
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf render/full && mkdir -p render/full out
python3 - <<'PY'
import os, shutil
from PIL import Image
last = None
for f in range(1, 1429):
    p = f"render/pv/f{f:04d}.png"
    if os.path.exists(p):
        last = p
    shutil.copy(last, f"render/full/f{f:04d}.png")
PY
cd remotion
mkdir -p public && rm -rf public/frames && ln -sfn ../../render/full public/frames
mkdir -p public/audio && cp ../audio/out/mix.wav public/audio/mix.wav
CH=${REMOTION_BROWSER:-$(ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-*/chrome-headless-shell 2>/dev/null | head -1)}
REMOTION_BROWSER=$CH npx remotion render ReuleauxShort ../out/preview-raw.mp4 --concurrency=${CONC:-4} --scale=0.5 --log=error
cd ..
ffmpeg -hide_banner -loglevel error -y -i out/preview-raw.mp4 -c:v libx264 -crf 26 -c:a aac -b:a 128k out/preview-overlay.mp4
ls -la out/preview-overlay.mp4
