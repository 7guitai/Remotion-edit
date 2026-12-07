# 砂をのせた板を、音でふるわせると？（クラドニ図形）

黒い金属の正方形の板に砂をまき、中心の加振器で音を鳴らしてふるわせると、砂がゆれない線（節線）に集まって模様ができる。
音を高くするたびに、模様が細かく変わっていく 57 秒の縦動画。途中で、板のゆれ方を色と大きな曲がりで見せて理由を説明する。
すべてクラウドのセッションで作り、レンダリングだけ Google Colab の GPU を Colab CLI で使う。

| 手順 | コマンド |
|---|---|
| 時間軸 | edit.json と plan.py（モード (n,m)、音の高さ 55·(n²+m²) Hz、切り替えのすべり、説明用の曲がり） |
| 砂のシミュレーション | sim/sand.py と rt.py（砂粒 12 万個。ゆれ \|W\| に応じてはね、ゆれの小さい側へずれる） |
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py` |
| 音・Remotion 用データ | `python3 tools/export.py` → data/timeline.json、`python3 audio/make_audio.py` → audio/out/mix.wav |
| シーン | `blender -b -P blender/build_scene.py`（`-- --preview` で低解像度） |
| プレビュー | `bash tools/preview.sh OUTDIR フレーム…` |
| 持ち出し用 | `blender -b data/chladni.blend -P blender/make_bundle.py` → render/bundle（シミュレーション一式ごと） |
| レンダリング | `bash tools/colab.sh up` → `status` → `fetch` → `stop`（SES=cl）→ render/frames.mp4 |
| 仕上げ | `bash tools/finish.sh` → out/chladni-short.mp4（-14 LUFS） |
| サムネ | `python3 tools/make_thumb.py [フレーム]` |

しくみ:
- 板のゆれ方は、四辺が自由な正方形板の近似モード W = [cos(nπx)cos(mπy) + cos(mπx)cos(nπy)]/2。n, m とも偶数のものだけ使う
  （中心を加振器で動かすので、中心がゆれる場所になるモード）。
- 砂粒の位置はシミュレーション結果を焼き込まず、レンダリングの各フレームの直前に blender/hook.py がシミュレーションを 1 フレーム進めて書き込む
  （乱数の種が同じなのでどこで動かしても同じ。持ち出し用の一式は 3 MB）。
- 砂の山の高さは 2mm 角のマスの粒の数から、はねる高さはその場所のゆれの大きさから。

ナレーション: VOICEVOX:青山龍星
