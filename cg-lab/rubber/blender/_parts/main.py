# ---------------------------------------------------------------- テーブル（オークの天板）
TW, TD, TT = 1.7, 1.0, 0.04
mat_table = oak_material("TableOak", 1.4, 0.8, 0.85, hue=0.5, rough=(0.2, 0.45), rot=0.0, fine=1200.0)
box("TableTop", (TW, TD, TT), (0, 0, TABLE_Z - TT / 2), mat_table, bevel=0.006, segs=3)
box("TableApron", (TW - 0.1, TD - 0.1, 0.08), (0, 0, TABLE_Z - TT - 0.04), mat_table, bevel=0.003)
for lx in (-TW / 2 + 0.08, TW / 2 - 0.08):
    for ly in (-TD / 2 + 0.08, TD / 2 - 0.08):
        box("TableLeg", (0.065, 0.065, TABLE_Z - TT), (lx, ly, (TABLE_Z - TT) / 2), mat_table, bevel=0.004)

rnd = random.Random(71)
G = plan.G
BAR_Z = plan.BAR_Z
BAR_R = plan.BAR_R
L0 = plan.L0
ROD_R = 0.0025
BW, BT = 0.0026, 0.0010          # 輪ゴムの幅・厚み
ARC_TOP = BAR_R + BT / 2
ARC_BOT = ROD_R + BT / 2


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
def rubber_material():
    m, nd, ln = new_mat("Rubber")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.78, 0.47, 0.17, 1)
    b.inputs["Roughness"].default_value = 0.42
    for k in ("Subsurface Weight", "Subsurface"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.35
            break
    if "Subsurface Radius" in b.inputs:
        b.inputs["Subsurface Radius"].default_value = (0.003, 0.0015, 0.0006)
    if "Subsurface Scale" in b.inputs:
        b.inputs["Subsurface Scale"].default_value = 0.002
    for k in ("Specular IOR Level", "Specular"):
        if k in b.inputs:
            b.inputs[k].default_value = 0.6
            break
    return m


def dowel_material():
    return oak_material("Dowel", 3.0, 0.35, 1.25, hue=0.5, rough=(0.3, 0.5), rot=0.0, fine=1600.0)


mat_rubber = rubber_material()
mat_brass = metal_material("Brass", (0.92, 0.70, 0.38), 0.2)
mat_steel = metal_material("Steel", (0.78, 0.78, 0.80), 0.22)
mat_stamp = paint_material("Stamp", (0.05, 0.04, 0.03), 0.5)
mat_stand = oak_material("StandWalnut", 1.8, 0.7, 0.45, hue=0.5, rough=(0.25, 0.5), rot=90.0, fine=1400.0)
mat_dowel = dowel_material()

# ---------------------------------------------------------------- スタンド（足2つ・柱2本・横棒）
PX = 0.15
for sx in (-1, 1):
    box("Foot", (0.07, 0.14, 0.022), (sx * PX, 0, TABLE_Z + 0.011), mat_stand, bevel=0.002)
    box("Post", (0.024, 0.024, BAR_Z + 0.02 - TABLE_Z - 0.022), (sx * PX, 0, (BAR_Z + 0.02 + TABLE_Z + 0.022) / 2), mat_stand, bevel=0.0015)
bar = cyl("Bar", BAR_R, 2 * PX + 0.05, (0, 0, BAR_Z), mat_dowel, verts=64, rot=(0, math.pi / 2, 0))

# ---------------------------------------------------------------- 1kg のおもり（底が原点）＋フックの棒
weight = bpy.data.objects.new("Weight", None)
sc.collection.objects.link(weight)
WR = plan.W_R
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
ROD_Z = plan.W_TOTAL
for sx in (-1, 1):
    parts.append(cyl("HookPost", 0.0018, ROD_Z - 0.068 + ROD_R, (sx * 0.012, 0, (ROD_Z + 0.068 + ROD_R) / 2 - 0.0015), mat_steel, verts=24))
parts.append(cyl("HookRod", ROD_R, 0.03, (0, 0, ROD_Z), mat_steel, verts=32, rot=(0, math.pi / 2, 0)))
for p in parts:
    p.parent = weight


# ---------------------------------------------------------------- 輪ゴムの部品
def seg_mesh(name):
    """原点が上端、-Z へ長さ1 の平たい帯（幅 BW・厚み BT は scale で変える）"""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = []
    for z in (0.0, -1.0):
        for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
            vs.append(bm.verts.new((x, y, z)))
    for a, b, c, d in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new((vs[a], vs[b], vs[c], vs[d]))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    mat_set(o, mat_rubber)
    bv = o.modifiers.new("Bevel", "BEVEL")
    bv.width = 0.12
    bv.segments = 2
    return o


def arc_mesh(name, R, up, seg=20):
    """y-z 面の半円（上向き=横棒にかかる側）を帯の断面で掃く。原点が円の中心"""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for k in range(seg + 1):
        a = math.pi * k / seg
        cy, cz = -math.cos(a), (math.sin(a) if up else -math.sin(a))
        ring = []
        for dx, dr in ((-BW / 2, -BT / 2), (BW / 2, -BT / 2), (BW / 2, BT / 2), (-BW / 2, BT / 2)):
            r = R + dr
            ring.append(bm.verts.new((dx, cy * r, cz * r)))
        rings.append(ring)
    for k in range(seg):
        a, b = rings[k], rings[k + 1]
        for j in range(4):
            bm.faces.new((a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    mat_set(o, mat_rubber)
    return o


DOWN = Vector((0, 0, -1))


def place_seg(o, top, bot, lam=1.0, f=1):
    d = bot - top
    L = max(1e-4, d.length)
    o.location = top
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = DOWN.rotation_difference(d.normalized())
    s = 1 / math.sqrt(max(1.0, lam))
    o.scale = (BW * s, BT * s, L)
    o.keyframe_insert("location", frame=f)
    o.keyframe_insert("rotation_quaternion", frame=f)
    o.keyframe_insert("scale", frame=f)


# 段ごとに n 本の輪ゴム（各本: 上の半円・下の半円・前後の帯×上下2つ）
BANDS = []
for i, s in enumerate(plan.STAGES):
    n = s["n"]
    t0, t1 = s["t0"], plan.t_end(i) if hasattr(plan, "t_end") else (plan.STAGES[i + 1]["t0"] if i + 1 < len(plan.STAGES) else plan.DURATION)
    bl = []
    for j in range(n):
        xb = (j - (n - 1) / 2) * 0.0042 + rnd.uniform(-0.0004, 0.0004)
        xh = (j - (n - 1) / 2) * 0.0030
        top = arc_mesh(f"BandTop{i}_{j}", ARC_TOP, True)
        bot = arc_mesh(f"BandBot{i}_{j}", ARC_BOT, False)
        segs = {(side, part): seg_mesh(f"Band{i}_{j}_{side}{part}") for side in (-1, 1) for part in ("u", "l")}
        for o in [top, bot] + list(segs.values()):
            show_between(o, t0, t1)
        bl.append(dict(xb=xb, xh=xh, top=top, bot=bot, segs=segs, ph=rnd.uniform(0, 6.28), sp=rnd.uniform(-0.15, 0.15)))
    BANDS.append(bl)


def t_end(i):
    return plan.STAGES[i + 1]["t0"] if i + 1 < len(plan.STAGES) else plan.DURATION


EV = plan.events()

# ---------------------------------------------------------------- 毎フレームのキー
for f in range(1, NFR + 1):
    tv = tv_of(f)
    i = plan.stage_at(tv)
    s = plan.STAGES[i]
    zr, v, broken, tau = plan.state(i, tv)
    # おもり（底の高さ = 輪の中心 - W_TOTAL）。机に落ちたら少し傾いて戻る
    wz = zr - plan.W_TOTAL
    tilt = 0.0
    sw = 0.0
    e = EV[i]
    if broken and e["t_table"] is not None and tv >= e["t_table"]:
        u = tv - e["t_table"]
        tilt = 0.06 * math.exp(-u * 5) * math.sin(u * 22)
    elif not broken and tau > 0:
        sw = 0.012 * math.sin(tau * 3.1 + i) * min(1, tau / 0.6)   # 吊られて少しゆれる
    weight.location = (0, 0, wz)
    weight.rotation_euler = (tilt * 0.6 + sw, tilt, sw * 0.5)
    weight.keyframe_insert("location", frame=f)
    weight.keyframe_insert("rotation_euler", frame=f)
    if not (s["t0"] <= tv < t_end(i)):
        continue
    rod = Vector((0, 0, zr))
    d = BAR_Z - zr - ARC_TOP - ARC_BOT       # 帯の長さ（まっすぐの部分）
    lam = max(1.0, (d + 0.012) / (L0 - ARC_TOP - ARC_BOT + 0.012))
    for b in BANDS[i]:
        b["top"].location = (b["xb"], 0, BAR_Z)
        b["top"].keyframe_insert("location", frame=f)
        if not broken:
            b["bot"].location = (b["xh"], 0, zr)
            b["bot"].rotation_euler = (sw, 0, 0)
            b["bot"].keyframe_insert("location", frame=f)
            b["bot"].keyframe_insert("rotation_euler", frame=f)
            for side in (-1, 1):
                T = Vector((b["xb"], side * ARC_TOP, BAR_Z))
                B = Vector((b["xh"], side * ARC_BOT, zr))
                dd = (B - T).length
                Lr = L0 - ARC_TOP - ARC_BOT
                mid = (T + B) / 2
                if dd < Lr:     # たるんでいる: 外側へふくらむ
                    bulge = math.sqrt(max(0.0, (Lr / 2) ** 2 - (dd / 2) ** 2))
                    mid += Vector((b["sp"] * bulge, side * bulge, 0))
                place_seg(b["segs"][(side, "u")], T, mid, lam, f)
                place_seg(b["segs"][(side, "l")], mid, B, lam, f)
        else:
            u = tau - plan.SIMS[i]["br"][0]
            zb = plan.SIMS[i]["br"][1]
            Lh = (BAR_Z - zb) / 2
            for side in (-1, 1):
                # 上半分: 横棒からぶら下がり、ちぢんでゆれる
                Lr = 0.03 + 0.004 * side
                ln_ = Lr + (Lh - Lr) * math.exp(-u / 0.006)
                ang = side * (0.35 + 0.5 * math.exp(-u * 3) * math.sin(u * 14 + b["ph"]))
                T = Vector((b["xb"], side * ARC_TOP, BAR_Z))
                dirv = Vector((b["sp"] * 0.5, math.sin(ang), -math.cos(ang)))
                place_seg(b["segs"][(side, "u")], T, T + dirv.normalized() * ln_, 1.0, f)
                # 下半分: フックについたまま、上向きにちぢんで倒れる
                Ll = 0.024
                ll = Ll + (Lh - Ll) * math.exp(-u / 0.006)
                ang2 = side * (0.4 + 1.1 * (1 - math.exp(-u * 4)))
                B = Vector((b["xh"], side * ARC_BOT, zr))
                dir2 = Vector((-b["sp"] * 0.5, math.sin(ang2), math.cos(ang2)))
                o = b["segs"][(side, "l")]
                # 帯は「上端が原点」なので、先端→フックの向きで置く
                place_seg(o, B + dir2.normalized() * ll, B, 1.0, f)
            b["bot"].location = (b["xh"], 0, zr)
            b["bot"].rotation_euler = (tilt * 0.6, tilt, 0)
            b["bot"].keyframe_insert("location", frame=f)
            b["bot"].keyframe_insert("rotation_euler", frame=f)


def fcurves_of(o):
    act = o.animation_data.action
    if hasattr(act, "fcurves"):
        return act.fcurves
    from bpy_extras import anim_utils
    return anim_utils.action_get_channelbag_for_slot(act, o.animation_data.action_slot).fcurves


for o in bpy.data.objects:
    if not (o.animation_data and o.animation_data.action):
        continue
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


HITS = [e["t_table"] for e in EV] + [e["t_break"] for e in EV]


def shake(tv, amp=0.0035):
    out = Vector((0, 0, 0))
    for t_ in HITS:
        if t_ is None:
            continue
        u = tv - t_
        if 0 <= u < 0.4:
            out += Vector((0, 0, 1)) * amp * math.exp(-u * 12) * math.sin(u * 70)
    return out


CEN = Vector((0.0, 0.0, TABLE_Z + 0.18))


def mk(az, r, dz, tgt_dz=0.0, lens=38, tv=0.0, focus_z=None):
    loc = polar(az, r, CEN.z + dz, c=(CEN.x, CEN.y))
    tgt = CEN + Vector((0, 0, tgt_dz))
    fz = focus_z if focus_z is not None else CEN.z
    return dict(loc=loc + handheld(tv, 0.0015) + shake(tv), target=tgt, lens=lens,
                focus=(Vector((0, 0, fz)) - loc).length, fstop=8.0)


def cam_A(tv, u):
    return mk(lerp(-106, -103, u), 0.46, 0.02, 0.0, 38, tv)


def cam_A2(tv, u):
    return mk(lerp(-74, -77, u), 0.45, 0.02, 0.0, 38, tv)


def cam_B(tv, u):
    return mk(lerp(-98, -95, u), 0.42, -0.03, -0.015, 38, tv, focus_z=TABLE_Z + 0.12)


def cam_D(tv, u):
    e = smooth(u)
    return mk(lerp(-82, -90, e), lerp(0.47, 0.41, e), lerp(0.02, -0.01, e), lerp(0.0, -0.012, e), 38, tv, focus_z=lerp(CEN.z, TABLE_Z + 0.12, e))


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
