# 30トンの電車、何人で引けば動く？（Blender Cycles）

ブレーキを外した通勤電車1両（30t）を平らな線路でロープで引く 41.6 秒の縦動画。1人35kg分、動き出し90kg分（3kg/t）、走行中45kg分（1.5kg/t）→ 3人で動き、2人でも進み続ける。

| 手順 | コマンド |
|---|---|
| ナレーション | `docker run -d -p 50021:50021 voicevox/voicevox_engine:cpu-latest` → `python3 audio/voice.py` |
| 時間軸・物理 | `python3 plan.py` → data/timeline.json（1フレームごとの位置・人・カメラ） |
| 音 | `python3 audio/make_audio.py` |
| シーン | `blender -b -P blender/build_scene.py`（`-- --preview`）。テクスチャなし・すべてプロシージャル |
| レンダリング | Colab: `tools/colab_render.sh`。クラウドの CPU なら `pip install bpy==5.3.1` で 720×1280・12spp（約16秒/フレーム、998フレームで約4.5時間） → render/full/ |
| 合成 | `cd remotion && npx remotion render TrainShort ../out/raw.mp4` → loudnorm -14 LUFS → out/train-short.mp4 |
| サムネ | `python3 tools/make_thumb.py render/full/f0560.png` |

ナレーション: VOICEVOX:青山龍星
