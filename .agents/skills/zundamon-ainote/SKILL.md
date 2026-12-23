---
name: zundamon-ainote
description: YouTube「ずんだもんのAIノート」の縦型の実演ショートと、横型の実演ロングを作るときに使う。「AIノートのショート」「AIで試してみた動画」など。
---
# ずんだもんのAIノート

実際のAIの画面を録画し、ずんだもん（3）と四国めたん（2）が「やってみた」を見せる。道具は `zundamon/`。
コマンドの前に、リポジトリの一番上で `. .agents/env.sh` をする。

## 事実の決まり（いちばん大事）
- 画面、答え、数字は録画のとおりに書く。作り物の画面や答えを出さない。
- 製品の説明は公式の資料で確かめ、概要欄にURLを書く。噂と、出典のない投稿は使わない。「最強」「ヤバい」で煽らない。限界や注意を1つ入れる。

## 実演ショートの型（25〜40秒）
- 1行目（0秒）に結論を出す。そのとき画面はもう動いている。
- 流れ: 結論 → 質問を入れる所 → 答え（赤い枠とラベル）→ もう一度試す → 結果のまとめ → しくみ1枚 → コツ1枚。
- 「フォローして」は入れない。立ち絵は字幕の箱の下に置き、重ねない。
- 「Lv.1→Lv.3」の型は廃止した。作らない。

## 手順
1. `bash .agents/prepare.sh zundamon`。素材が見つからないと出たら、ユーザーに素材の追加を頼む。立ち絵を別の絵で代用しない。
2. `bash .agents/upload.sh list zundamon` でかぶりを見る。
3. **録画**: 1600x900 のブラウザ画面を mp4 で撮り、`zundamon/public/capture/` に置く。最後の1コマも `…_final.png` で保存する。
   - ログインの要らない公式の画面は、Playwright の `recordVideo` で撮れる。
   - ChatGPT はクラウドの機械からだと確認画面で止まることがある。回避しようとせず、ユーザーに画面録画をもらう。個人情報が映っていないかを確かめる。
4. **台本**: `zundamon/drafts/build_jitsuen_02.py` を写して書き換える。`L(話者, セリフ, 画面, …)` の1行が1つの字幕。`focus` は拡大する範囲、`marks` は赤い枠で、どちらも録画に対する割合 `[x, y, 幅, 高さ]`。`at` は録画の何秒目から見せるか。
   実行すると `src/episodes/<id>.json` ができる。`src/episodes/index.ts` に登録する。
5. `cd zundamon`、`python3 scripts/generate_voice.py <id> --engine voicevox`。読みは JSON の `readings` で直す。
6. 静止画で全場面を見る: `npx remotion still <id> out/check.png --frame=N ${REMOTION_BROWSER:+--browser-executable=$REMOTION_BROWSER}`。答えの文字が枠の中で切れていないか、字幕が語の途中で折れていないかを見る。
7. 書き出し: `npx remotion render <id> out/raw.mp4 --concurrency=4 ${REMOTION_BROWSER:+--browser-executable=$REMOTION_BROWSER}`
   音量を整える: `ffmpeg -y -i out/raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k out/<id>.mp4`
8. `python3 scripts/make_description.py <id>` → `out/<id>-description.txt`。
9. 一番上に戻って `bash .agents/upload.sh zundamon zundamon/out/<id>.mp4 "題名 #Shorts" zundamon/out/<id>-description.txt -`。

## ロング（7〜10分、頼まれたとき）
実演 → しくみ → もう一度実演 → コツ。見本は `drafts/build_deck_v2.py`（録画の位置は `deck_v2_capture.json`）。物語形式は `build_ai_no_shinjin.py` で、作り話と画面に書く。

細かい仕様は `zundamon/KNOWHOW.md`。
