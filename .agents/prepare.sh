#!/usr/bin/env bash
# チャンネルごとの準備。何度実行してもよい。
#   bash .agents/prepare.sh ai-short | math-3d | math | math-long | zundamon | konoha | zatsugaku | zatsugaku-long
set -euo pipefail
cd "$(dirname "$0")/.."; R="$PWD"
. .agents/env.sh
deps() { ( cd "$1"; [ -d node_modules/remotion ] || { [ -f package-lock.json ] && npm ci --silent --no-audit --no-fund || npm install --silent --no-audit --no-fund; } ); }
pys() { python3 -c "import $1" 2>/dev/null || python3 -m pip install -q "$2" 2>/dev/null || python3 -m pip install -q --break-system-packages "$2"; }
fetch() { [ -s "$1" ] || { mkdir -p "$(dirname "$1")"; curl -fsSL --retry 3 -A Mozilla -e https://soundeffect-lab.info/ -o "$1.tmp" "$2" && mv "$1.tmp" "$1"; }; }
gfont() { [ -s "$1" ] || { local u; u=$(curl -fsSL "https://fonts.googleapis.com/css2?family=$2" | grep -o 'https://[^)]*\.ttf' | head -1); fetch "$1" "$u"; }; }
bgm() { [ -s "$1" ] || ( local d; d=$(mktemp -d); cd "$d"; python3 "$R/chokotto/tools/bgm.py" get "$2" "${3:-1}"; mkdir -p "$(dirname "$1")"; mv bgm.mp3 "$1"; ); }
case "${1:-}" in
ai-short)
  ( cd hf-shorts; [ -d node_modules/hyperframes ] || npm ci --silent --no-audit --no-fund )
  bash .agents/assets.sh zunda; bash hf-shorts/tools/se.sh ;;
math-3d) bash math-3d/get.sh ;;
math) deps . ;;
math-long)
  deps dsa-explainer
  [ -s dsa-explainer/public/bgm/haguruma_no_yuuutsu.mp3 ] || bash dsa-explainer/scripts/fetch_assets.sh dsa-explainer ;;
zundamon)
  deps zundamon; bash .agents/assets.sh zunda; P=zundamon/public
  gfont $P/fonts/NotoSansJP-Medium.ttf 'Noto+Sans+JP:wght@500'; gfont $P/fonts/NotoSansJP-Bold.ttf 'Noto+Sans+JP:wght@700'; gfont $P/fonts/NotoSerifJP-Bold.ttf 'Noto+Serif+JP:wght@700'
  cp -n public/fonts/MPLUSRounded1c-*.ttf $P/fonts/ 2>/dev/null || true
  ( cd zundamon && python3 scripts/download_assets.py | grep -E 'FAIL|URLなし' || true ) ;;
konoha)
  deps explainer; bash .agents/assets.sh konoha; python3 explainer/scripts/fetch_audio.py ;;
zatsugaku)
  pys soundfile soundfile
  # 下見用の Blender（Colab と同じ 4.5.4）。本番の全フレームは Colab のGPUで描く
  BL="$HOME/.cache/blender"; [ -x "$BL/blender" ] || { mkdir -p "$BL"; curl -fsSL --retry 3 https://download.blender.org/release/Blender4.5/blender-4.5.4-linux-x64.tar.xz | tar xJ -C "$BL" --strip-components=1; }
  "$BL/blender" -b --version >/dev/null 2>&1 || { S=""; [ "$(id -u)" -ne 0 ] && S=sudo; $S apt-get update -qq; $S apt-get install -y -qq libxi6 libxkbcommon0 libsm6 libxrender1 libgl1 libegl1 libxxf86vm1 libxfixes3; }
  # BGM: 2:23 AM（13494）と 10℃（12420）。make_audio.py は <動画>/assets_bgm/bgm.wav を読む
  B="$R/cg-lab/.bgm"; bgm "$B/223am.mp3" 13494; bgm "$B/10c.mp3" 12420
  for d in cg-lab/*/; do d="${d%/}"; f="$d/audio/make_audio.py"; [ -f "$f" ] && grep -q 'assets_bgm/bgm.wav' "$f" || continue
    [ -s "$d/assets_bgm/bgm.wav" ] && continue; mkdir -p "$d/assets_bgm"
    grep -q '「10℃」' "$f" && s=10c || s=223am
    ffmpeg -v error -y -i "$B/$s.mp3" -ar 48000 -ac 2 "$d/assets_bgm/bgm.wav"; done ;;
zatsugaku-long)
  pys soundfile soundfile; bash .agents/assets.sh zunda; A="$R/cg-lab/.long"
  S=https://soundeffect-lab.info/sound/anime/mp3
  # 台本での名前=効果音ラボのファイル名（似た音を割り当てた。差し替えてよい）
  for m in drumroll=drum-roll1 rollend=roll-finish1 quiz_q=question1 switch=sceneswitch1 jajan=jajean1 jean=jean1 chanchan=chan-chan1 kira=kira1 kirakira=shine1 shock=shock1 odoroku=surprise1 pa=pa1 piko=blink1 hirameki=kira2 shakin=eye-shine1 tsukkomi=tsukkomi-1 manuke=stupid2 manuke2=stupid3 correct=correct1 wrong=incorrect1 dodon=don-1 impact=text-impact1 me_ten=dizzy1 nyu=nyu1 tsuru=slide1 pokupoku=puyon1; do
    fetch "$A/se/${m%%=*}.mp3" "$S/${m#*=}.mp3" || echo "取れなかった効果音: $m"; done
  bgm "$A/bgm/nandeshou.mp3" 710; bgm "$A/bgm/kaeru.mp3" 568; bgm "$A/bgm/honwaka.mp3" 1854
  for d in cg-lab/long-*/; do d="${d%/}"; [ -e "$d/assets" ] || ln -s ../.long "$d/assets"; mkdir -p "$d/remotion/public/audio"
    ln -sfn "$R/zundamon/public/characters" "$d/remotion/public/chars"; done ;;
*) sed -n 2,3p "$0"; exit 1 ;;
esac
case "$1" in zatsugaku) ;; *) bash chokotto/tools/voicevox.sh ;; esac
echo "準備OK: $1   （コマンドの前に  . .agents/env.sh  を実行する）"
