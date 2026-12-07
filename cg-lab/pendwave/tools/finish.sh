#!/bin/bash
# Colab で作った render/frames.mp4 に音を付け、音量を -14 LUFS にそろえて out/ に出す（文字なし・ループ用）
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p out
ffmpeg -hide_banner -loglevel error -y -i render/frames.mp4 -i audio/out/mix.wav -map 0:v -map 1:a -c:v copy \
  -af loudnorm=I=-14:TP=-1.0:LRA=11 -c:a aac -b:a 256k -ar 48000 -shortest out/pendwave-short.mp4
ffmpeg -hide_banner -loglevel error -y -i out/pendwave-short.mp4 -vf scale=540:960 -c:v libx264 -crf 28 -preset slow -c:a aac -b:a 96k out/pendwave-short-preview.mp4
ls -la out
echo FINISHED
