# 風船を何個つけたら、人は空に浮く？

体重60kgの人を体重計に乗せ、直径30cmのヘリウム風船を1個ずつ足していく 44.8 秒の縦動画。1個で約11.5g軽くなり、約5230個で0kgになって浮く。
Blender も Colab も使わず、3D は Remotion + three.js（@remotion/three）でクラウドのセッションだけで描く（swiftshader、4並列で約20分）。

| 手順 | コマンド |
|---|---|
| ナレーション | `docker run -d -p 50021:50021 voicevox/voicevox_engine:cpu-latest` → `python3 audio/voice.py` |
| 音 | `python3 audio/make_audio.py` → audio/out/mix.wav（`remotion/public/audio/` にコピー） |
| 映像 | `cd remotion && npx remotion render BalloonShort ../out/raw.mp4 --gl=swiftshader` |
| 仕上げ | `ffmpeg -i out/raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.0:LRA=11 -c:a aac -b:a 256k out/balloon-short.mp4` |
| サムネ | 27.5秒のフレーム → `python3 tools/make_thumb.py frame.png` |

時間軸と数字は remotion/src/plan.ts（edit.json の physics から計算）。ナレーション: VOICEVOX:青山龍星
