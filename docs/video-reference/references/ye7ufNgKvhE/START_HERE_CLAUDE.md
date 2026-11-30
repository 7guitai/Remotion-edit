# Claude Code 実装指示書（参考動画 `ye7ufNgKvhE` 演出プリセット統合）

あなたは既存の Remotion 動画制作リポジトリの実装担当です。
展開済みの分析キット（`analysis/analysis.json`、`presets/remotion-presets-spec.md`、`storyboard/production-plan-template.md`）を読み込み、参考動画から抽出した**抽象的な2ch風解説ショート演出プリセット**を既存プロジェクトに安全に追加し、独自台本・許諾済み素材による新規デモ Composition を作成してください。

## 絶対条件
1. **既存資産の保護**: まず `git status`、ブランチ、`package.json`、既存 `src/`、既存制作JSON、レンダリングコマンドを確認する。既存変更を消さず、新規ブランチ（例: `feat/2ch-sunburst-presets`）または worktree で作業する。`main`・既存本番ワークフロー・自動投稿機構は変更しない。
2. **権利・独自性の徹底**: 参考動画（`https://www.youtube.com/shorts/ye7ufNgKvhE`）は `rights_status: unknown` の出典メタデータである。元動画の台詞・画像・音源は一切複製・同梱しない。デモには独自台本とプロジェクト内の許諾済み素材（または自作のプレースホルダー図形）のみを使用する。
3. **実測と推定の区別**: `analysis/analysis.json` の数値は YouTube 1fps フレーム観察に基づく推定値（`status: estimated`）である。未測定の音声指標（LUFS/dBTP）などを架空の数値で埋めない。
4. **追加課金・外部送信禁止**: 新たな有料API導入、自動 push、公開・投稿、秘密情報の出力を行わない。

## 実装ステップ
1. **構成確認 & バリデーション**
   - 既存リポジトリのフレーム規約（fps、幅・高さ、safe area、既存字幕コンポーネント）を調査して報告する。
   - 必要なら `python tools/validate_analysis.py analysis/analysis.json` で分析JSONの整合性を確認する。
2. **汎用 Remotion プリセット実装**（`presets/remotion-presets-spec.md` 準拠）
   - `SunburstRotatingBg`: 放射状サンバースト背景の連続回転コンポーネント（色・本数・回転速度をprops化）
   - `FramedCard`: 白背景・太黒枠・役割別5色パレット対応のテロップカード＋左スライドインアニメーション
   - `TsukkomiStack`: 1カット内で下部カードを0.7〜1.0秒間隔で2〜3段積み上げるスタックコンポーネント
   - `CenterPhotoFrame`: 中央画像枠＋任意の白枠赤文字ラベル帯（`PhotoCaptionPill`）
   - すべて **秒ベース（ms / sec）入力 → 整数フレーム丸め** とし、30fps / 60fps どちらでも同じ秒数・端点整合性になるように実装する。
3. **新規デモ Composition の作成**
   - `storyboard/production-plan-template.md` の構造（11カット・約48秒、または短縮版3カット検証デモ）をベースに、**完全オリジナルの別テーマ台本**で新規デモ Composition を作成する。既存の episode schema は直接書き換えず、必要なら変換アダプタを別途用意する。
4. **検証・品質確認**
   - 既存テスト・型チェック（`tsc` 等）が悪化していないことを確認する。
   - 開始・中間・終了および積み上げツッコミ区間の静止画プレビュー（または試験レンダリング）を行い、スマホ縦画面の safe area（下部・右側のYouTube Shorts UI干渉領域）と文字可読性を確認する。
   - 変更ファイル一覧、実行コマンド、確認結果、未確認項目、ロールバック方法を報告する。
