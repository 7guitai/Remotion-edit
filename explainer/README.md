# explainer（新チャンネル「コノハのAI工作室」用の解説動画パイプライン）

参考動画「【Claude Code】AIで動画編集する！やり方全部見せます」（かぷぷ | Midnight Cupcakes）の**作りの型**だけを取り入れ、
絵・キャラ・音はすべてオリジナル／フリー素材で作る。台本 JSON 1枚から 1920x1080 の解説動画を書き出す。
レンダリングはクラウド（またはZenbook）で行う。**Mac では書き出さない。**

## 参考動画から取り入れた型
| 要素 | 実装 |
|---|---|
| 冒頭0〜15秒：極太の文字カードを2〜3秒ごとに切替 | `intro`（sunburst / zoom(集中線) / stripes / dots / confetti）＋タイトルカード |
| 図を左、キャラを右で話す（全体のほとんど） | `side` テンプレート＋図13種 |
| キャラが大きく話す（あいさつ・まとめ） | `bigtalk` / `outro`（背景イラスト＋登録の呼びかけ） |
| 見出し（斜めストライプの帯＋番号） | `heading`（左上に章タグ、上端に進行バー） |
| 白い極太字幕＋紺の太フチ、`{語}`は黄色 | `Subtitle`（M PLUS Rounded 1c Black） |
| 字幕ごとに図がポップで切替、効果音多め | build.py が図の種類ごとに効果音を自動で付ける |
| 効果音は声より6〜8dB下、全体 −14 LUFS | 効果音の音量を自動でならす／BGMは声が出ている間だけ自動で下がる（サイドチェイン）／2パス loudnorm |

## 素材
- キャラ「コノハ」：Gemini（agy）で生成。純緑背景で作り `scripts/key_sprites.py` で透過。10ポーズ×口あり/なし。`public/chars/konoha/`
- アイコン30種・背景4種：同じ画風で Gemini 生成。`public/icons/` `public/bg/`
- 声：VOICEVOX 春日部つむぎ（speaker 8, 速度1.2）。口パクは音声の大きさから自動
- 効果音：効果音ラボ（`public/sfx/`）、BGM：甘茶の音楽工房（`public/bgm/`）
- フォント：M PLUS Rounded 1c / Dela Gothic One（SIL OFL）

## 使い方（クラウド）
```bash
cd explainer && npm ci
sudo dockerd & ; sudo docker run -d --network host voicevox/voicevox_engine:cpu-latest   # VOICEVOX
python3 scripts/build.py ep01            # 音声＋タイムライン（public/timeline/ep01.json）
python3 scripts/build.py ep01 --render   # out/ep01.mp4（-14 LUFS）。4分で約8分
python3 scripts/thumb.py ep01            # out/ep01-thumb.png
```

## 台本（episodes/<id>.json）の書き方
- `intro[]`：冒頭カード `{text, say, pattern, color, pose, image?, sfx?}`（3〜5枚、各1.5〜2.5秒）
- `titleCard`：タイトルカードで言うひとこと
- `scenes[]`：`{"t": "heading", num, title, say, theme}` / `{"t": "side"|"bigtalk"|"outro", bg?, lines[]}`
- `lines[]`：1要素＝字幕1つ＝音声1つ
  - `text`（`{語}`で強調、`\n`で改行）、`say`（読み。省略時は text から作り、AI→エーアイ 等に置換）
  - `pose`：idle / point / cheer / think / surprise / wave / trouble / laptop / finger / smug
  - `visual`：新しい図 `{type, ...}`。`false` で図を消す。書かなければ前の図を続ける
  - `reveal`（何個目まで出すか）/ `active`（何番を強調）/ `mark`（vs の勝者 left/right、散布図のラベル）
  - `stamp`（画面に押す大きな文字）、`fx`（shake / zoom / hop）、`sfx`（効果音名）、`gap`（後ろの間、フレーム）
- 図の種類：cards, flow, steps, vs, terminal, chat, bars, big, quote(title), check, meter, scatter, image

## 品質チェック
Gemini（agy-ask、Mac）に `review-brief.md` の基準で10点満点採点させ、8点を超えるまで直す。
