# 卵4個の上に、本は何冊のせられる？（Blender Cycles・いつもの部屋）

卵パックを切ったカップに卵4個を立てて板をのせ、0.9kgの本を1冊ずつ積む 50 秒の縦動画。18冊（16.2kg、卵1個あたり約4kg）まで耐え、19冊目で手前の2個が割れる。

| 手順 | コマンド |
|---|---|
| ナレーション | `docker run -d -p 50021:50021 voicevox/voicevox_engine:cpu-latest` → `python3 audio/voice.py` |
| 時間軸 | `python3 plan.py` → data/timeline.json（本を置く時刻・割れる時刻・ショット） |
| 音 | `python3 audio/make_audio.py` |
| シーン | `python3 tools/assemble.py`（_parts + cardhouse の部屋・ライト）→ `blender -b -P blender/build_scene.py` |
| レンダリング | Colab CLI（L4）: src を送り `tools/colab_render.sh`。1プロセスだと約10秒/フレームなので、フレーム範囲を分けて3プロセス並列で約45分 |
| 仕上げ | render/frames.mp4 → render/full/ → `cd remotion && npx remotion render EggsShort ../out/raw.mp4` → loudnorm -14 LUFS |

ナレーション: VOICEVOX:青山龍星
