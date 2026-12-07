
# ---------------------------------------------------------------- テーブル（オークの天板）
TW, TD, TT = 1.7, 1.0, 0.04
mat_table = oak_material("TableOak", 1.4, 0.8, 0.85, hue=0.5, rough=(0.2, 0.45), rot=0.0, fine=1200.0)
box("TableTop", (TW, TD, TT), (0, 0, TABLE_Z - TT / 2), mat_table, bevel=0.006, segs=3)
box("TableApron", (TW - 0.1, TD - 0.1, 0.08), (0, 0, TABLE_Z - TT - 0.04), mat_table, bevel=0.003)
for lx in (-TW / 2 + 0.08, TW / 2 - 0.08):
    for ly in (-TD / 2 + 0.08, TD / 2 - 0.08):
        box("TableLeg", (0.065, 0.065, TABLE_Z - TT), (lx, ly, (TABLE_Z - TT) / 2), mat_table, bevel=0.004)

# ---------------------------------------------------------------- 装置（ローカル座標: x=横, y=奥行き（背板が +y）, z=台の上面から）
Z0 = plan.TABLE_TOP
YAW = math.radians(arg("yaw", 0.0))
RIG = bpy.data.objects.new("Rig", None)
sc.collection.objects.link(RIG)
RIG.rotation_euler = (0, 0, YAW)


def own(o):
    o.parent = RIG
    return o


def L3(x, z, y=0.0):
    return Vector((x, y, Z0 + z))


mat_wal = oak_material("Walnut", 0.8, 0.85, 0.42, hue=0.47, rough=(0.25, 0.45), rot=90.0, fine=1600.0)
mat_brass = metal_material("Brass", (0.86, 0.64, 0.33), 0.16)
mat_steel = metal_material("Steel", (0.84, 0.84, 0.86), 0.08)
mat_dark = paint_material("DarkMotor", (0.03, 0.03, 0.035), 0.35)

R, RR, GAP = plan.R, plan.ROD_R, plan.ROD_GAP
XA0, XA1 = plan.XS - 0.05, plan.RAILS[0]["x0"] + plan.LR + 0.06
ZTOP = plan.ZL1 + 0.07
YB = 0.032                                   # 背板の前の面
own(box("Base", (XA1 - XA0 + 0.04, 0.13, plan.BASE_H), ((XA0 + XA1) / 2, 0.01, TABLE_Z + plan.BASE_H / 2), mat_wal, bevel=0.003))
mat_black = paint_material("BackBlack", (0.012, 0.012, 0.014), 0.55)
own(box("BackPanel", (XA1 - XA0, 0.016, ZTOP), ((XA0 + XA1) / 2, YB + 0.008, Z0 + ZTOP / 2), mat_black, bevel=0.002))
for s_ in (-1, 1):   # クルミ材の縁
    own(box("PanelEdge", (0.014, 0.022, ZTOP + 0.004), (XA0 if s_ < 0 else XA1, YB + 0.008, Z0 + ZTOP / 2), mat_wal, bevel=0.002))
own(box("PanelTop", (XA1 - XA0 + 0.014, 0.022, 0.014), ((XA0 + XA1) / 2, YB + 0.008, Z0 + ZTOP), mat_wal, bevel=0.002))


def cyl_between(name, p, q, r, mat, verts=24):
    p, q = Vector(p), Vector(q)
    d = q - p
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(p + q) / 2)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.data.shade_smooth()
    mat_set(o, mat)
    return own(o)


def sphere(name, r, loc, mat, segs=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=segs // 2, radius=r, location=loc)
    o = bpy.context.object
    o.name = name
    o.data.shade_smooth()
    mat_set(o, mat)
    return own(o)


def rod_pair(name, xa, za, xb, zb, ext=0.0):
    """玉の中心の線 (xa,za)→(xb,zb) を支える2本の棒と、背板からの支え"""
    d = Vector((xb - xa, 0, zb - za)).normalized()
    for s in (-1, 1):
        p = L3(xa, za - plan.ROD_DZ, s * GAP / 2) - d * ext
        q = L3(xb, zb - plan.ROD_DZ, s * GAP / 2) + d * ext
        cyl_between(name, p, q, RR, mat_steel, 16)
        sphere(name + "End", RR, p, mat_steel, 12)
        sphere(name + "End", RR, q, mat_steel, 12)


def bracket(x, z):
    """背板から棒の下まで伸びる真ちゅうの腕（棒の 4mm 下）"""
    zz = z - plan.ROD_DZ - RR - 0.0022
    cyl_between("Arm", L3(x, zz, YB), L3(x, zz, -GAP / 2 - 0.003), 0.0022, mat_brass, 16)
    cyl_between("ArmFoot", L3(x, zz, YB), L3(x, zz, YB - 0.003), 0.0055, mat_brass, 24)


for r in plan.RAILS:
    rod_pair(f"Rail{r['k']}", r["x0"], r["z0"], r["x1"], r["z1"], ext=0.004)
    for u in (0.12, 0.5, 0.88):
        bracket(r["x0"] + (r["x1"] - r["x0"]) * u, r["z0"] + (r["z1"] - r["z0"]) * u)

# 音程のバー（真ちゅう。奥行き方向に長い棒を、背板から2本の細い柱で支える）
BAR_OBJS = []
for b in plan.BARS:
    o = own(box(f"Bar{b['k']}", (0.009, 0.06, 0.026), L3(b["x"], b["z"], YB - 0.028), mat_brass, bevel=0.0012))
    BAR_OBJS.append(o)
    for zz in (-0.005, 0.005):
        cyl_between("BarPost", L3(b["x"], b["z"] + zz, YB), L3(b["x"], b["z"] + zz, YB - 0.003), 0.0016, mat_steel, 12)

# 出口（昇降機の上 → レール0）と、戻り（レール5 → 昇降機の下）の短いシュート
rod_pair("ExitChute", plan.XL + 0.004, plan.ZL1 - 0.002, plan.RAILS[0]["x0"], plan.RAILS[0]["z0"], ext=0.003)
r5 = plan.RAILS[-1]
rod_pair("HomeChute", r5["x1"] - 0.002, r5["z1"], plan.XL + 0.003, plan.ZL0 + 0.003, ext=0.003)

# ---------------------------------------------------------------- 昇降機（らせん: 真ちゅうの管を巻いたねじ、鋼の軸、玉を押さえる案内棒2本）
XS = plan.XS
HR = abs(plan.XL - XS)                        # らせんの半径 = 軸から玉の中心まで
TUBE = 0.0028
Z_H0, Z_H1 = plan.ZL0 - R - TUBE, plan.ZL1 - R + 0.004   # ねじ山が玉の真下に来る位相
cyl_between("Shaft", L3(XS, 0.0), L3(XS, ZTOP - 0.03), 0.004, mat_steel, 24)
cv = bpy.data.curves.new("Helix", "CURVE")
cv.dimensions = "3D"
cv.bevel_depth = TUBE
cv.bevel_resolution = 4
sp = cv.splines.new("POLY")
NH = int((Z_H1 - Z_H0) / plan.SCREW_PITCH * 64)
sp.points.add(NH)
for i in range(NH + 1):
    a = 2 * math.pi * i / 64
    zz = Z_H0 + plan.SCREW_PITCH * i / 64
    sp.points[i].co = (HR * math.cos(a), HR * math.sin(a), zz - (R + TUBE) * 0.0, 1)
helix = bpy.data.objects.new("Helix", cv)
sc.collection.objects.link(helix)
helix.data.materials.append(mat_brass)
helix.parent = RIG
helix.location = (XS, 0, Z0 - 0.0)
# 腕（ねじを軸につなぐ細い棒、上下の端）
for zz in (Z_H0, Z_H1):
    cyl_between("HelixArm", L3(XS, zz), L3(XS + HR, zz), 0.0018, mat_brass, 12).parent = helix
    o = bpy.context.object
    o.location -= Vector((XS, 0, Z0))
# 玉の外側の案内棒（下の入口と上の出口は空けておく）
for s in (-1, 1):
    gx, gy = plan.XL + 0.0085, s * 0.0085
    cyl_between("Guide", L3(gx, plan.ZL0 + 2.2 * R, gy), L3(gx, plan.ZL1 - 1.3 * R, gy), 0.0018, mat_steel, 16)
gb = plan.XL - 0.0
cyl_between("GuideBack", L3(gb, plan.ZL0, YB), L3(gb, plan.ZL0, 0.0115), 0.002, mat_steel, 12)
# 上のモーター（黒い箱と真ちゅうのふた）
own(box("Motor", (0.05, 0.05, 0.04), L3(XS, ZTOP - 0.03 + 0.02, 0.0), mat_dark, bevel=0.004))
own(box("MotorCap", (0.054, 0.054, 0.004), L3(XS, ZTOP - 0.03 + 0.042, 0.0), mat_brass, bevel=0.001))
# 下の受け（玉が戻ってくる皿）
cyl_between("LiftCup", L3(XS, 0.0), L3(XS, plan.ZL0 - R - 0.002), HR + R + 0.006, mat_wal, 48)

# ねじの回転（1秒に2回転、上から見て時計回り＝玉を押し上げる向き）
for f in range(1, NFR + 2):
    t = (f - 1) / FPS
    helix.rotation_euler = (0, 0, -2 * math.pi * plan.SCREW_RPS * t)
    helix.keyframe_insert("rotation_euler", index=2, frame=f)


# ---------------------------------------------------------------- ビー玉（色ガラス 12 個）
def glass_marble(name, col):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.02
    b.inputs["IOR"].default_value = 1.52
    vol = nd.new("ShaderNodeVolumeAbsorption")
    vol.inputs["Color"].default_value = (*col, 1)
    vol.inputs["Density"].default_value = 14.0
    ln.new(vol.outputs["Volume"], nd["Material Output"].inputs["Volume"])
    return m


import colorsys
MARBLES = []
for i in range(plan.NM):
    h = i / plan.NM
    r_, g_, b_ = colorsys.hsv_to_rgb(h, 0.85, 1.0)
    o = sphere(f"Marble{i:02d}", R, (0, 0, 0), glass_marble(f"Glass{i}", (r_, g_, b_)), 48)
    MARBLES.append(o)

for f in range(1, NFR + 2):
    t = (f - 1) / FPS
    for i, o in enumerate(MARBLES):
        x, z, kind = plan.pos(plan.marble_tau(i, t))
        o.location = L3(x, z)
        o.keyframe_insert("location", frame=f)


def tv_of(f):
    return (f - 1) / FPS


# ---------------------------------------------------------------- カメラ（24 秒で元の位置に戻る、ループ用）
def look(cam, loc, target, roll=0.0):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat("-Z", "Y")
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = q


CEN = Vector(((XA0 + XA1) / 2, 0.0, Z0 + 0.27))
AZ0 = arg("az", -99.0)
EL0 = arg("el", 10.0)
DIST = arg("dist", 0.85)
LENS = arg("lens", 42.0)


def cam_main(tv):
    w = 2 * math.pi * tv / plan.LOOP
    az = math.radians(AZ0 + 16 * math.sin(w))
    el = math.radians(EL0 + 5 * math.sin(2 * w + 0.6))
    d = DIST * (1 + 0.12 * math.cos(w))
    # 上の段 → 下の段 → 上 と、ゆっくり見て回る（24 秒で1周）
    tgt = CEN + Vector((0.03 * math.sin(w + 1.0), 0, 0.05 * math.cos(w)))
    loc = tgt + d * Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
    return dict(loc=loc, target=tgt, lens=LENS, focus=(tgt - loc).length, fstop=arg("fstop", 4.5))


cd = bpy.data.cameras.new("Cam_main")
cd.sensor_fit = "AUTO"
cd.sensor_width = 36
cd.dof.use_dof = True
cd.dof.aperture_blades = 7
cd.clip_start = 0.005
cd.clip_end = 100
cam = bpy.data.objects.new("Cam_main", cd)
sc.collection.objects.link(cam)
for f in range(1, NFR + 2):
    c = cam_main(tv_of(f))
    look(cam, c["loc"], c["target"])
    cd.lens = c["lens"]
    cd.dof.focus_distance = c["focus"]
    cd.dof.aperture_fstop = c["fstop"]
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cd.dof.keyframe_insert("focus_distance", frame=f)
m = sc.timeline_markers.new("main", frame=1)
m.camera = cam
sc.camera = cam
PZ = Z0 + plan.ZL1
