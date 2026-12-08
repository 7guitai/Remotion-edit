"""「磁石と鉄の玉を8組並べて、玉をそっと転がすと？」の Blender シーンを組み立てて data/gauss.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

部屋の右の壁の手前に木の机。机の上にアルミのレール（溝）、黒い磁石と鉄の玉2個の組が 15cm おきに8組。
床には机のはしから壁までメジャー。玉の動きは sim/gauss.py の結果を plan.py 経由で毎フレームのキーにする。
このファイルは _parts/ と cardhouse の共通部分（ユーティリティ・部屋・照明・レンダー設定）から tools/assemble.py で組み立てる。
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


# ---------------------------------------------------------------- 寸法（sim/gauss.py と同じ）
S = plan.sim()
D = S["D"]
R = S["R"]
OFF = S["OFFSET"]             # シミュレーションの x → 部屋の x
TY = -0.5                     # レールの y
TABLE_H = S["TABLE_H"]
RAIL_Z = S["RAIL_Z"]          # 溝の底（玉の下端）
NST = S["N_STAGE"]
NB = 1 + 2 * NST


def tv_of(f):
    return (f - 1) / FPS


def wx(x):
    return x + OFF


FR = np.arange(1, NFR + 1)
SIMT = [plan.sim_time(tv_of(f)) for f in FR]
STATES = [plan.state(t) for t in SIMT]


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


def bake(owner, path, index, values, interp=1):
    owner.keyframe_insert(path, index=index, frame=1)
    fc = [f for f in fcurves_of(owner if isinstance(owner, bpy.types.Object) else owner.id_data)
          if f.data_path.endswith(path) and f.array_index == max(index, 0)][-1]
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(FR))
    co = np.empty(2 * len(FR), np.float32)
    co[0::2] = FR
    co[1::2] = values
    fc.keyframe_points.foreach_set("co", co)
    fc.keyframe_points.foreach_set("interpolation", [interp] * len(FR))
    fc.update()


def cyl(name, r, depth, loc, rot=(0, 0, 0), mat=None, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.shade_smooth()
    if mat:
        mat_set(o, mat)
    return o


# ---------------------------------------------------------------- 材質
mat_ball = metal_material("SteelBall", (0.88, 0.88, 0.89), 0.04)
mat_alu = metal_material("RailAluminum", (0.80, 0.80, 0.81), 0.22)
mat_magnet = paint_material("MagnetBlackEpoxy", (0.015, 0.015, 0.017), 0.38, coat=0.15)
mat_chrome = metal_material("Chrome", (0.86, 0.86, 0.87), 0.08)
mat_table = oak_material("TableWalnut", 1.2, 0.95, 0.42, hue=0.47, rough=(0.3, 0.5), rot=0.0)
mat_leg = paint_material("TableLeg", (0.05, 0.05, 0.055), 0.4)


def tape_material():
    """透明なテープ（磁石をレールに留める）"""
    m, nd, ln = new_mat("Tape")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.93, 0.85, 1)
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Alpha"].default_value = 0.35
    return m


mat_tape = tape_material()


def measure_material():
    """黄色のメジャー（1cm・10cm の目盛り、10cm ごとの数字の代わりに太い線）"""
    m, nd, ln = new_mat("MeasureTape")
    b = nd["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Coat Weight"].default_value = 0.5
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Object"], sep.inputs[0])

    def tick(step, width, ymin):
        d = nd.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = step
        ln.new(sep.outputs[0], d.inputs[0])
        fr = nd.new("ShaderNodeMath"); fr.operation = "FRACT"
        ln.new(d.outputs[0], fr.inputs[0])
        lt = nd.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = width / step
        ln.new(fr.outputs[0], lt.inputs[0])
        yy = nd.new("ShaderNodeMath"); yy.operation = "GREATER_THAN"; yy.inputs[1].default_value = ymin
        ln.new(sep.outputs[1], yy.inputs[0])
        mm = nd.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        ln.new(lt.outputs[0], mm.inputs[0]); ln.new(yy.outputs[0], mm.inputs[1])
        return mm.outputs[0]

    t1 = tick(0.01, 0.0012, 0.006)
    t10 = tick(0.1, 0.002, -0.01)
    t100 = tick(1.0, 0.006, -0.02)
    mx = nd.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    ln.new(t1, mx.inputs[0]); ln.new(t10, mx.inputs[1])
    mx2 = nd.new("ShaderNodeMath"); mx2.operation = "MAXIMUM"
    ln.new(mx.outputs[0], mx2.inputs[0]); ln.new(t100, mx2.inputs[1])
    col = nd.new("ShaderNodeMix"); col.data_type = "RGBA"
    col.inputs["A"].default_value = (0.85, 0.62, 0.02, 1)
    col.inputs["B"].default_value = (0.02, 0.02, 0.02, 1)
    ln.new(mx2.outputs[0], col.inputs["Factor"])
    ln.new(col.outputs["Result"], b.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- 机（天板 1.9×0.7、黒い脚）
T_X0, T_X1 = -2.75, 0.0
T_Y0, T_Y1 = TY - 0.4, TY + 0.3
top = box("TableTop", (T_X1 - T_X0, T_Y1 - T_Y0, 0.035), ((T_X0 + T_X1) / 2, (T_Y0 + T_Y1) / 2, TABLE_H - 0.0175), mat_table, bevel=0.004)
for lx in (T_X0 + 0.06, T_X1 - 0.06):
    for ly in (T_Y0 + 0.06, T_Y1 - 0.06):
        box("TableLeg", (0.04, 0.04, TABLE_H - 0.035), (lx, ly, (TABLE_H - 0.035) / 2), mat_leg, bevel=0.003)
box("TableApron", (T_X1 - T_X0 - 0.12, 0.02, 0.08), ((T_X0 + T_X1) / 2, T_Y0 + 0.06, TABLE_H - 0.075), mat_leg, bevel=0.002)
box("TableApron", (T_X1 - T_X0 - 0.12, 0.02, 0.08), ((T_X0 + T_X1) / 2, T_Y1 - 0.06, TABLE_H - 0.075), mat_leg, bevel=0.002)

# ---------------------------------------------------------------- レール（アルミの溝）: 机の上 12mm の台＋両側の壁
GAP = D + 0.002               # 溝の幅
WALL_T, WALL_H = 0.004, 0.013
RX0 = wx(-0.02)                # スタートの坂の終わり
RX1 = 0.0                      # 机のはし
box("RailBase", (RX1 - RX0, GAP + 2 * WALL_T, RAIL_Z - TABLE_H), ((RX0 + RX1) / 2, TY, (TABLE_H + RAIL_Z) / 2), mat_alu, bevel=0.0006)
for sy in (-1, 1):
    box("RailWall", (RX1 - RX0, WALL_T, WALL_H), ((RX0 + RX1) / 2, TY + sy * (GAP + WALL_T) / 2, RAIL_Z + WALL_H / 2), mat_alu, bevel=0.0006)
# スタートの坂（短いレールを、はじめが 6.4mm 高くなるように木のくさびにのせる）
RL = plan.RAMP_L + 0.04
ramp = bpy.data.objects.new("Ramp", None)
sc.collection.objects.link(ramp)
ramp.location = (RX0, TY, RAIL_Z)
ramp.rotation_euler = (0, math.atan2(plan.RAMP_H, plan.RAMP_L), 0)
parts = [box("RampBase", (RL, GAP + 2 * WALL_T, 0.004), (-RL / 2, 0, -0.002), mat_alu, bevel=0.0005)]
for sy in (-1, 1):
    parts.append(box("RampWall", (RL, WALL_T, WALL_H), (-RL / 2, sy * (GAP + WALL_T) / 2, WALL_H / 2), mat_alu, bevel=0.0005))
for o in parts:
    o.parent = ramp
wedge_me = bpy.data.meshes.new("Wedge")
h0 = RAIL_Z - 0.004 - TABLE_H
h1 = h0 + plan.RAMP_H * RL / plan.RAMP_L
wv = [(0, -0.02, 0), (-RL, -0.02, 0), (-RL, 0.02, 0), (0, 0.02, 0), (0, -0.02, h0), (-RL, -0.02, h1), (-RL, 0.02, h1), (0, 0.02, h0)]
wedge_me.from_pydata(wv, [], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
wedge = bpy.data.objects.new("Wedge", wedge_me)
sc.collection.objects.link(wedge)
wedge.location = (RX0, TY, TABLE_H)
mat_set(wedge, paint_material("WedgeWood", (0.45, 0.28, 0.14), 0.6))

# ---------------------------------------------------------------- 磁石（黒い立方体。レールに接着してある）
for k in range(NST):
    face = S["STAGE_X0"] + k * S["PITCH"]
    cx = wx(face + D / 2)
    mg = box(f"Magnet{k}", (D, D * 0.98, D), (cx, TY, RAIL_Z + D / 2), mat_magnet, bevel=0.0006)

# ---------------------------------------------------------------- 玉（17個）
balls = []
x0 = STATES[0][0]
for i in range(NB):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=R, location=(wx(float(x0[i])), TY, float(STATES[0][1][i])))
    b = bpy.context.object
    b.name = f"Ball{i:02d}"
    b.data.shade_smooth()
    mat_set(b, mat_ball)
    xs = np.array([wx(float(s[0][i])) for s in STATES])
    zs = np.array([float(s[1][i]) for s in STATES])
    bake(b, "location", 0, xs)
    bake(b, "location", 2, zs)
    balls.append(b)

# ---------------------------------------------------------------- 床のメジャー（机のはしの真下から壁まで）
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
mt = bpy.context.object
mt.name = "MeasureTape"
bm = bmesh.new()
L_M = 3.4 - 0.02
for v in [(0, -0.0125, 0), (L_M, -0.0125, 0), (L_M, 0.0125, 0), (0, 0.0125, 0)]:
    bm.verts.new(v)
bm.faces.new(bm.verts)
bm.to_mesh(mt.data)
bm.free()
mt.location = (0.0, TY - 0.06, 0.0008)
sol = mt.modifiers.new("t", "SOLIDIFY")
sol.thickness = 0.0006
mat_set(mt, measure_material())
box("MeasureCase", (0.07, 0.07, 0.035), (-0.05, TY - 0.06, 0.0175), paint_material("MeasureCase", (0.75, 0.05, 0.03), 0.3), bevel=0.008)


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


BZ = RAIL_Z + R
S1 = wx(S["STAGE_X0"])          # 1段目の磁石の面


def ball_pos(tv):
    ts = plan.sim_time(tv)
    i, v, k = plan.active(ts)
    x, z = plan.state(ts)
    return Vector((wx(float(x[i])), TY, float(z[i])))


def cam_A(tv, u):
    # レールの後ろの低い位置から、ならんだ磁石の列を見通す → 少し上がって全体
    e = smoother(u)
    tgt = vlerp(Vector((wx(0.55), TY, BZ)), Vector((wx(1.3), TY, BZ)), e)
    loc = vlerp(Vector((wx(-0.36), TY - 0.13, BZ + 0.07)), Vector((wx(-0.65), TY - 0.22, BZ + 0.30)), e)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=lerp(30, 32, e), focus=(Vector((wx(0.3), TY, BZ)) - loc).length, fstop=lerp(4.0, 5.6, e))


def cam_B(tv, u):
    # 一気に: スタートの後ろ上から、レールと床の先（壁）まで
    e = smooth(u)
    tgt = Vector((0.9, TY, 0.35))
    loc = vlerp(Vector((wx(-0.75), TY - 0.35, 1.25)), Vector((wx(-0.85), TY - 0.38, 1.28)), e)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=24, focus=(Vector((0.0, TY, TABLE_H)) - loc).length, fstop=8.0)


def cam_C(tv, u):
    # 1段目の横から（少し前）。寄ってくる玉と、飛び出す玉
    e = smoother(u)
    tgt = vlerp(Vector((S1 + 0.01, TY, BZ)), Vector((S1 + 0.04, TY, BZ)), e)
    loc = orbit(lerp(-108, -96, e), lerp(24, 18, e), lerp(0.50, 0.44, e), tgt)
    return dict(loc=loc + handheld(tv, 0.0006), target=tgt, lens=50, focus=(tgt - loc).length, fstop=5.6)


def cam_D(tv, u):
    # 一時停止: 1段目のまわりをゆっくり回る
    e = smoother(u)
    tgt = Vector((S1 + 0.035, TY, BZ))
    loc = orbit(lerp(-122, -62, e), lerp(26, 18, e), 0.42, tgt)
    return dict(loc=loc, target=tgt, lens=50, focus=(tgt - loc).length, fstop=5.6)


def cam_E(tv, u):
    # 8段: 動いている玉を追いかける（なめらかに）
    p = ball_pos(tv)
    x = clamp(p.x, S1 - 0.05, 0.08)
    tgt = Vector((x + 0.08, TY, BZ))
    loc = tgt + Vector((-0.18, -0.50, 0.22))
    return dict(loc=loc + handheld(tv, 0.0006), target=tgt, lens=40, focus=(tgt - loc).length, fstop=6.3)


def cam_F(tv, u):
    # 飛ぶ玉: 横から、玉を追ってパン（床のメジャーも入る）
    p = ball_pos(tv)
    x = clamp(p.x, -0.1, 2.95)
    tgt = Vector((x * 0.95 + 0.06, TY, max(0.12, p.z * 0.8 + 0.05)))
    loc = Vector((x * 0.85 + 0.1, TY - 1.15, 0.42))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=50, focus=(Vector((p.x, TY, p.z)) - loc).length, fstop=8.0)


def cam_G(tv, u):
    # 最後: B と同じ向きで、少しずつ引く
    e = smooth(u)
    tgt = Vector((0.9, TY, 0.35))
    loc = vlerp(Vector((wx(-0.8), TY - 0.4, 1.28)), Vector((wx(-1.0), TY - 0.5, 1.4)), e)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=24, focus=(Vector((0.0, TY, TABLE_H)) - loc).length, fstop=8.0)


CAMS = {"A_hook": cam_A, "B_run": cam_B, "C_slow": cam_C, "D_freeze": cam_D, "E_slow8": cam_E, "F_fly": cam_F, "G_end": cam_G}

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

# ---------------------------------------------------------------- レールのためのキーライト（左手前の上から）
kl = bpy.data.lights.new("TubeKey", "AREA")
kl.shape = "RECTANGLE"
kl.size, kl.size_y = 1.4, 1.0
kl.energy = arg("key", 110.0)
kl.color = (1.0, 0.97, 0.93)
klo = bpy.data.objects.new("TubeKey", kl)
klo.location = (-1.4, -2.0, 2.2)
klo.rotation_mode = "QUATERNION"
klo.rotation_quaternion = (Vector((-0.8, -0.5, 0.8)) - klo.location).to_track_quat("-Z", "Y")
klo.visible_camera = False
klo.visible_glossy = False
sc.collection.objects.link(klo)

# 透明の反射回数
sc.cycles.transparent_max_bounces = 8

# カットの最後のフレームはモーションブラーを切る（次のカットの状態へ流れないように）
sc["cut_frames"] = sorted(int(round(s["end"] * FPS)) for s in EDIT["shots"])

out = ROOT / "data" / ("gauss_preview.blend" if PREVIEW else "gauss.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
