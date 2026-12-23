#!/usr/bin/env bash
# ちょこっと日和へアップロードする。
#   bash chokotto/upload.sh list                                       最近の動画と予約を見る
#   bash chokotto/upload.sh <id> "タイトル"                            非公開で上げる
#   bash chokotto/upload.sh <id> "タイトル" 2026-12-31T19:00:00+09:00  日本時間で公開予約する
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; U="$R/physics-lab/scripts/upload-youtube.ts"; N="node --experimental-strip-types --no-warnings"
[ "${1:-}" = list ] && exec $N "$U" --channel=chokotto --list
D="$R/chokotto/episodes/${1:?id}"; T="${2:?タイトル}"; V="$D/out/$1.mp4"
for f in "$V" "$D/out/thumb.jpg" "$D/description.txt"; do [ -s "$f" ] || { echo "ありません: $f"; exit 1; }; done
A=(--channel=chokotto --video="$V" --title="$T" --description="$(cat "$D/description.txt")" --thumb="$D/out/thumb.jpg" --category-id=22 --tags=Shorts)
if [ -n "${3:-}" ]; then A+=(--publish-at="$3"); else A+=(--privacy=private); fi
$N "$U" "${A[@]}"
