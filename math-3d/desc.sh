#!/bin/bash
# bash desc.sh <id> "曲名／作曲者" "#タグ" < 本文  … videos/<id>/description.txt に、本文と決まりの表記を書く
cd "$(dirname "$0")";{ cat;printf '\n声：VOICEVOX:四国めたん、VOICEVOX:ずんだもん\nBGM：%s（OpenTracks）\n効果音：Mixkit\n\n#数学 %s #Shorts\n' "$2" "$3";} > videos/$1/description.txt
