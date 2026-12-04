"""「トランプタワーは何枚抜いたら崩れる？」の Blender シーンを組み立てて data/cardhouse.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

155枚のカード（絵柄は make_textures.py のオリジナル）、緑のフェルトのカードテーブル、真鍮のピンセット。
カードの動きは plan.py（積み上げ＝手付け、引き抜き・崩壊＝MuJoCo の再生）を毎フレームのキーフレームとして焼き込む。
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
SPP = int(arg("spp", 12))

EDIT = plan.EDIT
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
CW, CH, CT = plan.CW, plan.CH, plan.CT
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



# ---------------------------------------------------------------- カードテーブル（緑のフェルト＋クルミ材の縁）
def felt_material(name, color=(0.012, 0.085, 0.04)):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Sheen Weight"].default_value = 0.6
    b.inputs["Sheen Roughness"].default_value = 0.4
    b.inputs["Sheen Tint"].default_value = (0.5, 0.75, 0.55, 1)
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2400.0
    nz.inputs["Detail"].default_value = 4.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    blot = nd.new("ShaderNodeTexNoise")
    blot.inputs["Scale"].default_value = 9.0
    ln.new(tc.outputs["Object"], blot.inputs["Vector"])
    mix = nd.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*color, 1)
    mix.inputs["B"].default_value = (color[0] * 0.8, color[1] * 0.82, color[2] * 0.8, 1)
    ln.new(blot.outputs["Fac"], mix.inputs["Factor"])
    ln.new(mix.outputs["Result"], b.inputs["Base Color"])
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.0002
    ln.new(nz.outputs["Fac"], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


TW, TD = 1.7, 0.95
mat_felt = felt_material("Felt")
mat_walnut = oak_material("Walnut", 1.2, 0.85, 0.5, hue=0.49, rough=(0.22, 0.42), rot=90.0, fine=1400.0)
box("TableFelt", (TW, TD, 0.03), (0, 0, TABLE_Z - 0.015), mat_felt, bevel=0.004, segs=3)
RAIL = 0.075
for (sx, sy, px, py) in ((TW + 2 * RAIL, RAIL, 0, TD / 2 + RAIL / 2), (TW + 2 * RAIL, RAIL, 0, -TD / 2 - RAIL / 2),
                         (RAIL, TD, TW / 2 + RAIL / 2, 0), (RAIL, TD, -TW / 2 - RAIL / 2, 0)):
    box("TableRail", (sx, sy, 0.045), (px, py, TABLE_Z - 0.0075), mat_walnut, bevel=0.012, segs=4)
box("TableApron", (TW + 0.1, TD + 0.1, 0.09), (0, 0, TABLE_Z - 0.075), mat_walnut, bevel=0.004)
for lx in (-TW / 2 + 0.06, TW / 2 - 0.06):
    for ly in (-TD / 2 + 0.06, TD / 2 - 0.06):
        box("TableLeg", (0.06, 0.06, TABLE_Z - 0.12), (lx, ly, (TABLE_Z - 0.12) / 2), mat_walnut, bevel=0.004)

# ---------------------------------------------------------------- カード（角の丸い薄い板。表はアトラスの1マス、裏は共通）
def card_paper(name, image, colorspace="sRGB"):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    t = tex_node(nd, ROOT / "data" / "tex" / image, colorspace)
    t.interpolation = "Cubic"
    ln.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.18
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3000.0
    nz.inputs["Detail"].default_value = 2.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.00005
    ln.new(nz.outputs["Fac"], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


mat_face = card_paper("CardFace", "faces.png")
mat_back = card_paper("CardBack", "back.png")
mat_edge = paint_material("CardEdge", (0.86, 0.85, 0.82), 0.6)

RC = 0.0032


def outline():
    pts = []
    for (cx, cy, a0) in ((CW / 2 - RC, CH / 2 - RC, 0), (-CW / 2 + RC, CH / 2 - RC, 90), (-CW / 2 + RC, -CH / 2 + RC, 180), (CW / 2 - RC, -CH / 2 + RC, 270)):
        for k in range(7):
            a = math.radians(a0 + 90 * k / 6)
            pts.append((cx + RC * math.cos(a), cy + RC * math.sin(a)))
    return pts


OUTLINE = outline()


def make_card(name, face_idx, flip):
    bm = bmesh.new()
    top = [bm.verts.new((x, y, CT / 2)) for x, y in OUTLINE]
    bot = [bm.verts.new((x, y, -CT / 2)) for x, y in OUTLINE]
    ft = bm.faces.new(top)
    fb = bm.faces.new(list(reversed(bot)))
    n = len(OUTLINE)
    sides = []
    for k in range(n):
        sides.append(bm.faces.new((top[k], top[(k + 1) % n], bot[(k + 1) % n], bot[k])))
    uv = bm.loops.layers.uv.new("UVMap")
    r, c = divmod(face_idx, 13)
    face_side, back_side = (fb, ft) if flip else (ft, fb)
    face_side.material_index = 0
    back_side.material_index = 1
    for f in sides:
        f.material_index = 2
    for f in (ft, fb):
        for lp in f.loops:
            x, y = lp.vert.co.x, lp.vert.co.y
            xs = -x if (f is fb) else x            # 裏側から見て左右が正しく
            if f is face_side:
                lp[uv].uv = ((c + xs / CW + 0.5) / 13, 1 - (r + (0.5 - y / CH)) / 4)
            else:
                lp[uv].uv = (xs / CW + 0.5, y / CH + 0.5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    me.materials.append(mat_face)
    me.materials.append(mat_back)
    me.materials.append(mat_edge)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.rotation_mode = "QUATERNION"
    return o


cards = [make_card(f"Card_{plan.NAMES[i]}", plan.FACE[i], plan.FLIP[i]) for i in range(plan.NC)]

# ---------------------------------------------------------------- ピンセット（先端が原点、手前の上へ伸びる）
mat_steel = metal_material("Steel", (0.78, 0.78, 0.77), 0.22)
tw = bpy.data.objects.new("Tweezer", None)
sc.collection.objects.link(tw)
TW_DIR = Vector((0.15, -math.cos(math.radians(28)), math.sin(math.radians(28)))).normalized()
TW_LEN = 0.12
for sgn in (-1, 1):
    bm = bmesh.new()
    gap0, gap1 = CT / 2 + 0.0006, 0.006
    pts = []
    for (s, w, g) in ((0.0, 0.0016, gap0), (TW_LEN, 0.0055, gap1)):
        pts.append((s, w, g))
    vs = []
    for (s, w, g) in pts:
        for dw in (-w / 2, w / 2):
            for dt in (0.0, 0.0011):
                vs.append(bm.verts.new((s, dw, sgn * (g + dt))))
    bmesh.ops.convex_hull(bm, input=vs)
    me = bpy.data.meshes.new("TweezerProng")
    bm.to_mesh(me)
    bm.free()
    pr = bpy.data.objects.new("TweezerProng", me)
    sc.collection.objects.link(pr)
    pr.data.materials.append(mat_steel)
    bv = pr.modifiers.new("bevel", "BEVEL")
    bv.width = 0.0003
    bv.segments = 2
    pr.parent = tw
# ローカル X = 柄の向き、ローカル Z = 2本の開き（カードの面の法線＝ほぼ世界の X）
tw.rotation_mode = "QUATERNION"
_x = TW_DIR
_z = Vector((1, 0, 0))
_z = (_z - _x * _z.dot(_x)).normalized()
_y = _z.cross(_x)
tw.rotation_quaternion = Matrix((_x, _y, _z)).transposed().to_quaternion()

# ---------------------------------------------------------------- アニメーションの焼き込み
CUT_FRAMES = set(int(round(s["end"] * FPS)) for s in EDIT["shots"])


def tv_of(f):
    return (f - 1) / FPS


last = {}
prev_q = {}
vis_prev = {}
for f in range(1, NFR + 1):
    st = plan.state(tv_of(f))
    for i, o in enumerate(cards):
        p, q, vis = st["cards"][i]
        p = Vector(p.tolist())
        q = Quaternion(q.tolist())
        if i in prev_q and prev_q[i].dot(q) < 0:
            q = -q
        prev_q[i] = q
        lk = last.get(i)
        changed = lk is None or (lk[1] - p).length > 1e-6 or abs(lk[2].dot(q)) < 1 - 1e-9 or f in CUT_FRAMES or (f - 1) in CUT_FRAMES
        if changed:
            if lk is not None and lk[0] < f - 1:
                o.location, o.rotation_quaternion = lk[1], lk[2]
                o.keyframe_insert("location", frame=f - 1)
                o.keyframe_insert("rotation_quaternion", frame=f - 1)
            o.location, o.rotation_quaternion = p, q
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_quaternion", frame=f)
            last[i] = (f, p, q)
        if vis_prev.get(i) != vis:
            o.hide_render = not vis
            o.hide_viewport = not vis
            o.keyframe_insert("hide_render", frame=f)
            vis_prev[i] = vis
    tp = st["tweezer"]
    tvis = tp is not None
    if tvis:
        tw.location = Vector(tp.tolist())
        tw.keyframe_insert("location", frame=f)
    if vis_prev.get("tw") != tvis:
        for ch in tw.children:
            ch.hide_render = not tvis
            ch.keyframe_insert("hide_render", frame=f)
        vis_prev["tw"] = tvis
    if f % 120 == 0:
        print("baked", f, flush=True)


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


for o in cards + [tw]:
    for fc in fcurves_of(o):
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


def shake(tv, t0, amp, decay=2.5, freq=12.0):
    if tv < t0:
        return Vector((0, 0, 0))
    e = amp * math.exp(-decay * (tv - t0))
    p = Vector((tv * freq, 1.7, 0.0))
    return Vector((noise.noise(p), noise.noise(p + Vector((17.3, 0, 0))), noise.noise(p + Vector((0, 31.7, 0))))) * e


SH = plan.SHOTS
TOPZ = TABLE_Z + 0.85
COLLAPSE_TV = plan.tv_of_sim(plan.INFO["collapse_t"])


def polar(az, r, z, c=(0, 0)):
    return Vector((c[0] + math.cos(math.radians(az)) * r, c[1] + math.sin(math.radians(az)) * r, z))


def cam_A(tv, u):
    # 塔の右下の角、テーブルすれすれから見上げる
    e = smooth(u)
    loc = vlerp((0.70, -0.52, 0.80), (0.60, -0.47, 0.83), e)
    tgt = vlerp((0.06, 0.0, 1.12), (0.04, 0.0, 1.16), e)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=24, focus=(Vector((0.3, 0, 0.9)) - loc).length, fstop=5.6)


def cam_B(tv, u):
    # 最初の山を作るところ（左端）
    c = Vector((-0.355, 0.0, 0.80))
    loc = c + vlerp((0.16, -0.30, 0.075), (0.13, -0.26, 0.07), smooth(u))
    return dict(loc=loc + handheld(tv, 0.0015), target=c + Vector((0.0, 0, -0.005)), lens=40, focus=(c - loc).length, fstop=3.2)


def cam_C(tv, u):
    # 積み上がっていく全体（少しずつ引いて上がる）
    e = smoother(u)
    loc = vlerp((0.50, -0.98, 0.98), (0.78, -1.62, 1.22), e)
    tgt = vlerp((0.0, 0, 0.93), (0.0, 0, 1.12), e)
    return dict(loc=loc + handheld(tv, 0.004), target=tgt, lens=30, focus=(tgt - loc).length, fstop=6.3)


def cam_D(tv, u):
    # 完成した塔のまわりを回る
    az = lerp(-72, -24, smoother(u))
    loc = polar(az, lerp(1.55, 1.42, smooth(u)), lerp(1.30, 1.18, smooth(u)))
    tgt = Vector((0, 0, 1.12))
    return dict(loc=loc + handheld(tv, 0.004), target=tgt, lens=32, focus=(tgt - loc).length, fstop=6.3)


def cam_E(tv, u):
    # 一番下の真ん中: 1枚目を抜く → 耐える → となりへ
    k = smoother((tv - 26.2) / 2.0)
    c = Vector((-0.03, -0.02, 0.80)).lerp(Vector((0.03, -0.02, 0.80)), k)
    loc = c + Vector((0.30, -0.40, 0.085)) + Vector((-0.03, 0.05, 0.0)) * smooth(u)
    return dict(loc=loc + handheld(tv, 0.0015), target=c + Vector((0, 0, 0.012)), lens=42, focus=(c - loc).length, fstop=3.5)


def cam_F(tv, u):
    # 2枚目 → 崩壊。正面寄りの全景
    a = smoother((tv - (COLLAPSE_TV + 0.8)) / 2.0)
    loc = vlerp((0.52, -1.22, 1.04), (0.50, -1.15, 1.02), smooth(u)).lerp(Vector((0.42, -1.05, 1.15)), a)
    tgt = Vector((0.0, 0, 1.05)).lerp(Vector((0.0, -0.02, 0.80)), a)
    return dict(loc=loc + shake(tv, COLLAPSE_TV, 0.006) + handheld(tv, 0.003), target=tgt, lens=30,
                focus=(tgt - loc).length, fstop=6.3)


def cam_G(tv, u):
    # スローモーション: 低い位置から見上げる
    e = smooth(u)
    loc = vlerp((0.50, -0.62, 0.82), (0.42, -0.56, 0.84), e)
    tgt = vlerp((0.0, 0, 1.06), (0.0, 0, 0.98), e)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=22, focus=(Vector((0.05, 0, 0.95)) - loc).length, fstop=5.6)


def cam_H(tv, u):
    # 崩れたあとのテーブルを上から
    e = smoother(u)
    loc = vlerp((0.30, -0.80, 1.45), (0.12, -0.52, 1.72), e)
    tgt = vlerp((0.0, -0.03, 0.76), (0.0, -0.02, 0.75), e)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=28, focus=(tgt - loc).length, fstop=7.1,
                roll=math.radians(lerp(-4, 3, e)))


CAMS = {"A_hook": cam_A, "B_tent": cam_B, "C_build": cam_C, "D_hero": cam_D, "E_pull": cam_E,
        "F_collapse": cam_F, "G_slow": cam_G, "H_after": cam_H}

for s in EDIT["shots"]:
    cd = bpy.data.cameras.new(f"Cam_{s['id']}")
    cd.sensor_fit = "AUTO"
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_blades = 7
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

cy_.max_bounces = 10
cy_.glossy_bounces = 4
cy_.transmission_bounces = 8
cy_.transparent_max_bounces = 4

out = ROOT / "data" / ("cardhouse_preview.blend" if PREVIEW else "cardhouse.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
