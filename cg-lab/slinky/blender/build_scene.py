"""「スリンキーを落とすと、下の端は空中で止まる？」の Blender シーンを組み立てて data/slinky.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

部屋の床に、スタンド2台（左: スリンキーを2本のフックで吊る、右: 鉄の玉を電磁石で吊る）と、10cm 目盛りの白い板。
スリンキーのコイルの高さは sim/slinky.py の結果を毎フレーム data/slinky.pc2 に書き、Mesh Cache で点に読み込んで
ジオメトリノードでらせんの帯にする。このファイルは _parts/ と cardhouse の共通部分から tools/assemble.py で組み立てる。
"""
import bpy
import bmesh
import json
import math
import random
import struct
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
TABLE_Z = 0.0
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



# ---------------------------------------------------------------- 寸法（sim/slinky.py と同じ）
S = plan.sim()
NPT = S["NP"]                 # コイルの点の数（巻き数は NPT-1）
NT = NPT - 1
D = S["D"]
RB = S["RB"]
RC = 0.036                    # コイルの半径（帯の中心）
RIB_W, RIB_H = 0.0068, 0.0022 # 帯の幅（半径方向）と厚み（上下）
BALL_X = 0.19
Z0 = S["z"][0]                # ぶら下げたときのコイルの高さ
ZTOP = float(Z0[0])
ZBOT = float(Z0[-1])


def tv_of(f):
    return (f - 1) / FPS


FR = np.arange(1, NFR + 1)
SIMT = [plan.sim_time(tv_of(f)) for f in FR]
STATES = [plan.state(t) for t in SIMT]


def fcurves_of(obj, data_path=None):
    ad = obj.animation_data
    if ad is None or ad.action is None:
        return []
    act = ad.action
    try:
        fcs = list(act.fcurves)
    except Exception:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        fcs = list(cb.fcurves) if cb else []
    return [fc for fc in fcs if data_path is None or fc.data_path == data_path]


def bake(owner, path, index, values, interp=1):
    """owner.path[index] に毎フレームの値を書く（LINEAR）"""
    owner.keyframe_insert(path, index=index, frame=1)
    fc = [f for f in fcurves_of(owner if isinstance(owner, bpy.types.Object) else owner.id_data, None)
          if f.data_path.endswith(path) and f.array_index == max(index, 0)][-1]
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(FR))
    co = np.empty(2 * len(FR), np.float32)
    co[0::2] = FR
    co[1::2] = values
    fc.keyframe_points.foreach_set("co", co)
    fc.keyframe_points.foreach_set("interpolation", [interp] * len(FR))
    fc.update()


# ---------------------------------------------------------------- 材質
mat_chrome = metal_material("Chrome", (0.86, 0.86, 0.87), 0.08)
mat_black = paint_material("BlackAnodized", (0.02, 0.02, 0.022), 0.35)
mat_base = paint_material("StandBase", (0.035, 0.035, 0.04), 0.45)
mat_ball = metal_material("SteelBall", (0.88, 0.88, 0.89), 0.05)
mat_copper = metal_material("Copper", (0.85, 0.45, 0.28), 0.25)


def cyl(name, r, depth, loc, rot=(0, 0, 0), mat=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.shade_smooth()
    if mat:
        mat_set(o, mat)
    return o


# ---------------------------------------------------------------- 目盛りの板（白、10cm ごとの線、下端の高さに赤い線）
BOARD_Y = 0.30
BOARD_W, BOARD_H = 1.0, 2.0
BOARD_X = 0.07


def board_material():
    m, nd, ln = new_mat("Board")
    b = nd["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.75
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Object"], sep.inputs[0])

    def lines(axis, step, width):
        # |frac(v/step + 0.5) - 0.5| * step < width/2 → 1
        d = nd.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = step
        ln.new(sep.outputs[axis], d.inputs[0])
        a = nd.new("ShaderNodeMath"); a.operation = "ADD"; a.inputs[1].default_value = 0.5
        ln.new(d.outputs[0], a.inputs[0])
        fr = nd.new("ShaderNodeMath"); fr.operation = "FRACT"
        ln.new(a.outputs[0], fr.inputs[0])
        s = nd.new("ShaderNodeMath"); s.operation = "SUBTRACT"; s.inputs[1].default_value = 0.5
        ln.new(fr.outputs[0], s.inputs[0])
        ab = nd.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
        ln.new(s.outputs[0], ab.inputs[0])
        lt = nd.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = width / 2 / step
        ln.new(ab.outputs[0], lt.inputs[0])
        return lt.outputs[0]

    def mx(a, b_):
        n = nd.new("ShaderNodeMath"); n.operation = "MAXIMUM"
        ln.new(a, n.inputs[0]); ln.new(b_, n.inputs[1])
        return n.outputs[0]

    # 板のローカル座標: x 横、z 高さ（板の中心が原点、床からの高さに直すため z は +BOARD_H/2 してある前提で、
    # 線は床からの高さ 10cm ごとになるように、オブジェクトの原点を床の高さに置く）
    thin = mx(lines(0, 0.1, 0.0016), lines(2, 0.1, 0.0016))
    thick = mx(lines(0, 0.5, 0.004), lines(2, 0.5, 0.004))
    c1 = nd.new("ShaderNodeMix"); c1.data_type = "RGBA"
    c1.inputs["A"].default_value = (0.018, 0.02, 0.024, 1)
    c1.inputs["B"].default_value = (0.20, 0.21, 0.23, 1)
    ln.new(thin, c1.inputs["Factor"])
    c2 = nd.new("ShaderNodeMix"); c2.data_type = "RGBA"
    c2.inputs["B"].default_value = (0.45, 0.46, 0.48, 1)
    ln.new(c1.outputs["Result"], c2.inputs["A"])
    ln.new(thick, c2.inputs["Factor"])
    # 赤い線（下端の高さ）
    zr = nd.new("ShaderNodeMath"); zr.operation = "SUBTRACT"; zr.inputs[1].default_value = ZBOT
    ln.new(sep.outputs[2], zr.inputs[0])
    za = nd.new("ShaderNodeMath"); za.operation = "ABSOLUTE"
    ln.new(zr.outputs[0], za.inputs[0])
    zl = nd.new("ShaderNodeMath"); zl.operation = "LESS_THAN"; zl.inputs[1].default_value = 0.0035
    ln.new(za.outputs[0], zl.inputs[0])
    c3 = nd.new("ShaderNodeMix"); c3.data_type = "RGBA"
    c3.inputs["B"].default_value = (0.9, 0.03, 0.01, 1)
    ln.new(c2.outputs["Result"], c3.inputs["A"])
    ln.new(zl.outputs[0], c3.inputs["Factor"])
    ln.new(c3.outputs["Result"], b.inputs["Base Color"])
    return m


mat_board = board_material()
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
board = bpy.context.object
board.name = "Board"
bm = bmesh.new()
for v in [(-BOARD_W / 2, 0, 0), (BOARD_W / 2, 0, 0), (BOARD_W / 2, 0, BOARD_H), (-BOARD_W / 2, 0, BOARD_H)]:
    bm.verts.new(v)
bm.faces.new(bm.verts)
bm.to_mesh(board.data)
bm.free()
board.location = (BOARD_X, BOARD_Y, 0.0)
sol = board.modifiers.new("thick", "SOLIDIFY")
sol.thickness = 0.012
sol.offset = 1.0
mat_set(board, mat_board)
# 板の縁（アルミのフレーム）と脚
mat_alu = metal_material("BoardFrame", (0.78, 0.78, 0.8), 0.3)
for sx in (-1, 1):
    box("BoardEdge", (0.02, 0.03, BOARD_H + 0.02), (BOARD_X + sx * (BOARD_W / 2 + 0.01), BOARD_Y + 0.006, BOARD_H / 2), mat_alu, bevel=0.002)
    box("BoardFoot", (0.05, 0.40, 0.03), (BOARD_X + sx * (BOARD_W / 2 + 0.01), BOARD_Y + 0.02, 0.015), mat_alu, bevel=0.003)
box("BoardTop", (BOARD_W + 0.06, 0.03, 0.02), (BOARD_X, BOARD_Y + 0.006, BOARD_H + 0.01), mat_alu, bevel=0.002)

# ---------------------------------------------------------------- スタンド（重い台＋クロムの柱＋腕）
ARM_Z1 = ZTOP + 0.075          # スリンキー側の腕の高さ
MAG_H = 0.035
ARM_Z2 = ZBOT + RB + MAG_H + 0.012


def stand(name, x, y, arm_z, arm_to):
    box(name + "Base", (0.26, 0.20, 0.022), (x, y, 0.011), mat_base, bevel=0.004)
    top = arm_z + 0.12
    cyl(name + "Rod", 0.009, top - 0.02, (x, y, 0.022 + (top - 0.02) / 2), mat=mat_chrome)
    # 腕（柱から目標まで水平）
    d = Vector((arm_to[0] - x, arm_to[1] - y, 0))
    L = d.length
    ang = math.atan2(d.y, d.x)
    a = cyl(name + "Arm", 0.006, L, (x + d.x / 2, y + d.y / 2, arm_z), (0, math.radians(90), 0), mat_chrome)
    a.rotation_euler = (0, math.radians(90), ang)
    box(name + "Clamp", (0.035, 0.03, 0.03), (x, y, arm_z), mat_black, bevel=0.003)


ROD_Y = 0.12
stand("StandL", -0.34, ROD_Y, ARM_Z1, (0.0, 0.0))
stand("StandR", 0.44, ROD_Y, ARM_Z2, (BALL_X, 0.0))

# 解放装置（黒い箱）と2本のフック（コイルのいちばん上の帯の下に差し込んである。手を離す瞬間に外へ抜ける）
box("Release", (0.06, 0.05, 0.04), (0, 0, ARM_Z1 - 0.005), mat_black, bevel=0.004)
hooks = []
for sy in (-1, 1):
    h = bpy.data.objects.new(f"Hook{sy}", None)
    sc.collection.objects.link(h)
    h.location = (0, 0, 0)
    zt = ZTOP - RIB_H / 2 - 0.0012          # フックの水平部分の上面 = 帯の下面
    v = cyl(f"HookV{sy}", 0.0013, ARM_Z1 - 0.025 - zt, (0, sy * (RC + RIB_W / 2 + 0.003), (ARM_Z1 - 0.025 + zt) / 2), mat=mat_chrome, verts=12)
    hz = cyl(f"HookH{sy}", 0.0012, 0.012, (0, sy * (RC + RIB_W / 2 - 0.003), zt - 0.0012), (math.radians(90), 0, 0), mat_chrome, 12)
    for o in (v, hz):
        o.parent = h
    hooks.append((sy, h))


def hook_dy(ts):
    # 0〜12ms で 18mm 外へ
    u = clamp(ts / 0.012)
    return 0.018 * u * u * (3 - 2 * u)


for sy, h in hooks:
    bake(h, "location", 1, [sy * hook_dy(t) for t in SIMT])

# 電磁石（玉の上）
mag = cyl("Magnet", 0.017, MAG_H, (BALL_X, 0, ZBOT + RB + 0.002 + MAG_H / 2), mat=mat_black)
cyl("MagnetCoil", 0.0175, MAG_H * 0.55, (BALL_X, 0, ZBOT + RB + 0.002 + MAG_H * 0.45), mat=mat_copper)
cyl("MagnetStem", 0.005, ARM_Z2 - (ZBOT + RB + MAG_H), (BALL_X, 0, (ARM_Z2 + ZBOT + RB + MAG_H) / 2), mat=mat_chrome)

# ---------------------------------------------------------------- 鉄の玉
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=RB, location=(BALL_X, 0, ZBOT))
ball = bpy.context.object
ball.name = "Ball"
ball.data.shade_smooth()
mat_set(ball, mat_ball)
bake(ball, "location", 2, [s[1] for s in STATES])

# ---------------------------------------------------------------- スリンキー: 点の高さ（PC2）→ ジオメトリノードでらせんの帯
PC2 = ROOT / "data" / "slinky.pc2"
with open(PC2, "wb") as fh:
    nfr_cache = NFR + 2
    fh.write(struct.pack("<12siiffi", b"POINTCACHE2\0", 1, NPT, 0.0, 1.0, nfr_cache))
    arr = np.zeros((nfr_cache, NPT, 3), np.float32)
    for k in range(nfr_cache):
        f = min(max(k, 1), NFR)          # キャッシュの k 番目 = シーンのフレーム k（0 番目は 1 と同じ）
        arr[k, :, 2] = STATES[f - 1][0]
    fh.write(arr.tobytes())

me = bpy.data.meshes.new("SlinkyPts")
me.from_pydata([(0, 0, float(z)) for z in Z0], [], [])
slinky = bpy.data.objects.new("Slinky", me)
sc.collection.objects.link(slinky)
mc = slinky.modifiers.new("cache", "MESH_CACHE")
mc.cache_format = "PC2"
mc.filepath = str(PC2)
mc.time_mode = "FRAME"
mc.play_mode = "SCENE"
mc.frame_start = 0.0
mc.interpolation = "LINEAR"
mc.deform_mode = "OVERWRITE"
mc.forward_axis = "POS_Y"
mc.up_axis = "POS_Z"


def slinky_nodes(mat):
    SEG = 72
    ng = bpy.data.node_groups.new("SlinkyHelix", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N_, L_ = ng.nodes, ng.links
    gi, go = N_.new("NodeGroupInput"), N_.new("NodeGroupOutput")

    def math_(op, a, b=None, val=None):
        n = N_.new("ShaderNodeMath")
        n.operation = op
        if isinstance(a, (int, float)):
            n.inputs[0].default_value = a
        else:
            L_.new(a, n.inputs[0])
        if b is not None:
            if isinstance(b, (int, float)):
                n.inputs[1].default_value = b
            else:
                L_.new(b, n.inputs[1])
        return n.outputs[0]

    line = N_.new("GeometryNodeMeshLine")
    line.inputs["Count"].default_value = NT * SEG + 1
    m2c = N_.new("GeometryNodeMeshToCurve")
    L_.new(line.outputs["Mesh"], m2c.inputs["Mesh"])
    idx = N_.new("GeometryNodeInputIndex").outputs[0]
    q = math_("DIVIDE", idx, float(SEG))
    c = math_("FLOOR", q)
    f = math_("SUBTRACT", q, c)
    c1 = math_("ADD", c, 1.0)
    pos = N_.new("GeometryNodeInputPosition").outputs[0]

    def sample(index):
        si = N_.new("GeometryNodeSampleIndex")
        si.data_type = "FLOAT_VECTOR"
        si.domain = "POINT"
        si.clamp = True
        L_.new(gi.outputs["Geometry"], si.inputs["Geometry"])
        L_.new(pos, si.inputs["Value"])
        L_.new(index, si.inputs["Index"])
        sp = N_.new("ShaderNodeSeparateXYZ")
        L_.new(si.outputs[0], sp.inputs[0])
        return sp.outputs["Z"]

    z0, z1 = sample(c), sample(c1)
    z = math_("ADD", z0, math_("MULTIPLY", math_("SUBTRACT", z1, z0), f))
    ang = math_("MULTIPLY", idx, 2 * math.pi / SEG)
    x = math_("MULTIPLY", math_("COSINE", ang), RC)
    y = math_("MULTIPLY", math_("SINE", ang), RC)
    cmb = N_.new("ShaderNodeCombineXYZ")
    L_.new(x, cmb.inputs[0]); L_.new(y, cmb.inputs[1]); L_.new(z, cmb.inputs[2])
    sp = N_.new("GeometryNodeSetPosition")
    L_.new(m2c.outputs["Curve"], sp.inputs["Geometry"])
    L_.new(cmb.outputs[0], sp.inputs["Position"])
    nrm = N_.new("GeometryNodeSetCurveNormal")
    try:
        nrm.mode = "Z_UP"
    except Exception:
        nrm.inputs["Mode"].default_value = "Z Up"
    L_.new(sp.outputs[0], nrm.inputs["Curve"])
    # 色（巻きの番号）と、縮みきった巻き（「知らせ」が通ったところ）
    st1 = N_.new("GeometryNodeStoreNamedAttribute")
    st1.data_type = "FLOAT"
    st1.domain = "POINT"
    st1.inputs["Name"].default_value = "u"
    L_.new(nrm.outputs[0], st1.inputs["Geometry"])
    L_.new(math_("DIVIDE", math_("MINIMUM", c, float(NT - 1)), float(NT - 1)), st1.inputs["Value"])
    st2 = N_.new("GeometryNodeStoreNamedAttribute")
    st2.data_type = "FLOAT"
    st2.domain = "POINT"
    st2.inputs["Name"].default_value = "comp"
    L_.new(st1.outputs[0], st2.inputs["Geometry"])
    L_.new(math_("LESS_THAN", math_("SUBTRACT", z0, z1), D * 1.25), st2.inputs["Value"])
    prof = N_.new("GeometryNodeCurvePrimitiveCircle")
    prof.mode = "RADIUS"
    prof.inputs["Resolution"].default_value = 12
    prof.inputs["Radius"].default_value = 1.0
    tr = N_.new("GeometryNodeTransform")
    L_.new(prof.outputs["Curve"], tr.inputs["Geometry"])
    tr.inputs["Scale"].default_value = (RIB_W / 2, RIB_H / 2, 1.0)
    c2m = N_.new("GeometryNodeCurveToMesh")
    c2m.inputs["Fill Caps"].default_value = True
    L_.new(st2.outputs[0], c2m.inputs["Curve"])
    L_.new(tr.outputs["Geometry"], c2m.inputs["Profile Curve"])
    ss = N_.new("GeometryNodeSetShadeSmooth")
    L_.new(c2m.outputs["Mesh"], ss.inputs["Geometry"])
    sm = N_.new("GeometryNodeSetMaterial")
    sm.inputs["Material"].default_value = mat
    L_.new(ss.outputs[0], sm.inputs["Geometry"])
    L_.new(sm.outputs[0], go.inputs["Geometry"])
    return ng


def slinky_material():
    m, nd, ln = new_mat("SlinkyPlastic")
    b = nd["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.22
    b.inputs["Coat Weight"].default_value = 0.4
    b.inputs["Subsurface Weight"].default_value = 0.15
    b.inputs["Subsurface Radius"].default_value = (0.004, 0.004, 0.004)
    au = nd.new("ShaderNodeAttribute"); au.attribute_name = "u"
    hsv = nd.new("ShaderNodeCombineColor"); hsv.mode = "HSV"
    hm = nd.new("ShaderNodeMath"); hm.operation = "MULTIPLY"; hm.inputs[1].default_value = 0.83
    ln.new(au.outputs["Fac"], hm.inputs[0])
    ln.new(hm.outputs[0], hsv.inputs[0])
    hsv.inputs[1].default_value = 0.88
    hsv.inputs[2].default_value = 0.80
    ln.new(hsv.outputs[0], b.inputs["Base Color"])
    ln.new(hsv.outputs[0], b.inputs["Subsurface Radius"]) if False else None
    # 「知らせ」の光: comp × glow（E_slow のカットだけ 1）
    ac = nd.new("ShaderNodeAttribute"); ac.attribute_name = "comp"
    gv = nd.new("ShaderNodeValue"); gv.name = "Glow"; gv.outputs[0].default_value = 0.0
    mul = nd.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    ln.new(ac.outputs["Fac"], mul.inputs[0]); ln.new(gv.outputs[0], mul.inputs[1])
    s = nd.new("ShaderNodeMath"); s.operation = "MULTIPLY"; s.inputs[1].default_value = 2.2
    ln.new(mul.outputs[0], s.inputs[0])
    b.inputs["Emission Color"].default_value = (1.0, 0.85, 0.35, 1)
    ln.new(s.outputs[0], b.inputs["Emission Strength"])
    return m, gv


mat_sl, GLOW = slinky_material()
gn = slinky.modifiers.new("helix", "NODES")
gn.node_group = slinky_nodes(mat_sl)
glow_vals = []
for f in FR:
    s = plan.shot_at(tv_of(f))
    ts = SIMT[f - 1]
    glow_vals.append(1.0 if s.get("glow") and ts > 0 else 0.0)
GLOW.outputs[0].default_value = 0.0
GLOW.outputs[0].keyframe_insert("default_value", frame=1)
fc = [x for x in mat_sl.node_tree.animation_data.action.fcurves] if hasattr(mat_sl.node_tree.animation_data.action, "fcurves") else None
for f, g in zip(FR, glow_vals):
    if f > 1 and g != glow_vals[f - 2]:
        GLOW.outputs[0].default_value = glow_vals[f - 2]
        GLOW.outputs[0].keyframe_insert("default_value", frame=int(f) - 1)
        GLOW.outputs[0].default_value = g
        GLOW.outputs[0].keyframe_insert("default_value", frame=int(f))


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


def orbit(az, el, dist, tgt):
    az, el = math.radians(az), math.radians(el)
    return Vector(tgt) + dist * Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))


C_ALL = Vector((0.08, 0, 1.0))


def cam_A(tv, u):
    # 正面やや左から、ぶら下がったスリンキーと玉の全体へゆっくり寄る
    e = smooth(u)
    tgt = vlerp(Vector((0.07, 0, 1.12)), Vector((0.07, 0, 1.14)), e)
    loc = orbit(lerp(-98, -94, e), lerp(4, 6, e), lerp(2.15, 1.85, e), tgt)
    return dict(loc=loc + handheld(tv, 0.004), target=tgt, lens=40, focus=(Vector((0, 0, 1.1)) - loc).length, fstop=5.6)


def cam_B(tv, u):
    # 等速で落とす（床まで入る引き）
    tgt = Vector((0.07, 0, 0.98))
    loc = orbit(-93, 3, 2.35, tgt)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=40, focus=(Vector((0, 0, 1.0)) - loc).length, fstop=6.3)


def cam_C(tv, u):
    # スロー: 斜め左前から全体。少しずつ下へ寄る
    e = smoother(u)
    tgt = vlerp(Vector((0.08, 0, 1.12)), Vector((0.08, 0, 0.95)), e)
    loc = orbit(lerp(-110, -104, e), lerp(5, 2, e), lerp(1.9, 1.75, e), tgt)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=40, focus=(Vector((0, 0, 0.9)) - loc).length, fstop=5.6)


def cam_D(tv, u):
    # 止めた瞬間のまわりをぐるっと回る（下の端と玉）
    e = smoother(u)
    tgt = Vector((0.095, 0, 0.47))
    loc = orbit(lerp(-118, -70, e), lerp(7, 3, e), 1.12, tgt)
    return dict(loc=loc, target=tgt, lens=35, focus=(Vector((0.09, 0, 0.5)) - loc).length, fstop=4.5)


def cam_E1(tv, u):
    # つり合い: 下半分に寄って、少し上へパン
    e = smoother(u)
    tgt = vlerp(Vector((0.04, 0, 0.78)), Vector((0.04, 0, 0.86)), e)
    loc = orbit(lerp(-80, -86, e), lerp(4, 6, e), lerp(1.15, 1.05, e), tgt)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=40, focus=(Vector((0, 0, 0.75)) - loc).length, fstop=4.5)


def cam_E2(tv, u):
    # 知らせのスロー: 右斜め前から全体
    e = smoother(u)
    tgt = vlerp(Vector((0.06, 0, 1.13)), Vector((0.06, 0, 1.0)), e)
    loc = orbit(lerp(-76, -82, e), lerp(5, 3, e), lerp(1.9, 1.8, e), tgt)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=40, focus=(Vector((0, 0, 1.0)) - loc).length, fstop=5.6)


def cam_F(tv, u):
    # 最後: ぶら下がった全体からゆっくり引いて、最後にもう一度落とす
    e = smoother(clamp(u / 0.75))
    tgt = vlerp(Vector((0.07, 0, 1.08)), Vector((0.07, 0, 1.0)), e)
    loc = orbit(lerp(-96, -92, e), lerp(5, 4, e), lerp(1.9, 2.4, e), tgt)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=40, focus=(Vector((0, 0, 1.0)) - loc).length, fstop=6.3)


CAMS = {"A_hook": cam_A, "B_drop": cam_B, "C_slow": cam_C, "D_freeze": cam_D, "E_still": cam_E1,
        "E_slow": cam_E2, "F_end": cam_F}

for s in EDIT["shots"]:
    cd = bpy.data.cameras.new(f"Cam_{s['id']}")
    cd.sensor_fit = "AUTO"
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_blades = 7
    cd.clip_start = 0.01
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

# ---------------------------------------------------------------- スリンキー用のキーライト（左手前の上から）
kl = bpy.data.lights.new("SlinkyKey", "AREA")
kl.shape = "RECTANGLE"
kl.size, kl.size_y = 1.4, 1.0
kl.energy = arg("key", 120.0)
kl.color = (1.0, 0.97, 0.93)
klo = bpy.data.objects.new("SlinkyKey", kl)
klo.location = (-1.3, -1.6, 2.2)
klo.rotation_mode = "QUATERNION"
klo.rotation_quaternion = (Vector((0, 0, 1.1)) - klo.location).to_track_quat("-Z", "Y")
klo.visible_camera = False
klo.visible_glossy = False
sc.collection.objects.link(klo)

# カットの最後のフレームはモーションブラーを切る（次のカットの状態へ流れないように）
sc["cut_frames"] = sorted(int(round(s["end"] * FPS)) for s in EDIT["shots"])

out = ROOT / "data" / ("slinky_preview.blend" if PREVIEW else "slinky.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
