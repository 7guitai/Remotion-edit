"""「中身の詰まった球と、中が空っぽの球。坂を転がすとどっちが速い？」の Blender シーンを組み立てて data/rolling.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度・低サンプルのプレビュー設定

球の動きは plan.py（MuJoCo のシミュレーションの再生）を毎フレームのキーフレームとして焼き込む。
カット割り・時間は edit.json、カメラワークはこのファイルの cam_* 関数で決める。
部屋・床・壁・照明は「積み木」回（cg-lab/overhang）と同じ。
（このファイルは blender/_head.part, _room.part, _scene.part, _light.part を tools/assemble.sh でつないだもの）
"""
import bpy
import json
import math
import random
import sys
from pathlib import Path
from mathutils import Vector, Quaternion, Matrix, noise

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


WINDOW_W = arg("window", 420.0)
FILL_W = arg("fill", 140.0)
SUN_W = arg("sun", 6.0)
EXPOSURE = arg("exposure", 0.0)
SPP = int(arg("spp", 12 if PREVIEW else 12))

EDIT = plan.EDIT
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
TABLE = dict(x0=plan.TABLE["cx"] - plan.TABLE["w"] / 2, x1=plan.TABLE["cx"] + plan.TABLE["w"] / 2,
             y0=plan.TABLE["cy"] - plan.TABLE["d"] / 2, y1=plan.TABLE["cy"] + plan.TABLE["d"] / 2, t=plan.TABLE["t"])
TZ = plan.TABLE["top"]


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


def maple_material(name, light=(0.66, 0.43, 0.21), dark=(0.40, 0.22, 0.085), ring_scale=110.0, coat=0.35):
    """メープル材の積み木。長さ方向（X）を軸にした年輪で、長い面には木目の筋、端の面には年輪が出る。
    積み木ごとの違いは Object Info の Random で木目の位置と色味をずらす。"""
    m, nd, ln = new_mat(name)
    bsdf = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord")
    oi = nd.new("ShaderNodeObjectInfo")
    # 木の芯を積み木の外（下の方）に置く: 年輪が緩やかな筋になる
    off = nd.new("ShaderNodeVectorMath")
    off.operation = "ADD"
    rnd = nd.new("ShaderNodeCombineXYZ")
    mul_y = nd.new("ShaderNodeMath")
    mul_y.operation = "MULTIPLY_ADD"
    mul_y.inputs[1].default_value = 0.09
    mul_y.inputs[2].default_value = 0.05
    ln.new(oi.outputs["Random"], mul_y.inputs[0])
    mul_z = nd.new("ShaderNodeMath")
    mul_z.operation = "MULTIPLY_ADD"
    mul_z.inputs[1].default_value = -0.05
    mul_z.inputs[2].default_value = -0.06
    ln.new(oi.outputs["Random"], mul_z.inputs[0])
    mul_x = nd.new("ShaderNodeMath")
    mul_x.operation = "MULTIPLY"
    mul_x.inputs[1].default_value = 37.0
    ln.new(oi.outputs["Random"], mul_x.inputs[0])
    ln.new(mul_x.outputs[0], rnd.inputs["X"])
    ln.new(mul_y.outputs[0], rnd.inputs["Y"])
    ln.new(mul_z.outputs[0], rnd.inputs["Z"])
    ln.new(tc.outputs["Object"], off.inputs[0])
    ln.new(rnd.outputs["Vector"], off.inputs[1])
    # 木目のゆらぎ
    warp = nd.new("ShaderNodeTexNoise")
    warp.inputs["Scale"].default_value = 9.0
    warp.inputs["Detail"].default_value = 3.0
    ln.new(off.outputs["Vector"], warp.inputs["Vector"])
    wsub = nd.new("ShaderNodeVectorMath")
    wsub.operation = "SUBTRACT"
    ln.new(warp.outputs["Color"], wsub.inputs[0])
    wsub.inputs[1].default_value = (0.5, 0.5, 0.5)
    wsc = nd.new("ShaderNodeVectorMath")
    wsc.operation = "SCALE"
    wsc.inputs["Scale"].default_value = 0.011
    ln.new(wsub.outputs["Vector"], wsc.inputs[0])
    wadd = nd.new("ShaderNodeVectorMath")
    wadd.operation = "ADD"
    ln.new(off.outputs["Vector"], wadd.inputs[0])
    ln.new(wsc.outputs["Vector"], wadd.inputs[1])
    # 年輪（X 軸まわりの距離）
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(wadd.outputs["Vector"], sep.inputs["Vector"])
    cmb = nd.new("ShaderNodeCombineXYZ")
    ln.new(sep.outputs["Y"], cmb.inputs["X"])
    ln.new(sep.outputs["Z"], cmb.inputs["Y"])
    rlen = nd.new("ShaderNodeVectorMath")
    rlen.operation = "LENGTH"
    ln.new(cmb.outputs["Vector"], rlen.inputs[0])
    rs = nd.new("ShaderNodeMath")
    rs.operation = "MULTIPLY"
    rs.inputs[1].default_value = ring_scale * 6.2832
    ln.new(rlen.outputs["Value"], rs.inputs[0])
    sn = nd.new("ShaderNodeMath")
    sn.operation = "SINE"
    ln.new(rs.outputs[0], sn.inputs[0])
    # 鋭い晩材の線
    pw = nd.new("ShaderNodeMapRange")
    pw.inputs["From Min"].default_value = 0.55
    pw.inputs["From Max"].default_value = 1.0
    ln.new(sn.outputs[0], pw.inputs["Value"])
    # 細かい繊維（X 方向に伸ばしたノイズ）
    fib_map = nd.new("ShaderNodeMapping")
    fib_map.inputs["Scale"].default_value = (12.0, 900.0, 900.0)
    ln.new(off.outputs["Vector"], fib_map.inputs["Vector"])
    fib = nd.new("ShaderNodeTexNoise")
    fib.inputs["Scale"].default_value = 1.0
    fib.inputs["Detail"].default_value = 2.0
    ln.new(fib_map.outputs["Vector"], fib.inputs["Vector"])
    # 大きな色ムラ
    blot = nd.new("ShaderNodeTexNoise")
    blot.inputs["Scale"].default_value = 14.0
    blot.inputs["Detail"].default_value = 2.0
    ln.new(off.outputs["Vector"], blot.inputs["Vector"])
    # 色: ムラ → 木目線で暗く → 繊維
    c1 = nd.new("ShaderNodeMix")
    c1.data_type = "RGBA"
    c1.inputs["A"].default_value = (*light, 1)
    c1.inputs["B"].default_value = (light[0] * 0.9, light[1] * 0.86, light[2] * 0.8, 1)
    ln.new(blot.outputs["Fac"], c1.inputs["Factor"])
    c2 = nd.new("ShaderNodeMix")
    c2.data_type = "RGBA"
    c2.inputs["B"].default_value = (*dark, 1)
    ln.new(c1.outputs["Result"], c2.inputs["A"])
    g = nd.new("ShaderNodeMath")
    g.operation = "MULTIPLY"
    g.inputs[1].default_value = 0.55
    ln.new(pw.outputs["Result"], g.inputs[0])
    ln.new(g.outputs[0], c2.inputs["Factor"])
    c3 = nd.new("ShaderNodeMix")
    c3.data_type = "RGBA"
    c3.blend_type = "MULTIPLY"
    ln.new(c2.outputs["Result"], c3.inputs["A"])
    fr = nd.new("ShaderNodeMapRange")
    fr.inputs["To Min"].default_value = 0.86
    fr.inputs["To Max"].default_value = 1.08
    ln.new(fib.outputs["Fac"], fr.inputs["Value"])
    fcol = nd.new("ShaderNodeCombineColor")
    for k in ("Red", "Green", "Blue"):
        ln.new(fr.outputs["Result"], fcol.inputs[k])
    ln.new(fcol.outputs["Color"], c3.inputs["B"])
    c3.inputs["Factor"].default_value = 1.0
    # 積み木ごとの色味のばらつき
    hsv = nd.new("ShaderNodeHueSaturation")
    hv = nd.new("ShaderNodeMath")
    hv.operation = "MULTIPLY_ADD"
    hv.inputs[1].default_value = 0.16
    hv.inputs[2].default_value = 0.92
    ln.new(oi.outputs["Random"], hv.inputs[0])
    ln.new(hv.outputs[0], hsv.inputs["Value"])
    ao = nd.new("ShaderNodeAmbientOcclusion")
    ao.samples = 4
    ao.inputs["Distance"].default_value = 0.004
    aom = nd.new("ShaderNodeMapRange")
    aom.inputs["To Min"].default_value = 0.55
    ln.new(ao.outputs["AO"], aom.inputs["Value"])
    c4 = nd.new("ShaderNodeMix")
    c4.data_type = "RGBA"
    c4.blend_type = "MULTIPLY"
    c4.inputs["Factor"].default_value = 1.0
    ln.new(c3.outputs["Result"], c4.inputs["A"])
    aoc = nd.new("ShaderNodeCombineColor")
    for k in ("Red", "Green", "Blue"):
        ln.new(aom.outputs["Result"], aoc.inputs[k])
    ln.new(aoc.outputs["Color"], c4.inputs["B"])
    ln.new(c4.outputs["Result"], hsv.inputs["Color"])
    ln.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    # 粗さ: 木目線はわずかに粗い。オイル仕上げ＋薄いクリア
    rr = nd.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.42
    rr.inputs["To Max"].default_value = 0.6
    ln.new(pw.outputs["Result"], rr.inputs["Value"])
    ln.new(rr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Coat Roughness"].default_value = 0.22
    bsdf.inputs["Subsurface Weight"].default_value = 0.04
    bsdf.inputs["Subsurface Radius"].default_value = (0.004, 0.0025, 0.0015)
    # 凹凸: 木目線と繊維
    bh = nd.new("ShaderNodeMath")
    bh.operation = "MULTIPLY_ADD"
    bh.inputs[1].default_value = 0.35
    ln.new(fib.outputs["Fac"], bh.inputs[0])
    ln.new(pw.outputs["Result"], bh.inputs[2])
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.00012
    bump.invert = True
    ln.new(bh.outputs[0], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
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


# ================================================================ ここから「転がる球」回のシーン
def felt_material(name, color=(0.035, 0.11, 0.07)):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Sheen Weight"].default_value = 0.6
    b.inputs["Sheen Roughness"].default_value = 0.4
    b.inputs["Sheen Tint"].default_value = (0.7, 0.85, 0.75, 1)
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 900.0
    nz.inputs["Detail"].default_value = 4.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.4
    bump.inputs["Distance"].default_value = 0.0004
    ln.new(nz.outputs["Fac"], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def ball_material(name, color, line=(0.9, 0.9, 0.88), width=0.05):
    """塗装した球。物体座標で X=0 と Z=0 の大円に白い線（どちらも転がる軸 Y を含むので、回る様子が見える）"""
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord")
    nrm = nd.new("ShaderNodeVectorMath")
    nrm.operation = "NORMALIZE"
    ln.new(tc.outputs["Object"], nrm.inputs[0])
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(nrm.outputs["Vector"], sep.inputs["Vector"])
    ax = nd.new("ShaderNodeMath")
    ax.operation = "ABSOLUTE"
    ln.new(sep.outputs["X"], ax.inputs[0])
    az = nd.new("ShaderNodeMath")
    az.operation = "ABSOLUTE"
    ln.new(sep.outputs["Z"], az.inputs[0])
    mn = nd.new("ShaderNodeMath")
    mn.operation = "MINIMUM"
    ln.new(ax.outputs[0], mn.inputs[0])
    ln.new(az.outputs[0], mn.inputs[1])
    mr = nd.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = width
    mr.inputs["From Max"].default_value = width + 0.008
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0
    ln.new(mn.outputs[0], mr.inputs["Value"])
    mix = nd.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*color, 1)
    mix.inputs["B"].default_value = (*line, 1)
    ln.new(mr.outputs["Result"], mix.inputs["Factor"])
    ln.new(mix.outputs["Result"], b.inputs["Base Color"])
    # 塗装のごく細かいムラ
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 160.0
    nz.inputs["Detail"].default_value = 3.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    rr = nd.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.16
    rr.inputs["To Max"].default_value = 0.30
    ln.new(nz.outputs["Fac"], rr.inputs["Value"])
    ln.new(rr.outputs["Result"], b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.8
    b.inputs["Coat Roughness"].default_value = 0.05
    b.inputs["Specular IOR Level"].default_value = 0.5
    return m


def cut_metal(name, color, rough, rings=0.0):
    """切断面の金属。旋盤で削ったような同心円の筋（rings>0）"""
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    if rings:
        tc = nd.new("ShaderNodeTexCoord")
        sep = nd.new("ShaderNodeSeparateXYZ")
        ln.new(tc.outputs["Object"], sep.inputs["Vector"])
        cmb = nd.new("ShaderNodeCombineXYZ")
        ln.new(sep.outputs["X"], cmb.inputs["X"])
        ln.new(sep.outputs["Y"], cmb.inputs["Y"])
        vl = nd.new("ShaderNodeVectorMath")
        vl.operation = "LENGTH"
        ln.new(cmb.outputs["Vector"], vl.inputs[0])
        wv = nd.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.inputs["Scale"].default_value = rings
        wv.inputs["Distortion"].default_value = 2.0
        wv.inputs["Detail"].default_value = 2.0
        ln.new(vl.outputs["Value"], wv.inputs["Vector"])
        mr = nd.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = rough * 0.75
        mr.inputs["To Max"].default_value = rough * 1.3
        ln.new(wv.outputs["Fac"], mr.inputs["Value"])
        ln.new(mr.outputs["Result"], b.inputs["Roughness"])
        bump = nd.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.2
        bump.inputs["Distance"].default_value = 0.0001
        ln.new(wv.outputs["Fac"], bump.inputs["Height"])
        ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def acrylic_material(name):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.97, 0.98, 0.99, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.03
    b.inputs["IOR"].default_value = 1.49
    return m


def mesh_obj(name, verts, faces, mat_list, mat_idx=None, smooth_idx=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    for mt in mat_list:
        me.materials.append(mt)
    if mat_idx is not None:
        for p, k in zip(me.polygons, mat_idx):
            p.material_index = k
    for i, p in enumerate(me.polygons):
        p.use_smooth = bool(smooth_idx[i]) if smooth_idx is not None else False
    return o


# ---------------------------------------------------------------- 脇机（はかり・断面）
mat_table = oak_material("Table_Walnut", 1.6, 0.85, 0.62, hue=0.49, rough=(0.22, 0.42), rot=90.0, fine=1400.0)
T = TABLE
TT = T["t"]
box("TableTop", (T["x1"] - T["x0"], T["y1"] - T["y0"], TT),
    ((T["x0"] + T["x1"]) / 2, (T["y0"] + T["y1"]) / 2, TZ - TT / 2), mat_table, bevel=0.0012, segs=3)
for lx in (T["x0"] + 0.05, T["x1"] - 0.05):
    for ly in (T["y0"] + 0.05, T["y1"] - 0.05):
        box("TableLeg", (0.045, 0.045, TZ - TT), (lx, ly, (TZ - TT) / 2), mat_table, bevel=0.003)
AP = 0.08
for (sx, sy, px, py) in [(T["x1"] - T["x0"] - 0.14, 0.02, (T["x0"] + T["x1"]) / 2, T["y0"] + 0.05),
                         (T["x1"] - T["x0"] - 0.14, 0.02, (T["x0"] + T["x1"]) / 2, T["y1"] - 0.05),
                         (0.02, T["y1"] - T["y0"] - 0.14, T["x0"] + 0.05, (T["y0"] + T["y1"]) / 2),
                         (0.02, T["y1"] - T["y0"] - 0.14, T["x1"] - 0.05, (T["y0"] + T["y1"]) / 2)]:
    box("Apron", (sx, sy, AP), (px, py, TZ - TT - AP / 2), mat_table, bevel=0.002)

# ---------------------------------------------------------------- 坂（板の上面の形に沿って押し出す）
THETA, RF, ZF, XF = plan.THETA, plan.RF, plan.ZF, plan.XF
P0, P1 = plan.P0, plan.P1
L_INCL = plan.S1["L_incl"]
X_END, X_FINISH, X_FELT, LANE = plan.X_END, plan.X_FINISH, plan.X_FELT, plan.LANE
S_ARC = L_INCL + RF * THETA
X_BOARD_END = X_END + 0.065
S_TOTAL = S_ARC + (X_BOARD_END - XF)


def prof(s):
    """板の上面の、斜面の上端からの道のり s の点 (x, z) と上向きの法線 (nx, nz)"""
    if s <= L_INCL:
        return (P0[0] + s * math.cos(THETA), P0[1] - s * math.sin(THETA)), (math.sin(THETA), math.cos(THETA))
    if s <= S_ARC:
        ph = THETA - (s - L_INCL) / RF
        return (XF - RF * math.sin(ph), ZF + RF * (1 - math.cos(ph))), (math.sin(ph), math.cos(ph))
    return (XF + (s - S_ARC), ZF), (0.0, 1.0)


def s_of_x(x):
    if x <= P1[0]:
        return (x - P0[0]) / math.cos(THETA)
    if x <= XF:
        return L_INCL + (THETA - math.asin(clamp((XF - x) / RF, 0, 1))) * RF
    return S_ARC + (x - XF)


def sweep(name, s0, s1, y0, y1, h_top, h_bot, mat, floor=False, bevel=0.0):
    """板の上面から法線方向に h_bot..h_top の厚みで、y0..y1 の幅の棒を s0..s1 に押し出す。
    floor=True なら下の面は床（z=0）まで真下に伸ばす"""
    ss = [s0]
    for k in range(1, 200):
        x = s0 + (s1 - s0) * k / 200
        ss.append(x)
    ss.append(s1)
    # 直線部分は粗く、円弧は細かく
    pts = sorted(set([s0, s1] + [s for s in ss if L_INCL - 0.02 < s < S_ARC + 0.02] +
                     [s for s in (L_INCL, S_ARC) if s0 < s < s1] + [s0 + (s1 - s0) * k / 12 for k in range(13)]))
    verts, faces = [], []
    for s in pts:
        (x, z), (nx, nz) = prof(s)
        top = (x + nx * h_top, z + nz * h_top)
        bot = (x, 0.0) if floor else (x + nx * h_bot, z + nz * h_bot)
        verts += [(top[0], y0, top[1]), (top[0], y1, top[1]), (bot[0], y1, bot[1]), (bot[0], y0, bot[1])]
    n = len(pts)
    for i in range(n - 1):
        a, b = 4 * i, 4 * (i + 1)
        for k in range(4):
            k2 = (k + 1) % 4
            faces.append((a + k, b + k, b + k2, a + k2))
    faces.append((3, 2, 1, 0))
    e = 4 * (n - 1)
    faces.append((e, e + 1, e + 2, e + 3))
    o = mesh_obj(name, verts, faces, [mat])
    # 面の向きを外向きにそろえる
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width = bevel
        m.segments = 2
        m.limit_method = "ANGLE"
        m.angle_limit = math.radians(25)
        m.harden_normals = True
        o.data.shade_smooth()
    return o


mat_birch = maple_material("Board_Birch", light=(0.80, 0.62, 0.42), dark=(0.58, 0.40, 0.24), ring_scale=120.0, coat=0.25)
mat_walnut = maple_material("Rail_Walnut", light=(0.30, 0.165, 0.085), dark=(0.13, 0.065, 0.03), ring_scale=70.0, coat=0.4)
mat_felt = felt_material("Felt")
BW = 0.215          # 板の半幅
RAIL_IN = 0.172     # 側板の内側
BOARD_T = 0.018
s_felt = s_of_x(X_FELT)
s_end = s_of_x(X_END)
sweep("Board", 0.0, S_TOTAL, -BW, BW, 0.0, -BOARD_T, mat_birch, bevel=0.0015)
# 斜面の下が床に近いところ（円弧〜平ら）は床まで木の台
s_base = s_of_x(-0.42)
sweep("Base", s_base, S_TOTAL, -BW + 0.012, BW - 0.012, -BOARD_T, -BOARD_T, mat_walnut, floor=True, bevel=0.002)
for sgn in (-1, 1):
    y_in, y_out = sgn * RAIL_IN, sgn * BW
    sweep("Rail", 0.0, s_end, min(y_in, y_out), max(y_in, y_out), 0.030, 0.0, mat_walnut, bevel=0.0018)
sweep("Divider", 0.0, s_end, -0.007, 0.007, 0.016, 0.0, mat_walnut, bevel=0.0018)
# フェルトのマット（球の下に薄く）
sweep("FeltMat", s_felt, s_end, -RAIL_IN, RAIL_IN, 0.0006, -0.0004, mat_felt)
# 止め: クルミの木口＋手前にフェルト
box("StopBlock", (0.05, 2 * BW, 0.10), (X_END + 0.012 + 0.025, 0, ZF + 0.05), mat_table, bevel=0.003)
box("StopFelt", (0.012, 2 * RAIL_IN, 0.09), (X_END + 0.006, 0, ZF + 0.045), mat_felt, bevel=0.002)
# 斜面の上端の背板
(xa, za), _ = prof(0.0)
box("HeadBlock", (0.05, 2 * BW, 0.11), (xa - 0.025, 0, za + 0.02), mat_table, bevel=0.003)
# 斜面を支える脚（2本の柱と横木）
for xs in (-1.80, -1.22, -0.70):
    zt = plan.surface_z(xs) - BOARD_T
    for sgn in (-1, 1):
        box("Leg", (0.04, 0.03, zt), (xs, sgn * (BW - 0.03), zt / 2), mat_table, bevel=0.002)
    box("LegBar", (0.04, 2 * BW - 0.03, 0.035), (xs, 0, zt - 0.03), mat_table, bevel=0.002)
    box("LegFoot", (0.07, 2 * BW, 0.02), (xs, 0, 0.01), mat_table, bevel=0.002)

# ゴールライン（市松模様のテープ）
cm, cnd, cln = new_mat("Checker")
ck = cnd.new("ShaderNodeTexChecker")
ck.inputs["Scale"].default_value = 1.0
ck.inputs["Color1"].default_value = (0.02, 0.02, 0.02, 1)
ck.inputs["Color2"].default_value = (0.85, 0.85, 0.83, 1)
ctc = cnd.new("ShaderNodeTexCoord")
cmp_ = cnd.new("ShaderNodeMapping")
cmp_.inputs["Scale"].default_value = (1 / 0.0125, 1 / 0.0125, 1)
cln.new(ctc.outputs["Object"], cmp_.inputs["Vector"])
cln.new(cmp_.outputs["Vector"], ck.inputs["Vector"])
cln.new(ck.outputs["Color"], cnd["Principled BSDF"].inputs["Base Color"])
cnd["Principled BSDF"].inputs["Roughness"].default_value = 0.45
for sgn in (-1, 1):
    y0, y1 = (0.007, RAIL_IN) if sgn > 0 else (-RAIL_IN, -0.007)
    o = box("FinishTape", (0.025, y1 - y0, 0.0005), (X_FINISH, (y0 + y1) / 2, ZF + 0.00025), cm)

# スタートの色の目印（背板に赤・青の丸）
for k, col in (("R", (0.62, 0.035, 0.03)), ("B", (0.02, 0.12, 0.55))):
    yy = -LANE if k == "R" else LANE
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.017, depth=0.003,
                                        location=(xa - 0.0515, yy, za + 0.04), rotation=(0, math.radians(90), 0))
    dot = bpy.context.object
    dot.name = f"StartDot{k}"
    mat_set(dot, paint_material(f"Dot{k}", col, 0.3))

# ---------------------------------------------------------------- 球
COL_RED = (0.60, 0.03, 0.025)
COL_BLUE = (0.02, 0.11, 0.52)
mat_red = ball_material("BallRed", COL_RED)
mat_blue = ball_material("BallBlue", COL_BLUE)
BALLS = {}
for k, mt in (("R1S", mat_red), ("R1H", mat_blue), ("R2S", mat_red), ("R2H", mat_blue)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=plan.RADIUS[k], location=(0, 4, -5))
    o = bpy.context.object
    o.name = f"Ball_{k}"
    o.data.shade_smooth()
    mat_set(o, mt)
    o.rotation_mode = "QUATERNION"
    try:
        o.cycles.motion_steps = 4
    except Exception:
        pass
    BALLS[k] = o

# ---------------------------------------------------------------- 断面（C のカット）: 半球を2つずつ
mat_alu_cut = cut_metal("AluCut", (0.92, 0.93, 0.94), 0.15, rings=900.0)
mat_steel_cut = cut_metal("SteelCut", (0.58, 0.59, 0.60), 0.2, rings=700.0)
mat_steel_in = cut_metal("SteelInner", (0.22, 0.22, 0.225), 0.55)


def hemisphere(name, R, r_in, paint, cutm, innerm, nseg=128, nring=40):
    """切断面が +Z を向いたお椀（球の中心が原点）。中空なら内側の面もつくる"""
    verts, faces, mids, smooth_ = [], [], [], []

    def ring(r, k):
        ph = -math.pi / 2 * (1 - k / nring)   # -90°（底）→ 0°（切断面）
        return [(r * math.cos(ph) * math.cos(2 * math.pi * j / nseg), r * math.cos(ph) * math.sin(2 * math.pi * j / nseg),
                 r * math.sin(ph)) for j in range(nseg)]

    def shell(r, inward):
        base = len(verts)
        verts.append((0, 0, -r))
        for k in range(1, nring + 1):
            verts.extend(ring(r, k))
        for j in range(nseg):
            a, b = base + 1 + j, base + 1 + (j + 1) % nseg
            f = (base, b, a) if not inward else (base, a, b)
            faces.append(f)
            mids.append(2 if inward else 0)
            smooth_.append(1)
        for k in range(nring - 1):
            r0 = base + 1 + k * nseg
            r1 = r0 + nseg
            for j in range(nseg):
                a, b, c, d = r0 + j, r0 + (j + 1) % nseg, r1 + (j + 1) % nseg, r1 + j
                faces.append((a, b, c, d) if not inward else (d, c, b, a))
                mids.append(2 if inward else 0)
                smooth_.append(1)
        return base + 1 + (nring - 1) * nseg   # 一番上（切断面）の輪の最初の頂点

    top_out = shell(R, False)
    if r_in > 0:
        top_in = shell(r_in, True)
        for j in range(nseg):
            a, b = top_out + j, top_out + (j + 1) % nseg
            c, d = top_in + (j + 1) % nseg, top_in + j
            faces.append((a, b, c, d))
            mids.append(1)
            smooth_.append(0)
    else:
        verts.append((0, 0, 0))
        cidx = len(verts) - 1
        for j in range(nseg):
            faces.append((top_out + j, top_out + (j + 1) % nseg, cidx))
            mids.append(1)
            smooth_.append(0)
    o = mesh_obj(name, verts, faces, [paint, cutm, innerm], mids, smooth_)
    o.rotation_mode = "XYZ"
    return o


R1 = plan.RADIUS["R1S"]
HALVES = []
for j, (k, mt, cutm) in enumerate((("R1S", mat_red, mat_alu_cut), ("R1H", mat_blue, mat_steel_cut))):
    sg = -1 if j == 0 else 1
    xb = plan.TABLE["cx"] + sg * 0.062
    yb = plan.TABLE["cy"]
    up = hemisphere(f"Half_{k}_up", R1, plan.RIN[k], mt, cutm, mat_steel_in)
    up.location = (xb, yb - 0.03, plan.ring_center_z(TZ, R1))
    up.rotation_euler = (math.radians(34), 0, math.radians(sg * -8))
    dn = hemisphere(f"Half_{k}_dn", R1, plan.RIN[k], mt, cutm, mat_steel_in)
    dn.location = (xb + sg * 0.03, yb + 0.085, TZ)
    dn.rotation_euler = (math.radians(180), 0, math.radians(70 if j == 0 else -110))
    HALVES += [up, dn]

# 球を載せる黒いゴムの輪
mat_rubber = paint_material("Rubber", (0.025, 0.025, 0.025), 0.7)


def rubber_ring(name, x, y, z0):
    bpy.ops.mesh.primitive_torus_add(major_radius=plan.RING["r"], minor_radius=plan.RING["tube"],
                                     major_segments=64, minor_segments=24, location=(x, y, z0 + plan.RING["tube"]))
    o = bpy.context.object
    o.name = name
    o.data.shade_smooth()
    mat_set(o, mat_rubber)
    return o


CUT_PROPS = list(HALVES)
for h in HALVES:
    if h.name.endswith("_up"):
        CUT_PROPS.append(rubber_ring(h.name + "_ring", h.location.x, h.location.y, TZ))

# ---------------------------------------------------------------- はかり（B のカット）
mat_plastic = paint_material("ScalePlastic", (0.86, 0.86, 0.85), 0.32)
mat_lcd = paint_material("LCD", (0.004, 0.004, 0.005), 0.08, coat=0.0)
mat_digits = new_mat("Digits")[0]
_dn = mat_digits.node_tree.nodes
_dn["Principled BSDF"].inputs["Base Color"].default_value = (0, 0, 0, 1)
_dn["Principled BSDF"].inputs["Emission Color"].default_value = (0.75, 0.92, 1.0, 1)
_dn["Principled BSDF"].inputs["Emission Strength"].default_value = 6.0
FONT_PATH = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"
try:
    FONT = bpy.data.fonts.load(FONT_PATH)
except Exception:
    FONT = None
SCALE_PROPS = []
for j, k in enumerate(("R1S", "R1H")):
    xs = plan.TABLE["cx"] + (-1 if j == 0 else 1) * plan.SCALE["dx"]
    ys = plan.TABLE["cy"]
    S_ = plan.SCALE
    body = box(f"Scale{j}", (S_["w"], S_["d"], S_["h"] - 0.004), (xs, ys - 0.01, TZ + (S_["h"] - 0.004) / 2), mat_plastic,
               bevel=0.006, segs=4)
    plate = box(f"ScalePlate{j}", (S_["w"] - 0.022, S_["w"] - 0.022, 0.004), (xs, ys, TZ + S_["h"] - 0.002), mat_brushed,
                bevel=0.0015, segs=2)
    lcd = box(f"ScaleLCD{j}", (0.072, 0.012, 0.016), (xs, ys - 0.01 - S_["d"] / 2 + 0.002, TZ + 0.0125), mat_lcd, bevel=0.001)
    cu = bpy.data.curves.new(f"ScaleText{j}", "FONT")
    cu.body = f"{plan.MASS[k] * 1000:.0f} g"
    cu.align_x = "RIGHT"
    cu.align_y = "CENTER"
    cu.size = 0.0125
    if FONT:
        cu.font = FONT
    tx = bpy.data.objects.new(f"ScaleText{j}", cu)
    sc.collection.objects.link(tx)
    tx.location = (xs + 0.031, ys - 0.01 - S_["d"] / 2 - 0.0042, TZ + 0.0125)
    tx.rotation_euler = (math.radians(90), 0, 0)
    tx.data.materials.append(mat_digits)
    # 電源ボタン
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0045, depth=0.003,
                                        location=(xs - 0.052, ys - 0.01 - S_["d"] / 2 + 0.0, TZ + 0.0125),
                                        rotation=(math.radians(90), 0, 0))
    btn = bpy.context.object
    btn.name = f"ScaleBtn{j}"
    mat_set(btn, paint_material(f"Btn{j}", (0.7, 0.7, 0.69), 0.5))
    rg = rubber_ring(f"ScaleRing{j}", xs, ys, TZ + S_["h"])
    SCALE_PROPS += [body, plate, lcd, tx, btn, rg]

# ---------------------------------------------------------------- スタートのゲート（透明なアクリル板が上に跳ね上がる）
S_GATE = plan.S1["S_GATE"]
mat_acrylic = acrylic_material("Acrylic")
(gx, gz), (gnx, gnz) = prof(S_GATE)
H_HINGE = 0.15
hinge = bpy.data.objects.new("GateHinge", None)
sc.collection.objects.link(hinge)
hinge.location = (gx + gnx * H_HINGE + 0.004, 0, gz + gnz * H_HINGE)
hinge.rotation_mode = "XYZ"
GATE_BASE = THETA
hinge.rotation_euler = (0, GATE_BASE, 0)
flaps = []
for sgn in (-1, 1):
    yc = sgn * (RAIL_IN + 0.007) / 2
    fl = box("GateFlap", (0.005, RAIL_IN - 0.007 - 0.006, H_HINGE - 0.005), (0, 0, 0), mat_acrylic, bevel=0.0008)
    fl.location = (0, yc, -(H_HINGE - 0.005) / 2 - 0.004)
    fl.parent = hinge
    flaps.append(fl)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.005, depth=2 * BW + 0.05, location=(0, 0, 0),
                                    rotation=(math.radians(90), 0, 0))
shaft = bpy.context.object
shaft.name = "GateShaft"
mat_set(shaft, mat_brushed)
shaft.parent = hinge
# 軸受けの柱（側板の外側、鉛直）
for sgn in (-1, 1):
    hx, hz = hinge.location.x, hinge.location.z
    zb = plan.surface_z(hx) - BOARD_T
    box("GatePost", (0.022, 0.016, hz - zb + 0.018), (hx, sgn * (BW + 0.01), (hz + zb) / 2 + 0.009), mat_table, bevel=0.002)


# ---------------------------------------------------------------- アニメーションの焼き込み
CUT_FRAMES = set(int(round(s["end"] * FPS)) for s in EDIT["shots"])


def tv_of(f):
    return (f - 1) / FPS


def is_realtime(tv):
    s = plan.shot_at(tv)
    return s["kind"] == "race" and "release" in s


def keyvis(objs, vis, f, prev):
    if prev.get(id(objs[0])) != vis:
        for o in objs:
            o.hide_render = not vis
            o.keyframe_insert("hide_render", frame=f)
        prev[id(objs[0])] = vis


prev_vis = {}
last_q = {}
for f in range(1, NFR + 1):
    tv = tv_of(f)
    subs = [0.0, 0.5] if is_realtime(tv) else [0.0]
    for sub in subs:
        st = plan.state(tv + sub / FPS)
        for k, o in BALLS.items():
            loc, q, vis = st["balls"][k]
            q = Quaternion(q)
            if k in last_q and last_q[k].dot(q) < 0:
                q = -q
            last_q[k] = q
            o.location = loc
            o.rotation_quaternion = q
            o.keyframe_insert("location", frame=f + sub)
            o.keyframe_insert("rotation_quaternion", frame=f + sub)
            if sub == 0.0:
                if prev_vis.get(k) != vis:
                    o.hide_render = not vis
                    o.keyframe_insert("hide_render", frame=f)
                    prev_vis[k] = vis
        if sub == 0.0:
            hinge.rotation_euler = (0, GATE_BASE - math.radians(112) * st["gate"], 0)
            hinge.keyframe_insert("rotation_euler", frame=f)
            keyvis(SCALE_PROPS, st["props"]["scales"], f, prev_vis)
            keyvis(CUT_PROPS, st["props"]["cut"], f, prev_vis)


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


# カットの切れ目では補間しない（瞬間移動）。表示の切り替えも CONSTANT
for o in list(BALLS.values()) + [hinge] + SCALE_PROPS + CUT_PROPS:
    for fc in fcurves_of(o):
        for kp in fc.keyframe_points:
            fr = kp.co[0]
            if fc.data_path == "hide_render" or (abs(fr - round(fr)) < 1e-6 and int(round(fr)) in CUT_FRAMES):
                kp.interpolation = "CONSTANT"
            else:
                kp.interpolation = "LINEAR"


# ---------------------------------------------------------------- カメラ
def look(cam, loc, target, roll=0.0, up=(0, 0, 1)):
    cam.location = loc
    fwd = (Vector(target) - Vector(loc)).normalized()
    upv = Vector(up)
    right = fwd.cross(upv).normalized()
    upc = right.cross(fwd).normalized()
    m = Matrix((right, upc, -fwd)).transposed()
    q = m.to_quaternion()
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = q


def shake(tv, t0, amp, decay=2.2, freq=13.0, seed=0.0):
    if tv < t0:
        return Vector((0, 0, 0))
    e = amp * math.exp(-decay * (tv - t0))
    p = Vector((tv * freq, seed, 0.0))
    return Vector((noise.noise(p), noise.noise(p + Vector((17.3, 0, 0))), noise.noise(p + Vector((0, 31.7, 0))))) * e


def handheld(tv, amp, freq=0.35, seed=0.0):
    p = Vector((tv * freq, seed, 3.3))
    return Vector((noise.noise(p), noise.noise(p + Vector((5.1, 0, 0))), noise.noise(p + Vector((0, 9.7, 0))))) * amp


class Damped:
    def __init__(self, x, tau):
        self.x, self.v, self.tau = x, 0.0, tau

    def step(self, target, dt):
        w = 2.0 / self.tau
        a = w * w * (target - self.x) - 2 * w * self.v
        self.v += a * dt
        self.x += self.v * dt
        return self.x


SH = plan.SHOTS


def focus_to(loc, p):
    return (Vector(p) - Vector(loc)).length


def ball_loc(k, tv):
    return Vector(plan.state(tv)["balls"][k][0])


B1 = Vector((plan.P0[0], 0, 0))
START_C = (Vector(plan.state(0.0)["balls"]["R1S"][0]) + Vector(plan.state(0.0)["balls"]["R1H"][0])) / 2


def cam_A(tv, u):
    # 球の後ろ上から、これから転がる坂を見下ろす
    e = smooth(u)
    loc = vlerp((-2.38, -0.24, 0.76), (-2.20, -0.17, 0.68), e)
    tgt = vlerp((-1.35, 0.05, 0.26), (-1.40, 0.05, 0.28), e)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=26, focus=focus_to(loc, START_C), fstop=4.0)


SC_C = Vector((plan.TABLE["cx"], plan.TABLE["cy"], TZ))


def cam_B(tv, u):
    # 2台のはかりを斜めに見る（手前が赤、奥が青）
    e = smooth(u)
    loc = vlerp((-3.01, 0.67, 0.93), (-2.97, 0.71, 0.91), e)
    tgt = vlerp((-2.55, 1.07, 0.775), (-2.55, 1.07, 0.775), e)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=33, focus=focus_to(loc, SC_C + Vector((0, -0.03, 0.04))), fstop=4.5)


def cam_C(tv, u):
    # 正面から: 手前に切り口2つ（左が赤、右が青）
    e = smooth(u)
    cx_, cy_ = plan.TABLE["cx"], plan.TABLE["cy"]
    loc = vlerp((cx_ - 0.02, cy_ - 0.40, TZ + 0.31), (cx_ - 0.01, cy_ - 0.35, TZ + 0.28), e)
    tgt = vlerp((cx_, cy_ + 0.02, TZ + 0.015), (cx_, cy_ + 0.02, TZ + 0.02), e)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=36, focus=focus_to(loc, SC_C + Vector((0, -0.03, 0.04))), fstop=5.0)


D_STATE = {}


def cam_follow_end(tv, st, lead_k, side, rel):
    """ゴール側の高いところに固定したカメラで、坂を見上げる。先頭の球に向きを合わせ、近づくにつれて広角へ"""
    lead = ball_loc(lead_k, tv)
    if "t" not in st:
        st["t"] = (Damped(lead.x, 0.22), Damped(lead.z, 0.22))
    xt = st["t"][0].step(min(lead.x, 1.55), 1 / FPS)
    zt = st["t"][1].step(lead.z, 1 / FPS)
    loc = Vector((2.32, side * 0.30, 1.15))
    k = smooth((xt + 1.85) / 2.4)
    tgt = Vector((xt - lerp(0.0, 0.55, k), 0.0, zt - lerp(0.0, 0.05, k)))
    lens = lerp(80, 26, k)
    sh = shake(tv, rel + 2.34, 0.003, decay=4.0)
    return dict(loc=loc + handheld(tv, 0.004) + sh, target=tgt, lens=lens, focus=focus_to(loc, lead), fstop=lerp(8.0, 5.6, k))


def cam_D(tv, u):
    return cam_follow_end(tv, D_STATE, "R1S", -1, SH["D_race"]["release"])


DS_STATE = {}


def cam_Dslow(tv, u):
    # ゴールラインの横、低い位置から（スローモーション）
    st = DS_STATE.setdefault("x", Damped(0.72, 0.9))
    lead = ball_loc("R1S", tv)
    xc = st.step(clamp(lead.x - 0.05, 0.72, 1.6), 1 / FPS)
    loc = Vector((1.20, -0.42, 0.13)) + Vector((lerp(0, 0.06, u), 0, 0))
    tgt = Vector((xc, 0.0, 0.075))
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=34, focus=focus_to(loc, tgt), fstop=2.8)


E_STATE = {}


def cam_E(tv, u):
    # 2つの球の真ん中を、少し上の横から追う（スローモーション）
    st = E_STATE.setdefault("x", Damped(START_C.x, 0.25))
    a, b = ball_loc("R1S", tv), ball_loc("R1H", tv)
    xm = (a.x + b.x) / 2 + 0.05
    xc = st.step(xm, 1 / FPS)
    zc = plan.surface_z(xc)
    loc = Vector((xc - 0.06, -0.62, zc + 0.36))
    tgt = Vector((xc + 0.03, 0.03, zc + 0.03))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=30, focus=focus_to(loc, Vector((xc, 0, zc + 0.04))), fstop=4.0)


def cam_F1(tv, u):
    # ゲートの前から、大きさの違う2つの球（アクリル越し）
    e = smooth(u)
    loc = vlerp((-1.42, -0.40, 0.58), (-1.47, -0.33, 0.585), e)
    tgt = vlerp((-1.83, 0.01, 0.47), (-1.83, 0.0, 0.475), e)
    fp = ball_loc("R2H", tv)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=36, focus=focus_to(loc, fp), fstop=3.5)


F_STATE = {}


def cam_F2(tv, u):
    return cam_follow_end(tv, F_STATE, "R2S", 1, SH["F_race"]["release"])


def cam_G(tv, u):
    # 止まった2つの球から、坂全体が見えるところまで引いていく
    e = smoother(clamp(u * 1.15))
    loc = vlerp((1.36, -0.30, 0.16), (2.85, -1.75, 1.32), e)
    tgt = vlerp((1.68, 0.02, 0.085), (-0.05, 0.1, 0.22), e)
    fp = vlerp((1.68, 0, 0.09), (0.6, 0, 0.1), e)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=lerp(30, 24, e), focus=focus_to(loc, fp), fstop=lerp(3.2, 8.0, e))


CAMS = {"A_hook": cam_A, "B_scale": cam_B, "C_cut": cam_C, "D_race": cam_D, "D_slow": cam_Dslow, "E_why": cam_E,
        "F_intro": cam_F1, "F_race": cam_F2, "G_end": cam_G}

for s in EDIT["shots"]:
    cd = bpy.data.cameras.new(f"Cam_{s['id']}")
    cd.sensor_fit = "AUTO"
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_blades = 7
    cd.dof.aperture_rotation = math.radians(10)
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
        look(cam, c["loc"], c["target"], c.get("roll", 0.0), c.get("up", (0, 0, 1)))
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
ko.rotation_quaternion = (Vector((0.0, 0, 0.25)) - ko.location).to_track_quat("-Z", "Y")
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


out = ROOT / "data" / ("rolling_preview.blend" if PREVIEW else "rolling.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
