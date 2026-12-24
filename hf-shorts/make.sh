#!/usr/bin/env bash
# 声 → 音 → 組み立て → 確認用の静止画 → 書き出し
#   bash hf-shorts/make.sh <id> voice    台本を変えたとき。声を作り直し、読みのカナを出す
#   bash hf-shorts/make.sh <id> check    絵や音を変えたとき。全ページの静止画 out/sheet-*.jpg と自動の検査
#   bash hf-shorts/make.sh <id> render   out/<id>.mp4 を書き出し、長さ・音量・大きさを確かめる
set -euo pipefail
cd "$(dirname "$0")"; ID="${1:?id}"; DO="${2:?voice / check / render}"; [ -f "$ID/script.json" ] || { echo "$ID がありません"; exit 1; }
. ../.agents/env.sh; mkdir -p "$ID/out"
CH="${CHARACTERS_DIR:-$PWD/../zundamon/public/characters}"
voice() { bash ../chokotto/tools/voicevox.sh; python3 tools/voice.py "$ID"; }
sound() {
  N=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1])).get("bgm",23353))' "$ID/script.json"); B="tools/bgm/$N.mp3"
  [ -s "$B" ] || { mkdir -p tools/bgm; ( T=$(mktemp -d); R=$PWD; cd "$T"; python3 "$R/../chokotto/tools/bgm.py" get "$N"; mv bgm.mp3 "$R/$B" ); }
  cp "$B" "$ID/bgm.mp3"; ( cd "$ID" && python3 mix.py )
}
case "$DO" in
voice) voice ;;
check|render)
  [ -s "$ID/voice/00.wav" ] || voice
  [ -f "$ID/clips.sh" ] && [ ! -d "$ID/clips" ] && bash "$ID/clips.sh"
  sound; python3 tools/build.py "$ID" node_modules "$CH"
  if [ "$DO" = check ]; then node tools/check.cjs "$ID"; exit; fi
  node tools/check.cjs "$ID" --quiet
  [ -n "${REMOTION_BROWSER:-}" ] && export PRODUCER_HEADLESS_SHELL_PATH="$REMOTION_BROWSER"
  O="$ID/out/$ID.mp4"; HYPERFRAMES_NO_TELEMETRY=1 npx --no-install hyperframes render "$ID/build" -o "$O" --crf 23 -w "$(( $(nproc) > 4 ? 4 : $(nproc) ))" --quiet > "$ID/out/render.log" 2>&1 || { tail -20 "$ID/out/render.log"; exit 1; }
  ffmpeg -v error -i "$O" -f null -
  python3 - "$O" "$ID/timing.json" <<'PY'
import json,re,subprocess,sys,os
f,t=sys.argv[1:];d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]));T=json.load(open(t))['total']
e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]);P=float(re.findall(r'Peak:\s+(-?[\d.]+)',e)[-1]);M=os.path.getsize(f)/1e6
bad=[m for c,m in((abs(d-T)>.3,f'長さが台本とずれている {d:.1f}/{T:.1f}秒'),(not -17<I<-12.5,'音量が外れている（目安 -15 LUFS）'),(M>20,'20MBを超えている'),(d>150,'150秒を超えている')) if c]
print(f'{f}  {d:.1f}秒  {M:.1f}MB  {I} LUFS  最大 {P} dB');[print('直す:',m) for m in bad];sys.exit(bool(bad))
PY
  ;;
*) sed -n 2,6p "$0"; exit 1 ;;
esac
