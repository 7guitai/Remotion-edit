#!/usr/bin/env bash
# 本番の書き出し：BGM あり版と BGM なし版（アプリで市販曲を付ける用）を書き出し、共有用に圧縮する
#   bash scripts/render.sh <id>
# できるもの：out/<id>.mp4, out/<id>-voiceonly.mp4, out/<id>-share.mp4, out/<id>-voiceonly-share.mp4
set -euo pipefail
ID="$1"
cd "$(dirname "$0")/.."
# ちょこっと日和：配役の幅のチェック（前後の日と主人公の絵・属性・0 フレーム目の構図が同じなら止める。DATE=YYYY-MM-DD で公開日を指定）
if grep -q '"style": *"chokotto"' "src/episodes/$ID.json" && [ "${SKIP_CAST:-0}" != 1 ]; then
  .venv/bin/python scripts/check_cast.py "$ID" ${DATE:+--date "$DATE"} || { echo "配役チェックで止めました（AGENTS.md「配役の幅」）"; exit 1; }
fi
FF="$(command -v ffmpeg || ls node_modules/@remotion/compositor-*/ffmpeg 2>/dev/null | head -1)"
npx remotion render "$ID" "out/$ID.mp4" --log=error --concurrency="${CONC:-4}" --x264-preset="${X264_PRESET:-superfast}" --bundle-cache ${BROWSER:+--browser-executable="$BROWSER"}
# chokotto（v2）は 2 パス loudnorm で -14 LUFS。BGM なし版は VOICEONLY=1 のときだけ
if grep -q '"style": *"chokotto"' "src/episodes/$ID.json"; then
  bash scripts/loudnorm.sh "out/$ID.mp4" "out/$ID-share.mp4" -14
  if [ "${VOICEONLY:-0}" = 1 ]; then
    npx remotion render "$ID" "out/$ID-voiceonly.mp4" --log=error --concurrency="${CONC:-4}" --x264-preset="${X264_PRESET:-superfast}" --bundle-cache --props='{"muteBgm":true}' ${BROWSER:+--browser-executable="$BROWSER"}
    bash scripts/loudnorm.sh "out/$ID-voiceonly.mp4" "out/$ID-voiceonly-share.mp4" -14
  fi
  ls -la out/"$ID"*.mp4
  exit 0
fi
npx remotion render "$ID" "out/$ID-voiceonly.mp4" --log=error --concurrency="${CONC:-4}" --x264-preset="${X264_PRESET:-superfast}" --bundle-cache --props='{"muteBgm":true}' ${BROWSER:+--browser-executable="$BROWSER"}
# sukatto 形式だけ音量を -14 LUFS にそろえる（既存の話の出力は変えない）
AF=()
if grep -q '"style": *"sukatto"' "src/episodes/$ID.json"; then AF=(-af "loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000); fi
for f in "$ID" "$ID-voiceonly"; do
  "$FF" -y -loglevel error -i "out/$f.mp4" -c:v libx264 -crf 26 -pix_fmt yuv420p ${AF[@]+"${AF[@]}"} -c:a aac -b:a 160k "out/$f-share.mp4"
done
ls -la out/"$ID"*.mp4
