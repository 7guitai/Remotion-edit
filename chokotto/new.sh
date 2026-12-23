#!/usr/bin/env bash
# 新しい動画のフォルダを作る: bash chokotto/new.sh <英数字のid>
set -euo pipefail
cd "$(dirname "$0")"; id="${1:?id を指定}"; [[ "$id" =~ ^[a-z0-9_-]+$ ]] || { echo "id は英小文字・数字・-_ だけ"; exit 1; }
[ -e "episodes/$id" ] && { echo "もうあります: episodes/$id"; exit 1; }
mkdir -p "episodes/$id"; for f in assets.sh prep.py voice.py scene.js mix.py thumb.cjs description.txt; do cp episodes/tsucho/$f "episodes/$id/"; done
echo "episodes/$id を作りました。中身は見本（父の通帳）のままなので、台本・絵・場面・効果音・サムネをこの話用に書き換えてください"
