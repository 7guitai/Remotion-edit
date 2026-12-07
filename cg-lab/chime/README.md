# ビー玉を1個落とすだけで、1曲演奏できる？（Blender CG Shorts・ASMR）

ガラスのビー玉を1個転がすと、らせん状に並んだ 64 枚の鉄琴のバーを順に跳ねて、1曲（D メジャーのオリジナル曲、8小節×8音）を演奏する。
最後は木のトレーに飛び込んで止まる。ナレーションも BGM もなく、聞こえるのはビー玉が鳴らす音だけ（1080×1920・24fps・36秒）。

## しくみ

```
曲                       score.py                 （64音・1拍 0.32 秒）
物理で設計                sim/design.py            → data/design.json（バーの位置・傾き・長さ）, data/sim.json（ビー玉の軌跡と衝突）
時間軸                    plan.py                  （レールを転がる部分の運動、シミュレーションの再生、スローモーション、音のイベント）
Blender（Cycles）        blender/build_scene.py   → data/chime.blend（部屋・タワー・ビー玉・トレー・カメラ8カット）
音                        audio/make_audio.py      → audio/out/mix.wav, data/hits.json
Remotion（合成）          remotion/                → テロップと「♪ n / 64」のカウンター
```

- **バーの置き方**: ビー玉が次の音の時刻にいる場所にバーを置き、跳ね返ったビー玉がらせんの次の点へ1拍後に届くようにバーの傾きを決める
  （入射と出射の速度の差の向き＝面の法線。反発係数とつじつまが合うよう二分法）。跳ね返りは毎回 MuJoCo で計算し直し、
  最後に全部のバーを置いて最初から通しで計算して、64 音すべてが狙った時刻の ±4ms 以内に鳴ることを確かめている。
- **バーの長さ**: 厚さ 8mm のアルミの棒の1次の曲げ振動がその音の高さになる長さ（D5 で 26.7cm、B6 で 14.6cm）。振動の節（端から 22.4%）をゴムで支える。
- **音**: バーの音はアルミの棒の振動モード（1 : 2.76 : 5.40）の合成、強さは衝突の速さから。ガラスが当たる高い「チッ」、トレーの木の音、転がる音も合成。

## 作り直す手順

```bash
pip install mujoco numpy scipy soundfile opencv-python-headless
tools/download_assets.sh
python3 sim/design.py
blender -b -P blender/build_scene.py
blender -b data/chime.blend -P blender/check_framing.py     # ビー玉が画面の外に出ていないか
python3 blender/frame_list.py > render/list.txt
blender -b data/chime.blend -P blender/render_batch.py -- render/frames render/list.txt
python3 tools/interpolate.py render/frames render/full
python3 audio/make_audio.py
cd remotion && npm install && npx remotion render ChimeShort ../out/chime-short.mp4
```

Google Colab（GPU）では `cg-lab/colab/render.ipynb` で `PROJECT="chime"`, `COMP="ChimeShort"`, `NAME="chime-short"`。

## クレジット

- 床・壁のテクスチャ: [ambientCG](https://ambientcg.com/)（CC0）WoodFloor051, Plaster001
- フォント: Noto Sans JP（SIL Open Font License 1.1）
- 曲・効果音: このリポジトリのスクリプトで作曲・合成
