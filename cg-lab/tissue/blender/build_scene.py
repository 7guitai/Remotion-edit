"""「ティッシュ何枚で鉄球を受け止められる？」の Blender シーンを組み立てて data/tissue.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

ガラスびんの口に張ったティッシュに鉄球を落とす（無声版）。plan.py の時刻を毎フレームのキーにする。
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
NFR = plan.NFR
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

rnd = random.Random(72)
G = plan.G
RIM_Z = plan.RIM_Z
JR = plan.JAR_R
RO = JR + plan.GLASS_T
BR = plan.BALL_R


def tv_of(f):
    return (f - 1) / FPS


def frame_of(t):
    return int(round(t * FPS)) + 1


def key_hide(o, f, hidden):
    o.hide_render = hidden
    o.keyframe_insert("hide_render", frame=f)
    o.hide_viewport = hidden
    o.keyframe_insert("hide_viewport", frame=f)


def show_between(o, t0, t1):
    f0, f1 = frame_of(t0), frame_of(t1)
    key_hide(o, 1, f0 > 1)
    if f0 > 1:
        key_hide(o, f0, False)
    if f1 <= NFR:
        key_hide(o, f1, True)


# ---------------------------------------------------------------- マテリアル
def glass_material():
    m, nd, ln = new_mat("Glass")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.98, 0.97, 1)
    b.inputs["Roughness"].default_value = 0.015
    b.inputs["IOR"].default_value = 1.5
    for k in ("Transmission Weight", "Transmission"):
        if k in b.inputs:
            b.inputs[k].default_value = 1.0
            break
    # 影の光線は素通し（コースティクスなしでびんの中が暗くならないように）
    out = nd["Material Output"]
    lp = nd.new("ShaderNodeLightPath")
    tr = nd.new("ShaderNodeBsdfTransparent")
    mx = nd.new("ShaderNodeMixShader")
    ln.new(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    ln.new(b.outputs[0], mx.inputs[1])
    ln.new(tr.outputs[0], mx.inputs[2])
    ln.new(mx.outputs[0], out.inputs["Surface"])
    return m


def tissue_material():
    m, nd, ln = new_mat("Tissue")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.95, 0.93, 1)
    b.inputs["Roughness"].default_value = 0.9
    for k in ("Subsurface Weight", "Subsurface"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.35
            break
    if "Subsurface Scale" in b.inputs:
        b.inputs["Subsurface Scale"].default_value = 0.003
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 260.0
    nz.inputs["Detail"].default_value = 8.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    ln.new(nz.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


mat_glass = glass_material()
mat_tissue = tissue_material()
mat_steel = metal_material("Steel", (0.82, 0.82, 0.84), 0.08)
mat_band = paint_material("RubberBand", (0.78, 0.36, 0.18), 0.55)

# ---------------------------------------------------------------- ガラスびん（断面を回転）
def lathe(name, prof, mat, segs=96):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    for k in range(segs):
        r0, r1 = rings[k], rings[(k + 1) % segs]
        for j in range(len(prof) - 1):
            bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    mat_set(o, mat)
    return o


H = plan.JAR_H
BT_ = plan.BOTTOM_T
prof = [(0.0, 0.0), (RO - 0.006, 0.0), (RO - 0.001, 0.0015), (RO, 0.006), (RO, H - 0.012),
        (RO + 0.0025, H - 0.008), (RO + 0.0025, H - 0.003), (RO, H - 0.0005), (RO - 0.0015, H),
        (JR + 0.0008, H), (JR, H - 0.002), (JR, BT_ + 0.004), (JR - 0.004, BT_), (0.0, BT_)]
jar = lathe("Jar", [(r, TABLE_Z + z) for r, z in prof], mat_glass)

# 輪ゴム
bpy.ops.mesh.primitive_torus_add(major_radius=RO + 0.0062, minor_radius=0.0016, major_segments=96, minor_segments=12,
                                 location=(0, 0, RIM_Z - 0.019))
band = bpy.context.object
band.name = "RubberBand"
band.data.shade_smooth()
mat_set(band, mat_band)

# ---------------------------------------------------------------- ティッシュ（段ごとに1組）
R_TOP = JR + 0.0015          # 口の上で平らな部分
R0 = 0.011                   # 沈みの形の芯
R_HOLE = 0.031               # 破れて開く穴（花びらの外周）
NPET = 6


def prof_dimple(r):
    """膜の沈みの形（中央=1、口の縁=0）。点荷重の膜は対数の形"""
    if r >= JR:
        return 0.0
    if r <= R0:
        return 1.0
    return math.log(JR / r) / math.log(JR / R0)


def skirt_pt(a, s):
    """口の縁から外へ折れて下がる部分（s=0..1）"""
    rr = RO + 0.0042 + 0.0010 * s
    wob = 0.0015 * math.sin(a * 9 + 1.3) * s + 0.0008 * math.sin(a * 23) * s
    return Vector(((rr + wob) * math.cos(a), (rr + wob) * math.sin(a), RIM_Z - 0.0015 - 0.026 * s))


def membrane(name, n, r_in, a0=0.0, a1=2 * math.pi, seg_a=96, rings_r=None, skirt=True, jag=None):
    """極座標の格子。r_in..R_TOP（+スカート）。a0..a1 の扇形（花びら用）"""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    full = abs(a1 - a0 - 2 * math.pi) < 1e-9
    na = seg_a if full else max(4, int(seg_a * (a1 - a0) / (2 * math.pi)))
    rs = rings_r
    grid = []
    for ia in range(na if full else na + 1):
        a = a0 + (a1 - a0) * ia / na
        col = []
        for ir, r in enumerate(rs):
            rr = r
            if jag is not None and ir == jag[0]:
                rr = r + jag[1] * (0.6 * math.sin(a * 37 + n) + 0.4 * math.sin(a * 91))
            if r <= R_TOP + 1e-9:
                col.append(Vector((rr * math.cos(a), rr * math.sin(a), RIM_Z + 0.0006)))
        if skirt:
            for rr2, zz in ((RO - 0.0008, RIM_Z + 0.0005), (RO + 0.0028, RIM_Z - 0.0012)):
                col.append(Vector((rr2 * math.cos(a), rr2 * math.sin(a), zz)))
            for s_ in (0.15, 0.35, 0.6, 1.0):
                col.append(skirt_pt(a, s_))
        grid.append([bm.verts.new(p) for p in col])
    nc = len(grid)
    for ia in range(nc if full else nc - 1):
        c0, c1 = grid[ia], grid[(ia + 1) % nc]
        for j in range(len(c0) - 1):
            bm.faces.new((c0[j], c1[j], c1[j + 1], c0[j + 1]))
    if r_in <= 1e-9 and full:
        # 中心を閉じる
        cv = bm.verts.new((0, 0, RIM_Z + 0.0006))
        for ia in range(nc):
            bm.faces.new((cv, grid[ia][0], grid[(ia + 1) % nc][0]))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    mat_set(o, mat_tissue)
    so = o.modifiers.new("Thick", "SOLIDIFY")
    so.thickness = max(0.00025, n * plan.SHEET_T)
    so.offset = 1.0
    o.shape_key_add(name="Basis")
    sk = o.shape_key_add(name="Dimple")
    for v, bv in zip(sk.data, me.vertices):
        r = math.hypot(bv.co.x, bv.co.y)
        if bv.co.z > RIM_Z + 0.0003 and r < JR:
            v.co.z = bv.co.z - DREF * prof_dimple(r)
    return o, sk


DREF = 0.05


def rings_from(r_in, r_out, k):
    return [r_in + (r_out - r_in) * (j / k) ** 1.4 for j in range(k + 1)]


ball = None
STAGE_OBJS = []
for i, s in enumerate(plan.STAGES):
    n = s["n"]
    t0, t1 = s["t0"], plan.t_end(i)
    tears = plan.t_tear(i) is not None
    if tears:
        ann, ask = membrane(f"Tissue{i}", n, R_HOLE, rings_r=rings_from(R_HOLE, R_TOP, 14), jag=(0, 0.0025))
        petals = []
        for k in range(NPET):
            a0 = 2 * math.pi * k / NPET + rnd.uniform(-0.12, 0.12) + 0.3 * i
            a1 = 2 * math.pi * (k + 1) / NPET + rnd.uniform(-0.12, 0.12) + 0.3 * i
            po, psk = membrane(f"Petal{i}_{k}", n, 0.0, a0, a1, seg_a=96,
                               rings_r=[0.0005, 0.004, 0.009, 0.015, 0.021, 0.026, R_HOLE], skirt=False, jag=(6, 0.0025))
            am = (a0 + a1) / 2
            hinge = bpy.data.objects.new(f"PetalHinge{i}_{k}", None)
            sc.collection.objects.link(hinge)
            hinge.location = (R_HOLE * math.cos(am), R_HOLE * math.sin(am), RIM_Z)
            hinge.rotation_mode = "QUATERNION"
            po.parent = hinge
            po.location = -hinge.location
            petals.append((hinge, po, psk, am, rnd.uniform(0.85, 1.15)))
        intact, isk = membrane(f"TissueIntact{i}", n, 0.0, rings_r=rings_from(0.0015, R_TOP, 22))
        ttr = plan.t_tear(i)
        show_between(intact, t0, ttr)
        show_between(ann, ttr, t1)
        for hinge, po, psk, am, sp in petals:
            show_between(po, ttr, t1)
        STAGE_OBJS.append((ann, ask, petals, isk))
    else:
        ann, ask = membrane(f"Tissue{i}", n, 0.0, rings_r=rings_from(0.0015, R_TOP, 22))
        show_between(ann, t0, t1)
        STAGE_OBJS.append((ann, ask, [], None))

# ---------------------------------------------------------------- 鉄球
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=BR, location=(0, 0, 2))
ball = bpy.context.object
ball.name = "Ball"
ball.data.shade_smooth()
mat_set(ball, mat_steel)
ball.rotation_mode = "XYZ"

# ---------------------------------------------------------------- 毎フレームのキー
for f in range(1, NFR + 1):
    tv = tv_of(f)
    i = plan.stage_at(tv)
    zb, mem = plan.at(i, tv)
    jit = 0.0
    ball.location = (0.0, 0.0, zb + BR)
    ball.rotation_euler = (0.3 * i, 0.2, 0.5 * i)
    ball.keyframe_insert("location", frame=f)
    ball.keyframe_insert("rotation_euler", frame=f)
    ann, ask, petals, isk = STAGE_OBJS[i]
    tt = plan.t_tear(i)
    if tt is None or tv < tt:
        val = mem / DREF
    else:
        # 破れたら膜は戻り、少し揺れる
        u = (tv - tt) * plan.slowmo(tv)
        u = plan.u_of(i, tv) - plan.u_of(i, tt)
        d_t = plan.sim(i)[1][2]
        val = (d_t / DREF) * (0.35 * math.exp(-u * 18) * math.cos(u * 60) + 0.08 * math.exp(-u * 4))
    ask.value = val
    ask.keyframe_insert("value", frame=f)
    if isk is not None:
        isk.value = val
        isk.keyframe_insert("value", frame=f)
    for hinge, po, psk, am, sp in petals:
        if tt is None or tv < tt:
            psk.value = val
            hinge.rotation_quaternion = Quaternion()
            hinge.location = (R_HOLE * math.cos(am), R_HOLE * math.sin(am), RIM_Z + 0.0006)
        else:
            u = plan.u_of(i, tv) - plan.u_of(i, tt)
            d_t = plan.sim(i)[1][2]
            psk.value = (d_t / DREF) * math.exp(-u * 30)
            # 花びらは外周を軸に下へ折れる（ひらひら）
            ang = (1.75 * sp) * (1 - math.exp(-u * 22)) + 0.12 * math.exp(-u * 5) * math.sin(u * 35 * sp)
            axis = Vector((-math.sin(am), math.cos(am), 0))
            hinge.rotation_quaternion = Quaternion(axis, -ang)
            # 穴の縁も戻るので、軸の高さは膜の縁に合わせる
            hz = RIM_Z + 0.0006 - val * DREF * prof_dimple(R_HOLE)
            hinge.location = (R_HOLE * math.cos(am), R_HOLE * math.sin(am), hz)
        psk.keyframe_insert("value", frame=f)
        hinge.keyframe_insert("rotation_quaternion", frame=f)
        hinge.keyframe_insert("location", frame=f)


def fcurves_of(o):
    act = o.animation_data.action
    if hasattr(act, "fcurves"):
        return act.fcurves
    from bpy_extras import anim_utils
    return anim_utils.action_get_channelbag_for_slot(act, o.animation_data.action_slot).fcurves


def all_anim():
    for o in bpy.data.objects:
        if o.animation_data and o.animation_data.action:
            yield o
    for me in bpy.data.shape_keys:
        if me.animation_data and me.animation_data.action:
            yield me


for o in all_anim():
    try:
        fcs = fcurves_of(o)
    except Exception:
        continue
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT" if fc.data_path.startswith("hide") else "LINEAR"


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


def polar(az, r, z, c=(0, 0)):
    return Vector((c[0] + math.cos(math.radians(az)) * r, c[1] + math.sin(math.radians(az)) * r, z))


HITS = [plan.t_contact(i) for i in range(len(plan.STAGES))] + [plan.t_bottom(i) for i in range(len(plan.STAGES))]


def shake(tv, amp=0.0025):
    out = Vector((0, 0, 0))
    for t_ in HITS:
        if t_ is None:
            continue
        u = tv - t_
        if 0 <= u < 0.4:
            out += Vector((0, 0, 1)) * amp * math.exp(-u * 12) * math.sin(u * 70)
    return out


CEN = Vector((0.0, 0.0, RIM_Z - 0.035))


def mk(az, r, dz, tgt_dz=0.0, lens=40, tv=0.0):
    loc = polar(az, r, CEN.z + dz, c=(CEN.x, CEN.y))
    tgt = CEN + Vector((0, 0, tgt_dz))
    return dict(loc=loc + handheld(tv, 0.0012) + shake(tv), target=tgt, lens=lens,
                focus=(Vector((0, 0, RIM_Z - 0.02)) - loc).length, fstop=8.0)


def cam_A(tv, u):
    return mk(lerp(-100, -96, u), 0.50, 0.17, 0.0, 40, tv)


def cam_A2(tv, u):
    return mk(lerp(-80, -84, u), 0.48, 0.15, 0.0, 40, tv)


def cam_B(tv, u):
    return mk(lerp(-104, -100, u), 0.46, 0.12, 0.0, 40, tv)


def cam_C(tv, u):
    e = smooth(u)
    return mk(lerp(-78, -86, e), lerp(0.48, 0.40, e), lerp(0.16, 0.13, e), 0.0, 40, tv)


def cam_D(tv, u):
    e = smooth(u)
    return mk(lerp(-96, -90, e), lerp(0.50, 0.40, e), lerp(0.18, 0.16, e), 0.005, 40, tv)


CAMS = {"A": cam_A, "A2": cam_A2, "B": cam_B, "C": cam_C, "D": cam_D}

for sid, s0, s1 in plan.SHOTS:
    cd = bpy.data.cameras.new(f"Cam_{sid}")
    cd.sensor_fit = "AUTO"
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_blades = 7
    cd.clip_start = 0.005
    cd.clip_end = 100
    cam = bpy.data.objects.new(f"Cam_{sid}", cd)
    sc.collection.objects.link(cam)
    f0 = int(round(s0 * FPS)) + 1
    f1 = min(NFR, int(round(s1 * FPS)))
    for f in range(f0, f1 + 1):
        tv = tv_of(f)
        u = (f - f0) / max(1, f1 - f0)
        c = CAMS[sid](tv, u)
        look(cam, c["loc"], c["target"], c.get("roll", 0.0))
        cd.lens = c["lens"]
        cd.dof.focus_distance = c["focus"]
        cd.dof.aperture_fstop = c["fstop"]
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cd.keyframe_insert("lens", frame=f)
        cd.dof.keyframe_insert("focus_distance", frame=f)
        cd.dof.keyframe_insert("aperture_fstop", frame=f)
    m = sc.timeline_markers.new(sid, frame=f0)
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

# 窓の外のローポリの木は見せない（v2）
for ob in bpy.data.objects:
    if ob.name.startswith("Tree"):
        ob.hide_render = True
        ob.hide_viewport = True
out = ROOT / "data" / ("tissue_preview.blend" if PREVIEW else "tissue.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
