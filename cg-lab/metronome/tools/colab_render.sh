#!/bin/bash
# Colab の GPU で metronome のフレームをレンダリングし、最後に高画質の動画にまとめる
set -e
cd /content
LOG=/content/progress.log
echo "start $(date)" > $LOG
mkdir -p job && tar xzf bundle.tgz -C job
ln -sfn ../assets job/bundle/assets
if [ ! -x blender/blender ]; then
  apt-get -qq install -y libxi6 libxkbcommon0 libsm6 libxrender1 libgl1 libegl1 >/dev/null 2>&1 || true
  curl -sL https://download.blender.org/release/Blender4.5/blender-4.5.4-linux-x64.tar.xz | tar xJ
  mv blender-4.5.4-linux-x64 blender
fi
echo "blender ready $(date)" >> $LOG
mkdir -p frames
B=job/bundle
blender/blender -b $B/metronome.blend -P $B/use_gpu.py -P $B/render_batch.py -- /content/frames $B/list.txt 2>&1 | grep --line-buffered -E "GPU|RENDERED|ALLDONE|Error" >> $LOG
ffmpeg -loglevel error -y -framerate 24 -i frames/f%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv420p frames.mp4
echo "ENCODED $(date)" >> $LOG
