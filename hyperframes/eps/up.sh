#!/bin/bash
# up.sh <ep> <emoji> <publishAtUTC>
e=$1; em=$2; at=$3
cd /home/user/hf/eps
K=/home/user/Remotion-edit/story-kit-v2/out
title="$em$(python3 -c "import sys;sys.path.insert(0,'.');from meta import M;print(M['$e'][0])")"
python3 -c "import sys;sys.path.insert(0,'.');from meta import desc;open('$K/hf-ep$e-description.txt','w').write(desc('$e'))"
cp ep${e}_final.mp4 $K/hf-ep$e-share.mp4; cp ep${e}_thumb.jpg $K/hf-ep$e-thumb.jpg
bash /tmp/upsched.sh hf-ep$e "$title" $at "ちょこっと日和,2ch,スカッと,ずんだもん,四国めたん,創作" 2>&1 | tail -3
mkdir -p /mnt/project-files/chokotto/hf-pack1 && cp ep${e}_final.mp4 /mnt/project-files/chokotto/hf-pack1/ep$e.mp4 && cp ep${e}_thumb.jpg /mnt/project-files/chokotto/hf-pack1/ep$e-thumb.jpg
