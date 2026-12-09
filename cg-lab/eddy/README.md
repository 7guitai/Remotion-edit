# 磁石を銅のパイプに落とすと？（うず電流）

ネオジム磁石（直径15mm・長さ15mm・20g）を長さ1mのパイプに落とす 77 秒の縦動画。
銅では約5秒（自由落下の約11倍）、アルミ約3秒、透明なパイプは一瞬。パイプの手前半分を切った図で、磁力線とうず電流（下と上で逆向き）を見せる。
後半は「どこで使われているか」: フリーフォールのブレーキ、IH調理器、自動販売機の硬貨の見分け。

| 手順 | コマンド |
|---|---|
| シミュレーション | `python3 sim/fall.py --save` → data/sim.json |
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py` |
| 音 | `python3 audio/make_audio.py` |
| シーン | `python3 tools/assemble.py && blender -b -P blender/build_scene.py`（`-- --preview` で低解像度） |
| ラベルの位置 | `blender -b data/eddy.blend -P blender/export_annotations.py` → data/annotations.json |
| 持ち出し用 | `blender -b data/eddy.blend -P blender/make_bundle.py`、list.txt は 1〜1263 と 1718〜1848（F_use は静止画を使う） |
| レンダリング | Colab CLI。描けたフレームを 15 分ごとに render/full へ取り込む |
| 仕上げ | render/full → render/frames.mp4 → `bash tools/finish.sh` → out/eddy-short.mp4 |

しくみ:
- **ブレーキのモデル**: 力 = k × 速さ。終端速度 銅 0.20 m/s、アルミ 0.33 m/s。入口・出口の 3cm ではブレーキが弱い。
- **断面図**: 銅のパイプを前後の半分に分け、E_inside のカットだけ手前半分を消す。磁力線は双極子の線（r = C sin²θ）、
  うず電流は磁石の下（オレンジ）と上（青）のリングで、流れる向きに明るい筋が動く。
- **Remotion**: ストップウォッチ、1m を通りぬける時間の比べ、3本の競争（画面下に3列、点線でパイプとつなぐ）、
  断面図の説明（押し返す・引き止める・ブレーキ）、身の回りの図解（フリーフォール・IH・自販機）。

ナレーション: VOICEVOX:青山龍星
