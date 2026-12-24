#!/usr/bin/env bash
# 最後の予告で引用した Anthropic 公式の実演映像
set -euo pipefail
cd "$(dirname "$0")/.."
bash tools/clip.sh temp0 syrup https://assets.claude.com/fd81d5a3f1ed6c78a02acce34937b73f81b33e5b.mp4 4 6
