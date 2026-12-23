# ロング「すべる・転がる・回るの物理」（横 1920x1080・約4分35秒）

スライドで基本を説明し、右に Blender の実験映像（cg-lab/coins, polygon, eggspin のレンダリング済みフレーム）を並べる形式の試作。

| 手順 | コマンド |
|---|---|
| 台本 | `python3 build_script.py` → script.json（各行: 字幕・読み・スライド・実験映像の区間） |
| ナレーション | VOICEVOX（青山龍星）→ `python3 audio/voice.py` |
| 時間軸 | `python3 plan.py` → data/timeline.json（目次の時刻も表示） |
| 音 | `python3 audio/make_audio.py`（声 + 小さなBGM + 章のシュッ） |
| 映像 | remotion/public に coins・polygon・eggspin の render/full をリンク → `npx remotion render FrictionLong ../out/raw.mp4 --concurrency=4` → loudnorm -14 LUFS |
| サムネ | `npx remotion still Thumb ../out/thumbnail.png` |
