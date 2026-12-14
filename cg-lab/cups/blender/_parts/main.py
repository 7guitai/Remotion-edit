# ---------------------------------------------------------------- テーブル（オークの天板）
TW, TD, TT = 1.7, 1.0, 0.04
mat_table = oak_material("TableOak", 1.4, 0.8, 0.85, hue=0.5, rough=(0.2, 0.45), rot=0.0, fine=1200.0)
box("TableTop", (TW, TD, TT), (0, 0, TABLE_Z - TT / 2), mat_table, bevel=0.006, segs=3)
box("TableApron", (TW - 0.1, TD - 0.1, 0.08), (0, 0, TABLE_Z - TT - 0.04), mat_table, bevel=0.003)
for lx in (-TW / 2 + 0.08, TW / 2 - 0.08):
    for ly in (-TD / 2 + 0.08, TD / 2 - 0.08):
        box("TableLeg", (0.065, 0.065, TABLE_Z - TT), (lx, ly, (TABLE_Z - TT) / 2), mat_table, bevel=0.004)

rnd = random.Random(29)
EV = plan.events()
CUP_H, CUP_RB, CUP_RT, H_CR = plan.CUP_H, plan.CUP_RB, plan.CUP_RT, plan.H_CR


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
def cup_material():
    """白い紙コップに、水色の帯と白い水玉（UV: u=周, v=高さ）"""
    m, nd, ln = new_mat("CupPaper")
    b = nd["Principled BSDF"]
    uv = nd.new("ShaderNodeUVMap")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(uv.outputs["UV"], sep.inputs["Vector"])
    # 帯: v が 0.30〜0.62
    r1 = nd.new("ShaderNodeMath"); r1.operation = "GREATER_THAN"; r1.inputs[1].default_value = 0.30
    r2 = nd.new("ShaderNodeMath"); r2.operation = "LESS_THAN"; r2.inputs[1].default_value = 0.62
    ln.new(sep.outputs["Y"], r1.inputs[0]); ln.new(sep.outputs["Y"], r2.inputs[0])
    band = nd.new("ShaderNodeMath"); band.operation = "MULTIPLY"
    ln.new(r1.outputs[0], band.inputs[0]); ln.new(r2.outputs[0], band.inputs[1])
    # 水玉
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (22.0, 7.0, 1.0)
    ln.new(uv.outputs["UV"], mp.inputs["Vector"])
    vo = nd.new("ShaderNodeTexVoronoi")
    vo.feature = "F1"
    vo.inputs["Randomness"].default_value = 0.0
    ln.new(mp.outputs["Vector"], vo.inputs["Vector"])
    dot = nd.new("ShaderNodeMath"); dot.operation = "LESS_THAN"; dot.inputs[1].default_value = 0.22
    ln.new(vo.outputs["Distance"], dot.inputs[0])
    blue = nd.new("ShaderNodeMath"); blue.operation = "MULTIPLY"
    inv = nd.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    ln.new(dot.outputs[0], inv.inputs[1])
    ln.new(band.outputs[0], blue.inputs[0]); ln.new(inv.outputs[0], blue.inputs[1])
    mix = nd.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (0.95, 0.95, 0.93, 1)
    mix.inputs[7].default_value = (0.20, 0.55, 0.78, 1)
    ln.new(blue.outputs[0], mix.inputs[0])
    ln.new(mix.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    for k in ("Subsurface Weight", "Subsurface"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.12
            break
    if "Subsurface Scale" in b.inputs:
        b.inputs["Subsurface Scale"].default_value = 0.001
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1400.0
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.03
    ln.new(nz.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def iron_material():
    m, nd, ln = new_mat("CastIron")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.09, 0.09, 0.10, 1)
    b.inputs["Metallic"].default_value = 0.7
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 600.0
    nz.inputs["Detail"].default_value = 8.0
    rr = nd.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.38
    rr.inputs["To Max"].default_value = 0.6
    ln.new(nz.outputs["Fac"], rr.inputs["Value"])
    ln.new(rr.outputs["Result"], b.inputs["Roughness"])
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    ln.new(nz.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


mat_cup = cup_material()
mat_iron = iron_material()
mat_white = paint_material("StampWhite", (0.85, 0.85, 0.82), 0.5)
mat_ply = oak_material("Plywood", 2.2, 0.55, 1.05, hue=0.5, rough=(0.35, 0.6), rot=0.0, fine=1500.0)

# ---------------------------------------------------------------- 紙コップ（逆さ。原点=机の上、口の中心）
NSEG, NH = 72, 30
PROF = []   # (r, h, 壁の高さ比 or None)
for k in range(5):           # 口の巻き（外へ丸まる）
    a = math.pi * k / 4
    PROF.append((CUP_RB + 0.0012 - 0.0012 * math.cos(a), 0.0012 - 0.0012 * math.cos(a) * 0 + 0.0012 * math.sin(a) * 0.9, 0.0))
for k in range(1, NH + 1):
    v = k / NH
    PROF.append((lerp(CUP_RB, CUP_RT, v), 0.0024 + (CUP_H - 0.0024) * v, v))
PROF.append((CUP_RT - 0.0018, CUP_H, 1.0))
PROF.append((CUP_RT - 0.0022, CUP_H - 0.004, 1.0))
PROF.append((CUP_RT * 0.5, CUP_H - 0.0042, None))
PROF.append((0.0006, CUP_H - 0.0042, None))


def crushed(r, h, v, th, seed):
    """つぶれた形: 高さを H_CR に縮め、壁はジグザグにふくらむ"""
    if v is None:   # 底の円板（上面）: そのまま下へ
        return r * 1.02, H_CR - 0.0042 + 0.0004 * noise.noise(Vector((r * 300, th, seed)))
    hh = H_CR * (h / CUP_H) ** 0.9
    ph = seed * 2.1
    fold = abs(math.sin(math.pi * v * 4.5 + 0.6 * math.sin(3 * th + ph)))
    wr = 0.30 * fold * (1 - 0.6 * (v < 0.05)) + 0.06 * noise.noise(Vector((math.cos(th) * 4, math.sin(th) * 4, v * 6 + seed)))
    lob = 0.08 * math.sin(5 * th + ph) * math.sin(math.pi * v)
    return r * (1 + wr + lob), hh + 0.0015 * noise.noise(Vector((th * 3, v * 9, seed)))


def make_cup(name, seed):
    bm = bmesh.new()
    rows = []
    for (r, h, v) in PROF:
        row = []
        for j in range(NSEG):
            th = 2 * math.pi * j / NSEG
            row.append(bm.verts.new((r * math.cos(th), r * math.sin(th), h)))
        rows.append(row)
    uvl = bm.loops.layers.uv.new("UVMap")
    for i in range(len(rows) - 1):
        for j in range(NSEG):
            j2 = (j + 1) % NSEG
            f = bm.faces.new((rows[i][j], rows[i][j2], rows[i + 1][j2], rows[i + 1][j]))
            vv = [PROF[i][2], PROF[i][2], PROF[i + 1][2], PROF[i + 1][2]]
            uu = [j / NSEG, (j + 1) / NSEG, (j + 1) / NSEG, j / NSEG]
            for lp, u_, v_ in zip(f.loops, uu, vv):
                lp[uvl].uv = (u_, v_ if v_ is not None else 1.0)
    bm.faces.new(list(reversed(rows[-1])))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    me.shade_smooth()
    mat_set(o, mat_cup)
    o.shape_key_add(name="Basis")
    kc = o.shape_key_add(name="Crush", from_mix=False)
    idx = 0
    for (r, h, v) in PROF:
        for j in range(NSEG):
            th = 2 * math.pi * j / NSEG
            r2, h2 = crushed(r, h, v, th, seed)
            kc.data[idx].co = (r2 * math.cos(th), r2 * math.sin(th), h2)
            idx += 1
    sl = o.modifiers.new("Solid", "SOLIDIFY")
    sl.thickness = 0.0004
    sl.offset = -1
    return o


CUPS = []   # (段, obj)
for i, s in enumerate(plan.STAGES):
    t1 = plan.STAGES[i + 1]["t0"] if i + 1 < len(plan.STAGES) else plan.DURATION + 1
    for k, (x, y) in enumerate(plan.CUP_XY[s["n"]]):
        c = make_cup(f"Cup{s['n']}_{k}", seed=i * 7 + k * 3.3)
        c.location = (x, y, TABLE_Z)
        c.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        show_between(c, s["t0"], t1)
        CUPS.append((i, c))

# ---------------------------------------------------------------- 板＋鉄の円盤6枚（原点=板の底の中心）
load = bpy.data.objects.new("Load", None)
sc.collection.objects.link(load)
BW, BD, BT = plan.BOARD
bo = box("Board", (BW, BD, BT), (0, 0, BT / 2), mat_ply, bevel=0.0015)
bo.parent = load
z = BT
for k in range(plan.N_PLATES):
    pr = plan.PLATE_R
    pl = cyl(f"Plate{k}", pr, plan.PLATE_T, (0, 0, 0), mat_iron, verts=128)
    bv = pl.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.003
    bv.segments = 3
    bv.limit_method = "ANGLE"
    # 外周の盛り上がりと中心の穴のまわり（上面）
    bpy.ops.mesh.primitive_torus_add(major_radius=pr - 0.012, minor_radius=0.0035, major_segments=128, minor_segments=12,
                                     location=(0, 0, plan.PLATE_T / 2))
    rim = bpy.context.object
    rim.scale = (1, 1, 0.4)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.03, minor_radius=0.004, major_segments=64, minor_segments=12,
                                     location=(0, 0, plan.PLATE_T / 2))
    hub = bpy.context.object
    hub.scale = (1, 1, 0.5)
    hole = cyl("Hole", 0.0145, plan.PLATE_T + 0.002, (0, 0, 0), paint_material(f"HoleDark{k}", (0.01, 0.01, 0.01), 0.8), verts=48)
    for p in (rim, hub):
        p.data.shade_smooth()
        mat_set(p, mat_iron)
    for p in (rim, hub, hole):
        p.parent = pl
    ox, oy = rnd.uniform(-0.004, 0.004), rnd.uniform(-0.004, 0.004)
    pl.location = (ox, oy, z + plan.PLATE_T / 2)
    pl.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
    pl.parent = load
    z += plan.PLATE_T
    if k == plan.N_PLATES - 1:
        txt = bpy.data.curves.new("PText", "FONT")
        txt.body = "10kg"
        txt.size = 0.026
        txt.extrude = 0.0004
        txt.align_x = "CENTER"
        txt.align_y = "CENTER"
        to = bpy.data.objects.new("PText", txt)
        sc.collection.objects.link(to)
        mat_set(to, mat_white)
        to.location = (0, -0.07, plan.PLATE_T / 2 + 0.0008)
        to.parent = pl
        to.rotation_euler = (0, 0, -pl.rotation_euler.z)
# 側面の「10kg」（正面から見える刻印）を各円盤に
for k in range(plan.N_PLATES):
    pl = bpy.data.objects[f"Plate{k}"]
    txt = bpy.data.curves.new(f"SText{k}", "FONT")
    txt.body = "10kg"
    txt.size = 0.016
    txt.extrude = 0.0003
    txt.align_x = "CENTER"
    txt.align_y = "CENTER"
    to = bpy.data.objects.new(f"SText{k}", txt)
    sc.collection.objects.link(to)
    mat_set(to, mat_white)
    to.parent = load
    to.location = (pl.location.x, pl.location.y - plan.PLATE_R - 0.0004, pl.location.z)
    to.rotation_euler = (math.pi / 2, 0, 0)

# ---------------------------------------------------------------- 毎フレームのキー
for f in range(1, NFR + 1):
    tv = tv_of(f)
    i, st = plan.at(tv)
    load.location = (0, 0, TABLE_Z + st["h"] + st["gap"])
    rx, ry = st["tilt"]
    load.rotation_euler = (math.radians(rx), math.radians(ry), 0)
    load.keyframe_insert("location", frame=f)
    load.keyframe_insert("rotation_euler", frame=f)
    for (ci, c) in CUPS:
        if ci != i and f > 1:
            continue
        kb = c.data.shape_keys.key_blocks["Crush"]
        kb.value = st["crush"] if ci == i else 0.0
        kb.keyframe_insert("value", frame=f)
        c.scale = (1 + 0.6 * st["sq"], 1 + 0.6 * st["sq"], 1 - st["sq"]) if ci == i else (1, 1, 1)
        c.keyframe_insert("scale", frame=f)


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


HITS = [e["t_table"] for e in EV]


def shake(tv, amp=0.004):
    out = Vector((0, 0, 0))
    for t_ in HITS:
        if t_ is None:
            continue
        u = tv - t_
        if 0 <= u < 0.45:
            out += Vector((0, 0, 1)) * amp * math.exp(-u * 11) * math.sin(u * 70)
    return out


CEN = Vector((0.0, 0.0, TABLE_Z + 0.12))


def mk(az, r, dz, tgt_dz=0.0, lens=38, tv=0.0, focus_z=None):
    loc = polar(az, r, CEN.z + dz, c=(CEN.x, CEN.y))
    tgt = CEN + Vector((0, 0, tgt_dz))
    fz = focus_z if focus_z is not None else CEN.z
    return dict(loc=loc + handheld(tv, 0.002) + shake(tv), target=tgt, lens=lens,
                focus=(Vector((0, 0, fz)) - loc).length, fstop=8.0)


def cam_A(tv, u):
    return mk(lerp(-112, -108, u), 0.68, 0.10, 0.15, 38, tv)


def cam_A2(tv, u):
    return mk(lerp(-68, -72, u), 0.68, 0.08, 0.15, 38, tv)


def cam_B(tv, u):
    return mk(lerp(-100, -94, u), 0.56, -0.085, 0.07, 38, tv, focus_z=TABLE_Z + 0.03)


def cam_D(tv, u):
    e = smooth(min(1.0, u * 1.6))
    return mk(lerp(-80, -96, u), lerp(0.56, 0.82, e), lerp(-0.085, 0.12, e), lerp(0.07, 0.17, e), 38, tv,
              focus_z=lerp(TABLE_Z + 0.03, CEN.z, e))


CAMS = {"A": cam_A, "A2": cam_A2, "B": cam_B, "D": cam_D}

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
