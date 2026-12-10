# ボールを何段重ねて落とすと、天井まで届く？（Blender Cycles・いつもの部屋・v2 無声 20秒）

床から20cmで、重ねたボール（バスケ・テニス・スーパーボール・ピンポン）を落とす。1次元の連続衝突（反発係数つき）。4段で天井3mに当たる（スロー1/8）。 polygon をひな形にしている。ナレーションなし。

| 手順 | コマンド |
|---|---|
| 時間軸 | `python3 plan.py` → data/timeline.json（回し始め・立ち上がり・止めて離す時刻・ショット） |
| 音 | `python3 audio/make_audio.py` |
| シーン | `python3 tools/assemble.py`（_parts + cardhouse の部屋・ライト）→ `blender -b -P blender/build_scene.py` |
| レンダリング | Colab CLI（L4）: src を送り `tools/colab_render.sh`。1プロセスだと約10秒/フレームなので、colab_render.sh が3プロセス並列で描く（約45分） 。2台に分けるときは tools/half.sh START END（fonts/ipag.ttf を src に入れる） |
| 仕上げ | render/frames.mp4 → render/full/ → `cd remotion && npx remotion render BallStackShort ../out/raw.mp4` → loudnorm -14 LUFS |

