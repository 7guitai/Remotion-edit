#!/usr/bin/env bash
# 2 パスの loudnorm で音量をそろえる（映像はコピーせず、共有用に圧縮も同時に行う）
#   bash scripts/loudnorm.sh <入力.mp4> <出力.mp4> <目標LUFS>
set -euo pipefail
IN="$1"; OUT="$2"; I="${3:--14}"
FF="$(command -v ffmpeg || ls node_modules/@remotion/compositor-*/ffmpeg 2>/dev/null | head -1)"
J=$("$FF" -hide_banner -nostats -i "$IN" -af "loudnorm=I=$I:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
AF="loudnorm=I=$I:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=192000,alimiter=limit=0.8:level=disabled,aresample=48000"
"$FF" -y -loglevel error -i "$IN" -c:v libx264 -crf 26 -pix_fmt yuv420p -af "$AF" -ar 48000 -c:a aac -b:a 160k -movflags +faststart "$OUT"
