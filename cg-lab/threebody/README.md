# 3つの星を、重力だけで動かすと？（三体問題）

2体の楕円軌道 → ピタゴラスの三体問題（質量 3・4・5 を 3-4-5 の直角三角形の頂点に静止させて放す）→ 8の字解、の 66.5 秒の縦動画。
すべてクラウドのセッションで作り、レンダリングだけ Google Colab の GPU を Colab CLI で使う。

| 手順 | コマンド |
|---|---|
| シミュレーション | `python3 sim/threebody.py` → data/pyth.json・eight.json・two.json（G=1、DOP853、rtol 1e-13。エネルギーのずれ 1e-9 以下） |
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py` |
| 時間軸 | plan.py（3体は星が速いところほどゆっくり再生。放してから 19.3 秒ではじき飛ばされる） |
| シーン | `blender -b -P blender/build_scene.py`（`-- --preview` で低解像度）→ data/threebody.blend と data/screen.json（星の画面上の位置） |
| プレビュー | `bash tools/preview.sh OUTDIR フレーム…` |
| 音 | `python3 audio/make_audio.py`（星どうしが近づくたび・8の字の交点を通るたびに鳴る音をシミュレーションから作る） |
| Remotion 用データ | `python3 tools/export_timeline.py` → data/timeline.json（経過年数） |
| 持ち出し用 | `blender -b data/threebody.blend -P blender/make_bundle.py`、render/bundle に list.txt・render_batch.py・use_gpu.py |
| レンダリング | `bash tools/colab.sh up` → `status` → `fetch` → `stop`（SES=tb）→ render/frames.mp4 |
| 仕上げ | `bash tools/finish.sh` → out/threebody-short.mp4（-14 LUFS） |
| サムネ | `python3 tools/make_thumb.py [フレーム]` |

見た目: 星空と淡い星雲の中に、重力の強さを表す網目のシート（3つのへこみの和、ジオメトリノード）。星・光の軌跡・8の字のガイドは、
毎フレームのシートの高さの上に乗せる（軌跡は「今から何秒前まで」をジオメトリノードで切り出す）。
ナレーション: VOICEVOX:青山龍星
