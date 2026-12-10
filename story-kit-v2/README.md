# 心にしみる話キット（kokoro-story-kit）

いらすとやの絵と大きな字幕で語る、1分ほどの感動系ショート（縦型 1080×1920）を作る Remotion のキットです。
作り方・決まりごと・使用済みの BGM と人物は **AGENTS.md** にすべて書いてあります（Claude Code は CLAUDE.md 経由で、Codex などは AGENTS.md を自動で読みます）。

## zip の展開

4つの zip（`story-kit-1-code.zip`・`story-kit-2〜4-images.zip`）を**同じ場所で全部展開**すると、`story-kit/` フォルダが1つにまとまります（2〜4 は `public/story/` の絵）。

## はじめかた

```bash
npm install
pip install pillow numpy
# VOICEVOX を起動（アプリ、または Docker）
docker run -d --rm -p 50021:50021 --name vv voicevox/voicevox_engine:cpu-latest

# 見本（祖父がくれた古い切符）を書き出してみる
python3 scripts/download_bgm.py kippu-sofu-story-short
python3 scripts/generate_voice.py kippu-sofu-story-short
python3 scripts/check_stills.py kippu-sofu-story-short     # out/…-sheet.png
bash scripts/render.sh kippu-sofu-story-short             # out/…-share.mp4 と -voiceonly-share.mp4
python3 scripts/make_description.py kippu-sofu-story-short
```

新しい話は、エージェントに「AGENTS.md を読んで、心にしみる話を1本作って」と頼めば作れます。

## 入っているもの・いないもの

- 入っている：コード、台本の見本 14 本（今まで作った話）、`public/story/` の絵（いらすとや＋自作の小道具）、フォント（OFL）、各種スクリプト
- 入っていない：BGM（OpenTracks は再配布不可 → `download_bgm.py` で取る）、読み上げ音声（`generate_voice.py` で作る）
- `public/story/` のいらすとやの絵は、このキットを使う本人の作業用です。zip を公開・再配布しないでください

## 素材・クレジット

- イラスト：いらすとや（収益化する動画は1本20点まで）
- 音声：VOICEVOX（冥鳴ひまり）— 概要欄に「VOICEVOX:冥鳴ひまり」
- BGM：OpenTracks（旧 DOVA-SYNDROME）の各曲 — 概要欄にクレジット
- フォント：M PLUS Rounded 1c、Yuji Syuku（SIL Open Font License、`public/fonts/OFL-*.txt`）
