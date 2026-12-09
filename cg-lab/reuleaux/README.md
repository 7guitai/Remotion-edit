# 丸くないのに、板が上下しない？（ルーローの三角形）

おにぎり形（ルーローの三角形）の木のコロに板をのせて転がすと、コロの中心は上下に動くのに、板の高さはまったく変わらない。
理由は「どの向きで測ってもはばが同じ」だから。正三角形とコンパスの作図、同じはばの円との転がりくらべ（1回転で進む距離 = まわりの長さ = π × はば が同じ）、
正方形の中で回すと角がほぼ四角い道をなぞる（四角い穴のドリル）までを見せる 59.5 秒の縦動画（1080×1920・24fps）。
すべてクラウドのセッションで作り、レンダリングだけ Google Colab の GPU を Colab CLI で使う。

| 手順 | コマンド |
|---|---|
| 形・動き・時間軸 | `plan.py`（`python3 plan.py` で、はばが一定・まわりの長さ πW・1回転で πW 進むことを数値で確かめる）と `edit.json` |
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py` → `python3 tools/check_timing.py` で重なりを確かめ、edit.json の narration を直す |
| Remotion・音用データ | `python3 tools/export.py` → data/overlay.json |
| 音 | `python3 audio/make_audio.py` → audio/out/mix.wav |
| シーン | `blender -b -P blender/build_scene.py`（`-- --preview` で低解像度） |
| プレビュー | 静止画: `bash tools/preview.sh OUTDIR フレーム…`、動画: `bash tools/preview_video.sh`（中のコメント参照） |
| 持ち出し用 | `blender -b data/reuleaux.blend -P blender/make_bundle.py` → render/bundle（動きはキーに焼き込み済み） |
| レンダリング | `bash tools/colab.sh up` → `status` → `fetch` → `stop`（SES=ru）→ render/frames.mp4 |
| 仕上げ | `bash tools/finish.sh` → out/reuleaux-short.mp4（-14 LUFS） |
| サムネ | `python3 tools/make_thumb.py [フレーム]` → out/reuleaux-thumbnail.jpg |

しくみ（plan.py）:
- 形: はば W = 10cm。正三角形の各頂点を中心に半径 W の 60° の弧を3本つなぐ。輪郭を 7200 点で持ち、回転・支える関数はすべて数値で求める。
- 床を滑らずに転がる: 床との接点は輪郭の弧長だけ進む。重心の位置 = 接点の位置 − 回した輪郭上の接点の位置。
  ルーローの三角形の重心の高さは 4.23〜5.77cm で上下する（弧が下のとき W − W/√3、角が下のとき W/√3）。
- 板とコロ: はばが一定なので、上下の接点はいつも同じ鉛直線上 → 板の高さはいつも W、板の速さ = W × コロの角速度（円のコロと同じ）。
  3本のコロの向きはわざとばらばら（0°・41°・83°）にしても、板は水平のまま。
- 正方形（一辺 W）の中で回す: 左と下の壁に触れる位置に置けば、右と上の壁にも自動で触れる。角の1つの跡が、角の丸い正方形になる（1回転で4辺とも）。
- 作図の線（Remotion）は、真上からの正投影カメラ（plan.ORTHO）の画面座標を tools/export.py で計算して重ねる。

ナレーション: VOICEVOX:青山龍星
