"""キネティック・ライト彫刻（441 個の光る玉・24 秒ループ）の Blender シーンを作って data/lights.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

暗い部屋。天井の黒い板から細いワイヤーで 21×21 の光る玉を吊り、高さと色を plan.py の式から毎フレーム焼き込む。
床は黒い鏡のような塗装で、光が映り込む。光のにじみはコンポジットのグレアで足す。
"""
import bpy
import math
import sys
from pathlib import Path
from mathutils import Vector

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


FPS = plan.FPS
NFR = int(round(plan.LOOP * FPS))
NG = plan.NG

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start = 1
sc.frame_end = NFR


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def principled(name, col, rough, metal=0.0, coat=0.0):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    return m


# ---------------------------------------------------------------- 床（黒い鏡面塗装に、ごく弱いムラ）
m_floor, nd, ln = new_mat("FloorBlack")
b = nd["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.006, 0.006, 0.007, 1)
nz = nd.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 3.0
nz.inputs["Detail"].default_value = 6
mr = nd.new("ShaderNodeMapRange")
mr.inputs["To Min"].default_value = 0.04
mr.inputs["To Max"].default_value = 0.14
ln.new(nz.outputs["Fac"], mr.inputs["Value"])
ln.new(mr.outputs["Result"], b.inputs["Roughness"])
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, plan.FLOOR))
floor = bpy.context.object
floor.data.materials.append(m_floor)

# 天井の板（黒）と、ワイヤーを巻き取る小さな真ちゅうの滑車
m_ceil = principled("Ceiling", (0.01, 0.01, 0.012), 0.5)
m_brass = principled("Brass", (0.86, 0.64, 0.33), 0.25, metal=1.0)
m_wire = principled("Wire", (0.25, 0.25, 0.27), 0.3, metal=1.0)
HW = plan.SP * (NG - 1) / 2 + 0.08
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, plan.CEIL + 0.03))
ce = bpy.context.object
ce.scale = (2 * HW, 2 * HW, 0.06)
ce.data.materials.append(m_ceil)

bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.008, depth=0.012, location=(0, 0, 0))
_p = bpy.context.object
ME_PULLEY = _p.data
ME_PULLEY.materials.append(m_brass)
bpy.data.objects.remove(_p)

# ワイヤー: 上端を原点にした長さ 1 の細い円柱（z を伸ばす）
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0005, depth=1.0, location=(0, 0, -0.5))
_w = bpy.context.object
bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
ME_WIRE = _w.data
ME_WIRE.materials.append(m_wire)
bpy.data.objects.remove(_w)

# 光る玉: 色はオブジェクトの色（毎フレーム）から。芯が光り、外側は薄いガラスの照り
m_orb, nd, ln = new_mat("Orb")
for n in list(nd):
    nd.remove(n)
out = nd.new("ShaderNodeOutputMaterial")
oi = nd.new("ShaderNodeObjectInfo")
em = nd.new("ShaderNodeEmission")
ln.new(oi.outputs["Color"], em.inputs["Color"])
sep = nd.new("ShaderNodeSeparateColor")       # アルファ代わりに明るさを別に持てないので、色そのものに明るさを掛けてある
ml = nd.new("ShaderNodeMath")
ml.operation = "MULTIPLY"
ml.inputs[1].default_value = arg("glow", 3.8)
ln.new(oi.outputs["Alpha"], ml.inputs[0])
ln.new(ml.outputs["Value"], em.inputs["Strength"])
gloss = nd.new("ShaderNodeBsdfGlossy")
gloss.inputs["Roughness"].default_value = 0.05
fr = nd.new("ShaderNodeFresnel")
fr.inputs["IOR"].default_value = 1.5
mix = nd.new("ShaderNodeMixShader")
ln.new(fr.outputs["Fac"], mix.inputs["Fac"])
ln.new(em.outputs["Emission"], mix.inputs[1])
ln.new(gloss.outputs["BSDF"], mix.inputs[2])
ln.new(mix.outputs["Shader"], out.inputs["Surface"])

bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=plan.RB, location=(0, 0, 0))
_b = bpy.context.object
ME_ORB = _b.data
ME_ORB.shade_smooth()
ME_ORB.materials.append(m_orb)
bpy.data.objects.remove(_b)


def fcurves_of(obj):
    ad = obj.animation_data
    act = ad.action
    try:
        return list(act.fcurves)
    except Exception:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        return list(cb.fcurves) if cb else []


def bake(obj, path, values, n_idx):
    """values: [frames, n_idx]"""
    for k in range(n_idx):
        obj.keyframe_insert(path, index=k, frame=1)
    fcs = sorted([fc for fc in fcurves_of(obj) if fc.data_path == path], key=lambda fc: fc.array_index)
    frames = np.arange(1, len(values) + 1, dtype=np.float32)
    for k, fc in enumerate(fcs):
        fc.keyframe_points.clear()
        fc.keyframe_points.add(len(frames))
        co = np.empty(2 * len(frames), np.float32)
        co[0::2] = frames
        co[1::2] = values[:, k]
        fc.keyframe_points.foreach_set("co", co)
        fc.keyframe_points.foreach_set("interpolation", [1] * len(frames))
        fc.update()


# 毎フレームの高さと色（1 フレーム先まで: モーションブラー用）
NF = NFR + 1
H = np.zeros((NF, NG, NG))
C = np.zeros((NF, NG, NG, 4))
for f in range(NF):
    t = f / FPS
    h, n = plan.height(t)
    rgb, br = plan.color(t, n)
    H[f] = h
    C[f, ..., :3] = rgb
    C[f, ..., 3] = br

for i in range(NG):
    for j in range(NG):
        x, y = float(plan.X[i, j]), float(plan.Y[i, j])
        o = bpy.data.objects.new(f"Orb{i:02d}_{j:02d}", ME_ORB)
        sc.collection.objects.link(o)
        o.location = (x, y, 0)
        bake(o, "location", np.stack([np.full(NF, x), np.full(NF, y), H[:, i, j]], axis=1), 3)
        bake(o, "color", C[:, i, j, :], 4)
        w = bpy.data.objects.new(f"Wire{i:02d}_{j:02d}", ME_WIRE)
        sc.collection.objects.link(w)
        w.location = (x, y, plan.CEIL)
        L = plan.CEIL - H[:, i, j] - plan.RB
        bake(w, "scale", np.stack([np.ones(NF), np.ones(NF), L], axis=1), 3)
        p = bpy.data.objects.new("Pulley", ME_PULLEY)
        sc.collection.objects.link(p)
        p.location = (x, y, plan.CEIL - 0.006)
    print("row", i, flush=True)

# ---------------------------------------------------------------- 世界（ほぼ真っ黒）と、弱い縁の光
world = bpy.data.worlds.new("World")
sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.002, 0.002, 0.003, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
for loc, e in (((-3.0, 2.5, 3.0), arg("rim", 40.0)),):
    ld = bpy.data.lights.new("Rim", "AREA")
    ld.size = 2.0
    ld.energy = e
    ld.color = (0.6, 0.7, 1.0)
    lo = bpy.data.objects.new("Rim", ld)
    lo.location = loc
    lo.rotation_mode = "QUATERNION"
    lo.rotation_quaternion = (Vector((0, 0, 1.2)) - Vector(loc)).to_track_quat("-Z", "Y")
    lo.visible_camera = False
    lo.visible_glossy = False
    sc.collection.objects.link(lo)

# ---------------------------------------------------------------- カメラ（24 秒でちょうど 1 周する）
cd = bpy.data.cameras.new("Cam_main")
cd.sensor_fit = "AUTO"
cd.sensor_width = 36
cd.lens = arg("lens", 27.0)
cd.dof.use_dof = True
cd.dof.aperture_fstop = arg("fstop", 2.8)
cd.dof.aperture_blades = 7
cd.clip_start = 0.01
cam = bpy.data.objects.new("Cam_main", cd)
sc.collection.objects.link(cam)
sc.camera = cam
AZ0 = math.radians(arg("az", -60.0))
DIST = arg("dist", 2.0)
CZ = arg("camz", 1.95)
TZ = arg("tz", 0.48)
for f in range(1, NFR + 2):
    t = (f - 1) / FPS
    w = 2 * math.pi * t / plan.LOOP
    az = AZ0 + w                                   # 1 周
    d = DIST * (1 + 0.08 * math.sin(2 * w))
    loc = Vector((d * math.cos(az), d * math.sin(az), CZ + 0.18 * math.sin(2 * w + 1.0)))
    tgt = Vector((0, 0, TZ + 0.05 * math.sin(2 * w)))
    cam.location = loc
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = (tgt - loc).to_track_quat("-Z", "Y")
    cd.dof.focus_distance = (tgt - loc).length
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cd.dof.keyframe_insert("focus_distance", frame=f)
m = sc.timeline_markers.new("main", frame=1)
m.camera = cam

# ---------------------------------------------------------------- レンダー設定
r = sc.render
r.engine = "CYCLES"
r.resolution_x, r.resolution_y = plan.EDIT["width"], plan.EDIT["height"]
r.resolution_percentage = 30 if PREVIEW else 100
r.use_motion_blur = True
r.motion_blur_shutter = 0.5
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.use_persistent_data = True
cy = sc.cycles
cy.device = "CPU"
cy.samples = int(arg("spp", 48))
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.03
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces = 4
cy.diffuse_bounces = 2
cy.glossy_bounces = 3
cy.transmission_bounces = 2
cy.caustics_reflective = False
cy.caustics_refractive = False
cy.sample_clamp_indirect = 10.0
cy.use_light_tree = True
sc.view_settings.view_transform = "AgX" if arg("agx", 0) else "Standard"   # 標準のほうがネオンの色が濃く出る
sc.view_settings.exposure = arg("exposure", 0.0)

# 光のにじみ
sc.use_nodes = True
nt = sc.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
rl = nt.nodes.new("CompositorNodeRLayers")
gl = nt.nodes.new("CompositorNodeGlare")
gl.glare_type = "FOG_GLOW"
gl.quality = "HIGH"
gl.mix = arg("glare_mix", -0.55)
gl.threshold = arg("glare_th", 0.8)
gl.size = 8
comp = nt.nodes.new("CompositorNodeComposite")
nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
nt.links.new(gl.outputs["Image"], comp.inputs["Image"])

out = ROOT / "data" / ("lights_preview.blend" if PREVIEW else "lights.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
