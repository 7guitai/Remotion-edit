#!/usr/bin/env bash
# Antigravity のリモート環境の準備。新しい会話ごとに実行される。何度実行してもよい。
set -euo pipefail
cd "$(dirname "$0")/.."
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then
  $SUDO apt-get update -qq; $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg; fi
command -v node >/dev/null && node -e 'process.exit(+process.versions.node.split(".")[0]>=22?0:1)' || {
  curl -fsSL https://deb.nodesource.com/setup_22.x | $SUDO bash -; $SUDO apt-get install -y -qq nodejs; }
P="numpy scipy pillow opencv-python-headless"
python3 -c "import numpy,scipy,PIL,cv2" 2>/dev/null || python3 -m pip install -q $P 2>/dev/null || python3 -m pip install -q --break-system-packages $P
( cd chokotto; [ -d node_modules/gsap ] || npm install --silent --no-audit --no-fund )
chk() { ( cd chokotto && node -e "require('./tools/pw.cjs').chromium.launch().then(b=>b.close()).catch(()=>process.exit(1))" ) 2>/dev/null; }
chk || ( cd chokotto && npx playwright install --with-deps chromium )
chk || { echo "Chromium が起動しません"; exit 1; }
bash chokotto/tools/shared.sh
bash chokotto/tools/voicevox.sh install
echo "準備OK"
