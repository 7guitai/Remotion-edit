# 参考動画分析キット（Claude Code用）: ye7ufNgKvhE

- **対象URL（出典メタデータ）**: https://www.youtube.com/shorts/ye7ufNgKvhE
- **チャンネル / タイトル**: 【解説】なのだ新聞 / 科学者「なんで毒抜けてんの！？」日本人「知らん！うまい！（モグモグ）」
- **尺**: 48秒（推定 11カット）
- **分析日**: 2026-11-30
- **権利ステータス**: `unknown`（第三者の公開動画。**抽象的な演出技法・構図・テンポ構造のみを参照し、元動画の画像・音声・台本は一切流用しないこと**）

## 同梱ファイル
- `START_HERE_CLAUDE.md` — Claude Code にそのまま貼り付けて使える実装指示書
- `analysis/analysis.json` — `video-analysis.schema.json` 準拠の構造化分析データ（バリデーション済み）
- `analysis/analysis-report.md` — カット構成・構図・字幕・動き・音声・ストーリーの詳細レポート
- `analysis/copyright-check.md` — 権利確認・独自性チェックリスト
- `presets/remotion-presets-spec.md` — Remotion で再利用可能な6種類の演出プリセット仕様
- `storyboard/production-plan-template.md` — この動画の48秒・11カット構成を独自台本で再構築する絵コンテテンプレート
- `schemas/video-analysis.schema.json` — 分析JSONスキーマ
- `tools/validate_analysis.py` — スキーマ＆タイムライン整合性チェッカー

## Claude Code での最短手順
1. このZIPを任意の作業フォルダへ展開する（既存リポジトリへ直接上書きしない）。
2. 既存の Remotion プロジェクトのルートで Claude Code を起動する。
3. `START_HERE_CLAUDE.md` の内容を貼り付け、展開先パスを伝える。
