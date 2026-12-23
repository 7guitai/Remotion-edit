# ---------------------------------------------------------------- テーブル（オークの天板）
TW, TD, TT = 1.7, 1.0, 0.04
mat_table = oak_material("TableOak", 1.4, 0.8, 0.85, hue=0.5, rough=(0.2, 0.45), rot=0.0, fine=1200.0)
box("TableTop", (TW, TD, TT), (0, 0, TABLE_Z - TT / 2), mat_table, bevel=0.006, segs=3)
box("TableApron", (TW - 0.1, TD - 0.1, 0.08), (0, 0, TABLE_Z - TT - 0.04), mat_table, bevel=0.003)
for lx in (-TW / 2 + 0.08, TW / 2 - 0.08):
    for ly in (-TD / 2 + 0.08, TD / 2 - 0.08):
        box("TableLeg", (0.065, 0.065, TABLE_Z - TT), (lx, ly, (TABLE_Z - TT) / 2), mat_table, bevel=0.004)

rnd = random.Random(71)
HALF = plan.HALF
TOP_Z = plan.TOP_Z
G = plan.G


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


def pasta_material():
    m, nd, ln = new_mat("Pasta")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.92, 0.74, 0.36, 1)
    b.inputs["Roughness"].default_value = 0.32
    for k in ("Subsurface Weight", "Subsurface"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.25
            break
    if "Subsurface Radius" in b.inputs:
        b.inputs["Subsurface Radius"].default_value = (0.002, 0.0012, 0.0005)
    if "Subsurface Scale" in b.inputs:
        b.inputs["Subsurface Scale"].default_value = 0.002
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 900.0
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.05
    ln.new(nz.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


mat_pages = page_material()
mat_pasta = pasta_material()
mat_brass = metal_material("Brass", (0.92, 0.70, 0.38), 0.2)
mat_stamp = paint_material("Stamp", (0.05, 0.04, 0.03), 0.5)
COVERS = [paint_material(f"Cover{i}", c, 0.45, coat=0.25) for i, c in enumerate(
    [(0.05, 0.18, 0.32), (0.45, 0.07, 0.06), (0.12, 0.30, 0.16), (0.75, 0.62, 0.35), (0.18, 0.18, 0.2), (0.55, 0.32, 0.12)])]

# ---------------------------------------------------------------- 本の山（内側の角が x=±HALF にそろう）
def book(cx, z0, w, d, t, mat, yaw=0.0):
    e = bpy.data.objects.new("Book", None)
    sc.collection.objects.link(e)
    for o in (box("CoverB", (w, d, 0.003), (0, 0, -t / 2 + 0.0015), mat, bevel=0.0012),
              box("CoverT", (w, d, 0.003), (0, 0, t / 2 - 0.0015), mat, bevel=0.0012),
              box("Spine", (0.004, d, t), (-w / 2 + 0.002, 0, 0), mat, bevel=0.0015),
              box("Pages", (w - 0.008, d - 0.008, t - 0.006), (0.002, 0, 0), mat_pages, bevel=0.001)):
        o.parent = e
    e.location = (cx, 0, z0 + t / 2)
    e.rotation_euler = (0, 0, yaw)
    return e


for side in (-1, 1):
    z = TABLE_Z
    ths = [0.042, 0.036, 0.04, 0.034]
    for k, t in enumerate(ths):
        w = 0.15 + rnd.uniform(-0.01, 0.012)
        d = 0.21 + rnd.uniform(-0.02, 0.02)
        inner = HALF + (0.0 if k == len(ths) - 1 else rnd.uniform(-0.004, 0.006))
        cx = side * (inner + w / 2)
        b_ = book(cx, z, w, d, t, COVERS[(k * 2 + (side > 0)) % len(COVERS)], yaw=(0 if k == len(ths) - 1 else rnd.uniform(-0.04, 0.04)))
        if side < 0:
            b_.rotation_euler.z += math.pi  # 背表紙を外側へ
        z += t
assert abs(z - TOP_Z) < 1e-6, z

# ---------------------------------------------------------------- パスタ（段ごとに左右2つのメッシュ）
SAG_REF = 0.01


def strand_mesh(name, n, side, breaks, seg=44, ring=8):
    """side=-1: 左半分（x=-L/2..折れ目）、+1: 右半分。ピボット（x=side*HALF, z=TOP_Z）基準の座標で作る"""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rr = plan.PASTA_D / 2
    for j in range(n):
        yj = (j - (n - 1) / 2) * plan.PITCH + rnd.uniform(-0.0001, 0.0001)
        bx = breaks[j]
        xa, xb = (-plan.PASTA_L / 2, bx) if side < 0 else (bx, plan.PASTA_L / 2)
        xa += rnd.uniform(-0.003, 0.003) if side < 0 else 0
        xb += rnd.uniform(-0.003, 0.003) if side > 0 else 0
        rings = []
        for s_ in range(seg + 1):
            x = xa + (xb - xa) * s_ / seg
            vs = []
            for k in range(ring):
                a = 2 * math.pi * k / ring
                vs.append(bm.verts.new((x - side * HALF, yj + rr * math.cos(a), rr + rr * math.sin(a))))
            rings.append(vs)
        for s_ in range(seg):
            for k in range(ring):
                bm.faces.new((rings[s_][k], rings[s_][(k + 1) % ring], rings[s_ + 1][(k + 1) % ring], rings[s_ + 1][k]))
        for vs in (rings[0], rings[-1]):
            bm.faces.new(vs if vs is rings[-1] else list(reversed(vs)))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    mat_set(o, mat_pasta)
    o.shape_key_add(name="Basis")
    sk = o.shape_key_add(name="Sag")
    for v, bv in zip(sk.data, me.vertices):
        xw = bv.co.x + side * HALF
        v.co.z = bv.co.z - SAG_REF * plan.shape(xw)
    return o, sk


def pivot(name, side):
    e = bpy.data.objects.new(name, None)
    sc.collection.objects.link(e)
    e.location = (side * HALF, 0, TOP_Z)
    e.rotation_mode = "QUATERNION"
    return e


def ease_in(u):
    u = clamp(u)
    return u * u


STAGE_OBJS = []
for i, s in enumerate(plan.STAGES):
    n = s["n"]
    breaks = [rnd.uniform(-0.006, 0.006) for _ in range(n)]
    halves = []
    for side in (-1, 1):
        pv = pivot(f"Pivot{i}{side}", side)
        o, sk = strand_mesh(f"Pasta{i}_{'L' if side < 0 else 'R'}", n, side, breaks)
        o.parent = pv
        halves.append((pv, o, sk, side))
    frags = []
    if s["hold"] is not None:
        for k in range(1 if n == 1 else min(6, 2 + n // 4)):
            ln_ = rnd.uniform(0.006, 0.02)
            fo = cyl(f"Frag{i}_{k}", plan.PASTA_D / 2, ln_, (0, 0, 0), mat_pasta, verts=8, rot=(0, math.pi / 2, 0))
            bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
            fo.rotation_mode = "XYZ"
            frags.append((fo, ln_))
    STAGE_OBJS.append((halves, frags))
    t0, t1 = s["t0"], plan.t_end(i)
    for pv, o, sk, side in halves:
        show_between(o, t0, t1)
    for fo, _ in frags:
        show_between(fo, t0, t1)

# ---------------------------------------------------------------- 1kg のおもり（底が原点）
weight = bpy.data.objects.new("Weight", None)
sc.collection.objects.link(weight)
WR, WH = plan.W_R, plan.W_H
parts = [cyl("WBody", WR, 0.046, (0, 0, 0.023), mat_brass, verts=96),
         cyl("WNeck", 0.011, 0.01, (0, 0, 0.051), mat_brass, verts=48)]
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.017, location=(0, 0, 0.063))
kn = bpy.context.object
kn.name = "WKnob"
kn.scale = (1, 1, 0.62)
kn.data.shade_smooth()
mat_set(kn, mat_brass)
parts.append(kn)
for p in parts[:2]:
    bv = p.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.0015
    bv.segments = 3
    bv.limit_method = "ANGLE"
txt = bpy.data.curves.new("WText", "FONT")
txt.body = "1kg"
txt.size = 0.017
txt.extrude = 0.0003
txt.align_x = "CENTER"
txt.align_y = "CENTER"
to = bpy.data.objects.new("WText", txt)
sc.collection.objects.link(to)
mat_set(to, mat_stamp)
to.location = (0, -WR - 0.0001, 0.025)
to.rotation_euler = (math.pi / 2, 0, 0)
parts.append(to)
for p in parts:
    p.parent = weight

# ---------------------------------------------------------------- 毎フレームのキー
IDENT = Quaternion()


def fall_pose(pv0, q0, side, k, i):
    """折れた半分の最終姿勢（机の上に寝る）"""
    yy = (0.058 if side < 0 else -0.06) + 0.004 * (i % 2)
    yaw = side * (0.18 + 0.05 * i)
    loc = Vector((side * 0.072, yy, TABLE_Z + 0.0002))
    q = Quaternion((0, 0, 1), yaw)
    return loc, q


for f in range(1, NFR + 1):
    tv = tv_of(f)
    i = plan.stage_at(tv)
    s = plan.STAGES[i]
    # おもり
    wz = plan.weight_z(i, tv)
    weight.location = (0, 0, wz)
    tb = plan.t_break(i)
    tilt = 0.0
    if tb is not None and tv >= tb:
        tilt = 0.06 * math.sin(min(1, (tv - tb) / 0.12) * math.pi / 2) * (1 if i % 2 else -1)
        tt_ = plan.weight_land_table(i)
        if tv > tt_:
            tilt *= max(0.0, 1 - (tv - tt_) / 0.15)
    weight.rotation_euler = (tilt * 0.5, tilt, 0)
    weight.keyframe_insert("location", frame=f)
    weight.keyframe_insert("rotation_euler", frame=f)
    # パスタ
    for j, (halves, frags) in enumerate(STAGE_OBJS):
        if j != i:
            continue
        sg = plan.sag(i, tv if (tb is None or tv < tb) else tb)
        for pv, o, sk, side in halves:
            sk.value = sg / SAG_REF if (tb is None or tv < tb) else sg / SAG_REF * math.exp(-(tv - tb) * 40)
            sk.keyframe_insert("value", frame=f)
            base = Vector((side * HALF, 0, TOP_Z))
            if tb is None or tv < tb:
                pv.location = base
                pv.rotation_quaternion = IDENT
            else:
                u = tv - tb
                d1 = 0.12
                phi1 = 1.15
                if u < d1:
                    phi = phi1 * ease_in(u / d1)
                    pv.location = base
                    pv.rotation_quaternion = Quaternion((0, 1, 0), side * -phi) if side > 0 else Quaternion((0, 1, 0), phi)
                else:
                    q1 = Quaternion((0, 1, 0), -phi1) if side > 0 else Quaternion((0, 1, 0), phi1)
                    # ピボット位置で回った姿勢 → 机の上に寝た姿勢へ（落下は加速）
                    lf, qf = fall_pose(base, q1, side, 0, i)
                    # 半分の中心が寝る位置に来るように、ピボットの最終位置を計算
                    u2 = (u - d1) / 0.2
                    e = ease_in(u2)
                    if u2 >= 1:
                        bounce = 0.004 * math.exp(-(u - d1 - 0.2) * 25) * abs(math.sin((u - d1 - 0.2) * 40))
                    else:
                        bounce = 0.0
                    pv.location = base.lerp(lf, e) + Vector((0, 0, bounce))
                    pv.rotation_quaternion = q1.slerp(qf, smooth(u2))
            pv.keyframe_insert("location", frame=f)
            pv.keyframe_insert("rotation_quaternion", frame=f)
        for k, (fo, ln_) in enumerate(frags):
            if tb is None:
                continue
            u = max(0.0, tv - tb)
            r2 = random.Random(i * 31 + k)
            vx = r2.uniform(-0.5, 0.5)
            vy = r2.uniform(-0.45, 0.25)
            vz = r2.uniform(0.25, 0.9)
            p0 = Vector((r2.uniform(-0.006, 0.006), r2.uniform(-0.01, 0.01), TOP_Z - plan.sag(i, tb) + 0.001))
            tland = (vz + math.sqrt(vz * vz + 2 * G * (p0.z - TABLE_Z - 0.0009))) / G
            uu = min(u, tland)
            p = p0 + Vector((vx * uu, vy * uu, vz * uu - 0.5 * G * uu * uu))
            spin = r2.uniform(-25, 25)
            fo.location = p
            fo.rotation_euler = (0 if u >= tland else spin * uu * 0.3, 0, r2.uniform(0, 3) + spin * uu)
            if u < 0.0001:
                fo.location = Vector((0, 0, TOP_Z - 0.02))
                fo.scale = (0.001, 0.001, 0.001)
            else:
                fo.scale = (1, 1, 1)
            fo.keyframe_insert("location", frame=f)
            fo.keyframe_insert("rotation_euler", frame=f)
            fo.keyframe_insert("scale", frame=f)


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


def shake(tv, ts, amp=0.003):
    out = Vector((0, 0, 0))
    for t_ in ts:
        if t_ is None:
            continue
        u = tv - t_
        if 0 <= u < 0.4:
            out += Vector((0, 0, 1)) * amp * math.exp(-u * 12) * math.sin(u * 70)
    return out


HITS = [plan.weight_land_table(i) for i in range(len(plan.STAGES))] + [plan.t_land(i) for i in range(len(plan.STAGES))]
CEN = Vector((0.0, 0.0, TOP_Z - 0.035))


def mk(az, r, dz, tgt_dz=0.0, lens=40, tv=0.0):
    loc = polar(az, r, CEN.z + dz, c=(CEN.x, CEN.y))
    tgt = CEN + Vector((0, 0, tgt_dz))
    return dict(loc=loc + handheld(tv, 0.0012) + shake(tv, HITS), target=tgt, lens=lens,
                focus=(Vector((0, 0, TOP_Z)) - loc).length, fstop=9.0)


def cam_A(tv, u):
    return mk(lerp(-100, -97, u), 0.53, 0.13, 0.02, 38, tv)


def cam_A2(tv, u):
    return mk(lerp(-82, -86, u), 0.50, 0.12, 0.02, 38, tv)


def cam_B(tv, u):
    return mk(lerp(-105, -101, u), 0.47, 0.07, 0.015, 38, tv)


def cam_C(tv, u):
    e = smooth(u)
    return mk(lerp(-78, -86, e), lerp(0.50, 0.37, e), lerp(0.09, 0.05, e), 0.015, 38, tv)


def cam_D(tv, u):
    e = smooth(u)
    return mk(lerp(-96, -90, e), lerp(0.56, 0.42, e), lerp(0.13, 0.08, e), 0.02, 38, tv)


CAMS = {"A": cam_A, "A2": cam_A2, "B": cam_B, "C": cam_C, "D": cam_D}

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
