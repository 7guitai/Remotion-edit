#!/usr/bin/env bash
# Colab から持ち帰った frames.mp4 に、テロップと音を重ねて完成させる。
#   bash cg-lab/finish_short.sh <id> [frames.mp4]   → cg-lab/<id>/out/<id>.mp4（-14 LUFS）
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; . "$R/.agents/env.sh"; D="$R/cg-lab/${1:?id}"; cd "$D"
if [ -n "${2:-}" ]; then mkdir -p render/full; ffmpeg -v error -y -i "$2" -start_number 1 render/full/f%04d.png; fi
N=$(python3 -c "import json;print(json.load(open('data/timeline.json'))['nfr'])"); H=$(find render/full/ -name 'f*.png' | wc -l)
[ "$H" -ge "$N" ] || { echo "フレームが足りません: $H / $N"; exit 1; }
python3 audio/make_audio.py; mkdir -p remotion/public/audio out
ln -sfn "$D/render/full" remotion/public/frames; ln -sfn "$D/audio/out/mix.wav" remotion/public/audio/mix.wav
cd remotion; [ -d node_modules/remotion ] || npm install --silent --no-audit --no-fund
C=$(grep -oE '<Composition[^>]* id="[^"]+"' src/Root.tsx | head -1 | sed 's/.*id="//;s/"//')
npx remotion render "$C" ../out/raw.mp4 --concurrency=4 --log=error ${REMOTION_BROWSER:+--browser-executable=$REMOTION_BROWSER}
cd ..; ffmpeg -v error -y -i out/raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k "out/$1.mp4"; rm out/raw.mp4
echo "できました: cg-lab/$1/out/$1.mp4"
