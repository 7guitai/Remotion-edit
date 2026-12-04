#!/bin/zsh
# レンダリング後の仕上げ: 補間 → Remotion で合成 → ラウドネスを -14 LUFS に（YouTube 向け）→ 確認用の小さい版
set -e
cd "$(dirname "$0")/.."
.venv/bin/python tools/interpolate.py render/frames render/full
echo "FULLCOUNT $(ls render/full | wc -l)"
cd remotion && npx remotion render RollingShort ../out/rolling-raw.mp4 --concurrency=6 --log=error && cd ..
ffmpeg -hide_banner -loglevel error -y -i out/rolling-raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.0:LRA=11 -c:a aac -b:a 256k -ar 48000 out/rolling-short.mp4
ffmpeg -hide_banner -loglevel error -y -i out/rolling-short.mp4 -vf scale=540:960 -c:v libx264 -crf 28 -preset slow -c:a aac -b:a 96k out/rolling-short-preview.mp4
echo FINISHED
