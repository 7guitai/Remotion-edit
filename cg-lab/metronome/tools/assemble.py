"""blender/build_scene.py を _parts と cardhouse の共通部分から組み立てる。"""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
CH = (R.parent / "cardhouse" / "blender" / "build_scene.py").read_text().splitlines(keepends=True)
P = R / "blender" / "_parts"
out = P.joinpath("head.py").read_text()
out += "".join(CH[44:284])        # ユーティリティ・マテリアル・部屋（45〜284行）
out += P.joinpath("main.py").read_text()
out += "".join(CH[646:807])       # ライティング・レンダー設定（647〜807行）
out += '''
out = ROOT / "data" / ("metronome_preview.blend" if PREVIEW else "metronome.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
'''
(R / "blender" / "build_scene.py").write_text(out)
print("ok", out.count("\n"), "lines")
