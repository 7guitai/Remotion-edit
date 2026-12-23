# 本1冊を引っぱるのに、10円玉は何枚いる？（Blender Cycles・いつもの部屋）

0.9kgの本に糸をつけ、机のはしの滑車ごしに紙コップをつるして10円玉を1枚ずつ入れる 55 秒の縦動画。70枚（約320g）で本がすべり出し、車輪つきの台にのせると4枚で転がる。電車の動画（何人で引けば動く？）の続編。

| 手順 | コマンド |
|---|---|
| ナレーション | `docker run -d -p 50021:50021 voicevox/voicevox_engine:cpu-latest` → `python3 audio/voice.py` |
| 時間軸 | `python3 plan.py` → data/timeline.json（10円玉が入る時刻・動き出す時刻・ショット） |
| 音 | `python3 audio/make_audio.py` |
| シーン | `python3 tools/assemble.py`（_parts + cardhouse の部屋・ライト）→ `blender -b -P blender/build_scene.py` |
| レンダリング | Colab CLI（L4）: src を送り `tools/colab_render.sh`。1プロセスだと約10秒/フレームなので、colab_render.sh が3プロセス並列で描く（約45分） |
| 仕上げ | render/frames.mp4 → render/full/ → `cd remotion && npx remotion render CoinsShort ../out/raw.mp4` → loudnorm -14 LUFS |

ナレーション: VOICEVOX:青山龍星
