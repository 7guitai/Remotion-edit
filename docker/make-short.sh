#!/usr/bin/env bash
# ショート動画を 素材取得 → 音声合成（VOICEVOX）→ レンダリング → 品質検査 まで通しで作る
# 使い方（ホスト側）: docker compose run --rm render bash docker/make-short.sh tkg-short
set -euo pipefail
ID="${1:-tkg-short}"
SB=""
for d in trend shorts2ch; do
  if [ -f "src/reference-presets/${d}/${ID}.json" ]; then SB="src/reference-presets/${d}/${ID}.json"; break; fi
done
[ -n "$SB" ] || { echo "絵コンテ ${ID}.json が見つかりません" >&2; exit 1; }
VOICEVOX_URL="${VOICEVOX_URL:-http://voicevox:50021}"

echo "== 1/4 素材の取得（いらすとや・甘茶の音楽工房。Git には含めない）"
python3 scripts/download_assets.py

echo "== 2/4 VOICEVOX の起動待ち・音声合成・タイミング決定"
for i in $(seq 1 60); do curl -fs "${VOICEVOX_URL}/version" >/dev/null 2>&1 && break; sleep 2; done
python3 scripts/make_short_audio.py "$SB" --voicevox-url "$VOICEVOX_URL"

echo "== 3/4 レンダリング → 音量の正規化（-14 LUFS / -1.5 dBTP）"
npx remotion render src/index.ts "$ID" "out/${ID}.raw.mp4" --concurrency="${REMOTION_CONCURRENCY:-4}"
python3 scripts/master_audio.py "out/${ID}.raw.mp4" "out/${ID}.mp4"

echo "== 4/4 品質検査"
python3 -m scripts.video_reference review --video "out/${ID}.mp4" \
  --plan "${SB%.json}.timed.json" --out "artifacts/video-reference/review/${ID}" || true
echo "完了: out/${ID}.mp4 / artifacts/video-reference/review/${ID}/quality-report.md"
