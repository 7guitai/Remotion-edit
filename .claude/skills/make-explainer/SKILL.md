---
name: make-explainer
description: 新チャンネル「コノハのAI工作室」の横型解説動画（図を左・ミニキャラを右・極太字幕、参考=かぷぷ「AIで動画編集する！やり方全部見せます」型）を台本JSONから作る。「工作室の動画を作って」「解説動画の新しい回」と言われたときに使う。
---

# 工作室の解説動画を作る

パイプラインは `explainer/`（README.md に詳細）。**Mac では絶対にレンダリングしない**（クラウドVMかZenbookで）。

## 手順
1. 台本を書く：`explainer/episodes/<id>.json`。ep01〜03 を見本にする。
   - 冒頭 `intro` は3〜5枚、1枚1.5〜2.5秒。0秒目に「ありえない一言／数字」を出す（ショート分析で伸びた型）。
   - 1行＝字幕1つ。字幕は1行18字以内、強調は `{語}`。読み間違えそうな語は `say` にカナで書く。
   - 数字・事実はメモリ（/channel_private/growth-notes.md 等）や実データで確認できるものだけ。作り話の数字を出さない。例を出すときは「たとえば」と明示。
   - 図は字幕2〜4本ごとに切り替える。`reveal`/`active` で1つずつ見せる。
2. VOICEVOX を起動：`sudo dockerd &` → `sudo docker run -d --network host voicevox/voicevox_engine:cpu-latest`
3. `cd explainer && npm ci && python3 scripts/build.py <id>`（音声とタイムライン）
4. 静止画で確認：`npx remotion bundle src/index.ts --out-dir=/tmp/bundle` → `npx remotion still /tmp/bundle Episode x.png --frame=N --props='{"id":"<id>","tl":null}' --browser-executable=<chrome-headless-shell>`
5. 書き出し：`python3 scripts/build.py <id> --render` → `out/<id>.mp4`（-14 LUFS を自動確認）。`python3 scripts/thumb.py <id>` でサムネと概要欄。
6. 採点：Mac の agy-ask（Gemini）に `explainer/review-brief.md` で採点させ、総合8点超えまで直す。点数はぶれる（±0.5）ので、指摘の中身で直す。

## 素材を足すとき
- Gemini（agy-ask、Mac）で「style-ref.jpg の画風、純緑#00FF00背景、文字なし」で生成 → `python3 scripts/key_sprites.py icons|chars|bg <dir>`。
- キャラの緑の葉っぱクリップを消さないよう、純緑に近い色だけ抜く設定になっている。
