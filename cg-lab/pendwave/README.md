# Pendulum wave chimes（海外向け ASMR・24 秒ループ）

長さの違う振り子 15 本を同時に放す縦動画（1080×1920・24fps・24 秒）。振り子 n は 24 秒でちょうど 18+n 回振れるので、
24 秒後に全員が元の位置にそろい、動画の最後が最初にそのままつながる。振れの端で各自のチューブ（G メジャー・ペンタトニック）を打つ。
ナレーションと文字はなし（言葉に頼らないので海外でもそのまま見られる）。

| 段階 | コマンド |
|---|---|
| 寸法・音程の確認 | `python3 plan.py` |
| 音 | `python3 audio/make_audio.py`（2 周分を合成して 2 周目を使う＝つなぎ目なし） |
| シーン | `python3 tools/assemble.py && blender -b -P blender/build_scene.py`（`-- --preview` で低解像度） |
| 持ち出し用 | `blender -b data/pendwave.blend -P blender/make_bundle.py`、render/bundle に list.txt（1〜576）・render_batch.py・use_gpu.py |
| Colab で描画 | `bash tools/colab.sh up / status / fetch / stop` |
| 仕上げ | `bash tools/finish.sh && python3 tools/make_thumb.py` → out/pendwave-short.mp4 |

カメラも 24 秒で元の位置に戻る周期運動にしてある。タイトル・概要欄（英語）は description.md。
