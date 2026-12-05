
# ---------------------------------------------------------------- テーブル（オークの天板）
TW, TD, TT = 1.7, 1.0, 0.04
mat_table = oak_material("TableOak", 1.4, 0.8, 0.85, hue=0.5, rough=(0.2, 0.45), rot=0.0, fine=1200.0)
box("TableTop", (TW, TD, TT), (0, 0, TABLE_Z - TT / 2), mat_table, bevel=0.006, segs=3)
box("TableApron", (TW - 0.1, TD - 0.1, 0.08), (0, 0, TABLE_Z - TT - 0.04), mat_table, bevel=0.003)
for lx in (-TW / 2 + 0.08, TW / 2 - 0.08):
    for ly in (-TD / 2 + 0.08, TD / 2 - 0.08):
        box("TableLeg", (0.065, 0.065, TABLE_Z - TT), (lx, ly, (TABLE_Z - TT) / 2), mat_table, bevel=0.004)

# ---------------------------------------------------------------- 寸法（sim/chaos.py と同じ）
S = plan.sim()
NP = S["n"]
L1, L2 = S["L1"], S["L2"]
AW, AT = 0.022, 0.006          # 腕の幅・厚み
AE = 0.016                     # 軸の外側の余り（丸い端の中心は 5mm 外）
AZ = plan.AXLE_Z
Y_BACK = 0.040                 # いちばん奥の腕1の中心
LAYER = 0.018                  # 振り子1本ぶんの奥行き（腕1と腕2で2層）


def y_arm1(k):
    return Y_BACK - k * LAYER


def y_arm2(k):
    return y_arm1(k) - LAYER / 2


def y_led(k):
    return y_arm2(k) - AT / 2 - 0.0025


# ---------------------------------------------------------------- 背板と台
def slate_material():
    m, nd, ln = new_mat("BoardSlate")
    b = nd["Principled BSDF"]
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60.0
    nz.inputs["Detail"].default_value = 8.0
    ramp = nd.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.018, 0.019, 0.021, 1)
    ramp.color_ramp.elements[1].color = (0.032, 0.033, 0.036, 1)
    ln.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    ln.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.62
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    ln.new(nz.outputs["Fac"], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


mat_slate = slate_material()
mat_black = paint_material("AnodBlack", (0.012, 0.012, 0.013), 0.32)
mat_steel = metal_material("Steel", (0.78, 0.78, 0.77), 0.16)
mat_brass = metal_material("Brass", (0.85, 0.62, 0.32), 0.24)
mat_copper = metal_material("Copper", (0.9, 0.45, 0.28), 0.3)

BD_W, BD_H, BD_T = 1.30, 1.25, 0.015
BD_Y = 0.080 + BD_T / 2
box("Backboard", (BD_W, BD_T, BD_H), (0, BD_Y, TABLE_Z + BD_H / 2), mat_slate, bevel=0.003)
# 背板の縁（黒いアルミのフレーム）
for (sx, sz, px, pz) in [(BD_W + 0.02, 0.02, 0, TABLE_Z + BD_H + 0.01), (0.02, BD_H + 0.02, -BD_W / 2 - 0.01, TABLE_Z + BD_H / 2),
                         (0.02, BD_H + 0.02, BD_W / 2 + 0.01, TABLE_Z + BD_H / 2)]:
    box("BoardFrame", (sx, BD_T + 0.01, sz), (px, BD_Y, pz), mat_black, bevel=0.002)
for fx in (-0.5, 0.5):
    box("BoardFoot", (0.05, 0.30, 0.02), (fx, BD_Y + 0.08, TABLE_Z + 0.01), mat_black, bevel=0.002)
    box("BoardBrace", (0.03, 0.03, 0.24), (fx, BD_Y + 0.03, TABLE_Z + 0.12), mat_black, bevel=0.002)
# 背板の目盛り（軸を中心にした細い円と放射線、うっすら）
mat_print = paint_material("BoardPrint", (0.10, 0.10, 0.11), 0.55)
for rr in (L1, L1 + L2):
    bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=0.0007, major_segments=256, minor_segments=6,
                                     location=(0, BD_Y - BD_T / 2 - 0.0002, AZ), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object
    o.name = "BoardCircle"
    o.scale.z = 0.3
    mat_set(o, mat_print)
for a in range(0, 360, 15):
    r0, r1 = (0.05, L1 + L2 + 0.03) if a % 90 == 0 else (L1 + L2 - 0.02, L1 + L2 + 0.02)
    ln_ = r1 - r0
    rm = (r0 + r1) / 2
    o = box("BoardTick", (0.0014, 0.0004, ln_), (math.sin(math.radians(a)) * rm, BD_Y - BD_T / 2 - 0.0002,
                                                 AZ - math.cos(math.radians(a)) * rm), mat_print)
    o.rotation_euler = (0, -math.radians(a), 0)

# 軸受けブロックと軸
box("BearingBlock", (0.07, 0.035, 0.07), (0, 0.0625, AZ), mat_black, bevel=0.004)
for sx in (-0.024, 0.024):
    for sz in (-0.024, 0.024):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.0035, depth=0.003,
                                            location=(sx, 0.0625 - 0.0175 - 0.0015, AZ + sz), rotation=(math.radians(90), 0, 0))
        mat_set(bpy.context.object, mat_steel)
Y_FRONT = y_arm1(NP - 1) - AT / 2 - 0.003
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.006, depth=0.045 - Y_FRONT, location=(0, (0.045 + Y_FRONT) / 2, AZ),
                                    rotation=(math.radians(90), 0, 0))
axle = bpy.context.object
axle.name = "Axle"
axle.data.shade_smooth()
mat_set(axle, mat_steel)
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0105, depth=0.006, location=(0, Y_FRONT - 0.003, AZ),
                                    rotation=(math.radians(90), 0, 0))
nut = bpy.context.object
nut.name = "AxleNut"
nut.modifiers.new("bevel", "BEVEL").width = 0.0008
mat_set(nut, mat_steel)
# 腕1どうしの間の真鍮のスペーサー
for k in range(NP):
    y0 = y_arm1(k) + AT / 2 + 0.0005
    y1 = (y_arm1(k - 1) - AT / 2 - 0.0005) if k > 0 else 0.045
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0085, depth=y1 - y0, location=(0, (y0 + y1) / 2, AZ),
                                        rotation=(math.radians(90), 0, 0))
    o = bpy.context.object
    o.name = "Spacer"
    o.data.shade_smooth()
    mat_set(o, mat_brass)

# ---------------------------------------------------------------- 腕（丸い端の平棒、アルマイト）
COLORS = [(0.72, 0.045, 0.035), (0.04, 0.16, 0.66), (0.85, 0.58, 0.08)]       # 奥から 赤・青・黄
LED_COL = [(1.0, 0.10, 0.06), (0.12, 0.42, 1.0), (1.0, 0.74, 0.16)]


def anod_material(name, color):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = 0.9
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Anisotropic"].default_value = 0.5
    tc = nd.new("ShaderNodeTexCoord")
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (400, 400, 2)
    ln.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 6.0
    ln.new(mp.outputs["Vector"], nz.inputs["Vector"])
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    ln.new(nz.outputs["Fac"], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def arm_mesh(name, L):
    """支点を原点、腕は -Z 方向。両端は半円（中心は端から AE - AW/2 の外側）"""
    c = AE - AW / 2
    pts = []
    n = 24
    for i in range(n + 1):
        a = math.pi * i / n
        pts.append((math.cos(a) * AW / 2, c + math.sin(a) * AW / 2))
    for i in range(n + 1):
        a = math.pi + math.pi * i / n
        pts.append((math.cos(a) * AW / 2, -L - c + math.sin(a) * AW / 2))
    bm = bmesh.new()
    front = [bm.verts.new((x, -AT / 2, z)) for x, z in pts]
    back = [bm.verts.new((x, AT / 2, z)) for x, z in pts]
    bm.faces.new(list(reversed(front)))
    bm.faces.new(back)
    m = len(pts)
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new([front[i], front[j], back[j], back[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


ME_ARM1 = arm_mesh("Arm1", L1)
ME_ARM2 = arm_mesh("Arm2", L2)


def add(name, me, parent, loc, mat=None, rot=None):
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.parent = parent
    o.location = loc
    if rot:
        o.rotation_euler = rot
    if mat and len(me.materials) == 0:
        me.materials.append(mat)
    return o


def cyl_mesh(name, r, depth, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    me = o.data
    me.name = name
    me.shade_smooth()
    bpy.data.objects.remove(o)
    return me


ME_HUB = cyl_mesh("Hub", 0.0125, AT + 0.002)
ME_PIN = cyl_mesh("ElbowPin", 0.004, LAYER / 2 + AT)
ME_CAP = cyl_mesh("PinCap", 0.0065, 0.0025)
ME_LEDH = cyl_mesh("LedHousing", 0.0058, 0.003)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.0042, location=(0, 0, 0))
_d = bpy.context.object
_d.scale.y = 0.75
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
ME_LED = _d.data
ME_LED.shade_smooth()
bpy.data.objects.remove(_d)


def led_material(name, col, strength):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Roughness"].default_value = 0.1
    return m


piv1, piv2, leds = [], [], []
for k in range(NP):
    mat_arm = anod_material(f"Anod{k}", COLORS[k])
    p1 = bpy.data.objects.new(f"Pivot1_{k}", None)
    sc.collection.objects.link(p1)
    p1.location = (0, y_arm1(k), AZ)
    p1.rotation_mode = "XYZ"
    a1 = add(f"Arm1_{k}", ME_ARM1.copy(), p1, (0, 0, 0), mat_arm)
    add(f"Hub1_{k}", ME_HUB, p1, (0, 0, 0), mat_steel)
    # ひじ: 腕1の先に軸ピン、腕2はその手前の層
    p2 = bpy.data.objects.new(f"Pivot2_{k}", None)
    sc.collection.objects.link(p2)
    p2.parent = p1
    p2.location = (0, -LAYER / 2, -L1)
    p2.rotation_mode = "XYZ"
    add(f"Pin_{k}", ME_PIN, p1, (0, -LAYER / 4, -L1), mat_steel)
    add(f"Arm2_{k}", ME_ARM2.copy(), p2, (0, 0, 0), mat_arm)
    add(f"Hub2_{k}", ME_HUB, p2, (0, 0, 0), mat_steel)
    add(f"PinCap_{k}", ME_CAP, p2, (0, -AT / 2 - 0.0012, 0), mat_steel)
    add(f"LedHousing_{k}", ME_LEDH, p2, (0, -AT / 2 - 0.0015, -L2), mat_black)
    led = add(f"Led_{k}", ME_LED, p2, (0, -AT / 2 - 0.0035, -L2), led_material(f"Led{k}", LED_COL[k], 60.0))
    for o in (a1,):
        bv = o.modifiers.new("bevel", "BEVEL")
        bv.width = 0.0009
        bv.segments = 2
        bv.limit_method = "ANGLE"
        bv.harden_normals = True
    a2 = bpy.data.objects[f"Arm2_{k}"]
    bv = a2.modifiers.new("bevel", "BEVEL")
    bv.width = 0.0009
    bv.segments = 2
    bv.limit_method = "ANGLE"
    bv.harden_normals = True
    for o in (a1, a2):
        o.data.shade_smooth()
    piv1.append(p1)
    piv2.append(p2)
    leds.append(led)

# ---------------------------------------------------------------- 留め具（ひじと先端をピンで留め、放す瞬間に引っ込む）
TH0 = plan.theta(0.0)
ex, ez = L1 * math.sin(TH0[1][0]), -L1 * math.cos(TH0[1][0])
tx, tz = plan.tip_xz(TH0[1])
LATCH_Y0, LATCH_Y1 = 0.048, 0.076
box("LatchBar", (tx - ex + 0.08, LATCH_Y1 - LATCH_Y0, 0.032), ((ex + tx) / 2, (LATCH_Y0 + LATCH_Y1) / 2, AZ + ez), mat_black, bevel=0.003)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.016, depth=0.05, location=(tx + 0.07, (LATCH_Y0 + LATCH_Y1) / 2, AZ + ez),
                                    rotation=(0, math.radians(90), 0))
sol = bpy.context.object
sol.name = "Solenoid"
sol.data.shade_smooth()
mat_set(sol, mat_black)
for dx in (-0.02, 0.0, 0.02):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0163, minor_radius=0.0012, location=(tx + 0.07 + dx, (LATCH_Y0 + LATCH_Y1) / 2, AZ + ez),
                                     rotation=(0, math.radians(90), 0))
    mat_set(bpy.context.object, mat_copper)
PIN_FRONT = y_arm2(NP - 1) - AT / 2 - 0.006
pins = []
for px in (ex, tx):
    ln_ = LATCH_Y0 - PIN_FRONT
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0024, depth=ln_, location=(px, (LATCH_Y0 + PIN_FRONT) / 2, AZ + ez),
                                        rotation=(math.radians(90), 0, 0))
    pn = bpy.context.object
    pn.name = "LatchPin"
    pn.data.shade_smooth()
    mat_set(pn, mat_steel)
    pins.append((pn, pn.location.y, ln_))

# ---------------------------------------------------------------- アニメーションの焼き込み（毎フレーム）
REL_F = plan.RELEASE * FPS + 1


def tv_of(f):
    return (f - 1) / FPS


for pn, y0, ln_ in pins:
    for f, dy in ((REL_F - 2, 0.0), (REL_F, ln_ + 0.002)):
        pn.location.y = y0 + dy
        pn.keyframe_insert("location", index=1, frame=f)

for f in range(1, NFR + 1):
    th = plan.theta(tv_of(f))
    for k in range(NP):
        piv1[k].rotation_euler = (0, -float(th[k][0]), 0)
        piv1[k].keyframe_insert("rotation_euler", index=1, frame=f)
        piv2[k].rotation_euler = (0, -float(th[k][1] - th[k][0]), 0)
        piv2[k].keyframe_insert("rotation_euler", index=1, frame=f)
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


for o in piv1 + piv2 + [p for p, _, _ in pins]:
    for fc in fcurves_of(o):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"

# ---------------------------------------------------------------- LED の光の軌跡（ジオメトリノード）
# 先端の位置を 240Hz で点列にし、各点に時刻 t（シーンの秒 = frame / fps）を持たせる。
# ジオメトリノードで「今から TRAIL 秒前まで」の点だけ残してチューブにする（古いほど細く・暗く）。
TRAIL = EDIT["trail"]


def trail_group():
    ng = bpy.data.node_groups.new("LedTrail", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N_, L_ = ng.nodes, ng.links
    gi, go = N_.new("NodeGroupInput"), N_.new("NodeGroupOutput")
    st = N_.new("GeometryNodeInputSceneTime")
    tattr = N_.new("GeometryNodeInputNamedAttribute")
    tattr.data_type = "FLOAT"
    tattr.inputs["Name"].default_value = "t"
    age = N_.new("ShaderNodeMath")
    age.operation = "SUBTRACT"
    L_.new(st.outputs["Seconds"], age.inputs[0])
    L_.new(tattr.outputs["Attribute"], age.inputs[1])
    # 残す: 0 <= age <= TRAIL
    lt = N_.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    lt.inputs[1].default_value = -1e-4
    L_.new(age.outputs["Value"], lt.inputs[0])
    gt = N_.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = TRAIL
    L_.new(age.outputs["Value"], gt.inputs[0])
    orr = N_.new("ShaderNodeMath")
    orr.operation = "MAXIMUM"
    L_.new(lt.outputs["Value"], orr.inputs[0])
    L_.new(gt.outputs["Value"], orr.inputs[1])
    dele = N_.new("GeometryNodeDeleteGeometry")
    dele.domain = "POINT"
    L_.new(gi.outputs["Geometry"], dele.inputs["Geometry"])
    L_.new(orr.outputs["Value"], dele.inputs["Selection"])
    fade = N_.new("ShaderNodeMath")
    fade.operation = "DIVIDE"
    fade.inputs[1].default_value = TRAIL
    L_.new(age.outputs["Value"], fade.inputs[0])
    store = N_.new("GeometryNodeStoreNamedAttribute")
    store.data_type = "FLOAT"
    store.domain = "POINT"
    store.inputs["Name"].default_value = "age"
    L_.new(dele.outputs["Geometry"], store.inputs["Geometry"])
    L_.new(fade.outputs["Value"], store.inputs["Value"])
    m2c = N_.new("GeometryNodeMeshToCurve")
    L_.new(store.outputs["Geometry"], m2c.inputs["Mesh"])
    prof = N_.new("GeometryNodeCurvePrimitiveCircle")
    prof.mode = "RADIUS"
    prof.inputs["Resolution"].default_value = 8
    prof.inputs["Radius"].default_value = 0.0016
    # 太さ: 新しい所 1 → 古い所 0.25
    a2 = N_.new("GeometryNodeInputNamedAttribute")
    a2.data_type = "FLOAT"
    a2.inputs["Name"].default_value = "age"
    sc_ = N_.new("ShaderNodeMapRange")
    sc_.inputs["From Min"].default_value = 0.0
    sc_.inputs["From Max"].default_value = 1.0
    sc_.inputs["To Min"].default_value = 1.0
    sc_.inputs["To Max"].default_value = 0.25
    L_.new(a2.outputs["Attribute"], sc_.inputs["Value"])
    c2m = N_.new("GeometryNodeCurveToMesh")
    L_.new(m2c.outputs["Curve"], c2m.inputs["Curve"])
    L_.new(prof.outputs["Curve"], c2m.inputs["Profile Curve"])
    L_.new(sc_.outputs["Result"], c2m.inputs["Scale"])
    ssm = N_.new("GeometryNodeSetShadeSmooth")
    L_.new(c2m.outputs["Mesh"], ssm.inputs["Geometry"])
    smat = N_.new("GeometryNodeSetMaterial")
    smat.name = "SetMat"
    L_.new(ssm.outputs["Geometry"], smat.inputs["Geometry"])
    L_.new(smat.outputs["Geometry"], go.inputs["Geometry"])
    return ng


def trail_material(name, col):
    m, nd, ln = new_mat(name)
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    at = nd.new("ShaderNodeAttribute")
    at.attribute_name = "age"
    fade = nd.new("ShaderNodeMapRange")
    fade.inputs["From Min"].default_value = 0.0
    fade.inputs["From Max"].default_value = 1.0
    fade.inputs["To Min"].default_value = 1.0
    fade.inputs["To Max"].default_value = 0.0
    ln.new(at.outputs["Fac"], fade.inputs["Value"])
    pw = nd.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 1.6
    ln.new(fade.outputs["Result"], pw.inputs[0])
    em = nd.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = 6.0
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    ln.new(pw.outputs["Value"], mix.inputs["Fac"])
    ln.new(tr.outputs["BSDF"], mix.inputs[1])
    ln.new(em.outputs["Emission"], mix.inputs[2])
    ln.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


TG = trail_group()
th_all = S["TH"]
rec = S["rec"]
n_s = min(th_all.shape[1], int((EDIT["duration"] - plan.RELEASE) * rec) + 2)
for k in range(NP):
    xs_, zs_ = plan.tip_xz(th_all[k, :n_s])
    me = bpy.data.meshes.new(f"TrailPts{k}")
    verts = [(float(xs_[i]), y_led(k) - 0.001, AZ + float(zs_[i])) for i in range(n_s)]
    me.from_pydata(verts, [(i, i + 1) for i in range(n_s - 1)], [])
    at = me.attributes.new("t", "FLOAT", "POINT")
    at.data.foreach_set("value", [plan.RELEASE + i / rec + 1 / FPS for i in range(n_s)])
    me.update()
    o = bpy.data.objects.new(f"Trail{k}", me)
    sc.collection.objects.link(o)
    mod = o.modifiers.new("trail", "NODES")
    tm = trail_material(f"Trail{k}", LED_COL[k])
    mod.node_group = TG.copy()
    mod.node_group.nodes["SetMat"].inputs["Material"].default_value = tm
    o.data.materials.append(tm)
    o.visible_shadow = False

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


C0 = Vector((0, 0, AZ))
TIP0 = Vector((tx, y_arm2(1), AZ + tz))


def cam_A(tv, u):
    # 正面やや左下から、留めてある3本へゆっくり寄る
    e = smooth(u)
    loc = vlerp((-0.26, -1.30, AZ - 0.12), (-0.20, -1.08, AZ - 0.10), e)
    tgt = Vector((0.20, 0.0, AZ - 0.07))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=30, focus=(tgt - loc).length, fstop=5.6)


def cam_B(tv, u):
    # 先端と留め具のアップ（右手前の低い位置から: 3枚の腕が重なっているのが見える）
    e = smoother(u)
    loc = vlerp((0.80, -0.36, AZ - 0.02), (0.72, -0.30, AZ - 0.035), e)
    tgt = vlerp((0.43, 0.02, AZ + tz), (0.40, 0.02, AZ + tz - 0.004), e)
    return dict(loc=loc + handheld(tv, 0.0008), target=tgt, lens=55, focus=(TIP0 - loc).length, fstop=3.2)


def cam_C(tv, u):
    # ほぼ真正面: 3本が1本に重なって見える
    e = smooth(u)
    loc = vlerp((0.02, -2.10, AZ - 0.04), (0.0, -1.92, AZ - 0.05), e)
    tgt = Vector((0.0, 0.0, AZ - 0.10))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=32, focus=(C0 - loc).length, fstop=7.1)


def cam_D(tv, u):
    # 左手前の斜め下から、振り子の下半分に寄る（ズレ始めが見える）
    e = smooth(u)
    loc = vlerp((-0.62, -1.02, AZ - 0.34), (-0.52, -0.92, AZ - 0.30), e)
    tgt = Vector((0.0, 0.0, AZ - 0.18))
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=38, focus=(Vector((0, 0, AZ - 0.2)) - loc).length, fstop=4.0)


def cam_E(tv, u):
    # 正面の引き: 光の軌跡が3色に分かれる
    e = smoother(u)
    loc = vlerp((0.12, -2.0, AZ + 0.02), (-0.06, -1.95, AZ + 0.0), e)
    tgt = Vector((0.0, 0.0, AZ - 0.12))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=31, focus=(C0 - loc).length, fstop=7.1)


def cam_F(tv, u):
    # 右斜め前から: 1本の軸に3本が前後に重ねてあるのが分かる
    e = smooth(u)
    loc = polar(lerp(-38, -52, e), lerp(1.35, 1.25, e), AZ + lerp(0.22, 0.16, e))
    tgt = Vector((0.0, 0.0, AZ - 0.12))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=36, focus=(C0 - loc).length, fstop=5.6)


def cam_G(tv, u):
    # 低い位置から見上げる（窓の光を背に）
    e = smoother(u)
    loc = vlerp((-0.16, -1.42, TABLE_Z + 0.16), (0.14, -1.34, TABLE_Z + 0.18), e)
    tgt = Vector((0.0, 0.0, AZ - 0.08))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=27, focus=(C0 - loc).length, fstop=6.3)


def cam_H(tv, u):
    # 引いて終わる
    e = smoother(u)
    loc = vlerp((0.0, -1.75, AZ - 0.02), (0.30, -3.1, AZ + 0.18), e)
    tgt = vlerp((0.0, 0.0, AZ - 0.10), (0.0, 0.0, AZ - 0.20), e)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=lerp(32, 30, e), focus=(C0 - loc).length, fstop=7.1)


CAMS = {"A_hook": cam_A, "B_latch": cam_B, "C_release": cam_C, "D_close": cam_D, "E_wide": cam_E,
        "F_side": cam_F, "G_low": cam_G, "H_end": cam_H}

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

