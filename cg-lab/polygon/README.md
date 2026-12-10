# 傾き12°の坂、何角形から転がる？（Blender Cycles・いつもの部屋・v2 無声 20秒）

傾き12°の板に真ちゅうの正n角柱（3,4,6,8,12,16,36,円）を1つずつ落とす。180°/n < 12° になる16角形から転がる。v2（短尺・0秒目から動く・無声・物の音）の1本目。ナレーションなし（audio/voice は使わない）。

| 手順 | コマンド |
|---|---|
| ナレーション | `docker run -d -p 50021:50021 voicevox/voicevox_engine:cpu-latest` → `python3 audio/voice.py` |
| 時間軸 | `python3 plan.py` → data/timeline.json（回し始め・立ち上がり・止めて離す時刻・ショット） |
| 音 | `python3 audio/make_audio.py` |
| シーン | `python3 tools/assemble.py`（_parts + cardhouse の部屋・ライト）→ `blender -b -P blender/build_scene.py` |
| レンダリング | Colab CLI（L4）: src を送り `tools/colab_render.sh`。1プロセスだと約10秒/フレームなので、colab_render.sh が3プロセス並列で描く（約45分） 。2台に分けるときは tools/half.sh START END（fonts/ipag.ttf を src に入れる） |
| 仕上げ | render/frames.mp4 → render/full/ → `cd remotion && npx remotion render PolygonShort ../out/raw.mp4` → loudnorm -14 LUFS |

ナレーション: VOICEVOX:青山龍星
