
# ---------------------------------------------------------------- テーブル（オークの天板）
TW, TD, TT = 1.7, 1.0, 0.04
mat_table = oak_material("TableOak", 1.4, 0.8, 0.85, hue=0.5, rough=(0.2, 0.45), rot=0.0, fine=1200.0)
box("TableTop", (TW, TD, TT), (0, 0, TABLE_Z - TT / 2), mat_table, bevel=0.006, segs=3)
box("TableApron", (TW - 0.1, TD - 0.1, 0.08), (0, 0, TABLE_Z - TT - 0.04), mat_table, bevel=0.003)
for lx in (-TW / 2 + 0.08, TW / 2 - 0.08):
    for ly in (-TD / 2 + 0.08, TD / 2 - 0.08):
        box("TableLeg", (0.065, 0.065, TABLE_Z - TT), (lx, ly, (TABLE_Z - TT) / 2), mat_table, bevel=0.004)

# ---------------------------------------------------------------- 寸法（sim/board.py と同じ）
S = plan.sim()
R, P, RP, HB = S["R"], S["P"], S["RP"], S["HB"]
YW = S["YW"]
NECK, Z_NECK, FUN_H, HOP_W, HOP_H = S["NECK"], S["Z_NECK"], S["FUN_H"], S["HOP_W"], S["HOP_H"]
BZ = plan.BZ
WALL_X = S["NBIN"] / 2 * P
Z_TOP = Z_NECK + FUN_H + HOP_H + 0.012
FR = 0.022                     # 枠の幅
GL = 0.003                     # ガラスの厚み
BK = 0.008                     # 背板の厚み


def W(x, z, y=0.0):
    """シミュレーション座標 → ワールド座標"""
    return (x, y, BZ + z)


def walnut():
    return oak_material("Walnut", 0.8, 0.85, 0.42, hue=0.47, rough=(0.25, 0.45), rot=90.0, fine=1600.0)


mat_wal = walnut()
mat_back = paint_material("BackWhite", (0.86, 0.85, 0.82), 0.5)
mat_brass = metal_material("Brass", (0.86, 0.64, 0.33), 0.2)
mat_steel = metal_material("ChromeSteel", (0.85, 0.85, 0.86), 0.06)
mat_alu = metal_material("Divider", (0.78, 0.78, 0.8), 0.25)
mat_red = paint_material("RedBall", (0.75, 0.02, 0.02), 0.12, coat=1.0)


def glass_material():
    m, nd, ln = new_mat("Glass")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.97, 0.99, 0.98, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.0
    b.inputs["IOR"].default_value = 1.49
    return m


mat_glass = glass_material()

# 背板（白い塗装）と目盛り（ビンの番号の代わりに細い線）
box("BackPanel", (2 * WALL_X + 2 * FR, BK, Z_TOP + 0.02), (0, YW + BK / 2, BZ + Z_TOP / 2), mat_back)
# 枠（左右・上・下）: 背板からガラスの前まで
DEPTH = 2 * YW + BK + GL + 0.004
YC = (YW + BK - (-YW - GL - 0.004)) / 2 + (-YW - GL - 0.004)
for s in (-1, 1):
    box("FrameSide", (FR, DEPTH, Z_TOP + 0.04), (s * (WALL_X + FR / 2), YC, BZ + Z_TOP / 2 - 0.0), mat_wal, bevel=0.002)
box("FrameTop", (2 * WALL_X + 2 * FR, DEPTH, FR), (0, YC, BZ + Z_TOP + FR / 2 - 0.0), mat_wal, bevel=0.002)
box("FrameBottom", (2 * WALL_X + 2 * FR, DEPTH, 0.012), (0, YC, BZ - 0.006), mat_wal, bevel=0.002)
# 台座（テーブルに置く足）
box("Base", (2 * WALL_X + 2 * FR + 0.08, 0.16, BASE_H := plan.BASE_H - 0.012), (0, YC + 0.01, TABLE_Z + (plan.BASE_H - 0.012) / 2), mat_wal, bevel=0.003)
# 前のガラス（枠の内側）
glass = box("Glass", (2 * WALL_X, GL, Z_TOP), (0, -YW - GL / 2, BZ + Z_TOP / 2), mat_glass)
glass.visible_shadow = False       # ガラスの影で中が暗くならないように
# ガラスを押さえる細い縁
for s in (-1, 1):
    box("GlassStop", (0.006, 0.004, Z_TOP), (s * (WALL_X - 0.003), -YW - GL - 0.002, BZ + Z_TOP / 2), mat_wal, bevel=0.001)

# くぎ（真ちゅう）
bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=RP, depth=2 * YW, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
_p = bpy.context.object
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
ME_PEG = _p.data
ME_PEG.shade_smooth()
ME_PEG.materials.append(mat_brass)
bpy.data.objects.remove(_p)
for x, z in S["pegs"]:
    o = bpy.data.objects.new("Peg", ME_PEG)
    sc.collection.objects.link(o)
    o.location = W(x, z)

# ビンの仕切り
for k in range(-10, 10):
    box("Divider", (0.0012, 2 * YW, HB), W((k + 0.5) * P, HB / 2), mat_alu, bevel=0.0003)

# じょうご（斜めの板と、その外側を埋める木）
x1, z1 = HOP_W / 2, Z_NECK + FUN_H
for s in (-1, 1):
    pts = [(s * NECK, Z_NECK), (s * x1, z1), (s * x1, Z_NECK - 0.012), (s * (NECK + 0.0), Z_NECK - 0.012)]
    bm = bmesh.new()
    fr = [bm.verts.new((x, -YW, BZ + z)) for x, z in pts]
    bk = [bm.verts.new((x, YW, BZ + z)) for x, z in pts]
    bm.faces.new(fr)
    bm.faces.new(list(reversed(bk)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new([fr[i], bk[i], bk[j], fr[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Funnel")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Funnel", me)
    sc.collection.objects.link(o)
    me.materials.append(mat_wal)

# ゲート（首の上の真ちゅうの板。開けるときは右へ引く）
gate = box("Gate", (0.024, 2 * YW - 0.0006, 0.0016), W(0.0, Z_NECK + 0.001), mat_brass, bevel=0.0003)
GATE_F = S["gate_open"] * FPS + 1
gx0 = gate.location.x
for f, dx in ((GATE_F - 1, 0.0), (GATE_F + 3, 0.03)):
    gate.location.x = gx0 + dx
    gate.keyframe_insert("location", index=0, frame=f)

# かき混ぜ棒（首の上で左右に小さくゆれる細い真ちゅうの棒。ゲートを開けると動き出す）
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=plan.STIR_R, depth=2 * YW + 0.004, location=W(0, Z_NECK + plan.STIR_Z),
                                    rotation=(math.radians(90), 0, 0))
stir = bpy.context.object
stir.name = "Stirrer"
stir.data.shade_smooth()
mat_set(stir, mat_brass)
for f in range(int(S["gate_open"] * FPS), NFR + 1, 1):
    stir.location.x = plan.stir_x((f - 1) / FPS)
    stir.keyframe_insert("location", index=0, frame=f)

# ---------------------------------------------------------------- 玉（鉄 700 個・赤 3 個）: 毎フレームの位置を F カーブに直接書く
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=R, location=(0, 0, 0))
_b = bpy.context.object
ME_BALL = _b.data
ME_BALL.shade_smooth()
bpy.data.objects.remove(_b)
ME_RED = ME_BALL.copy()
ME_BALL.materials.append(mat_steel)
ME_RED.materials.append(mat_red)

POS = S["pos"]                 # [frames(120Hz), n, 3]
frames = np.arange(1, NFR + 1)
idx = np.minimum(np.round((frames - 1) / FPS * S["fps"]).astype(int), len(POS) - 1)
reds = set(S["reds"])
red_t = dict(zip(S["reds"], S["red_times"]))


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


for i in range(S["n"]):
    o = bpy.data.objects.new(f"Ball{i:03d}", ME_RED if i in reds else ME_BALL)
    sc.collection.objects.link(o)
    o.location = (0, 0, 0)
    o.keyframe_insert("location", frame=1)
    fcs = sorted([fc for fc in fcurves_of(o) if fc.data_path == "location"], key=lambda fc: fc.array_index)
    p = POS[idx, i]
    for ax, fc in enumerate(fcs):
        v = p[:, ax] + (BZ if ax == 2 else 0.0)
        fc.keyframe_points.clear()
        fc.keyframe_points.add(len(frames))
        co = np.empty(2 * len(frames), np.float32)
        co[0::2] = frames
        co[1::2] = v
        fc.keyframe_points.foreach_set("co", co)
        fc.keyframe_points.foreach_set("interpolation", [1] * len(frames))   # LINEAR
        fc.update()
    if i in reds:
        # 落とすまでは隠す
        f_drop = int(red_t[i] * FPS) + 1
        for f, h in ((1, True), (f_drop - 1, True), (f_drop, False)):
            o.hide_render = h
            o.keyframe_insert("hide_render", frame=f)
    if i % 100 == 0:
        print("balls", i, flush=True)

# ---------------------------------------------------------------- 釣り鐘の曲線（ガラスの手前に赤い光の線を、左から右へ描く）
MU, SIG, AMP, _tops = plan.bell()
T_DRAW0, T_DRAW1 = EDIT["curve"]["from"], EDIT["curve"]["to"]


def curve_group():
    ng = bpy.data.node_groups.new("BellReveal", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N_, L_ = ng.nodes, ng.links
    gi, go = N_.new("NodeGroupInput"), N_.new("NodeGroupOutput")
    st = N_.new("GeometryNodeInputSceneTime")
    ta = N_.new("GeometryNodeInputNamedAttribute")
    ta.data_type = "FLOAT"
    ta.inputs["Name"].default_value = "t"
    gt = N_.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    L_.new(ta.outputs["Attribute"], gt.inputs[0])
    L_.new(st.outputs["Seconds"], gt.inputs[1])
    dele = N_.new("GeometryNodeDeleteGeometry")
    dele.domain = "POINT"
    L_.new(gi.outputs["Geometry"], dele.inputs["Geometry"])
    L_.new(gt.outputs["Value"], dele.inputs["Selection"])
    m2c = N_.new("GeometryNodeMeshToCurve")
    L_.new(dele.outputs["Geometry"], m2c.inputs["Mesh"])
    prof = N_.new("GeometryNodeCurvePrimitiveCircle")
    prof.mode = "RADIUS"
    prof.inputs["Resolution"].default_value = 8
    prof.inputs["Radius"].default_value = 0.0011
    c2m = N_.new("GeometryNodeCurveToMesh")
    L_.new(m2c.outputs["Curve"], c2m.inputs["Curve"])
    L_.new(prof.outputs["Curve"], c2m.inputs["Profile Curve"])
    smat = N_.new("GeometryNodeSetMaterial")
    smat.name = "SetMat"
    L_.new(c2m.outputs["Mesh"], smat.inputs["Geometry"])
    L_.new(smat.outputs["Geometry"], go.inputs["Geometry"])
    return ng


def glow_material(name, col, strength):
    m, nd, ln = new_mat(name)
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    em = nd.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = strength
    ln.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


NPT = 400
xs_c = np.linspace(-WALL_X + 0.004, WALL_X - 0.004, NPT)
hs_c = AMP * np.exp(-(xs_c - MU) ** 2 / (2 * SIG ** 2)) + 0.004
me = bpy.data.meshes.new("BellPts")
me.from_pydata([W(float(x), float(h), -YW - GL - 0.004) for x, h in zip(xs_c, hs_c)], [(i, i + 1) for i in range(NPT - 1)], [])
at = me.attributes.new("t", "FLOAT", "POINT")
at.data.foreach_set("value", [T_DRAW0 + (T_DRAW1 - T_DRAW0) * i / (NPT - 1) + 1 / FPS for i in range(NPT)])
me.update()
bell_o = bpy.data.objects.new("Bell", me)
sc.collection.objects.link(bell_o)
gm = glow_material("BellGlow", (1.0, 0.12, 0.05), 9.0)
mod = bell_o.modifiers.new("reveal", "NODES")
mod.node_group = curve_group()
mod.node_group.nodes["SetMat"].inputs["Material"].default_value = gm
me.materials.append(gm)
bell_o.visible_shadow = False


def tv_of(f):
    return (f - 1) / FPS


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


def V3(x, z, y=0.0):
    return Vector(W(x, z, y))


ZPEG = (S["Z_FIRST"] + S["Z_LAST"]) / 2
ZMID = Z_TOP / 2


def cam_A(tv, u):
    # 正面やや下から全体へゆっくり寄る（玉がたまったじょうご）
    e = smooth(u)
    loc = vlerp(V3(-0.10, ZMID + 0.02, -1.05), V3(-0.07, ZMID + 0.04, -0.92), e)
    tgt = V3(0.0, ZMID + 0.06)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=42, focus=(tgt - loc).length, fstop=5.6)


def cam_B(tv, u):
    # くぎの段に寄る（赤い玉が1個ずつ落ちる）
    e = smooth(u)
    loc = vlerp(V3(0.05, ZPEG - 0.02, -0.52), V3(0.03, ZPEG - 0.05, -0.50), e)
    tgt = vlerp(V3(0.0, ZPEG - 0.03), V3(0.0, ZPEG - 0.07), e)
    return dict(loc=loc + handheld(tv, 0.0008), target=tgt, lens=50, focus=(V3(0, ZPEG) - loc).length - YW, fstop=4.0)


def cam_C(tv, u):
    # じょうごの首（ゲートが開いて流れ出す）を斜め上から
    e = smooth(u)
    loc = vlerp(V3(-0.14, Z_NECK + 0.16, -0.42), V3(-0.10, Z_NECK + 0.10, -0.38), e)
    tgt = V3(0.0, Z_NECK - 0.03)
    return dict(loc=loc + handheld(tv, 0.0008), target=tgt, lens=50, focus=(V3(0, Z_NECK) - loc).length, fstop=4.0)


def cam_D(tv, u):
    # 右斜め前から、くぎの段とビンの上を
    e = smoother(u)
    loc = vlerp(V3(0.42, HB + 0.02, -0.72), V3(0.30, HB - 0.02, -0.80), e)
    tgt = V3(0.0, HB + 0.02)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=40, focus=(V3(0, HB) - loc).length, fstop=5.0)


def cam_E(tv, u):
    # ビンの低い位置から、山が積み上がるのを
    e = smooth(u)
    loc = vlerp(V3(-0.30, 0.05, -0.62), V3(-0.22, 0.08, -0.58), e)
    tgt = V3(0.0, 0.12)
    return dict(loc=loc + handheld(tv, 0.0012), target=tgt, lens=34, focus=(V3(0, 0.1) - loc).length, fstop=4.5)


def cam_F(tv, u):
    # 正面の引き（流れが終わり、曲線が描かれる）
    e = smoother(u)
    loc = vlerp(V3(0.06, ZMID - 0.08, -1.45), V3(0.0, ZMID - 0.12, -1.30), e)
    tgt = V3(0.0, ZMID - 0.10)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=40, focus=(tgt - loc).length, fstop=6.3)


def cam_G(tv, u):
    # ビンの山に沿って横に流れる
    e = smoother(u)
    loc = vlerp(V3(-0.12, 0.10, -0.40), V3(0.12, 0.10, -0.40), e)
    tgt = vlerp(V3(-0.04, 0.10), V3(0.04, 0.10), e)
    return dict(loc=loc + handheld(tv, 0.0008), target=tgt, lens=36, focus=(V3(0, 0.1) - loc).length, fstop=4.0)


def cam_H(tv, u):
    # 引いて終わる
    e = smoother(u)
    loc = vlerp(V3(0.0, ZMID - 0.10, -1.40), V3(0.20, ZMID + 0.05, -2.40), e)
    tgt = V3(0.0, ZMID - 0.08)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=lerp(40, 36, e), focus=(tgt - loc).length, fstop=7.1)


CAMS = {"A_hook": cam_A, "B_red": cam_B, "C_open": cam_C, "D_side": cam_D, "E_bins": cam_E,
        "F_front": cam_F, "G_pan": cam_G, "H_end": cam_H}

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

