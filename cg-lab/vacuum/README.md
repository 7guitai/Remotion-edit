# 空気のない筒で、羽と鉄の玉を落とすと？

アクリルの筒2本（左: 空気あり、右: 真空ポンプで空気を抜く）の上の扉に、鉄の玉（直径4cm・263g）と羽（長さ12cm・0.1g）をのせて同時に落とす 58.5 秒の縦動画。
空気ありでは玉が先、空気なしでは同時に着く。スロー・一時停止で「引っぱる力 ÷ 動かしにくさ」が同じだから、と説明する。
すべてクラウドのセッションで作り、レンダリングだけ Google Colab の GPU を Colab CLI で使う（galton・slinky と同じ手順）。

| 手順 | コマンド |
|---|---|
| シミュレーション | `python3 sim/fall.py --save` → data/sim.npz, data/sim.json |
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py`（Docker Hub が混んでいるときは `mirror.gcr.io/voicevox/voicevox_engine:cpu-latest`） |
| 音 | `python3 audio/make_audio.py` → audio/out/mix.wav |
| 真空計の文字盤 | `python3 tools/make_dial.py` → data/dial.png（blend に埋め込む） |
| シーン | `bash tools/download_assets.sh && python3 tools/assemble.py && blender -b -P blender/build_scene.py`（`-- --preview` で低解像度） |
| プレビュー | `bash tools/preview.sh OUTDIR フレーム…` |
| ラベルの位置 | `blender -b data/vacuum.blend -P blender/export_annotations.py` → data/annotations.json |
| 持ち出し用 | `blender -b data/vacuum.blend -P blender/make_bundle.py`、render/bundle に list.txt（1〜1404）・render_batch.py・use_gpu.py |
| レンダリング | `bash tools/colab.sh up` → `status` → `fetch` → `stop` → render/frames.mp4 |
| 仕上げ | `bash tools/finish.sh` → out/vacuum-short.mp4（-14 LUFS） |
| サムネ | `python3 tools/make_thumb.py` |

しくみ:
- **物理**: 空気なしは玉も羽も同じ自由落下（1.42m を 0.538 秒）。空気ありの玉はごく弱い2次の抵抗だけ。
  空気ありの羽は2次の抵抗で終端速度 約0.56 m/s に落ち着き、そこに落ち葉のような横ゆれ（ゆれの端で落ちる速さがゆるみ、ゆれの向きに傾く）をのせる（2.6 秒で着く）。
  玉はパッドで跳ね返る（はね返り係数 0.28）。
- **筒**: 屈折させない「薄いガラス」（透明＋フレネルの映り込み、内側の面は弱く）。影は落とさない。
- **カット**: `edit.json`（筒ごとに static / drop / slow / freeze / landed）。カメラは `blender/_parts/main.py` の `cam_*`。
- **Remotion**: テロップ、筒の名札、筒の中の空気（%・hPa）、再生の速さ、玉と羽のラベル、引っぱる力と動かしにくさ。

ナレーション: VOICEVOX:青山龍星
