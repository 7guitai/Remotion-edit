# ---------------------------------------------------------------- グラス・スピーカー・机（暗いスタジオ）
sys.path.insert(0, str(ROOT / "blender"))
import glass as G  # noqa: E402

TZ = 0.78                       # 机の上面
GX, GY = 0.0, 0.0               # グラスの位置
F0 = EDIT["f0"]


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
    """毎フレームの真偽（切り替わるところだけ CONSTANT のキー）"""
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


# ---------------------------------------------------------------- 材質
def glass_material():
    m, nd, ln = new_mat("WineGlass")
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    b = nd.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (0.97, 0.99, 0.98, 1)
    b.inputs["Roughness"].default_value = 0.0
    b.inputs["IOR"].default_value = 1.5
    b.inputs["Transmission Weight"].default_value = 1.0
    tr = nd.new("ShaderNodeBsdfTransparent")
    lp_ = nd.new("ShaderNodeLightPath")
    k = nd.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 0.85
    ln.new(lp_.outputs["Is Shadow Ray"], k.inputs[0])
    mx = nd.new("ShaderNodeMixShader")
    ln.new(k.outputs[0], mx.inputs[0])
    ln.new(b.outputs[0], mx.inputs[1])
    ln.new(tr.outputs[0], mx.inputs[2])
    ln.new(mx.outputs[0], out.inputs[0])
    return m


mat_glass = glass_material()
mat_table = paint_material("TableBlack", (0.010, 0.010, 0.012), 0.32, coat=0.25)
mat_backdrop = paint_material("Backdrop", (0.018, 0.02, 0.026), 0.9)
mat_spk = paint_material("SpeakerBox", (0.02, 0.02, 0.022), 0.5)
mat_cone = paint_material("Cone", (0.05, 0.05, 0.055), 0.75)
mat_surround = paint_material("Surround", (0.015, 0.015, 0.015), 0.6)
mat_alu = metal_material("Alu", (0.78, 0.78, 0.8), 0.25)
mat_wood = paint_material("MalletWood", (0.42, 0.25, 0.12), 0.5)
mat_rubber = paint_material("MalletRubber", (0.55, 0.06, 0.04), 0.6)

# 机（黒い天板）と、背景の幕
box("TableTop", (1.8, 1.0, 0.04), (0.0, 0.05, TZ - 0.02), mat_table, bevel=0.004)
for lx in (-0.85, 0.85):
    for ly in (-0.4, 0.5):
        box("TableLeg", (0.05, 0.05, TZ - 0.04), (lx, ly, (TZ - 0.04) / 2), mat_spk, bevel=0.003)
box("Backdrop", (4.0, 0.04, 3.0), (0.0, 1.4, 1.5), mat_backdrop)
box("Backdrop2", (0.04, 3.0, 3.0), (2.0, 0.0, 1.5), mat_backdrop)
box("Backdrop3", (0.04, 3.0, 3.0), (-2.0, 0.0, 1.5), mat_backdrop)

# ---------------------------------------------------------------- グラス
bowl, stem = G.make_glass(mat_glass)
for o in (bowl, stem):
    o.location = (GX, GY, TZ)
# 揺れ: (2,0) のモード（ふちが楕円にゆがむ）をシェイプキーに。値 1 でふちが 4mm 動く
bowl.shape_key_add(name="Basis")
sk = bowl.shape_key_add(name="Mode2")
for i, v in enumerate(bowl.data.vertices):
    x, y, z = v.co
    r = math.hypot(x, y)
    if r < 1e-6:
        continue
    th = math.atan2(y, x)
    w = clamp((z - G.STEM_TOP) / (G.BOWL_TOP - G.STEM_TOP)) ** 2
    d = 0.004 * math.cos(2 * th) * w
    sk.data[i].co = (x + d * x / r, y + d * y / r, z)
AMP = np.array([plan.glass_amp(tv_of(f)) for f in FR])
GT = np.array([plan.glass_time(tv_of(f)) for f in FR])
STROBE = np.cos(2 * math.pi * EDIT["strobe_hz"] * GT)
sk.slider_min = -1.2
sk.slider_max = 1.2
bake(sk, "value", -1, AMP * STROBE)

# ---------------------------------------------------------------- スピーカー（グラスの左、コーンがグラスを向く）
# スピーカーはグラスの左うしろ。部品はローカル座標（x がグラスの向き）で作って、まとめて回す
SPK_POS = Vector((GX - 0.15, GY + 0.10, 0.0))
SPK_YAW = math.atan2(GY - SPK_POS.y, GX - SPK_POS.x)
SX, SZ = -0.0, TZ + 0.13                     # ローカル: コーンの中心が x=0 付近
SPK_PARTS = []
spk = box("SpeakerBox", (0.12, 0.15, 0.15), (SX - 0.04, 0, SZ), mat_spk, bevel=0.008)
SPK_PARTS.append(spk)
SPK_PARTS.append(box("SpeakerStand", (0.1, 0.1, SZ - 0.075 - TZ), (SX - 0.04, 0, TZ + (SZ - 0.075 - TZ) / 2), mat_spk, bevel=0.004))


def cone_mesh():
    """コーン（紙）: 外の半径 5.5cm、中心のくぼみ 2cm。x 方向（グラスの向き）が前"""
    bm = bmesh.new()
    seg = 64
    prof = [(0.016, -0.018), (0.03, -0.012), (0.045, -0.005), (0.055, 0.0)]
    rings = []
    for r, x in prof:
        rings.append([bm.verts.new((x, r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg))) for k in range(seg)])
    for a, b_ in zip(rings[:-1], rings[1:]):
        for k in range(seg):
            bm.faces.new([a[k], a[(k + 1) % seg], b_[(k + 1) % seg], b_[k]])
    me = bpy.data.meshes.new("Cone")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


cone = bpy.data.objects.new("Cone", cone_mesh())
sc.collection.objects.link(cone)
cone.location = (SX + 0.021, 0, SZ)
mat_set(cone, mat_cone)
SPK_PARTS.append(cone)
sol = cone.modifiers.new("t", "SOLIDIFY")
sol.thickness = 0.0015
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.017, location=(SX + 0.003, 0, SZ))
cap = bpy.context.object
cap.name = "DustCap"
cap.scale.x = 0.45
cap.data.shade_smooth()
mat_set(cap, mat_surround)
cap.parent = cone
cap.location = (-0.018, 0, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.0585, minor_radius=0.0045, location=(SX + 0.021, 0, SZ), rotation=(0, math.radians(90), 0))
sur = bpy.context.object
sur.name = "Surround"
mat_set(sur, mat_surround)
SPK_PARTS.append(sur)
bpy.ops.mesh.primitive_torus_add(major_radius=0.066, minor_radius=0.004, location=(SX + 0.021, 0, SZ), rotation=(0, math.radians(90), 0))
mat_set(bpy.context.object, mat_alu)
SPK_PARTS.append(bpy.context.object)
spk_root = bpy.data.objects.new("Speaker", None)
sc.collection.objects.link(spk_root)
spk_root.location = SPK_POS
spk_root.rotation_euler = (0, 0, SPK_YAW)
for o in SPK_PARTS:
    o.parent = spk_root
# コーンの動き: 音の大きさに比例（ストロボで見た速さ）
cone_x = []
for f in FR:
    tv = tv_of(f)
    db, hz = plan.volume_db(plan.glass_time(tv))
    a = 0.0 if db is None else 0.0025 * 10 ** ((db - 104) / 20) * 2.5
    cone_x.append(SX + 0.021 + a * math.cos(2 * math.pi * EDIT["strobe_hz"] * plan.glass_time(tv) * 1.7))
bake(cone, "location", 0, cone_x)

# ---------------------------------------------------------------- たたく棒（右から来て、ふちをコツン）
RIM_R = G.bowl_profile()[-1][0]
RIM_Z = TZ + G.BOWL_TOP - 0.012
mallet = bpy.data.objects.new("Mallet", None)
sc.collection.objects.link(mallet)
mallet.rotation_mode = "XYZ"
st_ = G.lathe("MalletStick", [(0.003, 0.0), (0.003, 0.22)], [(0.0004, 0.0), (0.0004, 0.22)], seg=16)
st_.data.materials.append(mat_wood)
st_.parent = mallet
st_.rotation_euler = (0, math.radians(90), 0)
st_.location = (0.006, 0, 0)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.007, location=(0, 0, 0))
ball_ = bpy.context.object
ball_.name = "MalletBall"
ball_.data.shade_smooth()
mat_set(ball_, mat_rubber)
ball_.parent = mallet
ball_.location = (0, 0, 0)
T_TAP = EDIT["tap"]
mx_, mz_, mr_ = [], [], []
for f in FR:
    tv = tv_of(f)
    # 引いた位置 → 当たる位置（T_TAP）→ 跳ね返って戻る
    if tv < T_TAP - 0.6:
        u = 0.0
    elif tv < T_TAP:
        u = smooth((tv - (T_TAP - 0.6)) / 0.6) ** 2
    elif tv < T_TAP + 0.5:
        u = 1 - smooth((tv - T_TAP) / 0.5) * 0.85
    else:
        u = 0.15 * (1 - smooth((tv - T_TAP - 0.5) / 0.8))
    contact = RIM_R + 0.007
    mx_.append(GX + contact + (1 - u) * 0.12)
    mz_.append(RIM_Z + (1 - u) * 0.05)
    mr_.append(math.radians(-25) * (1 - u))
bake(mallet, "location", 0, mx_)
mallet.location.y = GY
bake(mallet, "location", 2, mz_)
bake(mallet, "rotation_euler", 1, mr_)
for o in (st_, ball_):
    key_bool(o, "hide_render", [tv_of(f) > T_TAP + 1.4 or tv_of(f) < T_TAP - 1.2 for f in FR])

# ---------------------------------------------------------------- 割れる: 破片（ボロノイ）を Bullet で計算して、毎フレームに焼き込む
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.05, TZ - 0.02))
tcol = bpy.context.object
tcol.name = "TableCollider"
tcol.scale = (1.8, 1.0, 0.04)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bcopy = bowl.copy()
bcopy.data = bowl.data.copy()
bcopy.shape_key_clear() if bcopy.data.shape_keys else None
sc.collection.objects.link(bcopy)
shards = G.fracture(bcopy, n=90)
bpy.data.objects.remove(bcopy)
SIMF = ROOT / "data" / "shards.npy"
SIM = G.simulate(shards, [tcol, stem], Vector((GX, GY, TZ + 0.14)), t_end=3.0, hz=240, speed=(0.25, 0.75))
np.save(SIMF, SIM)
bpy.data.objects.remove(tcol)
print("shards", len(shards), "rest on table", int(((np.abs(SIM[-1, :, 0]) < 0.9) & (SIM[-1, :, 1] > -0.45) & (SIM[-1, :, 1] < 0.55)).sum()), flush=True)
TS = np.array([plan.broken_time(tv_of(f)) for f in FR])
idx = np.clip(TS * 240, 0, SIM.shape[0] - 1.001)
i0 = np.floor(idx).astype(int)
w = (idx - i0)[:, None]
for j, o in enumerate(shards):
    o.rotation_mode = "QUATERNION"
    P = SIM[i0, j, :3] * (1 - w) + SIM[i0 + 1, j, :3] * w
    Qa, Qb = SIM[i0, j, 3:], SIM[i0 + 1, j, 3:]
    sgn = np.sign(np.sum(Qa * Qb, axis=1, keepdims=True))
    Qm = Qa * (1 - w) + Qb * sgn * w
    Qm /= np.linalg.norm(Qm, axis=1, keepdims=True)
    for k in range(3):
        bake(o, "location", k, P[:, k])
    for k in range(4):
        bake(o, "rotation_quaternion", k, Qm[:, k])
broken = [bool(t >= 0) for t in TS]
key_bool(bowl, "hide_render", broken)
for o in shards:
    key_bool(o, "hide_render", [not b for b in broken])
print("shards baked", flush=True)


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


GC = Vector((GX, GY, TZ + 0.12))          # グラスの中ほど
RIM = Vector((GX, GY, RIM_Z))


def cam_A(tv, u):
    e = smoother(u)
    tgt = vlerp(Vector((GX - 0.04, GY, TZ + 0.11)), Vector((GX - 0.05, GY, TZ + 0.11)), e)
    loc = orbit(lerp(-78, -86, e), lerp(10, 8, e), lerp(0.85, 0.7, e), tgt)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=50, focus=(GC - loc).length, fstop=4.0)


def cam_B(tv, u):
    e = smoother(u)
    tgt = vlerp(Vector((GX + 0.02, GY, TZ + 0.15)), Vector((GX + 0.0, GY, TZ + 0.14)), e)
    loc = orbit(lerp(-62, -72, e), lerp(14, 10, e), lerp(0.5, 0.46, e), tgt)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=50, focus=(RIM - loc).length, fstop=4.0)


def cam_C(tv, u):
    e = smoother(u)
    tgt = Vector((GX - 0.07, GY, TZ + 0.12))
    loc = orbit(lerp(-96, -90, e), lerp(6, 8, e), lerp(0.72, 0.68, e), tgt)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=50, focus=(GC - loc).length, fstop=4.5)


def cam_D(tv, u):
    # 上から、ふちが楕円にゆがむ様子 → だんだん寄る
    e = smoother(clamp(u / 0.6))
    tgt = vlerp(Vector((GX - 0.05, GY, TZ + 0.12)), RIM + Vector((0, 0, -0.03)), e)
    loc = orbit(lerp(-90, -80, e), lerp(10, 48, e), lerp(0.68, 0.42, e), tgt)
    return dict(loc=loc + handheld(tv, 0.0012), target=tgt, lens=50, focus=(RIM - loc).length, fstop=lerp(4.5, 5.6, e))


def cam_E(tv, u):
    tgt = Vector((GX, GY, TZ + 0.1))
    loc = orbit(-84, 14, 0.85, tgt)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=40, focus=(GC - loc).length, fstop=5.6)


def cam_F(tv, u):
    e = smooth(u)
    tgt = Vector((GX + 0.01, GY, TZ + 0.14))
    loc = orbit(lerp(-60, -52, e), lerp(5, 9, e), lerp(0.55, 0.6, e), tgt)
    return dict(loc=loc, target=tgt, lens=50, focus=(GC - loc).length, fstop=4.0)


def cam_G(tv, u):
    e = smooth(u)
    tgt = Vector((GX + 0.02, GY - 0.02, TZ + 0.05))
    loc = orbit(lerp(-130, -100, e), lerp(30, 24, e), lerp(0.95, 0.85, e), tgt)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=40, focus=(tgt - loc).length, fstop=5.6)


def cam_I(tv, u):
    e = smoother(u)
    tgt = Vector((GX, GY, TZ + 0.06))
    loc = orbit(lerp(-70, -95, e), lerp(18, 55, e), lerp(0.75, 1.15, e), tgt)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=40, focus=(tgt - loc).length, fstop=5.6)


CAMS = {"A_hook": cam_A, "B_tap": cam_B, "C_wrong": cam_C, "D_match": cam_D, "E_break": cam_E, "F_slow": cam_F,
        "G_why": cam_G, "H_use": cam_G, "I_end": cam_I}

for s in EDIT["shots"]:
    cd = bpy.data.cameras.new(f"Cam_{s['id']}")
    cd.sensor_fit = "AUTO"
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_blades = 7
    cd.clip_start = 0.01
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

# ---------------------------------------------------------------- 光: 後ろの縦長の光（グラスのふちを光らせる）と、上からのやわらかい光
for sx in (-1, 1):
    L = bpy.data.lights.new("StripBack", "AREA")
    L.shape = "RECTANGLE"
    L.size, L.size_y = 0.12, 1.0
    L.energy = 30.0
    L.color = (0.95, 0.97, 1.0)
    lo = bpy.data.objects.new("StripBack", L)
    lo.visible_camera = False
    lo.location = (GX + sx * 0.32, GY + 0.75, TZ + 0.35)
    lo.rotation_mode = "QUATERNION"
    lo.rotation_quaternion = (Vector((GX + sx * 0.05, GY, TZ + 0.12)) - lo.location).to_track_quat("-Z", "Y")
    sc.collection.objects.link(lo)
L = bpy.data.lights.new("TopSoft", "AREA")
L.shape = "RECTANGLE"
L.size, L.size_y = 0.8, 0.5
L.energy = 12.0
lo = bpy.data.objects.new("TopSoft", L)
lo.location = (GX, GY - 0.2, TZ + 0.9)
lo.rotation_euler = (math.radians(15), 0, 0)
lo.visible_camera = False
sc.collection.objects.link(lo)
