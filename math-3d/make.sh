#!/bin/bash
# bash make.sh <id> [keep]  … keep は、消したコマだけ描き直す。 音を作り、全コマを4並列で描いて out/<id>.mp4 にする（約2分）
set -e;cd "$(dirname "$0")";export NODE_PATH=${NODE_PATH:-/opt/node-tools/node_modules} VID=$1;D=/tmp/m3d/$1;[ "$2" = keep ]||rm -rf $D;mkdir -p out
python3 videos/$1/mix.py & for k in 0 1 2 3;do node render.cjs $k 4 1080 $D 1 >/tmp/m3d-$1-$k.log 2>&1 & done;wait
N=$(python3 -c "import json;print(int(json.load(open('videos/$1/timing.json'))['end']*30+.5))");[ $(ls $D/*.jpg|wc -l) = $N ]||{ echo "コマが足りない";grep -h ERR /tmp/m3d-$1-*.log|head;exit 1;}
ffmpeg -y -v error -framerate 30 -i $D/%05d.jpg -i videos/$1/mix.wav -c:v libx264 -preset medium -crf 20 -maxrate 1800k -bufsize 5M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 160k -shortest -movflags +faststart out/$1.mp4;ls -la out/$1.mp4
ffmpeg -hide_banner -nostats -i out/$1.mp4 -af ebur128=peak=true -f null - 2>&1|tail -14|grep -E "I:|Peak:"
