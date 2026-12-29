---
name: math-video
description: YouTube「直感が裏切る数学」のショート（3Dで見せる学校の記号・決まり）と、方眼紙の図解ロング（歴史・院試対策）を作るときに使う。「数学ショート作って」「数学チャンネルのロング」など。AIの仕組みやAIの新モデルを解説するショートは ai-short を使う。
---
# 直感が裏切る数学

コマンドはリポジトリの一番上で実行し、先に `. .agents/env.sh` をする。

## A. ショート（縦、45〜60秒）＝3D型

`math-3d/`。2026-12-28 にユーザーが「この方針で伸ばしていこう。クオリティあげてこ。1日二本で」と決めた型。投稿は 7:00 と 19:00。
見本は `videos/zero`（0で割る）と `videos/pyth`（三平方の定理）。

**企画の決まり**
- 学校でみんなが覚えたのに、意味は知らない記号や決まりを1つ選ぶ。題名は「a²＋b²＝c²って、結局なに？」のように、その記号をそのまま出す。
- 本物の物1つ（水槽、機械、階段）で最後まで説明する。物は毎回変える。前の動画の筋や場面を写さない。
- 選ぶ前に Data API で、同じ題の動画がほかで伸びているか、チャンネルで済んでいないかを見る。
- 流れ: 0秒で物がもう動いている → 種明かし → 「でも、なんで？」 → 図を動かして本当の理由 → 何の役に立つか → 次の題を予告して登録。
- 予告した題は、次の動画で必ず作る。
- 計算は確かめ、歴史や使い道は資料を1つ見て、概要欄に載せる。

**見た目の決まり**
- 地は氷色、字は紺。赤橙＝プラス・答え、青＝マイナス・水。ほかの色を足さない。
- 上（y 300〜500）に大きい式、下（y 1510）に字幕。40pxより小さい字、進みの棒、枠つきの札は使わない。
- 同じ画が2秒より長く止まらないようにする。言葉の区切りでカメラを寄せるか切り替える。
- 声はめたん（説明）とずんだもん（驚き・質問）。立ち絵は出さず、白い棒人間が演じる。

**手順**
1. `bash .agents/prepare.sh math-3d`、`bash .agents/upload.sh list math`
2. `videos/<id>/script.json` を書く。行は `[声 z か m, 場面id, 字幕, 読み]` で、`/` が字幕の切れ目。`bgm` は OpenTracks の番号。毎回変え、`python3 chokotto/tools/bgm.py check 番号` で「利用条件有」でないことを見る。
3. `cd math-3d; python3 voice.py <id>`。出てくるカナを全行読む（三平方→「サンヘイホー」のように直す）。
4. `videos/<id>/scene.js` を書く。場面は `[id, 始まり, t=>3D, t=>字]`。`A(id)` は行の始まり、`P(id,n)` は字幕n個目の時刻、`put` は棒人間、`tx` `eq` は字、`look` はカメラ。どのコマも t だけで決まるように書く（4つに分けて順番ばらばらに描く）。
5. `bash st.sh <id> 見る.jpg 0,1.5,3 8` で、1秒おきに全場面を見る。字と物の重なり、右下の人物の切れを直す。
6. `videos/<id>/mix.py` で、絵の動きに音を合わせる（`big` 大きな場面、`tap` 字、`pick` 物、`air` 切り替え）。
7. `bash make.sh <id>` → `out/<id>.mp4`（約2分、10MB前後）。一部を直したときは `/tmp/m3d/<id>/` のそのコマを消して `bash make.sh <id> keep`。
8. `ffmpeg -i out/<id>.mp4 -vf "fps=1,scale=200:-1,tile=12x5"` で通しを見てから、`description.txt` を書いて上げる。

**まとめて作るとき**
- `bash queue.sh` を裏で動かし、書き出したい id を `/tmp/m3dq` に1行ずつ足す（終わりは `/tmp/m3dq.log`）。`bash desc.sh <id> "曲名／作曲者" "#タグ" < 本文` で概要欄、`bash up.sh <id> "題名" 2027-01-01T07:00:00+09:00 "ファイル名"` で予約。
- 使い回せる小物は `props.js`（食パン、車、タイヤ、自転車、人の群れ `crowd`、ピザ `pizza`）。新しく作った物もここへ足す。
- 角度は「º」（「°」は全角の幅になる）。見出しに使う字は全部 `await fonts('…')` に入れる（ないと細い字になる）。読みの「3.14」は「サンテンイチヨン」とカタカナで書く。字幕の中の `/` は `¦` と書く。
- 見出しが2行で分数があるときは、1行目 y 285、2行目 y 520 前後。
- 題は「授業で書かされたのに、何をしろという記号か知らない」ものが強い。物は最後まで1つ。終わりの前に「つまり〇〇は、△△しろ」を1文で言う。
- 最初の一言は、記号の名前ではなく、見る人の困りごとか矛盾にする。言い方は毎回変える。
- 予約の前に `bash freeze.sh out/<id>.mp4`。2秒以上止まる所が出たら、目で見て、カメラか指す動きを足す。
- 同じ日の2本は、1つだけ変えて比べる（最初は長さ。50秒前後と80〜100秒）。変えた点を控える。

### 前の型（どっち？型）
頼まれたときだけ作る。黒背景、明朝、金の数字。先生（青山龍星 13）と生徒（ずんだもん 3）の掛け合い。

**企画の決まり**
- 題名は15〜20字で、答えを言わない。「AとB、先に出るのはどっち？」の型。定理名を題名に付けない。
- 答えが2つに割れる問題を選ぶ。直感が外れる理由を、図の動きで見せる。最後はもう1問出して終わり、答えは概要欄の下の方に書く。
- 計算は必ずPythonの全列挙か乱数で確かめてから台本にする。
- AIの解説やニュースは、この型ではなく `.agents/skills/ai-short/SKILL.md` で作る。

**手順**
1. `bash .agents/prepare.sh math`、`bash .agents/upload.sh list math` でかぶりを見る。
2. `src/math-shorts/20261211-v2-coin-race.json` と `CoinRace.tsx` を写して新しいidにする。`src/math-shorts/index.ts` に登録する。
   - `slides[].who` は `t`（先生）か `s`（生徒）。`text` が字幕、`speech` が読み。
3. 声だけ先に作る: `bash chokotto/tools/voicevox.sh; python3 scripts/generate_voice.py <id> --engine voicevox`。声の長さで絵の時刻が決まる。
4. 静止画で全場面を見る: `bash scripts/render_math_stills.sh <id> out/stills 30 200 400 …`。`out/stills/sheet.png` を目で見て、字の重なり、答えの先出し、右170px・下250pxの文字を直す。
5. 書き出し: `bash scripts/make_math_short.sh <id>` → `out/<id>.mp4` と `out/<id>-description.txt`。
6. 上げる: `bash .agents/upload.sh math out/<id>.mp4 "題名 #Shorts" out/<id>-description.txt -`。

## B. 方眼紙の図解ロング（横、1章5〜6分）

`dsa-explainer/`。データ構造の歴史（全10章）、論理回路（全9パート）、TCP/IP を作った型。

- 声は青山龍星 13、速さ1.12。BGMは「歯車の憂鬱」から変えない。
- 台本は `briefs/<id>.json`。見本は `dsa_ch8v3.json`（木やグラフ）、`dsa_ch4v2.json`（並べ替え）、`logic_p1.json`。台本を頼むときの書き方は `gemini/ch10-request.md`。
- 図の種類: TitleCover, BigStatement, Timeline, StepTrace, CompareStack, AnatomyBox, SummaryTable, NumeralCompare, PioneerProfile, ArrayStrip, TreeDiagram（`src/templates/`）。要素の `at` は「何番目の語りで出すか」。

**守ること**
- 年号、人名、発明の経緯は一次資料か百科事典で確かめる。諸説あるものはそう言う。
- 語る前に答えや箇条書きを見せない。空の枠だけの画面を作らない。
- 読み（`speech`）は漢字を残す。ひらがなに開きすぎるとアクセントが崩れる。例外: 単独の「値」→あたい（価値・数値はそのまま）、「100万件」→ひゃくまんけん、グラフの「辺」→へん、「札」→ふだ、「真か偽か」→しんかぎか。「・」と「」は読みから消す。
- 全行のカナは、`curl -s -X POST -G "http://127.0.0.1:50021/audio_query" --data-urlencode "text=…" -d speaker=13` の `kana` で見る。

**手順**
1. `bash .agents/prepare.sh math-long`
2. `cd dsa-explainer`。`STILLS_ONLY=1 python3 scripts/build_video.py briefs/<id>.json` → `out/<id>-stills/` を全部見て直す（`ONLY=場面id` で一部だけ）。
3. `CONC=4 python3 scripts/build_video.py briefs/<id>.json` → `out/<id>-final.mp4`、`-thumb.png`、`-sheet.png`
4. `python3 scripts/evaluate_video.py <id>` で解像度・音量などの6項目を確かめる。
5. 概要欄（目次、参考にした資料、VOICEVOX:青山龍星、BGM「歯車の憂鬱」BGMer、効果音ラボ）を `out/<id>-description.txt` に書き、一番上に戻って `bash .agents/upload.sh math …`。

複数の章をつないだ総集編のサムネは `thumbs/compilation-v3.html` を書き換えて撮る。

## C. 1時間の完全解説（`src/math-long/SceneLong.tsx`）
`ai-math-long.json` が見本。声だけで約30分、書き出しに1時間半ほどかかり、15000コマずつに分けないと落ちる。頼まれたときだけ作る。道具は `scripts/build_long_audio.py`、`build_long_mix.py`、`annotate_long_reveals.py`、`make_long_description.py`。
