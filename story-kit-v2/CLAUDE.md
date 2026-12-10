# 心にしみる話キット

このフォルダで作業するときは、**最初に `AGENTS.md` を最後まで読み、その手引きに従うこと**（作り方・決まり・使用済みの BGM と人物はすべて AGENTS.md にある）。次に `docs/stories.md`（今までの話）を読む。

@AGENTS.md

## 役割分担（Claude と Gemini）
- 作業の実行は Gemini（`agy` CLI）に任せ、Claude は指示・レビュー・改善指示を担当する。
- 依頼はこのフォルダで `agy -p "<指示>" --model gemini-4-hydrogen-medium --mode accept-edits --settings agy-settings.json`、続きは `agy -c -p ...`。許可するコマンドは `agy-settings.json`（足りないときは追記してユーザーに伝える）。
- レビューでは、Gemini の報告をうのみにせず、出力（`out/<id>-sheet.png`・動画のコマ・差分）を Claude 自身が開いて、AGENTS.md の決まり（8章の確認項目など）に照らして確認する。
