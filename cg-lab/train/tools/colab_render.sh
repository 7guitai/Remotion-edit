#!/bin/bash
# Colab: Blender 4.5 を入れ、シーンを組み立てて全フレームを GPU で描き、frames.mp4 にまとめる
cd /content
LOG=/content/progress.log
echo "start $(date)" > $LOG
mkdir -p job && tar xzf src.tgz -C job
if [ ! -x blender/blender ]; then
  apt-get -qq install -y libxi6 libxkbcommon0 libsm6 libxrender1 libgl1 libegl1 >/dev/null 2>&1 || true
  curl -sL https://download.blender.org/release/Blender4.5/blender-4.5.4-linux-x64.tar.xz | tar xJ
  mv blender-4.5.4-linux-x64 blender
fi
echo "blender ready $(date)" >> $LOG
cd job/train
/content/blender/blender -b -P blender/build_scene.py > /content/build.log 2>&1
echo "built $(ls -la data/train.blend) $(date)" >> $LOG
N=$(python3 -c "import json;print(json.load(open('data/timeline.json'))['nfr'])")
mkdir -p /content/frames
/content/blender/blender -b data/train.blend -P blender/use_gpu.py -P blender/render_batch.py -- /content/frames 1 $N 2>&1 | grep --line-buffered -E "GPU|RENDERED|ALLDONE|Error" >> $LOG
ffmpeg -loglevel error -y -framerate 24 -i /content/frames/f%04d.png -c:v libx264 -crf 12 -preset slow -pix_fmt yuv420p /content/frames.mp4
echo "ENCODED $(date)" >> $LOG
