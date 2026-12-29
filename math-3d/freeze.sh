#!/bin/bash
# 画面が2秒以上ほぼ止まっている所を出す。使い方: freeze_check.sh 動画.mp4 [秒=2]
# 字幕だけ変わる場面は「動いている」と出ることがあるので、出た所は必ず目で見る。
ffmpeg -hide_banner -nostats -i "$1" -an -vf "fps=6,scale=270:-2,freezedetect=n=0.002:d=${2:-2}" -f null - 2>&1 | grep -oE 'freeze_(start|duration): [0-9.]+' | paste - - || true
