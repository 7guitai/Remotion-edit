# 父の通帳と、知らない女（ちょこっと日和ショート、115秒）

大人向けに作り直した1本。素材は いらすとや（20点以内、サムネ込み）、背景 みんちりえ、声 VOICEVOX（ずんだもん=3、四国めたん=2）、BGM 蒲鉾さちこ「微かな光」。素材は含まない。

`get.py` で絵を `raw/` に取得、`prep.py` で縁取り・喪服の色替え・口パク画像、`voice.py`（VOICEVOX :50021）、`node shot.cjs <出力先> cuts` で確認、`all.sh` で書き出し、`node thumb.cjs` でサムネイル。車の絵と車内の背景は `hyperframes/gosa` と共通。

## 素材の取得元

いらすとや（`python3 get.py 一覧.jpg` に続けて渡す。取得済みの原画とハッシュが一致した記事から起こした引数）:

```
"ob1=お婆さん 表情=おばあさんのイラスト「笑った顔" "ob2=お婆さん 表情=おばあさんのイラスト「驚いた顔" \
"oj1=おじさん 表情=おじさんの表情のイラスト「笑った顔" "oj2=おじさん 表情=おじさんの表情のイラスト「驚いた顔" \
"iei=遺影=お爺さんの遺影" "butu=仏壇=仏壇のイラスト" "den=電柱=電柱のイラスト（１本）" "mama=スナックのママ=バー・スナックのママ"
```

記事: [ob1](https://www.irasutoya.com/2012/06/blog-post_27.html) / [ob2](https://www.irasutoya.com/2013/04/blog-post_7541.html) / [oj1](https://www.irasutoya.com/2013/10/blog-post_3448.html) / [oj2](https://www.irasutoya.com/2013/06/blog-post_1667.html) / [iei](https://www.irasutoya.com/2014/11/blog-post_65.html) / [butu](https://www.irasutoya.com/2015/01/blog-post_676.html) / [den](https://www.irasutoya.com/2018/09/blog-post_899.html) / [mama](https://www.irasutoya.com/2014/04/blog-post_9934.html)

車（car.png）、背景（tatami, street, in_car, rouka）、BGM「微かな光」（蒲鉾さちこ、OpenTracks）、効果音は、元のURLと曲番号の記録が残っていない。実ファイルはプロジェクトの共有フォルダ `chokotto/tsucho/src/assets/` にある。背景 counter は使わなくなった（店内と庭は `scene.js` で描画）。
