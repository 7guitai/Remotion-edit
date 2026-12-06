# Kinetic light sculpture（海外向け ASMR・24 秒ループ）

暗い部屋で 21×21 = 441 個の光る玉を細いワイヤーで吊り、高さだけを動かして模様を作る縦動画（1080×1920・24fps・24 秒）。
0 秒の波紋 → 6 秒の斜めの波 → 12 秒の回るらせん → 18 秒の 4 源の干渉 → 24 秒で波紋に戻る。色相もカメラ（1 周）も 24 秒周期。
音は、玉の輪（中心からの距離 10 段）が頂上に来るたびにその輪の音程（D ペンタトニック、外ほど高い）と、やわらかい和音のパッド。

| 段階 | コマンド |
|---|---|
| 動きの確認 | `python3 plan.py` |
| 音 | `python3 audio/make_audio.py` |
| シーン | `blender -b -P blender/build_scene.py`（部屋の共通部分は使わない単独のシーン。`-- --preview` で低解像度） |
| 持ち出し用 | render/bundle に data/lights.blend・list.txt（1〜576）・render_batch.py・use_gpu.py（テクスチャなし。空の assets/ を作っておく） |
| Colab で描画 | `bash tools/colab.sh up / status / fetch / stop` |
| 仕上げ | `bash tools/finish.sh && python3 tools/make_thumb.py` → out/lights-short.mp4 |
