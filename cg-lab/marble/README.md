# Endless marble machine（海外向け ASMR・24 秒ループ）

黒い背板に鋼の2本レールが6段。らせんの昇降機で上がった色ガラスのビー玉 12 個が、段の端で真ちゅうのバー
（D6・B5・A5・G5・E5）を鳴らしながらジグザグに降りてくる縦動画（1080×1920・24fps・24 秒）。
ビー玉はみな同じ道を 12 秒で1周し、1 秒ずつずれて走るので、24 秒で完全に元に戻る（カメラも 24 秒で1周）。
ナレーションと文字はなし。

| 段階 | コマンド |
|---|---|
| 道と時刻の確認 | `python3 plan.py` |
| 音 | `python3 audio/make_audio.py`（2 周分を合成して 2 周目を使う） |
| シーン | `python3 tools/assemble.py && blender -b -P blender/build_scene.py`（`-- --preview` で低解像度） |
| 持ち出し用 | `blender -b data/marble.blend -P blender/make_bundle.py`、render/bundle に list.txt（1〜576）・render_batch.py・use_gpu.py |
| Colab で描画 | `bash tools/colab.sh up / status / fetch / stop`（assets/ はシンボリックリンクにしないこと＝tar に中身が入らない） |
| 仕上げ | `bash tools/finish.sh && python3 tools/make_thumb.py` → out/marble-short.mp4 |

タイトル・概要欄（英語）は description.md。
