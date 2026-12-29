#!/bin/bash
# bash st.sh <id> out.jpg 0,1.5,… [列] … 静止画の一覧
cd "$(dirname "$0")"; export NODE_PATH=${NODE_PATH:-/opt/node-tools/node_modules}; VID=$1 node shot.cjs ${W:-540} $2 $3 $4 2>&1 | grep -v "GL Driver\|^[0-9.]* [0-9]*$"
