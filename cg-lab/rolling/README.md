# 中身の詰まった球と、中が空っぽの球。坂を転がすとどっちが速い？（Blender CG Shorts）

フォトリアルな 3DCG で「〇〇は△△できる？」を検証する縦型ショート動画の第4弾（1080×1920・24fps・59秒）。

同じ大きさ（直径8cm）・同じ重さ（724g）の、中身の詰まったアルミの球（赤）と、厚さ5mmの鉄の殻の球（青）を
2レーンの坂で転がすと、詰まった球が 0.13 秒早くゴールする。転がる球は坂を下るエネルギーを「進む」と「回る」に分けて使い、
重さが外側にある中空の球は「回る」に 37%（詰まった球は 29%）を取られるため。
大きくて重い中空の鉄球（直径12cm・1013g）と、小さくて軽い木の球（直径5cm・46g）でも、やはり詰まった球が勝つ。

## しくみ

```
MuJoCo（物理）           sim/simulate.py           → data/sim_race1.json, data/sim_race2.json
時間軸                    plan.py                   （シミュレーションの再生・スローモーション・ゲート・効果音のイベント）
Blender（Cycles）        blender/build_scene.py    → data/rolling.blend（部屋・坂・球・はかり・断面・カメラ9カット）
                         blender/render_batch.py   → render/frames/（PNG）
補間                     tools/interpolate.py      → render/full/（全1416フレーム）
ラベルの位置              blender/export_annotations.py → data/annotations.json
音（VOICEVOX＋合成）      audio/voice.py, audio/make_audio.py → audio/out/mix.wav
Remotion（合成）          remotion/                 → テロップ・ラベル・エネルギーの棒グラフ・タイム差・音声
```

- **物理**: MuJoCo で実寸のまま計算（タイムステップ 0.2ms）。坂は 12° の斜面（1.9m）→ 半径 50cm の円弧 → 平らな板 → フェルトのマット → フェルトを貼った止め。
  球の慣性モーメントは中身・殻の厚さから計算（詰まった球 0.4mR²、厚さ5mmの殻 0.587mR²、厚さ3mmの殻 0.634mR²）。
  平らな部分の速さは理論値 √(2gh/(1+k)) と 0.3% 以内で一致、滑りは 1cm/s 以下（ほぼ純粋な転がり）。
  2つの球はゲートの前で前端をそろえてスタートする（レース2では小さい球のほうがわずかに低い位置から出るが、それでも勝つ）。
- **球の模様**: 転がる軸を含む2本の大円に白い線（物体座標で X=0・Z=0）。回る様子が見える。
- **カット割り**: `edit.json`（カットの時刻・スタートの時刻・スローモーションの速さ・ナレーションの時刻・ラベル・タイム差の表示・棒グラフの時刻）。
  カメラワークは `blender/_scene.part` の `cam_*` 関数。
- **build_scene.py** は `tools/assemble.sh` で `blender/_head.part`（設定）, `_room.part`（部屋・材質。積み木回と同じ）, `_scene.part`（この回のシーン）,
  `_light.part`（照明・レンダー設定）, `_tail.part` をつないで作る。編集するのは .part のほう。
- **音**: 転がる音はシミュレーションの速さ・回転数から合成（板の上はゴロゴロ、フェルトの上はこもる、中空の鉄球は殻の共鳴を足す）。
  スローモーションのカットは音も低く引き伸ばす。止めにぶつかる音・跳ねて着地する音も MuJoCo の接触と高さから。
- **レンダリング**: Cycles 12サンプル＋OpenImageDenoise。球が動くカットは全フレーム、静止したシーンをカメラだけが動いて撮るカットは1フレームおきにレンダリングして、間をオプティカルフローで補間。

## 作り直す手順

```bash
uv venv --python 3.13 .venv && uv pip install --python .venv/bin/python mujoco numpy scipy soundfile opencv-python-headless pillow
tools/download_assets.sh                      # 床・壁のテクスチャ（ambientCG, CC0）→ assets/
.venv/bin/python sim/simulate.py
tools/assemble.sh
blender -b -P blender/build_scene.py          # --preview で低解像度版
.venv/bin/python blender/frame_list.py > render/list.txt
blender -b data/rolling.blend -P blender/use_gpu.py -P blender/render_batch.py -- render/frames render/list.txt
.venv/bin/python tools/interpolate.py render/frames render/full
.venv/bin/python audio/voice.py               # VOICEVOX エンジンを起動しておく
.venv/bin/python audio/make_audio.py
blender -b data/rolling.blend -P blender/export_annotations.py
cd remotion && npm install && npm run render  # → out/rolling-short.mp4
```

## クレジット

- ナレーション: **VOICEVOX:青山龍星**（概要欄に表記が必要）
- 床・壁のテクスチャ: [ambientCG](https://ambientcg.com/)（CC0）WoodFloor051, Plaster001
- フォント: Noto Sans JP（SIL Open Font License 1.1）、はかりの表示: DIN Alternate（macOS 付属）
- BGM・効果音: このリポジトリのスクリプトで合成（`audio/make_audio.py`）
