"""「ビー玉を1個落とすだけで、1曲演奏できる？」の Blender シーンを組み立てて data/chime.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

らせん状に並んだ 64 枚の鉄琴のバー（位置・傾きは sim/design.py が MuJoCo で決めたもの）と、
ガラスのビー玉（動きは plan.py＝シミュレーションの再生）を、部屋の真ん中に置く。
カット割りは edit.json、カメラワークはこのファイルの cam_* 関数。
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
import score  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in ARGS


def arg(name, default):
    for a in ARGS:
        if a.startswith(f"--{name}="):
            return float(a.split("=", 1)[1])
    return default


WINDOW_W = arg("window", 420.0)
FILL_W = arg("fill", 120.0)
SUN_W = arg("sun", 6.0)
EXPOSURE = arg("exposure", 0.0)
SPP = int(arg("spp", 12))

EDIT = plan.EDIT
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
D = plan.DESIGN
MR = D["marble_r"]
BAR_W, BAR_T = D["bar_w"], D["bar_t"]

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


# ---------------------------------------------------------------- 円柱を2点の間に
def rod(name, a, b, r, mat, verts=16):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.data.shade_smooth()
    mat_set(o, mat)
    return o


def cylz(name, r, h, loc, mat, verts=48, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc)
    o = bpy.context.object
    o.name = name
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width = bevel
        m.segments = 3
        m.limit_method = "ANGLE"
        m.harden_normals = True
    o.data.shade_smooth()
    mat_set(o, mat)
    return o


# ---------------------------------------------------------------- タワーの素材
def anodized_material(name, color):
    """アルマイト（陽極酸化）したアルミ: 金属の上に色の付いた薄い酸化膜。長さ方向（X）のヘアライン"""
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.06
    tc = nd.new("ShaderNodeTexCoord")
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (6.0, 1400.0, 1400.0)
    ln.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 3.0
    ln.new(mp.outputs["Vector"], nz.inputs["Vector"])
    rr = nd.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.14
    rr.inputs["To Max"].default_value = 0.30
    ln.new(nz.outputs["Fac"], rr.inputs["Value"])
    ln.new(rr.outputs["Result"], b.inputs["Roughness"])
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.00005
    ln.new(nz.outputs["Fac"], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def brushed_brass(name="Brass", rough=0.22):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.80, 0.58, 0.27, 1)
    b.inputs["Metallic"].default_value = 1.0
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 300.0
    nz.inputs["Detail"].default_value = 2.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    rr = nd.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = rough * 0.7
    rr.inputs["To Max"].default_value = rough * 1.4
    ln.new(nz.outputs["Fac"], rr.inputs["Value"])
    ln.new(rr.outputs["Result"], b.inputs["Roughness"])
    return m


def glass_material(name):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.93, 0.98, 0.97, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.52
    b.inputs["Roughness"].default_value = 0.0
    return m


NOTE_HUE = {}


def bar_color(note):
    """音名ごとの色（D を赤にして虹色に一周）"""
    k = (score.midi_of(note) - 62) % 12
    h = k / 12 * 0.86
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h, 0.62, 0.86)
    return (r, g, b)


# ---------------------------------------------------------------- タワー
mat_brass = brushed_brass()
mat_brass_dark = brushed_brass("BrassDark", 0.32)
mat_rubber = paint_material("Rubber", (0.025, 0.025, 0.025), 0.7)
mat_engrave = metal_material("BareAluminium", (0.90, 0.91, 0.92), 0.32)
mat_walnut = oak_material("Walnut", 1.2, 0.85, 0.5, hue=0.49, rough=(0.22, 0.42), rot=90.0, fine=1400.0)

POLE_R = 0.016
POLE_TOP = 2.0
cylz("Base", 0.24, 0.035, (0, 0, 0.0175), mat_walnut, 96, bevel=0.004)
cylz("BaseCap", 0.05, 0.02, (0, 0, 0.045), mat_brass, 64, bevel=0.003)
cylz("Pole", POLE_R, POLE_TOP - 0.035, (0, 0, (POLE_TOP + 0.035) / 2), mat_brass, 64)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.026, location=(0, 0, POLE_TOP + 0.012))
fin = bpy.context.object
fin.name = "Finial"
fin.data.shade_smooth()
mat_set(fin, mat_brass)

bar_mats = {}
bars = []
for b in D["bars"]:
    note = b["note"]
    pc = note[:-1]
    if pc not in bar_mats:
        bar_mats[pc] = anodized_material(f"Bar_{pc}", bar_color(note))
    q = Quaternion(b["quat"])
    Rm = q.to_matrix()
    ctr = Vector(b["pos"])
    o = box(f"Bar_{b['i']:02d}", (b["L"], BAR_W, BAR_T), (0, 0, 0), bar_mats[pc], bevel=0.0007, segs=2)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = q
    o.location = ctr
    bars.append(o)
    ex, ez = Rm.col[0], Rm.col[2]
    # 刻印（音名）: 外側の端の近く。テキストはメッシュに変換してフォントに依存しない
    bpy.ops.object.text_add(location=(0, 0, 0))
    t = bpy.context.object
    t.data.body = pc
    t.data.size = 0.0115
    t.data.align_x = "CENTER"
    t.data.align_y = "CENTER"
    t.data.extrude = 0.00008
    bpy.ops.object.convert(target="MESH")
    t = bpy.context.object
    t.name = f"Engrave_{b['i']:02d}"
    mat_set(t, mat_engrave)
    t.parent = o
    # 文字の上が柱の方（内側）を向き、外から読める向き
    t.matrix_parent_inverse = Matrix.Identity(4)
    t.location = (b["L"] / 2 - 0.022, 0, BAR_T / 2 + 0.00002)
    t.rotation_euler = (0, 0, math.radians(90))
    # 支え: 振動の節（端から 0.224L）の下にゴムの台、そこへ柱から真鍮の腕
    ang = math.atan2(ctr.y, ctr.x)
    feet = []
    for k, sx in enumerate((-1, 1)):
        node = ctr + ex * (sx * (0.5 - 0.224) * b["L"]) - ez * (BAR_T / 2 + 0.002)
        g = cylz(f"Grommet_{b['i']:02d}_{k}", 0.0042, 0.004, node, mat_rubber, 24)
        g.rotation_mode = "QUATERNION"
        g.rotation_quaternion = q
        foot = node - ez * 0.0035
        cylz(f"Cup_{b['i']:02d}_{k}", 0.0034, 0.003, foot, mat_brass_dark, 20)
        feet.append(foot)
    # 柱から1本の腕: 内側の節の下を通って外側の節まで（バーの下に沿う）
    zp = feet[0].z - 0.004
    pa = Vector((math.cos(ang) * POLE_R, math.sin(ang) * POLE_R, zp))
    elbow = feet[0] - Vector((0, 0, 0.004))
    rod(f"Arm_{b['i']:02d}", pa, elbow, 0.0019, mat_brass_dark, 12)
    rod(f"ArmOut_{b['i']:02d}", elbow, feet[1] - ez * 0.002, 0.0017, mat_brass_dark, 12)
    rod(f"Post_{b['i']:02d}", elbow, feet[0], 0.0015, mat_brass_dark, 10)
    cylz(f"Collar_{b['i']:02d}", POLE_R + 0.003, 0.007, (0, 0, zp), mat_brass_dark, 32, bevel=0.001)

# ---------------------------------------------------------------- レール（真鍮の丸棒2本）とゲート
RAIL_R = 0.0022
RAIL_GAP = 0.0056
side = Vector(plan.AXIS.tolist())
up = Vector((0, 0, 1))
dz_rail = math.sqrt((MR + RAIL_R) ** 2 - RAIL_GAP ** 2)
rail_us = [plan.RAIL_LEN * k / 60 for k in range(61)]
rail_us[0] = 0.002
for k, sgn in enumerate((-1, 1)):
    cu = bpy.data.curves.new(f"Rail{k}", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = RAIL_R
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(rail_us) - 1)
    for j, u in enumerate(rail_us):
        p = Vector(plan.rail_point(u).tolist()) + side * (sgn * RAIL_GAP) - up * dz_rail
        sp.points[j].co = (*p, 1)
    ro = bpy.data.objects.new(f"Rail{k}", cu)
    sc.collection.objects.link(ro)
    ro.data.materials.append(mat_brass)
# 枕木と、柱からの腕
for u in (0.03, 0.11, 0.19, plan.U_REST - MR - 0.0018, plan.RAIL_LEN - 0.012):
    p = Vector(plan.rail_point(u).tolist()) - up * (dz_rail + RAIL_R + 0.002)
    dvec = Vector(plan.DIR.tolist())
    tie = box("RailTie", (0.006, 0.03, 0.004), p, mat_brass_dark, bevel=0.0006)
    tie.rotation_euler = (0, 0, math.atan2(dvec.y, dvec.x))
    if u > 0.1 and u < plan.RAIL_LEN - 0.02 or u > plan.RAIL_LEN - 0.013:
        ang = math.atan2(p.y, p.x)
        pa = Vector((math.cos(ang) * POLE_R, math.sin(ang) * POLE_R, p.z - 0.002))
        rod("RailArm", pa, p - up * 0.002, 0.003, mat_brass_dark, 16)
        cylz("RailCollar", POLE_R + 0.004, 0.01, (0, 0, p.z - 0.002), mat_brass_dark, 32, bevel=0.001)
# 出発点の止め（ゲート）: 柱から伸びた軸で、下の端を前（坂の下）へ跳ね上げる
gate_c = Vector(plan.rail_point(plan.U_REST - MR - 0.0018).tolist()) + up * (MR + 0.004)
gate = bpy.data.objects.new("Gate", None)
sc.collection.objects.link(gate)
gate.location = gate_c
gate.rotation_mode = "QUATERNION"
dvec = Vector(plan.DIR.tolist())
gate_base = dvec.to_track_quat("X", "Z")   # ローカル X = 坂の下の向き, Y = 横
gp = box("GatePlate", (0.0018, 0.017, 0.019), (0, 0, 0), mat_brass, bevel=0.0004)
gp.parent = gate
gp.location = (0, 0, -0.0095)
gpin = rod("GatePin", gate_c - side * 0.014, gate_c + side * 0.014, 0.0014, mat_brass_dark, 12)
for sgn in (-1, 1):
    rod("GatePost", gate_c + side * (sgn * 0.013) - up * (MR + 0.004 + dz_rail + RAIL_R),
        gate_c + side * (sgn * 0.013), 0.0016, mat_brass_dark, 12)
cylz("GateKnob", 0.0035, 0.004, gate_c + side * 0.016, mat_brass, 24).rotation_euler = (0, 0, 0)

# ---------------------------------------------------------------- ビー玉（ガラス＋中の色の羽根）
marble = bpy.data.objects.new("Marble", None)
sc.collection.objects.link(marble)
marble.rotation_mode = "QUATERNION"
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=MR)
glass = bpy.context.object
glass.name = "MarbleGlass"
glass.data.shade_smooth()
mat_set(glass, glass_material("Glass"))
glass.parent = marble
vane_cols = [(0.03, 0.30, 0.95), (1.0, 0.50, 0.05), (0.05, 0.65, 0.75)]
for k in range(3):
    m, nd, ln = new_mat(f"Vane{k}")
    vb = nd["Principled BSDF"]
    vb.inputs["Base Color"].default_value = (*vane_cols[k], 1)
    vb.inputs["Roughness"].default_value = 0.35
    vb.inputs["Subsurface Weight"].default_value = 0.2
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=8, size=1)
    v = bpy.context.object
    v.name = f"Vane{k}"
    for vert in v.data.vertices:
        x, y = vert.co.x, vert.co.y + 0.5            # x: -0.5..0.5, y: 0..1
        r = y * 0.42 * MR * math.sqrt(max(0.0, 1 - (2 * x) ** 2 * 0.55))
        a = k * 2 * math.pi / 3 + x * math.radians(220)
        vert.co = (x * 1.5 * MR, r * math.cos(a), r * math.sin(a))
    sol = v.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.00025
    v.data.shade_smooth()
    mat_set(v, m)
    v.parent = marble

# ---------------------------------------------------------------- トレー（クルミ材）
TR = D["tray"]
TL, TW = TR["size"]
tray = bpy.data.objects.new("Tray", None)
sc.collection.objects.link(tray)
tray.location = (*TR["center"], 0)
tray.rotation_euler = (0, 0, TR["yaw"])
parts_t = [box("TrayBase", (TL, TW, TR["base"]), (0, 0, TR["base"] / 2), mat_walnut, bevel=0.0015)]
hw = TR["wall"]
for (sx, sy, px, py) in ((TL + 0.012, 0.012, 0, TW / 2), (TL + 0.012, 0.012, 0, -TW / 2), (0.012, TW, TL / 2, 0), (0.012, TW, -TL / 2, 0)):
    parts_t.append(box("TrayWall", (sx, sy, hw), (px, py, TR["base"] + hw / 2), mat_walnut, bevel=0.0015))
for p_ in parts_t:
    p_.parent = tray
# 底に敷いた薄いフェルト風の色ではなく、木地のまま（コトコトという音）

# ---------------------------------------------------------------- アニメーションの焼き込み（ビー玉・ゲート）
CUT_FRAMES = set(int(round(s["end"] * FPS)) for s in EDIT["shots"])


def tv_of(f):
    return (f - 1) / FPS


MPOS = {}
prev_q = None
for f in range(1, NFR + 2):
    tv = tv_of(f)
    p, q = plan.marble_pose(tv)
    q = Quaternion(q.tolist())
    if prev_q is not None and prev_q.dot(q) < 0:
        q = -q
    prev_q = q
    MPOS[f] = Vector(p.tolist())
    if f > NFR:
        break
    marble.location = MPOS[f]
    marble.rotation_quaternion = q
    marble.keyframe_insert("location", frame=f)
    marble.keyframe_insert("rotation_quaternion", frame=f)
    gate.rotation_quaternion = gate_base @ Quaternion((0, 1, 0), -plan.gate_angle(tv))
    gate.keyframe_insert("rotation_quaternion", frame=f)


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


for fc in fcurves_of(marble):
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT" if int(round(kp.co[0])) in CUT_FRAMES else "LINEAR"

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


class Damped:
    """2次の臨界減衰で目標を追う（カメラの追従を滑らかに）"""
    def __init__(self, x, tau):
        self.x, self.v, self.tau = x, x * 0, tau

    def step(self, target, dt):
        w = 2.0 / self.tau
        a = (target - self.x) * (w * w) - self.v * (2 * w)
        self.v = self.v + a * dt
        self.x = self.x + self.v * dt
        return self.x


SH = plan.SHOTS


def frames_of(s):
    return int(round(s["start"] * FPS)) + 1, int(round(s["end"] * FPS))


def angle_of(p):
    return math.atan2(p.y, p.x)


def unwrap(prev, a):
    while a - prev > math.pi:
        a -= 2 * math.pi
    while a - prev < -math.pi:
        a += 2 * math.pi
    return a


def follow_track(s, sigma_p, sigma_a=None):
    """カットの各フレームでの、ビー玉の滑らかな位置と柱まわりの角度。
    前後の時刻を使うガウス平滑（遅れのない追従）: 跳ねる細かい動きはならし、画面の中にビー玉を保つ"""
    sigma_a = sigma_a or sigma_p
    f0, f1 = frames_of(s)
    pad = int(3 * max(sigma_p, sigma_a) * FPS) + 1
    fs = list(range(f0 - pad, f1 + pad + 1))
    P = [MPOS[min(NFR, max(1, f))] for f in fs]
    A = []
    for p in P:
        a = angle_of(p)
        A.append(unwrap(A[-1], a) if A else a)
    out = {}
    for k, f in enumerate(fs):
        if f < f0 or f > f1:
            continue
        def gs(vals, sig, zero):
            acc, wsum = zero, 0.0
            for j in range(max(0, k - pad), min(len(fs), k + pad + 1)):
                w = math.exp(-0.5 * ((j - k) / (sig * FPS)) ** 2)
                acc = acc + vals[j] * w
                wsum += w
            return acc / wsum
        out[f] = (gs(P, sigma_p, Vector()), gs(A, sigma_a, 0.0))
    return out


def polar(a, r, z):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def smoother(u):
    u = clamp(u)
    return u * u * u * (u * (6 * u - 15) + 10)


def vlerp(a, b, u):
    return Vector(a).lerp(Vector(b), u)


def lerp(a, b, u):
    return a + (b - a) * u


TRK = {}


def cam_A(f, tv, u):
    # レールの上のビー玉のマクロ。ゲートが開くと転がり出て、最初のバーへ
    s = SH["A_top"]
    tr = TRK.setdefault("A", follow_track(s, 0.06))
    mp, _ = tr[f]
    rest = MPOS[1]
    k = smoother((tv - plan.RELEASE) / 1.0)
    loc = vlerp((0.70, -0.62, 1.95), (0.64, -0.55, 1.93), smooth(tv / plan.RELEASE)).lerp(Vector((0.78, -0.42, 1.90)), k)
    tgt = rest.lerp(mp, smoother((tv - plan.RELEASE + 0.1) / 0.5))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=lerp(58, 44, k), focus=(mp - loc).length, fstop=2.8)


def cam_B(f, tv, u):
    # 斜め上から、らせんを下っていくビー玉を追う
    tr = TRK.setdefault("B", follow_track(SH["B_follow"], 0.16, 0.3))
    mp, a = tr[f]
    loc = polar(a - math.radians(38), 0.95, mp.z + 0.22)
    tgt = mp + Vector((0, 0, -0.02))
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=50, focus=(MPOS[f] - loc).length, fstop=4.0)


def cam_C(f, tv, u):
    # 望遠マクロでバーの高さから並走
    tr = TRK.setdefault("C", follow_track(SH["C_macro"], 0.09, 0.25))
    mp, a = tr[f]
    loc = polar(a + math.radians(lerp(24, 16, u)), 0.80, mp.z + 0.045)
    return dict(loc=loc + handheld(tv, 0.0015), target=mp + Vector((0, 0, -0.012)), lens=85, focus=(MPOS[f] - loc).length, fstop=2.8)


def cam_D(f, tv, u):
    # 引きの全景: タワー全体と、ゆっくり回り込む
    az = math.radians(lerp(-78, -58, smooth(u)))
    r = lerp(2.3, 2.05, smooth(u))
    loc = polar(az, r, lerp(1.05, 1.0, u))
    tgt = Vector((0, 0, lerp(1.0, 0.95, u)))
    return dict(loc=loc + handheld(tv, 0.004), target=tgt, lens=33, focus=(MPOS[f] - loc).length, fstop=5.6)


def cam_E(f, tv, u):
    # 上から見下ろして追う: 下にらせん階段が続く
    tr = TRK.setdefault("E", follow_track(SH["E_above"], 0.2, 0.4))
    mp, a = tr[f]
    loc = polar(a - math.radians(25), 0.62, mp.z + 0.62)
    return dict(loc=loc + handheld(tv, 0.003), target=mp + Vector((0, 0, -0.03)), lens=32, focus=(MPOS[f] - loc).length, fstop=5.6,
                roll=math.radians(lerp(-6, 6, smooth(u))))


def cam_F(f, tv, u):
    # 床の高さから: 最後の数音と、トレーに飛び込むところ
    tr = TRK.setdefault("F", follow_track(SH["F_tray"], 0.2))
    mp, _ = tr[f]
    tc = Vector((*D["tray"]["center"], 0.03))
    loc = vlerp((1.12, -0.62, 0.30), (1.0, -0.50, 0.24), smooth(u))
    k = smooth((tv - (SH["F_tray"]["start"] + 1.4)) / 1.2)
    tgt = (mp + Vector((0, 0, -0.06))).lerp(tc + Vector((0, 0, 0.04)), k)
    fp = mp.lerp(tc, 0.3 * k)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=lerp(34, 40, smooth(u)), focus=(fp - loc).length, fstop=4.0)


def g_frame():
    s = SH["G_slow"]
    t0 = s["sim_from"]
    t1 = t0 + (s["end"] - s["start"]) * s["rate"]
    hit = [b for b in D["bars"] if t0 <= b["t"] <= t1]
    c = sum((Vector(b["c"]) for b in hit), Vector()) / len(hit)
    return hit, c


def cam_G(f, tv, u):
    # スローモーション: 3枚のバーを横から固定気味に
    hit, c = g_frame()
    a = angle_of(c)
    loc = polar(a + math.radians(lerp(-3, 3, u)), math.hypot(c.x, c.y) + 0.60, c.z + 0.085)
    return dict(loc=loc + handheld(tv, 0.001), target=c + Vector((0, 0, 0.012)), lens=40, focus=(c - loc).length, fstop=3.5)


def cam_H(f, tv, u):
    # 最後: トレーの中のビー玉から、タワー全体へ引いていく
    e = smoother(u)
    tc = Vector((*D["tray"]["center"], 0.03))
    loc = vlerp((0.98, -0.62, 0.22), (1.55, -2.45, 1.05), e)
    tgt = (tc + Vector((0, 0, 0.02))).lerp(Vector((0.05, 0, 0.98)), e)
    fp = MPOS[f].lerp(Vector((0, 0, 1.0)), e)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=lerp(40, 30, e), focus=(fp - loc).length, fstop=lerp(3.5, 6.3, e))


CAMS = {"A_top": cam_A, "B_follow": cam_B, "C_macro": cam_C, "D_wide": cam_D, "E_above": cam_E,
        "F_tray": cam_F, "G_slow": cam_G, "H_end": cam_H}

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
    f0, f1 = frames_of(s)
    for f in range(f0, f1 + 1):
        tv = tv_of(f)
        u = (f - f0) / max(1, f1 - f0)
        c = CAMS[s["id"]](f, tv, u)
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

out = ROOT / "data" / ("chime_preview.blend" if PREVIEW else "chime.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
