#!/usr/bin/env bash
# この動画の素材を取り直す（素材は再配布できないので、取得元だけを残す）
set -euo pipefail
cd "$(dirname "$0")"; T=../../tools; bash $T/link.sh
# 名前=検索語=題名の一部。raw/<名前>_<番号>.png に入る。複数枚の記事は 0 が一覧画像
python3 $T/get.py out/raw.jpg 'ob1=お婆さん 表情=おばあさんのイラスト「笑った顔' 'ob2=お婆さん 表情=おばあさんのイラスト「驚いた顔' \
  'oj1=おじさんの表情=おじさんの表情のイラスト「笑った顔' 'oj2=おじさんの表情=おじさんの表情のイラスト「驚いた顔' \
  'iei=お爺さん 遺影=お爺さんの遺影' 'butu=仏壇=仏壇のイラスト' 'den=電柱=電柱のイラスト（１本）' 'mama=スナック ママ=バー・スナックのママ' 'car=乗用車=乗用車のイラスト'
python3 -c "from PIL import Image;im=Image.open('raw/car_0.png').convert('RGBA');im.crop(im.getbbox()).save('img/car.png')"
bash $T/bg.sh tatami=tatami_tv_1 in_car=in_car_1 street=residential_street_1 counter=counter_1 rouka=house_hallway_1
[ -s bgm.mp3 ] || python3 $T/bgm.py get 23986
