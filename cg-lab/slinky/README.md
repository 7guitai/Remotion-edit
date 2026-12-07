# スリンキーを落とすと、下の端は空中で止まる？

ぶら下げたスリンキーの上を離すと、下の端は約0.26秒、空中で止まったまま——を、となりで同時に落とす鉄の玉と比べて見せる 57.5 秒の縦動画。
すべてクラウドのセッションで作り、レンダリングだけ Google Colab の GPU を Colab CLI で使う（galton と同じ手順）。

| 手順 | コマンド |
|---|---|
| シミュレーション | `python3 sim/slinky.py --save` → data/sim.npz, data/sim.json（numpy、約7秒） |
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py`（`docker run -d -p 50021:50021 voicevox/voicevox_engine:cpu-latest`） |
| 音 | `python3 audio/make_audio.py`（コイルがぶつかる音・床に落ちる音はシミュレーションの時刻と速さから） |
| シーン | `bash tools/download_assets.sh && python3 tools/assemble.py && blender -b -P blender/build_scene.py`（data/slinky.pc2 も書く） |
| ラベルの位置 | `blender -b data/slinky.blend -P blender/export_annotations.py` → data/annotations.json |
| 持ち出し用 | `blender -b data/slinky.blend -P blender/make_bundle.py`、render/bundle に list.txt（1〜1380）・render_batch.py・use_gpu.py |
| レンダリング | `bash tools/colab.sh up` → `status` → `fetch` → `stop` → render/frames.mp4 |
| 仕上げ | `bash tools/finish.sh` → out/slinky-short.mp4（-14 LUFS） |
| サムネ | `python3 tools/make_thumb.py` |

しくみ:
- **物理**: コイル49個の質点を、すき間がコイルの厚み（2.6mm）より広いときだけ引っぱるばねでつなぐ。縮みきったら硬い接触（ほぼ完全非弾性）。
  ぶら下げた形（下ほどすき間が狭い）から上端を離す。下の端が動き出すのは 0.264 秒で、理論値 √(M/3k) = 0.261 秒と一致。
- **スリンキーの形**: 毎フレームのコイルの高さを PC2（data/slinky.pc2）に書き、Mesh Cache で49個の点に読み込み、
  ジオメトリノードで点のあいだを1巻きずつらせんでつないで、平たい帯にする。色は巻きの番号で虹色、E_slow では縮みきった巻きが光る（「知らせ」）。
- **カット**: `edit.json`（static: ぶら下げたまま、drop: 実際の速さ、slow: スロー、freeze: 一時停止）。カメラは `blender/_parts/main.py` の `cam_*`。
  カットの最後のフレームはモーションブラーを切る（render_batch.py）。
- **Remotion**: テロップ、ストップウォッチ（手を離してからの時間）、点を指すラベル、つり合いの力の矢印。

ナレーション: VOICEVOX:青山龍星
