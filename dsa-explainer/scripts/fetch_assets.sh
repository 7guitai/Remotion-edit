#!/usr/bin/env bash
set -euo pipefail

STUDIO_DIR="${1:-.}"
PUBLIC_DIR="${STUDIO_DIR%/}/public"
mkdir -p "$PUBLIC_DIR/fonts" "$PUBLIC_DIR/sfx" "$PUBLIC_DIR/bgm"

UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"

echo "[1/3] Downloading free Google Fonts..."
curl -fsSL -A "$UA" "https://raw.githubusercontent.com/google/fonts/main/ofl/bizudpgothic/BIZUDPGothic-Regular.ttf" -o "$PUBLIC_DIR/fonts/BIZUDPGothic-Regular.ttf"
curl -fsSL -A "$UA" "https://raw.githubusercontent.com/google/fonts/main/ofl/bizudpgothic/BIZUDPGothic-Bold.ttf" -o "$PUBLIC_DIR/fonts/BIZUDPGothic-Bold.ttf"
curl -fsSL -A "$UA" "https://raw.githubusercontent.com/JetBrains/JetBrainsMono/master/fonts/ttf/JetBrainsMono-Medium.ttf" -o "$PUBLIC_DIR/fonts/JetBrainsMono-Medium.ttf"
curl -fsSL -A "$UA" "https://raw.githubusercontent.com/google/fonts/main/ofl/zenkakugothicnew/ZenKakuGothicNew-Black.ttf" -o "$PUBLIC_DIR/fonts/ZenKakuGothicNew-Black.ttf"

echo "[2/3] Downloading free SFX (Koukaon Labo)..."
curl -fsSL -A "$UA" -e "https://soundeffect-lab.info/" "https://soundeffect-lab.info/sound/button/mp3/cursor1.mp3" -o "$PUBLIC_DIR/sfx/page.mp3"
curl -fsSL -A "$UA" -e "https://soundeffect-lab.info/" "https://soundeffect-lab.info/sound/button/mp3/decision22.mp3" -o "$PUBLIC_DIR/sfx/pin.mp3"
curl -fsSL -A "$UA" -e "https://soundeffect-lab.info/" "https://soundeffect-lab.info/sound/button/mp3/decision24.mp3" -o "$PUBLIC_DIR/sfx/pon.mp3"
curl -fsSL -A "$UA" -e "https://soundeffect-lab.info/" "https://soundeffect-lab.info/sound/button/mp3/cursor2.mp3" -o "$PUBLIC_DIR/sfx/switch.mp3"

echo "[3/3] Downloading default lo-fi BGM (BGMer: Haguruma no Yuuutsu)..."
curl -fsSL -A "$UA" "https://bgmer.net/wp-content/uploads/2024/05/446_BPM90.mp3" -o "$PUBLIC_DIR/bgm/haguruma_no_yuuutsu.mp3"

echo "[DONE] All fonts, SFX, and BGM downloaded to $PUBLIC_DIR"
