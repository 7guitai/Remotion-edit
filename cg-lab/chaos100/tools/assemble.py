"""blender/build_scene.py を _parts と cardhouse の共通部分（ユーティリティ・部屋・照明・レンダー設定）から組み立てる。"""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
CH = (R.parent / "cardhouse" / "blender" / "build_scene.py").read_text().splitlines(keepends=True)
P = R / "blender" / "_parts"
out = P.joinpath("head.py").read_text()
out += "".join(CH[44:284])        # ユーティリティ・マテリアル・部屋（45〜284行）
out += P.joinpath("main.py").read_text()
out += "".join(CH[646:807])       # ライティング・レンダー設定（647〜807行）
out += P.joinpath("tail.py").read_text()
(R / "blender" / "build_scene.py").write_text(out)
print("ok", out.count("\n"), "lines")
