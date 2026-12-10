# ---------------------------------------------------------------- テーブル（オークの天板）
TW, TD, TT = 1.7, 1.0, 0.04
mat_table = oak_material("TableOak", 1.4, 0.8, 0.85, hue=0.5, rough=(0.2, 0.45), rot=0.0, fine=1200.0)
box("TableTop", (TW, TD, TT), (0, 0, TABLE_Z - TT / 2), mat_table, bevel=0.006, segs=3)
box("TableApron", (TW - 0.1, TD - 0.1, 0.08), (0, 0, TABLE_Z - TT - 0.04), mat_table, bevel=0.003)
for lx in (-TW / 2 + 0.08, TW / 2 - 0.08):
    for ly in (-TD / 2 + 0.08, TD / 2 - 0.08):
        box("TableLeg", (0.065, 0.065, TABLE_Z - TT), (lx, ly, (TABLE_Z - TT) / 2), mat_table, bevel=0.004)

rnd = random.Random(70)


def tv_of(f):
    return (f - 1) / FPS


def ts_f(f):
    return plan.ts_of(tv_of(f))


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





# ---------------------------------------------------------------- ボールのマテリアル
def mnode(nd, ln, op, a, b=None):
    n = nd.new("ShaderNodeMath")
    n.operation = op
    for idx, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[idx].default_value = v
        else:
            ln.new(v, n.inputs[idx])
    return n.outputs[0]


def sphere_xyz(nd, ln):
    tc = nd.new("ShaderNodeTexCoord")
    vm = nd.new("ShaderNodeVectorMath")
    vm.operation = "NORMALIZE"
    ln.new(tc.outputs["Object"], vm.inputs[0])
    sp = nd.new("ShaderNodeSeparateXYZ")
    ln.new(vm.outputs["Vector"], sp.inputs[0])
    return sp.outputs[0], sp.outputs[1], sp.outputs[2], tc


def seam_mix(nd, ln, b, seam, col_a, col_b):
    mx = nd.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    ln.new(seam, mx.inputs["Factor"])
    mx.inputs["A"].default_value = (*col_a, 1)
    mx.inputs["B"].default_value = (*col_b, 1)
    ln.new(mx.outputs["Result"], b.inputs["Base Color"])


def basket_material():
    m, nd, ln = new_mat("Basketball")
    b = nd["Principled BSDF"]
    x, y, z, tc = sphere_xyz(nd, ln)
    w = 0.022
    s1 = mnode(nd, ln, "LESS_THAN", mnode(nd, ln, "ABSOLUTE", x), w)
    s2 = mnode(nd, ln, "LESS_THAN", mnode(nd, ln, "ABSOLUTE", z), w)
    # 横の2本の曲線
    s3 = mnode(nd, ln, "LESS_THAN", mnode(nd, ln, "ABSOLUTE", mnode(nd, ln, "SUBTRACT", mnode(nd, ln, "ABSOLUTE", y), 0.72)), w)
    seam = mnode(nd, ln, "MAXIMUM", mnode(nd, ln, "MAXIMUM", s1, s2), s3)
    seam_mix(nd, ln, b, seam, (0.80, 0.23, 0.05), (0.02, 0.015, 0.01))
    b.inputs["Roughness"].default_value = 0.62
    vo = nd.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 90.0
    ln.new(tc.outputs["Object"], vo.inputs["Vector"])
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.25
    bp.inputs["Distance"].default_value = 0.002
    ln.new(vo.outputs["Distance"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def tennis_material():
    m, nd, ln = new_mat("Tennis")
    b = nd["Principled BSDF"]
    x, y, z, tc = sphere_xyz(nd, ln)
    phi = mnode(nd, ln, "ARCTAN2", y, x)
    curve = mnode(nd, ln, "MULTIPLY", mnode(nd, ln, "SINE", mnode(nd, ln, "MULTIPLY", phi, 2.0)), 0.55)
    seam = mnode(nd, ln, "LESS_THAN", mnode(nd, ln, "ABSOLUTE", mnode(nd, ln, "SUBTRACT", z, curve)), 0.045)
    seam_mix(nd, ln, b, seam, (0.62, 0.80, 0.06), (0.92, 0.92, 0.88))
    b.inputs["Roughness"].default_value = 0.95
    for k in ("Sheen Weight", "Sheen"):
        if k in b.inputs:
            b.inputs[k].default_value = 1.0
            break
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 900.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.3
    ln.new(nz.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def super_material():
    m, nd, ln = new_mat("SuperBall")
    b = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 55.0
    nz.inputs["Detail"].default_value = 3.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nd.new("ShaderNodeValToRGB")
    el = cr.color_ramp.elements
    el[0].position = 0.35; el[0].color = (0.45, 0.02, 0.55, 1)
    el[1].position = 0.65; el[1].color = (0.05, 0.55, 0.85, 1)
    e3 = el.new(0.5); e3.color = (0.95, 0.85, 0.05, 1)
    ln.new(nz.outputs["Fac"], cr.inputs["Fac"])
    ln.new(cr.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.2
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.05
    return m


mat_basket = basket_material()
mat_tennis = tennis_material()
mat_super = super_material()
mat_pp = paint_material("PingPong", (1.0, 0.40, 0.06), 0.32, coat=0.2)
MATS = [mat_basket, mat_tennis, mat_super, mat_pp]


def ball(name, r, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=64, ring_count=32, location=(0, 0, -5))
    o = bpy.context.object
    o.name = name
    o.data.shade_smooth()
    mat_set(o, mat)
    o.rotation_mode = "XYZ"
    return o


# 床の目印（落とす位置のテープ）
mat_tape = paint_material("Tape", (0.9, 0.88, 0.8), 0.7)
for s in range(4):
    box("Tape", (0.10, 0.018, 0.0012), (plan.LANE_X[s], plan.LANE_Y - 0.17, 0.0006), mat_tape)

stages = []
for s in range(4):
    objs = []
    for k in range(s + 1):
        name, label, mass, r = plan.BALLS[k]
        o = ball(f"S{s}_{name}", r, MATS[k])
        o.rotation_euler = (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6))
        objs.append((o, k, tuple(o.rotation_euler)))
    stages.append(objs)

# ---------------------------------------------------------------- 毎フレームのキー（モーションブラー用にサブフレームは使わない）
for f in range(1, NFR + 1):
    ts = ts_f(f)
    for s, objs in enumerate(stages):
        for o, k, rot0 in objs:
            st = plan.ball_state(s, k, ts)
            if st is None:
                o.location = (plan.LANE_X[s], plan.LANE_Y, -1.0)
                o.scale = (0.001,) * 3
                vis = False
            else:
                x, y, z, ang, scl = st
                o.location = (x, y, z)
                o.scale = (max(0.001, scl),) * 3
                o.rotation_euler = (rot0[0] + ang, rot0[1], rot0[2] + 0.3 * ang)
                vis = True
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("scale", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
            key_hide(o, f, not vis)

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







def keyed(tv, keys):
    """keys: [(t, dict)] をなめらかにつなぐ"""
    if tv <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t0 <= tv <= t1:
            u = smooth((tv - t0) / max(1e-6, t1 - t0))
            return {k: lerp(a[k], b[k], u) for k in a}
    return keys[-1][1]


LX = plan.LANE_X
TD = plan.T_DROP
X_KEYS = [(0.0, dict(x=LX[0], d=1.35)), (2.7, dict(x=LX[0], d=1.35)), (3.2, dict(x=LX[1], d=1.5)), (6.6, dict(x=LX[1], d=1.5)),
          (7.1, dict(x=LX[2], d=1.2)), (11.2, dict(x=LX[2], d=1.2)), (11.75, dict(x=LX[3], d=1.4))]


def active(ts):
    s_ = 0
    for k in range(4):
        if ts >= TD[k] - 0.75:
            s_ = k
    return s_


# いちばん上のボールを追うカメラの高さ（ばねでなめらかに）
FOLLOW = {}
_z, _v = 0.42, 0.0
for f in range(1, NFR + 1):
    ts = ts_f(f)
    s_ = active(ts)
    st = plan.ball_state(s_, s_, ts)
    want = 0.42 if st is None else max(0.42, st[2] + 0.02)
    if ts < TD[s_] + 0.1:
        want = 0.42
    w = 11.0
    dt = 1 / FPS
    for _ in range(8):
        acc = w * w * (want - _z) - 2 * w * _v
        _v += acc * dt / 8
        _z += _v * dt / 8
    FOLLOW[f] = _z


def cam_A(tv, u):
    f = int(round(tv * FPS)) + 1
    kk = keyed(tv, X_KEYS)
    x, d = kk["x"], kk["d"]
    tz = FOLLOW.get(f, 0.42)
    tgt = Vector((x, plan.LANE_Y, tz))
    loc = Vector((x + 0.25, plan.LANE_Y - d, tz * 0.82 + 0.06))
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=34, focus=(tgt - loc).length, fstop=5.6)


_hit = plan.ball_state(3, 3, plan.t_ceil())
HIT = Vector((_hit[0], _hit[1], plan.CEIL))
# 天井の照明（当たった場所の目安）
mat_lamp = new_mat("LampGlow")[0]
_nd = mat_lamp.node_tree.nodes["Principled BSDF"]
_nd.inputs["Base Color"].default_value = (0.95, 0.94, 0.9, 1)
_nd.inputs["Emission Color"].default_value = (1.0, 0.93, 0.8, 1)
_nd.inputs["Emission Strength"].default_value = 2.5
cyl("CeilingLamp", 0.17, 0.05, (HIT.x - 0.48, HIT.y + 0.42, plan.CEIL - 0.025), mat_lamp, verts=64)
cyl("CeilingLampRim", 0.19, 0.012, (HIT.x - 0.48, HIT.y + 0.42, plan.CEIL - 0.006), paint_material("LampRim", (0.9, 0.9, 0.88), 0.4), verts=64)
T_CEIL_V = plan.tv_of_ts(plan.t_ceil())


def cam_B(tv, u):
    tgt = HIT + Vector((0.0, 0.0, 0.02))
    loc = HIT + Vector((0.30, -0.78, -0.62 + 0.04 * u))
    sh = 0.0
    if tv > T_CEIL_V:
        sh = 0.010 * math.exp(-(tv - T_CEIL_V) * 4)
    j = Vector((noise.noise(Vector((tv * 9, 1, 2))), noise.noise(Vector((tv * 9, 7, 2))), 0)) * sh
    return dict(loc=loc + handheld(tv, 0.0015) + j, target=tgt + j * 2, lens=26, focus=(HIT - loc).length, fstop=4.0)


def cam_C(tv, u):
    e = smooth(u)
    tgt = Vector((0.05, plan.LANE_Y, lerp(1.42, 1.38, e)))
    loc = Vector((lerp(0.55, 0.35, e), plan.LANE_Y - lerp(3.1, 2.9, e), 1.25))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=24, focus=(tgt - loc).length, fstop=8.0)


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

