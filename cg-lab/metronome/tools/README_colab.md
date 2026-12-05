# Colab CLI でレンダリングする（ノートブック不要）

クラウドのセッションから Google 公式の Colab CLI（`uv tool install google-colab-cli`）で Colab の GPU を直接使う。

1. ログイン: `colab sessions` などを実行すると認証用の URL が出る。ブラウザで許可して、表示されたコードを貼る。
2. 持ち出し用の一式を作る:
   `blender -b -P blender/build_scene.py && blender -b data/metronome.blend -P blender/make_bundle.py`
   → `render/bundle/` と `assets/` を `bundle.tgz` にまとめる
3. `colab new -s mt --gpu L4`（空いていなければ A100 / T4）
4. `colab upload -s mt bundle.tgz /content/bundle.tgz`、`colab upload -s mt tools/colab_render.sh /content/render.sh`
5. 起動は Python ファイル経由（`colab exec -f go.py`。中で `subprocess.Popen("nohup setsid bash /content/render.sh ... &")`）。
   `echo '!cmd' | colab exec` は止まることがあるので使わない。
6. 進み具合は `/content/progress.log`。終わると `/content/frames.mp4`（crf 10）ができるので `colab download` で受け取る。
7. `colab stop -s mt` で止める（止めないとコンピューティングユニットを使い続ける）。
