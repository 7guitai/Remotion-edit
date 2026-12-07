# バラバラに動くメトロノーム32台、放っておくとそろう？

空き缶4本の上に乗せた板の上で、32台のメトロノームが板の揺れを通して同期していく 48 秒の縦動画。
すべてクラウドのセッションで作り、レンダリングだけ Google Colab の GPU を Colab CLI で使う（`tools/README_colab.md`）。

| 手順 | コマンド |
|---|---|
| シミュレーション | `python3 sim/sync.py 14 8e-4 --save` → data/sim.json（約31秒で そろい度 96%） |
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py` |
| 音 | `python3 audio/make_audio.py`（カチッはシミュレーションの時刻どおり） |
| シーン | `python3 tools/assemble.py && blender -b -P blender/build_scene.py` |
| 持ち出し用 | `blender -b data/metronome.blend -P blender/make_bundle.py` |
| レンダリング | Colab（A100 で 約2秒/フレーム、1152 フレーム）→ render/frames.mp4 |
| 仕上げ | `bash tools/finish.sh` → out/metronome-short.mp4（-14 LUFS） |
| サムネ | `python3 tools/make_thumb.py` |

モデル: 振り子は脱進機つき（ファン・デル・ポール型）、板は缶の上で左右に転がれる（Pantaleone 2002 と同じ形の式）。
ナレーション: VOICEVOX:青山龍星
