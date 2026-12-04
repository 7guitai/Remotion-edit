
# ---------------------------------------------------------------- カードテーブル（緑のフェルト＋クルミ材の縁）
def felt_material(name, color=(0.012, 0.085, 0.04)):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Sheen Weight"].default_value = 0.6
    b.inputs["Sheen Roughness"].default_value = 0.4
    b.inputs["Sheen Tint"].default_value = (0.5, 0.75, 0.55, 1)
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2400.0
    nz.inputs["Detail"].default_value = 4.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    blot = nd.new("ShaderNodeTexNoise")
    blot.inputs["Scale"].default_value = 9.0
    ln.new(tc.outputs["Object"], blot.inputs["Vector"])
    mix = nd.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*color, 1)
    mix.inputs["B"].default_value = (color[0] * 0.8, color[1] * 0.82, color[2] * 0.8, 1)
    ln.new(blot.outputs["Fac"], mix.inputs["Factor"])
    ln.new(mix.outputs["Result"], b.inputs["Base Color"])
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.0002
    ln.new(nz.outputs["Fac"], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


TW, TD = 1.7, 0.95
mat_felt = felt_material("Felt")
mat_walnut = oak_material("Walnut", 1.2, 0.85, 0.5, hue=0.49, rough=(0.22, 0.42), rot=90.0, fine=1400.0)
box("TableFelt", (TW, TD, 0.03), (0, 0, TABLE_Z - 0.015), mat_felt, bevel=0.004, segs=3)
RAIL = 0.075
for (sx, sy, px, py) in ((TW + 2 * RAIL, RAIL, 0, TD / 2 + RAIL / 2), (TW + 2 * RAIL, RAIL, 0, -TD / 2 - RAIL / 2),
                         (RAIL, TD, TW / 2 + RAIL / 2, 0), (RAIL, TD, -TW / 2 - RAIL / 2, 0)):
    box("TableRail", (sx, sy, 0.045), (px, py, TABLE_Z - 0.0075), mat_walnut, bevel=0.012, segs=4)
box("TableApron", (TW + 0.1, TD + 0.1, 0.09), (0, 0, TABLE_Z - 0.075), mat_walnut, bevel=0.004)
for lx in (-TW / 2 + 0.06, TW / 2 - 0.06):
    for ly in (-TD / 2 + 0.06, TD / 2 - 0.06):
        box("TableLeg", (0.06, 0.06, TABLE_Z - 0.12), (lx, ly, (TABLE_Z - 0.12) / 2), mat_walnut, bevel=0.004)

# ---------------------------------------------------------------- カード（角の丸い薄い板。表はアトラスの1マス、裏は共通）
def card_paper(name, image, colorspace="sRGB"):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    t = tex_node(nd, ROOT / "data" / "tex" / image, colorspace)
    t.interpolation = "Cubic"
    ln.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.18
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3000.0
    nz.inputs["Detail"].default_value = 2.0
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.00005
    ln.new(nz.outputs["Fac"], bump.inputs["Height"])
    ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


mat_face = card_paper("CardFace", "faces.png")
mat_back = card_paper("CardBack", "back.png")
mat_edge = paint_material("CardEdge", (0.86, 0.85, 0.82), 0.6)

RC = 0.0032


def outline():
    pts = []
    for (cx, cy, a0) in ((CW / 2 - RC, CH / 2 - RC, 0), (-CW / 2 + RC, CH / 2 - RC, 90), (-CW / 2 + RC, -CH / 2 + RC, 180), (CW / 2 - RC, -CH / 2 + RC, 270)):
        for k in range(7):
            a = math.radians(a0 + 90 * k / 6)
            pts.append((cx + RC * math.cos(a), cy + RC * math.sin(a)))
    return pts


OUTLINE = outline()


def make_card(name, face_idx, flip):
    bm = bmesh.new()
    top = [bm.verts.new((x, y, CT / 2)) for x, y in OUTLINE]
    bot = [bm.verts.new((x, y, -CT / 2)) for x, y in OUTLINE]
    ft = bm.faces.new(top)
    fb = bm.faces.new(list(reversed(bot)))
    n = len(OUTLINE)
    sides = []
    for k in range(n):
        sides.append(bm.faces.new((top[k], top[(k + 1) % n], bot[(k + 1) % n], bot[k])))
    uv = bm.loops.layers.uv.new("UVMap")
    r, c = divmod(face_idx, 13)
    face_side, back_side = (fb, ft) if flip else (ft, fb)
    face_side.material_index = 0
    back_side.material_index = 1
    for f in sides:
        f.material_index = 2
    for f in (ft, fb):
        for lp in f.loops:
            x, y = lp.vert.co.x, lp.vert.co.y
            xs = -x if (f is fb) else x            # 裏側から見て左右が正しく
            if f is face_side:
                lp[uv].uv = ((c + xs / CW + 0.5) / 13, 1 - (r + (0.5 - y / CH)) / 4)
            else:
                lp[uv].uv = (xs / CW + 0.5, y / CH + 0.5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    me.materials.append(mat_face)
    me.materials.append(mat_back)
    me.materials.append(mat_edge)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    o.rotation_mode = "QUATERNION"
    return o


cards = [make_card(f"Card_{plan.NAMES[i]}", plan.FACE[i], plan.FLIP[i]) for i in range(plan.NC)]

# ---------------------------------------------------------------- ピンセット（先端が原点、手前の上へ伸びる）
mat_steel = metal_material("Steel", (0.78, 0.78, 0.77), 0.22)
tw = bpy.data.objects.new("Tweezer", None)
sc.collection.objects.link(tw)
TW_DIR = Vector((0.15, -math.cos(math.radians(28)), math.sin(math.radians(28)))).normalized()
TW_LEN = 0.12
for sgn in (-1, 1):
    bm = bmesh.new()
    gap0, gap1 = CT / 2 + 0.0006, 0.006
    pts = []
    for (s, w, g) in ((0.0, 0.0016, gap0), (TW_LEN, 0.0055, gap1)):
        pts.append((s, w, g))
    vs = []
    for (s, w, g) in pts:
        for dw in (-w / 2, w / 2):
            for dt in (0.0, 0.0011):
                vs.append(bm.verts.new((s, dw, sgn * (g + dt))))
    bmesh.ops.convex_hull(bm, input=vs)
    me = bpy.data.meshes.new("TweezerProng")
    bm.to_mesh(me)
    bm.free()
    pr = bpy.data.objects.new("TweezerProng", me)
    sc.collection.objects.link(pr)
    pr.data.materials.append(mat_steel)
    bv = pr.modifiers.new("bevel", "BEVEL")
    bv.width = 0.0003
    bv.segments = 2
    pr.parent = tw
# ローカル X = 柄の向き、ローカル Z = 2本の開き（カードの面の法線＝ほぼ世界の X）
tw.rotation_mode = "QUATERNION"
_x = TW_DIR
_z = Vector((1, 0, 0))
_z = (_z - _x * _z.dot(_x)).normalized()
_y = _z.cross(_x)
tw.rotation_quaternion = Matrix((_x, _y, _z)).transposed().to_quaternion()

# ---------------------------------------------------------------- アニメーションの焼き込み
CUT_FRAMES = set(int(round(s["end"] * FPS)) for s in EDIT["shots"])


def tv_of(f):
    return (f - 1) / FPS


last = {}
prev_q = {}
vis_prev = {}
for f in range(1, NFR + 1):
    st = plan.state(tv_of(f))
    for i, o in enumerate(cards):
        p, q, vis = st["cards"][i]
        p = Vector(p.tolist())
        q = Quaternion(q.tolist())
        if i in prev_q and prev_q[i].dot(q) < 0:
            q = -q
        prev_q[i] = q
        lk = last.get(i)
        changed = lk is None or (lk[1] - p).length > 1e-6 or abs(lk[2].dot(q)) < 1 - 1e-9 or f in CUT_FRAMES or (f - 1) in CUT_FRAMES
        if changed:
            if lk is not None and lk[0] < f - 1:
                o.location, o.rotation_quaternion = lk[1], lk[2]
                o.keyframe_insert("location", frame=f - 1)
                o.keyframe_insert("rotation_quaternion", frame=f - 1)
            o.location, o.rotation_quaternion = p, q
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_quaternion", frame=f)
            last[i] = (f, p, q)
        if vis_prev.get(i) != vis:
            o.hide_render = not vis
            o.hide_viewport = not vis
            o.keyframe_insert("hide_render", frame=f)
            vis_prev[i] = vis
    tp = st["tweezer"]
    tvis = tp is not None
    if tvis:
        tw.location = Vector(tp.tolist())
        tw.keyframe_insert("location", frame=f)
    if vis_prev.get("tw") != tvis:
        for ch in tw.children:
            ch.hide_render = not tvis
            ch.keyframe_insert("hide_render", frame=f)
        vis_prev["tw"] = tvis
    if f % 120 == 0:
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


for o in cards + [tw]:
    for fc in fcurves_of(o):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT" if int(round(kp.co[0])) in CUT_FRAMES else "LINEAR"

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


def shake(tv, t0, amp, decay=2.5, freq=12.0):
    if tv < t0:
        return Vector((0, 0, 0))
    e = amp * math.exp(-decay * (tv - t0))
    p = Vector((tv * freq, 1.7, 0.0))
    return Vector((noise.noise(p), noise.noise(p + Vector((17.3, 0, 0))), noise.noise(p + Vector((0, 31.7, 0))))) * e


SH = plan.SHOTS
TOPZ = TABLE_Z + 0.85
COLLAPSE_TV = plan.tv_of_sim(plan.INFO["collapse_t"])


def polar(az, r, z, c=(0, 0)):
    return Vector((c[0] + math.cos(math.radians(az)) * r, c[1] + math.sin(math.radians(az)) * r, z))


def cam_A(tv, u):
    # 塔の右下の角、テーブルすれすれから見上げる
    e = smooth(u)
    loc = vlerp((0.70, -0.52, 0.80), (0.60, -0.47, 0.83), e)
    tgt = vlerp((0.06, 0.0, 1.12), (0.04, 0.0, 1.16), e)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=24, focus=(Vector((0.3, 0, 0.9)) - loc).length, fstop=5.6)


def cam_B(tv, u):
    # 最初の山を作るところ（左端）
    c = Vector((-0.355, 0.0, 0.80))
    loc = c + vlerp((0.16, -0.30, 0.075), (0.13, -0.26, 0.07), smooth(u))
    return dict(loc=loc + handheld(tv, 0.0015), target=c + Vector((0.0, 0, -0.005)), lens=40, focus=(c - loc).length, fstop=3.2)


def cam_C(tv, u):
    # 積み上がっていく全体（少しずつ引いて上がる）
    e = smoother(u)
    loc = vlerp((0.50, -0.98, 0.98), (0.78, -1.62, 1.22), e)
    tgt = vlerp((0.0, 0, 0.93), (0.0, 0, 1.12), e)
    return dict(loc=loc + handheld(tv, 0.004), target=tgt, lens=30, focus=(tgt - loc).length, fstop=6.3)


def cam_D(tv, u):
    # 完成した塔のまわりを回る
    az = lerp(-72, -24, smoother(u))
    loc = polar(az, lerp(1.55, 1.42, smooth(u)), lerp(1.30, 1.18, smooth(u)))
    tgt = Vector((0, 0, 1.12))
    return dict(loc=loc + handheld(tv, 0.004), target=tgt, lens=32, focus=(tgt - loc).length, fstop=6.3)


def cam_E(tv, u):
    # 一番下の真ん中: 1枚目を抜く → 耐える → となりへ
    k = smoother((tv - 26.2) / 2.0)
    c = Vector((-0.03, -0.02, 0.80)).lerp(Vector((0.03, -0.02, 0.80)), k)
    loc = c + Vector((0.30, -0.40, 0.085)) + Vector((-0.03, 0.05, 0.0)) * smooth(u)
    return dict(loc=loc + handheld(tv, 0.0015), target=c + Vector((0, 0, 0.012)), lens=42, focus=(c - loc).length, fstop=3.5)


def cam_F(tv, u):
    # 2枚目 → 崩壊。正面寄りの全景
    a = smoother((tv - (COLLAPSE_TV + 0.8)) / 2.0)
    loc = vlerp((0.52, -1.22, 1.04), (0.50, -1.15, 1.02), smooth(u)).lerp(Vector((0.42, -1.05, 1.15)), a)
    tgt = Vector((0.0, 0, 1.05)).lerp(Vector((0.0, -0.02, 0.80)), a)
    return dict(loc=loc + shake(tv, COLLAPSE_TV, 0.006) + handheld(tv, 0.003), target=tgt, lens=30,
                focus=(tgt - loc).length, fstop=6.3)


def cam_G(tv, u):
    # スローモーション: 低い位置から見上げる
    e = smooth(u)
    loc = vlerp((0.50, -0.62, 0.82), (0.42, -0.56, 0.84), e)
    tgt = vlerp((0.0, 0, 1.06), (0.0, 0, 0.98), e)
    return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=22, focus=(Vector((0.05, 0, 0.95)) - loc).length, fstop=5.6)


def cam_H(tv, u):
    # 崩れたあとのテーブルを上から
    e = smoother(u)
    loc = vlerp((0.30, -0.80, 1.45), (0.12, -0.52, 1.72), e)
    tgt = vlerp((0.0, -0.03, 0.76), (0.0, -0.02, 0.75), e)
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=28, focus=(tgt - loc).length, fstop=7.1,
                roll=math.radians(lerp(-4, 3, e)))


CAMS = {"A_hook": cam_A, "B_tent": cam_B, "C_build": cam_C, "D_hero": cam_D, "E_pull": cam_E,
        "F_collapse": cam_F, "G_slow": cam_G, "H_after": cam_H}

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
