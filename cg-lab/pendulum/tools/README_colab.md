# Colab CLI でレンダリングする（ノートブック不要）

クラウドのセッションから Google 公式の Colab CLI（`uv tool install google-colab-cli --with keyrings.alt`）で Colab の GPU を直接使う。
環境のセットアップスクリプトで Blender・Colab CLI・Python のパッケージ・Remotion の依存が入る。

1. ログイン: `colab sessions` を実行すると認証用の URL が出る。ブラウザで許可して、表示されたコードを貼る。
   トークンはキーリングに保存する。クラウドの環境には OS のキーリングが無いので
   `PYTHON_KEYRING_BACKEND=keyrings.alt.file.PlaintextKeyring`（環境変数に設定済み）でファイルに保存する。
   これが無いとログインしても毎回捨てられる。
2. 持ち出し用の一式を作る（README の「シーン」「持ち出し用」）。
3. `bash tools/colab.sh up`: GPU のセッション（L4 → A100 → T4 の順に空いているもの）を作り、
   `render/bundle/` と `assets/` をまとめた bundle.tgz を **20MB ずつに分けて** アップロードし、向こうでつないでレンダリングを始める。
   - 80MB を超える 1 ファイルの `colab upload` は 500 エラーになる。
   - 起動は Python ファイル経由（`colab exec -f go.py`）。中で `subprocess.Popen([...], stdin=DEVNULL, stdout=ファイル, start_new_session=True)`。
     `nohup ... &` をシェルで投げるやり方や `echo '!cmd' | colab exec` は止まることがあるので使わない。
   - `colab` コマンドには `< /dev/null` を付ける（標準入力を待って止まらないように）。
4. `bash tools/colab.sh status` で進み具合（`/content/progress.log` と描けた枚数）。
5. 終わると `/content/frames.mp4`（crf 10）ができるので `bash tools/colab.sh fetch` で受け取る。
6. `bash tools/colab.sh stop` で止める（止めないとコンピューティングユニットを使い続ける）。
