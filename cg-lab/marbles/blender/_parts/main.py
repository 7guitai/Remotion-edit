# ---------------------------------------------------------------- テーブル（オークの天板）
TW, TD, TT = 1.7, 1.0, 0.04
mat_table = oak_material("TableOak", 1.4, 0.8, 0.85, hue=0.5, rough=(0.2, 0.45), rot=0.0, fine=1200.0)
box("TableTop", (TW, TD, TT), (0, 0, TABLE_Z - TT / 2), mat_table, bevel=0.006, segs=3)
box("TableApron", (TW - 0.1, TD - 0.1, 0.08), (0, 0, TABLE_Z - TT - 0.04), mat_table, bevel=0.003)
for lx in (-TW / 2 + 0.08, TW / 2 - 0.08):
    for ly in (-TD / 2 + 0.08, TD / 2 - 0.08):
        box("TableLeg", (0.065, 0.065, TABLE_Z - TT), (lx, ly, (TABLE_Z - TT) / 2), mat_table, bevel=0.004)

import numpy as np
SIM = np.load(str(ROOT / "data/sim.npz"))
SP = SIM["P"]
SQ = SIM["Q"]
SPAWN = SIM["spawn"]
NM = SP.shape[1]
TX, TY, TB, TR, TH = plan.TRAY
GZ = TB


def tv_of(f):
    return (f - 1) / FPS


def frame_of(t):
    return int(round(t * FPS)) + 1


# ---------------------------------------------------------------- マテリアル
def glass_material():
    m, nd, ln = new_mat("Glass")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.98, 0.97, 1)
    b.inputs["Roughness"].default_value = 0.01
    b.inputs["IOR"].default_value = 1.5
    for k in ("Transmission Weight", "Transmission"):
        if k in b.inputs:
            b.inputs[k].default_value = 1.0
            break
    out = nd["Material Output"]
    lp = nd.new("ShaderNodeLightPath")
    tr = nd.new("ShaderNodeBsdfTransparent")
    mx = nd.new("ShaderNodeMixShader")
    ln.new(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    ln.new(b.outputs[0], mx.inputs[1])
    ln.new(tr.outputs[0], mx.inputs[2])
    ln.new(mx.outputs[0], out.inputs["Surface"])
    return m


def marble_material(name, col):
    """色ガラスのビー玉。影は色つきで半分通す"""
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = 0.02
    b.inputs["IOR"].default_value = 1.52
    for k in ("Transmission Weight", "Transmission"):
        if k in b.inputs:
            b.inputs[k].default_value = 1.0
            break
    out = nd["Material Output"]
    lp = nd.new("ShaderNodeLightPath")
    tr = nd.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (*[0.35 + 0.6 * c for c in col], 1)
    mx = nd.new("ShaderNodeMixShader")
    ln.new(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    ln.new(b.outputs[0], mx.inputs[1])
    ln.new(tr.outputs[0], mx.inputs[2])
    ln.new(mx.outputs[0], out.inputs["Surface"])
    return m


def swirl_material(name, col):
    """ビー玉の中の色の帯（不透明・つや）"""
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = 0.3
    return m


mat_glass = glass_material()
mat_tray = oak_material("TrayWalnut", 1.8, 0.7, 0.45, hue=0.5, rough=(0.25, 0.5), rot=90.0, fine=1400.0)
COLS = [(0.85, 0.95, 1.0), (0.55, 0.85, 1.0), (0.7, 1.0, 0.75), (1.0, 0.9, 0.55), (1.0, 0.65, 0.6), (0.85, 0.75, 1.0)]
SWIRL = [(0.9, 0.2, 0.15), (0.1, 0.35, 0.85), (0.1, 0.6, 0.25), (0.95, 0.6, 0.05), (0.95, 0.95, 0.95), (0.55, 0.2, 0.7)]
MATS = [marble_material(f"Marble{i}", c) for i, c in enumerate(COLS)]
SMATS = [swirl_material(f"Swirl{i}", c) for i, c in enumerate(SWIRL)]

# ---------------------------------------------------------------- お盆
box("TrayBase", (TX, TY, TB), (0, 0, TABLE_Z + TB / 2), mat_tray, bevel=0.0015)
for sx in (-1, 1):
    box("TrayX", (TR, TY, TH), (sx * (TX / 2 - TR / 2), 0, TABLE_Z + TB + TH / 2), mat_tray, bevel=0.002)
for sy in (-1, 1):
    box("TrayY", (TX - 2 * TR, TR, TH), (0, sy * (TY / 2 - TR / 2), TABLE_Z + TB + TH / 2), mat_tray, bevel=0.002)

# ---------------------------------------------------------------- コップ（厚い底のタンブラー）
bm = bmesh.new()
n = 96
ri, ro, h, hb = plan.GL_RI, plan.GL_RI + plan.GL_W, plan.GL_H, plan.GL_B
def ring(r, z):
    return [bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)) for k in range(n)]
rings = [ring(ro - 0.0008, 0.0), ring(ro, 0.002), ring(ro, h - 0.0012), ring(ro - 0.0008, h), ring(ri + 0.0008, h), ring(ri, h - 0.0012),
         ring(ri, hb + 0.002), ring(ri - 0.002, hb)]
for a, b_ in zip(rings, rings[1:]):
    for k in range(n):
        bm.faces.new((a[k], a[(k + 1) % n], b_[(k + 1) % n], b_[k]))
bm.faces.new(list(reversed(rings[0])))
bm.faces.new(rings[-1])
me = bpy.data.meshes.new("Glass")
bm.to_mesh(me)
bm.free()
glass = bpy.data.objects.new("Glass", me)
sc.collection.objects.link(glass)
me.shade_smooth()
mat_set(glass, mat_glass)
glass.location = (0, 0, TABLE_Z + GZ)
try:
    glass.data.set_sharp_from_angle(angle=math.radians(40))
except Exception:
    pass

# ---------------------------------------------------------------- ビー玉（シミュの位置をキーに）
rnd = random.Random(3)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=plan.MR)
proto = bpy.context.object
proto.data.shade_smooth()
# 中の色の帯: ねじれた薄い板
bpy.ops.mesh.primitive_plane_add(size=plan.MR * 1.25)
sw = bpy.context.object
sw.scale = (1, 0.35, 1)
sw.rotation_euler = (math.pi / 2, 0, 0)
bpy.ops.object.transform_apply(scale=True, rotation=True)
tw = sw.modifiers.new("Tw", "SIMPLE_DEFORM")
tw.deform_method = "TWIST"
tw.angle = math.radians(220)
tw.deform_axis = "Z"
bpy.context.view_layer.objects.active = sw
bpy.ops.object.modifier_apply(modifier="Tw")
sw_me = sw.data
pr_me = proto.data
pr_me.materials.append(MATS[0])
sw_me.materials.append(SMATS[0])
bpy.data.objects.remove(proto)


def keys_fast(o, path, idx, frames, vals, const=False):
    act = o.animation_data.action if o.animation_data and o.animation_data.action else None
    if act is None:
        o.keyframe_insert(path, index=idx, frame=1)
        act = o.animation_data.action
    idx = max(idx, 0)
    idx = max(idx, 0)
    try:
        fcs = act.fcurves
        assert fcs is not None
    except Exception:
        from bpy_extras import anim_utils
        fcs = anim_utils.action_get_channelbag_for_slot(act, o.animation_data.action_slot).fcurves
    fc = fcs.find(path, index=idx)
    if fc is None:
        fc = fcs.new(path, index=idx)
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(frames))
    co = np.empty(2 * len(frames), np.float32)
    co[0::2] = frames
    co[1::2] = vals
    fc.keyframe_points.foreach_set("co", co)
    fc.keyframe_points.foreach_set("interpolation", [0 if const else 1] * len(frames))
    fc.update()


FR = np.arange(1, NFR + 1)
SIMT = np.array([plan.sim_of_video(tv_of(f)) for f in FR])
SF = SIMT * plan.SFPS          # シミュのフレーム（0始まり、小数）
i0 = np.clip(np.floor(SF).astype(int), 0, SP.shape[0] - 2)
fr = (SF - i0)[:, None]
for k in range(NM):
    o = bpy.data.objects.new(f"Marble{k}", pr_me)
    sc.collection.objects.link(o)
    ci = rnd.randrange(len(MATS))
    s_ = bpy.data.objects.new(f"Swirl{k}", sw_me)
    sc.collection.objects.link(s_)
    s_.parent = o
    s_.rotation_euler = (rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28))
    # 材料はオブジェクトごと
    o.material_slots[0].link = "OBJECT"
    o.material_slots[0].material = MATS[ci]
    s_.material_slots[0].link = "OBJECT"
    s_.material_slots[0].material = SMATS[(ci + rnd.randrange(1, len(SMATS))) % len(SMATS)]
    p = SP[i0, k] * (1 - fr) + SP[i0 + 1, k] * fr
    q = SQ[i0, k] * (1 - fr) + SQ[i0 + 1, k] * fr
    q /= np.linalg.norm(q, axis=1, keepdims=True) + 1e-9
    vis = SIMT >= SPAWN[k] + 0.02
    o.rotation_mode = "QUATERNION"
    o.keyframe_insert("location", frame=1)
    o.keyframe_insert("rotation_quaternion", frame=1)
    for a in range(3):
        keys_fast(o, "location", a, FR, p[:, a] + (TABLE_Z if a == 2 else 0.0))
    for a in range(4):
        keys_fast(o, "rotation_quaternion", a, FR, q[:, a])
    o.hide_render = False
    o.keyframe_insert("hide_render", frame=1)
    keys_fast(o, "hide_render", -1, FR, (~vis).astype(np.float32), const=True)
    s_.hide_render = False
    s_.keyframe_insert("hide_render", frame=1)
    keys_fast(s_, "hide_render", -1, FR, (~vis).astype(np.float32), const=True)
bpy.data.objects.remove(sw)
for k in range(NM):
    bpy.data.objects[f"Marble{k}"].hide_viewport = False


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


BASE = TABLE_Z + GZ


def mk(az, r, z, tz, lens=38, tv=0.0, fz=None):
    loc = polar(az, r, BASE + z)
    tgt = Vector((0, 0, BASE + tz))
    fz = tz if fz is None else fz
    return dict(loc=loc + handheld(tv, 0.0012), target=tgt, lens=lens,
                focus=(Vector((0, 0, BASE + fz)) - loc).length, fstop=7.0)


def cam_A(tv, u):
    e = smooth(u)
    return mk(lerp(-100, -92, u), lerp(0.40, 0.34, e), lerp(0.16, 0.15, e), lerp(0.115, 0.11, e), 38, tv, fz=0.06)


def cam_B(tv, u):
    e = smooth(min(1.0, u * 1.4))
    return mk(lerp(-75, -84, u), lerp(0.30, 0.36, e), lerp(0.13, 0.15, e), lerp(0.11, 0.10, e), 38, tv, fz=0.09)


def cam_C(tv, u):
    e = smooth(u)
    return mk(lerp(-112, -102, u), lerp(0.62, 0.56, e), lerp(0.34, 0.30, e), lerp(0.12, 0.11, e), 38, tv, fz=0.03)


CAMS = {"A": cam_A, "B": cam_B, "C": cam_C}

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
