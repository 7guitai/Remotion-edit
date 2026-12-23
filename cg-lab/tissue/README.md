# ティッシュ何枚重ねたら、鉄球を受け止められる？（Blender Cycles・いつもの部屋・v2 無声）

polygon / tilt と同じ作り。段ごとにカットで切りかえ、本数（枚数）を増やしていく。ナレーションなし。

| 手順 | コマンド |
|---|---|
| 時間軸 | `python3 plan.py` → data/timeline.json |
| 音 | `python3 audio/make_audio.py` |
| シーン | `python3 tools/assemble.py` → `blender -b -P blender/build_scene.py` |
| レンダリング | Colab CLI（L4）: src を送り `tools/colab_render.sh`（3プロセス並列、約20枚/分） |
| 仕上げ | render/frames.mp4 → remotion/public/frames → `npx remotion render` → loudnorm -14 LUFS → tools/make_thumb.py |
