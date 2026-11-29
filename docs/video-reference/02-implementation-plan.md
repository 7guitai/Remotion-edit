# 実装順序とCLI契約
以下は新規提案。既存構造を優先して名前を調整し、変更理由を報告する。

```
.claude/skills/<skill>/SKILL.md
scripts/video_reference/    # Python CLI、各ステージ、設定
schemas/video-analysis.schema.json
src/reference-presets/    # Remotionの純粋な演出部品（既存配置に合わせる）
references/library/       # 一般化したプリセット・出典メモのみ
artifacts/video-reference/ # Git管理外の実行成果物
```

## P0 調査・導入
Gitの状態、既存フレーム規約、Remotionバージョン、Node/Python/ffmpeg、依存の有無を取得。既存テストのベースラインを記録。Python venvを分離し、依存の固定と環境チェックを用意。既存のCI・本番JSONは変更禁止。

## P1 MVP (最優先)
CLI候補: `python -m scripts.video_reference analyze --input <local.mp4> --out <job-dir> --rights-confirmed`。権利フラグは本人確認の記録であって法的判断ではない。ユーザーが権利確認を明示していない場合、合成動画のみ使用する。
- `probe` はffprobe JSONを保存、入力ハッシュ・メタデータを記録。
- `detect` はPySceneDetect/適切な代替で境界候補を生成。冒頭・末尾・短いカット・誤検出を確認し、手動修正可能にする。
- `frames` は各カットの開始直後/中点/終了直前と必要箇所を抽出。VFRはPTS基準、切り替え直後のフレームを誤抽出しない。コンタクトシートに時刻とカットIDを焼き込む（分析用のみ）。
- `validate` はschemaとカット連続性を検証。`analysis.json`、`manifest.json`、`contact-sheet.png`、`report.md`を生成。
- 再実行時のキャッシュキーは入力SHA256、設定、ツールバージョン、ステージバージョン。出力ファイルを原子的に更新。エラー時は部分結果を残し失敗を明示。

## P2 分析を充実
`audio` (FFmpeg ebur128/silencedetect等)、`transcribe` (faster-whisper CPU int8等、モデル取得とライセンスを確認)、`ocr` (PaddleOCRなど任意)、`motion` (OpenCV)、`layout` (画像と人手チェック)。依存なしではスキップ可能。確信度と証拠を保存。ASRモデルは小さなものから試し、大容量モデルやGPUを自動導入しない。

## P3 Remotionへ接続
`plan` で抽象演出を新規台本用タイムラインへ変換。既存episode schemaは別途調査。分析JSONは読み取り専用。`src/reference-presets/`候補に字幕、zoom/pan/punch、shake、enter/exit、タイトル帯、感情マークを追加。fpsに依存しない秒ベースの入力を整数フレームへ丸め、端点の連続性・合計尺を保証。既存コンポーネントがあれば再利用。デモは独自素材のみ。

## P4 品質ゲート
`review` で完成動画をprobeし、計画との尺・字幕同期・境界差・音声ピーク・画面切れを検査。参考動画との比較は抽象的な指標（テンポ分布・構図・動き・密度）を優先。異なる素材を使うため全画面SSIM等を合否基準にしない。`docs/04-quality-gates.md` 参照。

## 成果物契約
job-dir: manifest.json (input hash, stage status, versions, errors, settings), analysis.json, report.md, contact-sheet.png, frames/, audio/ (必要時), logs/。存在しない機能の成果物を偽造しない。各ステージは成功/部分成功/失敗/スキップと理由を記録。CLIの `--help` とREADMEを用意。
