# cg-lab を Google Colab の GPU で仕上げる

`render.ipynb` を Colab で開いて「すべてのセルを実行」すると、
Blender（Cycles・NVIDIA GPU）でのレンダリング → 補間 → Remotion 合成 → 音量の調整まで行い、
完成動画を Google ドライブの `cg-lab/<プロジェクト>/` に保存する。中身は `run.sh`。

- 描いたフレームはドライブの `cg-lab/<プロジェクト>/frames/` に1枚ずつ保存するので、接続が切れても再実行で続きから。
- 進み具合は `cg-lab/<プロジェクト>/progress.log`。
- 必要なもの: 各プロジェクトの `render/bundle/`（`blender/make_bundle.py` で作る持ち出し用 blend・フレーム一覧・音声）と、`remotion/`、`tools/`。
- ローカルでの確認（GPU なし・低解像度・数フレーム）:
  `PROJECT=overhang COMP=OverhangShort NAME=t DRIVE=/tmp/d WORK=/tmp/w BLENDER=$(which blender) SKIP_APT=1 LIMIT=5 PCT=15 FRAMES=0-3 bash run.sh`
