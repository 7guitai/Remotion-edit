"""「くぎの間に玉を700個落とすと、どんな形になる？」の Blender シーンを組み立てて data/galton.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

木のテーブルの上にクルミ材の枠のゴルトンボード（くぎは真ちゅう、前はガラス）。鉄の玉 700 個と赤い玉 3 個の動きは
sim/board.py（MuJoCo）の結果を毎フレームのキーフレームとして焼き込む。
このファイルは _parts/ と cardhouse の共通部分（部屋・マテリアル・ライト）から tools/assemble.py で組み立てる。
"""
import bpy
import bmesh
import json
import math
import random
import sys
from pathlib import Path
from mathutils import Vector, Quaternion, Matrix, noise

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in ARGS


def arg(name, default):
    for a in ARGS:
        if a.startswith(f"--{name}="):
            return float(a.split("=", 1)[1])
    return default


WINDOW_W = arg("window", 380.0)
FILL_W = arg("fill", 110.0)
SUN_W = arg("sun", 6.0)
EXPOSURE = arg("exposure", 0.0)
SPP = int(arg("spp", 24))

EDIT = plan.EDIT
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
TABLE_Z = plan.TABLE_Z
# ---------------------------------------------------------------- ユーティリティ
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def smoother(u):
    u = clamp(u)
    return u * u * u * (u * (6 * u - 15) + 10)


def lerp(a, b, u):
    return a + (b - a) * u


def vlerp(a, b, u):
    return Vector(a).lerp(Vector(b), u)


def mat_set(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def box(name, size, loc, mat=None, bevel=0.0, segs=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width = bevel
        m.segments = segs
        m.limit_method = "ANGLE"
        m.harden_normals = True
        o.data.shade_smooth()
    if mat:
        mat_set(o, mat)
    return o


# ---------------------------------------------------------------- シーン初期化
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start = 1
sc.frame_end = NFR
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"

ASSET = ROOT / "assets"


def tex_node(nodes, path, colorspace="sRGB"):
    n = nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(str(path), check_existing=True)
    n.image.colorspace_settings.name = colorspace
    return n

# ---------------------------------------------------------------- マテリアル
def oak_material(name, scale, sat, val, hue=0.5, rough=(0.26, 0.55), rot=90.0, fine=900.0):
    """ambientCG WoodFloor051 を元にした木の床・天板"""
    m, nd, ln = new_mat(name)
    bsdf = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord")
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / scale, 1 / scale, 1)
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(rot))
    ln.new(tc.outputs["Object"], mp.inputs["Vector"])
    base = "WoodFloor051_4K-JPG/WoodFloor051_4K-JPG"
    col = tex_node(nd, ASSET / f"{base}_Color.jpg")
    rgh = tex_node(nd, ASSET / f"{base}_Roughness.jpg", "Non-Color")
    nrm = tex_node(nd, ASSET / f"{base}_NormalGL.jpg", "Non-Color")
    for t in (col, rgh, nrm):
        t.projection = "BOX"
        t.projection_blend = 0.2
        ln.new(mp.outputs["Vector"], t.inputs["Vector"])
    hsv = nd.new("ShaderNodeHueSaturation")
    hsv.inputs["Hue"].default_value = hue
    hsv.inputs["Saturation"].default_value = sat
    hsv.inputs["Value"].default_value = val
    ln.new(col.outputs["Color"], hsv.inputs["Color"])
    ln.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    rm = nd.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = rough[0]
    rm.inputs["To Max"].default_value = rough[1]
    ln.new(rgh.outputs["Color"], rm.inputs["Value"])
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = fine
    nz.inputs["Detail"].default_value = 1.5
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    add = nd.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = 0.1
    ln.new(nz.outputs["Fac"], add.inputs[0])
    ln.new(rm.outputs["Result"], add.inputs[2])
    ln.new(add.outputs["Value"], bsdf.inputs["Roughness"])
    nm = nd.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.5
    ln.new(nrm.outputs["Color"], nm.inputs["Color"])
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.0002
    ln.new(nz.outputs["Fac"], bump.inputs["Height"])
    ln.new(nm.outputs["Normal"], bump.inputs["Normal"])
    ln.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.5
    return m


def plaster_material(name, color=(0.86, 0.855, 0.84), scale=1.5, rough=0.85):
    m, nd, ln = new_mat(name)
    bsdf = nd["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    tc = nd.new("ShaderNodeTexCoord")
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / scale,) * 3
    ln.new(tc.outputs["Object"], mp.inputs["Vector"])
    nrm = tex_node(nd, ASSET / "Plaster001_2K-JPG/Plaster001_2K-JPG_NormalGL.jpg", "Non-Color")
    nrm.projection = "BOX"
    nrm.projection_blend = 0.3
    ln.new(mp.outputs["Vector"], nrm.inputs["Vector"])
    nm = nd.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.25
    ln.new(nrm.outputs["Color"], nm.inputs["Color"])
    ln.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def paint_material(name, color, rough=0.35, coat=0.0):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    return m


def metal_material(name, color, rough=0.25):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    return m

# ---------------------------------------------------------------- 部屋
ROOM = dict(x0=-3.6, x1=3.4, y0=-4.4, y1=2.4, h=3.0)
WALL_T = 0.2
mat_floor = oak_material("Floor_Oak", 2.4, 0.72, 1.15)
mat_wall = plaster_material("WallPlaster")
mat_trim = paint_material("TrimWhite", (0.88, 0.875, 0.86), 0.3)
mat_door = paint_material("DoorPaint", (0.74, 0.745, 0.74), 0.32)
mat_brushed = metal_material("BrushedSteel", (0.75, 0.75, 0.74), 0.3)

cx, cy = (ROOM["x0"] + ROOM["x1"]) / 2, (ROOM["y0"] + ROOM["y1"]) / 2
bpy.ops.mesh.primitive_plane_add(size=1, location=(cx, cy, 0))
floor = bpy.context.object
floor.name = "Floor"
floor.scale = (ROOM["x1"] - ROOM["x0"] + 1, ROOM["y1"] - ROOM["y0"] + 1, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
mat_set(floor, mat_floor)

HR = ROOM["h"]
WINDOWS = [(-1.9, 1.5), (0.45, 1.5), (2.55, 1.2)]  # (中心x, 幅)
WIN_Z0, WIN_Z1 = 0.55, 2.6
xs = [ROOM["x0"] - WALL_T]
for wx, ww in WINDOWS:
    xs += [wx - ww / 2, wx + ww / 2]
xs.append(ROOM["x1"] + WALL_T)
yb = ROOM["y1"] + WALL_T / 2
for k in range(0, len(xs), 2):
    a, b = xs[k], xs[k + 1]
    box("BackWall", (b - a, WALL_T, HR), ((a + b) / 2, yb, HR / 2), mat_wall)
for wx, ww in WINDOWS:
    box("BackWallSill", (ww, WALL_T, WIN_Z0), (wx, yb, WIN_Z0 / 2), mat_wall)
    box("BackWallHead", (ww, WALL_T, HR - WIN_Z1), (wx, yb, (HR + WIN_Z1) / 2), mat_wall)
    ft = 0.06
    fy = ROOM["y1"] + 0.06
    for (sx, sz, px, pz) in [
        (ww, ft, wx, WIN_Z0 + ft / 2), (ww, ft, wx, WIN_Z1 - ft / 2),
        (ft, WIN_Z1 - WIN_Z0, wx - ww / 2 + ft / 2, (WIN_Z0 + WIN_Z1) / 2),
        (ft, WIN_Z1 - WIN_Z0, wx + ww / 2 - ft / 2, (WIN_Z0 + WIN_Z1) / 2),
        (0.035, WIN_Z1 - WIN_Z0, wx, (WIN_Z0 + WIN_Z1) / 2),
        (ww, 0.035, wx, WIN_Z0 + (WIN_Z1 - WIN_Z0) * 0.62),
    ]:
        box("WindowFrame", (sx, 0.09, sz), (px, fy, pz), mat_trim, bevel=0.004)
    box("WindowSill", (ww + 0.12, 0.2, 0.035), (wx, ROOM["y1"] - 0.02, WIN_Z0 - 0.0175), mat_trim, bevel=0.006)

box("LeftWall", (WALL_T, ROOM["y1"] - ROOM["y0"] + 2 * WALL_T, HR), (ROOM["x0"] - WALL_T / 2, cy, HR / 2), mat_wall)
box("RightWall", (WALL_T, ROOM["y1"] - ROOM["y0"] + 2 * WALL_T, HR), (ROOM["x1"] + WALL_T / 2, cy, HR / 2), mat_wall)
box("FrontWall", (ROOM["x1"] - ROOM["x0"] + 2 * WALL_T, WALL_T, HR), (cx, ROOM["y0"] - WALL_T / 2, HR / 2), mat_wall)
BB_H, BB_T = 0.09, 0.015
box("Baseboard", (ROOM["x1"] - ROOM["x0"], BB_T, BB_H), (cx, ROOM["y1"] - BB_T / 2, BB_H / 2), mat_trim, bevel=0.003)
box("Baseboard", (ROOM["x1"] - ROOM["x0"], BB_T, BB_H), (cx, ROOM["y0"] + BB_T / 2, BB_H / 2), mat_trim, bevel=0.003)
box("Baseboard", (BB_T, ROOM["y1"] - ROOM["y0"], BB_H), (ROOM["x0"] + BB_T / 2, cy, BB_H / 2), mat_trim, bevel=0.003)
box("Baseboard", (BB_T, ROOM["y1"] - ROOM["y0"], BB_H), (ROOM["x1"] - BB_T / 2, cy, BB_H / 2), mat_trim, bevel=0.003)

# 右の壁: パネルドアとチェスト
RX = ROOM["x1"]
DOOR_Y, DOOR_W, DOOR_H = 0.7, 0.95, 2.15
box("DoorCasing", (0.03, DOOR_W + 0.16, DOOR_H + 0.08), (RX - 0.015, DOOR_Y, (DOOR_H + 0.08) / 2), mat_trim, bevel=0.005)
box("Door", (0.045, DOOR_W, DOOR_H), (RX - 0.04, DOOR_Y, DOOR_H / 2), mat_door, bevel=0.004)
for (pz, ph) in [(0.75, 1.0), (1.75, 0.62)]:
    for py in (-0.22, 0.22):
        box("DoorPanel", (0.012, 0.34, ph), (RX - 0.066, DOOR_Y + py, pz), mat_door, bevel=0.006)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=(RX - 0.11, DOOR_Y - DOOR_W / 2 + 0.09, 1.0))
knob = bpy.context.object
knob.data.shade_smooth()
mat_set(knob, mat_brushed)
CH_Y, CH_W, CH_D, CH_H = -1.7, 1.2, 0.45, 0.82
box("Chest", (CH_D, CH_W, CH_H), (RX - CH_D / 2 - 0.02, CH_Y, CH_H / 2 + 0.05), mat_trim, bevel=0.008)
box("ChestTop", (CH_D + 0.02, CH_W + 0.02, 0.03), (RX - CH_D / 2 - 0.02, CH_Y, CH_H + 0.065), mat_trim, bevel=0.006)
for k in range(3):
    dz = 0.17 + k * 0.255
    box("Drawer", (0.02, CH_W - 0.04, 0.235), (RX - CH_D - 0.03, CH_Y, dz + 0.1175), mat_trim, bevel=0.005)
    box("Handle", (0.02, 0.16, 0.014), (RX - CH_D - 0.05, CH_Y, dz + 0.2), mat_brushed, bevel=0.005)
# 左奥: 観葉植物の代わりに陶器の花瓶と小さな棚
box("Shelf", (0.9, 0.32, 0.75), (-3.0, 1.9, 0.375), mat_trim, bevel=0.006)
bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=0.3, location=(-3.15, 1.9, 0.75 + 0.15))
vase = bpy.context.object
vase.modifiers.new("bev", "BEVEL").width = 0.02
vase.modifiers["bev"].segments = 4
vase.data.shade_smooth()
mat_set(vase, paint_material("Ceramic", (0.9, 0.89, 0.86), 0.15))



# ---------------------------------------------------------------- テーブル（オークの天板）
TW, TD, TT = 1.7, 1.0, 0.04
mat_table = oak_material("TableOak", 1.4, 0.8, 0.85, hue=0.5, rough=(0.2, 0.45), rot=0.0, fine=1200.0)
box("TableTop", (TW, TD, TT), (0, 0, TABLE_Z - TT / 2), mat_table, bevel=0.006, segs=3)
box("TableApron", (TW - 0.1, TD - 0.1, 0.08), (0, 0, TABLE_Z - TT - 0.04), mat_table, bevel=0.003)
for lx in (-TW / 2 + 0.08, TW / 2 - 0.08):
    for ly in (-TD / 2 + 0.08, TD / 2 - 0.08):
        box("TableLeg", (0.065, 0.065, TABLE_Z - TT), (lx, ly, (TABLE_Z - TT) / 2), mat_table, bevel=0.004)

# ---------------------------------------------------------------- 寸法（sim/board.py と同じ）
S = plan.sim()
R, P, RP, HB = S["R"], S["P"], S["RP"], S["HB"]
YW = S["YW"]
NECK, Z_NECK, FUN_H, HOP_W, HOP_H = S["NECK"], S["Z_NECK"], S["FUN_H"], S["HOP_W"], S["HOP_H"]
BZ = plan.BZ
WALL_X = S["NBIN"] / 2 * P
Z_TOP = Z_NECK + FUN_H + HOP_H + 0.012
FR = 0.022                     # 枠の幅
GL = 0.003                     # ガラスの厚み
BK = 0.008                     # 背板の厚み


def W(x, z, y=0.0):
    """シミュレーション座標 → ワールド座標"""
    return (x, y, BZ + z)


def walnut():
    return oak_material("Walnut", 0.8, 0.85, 0.42, hue=0.47, rough=(0.25, 0.45), rot=90.0, fine=1600.0)


mat_wal = walnut()
mat_back = paint_material("BackWhite", (0.86, 0.85, 0.82), 0.5)
mat_brass = metal_material("Brass", (0.86, 0.64, 0.33), 0.2)
mat_steel = metal_material("ChromeSteel", (0.85, 0.85, 0.86), 0.06)
mat_alu = metal_material("Divider", (0.78, 0.78, 0.8), 0.25)
mat_red = paint_material("RedBall", (0.75, 0.02, 0.02), 0.12, coat=1.0)


def glass_material():
    m, nd, ln = new_mat("Glass")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.97, 0.99, 0.98, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.0
    b.inputs["IOR"].default_value = 1.49
    return m


mat_glass = glass_material()

# 背板（白い塗装）と目盛り（ビンの番号の代わりに細い線）
box("BackPanel", (2 * WALL_X + 2 * FR, BK, Z_TOP + 0.02), (0, YW + BK / 2, BZ + Z_TOP / 2), mat_back)
# 枠（左右・上・下）: 背板からガラスの前まで
DEPTH = 2 * YW + BK + GL + 0.004
YC = (YW + BK - (-YW - GL - 0.004)) / 2 + (-YW - GL - 0.004)
for s in (-1, 1):
    box("FrameSide", (FR, DEPTH, Z_TOP + 0.04), (s * (WALL_X + FR / 2), YC, BZ + Z_TOP / 2 - 0.0), mat_wal, bevel=0.002)
box("FrameTop", (2 * WALL_X + 2 * FR, DEPTH, FR), (0, YC, BZ + Z_TOP + FR / 2 - 0.0), mat_wal, bevel=0.002)
box("FrameBottom", (2 * WALL_X + 2 * FR, DEPTH, 0.012), (0, YC, BZ - 0.006), mat_wal, bevel=0.002)
# 台座（テーブルに置く足）
box("Base", (2 * WALL_X + 2 * FR + 0.08, 0.16, BASE_H := plan.BASE_H - 0.012), (0, YC + 0.01, TABLE_Z + (plan.BASE_H - 0.012) / 2), mat_wal, bevel=0.003)
# 前のガラス（枠の内側）
glass = box("Glass", (2 * WALL_X, GL, Z_TOP), (0, -YW - GL / 2, BZ + Z_TOP / 2), mat_glass)
glass.visible_shadow = False       # ガラスの影で中が暗くならないように
# ガラスを押さえる細い縁
for s in (-1, 1):
    box("GlassStop", (0.006, 0.004, Z_TOP), (s * (WALL_X - 0.003), -YW - GL - 0.002, BZ + Z_TOP / 2), mat_wal, bevel=0.001)

# くぎ（真ちゅう）
bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=RP, depth=2 * YW, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
_p = bpy.context.object
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
ME_PEG = _p.data
ME_PEG.shade_smooth()
ME_PEG.materials.append(mat_brass)
bpy.data.objects.remove(_p)
for x, z in S["pegs"]:
    o = bpy.data.objects.new("Peg", ME_PEG)
    sc.collection.objects.link(o)
    o.location = W(x, z)

# ビンの仕切り
for k in range(-10, 10):
    box("Divider", (0.0012, 2 * YW, HB), W((k + 0.5) * P, HB / 2), mat_alu, bevel=0.0003)

# じょうご（斜めの板と、その外側を埋める木）
x1, z1 = HOP_W / 2, Z_NECK + FUN_H
for s in (-1, 1):
    pts = [(s * NECK, Z_NECK), (s * x1, z1), (s * x1, Z_NECK - 0.012), (s * (NECK + 0.0), Z_NECK - 0.012)]
    bm = bmesh.new()
    fr = [bm.verts.new((x, -YW, BZ + z)) for x, z in pts]
    bk = [bm.verts.new((x, YW, BZ + z)) for x, z in pts]
    bm.faces.new(fr)
    bm.faces.new(list(reversed(bk)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([fr[i], bk[i], bk[j], fr[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Funnel")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Funnel", me)
    sc.collection.objects.link(o)
    me.materials.append(mat_wal)

# ゲート（首の上の真ちゅうの板。開けるときは右へ引く）
gate = box("Gate", (0.024, 2 * YW - 0.0006, 0.0016), W(0.0, Z_NECK + 0.001), mat_brass, bevel=0.0003)
GATE_F = S["gate_open"] * FPS + 1
gx0 = gate.location.x
for f, dx in ((GATE_F - 1, 0.0), (GATE_F + 3, 0.03)):
    gate.location.x = gx0 + dx
    gate.keyframe_insert("location", index=0, frame=f)

# かき混ぜ棒（首の上で左右に小さくゆれる細い真ちゅうの棒。ゲートを開けると動き出す）
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=plan.STIR_R, depth=2 * YW + 0.004, location=W(0, Z_NECK + plan.STIR_Z),
                                    rotation=(math.radians(90), 0, 0))
stir = bpy.context.object
stir.name = "Stirrer"
stir.data.shade_smooth()
mat_set(stir, mat_brass)
for f in range(int(S["gate_open"] * FPS), NFR + 1, 1):
    stir.location.x = plan.stir_x((f - 1) / FPS)
    stir.keyframe_insert("location", index=0, frame=f)

# ---------------------------------------------------------------- 玉（鉄 700 個・赤 3 個）: 毎フレームの位置を F カーブに直接書く
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=R, location=(0, 0, 0))
_b = bpy.context.object
ME_BALL = _b.data
ME_BALL.shade_smooth()
bpy.data.objects.remove(_b)
ME_RED = ME_BALL.copy()
ME_BALL.materials.append(mat_steel)
ME_RED.materials.append(mat_red)

POS = S["pos"]                 # [frames(120Hz), n, 3]
frames = np.arange(1, NFR + 1)
idx = np.minimum(np.round((frames - 1) / FPS * S["fps"]).astype(int), len(POS) - 1)
reds = set(S["reds"])
red_t = dict(zip(S["reds"], S["red_times"]))


def fcurves_of(obj):
    ad = obj.animation_data
    if ad is None or ad.action is None:
        return []
    act = ad.action
    try:
        return list(act.fcurves)
    except Exception:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        return list(cb.fcurves) if cb else []


for i in range(S["n"]):
    o = bpy.data.objects.new(f"Ball{i:03d}", ME_RED if i in reds else ME_BALL)
    sc.collection.objects.link(o)
    o.location = (0, 0, 0)
    o.keyframe_insert("location", frame=1)
    fcs = sorted([fc for fc in fcurves_of(o) if fc.data_path == "location"], key=lambda fc: fc.array_index)
    p = POS[idx, i]
    for ax, fc in enumerate(fcs):
        v = p[:, ax] + (BZ if ax == 2 else 0.0)
        fc.keyframe_points.clear()
        fc.keyframe_points.add(len(frames))
        co = np.empty(2 * len(frames), np.float32)
        co[0::2] = frames
        co[1::2] = v
        fc.keyframe_points.foreach_set("co", co)
        fc.keyframe_points.foreach_set("interpolation", [1] * len(frames))   # LINEAR
        fc.update()
    if i in reds:
        # 落とすまでは隠す
        f_drop = int(red_t[i] * FPS) + 1
        for f, h in ((1, True), (f_drop - 1, True), (f_drop, False)):
            o.hide_render = h
            o.keyframe_insert("hide_render", frame=f)
    if i % 100 == 0:
        print("balls", i, flush=True)

# ---------------------------------------------------------------- 釣り鐘の曲線（ガラスの手前に赤い光の線を、左から右へ描く）
MU, SIG, AMP, _tops = plan.bell()
T_DRAW0, T_DRAW1 = EDIT["curve"]["from"], EDIT["curve"]["to"]


def curve_group():
    ng = bpy.data.node_groups.new("BellReveal", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N_, L_ = ng.nodes, ng.links
    gi, go = N_.new("NodeGroupInput"), N_.new("NodeGroupOutput")
    st = N_.new("GeometryNodeInputSceneTime")
    ta = N_.new("GeometryNodeInputNamedAttribute")
    ta.data_type = "FLOAT"
    ta.inputs["Name"].default_value = "t"
    gt = N_.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    L_.new(ta.outputs["Attribute"], gt.inputs[0])
    L_.new(st.outputs["Seconds"], gt.inputs[1])
    dele = N_.new("GeometryNodeDeleteGeometry")
    dele.domain = "POINT"
    L_.new(gi.outputs["Geometry"], dele.inputs["Geometry"])
    L_.new(gt.outputs["Value"], dele.inputs["Selection"])
    m2c = N_.new("GeometryNodeMeshToCurve")
    L_.new(dele.outputs["Geometry"], m2c.inputs["Mesh"])
    prof = N_.new("GeometryNodeCurvePrimitiveCircle")
    prof.mode = "RADIUS"
    prof.inputs["Resolution"].default_value = 8
    prof.inputs["Radius"].default_value = 0.0011
    c2m = N_.new("GeometryNodeCurveToMesh")
    L_.new(m2c.outputs["Curve"], c2m.inputs["Curve"])
    L_.new(prof.outputs["Curve"], c2m.inputs["Profile Curve"])
    smat = N_.new("GeometryNodeSetMaterial")
    smat.name = "SetMat"
    L_.new(c2m.outputs["Mesh"], smat.inputs["Geometry"])
    L_.new(smat.outputs["Geometry"], go.inputs["Geometry"])
    return ng


def glow_material(name, col, strength):
    m, nd, ln = new_mat(name)
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    em = nd.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = strength
    ln.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


NPT = 400
xs_c = np.linspace(-WALL_X + 0.004, WALL_X - 0.004, NPT)
hs_c = AMP * np.exp(-(xs_c - MU) ** 2 / (2 * SIG ** 2)) + 0.004
me = bpy.data.meshes.new("BellPts")
me.from_pydata([W(float(x), float(h), -YW - GL - 0.004) for x, h in zip(xs_c, hs_c)], [(i, i + 1) for i in range(NPT - 1)], [])
at = me.attributes.new("t", "FLOAT", "POINT")
at.data.foreach_set("value", [T_DRAW0 + (T_DRAW1 - T_DRAW0) * i / (NPT - 1) + 1 / FPS for i in range(NPT)])
me.update()
bell_o = bpy.data.objects.new("Bell", me)
sc.collection.objects.link(bell_o)
gm = glow_material("BellGlow", (1.0, 0.12, 0.05), 9.0)
mod = bell_o.modifiers.new("reveal", "NODES")
mod.node_group = curve_group()
mod.node_group.nodes["SetMat"].inputs["Material"].default_value = gm
me.materials.append(gm)
bell_o.visible_shadow = False


def tv_of(f):
    return (f - 1) / FPS


# ---------------------------------------------------------------- カメラ
def look(cam, loc, target, roll=0.0):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat("-Z", "Y")
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = q


def handheld(tv, amp, freq=0.35, seed=0.0):
    p = Vector((tv * freq, seed, 3.3))
    return Vector((noise.noise(p), noise.noise(p + Vector((5.1, 0, 0))), noise.noise(p + Vector((0, 9.7, 0))))) * amp


def V3(x, z, y=0.0):
    return Vector(W(x, z, y))


ZPEG = (S["Z_FIRST"] + S["Z_LAST"]) / 2
ZMID = Z_TOP / 2


def cam_A(tv, u):
    # 正面やや下から全体へゆっくり寄る（玉がたまったじょうご）
    e = smooth(u)
    loc = vlerp(V3(-0.10, ZMID + 0.02, -1.05), V3(-0.07, ZMID + 0.04, -0.92), e)
    tgt = V3(0.0, ZMID + 0.06)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=42, focus=(tgt - loc).length, fstop=5.6)


def cam_B(tv, u):
    # くぎの段に寄る（赤い玉が1個ずつ落ちる）
    e = smooth(u)
    loc = vlerp(V3(0.05, ZPEG - 0.02, -0.52), V3(0.03, ZPEG - 0.05, -0.50), e)
    tgt = vlerp(V3(0.0, ZPEG - 0.03), V3(0.0, ZPEG - 0.07), e)
    return dict(loc=loc + handheld(tv, 0.0008), target=tgt, lens=50, focus=(V3(0, ZPEG) - loc).length - YW, fstop=4.0)


def cam_C(tv, u):
    # じょうごの首（ゲートが開いて流れ出す）を斜め上から
    e = smooth(u)
    loc = vlerp(V3(-0.14, Z_NECK + 0.16, -0.42), V3(-0.10, Z_NECK + 0.10, -0.38), e)
    tgt = V3(0.0, Z_NECK - 0.03)
    return dict(loc=loc + handheld(tv, 0.0008), target=tgt, lens=50, focus=(V3(0, Z_NECK) - loc).length, fstop=4.0)


def cam_D(tv, u):
    # 右斜め前から、くぎの段とビンの上を
    e = smoother(u)
    loc = vlerp(V3(0.42, HB + 0.02, -0.72), V3(0.30, HB - 0.02, -0.80), e)
    tgt = V3(0.0, HB + 0.02)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=40, focus=(V3(0, HB) - loc).length, fstop=5.0)


def cam_E(tv, u):
    # ビンの低い位置から、山が積み上がるのを
    e = smooth(u)
    loc = vlerp(V3(-0.30, 0.05, -0.62), V3(-0.22, 0.08, -0.58), e)
    tgt = V3(0.0, 0.12)
    return dict(loc=loc + handheld(tv, 0.0012), target=tgt, lens=34, focus=(V3(0, 0.1) - loc).length, fstop=4.5)


def cam_F(tv, u):
    # 正面からビンの山に寄る（流れが終わり、曲線が描かれる）
    e = smoother(u)
    loc = vlerp(V3(0.05, 0.22, -0.92), V3(0.0, 0.20, -0.78), e)
    tgt = V3(0.0, 0.19)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=40, focus=(tgt - loc).length, fstop=5.6)


def cam_G(tv, u):
    # ビンの山に沿って横に流れる
    e = smoother(u)
    loc = vlerp(V3(-0.12, 0.10, -0.40), V3(0.12, 0.10, -0.40), e)
    tgt = vlerp(V3(-0.04, 0.10), V3(0.04, 0.10), e)
    return dict(loc=loc + handheld(tv, 0.0008), target=tgt, lens=36, focus=(V3(0, 0.1) - loc).length, fstop=4.0)


def cam_H(tv, u):
    # 引いて終わる
    e = smoother(u)
    loc = vlerp(V3(0.0, ZMID - 0.10, -1.40), V3(0.20, ZMID + 0.05, -2.40), e)
    tgt = V3(0.0, ZMID - 0.08)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=lerp(40, 36, e), focus=(tgt - loc).length, fstop=7.1)


CAMS = {"A_hook": cam_A, "B_red": cam_B, "C_open": cam_C, "D_side": cam_D, "E_bins": cam_E,
        "F_front": cam_F, "G_pan": cam_G, "H_end": cam_H}

for s in EDIT["shots"]:
    cd = bpy.data.cameras.new(f"Cam_{s['id']}")
    cd.sensor_fit = "AUTO"
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_blades = 7
    cd.clip_start = 0.005
    cd.clip_end = 100
    cam = bpy.data.objects.new(f"Cam_{s['id']}", cd)
    sc.collection.objects.link(cam)
    f0 = int(round(s["start"] * FPS)) + 1
    f1 = int(round(s["end"] * FPS))
    for f in range(f0, f1 + 1):
        tv = tv_of(f)
        u = (f - f0) / max(1, f1 - f0)
        c = CAMS[s["id"]](tv, u)
        look(cam, c["loc"], c["target"], c.get("roll", 0.0))
        cd.lens = c["lens"]
        cd.dof.focus_distance = c["focus"]
        cd.dof.aperture_fstop = c["fstop"]
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cd.keyframe_insert("lens", frame=f)
        cd.dof.keyframe_insert("focus_distance", frame=f)
        cd.dof.keyframe_insert("aperture_fstop", frame=f)
    m = sc.timeline_markers.new(s["id"], frame=f0)
    m.camera = cam
    if f0 == 1:
        sc.camera = cam

# ---------------------------------------------------------------- ライティング
SUN_EL, SUN_AZ = 33.0, 212.0
sun_dir = Vector((math.cos(math.radians(SUN_AZ - 180)) * math.cos(math.radians(SUN_EL)),
                  math.sin(math.radians(SUN_AZ - 180)) * math.cos(math.radians(SUN_EL)),
                  math.sin(math.radians(SUN_EL))))
sund = bpy.data.lights.new("Sun", "SUN")
sund.energy = SUN_W
sund.angle = math.radians(1.0)
sund.color = (1.0, 0.94, 0.86)
sun = bpy.data.objects.new("Sun", sund)
sc.collection.objects.link(sun)
sun.rotation_mode = "QUATERNION"
sun.rotation_quaternion = (-sun_dir).to_track_quat("-Z", "Y")

world = bpy.data.worlds.new("World")
sc.world = world
world.use_nodes = True
wn, wl = world.node_tree.nodes, world.node_tree.links
bg = wn["Background"]
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.sun_disc = False
sky.sun_elevation = math.radians(SUN_EL)
sky.sun_rotation = math.radians(SUN_AZ - 90)
sky.altitude = 200
sky.air_density = 1.0
sky.dust_density = 1.5
wl.new(sky.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.22

bpy.ops.mesh.primitive_plane_add(size=1, location=(0, ROOM["y1"] + 30, -0.3))
yard = bpy.context.object
yard.name = "Yard"
yard.scale = (120, 60, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
ym, ynd, yln = new_mat("Yard")
ynz = ynd.new("ShaderNodeTexNoise")
ynz.inputs["Scale"].default_value = 0.4
ynz.inputs["Detail"].default_value = 4
yc = ynd.new("ShaderNodeMix")
yc.data_type = "RGBA"
yc.inputs["A"].default_value = (0.10, 0.17, 0.05, 1)
yc.inputs["B"].default_value = (0.26, 0.30, 0.12, 1)
yln.new(ynz.outputs["Fac"], yc.inputs["Factor"])
yln.new(yc.outputs["Result"], ynd["Principled BSDF"].inputs["Base Color"])
ynd["Principled BSDF"].inputs["Roughness"].default_value = 0.9
mat_set(yard, ym)
# 遠くの木立（ぼけて見える緑の帯）
for k in range(14):
    rr = random.Random(k)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=rr.uniform(3.0, 5.0),
                                          location=(-24 + k * 3.8 + rr.uniform(-1, 1), ROOM["y1"] + 26 + rr.uniform(-2, 5), rr.uniform(1.5, 3.0)))
    tree = bpy.context.object
    tree.name = "Tree"
    tree.scale.z = rr.uniform(1.1, 1.5)
    tree.data.shade_smooth()
    tx = bpy.data.textures.new(f"TreeNoise{k}", "CLOUDS")
    tx.noise_scale = 1.2
    dm = tree.modifiers.new("disp", "DISPLACE")
    dm.texture = tx
    dm.strength = 1.0
    mat_set(tree, paint_material(f"Tree{k}", (0.05 + rr.uniform(0, 0.04), 0.11 + rr.uniform(0, 0.05), 0.03), 0.9))

box("Ceiling", (ROOM["x1"] - ROOM["x0"] + 0.4, ROOM["y1"] - ROOM["y0"] + 0.4, 0.2), (cx, cy, HR + 0.1),
    plaster_material("CeilingPlaster", (0.9, 0.9, 0.89), 2.0, 0.9))
for wx, ww in WINDOWS:
    wl_ = bpy.data.lights.new("WindowLight", "AREA")
    wl_.shape = "RECTANGLE"
    wl_.size, wl_.size_y = ww - 0.1, WIN_Z1 - WIN_Z0 - 0.1
    wl_.energy = WINDOW_W * ww / 1.5
    wl_.color = (0.93, 0.96, 1.0)
    wo = bpy.data.objects.new("WindowLight", wl_)
    wo.location = (wx, ROOM["y1"] + 0.12, (WIN_Z0 + WIN_Z1) / 2)
    wo.rotation_euler = (math.radians(90), 0, 0)
    wo.visible_camera = False
    wo.visible_glossy = False
    sc.collection.objects.link(wo)
fill = bpy.data.lights.new("Fill", "AREA")
fill.shape = "RECTANGLE"
fill.size, fill.size_y = 6.0, 6.0
fill.energy = FILL_W
fill.color = (1.0, 0.98, 0.96)
fo = bpy.data.objects.new("Fill", fill)
fo.location = (cx + 0.5, cy + 0.5, HR - 0.05)
fo.visible_camera = False
fo.visible_glossy = False
sc.collection.objects.link(fo)
# カメラ側（部屋の手前）からのごく弱い面光源: 積み木の手前の面が沈みすぎないように
key = bpy.data.lights.new("FrontBounce", "AREA")
key.shape = "RECTANGLE"
key.size, key.size_y = 2.5, 1.5
key.energy = arg("front", 35.0)
key.color = (1.0, 0.97, 0.93)
ko = bpy.data.objects.new("FrontBounce", key)
ko.location = (0.3, -2.6, 1.6)
ko.rotation_mode = "QUATERNION"
ko.rotation_quaternion = (Vector((0.05, 0, 1.0)) - ko.location).to_track_quat("-Z", "Y")
ko.visible_camera = False
ko.visible_glossy = False
sc.collection.objects.link(ko)

# ---------------------------------------------------------------- レンダー設定
r = sc.render
r.engine = "CYCLES"
r.resolution_x, r.resolution_y = EDIT["width"], EDIT["height"]
r.resolution_percentage = 30 if PREVIEW else 100
r.use_motion_blur = True
r.motion_blur_shutter = 0.5
r.motion_blur_position = "START"
r.film_transparent = False
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "8"
r.use_persistent_data = True
cy_ = sc.cycles
cy_.device = "CPU"
cy_.samples = SPP
cy_.use_adaptive_sampling = True
cy_.adaptive_threshold = 0.04
cy_.use_denoising = True
cy_.denoiser = "OPENIMAGEDENOISE"
cy_.denoising_input_passes = "RGB_ALBEDO_NORMAL"
cy_.denoising_prefilter = "ACCURATE"
cy_.max_bounces = 6
cy_.diffuse_bounces = 2
cy_.glossy_bounces = 2
cy_.transmission_bounces = 2
cy_.transparent_max_bounces = 2
cy_.volume_bounces = 0
cy_.caustics_reflective = False
cy_.caustics_refractive = False
cy_.blur_glossy = 1.0
cy_.sample_clamp_indirect = 6.0
cy_.use_light_tree = True
cy_.filter_width = 1.5
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except TypeError:
    pass
sc.view_settings.exposure = EXPOSURE

sc.use_nodes = True
nt = sc.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
rl = nt.nodes.new("CompositorNodeRLayers")
gl = nt.nodes.new("CompositorNodeGlare")
gl.glare_type = "FOG_GLOW"
gl.quality = "HIGH"
gl.mix = -0.9
gl.threshold = 0.9
gl.size = 8
comp = nt.nodes.new("CompositorNodeComposite")
nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
nt.links.new(gl.outputs["Image"], comp.inputs["Image"])

cy_.max_bounces = 10
cy_.glossy_bounces = 4
cy_.transmission_bounces = 8
cy_.transparent_max_bounces = 4


# ---------------------------------------------------------------- ボード用のキーライト（左手前の上から、板の正面を照らす）
kl = bpy.data.lights.new("BoardKey", "AREA")
kl.shape = "RECTANGLE"
kl.size, kl.size_y = 1.2, 0.8
kl.energy = arg("key", 70.0)
kl.color = (1.0, 0.97, 0.93)
klo = bpy.data.objects.new("BoardKey", kl)
klo.location = (-0.9, -1.6, BZ + 1.1)
klo.rotation_mode = "QUATERNION"
klo.rotation_quaternion = (Vector((0, 0, BZ + 0.35)) - klo.location).to_track_quat("-Z", "Y")
klo.visible_camera = False
sc.collection.objects.link(klo)

out = ROOT / "data" / ("galton_preview.blend" if PREVIEW else "galton.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
