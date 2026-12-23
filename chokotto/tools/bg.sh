#!/usr/bin/env bash
# みんちりえの背景を取る: bg.sh 名前=みんちりえのslug ...   例: bg.sh tatami=tatami_tv_1
# 一覧 https://min-chi.material.jp/category/fm/bg_c/
set -euo pipefail
mkdir -p img
for a in "$@"; do o=img/${a%%=*}.jpg; [ -s "$o" ] || curl -fsSL --retry 3 -A Mozilla -o "$o" "https://min-chi.material.jp/wp-content/uploads/${a#*=}.jpg" || { echo "背景が無い: $a"; exit 1; }; echo "$o"; done
