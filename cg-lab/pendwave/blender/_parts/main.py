
# ---------------------------------------------------------------- テーブル（オークの天板）
TW, TD, TT = 1.7, 1.0, 0.04
mat_table = oak_material("TableOak", 1.4, 0.8, 0.85, hue=0.5, rough=(0.2, 0.45), rot=0.0, fine=1200.0)
box("TableTop", (TW, TD, TT), (0, 0, TABLE_Z - TT / 2), mat_table, bevel=0.006, segs=3)
box("TableApron", (TW - 0.1, TD - 0.1, 0.08), (0, 0, TABLE_Z - TT - 0.04), mat_table, bevel=0.003)
for lx in (-TW / 2 + 0.08, TW / 2 - 0.08):
    for ly in (-TD / 2 + 0.08, TD / 2 - 0.08):
        box("TableLeg", (0.065, 0.065, TABLE_Z - TT), (lx, ly, (TABLE_Z - TT) / 2), mat_table, bevel=0.004)

# ---------------------------------------------------------------- 振り子の装置（ローカル座標: x=振れる向き, y=列, z=高さ）
NP, RB, RT = plan.NP, plan.RB, plan.RT
PZ = plan.PIVOT_Z
BZ = TABLE_Z + plan.BASE_H
YAW = math.radians(arg("yaw", 130.0))
ROOTO = bpy.data.objects.new("Rig", None)
sc.collection.objects.link(ROOTO)
ROOTO.rotation_euler = (0, 0, YAW)
ROOTO.location = (0.0, 0.0, 0.0)


def own(o):
    o.parent = ROOTO
    return o


mat_wal = oak_material("Walnut", 0.8, 0.85, 0.42, hue=0.47, rough=(0.25, 0.45), rot=90.0, fine=1600.0)
mat_brass = metal_material("Brass", (0.86, 0.64, 0.33), 0.18)
mat_steel = metal_material("Steel", (0.82, 0.82, 0.84), 0.12)
mat_tube = metal_material("TubeSilver", (0.90, 0.90, 0.91), 0.16)

YE = plan.ROW_Y[-1] + 0.045               # 列の端から柱まで
XB0, XB1 = -0.20, 0.24
own(box("Base", (XB1 - XB0, 2 * YE + 0.06, plan.BASE_H), ((XB0 + XB1) / 2, 0, TABLE_Z + plan.BASE_H / 2), mat_wal, bevel=0.003))
PW = 0.032
for s in (-1, 1):
    own(box("Post", (PW, PW, PZ + 0.035 - BZ), (0, s * YE, (BZ + PZ + 0.035) / 2), mat_wal, bevel=0.002))
own(box("TopBeam", (PW, 2 * YE + PW, 0.028), (0, 0, PZ + 0.035 + 0.014), mat_wal, bevel=0.002))


def cyl(name, r, depth, loc, rot=(0, 0, 0), mat=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.shade_smooth()
    if mat:
        mat_set(o, mat)
    return o


# 支点の軸（鋼）
own(cyl("Axle", 0.0035, 2 * YE, (0, 0, PZ), (math.radians(90), 0, 0), mat_steel))


def bob_material(n):
    h = 0.0 + 0.78 * n / (NP - 1)          # 赤 → 紫
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h, 0.78, 0.85)
    return paint_material(f"Bob{n}", (r ** 2.2, g ** 2.2, b ** 2.2), 0.12, coat=1.0)


PENDS = []
for n in range(NP):
    L = plan.length(n)
    y = plan.ROW_Y[n]
    piv = bpy.data.objects.new(f"Pend{n:02d}", None)
    sc.collection.objects.link(piv)
    piv.parent = ROOTO
    piv.location = (0, y, PZ)
    piv.rotation_mode = "XYZ"
    hub = cyl(f"Hub{n}", 0.0065, 0.010, (0, 0, 0), (math.radians(90), 0, 0), mat_brass)
    rod = cyl(f"Rod{n}", 0.0011, L - RB * 0.6, (0, 0, -(L - RB * 0.6) / 2), (0, 0, 0), mat_brass, 12)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=RB, location=(0, 0, -L))
    ball = bpy.context.object
    ball.name = f"Bob{n}"
    ball.data.shade_smooth()
    mat_set(ball, bob_material(n))
    for o in (hub, rod, ball):
        o.parent = piv
    PENDS.append(piv)
    # チューブ（銀色の管と、上の真ちゅうのキャップ、下の脚）
    x, ty, z0, z1 = plan.tube(n)
    own(cyl(f"Tube{n}", RT, z1 - z0, (x, ty, (z0 + z1) / 2), mat=mat_tube))
    own(cyl(f"TubeCap{n}", RT * 1.05, 0.004, (x, ty, z1 + 0.002), mat=mat_brass))
    own(cyl(f"TubeFoot{n}", RT * 1.9, 0.006, (x, ty, z0 + 0.003), mat=mat_brass))

# 動き: 毎フレームの角度（Y軸まわり。+θ で +x へ）
for n, piv in enumerate(PENDS):
    for f in range(1, NFR + 2):
        piv.rotation_euler = (0, -plan.theta(n, (f - 1) / FPS), 0)
        piv.keyframe_insert("rotation_euler", index=1, frame=f)


def tv_of(f):
    return (f - 1) / FPS


# ---------------------------------------------------------------- カメラ（24 秒でちょうど元の位置に戻る、ループ用）
def look(cam, loc, target, roll=0.0):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat("-Z", "Y")
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = q


CEN = Vector((0.03, 0.0, (BZ + PZ) / 2 - 0.02))
AZ0 = arg("az", -90.0)
EL0 = arg("el", 13.0)
DIST = arg("dist", 1.1)
LENS = arg("lens", 42.0)


def cam_main(tv):
    w = 2 * math.pi * tv / plan.LOOP
    az = math.radians(AZ0 + 16 * math.sin(w))
    el = math.radians(EL0 + 7 * math.sin(2 * w + 0.6))
    d = DIST * (1 + 0.10 * math.cos(w))
    tgt = CEN + Vector((0, 0, 0.01 * math.sin(2 * w)))
    loc = tgt + d * Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
    return dict(loc=loc, target=tgt, lens=LENS, focus=(tgt - loc).length, fstop=arg("fstop", 4.0))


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
