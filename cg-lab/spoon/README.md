# スプーンに映る顔は、なぜ逆さま？

木の人形がスプーンをのぞきこむと、内側では逆さま、裏側ではそのまま、うんと近づくと大きく正立——を
人形の目線のカメラで見せ、光の図で説明する 59.5 秒の縦動画。レンダリングだけ Google Colab の GPU（slinky と同じ手順）。

| 手順 | コマンド |
|---|---|
| 人形の顔・胴の模様 | `python3 tools/make_textures.py` → assets/gen/ |
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py` |
| 音 | `python3 audio/make_audio.py`（音楽も効果音もすべて合成） |
| シーン | `python3 tools/assemble.py && blender -b -P blender/build_scene.py` → data/spoon.blend |
| プレビュー | `bash tools/preview.sh OUTDIR フレーム…`（低解像度の静止画とコンタクトシート） |
| 表示用データ | `python3 tools/export_timeline.py` → data/timeline.json（目とスプーンの距離） |
| 持ち出し用 | `blender -b data/spoon.blend -P blender/make_bundle.py`、render/bundle に list.txt（1〜1428）・render_batch.py・use_gpu.py |
| レンダリング | `bash tools/colab.sh up` → `status` → `fetch` → `stop` → render/frames.mp4 |
| 仕上げ | `bash tools/finish.sh` → out/spoon-short.mp4（-14 LUFS） |
| サムネ | `python3 tools/make_thumb.py` |

しくみ:
- **映り方は計算そのもの**: スプーンのくぼみ（横の曲率半径 4.6cm、縦 6.2cm）を形として作り、鏡の材質にして Cycles で光を追う。
  逆さま・そのまま・近づいたときの正立は、すべて描画の結果で、作りこんだ絵ではない。
- **人形の目線**: カメラを人形の両目のあいだに置き、人形の部品はカメラからは見えない（反射・影には映る）設定にする
  （render_batch.py がフレームごとに `visible_camera` を切りかえる）。近づくカットでは、スプーンの影で顔が暗くならないように影を切る。
- **近づき方**: `edit.json` の `approach`（目とスプーンの距離）。人形は本の上で前へすべりながら前かがみになる（目の位置から足もとと傾きを逆算）。
- **スプーンの回転**: `edit.json` の `spins`。柄の線を軸に回す。
- **Remotion**: テロップ、「人形の目線」と距離の表示、ポンと出る文字、光の図（へこんだ鏡・ふくらんだ鏡・近づいたとき）。

ナレーション: VOICEVOX:青山龍星
