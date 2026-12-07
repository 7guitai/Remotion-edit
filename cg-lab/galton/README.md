# くぎの間に玉を500個落とすと、どんな形になる？

くぎが 18 段並んだ板（ゴルトンボード）に、鉄の玉 500 個を上から流し込む 53 秒の縦動画。
先に赤い玉を 1 個ずつ 3 回落として、毎回ちがうビンに入るのを見せてから、500 個をいっぺんに流す。
1 個 1 個はでたらめに跳ねるのに、ビンの山は釣り鐘の形（正規分布）になる。
すべてクラウドのセッションで作り、レンダリングだけ Google Colab の GPU を Colab CLI で使う（`tools/README_colab.md`）。

| 手順 | コマンド |
|---|---|
| シミュレーション | `python3 sim/board.py --save` → data/sim.json, data/traj.npz（MuJoCo、約10分） |
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py`（`docker run -d -p 50021:50021 voicevox/voicevox_engine:cpu-latest`） |
| 音 | `python3 audio/make_audio.py`（くぎに当たる音はシミュレーションの時刻どおり） |
| Remotion 用データ | `python3 tools/export.py` → data/landed.json（毎フレームの落ちた玉の数） |
| シーン | `bash tools/download_assets.sh && python3 tools/assemble.py && blender -b -P blender/build_scene.py` |
| 持ち出し用 | `blender -b data/galton.blend -P blender/make_bundle.py`、render/bundle に list.txt・render_batch.py・use_gpu.py |
| レンダリング | `bash tools/colab.sh up` → `status` → `fetch` → `stop`（1272 フレーム）→ render/frames.mp4 |
| 仕上げ | `bash tools/finish.sh` → out/galton-short.mp4（-14 LUFS） |
| サムネ | `python3 tools/make_thumb.py` |

シミュレーションの工夫:
- 2 次元に近い板（前のガラスと奥の板の間は玉 1 個ぶん）では、じょうごの首で玉がアーチを作って詰まる。
  首を広げると流れが速すぎて玉どうしがぶつかり、山の上が平らになる。首の上で小さくゆれる棒（かき混ぜ棒）で詰まりを防いだ。
- くぎの跳ね返りが強いと横へ飛びすぎて山が広がるので、少しおさえた（MuJoCo の solref の減衰 0.45）。
- 赤い玉は、1 個だけ落としたときの行き先を調べて、3 個がちがうビンに入る位置から落とす。

ナレーション: VOICEVOX:青山龍星
