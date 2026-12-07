# ---------------------------------------------------------------- 寸法（m）
CM = 0.01
T = 0.74                      # テーブルの天板の高さ
Y0 = 1.50                     # 人形とスプーンが並ぶ線（y）
CROCK = Vector((0.86, Y0, T)) # カトラリー立ての中心（底）
LEAN = math.radians(21.0)     # スプーンの傾き（上が人形から遠ざかる向き）
RX, RZ = 4.6 * CM, 6.2 * CM   # スプーンのくぼみの曲率半径（横・縦）


def tv_of(f):
    return (f - 1) / FPS


FR = np.arange(1, NFR + 1)


def fcurves_of(obj, data_path=None):
    ad = obj.animation_data
    if ad is None or ad.action is None:
        return []
    act = ad.action
    try:
        fcs = list(act.fcurves)
    except Exception:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(act, ad.action_slot)
        fcs = list(cb.fcurves) if cb else []
    return [fc for fc in fcs if data_path is None or fc.data_path == data_path]


def link_new(name, me):
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    return o


def add_mod(o, kind, **kw):
    m = o.modifiers.new(kind.lower(), kind)
    for k, v in kw.items():
        setattr(m, k, v)
    return m


def lathe(name, prof, steps=96, mat=None, subdiv=2):
    """(r, z) の折れ線を z 軸まわりに回して面にする"""
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=steps, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    o = link_new(name, me)
    if subdiv:
        add_mod(o, "SUBSURF", levels=subdiv, render_levels=subdiv)
    if mat:
        mat_set(o, mat)
    return o


# ---------------------------------------------------------------- テーブル
mat_table = oak_material("TableWood", 1.1, 0.95, 0.62, 0.49, (0.22, 0.42), 0.0, 1400.0)
TB_C = Vector((0.62, 1.56))
box("TableTop", (1.5, 0.82, 0.035), (TB_C.x, TB_C.y, T - 0.0175), mat_table, bevel=0.004, segs=3)
for sx in (-1, 1):
    for sy in (-1, 1):
        box("TableLeg", (0.05, 0.05, T - 0.035), (TB_C.x + sx * 0.68, TB_C.y + sy * 0.34, (T - 0.035) / 2), mat_table, bevel=0.003)
box("TableApron", (1.3, 0.025, 0.08), (TB_C.x, TB_C.y - 0.37, T - 0.075), mat_table, bevel=0.002)
box("TableApron", (1.3, 0.025, 0.08), (TB_C.x, TB_C.y + 0.37, T - 0.075), mat_table, bevel=0.002)

# ---------------------------------------------------------------- スプーン（ステンレス）
def q_of(z):
    """くぼみの中心線の高さ（z: くぼみの中心からの縦の位置、cm）。首から柄へなめらかに続く"""
    if z >= -3.1:
        return z * z / (2 * RZ / CM)
    q0 = 3.1 * 3.1 / (2 * RZ / CM)
    return q0 + (-0.12) * (z + 3.1) + (-0.38) * 0.8 * (math.exp((z + 3.1) / 0.8) - 1)


def bowl_field(x, z):
    a, b = 2.1, 3.1
    f1 = (math.sqrt((x / a) ** 2 + (z / b) ** 2) - 1) * 2.1
    an, bn, cn = 0.5, 2.2, -4.0
    f2 = (math.sqrt((x / an) ** 2 + ((z - cn) / bn) ** 2) - 1) * 0.9
    k = 0.18
    return -k * math.log(math.exp(-f1 / k) + math.exp(-f2 / k))


def outline(th):
    c, s = math.cos(th), math.sin(th)
    r = 0.0
    while bowl_field(r * c, r * s) < 0 and r < 9:
        r += 0.02
    lo, hi = r - 0.02, r
    for _ in range(30):
        m = (lo + hi) / 2
        if bowl_field(m * c, m * s) < 0:
            lo = m
        else:
            hi = m
    return lo


def spoon_mesh():
    bm = bmesh.new()
    NS, NRG = 224, 44
    rho = [outline(2 * math.pi * j / NS - math.pi / 2) for j in range(NS)]
    def P(x, z):
        return Vector((x * CM, (x * x / (2 * RX / CM) * min(1, max(0, (z + 5.0) / 1.6)) + q_of(z)) * CM, z * CM))
    cen = bm.verts.new(P(0, 0))
    rings = []
    for i in range(1, NRG + 1):
        s = math.sin(math.pi / 2 * i / NRG) ** 0.9
        ring = []
        for j in range(NS):
            th = 2 * math.pi * j / NS - math.pi / 2
            ring.append(bm.verts.new(P(s * rho[j] * math.cos(th), s * rho[j] * math.sin(th))))
        rings.append(ring)
    for j in range(NS):
        bm.faces.new((cen, rings[0][j], rings[0][(j + 1) % NS]))
    for i in range(NRG - 1):
        for j in range(NS):
            a, b = rings[i][j], rings[i][(j + 1) % NS]
            c, d = rings[i + 1][(j + 1) % NS], rings[i + 1][j]
            bm.faces.new((a, d, c, b))
    bm.normal_update()
    # くぼみ側（+y）を表にする
    if cen.link_faces[0].normal.y < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new("SpoonBowl")
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    bowl = link_new("SpoonBowl", me)
    add_mod(bowl, "SOLIDIFY", thickness=0.12 * CM, offset=-1.0, use_even_offset=True)
    add_mod(bowl, "SUBSURF", levels=2, render_levels=2)

    # 柄: 中心線は q_of をそのまま続ける
    bm = bmesh.new()
    NZ, NXH = 140, 14
    z0, z1 = -5.0, -16.5
    grid = []
    for i in range(NZ + 1):
        z = z0 + (z1 - z0) * i / NZ
        t = (z0 - z) / (z0 - z1)
        u = clamp(t / 0.8)
        w = 0.40 + 0.44 * (u * u * (3 - 2 * u))
        we = 0.9
        if z < z1 + we:
            w *= math.sqrt(max(0.0, 1 - ((z1 + we - z) / we) ** 2)) * 0.995 + 0.005
        row = []
        for k in range(NXH + 1):
            xs = -1 + 2 * k / NXH
            x = xs * w
            y = q_of(z) - 0.02 + 0.10 * xs * xs
            row.append(bm.verts.new((x * CM, y * CM, z * CM)))
        grid.append(row)
    for i in range(NZ):
        for k in range(NXH):
            bm.faces.new((grid[i][k], grid[i][k + 1], grid[i + 1][k + 1], grid[i + 1][k]))
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    if bm.faces[0].normal.y < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new("SpoonHandle")
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    hd = link_new("SpoonHandle", me)
    add_mod(hd, "SOLIDIFY", thickness=0.2 * CM, offset=-1.0, use_even_offset=True)
    add_mod(hd, "SUBSURF", levels=2, render_levels=2)
    # モディファイアを適用して1つにまとめる
    dg = bpy.context.evaluated_depsgraph_get()
    meshes = []
    for o in (bowl, hd):
        meshes.append(bpy.data.meshes.new_from_object(o.evaluated_get(dg)))
    bm = bmesh.new()
    for m in meshes:
        bm.from_mesh(m)
    for o in (bowl, hd):
        bpy.data.objects.remove(o)
    # 回転軸: 柄の先と、くぼみの厚みの中ほどを結ぶ線 → ローカル z 軸に合わせる
    tip = Vector((0, (q_of(-16.5) - 0.1) * CM, -16.5 * CM))
    mid = Vector((0, 0.45 * CM, 0))
    ax = (mid - tip).normalized()
    rot = ax.rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4()
    M0 = rot @ Matrix.Translation(-tip)
    bmesh.ops.transform(bm, matrix=M0, verts=bm.verts)
    me = bpy.data.meshes.new("Spoon")
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    o = link_new("Spoon", me)
    return o, M0


def steel_material():
    m, nd, ln = new_mat("Stainless")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.60, 0.595, 0.585, 1)
    b.inputs["Metallic"].default_value = 1.0
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 180.0
    nz.inputs["Detail"].default_value = 3.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    rm = nd.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.028
    rm.inputs["To Max"].default_value = 0.065
    ln.new(nz.outputs["Fac"], rm.inputs["Value"])
    ln.new(rm.outputs["Result"], b.inputs["Roughness"])
    return m


mat_steel = steel_material()
SPOON, SP_M0 = spoon_mesh()
mat_set(SPOON, mat_steel)
TIP_W = Vector((CROCK.x - 1.9 * CM, Y0, T + 0.8 * CM))
B_LOCAL = SP_M0 @ Vector((0, 0, 0))                         # くぼみの中心（鏡の面）
N_LOCAL = (SP_M0.to_3x3() @ Vector((0, 1, 0))).normalized()  # くぼみ側の向き


def spoon_matrix(spin_deg):
    return (Matrix.Translation(TIP_W) @ Matrix.Rotation(LEAN, 4, "Y") @ Matrix.Rotation(math.radians(90), 4, "Z")
            @ Matrix.Rotation(math.radians(spin_deg), 4, "Z"))


M_REST = spoon_matrix(0)
AXIS_PT = M_REST @ (SP_M0 @ Vector((0, 0.45 * CM, 0)))   # 回転軸の上の点（くぼみの中ほど）: 回しても動かない
B_W = M_REST @ B_LOCAL
N_W = (M_REST.to_3x3() @ N_LOCAL).normalized()
print("bowl center", tuple(round(v, 4) for v in B_W), "normal", tuple(round(v, 3) for v in N_W))

# ---------------------------------------------------------------- カトラリー立て（陶器）
def glaze_material():
    m, nd, ln = new_mat("Glaze")
    b = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Object"], sep.inputs["Vector"])
    # 斑点
    vo = nd.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 420.0
    ln.new(tc.outputs["Object"], vo.inputs["Vector"])
    sp = nd.new("ShaderNodeMapRange")
    sp.inputs["From Min"].default_value = 0.0
    sp.inputs["From Max"].default_value = 0.12
    sp.inputs["To Min"].default_value = 1.0
    sp.inputs["To Max"].default_value = 0.0
    ln.new(vo.outputs["Distance"], sp.inputs["Value"])
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 30.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    spm = nd.new("ShaderNodeMath")
    spm.operation = "MULTIPLY"
    ln.new(sp.outputs["Result"], spm.inputs[0])
    gt = nd.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.55
    ln.new(nz.outputs["Fac"], gt.inputs[0])
    ln.new(gt.outputs[0], spm.inputs[1])
    glaze = nd.new("ShaderNodeMix")
    glaze.data_type = "RGBA"
    glaze.inputs["A"].default_value = (0.58, 0.66, 0.60, 1)   # 青磁っぽい緑
    glaze.inputs["B"].default_value = (0.20, 0.16, 0.12, 1)
    ln.new(spm.outputs[0], glaze.inputs["Factor"])
    # 底のほうは素焼き
    foot = nd.new("ShaderNodeMapRange")
    foot.inputs["From Min"].default_value = 0.011
    foot.inputs["From Max"].default_value = 0.013
    ln.new(sep.outputs["Z"], foot.inputs["Value"])
    col = nd.new("ShaderNodeMix")
    col.data_type = "RGBA"
    col.inputs["A"].default_value = (0.42, 0.28, 0.18, 1)
    ln.new(glaze.outputs["Result"], col.inputs["B"])
    ln.new(foot.outputs["Result"], col.inputs["Factor"])
    ln.new(col.outputs["Result"], b.inputs["Base Color"])
    rr = nd.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.85
    rr.inputs["To Max"].default_value = 0.10
    ln.new(foot.outputs["Result"], rr.inputs["Value"])
    ln.new(rr.outputs["Result"], b.inputs["Roughness"])
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.0003
    nz2 = nd.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 60.0
    ln.new(tc.outputs["Object"], nz2.inputs["Vector"])
    ln.new(nz2.outputs["Fac"], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


crock = lathe("Crock", [(0, 0), (2.9 * CM, 0), (3.15 * CM, 0.15 * CM), (3.25 * CM, 0.6 * CM), (3.3 * CM, 6 * CM),
                        (3.35 * CM, 11.6 * CM), (3.3 * CM, 12.0 * CM), (3.05 * CM, 12.05 * CM), (2.78 * CM, 11.8 * CM),
                        (2.72 * CM, 6 * CM), (2.65 * CM, 1.0 * CM), (2.4 * CM, 0.8 * CM), (0, 0.8 * CM)],
             steps=96, mat=glaze_material())
crock.location = CROCK

# ---------------------------------------------------------------- 本（2冊重ね）
def book(name, size, loc, rot_z, cover_col, page_col=(0.86, 0.83, 0.75)):
    L, Wd, H = size
    t = 0.0022
    root = bpy.data.objects.new(name, None)
    sc.collection.objects.link(root)
    cm_ = paint_material(name + "Cover", cover_col, 0.55)
    pm = paint_material(name + "Pages", page_col, 0.8)
    parts = [
        box(name + "Bot", (L, Wd, t), (0, 0, t / 2), cm_, bevel=0.0008),
        box(name + "Top", (L, Wd, t), (0, 0, H - t / 2), cm_, bevel=0.0008),
        box(name + "Spine", (L, t * 1.6, H), (0, -Wd / 2 + t * 0.8, H / 2), cm_, bevel=0.0012),
        box(name + "Pages", (L - 0.006, Wd - 0.005, H - 2 * t), (0, 0.0005, H / 2), pm, bevel=0.0006),
    ]
    for p in parts:
        p.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, rot_z)
    return root


BOOK_X = B_W.x - 0.2045
book("Book1", (0.245, 0.172, 0.026), (BOOK_X, Y0 + 0.004, T), math.radians(-1.2), (0.36, 0.06, 0.05))
book("Book2", (0.225, 0.155, 0.024), (BOOK_X + 0.011, Y0 - 0.004, T + 0.026), math.radians(1.5), (0.07, 0.16, 0.12))
TB = T + 0.050                # 人形が立つ高さ

# ---------------------------------------------------------------- 人形（こけし風）
DOLL_PARTS = []


def wood_light(name):
    """明るいブナの木地"""
    return oak_material(name, 0.35, 0.55, 1.35, 0.5, (0.30, 0.45), 0.0, 2600.0)


def tex_mapped(nd, ln, img, mode):
    """オブジェクト座標から（球: 正距円筒 / 円筒）UV を作って画像を引く"""
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Object"], sep.inputs["Vector"])
    at = nd.new("ShaderNodeMath")
    at.operation = "ARCTAN2"
    ln.new(sep.outputs["Y"], at.inputs[0])
    ln.new(sep.outputs["X"], at.inputs[1])
    u = nd.new("ShaderNodeMath")
    u.operation = "MULTIPLY_ADD"
    u.inputs[1].default_value = 1 / (2 * math.pi)
    u.inputs[2].default_value = 0.5
    ln.new(at.outputs[0], u.inputs[0])
    if mode == "sphere":
        nv = nd.new("ShaderNodeVectorMath")
        nv.operation = "NORMALIZE"
        ln.new(tc.outputs["Object"], nv.inputs[0])
        s2 = nd.new("ShaderNodeSeparateXYZ")
        ln.new(nv.outputs[0], s2.inputs["Vector"])
        asn = nd.new("ShaderNodeMath")
        asn.operation = "ARCSINE"
        ln.new(s2.outputs["Z"], asn.inputs[0])
        v = nd.new("ShaderNodeMath")
        v.operation = "MULTIPLY_ADD"
        v.inputs[1].default_value = 1 / math.pi
        v.inputs[2].default_value = 0.5
        ln.new(asn.outputs[0], v.inputs[0])
    else:
        v = nd.new("ShaderNodeMath")
        v.operation = "MULTIPLY"
        v.inputs[1].default_value = 1 / 0.116
        ln.new(sep.outputs["Z"], v.inputs[0])
    cmb = nd.new("ShaderNodeCombineXYZ")
    ln.new(u.outputs[0], cmb.inputs["X"])
    ln.new(v.outputs[0], cmb.inputs["Y"])
    t = tex_node(nd, img)
    t.extension = "EXTEND"
    t.interpolation = "Cubic"
    ln.new(cmb.outputs[0], t.inputs["Vector"])
    return t


def head_material():
    m = wood_light("DollHead")
    nd, ln = m.node_tree.nodes, m.node_tree.links
    b = nd["Principled BSDF"]
    wood_col = b.inputs["Base Color"].links[0].from_socket
    t = tex_mapped(nd, ln, ASSET / "gen" / "face.png", "sphere")
    mx = nd.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    ln.new(t.outputs["Alpha"], mx.inputs["Factor"])
    ln.new(wood_col, mx.inputs["A"])
    ln.new(t.outputs["Color"], mx.inputs["B"])
    ln.new(mx.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Coat Weight"].default_value = 0.55
    b.inputs["Coat Roughness"].default_value = 0.12
    return m


def body_material():
    m, nd, ln = new_mat("DollBody")
    b = nd["Principled BSDF"]
    t = tex_mapped(nd, ln, ASSET / "gen" / "body.png", "cyl")
    ln.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.32
    b.inputs["Coat Weight"].default_value = 0.8
    b.inputs["Coat Roughness"].default_value = 0.07
    return m


def knit_material(name, col, fuzzy=False):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Sheen Weight"].default_value = 0.6
    b.inputs["Sheen Roughness"].default_value = 0.4
    tc = nd.new("ShaderNodeTexCoord")
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.0008
    if fuzzy:
        nz = nd.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 900.0
        nz.inputs["Detail"].default_value = 6.0
        ln.new(tc.outputs["Object"], nz.inputs["Vector"])
        ln.new(nz.outputs["Fac"], bump.inputs["Height"])
        bump.inputs["Strength"].default_value = 0.9
    else:
        # 縦のうね（ゴム編み）と、細かい編み目
        sep = nd.new("ShaderNodeSeparateXYZ")
        ln.new(tc.outputs["Object"], sep.inputs["Vector"])
        at = nd.new("ShaderNodeMath")
        at.operation = "ARCTAN2"
        ln.new(sep.outputs["Y"], at.inputs[0])
        ln.new(sep.outputs["X"], at.inputs[1])
        rib = nd.new("ShaderNodeMath")
        rib.operation = "SINE"
        mul = nd.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = 34.0
        ln.new(at.outputs[0], mul.inputs[0])
        ln.new(mul.outputs[0], rib.inputs[0])
        ab = nd.new("ShaderNodeMath")
        ab.operation = "ABSOLUTE"
        ln.new(rib.outputs[0], ab.inputs[0])
        wv = nd.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.bands_direction = "Z"
        wv.inputs["Scale"].default_value = 260.0
        ln.new(tc.outputs["Object"], wv.inputs["Vector"])
        add = nd.new("ShaderNodeMath")
        add.operation = "MULTIPLY_ADD"
        add.inputs[1].default_value = 0.25
        ln.new(wv.outputs["Fac"], add.inputs[0])
        ln.new(ab.outputs[0], add.inputs[2])
        ln.new(add.outputs[0], bump.inputs["Height"])
        bump.inputs["Strength"].default_value = 0.7
    ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


doll = bpy.data.objects.new("Doll", None)
sc.collection.objects.link(doll)
HEAD_C = Vector((0, 0, 14.7 * CM))
HEAD_R = 3.45 * CM
EYE_LOCAL = Vector((3.38 * CM, 0, 14.91 * CM))

body = lathe("DollBody", [(0, 0), (2.85 * CM, 0), (3.1 * CM, 0.25 * CM), (3.15 * CM, 0.8 * CM), (3.1 * CM, 3 * CM),
                          (2.95 * CM, 6 * CM), (2.7 * CM, 8.5 * CM), (2.35 * CM, 10.4 * CM), (1.9 * CM, 11.3 * CM),
                          (1.2 * CM, 11.7 * CM), (0, 11.75 * CM)], steps=96, mat=body_material())
body.parent = doll
DOLL_PARTS.append(body)

bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=HEAD_R, location=(0, 0, 0))
head = bpy.context.object
head.name = "DollHead"
head.data.shade_smooth()
add_mod(head, "SUBSURF", levels=1, render_levels=1)
mat_set(head, head_material())
head.parent = doll
head.location = HEAD_C
DOLL_PARTS.append(head)

# ニット帽: 頭よりひとまわり大きい球の上だけ（後ろへ少し傾ける）
CAP_TILT = math.radians(-14)
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=3.78 * CM)
bmesh.ops.scale(bm, vec=(1.0, 1.0, 1.06), verts=bm.verts)
res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0.9 * CM),
                             plane_no=(0, 0, 1), clear_inner=True)
me = bpy.data.meshes.new("Cap")
bm.to_mesh(me)
bm.free()
me.shade_smooth()
cap = link_new("Cap", me)
add_mod(cap, "SOLIDIFY", thickness=0.35 * CM, offset=-1.0)
add_mod(cap, "SUBSURF", levels=1, render_levels=1)
mat_cap = knit_material("CapKnit", (0.78, 0.42, 0.04))
mat_set(cap, mat_cap)
cap.parent = doll
cap.location = HEAD_C + Vector((-0.15 * CM, 0, 0.15 * CM))
cap.rotation_euler = (0, CAP_TILT, 0)
DOLL_PARTS.append(cap)
# 折り返し（ふち）
rr_ = 3.78 * CM * math.sqrt(1 - (0.9 / (3.78 * 1.06)) ** 2)
bpy.ops.mesh.primitive_torus_add(major_radius=rr_ + 0.05 * CM, minor_radius=0.62 * CM, major_segments=96, minor_segments=24)
brim = bpy.context.object
brim.name = "CapBrim"
brim.scale = (1, 1, 1.25)
brim.data.shade_smooth()
mat_set(brim, knit_material("CapBrimKnit", (0.70, 0.36, 0.03)))
brim.parent = cap
brim.location = (0, 0, 1.25 * CM)
DOLL_PARTS.append(brim)
# ぼんぼり
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.3 * CM)
pom = bpy.context.object
pom.name = "Pompom"
pom.data.shade_smooth()
tx = bpy.data.textures.new("PomNoise", "CLOUDS")
tx.noise_scale = 0.004
dm = pom.modifiers.new("disp", "DISPLACE")
dm.texture = tx
dm.strength = 0.0018
dm.mid_level = 0.5
mat_set(pom, knit_material("Pompom", (0.93, 0.89, 0.80), fuzzy=True))
pom.parent = cap
pom.location = (0, 0, 3.78 * 1.06 * CM + 0.75 * CM)
DOLL_PARTS.append(pom)

for p in DOLL_PARTS:
    p["doll"] = 1

# ---------------------------------------------------------------- 人形の動き: 目の位置 → 傾き・足もとの位置
DIR0 = Vector((-1, 0, 0))  # あとで決める


def eye_world(base_x, lean):
    e = Matrix.Rotation(lean, 3, "Y") @ EYE_LOCAL
    return Vector((base_x, Y0, TB)) + e


def pose_for_eye(E):
    """目を E に置くための足もとの x と前への傾き（ラジアン）"""
    ex, ez = EYE_LOCAL.x, EYE_LOCAL.z
    lo, hi = -0.2, 0.8
    target = E.z - TB
    for _ in range(60):
        a = (lo + hi) / 2
        z = -ex * math.sin(a) + ez * math.cos(a)
        if z > target:
            lo = a
        else:
            hi = a
    a = (lo + hi) / 2
    bx = E.x - (ex * math.cos(a) + ez * math.sin(a))
    return bx, a


# 最初の目の位置: 立ったまま、くぼみの中心から D0
D0 = EDIT["approach"]["keys"][0][1]
D1 = EDIT["approach"]["keys"][-1][1]
EZ0 = TB + EYE_LOCAL.z
dz = EZ0 - B_W.z
E_START = Vector((B_W.x - math.sqrt(D0 ** 2 - dz * dz), Y0, EZ0))
DIR0 = (E_START - B_W).normalized()


def eye_at(d):
    w = clamp((math.log(D0) - math.log(d)) / (math.log(D0) - math.log(0.03)))
    w = w * w * (3 - 2 * w)
    dirn = DIR0.lerp(N_W, w).normalized()
    return B_W + dirn * d


def tv_eye(tv):
    return eye_at(plan.eye_dist(tv))


# 人形とスプーンを毎フレーム
for f in FR:
    tv = tv_of(f)
    E = tv_eye(tv)
    bx, a = pose_for_eye(E)
    doll.location = (bx, Y0, TB)
    doll.rotation_euler = (0, a, 0)
    doll.keyframe_insert("location", frame=int(f))
    doll.keyframe_insert("rotation_euler", frame=int(f))
    SPOON.matrix_world = spoon_matrix(plan.spin(tv))
    SPOON.keyframe_insert("location", frame=int(f))
    SPOON.keyframe_insert("rotation_euler", frame=int(f))
bx0, a0 = pose_for_eye(E_START)
print("doll start base x", round(bx0, 4), "eye", tuple(round(v, 4) for v in E_START))
bx1, a1 = pose_for_eye(eye_at(D1))
print("doll near base x", round(bx1, 4), "lean", round(math.degrees(a1), 1), "book2 front", round(BOOK_X + 0.011 + 0.1125, 4), "crock front", round(CROCK.x - 0.0335, 4))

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


F_EFF = (RX + RZ) / 4          # くぼみの焦点距離（ふたつの曲率の平均の半分）


def pov_focus(d, spin_deg):
    """目線カットのピント: 鏡の像の位置まで"""
    f = F_EFF
    if d > 2.05 * f:
        cc = d - f * d / (d - f)
    elif d < 0.95 * f:
        cc = d + f * d / (f - d)
    else:
        cc = d
    cv = d + f * d / (d + f)
    w = 0.5 - 0.5 * math.cos(math.radians(spin_deg))
    return lerp(cc, cv, w)


def head_world(tv):
    E = tv_eye(tv)
    bx, a = pose_for_eye(E)
    return Vector((bx, Y0, TB)) + Matrix.Rotation(a, 3, "Y") @ HEAD_C


def cam_pov(tv, u):
    d = plan.eye_dist(tv)
    E = tv_eye(tv)
    # 近づくにつれて画角を広げる（目の前いっぱいのスプーン）
    w = clamp((math.log(D0) - math.log(d)) / (math.log(D0) - math.log(D1)))
    lens = math.exp(lerp(math.log(52), math.log(12), w ** 1.3))
    jitter = handheld(tv, 0.0012 * (d / D0) ** 0.5, 0.5)
    Bt = spoon_matrix(plan.spin(tv)) @ B_LOCAL
    return dict(loc=E + jitter, target=Bt + jitter * 0.3, lens=lens, focus=pov_focus(d, plan.spin(tv)), fstop=lerp(32, 16, w))


MID = (B_W + E_START) / 2


def cam_A(tv, u):
    # 人形の顔を斜め前から → 引きながら回り込んで、スプーンと人形を横から
    e = smoother(u)
    H = head_world(tv)
    tgt = H.lerp(MID + Vector((0.02, 0, -0.01)), smoother(clamp(u * 1.3 - 0.1)))
    loc = orbit(lerp(-38, -78, e), lerp(6, 9, e), lerp(0.19, 0.50, e), tgt)
    foc = (H - loc).length if u < 0.55 else lerp((H - loc).length, (B_W - loc).length, smoother((u - 0.55) / 0.35))
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=lerp(50, 32, e), focus=foc, fstop=lerp(2.8, 4.0, e))


def cam_side(tv, u, az0, az1):
    e = smoother(u)
    tgt = MID + Vector((0.0, 0, -0.075))
    loc = orbit(lerp(az0, az1, e), 6, lerp(0.64, 0.60, e), tgt)
    return dict(loc=loc + handheld(tv, 0.001), target=tgt, lens=35, focus=(MID - loc).length, fstop=5.6)


def cam_D(tv, u):
    return cam_side(tv, u, -96, -88)


def cam_E(tv, u):
    return cam_side(tv, u, -86, -94)


def cam_G(tv, u):
    # 最後: 人形の後ろ斜めから、スプーンにくっつくほど近づいた二人を引きで
    e = smoother(u)
    H = head_world(tv)
    tgt = H.lerp(B_W, 0.5) + Vector((0, 0, -0.025))
    loc = orbit(lerp(-60, -80, e), lerp(10, 14, e), lerp(0.22, 0.46, e), tgt)
    return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=lerp(42, 32, e), focus=(H - loc).length, fstop=lerp(3.2, 4.5, e))


CAMS = {"A_intro": cam_A, "B_pov": cam_pov, "C_flip": cam_pov, "D_concave": cam_D, "E_convex": cam_E,
        "F_near": cam_pov, "G_end": cam_G}

pov_frames = []
for s in EDIT["shots"]:
    cd = bpy.data.cameras.new(f"Cam_{s['id']}")
    cd.sensor_fit = "AUTO"
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_blades = 7
    cd.clip_start = 0.002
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
        if s["pov"]:
            pov_frames.append(f)
    m = sc.timeline_markers.new(s["id"], frame=f0)
    m.camera = cam
    if f0 == 1:
        sc.camera = cam
sc["pov_frames"] = pov_frames
# 顔をスプーンに寄せるカットでは、スプーンの影で顔が暗くならないように
fs = [s for s in EDIT["shots"] if s["id"] == "F_near"][0]
sc["noshadow_frames"] = list(range(int(round(fs["start"] * FPS)) + 1, int(round(fs["end"] * FPS)) + 1))
SPOON["noshadow"] = 1
