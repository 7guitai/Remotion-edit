# ---------------------------------------------------------------- 寸法（sim/fall.py と同じ）
S = plan.sim()
R_IN = S["TUBE_R_IN"]
R_OUT = R_IN + 0.006
DOOR_Z = S["DOOR_Z"]
PAD_Z = S["PAD_Z"]
RB = S["RB"]
FL = S["FEATHER_L"]
BASE_H = 0.06                 # 台座の高さ
TUBE_TOP = 1.70
CAP_H = 0.03
TUBES = {"air": -0.24, "vac": 0.24}   # 筒の中心の x
DOOR_R = R_IN - 0.006            # 扉（半円）の半径


def tv_of(f):
    return (f - 1) / FPS


FR = np.arange(1, NFR + 1)
SIMT = {k: [plan.sim_time(tv_of(f), k) for f in FR] for k in TUBES}
STATES = {k: [plan.state(t, k) for t in SIMT[k]] for k in TUBES}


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
    """owner.path[index] に毎フレームの値を書く（LINEAR）"""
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


def bevel_mod(o, w, seg=3):
    m = o.modifiers.new("bev", "BEVEL")
    m.width = w
    m.segments = seg
    m.limit_method = "ANGLE"
    return m


# ---------------------------------------------------------------- 材質
mat_chrome = metal_material("Chrome", (0.86, 0.86, 0.87), 0.08)
mat_alu = metal_material("Aluminum", (0.80, 0.80, 0.81), 0.28)
mat_black = paint_material("BlackAnodized", (0.02, 0.02, 0.022), 0.35)
mat_base = paint_material("StandBase", (0.035, 0.035, 0.04), 0.45)
mat_ball = metal_material("SteelBall", (0.88, 0.88, 0.89), 0.05)
mat_rubber = paint_material("Rubber", (0.012, 0.012, 0.013), 0.7)
mat_foam = paint_material("Foam", (0.05, 0.05, 0.055), 0.95)
mat_pump = paint_material("PumpBlue", (0.05, 0.16, 0.38), 0.32, coat=0.4)
mat_door = paint_material("DoorWhite", (0.80, 0.80, 0.79), 0.4)


def acrylic_material(name="Acrylic", strength=1.0):
    """薄いアクリルの板（厚み 6mm ではほとんど曲がらないので、屈折なしの「薄いガラス」）:
    透明 ＋ フレネルの映り込み。斜めから見る縁ほど映り込みが強く、ほんのり青みがかる。影は落とさない"""
    m, nd, ln = new_mat(name)
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    tr = nd.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.96, 0.985, 0.99, 1)
    gl = nd.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.015
    gl.inputs["Color"].default_value = (1, 1, 1, 1)
    fr = nd.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.49
    edge = nd.new("ShaderNodeLayerWeight")
    edge.inputs["Blend"].default_value = 0.08
    k = nd.new("ShaderNodeMath"); k.operation = "MAXIMUM"
    ln.new(fr.outputs[0], k.inputs[0])
    kk = nd.new("ShaderNodeMath"); kk.operation = "MULTIPLY"; kk.inputs[1].default_value = 0.12
    ln.new(edge.outputs["Facing"], kk.inputs[0])
    ln.new(kk.outputs[0], k.inputs[1])
    ks = nd.new("ShaderNodeMath"); ks.operation = "MULTIPLY"; ks.inputs[1].default_value = strength
    ln.new(k.outputs[0], ks.inputs[0])
    mx = nd.new("ShaderNodeMixShader")
    ln.new(ks.outputs[0], mx.inputs[0])
    ln.new(tr.outputs[0], mx.inputs[1])
    ln.new(gl.outputs[0], mx.inputs[2])
    lp_ = nd.new("ShaderNodeLightPath")
    tr2 = nd.new("ShaderNodeBsdfTransparent")
    mx2 = nd.new("ShaderNodeMixShader")
    ln.new(lp_.outputs["Is Shadow Ray"], mx2.inputs[0])
    ln.new(mx.outputs[0], mx2.inputs[1])
    ln.new(tr2.outputs[0], mx2.inputs[2])
    ln.new(mx2.outputs[0], out.inputs[0])
    return m


mat_acrylic = acrylic_material("Acrylic", 0.8)
mat_acrylic_in = acrylic_material("AcrylicInner", 0.2)   # 内側の面の映り込みは弱く（筒の中が白っぽくならないように）


# ---------------------------------------------------------------- 目盛りの黒い板（10cm ごとの線）
BOARD_Y = 0.36
BOARD_W, BOARD_H = 1.3, 2.0


def board_material():
    m, nd, ln = new_mat("Board")
    b = nd["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.75
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Object"], sep.inputs[0])

    def lines(axis, step, width):
        d = nd.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = step
        ln.new(sep.outputs[axis], d.inputs[0])
        a = nd.new("ShaderNodeMath"); a.operation = "ADD"; a.inputs[1].default_value = 0.5
        ln.new(d.outputs[0], a.inputs[0])
        fr = nd.new("ShaderNodeMath"); fr.operation = "FRACT"
        ln.new(a.outputs[0], fr.inputs[0])
        s = nd.new("ShaderNodeMath"); s.operation = "SUBTRACT"; s.inputs[1].default_value = 0.5
        ln.new(fr.outputs[0], s.inputs[0])
        ab = nd.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
        ln.new(s.outputs[0], ab.inputs[0])
        lt = nd.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = width / 2 / step
        ln.new(ab.outputs[0], lt.inputs[0])
        return lt.outputs[0]

    def mx(a, b_):
        n = nd.new("ShaderNodeMath"); n.operation = "MAXIMUM"
        ln.new(a, n.inputs[0]); ln.new(b_, n.inputs[1])
        return n.outputs[0]

    thin = mx(lines(0, 0.1, 0.0016), lines(2, 0.1, 0.0016))
    thick = mx(lines(0, 0.5, 0.004), lines(2, 0.5, 0.004))
    c1 = nd.new("ShaderNodeMix"); c1.data_type = "RGBA"
    c1.inputs["A"].default_value = (0.018, 0.02, 0.024, 1)
    c1.inputs["B"].default_value = (0.20, 0.21, 0.23, 1)
    ln.new(thin, c1.inputs["Factor"])
    c2 = nd.new("ShaderNodeMix"); c2.data_type = "RGBA"
    c2.inputs["B"].default_value = (0.45, 0.46, 0.48, 1)
    ln.new(c1.outputs["Result"], c2.inputs["A"])
    ln.new(thick, c2.inputs["Factor"])
    ln.new(c2.outputs["Result"], b.inputs["Base Color"])
    return m


bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
board = bpy.context.object
board.name = "Board"
bm = bmesh.new()
for v in [(-BOARD_W / 2, 0, 0), (BOARD_W / 2, 0, 0), (BOARD_W / 2, 0, BOARD_H), (-BOARD_W / 2, 0, BOARD_H)]:
    bm.verts.new(v)
bm.faces.new(bm.verts)
bm.to_mesh(board.data)
bm.free()
board.location = (0.0, BOARD_Y, 0.0)
sol = board.modifiers.new("thick", "SOLIDIFY")
sol.thickness = 0.012
sol.offset = 1.0
mat_set(board, board_material())
mat_frame = metal_material("BoardFrame", (0.78, 0.78, 0.8), 0.3)
for sx in (-1, 1):
    box("BoardEdge", (0.02, 0.03, BOARD_H + 0.02), (sx * (BOARD_W / 2 + 0.01), BOARD_Y + 0.006, BOARD_H / 2), mat_frame, bevel=0.002)
    box("BoardFoot", (0.05, 0.40, 0.03), (sx * (BOARD_W / 2 + 0.01), BOARD_Y + 0.02, 0.015), mat_frame, bevel=0.003)
box("BoardTop", (BOARD_W + 0.06, 0.03, 0.02), (0, BOARD_Y + 0.006, BOARD_H + 0.01), mat_frame, bevel=0.002)


# ---------------------------------------------------------------- 羽（長さ12cm）: 羽軸＋左右の羽弁、根元はふわふわ
def feather_material():
    m, nd, ln = new_mat("Feather")
    b = nd["Principled BSDF"]
    out = nd["Material Output"]
    b.inputs["Roughness"].default_value = 0.62
    b.inputs["Sheen Weight"].default_value = 0.7
    b.inputs["Sheen Roughness"].default_value = 0.4
    b.inputs["Subsurface Weight"].default_value = 0.25
    b.inputs["Subsurface Radius"].default_value = (0.002, 0.002, 0.002)
    uv = nd.new("ShaderNodeUVMap")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(uv.outputs[0], sep.inputs[0])
    u, v = sep.outputs[0], sep.outputs[1]          # u: 根元0→先1、v: 0〜1（0.5 が羽軸）

    def m_(op, a, bb=None, val=None):
        n = nd.new("ShaderNodeMath"); n.operation = op
        if isinstance(a, (int, float)):
            n.inputs[0].default_value = a
        else:
            ln.new(a, n.inputs[0])
        if bb is not None:
            if isinstance(bb, (int, float)):
                n.inputs[1].default_value = bb
            else:
                ln.new(bb, n.inputs[1])
        return n.outputs[0]

    av = m_("ABSOLUTE", m_("SUBTRACT", v, 0.5))
    av2 = m_("MULTIPLY", av, 2.0)                  # 羽軸からの距離 0〜1
    # 羽枝の筋: 羽軸から斜めに先へ向かう線
    s = m_("SUBTRACT", m_("MULTIPLY", u, 120.0), m_("MULTIPLY", av2, 35.0))
    wave = m_("MULTIPLY", m_("SINE", m_("MULTIPLY", s, 2 * math.pi)), 0.5)
    stripes = m_("ADD", wave, 0.5)
    # 縁のぎざぎざと、羽枝にそった裂け目
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 18.0
    nz.inputs["Detail"].default_value = 6.0
    ln.new(uv.outputs[0], nz.inputs["Vector"])
    split_nz = nd.new("ShaderNodeTexNoise")
    split_nz.inputs["Scale"].default_value = 6.0
    split_nz.inputs["Detail"].default_value = 2.0
    cc2 = nd.new("ShaderNodeCombineXYZ")
    ln.new(m_("MULTIPLY", s, 0.04), cc2.inputs[0])
    ln.new(cc2.outputs[0], split_nz.inputs["Vector"])
    edge = m_("SUBTRACT", 1.0, m_("MULTIPLY", nz.outputs["Fac"], 0.22))
    inside = m_("LESS_THAN", av2, edge)
    gap = m_("GREATER_THAN", split_nz.outputs["Fac"], 0.66)
    gapcut = m_("SUBTRACT", 1.0, m_("MULTIPLY", gap, m_("GREATER_THAN", av2, 0.35)))
    # 根元（u<0.3）はふわふわ: 透けて、まばら
    downy = m_("SUBTRACT", 1.0, m_("MULTIPLY", m_("SUBTRACT", 1.0, m_("MINIMUM", m_("DIVIDE", u, 0.3), 1.0)), 0.55))
    a_ = m_("MULTIPLY", m_("MULTIPLY", inside, gapcut), downy)
    a_ = m_("MULTIPLY", a_, m_("ADD", 0.72, m_("MULTIPLY", stripes, 0.28)))
    # 色: ほぼ白、羽軸の近くと筋で少し影
    col = nd.new("ShaderNodeMix"); col.data_type = "RGBA"
    col.inputs["A"].default_value = (0.70, 0.69, 0.66, 1)
    col.inputs["B"].default_value = (0.93, 0.93, 0.91, 1)
    ln.new(m_("ADD", m_("MULTIPLY", stripes, 0.5), 0.5), col.inputs["Factor"])
    ln.new(col.outputs["Result"], b.inputs["Base Color"])
    # 少し光を通す
    tl = nd.new("ShaderNodeBsdfTranslucent")
    tl.inputs["Color"].default_value = (0.9, 0.88, 0.82, 1)
    mix = nd.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 0.18
    tp = nd.new("ShaderNodeBsdfTransparent")
    mix2 = nd.new("ShaderNodeMixShader")
    ln.new(b.outputs[0], mix.inputs[1])
    ln.new(tl.outputs[0], mix.inputs[2])
    ln.new(a_, mix2.inputs[0])
    ln.new(tp.outputs[0], mix2.inputs[1])
    ln.new(mix.outputs[0], mix2.inputs[2])
    ln.new(mix2.outputs[0], out.inputs["Surface"])
    return m


mat_feather = feather_material()
mat_quill = paint_material("Quill", (0.85, 0.82, 0.74), 0.4)


def rachis_z(u):
    """羽軸のそり（先がわずかに下がる）"""
    return 0.0035 * math.sin(math.pi * u) - 0.004 * u * u


def make_feather(name):
    NU, NV = 90, 28
    me = bpy.data.meshes.new(name + "Vane")
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    grid = []
    for i in range(NU + 1):
        u = i / NU
        x = -FL / 2 + FL * u
        # 羽弁の幅（左が広い。根元 0.08 から始まり、先は丸く細まる）
        g = clamp((u - 0.06) / 0.94)
        shape = g ** 0.35 * max(0.0, 1 - g ** 3) ** 0.5
        wl, wr = 0.019 * shape * (1 - 0.25 * u), 0.013 * shape * (1 - 0.2 * u)
        row = []
        for j in range(NV + 1):
            vv = j / NV                         # 0: 右端, 1: 左端
            side = (vv - 0.5) * 2
            w = wl if side > 0 else wr
            y = side * w
            z = rachis_z(u) - 0.0035 * side * side * shape - 0.0012 * abs(side) * math.sin(6 * u)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)
    for i in range(NU):
        for j in range(NV):
            f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            for lp_, (a, b_) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                lp_[uvl].uv = (a / NU, b_ / NV)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    vane = bpy.data.objects.new(name, me)
    sc.collection.objects.link(vane)
    mat_set(vane, mat_feather)
    # 羽軸（根元は太く、先へ細く）
    cu = bpy.data.curves.new(name + "Rachis", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    n = 30
    sp.points.add(n - 1)
    for k in range(n):
        u = -0.04 + 1.02 * k / (n - 1)
        sp.points[k].co = (-FL / 2 + FL * u, 0, rachis_z(max(u, 0)) + 0.0003, 1)
        sp.points[k].radius = 0.0009 * (1 - 0.8 * clamp(u)) + 0.0001
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    rq = bpy.data.objects.new(name + "Rachis", cu)
    sc.collection.objects.link(rq)
    mat_set(rq, mat_quill)
    rq.parent = vane
    return vane


# ---------------------------------------------------------------- 筒（台座・パッド・アクリル・ふた・扉・玉・羽）
OBJ = {}
for key, X in TUBES.items():
    base = cyl(f"Base_{key}", 0.165, BASE_H, (X, 0, BASE_H / 2), mat=mat_base, verts=64)
    bevel_mod(base, 0.006)
    cyl(f"Flange_{key}", R_OUT + 0.018, 0.02, (X, 0, BASE_H + 0.01), mat=mat_alu, verts=64)
    pad = cyl(f"Pad_{key}", R_IN - 0.001, PAD_Z - BASE_H - 0.02, (X, 0, (PAD_Z + BASE_H + 0.02) / 2), mat=mat_foam, verts=64)
    bevel_mod(pad, 0.004)
    # アクリルの筒（中空）
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=R_OUT, depth=TUBE_TOP - BASE_H - 0.02, end_fill_type="NOTHING",
                                        location=(X, 0, (TUBE_TOP + BASE_H + 0.02) / 2))
    tube = bpy.context.object
    tube.name = f"Tube_{key}"
    tube.data.shade_smooth()
    mat_set(tube, mat_acrylic)
    # 内側の面（薄いガラスとして、外と内の2枚で映り込みを作る）
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=R_IN, depth=TUBE_TOP - BASE_H - 0.02, end_fill_type="NOTHING",
                                        location=(X, 0, (TUBE_TOP + BASE_H + 0.02) / 2))
    tin = bpy.context.object
    tin.name = f"TubeIn_{key}"
    tin.data.shade_smooth()
    mat_set(tin, mat_acrylic_in)
    cyl(f"TopFlange_{key}", R_OUT + 0.018, 0.02, (X, 0, TUBE_TOP - 0.01), mat=mat_alu, verts=64)
    cap = cyl(f"Cap_{key}", 0.15, CAP_H, (X, 0, TUBE_TOP + CAP_H / 2), mat=mat_alu, verts=64)
    bevel_mod(cap, 0.004)
    # ボルト
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        for zb in (BASE_H + 0.022, TUBE_TOP + CAP_H + 0.003):
            cyl(f"Bolt_{key}", 0.006, 0.008, (X + 0.135 * math.cos(a), 0.135 * math.sin(a), zb), mat=mat_chrome, verts=6)
    # 扉: 半円2枚。中央の軸（y 方向）にちょうつがい。原点を軸に置いて y 軸まわりに下へ開く
    cyl(f"HingePin_{key}", 0.003, 2 * 0.09, (X, 0, DOOR_Z - 0.004), (math.radians(90), 0, 0), mat_chrome, 16)
    for sy in (-1, 1):
        cyl(f"Hanger_{key}", 0.003, TUBE_TOP - DOOR_Z + 0.004, (X, sy * 0.088, (TUBE_TOP + DOOR_Z - 0.004) / 2), mat=mat_chrome, verts=16)
        box(f"HingeBlock_{key}", (0.012, 0.01, 0.014), (X, sy * 0.086, DOOR_Z - 0.004), mat_alu, bevel=0.002)
    doors = []
    for sx in (-1, 1):
        bm = bmesh.new()
        n = 40
        vs = []
        for k in range(n + 1):
            a_ = -math.pi / 2 + math.pi * k / n
            vs.append(bm.verts.new((sx * DOOR_R * math.cos(a_), DOOR_R * math.sin(a_) * 0.93, 0.0)))
        f_ = bm.faces.new(vs)
        if f_.normal.z < 0:
            f_.normal_flip()
        me = bpy.data.meshes.new("Door")
        bm.to_mesh(me)
        bm.free()
        d = bpy.data.objects.new(f"Door_{key}_{sx}", me)
        sc.collection.objects.link(d)
        so_ = d.modifiers.new("t", "SOLIDIFY")
        so_.thickness = 0.004
        so_.offset = -1.0
        mat_set(d, mat_black)
        d.location = (X, 0, DOOR_Z)
        d.rotation_mode = "XYZ"
        doors.append((sx, d))
    for sx, d in doors:
        # 右（sx=+1）は +θ、左は -θ で外側の縁が下がる
        bake(d, "rotation_euler", 1, [sx * plan.door_angle(t) for t in SIMT[key]])
    # 玉
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=RB, location=(X + S["BALL_XY"][0], S["BALL_XY"][1], DOOR_Z + RB))
    ball = bpy.context.object
    ball.name = f"Ball_{key}"
    ball.data.shade_smooth()
    mat_set(ball, mat_ball)
    bake(ball, "location", 2, [s[0] for s in STATES[key]])
    # 羽
    fe = make_feather(f"Feather_{key}")
    fe.rotation_mode = "QUATERNION"
    loc = np.array([s[1][:3] for s in STATES[key]])
    loc[:, 0] += X
    for i in range(3):
        bake(fe, "location", i, loc[:, i])
    qs = []
    for s in STATES[key]:
        _, yaw, al, tilt = s[1][2], s[1][3], s[1][4], s[1][5]
        qy = Quaternion((0, 0, 1), float(yaw))
        ax = Vector((-math.sin(al), math.cos(al), 0))
        qt = Quaternion(ax, float(tilt))
        q = qt @ qy
        qs.append(q)
    for k in range(1, len(qs)):
        if qs[k].dot(qs[k - 1]) < 0:
            qs[k].negate()
    for i in range(4):
        bake(fe, "rotation_quaternion", i, [q[i] for q in qs])
    OBJ[key] = dict(ball=ball, feather=fe, X=X)

# ---------------------------------------------------------------- 真空ポンプ・ホース・真空計（右の筒）
XV = TUBES["vac"]
PX, PY = 0.70, 0.10
pump = box("Pump", (0.30, 0.20, 0.20), (PX, PY, 0.13), mat_pump, bevel=0.018)
motor = cyl("PumpMotor", 0.075, 0.16, (PX + 0.20, PY, 0.11), (0, math.radians(90), 0), mat_alu, 48)
for k in range(10):
    cyl("Fin", 0.079, 0.004, (PX + 0.13 + k * 0.014, PY, 0.11), (0, math.radians(90), 0), mat_alu, 48)
box("PumpHandle", (0.16, 0.025, 0.02), (PX, PY, 0.255), mat_black, bevel=0.006)
for sx in (-1, 1):
    box("PumpHandlePost", (0.02, 0.025, 0.04), (PX + sx * 0.07, PY, 0.24), mat_black, bevel=0.004)
    for sy in (-1, 1):
        cyl("PumpFoot", 0.018, 0.03, (PX + sx * 0.11, PY + sy * 0.07, 0.015), mat=mat_rubber, verts=24)
# スイッチのランプ（ポンプが回っているあいだ緑に光る）
lamp_m, lnd, lln = new_mat("PumpLamp")
lb = lnd["Principled BSDF"]
lb.inputs["Base Color"].default_value = (0.05, 0.25, 0.08, 1)
lb.inputs["Emission Color"].default_value = (0.2, 1.0, 0.3, 1)
lb.inputs["Emission Strength"].default_value = 0.0
lamp = cyl("PumpLamp", 0.009, 0.01, (PX - 0.08, PY - 0.103, 0.17), (math.radians(90), 0, 0), lamp_m, 24)
box("PumpSwitch", (0.03, 0.012, 0.04), (PX - 0.03, PY - 0.103, 0.17), mat_black, bevel=0.003)
pon = [1.0 if EDIT["pump"]["start"] <= tv_of(f) else 0.0 for f in FR]
inp = lb.inputs["Emission Strength"]
for f in FR:
    if f == 1 or pon[f - 1] != pon[f - 2]:
        if f > 1:
            inp.default_value = pon[f - 2] * 6.0
            inp.keyframe_insert("default_value", frame=int(f) - 1)
        inp.default_value = pon[f - 1] * 6.0
        inp.keyframe_insert("default_value", frame=int(f))
# ポンプの振動（回っているあいだ、細かく揺れる）
vib = []
for f in FR:
    tv = tv_of(f)
    on = EDIT["pump"]["start"] <= tv
    vib.append(0.0006 * math.sin(2 * math.pi * 23.0 * tv + 1.3) if on else 0.0)
bake(pump, "location", 2, [0.13 + v for v in vib])
# 吸い口（台座の右）とホース
PORT = Vector((XV + 0.165, 0, 0.035))
cyl("Port", 0.010, 0.04, (PORT.x + 0.02, 0, PORT.z), (0, math.radians(90), 0), mat_chrome, 24)
OUTLET = Vector((PX - 0.15, PY, 0.10))
cyl("Outlet", 0.012, 0.03, (OUTLET.x - 0.012, PY, OUTLET.z), (0, math.radians(90), 0), mat_chrome, 24)
hc = bpy.data.curves.new("Hose", "CURVE")
hc.dimensions = "3D"
hs = hc.splines.new("BEZIER")
hs.bezier_points.add(2)
P = [Vector((PORT.x + 0.035, 0, PORT.z)), Vector((PORT.x + 0.10, -0.06, 0.012)), Vector((OUTLET.x - 0.03, PY, OUTLET.z))]
H = [Vector((0.04, 0, 0)), Vector((0.04, 0.05, 0)), Vector((0.04, 0, 0))]
for bp_, p, h in zip(hs.bezier_points, P, H):
    bp_.co = p
    bp_.handle_left = p - h
    bp_.handle_right = p + h
hc.bevel_depth = 0.011
hc.bevel_resolution = 4
hose = bpy.data.objects.new("Hose", hc)
sc.collection.objects.link(hose)
mat_set(hose, mat_rubber)

# 真空計（右の筒のふたの前）: 文字盤の画像を blend に埋め込む
GZ = TUBE_TOP + CAP_H + 0.075
GY = -0.06
cyl("GaugeStem", 0.008, 0.07, (XV, GY + 0.02, TUBE_TOP + CAP_H + 0.03), mat=mat_chrome, verts=16)
cyl("GaugeBody", 0.055, 0.03, (XV, GY + 0.015, GZ), (math.radians(90), 0, 0), mat_chrome, 64)
dial_img = bpy.data.images.load(str(ROOT / "data" / "dial.png"))
dial_img.pack()
dm, dnd, dln = new_mat("Dial")
db = dnd["Principled BSDF"]
dt = dnd.new("ShaderNodeTexImage")
dt.image = dial_img
dln.new(dt.outputs["Color"], db.inputs["Base Color"])
dln.new(dt.outputs["Alpha"], db.inputs["Alpha"])
db.inputs["Roughness"].default_value = 0.5
bpy.ops.mesh.primitive_plane_add(size=0.1, location=(XV, GY - 0.0005, GZ), rotation=(math.radians(90), 0, 0))
dial = bpy.context.object
dial.name = "Dial"
mat_set(dial, dm)
# 針（原点を文字盤の中心に置き、y 軸まわりに回す）
nm, nnd, nln = new_mat("Needle")
nnd["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.02, 0.02, 1)
needle = bpy.data.objects.new("Needle", None)
sc.collection.objects.link(needle)
needle.location = (XV, GY - 0.002, GZ)
nb = box("NeedleBar", (0.0025, 0.001, 0.040), (XV, GY - 0.002, GZ + 0.015), nm)
nb.parent = needle
nb.location = (0, 0, 0.015)
hub = cyl("NeedleHub", 0.004, 0.003, (0, 0, 0), (math.radians(90), 0, 0), mat_black, 16)
hub.parent = needle
hub.location = (0, -0.001, 0)


def needle_angle(tv):
    p = plan.pressure(tv)
    reading = (1013.0 - p) / 1013.0           # 0 〜 1（-0.1 MPa）
    return math.radians(-135 + 270 * reading)


needle.rotation_mode = "XYZ"
bake(needle, "rotation_euler", 1, [needle_angle(tv_of(f)) for f in FR])
# 真空計の前のガラス
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.05, depth=0.002, location=(XV, GY - 0.006, GZ), rotation=(math.radians(90), 0, 0))
gglass = bpy.context.object
gglass.name = "GaugeGlass"
mat_set(gglass, mat_acrylic)
# 左の筒のふたには、空気を通す穴あきのキャップ
cyl("Vent", 0.02, 0.02, (TUBES["air"], 0, TUBE_TOP + CAP_H + 0.01), mat=mat_black, verts=24)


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


XA = TUBES["air"]


def vac_ball_z(tv):
    return plan.state(plan.sim_time(tv, "vac"), "vac")[0]


def cam_A(tv, u):
    # 扉の上の玉と羽のアップ（空気なしの筒）から、2本の筒の全体へ引く
    e = smoother(clamp((u - 0.22) / 0.55))
    t0 = Vector((XV - 0.005, 0, DOOR_Z + 0.012))
    t1 = Vector((0.0, 0, 0.95))
    tgt = vlerp(t0, t1, e)
    l0 = orbit(-96 + 4 * u, 24, 0.62, t0)
    l1 = orbit(-93, 16, 2.35, t1)
    loc = vlerp(l0, l1, e)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=lerp(45, 35, e), focus=(tgt - loc).length, fstop=lerp(4.5, 6.3, e))


def cam_B(tv, u):
    # 空気ありの筒（全体）
    e = smooth(u)
    tgt = Vector((XA + 0.03, 0, 0.92))
    loc = orbit(lerp(-102, -98, e), 14, lerp(2.1, 2.0, e), tgt)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=35, focus=(Vector((XA, 0, 0.9)) - loc).length, fstop=5.6)


def cam_C(tv, u):
    # ポンプとホース → 上へ、真空計に寄る
    a = smoother(clamp((u - 0.42) / 0.5))
    t0 = Vector((0.46, 0, 0.42))
    t1 = Vector((XV, GY, GZ - 0.02))
    tgt = vlerp(t0, t1, a)
    loc = vlerp(orbit(-72, 14, 1.25, t0), orbit(-88, 6, 0.55, t1), a)
    lens = lerp(35, 50, a)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=lens, focus=(tgt - loc).length, fstop=lerp(5.6, 4.0, a))


def cam_D(tv, u):
    # 空気なしの筒（全体）
    e = smooth(u)
    tgt = Vector((XV - 0.02, 0, 0.92))
    loc = orbit(lerp(-84, -87, e), 14, lerp(2.1, 2.02, e), tgt)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=35, focus=(Vector((XV, 0, 0.9)) - loc).length, fstop=5.6)


def cam_E(tv, u):
    # スロー: 落ちていく玉と羽を追いかける
    z = clamp(vac_ball_z(tv), 0.30, 1.48)
    e = smoother(u)
    tgt = Vector((XV - 0.01, 0, z - 0.01))
    loc = orbit(lerp(-76, -98, e), lerp(18, 11, e), 0.78, tgt)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=40, focus=(Vector((XV, 0, z)) - loc).length, fstop=4.0)


def cam_F(tv, u):
    # 一時停止: 空中の玉と羽のまわりをゆっくり回る
    e = smoother(u)
    z = plan.state(EDIT["shots"][5]["sim"], "vac")[0]
    tgt = Vector((XV - 0.012, 0, z - 0.012))
    loc = orbit(lerp(-108, -72, e), lerp(16, 12, e), lerp(0.66, 0.6, e), tgt)
    return dict(loc=loc, target=tgt, lens=40, focus=(Vector((XV, 0, z)) - loc).length, fstop=4.0)


def cam_G(tv, u):
    # 最後: 2本を並べて
    e = smooth(u)
    tgt = Vector((0.0, 0, 0.93))
    loc = orbit(lerp(-90, -93, e), lerp(16, 15, e), lerp(2.3, 2.42, e), tgt)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=35, focus=(Vector((0, 0, 1.0)) - loc).length, fstop=6.3)


CAMS = {"A_hook": cam_A, "B_air": cam_B, "C_pump": cam_C, "D_vac": cam_D, "E_slow": cam_E, "F_why": cam_F, "G_both": cam_G}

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
