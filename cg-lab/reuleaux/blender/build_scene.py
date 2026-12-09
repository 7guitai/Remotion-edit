"""「丸くないのに、板が上下しない？」（ルーローの三角形）の Blender シーンを組み立てて data/reuleaux.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

暗いスタジオの大きな台の上に、4つの場面を並べて置く（plan.py の RIG_*）。動きはすべて plan.py から毎フレームのキーにする。
  A: ルーローの三角形の木のコロ3本と、その上の板（コロの向きはばらばら）
  C: 2本の鉄の定規の間で、寝かせたアクリルのルーローの三角形を回す（作図の場面も同じカメラ）
  E: 同じはばの円とルーローの三角形を立てて、1回転ずつ転がす（スタートと 31.4cm のテープ）
  F: 正方形の穴の中で回し、頂点の1つにつけたペンの跡を描く
"""
import bpy
import bmesh
import math
import sys
from pathlib import Path
from mathutils import Vector, Quaternion, noise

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


SPP = int(arg("spp", 48))
E = plan.E
FPS = plan.FPS
NFR = plan.NF
W = plan.W
WPX, HPX = 1080, 1920
clamp, smooth, ease = plan.clamp, plan.smooth, plan.ease


def lerp(a, b, u):
    return a + (b - a) * u


def vlerp(a, b, u):
    return Vector(a).lerp(Vector(b), u)


def tv_of(f):
    return (f - 1) / FPS


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nd = m.node_tree.nodes
    for n in list(nd):
        nd.remove(n)
    return m, nd, m.node_tree.links


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def principled(name, col, rough, metallic=0.0, coat=0.0, emit=None, emit_k=0.0, alpha=None, transmission=0.0, ior=1.45):
    m, nd, lk = new_mat(name)
    b = nd.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.05
    b.inputs["Transmission Weight"].default_value = transmission
    b.inputs["IOR"].default_value = ior
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_k
    o = nd.new("ShaderNodeOutputMaterial")
    lk.new(b.outputs[0], o.inputs[0])
    return m


def wood(name, c0, c1, scale, rings=6.0, rough=0.45, coat=0.25):
    """木目（年輪の縞 + ゆらぎ）。オブジェクト座標の x 方向に木目が流れる。"""
    m, nd, lk = new_mat(name)
    b = nd.new("ShaderNodeBsdfPrincipled")
    tc = nd.new("ShaderNodeTexCoord")
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale * 0.08, scale, scale)
    lk.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.0
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Distortion"].default_value = 1.5
    lk.new(mp.outputs["Vector"], nz.inputs["Vector"])
    wv = nd.new("ShaderNodeTexWave")
    wv.wave_type = "RINGS"
    wv.inputs["Scale"].default_value = rings
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 3.0
    lk.new(mp.outputs["Vector"], wv.inputs["Vector"])
    mx = nd.new("ShaderNodeMath")
    mx.operation = "MULTIPLY_ADD"
    lk.new(wv.outputs["Fac"], mx.inputs[0])
    mx.inputs[1].default_value = 0.7
    lk.new(nz.outputs["Fac"], mx.inputs[2])
    cr = nd.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (*c0, 1)
    cr.color_ramp.elements[1].color = (*c1, 1)
    lk.new(mx.outputs[0], cr.inputs["Fac"])
    lk.new(cr.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.12
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    lk.new(wv.outputs["Fac"], bump.inputs["Height"])
    lk.new(bump.outputs["Normal"], b.inputs["Normal"])
    o = nd.new("ShaderNodeOutputMaterial")
    lk.new(b.outputs[0], o.inputs[0])
    return m


def prism(name, pts, depth, upright, mat, bevel=0.0012):
    """2D の輪郭 pts を厚さ depth の板・柱にする。
    upright=True: 2D (u, v) → 世界 (x, z)、y 方向に厚み（立てたコロ・円板）。False: 2D → (x, y)、z 方向に厚み（寝かせた板）。"""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    ring0, ring1 = [], []
    for u, v in pts:
        if upright:
            ring0.append(bm.verts.new((u, -depth / 2, v)))
            ring1.append(bm.verts.new((u, depth / 2, v)))
        else:
            ring0.append(bm.verts.new((u, v, 0.0)))
            ring1.append(bm.verts.new((u, v, depth)))
    n = len(pts)
    if upright:
        bm.faces.new(ring0)
        bm.faces.new(list(reversed(ring1)))
    else:
        bm.faces.new(list(reversed(ring0)))
        bm.faces.new(ring1)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    for p in me.polygons:
        p.use_smooth = True
    o.data.materials.append(mat)
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 3
        bv.limit_method = "ANGLE"
        bv.angle_limit = math.radians(30)
        bv.harden_normals = False
    sm = o.modifiers.new("smooth", "NODES")
    try:
        sm.node_group = smooth_group()
    except Exception:
        o.modifiers.remove(sm)
    return o


_SG = None


def smooth_group():
    """角度で面をなめらかにする（Smooth by Angle と同じ）"""
    global _SG
    if _SG:
        return _SG
    ng = bpy.data.node_groups.new("SmoothAngle", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = ng.nodes.new("NodeGroupInput")
    go = ng.nodes.new("NodeGroupOutput")
    ea = ng.nodes.new("GeometryNodeInputMeshEdgeAngle")
    cmp = ng.nodes.new("FunctionNodeCompare")
    cmp.data_type = "FLOAT"
    cmp.operation = "LESS_EQUAL"
    cmp.inputs[1].default_value = math.radians(35)
    ng.links.new(ea.outputs["Unsigned Angle"], cmp.inputs[0])
    sss = ng.nodes.new("GeometryNodeSetShadeSmooth")
    sss.domain = "EDGE"
    ng.links.new(gi.outputs[0], sss.inputs["Geometry"])
    ng.links.new(cmp.outputs[0], sss.inputs["Shade Smooth"])
    sf = ng.nodes.new("GeometryNodeSetShadeSmooth")
    sf.domain = "FACE"
    ng.links.new(sss.outputs[0], sf.inputs["Geometry"])
    ng.links.new(sf.outputs[0], go.inputs[0])
    _SG = ng
    return ng


def box(name, size, loc, mat, bevel=0.001):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat)
    if bevel:
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 3
    return o


def cyl(name, r, depth, loc, mat, rot=(0, 0, 0), verts=96):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def keys(o, f, loc=None, rot=None):
    if loc is not None:
        o.location = loc
        o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler = rot
        o.keyframe_insert("rotation_euler", frame=f)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, NFR
sc.render.fps = FPS

# ---------------------------------------------------------------- 背景・台
world = bpy.data.worlds.new("World")
sc.world = world
world.use_nodes = True
wn, wl = world.node_tree.nodes, world.node_tree.links
for n in list(wn):
    wn.remove(n)
bg = wn.new("ShaderNodeBackground")
bg.inputs["Color"].default_value = (0.012, 0.013, 0.017, 1)
bg.inputs["Strength"].default_value = 1.0
wo = wn.new("ShaderNodeOutputWorld")
wl.new(bg.outputs[0], wo.inputs[0])

bpy.ops.mesh.primitive_plane_add(size=1.0, location=(4.5, 0, 0))
table = bpy.context.active_object
table.name = "Table"
table.scale = (16, 6, 1)
bpy.ops.object.transform_apply(scale=True)
m, nd, lk = new_mat("Table")
bs = nd.new("ShaderNodeBsdfPrincipled")
tc = nd.new("ShaderNodeTexCoord")
nz = nd.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 90.0
nz.inputs["Detail"].default_value = 8.0
cr = nd.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].color = (0.020, 0.020, 0.022, 1)
cr.color_ramp.elements[1].color = (0.045, 0.044, 0.046, 1)
lk.new(tc.outputs["Object"], nz.inputs["Vector"])
lk.new(nz.outputs["Fac"], cr.inputs["Fac"])
lk.new(cr.outputs["Color"], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.62
bump = nd.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = 0.08
lk.new(nz.outputs["Fac"], bump.inputs["Height"])
lk.new(bump.outputs["Normal"], bs.inputs["Normal"])
o_ = nd.new("ShaderNodeOutputMaterial")
lk.new(bs.outputs[0], o_.inputs[0])
table.data.materials.append(m)

# ---------------------------------------------------------------- 材質
maple = wood("Maple", (0.55, 0.38, 0.20), (0.80, 0.62, 0.38), 9.0, rings=5.0)
walnut = wood("Walnut", (0.10, 0.05, 0.025), (0.28, 0.15, 0.07), 6.0, rings=7.0, rough=0.35, coat=0.45)
steel = principled("Steel", (0.55, 0.56, 0.58), 0.32, metallic=1.0)
orange = principled("AcrylOrange", (0.95, 0.32, 0.05), 0.08, coat=0.6, emit=(0.95, 0.3, 0.05), emit_k=0.15)
blue = principled("AcrylBlue", (0.06, 0.36, 0.95), 0.08, coat=0.6, emit=(0.06, 0.32, 0.9), emit_k=0.12)
white = principled("White", (0.92, 0.92, 0.90), 0.5)
dotred = principled("Dot", (0.9, 0.05, 0.03), 0.4, emit=(1.0, 0.08, 0.03), emit_k=1.5)
tape_w = principled("TapeW", (0.85, 0.85, 0.82), 0.7)
tape_y = principled("TapeY", (0.95, 0.70, 0.12), 0.6)
frost = walnut
laser = principled("Laser", (1.0, 0.05, 0.02), 0.5, emit=(1.0, 0.06, 0.02), emit_k=8.0)
ink = principled("Ink", (0.95, 0.95, 0.92), 0.4, emit=(1.0, 0.96, 0.85), emit_k=2.2)

PTS = plan.outline(64)[0]
CIRC = [(W / 2 * math.cos(a), W / 2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 192, endpoint=False)]
NS = 60   # 回転の目印（白い線）の太さなどの単位の分母

# ---------------------------------------------------------------- A: コロと板
RA = Vector((*plan.RIG_A, 0))
RL = 0.36
BOARD_T = 0.022
rollers = []
for j in range(3):
    o = prism(f"Roller{j}", PTS, RL, True, maple, bevel=0.0025)
    rollers.append(o)
    # 前の面の重心に赤い点（中心が上下する様子）
    d = cyl(f"RollerDot{j}", 0.0045, 0.002, (0, -RL / 2 - 0.0008, 0), dotred, rot=(math.pi / 2, 0, 0), verts=48)
    d.parent = o
bl = E["rollers"]["board_len"]
board = box("Board", (bl, 0.42, BOARD_T), (0, 0, 0), walnut, bevel=0.002)
# レーザーの線（B の場面だけ）: 板の下面の高さ
las = box("LaserLine", (2.4, 0.003, 0.003), (RA.x, -0.25, W), laser, bevel=0)
las.visible_shadow = False
las.visible_diffuse = False
las.visible_glossy = False

for f in range(1, NFR + 1):
    t = tv_of(f)
    bx, rs, _ = plan.rollers_at(t)
    keys(board, f, loc=(RA.x + bx, RA.y, W + BOARD_T / 2))
    for o, (x, z, ang) in zip(rollers, rs):
        keys(o, f, loc=(RA.x + x, RA.y, z), rot=(0, -ang, 0))
    shot = plan.shot_at(t)["id"]
    las.hide_render = shot != "B_side"
    las.keyframe_insert("hide_render", frame=f)

# ---------------------------------------------------------------- C/D: 定規の間で回す
RC = Vector((*plan.RIG_C, 0))
PL_T = 0.008
plate_c = prism("PlateC", PTS, PL_T, False, orange, bevel=0.0012)
RUL_W, RUL_L, RUL_T = 0.032, 0.36, 0.004
tick_mat = principled("TickM", (0.02, 0.02, 0.02), 0.6)
for sgn in (1, -1):
    r_ = box(f"Ruler{sgn}", (RUL_L, RUL_W, RUL_T), (RC.x, RC.y + sgn * (W / 2 + RUL_W / 2), RUL_T / 2), steel, bevel=0.0006)
    # 目盛り（1cm ごと、5cm ごとに長く）
    for k in range(-17, 18):
        ln = 0.009 if k % 5 == 0 else 0.005
        y_in = RC.y + sgn * (W / 2 + ln / 2)
        box(f"Tick{sgn}_{k}", (0.0007, ln, 0.0003), (RC.x + k * 0.01, y_in, RUL_T + 0.00015), tick_mat, bevel=0)
for f in range(1, NFR + 1):
    x, y, ang = plan.caliper_at(tv_of(f))
    keys(plate_c, f, loc=(RC.x + x, RC.y + y, 0.0), rot=(0, 0, ang))

# ---------------------------------------------------------------- E: 円と転がりくらべ
RE = Vector((*plan.RIG_E, 0))
DISC_T = 0.026
disc_r = prism("RaceReuleaux", PTS, DISC_T, True, orange, bevel=0.0018)
disc_c = prism("RaceCircle", CIRC, DISC_T, True, blue, bevel=0.0018)
for o in (disc_r, disc_c):
    # 回る様子が見える白い線（前の面、重心から上へ）
    s_ = box(o.name + "Mark", (0.004, 0.0012, W * 0.40), (0, -DISC_T / 2 - 0.0005, W * 0.20), white, bevel=0)
    s_.parent = o
for x_, mat in ((0.0, tape_w), (math.pi * W, tape_y)):
    box(f"Tape{x_:.2f}", (0.010, 0.40, 0.0006), (RE.x + x_, RE.y, 0.0003), mat, bevel=0)
for f in range(1, NFR + 1):
    (ccx, cang), (rcx, rcz, rang) = plan.race_at(tv_of(f))
    keys(disc_c, f, loc=(RE.x + ccx, RE.y + plan.LANE_E["circle"], W / 2), rot=(0, -cang, 0))
    keys(disc_r, f, loc=(RE.x + rcx, RE.y + plan.LANE_E["reuleaux"], rcz), rot=(0, -rang, 0))

# ---------------------------------------------------------------- F: 正方形の中で回す
RF = Vector((*plan.RIG_F, 0))
FR_T, FR_O = 0.012, 0.21
for i, (cx_, cy_, sx, sy) in enumerate((((W + FR_O) / 4, 0, (FR_O - W) / 2, FR_O), (-(W + FR_O) / 4, 0, (FR_O - W) / 2, FR_O),
                                        (0, (W + FR_O) / 4, W, (FR_O - W) / 2), (0, -(W + FR_O) / 4, W, (FR_O - W) / 2))):
    box(f"Frame{i}", (sx, sy, FR_T), (RF.x + cx_, RF.y + cy_, FR_T / 2), frost, bevel=0.0008)
rotor = prism("Rotor", PTS, 0.007, False, orange, bevel=0.0012)
pen = cyl("Pen", 0.0028, 0.010, (0, 0, 0), white, verts=32)
a0, a1 = E["drill"]["spin"]
NTR = 900
trace = []
for i in range(NTR + 1):
    t = a0 + (a1 - a0) * i / NTR
    x, y, ang = plan.drill_at(t)
    v = plan.rot(plan.verts()[0][None], ang)[0]
    trace.append((RF.x + x + v[0], RF.y + y + v[1], 0.0006))
cu = bpy.data.curves.new("Trace", "CURVE")
cu.dimensions = "3D"
sp = cu.splines.new("POLY")
sp.points.add(len(trace) - 1)
for p_, c_ in zip(sp.points, trace):
    p_.co = (*c_, 1)
cu.bevel_depth = 0.0011
cu.bevel_resolution = 2
cu.bevel_factor_mapping_end = "SEGMENTS"
tr = link(bpy.data.objects.new("Trace", cu))
tr.data.materials.append(ink)
for f in range(1, NFR + 1):
    t = tv_of(f)
    x, y, ang = plan.drill_at(t)
    keys(rotor, f, loc=(RF.x + x, RF.y + y, 0.0), rot=(0, 0, ang))
    v = plan.rot(plan.verts()[0][None], ang)[0]
    # ペンは頂点から少し内側に立てる
    vin = v * (1 - 0.03)
    keys(pen, f, loc=(RF.x + x + vin[0], RF.y + y + vin[1], 0.007 + 0.005))
    cu.bevel_factor_end = clamp((t - a0) / (a1 - a0))
    cu.keyframe_insert("bevel_factor_end", frame=f)

# ---------------------------------------------------------------- 照明（場面ごとに、同じ組み合わせ）
def area(name, loc, target, size, energy, col, sy=None):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE"
    ld.size = size
    ld.size_y = sy or size
    ld.energy = energy
    ld.color = col
    o = link(bpy.data.objects.new(name, ld))
    o.location = loc
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
    return o


for nm, c0, k in (("A", RA, 2.2), ("C", RC, 1.0), ("E", RE, 1.2), ("F", RF, 0.9)):
    area(f"Key{nm}", c0 + Vector((-0.9, -1.0, 1.3)) * k, c0, 0.8 * k, 30 * k * k, (1.0, 0.92, 0.82), 0.5 * k)
    area(f"Rim{nm}", c0 + Vector((0.9, 1.1, 0.6)) * k, c0, 1.0 * k, 26 * k * k, (0.70, 0.82, 1.0), 0.25 * k)
    area(f"Top{nm}", c0 + Vector((0.0, 0.5, 1.6)) * k, c0, 1.0 * k, 6 * k * k, (1.0, 1.0, 1.0), 0.4 * k)

# ---------------------------------------------------------------- カメラ
def look_quat(loc, target):
    d = Vector(target) - Vector(loc)
    return d.to_track_quat("-Z", "Y")


def drift(tv, amp, freq=0.15, seed=0.0):
    p = Vector((tv * freq, seed, 7.7))
    return Vector((noise.noise(p), noise.noise(p + Vector((5.1, 0, 0))), noise.noise(p + Vector((0, 9.7, 0))))) * amp


def orbit(target, az, el, dist):
    t = Vector(target)
    a, e = math.radians(az), math.radians(el)
    return t + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * dist


def mid_roller_x(tv):
    return RA.x + plan.rollers_at(tv)[1][1][0]


def cam_A(tv, u):     # 斜め前の低い位置から。板の動きを少し追う
    e = ease(u)
    tgt = Vector((lerp(-0.30, 0.05, ease((tv - 1.5) / 7.0)), 0.0, lerp(0.06, 0.07, e)))
    return dict(loc=orbit(tgt, lerp(-58, -70, e), lerp(12, 16, e), lerp(1.15, 1.0, e)), target=tgt, lens=38, fd=None)


def cam_B(tv, u):     # 真横（レーザーの線の高さ）。コロの重心が上下する
    x = mid_roller_x(tv)
    return dict(loc=Vector((x, -2.0, 0.075)), target=Vector((x, 0, -0.06)), lens=62, fd=None)


def cam_G(tv, u):
    e = ease(u)
    tgt = Vector((lerp(0.15, -0.05, e), 0.0, 0.06))
    return dict(loc=orbit(tgt, lerp(-40, -55, e), lerp(30, 24, e), lerp(1.55, 1.40, e)), target=tgt, lens=40, fd=None)


def cam_E(tv, u):
    e = ease(u)
    tgt = Vector((RE.x + 0.16, RE.y, 0.04))
    return dict(loc=orbit(tgt, lerp(-93, -89, e), lerp(42, 40, e), lerp(1.04, 0.98, e)), target=tgt, lens=45, fd=None)


CAMS = {"A_open": cam_A, "B_side": cam_B, "E_race": cam_E, "G_end": cam_G}

SENSOR = 36.0
for s in E["shots"]:
    cd = bpy.data.cameras.new(f"Cam_{s['id']}")
    cd.sensor_fit = "AUTO"
    cd.sensor_width = SENSOR
    cd.clip_start = 0.01
    cd.clip_end = 60
    cam = link(bpy.data.objects.new(f"Cam_{s['id']}", cd))
    f0 = int(round(s["t0"] * FPS)) + 1
    f1 = int(round(s["t1"] * FPS))
    if s["id"] in plan.ORTHO:
        cx, cy, scale = plan.ORTHO[s["id"]]
        cd.type = "ORTHO"
        cd.ortho_scale = scale
        cam.location = (cx, cy, 1.5)
        cam.rotation_mode = "QUATERNION"
        cam.rotation_quaternion = Quaternion((1, 0, 0, 0))
    else:
        for f in range(f0, f1 + 1):
            tv = tv_of(f)
            u = (f - f0) / max(1, f1 - f0)
            c = CAMS[s["id"]](tv, u)
            dist = (c["loc"] - c["target"]).length
            loc = c["loc"] + drift(tv, 0.010 * dist, seed=f0 * 0.01)
            cam.location = loc
            cam.rotation_mode = "QUATERNION"
            cam.rotation_quaternion = look_quat(loc, c["target"])
            cd.lens = c["lens"]
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_quaternion", frame=f)
            cd.keyframe_insert("lens", frame=f)
    mk = sc.timeline_markers.new(s["id"], frame=f0)
    mk.camera = cam
    if f0 == 1:
        sc.camera = cam


def set_interp(id_, mode="LINEAR"):
    ad = getattr(id_, "animation_data", None)
    if not ad or not ad.action:
        return
    try:
        fcs = ad.action.fcurves
    except AttributeError:
        fcs = [fc for l in ad.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
    for fc in fcs:
        m_ = "CONSTANT" if fc.data_path == "hide_render" else mode
        for k in fc.keyframe_points:
            k.interpolation = m_


for o in bpy.data.objects:
    set_interp(o)
for c in bpy.data.cameras:
    set_interp(c)
set_interp(cu)

# ---------------------------------------------------------------- レンダー設定
r = sc.render
r.engine = "CYCLES"
r.resolution_x, r.resolution_y = WPX, HPX
r.resolution_percentage = 30 if PREVIEW else 100
r.use_motion_blur = True
r.motion_blur_shutter = 0.5
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "8"
cy_ = sc.cycles
cy_.device = "CPU"
cy_.samples = 16 if PREVIEW else SPP
cy_.use_adaptive_sampling = True
cy_.adaptive_threshold = 0.03
cy_.use_denoising = True
cy_.denoiser = "OPENIMAGEDENOISE"
cy_.denoising_input_passes = "RGB_ALBEDO_NORMAL"
cy_.max_bounces = 6
cy_.diffuse_bounces = 2
cy_.glossy_bounces = 3
cy_.transmission_bounces = 4
cy_.transparent_max_bounces = 4
cy_.volume_bounces = 0
cy_.caustics_reflective = False
cy_.caustics_refractive = False
cy_.sample_clamp_indirect = 4.0
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except TypeError:
    pass
sc.view_settings.exposure = arg("exposure", 0.0)

sc.use_nodes = True
nt = sc.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
rl = nt.nodes.new("CompositorNodeRLayers")
gl = nt.nodes.new("CompositorNodeGlare")
gl.glare_type = "FOG_GLOW"
gl.quality = "HIGH"
gl.mix = -0.8
gl.threshold = 1.5
gl.size = 7
comp = nt.nodes.new("CompositorNodeComposite")
nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
nt.links.new(gl.outputs["Image"], comp.inputs["Image"])

sc["cut_frames"] = sorted(int(round(s["t1"] * FPS)) for s in E["shots"])
out = ROOT / "data" / ("reuleaux_preview.blend" if PREVIEW else "reuleaux.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
