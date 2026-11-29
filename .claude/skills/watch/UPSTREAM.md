# watch Skill の出典と監査メモ

- 出典: https://github.com/bradautomates/claude-video （plugin "watch" v0.3.2）
- コミット: 03ceb42f7fa2c4439aca01752118044baabffb8f（2026-09-25）
- ライセンス: MIT（LICENSE を同梱）
- 取り込み日: 2026-11-29。取り込んだもの: `skills/watch/SKILL.md` と `skills/watch/scripts/*.py`（上流の export-ignore 対象 build-skill.sh 等は除外）
- 取り込んでいないもの: SessionStart フック（`hooks/`。依存チェックの案内を出すだけ）、テスト、Codex 用設定
- 変更点: SKILL.md の末尾に「このリポジトリでの運用」を追記。スクリプトは無改変

## 監査結果（2026-11-29）
- 実行時は Python 標準ライブラリのみ。難読化・base64・eval/exec・shell=True なし。外部コマンドは引数リストで実行
- 通信先: yt-dlp（動画サイト・CDN）、Gemini エンジン時のみ generativelanguage.googleapis.com（キーはヘッダー送信）、
  Groq/OpenAI 選択時のみ抽出音声をアップロード
- インストール処理は setup.py の明示操作時のみ: macOS で brew install、`--install-whisperx` 時に uv インストーラ
  （astral.sh の install.sh を curl 取得して sh 実行）と PyTorch 等を取得（約 1.5GB）。Linux では apt はヒント表示のみで sudo は実行しない
- 削除処理は自分の作業ディレクトリ内のフレームと、固定パスの WhisperX venv のみ
- 設定・キーは `~/.config/watch/.env`（パーミッション 0600）

更新するときは上流の差分を同じ観点で確認してから置き換えること。
