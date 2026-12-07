"""「砂をのせた板を、音でふるわせると？」（クラドニ図形）の Blender シーンを組み立てて data/chladni.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

暗いスタジオの台の上に、加振器（スピーカーのような装置）と、その軸の先にねじで留めた黒い金属の正方形の板。
板の上に砂粒 6 万個。砂粒の位置と板の曲がりはここでは焼き込まず、レンダリングの各フレームの直前に
blender/hook.py が rt.py（砂のシミュレーション）を進めて書き込む。
"""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector, Quaternion, noise

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402
import rt    # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in ARGS


def arg(name, default):
    for a in ARGS:
        if a.startswith(f"--{name}="):
            return float(a.split("=", 1)[1])
    return default


SPP = int(arg("spp", 40))
E = plan.E
FPS = plan.FPS
NFR = plan.NF
W, H = 1080, 1920
PL = rt.PLATE
TH = 0.0016              # 板の厚さ
NG = rt.N_GRAIN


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


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, NFR
sc.render.fps = FPS

# ---------------------------------------------------------------- 背景（暗いスタジオ）
world = bpy.data.worlds.new("World")
sc.world = world
world.use_nodes = True
wn, wl = world.node_tree.nodes, world.node_tree.links
for n in list(wn):
    wn.remove(n)
bg = wn.new("ShaderNodeBackground")
bg.inputs["Color"].default_value = (0.010, 0.012, 0.016, 1)
bg.inputs["Strength"].default_value = 1.0
wo = wn.new("ShaderNodeOutputWorld")
wl.new(bg.outputs[0], wo.inputs[0])

# ---------------------------------------------------------------- 台（ざらっとした暗いグレー）
TZ = -0.150
bpy.ops.mesh.primitive_plane_add(size=6.0, location=(0, 0, TZ))
table = bpy.context.active_object
table.name = "Table"
m, nd, lk = new_mat("Table")
bs = nd.new("ShaderNodeBsdfPrincipled")
tc = nd.new("ShaderNodeTexCoord")
nz = nd.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 60.0
nz.inputs["Detail"].default_value = 8.0
cr = nd.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].color = (0.008, 0.008, 0.009, 1)
cr.color_ramp.elements[1].color = (0.022, 0.021, 0.020, 1)
lk.new(tc.outputs["Object"], nz.inputs["Vector"])
lk.new(nz.outputs["Fac"], cr.inputs["Fac"])
lk.new(cr.outputs["Color"], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.75
bump = nd.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = 0.12
lk.new(nz.outputs["Fac"], bump.inputs["Height"])
lk.new(bump.outputs["Normal"], bs.inputs["Normal"])
out = nd.new("ShaderNodeOutputMaterial")
lk.new(bs.outputs[0], out.inputs[0])
table.data.materials.append(m)

# ---------------------------------------------------------------- 加振器と軸
def metal(name, col, rough, metallic=1.0):
    m, nd, lk = new_mat(name)
    b = nd.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    o = nd.new("ShaderNodeOutputMaterial")
    lk.new(b.outputs[0], o.inputs[0])
    return m


steel = metal("Steel", (0.80, 0.80, 0.82), 0.22)
blackbody = metal("ShakerBody", (0.025, 0.025, 0.028), 0.45, 0.2)
SH_TOP = -0.075
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.075, depth=SH_TOP - TZ, location=(0, 0, (SH_TOP + TZ) / 2))
shaker = bpy.context.active_object
shaker.name = "Shaker"
shaker.data.materials.append(blackbody)
bv = shaker.modifiers.new("bevel", "BEVEL")
bv.width = 0.004
bv.segments = 4
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.052, depth=0.006, location=(0, 0, SH_TOP + 0.003))
ring = bpy.context.active_object
ring.name = "ShakerRing"
ring.data.materials.append(steel)
bv = ring.modifiers.new("bevel", "BEVEL")
bv.width = 0.0015
bv.segments = 3
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.004, depth=-TH - SH_TOP, location=(0, 0, (SH_TOP - TH) / 2))
rod = bpy.context.active_object
rod.name = "Rod"
rod.data.materials.append(steel)
bpy.ops.object.shade_smooth()
# 板を留めるナットと座金
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.0085, depth=0.0012, location=(0, 0, 0.0006))
washer = bpy.context.active_object
washer.name = "Washer"
washer.data.materials.append(steel)
bv = washer.modifiers.new("bevel", "BEVEL")
bv.width = 0.0003
bv.segments = 2
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0062, depth=0.0045, location=(0, 0, 0.0012 + 0.00225))
nut = bpy.context.active_object
nut.name = "Nut"
nut.data.materials.append(steel)
bv = nut.modifiers.new("bevel", "BEVEL")
bv.width = 0.0005
bv.segments = 3
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0035, depth=0.0025, location=(0, 0, 0.0057 + 0.0012))
bolt = bpy.context.active_object
bolt.name = "BoltTip"
bolt.data.materials.append(steel)
bpy.ops.object.shade_smooth()

# ---------------------------------------------------------------- 板（上面の格子を毎フレーム曲げる・ゆれの大きさを属性 w に入れる）
NSUB = 120 if PREVIEW else 240
bpy.ops.mesh.primitive_grid_add(x_subdivisions=NSUB, y_subdivisions=NSUB, size=PL, location=(0, 0, 0))
plate = bpy.context.active_object
plate.name = "Plate"
pm = plate.data
pm.attributes.new("w", "FLOAT", "POINT")
so = plate.modifiers.new("solid", "SOLIDIFY")
so.thickness = TH
so.offset = -1.0
so.use_even_offset = True
bv = plate.modifiers.new("bevel", "BEVEL")
bv.width = 0.0005
bv.segments = 2
bv.limit_method = "ANGLE"
plate.cycles.use_motion_blur = False

m, nd, lk = new_mat("Plate")
b = nd.new("ShaderNodeBsdfPrincipled")
b.inputs["Base Color"].default_value = (0.012, 0.012, 0.014, 1)
b.inputs["Metallic"].default_value = 0.55
b.inputs["Roughness"].default_value = 0.30
b.inputs["Coat Weight"].default_value = 0.35
b.inputs["Coat Roughness"].default_value = 0.08
# 細かい磨き跡（ほんの少しだけ粗さを揺らす）
tc = nd.new("ShaderNodeTexCoord")
mp = nd.new("ShaderNodeMapping")
mp.inputs["Scale"].default_value = (1.0, 260.0, 1.0)
lk.new(tc.outputs["Object"], mp.inputs["Vector"])
nz = nd.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 40.0
nz.inputs["Detail"].default_value = 4.0
lk.new(mp.outputs["Vector"], nz.inputs["Vector"])
rmap = nd.new("ShaderNodeMapRange")
rmap.inputs["To Min"].default_value = 0.22
rmap.inputs["To Max"].default_value = 0.40
lk.new(nz.outputs["Fac"], rmap.inputs["Value"])
lk.new(rmap.outputs["Result"], b.inputs["Roughness"])
# 説明用の色: ゆれない線＝水色、大きくゆれる場所＝オレンジ
at = nd.new("ShaderNodeAttribute")
at.attribute_name = "w"
ab = nd.new("ShaderNodeMath")
ab.operation = "ABSOLUTE"
lk.new(at.outputs["Fac"], ab.inputs[0])
ramp = nd.new("ShaderNodeValToRGB")
el = ramp.color_ramp.elements
el[0].position = 0.0
el[0].color = (0.25, 0.85, 1.0, 1)
el[1].position = 1.0
el[1].color = (0.9, 0.30, 0.04, 1)
for pos, col in ((0.035, (0.25, 0.85, 1.0, 1)), (0.09, (0.0, 0.0, 0.0, 1)), (0.45, (0.30, 0.07, 0.01, 1))):
    e_ = el.new(pos)
    e_.color = col
lk.new(ab.outputs[0], ramp.inputs["Fac"])
ovv = nd.new("ShaderNodeValue")
ovv.name = "Overlay"
ovv.label = "Overlay"
ovv.outputs[0].default_value = 0.0
emi = nd.new("ShaderNodeMath")
emi.operation = "MULTIPLY"
lk.new(ovv.outputs[0], emi.inputs[0])
emi.inputs[1].default_value = 0.7
lk.new(ramp.outputs["Color"], b.inputs["Emission Color"])
lk.new(emi.outputs[0], b.inputs["Emission Strength"])
o_ = nd.new("ShaderNodeOutputMaterial")
lk.new(b.outputs[0], o_.inputs[0])
plate.data.materials.append(m)
plate_mat = m
for f in range(1, NFR + 1):
    st = plan.at(tv_of(f))
    ovv.outputs[0].default_value = st["dk"]
    ovv.outputs[0].keyframe_insert("default_value", frame=f)

# ---------------------------------------------------------------- 砂粒（点の位置は hook.py が毎フレーム書き込む）
sm = bpy.data.meshes.new("Sand")
sm.vertices.add(NG)
xyz0 = np.zeros((NG, 3), np.float32)
xyz0[:, :2] = (np.random.default_rng(1).random((NG, 2)) - 0.5) * PL
xyz0[:, 2] = rt.R
sm.vertices.foreach_set("co", xyz0.ravel())
sm.update()
sand = link(bpy.data.objects.new("Sand", sm))
sand.cycles.use_motion_blur = False

ng = bpy.data.node_groups.new("Grains", "GeometryNodeTree")
ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
gn, gl_ = ng.nodes, ng.links
gi = gn.new("NodeGroupInput")
go = gn.new("NodeGroupOutput")
m2p = gn.new("GeometryNodeMeshToPoints")
gl_.new(gi.outputs[0], m2p.inputs["Mesh"])
ico = gn.new("GeometryNodeMeshIcoSphere")
ico.inputs["Radius"].default_value = 1.0
ico.inputs["Subdivisions"].default_value = 1
iop = gn.new("GeometryNodeInstanceOnPoints")
gl_.new(m2p.outputs[0], iop.inputs["Points"])
gl_.new(ico.outputs["Mesh"], iop.inputs["Instance"])
rr = gn.new("FunctionNodeRandomValue")
rr.data_type = "FLOAT_VECTOR"
rr.inputs["Min"].default_value = (0, 0, 0)
rr.inputs["Max"].default_value = (6.3, 6.3, 6.3)
rr.inputs["Seed"].default_value = 3
gl_.new(rr.outputs["Value"], iop.inputs["Rotation"])
rs = gn.new("FunctionNodeRandomValue")
rs.data_type = "FLOAT_VECTOR"
rs.inputs["Min"].default_value = (rt.R * 0.75, rt.R * 0.70, rt.R * 0.55)
rs.inputs["Max"].default_value = (rt.R * 1.30, rt.R * 1.15, rt.R * 0.95)
rs.inputs["Seed"].default_value = 5
gl_.new(rs.outputs["Value"], iop.inputs["Scale"])
sma = gn.new("GeometryNodeSetMaterial")
gl_.new(iop.outputs[0], sma.inputs["Geometry"])
gl_.new(sma.outputs[0], go.inputs[0])
md = sand.modifiers.new("grains", "NODES")
md.node_group = ng

m, nd, lk = new_mat("Sand")
b = nd.new("ShaderNodeBsdfPrincipled")
oi = nd.new("ShaderNodeObjectInfo")
cr = nd.new("ShaderNodeValToRGB")
el = cr.color_ramp.elements
el[0].color = (0.50, 0.40, 0.28, 1)
el[1].color = (0.95, 0.88, 0.74, 1)
e_ = el.new(0.55)
e_.color = (0.82, 0.70, 0.52, 1)
lk.new(oi.outputs["Random"], cr.inputs["Fac"])
lk.new(cr.outputs["Color"], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.55
b.inputs["Specular IOR Level"].default_value = 0.35
o_ = nd.new("ShaderNodeOutputMaterial")
lk.new(b.outputs[0], o_.inputs[0])
sma.inputs["Material"].default_value = m

# ---------------------------------------------------------------- 照明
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


# 低い角度からの光で、砂粒の影と立体感を出す。真上には光を置かない（黒い板が灰色に映るので）
area("Key", (-0.62, -0.50, 0.30), (0, 0, 0), 0.40, 14, (1.0, 0.92, 0.82), 0.22)
area("Rim", (0.65, 0.62, 0.22), (0, 0, 0), 0.6, 9, (0.70, 0.82, 1.0), 0.12)
# 板に映り込む細長いソフトボックス（斜めから見たときの反射の帯）
area("Strip", (0.0, 0.95, 0.65), (0, 0, 0), 1.2, 3.5, (0.9, 0.95, 1.0), 0.08)

# ---------------------------------------------------------------- カメラ
def look_quat(loc, target, roll=0.0):
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat("-Z", "Y")
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    return q


def drift(tv, amp, freq=0.15, seed=0.0):
    p = Vector((tv * freq, seed, 7.7))
    return Vector((noise.noise(p), noise.noise(p + Vector((5.1, 0, 0))), noise.noise(p + Vector((0, 9.7, 0))))) * amp


def orbit(target, az, el, dist):
    t = Vector(target)
    a, e = math.radians(az), math.radians(el)
    return t + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * dist


def top(az, dist, tgt=(0, 0, 0)):
    """真上から（az は画面の上がどちらを向くか）"""
    return orbit(tgt, az, 89.0, dist)


def P(u, v):
    """板の座標 (0〜1) → 場所"""
    return Vector(((u - 0.5) * PL, (v - 0.5) * PL, 0.0))


def cam_A(tv, u):   # 斜め低くから → 真上へ
    e = smoother(clamp((tv - 4.2) / 6.0))
    tgt = vlerp((0.0, 0.01, 0.0), (0, 0, 0), e)
    return dict(loc=orbit(tgt, lerp(-112, -90, e) + 4 * u, lerp(24, 89, e), lerp(0.55, 0.80, e)), target=tgt, lens=lerp(50, 45, e), fd=None)


def cam_B(tv, u):
    e = smooth(u)
    return dict(loc=top(lerp(-90, -78, e), lerp(0.80, 0.72, e)), target=Vector((0, 0, 0)), lens=45, fd=None)


def cam_C(tv, u):   # 説明: 斜めから、板を大きく曲げて見せる
    e = smooth(u)
    return dict(loc=orbit((0, 0, 0.0), lerp(-128, -100, e), lerp(30, 34, e), lerp(0.78, 0.70, e)),
                target=Vector((0, 0, -0.01)), lens=42, fd=None)


def cam_D(tv, u):   # 接写: 砂がはねて線に集まる
    e = smooth(u)
    tgt = vlerp(P(0.66, 0.50), P(0.64, 0.53), e)
    return dict(loc=orbit(tgt, lerp(-150, -138, e), lerp(26, 30, e), lerp(0.14, 0.125, e)), target=tgt, lens=70, fd=14.0)


def cam_E(tv, u):
    e = smooth(u)
    return dict(loc=top(lerp(-90, -100, e), lerp(0.74, 0.78, e)), target=Vector((0, 0, 0)), lens=45, fd=None)


def cam_F(tv, u):
    e = smooth(u)
    return dict(loc=orbit((0, 0, 0), lerp(-70, -30, e), lerp(48, 58, e), lerp(0.90, 0.84, e)),
                target=Vector((0, 0.0, 0)), lens=42, fd=None)


def cam_G(tv, u):   # 低い角度から、砂の線の連なり
    e = smooth(u)
    tgt = vlerp(P(0.50, 0.42), P(0.55, 0.46), e)
    return dict(loc=orbit(tgt, lerp(-100, -84, e), lerp(14, 17, e), lerp(0.30, 0.27, e)), target=tgt, lens=55, fd=11.0)


def cam_H(tv, u):
    e = smoother(clamp(u * 1.4))
    return dict(loc=orbit((0, 0, 0), lerp(-60, -90, e), lerp(50, 89, e), lerp(0.70, 0.84, e)), target=Vector((0, 0, 0)),
                lens=45, fd=None)


CAMS = {"A_open": cam_A, "B_second": cam_B, "C_explain": cam_C, "D_macro": cam_D, "E_higher": cam_E,
        "F_name": cam_F, "G_violin": cam_G, "H_end": cam_H}

SENSOR = 36.0
for s in E["shots"]:
    cd = bpy.data.cameras.new(f"Cam_{s['id']}")
    cd.sensor_fit = "AUTO"
    cd.sensor_width = SENSOR
    cd.clip_start = 0.005
    cd.clip_end = 50
    cam = link(bpy.data.objects.new(f"Cam_{s['id']}", cd))
    f0 = int(round(s["t0"] * FPS)) + 1
    f1 = int(round(s["t1"] * FPS))
    for f in range(f0, f1 + 1):
        tv = tv_of(f)
        u = (f - f0) / max(1, f1 - f0)
        c = CAMS[s["id"]](tv, u)
        dist = (c["loc"] - c["target"]).length
        loc = c["loc"] + drift(tv, 0.012 * dist, seed=f0 * 0.01)
        q = look_quat(loc, c["target"])
        cam.location = loc
        cam.rotation_mode = "QUATERNION"
        cam.rotation_quaternion = q
        cd.lens = c["lens"]
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cd.keyframe_insert("lens", frame=f)
        if c["fd"]:
            cd.dof.use_dof = True
            cd.dof.aperture_fstop = c["fd"]
            cd.dof.focus_distance = (loc - c["target"]).length
            cd.dof.keyframe_insert("focus_distance", frame=f)
    mk = sc.timeline_markers.new(s["id"], frame=f0)
    mk.camera = cam
    if f0 == 1:
        sc.camera = cam


def set_interp(id_):
    ad = getattr(id_, "animation_data", None)
    if not ad or not ad.action:
        return
    try:
        fcs = ad.action.fcurves
    except AttributeError:
        fcs = [fc for l in ad.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


for o in bpy.data.objects:
    set_interp(o)
for c in bpy.data.cameras:
    set_interp(c)
set_interp(plate_mat.node_tree)

# ---------------------------------------------------------------- レンダー設定
r = sc.render
r.engine = "CYCLES"
r.resolution_x, r.resolution_y = W, H
r.resolution_percentage = 30 if PREVIEW else 100
r.use_motion_blur = True
r.motion_blur_shutter = 0.5
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "8"
r.use_persistent_data = False      # 砂のメッシュを毎フレーム書き換えるので
cy_ = sc.cycles
cy_.device = "CPU"
cy_.samples = SPP
cy_.use_adaptive_sampling = True
cy_.adaptive_threshold = 0.03
cy_.use_denoising = True
cy_.denoiser = "OPENIMAGEDENOISE"
cy_.denoising_input_passes = "RGB_ALBEDO_NORMAL"
cy_.denoising_prefilter = "ACCURATE"
cy_.max_bounces = 4
cy_.diffuse_bounces = 2
cy_.glossy_bounces = 2
cy_.transmission_bounces = 0
cy_.transparent_max_bounces = 4
cy_.volume_bounces = 0
cy_.caustics_reflective = False
cy_.caustics_refractive = False
cy_.sample_clamp_indirect = 4.0
cy_.filter_width = 1.2
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except TypeError:
    pass
sc.view_settings.exposure = arg("exposure", 0.45)

sc.use_nodes = True
nt = sc.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
rl = nt.nodes.new("CompositorNodeRLayers")
gl = nt.nodes.new("CompositorNodeGlare")
gl.glare_type = "FOG_GLOW"
gl.quality = "HIGH"
gl.mix = -0.75
gl.threshold = 1.2
gl.size = 8
comp = nt.nodes.new("CompositorNodeComposite")
nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
nt.links.new(gl.outputs["Image"], comp.inputs["Image"])
for mt in bpy.data.materials:
    mt.cycles.emission_sampling = "NONE"

sc["cut_frames"] = sorted(int(round(s["t1"] * FPS)) for s in E["shots"])
out = ROOT / "data" / ("chladni_preview.blend" if PREVIEW else "chladni.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
