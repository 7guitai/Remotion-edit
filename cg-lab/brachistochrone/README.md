# 距離は直線が一番短い。なのに、先に着くのは曲がった坂。なぜ？

クルミ材と真鍮・金属レールで作った最速降下曲線（サイクロイド）と直線レールの比較装置に、鋼球を同時に転がす 54 秒・8 カット構成の縦動画。
スタートゲート接写、急降下のスロー追従、ゴールベル写真判定、さらに途中に置いた金の玉と頂上の銅の玉が同時にゴールする「等時性（タウトクロン）」のツイストまでを、被写界深度（f/2.6〜f/5.6）と滑らかなカメラワークで描く。

| 手順 | コマンド |
|---|---|
| シミュレーション | `python3 sim/race.py` → `data/sim.json`, `data/metrics.json` |
| ナレーション | VOICEVOX エンジンを起動して `python3 audio/voice.py` |
| 音 | `python3 audio/make_audio.py`（ゲート解除音・走行音・真鍮ベル・同時着和音・BGM） |
| シーン | `blender -b -P blender/build_scene.py` → `data/brachistochrone.blend` |
| 持ち出し用 | `blender -b data/brachistochrone.blend -P blender/make_bundle.py` → `render/bundle/` |
| レンダリング | `bash tools/colab.sh up` → `status` → `fetch` → `stop`（1296 フレーム）→ `render/frames.mp4` |
| 仕上げ | `bash tools/finish.sh` → `out/brachistochrone-short.mp4`（-14 LUFS） |
| サムネ | `python3 tools/make_thumb.py` → `out/brachistochrone-thumbnail.jpg` |

ナレーション: VOICEVOX:青山龍星
