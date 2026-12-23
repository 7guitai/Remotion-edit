#!/usr/bin/env bash
# エピソードのフォルダで実行。共通素材をつなぎ、作業フォルダを作る
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; mkdir -p raw img wv out
for d in f se gsap.min.js; do ln -sfn "$R/shared/$d" "$d"; done
