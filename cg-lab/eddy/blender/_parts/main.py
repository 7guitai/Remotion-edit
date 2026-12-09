# ---------------------------------------------------------------- 寸法（sim/fall.py と同じ）
S = plan.sim()
TZ = 0.78                         # 机の上面
PIPE_L = S["PIPE_L"]
PIPE_TOP = TZ + 0.18 + 0.12 + PIPE_L   # 下にスポンジ（12cm 下）と台
R_OUT, R_IN = 0.011, 0.009
MAG_R, MAG_H = 0.0075, S["H_MAG"]
XS = {"acrylic": -0.09, "alu": 0.0, "copper": 0.09}
NAMES = {"acrylic": "透明", "alu": "アルミ", "copper": "銅"}


def tv_of(f):
    return (f - 1) / FPS


FR = np.arange(1, NFR + 1)


def fcurves_of(obj):
    ad = obj.animation_data
    if ad is None or ad.action is None:
        return []
    act = ad.action
    try:
        return list(act.fcurves)
    except Exception:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        return list(cb.fcurves) if cb else []


def bake(owner, path, index, values, interp=1):
    owner.keyframe_insert(path, index=index, frame=1)
    idb = owner if isinstance(owner, bpy.types.ID) else owner.id_data
    fc = [f for f in fcurves_of(idb) if f.data_path.endswith(path) and f.array_index == max(index, 0)][-1]
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(FR))
    co = np.empty(2 * len(FR), np.float32)
    co[0::2] = FR
    co[1::2] = values
    fc.keyframe_points.foreach_set("co", co)
    fc.keyframe_points.foreach_set("interpolation", [interp] * len(FR))
    fc.update()


def key_bool(obj, attr, values):
    prev = None
    for f, v in zip(FR, values):
        if v != prev:
            setattr(obj, attr, v)
            obj.keyframe_insert(attr, frame=int(f))
            prev = v
    for fc in fcurves_of(obj):
        if fc.data_path == attr:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def cyl(name, r, depth, loc, rot=(0, 0, 0), mat=None, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.shade_smooth()
    if mat:
        mat_set(o, mat)
    return o


def tube(name, r_out, r_in, z0, z1, x, y, mat, seg=64, a0=0.0, a1=2 * math.pi):
    """管（a0〜a1 の角度だけ。断面図用に半分にできる）"""
    full = abs(a1 - a0 - 2 * math.pi) < 1e-6
    bm = bmesh.new()
    rings = []
    n = seg if full else seg + 1
    for r in (r_out, r_in):
        for z in (z0, z1):
            rings.append([bm.verts.new((x + r * math.cos(a0 + (a1 - a0) * k / seg), y + r * math.sin(a0 + (a1 - a0) * k / seg), z)) for k in range(n)])
    ob, ot, ib, it = rings
    m = seg
    for k in range(m):
        j = (k + 1) % n
        bm.faces.new([ob[k], ob[j], ot[j], ot[k]])
        bm.faces.new([ib[j], ib[k], it[k], it[j]])
        bm.faces.new([ot[k], ot[j], it[j], it[k]])
        bm.faces.new([ob[j], ob[k], ib[k], ib[j]])
    if not full:
        for e in (0, n - 1):
            bm.faces.new([ob[e], ot[e], it[e], ib[e]] if e == 0 else [ib[e], it[e], ot[e], ob[e]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    mat_set(o, mat)
    return o


# ---------------------------------------------------------------- 材質
def copper_material():
    m, nd, ln = new_mat("Copper")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.55, 0.38, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.22
    b.inputs["Anisotropic"].default_value = 0.6
    tc = nd.new("ShaderNodeTexCoord")
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (300, 300, 3)
    ln.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Detail"].default_value = 4
    ln.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    ln.new(nz.outputs["Fac"], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def acrylic_material():
    m, nd, ln = new_mat("Acrylic")
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    tr = nd.new("ShaderNodeBsdfTransparent")
    gl = nd.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.02
    fr = nd.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.49
    k = nd.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 0.8
    ln.new(fr.outputs[0], k.inputs[0])
    mx = nd.new("ShaderNodeMixShader")
    ln.new(k.outputs[0], mx.inputs[0])
    ln.new(tr.outputs[0], mx.inputs[1])
    ln.new(gl.outputs[0], mx.inputs[2])
    lp_ = nd.new("ShaderNodeLightPath")
    mx2 = nd.new("ShaderNodeMixShader")
    ln.new(lp_.outputs["Is Shadow Ray"], mx2.inputs[0])
    ln.new(mx.outputs[0], mx2.inputs[1])
    ln.new(nd.new("ShaderNodeBsdfTransparent").outputs[0], mx2.inputs[2])
    ln.new(mx2.outputs[0], out.inputs[0])
    return m


def emit_material(name, col, strength):
    m, nd, ln = new_mat(name)
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    em = nd.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = strength
    ln.new(em.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def ring_material(name, col, direction):
    """うず電流のリング: 流れる向きに動く明るい筋（角度 + 時間）"""
    m, nd, ln = new_mat(name)
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Object"], sep.inputs[0])
    at = nd.new("ShaderNodeMath"); at.operation = "ARCTAN2"
    ln.new(sep.outputs[1], at.inputs[0]); ln.new(sep.outputs[0], at.inputs[1])
    sc_ = nd.new("ShaderNodeMath"); sc_.operation = "MULTIPLY"; sc_.inputs[1].default_value = 6 / (2 * math.pi)
    ln.new(at.outputs[0], sc_.inputs[0])
    tv_ = nd.new("ShaderNodeValue"); tv_.name = "Time"
    ad = nd.new("ShaderNodeMath"); ad.operation = "ADD"
    ln.new(sc_.outputs[0], ad.inputs[0])
    mt = nd.new("ShaderNodeMath"); mt.operation = "MULTIPLY"; mt.inputs[1].default_value = -1.2 * direction
    ln.new(tv_.outputs[0], mt.inputs[0])
    ln.new(mt.outputs[0], ad.inputs[1])
    fr = nd.new("ShaderNodeMath"); fr.operation = "FRACT"
    ln.new(ad.outputs[0], fr.inputs[0])
    pw = nd.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 3.0
    ln.new(fr.outputs[0], pw.inputs[0])
    st = nd.new("ShaderNodeMath"); st.operation = "MULTIPLY_ADD"
    st.inputs[1].default_value = 14.0
    st.inputs[2].default_value = 2.5
    ln.new(pw.outputs[0], st.inputs[0])
    gain = nd.new("ShaderNodeValue"); gain.name = "Gain"
    g2 = nd.new("ShaderNodeMath"); g2.operation = "MULTIPLY"
    ln.new(st.outputs[0], g2.inputs[0]); ln.new(gain.outputs[0], g2.inputs[1])
    em = nd.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    ln.new(g2.outputs[0], em.inputs["Strength"])
    ln.new(em.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


mat_cu = copper_material()
mat_al = metal_material("AluminumPipe", (0.82, 0.83, 0.85), 0.28)
mat_ac = acrylic_material()
mat_mag = metal_material("NickelMagnet", (0.82, 0.82, 0.8), 0.12)
mat_black = paint_material("BlackSteel", (0.02, 0.02, 0.022), 0.4)
mat_table = paint_material("TableBlack", (0.012, 0.012, 0.014), 0.6)
mat_backdrop = paint_material("Backdrop", (0.018, 0.02, 0.026), 0.9)
mat_foam = paint_material("Foam", (0.035, 0.035, 0.04), 0.95)
mat_steel = metal_material("Steel", (0.75, 0.75, 0.76), 0.3)
PIPE_MAT = {"acrylic": mat_ac, "alu": mat_al, "copper": mat_cu}

# ---------------------------------------------------------------- 机・背景
box("TableTop", (1.6, 0.9, 0.04), (0.0, 0.05, TZ - 0.02), mat_table, bevel=0.004)
for lx in (-0.75, 0.75):
    for ly in (-0.35, 0.45):
        box("TableLeg", (0.05, 0.05, TZ - 0.04), (lx, ly, (TZ - 0.04) / 2), mat_black, bevel=0.003)
box("Backdrop", (4.0, 0.04, 3.5), (0.0, 1.2, 1.75), mat_backdrop)
box("Backdrop2", (0.04, 3.0, 3.5), (1.8, 0.0, 1.75), mat_backdrop)
box("Backdrop3", (0.04, 3.0, 3.5), (-1.8, 0.0, 1.75), mat_backdrop)

# ---------------------------------------------------------------- 台: 黒い柱2本と横の腕（パイプを上と下で留める）、下にスポンジの受け
FOAM_TOP = PIPE_TOP - PIPE_L - S["GAP_BOT"]
for sx in (-1, 1):
    box("Post", (0.03, 0.03, PIPE_TOP + 0.06 - TZ), (sx * 0.2, 0.06, (PIPE_TOP + 0.06 + TZ) / 2), mat_black, bevel=0.003)
    box("PostFoot", (0.12, 0.2, 0.015), (sx * 0.2, 0.03, TZ + 0.0075), mat_black, bevel=0.003)
for zc in (PIPE_TOP - 0.04, PIPE_TOP - PIPE_L + 0.04):
    box("Arm", (0.43, 0.02, 0.02), (0.0, 0.05, zc), mat_black, bevel=0.002)
    for k, x in XS.items():
        bpy.ops.mesh.primitive_torus_add(major_radius=R_OUT + 0.0025, minor_radius=0.0025, location=(x, 0.0, zc))
        mat_set(bpy.context.object, mat_black)
        box("ClampBar", (0.006, 0.04, 0.012), (x, 0.03, zc), mat_black, bevel=0.001)
box("FoamBase", (0.30, 0.09, FOAM_TOP - 0.025 - TZ), (0.0, 0.0, (FOAM_TOP - 0.025 + TZ) / 2), mat_black, bevel=0.004)
box("FoamPad", (0.30, 0.09, 0.025), (0.0, 0.0, FOAM_TOP - 0.0125), mat_foam, bevel=0.006)

# ---------------------------------------------------------------- パイプ（銅は断面図のときに手前半分を消せるように、2つに分ける）
CUT = [plan.shot_at(tv_of(f)).get("cutaway", False) for f in FR]
for k, x in XS.items():
    if k == "copper":
        back = tube("Pipe_copper_back", R_OUT, R_IN, PIPE_TOP - PIPE_L, PIPE_TOP, x, 0.0, mat_cu, a0=0.0, a1=math.pi)
        front = tube("Pipe_copper_front", R_OUT, R_IN, PIPE_TOP - PIPE_L, PIPE_TOP, x, 0.0, mat_cu, a0=math.pi, a1=2 * math.pi)
        key_bool(front, "hide_render", CUT)
    else:
        tube(f"Pipe_{k}", R_OUT, R_IN, PIPE_TOP - PIPE_L, PIPE_TOP, x, 0.0, PIPE_MAT[k])

# ---------------------------------------------------------------- 磁石（ニッケルめっきの円柱）と、上の台（すべり板）
GATE_Z = PIPE_TOP + S["GAP_TOP"]
mags = {}
for k, x in XS.items():
    m_ = cyl(f"Magnet_{k}", MAG_R, MAG_H, (x, 0.0, GATE_Z + MAG_H / 2), mat=mat_mag, verts=48)
    bv = m_.modifiers.new("bev", "BEVEL")
    bv.width = 0.0007
    bv.segments = 2
    zs = [PIPE_TOP + plan.mag_z(tv_of(f), k) + MAG_H / 2 for f in FR]
    bake(m_, "location", 2, zs)
    mags[k] = m_
gate = box("Gate", (0.36, 0.05, 0.004), (0.0, 0.0, GATE_Z - 0.002), mat_ac, bevel=0.001)
box("GateRail", (0.43, 0.012, 0.008), (0.0, 0.035, GATE_Z - 0.004), mat_black, bevel=0.001)
# すべり板: 落とす瞬間に奥へ 6cm すべる（落とす時刻の 0.03 秒前から）
rel = []
for s in EDIT["shots"]:
    for k, st in s["pipes"].items():
        if st[0] == "drop":
            rel.append(st[1])
gy = []
for f in FR:
    tv = tv_of(f)
    s = plan.shot_at(tv)
    tops = [k for k in XS if plan.ts_of(tv, k) is None]
    open_ = 0.0
    for r in rel:
        if s["start"] <= r < s["end"] and tv >= r - 0.03:
            open_ = min(1.0, (tv - (r - 0.03)) / 0.06)
    gy.append(0.06 * smooth(open_) if not tops or open_ > 0 else 0.0)
bake(gate, "location", 1, gy)

# ---------------------------------------------------------------- 断面図: 磁力線とうず電流のリング（銅の磁石についていく）
CU = mags["copper"]
fl_mat = emit_material("FieldLine", (0.35, 0.7, 1.0), 6.0)
field = bpy.data.objects.new("Field", None)
sc.collection.objects.link(field)
field.parent = CU
for a_ in (0.0, math.pi):
    for r0 in (0.0025, 0.0045, 0.0062):
        # 双極子の磁力線 r = C sin^2(θ)（C は磁石の上の面で r0 を通る値）
        C = r0 / math.sin(math.atan2(r0, MAG_H / 2)) ** 2 * 1.0
        pts = []
        for i in range(61):
            th = 0.08 + (math.pi - 0.16) * i / 60
            rr = C * math.sin(th) ** 2
            pts.append((rr * math.sin(th) * math.cos(a_), rr * math.sin(th) * math.sin(a_), rr * math.cos(th)))
        cu_ = bpy.data.curves.new("FL", "CURVE")
        cu_.dimensions = "3D"
        sp = cu_.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for p_, q in zip(sp.points, pts):
            p_.co = (*q, 1)
        cu_.bevel_depth = 0.0004
        o = bpy.data.objects.new("FieldLine", cu_)
        sc.collection.objects.link(o)
        o.parent = field
        o.data.materials.append(fl_mat)
rings = []
for side, col, direc in ((-1, (1.0, 0.45, 0.12), 1), (1, (0.4, 0.75, 1.0), -1)):
    rm = ring_material(f"Eddy{side}", col, direc)
    for dz in (0.010, 0.019):
        bpy.ops.mesh.primitive_torus_add(major_radius=R_IN + 0.0006, minor_radius=0.0009, major_segments=64, minor_segments=8,
                                         location=(0, 0, 0))
        o = bpy.context.object
        o.name = "EddyRing"
        mat_set(o, rm)
        o.parent = CU
        o.location = (0, 0, side * (MAG_H / 2 + dz))
        rings.append((o, rm))
SHOW_INSIDE = [not c for c in CUT]
for o in list(field.children) + [r for r, _ in rings]:
    key_bool(o, "hide_render", SHOW_INSIDE)
for _, rm in rings:
    t_node = rm.node_tree.nodes["Time"].outputs[0]
    g_node = rm.node_tree.nodes["Gain"].outputs[0]
    bake(rm.node_tree, 'nodes["Time"].outputs[0].default_value', -1, [tv_of(f) for f in FR])
    bake(rm.node_tree, 'nodes["Gain"].outputs[0].default_value', -1,
         [min(1.0, abs(plan.speed(tv_of(f), "copper")) / 0.02) for f in FR])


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


def orbit(az, el, dist, tgt):
    az, el = math.radians(az), math.radians(el)
    return Vector(tgt) + dist * Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))


XC = XS["copper"]
MID = Vector((0.0, 0.0, PIPE_TOP - PIPE_L / 2))


def cam_A(tv, u):
    # 銅のパイプの上 → 落としたあと、ゆっくり下へ → 出口
    t = tv
    if t < 3.4:
        e = 0.0
    else:
        e = smoother(clamp((t - 3.4) / 3.8))
    tgt = vlerp(Vector((XC - 0.01, 0, PIPE_TOP - 0.02)), Vector((XC - 0.01, 0, FOAM_TOP + 0.06)), e)
    loc = tgt + Vector((-0.12, -0.55, lerp(0.10, 0.06, e)))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=50, focus=(Vector((XC, 0, tgt.z)) - loc).length, fstop=4.0)


def cam_wide(az0, az1, el, dist, lens=35):
    def f(tv, u):
        e = smooth(u)
        loc = orbit(lerp(az0, az1, e), el, dist, MID)
        return dict(loc=loc + handheld(tv, 0.003), target=MID, lens=lens, focus=(MID - loc).length, fstop=8.0)
    return f


def cam_E(tv, u):
    # 断面図: 銅の磁石の横から、少し上から。磁石を追う
    z = PIPE_TOP + plan.mag_z(tv, "copper") + MAG_H / 2
    e = smoother(u)
    tgt = Vector((XC, 0.0, z))
    loc = orbit(lerp(-100, -78, e), lerp(14, 8, e), lerp(0.16, 0.13, e), tgt)
    return dict(loc=loc, target=tgt, lens=50, focus=(tgt - loc).length, fstop=5.6)


CAMS = {"A_hook": cam_A, "B_compare": cam_wide(-96, -92, 6, 1.75), "C_race": cam_wide(-90, -86, 4, 1.8),
        "D_check": cam_wide(-80, -84, 8, 1.6), "E_inside": cam_E, "F_use": cam_wide(-110, -105, 10, 1.7),
        "G_end": cam_wide(-70, -100, 12, 1.9)}

for s in EDIT["shots"]:
    cd = bpy.data.cameras.new(f"Cam_{s['id']}")
    cd.sensor_fit = "AUTO"
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_blades = 7
    cd.clip_start = 0.005
    cd.clip_end = 100
    cam = bpy.data.objects.new(f"Cam_{s['id']}", cd)
    sc.collection.objects.link(cam)
    f0 = int(round(s["start"] * FPS)) + 1
    f1 = int(round(s["end"] * FPS))
    for f in range(f0, f1 + 1):
        tv = tv_of(f)
        u = (f - f0) / max(1, f1 - f0)
        c = CAMS[s["id"]](tv, u)
        look(cam, c["loc"], c["target"], c.get("roll", 0.0))
        cd.lens = c["lens"]
        cd.dof.focus_distance = c["focus"]
        cd.dof.aperture_fstop = c["fstop"]
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cd.keyframe_insert("lens", frame=f)
        cd.dof.keyframe_insert("focus_distance", frame=f)
        cd.dof.keyframe_insert("aperture_fstop", frame=f)
    m = sc.timeline_markers.new(s["id"], frame=f0)
    m.camera = cam
    if f0 == 1:
        sc.camera = cam

# ---------------------------------------------------------------- 光: 後ろの縦長の光2本（パイプの輪郭）と、上からのやわらかい光
for sx in (-1, 1):
    L = bpy.data.lights.new("StripBack", "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = 0.15, 1.6
    L.energy = 60.0
    L.color = (1.0, 0.97, 0.93)
    lo = bpy.data.objects.new("StripBack", L)
    lo.location = (sx * 0.5, 0.7, PIPE_TOP - 0.4)
    lo.rotation_mode = "QUATERNION"
    lo.rotation_quaternion = (MID - lo.location).to_track_quat("-Z", "Y")
    lo.visible_camera = False
    sc.collection.objects.link(lo)
L = bpy.data.lights.new("TopSoft", "AREA")
L.shape = "RECTANGLE"
L.size, L.size_y = 1.0, 0.6
L.energy = 25.0
lo = bpy.data.objects.new("TopSoft", L)
lo.location = (0.0, -0.4, PIPE_TOP + 0.7)
lo.rotation_euler = (math.radians(25), 0, 0)
lo.visible_camera = False
sc.collection.objects.link(lo)
# 断面図用の小さな光（銅の中を照らす）
L = bpy.data.lights.new("InsideFill", "POINT")
L.energy = 0.6
L.shadow_soft_size = 0.02
lo = bpy.data.objects.new("InsideFill", L)
lo.parent = CU
lo.location = (0.0, -0.05, 0.03)
sc.collection.objects.link(lo)
