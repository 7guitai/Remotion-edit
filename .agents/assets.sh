#!/usr/bin/env bash
# 配布元から取り直せない素材（立ち絵・コノハ・録画）を、非公開の置き場所の zip からこのリポジトリに展開する。
# zip の中身はリポジトリのルートからのパス。展開先は .gitignore 済み（公開リポジトリにコミットしない）。
#   bash .agents/assets.sh zunda|konoha     名前がこれで始まる zip を展開する
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"; K="${1:?zunda か konoha}"
[ "$K" = konoha ] && T="$R/explainer/public/chars/konoha/idle.png" || T="$R/zundamon/public/characters/zundamon-ahiru/normal.png"
[ -s "$T" ] && { echo "素材 $K: 入っています"; exit 0; }
n=0
while IFS= read -r z; do echo "展開: $z"; python3 - "$z" "$R" <<'PY'
import sys, zipfile
zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])
PY
  n=$((n+1)); done < <(find "${ASSETS_DIR:-/nonexistent}" "$R/.." /home/antigravity /workspace -maxdepth 4 -name "$K-*.zip" -not -path '*/node_modules/*' 2>/dev/null | sort -u)
[ -s "$T" ] || { echo "素材 $K の zip が見つかりません（$n 個展開）。ユーザーに、素材の非公開リポジトリをこのプロジェクトに追加するか、$K-*.zip をアップロードしてもらってください。別の絵で代用しない。"; exit 1; }
echo "素材 $K OK"
