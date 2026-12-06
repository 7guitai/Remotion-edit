"""ビー玉マシン（12個・24秒ループ）の Blender シーンを組み立てて data/marble.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

クルミ材の背板に鋼の2本レールが6段。端に真ちゅうの音程バー。左にらせんの昇降機。色ガラスのビー玉12個。
動きは plan.py の式から毎フレーム焼き込む。部屋・マテリアル・ライトは cardhouse の共通部分を tools/assemble.py で使う。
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

# ---------------------------------------------------------------- 装置（ローカル座標: x=横, y=奥行き（背板が +y）, z=台の上面から）
Z0 = plan.TABLE_TOP
YAW = math.radians(arg("yaw", 0.0))
RIG = bpy.data.objects.new("Rig", None)
sc.collection.objects.link(RIG)
RIG.rotation_euler = (0, 0, YAW)


def own(o):
    o.parent = RIG
    return o


def L3(x, z, y=0.0):
    return Vector((x, y, Z0 + z))


mat_wal = oak_material("Walnut", 0.8, 0.85, 0.42, hue=0.47, rough=(0.25, 0.45), rot=90.0, fine=1600.0)
mat_brass = metal_material("Brass", (0.86, 0.64, 0.33), 0.16)
mat_steel = metal_material("Steel", (0.84, 0.84, 0.86), 0.08)
mat_dark = paint_material("DarkMotor", (0.03, 0.03, 0.035), 0.35)

R, RR, GAP = plan.R, plan.ROD_R, plan.ROD_GAP
XA0, XA1 = plan.XS - 0.05, plan.RAILS[0]["x0"] + plan.LR + 0.06
ZTOP = plan.ZL1 + 0.07
YB = 0.032                                   # 背板の前の面
own(box("Base", (XA1 - XA0 + 0.04, 0.13, plan.BASE_H), ((XA0 + XA1) / 2, 0.01, TABLE_Z + plan.BASE_H / 2), mat_wal, bevel=0.003))
mat_black = paint_material("BackBlack", (0.012, 0.012, 0.014), 0.55)
own(box("BackPanel", (XA1 - XA0, 0.016, ZTOP), ((XA0 + XA1) / 2, YB + 0.008, Z0 + ZTOP / 2), mat_black, bevel=0.002))
for s_ in (-1, 1):   # クルミ材の縁
    own(box("PanelEdge", (0.014, 0.022, ZTOP + 0.004), (XA0 if s_ < 0 else XA1, YB + 0.008, Z0 + ZTOP / 2), mat_wal, bevel=0.002))
own(box("PanelTop", (XA1 - XA0 + 0.014, 0.022, 0.014), ((XA0 + XA1) / 2, YB + 0.008, Z0 + ZTOP), mat_wal, bevel=0.002))


def cyl_between(name, p, q, r, mat, verts=24):
    p, q = Vector(p), Vector(q)
    d = q - p
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p + q) / 2)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.data.shade_smooth()
    mat_set(o, mat)
    return own(o)


def sphere(name, r, loc, mat, segs=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs // 2, radius=r, location=loc)
    o = bpy.context.object
    o.name = name
    o.data.shade_smooth()
    mat_set(o, mat)
    return own(o)


def rod_pair(name, xa, za, xb, zb, ext=0.0):
    """玉の中心の線 (xa,za)→(xb,zb) を支える2本の棒と、背板からの支え"""
    d = Vector((xb - xa, 0, zb - za)).normalized()
    for s in (-1, 1):
        p = L3(xa, za - plan.ROD_DZ, s * GAP / 2) - d * ext
        q = L3(xb, zb - plan.ROD_DZ, s * GAP / 2) + d * ext
        cyl_between(name, p, q, RR, mat_steel, 16)
        sphere(name + "End", RR, p, mat_steel, 12)
        sphere(name + "End", RR, q, mat_steel, 12)


def bracket(x, z):
    """背板から棒の下まで伸びる真ちゅうの腕（棒の 4mm 下）"""
    zz = z - plan.ROD_DZ - RR - 0.0022
    cyl_between("Arm", L3(x, zz, YB), L3(x, zz, -GAP / 2 - 0.003), 0.0022, mat_brass, 16)
    cyl_between("ArmFoot", L3(x, zz, YB), L3(x, zz, YB - 0.003), 0.0055, mat_brass, 24)


for r in plan.RAILS:
    rod_pair(f"Rail{r['k']}", r["x0"], r["z0"], r["x1"], r["z1"], ext=0.004)
    for u in (0.12, 0.5, 0.88):
        bracket(r["x0"] + (r["x1"] - r["x0"]) * u, r["z0"] + (r["z1"] - r["z0"]) * u)

# 音程のバー（真ちゅう。奥行き方向に長い棒を、背板から2本の細い柱で支える）
BAR_OBJS = []
for b in plan.BARS:
    o = own(box(f"Bar{b['k']}", (0.009, 0.06, 0.026), L3(b["x"], b["z"], YB - 0.028), mat_brass, bevel=0.0012))
    BAR_OBJS.append(o)
    for zz in (-0.005, 0.005):
        cyl_between("BarPost", L3(b["x"], b["z"] + zz, YB), L3(b["x"], b["z"] + zz, YB - 0.003), 0.0016, mat_steel, 12)

# 出口（昇降機の上 → レール0）と、戻り（レール5 → 昇降機の下）の短いシュート
rod_pair("ExitChute", plan.XL + 0.004, plan.ZL1 - 0.002, plan.RAILS[0]["x0"], plan.RAILS[0]["z0"], ext=0.003)
r5 = plan.RAILS[-1]
rod_pair("HomeChute", r5["x1"] - 0.002, r5["z1"], plan.XL + 0.003, plan.ZL0 + 0.003, ext=0.003)

# ---------------------------------------------------------------- 昇降機（らせん: 真ちゅうの管を巻いたねじ、鋼の軸、玉を押さえる案内棒2本）
XS = plan.XS
HR = abs(plan.XL - XS)                        # らせんの半径 = 軸から玉の中心まで
TUBE = 0.0028
Z_H0, Z_H1 = plan.ZL0 - R - TUBE, plan.ZL1 - R + 0.004   # ねじ山が玉の真下に来る位相
cyl_between("Shaft", L3(XS, 0.0), L3(XS, ZTOP - 0.03), 0.004, mat_steel, 24)
cv = bpy.data.curves.new("Helix", "CURVE")
cv.dimensions = "3D"
cv.bevel_depth = TUBE
cv.bevel_resolution = 4
sp = cv.splines.new("POLY")
NH = int((Z_H1 - Z_H0) / plan.SCREW_PITCH * 64)
sp.points.add(NH)
for i in range(NH + 1):
    a = 2 * math.pi * i / 64
    zz = Z_H0 + plan.SCREW_PITCH * i / 64
    sp.points[i].co = (HR * math.cos(a), HR * math.sin(a), zz - (R + TUBE) * 0.0, 1)
helix = bpy.data.objects.new("Helix", cv)
sc.collection.objects.link(helix)
helix.data.materials.append(mat_brass)
helix.parent = RIG
helix.location = (XS, 0, Z0 - 0.0)
# 腕（ねじを軸につなぐ細い棒、上下の端）
for zz in (Z_H0, Z_H1):
    cyl_between("HelixArm", L3(XS, zz), L3(XS + HR, zz), 0.0018, mat_brass, 12).parent = helix
    o = bpy.context.object
    o.location -= Vector((XS, 0, Z0))
# 玉の外側の案内棒（下の入口と上の出口は空けておく）
for s in (-1, 1):
    gx, gy = plan.XL + 0.0085, s * 0.0085
    cyl_between("Guide", L3(gx, plan.ZL0 + 2.2 * R, gy), L3(gx, plan.ZL1 - 1.3 * R, gy), 0.0018, mat_steel, 16)
gb = plan.XL - 0.0
cyl_between("GuideBack", L3(gb, plan.ZL0, YB), L3(gb, plan.ZL0, 0.0115), 0.002, mat_steel, 12)
# 上のモーター（黒い箱と真ちゅうのふた）
own(box("Motor", (0.05, 0.05, 0.04), L3(XS, ZTOP - 0.03 + 0.02, 0.0), mat_dark, bevel=0.004))
own(box("MotorCap", (0.054, 0.054, 0.004), L3(XS, ZTOP - 0.03 + 0.042, 0.0), mat_brass, bevel=0.001))
# 下の受け（玉が戻ってくる皿）
cyl_between("LiftCup", L3(XS, 0.0), L3(XS, plan.ZL0 - R - 0.002), HR + R + 0.006, mat_wal, 48)

# ねじの回転（1秒に2回転、上から見て時計回り＝玉を押し上げる向き）
for f in range(1, NFR + 2):
    t = (f - 1) / FPS
    helix.rotation_euler = (0, 0, -2 * math.pi * plan.SCREW_RPS * t)
    helix.keyframe_insert("rotation_euler", index=2, frame=f)


# ---------------------------------------------------------------- ビー玉（色ガラス 12 個）
def glass_marble(name, col):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.02
    b.inputs["IOR"].default_value = 1.52
    vol = nd.new("ShaderNodeVolumeAbsorption")
    vol.inputs["Color"].default_value = (*col, 1)
    vol.inputs["Density"].default_value = 14.0
    ln.new(vol.outputs["Volume"], nd["Material Output"].inputs["Volume"])
    return m


import colorsys
MARBLES = []
for i in range(plan.NM):
    h = i / plan.NM
    r_, g_, b_ = colorsys.hsv_to_rgb(h, 0.85, 1.0)
    o = sphere(f"Marble{i:02d}", R, (0, 0, 0), glass_marble(f"Glass{i}", (r_, g_, b_)), 48)
    MARBLES.append(o)

for f in range(1, NFR + 2):
    t = (f - 1) / FPS
    for i, o in enumerate(MARBLES):
        x, z, kind = plan.pos(plan.marble_tau(i, t))
        o.location = L3(x, z)
        o.keyframe_insert("location", frame=f)


def tv_of(f):
    return (f - 1) / FPS


# ---------------------------------------------------------------- カメラ（24 秒で元の位置に戻る、ループ用）
def look(cam, loc, target, roll=0.0):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat("-Z", "Y")
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = q


CEN = Vector(((XA0 + XA1) / 2, 0.0, Z0 + 0.27))
AZ0 = arg("az", -99.0)
EL0 = arg("el", 10.0)
DIST = arg("dist", 0.85)
LENS = arg("lens", 42.0)


def cam_main(tv):
    w = 2 * math.pi * tv / plan.LOOP
    az = math.radians(AZ0 + 16 * math.sin(w))
    el = math.radians(EL0 + 5 * math.sin(2 * w + 0.6))
    d = DIST * (1 + 0.12 * math.cos(w))
    # 上の段 → 下の段 → 上 と、ゆっくり見て回る（24 秒で1周）
    tgt = CEN + Vector((0.03 * math.sin(w + 1.0), 0, 0.05 * math.cos(w)))
    loc = tgt + d * Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
    return dict(loc=loc, target=tgt, lens=LENS, focus=(tgt - loc).length, fstop=arg("fstop", 4.5))


cd = bpy.data.cameras.new("Cam_main")
cd.sensor_fit = "AUTO"
cd.sensor_width = 36
cd.dof.use_dof = True
cd.dof.aperture_blades = 7
cd.clip_start = 0.005
cd.clip_end = 100
cam = bpy.data.objects.new("Cam_main", cd)
sc.collection.objects.link(cam)
for f in range(1, NFR + 2):
    c = cam_main(tv_of(f))
    look(cam, c["loc"], c["target"])
    cd.lens = c["lens"]
    cd.dof.focus_distance = c["focus"]
    cd.dof.aperture_fstop = c["fstop"]
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cd.dof.keyframe_insert("focus_distance", frame=f)
m = sc.timeline_markers.new("main", frame=1)
m.camera = cam
sc.camera = cam
PZ = Z0 + plan.ZL1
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

# ---------------------------------------------------------------- 装置用のキーライト（左手前の上から）
kl = bpy.data.lights.new("RigKey", "AREA")
kl.shape = "RECTANGLE"
kl.size, kl.size_y = 1.0, 0.7
kl.energy = arg("key", 60.0)
kl.color = (1.0, 0.97, 0.93)
klo = bpy.data.objects.new("RigKey", kl)
klo.location = (-0.9, -1.3, PZ + 0.8)
klo.rotation_mode = "QUATERNION"
klo.rotation_quaternion = (CEN - klo.location).to_track_quat("-Z", "Y")
klo.visible_camera = False
sc.collection.objects.link(klo)

out = ROOT / "data" / ("marble_preview.blend" if PREVIEW else "marble.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
