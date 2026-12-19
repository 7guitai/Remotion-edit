#!/bin/bash
f=ep$1_final.mp4; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)
L=$(ffmpeg -nostats -i $f -af ebur128 -f null - 2>&1 | grep -A1 "Integrated" | grep "I:" | awk '{print $2}')
ffmpeg -v error -y -sseof -0.4 -i $f -frames:v 1 -vf scale=180:-1 /tmp/end_$1.png
echo "$1 dur=$d LUFS=$L"
