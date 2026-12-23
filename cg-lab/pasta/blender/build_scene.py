"""「パスタ何本で1kgのおもりを支えられる？」の Blender シーンを組み立てて data/pasta.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

本の山の間にパスタを渡して1kgのおもりを落とす（無声版）。plan.py の時刻を毎フレームのキーにする。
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

rnd = random.Random(71)
HALF = plan.HALF
TOP_Z = plan.TOP_Z
G = plan.G


def tv_of(f):
    return (f - 1) / FPS


def frame_of(t):
    return int(round(t * FPS)) + 1


def cyl(name, r, depth, loc, mat, verts=48, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.shade_smooth()
    mat_set(o, mat)
    return o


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
def page_material():
    m, nd, ln = new_mat("Pages")
    b = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord")
    wv = nd.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 900.0
    wv.inputs["Distortion"].default_value = 2.0
    ln.new(tc.outputs["Object"], wv.inputs["Vector"])
    b.inputs["Base Color"].default_value = (0.86, 0.83, 0.74, 1)
    b.inputs["Roughness"].default_value = 0.85
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.15
    ln.new(wv.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def pasta_material():
    m, nd, ln = new_mat("Pasta")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.92, 0.74, 0.36, 1)
    b.inputs["Roughness"].default_value = 0.32
    for k in ("Subsurface Weight", "Subsurface"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.25
            break
    if "Subsurface Radius" in b.inputs:
        b.inputs["Subsurface Radius"].default_value = (0.002, 0.0012, 0.0005)
    if "Subsurface Scale" in b.inputs:
        b.inputs["Subsurface Scale"].default_value = 0.002
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 900.0
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.05
    ln.new(nz.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


mat_pages = page_material()
mat_pasta = pasta_material()
mat_brass = metal_material("Brass", (0.92, 0.70, 0.38), 0.2)
mat_stamp = paint_material("Stamp", (0.05, 0.04, 0.03), 0.5)
COVERS = [paint_material(f"Cover{i}", c, 0.45, coat=0.25) for i, c in enumerate(
    [(0.05, 0.18, 0.32), (0.45, 0.07, 0.06), (0.12, 0.30, 0.16), (0.75, 0.62, 0.35), (0.18, 0.18, 0.2), (0.55, 0.32, 0.12)])]

# ---------------------------------------------------------------- 本の山（内側の角が x=±HALF にそろう）
def book(cx, z0, w, d, t, mat, yaw=0.0):
    e = bpy.data.objects.new("Book", None)
    sc.collection.objects.link(e)
    for o in (box("CoverB", (w, d, 0.003), (0, 0, -t / 2 + 0.0015), mat, bevel=0.0012),
              box("CoverT", (w, d, 0.003), (0, 0, t / 2 - 0.0015), mat, bevel=0.0012),
              box("Spine", (0.004, d, t), (-w / 2 + 0.002, 0, 0), mat, bevel=0.0015),
              box("Pages", (w - 0.008, d - 0.008, t - 0.006), (0.002, 0, 0), mat_pages, bevel=0.001)):
        o.parent = e
    e.location = (cx, 0, z0 + t / 2)
    e.rotation_euler = (0, 0, yaw)
    return e


for side in (-1, 1):
    z = TABLE_Z
    ths = [0.042, 0.036, 0.04, 0.034]
    for k, t in enumerate(ths):
        w = 0.15 + rnd.uniform(-0.01, 0.012)
        d = 0.21 + rnd.uniform(-0.02, 0.02)
        inner = HALF + (0.0 if k == len(ths) - 1 else rnd.uniform(-0.004, 0.006))
        cx = side * (inner + w / 2)
        b_ = book(cx, z, w, d, t, COVERS[(k * 2 + (side > 0)) % len(COVERS)], yaw=(0 if k == len(ths) - 1 else rnd.uniform(-0.04, 0.04)))
        if side < 0:
            b_.rotation_euler.z += math.pi  # 背表紙を外側へ
        z += t
assert abs(z - TOP_Z) < 1e-6, z

# ---------------------------------------------------------------- パスタ（段ごとに左右2つのメッシュ）
SAG_REF = 0.01


def strand_mesh(name, n, side, breaks, seg=44, ring=8):
    """side=-1: 左半分（x=-L/2..折れ目）、+1: 右半分。ピボット（x=side*HALF, z=TOP_Z）基準の座標で作る"""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rr = plan.PASTA_D / 2
    for j in range(n):
        yj = (j - (n - 1) / 2) * plan.PITCH + rnd.uniform(-0.0001, 0.0001)
        bx = breaks[j]
        xa, xb = (-plan.PASTA_L / 2, bx) if side < 0 else (bx, plan.PASTA_L / 2)
        xa += rnd.uniform(-0.003, 0.003) if side < 0 else 0
        xb += rnd.uniform(-0.003, 0.003) if side > 0 else 0
        rings = []
        for s_ in range(seg + 1):
            x = xa + (xb - xa) * s_ / seg
            vs = []
            for k in range(ring):
                a = 2 * math.pi * k / ring
                vs.append(bm.verts.new((x - side * HALF, yj + rr * math.cos(a), rr + rr * math.sin(a))))
            rings.append(vs)
        for s_ in range(seg):
            for k in range(ring):
                bm.faces.new((rings[s_][k], rings[s_][(k + 1) % ring], rings[s_ + 1][(k + 1) % ring], rings[s_ + 1][k]))
        for vs in (rings[0], rings[-1]):
            bm.faces.new(vs if vs is rings[-1] else list(reversed(vs)))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    mat_set(o, mat_pasta)
    o.shape_key_add(name="Basis")
    sk = o.shape_key_add(name="Sag")
    for v, bv in zip(sk.data, me.vertices):
        xw = bv.co.x + side * HALF
        v.co.z = bv.co.z - SAG_REF * plan.shape(xw)
    return o, sk


def pivot(name, side):
    e = bpy.data.objects.new(name, None)
    sc.collection.objects.link(e)
    e.location = (side * HALF, 0, TOP_Z)
    e.rotation_mode = "QUATERNION"
    return e


def ease_in(u):
    u = clamp(u)
    return u * u


STAGE_OBJS = []
for i, s in enumerate(plan.STAGES):
    n = s["n"]
    breaks = [rnd.uniform(-0.006, 0.006) for _ in range(n)]
    halves = []
    for side in (-1, 1):
        pv = pivot(f"Pivot{i}{side}", side)
        o, sk = strand_mesh(f"Pasta{i}_{'L' if side < 0 else 'R'}", n, side, breaks)
        o.parent = pv
        halves.append((pv, o, sk, side))
    frags = []
    if s["hold"] is not None:
        for k in range(1 if n == 1 else min(6, 2 + n // 4)):
            ln_ = rnd.uniform(0.006, 0.02)
            fo = cyl(f"Frag{i}_{k}", plan.PASTA_D / 2, ln_, (0, 0, 0), mat_pasta, verts=8, rot=(0, math.pi / 2, 0))
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
            fo.rotation_mode = "XYZ"
            frags.append((fo, ln_))
    STAGE_OBJS.append((halves, frags))
    t0, t1 = s["t0"], plan.t_end(i)
    for pv, o, sk, side in halves:
        show_between(o, t0, t1)
    for fo, _ in frags:
        show_between(fo, t0, t1)

# ---------------------------------------------------------------- 1kg のおもり（底が原点）
weight = bpy.data.objects.new("Weight", None)
sc.collection.objects.link(weight)
WR, WH = plan.W_R, plan.W_H
parts = [cyl("WBody", WR, 0.046, (0, 0, 0.023), mat_brass, verts=96),
         cyl("WNeck", 0.011, 0.01, (0, 0, 0.051), mat_brass, verts=48)]
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.017, location=(0, 0, 0.063))
kn = bpy.context.object
kn.name = "WKnob"
kn.scale = (1, 1, 0.62)
kn.data.shade_smooth()
mat_set(kn, mat_brass)
parts.append(kn)
for p in parts[:2]:
    bv = p.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.0015
    bv.segments = 3
    bv.limit_method = "ANGLE"
txt = bpy.data.curves.new("WText", "FONT")
txt.body = "1kg"
txt.size = 0.017
txt.extrude = 0.0003
txt.align_x = "CENTER"
txt.align_y = "CENTER"
to = bpy.data.objects.new("WText", txt)
sc.collection.objects.link(to)
mat_set(to, mat_stamp)
to.location = (0, -WR - 0.0001, 0.025)
to.rotation_euler = (math.pi / 2, 0, 0)
parts.append(to)
for p in parts:
    p.parent = weight

# ---------------------------------------------------------------- 毎フレームのキー
IDENT = Quaternion()


def fall_pose(pv0, q0, side, k, i):
    """折れた半分の最終姿勢（机の上に寝る）"""
    yy = (0.058 if side < 0 else -0.06) + 0.004 * (i % 2)
    yaw = side * (0.18 + 0.05 * i)
    loc = Vector((side * 0.072, yy, TABLE_Z + 0.0002))
    q = Quaternion((0, 0, 1), yaw)
    return loc, q


for f in range(1, NFR + 1):
    tv = tv_of(f)
    i = plan.stage_at(tv)
    s = plan.STAGES[i]
    # おもり
    wz = plan.weight_z(i, tv)
    weight.location = (0, 0, wz)
    tb = plan.t_break(i)
    tilt = 0.0
    if tb is not None and tv >= tb:
        tilt = 0.06 * math.sin(min(1, (tv - tb) / 0.12) * math.pi / 2) * (1 if i % 2 else -1)
        tt_ = plan.weight_land_table(i)
        if tv > tt_:
            tilt *= max(0.0, 1 - (tv - tt_) / 0.15)
    weight.rotation_euler = (tilt * 0.5, tilt, 0)
    weight.keyframe_insert("location", frame=f)
    weight.keyframe_insert("rotation_euler", frame=f)
    # パスタ
    for j, (halves, frags) in enumerate(STAGE_OBJS):
        if j != i:
            continue
        sg = plan.sag(i, tv if (tb is None or tv < tb) else tb)
        for pv, o, sk, side in halves:
            sk.value = sg / SAG_REF if (tb is None or tv < tb) else sg / SAG_REF * math.exp(-(tv - tb) * 40)
            sk.keyframe_insert("value", frame=f)
            base = Vector((side * HALF, 0, TOP_Z))
            if tb is None or tv < tb:
                pv.location = base
                pv.rotation_quaternion = IDENT
            else:
                u = tv - tb
                d1 = 0.12
                phi1 = 1.15
                if u < d1:
                    phi = phi1 * ease_in(u / d1)
                    pv.location = base
                    pv.rotation_quaternion = Quaternion((0, 1, 0), side * -phi) if side > 0 else Quaternion((0, 1, 0), phi)
                else:
                    q1 = Quaternion((0, 1, 0), -phi1) if side > 0 else Quaternion((0, 1, 0), phi1)
                    # ピボット位置で回った姿勢 → 机の上に寝た姿勢へ（落下は加速）
                    lf, qf = fall_pose(base, q1, side, 0, i)
                    # 半分の中心が寝る位置に来るように、ピボットの最終位置を計算
                    u2 = (u - d1) / 0.2
                    e = ease_in(u2)
                    if u2 >= 1:
                        bounce = 0.004 * math.exp(-(u - d1 - 0.2) * 25) * abs(math.sin((u - d1 - 0.2) * 40))
                    else:
                        bounce = 0.0
                    pv.location = base.lerp(lf, e) + Vector((0, 0, bounce))
                    pv.rotation_quaternion = q1.slerp(qf, smooth(u2))
            pv.keyframe_insert("location", frame=f)
            pv.keyframe_insert("rotation_quaternion", frame=f)
        for k, (fo, ln_) in enumerate(frags):
            if tb is None:
                continue
            u = max(0.0, tv - tb)
            r2 = random.Random(i * 31 + k)
            vx = r2.uniform(-0.5, 0.5)
            vy = r2.uniform(-0.45, 0.25)
            vz = r2.uniform(0.25, 0.9)
            p0 = Vector((r2.uniform(-0.006, 0.006), r2.uniform(-0.01, 0.01), TOP_Z - plan.sag(i, tb) + 0.001))
            tland = (vz + math.sqrt(vz * vz + 2 * G * (p0.z - TABLE_Z - 0.0009))) / G
            uu = min(u, tland)
            p = p0 + Vector((vx * uu, vy * uu, vz * uu - 0.5 * G * uu * uu))
            spin = r2.uniform(-25, 25)
            fo.location = p
            fo.rotation_euler = (0 if u >= tland else spin * uu * 0.3, 0, r2.uniform(0, 3) + spin * uu)
            if u < 0.0001:
                fo.location = Vector((0, 0, TOP_Z - 0.02))
                fo.scale = (0.001, 0.001, 0.001)
            else:
                fo.scale = (1, 1, 1)
            fo.keyframe_insert("location", frame=f)
            fo.keyframe_insert("rotation_euler", frame=f)
            fo.keyframe_insert("scale", frame=f)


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


def shake(tv, ts, amp=0.003):
    out = Vector((0, 0, 0))
    for t_ in ts:
        if t_ is None:
            continue
        u = tv - t_
        if 0 <= u < 0.4:
            out += Vector((0, 0, 1)) * amp * math.exp(-u * 12) * math.sin(u * 70)
    return out


HITS = [plan.weight_land_table(i) for i in range(len(plan.STAGES))] + [plan.t_land(i) for i in range(len(plan.STAGES))]
CEN = Vector((0.0, 0.0, TOP_Z - 0.035))


def mk(az, r, dz, tgt_dz=0.0, lens=40, tv=0.0):
    loc = polar(az, r, CEN.z + dz, c=(CEN.x, CEN.y))
    tgt = CEN + Vector((0, 0, tgt_dz))
    return dict(loc=loc + handheld(tv, 0.0012) + shake(tv, HITS), target=tgt, lens=lens,
                focus=(Vector((0, 0, TOP_Z)) - loc).length, fstop=9.0)


def cam_A(tv, u):
    return mk(lerp(-100, -97, u), 0.53, 0.13, 0.02, 38, tv)


def cam_A2(tv, u):
    return mk(lerp(-82, -86, u), 0.50, 0.12, 0.02, 38, tv)


def cam_B(tv, u):
    return mk(lerp(-105, -101, u), 0.47, 0.07, 0.015, 38, tv)


def cam_C(tv, u):
    e = smooth(u)
    return mk(lerp(-78, -86, e), lerp(0.50, 0.37, e), lerp(0.09, 0.05, e), 0.015, 38, tv)


def cam_D(tv, u):
    e = smooth(u)
    return mk(lerp(-96, -90, e), lerp(0.56, 0.42, e), lerp(0.13, 0.08, e), 0.02, 38, tv)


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
out = ROOT / "data" / ("pasta_preview.blend" if PREVIEW else "pasta.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
