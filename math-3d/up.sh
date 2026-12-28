#!/bin/bash
# bash up.sh <id> "題名" "2027-01-01T07:00:00+09:00" "ファイル名"  … 共有フォルダに控えを置いて、予約する
set -e;cd "$(dirname "$0")";P=/mnt/project-files/math/$1;mkdir -p $P/src;cp out/$1.mp4 "$P/$4.mp4";cp videos/$1/{scene.js,mix.py,script.json,timing.json} $P/src/;cp videos/$1/description.txt $P/
cd /home/user/Remotion-edit;bash .agents/upload.sh math $OLDPWD/out/$1.mp4 "$2 #Shorts" $OLDPWD/videos/$1/description.txt - $3 2>&1|grep -E "ID|SCHED|rror"|tee -a /tmp/up.log
