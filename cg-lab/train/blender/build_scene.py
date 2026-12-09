"""30トンの電車を人が引くシーン（Cycles）。blender -b -P blender/build_scene.py [-- --preview]
data/timeline.json（plan.py）から、電車の位置・車輪・人の姿勢・ロープ・カメラを毎フレームのキーにする。
テクスチャは使わず、すべてプロシージャル（Colab でも手元でも同じ見た目）。"""
import bpy, json, math, sys, random
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in ARGS
TL = json.load(open(ROOT / "data" / "timeline.json"))
EDIT = json.load(open(ROOT / "edit.json"))
FR = TL["frames"]
NFR = TL["nfr"]
rr = random.Random(5)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = TL["fps"]
sc.frame_start, sc.frame_end = 1, NFR


# ------------------------------------------------------------ ユーティリティ
def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def principled(name, color, rough=0.5, metal=0.0, coat=0.0):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat and "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
    return m


def link(o):
    sc.collection.objects.link(o)
    return o


def setmat(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


def box(name, size, loc, mat=None, bevel=0.0, segs=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width, md.segments, md.limit_method = bevel, segs, "ANGLE"
        o.data.shade_smooth()
        md.harden_normals = True
    if mat:
        setmat(o, mat)
    return o


def cyl(name, r, depth, loc, rot=(0, 0, 0), mat=None, verts=32, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    o.name = name
    if bevel > 0:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width, md.segments, md.limit_method = bevel, 2, "ANGLE"
        o.data.shade_smooth()
        md.harden_normals = True
    if mat:
        setmat(o, mat)
    return o


def capsule(name, a, b, r, mat, parent=None):
    """a→b のカプセル（親の座標で）"""
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=20)
    c = bpy.context.object
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=20, ring_count=10, location=(0, 0, d.length / 2))
    s1 = bpy.context.object
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=20, ring_count=10, location=(0, 0, -d.length / 2))
    s2 = bpy.context.object
    for o in (s1, s2, c):
        o.select_set(True)
    bpy.context.view_layer.objects.active = c
    bpy.ops.object.join()
    c.name = name
    c.data.shade_smooth()
    c.location = (a + b) / 2
    c.rotation_mode = "QUATERNION"
    c.rotation_quaternion = d.to_track_quat("Z", "Y")
    setmat(c, mat)
    if parent:
        c.parent = parent
    return c


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    link(e)
    if parent:
        e.parent = parent
    return e


def noise_mix(name, c1, c2, scale, rough=0.8, bump=0.3, detail=8.0, coords="Object"):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord")
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    ln.new(tc.outputs[coords], nz.inputs["Vector"])
    ramp = nd.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c1, 1)
    ramp.color_ramp.elements[1].color = (*c2, 1)
    ln.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    ln.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    nz2 = nd.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = scale * 8
    ln.new(tc.outputs[coords], nz2.inputs["Vector"])
    bp = nd.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    ln.new(nz2.outputs["Fac"], bp.inputs["Height"])
    ln.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


# ------------------------------------------------------------ 空と太陽
world = bpy.data.worlds.new("World")
sc.world = world
world.use_nodes = True
wn, wl = world.node_tree.nodes, world.node_tree.links
bg = wn["Background"]
try:
    sky = wn.new("ShaderNodeTexSky")
    for st in ("NISHITA", "MULTIPLE_SCATTERING", "SINGLE_SCATTERING"):
        try:
            sky.sky_type = st
            break
        except TypeError:
            continue
    sky.sun_elevation = math.radians(38)
    sky.sun_rotation = math.radians(200)
    for a, v in (("altitude", 300.0), ("air_density", 1.0), ("dust_density", 1.5), ("ozone_density", 1.0)):
        if hasattr(sky, a):
            setattr(sky, a, v)
    if hasattr(sky, "sun_disc"):
        sky.sun_disc = False
    wl.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.25
    print("sky", sky.sky_type)
except Exception as ex:  # 空のノードが使えない版では青いグラデーション
    print("sky fallback", ex)
    bg.inputs["Color"].default_value = (0.45, 0.65, 0.95, 1)
    bg.inputs["Strength"].default_value = 1.0

sun_d = bpy.data.lights.new("Sun", "SUN")
sun_d.energy = 4.2
sun_d.angle = math.radians(1.2)
sun_d.color = (1.0, 0.96, 0.9)
sun = link(bpy.data.objects.new("Sun", sun_d))
# 太陽: 右うしろ上から（電車の側面と人の顔に光が当たる）
sun.rotation_euler = (math.radians(52), 0, math.radians(-200 + 180 + 35))

# ------------------------------------------------------------ 地面・線路
grass = noise_mix("Grass", (0.10, 0.20, 0.035), (0.22, 0.34, 0.07), 0.35, rough=0.95, bump=0.5)
bpy.ops.mesh.primitive_plane_add(size=1600, location=(0, 0, 0))
ground = bpy.context.object
ground.name = "Ground"
setmat(ground, grass)

ballast_bed = noise_mix("BallastBed", (0.30, 0.29, 0.27), (0.48, 0.46, 0.43), 6.0, rough=0.95, bump=0.8)
bed = box("BallastBed", (400, 3.4, 0.2), (0, 0, 0.1), ballast_bed)
# 盛り土の斜面
for s in (-1, 1):
    sl = box(f"Slope{s}", (400, 1.0, 0.2), (0, s * 2.05, 0.03), grass)
    sl.rotation_euler = (math.radians(-s * 10), 0, 0)

# バラスト（石）: ジオメトリノードで線路のまわりに散らす
def ballast_stones():
    bpy.ops.mesh.primitive_plane_add(size=1, location=(10, 0, 0.2))
    p = bpy.context.object
    p.name = "Ballast"
    p.scale = (110, 3.2, 1)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.035)
    rock = bpy.context.object
    rock.name = "Rock"
    rock.scale = (1.3, 1.0, 0.75)
    rock.hide_render = True
    rock.hide_viewport = True
    stone = noise_mix("Stone", (0.32, 0.31, 0.29), (0.62, 0.6, 0.57), 25.0, rough=0.9, bump=0.6)
    setmat(rock, stone)
    md = p.modifiers.new("scatter", "NODES")
    ng = bpy.data.node_groups.new("Scatter", "GeometryNodeTree")
    md.node_group = ng
    if hasattr(ng, "interface"):
        ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    n, l = ng.nodes, ng.links
    gi, go = n.new("NodeGroupInput"), n.new("NodeGroupOutput")
    dist = n.new("GeometryNodeDistributePointsOnFaces")
    dist.inputs["Density"].default_value = 70 if PREVIEW else 260
    inst = n.new("GeometryNodeInstanceOnPoints")
    oi = n.new("GeometryNodeObjectInfo")
    oi.inputs["Object"].default_value = rock
    rv = n.new("FunctionNodeRandomValue")
    rv.data_type = "FLOAT_VECTOR"
    sock = lambda node, name, typ, io="inputs": next(x for x in getattr(node, io) if x.name == name and x.type == typ and x.enabled)
    sock(rv, "Max", "VECTOR").default_value = (6.3, 6.3, 6.3)
    rs = n.new("FunctionNodeRandomValue")
    rs.data_type = "FLOAT"
    sock(rs, "Min", "VALUE").default_value = 0.6
    sock(rs, "Max", "VALUE").default_value = 1.5
    st = n.new("GeometryNodeSetMaterial")
    st.inputs["Material"].default_value = stone
    l.new(gi.outputs[0], dist.inputs["Mesh"])
    l.new(dist.outputs["Points"], inst.inputs["Points"])
    l.new(oi.outputs["Geometry"], inst.inputs["Instance"])
    l.new(sock(rv, "Value", "VECTOR", "outputs"), inst.inputs["Rotation"])
    l.new(sock(rs, "Value", "VALUE", "outputs"), inst.inputs["Scale"])
    l.new(inst.outputs["Instances"], st.inputs["Geometry"])
    l.new(st.outputs["Geometry"], go.inputs[0])
    return p

try:
    ballast_stones()
except Exception as ex:
    print("ballast skipped", ex)

concrete = noise_mix("Concrete", (0.55, 0.54, 0.51), (0.70, 0.69, 0.66), 3.0, rough=0.85, bump=0.25)
sl0 = box("Sleeper", (0.24, 2.0, 0.16), (-60, 0, 0.26), concrete, bevel=0.015)
ar = sl0.modifiers.new("array", "ARRAY")
ar.count = 240
ar.relative_offset_displace = (0.6 / 0.24, 0, 0)

GAUGE = 1.067
rail_m = principled("Rail", (0.36, 0.33, 0.30), 0.55, 0.9)
head_m = principled("RailHead", (0.80, 0.80, 0.82), 0.18, 1.0)
for s in (-1, 1):
    y = s * GAUGE / 2
    box(f"RailWeb{s}", (400, 0.06, 0.12), (0, y, 0.40), rail_m, bevel=0.01)
    box(f"RailFoot{s}", (400, 0.13, 0.03), (0, y, 0.355), rail_m)
    box(f"RailHead{s}", (400, 0.07, 0.04), (0, y, 0.48), head_m, bevel=0.012)
RAIL_TOP = 0.50

# 架線柱（動いたのがわかる目印にもなる）
pole_m = principled("Pole", (0.55, 0.55, 0.56), 0.5, 0.7)
for px in range(-75, 101, 25):
    cyl(f"Pole{px}", 0.12, 7.5, (px + 3, 3.4, 3.75), mat=pole_m, verts=16)
    box(f"Beam{px}", (0.12, 3.6, 0.12), (px + 3, 1.7, 6.6), pole_m)
for zz in (5.6, 6.3):
    box(f"Wire{zz}", (400, 0.012, 0.012), (0, 0, zz), principled("Wire", (0.25, 0.18, 0.12), 0.4, 1.0))

# 遠くの木
leaf = noise_mix("Leaf", (0.04, 0.10, 0.025), (0.09, 0.19, 0.04), 2.0, rough=0.9, bump=0.8)
bark = principled("Bark", (0.15, 0.10, 0.06), 0.9)
for k in range(140):
    while True:
        x = rr.uniform(-160, 200)
        y = rr.uniform(-200, 200)
        if abs(y) > 9 and not (y < 0 and -20 < x < 70 and y > -60):
            break
    s = rr.uniform(0.8, 1.8)
    cyl("Trunk", 0.15 * s, 2.0 * s, (x, y, 1.0 * s), mat=bark, verts=8)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.6 * s, location=(x, y, 3.1 * s))
    tr = bpy.context.object
    tr.scale.z = rr.uniform(1.1, 1.5)
    tr.data.shade_smooth()
    tx = bpy.data.textures.new(f"TreeNoise{k}", "CLOUDS")
    tx.noise_scale = 0.9
    dm = tr.modifiers.new("disp", "DISPLACE")
    dm.texture = tx
    dm.strength = 0.9
    setmat(tr, leaf)

# スタートの目印（赤い線と旗）
red = principled("Red", (0.85, 0.05, 0.04), 0.4)
START_X = 10.35
box("StartLine", (0.06, 0.9, 0.012), (START_X, -1.75, 0.205), red)
cyl("FlagPole", 0.025, 1.3, (START_X, -2.25, 0.85), mat=principled("White", (0.9, 0.9, 0.9), 0.4), verts=12)
box("Flag", (0.03, 0.45, 0.28), (START_X, -2.03, 1.36), red)

# ------------------------------------------------------------ 電車（20m・30t のステンレス車）
car = empty("Car")
steel, sn, sl_ = new_mat("Stainless")
b = sn["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.78, 0.79, 0.80, 1)
b.inputs["Metallic"].default_value = 1.0
b.inputs["Roughness"].default_value = 0.28
if "Anisotropic" in b.inputs:
    b.inputs["Anisotropic"].default_value = 0.5
# 側面のビード（縦すじ）
tc = sn.new("ShaderNodeTexCoord")
wave = sn.new("ShaderNodeTexWave")
wave.wave_type = "BANDS"
wave.bands_direction = "X"
wave.inputs["Scale"].default_value = 8.0
sl_.new(tc.outputs["Object"], wave.inputs["Vector"])
bmp = sn.new("ShaderNodeBump")
bmp.inputs["Strength"].default_value = 0.08
sl_.new(wave.outputs["Fac"], bmp.inputs["Height"])
sl_.new(bmp.outputs["Normal"], b.inputs["Normal"])
stripe = principled("Stripe", (0.02, 0.45, 0.16), 0.35, 0.0, coat=0.5)
glass = principled("Glass", (0.02, 0.03, 0.04), 0.05, 0.0, coat=1.0)
dark = principled("Under", (0.06, 0.06, 0.065), 0.6, 0.3)
grey = principled("Grey", (0.25, 0.26, 0.28), 0.5, 0.5)
light_m, ln_n, ln_l = new_mat("HeadLight")
em = ln_n.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1.0, 0.95, 0.8, 1)
em.inputs["Strength"].default_value = 8.0
ln_l.new(em.outputs[0], ln_n["Material Output"].inputs["Surface"])

FLOOR = 1.15
body = box("Body", (20, 2.9, 2.75), (0, 0, FLOOR + 0.3 + 1.375), steel, bevel=0.06, segs=3)
body.parent = car
roof = box("Roof", (19.8, 2.7, 0.25), (0, 0, FLOOR + 0.3 + 2.75 + 0.05), principled("RoofGrey", (0.5, 0.51, 0.52), 0.6, 0.3), bevel=0.1, segs=3)
roof.parent = car
for ax in (-5.5, 5.5):
    box("AC", (2.6, 1.9, 0.35), (ax, 0, FLOOR + 0.3 + 2.95 + 0.15), grey, bevel=0.05).parent = car
box("Underframe", (18.5, 2.5, 0.35), (0, 0, FLOOR + 0.15), dark).parent = car
for ux in (-3.0, 0.5, 3.6):
    box("UnderBox", (2.0, 2.0, 0.55), (ux, 0, FLOOR - 0.2), dark, bevel=0.02).parent = car
ZW = FLOOR + 0.3 + 1.75  # 窓の中心
for s in (-1, 1):
    y = s * 1.452
    box("Stripe", (19.9, 0.012, 0.2), (0, y, FLOOR + 0.3 + 0.75), stripe).parent = car
    box("StripeTop", (19.9, 0.012, 0.06), (0, y, FLOOR + 0.3 + 2.45), stripe).parent = car
    for i, dx in enumerate((-7.2, -2.4, 2.4, 7.2)):  # ドア（窓つき）
        box("Door", (1.3, 0.012, 1.95), (dx, y * 1.001, FLOOR + 0.3 + 1.0), principled("DoorSteel", (0.72, 0.73, 0.74), 0.35, 1.0)).parent = car
        box("DoorWin", (0.42, 0.014, 0.85), (dx - 0.32, y * 1.002, ZW), glass).parent = car
        box("DoorWin", (0.42, 0.014, 0.85), (dx + 0.32, y * 1.002, ZW), glass).parent = car
    for wx in (-9.0, -4.8, 0.0, 4.8, 9.0):
        w = 2.5 if abs(wx) < 6 else 1.0
        box("Win", (w, 0.014, 0.95), (wx, y * 1.002, ZW), glass, bevel=0.03).parent = car
# 前面
FX = 10.0
box("Windshield", (0.02, 2.2, 1.0), (FX + 0.005, 0, ZW + 0.1), glass, bevel=0.02).parent = car
box("FrontStripe", (0.02, 2.85, 0.2), (FX + 0.006, 0, FLOOR + 0.3 + 0.75), stripe).parent = car
for yy in (-1.0, 1.0):
    box("Lamp", (0.03, 0.32, 0.14), (FX + 0.01, yy, FLOOR + 0.3 + 0.35), light_m, bevel=0.01).parent = car
box("Coupler", (0.8, 0.25, 0.22), (FX + 0.35, 0, 1.0), dark, bevel=0.02).parent = car
box("CouplerHead", (0.18, 0.35, 0.3), (FX + 0.72, 0, 1.0), dark, bevel=0.03).parent = car
box("Skirt", (0.05, 2.4, 0.4), (FX - 0.2, 0, FLOOR - 0.15), dark).parent = car

# 台車と車輪
WR = 0.43
wheel_m = principled("Wheel", (0.30, 0.30, 0.31), 0.35, 0.9)
tread = principled("Tread", (0.75, 0.75, 0.77), 0.15, 1.0)
yellow = principled("Mark", (0.95, 0.75, 0.05), 0.4)
wheels = []
for bx in (-6.8, 6.8):
    frame_o = box("BogieFrame", (2.9, 2.1, 0.32), (bx, 0, 0.95), dark, bevel=0.03)
    frame_o.parent = car
    for s in (-1, 1):
        cyl("Spring", 0.14, 0.3, (bx + 0.0, s * 1.0, 1.15), mat=grey, verts=16).parent = car
    for wx in (bx - 1.05, bx + 1.05):
        hub = empty("Axle", (wx, 0, RAIL_TOP + WR))
        hub.parent = car
        wheels.append(hub)
        cyl("AxleBar", 0.08, GAUGE + 0.3, (0, 0, 0), rot=(math.pi / 2, 0, 0), mat=grey, verts=16).parent = hub
        for s in (-1, 1):
            w = cyl("Wheel", WR, 0.13, (0, s * GAUGE / 2, 0), rot=(math.pi / 2, 0, 0), mat=wheel_m, verts=48, bevel=0.02)
            w.parent = hub
            fl = cyl("Flange", WR + 0.03, 0.03, (0, s * (GAUGE / 2 - 0.06), 0), rot=(math.pi / 2, 0, 0), mat=tread, verts=48)
            fl.parent = hub
            mk = box("WheelMark", (0.06, 0.01, WR * 0.75), (0, s * (GAUGE / 2 + 0.07), WR * 0.45), yellow)
            mk.parent = hub
            box("AxleBox", (0.3, 0.2, 0.25), (wx, s * (GAUGE / 2 + 0.25), RAIL_TOP + WR), dark).parent = car

# ------------------------------------------------------------ 人（綱引きの姿勢）
SKIN = principled("Skin", (0.80, 0.56, 0.42), 0.5)
if "Subsurface Weight" in SKIN.node_tree.nodes["Principled BSDF"].inputs:
    SKIN.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.2
PANTS = principled("Pants", (0.05, 0.07, 0.14), 0.8)
SHOE = principled("Shoe", (0.03, 0.03, 0.03), 0.5)
HAIR = principled("Hair", (0.03, 0.02, 0.015), 0.6)
GLOVE = principled("Glove", (0.9, 0.9, 0.88), 0.8)
SHIRTS = [principled(f"Shirt{i}", c, 0.75) for i, c in enumerate([(0.85, 0.22, 0.05), (0.05, 0.25, 0.75), (0.95, 0.65, 0.05)])]
people = []
for i in range(3):
    root = empty(f"Person{i}")
    root.rotation_euler = (0, 0, math.pi)  # -x（電車のほう）を向く。体の前 = ローカル +x
    hip = empty(f"Hip{i}", (0, 0, 0.92), root)
    legs = []
    for s in (-1, 1):
        lg = empty(f"Leg{i}{s}", (0, s * 0.1, 0.92), root)
        capsule("Thigh", (0, 0, 0), (0, 0, -0.42), 0.075, PANTS, lg)
        capsule("Shin", (0, 0, -0.42), (0, 0, -0.84), 0.065, PANTS, lg)
        box("Shoe", (0.27, 0.11, 0.09), (0.06, 0, -0.88), SHOE, bevel=0.03).parent = lg
        legs.append(lg)
    torso = empty(f"Torso{i}", (0, 0, 0), hip)
    capsule("Belly", (0, 0, 0.05), (0, 0, 0.32), 0.15, SHIRTS[i], torso)
    capsule("Chest", (0, 0, 0.3), (0, 0, 0.5), 0.17, SHIRTS[i], torso)
    capsule("Shoulders", (0, -0.2, 0.52), (0, 0.2, 0.52), 0.07, SHIRTS[i], torso)
    capsule("Neck", (0, 0, 0.6), (0, 0, 0.68), 0.05, SKIN, torso)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.115, segments=32, ring_count=16, location=(0.01, 0, 0.8))
    hd = bpy.context.object; hd.scale = (1.05, 0.92, 1.1); hd.data.shade_smooth(); setmat(hd, SKIN); hd.parent = torso
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.122, segments=32, ring_count=16, location=(-0.02, 0, 0.84))
    hr = bpy.context.object; hr.scale = (1.08, 0.97, 0.95); hr.data.shade_smooth(); setmat(hr, HAIR); hr.parent = torso
    # 腕: 前へのばしてロープ（腰の高さ）をにぎる
    for s in (-1, 1):
        capsule("Arm", (0, s * 0.22, 0.5), (0.38, s * 0.07, 0.22), 0.05, SHIRTS[i], torso)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(0.42, s * 0.05, 0.2))
        g = bpy.context.object; g.data.shade_smooth(); setmat(g, GLOVE); g.parent = torso
    people.append((root, torso, legs))

# ロープ（3点のカーブ）
rope_m = noise_mix("Rope", (0.55, 0.45, 0.28), (0.75, 0.64, 0.42), 40.0, rough=0.95, bump=0.6)
cd = bpy.data.curves.new("Rope", "CURVE")
cd.dimensions = "3D"
cd.bevel_depth = 0.022
cd.bevel_resolution = 3
spl = cd.splines.new("BEZIER")
spl.bezier_points.add(2)
for p in spl.bezier_points:
    p.handle_left_type = p.handle_right_type = "AUTO"
rope = link(bpy.data.objects.new("Rope", cd))
rope.data.materials.append(rope_m)

# ------------------------------------------------------------ カメラ
cam_d = bpy.data.cameras.new("Cam")
cam_d.lens_unit = "FOV"
cam_d.angle = math.radians(2 * math.degrees(math.atan(math.tan(math.radians(42) / 2) * 9 / 16)))  # three.js の縦 fov 42° と同じ
cam_d.sensor_fit = "HORIZONTAL"
cam_d.clip_end = 2000
cam_d.dof.use_dof = True
cam_d.dof.aperture_fstop = 5.6
cam = link(bpy.data.objects.new("Cam", cam_d))
sc.camera = cam
target = empty("CamTarget")
tt = cam.constraints.new("TRACK_TO")
tt.target = target
tt.track_axis, tt.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
cam_d.dof.focus_object = target

# ------------------------------------------------------------ 毎フレームのキー
JOIN_Y = 0.0
for f, d in enumerate(FR, start=1):
    car.location = (d["x"], 0, 0)
    car.keyframe_insert("location", frame=f)
    for h in wheels:
        h.rotation_euler = (0, d["x"] / WR, 0)
        h.keyframe_insert("rotation_euler", frame=f)
    last = None
    for (root, torso, legs), p in zip(people, d["people"]):
        fade = max(p["fade"], 0.0)
        root.location = (p["x"], JOIN_Y, RAIL_TOP - 0.3 + 0.2 - 0.18 if False else 0.34)
        root.scale = (fade, fade, fade) if fade > 0.001 else (0.001, 0.001, 0.001)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("scale", frame=f)
        # うしろ（+x）へたおれる = ローカルの y 軸まわりに負
        torso.rotation_euler = (0, -p["lean"], 0)
        torso.keyframe_insert("rotation_euler", frame=f)
        sw = math.sin(p["walk"]) * 0.25
        legs[0].rotation_euler = (0, 0.35 + sw, 0)   # 前足（電車側）
        legs[1].rotation_euler = (0, -0.25 - sw, 0)  # うしろ足
        for lg in legs:
            lg.keyframe_insert("rotation_euler", frame=f)
        if p["fade"] > 0.5:
            last = p
    start = Vector((10.72 + d["x"], 0, 1.0))
    end = Vector(((last["x"] + 0.55) if last else start.x + 2.0, 0, 1.0 if last else 0.25))
    tension = d["pull"] > 5
    mid = (start + end) / 2 + Vector((0, 0, -0.03 if tension else -0.55))
    if not last:
        end = start + Vector((1.5, 0.3, -0.75))
        mid = start + Vector((0.8, 0.1, -0.6))
    for p, co in zip(spl.bezier_points, (start, mid, end)):
        p.co = co
        p.keyframe_insert("co", frame=f)
        p.handle_left_type = p.handle_right_type = "AUTO"
    cam.location = d["cam"]
    cam.keyframe_insert("location", frame=f)
    target.location = d["look"]
    target.keyframe_insert("location", frame=f)

# ------------------------------------------------------------ レンダー設定
r = sc.render
r.engine = "CYCLES"
r.resolution_x, r.resolution_y = EDIT["width"], EDIT["height"]
r.resolution_percentage = 30 if PREVIEW else 100
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
try:
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = -0.6
except TypeError:
    pass
c = sc.cycles
c.device = "CPU"
c.samples = 24 if PREVIEW else 64
c.use_adaptive_sampling = True
c.adaptive_threshold = 0.03
c.use_denoising = True
c.denoiser = "OPENIMAGEDENOISE"
c.max_bounces = 6
c.diffuse_bounces = 3
c.glossy_bounces = 3
c.transmission_bounces = 2
c.caustics_reflective = c.caustics_refractive = False
c.sample_clamp_indirect = 8.0
r.use_persistent_data = True

out = ROOT / "data" / ("train_preview.blend" if PREVIEW else "train.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
