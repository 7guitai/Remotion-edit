# 積み木は、机の端からどこまではみ出せる？（Blender CG Shorts）

フォトリアルな 3DCG で「〇〇は△△できる？」を検証する縦型ショート動画（1080×1920・24fps・約57秒）。

20×6×3cm の積み木を、上から 1/2、1/4、1/6、1/8…… ずつずらして積む（調和級数の積み方）と、
4個で1個分（1.04個分）、31個で2個分（2.01個分）机の外へはみ出す。理論上はいくらでも伸ばせるが、
10個分はみ出すには約2億7240万個が必要で、高さは約8172km（地球の直径の半分以上）。
最後に、てっぺんにもう1個だけ乗せると上の8段が崩れる——という実験を、物理シミュレーションで再現しています。

## しくみ

```
MuJoCo（物理）           sim/simulate.py one       → data/sim_one.json（1個を鉛筆で押し出して落とす）
                         sim/simulate.py collapse  → data/sim_collapse.json（31段＋1個で崩れる）
時間軸・動き              plan.py                   （シミュレーションの再生＋手付けの押し出し・積み上げ、効果音のイベント）
Blender（Cycles）        blender/build_scene.py    → data/overhang.blend（部屋・机・積み木・鉛筆・カメラ9カット）
                         blender/render_batch.py   → render/frames/（PNG）
補間                     tools/interpolate.py      → render/full/（全1358フレーム）
音（VOICEVOX＋合成）      audio/voice.py, audio/make_audio.py → audio/out/mix.wav
Remotion（合成）          remotion/                 → out/overhang-short.mp4（テロップ・寸法線・机の端の線・音声）
```

- **物理**: MuJoCo で実寸のまま計算（タイムステップ 0.04ms、メープル材 680kg/m³、木どうしの摩擦 0.42）。
  31段の積み方は理論値ちょうど（重心がちょうど机の端の真上）。32個目は、てっぺんの積み木の後ろ寄り（積み木の長さの 0.45 だけ内側）に置いている。
  1個・2個・4個の押し出しと、31段を積むタイムラプスは手付けの動き（`plan.py`）。
- **カット割り**: `edit.json`（カットの時刻・押し出しのタイミング・ナレーションの開始時刻・テロップ位置・寸法線）。
  カメラワークは `build_scene.py` の `cam_*` 関数。寸法線は `blender/export_annotations.py` で画面上の位置に変換して Remotion で描く。
- **積み木の質感**: 長さ方向を軸にした年輪のプロシージャルな木目（長い面には筋、端の面には年輪）。積み木ごとに木目の位置と色味が少しずつ違う。
- **効果音**: 20cm のメープル材の曲げ振動（約3.2kHz とその倍音）をモード合成。机・床に当たる音、鉛筆で押して滑る音も合成。
  崩れるカットの音は MuJoCo の接触イベントから作る。
- **レンダリング**: Cycles 10サンプル＋OpenImageDenoise。動きのあるカットは全フレーム、
  静止した積み木をカメラだけが動いて撮るカットは1フレームおきにレンダリングして、間をオプティカルフローで補間。

## 作り直す手順

```bash
pip install mujoco numpy scipy soundfile opencv-python-headless pillow
tools/download_assets.sh                      # 床・天板・壁のテクスチャ（ambientCG, CC0）→ assets/
python3 sim/simulate.py one && python3 sim/simulate.py collapse
blender -b -P blender/build_scene.py          # --preview で低解像度版
python3 blender/frame_list.py > render/list.txt
blender -b data/overhang.blend -P blender/render_batch.py -- render/frames render/list.txt
python3 tools/interpolate.py render/frames render/full
python3 audio/voice.py                        # VOICEVOX エンジンを起動しておく
python3 audio/make_audio.py
blender -b data/overhang.blend -P blender/export_annotations.py
cd remotion && npm install && npm run render  # → out/overhang-short.mp4
```

GPU のあるマシンで描く場合: `blender -b data/overhang.blend -P blender/make_bundle.py` で `render/bundle/` を作り、
`blender -b overhang.blend -P use_gpu.py -P render_batch.py -- frames list.txt`（bundle の中で、assets/ を置いて実行）。

## クレジット

- ナレーション: **VOICEVOX:青山龍星**（概要欄に表記が必要）
- 床・天板・壁のテクスチャ: [ambientCG](https://ambientcg.com/)（CC0）WoodFloor051, Plaster001
- フォント: Noto Sans JP（SIL Open Font License 1.1）
- BGM・効果音: このリポジトリのスクリプトで合成（`audio/make_audio.py`）
