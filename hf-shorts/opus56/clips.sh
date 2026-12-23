#!/bin/bash
# 公式発表ページの実演映像（リポジトリには入れない）から、使う部分だけを30コマ毎秒で切り出す。 clips.sh <mp4のフォルダ> <出力先>
V=$1; O=$2; rm -rf "$O"
cut() { mkdir -p "$O/$1"; ffmpeg -y -v error -ss "$3" -t "$4" -i "$V/$2.mp4" -vf "setpts=PTS/$5,fps=30" -q:v 3 "$O/$1/%04d.jpg"; }
cut syrup fd81d5 4 15.9 1 &
cut p55 8bc835 5 50 6.2 &
cut p56 8da90e 13 47.4 9 &
cut b55 e22eb2 18 36 9 &
cut b56 886fae 15 40 10 &
wait
