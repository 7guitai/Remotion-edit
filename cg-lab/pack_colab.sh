#!/usr/bin/env bash
# Colab に送る src.tgz を作る:  bash cg-lab/pack_colab.sh <id>   → cg-lab/<id>/render/src.tgz
set -euo pipefail
cd "$(dirname "$0")"; I="${1:?id}"; [ -f "$I/tools/assemble.py" ] && python3 "$I/tools/assemble.py"; python3 "$I/plan.py" >/dev/null; mkdir -p "$I/render"
tar czf "$I/render/src.tgz" --exclude=node_modules --exclude=remotion --exclude=render --exclude=audio --exclude=out --exclude=assets --exclude=assets_bgm --exclude='*.blend' "$I"
ls -la "$I/render/src.tgz"
