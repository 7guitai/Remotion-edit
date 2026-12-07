"""「積み木は机の端からどこまではみ出せる？」の Blender シーンを組み立てて data/overhang.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度・低サンプルのプレビュー設定

積み木と鉛筆の動きは plan.py（物理シミュレーション＋手付けの押し出し）を毎フレームのキーフレームとして焼き込む。
カット割り・時間は edit.json、カメラワークはこのファイルの cam_* 関数で決める。
"""
import bpy
import json
import math
import random
import sys
from pathlib import Path
from mathutils import Vector, Quaternion, noise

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
SPP = int(arg("spp", 12 if PREVIEW else 10))

EDIT = plan.EDIT
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
L, W, H, TZ = plan.L, plan.W, plan.H, plan.TZ
TABLE = plan.SIM1["table"]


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

# ---------------------------------------------------------------- 机
mat_table = oak_material("Table_Walnut", 1.6, 0.85, 0.62, hue=0.49, rough=(0.22, 0.42), rot=90.0, fine=1400.0)
T = TABLE
TT = T["t"]
top = box("TableTop", (T["x1"] - T["x0"], T["y1"] - T["y0"], TT),
          ((T["x0"] + T["x1"]) / 2, (T["y0"] + T["y1"]) / 2, TZ - TT / 2), mat_table, bevel=0.0012, segs=3)
for lx in (T["x0"] + 0.06, T["x1"] - 0.06):
    for ly in (T["y0"] + 0.06, T["y1"] - 0.06):
        box("TableLeg", (0.05, 0.05, TZ - TT), (lx, ly, (TZ - TT) / 2), mat_table, bevel=0.003)
AP = 0.09
box("Apron", (T["x1"] - T["x0"] - 0.16, 0.022, AP), ((T["x0"] + T["x1"]) / 2, T["y0"] + 0.06, TZ - TT - AP / 2), mat_table, bevel=0.002)
box("Apron", (T["x1"] - T["x0"] - 0.16, 0.022, AP), ((T["x0"] + T["x1"]) / 2, T["y1"] - 0.06, TZ - TT - AP / 2), mat_table, bevel=0.002)
box("Apron", (0.022, T["y1"] - T["y0"] - 0.16, AP), (T["x1"] - 0.06, 0, TZ - TT - AP / 2), mat_table, bevel=0.002)
box("Apron", (0.022, T["y1"] - T["y0"] - 0.16, AP), (T["x0"] + 0.06, 0, TZ - TT - AP / 2), mat_table, bevel=0.002)

# ---------------------------------------------------------------- 積み木
mat_maple = maple_material("Maple")
blocks = []
for j in range(plan.NB):
    o = box(f"Blk_{j:02d}", (L, W, H), (0, 3.0, -5.0), mat_maple, bevel=0.0012, segs=3)
    o.modifiers["bevel"].limit_method = "NONE"
    o.rotation_mode = "QUATERNION"
    blocks.append(o)

# ---------------------------------------------------------------- 鉛筆（原点が芯の先、-X に向かって伸びる）
PEN_R = 0.0041      # 六角の外接半径
PEN_LEN = 0.150     # 塗装部分
CONE = 0.021
LEAD = 0.0045
mat_yellow = paint_material("PencilYellow", (0.86, 0.48, 0.02), 0.32, coat=0.6)
mat_cedar = paint_material("Cedar", (0.62, 0.40, 0.24), 0.65)
mat_lead = metal_material("Graphite", (0.11, 0.11, 0.115), 0.42)
mat_ferrule = metal_material("Ferrule", (0.86, 0.78, 0.55), 0.28)
mat_eraser = paint_material("Eraser", (0.85, 0.36, 0.38), 0.75)


def cyl(name, r, depth, x_center, verts, mat, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=(x_center, 0, 0),
                                            rotation=(0, math.radians(90), 0))
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=(x_center, 0, 0),
                                        rotation=(0, math.radians(90), 0))
    o = bpy.context.object
    o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    mat_set(o, mat)
    return o


pen = bpy.data.objects.new("Pencil", None)
sc.collection.objects.link(pen)
parts = []
x = -LEAD - CONE
# 削った木の部分（円錐）: cone_add は +Z 方向に radius1 → radius2。Y 軸 90° 回転で +Z → -X になる
parts.append(cyl("PencilCone", PEN_R * 0.98, CONE, -LEAD - CONE / 2, 48, mat_cedar, r2=0.0011))
parts.append(cyl("PencilLead", 0.0011, LEAD, -LEAD / 2, 32, mat_lead, r2=0.0002))
body = cyl("PencilBody", PEN_R, PEN_LEN, x - PEN_LEN / 2, 6, mat_yellow)
bv = body.modifiers.new("bevel", "BEVEL")
bv.width = 0.0005
bv.segments = 2
bv.limit_method = "ANGLE"
body.data.shade_smooth()
parts.append(body)
x -= PEN_LEN
parts.append(cyl("PencilFerrule", PEN_R * 1.02, 0.011, x - 0.0055, 48, mat_ferrule))
parts.append(cyl("PencilEraser", PEN_R * 0.95, 0.008, x - 0.011 - 0.004, 48, mat_eraser))
for p in parts:
    if p.name != "PencilBody":
        p.data.shade_smooth()
    p.parent = pen
# 鉛筆の向き: 後ろが上がり（12°）、カメラ側へ少し振る（14°）
PEN_TILT, PEN_YAW = math.radians(12), math.radians(14)
pen.rotation_mode = "XYZ"
pen.rotation_euler = (0, 0, 0)
pen_q = Quaternion((0, 0, 1), PEN_YAW) @ Quaternion((0, 1, 0), PEN_TILT)
pen.rotation_mode = "QUATERNION"
pen.rotation_quaternion = pen_q

# ---------------------------------------------------------------- アニメーションの焼き込み
CUT_FRAMES = set(int(round(s["end"] * FPS)) for s in EDIT["shots"])


def tv_of(f):
    return (f - 1) / FPS


prev_vis = {}
const_frames = {o.name: set() for o in blocks + [pen]}
for f in range(1, NFR + 1):
    st = plan.state(tv_of(f))
    nxt = plan.state(tv_of(f + 1)) if f < NFR else st
    for j, o in enumerate(blocks):
        loc, q, vis = st["blocks"][j]
        o.location = loc
        o.rotation_quaternion = q
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_quaternion", frame=f)
        if prev_vis.get(o.name) != vis:
            o.hide_render = not vis
            o.keyframe_insert("hide_render", frame=f)
            prev_vis[o.name] = vis
        if nxt["blocks"][j][2] != vis:
            const_frames[o.name].add(f)
    ploc, pvis = st["pencil"]
    pen.location = ploc
    pen.keyframe_insert("location", frame=f)
    if prev_vis.get("Pencil") != pvis:
        for p in parts:
            p.hide_render = not pvis
            p.keyframe_insert("hide_render", frame=f)
        prev_vis["Pencil"] = pvis
    if nxt["pencil"][1] != pvis:
        const_frames["Pencil"].add(f)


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


for o in blocks + [pen]:
    cf = CUT_FRAMES | const_frames[o.name]
    for fc in fcurves_of(o):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT" if int(round(kp.co[0])) in cf else "LINEAR"


# ---------------------------------------------------------------- カメラ
def look(cam, loc, target, roll=0.0):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat("-Z", "Y")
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
TOPZ = TZ + 31 * H
STACK_C = Vector((0.1, 0, (TZ + TOPZ) / 2))


def focus_to(loc, p):
    return (Vector(p) - Vector(loc)).length


def cam_A(tv, u):
    # 机の端の下から、はみ出した塔を見上げる
    loc = vlerp((0.66, -0.80, 0.40), (0.57, -0.70, 0.45), smooth(u))
    tgt = vlerp((0.04, 0, 1.20), (0.06, 0, 1.25), smooth(u))
    return dict(loc=loc + handheld(tv, 0.004), target=tgt, lens=24, focus=focus_to(loc, (0.12, 0, 1.2)), fstop=4.5)


B_STATE = {}


def cam_B(tv, u):
    s = SH["B_one"]
    ts = tv - s["start"]
    st = B_STATE.setdefault("d", Damped(0.0, 0.5))
    goal = 1.0 if ts > 3.95 else 0.0
    b = clamp(st.step(goal, 1 / FPS))
    push = smooth(ts / 3.0)
    loc0 = vlerp((0.0, -0.52, 0.93), (0.01, -0.47, 0.905), push)
    tgt0 = vlerp((-0.04, 0, 0.775), (-0.005, 0, 0.775), push)
    loc1, tgt1 = Vector((0.22, -1.2, 0.62)), Vector((0.0, 0, 0.36))
    loc = loc0.lerp(loc1, b)
    tgt = tgt0.lerp(tgt1, b)
    lens = lerp(36, 30, b)
    fp = vlerp((-0.02, -0.03, 0.765), (0.04, 0, 0.35), b)
    return dict(loc=loc + handheld(tv, lerp(0.0015, 0.006, b)), target=tgt, lens=lens, focus=focus_to(loc, fp), fstop=lerp(4.0, 5.6, b))


def cam_C(tv, u):
    loc = vlerp((0.05, -0.55, 0.96), (0.06, -0.52, 0.945), smooth(u))
    tgt = Vector((0.04, 0, 0.79))
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=36, focus=focus_to(loc, (-0.02, -0.03, 0.78)), fstop=4.5)


def cam_D(tv, u):
    s = SH["D_four"]
    a = smoother((tv - 21.35) / 1.2)
    pan = smooth((tv - 16.0) / 4.5)
    loc0 = vlerp((0.0, -0.68, 1.02), (0.07, -0.64, 1.0), pan)
    tgt0 = vlerp((0.0, 0, 0.815), (0.07, 0, 0.82), pan)
    loc1 = vlerp((0.09, -0.56, 0.93), (0.09, -0.52, 0.92), smooth((tv - 22.4) / 3.0))
    tgt1 = Vector((0.09, 0, 0.835))
    loc = loc0.lerp(loc1, a)
    tgt = tgt0.lerp(tgt1, a)
    fp = Vector((0.0, -0.03, 0.81)).lerp(Vector((0.01, -0.03, 0.85)), a)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=lerp(34, 32, a), focus=focus_to(loc, fp), fstop=4.5)


def cam_E(tv, u):
    loc = vlerp((0.42, -1.58, 1.26), (0.40, -1.50, 1.34), smooth(u))
    tgt = vlerp((0.05, 0, 1.15), (0.06, 0, 1.21), smooth(u))
    return dict(loc=loc + handheld(tv, 0.004), target=tgt, lens=35, focus=focus_to(loc, (0.08, 0, 1.2)), fstop=6.3)


def cam_F(tv, u):
    az = math.radians(lerp(-128, -66, smoother(u)))
    el = math.radians(lerp(6, 13, smooth(u)))
    r = lerp(1.32, 1.22, smooth(u))
    c = Vector((0.11, 0, 1.24))
    loc = c + Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * r
    return dict(loc=loc + handheld(tv, 0.004), target=c + Vector((0, 0, 0.02)), lens=30, focus=focus_to(loc, (0.1, 0, 1.25)), fstop=5.6)


def cam_G1(tv, u):
    # はみ出した塔の真下近くから見上げる
    loc = vlerp((0.30, -0.36, 0.10), (0.26, -0.30, 0.16), smooth(u))
    tgt = vlerp((0.10, 0.02, 1.45), (0.12, 0.02, 1.52), smooth(u))
    roll = math.radians(lerp(-4, 3, smooth(u)))
    return dict(loc=loc + handheld(tv, 0.004), target=tgt, lens=16, focus=focus_to(loc, (0.15, 0, 1.0)), fstop=6.3, roll=roll)


def cam_G2(tv, u):
    # 真上から見下ろしながら上昇
    e = smoother(u)
    loc = vlerp((0.09, -0.12, 1.98), (0.03, -0.42, 2.85), e)
    tgt = vlerp((0.07, 0, 1.2), (0.02, 0, 0.6), e)
    return dict(loc=loc + handheld(tv, 0.004), target=tgt, lens=lerp(26, 24, e), focus=focus_to(loc, (0.12, 0, 1.6)), fstop=11,
                roll=math.radians(lerp(-8, 4, e)))


def cam_H(tv, u):
    s = SH["H_collapse"]
    crash = s["release"] + 1.0
    a = smoother((tv - (s["release"] + 0.6)) / 1.6)
    loc = vlerp((0.82, -1.62, 1.22), (0.78, -1.56, 1.2), smooth(u)).lerp(Vector((1.05, -1.95, 1.0)), a)
    tgt = Vector((0.18, 0, 1.12)).lerp(Vector((0.42, 0, 0.62)), a)
    sh = shake(tv, crash, 0.012, decay=3.0, freq=11)
    return dict(loc=loc + sh + handheld(tv, 0.004), target=tgt, lens=28, focus=focus_to(loc, Vector((0.15, 0, 1.2)).lerp(Vector((0.5, 0, 0.3)), a)),
                fstop=6.3)


CAMS = {"A_hook": cam_A, "B_one": cam_B, "C_two": cam_C, "D_four": cam_D, "E_build": cam_E, "F_hero": cam_F,
        "G1_under": cam_G1, "G2_top": cam_G2, "H_collapse": cam_H}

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

out = ROOT / "data" / ("overhang_preview.blend" if PREVIEW else "overhang.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
