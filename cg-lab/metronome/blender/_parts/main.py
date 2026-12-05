# ---------------------------------------------------------------- テーブル（オークの天板）
TW, TD, TT = 1.7, 1.0, 0.04
mat_table = oak_material("TableOak", 1.4, 0.8, 0.85, hue=0.5, rough=(0.2, 0.45), rot=0.0, fine=1200.0)
box("TableTop", (TW, TD, TT), (0, 0, TABLE_Z - TT / 2), mat_table, bevel=0.006, segs=3)
box("TableApron", (TW - 0.1, TD - 0.1, 0.08), (0, 0, TABLE_Z - TT - 0.04), mat_table, bevel=0.003)
for lx in (-TW / 2 + 0.08, TW / 2 - 0.08):
    for ly in (-TD / 2 + 0.08, TD / 2 - 0.08):
        box("TableLeg", (0.065, 0.065, TABLE_Z - TT), (lx, ly, (TABLE_Z - TT) / 2), mat_table, bevel=0.004)

# ---------------------------------------------------------------- 空き缶（横に寝かせて、板の下で転がる）
CAN_R, CAN_L = 0.033, 0.122
CANS = [(-0.36, -0.17), (-0.36, 0.17), (0.36, -0.17), (0.36, 0.17)]


def can_material():
    m, nd, ln = new_mat("CanPaint")
    b = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Object"], sep.inputs["Vector"])
    # 缶の長さ方向（オブジェクトの y）で、両端の金属／胴の塗装／細い白い帯
    ab = nd.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    ln.new(sep.outputs["Y"], ab.inputs[0])
    end = nd.new("ShaderNodeMath")
    end.operation = "GREATER_THAN"
    end.inputs[1].default_value = CAN_L / 2 - 0.009
    ln.new(ab.outputs["Value"], end.inputs[0])
    band = nd.new("ShaderNodeMath")
    band.operation = "COMPARE"
    band.inputs[1].default_value = 0.018
    band.inputs[2].default_value = 0.004
    ln.new(ab.outputs["Value"], band.inputs[0])
    c1 = nd.new("ShaderNodeMix")
    c1.data_type = "RGBA"
    c1.inputs["A"].default_value = (0.55, 0.035, 0.03, 1)
    c1.inputs["B"].default_value = (0.85, 0.84, 0.8, 1)
    ln.new(band.outputs["Value"], c1.inputs["Factor"])
    c2 = nd.new("ShaderNodeMix")
    c2.data_type = "RGBA"
    c2.inputs["B"].default_value = (0.8, 0.8, 0.8, 1)
    ln.new(c1.outputs["Result"], c2.inputs["A"])
    ln.new(end.outputs["Value"], c2.inputs["Factor"])
    ln.new(c2.outputs["Result"], b.inputs["Base Color"])
    ln.new(end.outputs["Value"], b.inputs["Metallic"])
    b.inputs["Roughness"].default_value = 0.22
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.05
    return m


mat_can = can_material()
cans = []
for k, (x, y) in enumerate(CANS):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=CAN_R, depth=CAN_L, location=(0, 0, 0))
    o = bpy.context.object
    o.name = f"Can{k}"
    o.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    bv = o.modifiers.new("bevel", "BEVEL")
    bv.width = 0.004
    bv.segments = 3
    o.data.shade_smooth()
    mat_set(o, mat_can)
    o.location = (x, y, TABLE_Z + CAN_R)
    o.rotation_mode = "XYZ"
    cans.append((o, x))

# ---------------------------------------------------------------- 板（シナ合板）
BOARD_W, BOARD_D, BOARD_T = 1.12, 0.62, 0.018
BOARD_Z0 = TABLE_Z + 2 * CAN_R
BASE_Z = BOARD_Z0 + BOARD_T
rig = bpy.data.objects.new("BoardRig", None)
sc.collection.objects.link(rig)
mat_ply = oak_material("Plywood", 1.0, 0.45, 1.6, hue=0.505, rough=(0.35, 0.6), rot=0.0, fine=1500.0)
board = box("Board", (BOARD_W, BOARD_D, BOARD_T), (0, 0, BOARD_Z0 + BOARD_T / 2), mat_ply, bevel=0.002)
board.parent = rig

# ---------------------------------------------------------------- メトロノーム（オリジナルのデザイン）
BW0, BW1, BH = 0.096, 0.030, 0.215    # 正面の幅（下／上）と高さ
BD0, BD1 = 0.078, 0.050               # 奥行き（下／上）。正面は垂直、背面が傾く
FRONT_Y = -BD0 / 2
PIV_Z = 0.048                         # 振り子の支点（台の上面から）
ROD_L = 0.205
BOB_Z = 0.112                         # おもりの位置（支点から）


def lacquer_wood():
    m = oak_material("MetronomeWood", 0.5, 0.9, 0.42, hue=0.49, rough=(0.12, 0.3), rot=90.0, fine=2000.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 1.0
    m.node_tree.nodes["Principled BSDF"].inputs["Coat Roughness"].default_value = 0.04
    return m


def scale_material():
    """正面のクリーム色の目盛り板（横線の目盛り）"""
    m, nd, ln = new_mat("ScalePlate")
    b = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Object"], sep.inputs["Vector"])
    mul = nd.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 1 / 0.0065
    ln.new(sep.outputs["Z"], mul.inputs[0])
    fr = nd.new("ShaderNodeMath")
    fr.operation = "FRACT"
    ln.new(mul.outputs["Value"], fr.inputs[0])
    ln_ = nd.new("ShaderNodeMath")
    ln_.operation = "LESS_THAN"
    ln_.inputs[1].default_value = 0.14
    ln.new(fr.outputs["Value"], ln_.inputs[0])
    # 目盛りは真ん中から左右に少しだけ（中央の帯）
    ax = nd.new("ShaderNodeMath")
    ax.operation = "ABSOLUTE"
    ln.new(sep.outputs["X"], ax.inputs[0])
    cen = nd.new("ShaderNodeMath")
    cen.operation = "LESS_THAN"
    cen.inputs[1].default_value = 0.0075
    ln.new(ax.outputs["Value"], cen.inputs[0])
    both = nd.new("ShaderNodeMath")
    both.operation = "MULTIPLY"
    ln.new(ln_.outputs["Value"], both.inputs[0])
    ln.new(cen.outputs["Value"], both.inputs[1])
    mix = nd.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.78, 0.70, 0.52, 1)
    mix.inputs["B"].default_value = (0.08, 0.06, 0.04, 1)
    ln.new(both.outputs["Value"], mix.inputs["Factor"])
    ln.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.4
    return m


mat_wood = lacquer_wood()
mat_scale = scale_material()
mat_brass = metal_material("Brass", (0.85, 0.62, 0.32), 0.22)
mat_steel = metal_material("RodSteel", (0.8, 0.8, 0.8), 0.18)
mat_base = paint_material("BaseBlack", (0.02, 0.018, 0.016), 0.3, coat=0.8)


def mesh_from(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    return me


def body_mesh():
    v = [(-BW0 / 2, FRONT_Y, 0), (BW0 / 2, FRONT_Y, 0), (BW0 / 2, FRONT_Y + BD0, 0), (-BW0 / 2, FRONT_Y + BD0, 0),
         (-BW1 / 2, FRONT_Y, BH), (BW1 / 2, FRONT_Y, BH), (BW1 / 2, FRONT_Y + BD1, BH), (-BW1 / 2, FRONT_Y + BD1, BH)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return mesh_from("MetBody", v, f)


def plate_mesh():
    # 正面の目盛り板（台形、正面から 0.6mm 浮かせる）
    y = FRONT_Y - 0.0006
    z0, z1, w0, w1 = 0.030, 0.192, 0.050, 0.018
    v = [(-w0 / 2, y, z0), (w0 / 2, y, z0), (w1 / 2, y, z1), (-w1 / 2, y, z1),
         (-w0 / 2, y + 0.001, z0), (w0 / 2, y + 0.001, z0), (w1 / 2, y + 0.001, z1), (-w1 / 2, y + 0.001, z1)]
    f = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    return mesh_from("MetPlate", v, f)


def bob_mesh():
    # 真鍮のおもり（上が細い台形、厚み 7mm）
    w0, w1, h, t = 0.020, 0.012, 0.022, 0.007
    v = [(-w0 / 2, -t / 2, -h / 2), (w0 / 2, -t / 2, -h / 2), (w1 / 2, -t / 2, h / 2), (-w1 / 2, -t / 2, h / 2),
         (-w0 / 2, t / 2, -h / 2), (w0 / 2, t / 2, -h / 2), (w1 / 2, t / 2, h / 2), (-w1 / 2, t / 2, h / 2)]
    f = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    return mesh_from("MetBob", v, f)


ME_BODY = body_mesh()
ME_PLATE = plate_mesh()
ME_BOB = bob_mesh()
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.0011, depth=ROD_L, location=(0, 0, 0))
_rod = bpy.context.object
ME_ROD = _rod.data
bpy.data.objects.remove(_rod)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0055, depth=0.003, location=(0, 0, 0))
_cap = bpy.context.object
_cap.rotation_euler = (math.radians(90), 0, 0)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
ME_CAP = _cap.data
bpy.data.objects.remove(_cap)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.009, depth=0.012, location=(0, 0, 0))
_key = bpy.context.object
_key.rotation_euler = (0, math.radians(90), 0)
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
ME_KEY = _key.data
bpy.data.objects.remove(_key)
for me, mt in ((ME_BODY, mat_wood), (ME_PLATE, mat_scale), (ME_BOB, mat_brass), (ME_ROD, mat_steel),
               (ME_CAP, mat_brass), (ME_KEY, mat_brass)):
    me.materials.append(mt)
ME_ROD.shade_smooth() if hasattr(ME_ROD, "shade_smooth") else None


def obj(name, me, parent, loc, mods=True):
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.parent = parent
    o.location = loc
    if mods and me in (ME_BODY, ME_BOB, ME_PLATE):
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width = 0.0025 if me is ME_BODY else 0.0008
        bv.segments = 3
        bv.limit_method = "ANGLE"
        bv.harden_normals = True
    return o


pivots = []
N = plan.sim()["n"]
for i in range(N):
    sx, sy = plan.slot(i)
    root = bpy.data.objects.new(f"Met{i:02d}", None)
    sc.collection.objects.link(root)
    root.parent = rig
    rr = random.Random(100 + i)
    root.location = (sx + rr.uniform(-0.002, 0.002), sy + rr.uniform(-0.002, 0.002), BASE_Z)
    root.rotation_euler = (0, 0, math.radians(rr.uniform(-1.2, 1.2)))
    base = box(f"MetBase{i:02d}", (BW0 + 0.008, BD0 + 0.008, 0.008), (0, 0.004 - 0.004, 0.004), mat_base, bevel=0.002)
    base.parent = root
    base.location = (0, 0, 0.004)
    obj(f"MetBody{i:02d}", ME_BODY, root, (0, 0, 0.008))
    obj(f"MetPlate{i:02d}", ME_PLATE, root, (0, 0, 0.008))
    obj(f"MetKey{i:02d}", ME_KEY, root, ((BW0 + BW1) / 4 + 0.006, FRONT_Y + 0.03, 0.008 + 0.09))
    piv = bpy.data.objects.new(f"MetPivot{i:02d}", None)
    sc.collection.objects.link(piv)
    piv.parent = root
    piv.location = (0, FRONT_Y - 0.004, 0.008 + PIV_Z)
    piv.rotation_mode = "XYZ"
    obj(f"MetRod{i:02d}", ME_ROD, piv, (0, 0, ROD_L / 2 - 0.012))
    obj(f"MetBob{i:02d}", ME_BOB, piv, (0, 0, BOB_Z))
    obj(f"MetCap{i:02d}", ME_CAP, piv, (0, -0.0005, 0))
    pivots.append(piv)

# ---------------------------------------------------------------- アニメーションの焼き込み（毎フレーム）
CUT_FRAMES = set(int(round(s["end"] * FPS)) for s in EDIT["shots"])


def tv_of(f):
    return (f - 1) / FPS


for f in range(1, NFR + 1):
    tv = tv_of(f)
    th = plan.theta(tv)
    for i, p in enumerate(pivots):
        p.rotation_euler = (0, float(th[i]), 0)
        p.keyframe_insert("rotation_euler", index=1, frame=f)
    x = plan.board_x(tv)
    rig.location = (x, 0, 0)
    rig.keyframe_insert("location", index=0, frame=f)
    for o, cx0 in cans:
        o.location.x = cx0 + x / 2
        o.rotation_euler = (0, (x / 2) / CAN_R, 0)
        o.keyframe_insert("location", index=0, frame=f)
        o.keyframe_insert("rotation_euler", index=1, frame=f)
    if f % 240 == 0:
        print("baked", f, flush=True)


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


for o in pivots + [rig] + [c for c, _ in cans]:
    for fc in fcurves_of(o):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"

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


MZ = BASE_Z + 0.12   # メトロノームの真ん中の高さ


def cam_A(tv, u):
    # 斜め前の上から全体（ゆっくり寄る）
    e = smooth(u)
    loc = polar(lerp(-62, -56, e), lerp(0.92, 0.80, e), lerp(1.36, 1.30, e))
    tgt = Vector((0.0, 0.06, BASE_Z + 0.04))
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=24, focus=(tgt - loc).length, fstop=6.3)


def cam_B(tv, u):
    # 手前の列に沿って横に流れる（低め、浅い被写界深度）
    cx = lerp(-0.42, 0.06, smoother(u))
    loc = Vector((cx + 0.16, -0.50, BASE_Z + 0.10))
    tgt = Vector((cx - 0.04, -0.20, BASE_Z + 0.115))
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=42, focus=(Vector((cx, -0.2, MZ)) - loc).length, fstop=2.8)


def cam_C(tv, u):
    # 板の下の空き缶（右手前の角）
    e = smooth(u)
    loc = vlerp((0.66, -0.50, TABLE_Z + 0.055), (0.60, -0.44, TABLE_Z + 0.06), e)
    tgt = Vector((0.36, -0.17, TABLE_Z + 0.05))
    return dict(loc=loc + handheld(tv, 0.001), target=tgt, lens=36, focus=(tgt - loc).length, fstop=4.0)


def cam_D(tv, u):
    # 真上に近い高さから（振り子の向きのそろい具合が見える）
    e = smoother(u)
    loc = polar(lerp(-100, -78, e), lerp(0.55, 0.42, e), lerp(1.95, 1.85, e))
    tgt = Vector((0.0, 0.0, BASE_Z))
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=30, focus=(Vector((0, 0, MZ)) - loc).length, fstop=8.0,
                roll=math.radians(lerp(-6, 4, e)))


def cam_E(tv, u):
    # 正面の低い位置から、ゆっくり寄る
    e = smooth(u)
    loc = vlerp((0.04, -1.05, BASE_Z + 0.16), (0.02, -0.78, BASE_Z + 0.15), e)
    tgt = Vector((0.0, 0.0, BASE_Z + 0.13))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=34, focus=(Vector((0, -0.2, MZ)) - loc).length, fstop=4.5)


def cam_F(tv, u):
    # そろった全体（左斜め前から回り込む）
    e = smoother(u)
    loc = polar(lerp(-124, -106, e), lerp(0.98, 0.90, e), lerp(1.32, 1.27, e))
    tgt = Vector((0.0, 0.05, BASE_Z + 0.05))
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=24, focus=(tgt - loc).length, fstop=6.3)


def cam_G(tv, u):
    # 真横の低い位置: 板と缶が左右に動くのが見える
    e = smooth(u)
    loc = vlerp((1.02, -0.36, BOARD_Z0 + 0.02), (0.96, -0.33, BOARD_Z0 + 0.03), e)
    tgt = Vector((0.40, -0.05, BOARD_Z0 + 0.03))
    return dict(loc=loc + handheld(tv, 0.001), target=tgt, lens=46, focus=(Vector((0.56, -0.17, BOARD_Z0)) - loc).length, fstop=3.5)


def cam_H(tv, u):
    # 引いて終わる
    e = smoother(u)
    loc = vlerp((0.22, -0.88, 1.30), (0.34, -1.45, 1.52), e)
    tgt = Vector((0.0, 0.04, BASE_Z + 0.03))
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=26, focus=(tgt - loc).length, fstop=7.1)


CAMS = {"A_hook": cam_A, "B_row": cam_B, "C_cans": cam_C, "D_top": cam_D, "E_front": cam_E,
        "F_hero": cam_F, "G_side": cam_G, "H_end": cam_H}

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
