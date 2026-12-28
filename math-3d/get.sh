#!/usr/bin/env bash
# 3Dショートの素材を配布元から取る。どれも再配布しないのでコミットしない。何度実行してもよい
set -euo pipefail;cd "$(dirname "$0")"
[ -d node_modules/three ]||npm install --silent --no-audit --no-fund
NODE_PATH="${NODE_PATH:-/opt/node-tools/node_modules}" node -e "require('playwright')" 2>/dev/null||{ npm install --silent --no-save playwright;npx playwright install chromium;}
[ -s font/800.css ]||{ mkdir -p font/files;cp node_modules/@fontsource/line-seed-jp/800.css font/;cp node_modules/@fontsource/line-seed-jp/files/*-800-normal.woff* font/files/;}
f(){ [ -s "$1" ]||{ mkdir -p "$(dirname "$1")";curl -fsSL --retry 3 -A Mozilla -o "$1.tmp" "$2"&&mv "$1.tmp" "$1";};}
f dl/Xbot.glb https://raw.githubusercontent.com/mrdoob/three.js/r170/examples/models/gltf/Xbot.glb
for n in 1468 1471 1461 1143 2299 2568 3124 2364 2585 2520;do f se/$n.mp3 https://assets.mixkit.co/active_storage/sfx/$n/$n-preview.mp3;done
for s in videos/*/script.json;do n=$(python3 -c "import json;print(json.load(open('$s'))['bgm'])");[ -s bgm/$n.mp3 ]||{ d=$(mktemp -d);(cd "$d";python3 "$OLDPWD/../chokotto/tools/bgm.py" get $n);mkdir -p bgm;mv "$d/bgm.mp3" bgm/$n.mp3;};done
