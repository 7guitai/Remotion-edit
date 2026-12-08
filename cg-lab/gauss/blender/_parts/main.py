# ---------------------------------------------------------------- 寸法（sim/gauss.py と同じ）
S = plan.sim()
D = S["D"]
R = S["R"]
OFF = S["OFFSET"]             # シミュレーションの x → 部屋の x
TY = -0.5                     # レールの y
TABLE_H = S["TABLE_H"]
RAIL_Z = S["RAIL_Z"]          # 溝の底（玉の下端）
NST = S["N_STAGE"]
NB = 1 + 2 * NST


def tv_of(f):
    return (f - 1) / FPS


def wx(x):
    return x + OFF


FR = np.arange(1, NFR + 1)
SIMT = [plan.sim_time(tv_of(f)) for f in FR]
STATES = [plan.state(t) for t in SIMT]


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
    fc = [f for f in fcurves_of(owner if isinstance(owner, bpy.types.Object) else owner.id_data)
          if f.data_path.endswith(path) and f.array_index == max(index, 0)][-1]
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(FR))
    co = np.empty(2 * len(FR), np.float32)
    co[0::2] = FR
    co[1::2] = values
    fc.keyframe_points.foreach_set("co", co)
    fc.keyframe_points.foreach_set("interpolation", [interp] * len(FR))
    fc.update()


def cyl(name, r, depth, loc, rot=(0, 0, 0), mat=None, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.shade_smooth()
    if mat:
        mat_set(o, mat)
    return o


# ---------------------------------------------------------------- 材質
mat_ball = metal_material("SteelBall", (0.88, 0.88, 0.89), 0.04)
mat_alu = metal_material("RailAluminum", (0.80, 0.80, 0.81), 0.22)
mat_magnet = paint_material("MagnetBlackEpoxy", (0.015, 0.015, 0.017), 0.38, coat=0.15)
mat_chrome = metal_material("Chrome", (0.86, 0.86, 0.87), 0.08)
mat_table = oak_material("TableWalnut", 1.2, 0.95, 0.42, hue=0.47, rough=(0.3, 0.5), rot=0.0)
mat_leg = paint_material("TableLeg", (0.05, 0.05, 0.055), 0.4)


def tape_material():
    """透明なテープ（磁石をレールに留める）"""
    m, nd, ln = new_mat("Tape")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.93, 0.85, 1)
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Alpha"].default_value = 0.35
    return m


mat_tape = tape_material()


def measure_material():
    """黄色のメジャー（1cm・10cm の目盛り、10cm ごとの数字の代わりに太い線）"""
    m, nd, ln = new_mat("MeasureTape")
    b = nd["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Coat Weight"].default_value = 0.5
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Object"], sep.inputs[0])

    def tick(step, width, ymin):
        d = nd.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = step
        ln.new(sep.outputs[0], d.inputs[0])
        fr = nd.new("ShaderNodeMath"); fr.operation = "FRACT"
        ln.new(d.outputs[0], fr.inputs[0])
        lt = nd.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = width / step
        ln.new(fr.outputs[0], lt.inputs[0])
        yy = nd.new("ShaderNodeMath"); yy.operation = "GREATER_THAN"; yy.inputs[1].default_value = ymin
        ln.new(sep.outputs[1], yy.inputs[0])
        mm = nd.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        ln.new(lt.outputs[0], mm.inputs[0]); ln.new(yy.outputs[0], mm.inputs[1])
        return mm.outputs[0]

    t1 = tick(0.01, 0.0012, 0.006)
    t10 = tick(0.1, 0.002, -0.01)
    t100 = tick(1.0, 0.006, -0.02)
    mx = nd.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    ln.new(t1, mx.inputs[0]); ln.new(t10, mx.inputs[1])
    mx2 = nd.new("ShaderNodeMath"); mx2.operation = "MAXIMUM"
    ln.new(mx.outputs[0], mx2.inputs[0]); ln.new(t100, mx2.inputs[1])
    col = nd.new("ShaderNodeMix"); col.data_type = "RGBA"
    col.inputs["A"].default_value = (0.85, 0.62, 0.02, 1)
    col.inputs["B"].default_value = (0.02, 0.02, 0.02, 1)
    ln.new(mx2.outputs[0], col.inputs["Factor"])
    ln.new(col.outputs["Result"], b.inputs["Base Color"])
    return m


# ---------------------------------------------------------------- 机（天板 1.9×0.7、黒い脚）
T_X0, T_X1 = -2.75, 0.0
T_Y0, T_Y1 = TY - 0.4, TY + 0.3
top = box("TableTop", (T_X1 - T_X0, T_Y1 - T_Y0, 0.035), ((T_X0 + T_X1) / 2, (T_Y0 + T_Y1) / 2, TABLE_H - 0.0175), mat_table, bevel=0.004)
for lx in (T_X0 + 0.06, T_X1 - 0.06):
    for ly in (T_Y0 + 0.06, T_Y1 - 0.06):
        box("TableLeg", (0.04, 0.04, TABLE_H - 0.035), (lx, ly, (TABLE_H - 0.035) / 2), mat_leg, bevel=0.003)
box("TableApron", (T_X1 - T_X0 - 0.12, 0.02, 0.08), ((T_X0 + T_X1) / 2, T_Y0 + 0.06, TABLE_H - 0.075), mat_leg, bevel=0.002)
box("TableApron", (T_X1 - T_X0 - 0.12, 0.02, 0.08), ((T_X0 + T_X1) / 2, T_Y1 - 0.06, TABLE_H - 0.075), mat_leg, bevel=0.002)

# ---------------------------------------------------------------- レール（アルミの溝）: 机の上 12mm の台＋両側の壁
GAP = D + 0.002               # 溝の幅
WALL_T, WALL_H = 0.004, 0.013
RX0 = wx(-0.02)                # スタートの坂の終わり
RX1 = 0.0                      # 机のはし
box("RailBase", (RX1 - RX0, GAP + 2 * WALL_T, RAIL_Z - TABLE_H), ((RX0 + RX1) / 2, TY, (TABLE_H + RAIL_Z) / 2), mat_alu, bevel=0.0006)
for sy in (-1, 1):
    box("RailWall", (RX1 - RX0, WALL_T, WALL_H), ((RX0 + RX1) / 2, TY + sy * (GAP + WALL_T) / 2, RAIL_Z + WALL_H / 2), mat_alu, bevel=0.0006)
# スタートの坂（短いレールを、はじめが 6.4mm 高くなるように木のくさびにのせる）
RL = plan.RAMP_L + 0.04
ramp = bpy.data.objects.new("Ramp", None)
sc.collection.objects.link(ramp)
ramp.location = (RX0, TY, RAIL_Z)
ramp.rotation_euler = (0, math.atan2(plan.RAMP_H, plan.RAMP_L), 0)
parts = [box("RampBase", (RL, GAP + 2 * WALL_T, 0.004), (-RL / 2, 0, -0.002), mat_alu, bevel=0.0005)]
for sy in (-1, 1):
    parts.append(box("RampWall", (RL, WALL_T, WALL_H), (-RL / 2, sy * (GAP + WALL_T) / 2, WALL_H / 2), mat_alu, bevel=0.0005))
for o in parts:
    o.parent = ramp
wedge_me = bpy.data.meshes.new("Wedge")
h0 = RAIL_Z - 0.004 - TABLE_H
h1 = h0 + plan.RAMP_H * RL / plan.RAMP_L
wv = [(0, -0.02, 0), (-RL, -0.02, 0), (-RL, 0.02, 0), (0, 0.02, 0), (0, -0.02, h0), (-RL, -0.02, h1), (-RL, 0.02, h1), (0, 0.02, h0)]
wedge_me.from_pydata(wv, [], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
wedge = bpy.data.objects.new("Wedge", wedge_me)
sc.collection.objects.link(wedge)
wedge.location = (RX0, TY, TABLE_H)
mat_set(wedge, paint_material("WedgeWood", (0.45, 0.28, 0.14), 0.6))

# ---------------------------------------------------------------- 磁石（黒い立方体。レールに接着してある）
for k in range(NST):
    face = S["STAGE_X0"] + k * S["PITCH"]
    cx = wx(face + D / 2)
    mg = box(f"Magnet{k}", (D, D * 0.98, D), (cx, TY, RAIL_Z + D / 2), mat_magnet, bevel=0.0006)

# ---------------------------------------------------------------- 玉（17個）
balls = []
x0 = STATES[0][0]
for i in range(NB):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=R, location=(wx(float(x0[i])), TY, float(STATES[0][1][i])))
    b = bpy.context.object
    b.name = f"Ball{i:02d}"
    b.data.shade_smooth()
    mat_set(b, mat_ball)
    xs = np.array([wx(float(s[0][i])) for s in STATES])
    zs = np.array([float(s[1][i]) for s in STATES])
    bake(b, "location", 0, xs)
    bake(b, "location", 2, zs)
    balls.append(b)

# ---------------------------------------------------------------- 床のメジャー（机のはしの真下から壁まで）
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
mt = bpy.context.object
mt.name = "MeasureTape"
bm = bmesh.new()
L_M = 3.4 - 0.02
for v in [(0, -0.0125, 0), (L_M, -0.0125, 0), (L_M, 0.0125, 0), (0, 0.0125, 0)]:
    bm.verts.new(v)
bm.faces.new(bm.verts)
bm.to_mesh(mt.data)
bm.free()
mt.location = (0.0, TY - 0.06, 0.0008)
sol = mt.modifiers.new("t", "SOLIDIFY")
sol.thickness = 0.0006
mat_set(mt, measure_material())
box("MeasureCase", (0.07, 0.07, 0.035), (-0.05, TY - 0.06, 0.0175), paint_material("MeasureCase", (0.75, 0.05, 0.03), 0.3), bevel=0.008)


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


BZ = RAIL_Z + R
S1 = wx(S["STAGE_X0"])          # 1段目の磁石の面


def ball_pos(tv):
    ts = plan.sim_time(tv)
    i, v, k = plan.active(ts)
    x, z = plan.state(ts)
    return Vector((wx(float(x[i])), TY, float(z[i])))


def cam_A(tv, u):
    # レールの後ろの低い位置から、ならんだ磁石の列を見通す → 少し上がって全体
    e = smoother(u)
    tgt = vlerp(Vector((wx(0.55), TY, BZ)), Vector((wx(1.3), TY, BZ)), e)
    loc = vlerp(Vector((wx(-0.36), TY - 0.13, BZ + 0.07)), Vector((wx(-0.65), TY - 0.22, BZ + 0.30)), e)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=lerp(30, 32, e), focus=(Vector((wx(0.3), TY, BZ)) - loc).length, fstop=lerp(4.0, 5.6, e))


def cam_B(tv, u):
    # 一気に: スタートの後ろ上から、レールと床の先（壁）まで
    e = smooth(u)
    tgt = Vector((0.9, TY, 0.35))
    loc = vlerp(Vector((wx(-0.75), TY - 0.35, 1.25)), Vector((wx(-0.85), TY - 0.38, 1.28)), e)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=24, focus=(Vector((0.0, TY, TABLE_H)) - loc).length, fstop=8.0)


def cam_C(tv, u):
    # 1段目の横から（少し前）。寄ってくる玉と、飛び出す玉
    e = smoother(u)
    tgt = vlerp(Vector((S1 + 0.01, TY, BZ)), Vector((S1 + 0.04, TY, BZ)), e)
    loc = orbit(lerp(-108, -96, e), lerp(24, 18, e), lerp(0.50, 0.44, e), tgt)
    return dict(loc=loc + handheld(tv, 0.0006), target=tgt, lens=50, focus=(tgt - loc).length, fstop=5.6)


def cam_D(tv, u):
    # 一時停止: 1段目のまわりをゆっくり回る
    e = smoother(u)
    tgt = Vector((S1 + 0.035, TY, BZ))
    loc = orbit(lerp(-122, -62, e), lerp(26, 18, e), 0.42, tgt)
    return dict(loc=loc, target=tgt, lens=50, focus=(tgt - loc).length, fstop=5.6)


def cam_E(tv, u):
    # 8段: 動いている玉を追いかける（なめらかに）
    p = ball_pos(tv)
    x = clamp(p.x, S1 - 0.05, 0.08)
    tgt = Vector((x + 0.08, TY, BZ))
    loc = tgt + Vector((-0.18, -0.50, 0.22))
    return dict(loc=loc + handheld(tv, 0.0006), target=tgt, lens=40, focus=(tgt - loc).length, fstop=6.3)


def cam_F(tv, u):
    # 飛ぶ玉: 横から、玉を追ってパン（床のメジャーも入る）
    p = ball_pos(tv)
    x = clamp(p.x, -0.1, 2.95)
    tgt = Vector((x * 0.95 + 0.06, TY, max(0.12, p.z * 0.8 + 0.05)))
    loc = Vector((x * 0.85 + 0.1, TY - 1.15, 0.42))
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=50, focus=(Vector((p.x, TY, p.z)) - loc).length, fstop=8.0)


def cam_G(tv, u):
    # 最後: B と同じ向きで、少しずつ引く
    e = smooth(u)
    tgt = Vector((0.9, TY, 0.35))
    loc = vlerp(Vector((wx(-0.8), TY - 0.4, 1.28)), Vector((wx(-1.0), TY - 0.5, 1.4)), e)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=24, focus=(Vector((0.0, TY, TABLE_H)) - loc).length, fstop=8.0)


CAMS = {"A_hook": cam_A, "B_run": cam_B, "C_slow": cam_C, "D_freeze": cam_D, "E_slow8": cam_E, "F_fly": cam_F, "G_end": cam_G}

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
