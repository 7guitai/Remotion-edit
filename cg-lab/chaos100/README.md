# 二重振り子100本、0.0001度ずつ違うと何秒でバラける？

1本の長い軸に 14mm おきに取り付けた虹色の二重振り子100本を、腕2の放す角度だけ 0.0001° ずつ変えて同時に放す 58.5 秒の縦動画。
正面（軸の向き、正投影のカメラ）から見ると100本が重なって1本に見え、放してから約9.5秒で虹色にほどける。
前作（cg-lab/pendulum: 3本・0.001°ずつ）と比べ、差を10分の1にしても、となりどうしが 5cm ズレるまでの時間は 10.8 → 11.5 秒と 0.7 秒しか延びない。

| 手順 | コマンド |
|---|---|
| シミュレーション | `python3 sim/chaos.py 0.0001 --save` → data/sim.npz, data/sim.json（100本、約2分） |
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py` |
| 音 | `python3 audio/make_audio.py`（放す音・風を切る音・広がりに合わせたきらめき） |
| Remotion 用データ | `python3 tools/export.py` → data/overlay.json（毎フレームの時刻と先端の広がり） |
| シーン | `python3 tools/assemble.py && blender -b -P blender/build_scene.py`（`-- --preview` で低解像度） |
| 持ち出し用 | `blender -b data/chaos100.blend -P blender/make_bundle.py`、render/bundle に list.txt（1〜1404）・render_batch.py・use_gpu.py |
| レンダリング | `bash tools/colab.sh up` → `status` → `fetch` → `stop` → render/frames.mp4 |
| 仕上げ | `bash tools/finish.sh` → out/chaos100-short.mp4（-14 LUFS） |
| サムネ | `python3 tools/make_thumb.py` |

しくみ:
- 腕・おもり・摩擦は前作と同じ（剛体の二重振り子、DOP853、rtol 1e-12）。
- 腕を下から支える2本の棒（ゲート）が、放す瞬間に軸の外へ振り下ろされる。
- 正面のカットは正投影のカメラで、手前の柱は近クリップで消す。
- 光の軌跡は先端の点列に「シーンの時刻」を持たせ、ジオメトリノードで直近 0.9 秒だけ残す。スローのカットも同じ点列を別の時刻で並べる。色は点の属性 col。

ナレーション: VOICEVOX:青山龍星
