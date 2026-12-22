# 柱の線（HyperFrames・71秒・縦型）
1枚の canvas に、時刻 t だけから全フレームを描く（`scene.js` の `draw(t)`）。画像素材は使わない。
- `scene.js` 台詞と開始時刻 `L`、カメラ `K`、年 `YR`、芝居 `act`。`dur.js` は各台詞の長さ
- `voice.py` 声（AivisSpeech / VOICEVOX）、`sfx.py` 効果音、`mix.py` 声+BGM+効果音 → `mix.wav`
- `shot.js` 指定時刻の静止画
- 別途必要: gsap.min.js、`f/` に KleeOne-SemiBold / ZenOldMincho-Black / ZenMaruGothic-Black（いずれも OFL）、BGM
- 書き出し: `hyperframes render . -o out.mp4 -f 30 -q high -w 4`（約3分）
- クレジット: AivisSpeech（阿井田 茂／morioki）、VOICEVOX:白上虎太郎、BGM 微かな光／蒲鉾さちこ（OpenTracks 23986）
