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
mat_board = oak_material("BoardBirch", 2.2, 0.45, 1.25, hue=0.5, rough=(0.35, 0.6), rot=0.0, fine=1600.0)
mat_block = oak_material("BlockWalnut", 1.6, 0.6, 0.55, hue=0.5, rough=(0.3, 0.5), rot=0.0, fine=1200.0)
mat_steel = metal_material("Steel", (0.80, 0.80, 0.82), 0.22)
mat_phone = metal_material("PhoneFrame", (0.55, 0.56, 0.6), 0.3)
mat_screen = paint_material("Screen", (0.01, 0.012, 0.016), 0.04, coat=1.0)
mat_redwood = paint_material("ToyRed", (0.72, 0.07, 0.05), 0.42, coat=0.3)
mat_rubber = paint_material("Rubber", (0.93, 0.93, 0.90), 0.6)
mat_sleeve = paint_material("Sleeve", (0.10, 0.32, 0.70), 0.5)
mat_knob = paint_material("Knob", (0.08, 0.08, 0.09), 0.35, coat=0.5)


def ice_material():
    m, nd, ln = new_mat("Ice")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.86, 0.94, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.16
    b.inputs["IOR"].default_value = 1.31
    for k in ("Transmission Weight", "Transmission"):
        if k in b.inputs:
            b.inputs[k].default_value = 1.0
            break
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60.0
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08
    ln.new(nz.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


mat_ice = ice_material()

# ---------------------------------------------------------------- 支点・板・止め
hinge = bpy.data.objects.new("Hinge", None)
sc.collection.objects.link(hinge)
hinge.location = (plan.HINGE_X, 0, plan.HINGE_Z)
hinge.rotation_mode = "XYZ"
L, W, T = plan.BOARD_L, plan.BOARD_W, plan.BOARD_T
board = box("Board", (L, W, T), (plan.HINGE_X - L / 2, 0, plan.HINGE_Z + T / 2), mat_board, bevel=0.002)
stopper = box("Stopper", (plan.STOP_T, W, 0.03), (plan.HINGE_X - plan.STOP_T / 2, 0, plan.HINGE_Z + T + 0.015), mat_block, bevel=0.002)
for o in (board, stopper):
    parent_keep(o, hinge)
# 蝶番（机に固定）
cyl("HingePin", 0.006, W + 0.03, (plan.HINGE_X, 0, plan.HINGE_Z), mat_steel, verts=24, rot=(math.pi / 2, 0, 0))
for yy in (-W / 2 - 0.012, W / 2 + 0.012):
    box("HingeBracket", (0.03, 0.008, plan.HINGE_Z - TABLE_Z + 0.008), (plan.HINGE_X, yy, (plan.HINGE_Z + TABLE_Z) / 2), mat_steel, bevel=0.001)
box("BaseBoard", (0.44, W + 0.10, 0.008), (plan.HINGE_X - 0.18, 0, TABLE_Z + 0.004), mat_block, bevel=0.002)

# 柱と上下する横棒・クランク
PH = 0.36
CR = 0.011
posts = []
for yy in (-W / 2 - 0.035, W / 2 + 0.035):
    cyl("Post", 0.009, PH, (plan.POST_X, yy, TABLE_Z + 0.008 + PH / 2), mat_steel, verts=24)
    box("PostFoot", (0.05, 0.04, 0.014), (plan.POST_X, yy, TABLE_Z + 0.015), mat_block, bevel=0.002)
bar = cyl("CrossBar", CR, W + 0.09, (plan.POST_X, 0, TABLE_Z + 0.02), mat_steel, verts=32, rot=(math.pi / 2, 0, 0))
clamps = [box("Clamp", (0.03, 0.022, 0.03), (plan.POST_X, yy, TABLE_Z + 0.02), mat_knob, bevel=0.003) for yy in (-W / 2 - 0.035, W / 2 + 0.035)]
box("TopCap", (0.04, W + 0.11, 0.016), (plan.POST_X, 0, TABLE_Z + 0.008 + PH + 0.008), mat_block, bevel=0.002)
crank = bpy.data.objects.new("Crank", None)
sc.collection.objects.link(crank)
crank.location = (plan.POST_X, -W / 2 - 0.035, TABLE_Z + 0.008 + PH + 0.016)
crank.rotation_mode = "XYZ"
arm = box("CrankArm", (0.06, 0.012, 0.008), (plan.POST_X + 0.03, -W / 2 - 0.035, crank.location.z + 0.006), mat_steel, bevel=0.002)
knob = cyl("CrankKnob", 0.008, 0.03, (plan.POST_X + 0.055, -W / 2 - 0.035, crank.location.z + 0.025), mat_knob, verts=24)
for o in (arm, knob):
    parent_keep(o, crank)

# ---------------------------------------------------------------- 4つの物（支点からの距離 d、レーン y）
items = []
for name, label, deg, mu, ln_, wd, ht, yy in plan.ITEMS:
    if name == "ice":
        o = box("Ice", (ln_, wd, ht), (0, 0, 0), mat_ice, bevel=0.005, segs=4)
    elif name == "phone":
        o = box("Phone", (ln_, wd, ht), (0, 0, 0), mat_phone, bevel=0.0035, segs=4)
        scr = box("Screen", (ln_ - 0.006, wd - 0.006, 0.0006), (0, 0, 0), mat_screen, bevel=0.002)
        scr.parent = o
        scr.location = (0, 0, ht / 2)
        cam_ = cyl("PhoneCam", 0.0025, 0.0008, (0, 0, 0), mat_knob, verts=24)
        cam_.parent = o
        cam_.location = (-ln_ / 2 + 0.012, 0, ht / 2 + 0.0004)
    elif name == "wood":
        o = box("Wood", (ln_, wd, ht), (0, 0, 0), mat_redwood, bevel=0.003, segs=3)
    else:
        o = box("Eraser", (ln_, wd, ht), (0, 0, 0), mat_rubber, bevel=0.0025, segs=3)
        s_ = box("Sleeve", (ln_ * 0.62, wd + 0.001, ht + 0.001), (0, 0, 0), mat_sleeve, bevel=0.0008)
        s_.parent = o
        s_.location = (ln_ * 0.12, 0, 0)
    o.parent = hinge
    items.append((o, ht, yy))

# ---------------------------------------------------------------- 毎フレームのキー
for f in range(1, NFR + 1):
    tv = tv_of(f)
    th = plan.theta(tv)
    hinge.rotation_euler = (0, th, 0)
    hinge.keyframe_insert("rotation_euler", frame=f)
    zc = plan.HINGE_Z + (plan.HINGE_X - plan.POST_X) * math.tan(th) - CR / math.cos(th)
    bar.location.z = zc
    bar.keyframe_insert("location", frame=f)
    for c in clamps:
        c.location.z = zc
        c.keyframe_insert("location", frame=f)
    crank.rotation_euler = (0, 0, -plan.theta_deg(tv) * 0.55)
    crank.keyframe_insert("rotation_euler", frame=f)
    for i, (o, ht, yy) in enumerate(items):
        d = plan.dist(i, tv)
        o.location = (-d, yy, T + ht / 2)
        o.keyframe_insert("location", frame=f)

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






CEN = Vector((plan.HINGE_X - 0.14, 0.0, TABLE_Z + 0.04))


def cam_A(tv, u):
    e = smooth(u)
    loc = polar(lerp(-18, -24, e), lerp(0.66, 0.62, e), TABLE_Z + lerp(0.36, 0.38, e), c=(CEN.x, CEN.y))
    tgt = CEN + Vector((0.0, 0.0, lerp(0.0, 0.05, smooth(min(1, tv / 16)))))
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=34, focus=(Vector((plan.HINGE_X - 0.15, 0, TABLE_Z + 0.08)) - loc).length, fstop=8.0)


CAMS = {"A": cam_A}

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

