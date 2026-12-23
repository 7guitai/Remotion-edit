# ---------------------------------------------------------------- テーブル（オークの天板）
TW, TD, TT = 1.7, 1.0, 0.04
mat_table = oak_material("TableOak", 1.4, 0.8, 0.85, hue=0.5, rough=(0.2, 0.45), rot=0.0, fine=1200.0)
box("TableTop", (TW, TD, TT), (0, 0, TABLE_Z - TT / 2), mat_table, bevel=0.006, segs=3)
box("TableApron", (TW - 0.1, TD - 0.1, 0.08), (0, 0, TABLE_Z - TT - 0.04), mat_table, bevel=0.003)
for lx in (-TW / 2 + 0.08, TW / 2 - 0.08):
    for ly in (-TD / 2 + 0.08, TD / 2 - 0.08):
        box("TableLeg", (0.065, 0.065, TABLE_Z - TT), (lx, ly, (TABLE_Z - TT) / 2), mat_table, bevel=0.004)

rnd = random.Random(72)
G = plan.G
RIM_Z = plan.RIM_Z
JR = plan.JAR_R
RO = JR + plan.GLASS_T
BR = plan.BALL_R


def tv_of(f):
    return (f - 1) / FPS


def frame_of(t):
    return int(round(t * FPS)) + 1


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
def glass_material():
    m, nd, ln = new_mat("Glass")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.98, 0.97, 1)
    b.inputs["Roughness"].default_value = 0.015
    b.inputs["IOR"].default_value = 1.5
    for k in ("Transmission Weight", "Transmission"):
        if k in b.inputs:
            b.inputs[k].default_value = 1.0
            break
    # 影の光線は素通し（コースティクスなしでびんの中が暗くならないように）
    out = nd["Material Output"]
    lp = nd.new("ShaderNodeLightPath")
    tr = nd.new("ShaderNodeBsdfTransparent")
    mx = nd.new("ShaderNodeMixShader")
    ln.new(lp.outputs["Is Shadow Ray"], mx.inputs[0])
    ln.new(b.outputs[0], mx.inputs[1])
    ln.new(tr.outputs[0], mx.inputs[2])
    ln.new(mx.outputs[0], out.inputs["Surface"])
    return m


def tissue_material():
    m, nd, ln = new_mat("Tissue")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.95, 0.93, 1)
    b.inputs["Roughness"].default_value = 0.9
    for k in ("Subsurface Weight", "Subsurface"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.35
            break
    if "Subsurface Scale" in b.inputs:
        b.inputs["Subsurface Scale"].default_value = 0.003
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 260.0
    nz.inputs["Detail"].default_value = 8.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    ln.new(nz.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


mat_glass = glass_material()
mat_tissue = tissue_material()
mat_steel = metal_material("Steel", (0.82, 0.82, 0.84), 0.08)
mat_band = paint_material("RubberBand", (0.78, 0.36, 0.18), 0.55)

# ---------------------------------------------------------------- ガラスびん（断面を回転）
def lathe(name, prof, mat, segs=96):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    for k in range(segs):
        r0, r1 = rings[k], rings[(k + 1) % segs]
        for j in range(len(prof) - 1):
            bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    mat_set(o, mat)
    return o


H = plan.JAR_H
BT_ = plan.BOTTOM_T
prof = [(0.0, 0.0), (RO - 0.006, 0.0), (RO - 0.001, 0.0015), (RO, 0.006), (RO, H - 0.012),
        (RO + 0.0025, H - 0.008), (RO + 0.0025, H - 0.003), (RO, H - 0.0005), (RO - 0.0015, H),
        (JR + 0.0008, H), (JR, H - 0.002), (JR, BT_ + 0.004), (JR - 0.004, BT_), (0.0, BT_)]
jar = lathe("Jar", [(r, TABLE_Z + z) for r, z in prof], mat_glass)

# 輪ゴム
bpy.ops.mesh.primitive_torus_add(major_radius=RO + 0.0062, minor_radius=0.0016, major_segments=96, minor_segments=12,
                                 location=(0, 0, RIM_Z - 0.019))
band = bpy.context.object
band.name = "RubberBand"
band.data.shade_smooth()
mat_set(band, mat_band)

# ---------------------------------------------------------------- ティッシュ（段ごとに1組）
R_TOP = JR + 0.0015          # 口の上で平らな部分
R0 = 0.011                   # 沈みの形の芯
R_HOLE = 0.031               # 破れて開く穴（花びらの外周）
NPET = 6


def prof_dimple(r):
    """膜の沈みの形（中央=1、口の縁=0）。点荷重の膜は対数の形"""
    if r >= JR:
        return 0.0
    if r <= R0:
        return 1.0
    return math.log(JR / r) / math.log(JR / R0)


def skirt_pt(a, s):
    """口の縁から外へ折れて下がる部分（s=0..1）"""
    rr = RO + 0.0042 + 0.0010 * s
    wob = 0.0015 * math.sin(a * 9 + 1.3) * s + 0.0008 * math.sin(a * 23) * s
    return Vector(((rr + wob) * math.cos(a), (rr + wob) * math.sin(a), RIM_Z - 0.0015 - 0.026 * s))


def membrane(name, n, r_in, a0=0.0, a1=2 * math.pi, seg_a=96, rings_r=None, skirt=True, jag=None):
    """極座標の格子。r_in..R_TOP（+スカート）。a0..a1 の扇形（花びら用）"""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    full = abs(a1 - a0 - 2 * math.pi) < 1e-9
    na = seg_a if full else max(4, int(seg_a * (a1 - a0) / (2 * math.pi)))
    rs = rings_r
    grid = []
    for ia in range(na if full else na + 1):
        a = a0 + (a1 - a0) * ia / na
        col = []
        for ir, r in enumerate(rs):
            rr = r
            if jag is not None and ir == jag[0]:
                rr = r + jag[1] * (0.6 * math.sin(a * 37 + n) + 0.4 * math.sin(a * 91))
            if r <= R_TOP + 1e-9:
                col.append(Vector((rr * math.cos(a), rr * math.sin(a), RIM_Z + 0.0006)))
        if skirt:
            for rr2, zz in ((RO - 0.0008, RIM_Z + 0.0005), (RO + 0.0028, RIM_Z - 0.0012)):
                col.append(Vector((rr2 * math.cos(a), rr2 * math.sin(a), zz)))
            for s_ in (0.15, 0.35, 0.6, 1.0):
                col.append(skirt_pt(a, s_))
        grid.append([bm.verts.new(p) for p in col])
    nc = len(grid)
    for ia in range(nc if full else nc - 1):
        c0, c1 = grid[ia], grid[(ia + 1) % nc]
        for j in range(len(c0) - 1):
            bm.faces.new((c0[j], c1[j], c1[j + 1], c0[j + 1]))
    if r_in <= 1e-9 and full:
        # 中心を閉じる
        cv = bm.verts.new((0, 0, RIM_Z + 0.0006))
        for ia in range(nc):
            bm.faces.new((cv, grid[ia][0], grid[(ia + 1) % nc][0]))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    mat_set(o, mat_tissue)
    so = o.modifiers.new("Thick", "SOLIDIFY")
    so.thickness = max(0.00025, n * plan.SHEET_T)
    so.offset = 1.0
    o.shape_key_add(name="Basis")
    sk = o.shape_key_add(name="Dimple")
    for v, bv in zip(sk.data, me.vertices):
        r = math.hypot(bv.co.x, bv.co.y)
        if bv.co.z > RIM_Z + 0.0003 and r < JR:
            v.co.z = bv.co.z - DREF * prof_dimple(r)
    return o, sk


DREF = 0.05


def rings_from(r_in, r_out, k):
    return [r_in + (r_out - r_in) * (j / k) ** 1.4 for j in range(k + 1)]


ball = None
STAGE_OBJS = []
for i, s in enumerate(plan.STAGES):
    n = s["n"]
    t0, t1 = s["t0"], plan.t_end(i)
    tears = plan.t_tear(i) is not None
    if tears:
        ann, ask = membrane(f"Tissue{i}", n, R_HOLE, rings_r=rings_from(R_HOLE, R_TOP, 14), jag=(0, 0.0025))
        petals = []
        for k in range(NPET):
            a0 = 2 * math.pi * k / NPET + rnd.uniform(-0.12, 0.12) + 0.3 * i
            a1 = 2 * math.pi * (k + 1) / NPET + rnd.uniform(-0.12, 0.12) + 0.3 * i
            po, psk = membrane(f"Petal{i}_{k}", n, 0.0, a0, a1, seg_a=96,
                               rings_r=[0.0005, 0.004, 0.009, 0.015, 0.021, 0.026, R_HOLE], skirt=False, jag=(6, 0.0025))
            am = (a0 + a1) / 2
            hinge = bpy.data.objects.new(f"PetalHinge{i}_{k}", None)
            sc.collection.objects.link(hinge)
            hinge.location = (R_HOLE * math.cos(am), R_HOLE * math.sin(am), RIM_Z)
            hinge.rotation_mode = "QUATERNION"
            po.parent = hinge
            po.location = -hinge.location
            petals.append((hinge, po, psk, am, rnd.uniform(0.85, 1.15)))
        intact, isk = membrane(f"TissueIntact{i}", n, 0.0, rings_r=rings_from(0.0015, R_TOP, 22))
        ttr = plan.t_tear(i)
        show_between(intact, t0, ttr)
        show_between(ann, ttr, t1)
        for hinge, po, psk, am, sp in petals:
            show_between(po, ttr, t1)
        STAGE_OBJS.append((ann, ask, petals, isk))
    else:
        ann, ask = membrane(f"Tissue{i}", n, 0.0, rings_r=rings_from(0.0015, R_TOP, 22))
        show_between(ann, t0, t1)
        STAGE_OBJS.append((ann, ask, [], None))

# ---------------------------------------------------------------- 鉄球
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=BR, location=(0, 0, 2))
ball = bpy.context.object
ball.name = "Ball"
ball.data.shade_smooth()
mat_set(ball, mat_steel)
ball.rotation_mode = "XYZ"

# ---------------------------------------------------------------- 毎フレームのキー
for f in range(1, NFR + 1):
    tv = tv_of(f)
    i = plan.stage_at(tv)
    zb, mem = plan.at(i, tv)
    jit = 0.0
    ball.location = (0.0, 0.0, zb + BR)
    ball.rotation_euler = (0.3 * i, 0.2, 0.5 * i)
    ball.keyframe_insert("location", frame=f)
    ball.keyframe_insert("rotation_euler", frame=f)
    ann, ask, petals, isk = STAGE_OBJS[i]
    tt = plan.t_tear(i)
    if tt is None or tv < tt:
        val = mem / DREF
    else:
        # 破れたら膜は戻り、少し揺れる
        u = (tv - tt) * plan.slowmo(tv)
        u = plan.u_of(i, tv) - plan.u_of(i, tt)
        d_t = plan.sim(i)[1][2]
        val = (d_t / DREF) * (0.35 * math.exp(-u * 18) * math.cos(u * 60) + 0.08 * math.exp(-u * 4))
    ask.value = val
    ask.keyframe_insert("value", frame=f)
    if isk is not None:
        isk.value = val
        isk.keyframe_insert("value", frame=f)
    for hinge, po, psk, am, sp in petals:
        if tt is None or tv < tt:
            psk.value = val
            hinge.rotation_quaternion = Quaternion()
            hinge.location = (R_HOLE * math.cos(am), R_HOLE * math.sin(am), RIM_Z + 0.0006)
        else:
            u = plan.u_of(i, tv) - plan.u_of(i, tt)
            d_t = plan.sim(i)[1][2]
            psk.value = (d_t / DREF) * math.exp(-u * 30)
            # 花びらは外周を軸に下へ折れる（ひらひら）
            ang = (1.75 * sp) * (1 - math.exp(-u * 22)) + 0.12 * math.exp(-u * 5) * math.sin(u * 35 * sp)
            axis = Vector((-math.sin(am), math.cos(am), 0))
            hinge.rotation_quaternion = Quaternion(axis, -ang)
            # 穴の縁も戻るので、軸の高さは膜の縁に合わせる
            hz = RIM_Z + 0.0006 - val * DREF * prof_dimple(R_HOLE)
            hinge.location = (R_HOLE * math.cos(am), R_HOLE * math.sin(am), hz)
        psk.keyframe_insert("value", frame=f)
        hinge.keyframe_insert("rotation_quaternion", frame=f)
        hinge.keyframe_insert("location", frame=f)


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


HITS = [plan.t_contact(i) for i in range(len(plan.STAGES))] + [plan.t_bottom(i) for i in range(len(plan.STAGES))]


def shake(tv, amp=0.0025):
    out = Vector((0, 0, 0))
    for t_ in HITS:
        if t_ is None:
            continue
        u = tv - t_
        if 0 <= u < 0.4:
            out += Vector((0, 0, 1)) * amp * math.exp(-u * 12) * math.sin(u * 70)
    return out


CEN = Vector((0.0, 0.0, RIM_Z - 0.035))


def mk(az, r, dz, tgt_dz=0.0, lens=40, tv=0.0):
    loc = polar(az, r, CEN.z + dz, c=(CEN.x, CEN.y))
    tgt = CEN + Vector((0, 0, tgt_dz))
    return dict(loc=loc + handheld(tv, 0.0012) + shake(tv), target=tgt, lens=lens,
                focus=(Vector((0, 0, RIM_Z - 0.02)) - loc).length, fstop=8.0)


def cam_A(tv, u):
    return mk(lerp(-100, -96, u), 0.50, 0.17, 0.0, 40, tv)


def cam_A2(tv, u):
    return mk(lerp(-80, -84, u), 0.48, 0.15, 0.0, 40, tv)


def cam_B(tv, u):
    return mk(lerp(-104, -100, u), 0.46, 0.12, 0.0, 40, tv)


def cam_C(tv, u):
    e = smooth(u)
    return mk(lerp(-78, -86, e), lerp(0.48, 0.40, e), lerp(0.16, 0.13, e), 0.0, 40, tv)


def cam_D(tv, u):
    e = smooth(u)
    return mk(lerp(-96, -90, e), lerp(0.50, 0.40, e), lerp(0.18, 0.16, e), 0.005, 40, tv)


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
