#!/bin/bash
# Colab: Blender 4.5 を入れ、テクスチャを取り、シーンを組み立てて全フレームを GPU で描き、frames.mp4 にまとめる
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
cd job/ballstack
bash tools/download_assets.sh >> $LOG 2>&1
/content/blender/blender -b -P blender/build_scene.py -- --spp=48 > /content/build.log 2>&1
echo "built $(ls -la data/ballstack.blend) $(date)" >> $LOG
N=$(python3 -c "import json;print(json.load(open('data/timeline.json'))['nfr'])")
mkdir -p /content/frames
# 1プロセスだとシーン評価が律速（約10秒/枚）なので、3つに分けて同時に描く
P=3
for k in $(seq 0 $((P-1))); do
  seq $((k+1)) $P $N > /content/list$k.txt
  /content/blender/blender -b data/ballstack.blend -P blender/use_gpu.py -P blender/render_batch.py -- /content/frames /content/list$k.txt 2>&1 | grep --line-buffered -E "GPU|RENDERED|ALLDONE|Error" >> $LOG &
done
wait
ffmpeg -loglevel error -y -framerate 24 -i /content/frames/f%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv420p /content/frames.mp4
echo "ENCODED $(date)" >> $LOG
