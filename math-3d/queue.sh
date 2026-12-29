#!/bin/bash
# /tmp/m3dq に書いた id を上から順に書き出す（1行1id）。結果は /tmp/m3dq.log
cd "$(dirname "$0")";touch /tmp/m3dq
while true;do id=$(sed -n 1p /tmp/m3dq);[ -z "$id" ]&&{ sleep 5;continue;};sed -i 1d /tmp/m3dq;echo "== $id $(date +%T)";timeout 900 bash make.sh $id 2>&1|tail -4;echo "== done $id $(date +%T)";done >>/tmp/m3dq.log 2>&1
