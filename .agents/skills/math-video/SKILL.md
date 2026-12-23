---
name: math-video
description: YouTube「直感が裏切る数学」のショート（どっち？型、AIニュースを数字で読む型）と、方眼紙の図解ロング（歴史・院試対策）を作るときに使う。「数学ショート作って」「数学チャンネルのロング」など。
---
# 直感が裏切る数学

コマンドはリポジトリの一番上で実行し、先に `. .agents/env.sh` をする。

## A. ショート（縦、60秒前後）

黒背景、明朝、金の数字。先生（青山龍星 13）と生徒（ずんだもん 3）の掛け合い。

**企画の決まり**
- 題名は15〜20字で、答えを言わない。「AとB、先に出るのはどっち？」の型。定理名を題名に付けない。
- 答えが2つに割れる問題を選ぶ。直感が外れる理由を、図の動きで見せる。最後はもう1問出して終わり、答えは概要欄の下の方に書く。
- 計算は必ずPythonの全列挙か乱数で確かめてから台本にする。
- AIニュースを扱うときは公式の資料だけを使い、数字の画面を見せて計算してみせる。

**手順**
1. `bash .agents/prepare.sh math`、`bash .agents/upload.sh list math` でかぶりを見る。
2. `src/math-shorts/20261211-v2-coin-race.json` と `CoinRace.tsx` を写して新しいidにする（ニュース型は `20261219-gemini-helium.json` と `GeminiHelium.tsx`）。`src/math-shorts/index.ts` に登録する。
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
