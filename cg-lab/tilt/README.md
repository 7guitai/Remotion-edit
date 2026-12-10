# 板を傾けていくと、最後まで残るのはどれ？（Blender Cycles・いつもの部屋・v2 無声 20秒）

机の上の板を支点からだんだん傾ける。氷3°・スマホ16°・積み木24°・消しゴム37°で順にすべる（すべり中は a = g(sinθ − μk cosθ)）。 polygon をひな形にしている。ナレーションなし。

| 手順 | コマンド |
|---|---|
| 時間軸 | `python3 plan.py` → data/timeline.json（回し始め・立ち上がり・止めて離す時刻・ショット） |
| 音 | `python3 audio/make_audio.py` |
| シーン | `python3 tools/assemble.py`（_parts + cardhouse の部屋・ライト）→ `blender -b -P blender/build_scene.py` |
| レンダリング | Colab CLI（L4）: src を送り `tools/colab_render.sh`。1プロセスだと約10秒/フレームなので、colab_render.sh が3プロセス並列で描く（約45分） 。2台に分けるときは tools/half.sh START END（fonts/ipag.ttf を src に入れる） |
| 仕上げ | render/frames.mp4 → render/full/ → `cd remotion && npx remotion render TiltShort ../out/raw.mp4` → loudnorm -14 LUFS |

