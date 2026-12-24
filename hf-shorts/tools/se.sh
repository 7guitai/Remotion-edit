#!/bin/bash
# 効果音（Mixkit Sound Effects Free License、商用可・クレジット不要）を se/ に落とす。素材はコミットしない。
cd "$(dirname "$0")" && mkdir -p se
for i in 1468 1471 1461 1143 498 2299 2568 3124 2364 2585 2073 2520 2569; do
  [ -s se/$i.wav ] && continue
  curl -sf -A 'Mozilla/5.0' -o se/$i.wav https://assets.mixkit.co/active_storage/sfx/$i/$i.wav && head -c4 se/$i.wav | grep -q RIFF ||
    curl -sf -A 'Mozilla/5.0' -o se/$i.wav https://assets.mixkit.co/active_storage/sfx/$i/$i-preview.mp3 || echo "取れない: $i"
done
