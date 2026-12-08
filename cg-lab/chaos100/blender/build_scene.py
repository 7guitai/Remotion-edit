"""「二重振り子100本、0.0001度ずつ違うと何秒でバラける？」の Blender シーンを組み立てて data/chaos100.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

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


WINDOW_W = arg("window", 160.0)
FILL_W = arg("fill", 45.0)
SUN_W = arg("sun", 2.5)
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


# ---------------------------------------------------------------- 寸法（sim/chaos.py と同じ）
S = plan.sim()
NP = S["n"]
L1, L2 = S["L1"], S["L2"]
AW, AT = 0.022, 0.006          # 腕の幅・厚み
AE = 0.016                     # 軸の外側の余り
AZ = plan.AXLE_Z
PITCH = 0.014                  # 振り子の間隔（軸の向き = y）
LAYER = 0.007                  # 腕1と腕2の層の間隔
Y0 = -(NP - 1) / 2 * PITCH     # いちばん手前（k=0、赤）


def y_arm1(k):
    return Y0 + k * PITCH + LAYER / 2


def y_arm2(k):
    return y_arm1(k) - LAYER


def y_led(k):
    return y_arm2(k) - AT / 2 - 0.0022


def tv_of(f):
    return (f - 1) / FPS


FR = np.arange(1, NFR + 1)
SIMT = [plan.sim_time(tv_of(f)) for f in FR]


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
    fc = [f for f in fcurves_of(owner) if f.data_path.endswith(path) and f.array_index == max(index, 0)][-1]
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(FR))
    co = np.empty(2 * len(FR), np.float32)
    co[0::2] = FR
    co[1::2] = values
    fc.keyframe_points.foreach_set("co", co)
    fc.keyframe_points.foreach_set("interpolation", [interp] * len(FR))
    fc.update()


# ---------------------------------------------------------------- 材質
mat_steel = metal_material("Steel", (0.82, 0.82, 0.83), 0.18)
mat_black = paint_material("BlackSteel", (0.018, 0.018, 0.02), 0.45)
mat_backdrop = paint_material("Backdrop", (0.022, 0.024, 0.03), 0.85)


def anod_material(name, color):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = 0.9
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Anisotropic"].default_value = 0.5
    return m


def led_material(name, col, strength):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Roughness"].default_value = 0.1
    return m


def hsv(h, s, v):
    import colorsys
    return colorsys.hsv_to_rgb(h, s, v)


COLORS = [hsv(0.80 * k / (NP - 1), 0.92, 0.75) for k in range(NP)]
LED_COL = [hsv(0.80 * k / (NP - 1), 0.85, 1.0) for k in range(NP)]

# ---------------------------------------------------------------- 背景の黒い幕と、床の黒いマット
box("Backdrop", (3.6, 0.04, 2.8), (0.0, 1.5, 1.4), mat_backdrop)
box("Backdrop2", (0.04, 3.2, 2.8), (2.2, 0.0, 1.4), mat_backdrop)
box("FloorMat", (2.6, 2.4, 0.006), (0.1, 0.1, 0.003), paint_material("FloorMat", (0.03, 0.03, 0.035), 0.8))

# ---------------------------------------------------------------- 台（両はしの黒い柱と足、鉄の軸）
YS = abs(Y0) + 0.09
for sy in (-1, 1):
    box("Post", (0.04, 0.04, AZ + 0.06), (0.0, sy * YS, (AZ + 0.06) / 2), mat_black, bevel=0.003)
    box("Foot", (0.9, 0.06, 0.03), (0.0, sy * YS, 0.015), mat_black, bevel=0.003)
    box("Brace", (0.03, 0.03, 0.5), (0.0, sy * YS, 0.30), mat_black, bevel=0.002)
box("TopBeam", (0.04, 2 * YS + 0.04, 0.04), (0.0, 0.0, AZ + 0.08), mat_black, bevel=0.003)
for sy in (-1, 1):
    box("Hanger", (0.03, 0.03, 0.07), (0.0, sy * (YS - 0.0), AZ + 0.03), mat_black, bevel=0.002)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.005, depth=2 * YS, location=(0, 0, AZ), rotation=(math.radians(90), 0, 0))
ax_ = bpy.context.object
ax_.name = "Axle"
ax_.data.shade_smooth()
mat_set(ax_, mat_steel)


# ---------------------------------------------------------------- 腕（丸い端の平棒）
def arm_mesh(name, L):
    c = AE - AW / 2
    pts = []
    n = 16
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((math.cos(a) * AW / 2, c + math.sin(a) * AW / 2))
    for i in range(n + 1):
        a = math.pi + math.pi * i / n
        pts.append((math.cos(a) * AW / 2, -L - c + math.sin(a) * AW / 2))
    bm = bmesh.new()
    front = [bm.verts.new((x, -AT / 2, z)) for x, z in pts]
    back = [bm.verts.new((x, AT / 2, z)) for x, z in pts]
    bm.faces.new(list(reversed(front)))
    bm.faces.new(back)
    m = len(pts)
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new([front[i], front[j], back[j], back[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def cyl_mesh(name, r, depth, verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    me = o.data
    me.name = name
    me.shade_smooth()
    bpy.data.objects.remove(o)
    return me


ME_ARM1 = arm_mesh("Arm1", L1)
ME_ARM2 = arm_mesh("Arm2", L2)
ME_HUB = cyl_mesh("Hub", 0.0105, AT + 0.0006)
ME_PIN = cyl_mesh("ElbowPin", 0.0035, LAYER + AT)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.0038, location=(0, 0, 0))
_d = bpy.context.object
_d.scale.y = 0.6
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
ME_LED = _d.data
ME_LED.shade_smooth()
bpy.data.objects.remove(_d)


def add(name, me, parent, loc, mat=None):
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.parent = parent
    o.location = loc
    if mat is not None:
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = mat
    return o


# メッシュは共有し、材質はオブジェクトごと（OBJECT リンク）
for me_ in (ME_ARM1, ME_ARM2, ME_HUB, ME_PIN, ME_LED):
    me_.materials.append(mat_steel)

piv1, piv2 = [], []
TH = S["TH"]
for k in range(NP):
    mat_arm = anod_material(f"Anod{k}", COLORS[k])
    p1 = bpy.data.objects.new(f"Pivot1_{k}", None)
    sc.collection.objects.link(p1)
    p1.location = (0, y_arm1(k), AZ)
    p1.rotation_mode = "XYZ"
    add(f"Arm1_{k}", ME_ARM1, p1, (0, 0, 0), mat_arm)
    add(f"Hub1_{k}", ME_HUB, p1, (0, 0, 0), mat_steel)
    p2 = bpy.data.objects.new(f"Pivot2_{k}", None)
    sc.collection.objects.link(p2)
    p2.parent = p1
    p2.location = (0, -LAYER, -L1)
    p2.rotation_mode = "XYZ"
    add(f"Pin_{k}", ME_PIN, p1, (0, -LAYER / 2, -L1), mat_steel)
    add(f"Arm2_{k}", ME_ARM2, p2, (0, 0, 0), mat_arm)
    add(f"Hub2_{k}", ME_HUB, p2, (0, 0, 0), mat_steel)
    add(f"Led_{k}", ME_LED, p2, (0, -AT / 2 - 0.0022, -L2), led_material(f"Led{k}", LED_COL[k], 40.0))
    piv1.append(p1)
    piv2.append(p2)

# 角度を毎フレーム焼き込む（まとめて計算）
THF = np.array([plan.theta(t) for t in SIMT])        # [F, NP, 2]
for k in range(NP):
    bake(piv1[k], "rotation_euler", 1, -THF[:, k, 0])
    bake(piv2[k], "rotation_euler", 1, -(THF[:, k, 1] - THF[:, k, 0]))
print("baked pendulums", flush=True)

# ---------------------------------------------------------------- 留め具: 腕2を下から支える2本の棒（ゲート）。放す瞬間に下へ振り下ろす
TH0 = plan.theta(0.0)[0]
ex, ez = L1 * math.sin(TH0[0]), -L1 * math.cos(TH0[0])
tx_, tz_ = plan.tip_xz(TH0)
ROD_R = 0.005
rod_z = ez - AW / 2 - ROD_R - 0.0005
GP = Vector((0.80, 0.0, AZ - 0.06))          # ゲートの回転軸（y 方向）
gate = bpy.data.objects.new("Gate", None)
sc.collection.objects.link(gate)
gate.location = GP
gate.rotation_mode = "XYZ"
for rx in (ex + 0.04, float(tx_) - 0.02):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=ROD_R, depth=2 * YS - 0.06, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
    r_ = bpy.context.object
    r_.name = "GateRod"
    r_.data.shade_smooth()
    mat_set(r_, mat_steel)
    r_.parent = gate
    r_.location = (rx - GP.x, 0, AZ + rod_z - GP.z)
for sy in (-1, 1):
    ln_ = GP.x - (ex + 0.04) + 0.03
    a_ = box("GateArm", (ln_, 0.012, 0.02), (0, 0, 0), mat_black, bevel=0.002)
    a_.parent = gate
    a_.location = (-ln_ / 2 + 0.015, sy * (YS - 0.035), (AZ + rod_z - GP.z) / 2)
    box("GateBearing", (0.05, 0.05, 0.05), (GP.x, sy * (YS - 0.035), GP.z), mat_black, bevel=0.004)
    box("GatePost", (0.03, 0.03, GP.z), (GP.x, sy * (YS - 0.035), GP.z / 2), mat_black, bevel=0.002)
# 放す瞬間（ts = -0.01 〜 0.06）に -100° まで（はじめが速い）


def gate_angle(ts):
    u = clamp((ts + 0.01) / 0.07)
    return -math.radians(100) * (1 - (1 - u) ** 2)


bake(gate, "rotation_euler", 1, [gate_angle(t) for t in SIMT])

# ---------------------------------------------------------------- LED の光の軌跡（ジオメトリノード）
TRAIL = EDIT["trail"]


def trail_group():
    ng = bpy.data.node_groups.new("LedTrail", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N_, L_ = ng.nodes, ng.links
    gi, go = N_.new("NodeGroupInput"), N_.new("NodeGroupOutput")
    st = N_.new("GeometryNodeInputSceneTime")
    tattr = N_.new("GeometryNodeInputNamedAttribute")
    tattr.data_type = "FLOAT"
    tattr.inputs["Name"].default_value = "t"
    age = N_.new("ShaderNodeMath")
    age.operation = "SUBTRACT"
    L_.new(st.outputs["Seconds"], age.inputs[0])
    L_.new(tattr.outputs["Attribute"], age.inputs[1])
    lt = N_.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    lt.inputs[1].default_value = -1e-4
    L_.new(age.outputs["Value"], lt.inputs[0])
    gt = N_.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = TRAIL
    L_.new(age.outputs["Value"], gt.inputs[0])
    orr = N_.new("ShaderNodeMath")
    orr.operation = "MAXIMUM"
    L_.new(lt.outputs["Value"], orr.inputs[0])
    L_.new(gt.outputs["Value"], orr.inputs[1])
    dele = N_.new("GeometryNodeDeleteGeometry")
    dele.domain = "POINT"
    L_.new(gi.outputs["Geometry"], dele.inputs["Geometry"])
    L_.new(orr.outputs["Value"], dele.inputs["Selection"])
    fade = N_.new("ShaderNodeMath")
    fade.operation = "DIVIDE"
    fade.inputs[1].default_value = TRAIL
    L_.new(age.outputs["Value"], fade.inputs[0])
    store = N_.new("GeometryNodeStoreNamedAttribute")
    store.data_type = "FLOAT"
    store.domain = "POINT"
    store.inputs["Name"].default_value = "age"
    L_.new(dele.outputs["Geometry"], store.inputs["Geometry"])
    L_.new(fade.outputs["Value"], store.inputs["Value"])
    m2c = N_.new("GeometryNodeMeshToCurve")
    L_.new(store.outputs["Geometry"], m2c.inputs["Mesh"])
    prof = N_.new("GeometryNodeCurvePrimitiveCircle")
    prof.mode = "RADIUS"
    prof.inputs["Resolution"].default_value = 6
    prof.inputs["Radius"].default_value = 0.0014
    a2 = N_.new("GeometryNodeInputNamedAttribute")
    a2.data_type = "FLOAT"
    a2.inputs["Name"].default_value = "age"
    sc_ = N_.new("ShaderNodeMapRange")
    sc_.inputs["To Min"].default_value = 1.0
    sc_.inputs["To Max"].default_value = 0.25
    L_.new(a2.outputs["Attribute"], sc_.inputs["Value"])
    c2m = N_.new("GeometryNodeCurveToMesh")
    L_.new(m2c.outputs["Curve"], c2m.inputs["Curve"])
    L_.new(prof.outputs["Curve"], c2m.inputs["Profile Curve"])
    L_.new(sc_.outputs["Result"], c2m.inputs["Scale"])
    ssm = N_.new("GeometryNodeSetShadeSmooth")
    L_.new(c2m.outputs["Mesh"], ssm.inputs["Geometry"])
    smat = N_.new("GeometryNodeSetMaterial")
    smat.inputs["Material"].default_value = MAT_TRAIL
    L_.new(ssm.outputs["Geometry"], smat.inputs["Geometry"])
    L_.new(smat.outputs["Geometry"], go.inputs["Geometry"])
    return ng


def trail_material():
    """色は頂点の属性 col から（100本で1つの材質）"""
    m, nd, ln = new_mat("Trail")
    m.cycles.emission_sampling = "NONE"        # 光源として扱わない（100本ぶんの光の計算を省く）
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    at = nd.new("ShaderNodeAttribute")
    at.attribute_name = "age"
    fade = nd.new("ShaderNodeMapRange")
    fade.inputs["To Min"].default_value = 1.0
    fade.inputs["To Max"].default_value = 0.0
    ln.new(at.outputs["Fac"], fade.inputs["Value"])
    pw = nd.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 1.6
    ln.new(fade.outputs["Result"], pw.inputs[0])
    ca = nd.new("ShaderNodeAttribute")
    ca.attribute_name = "col"
    em = nd.new("ShaderNodeEmission")
    ln.new(ca.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 5.0
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    ln.new(pw.outputs["Value"], mix.inputs["Fac"])
    ln.new(tr.outputs["BSDF"], mix.inputs[1])
    ln.new(em.outputs["Emission"], mix.inputs[2])
    ln.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


MAT_TRAIL = trail_material()
TG = trail_group()
REC = S["rec_hz"]
# 区間ごとに「シミュレーションの時刻 ts → シーンの時刻」を変えて点を作る（重ならないように）
SEGS = []
for sh in EDIT["shots"]:
    if sh["kind"] == "static":
        continue
    if sh["kind"] == "drop":
        a, b = max(0.0, sh["start"] - sh["release"]), sh["end"] - sh["release"]
        SEGS.append((a, b, sh["release"], 1.0))
    else:
        a = sh["t0"]
        b = sh["t0"] + (sh["end"] - sh["start"]) * sh["speed"]
        SEGS.append((a, b, sh["start"] - sh["t0"] / sh["speed"], sh["speed"]))
for k in range(NP):
    verts, times, edges = [], [], []
    for a, b, base, sp in SEGS:
        i0, i1 = int(a * REC), min(int(b * REC) + 1, TH.shape[1] - 1)
        xs_, zs_ = plan.tip_xz(TH[k, i0:i1 + 1])
        s0 = len(verts)
        for j in range(len(xs_)):
            verts.append((float(xs_[j]), y_led(k) - 0.001, AZ + float(zs_[j])))
            times.append(base + ((i0 + j) / REC) / sp + 1 / FPS)
        edges += [(s0 + j, s0 + j + 1) for j in range(len(xs_) - 1)]
    me = bpy.data.meshes.new(f"TrailPts{k}")
    me.from_pydata(verts, edges, [])
    at = me.attributes.new("t", "FLOAT", "POINT")
    at.data.foreach_set("value", times)
    ca_ = me.attributes.new("col", "FLOAT_COLOR", "POINT")
    ca_.data.foreach_set("color", list(LED_COL[k]) * 0 + [c for _ in range(len(verts)) for c in (*LED_COL[k], 1.0)])
    me.update()
    o = bpy.data.objects.new(f"Trail{k}", me)
    sc.collection.objects.link(o)
    mod = o.modifiers.new("trail", "NODES")
    mod.node_group = TG
    o.data.materials.append(MAT_TRAIL)
    o.visible_shadow = False
print("trails", flush=True)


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


CEN = Vector((0.12, 0.0, AZ - 0.05))


def cam_A(tv, u):
    # 斜め前から、留め具で止めた虹色の100本の列
    e = smoother(u)
    tgt = vlerp(Vector((0.25, -0.15, AZ - 0.04)), Vector((0.18, -0.1, AZ - 0.05)), e)
    loc = orbit(lerp(-132, -118, e), lerp(20, 12, e), lerp(1.35, 2.3, e), tgt)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=lerp(32, 35, e), focus=(Vector((0.2, -0.3, AZ)) - loc).length, fstop=5.6)


def cam_B(tv, u):
    # 正面（軸の向き）へ回りこみながら遠ざかって望遠に（重なって1本に見えてくる）
    e = smoother(clamp(u / 0.85))
    tgt = vlerp(Vector((0.18, -0.1, AZ - 0.05)), Vector((0.2, 0.0, AZ - 0.1)), e)
    az = lerp(-118, -90, e)
    dist = lerp(2.3, 3.9, e)
    lens = lerp(35, 70, e)
    loc = orbit(az, lerp(12, 0.5, e), dist, tgt)
    return dict(loc=loc, target=tgt, lens=lens, focus=(Vector((0, 0, AZ)) - loc).length, fstop=lerp(5.6, 16, e))


def cam_ortho(scale):
    def f(tv, u):
        loc = Vector((0.0, -4.0, AZ - 0.02))
        return dict(loc=loc, target=loc + Vector((0, 1, 0)), ortho=scale(u), lens=50, focus=4.0, fstop=16)
    return f


def cam_E(tv, u):
    # 斜め上から、ばらばらになった100本
    e = smooth(u)
    tgt = Vector((0.0, 0.0, AZ - 0.05))
    loc = orbit(lerp(-142, -128, e), lerp(22, 18, e), lerp(2.6, 2.5, e), tgt)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=28, focus=(tgt - loc).length, fstop=8.0)


def cam_G(tv, u):
    # 反対側の斜め前から、ゆっくり回る
    e = smooth(u)
    tgt = Vector((0.0, 0.0, AZ - 0.05))
    loc = orbit(lerp(-48, -62, e), lerp(14, 18, e), lerp(2.7, 2.6, e), tgt)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=28, focus=(tgt - loc).length, fstop=8.0)


def cam_H(tv, u):
    # 最後: 正面寄りから引いて全体
    e = smoother(u)
    tgt = Vector((0.0, 0.0, AZ - 0.1))
    loc = orbit(lerp(-70, -95, e), lerp(18, 24, e), lerp(2.6, 3.4, e), tgt)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=28, focus=(tgt - loc).length, fstop=8.0)


CAMS = {"A_hook": cam_A, "B_turn": cam_B,
        "C_sync": cam_ortho(lambda u: 2.15), "D_burst": cam_ortho(lambda u: lerp(2.15, 2.3, smooth(u))),
        "E_wide": cam_E, "F_slow": cam_ortho(lambda u: 2.2), "G_lesson": cam_G, "H_end": cam_H}

for s in EDIT["shots"]:
    cd = bpy.data.cameras.new(f"Cam_{s['id']}")
    cd.sensor_fit = "AUTO"
    cd.sensor_width = 36
    cd.clip_start = 0.01
    cd.clip_end = 100
    probe = CAMS[s["id"]](s["start"], 0.0)
    if "ortho" in probe:
        cd.type = "ORTHO"
        cd.dof.use_dof = False
        cd.clip_start = 4.0 - (YS - 0.06)       # 手前の柱・足・ゲートの手前側は写さない
    else:
        cd.dof.use_dof = True
        cd.dof.aperture_blades = 7
    cam = bpy.data.objects.new(f"Cam_{s['id']}", cd)
    sc.collection.objects.link(cam)
    f0 = int(round(s["start"] * FPS)) + 1
    f1 = int(round(s["end"] * FPS))
    for f in range(f0, f1 + 1):
        tv = tv_of(f)
        u = (f - f0) / max(1, f1 - f0)
        c = CAMS[s["id"]](tv, u)
        look(cam, c["loc"], c["target"], c.get("roll", 0.0))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        if cd.type == "ORTHO":
            cd.ortho_scale = c["ortho"]
            cd.keyframe_insert("ortho_scale", frame=f)
        else:
            cd.lens = c["lens"]
            cd.dof.focus_distance = c["focus"]
            cd.dof.aperture_fstop = c["fstop"]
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
kl.energy = arg("key", 60.0)
kl.color = (1.0, 0.97, 0.93)
klo = bpy.data.objects.new("TubeKey", kl)
klo.location = (1.6, -2.2, 2.4)
klo.rotation_mode = "QUATERNION"
klo.rotation_quaternion = (Vector((0, 0, 1.15)) - klo.location).to_track_quat("-Z", "Y")
klo.visible_camera = False
klo.visible_glossy = False
sc.collection.objects.link(klo)

# 透明の反射回数
sc.cycles.transparent_max_bounces = 8

# カットの最後のフレームはモーションブラーを切る（次のカットの状態へ流れないように）
sc["cut_frames"] = sorted(int(round(s["end"] * FPS)) for s in EDIT["shots"])

out = ROOT / "data" / ("chaos100_preview.blend" if PREVIEW else "chaos100.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
