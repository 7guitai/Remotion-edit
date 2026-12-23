#!/bin/bash
# half.sh START END : フレーム START..END を3プロセスで描き、/content/part_$S.mp4 にまとめる
S=$1; E=$2
cd /content
LOG=/content/progress.log
if [ ! -f job/ballstack/data/ballstack.blend ]; then
  mkdir -p job && tar xzf src.tgz -C job
  if [ ! -x blender/blender ]; then
    apt-get -qq install -y libxi6 libxkbcommon0 libsm6 libxrender1 libgl1 libegl1 >/dev/null 2>&1 || true
    curl -sL https://download.blender.org/release/Blender4.5/blender-4.5.4-linux-x64.tar.xz | tar xJ
    mv blender-4.5.4-linux-x64 blender
  fi
  cd job/ballstack && bash tools/download_assets.sh >> $LOG 2>&1
  /content/blender/blender -b -P blender/build_scene.py -- --spp=48 > /content/build.log 2>&1
  cd /content
fi
cd job/ballstack
mkdir -p /content/frames
P=3
for k in $(seq 0 $((P-1))); do
  seq $((S+k)) $P $E > /content/hl$k.txt
  /content/blender/blender -b data/ballstack.blend -P blender/use_gpu.py -P blender/render_batch.py -- /content/frames /content/hl$k.txt 2>&1 | grep --line-buffered -E "RENDERED|ALLDONE|Error" >> $LOG &
done
wait
ffmpeg -loglevel error -y -framerate 24 -start_number $S -i /content/frames/f%04d.png -frames:v $((E-S+1)) -c:v libx264 -crf 10 -preset slow -pix_fmt yuv420p /content/part_$S.mp4
echo "PARTDONE $(date)" >> $LOG
