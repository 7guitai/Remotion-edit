# ---------------------------------------------------------------- 寸法（sim/chaos.py と同じ）
S = plan.sim()
NP = S["n"]
L1, L2 = S["L1"], S["L2"]
AW, AT = 0.022, 0.006          # 腕の幅・厚み
AE = 0.016                     # 軸の外側の余り
AZ = plan.AXLE_Z
PITCH = 0.014                  # 振り子の間隔（軸の向き = y）
LAYER = 0.007                  # 腕1と腕2の層の間隔
Y0 = -(NP - 1) / 2 * PITCH     # いちばん手前（k=0、赤）


def y_arm1(k):
    return Y0 + k * PITCH + LAYER / 2


def y_arm2(k):
    return y_arm1(k) - LAYER


def y_led(k):
    return y_arm2(k) - AT / 2 - 0.0022


def tv_of(f):
    return (f - 1) / FPS


FR = np.arange(1, NFR + 1)
SIMT = [plan.sim_time(tv_of(f)) for f in FR]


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
    fc = [f for f in fcurves_of(owner) if f.data_path.endswith(path) and f.array_index == max(index, 0)][-1]
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(FR))
    co = np.empty(2 * len(FR), np.float32)
    co[0::2] = FR
    co[1::2] = values
    fc.keyframe_points.foreach_set("co", co)
    fc.keyframe_points.foreach_set("interpolation", [interp] * len(FR))
    fc.update()


# ---------------------------------------------------------------- 材質
mat_steel = metal_material("Steel", (0.82, 0.82, 0.83), 0.18)
mat_black = paint_material("BlackSteel", (0.018, 0.018, 0.02), 0.45)
mat_backdrop = paint_material("Backdrop", (0.022, 0.024, 0.03), 0.85)


def anod_material(name, color):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = 0.9
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Anisotropic"].default_value = 0.5
    return m


def led_material(name, col, strength):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Roughness"].default_value = 0.1
    return m


def hsv(h, s, v):
    import colorsys
    return colorsys.hsv_to_rgb(h, s, v)


COLORS = [hsv(0.80 * k / (NP - 1), 0.92, 0.75) for k in range(NP)]
LED_COL = [hsv(0.80 * k / (NP - 1), 0.85, 1.0) for k in range(NP)]

# ---------------------------------------------------------------- 背景の黒い幕と、床の黒いマット
box("Backdrop", (3.6, 0.04, 2.8), (0.0, 1.5, 1.4), mat_backdrop)
box("Backdrop2", (0.04, 3.2, 2.8), (2.2, 0.0, 1.4), mat_backdrop)
box("FloorMat", (2.6, 2.4, 0.006), (0.1, 0.1, 0.003), paint_material("FloorMat", (0.03, 0.03, 0.035), 0.8))

# ---------------------------------------------------------------- 台（両はしの黒い柱と足、鉄の軸）
YS = abs(Y0) + 0.09
for sy in (-1, 1):
    box("Post", (0.04, 0.04, AZ + 0.06), (0.0, sy * YS, (AZ + 0.06) / 2), mat_black, bevel=0.003)
    box("Foot", (0.9, 0.06, 0.03), (0.0, sy * YS, 0.015), mat_black, bevel=0.003)
    box("Brace", (0.03, 0.03, 0.5), (0.0, sy * YS, 0.30), mat_black, bevel=0.002)
box("TopBeam", (0.04, 2 * YS + 0.04, 0.04), (0.0, 0.0, AZ + 0.08), mat_black, bevel=0.003)
for sy in (-1, 1):
    box("Hanger", (0.03, 0.03, 0.07), (0.0, sy * (YS - 0.0), AZ + 0.03), mat_black, bevel=0.002)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.005, depth=2 * YS, location=(0, 0, AZ), rotation=(math.radians(90), 0, 0))
ax_ = bpy.context.object
ax_.name = "Axle"
ax_.data.shade_smooth()
mat_set(ax_, mat_steel)


# ---------------------------------------------------------------- 腕（丸い端の平棒）
def arm_mesh(name, L):
    c = AE - AW / 2
    pts = []
    n = 16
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


def cyl_mesh(name, r, depth, verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    me = o.data
    me.name = name
    me.shade_smooth()
    bpy.data.objects.remove(o)
    return me


ME_ARM1 = arm_mesh("Arm1", L1)
ME_ARM2 = arm_mesh("Arm2", L2)
ME_HUB = cyl_mesh("Hub", 0.0105, AT + 0.0006)
ME_PIN = cyl_mesh("ElbowPin", 0.0035, LAYER + AT)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.0038, location=(0, 0, 0))
_d = bpy.context.object
_d.scale.y = 0.6
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
ME_LED = _d.data
ME_LED.shade_smooth()
bpy.data.objects.remove(_d)


def add(name, me, parent, loc, mat=None):
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.parent = parent
    o.location = loc
    if mat is not None:
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = mat
    return o


# メッシュは共有し、材質はオブジェクトごと（OBJECT リンク）
for me_ in (ME_ARM1, ME_ARM2, ME_HUB, ME_PIN, ME_LED):
    me_.materials.append(mat_steel)

piv1, piv2 = [], []
TH = S["TH"]
for k in range(NP):
    mat_arm = anod_material(f"Anod{k}", COLORS[k])
    p1 = bpy.data.objects.new(f"Pivot1_{k}", None)
    sc.collection.objects.link(p1)
    p1.location = (0, y_arm1(k), AZ)
    p1.rotation_mode = "XYZ"
    add(f"Arm1_{k}", ME_ARM1, p1, (0, 0, 0), mat_arm)
    add(f"Hub1_{k}", ME_HUB, p1, (0, 0, 0), mat_steel)
    p2 = bpy.data.objects.new(f"Pivot2_{k}", None)
    sc.collection.objects.link(p2)
    p2.parent = p1
    p2.location = (0, -LAYER, -L1)
    p2.rotation_mode = "XYZ"
    add(f"Pin_{k}", ME_PIN, p1, (0, -LAYER / 2, -L1), mat_steel)
    add(f"Arm2_{k}", ME_ARM2, p2, (0, 0, 0), mat_arm)
    add(f"Hub2_{k}", ME_HUB, p2, (0, 0, 0), mat_steel)
    add(f"Led_{k}", ME_LED, p2, (0, -AT / 2 - 0.0022, -L2), led_material(f"Led{k}", LED_COL[k], 40.0))
    piv1.append(p1)
    piv2.append(p2)

# 角度を毎フレーム焼き込む（まとめて計算）
THF = np.array([plan.theta(t) for t in SIMT])        # [F, NP, 2]
for k in range(NP):
    bake(piv1[k], "rotation_euler", 1, -THF[:, k, 0])
    bake(piv2[k], "rotation_euler", 1, -(THF[:, k, 1] - THF[:, k, 0]))
print("baked pendulums", flush=True)

# ---------------------------------------------------------------- 留め具: 腕2を下から支える2本の棒（ゲート）。放す瞬間に下へ振り下ろす
TH0 = plan.theta(0.0)[0]
ex, ez = L1 * math.sin(TH0[0]), -L1 * math.cos(TH0[0])
tx_, tz_ = plan.tip_xz(TH0)
ROD_R = 0.005
rod_z = ez - AW / 2 - ROD_R - 0.0005
GP = Vector((0.80, 0.0, AZ - 0.06))          # ゲートの回転軸（y 方向）
gate = bpy.data.objects.new("Gate", None)
sc.collection.objects.link(gate)
gate.location = GP
gate.rotation_mode = "XYZ"
for rx in (ex + 0.04, float(tx_) - 0.02):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=ROD_R, depth=2 * YS - 0.06, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
    r_ = bpy.context.object
    r_.name = "GateRod"
    r_.data.shade_smooth()
    mat_set(r_, mat_steel)
    r_.parent = gate
    r_.location = (rx - GP.x, 0, AZ + rod_z - GP.z)
for sy in (-1, 1):
    ln_ = GP.x - (ex + 0.04) + 0.03
    a_ = box("GateArm", (ln_, 0.012, 0.02), (0, 0, 0), mat_black, bevel=0.002)
    a_.parent = gate
    a_.location = (-ln_ / 2 + 0.015, sy * (YS - 0.035), (AZ + rod_z - GP.z) / 2)
    box("GateBearing", (0.05, 0.05, 0.05), (GP.x, sy * (YS - 0.035), GP.z), mat_black, bevel=0.004)
    box("GatePost", (0.03, 0.03, GP.z), (GP.x, sy * (YS - 0.035), GP.z / 2), mat_black, bevel=0.002)
# 放す瞬間（ts = -0.01 〜 0.06）に -100° まで（はじめが速い）


def gate_angle(ts):
    u = clamp((ts + 0.01) / 0.07)
    return -math.radians(100) * (1 - (1 - u) ** 2)


bake(gate, "rotation_euler", 1, [gate_angle(t) for t in SIMT])

# ---------------------------------------------------------------- LED の光の軌跡（ジオメトリノード）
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
    prof.inputs["Resolution"].default_value = 6
    prof.inputs["Radius"].default_value = 0.0014
    a2 = N_.new("GeometryNodeInputNamedAttribute")
    a2.data_type = "FLOAT"
    a2.inputs["Name"].default_value = "age"
    sc_ = N_.new("ShaderNodeMapRange")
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
    smat.inputs["Material"].default_value = MAT_TRAIL
    L_.new(ssm.outputs["Geometry"], smat.inputs["Geometry"])
    L_.new(smat.outputs["Geometry"], go.inputs["Geometry"])
    return ng


def trail_material():
    """色は頂点の属性 col から（100本で1つの材質）"""
    m, nd, ln = new_mat("Trail")
    m.cycles.emission_sampling = "NONE"        # 光源として扱わない（100本ぶんの光の計算を省く）
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    at = nd.new("ShaderNodeAttribute")
    at.attribute_name = "age"
    fade = nd.new("ShaderNodeMapRange")
    fade.inputs["To Min"].default_value = 1.0
    fade.inputs["To Max"].default_value = 0.0
    ln.new(at.outputs["Fac"], fade.inputs["Value"])
    pw = nd.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 1.6
    ln.new(fade.outputs["Result"], pw.inputs[0])
    ca = nd.new("ShaderNodeAttribute")
    ca.attribute_name = "col"
    em = nd.new("ShaderNodeEmission")
    ln.new(ca.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 5.0
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    ln.new(pw.outputs["Value"], mix.inputs["Fac"])
    ln.new(tr.outputs["BSDF"], mix.inputs[1])
    ln.new(em.outputs["Emission"], mix.inputs[2])
    ln.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


MAT_TRAIL = trail_material()
TG = trail_group()
REC = S["rec_hz"]
# 区間ごとに「シミュレーションの時刻 ts → シーンの時刻」を変えて点を作る（重ならないように）
SEGS = []
for sh in EDIT["shots"]:
    if sh["kind"] == "static":
        continue
    if sh["kind"] == "drop":
        a, b = max(0.0, sh["start"] - sh["release"]), sh["end"] - sh["release"]
        SEGS.append((a, b, sh["release"], 1.0))
    else:
        a = sh["t0"]
        b = sh["t0"] + (sh["end"] - sh["start"]) * sh["speed"]
        SEGS.append((a, b, sh["start"] - sh["t0"] / sh["speed"], sh["speed"]))
for k in range(NP):
    verts, times, edges = [], [], []
    for a, b, base, sp in SEGS:
        i0, i1 = int(a * REC), min(int(b * REC) + 1, TH.shape[1] - 1)
        xs_, zs_ = plan.tip_xz(TH[k, i0:i1 + 1])
        s0 = len(verts)
        for j in range(len(xs_)):
            verts.append((float(xs_[j]), y_led(k) - 0.001, AZ + float(zs_[j])))
            times.append(base + ((i0 + j) / REC) / sp + 1 / FPS)
        edges += [(s0 + j, s0 + j + 1) for j in range(len(xs_) - 1)]
    me = bpy.data.meshes.new(f"TrailPts{k}")
    me.from_pydata(verts, edges, [])
    at = me.attributes.new("t", "FLOAT", "POINT")
    at.data.foreach_set("value", times)
    ca_ = me.attributes.new("col", "FLOAT_COLOR", "POINT")
    ca_.data.foreach_set("color", list(LED_COL[k]) * 0 + [c for _ in range(len(verts)) for c in (*LED_COL[k], 1.0)])
    me.update()
    o = bpy.data.objects.new(f"Trail{k}", me)
    sc.collection.objects.link(o)
    mod = o.modifiers.new("trail", "NODES")
    mod.node_group = TG
    o.data.materials.append(MAT_TRAIL)
    o.visible_shadow = False
print("trails", flush=True)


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


CEN = Vector((0.12, 0.0, AZ - 0.05))


def cam_A(tv, u):
    # 斜め前から、留め具で止めた虹色の100本の列
    e = smoother(u)
    tgt = vlerp(Vector((0.25, -0.15, AZ - 0.04)), Vector((0.18, -0.1, AZ - 0.05)), e)
    loc = orbit(lerp(-132, -118, e), lerp(20, 12, e), lerp(1.35, 2.3, e), tgt)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=lerp(32, 35, e), focus=(Vector((0.2, -0.3, AZ)) - loc).length, fstop=5.6)


def cam_B(tv, u):
    # 正面（軸の向き）へ回りこみながら遠ざかって望遠に（重なって1本に見えてくる）
    e = smoother(clamp(u / 0.85))
    tgt = vlerp(Vector((0.18, -0.1, AZ - 0.05)), Vector((0.2, 0.0, AZ - 0.1)), e)
    az = lerp(-118, -90, e)
    dist = lerp(2.3, 3.9, e)
    lens = lerp(35, 70, e)
    loc = orbit(az, lerp(12, 0.5, e), dist, tgt)
    return dict(loc=loc, target=tgt, lens=lens, focus=(Vector((0, 0, AZ)) - loc).length, fstop=lerp(5.6, 16, e))


def cam_ortho(scale):
    def f(tv, u):
        loc = Vector((0.0, -4.0, AZ - 0.02))
        return dict(loc=loc, target=loc + Vector((0, 1, 0)), ortho=scale(u), lens=50, focus=4.0, fstop=16)
    return f


def cam_E(tv, u):
    # 斜め上から、ばらばらになった100本
    e = smooth(u)
    tgt = Vector((0.0, 0.0, AZ - 0.05))
    loc = orbit(lerp(-142, -128, e), lerp(22, 18, e), lerp(2.6, 2.5, e), tgt)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=28, focus=(tgt - loc).length, fstop=8.0)


def cam_G(tv, u):
    # 反対側の斜め前から、ゆっくり回る
    e = smooth(u)
    tgt = Vector((0.0, 0.0, AZ - 0.05))
    loc = orbit(lerp(-48, -62, e), lerp(14, 18, e), lerp(2.7, 2.6, e), tgt)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=28, focus=(tgt - loc).length, fstop=8.0)


def cam_H(tv, u):
    # 最後: 正面寄りから引いて全体
    e = smoother(u)
    tgt = Vector((0.0, 0.0, AZ - 0.1))
    loc = orbit(lerp(-70, -95, e), lerp(18, 24, e), lerp(2.6, 3.4, e), tgt)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=28, focus=(tgt - loc).length, fstop=8.0)


CAMS = {"A_hook": cam_A, "B_turn": cam_B,
        "C_sync": cam_ortho(lambda u: 2.15), "D_burst": cam_ortho(lambda u: lerp(2.15, 2.3, smooth(u))),
        "E_wide": cam_E, "F_slow": cam_ortho(lambda u: 2.2), "G_lesson": cam_G, "H_end": cam_H}

for s in EDIT["shots"]:
    cd = bpy.data.cameras.new(f"Cam_{s['id']}")
    cd.sensor_fit = "AUTO"
    cd.sensor_width = 36
    cd.clip_start = 0.01
    cd.clip_end = 100
    probe = CAMS[s["id"]](s["start"], 0.0)
    if "ortho" in probe:
        cd.type = "ORTHO"
        cd.dof.use_dof = False
        cd.clip_start = 4.0 - (YS - 0.06)       # 手前の柱・足・ゲートの手前側は写さない
    else:
        cd.dof.use_dof = True
        cd.dof.aperture_blades = 7
    cam = bpy.data.objects.new(f"Cam_{s['id']}", cd)
    sc.collection.objects.link(cam)
    f0 = int(round(s["start"] * FPS)) + 1
    f1 = int(round(s["end"] * FPS))
    for f in range(f0, f1 + 1):
        tv = tv_of(f)
        u = (f - f0) / max(1, f1 - f0)
        c = CAMS[s["id"]](tv, u)
        look(cam, c["loc"], c["target"], c.get("roll", 0.0))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        if cd.type == "ORTHO":
            cd.ortho_scale = c["ortho"]
            cd.keyframe_insert("ortho_scale", frame=f)
        else:
            cd.lens = c["lens"]
            cd.dof.focus_distance = c["focus"]
            cd.dof.aperture_fstop = c["fstop"]
            cd.keyframe_insert("lens", frame=f)
            cd.dof.keyframe_insert("focus_distance", frame=f)
            cd.dof.keyframe_insert("aperture_fstop", frame=f)
    m = sc.timeline_markers.new(s["id"], frame=f0)
    m.camera = cam
    if f0 == 1:
        sc.camera = cam
