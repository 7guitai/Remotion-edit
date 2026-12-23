# ---------------------------------------------------------------- テーブル（オークの天板）
TW, TD, TT = 1.7, 1.0, 0.04
mat_table = oak_material("TableOak", 1.4, 0.8, 0.85, hue=0.5, rough=(0.2, 0.45), rot=0.0, fine=1200.0)
box("TableTop", (TW, TD, TT), (0, 0, TABLE_Z - TT / 2), mat_table, bevel=0.006, segs=3)
box("TableApron", (TW - 0.1, TD - 0.1, 0.08), (0, 0, TABLE_Z - TT - 0.04), mat_table, bevel=0.003)
for lx in (-TW / 2 + 0.08, TW / 2 - 0.08):
    for ly in (-TD / 2 + 0.08, TD / 2 - 0.08):
        box("TableLeg", (0.065, 0.065, TABLE_Z - TT), (lx, ly, (TABLE_Z - TT) / 2), mat_table, bevel=0.004)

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


rnd = random.Random(70)


def tv_of(f):
    return (f - 1) / FPS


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



# ---------------------------------------------------------------- マテリアル
def egg_material(name, base_a, base_b):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 260.0
    nz.inputs["Detail"].default_value = 8.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nd.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = base_a
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = base_b
    ln.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    # 回っているのが見えるよう、鉛筆で縦に1本線（object の x≈0）と点
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Object"], sep.inputs["Vector"])
    ab = nd.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
    ln.new(sep.outputs["X"], ab.inputs[0])
    st = nd.new("ShaderNodeMath"); st.operation = "LESS_THAN"; st.inputs[1].default_value = 0.0011
    ln.new(ab.outputs["Value"], st.inputs[0])
    fr = nd.new("ShaderNodeMath"); fr.operation = "GREATER_THAN"; fr.inputs[1].default_value = 0.0
    ln.new(sep.outputs["Y"], fr.inputs[0])
    line = nd.new("ShaderNodeMath"); line.operation = "MULTIPLY"
    ln.new(st.outputs["Value"], line.inputs[0]); ln.new(fr.outputs["Value"], line.inputs[1])
    mix = nd.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["B"].default_value = (0.05, 0.05, 0.06, 1)
    ln.new(line.outputs["Value"], mix.inputs["Factor"])
    ln.new(ramp.outputs["Color"], mix.inputs["A"])
    ln.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    for k, v in (("Subsurface Weight", 0.25), ("Subsurface Scale", 0.004)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    nz2 = nd.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 1400.0
    ln.new(tc.outputs["Object"], nz2.inputs["Vector"])
    ln.new(nz2.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


mat_egg_a = egg_material("EggA", (0.80, 0.70, 0.58, 1), (0.88, 0.80, 0.69, 1))
mat_egg_b = egg_material("EggB", (0.79, 0.69, 0.57, 1), (0.87, 0.79, 0.68, 1))
mat_card = paint_material("Card", (0.92, 0.91, 0.88), 0.7)
mat_ink = paint_material("Ink", (0.04, 0.04, 0.05), 0.6)
mat_red = paint_material("InkRed", (0.75, 0.08, 0.06), 0.6)
mat_pencil = paint_material("Pencil", (0.95, 0.70, 0.08), 0.35, coat=0.6)
mat_eraser = paint_material("Eraser", (0.90, 0.45, 0.50), 0.8)
mat_ferrule = metal_material("Ferrule", (0.80, 0.78, 0.74), 0.3)
mat_wood = oak_material("PencilWood", 3.0, 0.4, 1.3, hue=0.5, rough=(0.5, 0.7), rot=0.0, fine=2000.0)
EGG_H, EGG_D = plan.EGG_H, plan.EGG_D


# ---------------------------------------------------------------- 卵（原点は中心、長い軸が z）
def egg_mesh(name, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=1.0)
    o = bpy.context.object
    o.name = name
    for v in o.data.vertices:
        z = v.co.z
        k = 1.0 + 0.11 * z
        v.co.x *= k * EGG_D / 2 / 1.03
        v.co.y *= k * EGG_D / 2 / 1.03
        v.co.z = z * EGG_H / 2
    o.data.shade_smooth()
    mat_set(o, mat)
    return o


def egg_rig(name, x, mat):
    yaw = bpy.data.objects.new(name + "Yaw", None)
    sc.collection.objects.link(yaw)
    yaw.location = (x, 0, TABLE_Z + EGG_D / 2)
    yaw.rotation_mode = "XYZ"
    tilt = bpy.data.objects.new(name + "Tilt", None)
    sc.collection.objects.link(tilt)
    tilt.parent = yaw
    tilt.rotation_mode = "XYZ"
    e = egg_mesh(name, mat)
    e.parent = tilt
    e.rotation_mode = "XYZ"
    return yaw, tilt, e


b_yaw, b_tilt, b_egg = egg_rig("Boiled", plan.BOILED_X, mat_egg_a)
r_yaw, r_tilt, r_egg = egg_rig("Raw", plan.RAW_X, mat_egg_b)
b_yaw.rotation_euler = (0, 0, 0.3)
r_yaw.rotation_euler = (0, 0, -0.2)


# ---------------------------------------------------------------- 名札（三角に折ったカード）
def label(text, x, col):
    g = bpy.data.objects.new("Label", None)
    sc.collection.objects.link(g)
    W, Hc, A = 0.062, 0.032, math.radians(62)
    for s in (-1, 1):
        p = box("CardFace", (W, 0.0006, Hc), (0, 0, 0), mat_card)
        p.parent = g
        p.rotation_euler = (s * (math.pi / 2 - A), 0, 0)
        p.location = (0, s * math.cos(A) * Hc / 2, math.sin(A) * Hc / 2)
    cu = bpy.data.curves.new("LabelText", "FONT")
    cu.body = text
    try:
        cu.font = bpy.data.fonts.load(str(ROOT / "fonts" / "ipag.ttf"))
    except Exception as ex:
        print("font", ex)
    cu.size = 0.016
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.extrude = 0.0002
    t = bpy.data.objects.new("LabelText", cu)
    sc.collection.objects.link(t)
    mat_set(t, col)
    t.parent = g
    t.rotation_euler = (A, 0, 0)
    t.location = (0, -math.cos(A) * Hc / 2 - 0.0006, math.sin(A) * Hc / 2)
    g.location = (x, -0.085, TABLE_Z)
    return g


label("ゆで卵", plan.BOILED_X, mat_ink)
label("生卵", plan.RAW_X, mat_red)

# ---------------------------------------------------------------- 鉛筆（消しゴム側で生卵を止める）
pencil = bpy.data.objects.new("Pencil", None)
sc.collection.objects.link(pencil)
PL = 0.17
pparts = [cyl("PencilBody", 0.0038, PL, (0, 0, PL / 2 + 0.014), mat_pencil, 6),
          cyl("Ferrule", 0.0040, 0.008, (0, 0, 0.010), mat_ferrule, 24),
          cyl("Eraser", 0.0036, 0.008, (0, 0, 0.003), mat_eraser, 24)]
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.0038, radius2=0.0007, depth=0.016, location=(0, 0, PL + 0.014 + 0.008))
tip = bpy.context.object
mat_set(tip, mat_wood)
pparts.append(tip)
for o in pparts:
    o.parent = pencil
pencil.rotation_mode = "XYZ"
P_TOUCH = Vector((plan.RAW_X, 0.0, TABLE_Z + EGG_D - 0.001))


def lerp_v(a, b, u):
    return Vector(a) + (Vector(b) - Vector(a)) * u


# ---------------------------------------------------------------- 毎フレームのキー
for f in range(1, NFR + 1):
    tv = tv_of(f)
    # ゆで卵: 横向き（tilt x=90°）で回り、途中で立ち上がる
    rr = plan.rise(tv)
    b_yaw.rotation_euler = (0, 0, 0.3 + plan.boil_angle(tv))
    b_yaw.location = (plan.BOILED_X, 0, TABLE_Z + lerp(EGG_D / 2, EGG_H / 2, rr))
    wob = 0.0
    if tv > plan.T_SPIN:
        wob = math.radians(4.0) * (1 - rr) * math.sin((tv - plan.T_SPIN) * 9.0) * math.exp(-(tv - plan.T_SPIN) * 0.15)
    b_tilt.rotation_euler = (math.radians(90) * (1 - rr) + wob, 0, 0)
    # 生卵: ゆらゆらしながら止まる
    a = plan.raw_angle(tv)
    sp = plan.raw_speed(tv) / plan.TAU
    r_yaw.rotation_euler = (0, 0, -0.2 + a)
    r_tilt.rotation_euler = (math.radians(90) + math.radians(3.5) * min(1.0, sp) * math.sin(tv * 11.0), 0, 0)
    for o in (b_yaw, r_yaw):
        o.keyframe_insert("rotation_euler", frame=f)
        o.keyframe_insert("location", frame=f)
    for o in (b_tilt, r_tilt):
        o.keyframe_insert("rotation_euler", frame=f)
    # 鉛筆: 上から下りてきて、一瞬押さえて、上がる
    up = P_TOUCH + Vector((0.03, -0.02, 0.25))
    t0, t1, t2, t3 = plan.T_STOP - 0.35, plan.T_STOP, plan.T_GO, plan.T_GO + 0.4
    if tv < t0 or tv > t3 + 0.3:
        pos, vis = up, False
    elif tv < t1:
        pos, vis = lerp_v(up, P_TOUCH, smooth((tv - t0) / (t1 - t0))), True
    elif tv < t2:
        pos, vis = P_TOUCH, True
    else:
        pos, vis = lerp_v(P_TOUCH, up, smooth((tv - t2) / (t3 - t2))), True
    pencil.location = pos
    pencil.rotation_euler = (math.radians(8), math.radians(-10), 0)
    pencil.keyframe_insert("location", frame=f)
    pencil.keyframe_insert("rotation_euler", frame=f)
    for o in [pencil] + pparts:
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





def shake(tv, t0, amp=0.004):
    k = math.exp(-max(0, tv - t0) * 6) if tv >= t0 else 0
    return handheld(tv * 18, amp * k, seed=4.0)


MID = Vector((0, 0, TABLE_Z + 0.02))
BC = Vector((plan.BOILED_X, 0, TABLE_Z + 0.022))
RC = Vector((plan.RAW_X, 0, TABLE_Z + 0.022))


def cam_A(tv, u):
    e = smooth(u)
    loc = polar(lerp(-96, -89, e), lerp(0.50, 0.44, e), TABLE_Z + lerp(0.11, 0.10, e))
    tgt = MID + Vector((0, 0, 0.0))
    return dict(loc=loc + handheld(tv, 0.0012), target=tgt, lens=38, focus=(tgt - loc).length, fstop=4.0)


def cam_B(tv, u):
    e = smoother(u)
    loc = polar(lerp(-110, -72, e), 0.40, TABLE_Z + 0.10)
    tgt = MID
    return dict(loc=loc + handheld(tv, 0.0012), target=tgt, lens=40, focus=(tgt - loc).length, fstop=3.5)


def cam_C(tv, u):
    e = smooth(u)
    loc = polar(lerp(-84, -78, e), lerp(0.34, 0.31, e), TABLE_Z + lerp(0.17, 0.15, e))
    tgt = MID
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=35, focus=(tgt - loc).length, fstop=5.0)


def cam_D(tv, u):
    e = smooth(u)
    loc = polar(lerp(-152, -140, e), lerp(0.24, 0.21, e), TABLE_Z + 0.06, c=(plan.BOILED_X, 0))
    tgt = BC + Vector((0, 0, 0.01))
    return dict(loc=loc + handheld(tv, 0.001), target=tgt, lens=45, focus=(tgt - loc).length, fstop=3.2)


def cam_E(tv, u):
    e = smoother(u)
    loc = polar(lerp(-60, -100, e), 0.55, TABLE_Z + 0.24)
    tgt = MID
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=35, focus=(tgt - loc).length, fstop=6.3)


def cam_F(tv, u):
    e = smooth(u)
    loc = polar(lerp(-50, -42, e), lerp(0.30, 0.27, e), TABLE_Z + 0.12, c=(plan.RAW_X, 0))
    tgt = RC + Vector((0, 0, 0.02))
    return dict(loc=loc + handheld(tv, 0.0012), target=tgt, lens=40, focus=(RC - loc).length, fstop=4.0)


def cam_G(tv, u):
    e = smoother(u)
    loc = vlerp(polar(-80, 0.40, TABLE_Z + 0.12), polar(-76, 0.62, TABLE_Z + 0.25), e)
    tgt = MID
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=35, focus=(tgt - loc).length, fstop=6.3)


CAMS = {"A_hook": cam_A, "B_intro": cam_B, "C_spin": cam_C, "D_rise": cam_D, "E_explain": cam_E, "F_trick": cam_F, "G_end": cam_G}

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

