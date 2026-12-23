"""「本1冊を引っぱるのに、10円玉は何枚いる？」の Blender シーンを組み立てて data/coins.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

机の上の本に糸をつけ、机のはしの滑車ごしにカップをつるし、10円玉を1枚ずつ入れる。後半は同じ本を車輪つきの台にのせる。plan.py の時刻を毎フレームのキーにする。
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


BOOK = plan.BOOK
BW, BD, BT = BOOK
rnd = random.Random(70)


def tv_of(f):
    return (f - 1) / FPS


def cyl(name, r, depth, loc, mat, verts=48, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.shade_smooth()
    mat_set(o, mat)
    return o


def parent_keep(child, par):
    bpy.context.view_layer.update()
    child.parent = par
    child.matrix_parent_inverse = par.matrix_world.inverted()


def key_hide(o, f, hidden):
    o.hide_render = hidden
    o.keyframe_insert("hide_render", frame=f)


# ---------------------------------------------------------------- マテリアル
mat_pages = page_material()
mat_cover = paint_material("Cover", (0.05, 0.18, 0.32), 0.45, coat=0.25)
mat_gold = metal_material("Gold", (0.85, 0.62, 0.25), 0.3)
mat_thread = paint_material("Thread", (0.92, 0.90, 0.85), 0.9)
mat_paper = paint_material("CupPaper", (0.93, 0.92, 0.89), 0.55)
mat_band = paint_material("CupBand", (0.80, 0.16, 0.12), 0.5)
mat_steel = metal_material("Steel", (0.75, 0.75, 0.76), 0.25)
mat_plastic = paint_material("Pulley", (0.08, 0.08, 0.09), 0.35, coat=0.3)
mat_cart = oak_material("CartBirch", 2.2, 0.45, 1.25, hue=0.5, rough=(0.35, 0.6), rot=90.0, fine=1600.0)
mat_wheel = paint_material("Wheel", (0.55, 0.12, 0.06), 0.4, coat=0.5)
mat_tape = paint_material("Tape", (0.85, 0.82, 0.70), 0.6)


def copper_material():
    m, nd, ln = new_mat("Copper")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.93, 0.52, 0.32, 1)
    b.inputs["Metallic"].default_value = 1.0
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 300.0
    nz.inputs["Detail"].default_value = 6.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    rr = nd.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.12
    rr.inputs["To Max"].default_value = 0.3
    ln.new(nz.outputs["Fac"], rr.inputs["Value"])
    ln.new(rr.outputs["Result"], b.inputs["Roughness"])
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.2
    ln.new(nz.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


mat_copper = copper_material()

# ---------------------------------------------------------------- 本（背表紙が手前）
book = bpy.data.objects.new("Book", None)
sc.collection.objects.link(book)
for o in (box("CoverB", (BW, BD, 0.003), (0, 0, -BT / 2 + 0.0015), mat_cover, bevel=0.0012),
          box("CoverT", (BW, BD, 0.003), (0, 0, BT / 2 - 0.0015), mat_cover, bevel=0.0012),
          box("Spine", (BW, 0.004, BT), (0, -BD / 2 + 0.002, 0), mat_cover, bevel=0.0015),
          box("Pages", (BW - 0.008, BD - 0.008, BT - 0.006), (0.0, 0.002, 0), mat_pages, bevel=0.001),
          box("Band", (0.05, 0.0045, BT * 0.6), (-BW / 2 + 0.045, -BD / 2 + 0.0018, 0), mat_gold),
          box("Tape", (0.012, 0.03, 0.02), (BW / 2 + 0.0005, 0, plan.STR_Z - TABLE_Z - BT / 2), mat_tape, bevel=0.001)):
    o.parent = book

# ---------------------------------------------------------------- 車輪つきの台（後半だけ）
cart = bpy.data.objects.new("Cart", None)
sc.collection.objects.link(cart)
WR = 0.0115
cart_parts = [box("Deck", (0.24, 0.16, 0.012), (0, 0, plan.CART_H - 0.006), mat_cart, bevel=0.002),
              box("Eye", (0.006, 0.01, 0.008), (0.123, 0, plan.STR_Z - TABLE_Z), mat_steel, bevel=0.001)]
wheels = []
for wx in (-0.085, 0.085):
    cart_parts.append(cyl("Axle", 0.0018, 0.2, (wx, 0, WR), mat_steel, 16, rot=(math.pi / 2, 0, 0)))
    for wy in (-0.091, 0.091):
        w = cyl("Wheel", WR, 0.009, (wx, wy, WR), mat_wheel, 48, rot=(math.pi / 2, 0, 0))
        hub = cyl("Hub", 0.004, 0.0095, (wx, wy, WR), mat_steel, 24, rot=(math.pi / 2, 0, 0))
        hub.parent = w
        hub.matrix_parent_inverse = w.matrix_world.inverted()
        cart_parts.append(w)
        wheels.append((w, (wx, wy)))
for o in cart_parts:
    o.parent = cart
for w, (wx, wy) in wheels:
    w.location = (wx, wy, WR)
    w.rotation_mode = "XYZ"

# ---------------------------------------------------------------- 滑車（机のはしに留める）
cl = box("Clamp", (0.03, 0.03, 0.05), (plan.EDGE_X - 0.002, 0, TABLE_Z - 0.02), mat_steel, bevel=0.002)
box("ClampArm", (0.024, 0.006, 0.022), (plan.PULLEY_X - 0.006, -0.012, plan.PULLEY_Z + 0.001), mat_steel, bevel=0.001)
box("ClampArm", (0.024, 0.006, 0.022), (plan.PULLEY_X - 0.006, 0.012, plan.PULLEY_Z + 0.001), mat_steel, bevel=0.001)
pulley = cyl("PulleyWheel", plan.PULLEY_R, 0.012, (plan.PULLEY_X, 0, plan.PULLEY_Z), mat_plastic, 64, rot=(math.pi / 2, 0, 0))
pulley.rotation_mode = "XYZ"
for k in range(3):
    sp_ = box("Spoke", (0.022, 0.0125, 0.003), (plan.PULLEY_X, 0, plan.PULLEY_Z), mat_steel)
    sp_.rotation_euler = (0, k * math.pi / 3, 0)
    parent_keep(sp_, pulley)
cyl("PulleyPin", 0.002, 0.03, (plan.PULLEY_X, 0, plan.PULLEY_Z), mat_steel, 16, rot=(math.pi / 2, 0, 0))

# ---------------------------------------------------------------- 紙コップ（糸でつるす）
cuprig = bpy.data.objects.new("CupRig", None)
sc.collection.objects.link(cuprig)
CX = plan.HANG_X
Z0 = plan.CUP_Z0
bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=plan.CUP_R0, radius2=plan.CUP_R1, depth=plan.CUP_H,
                                location=(0, 0, plan.CUP_H / 2), end_fill_type="NGON")
cup = bpy.context.object
cup.name = "Cup"
bm = bmesh.new(); bm.from_mesh(cup.data)
top = [f for f in bm.faces if f.calc_center_median().z > plan.CUP_H * 0.49]
bmesh.ops.delete(bm, geom=top, context="FACES_ONLY")
bm.to_mesh(cup.data); bm.free()
cup.modifiers.new("solid", "SOLIDIFY").thickness = 0.0007
cup.data.shade_smooth()
mat_set(cup, mat_paper)
bpy.ops.mesh.primitive_torus_add(major_radius=plan.CUP_R1 - 0.0003, minor_radius=0.0013, location=(0, 0, plan.CUP_H))
rim = bpy.context.object
mat_set(rim, mat_paper)
bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=plan.CUP_R0 + (plan.CUP_R1 - plan.CUP_R0) * 0.35 + 0.0004,
                                radius2=plan.CUP_R0 + (plan.CUP_R1 - plan.CUP_R0) * 0.65 + 0.0004, depth=plan.CUP_H * 0.3,
                                location=(0, 0, plan.CUP_H * 0.5), end_fill_type="NOTHING")
band = bpy.context.object
band.data.shade_smooth()
mat_set(band, mat_band)
HB = plan.HB   # つり手の頂点（ふちの上）
hangers = []
for sx in (-1, 1):
    a = Vector((sx * (plan.CUP_R1 - 0.001), 0, plan.CUP_H - 0.006)); b = Vector((0, 0, plan.CUP_H + HB))
    d = b - a
    h = cyl("Hanger", 0.0006, d.length, (a + b) / 2, mat_thread, 8)
    h.rotation_mode = "QUATERNION"
    h.rotation_quaternion = d.to_track_quat("Z", "Y")
    hangers.append(h)
for o in [cup, rim, band] + hangers:
    o.parent = cuprig
cuprig.location = (CX, 0, Z0)

# カップの下の木箱（カップが着地する）
CRW = 0.16
crate_m = oak_material("CrateWood", 1.8, 0.5, 1.0, hue=0.5, rough=(0.4, 0.7), rot=0.0, fine=1400.0)
box("Crate", (CRW, CRW, plan.CRATE_Z), (CX + 0.01, 0, plan.CRATE_Z / 2), crate_m, bevel=0.003)

# 中の10円玉: 1枚ずつ置いておき、入った時刻から見せる
COIN_R, COIN_T = 0.0118, 0.0015
INNER0 = 0.0012
PER = 0.00042   # 1枚ふえるとかさが増える高さ


def cup_r_at(z):
    return plan.CUP_R0 + (plan.CUP_R1 - plan.CUP_R0) * z / plan.CUP_H - 0.0012


pile = {}
for part, lst in ((1, plan.COIN1), (2, plan.COIN2)):
    for i, a in enumerate(lst):
        z = INNER0 + COIN_T / 2 + i * PER + (0.0006 if i < 4 else 0)
        rmax = max(0.0, cup_r_at(z) - COIN_R * 0.95)
        an = rnd.uniform(0, 6.28); r = rmax * math.sqrt(rnd.uniform(0, 1))
        tilt = 0.06 if i < 4 else 0.45
        c = cyl("Coin", COIN_R, COIN_T, (0, 0, 0), mat_copper, 40)
        c.parent = cuprig
        c.rotation_mode = "XYZ"
        c.location = (math.cos(an) * r, math.sin(an) * r, z + (tilt * COIN_R * 0.5 if i >= 4 else 0))
        c.rotation_euler = (rnd.uniform(-tilt, tilt), rnd.uniform(-tilt, tilt), rnd.uniform(0, 6.28))
        fa = int(round(a * FPS)) + 1
        key_hide(c, 1, True)
        key_hide(c, fa, False)
        if part == 1:
            key_hide(c, int(round(plan.T_RESET * FPS)) + 1, True)
        pile[(part, i)] = c

# 落ちてくる10円玉（使い回し）
POOL = 6
falling = []
for k in range(POOL):
    c = cyl("FallCoin", COIN_R, COIN_T, (0, 0, 0), mat_copper, 40)
    c.rotation_mode = "XYZ"
    falling.append(c)
fall_info = {}
for part, lst in ((1, plan.COIN1), (2, plan.COIN2)):
    for i, a in enumerate(lst):
        fall_info[(part, i)] = (a, rnd.uniform(-1, 1), rnd.uniform(3, 6))

# 糸（水平部分と、たての部分）
str_h = cyl("StringH", 0.0005, 1.0, (0, 0, 0), mat_thread, 8)
str_v = cyl("StringV", 0.0005, 1.0, (0, 0, 0), mat_thread, 8)
for o in (str_h, str_v):
    o.rotation_mode = "QUATERNION"


def seg(o, a, b):
    a, b = Vector(a), Vector(b)
    d = b - a
    o.location = (a + b) / 2
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.scale = (1, 1, max(d.length, 1e-4))


# ---------------------------------------------------------------- 毎フレームのキー
for f in range(1, NFR + 1):
    tv = tv_of(f)
    part, n = plan.coins_in(tv)
    d = plan.disp(tv)
    dcup = min(d, plan.SLIDE_D)
    x = plan.BOOK_X0 + d
    if part == 1:
        book.location = (x, 0, TABLE_Z + BT / 2)
        attach = Vector((x + BW / 2 + 0.001, 0, plan.STR_Z))
        cart.location = (plan.BOOK_X0, 0, TABLE_Z)
    else:
        book.location = (x, 0, TABLE_Z + plan.CART_H + BT / 2)
        cart.location = (x, 0, TABLE_Z)
        attach = Vector((x + 0.126, 0, plan.STR_Z))
    book.keyframe_insert("location", frame=f)
    cart.keyframe_insert("location", frame=f)
    for o in [cart] + cart_parts:
        key_hide(o, f, part == 1)
    for w, (wx, wy) in wheels:
        w.rotation_euler = (math.pi / 2, (d / WR if part == 2 else 0.0), 0)
        w.keyframe_insert("rotation_euler", frame=f)
    pulley.rotation_euler = (math.pi / 2, d / plan.PULLEY_R, 0)
    pulley.keyframe_insert("rotation_euler", frame=f)
    # カップ（床に着いたら止まる。少し揺れる）
    sway = 0.0
    if part == 1 and tv > plan.T_SLIDE:
        sway = 0.04 * math.sin((tv - plan.T_SLIDE) * 9) * math.exp(-(tv - plan.T_SLIDE) * 2.5)
    cz = Z0 - dcup
    cuprig.location = (CX, 0, cz)
    cuprig.rotation_euler = (0, sway if dcup < plan.SLIDE_D - 1e-4 else 0, 0)
    cuprig.keyframe_insert("location", frame=f)
    cuprig.keyframe_insert("rotation_euler", frame=f)
    # 糸
    ptop = Vector((plan.PULLEY_X, 0, plan.PULLEY_Z + plan.PULLEY_R))
    seg(str_h, attach, ptop)
    seg(str_v, (plan.HANG_X, 0, plan.PULLEY_Z), (CX, 0, cz + plan.CUP_H + HB))
    for o in (str_h, str_v):
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_quaternion", frame=f)
        o.keyframe_insert("scale", frame=f)
    # 落ちてくる10円玉
    act = []
    for (pp, i), (a, sx, spin) in fall_info.items():
        if pp == part and a - plan.FALL <= tv < a:
            act.append((pp, i, a, sx, spin))
    for k, c in enumerate(falling):
        hit = [q for q in act if q[1] % POOL == k]
        if hit:
            pp, i, a, sx, spin = hit[0]
            u = (tv - (a - plan.FALL)) / plan.FALL
            dst = Vector((CX, 0, cz)) + Vector(pile[(pp, i)].location)
            c.location = dst + Vector((0.012 * sx * (1 - u), 0, 0.30 * (1 - u * u)))
            c.rotation_euler = (spin * u * 1.7 + 0.6, 0.6 * sx, i * 0.9)
            key_hide(c, f, False)
        else:
            c.location = (CX, 0, cz + 0.4)
            key_hide(c, f, True)
        c.keyframe_insert("location", frame=f)
        c.keyframe_insert("rotation_euler", frame=f)
def fcurves_of(o):
    act = o.animation_data.action
    if hasattr(act, "fcurves"):
        return act.fcurves
    from bpy_extras import anim_utils
    return anim_utils.action_get_channelbag_for_slot(act, o.animation_data.action_slot).fcurves


for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        for fc in fcurves_of(o):
            if fc.data_path == "hide_render":
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"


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




def shake(tv, t0, amp=0.004):
    k = math.exp(-max(0, tv - t0) * 6) if tv >= t0 else 0
    return handheld(tv * 18, amp * k, seed=4.0)


CUPC = Vector((plan.HANG_X, 0, plan.CUP_Z0 + plan.CUP_H / 2))
BOOKC = Vector((plan.BOOK_X0, 0, TABLE_Z + 0.02))


def cam_A(tv, u):
    e = smooth(u)
    loc = polar(lerp(-38, -33, e), lerp(0.82, 0.74, e), 0.88, c=(0.66, 0))
    tgt = Vector((0.66, 0, 0.64))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=30, focus=(BOOKC - loc).length, fstop=5.6)


def cam_B(tv, u):
    e = smoother(clamp((u - 0.2) / 0.7))
    loc = vlerp(polar(-70, 0.42, TABLE_Z + 0.10, c=(0.56, 0)), polar(-40, 0.5, 0.64, c=(0.86, 0)), e)
    tgt = vlerp(BOOKC + Vector((0.08, 0, 0)), CUPC + Vector((-0.01, 0, 0.05)), e)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=35, focus=(tgt - loc).length, fstop=4.0)


def cam_C(tv, u):
    e = smooth(u)
    top = plan.CUP_Z0 + plan.CUP_H
    loc = vlerp((plan.HANG_X + 0.06, -0.08, top + 0.23), (plan.HANG_X + 0.045, -0.065, top + 0.19), e)
    tgt = CUPC + Vector((0, 0, -0.025))
    return dict(loc=loc + handheld(tv, 0.0012), target=tgt, lens=40, focus=(tgt - loc).length, fstop=4.0)


def cam_C2(tv, u):
    e = smooth(u)
    loc = polar(lerp(-64, -54, e), lerp(0.80, 0.72, e), 0.92, c=(0.66, 0))
    tgt = Vector((0.66, 0, 0.64))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=30, focus=(BOOKC + Vector((0.15, 0, 0)) - loc).length, fstop=5.6)


def cam_D(tv, u):
    e = smooth(u)
    loc = polar(lerp(-48, -44, e), lerp(0.86, 0.80, e), 0.86, c=(0.68, 0))
    tgt = Vector((0.68, 0, 0.60))
    return dict(loc=loc + handheld(tv, 0.002) + shake(tv, plan.T_SLIDE + plan.SLIDE_T), target=tgt, lens=30,
                focus=(Vector((0.72, 0, 0.66)) - loc).length, fstop=6.3)


T_WIDE = plan.L["n09"][1] - 0.9


def cam_E(tv, u):
    e = smoother(clamp((tv - T_WIDE) / 1.3))
    close = polar(-74, 0.48, TABLE_Z + 0.08, c=(plan.BOOK_X0 + 0.05, 0))
    wide = polar(-46, 0.82, 0.86, c=(0.68, 0))
    loc = vlerp(close, wide, e)
    tgt = vlerp(BOOKC + Vector((0.03, 0, 0.01)), Vector((0.68, 0, 0.60)), e)
    return dict(loc=loc + handheld(tv, 0.0018), target=tgt, lens=lerp(35, 30, e), focus=lerp(0.48, 0.8, e), fstop=lerp(4.0, 6.3, e))


def cam_F(tv, u):
    e = smoother(u)
    cx = plan.BOOK_X0 + plan.disp(tv)
    wl = Vector((cx + 0.085, -0.091, TABLE_Z + 0.012))
    loc = wl + vlerp((-0.09, -0.24, 0.03), (0.07, -0.23, 0.04), e)
    tgt = wl + Vector((-0.05, 0.03, 0.014))
    return dict(loc=loc + handheld(tv, 0.001), target=tgt, lens=35, focus=(wl - loc).length, fstop=4.5)


def cam_G(tv, u):
    e = smoother(u)
    loc = vlerp(polar(-55, 0.80, 0.88, c=(0.66, 0)), polar(-50, 1.4, 1.05, c=(0.58, 0)), e)
    tgt = vlerp(Vector((0.68, 0, 0.62)), Vector((0.62, 0, 0.60)), e)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=30, focus=(tgt - loc).length, fstop=7.1)


CAMS = {"A_hook": cam_A, "B_setup": cam_B, "C_cup": cam_C, "C2_wait": cam_C2, "D_slide": cam_D, "E_cart": cam_E,
        "F_wheel": cam_F, "G_end": cam_G}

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

out = ROOT / "data" / ("coins_preview.blend" if PREVIEW else "coins.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
