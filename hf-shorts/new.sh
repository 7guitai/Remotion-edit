#!/usr/bin/env bash
# 新しい動画のフォルダを作る:  bash hf-shorts/new.sh <id>（半角の英小文字と数字）
set -euo pipefail
cd "$(dirname "$0")"; ID="${1:?id}"; [[ "$ID" =~ ^[a-z][a-z0-9-]*$ ]] || { echo "id は半角の英小文字と数字"; exit 1; }
[ -e "$ID" ] && { echo "$ID はもうあります"; exit 1; }
cp -r _template "$ID"; echo "hf-shorts/$ID を作りました。script.json から書き換えてください"
