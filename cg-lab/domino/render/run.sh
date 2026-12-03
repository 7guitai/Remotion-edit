#!/bin/bash
cd "$(dirname "$0")/.."
blender -b data/domino.blend -P blender/render_batch.py -- render/frames render/list.txt >> render/log.txt 2>&1
