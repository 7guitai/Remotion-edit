"""「紙コップ何個で、60kgを支えられる？」の Blender シーンを組み立てて data/cups.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

木のスタンドの横棒に輪ゴムをかけ、1kgのおもりを落とす（無声版）。plan.py の時刻を毎フレームのキーにする。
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

rnd = random.Random(29)
EV = plan.events()
CUP_H, CUP_RB, CUP_RT, H_CR = plan.CUP_H, plan.CUP_RB, plan.CUP_RT, plan.H_CR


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
def cup_material():
    """白い紙コップに、水色の帯と白い水玉（UV: u=周, v=高さ）"""
    m, nd, ln = new_mat("CupPaper")
    b = nd["Principled BSDF"]
    uv = nd.new("ShaderNodeUVMap")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(uv.outputs["UV"], sep.inputs["Vector"])
    # 帯: v が 0.30〜0.62
    r1 = nd.new("ShaderNodeMath"); r1.operation = "GREATER_THAN"; r1.inputs[1].default_value = 0.30
    r2 = nd.new("ShaderNodeMath"); r2.operation = "LESS_THAN"; r2.inputs[1].default_value = 0.62
    ln.new(sep.outputs["Y"], r1.inputs[0]); ln.new(sep.outputs["Y"], r2.inputs[0])
    band = nd.new("ShaderNodeMath"); band.operation = "MULTIPLY"
    ln.new(r1.outputs[0], band.inputs[0]); ln.new(r2.outputs[0], band.inputs[1])
    # 水玉
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (22.0, 7.0, 1.0)
    ln.new(uv.outputs["UV"], mp.inputs["Vector"])
    vo = nd.new("ShaderNodeTexVoronoi")
    vo.feature = "F1"
    vo.inputs["Randomness"].default_value = 0.0
    ln.new(mp.outputs["Vector"], vo.inputs["Vector"])
    dot = nd.new("ShaderNodeMath"); dot.operation = "LESS_THAN"; dot.inputs[1].default_value = 0.22
    ln.new(vo.outputs["Distance"], dot.inputs[0])
    blue = nd.new("ShaderNodeMath"); blue.operation = "MULTIPLY"
    inv = nd.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    ln.new(dot.outputs[0], inv.inputs[1])
    ln.new(band.outputs[0], blue.inputs[0]); ln.new(inv.outputs[0], blue.inputs[1])
    mix = nd.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (0.95, 0.95, 0.93, 1)
    mix.inputs[7].default_value = (0.20, 0.55, 0.78, 1)
    ln.new(blue.outputs[0], mix.inputs[0])
    ln.new(mix.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    for k in ("Subsurface Weight", "Subsurface"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.12
            break
    if "Subsurface Scale" in b.inputs:
        b.inputs["Subsurface Scale"].default_value = 0.001
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1400.0
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.03
    ln.new(nz.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def iron_material():
    m, nd, ln = new_mat("CastIron")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.09, 0.09, 0.10, 1)
    b.inputs["Metallic"].default_value = 0.7
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 600.0
    nz.inputs["Detail"].default_value = 8.0
    rr = nd.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.38
    rr.inputs["To Max"].default_value = 0.6
    ln.new(nz.outputs["Fac"], rr.inputs["Value"])
    ln.new(rr.outputs["Result"], b.inputs["Roughness"])
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    ln.new(nz.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


mat_cup = cup_material()
mat_iron = iron_material()
mat_white = paint_material("StampWhite", (0.85, 0.85, 0.82), 0.5)
mat_ply = oak_material("Plywood", 2.2, 0.55, 1.05, hue=0.5, rough=(0.35, 0.6), rot=0.0, fine=1500.0)

# ---------------------------------------------------------------- 紙コップ（逆さ。原点=机の上、口の中心）
NSEG, NH = 72, 30
PROF = []   # (r, h, 壁の高さ比 or None)
for k in range(5):           # 口の巻き（外へ丸まる）
    a = math.pi * k / 4
    PROF.append((CUP_RB + 0.0012 - 0.0012 * math.cos(a), 0.0012 - 0.0012 * math.cos(a) * 0 + 0.0012 * math.sin(a) * 0.9, 0.0))
for k in range(1, NH + 1):
    v = k / NH
    PROF.append((lerp(CUP_RB, CUP_RT, v), 0.0024 + (CUP_H - 0.0024) * v, v))
PROF.append((CUP_RT - 0.0018, CUP_H, 1.0))
PROF.append((CUP_RT - 0.0022, CUP_H - 0.004, 1.0))
PROF.append((CUP_RT * 0.5, CUP_H - 0.0042, None))
PROF.append((0.0006, CUP_H - 0.0042, None))


def crushed(r, h, v, th, seed):
    """つぶれた形: 高さを H_CR に縮め、壁はジグザグにふくらむ"""
    if v is None:   # 底の円板（上面）: そのまま下へ
        return r * 1.02, H_CR - 0.0042 + 0.0004 * noise.noise(Vector((r * 300, th, seed)))
    hh = H_CR * (h / CUP_H) ** 0.9
    ph = seed * 2.1
    fold = abs(math.sin(math.pi * v * 4.5 + 0.6 * math.sin(3 * th + ph)))
    wr = 0.30 * fold * (1 - 0.6 * (v < 0.05)) + 0.06 * noise.noise(Vector((math.cos(th) * 4, math.sin(th) * 4, v * 6 + seed)))
    lob = 0.08 * math.sin(5 * th + ph) * math.sin(math.pi * v)
    return r * (1 + wr + lob), hh + 0.0015 * noise.noise(Vector((th * 3, v * 9, seed)))


def make_cup(name, seed):
    bm = bmesh.new()
    rows = []
    for (r, h, v) in PROF:
        row = []
        for j in range(NSEG):
            th = 2 * math.pi * j / NSEG
            row.append(bm.verts.new((r * math.cos(th), r * math.sin(th), h)))
        rows.append(row)
    uvl = bm.loops.layers.uv.new("UVMap")
    for i in range(len(rows) - 1):
        for j in range(NSEG):
            j2 = (j + 1) % NSEG
            f = bm.faces.new((rows[i][j], rows[i][j2], rows[i + 1][j2], rows[i + 1][j]))
            vv = [PROF[i][2], PROF[i][2], PROF[i + 1][2], PROF[i + 1][2]]
            uu = [j / NSEG, (j + 1) / NSEG, (j + 1) / NSEG, j / NSEG]
            for lp, u_, v_ in zip(f.loops, uu, vv):
                lp[uvl].uv = (u_, v_ if v_ is not None else 1.0)
    bm.faces.new(list(reversed(rows[-1])))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    me.shade_smooth()
    mat_set(o, mat_cup)
    o.shape_key_add(name="Basis")
    kc = o.shape_key_add(name="Crush", from_mix=False)
    idx = 0
    for (r, h, v) in PROF:
        for j in range(NSEG):
            th = 2 * math.pi * j / NSEG
            r2, h2 = crushed(r, h, v, th, seed)
            kc.data[idx].co = (r2 * math.cos(th), r2 * math.sin(th), h2)
            idx += 1
    sl = o.modifiers.new("Solid", "SOLIDIFY")
    sl.thickness = 0.0004
    sl.offset = -1
    return o


CUPS = []   # (段, obj)
for i, s in enumerate(plan.STAGES):
    t1 = plan.STAGES[i + 1]["t0"] if i + 1 < len(plan.STAGES) else plan.DURATION + 1
    for k, (x, y) in enumerate(plan.CUP_XY[s["n"]]):
        c = make_cup(f"Cup{s['n']}_{k}", seed=i * 7 + k * 3.3)
        c.location = (x, y, TABLE_Z)
        c.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        show_between(c, s["t0"], t1)
        CUPS.append((i, c))

# ---------------------------------------------------------------- 板＋鉄の円盤6枚（原点=板の底の中心）
load = bpy.data.objects.new("Load", None)
sc.collection.objects.link(load)
BW, BD, BT = plan.BOARD
bo = box("Board", (BW, BD, BT), (0, 0, BT / 2), mat_ply, bevel=0.0015)
bo.parent = load
z = BT
for k in range(plan.N_PLATES):
    pr = plan.PLATE_R
    pl = cyl(f"Plate{k}", pr, plan.PLATE_T, (0, 0, 0), mat_iron, verts=128)
    bv = pl.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.003
    bv.segments = 3
    bv.limit_method = "ANGLE"
    # 外周の盛り上がりと中心の穴のまわり（上面）
    bpy.ops.mesh.primitive_torus_add(major_radius=pr - 0.012, minor_radius=0.0035, major_segments=128, minor_segments=12,
                                     location=(0, 0, plan.PLATE_T / 2))
    rim = bpy.context.object
    rim.scale = (1, 1, 0.4)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.03, minor_radius=0.004, major_segments=64, minor_segments=12,
                                     location=(0, 0, plan.PLATE_T / 2))
    hub = bpy.context.object
    hub.scale = (1, 1, 0.5)
    hole = cyl("Hole", 0.0145, plan.PLATE_T + 0.002, (0, 0, 0), paint_material(f"HoleDark{k}", (0.01, 0.01, 0.01), 0.8), verts=48)
    for p in (rim, hub):
        p.data.shade_smooth()
        mat_set(p, mat_iron)
    for p in (rim, hub, hole):
        p.parent = pl
    ox, oy = rnd.uniform(-0.004, 0.004), rnd.uniform(-0.004, 0.004)
    pl.location = (ox, oy, z + plan.PLATE_T / 2)
    pl.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
    pl.parent = load
    z += plan.PLATE_T
    if k == plan.N_PLATES - 1:
        txt = bpy.data.curves.new("PText", "FONT")
        txt.body = "10kg"
        txt.size = 0.026
        txt.extrude = 0.0004
        txt.align_x = "CENTER"
        txt.align_y = "CENTER"
        to = bpy.data.objects.new("PText", txt)
        sc.collection.objects.link(to)
        mat_set(to, mat_white)
        to.location = (0, -0.07, plan.PLATE_T / 2 + 0.0008)
        to.parent = pl
        to.rotation_euler = (0, 0, -pl.rotation_euler.z)
# 側面の「10kg」（正面から見える刻印）を各円盤に
for k in range(plan.N_PLATES):
    pl = bpy.data.objects[f"Plate{k}"]
    txt = bpy.data.curves.new(f"SText{k}", "FONT")
    txt.body = "10kg"
    txt.size = 0.016
    txt.extrude = 0.0003
    txt.align_x = "CENTER"
    txt.align_y = "CENTER"
    to = bpy.data.objects.new(f"SText{k}", txt)
    sc.collection.objects.link(to)
    mat_set(to, mat_white)
    to.parent = load
    to.location = (pl.location.x, pl.location.y - plan.PLATE_R - 0.0004, pl.location.z)
    to.rotation_euler = (math.pi / 2, 0, 0)

# ---------------------------------------------------------------- 毎フレームのキー
for f in range(1, NFR + 1):
    tv = tv_of(f)
    i, st = plan.at(tv)
    load.location = (0, 0, TABLE_Z + st["h"] + st["gap"])
    rx, ry = st["tilt"]
    load.rotation_euler = (math.radians(rx), math.radians(ry), 0)
    load.keyframe_insert("location", frame=f)
    load.keyframe_insert("rotation_euler", frame=f)
    for (ci, c) in CUPS:
        if ci != i and f > 1:
            continue
        kb = c.data.shape_keys.key_blocks["Crush"]
        kb.value = st["crush"] if ci == i else 0.0
        kb.keyframe_insert("value", frame=f)
        c.scale = (1 + 0.6 * st["sq"], 1 + 0.6 * st["sq"], 1 - st["sq"]) if ci == i else (1, 1, 1)
        c.keyframe_insert("scale", frame=f)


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


HITS = [e["t_table"] for e in EV]


def shake(tv, amp=0.004):
    out = Vector((0, 0, 0))
    for t_ in HITS:
        if t_ is None:
            continue
        u = tv - t_
        if 0 <= u < 0.45:
            out += Vector((0, 0, 1)) * amp * math.exp(-u * 11) * math.sin(u * 70)
    return out


CEN = Vector((0.0, 0.0, TABLE_Z + 0.12))


def mk(az, r, dz, tgt_dz=0.0, lens=38, tv=0.0, focus_z=None):
    loc = polar(az, r, CEN.z + dz, c=(CEN.x, CEN.y))
    tgt = CEN + Vector((0, 0, tgt_dz))
    fz = focus_z if focus_z is not None else CEN.z
    return dict(loc=loc + handheld(tv, 0.002) + shake(tv), target=tgt, lens=lens,
                focus=(Vector((0, 0, fz)) - loc).length, fstop=8.0)


def cam_A(tv, u):
    return mk(lerp(-112, -108, u), 0.68, 0.10, 0.15, 38, tv)


def cam_A2(tv, u):
    return mk(lerp(-68, -72, u), 0.68, 0.08, 0.15, 38, tv)


def cam_B(tv, u):
    return mk(lerp(-100, -94, u), 0.56, -0.085, 0.07, 38, tv, focus_z=TABLE_Z + 0.03)


def cam_D(tv, u):
    e = smooth(min(1.0, u * 1.6))
    return mk(lerp(-80, -96, u), lerp(0.56, 0.82, e), lerp(-0.085, 0.12, e), lerp(0.07, 0.17, e), 38, tv,
              focus_z=lerp(TABLE_Z + 0.03, CEN.z, e))


CAMS = {"A": cam_A, "A2": cam_A2, "B": cam_B, "D": cam_D}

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
out = ROOT / "data" / ("cups_preview.blend" if PREVIEW else "cups.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
