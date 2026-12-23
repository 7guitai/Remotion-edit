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

# ---------------------------------------------------------------- 10円玉・紙
def copper_material():
    m, nd, ln = new_mat("Copper")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.93, 0.52, 0.32, 1)
    b.inputs["Metallic"].default_value = 1.0
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 300.0
    nz.inputs["Detail"].default_value = 6.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    rr = nd.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.14
    rr.inputs["To Max"].default_value = 0.32
    ln.new(nz.outputs["Fac"], rr.inputs["Value"])
    ln.new(rr.outputs["Result"], b.inputs["Roughness"])
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.2
    ln.new(nz.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def paper_material():
    m, nd, ln = new_mat("Paper")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.93, 0.93, 0.91, 1)
    b.inputs["Roughness"].default_value = 0.75
    for k in ("Subsurface Weight", "Subsurface"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.2
            break
    if "Subsurface Scale" in b.inputs:
        b.inputs["Subsurface Scale"].default_value = 0.001
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1500.0
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.04
    ln.new(nz.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


mat_copper = copper_material()
mat_paper = paper_material()
G = plan.G
SAG_REF = 0.01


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


def coin(name):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=plan.COIN_R, depth=plan.COIN_T)
    o = bpy.context.object
    o.name = name
    o.data.shade_smooth()
    bv = o.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.0004
    bv.segments = 2
    bv.limit_method = "ANGLE"
    # 縁のギザなしの段（10円玉の縁の盛り上がり）を細いリングで
    bpy.ops.mesh.primitive_torus_add(major_radius=plan.COIN_R - 0.0009, minor_radius=0.00028, major_segments=64, minor_segments=8,
                                     location=(0, 0, plan.COIN_T / 2))
    r1 = bpy.context.object
    bpy.ops.mesh.primitive_torus_add(major_radius=plan.COIN_R - 0.0009, minor_radius=0.00028, major_segments=64, minor_segments=8,
                                     location=(0, 0, -plan.COIN_T / 2))
    r2 = bpy.context.object
    for r in (r1, r2):
        r.data.shade_smooth()
        mat_set(r, mat_copper)
    mat_set(o, mat_copper)
    bpy.ops.object.select_all(action="DESELECT")
    for x in (o, r1, r2):
        x.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
    return o


# 平らな紙: 格子 + たわみ(Sag) + V字に折れる(Fold)
def paper_flat():
    me = bpy.data.meshes.new("PaperFlat")
    bm = bmesh.new()
    nx, ny = 90, 14
    vs = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = -plan.PAPER_L / 2 + plan.PAPER_L * i / nx
            y = -plan.PAPER_W / 2 + plan.PAPER_W * j / ny
            vs[i, j] = bm.verts.new((x, y, 0))
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("PaperFlat", me)
    sc.collection.objects.link(o)
    mat_set(o, mat_paper)
    o.shape_key_add(name="Basis")
    k1 = o.shape_key_add(name="Sag", from_mix=False)
    for v in k1.data:
        v.co.z -= SAG_REF * plan.shape(v.co.x)
    k2 = o.shape_key_add(name="Fold", from_mix=False)
    ang = math.radians(70)
    for v in k2.data:
        x = v.co.x
        v.co.x = math.copysign(abs(x) * math.cos(ang), x)
        v.co.z = -(plan.PAPER_L / 2 - abs(x)) * math.sin(ang) * 0.92
    sl = o.modifiers.new("Solid", "SOLIDIFY")
    sl.thickness = 0.00025
    o.location = (0, 0, TOP_Z + 0.00013)
    return o


def paper_acc():
    me = bpy.data.meshes.new("PaperAcc")
    bm = bmesh.new()
    nx = 90
    npk = int(round(plan.ACC_W / (plan.ACC_PITCH / 2)))
    prof = []
    for j in range(npk + 1):
        y = -plan.ACC_W / 2 + j * plan.ACC_PITCH / 2
        z = plan.ACC_H if j % 2 == 1 else 0.0
        prof.append((y, z))
    vs = {}
    for i in range(nx + 1):
        x = -plan.PAPER_L / 2 + plan.PAPER_L * i / nx
        for j, (y, z) in enumerate(prof):
            vs[i, j] = bm.verts.new((x, y, z))
    for i in range(nx):
        for j in range(len(prof) - 1):
            bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("PaperAcc", me)
    sc.collection.objects.link(o)
    mat_set(o, mat_paper)
    o.shape_key_add(name="Basis")
    k1 = o.shape_key_add(name="Sag", from_mix=False)
    for v in k1.data:
        v.co.z -= SAG_REF * plan.shape(v.co.x)
    sl = o.modifiers.new("Solid", "SOLIDIFY")
    sl.thickness = 0.00025
    bv = o.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.0004
    bv.segments = 2
    bv.limit_method = "ANGLE"
    o.location = (0, 0, TOP_Z + 0.00013)
    return o


pf = paper_flat()
pa = paper_acc()
show_between(pf, 0.0, plan.T2)
show_between(pa, plan.T2, plan.DURATION + 1)
flat_coins = [coin(f"FlatCoin{k}") for k in range(len(plan.FLAT_DROPS))]
for c in flat_coins:
    show_between(c, 0.0, plan.T2)
FC_XY = [(-0.003, 0.004), (0.007, -0.006)]
acc_coins = []
for k, d in enumerate(plan.ACC_DROPS):
    c = coin(f"AccCoin{k}")
    show_between(c, max(plan.T2, d), plan.DURATION + 1)
    acc_coins.append(c)


def paper_fold_state(t):
    """平らな紙: (Sag 値, Fold 値, 物体の z ずれ)"""
    s = plan.flat_sag(t)
    if t < plan.T_SLIP:
        return s / SAG_REF, 0.0, 0.0
    u = t - plan.T_SLIP
    fold = min(1.0, u / 0.16)
    s_slip = plan.flat_sag(plan.T_SLIP)
    # 落ちる: 底（V の先）が机に着くまで
    depth = (plan.PAPER_L / 2) * math.sin(math.radians(70)) * 0.92
    zfall = 0.5 * G * u * u
    zmax = plan.STACK_H - depth * fold - 0.0004 + depth * fold   # 物体原点の下がり幅の上限（底が机）
    zmax = plan.STACK_H - depth + depth * (1 - fold) * 0
    zfall = min(zfall, max(0.0, plan.STACK_H - depth))
    return s_slip / SAG_REF * (1 - fold), fold, -zfall


def flat_surface_z(x, t):
    sag, fold, dz = paper_fold_state(t)
    z = TOP_Z + 0.00026 + dz
    if fold <= 0:
        return z - sag * SAG_REF * plan.shape(x)
    depth = (plan.PAPER_L / 2) * math.sin(math.radians(70)) * 0.92
    return z - depth * fold - sag * SAG_REF * plan.shape(x)


ACC_TOP = TOP_Z + 0.00026 + plan.ACC_H
for f in range(1, NFR + 1):
    tv = tv_of(f)
    if tv < plan.T2 + 0.1:
        sag, fold, dz = paper_fold_state(tv)
        kb = pf.data.shape_keys.key_blocks
        kb["Sag"].value = sag
        kb["Fold"].value = fold
        kb["Sag"].keyframe_insert("value", frame=f)
        kb["Fold"].keyframe_insert("value", frame=f)
        pf.location.z = TOP_Z + 0.00013 + dz
        pf.keyframe_insert("location", frame=f)
        for k, c in enumerate(flat_coins):
            x, y = FC_XY[k]
            d = plan.FLAT_DROPS[k]
            land = d + plan.T_FALL
            base = flat_surface_z(x * (1 - fold), tv) + plan.COIN_T / 2 + k * plan.COIN_T * (1 if k else 0)
            if tv < land:
                u = max(0.0, tv - d)
                z = flat_surface_z(x, land) + plan.COIN_T / 2 + plan.DROP - 0.5 * G * u * u + k * plan.COIN_T
                rx, ry = 0.25 * (1 - u / plan.T_FALL), 0.1
            else:
                z = base
                u = tv - land
                rx = 0.02 * math.exp(-u * 12) * math.sin(u * 50)
                ry = 0.0
                if fold > 0:
                    rx = fold * (0.9 if k else -0.7)
                    ry = fold * 0.3
            xx = x * (1 - fold)
            c.location = (xx, y, z)
            c.rotation_euler = (rx, ry, k * 1.3)
            c.keyframe_insert("location", frame=f)
            c.keyframe_insert("rotation_euler", frame=f)
    if tv >= plan.T2 - 0.1:
        s = plan.acc_sag(tv)
        pa.data.shape_keys.key_blocks["Sag"].value = s / SAG_REF
        pa.data.shape_keys.key_blocks["Sag"].keyframe_insert("value", frame=f)
        for k, c in enumerate(acc_coins):
            d = plan.ACC_DROPS[k]
            if tv < d - 0.1 and f > 1:
                continue
            x, y, lvl = plan.acc_slot(k)
            land = d + plan.T_FALL
            zs = ACC_TOP + plan.COIN_T / 2 + lvl * plan.COIN_T
            if tv < land:
                u = max(0.0, tv - d)
                z = zs - s * plan.shape(x) + plan.DROP - 0.5 * G * u * u
                rx = 0.3 * (1 - max(0.0, u) / plan.T_FALL)
            else:
                z = zs - s * plan.shape(x)
                u = tv - land
                rx = 0.03 * math.exp(-u * 14) * math.sin(u * 55)
            c.location = (x, y, z)
            c.rotation_euler = (rx, 0, k * 0.77)
            c.keyframe_insert("location", frame=f)
            c.keyframe_insert("rotation_euler", frame=f)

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


HITS = [plan.T_COLLAPSE, plan.T_SLIP + 0.2]
CEN = Vector((0.0, 0.0, TOP_Z - 0.01))


def mk(az, r, dz, tgt_dz=0.0, lens=40, tv=0.0):
    loc = polar(az, r, CEN.z + dz, c=(CEN.x, CEN.y))
    tgt = CEN + Vector((0, 0, tgt_dz))
    return dict(loc=loc + handheld(tv, 0.0012) + shake(tv, HITS), target=tgt, lens=lens,
                focus=(Vector((0, 0, TOP_Z + 0.01)) - loc).length, fstop=9.0)


def cam_A(tv, u):
    return mk(lerp(-102, -98, u), 0.36, 0.17, -0.015, 38, tv)


def cam_B(tv, u):
    e = smooth(min(1.0, u * 1.3))
    return mk(lerp(-150, -120, e), lerp(0.34, 0.33, e), lerp(0.09, 0.15, e), 0.0, 38, tv)


def cam_C(tv, u):
    e = smooth(u)
    return mk(lerp(-96, -90, e), lerp(0.33, 0.27, e), lerp(0.17, 0.13, e), 0.005, 38, tv)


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
