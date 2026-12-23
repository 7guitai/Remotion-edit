#!/usr/bin/env bash
# YouTube へ上げる（全チャンネル共通）。channel: zatsugaku | math | zundamon | chokotto
#   bash .agents/upload.sh list <channel>
#   bash .agents/upload.sh <channel> <動画.mp4> "タイトル" <概要欄.txt> <サムネ画像|-> [公開日時 2026-12-31T19:00:00+09:00]
# 日時を付けなければ非公開。概要欄ファイルに「【概要欄】」の行があれば、その下だけを載せる。なければ全部載せる。
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; N=(node --experimental-strip-types --no-warnings "$R/physics-lab/scripts/upload-youtube.ts")
[ "${1:-}" = list ] && exec "${N[@]}" --channel="${2:?channel}" --list
C="${1:?channel}"; V="${2:?動画}"; T="${3:?タイトル}"; D="${4:?概要欄}"; H="${5:?サムネ、なければ -}"
[ -s "$V" ] && [ -s "$D" ] || { echo "動画か概要欄がありません"; exit 1; }
case "$C" in zatsugaku) K=28 ;; *) K=27 ;; esac; [ "$C" = chokotto ] && K=22
A=(--channel="$C" --video="$V" --title="$T" --description="$(python3 -c 'import sys;t=open(sys.argv[1],encoding="utf-8").read();print(t.split("【概要欄】\n",1)[-1].strip())' "$D")" --category-id=$K)
if [ "$H" = - ]; then A+=(--thumb-sec=-1); else A+=(--thumb="$H"); fi
if [ -n "${6:-}" ]; then A+=(--publish-at="$6"); else A+=(--privacy=private); fi
"${N[@]}" "${A[@]}"
