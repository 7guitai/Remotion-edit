#!/bin/bash
# Google Colab（Linux + NVIDIA GPU）で、cg-lab の動画を最後まで仕上げて Google ドライブに保存する。
#   レンダリング（Blender / Cycles GPU）→ 間のフレームを補間 → Remotion でテロップ・音声を合成 → 音量をそろえる
#
# 使い方（render.ipynb から呼ぶ）:
#   PROJECT=overhang COMP=OverhangShort NAME=overhang-short bash run.sh
# 途中で切れても、もう一度実行すれば続きから（描いたフレームはドライブに残る）。
# 進み具合は ドライブ/cg-lab/<PROJECT>/progress.log に書く。
set -euo pipefail
: "${PROJECT:?PROJECT を指定}" "${COMP:?COMP を指定}" "${NAME:?NAME を指定}"
REF=${REF:-claude/dazzling-bohr-renby2}
REPO=${REPO:-https://github.com/7guitai/Remotion-edit.git}
DRIVE=${DRIVE:-/content/drive/MyDrive/cg-lab}
WORK=${WORK:-/content/work}
BV=4.5.4
OUT="$DRIVE/$PROJECT"
mkdir -p "$OUT/frames" "$WORK"
LOG="$OUT/progress.log"
log() { echo "[$(date '+%F %T')] $*" | tee -a "$LOG"; }
cd "$WORK"

# ---------------------------------------------------------------- 準備
if [ -z "${SKIP_APT:-}" ]; then
  log "準備: ライブラリ"
  apt-get -qq update >/dev/null
  apt-get -qq install -y libxi6 libxkbcommon0 libsm6 libxrender1 libgl1 libegl1 \
    libnss3 libatk-bridge2.0-0 libcups2 libxcomposite1 libxdamage1 libxrandr2 libgbm1 \
    libpango-1.0-0 libcairo2 libasound2 ffmpeg >/dev/null 2>&1 || true
fi
BLENDER=${BLENDER:-$WORK/blender/blender}
if [ ! -x "$BLENDER" ]; then
  log "準備: Blender $BV をダウンロード"
  curl -sL "https://download.blender.org/release/Blender${BV%.*}/blender-$BV-linux-x64.tar.xz" | tar xJ
  mv "blender-$BV-linux-x64" blender
fi
if [ ! -d repo ]; then
  log "準備: リポジトリ（$REF）"
  git init -q repo && git -C repo remote add origin "$REPO"
fi
(cd repo && git sparse-checkout set "cg-lab/$PROJECT" && git fetch -q --depth 1 --filter=blob:none origin "$REF" && git checkout -q --force FETCH_HEAD)
P="$WORK/repo/cg-lab/$PROJECT"
B="$P/render/bundle"
BLEND=$(ls "$B"/*.blend | head -1)
log "コミット $(git -C repo rev-parse --short HEAD) / $(basename "$BLEND")"
if [ ! -d "$P/assets/WoodFloor051_4K-JPG" ]; then
  log "準備: テクスチャ（ambientCG）"
  rm -f "$P/assets"
  mkdir -p "$P/assets"
  bash "$P/tools/download_assets.sh" >/dev/null
fi
ln -sfn ../../assets "$B/assets"

# ---------------------------------------------------------------- レンダリング
LIST="$B/list.txt"
if [ -n "${LIMIT:-}" ]; then
  tr ' ' '\n' < "$B/list.txt" | head -n "$LIMIT" | tr '\n' ' ' > "$WORK/list.txt"
  LIST="$WORK/list.txt"
fi
TOTAL=$(wc -w < "$LIST")
log "レンダリング開始: $TOTAL フレーム（描き済み $(ls "$OUT/frames" | grep -c '^f[0-9]*\.png$' || true)）"
"$BLENDER" -b "$BLEND" -P "$B/use_gpu.py" \
  --python-expr "import bpy,os; p=os.environ.get('PCT'); bpy.context.scene.render.resolution_percentage=int(p) if p else 100" \
  -P "$B/render_batch.py" -- "$OUT/frames" "$LIST" 2>&1 |
  while IFS= read -r l; do
    case "$l" in
      GPU*|"GPU not found"*) log "$l" ;;
      RENDERED*) n=$(ls "$OUT/frames" | grep -c '^f[0-9]*\.png$' || true); log "$l  ($n/$TOTAL)" ;;
      ALLDONE*) log "レンダリング完了" ;;
      *Error*|*error:*) log "$l" ;;
    esac
  done
DONE=$(ls "$OUT/frames" | grep -c '^f[0-9]*\.png$' || true)
[ "$DONE" -ge "$TOTAL" ] || { log "レンダリングが途中です（$DONE/$TOTAL）。もう一度実行すると続きから"; exit 1; }

# ---------------------------------------------------------------- 補間
log "補間"
pip -q install opencv-python-headless >/dev/null 2>&1 || true
rm -rf "$WORK/full" && mkdir -p "$WORK/full"
python3 "$P/tools/interpolate.py" "$OUT/frames" "$WORK/full" | tail -1 | while IFS= read -r l; do log "$l"; done
log "全フレーム $(ls "$WORK/full" | wc -l)"

# ---------------------------------------------------------------- 合成（Remotion）
log "合成（Remotion）"
mkdir -p "$P/audio/out"
ffmpeg -hide_banner -loglevel error -y -i "$B/mix.m4a" -ar 48000 "$P/audio/out/mix.wav"
cd "$P/remotion"
rm -rf public/frames && ln -sfn "$WORK/full" public/frames
if ! node -v 2>/dev/null | grep -qE '^v(1[89]|2[0-9])'; then
  log "準備: Node.js 20"
  curl -fsSL https://deb.nodesource.com/setup_20.x | bash - >/dev/null 2>&1
  apt-get -qq install -y nodejs >/dev/null 2>&1
fi
npm ci --no-audit --no-fund --loglevel=error >/dev/null
npx remotion browser ensure >/dev/null 2>&1 || true
FR=()
[ -n "${FRAMES:-}" ] && FR=(--frames="$FRAMES")
npx remotion render "$COMP" "$WORK/raw.mp4" --concurrency="${CONC:-4}" --log=error "${FR[@]}"
cd "$WORK"
ffmpeg -hide_banner -loglevel error -y -i raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.0:LRA=11 -c:a aac -b:a 256k -ar 48000 "$OUT/$NAME.mp4"
ffmpeg -hide_banner -loglevel error -y -i "$OUT/$NAME.mp4" -vf scale=540:960 -c:v libx264 -crf 28 -preset slow -c:a aac -b:a 96k "$OUT/$NAME-preview.mp4"
log "完成: $OUT/$NAME.mp4 ($(du -h "$OUT/$NAME.mp4" | cut -f1))"
log "FINISHED"
