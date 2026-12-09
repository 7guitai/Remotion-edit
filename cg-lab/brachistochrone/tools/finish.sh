#!/bin/bash
# Colab で作った render/frames.mp4 → 連番 PNG → Remotion → 音量調整（-14 LUFS）→ out/
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf render/full && mkdir -p render/full out
ffmpeg -loglevel error -y -i render/frames.mp4 -start_number 1 render/full/f%04d.png
echo "frames $(ls render/full | wc -l)"
cd remotion
mkdir -p public && rm -rf public/frames && ln -sfn ../../render/full public/frames
mkdir -p public/audio && rm -f public/audio/mix.wav && cp ../audio/out/mix.wav public/audio/mix.wav
CH=${REMOTION_BROWSER:-$(command -v google-chrome || ls -d /opt/pw-browsers/chromium_headless_shell-*/chrome-*/chrome-headless-shell 2>/dev/null | head -1 || true)}
if [ -n "$CH" ]; then
  REMOTION_BROWSER="$CH" npx remotion render BrachistochroneShort ../out/raw.mp4 --concurrency=${CONC:-$(nproc)} --log=error
else
  npx remotion render BrachistochroneShort ../out/raw.mp4 --concurrency=${CONC:-$(nproc)} --log=error
fi
cd ..
ffmpeg -hide_banner -loglevel error -y -i out/raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.0:LRA=11 -c:a aac -b:a 256k -ar 48000 out/brachistochrone-short.mp4
ffmpeg -hide_banner -loglevel error -y -i out/brachistochrone-short.mp4 -vf scale=540:960 -c:v libx264 -crf 28 -preset slow -c:a aac -b:a 96k out/brachistochrone-short-preview.mp4
ls -la out
echo FINISHED
