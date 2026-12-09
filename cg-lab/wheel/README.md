# 大小の車輪、くっつけて1回転すると同じ距離を進む。なぜ？

大きい青い輪（半径 10 cm・1周 62.8 cm）と、小さい銅色の輪（半径 5 cm・1周 31.4 cm）を同じ軸にくっつけて 1 回転させる 52.5 秒の縦動画（アリストテレスの車輪のパラドックス）。
本来なら半分の距離しか進めないはずの小さい輪が、なぜ大きい輪と同じ 62.8 cm を進めるのか——接点のクローズアップと 2 連ゲージ・音のリズムで可視化する。
すべてクラウドのセッションで作り、レンダリングだけ Google Colab の GPU を Colab CLI で使う（`../metronome/tools/README_colab.md`）。

| 手順 | コマンド |
|---|---|
| シミュレーション | `python3 sim/wheel.py` → `data/sim.json`, `data/metrics.json` |
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py`（`docker run -d -p 50021:50021 voicevox/voicevox_engine:cpu-latest`） |
| 音 | `python3 audio/make_audio.py`（目盛り通過音＋滑り摩擦音＋BGM＋ナレーション） |
| シーン | `blender -b -P blender/build_scene.py` → `data/wheel.blend` |
| 持ち出し用 | `blender -b data/wheel.blend -P blender/make_bundle.py` → `render/bundle/` |
| レンダリング | `bash tools/colab.sh up` → `status` → `fetch` → `stop`（1260 フレーム）→ `render/frames.mp4` |
| 仕上げ | `bash tools/finish.sh` → `out/wheel-short.mp4`（-14 LUFS） |
| サムネ | `python3 tools/make_thumb.py` → `out/wheel-thumbnail.jpg` |

ナレーション: VOICEVOX:青山龍星
