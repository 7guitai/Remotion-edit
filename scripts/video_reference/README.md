# 参考動画の演出分析 CLI（scripts/video_reference）

参考動画をカット単位に分解し、**抽象的な演出パラメータ**（テンポ・ズーム/パン・easing・音量）を取り出して、
**独自の台本と素材**で Remotion のデモを作り、品質を検査するためのツールです。
元動画そのものの複製・再投稿や、元の台詞・画像・音源の流用には使いません。

## 準備

```bash
# ffmpeg / ffprobe（6.x で確認）を OS に入れておく
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r scripts/video_reference/requirements.txt
pip install opencv-python-headless                 # 任意: ズーム倍率・回転の推定
python3 -m scripts.video_reference doctor          # 依存の確認
```

## 流れ

```bash
# 1) 分析（権利を確認済みのローカル動画のみ。YouTube URL は --source-url で出典として記録するだけ）
python3 -m scripts.video_reference analyze --input ref.mp4 --out artifacts/video-reference/ref-001 \
    --rights-confirmed --source-url "https://..."
#    → analysis.json / manifest.json / report.md / contact-sheet.png / frames/ / stages/ / logs/

# 2) contact-sheet.png で境界の前後を目視。誤検出・見逃しは手動修正して再実行（変更のないステージはキャッシュ）
echo '{"add_ms":[12340], "remove_ms":[20500], "types":{"30000":"fade"}}' > overrides.json
python3 -m scripts.video_reference analyze --input ref.mp4 --out artifacts/video-reference/ref-001 \
    --rights-confirmed --overrides overrides.json

# 3) 独自台本 + 抽出プリセット → Remotion 用タイムライン
python3 -m scripts.video_reference plan --analysis artifacts/video-reference/ref-001/analysis.json \
    --script docs/video-reference/examples/demo-script.json --out src/reference-presets/demo/demo-plan.json

# 4) レンダリング（デモ Composition: reference-demo）
npx remotion render src/index.ts reference-demo out/reference-demo.mp4

# 5) 品質検査（強制ゲート + 比較画像。人間の確認項目は「未評価」のまま残る）
python3 -m scripts.video_reference review --video out/reference-demo.mp4 \
    --plan src/reference-presets/demo/demo-plan.json --out artifacts/video-reference/review/demo \
    --reference artifacts/video-reference/ref-001
```

権利確認フラグ（`--rights-confirmed` / `--synthetic`）がないと `analyze` は実行されません。フラグは本人確認の記録であって法的判断ではありません。

## ステージと測定方法

| ステージ | 内容 | 区分 |
|---|---|---|
| probe | ffprobe: 解像度・fps(有理数)・回転・音声有無・SHA-256 | 実測 |
| detect | 全フレームを 96px グレーでデコードし、フレーム差を近傍平均で正規化（適応型）。黒を経由する境界はフェード。PTS 基準・整数 ms・半開区間 | 境界=推定（信頼度付き）、時刻=実測 |
| frames | カットごとに開始直後(2枚目)/中間/終了直前(最後から2枚目)＋境界前後。`--dense` で 25/75% も。コンタクトシートに ID と時刻を焼き込む | 実測 |
| audio | ebur128 (integrated LUFS / true peak)、silencedetect、カット別 RMS/peak、立ち上がり候補 | 実測（立ち上がりは候補） |
| motion | OpenCV ORB+RANSAC の相似変換で倍率・回転・移動、5点から easing 候補。OpenCV なしは位相相関で移動のみ | 推定 |
| presets | テンポ分布・動き（似たものをまとめる）・ラウドネスを汎用プリセット化 | 推定から一般化 |
| validate | JSON Schema + 連続性・先頭0・末尾=尺・ID一意・フレーム時刻・bbox・ファイル実在 | — |

キャッシュキー = 入力 SHA-256 + 設定 + ツールバージョン + ステージバージョン + 上流キー。出力は一時ファイル経由で原子的に置き換え。
失敗時は部分結果と `manifest.json` の `errors`、`logs/<stage>.log` が残り、終了コード 1。

**未実装（スキップのみ・記録上は未測定）**: OCR による字幕検出、ASR（文字起こし）、人物/字幕の bbox、ストーリー構造の自動抽出。
必要な箇所だけ代表フレームを見て人が記録する（Skill: typography-analysis / layout-analysis / story-analysis / transcription）。

## テスト

```bash
npm run test:video-ref     # Python unittest（合成動画で統合テスト）+ TS タイムラインの node テスト
python3 -m scripts.video_reference synth --preset basic --out artifacts/video-reference/synth/basic.mp4  # 合成動画のみ作る
```

合成プリセット: basic（9:16/30fps/6秒、2秒・4秒でカット、ズーム・パン・トーン音声）、no-audio、fade、subtitle-only（字幕帯だけ変化）、
short-cut（3フレーム）、single、still、vfr、corrupt。パスに日本語と空白を含めてテストする。
