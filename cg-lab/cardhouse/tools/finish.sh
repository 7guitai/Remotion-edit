#!/bin/zsh
# 描画が終わるのを待って、補間 → Remotion で合成 → 音量をそろえる → Google ドライブへコピー（Mac 用）
cd "$(dirname "$0")/.."
until grep -q ALLDONE render/render.log 2>/dev/null; do sleep 60; done
echo "render done $(date)"
../.venv/bin/python tools/interpolate.py render/frames render/full | tail -1
mkdir -p out
(cd remotion && npx remotion render CardhouseShort ../out/raw.mp4 --concurrency=6 --log=error)
ffmpeg -hide_banner -loglevel error -y -i out/raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.0:LRA=11 -c:a aac -b:a 256k -ar 48000 out/cardhouse-short.mp4
ffmpeg -hide_banner -loglevel error -y -i out/cardhouse-short.mp4 -vf scale=540:960 -c:v libx264 -crf 28 -preset slow -c:a aac -b:a 96k out/cardhouse-short-preview.mp4
G="$HOME/Library/CloudStorage/GoogleDrive-kobetaiju@gmail.com/マイドライブ/cg-lab/cardhouse"
mkdir -p "$G" && cp out/cardhouse-short.mp4 out/cardhouse-short-preview.mp4 "$G"/
ls -la out
echo FINISHED $(date)
