#!/usr/bin/env bash
# この動画で引用した Anthropic 公式の実演映像
set -euo pipefail
cd "$(dirname "$0")/.."; U=https://assets.claude.com
bash tools/clip.sh opus56 syrup $U/fd81d5a3f1ed6c78a02acce34937b73f81b33e5b.mp4 4 15.9
bash tools/clip.sh opus56 p55 $U/8bc8352d7245e17dc2bcc38d72424bb4b215cd8e.mp4 5 50 6.2
bash tools/clip.sh opus56 p56 $U/8da90e9347304ca67c474bbd4408e14457f4c501.mp4 13 47.4 9
bash tools/clip.sh opus56 b55 $U/e22eb2e716f62ef2084a6d43f7b53518ededf865.mp4 18 36 9
bash tools/clip.sh opus56 b56 $U/886fae760071841226c7635869d644ba76ba9bb4.mp4 15 40 10
