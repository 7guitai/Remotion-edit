---
name: konoha-explainer
description: 「コノハのAI工作室」の横型解説動画（AIで作る・試すを見せる2〜4分）を作るときに使う。「コノハの動画」「AI工作室の新作」など。
---
# コノハのAI工作室

図を左、コノハを右に置き、極太の字幕で話す横型 1920x1080 の解説。声は春日部つむぎ（8）。道具は `explainer/`。
まだYouTubeチャンネルが無い。**完成したら動画ファイルを渡して終わり**で、アップロードはしない。

## 決まり
- 実際にやったことだけを見せる。画面、コード、記録、数字は本物を使う。
- 冒頭15秒は文字カードを2〜3秒ごとに切り替え、見て得られることを先に言う。約束したことには最後に必ず答える。
- 効果音は少なめ（自動で4秒に1回まで）。声の山場は `pitch` と `intonation` で行ごとに変える。
- 絵はコノハの用意済みポーズだけを使う（idle, point, cheer, surprise, sad）。無いポーズは近い絵と記号に自動で置き換わる。

## 手順（一番上で `. .agents/env.sh` をしてから）
1. `bash .agents/prepare.sh konoha`。素材が無いと出たら、ユーザーに追加を頼む。
2. `explainer/README.md` の「台本の書き方」を読み、`explainer/episodes/ep01.json` を見本に `episodes/<id>.json` を書く。
3. 見せる実画面を `explainer/public/shots/` に置き、台本では `shots/名前.png` で呼ぶ。ep01〜03 の画面は `scripts/make_shots.py` で作った。このスクリプトは元の記録ファイルが無いと動かないので、書き方の参考にする。
4. `cd explainer && python3 scripts/build.py <id>`（声と時間軸）。
5. `node scripts/stills.mjs <id> 60,400,900,…` → `out/stills/` を全部見て直す。
6. `python3 scripts/build.py <id> --render` → `out/<id>.mp4`。3分の動画で10分前後。音だけ直したときは `--remix`。
7. `python3 scripts/thumb.py <id>` → サムネと概要欄。
8. 1回だけ `review-brief.md` の基準で自分で見直し、重要な所を直して渡す。採点を何度も繰り返さない（以前、7.7点付近で伸びが止まった）。
