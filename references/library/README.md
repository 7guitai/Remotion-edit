# 演出ライブラリ（一般化したプリセットのみ）

参考動画から抽出し、汎用化できた演出だけをここに記録する。

- 置いてよいもの: 抽象パラメータ（テンポ分布、ズーム倍率・easing、パン量、字幕スタイル指標）、出典メモ（URL・確認日・権利状況）、適用場面、バージョン、テスト結果
- 置かないもの: 元動画・抽出フレーム・音声・文字起こし全文・元の台詞や固有の言い回し（`artifacts/` に置き、Git 管理外）

記録形式の例（`<preset-id>.json`）:

```json
{
  "id": "gentle-zoom-in",
  "version": 1,
  "type": "motion",
  "parameters": { "start_scale": 1.0, "end_scale": 1.12, "duration_ms": 1800, "easing": "ease-out" },
  "applies_to": "感情が動く台詞のカットで人物に寄る",
  "sources": [{ "source_id": "ref-001", "url": null, "rights_status": "confirmed", "checked_at": "2026-11-29", "cut_ids": ["C004"] }],
  "remotion": "src/reference-presets/MotionLayer.tsx (motion.type=zoom)",
  "tests": "review の動きの再現ゲートで zoom-in を検出"
}
```
