"""「磁石を銅のパイプに落とすと？（うず電流）」の Blender シーンを組み立てて data/eddy.blend に保存する。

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


# ---------------------------------------------------------------- 寸法（sim/fall.py と同じ）
S = plan.sim()
TZ = 0.78                         # 机の上面
PIPE_L = S["PIPE_L"]
PIPE_TOP = TZ + 0.18 + 0.12 + PIPE_L   # 下にスポンジ（12cm 下）と台
R_OUT, R_IN = 0.011, 0.009
MAG_R, MAG_H = 0.0075, S["H_MAG"]
XS = {"acrylic": -0.09, "alu": 0.0, "copper": 0.09}
NAMES = {"acrylic": "透明", "alu": "アルミ", "copper": "銅"}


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


def cyl(name, r, depth, loc, rot=(0, 0, 0), mat=None, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.shade_smooth()
    if mat:
        mat_set(o, mat)
    return o


def tube(name, r_out, r_in, z0, z1, x, y, mat, seg=64, a0=0.0, a1=2 * math.pi):
    """管（a0〜a1 の角度だけ。断面図用に半分にできる）"""
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    bm = bmesh.new()
    rings = []
    n = seg if full else seg + 1
    for r in (r_out, r_in):
        for z in (z0, z1):
            rings.append([bm.verts.new((x + r * math.cos(a0 + (a1 - a0) * k / seg), y + r * math.sin(a0 + (a1 - a0) * k / seg), z)) for k in range(n)])
    ob, ot, ib, it = rings
    m = seg
    for k in range(m):
        j = (k + 1) % n
        bm.faces.new([ob[k], ob[j], ot[j], ot[k]])
        bm.faces.new([ib[j], ib[k], it[k], it[j]])
        bm.faces.new([ot[k], ot[j], it[j], it[k]])
        bm.faces.new([ob[j], ob[k], ib[k], ib[j]])
    if not full:
        for e in (0, n - 1):
            bm.faces.new([ob[e], ot[e], it[e], ib[e]] if e == 0 else [ib[e], it[e], ot[e], ob[e]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    mat_set(o, mat)
    return o


# ---------------------------------------------------------------- 材質
def copper_material():
    m, nd, ln = new_mat("Copper")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.55, 0.38, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.22
    b.inputs["Anisotropic"].default_value = 0.6
    tc = nd.new("ShaderNodeTexCoord")
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (300, 300, 3)
    ln.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Detail"].default_value = 4
    ln.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    ln.new(nz.outputs["Fac"], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def acrylic_material():
    m, nd, ln = new_mat("Acrylic")
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    tr = nd.new("ShaderNodeBsdfTransparent")
    gl = nd.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.02
    fr = nd.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.49
    k = nd.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 0.8
    ln.new(fr.outputs[0], k.inputs[0])
    mx = nd.new("ShaderNodeMixShader")
    ln.new(k.outputs[0], mx.inputs[0])
    ln.new(tr.outputs[0], mx.inputs[1])
    ln.new(gl.outputs[0], mx.inputs[2])
    lp_ = nd.new("ShaderNodeLightPath")
    mx2 = nd.new("ShaderNodeMixShader")
    ln.new(lp_.outputs["Is Shadow Ray"], mx2.inputs[0])
    ln.new(mx.outputs[0], mx2.inputs[1])
    ln.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mx2.inputs[2])
    ln.new(mx2.outputs[0], out.inputs[0])
    return m


def emit_material(name, col, strength):
    m, nd, ln = new_mat(name)
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    em = nd.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = strength
    ln.new(em.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def ring_material(name, col, direction):
    """うず電流のリング: 流れる向きに動く明るい筋（角度 + 時間）"""
    m, nd, ln = new_mat(name)
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Object"], sep.inputs[0])
    at = nd.new("ShaderNodeMath"); at.operation = "ARCTAN2"
    ln.new(sep.outputs[1], at.inputs[0]); ln.new(sep.outputs[0], at.inputs[1])
    sc_ = nd.new("ShaderNodeMath"); sc_.operation = "MULTIPLY"; sc_.inputs[1].default_value = 6 / (2 * math.pi)
    ln.new(at.outputs[0], sc_.inputs[0])
    tv_ = nd.new("ShaderNodeValue"); tv_.name = "Time"
    ad = nd.new("ShaderNodeMath"); ad.operation = "ADD"
    ln.new(sc_.outputs[0], ad.inputs[0])
    mt = nd.new("ShaderNodeMath"); mt.operation = "MULTIPLY"; mt.inputs[1].default_value = -1.2 * direction
    ln.new(tv_.outputs[0], mt.inputs[0])
    ln.new(mt.outputs[0], ad.inputs[1])
    fr = nd.new("ShaderNodeMath"); fr.operation = "FRACT"
    ln.new(ad.outputs[0], fr.inputs[0])
    pw = nd.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3.0
    ln.new(fr.outputs[0], pw.inputs[0])
    st = nd.new("ShaderNodeMath"); st.operation = "MULTIPLY_ADD"
    st.inputs[1].default_value = 14.0
    st.inputs[2].default_value = 2.5
    ln.new(pw.outputs[0], st.inputs[0])
    gain = nd.new("ShaderNodeValue"); gain.name = "Gain"
    g2 = nd.new("ShaderNodeMath"); g2.operation = "MULTIPLY"
    ln.new(st.outputs[0], g2.inputs[0]); ln.new(gain.outputs[0], g2.inputs[1])
    em = nd.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    ln.new(g2.outputs[0], em.inputs["Strength"])
    ln.new(em.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


mat_cu = copper_material()
mat_al = metal_material("AluminumPipe", (0.82, 0.83, 0.85), 0.28)
mat_ac = acrylic_material()
mat_mag = metal_material("NickelMagnet", (0.82, 0.82, 0.8), 0.12)
mat_black = paint_material("BlackSteel", (0.02, 0.02, 0.022), 0.4)
mat_table = paint_material("TableBlack", (0.012, 0.012, 0.014), 0.6)
mat_backdrop = paint_material("Backdrop", (0.018, 0.02, 0.026), 0.9)
mat_foam = paint_material("Foam", (0.035, 0.035, 0.04), 0.95)
mat_steel = metal_material("Steel", (0.75, 0.75, 0.76), 0.3)
PIPE_MAT = {"acrylic": mat_ac, "alu": mat_al, "copper": mat_cu}

# ---------------------------------------------------------------- 机・背景
box("TableTop", (1.6, 0.9, 0.04), (0.0, 0.05, TZ - 0.02), mat_table, bevel=0.004)
for lx in (-0.75, 0.75):
    for ly in (-0.35, 0.45):
        box("TableLeg", (0.05, 0.05, TZ - 0.04), (lx, ly, (TZ - 0.04) / 2), mat_black, bevel=0.003)
box("Backdrop", (4.0, 0.04, 3.5), (0.0, 1.2, 1.75), mat_backdrop)
box("Backdrop2", (0.04, 3.0, 3.5), (1.8, 0.0, 1.75), mat_backdrop)
box("Backdrop3", (0.04, 3.0, 3.5), (-1.8, 0.0, 1.75), mat_backdrop)

# ---------------------------------------------------------------- 台: 黒い柱2本と横の腕（パイプを上と下で留める）、下にスポンジの受け
FOAM_TOP = PIPE_TOP - PIPE_L - S["GAP_BOT"]
for sx in (-1, 1):
    box("Post", (0.03, 0.03, PIPE_TOP + 0.06 - TZ), (sx * 0.2, 0.06, (PIPE_TOP + 0.06 + TZ) / 2), mat_black, bevel=0.003)
    box("PostFoot", (0.12, 0.2, 0.015), (sx * 0.2, 0.03, TZ + 0.0075), mat_black, bevel=0.003)
for zc in (PIPE_TOP - 0.04, PIPE_TOP - PIPE_L + 0.04):
    box("Arm", (0.43, 0.02, 0.02), (0.0, 0.05, zc), mat_black, bevel=0.002)
    for k, x in XS.items():
        bpy.ops.mesh.primitive_torus_add(major_radius=R_OUT + 0.0025, minor_radius=0.0025, location=(x, 0.0, zc))
        mat_set(bpy.context.object, mat_black)
        box("ClampBar", (0.006, 0.04, 0.012), (x, 0.03, zc), mat_black, bevel=0.001)
box("FoamBase", (0.30, 0.09, FOAM_TOP - 0.025 - TZ), (0.0, 0.0, (FOAM_TOP - 0.025 + TZ) / 2), mat_black, bevel=0.004)
box("FoamPad", (0.30, 0.09, 0.025), (0.0, 0.0, FOAM_TOP - 0.0125), mat_foam, bevel=0.006)

# ---------------------------------------------------------------- パイプ（銅は断面図のときに手前半分を消せるように、2つに分ける）
CUT = [plan.shot_at(tv_of(f)).get("cutaway", False) for f in FR]
for k, x in XS.items():
    if k == "copper":
        back = tube("Pipe_copper_back", R_OUT, R_IN, PIPE_TOP - PIPE_L, PIPE_TOP, x, 0.0, mat_cu, a0=0.0, a1=math.pi)
        front = tube("Pipe_copper_front", R_OUT, R_IN, PIPE_TOP - PIPE_L, PIPE_TOP, x, 0.0, mat_cu, a0=math.pi, a1=2 * math.pi)
        key_bool(front, "hide_render", CUT)
    else:
        tube(f"Pipe_{k}", R_OUT, R_IN, PIPE_TOP - PIPE_L, PIPE_TOP, x, 0.0, PIPE_MAT[k])

# ---------------------------------------------------------------- 磁石（ニッケルめっきの円柱）と、上の台（すべり板）
GATE_Z = PIPE_TOP + S["GAP_TOP"]
mags = {}
for k, x in XS.items():
    m_ = cyl(f"Magnet_{k}", MAG_R, MAG_H, (x, 0.0, GATE_Z + MAG_H / 2), mat=mat_mag, verts=48)
    bv = m_.modifiers.new("bev", "BEVEL")
    bv.width = 0.0007
    bv.segments = 2
    zs = [PIPE_TOP + plan.mag_z(tv_of(f), k) + MAG_H / 2 for f in FR]
    bake(m_, "location", 2, zs)
    mags[k] = m_
gate = box("Gate", (0.36, 0.05, 0.004), (0.0, 0.0, GATE_Z - 0.002), mat_ac, bevel=0.001)
box("GateRail", (0.43, 0.012, 0.008), (0.0, 0.035, GATE_Z - 0.004), mat_black, bevel=0.001)
# すべり板: 落とす瞬間に奥へ 6cm すべる（落とす時刻の 0.03 秒前から）
rel = []
for s in EDIT["shots"]:
    for k, st in s["pipes"].items():
        if st[0] == "drop":
            rel.append(st[1])
gy = []
for f in FR:
    tv = tv_of(f)
    s = plan.shot_at(tv)
    tops = [k for k in XS if plan.ts_of(tv, k) is None]
    open_ = 0.0
    for r in rel:
        if s["start"] <= r < s["end"] and tv >= r - 0.03:
            open_ = min(1.0, (tv - (r - 0.03)) / 0.06)
    gy.append(0.06 * smooth(open_) if not tops or open_ > 0 else 0.0)
bake(gate, "location", 1, gy)

# ---------------------------------------------------------------- 断面図: 磁力線とうず電流のリング（銅の磁石についていく）
CU = mags["copper"]
fl_mat = emit_material("FieldLine", (0.35, 0.7, 1.0), 6.0)
field = bpy.data.objects.new("Field", None)
sc.collection.objects.link(field)
field.parent = CU
for a_ in (0.0, math.pi):
    for r0 in (0.0025, 0.0045, 0.0062):
        # 双極子の磁力線 r = C sin^2(θ)（C は磁石の上の面で r0 を通る値）
        C = r0 / math.sin(math.atan2(r0, MAG_H / 2)) ** 2 * 1.0
        pts = []
        for i in range(61):
            th = 0.08 + (math.pi - 0.16) * i / 60
            rr = C * math.sin(th) ** 2
            pts.append((rr * math.sin(th) * math.cos(a_), rr * math.sin(th) * math.sin(a_), rr * math.cos(th)))
        cu_ = bpy.data.curves.new("FL", "CURVE")
        cu_.dimensions = "3D"
        sp = cu_.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p_, q in zip(sp.points, pts):
            p_.co = (*q, 1)
        cu_.bevel_depth = 0.0004
        o = bpy.data.objects.new("FieldLine", cu_)
        sc.collection.objects.link(o)
        o.parent = field
        o.data.materials.append(fl_mat)
rings = []
for side, col, direc in ((-1, (1.0, 0.45, 0.12), 1), (1, (0.4, 0.75, 1.0), -1)):
    rm = ring_material(f"Eddy{side}", col, direc)
    for dz in (0.010, 0.019):
        bpy.ops.mesh.primitive_torus_add(major_radius=R_IN + 0.0006, minor_radius=0.0009, major_segments=64, minor_segments=8,
                                         location=(0, 0, 0))
        o = bpy.context.object
        o.name = "EddyRing"
        mat_set(o, rm)
        o.parent = CU
        o.location = (0, 0, side * (MAG_H / 2 + dz))
        rings.append((o, rm))
SHOW_INSIDE = [not c for c in CUT]
for o in list(field.children) + [r for r, _ in rings]:
    key_bool(o, "hide_render", SHOW_INSIDE)
for _, rm in rings:
    t_node = rm.node_tree.nodes["Time"].outputs[0]
    g_node = rm.node_tree.nodes["Gain"].outputs[0]
    bake(rm.node_tree, 'nodes["Time"].outputs[0].default_value', -1, [tv_of(f) for f in FR])
    bake(rm.node_tree, 'nodes["Gain"].outputs[0].default_value', -1,
         [min(1.0, abs(plan.speed(tv_of(f), "copper")) / 0.02) for f in FR])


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


XC = XS["copper"]
MID = Vector((0.0, 0.0, PIPE_TOP - PIPE_L / 2))


def cam_A(tv, u):
    # 銅のパイプの上 → 落としたあと、ゆっくり下へ → 出口
    t = tv
    if t < 3.4:
        e = 0.0
    else:
        e = smoother(clamp((t - 3.4) / 3.8))
    tgt = vlerp(Vector((XC - 0.01, 0, PIPE_TOP - 0.02)), Vector((XC - 0.01, 0, FOAM_TOP + 0.06)), e)
    loc = tgt + Vector((-0.12, -0.55, lerp(0.10, 0.06, e)))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=50, focus=(Vector((XC, 0, tgt.z)) - loc).length, fstop=4.0)


def cam_wide(az0, az1, el, dist, lens=35):
    def f(tv, u):
        e = smooth(u)
        loc = orbit(lerp(az0, az1, e), el, dist, MID)
        return dict(loc=loc + handheld(tv, 0.003), target=MID, lens=lens, focus=(MID - loc).length, fstop=8.0)
    return f


def cam_E(tv, u):
    # 断面図: 銅の磁石の横から、少し上から。磁石を追う
    z = PIPE_TOP + plan.mag_z(tv, "copper") + MAG_H / 2
    e = smoother(u)
    tgt = Vector((XC, 0.0, z))
    loc = orbit(lerp(-100, -78, e), lerp(14, 8, e), lerp(0.16, 0.13, e), tgt)
    return dict(loc=loc, target=tgt, lens=50, focus=(tgt - loc).length, fstop=5.6)


CAMS = {"A_hook": cam_A, "B_compare": cam_wide(-96, -92, 6, 1.75), "C_race": cam_wide(-90, -86, 4, 1.8),
        "D_check": cam_wide(-80, -84, 8, 1.6), "E_inside": cam_E, "F_use": cam_wide(-110, -105, 10, 1.7),
        "G_end": cam_wide(-70, -100, 12, 1.9)}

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

# ---------------------------------------------------------------- 光: 後ろの縦長の光2本（パイプの輪郭）と、上からのやわらかい光
for sx in (-1, 1):
    L = bpy.data.lights.new("StripBack", "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = 0.15, 1.6
    L.energy = 60.0
    L.color = (1.0, 0.97, 0.93)
    lo = bpy.data.objects.new("StripBack", L)
    lo.location = (sx * 0.5, 0.7, PIPE_TOP - 0.4)
    lo.rotation_mode = "QUATERNION"
    lo.rotation_quaternion = (MID - lo.location).to_track_quat("-Z", "Y")
    lo.visible_camera = False
    sc.collection.objects.link(lo)
L = bpy.data.lights.new("TopSoft", "AREA")
L.shape = "RECTANGLE"
L.size, L.size_y = 1.0, 0.6
L.energy = 25.0
lo = bpy.data.objects.new("TopSoft", L)
lo.location = (0.0, -0.4, PIPE_TOP + 0.7)
lo.rotation_euler = (math.radians(25), 0, 0)
lo.visible_camera = False
sc.collection.objects.link(lo)
# 断面図用の小さな光（銅の中を照らす）
L = bpy.data.lights.new("InsideFill", "POINT")
L.energy = 0.6
L.shadow_soft_size = 0.02
lo = bpy.data.objects.new("InsideFill", L)
lo.parent = CU
lo.location = (0.0, -0.05, 0.03)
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
sc.cycles.transparent_max_bounces = 8
sc.cycles.transmission_bounces = 8
sc.cycles.max_bounces = 10

# カットの最後のフレームはモーションブラーを切る（次のカットの状態へ流れないように）
sc["cut_frames"] = sorted(int(round(s["end"] * FPS)) for s in EDIT["shots"])

out = ROOT / "data" / ("eddy_preview.blend" if PREVIEW else "eddy.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
