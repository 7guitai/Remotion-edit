#!/bin/bash
# blender/*.part をつないで blender/build_scene.py を作る
cd "$(dirname "$0")/../blender"
cat _head.part _room.part _scene.part _light.part _tail.part > build_scene.py
