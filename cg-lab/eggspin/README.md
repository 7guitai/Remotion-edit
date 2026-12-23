# ゆで卵と生卵、回すと長く回るのはどっち？（Blender Cycles・いつもの部屋）

机にゆで卵と生卵を横に置いて同時に回す 43 秒の縦動画。生卵はすぐ止まり、ゆで卵は回り続けて立ち上がる。後半は回っている生卵を鉛筆で一瞬止めて離すと、また動き出す。

| 手順 | コマンド |
|---|---|
| ナレーション | `docker run -d -p 50021:50021 voicevox/voicevox_engine:cpu-latest` → `python3 audio/voice.py` |
| 時間軸 | `python3 plan.py` → data/timeline.json（回し始め・立ち上がり・止めて離す時刻・ショット） |
| 音 | `python3 audio/make_audio.py` |
| シーン | `python3 tools/assemble.py`（_parts + cardhouse の部屋・ライト）→ `blender -b -P blender/build_scene.py` |
| レンダリング | Colab CLI（L4）: src を送り `tools/colab_render.sh`。1プロセスだと約10秒/フレームなので、colab_render.sh が3プロセス並列で描く（約45分） 。2台に分けるときは tools/half.sh START END（fonts/ipag.ttf を src に入れる） |
| 仕上げ | render/frames.mp4 → render/full/ → `cd remotion && npx remotion render EggSpinShort ../out/raw.mp4` → loudnorm -14 LUFS |

ナレーション: VOICEVOX:青山龍星
