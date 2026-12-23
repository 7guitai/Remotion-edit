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
mat_brass = metal_material("Brass", (0.86, 0.66, 0.34), 0.22)
mat_steel = metal_material("Steel", (0.80, 0.80, 0.82), 0.18)
mat_ramp = oak_material("RampBirch", 2.2, 0.45, 1.25, hue=0.5, rough=(0.35, 0.6), rot=0.0, fine=1600.0)
mat_block = oak_material("BlockWalnut", 1.6, 0.6, 0.55, hue=0.5, rough=(0.3, 0.5), rot=0.0, fine=1200.0)
mat_num = paint_material("Num", (0.06, 0.05, 0.04), 0.5)
SL = plan.SLOPE
D_ = Vector((math.cos(SL), 0, -math.sin(SL)))
N_ = Vector((math.sin(SL), 0, math.cos(SL)))
TOP = Vector((plan.RAMP_X0, 0, plan.RAMP_Z0))


def on_ramp(s, h, y=0.0):
    return TOP + D_ * s + N_ * h + Vector((0, y, 0))


# ---------------------------------------------------------------- 坂（板・支え・止め）
ramp = box("Ramp", (plan.RAMP_L, plan.RAMP_W, plan.RAMP_T), (0, 0, 0), mat_ramp, bevel=0.002)
ramp.rotation_euler = (0, SL, 0)
ramp.location = on_ramp(plan.RAMP_L / 2, -plan.RAMP_T / 2)
hb = plan.RAMP_Z0 - TABLE_Z - 0.01
box("Support", (0.06, plan.RAMP_W - 0.04, hb), (plan.RAMP_X0 + 0.035, 0, TABLE_Z + hb / 2), mat_block, bevel=0.003)
stop = box("Stopper", (0.025, plan.RAMP_W, 0.035), (0, 0, 0), mat_block, bevel=0.003)
stop.rotation_euler = (0, SL, 0)
stop.location = on_ramp(plan.RAMP_L - 0.0125, 0.0175)
for yy in (-plan.RAMP_W / 2 + 0.03, plan.RAMP_W / 2 - 0.03):
    box("Foot", (0.04, 0.03, 0.02), (plan.RAMP_X0 + plan.RAMP_L * math.cos(SL) - 0.03, yy, TABLE_Z + 0.01), mat_block, bevel=0.002)


# ---------------------------------------------------------------- 正n角柱（n=0 は円板）
def prism(n, name):
    bm = bmesh.new()
    k = n if n else 96
    ring0, ring1 = [], []
    for j in range(k):
        th = -math.pi / 2 + (math.pi / n if n else 0) + 2 * math.pi * j / k
        x, z = plan.R * math.cos(th), plan.R * math.sin(th)
        ring0.append(bm.verts.new((x, -plan.THICK / 2, z)))
        ring1.append(bm.verts.new((x, plan.THICK / 2, z)))
    bm.faces.new(list(reversed(ring0)))
    bm.faces.new(ring1)
    for j in range(k):
        bm.faces.new((ring0[j], ring0[(j + 1) % k], ring1[(j + 1) % k], ring1[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    bv = o.modifiers.new("bevel", "BEVEL")
    bv.width = 0.0009
    bv.segments = 3
    bv.limit_method = "ANGLE"
    if n == 0 or n >= 24:
        for poly in me.polygons:
            poly.use_smooth = True
        o.modifiers.new("wn", "WEIGHTED_NORMAL")
    mat_set(o, mat_brass)
    # 手前の面に数字
    cu = bpy.data.curves.new(name + "Num", "FONT")
    cu.body = str(n) if n else "円"
    try:
        cu.font = bpy.data.fonts.load(str(ROOT / "fonts" / "ipag.ttf"))
    except Exception as ex:
        print("font", ex)
    cu.size = 0.02 if n < 10 else 0.016
    cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.extrude = 0.0002
    t = bpy.data.objects.new(name + "Num", cu)
    sc.collection.objects.link(t)
    mat_set(t, mat_num)
    t.parent = o
    t.rotation_euler = (math.pi / 2, 0, 0)
    t.location = (0, -plan.THICK / 2 - 0.0003, 0)
    o.rotation_mode = "XYZ"
    return o, t


pieces = []
for i, n in enumerate(plan.SIDES):
    o, t = prism(n, f"Piece{n}")
    pieces.append((o, t))

# ---------------------------------------------------------------- 毎フレームのキー
for f in range(1, NFR + 1):
    tv = tv_of(f)
    for i, (o, t) in enumerate(pieces):
        st = plan.state(i, tv)
        if st is None:
            o.location = on_ramp(plan.S_START, 0.5, plan.LANES[i])
            vis = False
            ang = 0.0
        else:
            s, h, ang, mode = st
            o.location = on_ramp(s, h, plan.LANES[i])
            vis = True
        o.rotation_euler = (0, SL + ang, 0)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
        key_hide(o, f, not vis)
        key_hide(t, f, not vis)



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





MID = on_ramp(plan.RAMP_L * 0.5, 0.0, 0.0)


def cam_A(tv, u):
    e = smooth(u)
    c = (MID.x, MID.y)
    loc = polar(lerp(-34, -40, e), lerp(0.66, 0.60, e), TABLE_Z + lerp(0.34, 0.31, e), c=c)
    tgt = MID + Vector((-0.07, 0, 0.0))
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=32, focus=(tgt - loc).length, fstop=6.3)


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

