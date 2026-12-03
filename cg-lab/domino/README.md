# 小さなドミノで巨大なドミノは倒せる？（Blender CG Shorts）

フォトリアルな 3DCG で「〇〇は△△できる？」を検証する縦型ショート動画（1080×1920・24fps・約52秒）。

1枚目は高さ1.5cm・0.3g、1枚ごとに1.5倍ずつ大きくして13枚目は約2m・約700kg。
ビー玉で1枚目を押すと、連鎖して巨大なドミノが倒れる——という実験を、物理シミュレーションで再現しています。

## しくみ

```
MuJoCo（物理）           sim/simulate.py        → data/sim.json（全ボディの位置・回転 600Hz、接触イベント）
Blender（Cycles）        blender/build_scene.py → data/domino.blend（部屋・ドミノ・ビー玉・カメラ9カット）
                         blender/render_batch.py→ render/frames/（PNG）
補間                     tools/interpolate.py   → render/full/（全1260フレーム）
音（VOICEVOX＋合成）      audio/voice.py, audio/make_audio.py → audio/out/mix.wav
Remotion（合成）          remotion/              → out/domino-short.mp4（テロップ・寸法線・ビネット・音声）
```

- **物理**: MuJoCo で実寸のまま計算（タイムステップ 0.04ms）。すき間は各ドミノの高さの0.8倍、ドミノ同士の摩擦0.2で、13枚すべてが倒れる。
  ビー玉が当たってから最後の1枚が床に倒れるまで約6.7秒（実時間のまま使用）。
- **カット割り**: `edit.json`（カットの時刻・ナレーションの開始時刻・テロップ位置）。カメラワークは `build_scene.py` の `cam_*` 関数。
  連鎖のカットは「いま倒れているドミノ」を追い、ドミノの大きさに比例してカメラが引いていく。
- **レンダリング**: Cycles（CPU）6サンプル＋OpenImageDenoise（アルベド・法線付き）、モーションブラー・被写界深度あり。
  物理が動くカット（連鎖・衝突・スロー）は全フレーム、カメラだけが動く静止シーンのカットは1フレームおきにレンダリングし、
  間を双方向オプティカルフローで補間（実フレームとの比較で PSNR 37〜51dB）。
- **効果音**: シミュレーションの接触イベントから合成。ドミノの大きさで音程・余韻が変わる（1枚目は約3.6kHz の「カチッ」、13枚目は数十Hz の「ドン」）。
  スロー再生のカットは音程も下げる。BGM もカット割りに合わせて合成（衝突の直前で無音にする）。

## 作り直す手順

```bash
pip install mujoco numpy scipy soundfile opencv-python-headless pillow
tools/download_assets.sh                      # 床・壁のテクスチャ（ambientCG, CC0）
python3 sim/simulate.py                       # 物理 → data/sim.json
python3 blender/make_textures.py              # ドミノの目のマスク画像
blender -b -P blender/build_scene.py          # シーン → data/domino.blend（--preview で低解像度版）
python3 blender/frame_list.py > render/list.txt
blender -b data/domino.blend -P blender/render_batch.py -- render/frames render/list.txt   # 中断しても再開できる
python3 tools/interpolate.py render/frames render/full
python3 audio/voice.py                        # VOICEVOX エンジンを起動しておく
python3 audio/make_audio.py
blender -b data/domino.blend -P blender/export_annotations.py
cd remotion && npm install && npm run render  # → out/domino-short.mp4
```

確認用: `bash blender/preview_sheet.sh 出力.jpg フレーム番号...`（プレビュー blend で指定フレームを並べた画像）。

所要時間の目安（4コア CPU）: 1フレーム約35秒 × 791フレーム ≈ 8時間。

## クレジット

- ナレーション: **VOICEVOX:青山龍星**（概要欄に表記が必要）
- 床・壁のテクスチャ: [ambientCG](https://ambientcg.com/)（CC0）WoodFloor051, Plaster001
- フォント: Noto Sans JP（SIL Open Font License 1.1）
- BGM・効果音: このリポジトリのスクリプトで合成（`audio/make_audio.py`）
