#!/usr/bin/env bash
# 公式の映像を引用用に切り出す。元の動画も切り出したコマもコミットしない。
#   bash tools/clip.sh <id> <名前> <mp4のURLかパス> <開始秒> <長さ秒> [早送り倍率]
# scene.js から footage("<名前>", 秒, x, y, 幅, 高さ) で使う。早送りしたら概要欄にそう書く。
set -euo pipefail
cd "$(dirname "$0")/.."; ID="${1:?id}" N="${2:?名前}" V="${3:?mp4}" S="${4:?開始秒}" L="${5:?長さ秒}" X="${6:-1}"
case "$V" in http*) mkdir -p "$ID/clips/.src"; F="$ID/clips/.src/$(basename "${V%%\?*}")"; [ -s "$F" ] || curl -fsSL --retry 3 -A Mozilla -o "$F" "$V"; V="$F" ;; esac
O="$ID/clips/$N"; rm -rf "$O"; mkdir -p "$O"
ffmpeg -y -v error -ss "$S" -t "$L" -i "$V" -vf "setpts=PTS/$X,fps=30,scale='min(1280,iw)':-2" -q:v 3 "$O/%04d.jpg"
echo "$N: $(ls "$O" | wc -l) コマ"
