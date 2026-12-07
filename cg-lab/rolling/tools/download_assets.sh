#!/bin/bash
# CC0 テクスチャ（ambientCG）を assets/ に取得する
set -e
cd "$(dirname "$0")/../assets" 2>/dev/null || { mkdir -p "$(dirname "$0")/../assets"; cd "$(dirname "$0")/../assets"; }
for f in WoodFloor051_4K-JPG Plaster001_2K-JPG; do
  [ -d "$f" ] && continue
  mkdir -p "$f"
  curl -sL -o "$f.zip" "https://ambientcg.com/get?file=$f.zip"
  (cd "$f" && unzip -oq "../$f.zip")
  rm "$f.zip"
done
echo ok
