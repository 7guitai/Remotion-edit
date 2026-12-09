"""「音だけで、ワイングラスは割れる？（共振）」の Blender シーンを組み立てて data/resonance.blend に保存する。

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


WINDOW_W = arg("window", 50.0)
FILL_W = arg("fill", 15.0)
SUN_W = arg("sun", 1.0)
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


# ---------------------------------------------------------------- グラス・スピーカー・机（暗いスタジオ）
sys.path.insert(0, str(ROOT / "blender"))
import glass as G  # noqa: E402

TZ = 0.78                       # 机の上面
GX, GY = 0.0, 0.0               # グラスの位置
F0 = EDIT["f0"]


def tv_of(f):
    return (f - 1) / FPS


FR = np.arange(1, NFR + 1)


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
    idb = owner if isinstance(owner, bpy.types.ID) else owner.id_data
    fc = [f for f in fcurves_of(idb) if f.data_path.endswith(path) and f.array_index == max(index, 0)][-1]
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(FR))
    co = np.empty(2 * len(FR), np.float32)
    co[0::2] = FR
    co[1::2] = values
    fc.keyframe_points.foreach_set("co", co)
    fc.keyframe_points.foreach_set("interpolation", [interp] * len(FR))
    fc.update()


def key_bool(obj, attr, values):
    """毎フレームの真偽（切り替わるところだけ CONSTANT のキー）"""
    prev = None
    for f, v in zip(FR, values):
        if v != prev:
            setattr(obj, attr, v)
            obj.keyframe_insert(attr, frame=int(f))
            prev = v
    for fc in fcurves_of(obj):
        if fc.data_path == attr:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


# ---------------------------------------------------------------- 材質
def glass_material():
    m, nd, ln = new_mat("WineGlass")
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    b = nd.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (0.97, 0.99, 0.98, 1)
    b.inputs["Roughness"].default_value = 0.0
    b.inputs["IOR"].default_value = 1.5
    b.inputs["Transmission Weight"].default_value = 1.0
    tr = nd.new("ShaderNodeBsdfTransparent")
    lp_ = nd.new("ShaderNodeLightPath")
    k = nd.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 0.85
    ln.new(lp_.outputs["Is Shadow Ray"], k.inputs[0])
    mx = nd.new("ShaderNodeMixShader")
    ln.new(k.outputs[0], mx.inputs[0])
    ln.new(b.outputs[0], mx.inputs[1])
    ln.new(tr.outputs[0], mx.inputs[2])
    ln.new(mx.outputs[0], out.inputs[0])
    return m


mat_glass = glass_material()
mat_table = paint_material("TableBlack", (0.010, 0.010, 0.012), 0.32, coat=0.25)
mat_backdrop = paint_material("Backdrop", (0.018, 0.02, 0.026), 0.9)
mat_spk = paint_material("SpeakerBox", (0.02, 0.02, 0.022), 0.5)
mat_cone = paint_material("Cone", (0.05, 0.05, 0.055), 0.75)
mat_surround = paint_material("Surround", (0.015, 0.015, 0.015), 0.6)
mat_alu = metal_material("Alu", (0.78, 0.78, 0.8), 0.25)
mat_wood = paint_material("MalletWood", (0.42, 0.25, 0.12), 0.5)
mat_rubber = paint_material("MalletRubber", (0.55, 0.06, 0.04), 0.6)

# 机（黒い天板）と、背景の幕
box("TableTop", (1.8, 1.0, 0.04), (0.0, 0.05, TZ - 0.02), mat_table, bevel=0.004)
for lx in (-0.85, 0.85):
    for ly in (-0.4, 0.5):
        box("TableLeg", (0.05, 0.05, TZ - 0.04), (lx, ly, (TZ - 0.04) / 2), mat_spk, bevel=0.003)
box("Backdrop", (4.0, 0.04, 3.0), (0.0, 1.4, 1.5), mat_backdrop)
box("Backdrop2", (0.04, 3.0, 3.0), (2.0, 0.0, 1.5), mat_backdrop)
box("Backdrop3", (0.04, 3.0, 3.0), (-2.0, 0.0, 1.5), mat_backdrop)

# ---------------------------------------------------------------- グラス
bowl, stem = G.make_glass(mat_glass)
for o in (bowl, stem):
    o.location = (GX, GY, TZ)
# 揺れ: (2,0) のモード（ふちが楕円にゆがむ）をシェイプキーに。値 1 でふちが 4mm 動く
bowl.shape_key_add(name="Basis")
sk = bowl.shape_key_add(name="Mode2")
for i, v in enumerate(bowl.data.vertices):
    x, y, z = v.co
    r = math.hypot(x, y)
    if r < 1e-6:
        continue
    th = math.atan2(y, x)
    w = clamp((z - G.STEM_TOP) / (G.BOWL_TOP - G.STEM_TOP)) ** 2
    d = 0.004 * math.cos(2 * th) * w
    sk.data[i].co = (x + d * x / r, y + d * y / r, z)
AMP = np.array([plan.glass_amp(tv_of(f)) for f in FR])
GT = np.array([plan.glass_time(tv_of(f)) for f in FR])
STROBE = np.cos(2 * math.pi * EDIT["strobe_hz"] * GT)
sk.slider_min = -1.2
sk.slider_max = 1.2
bake(sk, "value", -1, AMP * STROBE)

# ---------------------------------------------------------------- スピーカー（グラスの左、コーンがグラスを向く）
# スピーカーはグラスの左うしろ。部品はローカル座標（x がグラスの向き）で作って、まとめて回す
SPK_POS = Vector((GX - 0.15, GY + 0.10, 0.0))
SPK_YAW = math.atan2(GY - SPK_POS.y, GX - SPK_POS.x)
SX, SZ = -0.0, TZ + 0.13                     # ローカル: コーンの中心が x=0 付近
SPK_PARTS = []
spk = box("SpeakerBox", (0.12, 0.15, 0.15), (SX - 0.04, 0, SZ), mat_spk, bevel=0.008)
SPK_PARTS.append(spk)
SPK_PARTS.append(box("SpeakerStand", (0.1, 0.1, SZ - 0.075 - TZ), (SX - 0.04, 0, TZ + (SZ - 0.075 - TZ) / 2), mat_spk, bevel=0.004))


def cone_mesh():
    """コーン（紙）: 外の半径 5.5cm、中心のくぼみ 2cm。x 方向（グラスの向き）が前"""
    bm = bmesh.new()
    seg = 64
    prof = [(0.016, -0.018), (0.03, -0.012), (0.045, -0.005), (0.055, 0.0)]
    rings = []
    for r, x in prof:
        rings.append([bm.verts.new((x, r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg))) for k in range(seg)])
    for a, b_ in zip(rings[:-1], rings[1:]):
        for k in range(seg):
            bm.faces.new([a[k], a[(k + 1) % seg], b_[(k + 1) % seg], b_[k]])
    me = bpy.data.meshes.new("Cone")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


cone = bpy.data.objects.new("Cone", cone_mesh())
sc.collection.objects.link(cone)
cone.location = (SX + 0.021, 0, SZ)
mat_set(cone, mat_cone)
SPK_PARTS.append(cone)
sol = cone.modifiers.new("t", "SOLIDIFY")
sol.thickness = 0.0015
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.017, location=(SX + 0.003, 0, SZ))
cap = bpy.context.object
cap.name = "DustCap"
cap.scale.x = 0.45
cap.data.shade_smooth()
mat_set(cap, mat_surround)
cap.parent = cone
cap.location = (-0.018, 0, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.0585, minor_radius=0.0045, location=(SX + 0.021, 0, SZ), rotation=(0, math.radians(90), 0))
sur = bpy.context.object
sur.name = "Surround"
mat_set(sur, mat_surround)
SPK_PARTS.append(sur)
bpy.ops.mesh.primitive_torus_add(major_radius=0.066, minor_radius=0.004, location=(SX + 0.021, 0, SZ), rotation=(0, math.radians(90), 0))
mat_set(bpy.context.object, mat_alu)
SPK_PARTS.append(bpy.context.object)
spk_root = bpy.data.objects.new("Speaker", None)
sc.collection.objects.link(spk_root)
spk_root.location = SPK_POS
spk_root.rotation_euler = (0, 0, SPK_YAW)
for o in SPK_PARTS:
    o.parent = spk_root
# コーンの動き: 音の大きさに比例（ストロボで見た速さ）
cone_x = []
for f in FR:
    tv = tv_of(f)
    db, hz = plan.volume_db(plan.glass_time(tv))
    a = 0.0 if db is None else 0.0025 * 10 ** ((db - 104) / 20) * 2.5
    cone_x.append(SX + 0.021 + a * math.cos(2 * math.pi * EDIT["strobe_hz"] * plan.glass_time(tv) * 1.7))
bake(cone, "location", 0, cone_x)

# ---------------------------------------------------------------- たたく棒（右から来て、ふちをコツン）
RIM_R = G.bowl_profile()[-1][0]
RIM_Z = TZ + G.BOWL_TOP - 0.012
mallet = bpy.data.objects.new("Mallet", None)
sc.collection.objects.link(mallet)
mallet.rotation_mode = "XYZ"
st_ = G.lathe("MalletStick", [(0.003, 0.0), (0.003, 0.22)], [(0.0004, 0.0), (0.0004, 0.22)], seg=16)
st_.data.materials.append(mat_wood)
st_.parent = mallet
st_.rotation_euler = (0, math.radians(90), 0)
st_.location = (0.006, 0, 0)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.007, location=(0, 0, 0))
ball_ = bpy.context.object
ball_.name = "MalletBall"
ball_.data.shade_smooth()
mat_set(ball_, mat_rubber)
ball_.parent = mallet
ball_.location = (0, 0, 0)
T_TAP = EDIT["tap"]
mx_, mz_, mr_ = [], [], []
for f in FR:
    tv = tv_of(f)
    # 引いた位置 → 当たる位置（T_TAP）→ 跳ね返って戻る
    if tv < T_TAP - 0.6:
        u = 0.0
    elif tv < T_TAP:
        u = smooth((tv - (T_TAP - 0.6)) / 0.6) ** 2
    elif tv < T_TAP + 0.5:
        u = 1 - smooth((tv - T_TAP) / 0.5) * 0.85
    else:
        u = 0.15 * (1 - smooth((tv - T_TAP - 0.5) / 0.8))
    contact = RIM_R + 0.007
    mx_.append(GX + contact + (1 - u) * 0.12)
    mz_.append(RIM_Z + (1 - u) * 0.05)
    mr_.append(math.radians(-25) * (1 - u))
bake(mallet, "location", 0, mx_)
mallet.location.y = GY
bake(mallet, "location", 2, mz_)
bake(mallet, "rotation_euler", 1, mr_)
for o in (st_, ball_):
    key_bool(o, "hide_render", [tv_of(f) > T_TAP + 1.4 or tv_of(f) < T_TAP - 1.2 for f in FR])

# ---------------------------------------------------------------- 割れる: 破片（ボロノイ）を Bullet で計算して、毎フレームに焼き込む
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.05, TZ - 0.02))
tcol = bpy.context.object
tcol.name = "TableCollider"
tcol.scale = (1.8, 1.0, 0.04)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bcopy = bowl.copy()
bcopy.data = bowl.data.copy()
bcopy.shape_key_clear() if bcopy.data.shape_keys else None
sc.collection.objects.link(bcopy)
shards = G.fracture(bcopy, n=90)
bpy.data.objects.remove(bcopy)
SIMF = ROOT / "data" / "shards.npy"
SIM = G.simulate(shards, [tcol, stem], Vector((GX, GY, TZ + 0.14)), t_end=3.0, hz=240, speed=(0.25, 0.75))
np.save(SIMF, SIM)
bpy.data.objects.remove(tcol)
print("shards", len(shards), "rest on table", int(((np.abs(SIM[-1, :, 0]) < 0.9) & (SIM[-1, :, 1] > -0.45) & (SIM[-1, :, 1] < 0.55)).sum()), flush=True)
TS = np.array([plan.broken_time(tv_of(f)) for f in FR])
idx = np.clip(TS * 240, 0, SIM.shape[0] - 1.001)
i0 = np.floor(idx).astype(int)
w = (idx - i0)[:, None]
for j, o in enumerate(shards):
    o.rotation_mode = "QUATERNION"
    P = SIM[i0, j, :3] * (1 - w) + SIM[i0 + 1, j, :3] * w
    Qa, Qb = SIM[i0, j, 3:], SIM[i0 + 1, j, 3:]
    sgn = np.sign(np.sum(Qa * Qb, axis=1, keepdims=True))
    Qm = Qa * (1 - w) + Qb * sgn * w
    Qm /= np.linalg.norm(Qm, axis=1, keepdims=True)
    for k in range(3):
        bake(o, "location", k, P[:, k])
    for k in range(4):
        bake(o, "rotation_quaternion", k, Qm[:, k])
broken = [bool(t >= 0) for t in TS]
key_bool(bowl, "hide_render", broken)
for o in shards:
    key_bool(o, "hide_render", [not b for b in broken])
print("shards baked", flush=True)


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


GC = Vector((GX, GY, TZ + 0.12))          # グラスの中ほど
RIM = Vector((GX, GY, RIM_Z))


def cam_A(tv, u):
    e = smoother(u)
    tgt = vlerp(Vector((GX - 0.04, GY, TZ + 0.11)), Vector((GX - 0.05, GY, TZ + 0.11)), e)
    loc = orbit(lerp(-78, -86, e), lerp(10, 8, e), lerp(0.85, 0.7, e), tgt)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=50, focus=(GC - loc).length, fstop=4.0)


def cam_B(tv, u):
    e = smoother(u)
    tgt = vlerp(Vector((GX + 0.02, GY, TZ + 0.15)), Vector((GX + 0.0, GY, TZ + 0.14)), e)
    loc = orbit(lerp(-62, -72, e), lerp(14, 10, e), lerp(0.5, 0.46, e), tgt)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=50, focus=(RIM - loc).length, fstop=4.0)


def cam_C(tv, u):
    e = smoother(u)
    tgt = Vector((GX - 0.07, GY, TZ + 0.12))
    loc = orbit(lerp(-96, -90, e), lerp(6, 8, e), lerp(0.72, 0.68, e), tgt)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=50, focus=(GC - loc).length, fstop=4.5)


def cam_D(tv, u):
    # 上から、ふちが楕円にゆがむ様子 → だんだん寄る
    e = smoother(clamp(u / 0.6))
    tgt = vlerp(Vector((GX - 0.05, GY, TZ + 0.12)), RIM + Vector((0, 0, -0.03)), e)
    loc = orbit(lerp(-90, -80, e), lerp(10, 48, e), lerp(0.68, 0.42, e), tgt)
    return dict(loc=loc + handheld(tv, 0.0012), target=tgt, lens=50, focus=(RIM - loc).length, fstop=lerp(4.5, 5.6, e))


def cam_E(tv, u):
    tgt = Vector((GX, GY, TZ + 0.1))
    loc = orbit(-84, 14, 0.85, tgt)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=40, focus=(GC - loc).length, fstop=5.6)


def cam_F(tv, u):
    e = smooth(u)
    tgt = Vector((GX + 0.01, GY, TZ + 0.14))
    loc = orbit(lerp(-60, -52, e), lerp(5, 9, e), lerp(0.55, 0.6, e), tgt)
    return dict(loc=loc, target=tgt, lens=50, focus=(GC - loc).length, fstop=4.0)


def cam_G(tv, u):
    e = smooth(u)
    tgt = Vector((GX + 0.02, GY - 0.02, TZ + 0.05))
    loc = orbit(lerp(-130, -100, e), lerp(30, 24, e), lerp(0.95, 0.85, e), tgt)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=40, focus=(tgt - loc).length, fstop=5.6)


def cam_I(tv, u):
    e = smoother(u)
    tgt = Vector((GX, GY, TZ + 0.06))
    loc = orbit(lerp(-70, -95, e), lerp(18, 55, e), lerp(0.75, 1.15, e), tgt)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=40, focus=(tgt - loc).length, fstop=5.6)


CAMS = {"A_hook": cam_A, "B_tap": cam_B, "C_wrong": cam_C, "D_match": cam_D, "E_break": cam_E, "F_slow": cam_F,
        "G_why": cam_G, "H_use": cam_G, "I_end": cam_I}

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

# ---------------------------------------------------------------- 光: 後ろの縦長の光（グラスのふちを光らせる）と、上からのやわらかい光
for sx in (-1, 1):
    L = bpy.data.lights.new("StripBack", "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = 0.12, 1.0
    L.energy = 30.0
    L.color = (0.95, 0.97, 1.0)
    lo = bpy.data.objects.new("StripBack", L)
    lo.visible_camera = False
    lo.location = (GX + sx * 0.32, GY + 0.75, TZ + 0.35)
    lo.rotation_mode = "QUATERNION"
    lo.rotation_quaternion = (Vector((GX + sx * 0.05, GY, TZ + 0.12)) - lo.location).to_track_quat("-Z", "Y")
    sc.collection.objects.link(lo)
L = bpy.data.lights.new("TopSoft", "AREA")
L.shape = "RECTANGLE"
L.size, L.size_y = 0.8, 0.5
L.energy = 12.0
lo = bpy.data.objects.new("TopSoft", L)
lo.location = (GX, GY - 0.2, TZ + 0.9)
lo.rotation_euler = (math.radians(15), 0, 0)
lo.visible_camera = False
sc.collection.objects.link(lo)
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
kl.energy = arg("key", 40.0)
kl.color = (1.0, 0.97, 0.93)
klo = bpy.data.objects.new("TubeKey", kl)
klo.location = (-0.9, -1.2, 1.9)
klo.rotation_mode = "QUATERNION"
klo.rotation_quaternion = (Vector((0, 0, 0.85)) - klo.location).to_track_quat("-Z", "Y")
klo.visible_camera = False
klo.visible_glossy = False
sc.collection.objects.link(klo)

# 透明の反射回数
sc.cycles.transparent_max_bounces = 12
sc.cycles.transmission_bounces = 12
sc.cycles.max_bounces = 16

# カットの最後のフレームはモーションブラーを切る（次のカットの状態へ流れないように）
sc["cut_frames"] = sorted(int(round(s["end"] * FPS)) for s in EDIT["shots"])

out = ROOT / "data" / ("resonance_preview.blend" if PREVIEW else "resonance.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
