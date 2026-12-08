# 磁石と鉄の玉を8組並べて、玉をそっと転がすと？（ガウス加速器）

机の上のアルミのレールに、ネオジム磁石（25.4mm角）と、その下流側にくっついた鉄の玉2個（直径25.4mm）の組を 25cm おきに8組。
はしから玉を1つそっと転がす（秒速0.3m）と、最後の玉が秒速7.9m（時速28km）で机から飛び出し、3.1m 先の床に落ちる 55.6 秒の縦動画。
すべてクラウドのセッションで作り、レンダリングだけ Google Colab の GPU を Colab CLI で使う（vacuum と同じ手順）。

| 手順 | コマンド |
|---|---|
| シミュレーション | `python3 sim/gauss.py --save` → data/sim.npz, data/sim.json |
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py` |
| 音 | `python3 audio/make_audio.py` → audio/out/mix.wav |
| シーン | `python3 tools/assemble.py && blender -b -P blender/build_scene.py`（`-- --preview` で低解像度） |
| プレビュー | `bash tools/preview.sh OUTDIR フレーム…` |
| オーバーレイのデータ | `blender -b data/gauss.blend -P blender/export_annotations.py` → data/annotations.json（画面の位置・速さ・段） |
| 持ち出し用 | `blender -b data/gauss.blend -P blender/make_bundle.py`、render/bundle に list.txt（1〜1334）・render_batch.py・use_gpu.py |
| レンダリング | `bash tools/colab.sh up` → `status` → `fetch` → `stop` → render/frames.mp4 |
| 仕上げ | `bash tools/finish.sh` → out/gauss-short.mp4（-14 LUFS） |
| サムネ | `python3 tools/make_thumb.py` |

しくみ:
- **磁石の引力**: 玉の表面と磁石の面のすき間 g に対して U(g) = -A/(1+g/G0)^3（A=0.84J, G0=7mm）。
- **衝突**: 玉 → 磁石 → 玉 → 玉 の順の衝突（はね返り係数 0.96）で勢いが伝わる。磁石とあいだの玉は固定。
- **すべりと転がり**: 飛び出した玉は回っていないので、すべり摩擦（0.12）でゆっくり回り始める。
  すぐ転がりに変わるとしてしまうと、回転にエネルギーをとられて3段目あたりで速さが頭打ちになる（最初の版の誤り）。
- **飛び出したあと**: 空気抵抗つきの放物運動 → 床（はね返り 0.45）→ 右の壁（0.5）→ 床を転がる。
- **Remotion**: テロップ、再生の速さ、動いている玉の速さ（時速）と通過した段、引っぱる力・勢いが通りぬける光・引き戻す力、飛ぶ玉の目印と着いた場所、まとめ。

ナレーション: VOICEVOX:青山龍星
