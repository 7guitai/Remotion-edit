#!/bin/bash
export HYPERFRAMES_RENDER_DETACHED=1
cd /home/user/hf/eps
for e in "$@"; do
  [ -f ep${e}_final.mp4 ] && continue
  (cd ep$e && npx hyperframes render -w 3 -o /home/user/hf/eps/ep${e}_raw.mp4 > /tmp/r$e.log 2>&1)
  ffmpeg -v error -y -i ep${e}_raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k ep${e}_final.mp4
  echo "$e done $(date +%T)" >> /tmp/queue.log
done
