# 0.001度だけ違う二重振り子3本、同時に放すと？

1本の軸に重ねて取り付けた二重振り子3本（赤・青・黄）を、放す角度だけ 0.001° ずつ変えて同時に放す 48 秒の縦動画。
放してから約9秒で先端が 2mm、約11秒で 5cm ズレ、あとはまったく別の動きになる（カオス）。
すべてクラウドのセッションで作り、レンダリングだけ Google Colab の GPU を Colab CLI で使う（`tools/README_colab.md`）。

| 手順 | コマンド |
|---|---|
| シミュレーション | `python3 sim/chaos.py 0.001 --save` → data/sim.json（腕1 75°・腕2 90° から放す） |
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py`（`docker run -d -p 50021:50021 voicevox/voicevox_engine:cpu-latest`） |
| 音 | `python3 audio/make_audio.py`（放す音・風切り音・先端の高さを音程にした3本の音） |
| Remotion 用データ | `python3 tools/export.py` → data/sep.json（毎フレームの先端のズレ） |
| シーン | `bash tools/download_assets.sh && python3 tools/assemble.py && blender -b -P blender/build_scene.py` |
| 持ち出し用 | `blender -b data/pendulum.blend -P blender/make_bundle.py`、render/bundle に list.txt・render_batch.py・use_gpu.py |
| レンダリング | `bash tools/colab.sh up` → `status` → `fetch` → `stop`（L4 で 約2.6秒/フレーム、1152 フレーム）→ render/frames.mp4 |
| 仕上げ | `bash tools/finish.sh` → out/pendulum-short.mp4（-14 LUFS） |
| サムネ | `python3 tools/make_thumb.py` |

モデル: 腕はアルミの平棒（質量が長さ方向に分布する剛体の二重振り子）、先端に LED、軸受けにごく小さな摩擦。
光の軌跡は先端の位置の点列から、ジオメトリノードで直近 0.9 秒ぶんだけをチューブにしている。
ナレーション: VOICEVOX:青山龍星
