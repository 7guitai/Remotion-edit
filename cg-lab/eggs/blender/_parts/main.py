# ---------------------------------------------------------------- テーブル（オークの天板）
TW, TD, TT = 1.7, 1.0, 0.04
mat_table = oak_material("TableOak", 1.4, 0.8, 0.85, hue=0.5, rough=(0.2, 0.45), rot=0.0, fine=1200.0)
box("TableTop", (TW, TD, TT), (0, 0, TABLE_Z - TT / 2), mat_table, bevel=0.006, segs=3)
box("TableApron", (TW - 0.1, TD - 0.1, 0.08), (0, 0, TABLE_Z - TT - 0.04), mat_table, bevel=0.003)
for lx in (-TW / 2 + 0.08, TW / 2 - 0.08):
    for ly in (-TD / 2 + 0.08, TD / 2 - 0.08):
        box("TableLeg", (0.065, 0.065, TABLE_Z - TT), (lx, ly, (TABLE_Z - TT) / 2), mat_table, bevel=0.004)

EGG_H, EGG_D = plan.EGG_H, plan.EGG_D
BOOK = plan.BOOK
BOARD_Z, STACK_Z0, BOARD_T = plan.BOARD_Z, plan.STACK_Z0, plan.BOARD_T
LAND, T_CRACK, DROP = plan.LAND, plan.T_CRACK, plan.DROP
rnd = random.Random(19)


def tv_of(f):
    return (f - 1) / FPS


def ease_out(u):
    u = clamp(u)
    return 1 - (1 - u) ** 3


# ---------------------------------------------------------------- マテリアル
def pulp_material():
    m, nd, ln = new_mat("Pulp")
    b = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 900.0
    nz.inputs["Detail"].default_value = 6.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nd.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.50, 0.47, 0.42, 1)
    mix.inputs["B"].default_value = (0.66, 0.63, 0.57, 1)
    ln.new(nz.outputs["Fac"], mix.inputs["Factor"])
    ln.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    ln.new(nz.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def egg_material():
    m, nd, ln = new_mat("EggShell")
    b = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 260.0
    nz.inputs["Detail"].default_value = 8.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nd.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.56, 0.33, 0.19, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.70, 0.46, 0.29, 1)
    ln.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    ln.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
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


mat_pulp = pulp_material()
mat_egg = egg_material()
mat_pages = page_material()
mat_board = oak_material("BoardBirch", 2.2, 0.45, 1.25, hue=0.5, rough=(0.35, 0.6), rot=90.0, fine=1600.0)
mat_gold = metal_material("Gold", (0.85, 0.62, 0.25), 0.3)
COVERS = [(0.42, 0.06, 0.05), (0.05, 0.18, 0.32), (0.10, 0.26, 0.14), (0.55, 0.38, 0.12), (0.12, 0.12, 0.14),
          (0.60, 0.55, 0.47), (0.30, 0.08, 0.20), (0.07, 0.30, 0.33), (0.70, 0.22, 0.08)]
mat_covers = [paint_material(f"Cover{i}", c, 0.45, coat=0.25) for i, c in enumerate(COVERS)]

# ---------------------------------------------------------------- 卵パックのカップ（4つに切ったもの）
CUP_TOP_R, CUP_BOT_R, CUP_H = 0.0215, 0.016, 0.03
cup_rigs = []
for (ex, ey) in plan.EGGS:
    rig = bpy.data.objects.new("CupRig", None)
    sc.collection.objects.link(rig)
    rig.location = (ex, ey, TABLE_Z)
    cup_rigs.append(rig)
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=CUP_BOT_R, radius2=CUP_TOP_R, depth=CUP_H,
                                    location=(ex, ey, TABLE_Z + CUP_H / 2), end_fill_type="NOTHING")
    cup = bpy.context.object
    cup.name = "Cup"
    sm_ = cup.modifiers.new("solid", "SOLIDIFY")
    sm_.thickness = 0.0018
    cup.data.shade_smooth()
    mat_set(cup, mat_pulp)
    fl = box("CupFlange", (0.05, 0.05, 0.002), (ex, ey, TABLE_Z + CUP_H - 0.001), mat_pulp, bevel=0.003)
    # フランジに穴を開ける
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=CUP_TOP_R - 0.0005, depth=0.02, location=(ex, ey, TABLE_Z + CUP_H))
    hole = bpy.context.object
    bo = fl.modifiers.new("hole", "BOOLEAN")
    bo.object = hole
    bo.operation = "DIFFERENCE"
    hole.hide_render = True
    hole.hide_viewport = True
    cb = box("CupBase", (0.03, 0.03, plan.CUP_T), (ex, ey, TABLE_Z + plan.CUP_T / 2), mat_pulp, bevel=0.002)
    bpy.context.view_layer.update()
    for o in (cup, fl, cb):
        o.parent = rig
        o.matrix_parent_inverse = rig.matrix_world.inverted()


# ---------------------------------------------------------------- 卵（とがった方を下にしてカップに立てる）
def egg_mesh(name):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=40, radius=1.0)
    o = bpy.context.object
    o.name = name
    for v in o.data.vertices:
        z = v.co.z
        k = 1.0 + 0.11 * z  # 上（丸い方）が太い
        v.co.x *= k * EGG_D / 2 / 1.03
        v.co.y *= k * EGG_D / 2 / 1.03
        v.co.z = (z + 1) / 2 * EGG_H
    o.data.shade_smooth()
    mat_set(o, mat_egg)
    return o


eggs = []
for i, (ex, ey) in enumerate(plan.EGGS):
    e = egg_mesh(f"Egg{i}")
    e.location = (ex, ey, TABLE_Z + plan.CUP_T)
    e.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
    eggs.append(e)

# 割れたあと: 黄身と白身、殻のかけら（手前の2個）
yolk_m = paint_material("Yolk", (0.95, 0.45, 0.03), 0.12, coat=1.0)
alb_m, an, al = new_mat("Albumen")
ab = an["Principled BSDF"]
ab.inputs["Base Color"].default_value = (0.95, 0.95, 0.9, 1)
ab.inputs["Roughness"].default_value = 0.02
ab.inputs["Base Color"].default_value = (0.80, 0.79, 0.72, 1)
if "Coat Weight" in ab.inputs:
    ab.inputs["Coat Weight"].default_value = 1.0
ab.inputs["IOR"].default_value = 1.36
splats = []
for i in (0, 1):
    ex, ey = plan.EGGS[i]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0, location=(ex + 0.004, ey - 0.045, TABLE_Z + 0.0015))
    w = bpy.context.object
    w.name = "Albumen"
    w.scale = (0.05, 0.04, 0.0025)
    w.data.shade_smooth()
    mat_set(w, alb_m)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0, location=(ex + 0.008, ey - 0.05, TABLE_Z + 0.006))
    y = bpy.context.object
    y.name = "Yolk"
    y.scale = (0.016, 0.016, 0.008)
    y.data.shade_smooth()
    mat_set(y, yolk_m)
    frags = []
    for k in range(7):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
        fr = bpy.context.object
        fr.name = "Shell"
        fr.scale = (rnd.uniform(0.004, 0.008), rnd.uniform(0.003, 0.007), 0.0008)
        fr.rotation_euler = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0, 6.28))
        a = rnd.uniform(0, 6.28)
        fr.location = (ex + math.cos(a) * rnd.uniform(0.02, 0.05), ey + math.sin(a) * rnd.uniform(0.02, 0.05) - 0.015, TABLE_Z + 0.001)
        mat_set(fr, mat_egg)
        frags.append(fr)
    splats.append((w, y, frags))

# ---------------------------------------------------------------- 板と本（Stack の子にして、割れたら一緒に傾く）
stack = bpy.data.objects.new("Stack", None)
sc.collection.objects.link(stack)
PIVOT = Vector((0, 0.11, BOARD_Z))
stack.location = PIVOT
board = box("Board", (0.30, 0.22, BOARD_T), (0, 0, BOARD_Z + BOARD_T / 2), mat_board, bevel=0.0015)
board.parent = stack
board.location = Vector(board.location) - PIVOT

BW, BD, BT = BOOK
books = []
for i in range(len(LAND)):
    g = bpy.data.objects.new(f"Book{i}", None)
    sc.collection.objects.link(g)
    g.parent = stack
    cm = mat_covers[i % len(mat_covers)]
    c1 = box("CoverB", (BW, BD, 0.003), (0, 0, -BT / 2 + 0.0015), cm, bevel=0.0012)
    c2 = box("CoverT", (BW, BD, 0.003), (0, 0, BT / 2 - 0.0015), cm, bevel=0.0012)
    sp = box("Spine", (BW, 0.004, BT), (0, -BD / 2 + 0.002, 0), cm, bevel=0.0015)
    pg = box("Pages", (BW - 0.008, BD - 0.008, BT - 0.006), (0.0, 0.002, 0), mat_pages, bevel=0.001)
    bd = box("Band", (0.05, 0.0045, BT * 0.6), (-BW / 2 + 0.045, -BD / 2 + 0.0018, 0), mat_gold)
    for o in (c1, c2, sp, pg, bd):
        o.parent = g
    # 背表紙が手前（カメラ側）。少しずつずらして積む
    off = Vector((rnd.uniform(-0.008, 0.008), rnd.uniform(-0.006, 0.006), 0))
    rz = rnd.uniform(-0.05, 0.05)
    final = Vector((0, 0, STACK_Z0 + i * BT + BT / 2)) + off - PIVOT
    books.append((g, final, rz))

# ---------------------------------------------------------------- 毎フレームのキー
for f in range(1, NFR + 1):
    tv = tv_of(f)
    for i, (g, final, rz) in enumerate(books):
        a = LAND[i]
        u = (tv - (a - DROP)) / DROP
        if u < 0:
            g.location = final + Vector((0.05, -0.02, 0.6))
            g.rotation_euler = (0, 0, rz + 0.25)
            g.hide_render = True
        else:
            e = ease_out(u)
            bounce = 0.0015 * math.sin(clamp((tv - a) / 0.15) * math.pi) if tv > a else 0
            g.location = final + Vector((0.05 * (1 - e), -0.02 * (1 - e), 0.22 * (1 - e) + bounce))
            g.rotation_euler = (0.06 * (1 - e), 0, rz + 0.25 * (1 - e))
            g.hide_render = False
        g.keyframe_insert("location", frame=f)
        g.keyframe_insert("rotation_euler", frame=f)
        g.keyframe_insert("hide_render", frame=f)
    # 割れる: 手前の2個がつぶれ、全体が手前に傾いて沈む
    c = smooth((tv - T_CRACK) / 0.28)
    stack.location = PIVOT + Vector((0, 0, -0.032 * c))
    stack.rotation_euler = (math.radians(-5.0) * c, 0, 0)
    stack.keyframe_insert("location", frame=f)
    stack.keyframe_insert("rotation_euler", frame=f)
    for i in (0, 1):
        e = eggs[i]
        e.scale = (1 + 0.12 * c, 1 + 0.12 * c, 1 - 0.68 * c)
        e.keyframe_insert("scale", frame=f)
        cup_rigs[i].scale = (1 + 0.08 * c, 1 + 0.08 * c, 1 - 0.45 * c)
        cup_rigs[i].keyframe_insert("scale", frame=f)
        w, y, frags = splats[i]
        s = smooth((tv - T_CRACK) / 0.9)
        w.scale = (0.05 * max(s, 0.001), 0.04 * max(s, 0.001), 0.0025)
        y.scale = (0.015 * max(s, 0.001),) * 2 + (0.006,)
        for o in (w, y):
            o.keyframe_insert("scale", frame=f)
            o.hide_render = tv < T_CRACK
            o.keyframe_insert("hide_render", frame=f)
        for fr in frags:
            fr.hide_render = tv < T_CRACK + 0.05
            fr.keyframe_insert("hide_render", frame=f)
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


def stack_h(tv):
    # 積んだ高さ（なめらかに）
    h = 0.0
    for a in LAND:
        h += BT * smooth((tv - a + 0.3) / 0.6)
    return (STACK_Z0 - TABLE_Z) + h


def shake(tv):
    k = math.exp(-max(0, tv - T_CRACK) * 5) if tv >= T_CRACK else 0
    return handheld(tv * 18, 0.006 * k, seed=4.0)


def cam_A(tv, u):
    e = smooth(u)
    loc = polar(lerp(-68, -60, e), lerp(0.78, 0.66, e), TABLE_Z + lerp(0.30, 0.24, e))
    tgt = Vector((0, 0, TABLE_Z + 0.05))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=35, focus=(tgt - loc).length, fstop=4.0)


def cam_B(tv, u):
    e = smooth(u)
    loc = vlerp((0.26, -0.30, TABLE_Z + 0.06), (0.21, -0.26, TABLE_Z + 0.055), e)
    tgt = Vector((0.06, -0.04, TABLE_Z + 0.045))
    return dict(loc=loc + handheld(tv, 0.001), target=tgt, lens=40, focus=(Vector((0.10, -0.065, TABLE_Z + 0.04)) - loc).length, fstop=4.0)


def cam_C(tv, u):
    h = stack_h(tv)
    loc = polar(lerp(-58, -46, smooth(u)), 0.6 + 0.95 * h, TABLE_Z + 0.12 + 0.7 * h)
    tgt = Vector((0, 0, TABLE_Z + 0.02 + 0.5 * h))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=30, focus=(tgt - loc).length, fstop=5.6)


def cam_D(tv, u):
    e = smooth(u)
    loc = vlerp((0.10, -0.40, TABLE_Z + 0.055), (0.08, -0.36, TABLE_Z + 0.06), e)
    tgt = Vector((0.0, -0.06, TABLE_Z + 0.045))
    return dict(loc=loc + handheld(tv, 0.0012) + shake(tv), target=tgt, lens=30, focus=(Vector((0, -0.065, TABLE_Z + 0.04)) - loc).length, fstop=4.0)


def cam_E(tv, u):
    e = smoother(u)
    h = stack_h(tv)
    loc = polar(lerp(-118, -80, e), 1.35, TABLE_Z + 0.55)
    tgt = Vector((0, 0, TABLE_Z + 0.4 * h))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=30, focus=(tgt - loc).length, fstop=6.3)


def cam_F(tv, u):
    e = smoother(u)
    h = stack_h(tv)
    loc = vlerp(polar(-80, 1.35, TABLE_Z + 0.55), polar(-72, 1.9, TABLE_Z + 0.8), e)
    tgt = Vector((0, 0, TABLE_Z + 0.4 * h))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=30, focus=(tgt - loc).length, fstop=7.1)


CAMS = {"A_hook": cam_A, "B_eggs": cam_B, "C_stack": cam_C, "D_crack": cam_D, "E_explain": cam_E, "F_end": cam_F}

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
