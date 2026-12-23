#!/bin/bash
# bash scripts/ai_short_stills.sh <id> 秒 秒 …  → out/stills/<id>-sheet.jpg（8枚ずつ並べた一覧）
set -e
. .agents/env.sh
id=$1; shift
rm -rf "out/stills/$id"; mkdir -p "out/stills/$id"
[ -d "out/bundle" ] && [ -z "$(find src -newer out/bundle/index.html -name '*.*' | head -1)" ] || npx remotion bundle src/index.ts --out-dir out/bundle --log=error
printf '%s\n' "$@" | xargs -P 4 -I{} bash -c 'f=$(python3 -c "print(int({}*30))"); npx remotion still out/bundle '"$id"' out/stills/'"$id"'/$(printf %05d $f).jpg --frame=$f --image-format=jpeg --scale=0.5 --log=error --browser-executable="$REMOTION_BROWSER"'
ffmpeg -y -v error -pattern_type glob -i "out/stills/$id/*.jpg" -vf "scale=400:-1,tile=5x${ROWS:-2}" "out/stills/$id-sheet%d.jpg"
