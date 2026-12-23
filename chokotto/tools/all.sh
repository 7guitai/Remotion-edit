#!/usr/bin/env bash
# エピソードのフォルダで実行: bash ../../tools/all.sh  → out/<id>.mp4
set -euo pipefail
T="$(cd "$(dirname "$0")" && pwd)"; ID="$(basename "$PWD")"; mkdir -p out
python3 "$T/pack.py"; python3 mix.py
N=$(python3 -c "import re;print(int(float(re.search(r'END=([\d.]+)',open('lines.js').read())[1])*30))")
P=${JOBS:-$(nproc)}; [ "$P" -gt 4 ] && P=4; Q=$(((N+P-1)/P)); pids=()
rm -f out/p*.mp4; : > out/l.txt
for ((i=0;i<P;i++)); do a=$((i*Q)); e=$(((i+1)*Q)); [ $e -gt $N ] && e=$N; [ $a -ge $e ] && continue
  node "$T/render.cjs" $a $e out/p$i.mp4 & pids+=($!); echo "file 'p$i.mp4'" >> out/l.txt; done
for p in "${pids[@]}"; do wait "$p"; done   # 1つでも失敗したら止まる
ffmpeg -v error -y -f concat -safe 0 -i out/l.txt -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "out/$ID.mp4"
rm -f out/p*.mp4 out/l.txt out/mix.f32
F=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "out/$ID.mp4")
echo "out/$ID.mp4  コマ数 $F（予定 $N）  $(du -h "out/$ID.mp4" | cut -f1)"
[ $((N-F)) -le 2 ] || { echo "コマが足りません。最後が切れています"; exit 1; }
