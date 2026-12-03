"""ドミノ動画の Blender シーンを組み立てて domino.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度・低サンプルのプレビュー設定

物理は data/sim.json（MuJoCo）を毎フレームのキーフレームとして焼き込む。
カット割り・時間は edit.json、カメラワークはこのファイルの SHOTS で決める。
"""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector, Quaternion, Matrix, noise

ROOT = Path(__file__).resolve().parent.parent
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in ARGS


def arg(name, default):
    for a in ARGS:
        if a.startswith(f"--{name}="):
            return float(a.split("=", 1)[1])
    return default


WINDOW_W = arg("window", 900.0)
FILL_W = arg("fill", 500.0)
SUN_W = arg("sun", 5.0)
EXPOSURE = arg("exposure", 0.0)

SIM = json.load(open(ROOT / "data" / "sim.json"))
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
DOM = SIM["dominoes"]
N = len(DOM)
REC = SIM["rec_hz"]
SF = SIM["frames"]
T_SIM_END = (len(SF) - 1) / REC
CHAIN_OFF = EDIT["chain_offset"]
H0 = DOM[0]["h"]


# ---------------------------------------------------------------- 物理の再生
def sim_sample(ts, k):
    """シミュレーション時刻 ts のボディ k の (位置, 回転)"""
    ts = max(0.0, min(T_SIM_END, ts))
    f = ts * REC
    i = int(f)
    a = f - i
    j = min(i + 1, len(SF) - 1)
    p0, p1 = SF[i][k], SF[j][k]
    loc = Vector(p0[:3]).lerp(Vector(p1[:3]), a)
    q = Quaternion(p0[3:]).slerp(Quaternion(p1[3:]), a)
    return loc, q


def hit_times():
    """各ドミノが前のドミノ（1枚目はビー玉）に初めて当たった時刻"""
    out = [None] * N
    for e in sorted(SIM["events"], key=lambda e: e["t"]):
        if e["peak"] < 1e-4:
            continue
        pair = {e["a"], e["b"]}
        for i in range(N):
            prev = "marble" if i == 0 else f"d{i-1}"
            if pair == {prev, f"d{i}"} and out[i] is None:
                out[i] = e["t"]
    return out


HIT = hit_times()
IMPACT = min(e["t"] for e in SIM["events"] if {e["a"], e["b"]} == {"world", f"d{N-1}"} and e["t"] > 1)
print("hit times", [round(h, 3) for h in HIT], "impact", IMPACT)


def shot_at(tv):
    for s in EDIT["shots"]:
        if s["start"] <= tv < s["end"]:
            return s
    return EDIT["shots"][-1]


def sim_time(tv):
    s = shot_at(tv)
    if s["sim"] == "rest":
        return 0.0
    if s["sim"] == "chain":
        return max(0.0, tv - CHAIN_OFF)
    if s["sim"] == "replay":
        u = (tv - s["start"]) / (s["end"] - s["start"])
        return s["sim_from"] + u * (s["sim_to"] - s["sim_from"])
    return T_SIM_END


# ---------------------------------------------------------------- ユーティリティ
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def smoother(u):
    u = clamp(u)
    return u * u * u * (u * (6 * u - 15) + 10)


def lerp(a, b, u):
    return a + (b - a) * u


def vlerp(a, b, u):
    return Vector(a).lerp(Vector(b), u)


def dom_x(k):
    """連続インデックス k の位置（x）"""
    k = clamp(k, 0, N - 1)
    i = min(int(k), N - 2)
    a = k - i
    return lerp(DOM[i]["x"], DOM[i + 1]["x"], a)


def dom_s(k):
    return H0 * 1.5 ** k


def mat_set(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links


def box(name, size, loc, mat=None, bevel=0.0, segs=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width = bevel
        m.segments = segs
        m.limit_method = "ANGLE"
        m.harden_normals = True
        o.data.shade_smooth()
    if mat:
        mat_set(o, mat)
    return o


# ---------------------------------------------------------------- シーン初期化
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start = 1
sc.frame_end = NFR
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"

# ---------------------------------------------------------------- マテリアル
ASSET = ROOT / "assets"


def tex_node(nodes, path, colorspace="sRGB"):
    n = nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(str(path), check_existing=True)
    n.image.colorspace_settings.name = colorspace
    return n


def floor_material():
    m, nd, ln = new_mat("Floor_Oak")
    bsdf = nd["Principled BSDF"]
    tc = nd.new("ShaderNodeTexCoord")
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / 2.4, 1 / 2.4, 1)
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(90))
    ln.new(tc.outputs["Object"], mp.inputs["Vector"])
    base = "WoodFloor051_4K-JPG/WoodFloor051_4K-JPG"
    col = tex_node(nd, ASSET / f"{base}_Color.jpg")
    rough = tex_node(nd, ASSET / f"{base}_Roughness.jpg", "Non-Color")
    nrm = tex_node(nd, ASSET / f"{base}_NormalGL.jpg", "Non-Color")
    for t in (col, rough, nrm):
        ln.new(mp.outputs["Vector"], t.inputs["Vector"])
    # 少し明るく・彩度を抑えたオーク
    hsv = nd.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.72
    hsv.inputs["Value"].default_value = 1.15
    ln.new(col.outputs["Color"], hsv.inputs["Color"])
    ln.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
    # 艶（ワックス仕上げ）: ラフネスを下げる
    rm = nd.new("ShaderNodeMapRange")
    rm.inputs["To Min"].default_value = 0.26
    rm.inputs["To Max"].default_value = 0.55
    ln.new(rough.outputs["Color"], rm.inputs["Value"])
    # 細かいムラ（マクロ撮影でのテクスチャ解像度不足を補う）
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 900.0
    nz.inputs["Detail"].default_value = 1.5
    ln.new(tc.outputs["Object"], nz.inputs["Vector"])
    add = nd.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"
    add.inputs[1].default_value = 0.12
    ln.new(nz.outputs["Fac"], add.inputs[0])
    ln.new(rm.outputs["Result"], add.inputs[2])
    ln.new(add.outputs["Value"], bsdf.inputs["Roughness"])
    nm = nd.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.6
    ln.new(nrm.outputs["Color"], nm.inputs["Color"])
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.0002
    ln.new(nz.outputs["Fac"], bump.inputs["Height"])
    ln.new(nm.outputs["Normal"], bump.inputs["Normal"])
    ln.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.5
    return m


def plaster_material(name, color=(0.86, 0.855, 0.84), scale=1.5, rough=0.85):
    m, nd, ln = new_mat(name)
    bsdf = nd["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    tc = nd.new("ShaderNodeTexCoord")
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / scale,) * 3
    ln.new(tc.outputs["Object"], mp.inputs["Vector"])
    nrm = tex_node(nd, ASSET / "Plaster001_2K-JPG/Plaster001_2K-JPG_NormalGL.jpg", "Non-Color")
    nrm.projection = "BOX"
    nrm.projection_blend = 0.3
    ln.new(mp.outputs["Vector"], nrm.inputs["Vector"])
    nm = nd.new("ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = 0.25
    ln.new(nrm.outputs["Color"], nm.inputs["Color"])
    ln.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def paint_material(name, color, rough=0.35):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def metal_material(name, color, rough=0.25):
    m, nd, ln = new_mat(name)
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    return m


def domino_material(i, d):
    """黒い漆塗りのドミノ。白い目・中央線、真鍮の鋲。マスクは data/tex/dNN.png"""
    m, nd, ln = new_mat(f"Domino_{i:02d}")
    out = nd["Material Output"]
    nd.remove(nd["Principled BSDF"])
    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Generated"], sep.inputs["Vector"])
    comb = nd.new("ShaderNodeCombineXYZ")
    ln.new(sep.outputs["Y"], comb.inputs["X"])
    ln.new(sep.outputs["Z"], comb.inputs["Y"])
    img = tex_node(nd, ROOT / "data" / "tex" / f"d{i:02d}.png", "Non-Color")
    img.extension = "EXTEND"
    img.interpolation = "Linear"
    ln.new(comb.outputs["Vector"], img.inputs["Vector"])
    rgb = nd.new("ShaderNodeSeparateColor")
    ln.new(img.outputs["Color"], rgb.inputs["Color"])
    # 側面（薄い面・上下面）には目を出さない: 法線のX成分で幅面だけに制限
    geo = nd.new("ShaderNodeNewGeometry")
    vt = nd.new("ShaderNodeVectorTransform")
    vt.vector_type = "NORMAL"
    vt.convert_from = "WORLD"
    vt.convert_to = "OBJECT"
    ln.new(geo.outputs["Normal"], vt.inputs["Vector"])
    nsep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(vt.outputs["Vector"], nsep.inputs["Vector"])
    nabs = nd.new("ShaderNodeMath")
    nabs.operation = "ABSOLUTE"
    ln.new(nsep.outputs["X"], nabs.inputs[0])
    face = nd.new("ShaderNodeMath")
    face.operation = "GREATER_THAN"
    face.inputs[1].default_value = 0.9
    ln.new(nabs.outputs[0], face.inputs[0])
    paint = nd.new("ShaderNodeMath")
    paint.operation = "MULTIPLY"
    ln.new(rgb.outputs["Red"], paint.inputs[0])
    ln.new(face.outputs[0], paint.inputs[1])
    brass = nd.new("ShaderNodeMath")
    brass.operation = "MULTIPLY"
    ln.new(rgb.outputs["Green"], brass.inputs[0])
    ln.new(face.outputs[0], brass.inputs[1])

    # ベース: 黒の漆（クリアコート）＋指紋のような微妙なムラ
    base = nd.new("ShaderNodeBsdfPrincipled")
    base.inputs["Base Color"].default_value = (0.006, 0.006, 0.007, 1)
    base.inputs["Coat Weight"].default_value = 1.0
    base.inputs["Coat IOR"].default_value = 1.5
    smudge = nd.new("ShaderNodeTexNoise")
    smudge.inputs["Scale"].default_value = 3.0 / d["h"] * 0.05
    smudge.inputs["Detail"].default_value = 2
    smudge.inputs["Roughness"].default_value = 0.65
    ln.new(tc.outputs["Object"], smudge.inputs["Vector"])
    cr = nd.new("ShaderNodeMapRange")
    cr.inputs["From Min"].default_value = 0.35
    cr.inputs["From Max"].default_value = 0.75
    cr.inputs["To Min"].default_value = 0.02
    cr.inputs["To Max"].default_value = 0.14
    ln.new(smudge.outputs["Fac"], cr.inputs["Value"])
    ln.new(cr.outputs["Result"], base.inputs["Coat Roughness"])
    base.inputs["Roughness"].default_value = 0.3

    white = nd.new("ShaderNodeBsdfPrincipled")
    white.inputs["Base Color"].default_value = (0.82, 0.79, 0.72, 1)
    white.inputs["Roughness"].default_value = 0.42
    metal = nd.new("ShaderNodeBsdfPrincipled")
    metal.inputs["Base Color"].default_value = (0.92, 0.72, 0.38, 1)
    metal.inputs["Metallic"].default_value = 1.0
    metal.inputs["Roughness"].default_value = 0.22

    # 彫り込み（バンプ）: 距離はドミノの大きさに比例
    bump = nd.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.004 * d["h"]
    bump.inputs["Strength"].default_value = 1.0
    bh = nd.new("ShaderNodeMath")
    bh.operation = "MULTIPLY"
    ln.new(rgb.outputs["Blue"], bh.inputs[0])
    ln.new(face.outputs[0], bh.inputs[1])
    inv = nd.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    ln.new(face.outputs[0], inv.inputs[1])
    hsum = nd.new("ShaderNodeMath")
    hsum.operation = "ADD"
    ln.new(bh.outputs[0], hsum.inputs[0])
    ln.new(inv.outputs[0], hsum.inputs[1])
    ln.new(hsum.outputs[0], bump.inputs["Height"])
    for b in (base, white, metal):
        ln.new(bump.outputs["Normal"], b.inputs["Normal"])
    ln.new(bump.outputs["Normal"], base.inputs["Coat Normal"])

    mix1 = nd.new("ShaderNodeMixShader")
    ln.new(paint.outputs[0], mix1.inputs["Fac"])
    ln.new(base.outputs[0], mix1.inputs[1])
    ln.new(white.outputs[0], mix1.inputs[2])
    mix2 = nd.new("ShaderNodeMixShader")
    ln.new(brass.outputs[0], mix2.inputs["Fac"])
    ln.new(mix1.outputs[0], mix2.inputs[1])
    ln.new(metal.outputs[0], mix2.inputs[2])
    ln.new(mix2.outputs[0], out.inputs["Surface"])
    return m


def glass_material():
    m, nd, ln = new_mat("MarbleGlass")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.92, 0.97, 0.98, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.0
    b.inputs["IOR"].default_value = 1.52
    return m


# ---------------------------------------------------------------- 部屋
ROOM = dict(x0=-3.2, x1=12.0, y0=-6.5, y1=2.6, h=3.6)
WALL_T = 0.2
mat_floor = floor_material()
mat_wall = plaster_material("WallPlaster")
mat_trim = paint_material("TrimWhite", (0.88, 0.875, 0.86), 0.3)
mat_door = paint_material("DoorPaint", (0.74, 0.745, 0.74), 0.32)
mat_brushed = metal_material("BrushedSteel", (0.75, 0.75, 0.74), 0.3)

cx, cy = (ROOM["x0"] + ROOM["x1"]) / 2, (ROOM["y0"] + ROOM["y1"]) / 2
bpy.ops.mesh.primitive_plane_add(size=1, location=(cx, cy, 0))
floor = bpy.context.object
floor.name = "Floor"
floor.scale = (ROOM["x1"] - ROOM["x0"] + 1, ROOM["y1"] - ROOM["y0"] + 1, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
mat_set(floor, mat_floor)

H = ROOM["h"]
# 奥の壁（窓3つ）
WINDOWS = [(0.4, 1.7), (3.9, 1.7), (7.4, 1.7)]  # (中心x, 幅)
WIN_Z0, WIN_Z1 = 0.5, 3.05
xs = [ROOM["x0"] - WALL_T]
for wx, ww in WINDOWS:
    xs += [wx - ww / 2, wx + ww / 2]
xs.append(ROOM["x1"] + WALL_T)
yb = ROOM["y1"] + WALL_T / 2
for k in range(0, len(xs), 2):
    a, b = xs[k], xs[k + 1]
    box("BackWall", (b - a, WALL_T, H), ((a + b) / 2, yb, H / 2), mat_wall)
for wx, ww in WINDOWS:
    box("BackWallSill", (ww, WALL_T, WIN_Z0), (wx, yb, WIN_Z0 / 2), mat_wall)
    box("BackWallHead", (ww, WALL_T, H - WIN_Z1), (wx, yb, (H + WIN_Z1) / 2), mat_wall)
    # 窓枠と桟
    ft = 0.06
    fy = ROOM["y1"] + 0.06
    for (sx, sz, px, pz) in [
        (ww, ft, wx, WIN_Z0 + ft / 2), (ww, ft, wx, WIN_Z1 - ft / 2),
        (ft, WIN_Z1 - WIN_Z0, wx - ww / 2 + ft / 2, (WIN_Z0 + WIN_Z1) / 2),
        (ft, WIN_Z1 - WIN_Z0, wx + ww / 2 - ft / 2, (WIN_Z0 + WIN_Z1) / 2),
        (0.035, WIN_Z1 - WIN_Z0, wx, (WIN_Z0 + WIN_Z1) / 2),
        (ww, 0.035, wx, WIN_Z0 + (WIN_Z1 - WIN_Z0) * 0.62),
    ]:
        box("WindowFrame", (sx, 0.09, sz), (px, fy, pz), mat_trim, bevel=0.004)
    # 窓台
    box("WindowSill", (ww + 0.12, 0.2, 0.035), (wx, ROOM["y1"] - 0.02, WIN_Z0 - 0.0175), mat_trim, bevel=0.006)

box("LeftWall", (WALL_T, ROOM["y1"] - ROOM["y0"] + 2 * WALL_T, H), (ROOM["x0"] - WALL_T / 2, cy, H / 2), mat_wall)
box("RightWall", (WALL_T, ROOM["y1"] - ROOM["y0"] + 2 * WALL_T, H), (ROOM["x1"] + WALL_T / 2, cy, H / 2), mat_wall)
box("FrontWall", (ROOM["x1"] - ROOM["x0"] + 2 * WALL_T, WALL_T, H), (cx, ROOM["y0"] - WALL_T / 2, H / 2), mat_wall)
# 幅木
BB_H, BB_T = 0.09, 0.015
box("Baseboard", (ROOM["x1"] - ROOM["x0"], BB_T, BB_H), (cx, ROOM["y1"] - BB_T / 2, BB_H / 2), mat_trim, bevel=0.003)
box("Baseboard", (ROOM["x1"] - ROOM["x0"], BB_T, BB_H), (cx, ROOM["y0"] + BB_T / 2, BB_H / 2), mat_trim, bevel=0.003)
box("Baseboard", (BB_T, ROOM["y1"] - ROOM["y0"], BB_H), (ROOM["x0"] + BB_T / 2, cy, BB_H / 2), mat_trim, bevel=0.003)
box("Baseboard", (BB_T, ROOM["y1"] - ROOM["y0"], BB_H), (ROOM["x1"] - BB_T / 2, cy, BB_H / 2), mat_trim, bevel=0.003)

# 右の壁: パネルドアとチェスト（冒頭の奥に見える）
RX = ROOM["x1"]
DOOR_Y, DOOR_W, DOOR_H = 0.9, 0.95, 2.15
box("DoorCasing", (0.03, DOOR_W + 0.16, DOOR_H + 0.08), (RX - 0.015, DOOR_Y, (DOOR_H + 0.08) / 2), mat_trim, bevel=0.005)
box("Door", (0.045, DOOR_W, DOOR_H), (RX - 0.04, DOOR_Y, DOOR_H / 2), mat_door, bevel=0.004)
for (pz, ph) in [(0.25 + 0.5, 1.0), (1.42 + 0.33, 0.62)]:
    for py in (-0.22, 0.22):
        box("DoorPanel", (0.012, 0.34, ph), (RX - 0.066, DOOR_Y + py, pz), mat_door, bevel=0.006)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, location=(RX - 0.11, DOOR_Y - DOOR_W / 2 + 0.09, 1.0))
knob = bpy.context.object
knob.data.shade_smooth()
mat_set(knob, mat_brushed)
box("KnobRose", (0.05, 0.06, 0.06), (RX - 0.07, DOOR_Y - DOOR_W / 2 + 0.09, 1.0), mat_brushed, bevel=0.01, segs=4)

CH_Y, CH_W, CH_D, CH_H = -1.6, 1.2, 0.45, 0.82
box("Chest", (CH_D, CH_W, CH_H), (RX - CH_D / 2 - 0.02, CH_Y, CH_H / 2 + 0.05), mat_trim, bevel=0.008)
box("ChestTop", (CH_D + 0.02, CH_W + 0.02, 0.03), (RX - CH_D / 2 - 0.02, CH_Y, CH_H + 0.065), mat_trim, bevel=0.006)
for k in range(3):
    dz = 0.12 + 0.05 + k * 0.255
    box("Drawer", (0.02, CH_W - 0.04, 0.235), (RX - CH_D - 0.03, CH_Y, dz + 0.1175), mat_trim, bevel=0.005)
    box("Handle", (0.02, 0.16, 0.014), (RX - CH_D - 0.05, CH_Y, dz + 0.2), mat_brushed, bevel=0.005)
box("ChestPlinth", (CH_D - 0.06, CH_W - 0.06, 0.05), (RX - CH_D / 2, CH_Y, 0.025), mat_trim)
# 花瓶（白い陶器）
bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.26, location=(RX - 0.25, CH_Y - 0.35, CH_H + 0.08 + 0.13))
vase = bpy.context.object
vase.modifiers.new("bev", "BEVEL").width = 0.02
vase.modifiers["bev"].segments = 4
vase.data.shade_smooth()
mat_set(vase, paint_material("Ceramic", (0.9, 0.89, 0.86), 0.15))

# ---------------------------------------------------------------- ドミノとビー玉
dom_objs = []
for i, d in enumerate(DOM):
    o = box(f"Domino_{i:02d}", (d["t"], d["w"], d["h"]), (d["x"], 0, d["h"] / 2), bevel=0.09 * d["t"], segs=3)
    o.modifiers["bevel"].limit_method = "NONE"
    mat_set(o, domino_material(i, d))
    o.rotation_mode = "QUATERNION"
    dom_objs.append(o)

MR = SIM["marble_r"]
bpy.ops.mesh.primitive_uv_sphere_add(radius=MR, segments=64, ring_count=32, location=(0, 0, MR))
marble = bpy.context.object
marble.name = "Marble"
marble.data.shade_smooth()
mat_set(marble, glass_material())
marble.rotation_mode = "QUATERNION"
# 中の色ガラスの帯（キャッツアイ）
for k, col in enumerate([(0.05, 0.25, 0.9), (0.95, 0.45, 0.08), (0.05, 0.55, 0.35)]):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    rib = bpy.context.object
    rib.name = f"MarbleRibbon{k}"
    rib.scale = (MR * 1.35, MR * 0.38, 1)
    rib.rotation_euler = (0, math.radians(90), math.radians(60 * k))
    bpy.ops.object.transform_apply(location=False, scale=True, rotation=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=24)
    bpy.ops.object.mode_set(mode="OBJECT")
    tw = rib.modifiers.new("twist", "SIMPLE_DEFORM")
    tw.deform_method = "TWIST"
    tw.angle = math.radians(200)
    tw.deform_axis = "Z"
    so = rib.modifiers.new("solid", "SOLIDIFY")
    so.thickness = MR * 0.06
    rib.data.shade_smooth()
    m, nd, ln = new_mat(f"Ribbon{k}")
    b = nd["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = 0.2
    # ガラス越しの光（コースティクス）を切っているので、色が沈まないよう少し自己発光させる
    b.inputs["Emission Color"].default_value = (*col, 1)
    b.inputs["Emission Strength"].default_value = 0.9
    mat_set(rib, m)
    rib.parent = marble

# ---------------------------------------------------------------- アニメーション（物理の焼き込み）
CUT_FRAMES = set()
for s in EDIT["shots"]:
    CUT_FRAMES.add(int(round(s["end"] * FPS)))  # 各カットの最終フレーム


def tv_of(f):
    return (f - 1) / FPS


bodies = dom_objs + [marble]
for f in range(1, NFR + 1):
    ts = sim_time(tv_of(f))
    for k, o in enumerate(bodies):
        loc, q = sim_sample(ts, k)
        o.location = loc
        o.rotation_quaternion = q
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_quaternion", frame=f)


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


def set_cut_constant(obj):
    for fc in fcurves_of(obj):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT" if int(round(kp.co[0])) in CUT_FRAMES else "LINEAR"


for o in bodies:
    set_cut_constant(o)

# ---------------------------------------------------------------- カメラ
def look(cam, loc, target, roll=0.0):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat("-Z", "Y")
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = q


def shake(tv, t0, amp, decay=2.2, freq=13.0, seed=0.0):
    """t0 で始まり減衰する手持ち風の揺れ（位置オフセット）"""
    if tv < t0:
        return Vector((0, 0, 0))
    e = amp * math.exp(-decay * (tv - t0))
    p = Vector((tv * freq, seed, 0.0))
    return Vector((noise.noise(p), noise.noise(p + Vector((17.3, 0, 0))), noise.noise(p + Vector((0, 31.7, 0))))) * e


def handheld(tv, amp, freq=0.35, seed=0.0):
    """ごくわずかな浮遊感（ドリーの微振動）"""
    p = Vector((tv * freq, seed, 3.3))
    return Vector((noise.noise(p), noise.noise(p + Vector((5.1, 0, 0))), noise.noise(p + Vector((0, 9.7, 0)))))*amp


def marble_x(ts):
    return sim_sample(ts, N)[0].x


TV_IMPACT = CHAIN_OFF + IMPACT
X12 = DOM[-1]["x"]
X0 = DOM[0]["x"]


class Damped:
    """臨界減衰のスムーザー（カメラの追従用）"""

    def __init__(self, x, tau):
        self.x, self.v, self.tau = x, 0.0, tau

    def step(self, target, dt):
        w = 2.0 / self.tau
        a = w * w * (target - self.x) - 2 * w * self.v
        self.v += a * dt
        self.x += self.v * dt
        return self.x


def wave_index(ts):
    """ts 時点で「いま倒れている」ドミノの連続インデックス"""
    pts = [(HIT[i], i) for i in range(N) if HIT[i] is not None]
    if ts <= pts[0][0]:
        return 0.0
    for (t0, i0), (t1, i1) in zip(pts, pts[1:]):
        if ts < t1:
            return i0 + (ts - t0) / (t1 - t0)
    return float(N - 1)


# ショットごとのカメラ関数: (tv, u) -> dict(loc, target, lens, focus, fstop, roll)
def cam_A1(tv, u):
    # 1枚目のマクロ。手前やや左から、奥に大きなドミノがぼけて並ぶ
    d = DOM[0]
    c = Vector((d["x"], 0, d["h"] * 0.5))
    ang = math.radians(lerp(198, 207, smooth(u)))
    el = math.radians(6)
    r = lerp(0.075, 0.062, smooth(u))
    loc = c + Vector((math.cos(ang) * math.cos(el), math.sin(ang) * math.cos(el), math.sin(el))) * r
    tgt = c + Vector((0.02, 0.0, 0.009))
    face = c - Vector((d["t"] * 0.5, 0, 0))
    return dict(loc=loc + handheld(tv, 0.0003), target=tgt, lens=55, focus=(face - loc).length, fstop=3.5)


def cam_A2(tv, u):
    # 巨大なドミノを足元から見上げる
    loc = vlerp((X12 - 1.25, -1.05, 0.05), (X12 - 1.1, -0.95, 0.045), smooth(u))
    tgt = vlerp((X12 + 0.05, 0, 1.25), (X12 + 0.05, 0, 1.4), smooth(u))
    return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=15, focus=(Vector((X12 - 0.15, -0.2, 1.0)) - loc).length, fstop=5.6)


def cam_B(tv, u):
    k = lerp(0.6, 11.55, smoother(u))
    s = dom_s(k)
    x = dom_x(k)
    off = Vector((-0.75, -1.0, 0.42)).normalized() * 2.5 * s
    loc = Vector((x, 0, 0)) + off + Vector((0, 0, 0.05 * s))
    tgt = Vector((x + 0.55 * s, 0, 0.42 * s))
    focus = (Vector((x + 0.25 * s, 0, 0.5 * s)) - loc).length
    return dict(loc=loc + handheld(tv, 0.02 * s), target=tgt, lens=35, focus=focus, fstop=4.0)


def cam_C1(tv, u):
    # 斜め後ろ上から1枚目にピント、奥へ大きくなる列
    S = lerp(0.075, 0.062, smooth(u))
    c = Vector((X0 + 0.003, 0, 0.006))
    d = Vector((-1.0, -0.45, 0.62)).normalized()
    loc = c + d * S
    tgt = c + Vector((0.025, 0.004, 0.004))
    return dict(loc=loc + handheld(tv, 0.0003), target=tgt, lens=35, focus=(c - loc).length, fstop=4.0)


def cam_C2(tv, u):
    loc = vlerp((X12 - 1.95, -1.4, 0.13), (X12 - 1.75, -1.22, 0.11), smooth(u))
    tgt = vlerp((X12 + 0.1, 0, 1.15), (X12 + 0.1, 0, 1.45), smooth(u))
    focus = (Vector((X12 - 0.15, -0.3, 0.9)) - loc).length
    return dict(loc=loc + handheld(tv, 0.004), target=tgt, lens=17, focus=focus, fstop=5.6)


D_STATE = {}


def cam_D(tv, u):
    ts = max(0.0, tv - CHAIN_OFF)
    hit0 = HIT[0]
    # 追う点: 衝突前はビー玉、衝突後は倒れている波面
    if ts < hit0:
        fx = marble_x(ts)
        k = 0.0
    else:
        k = wave_index(ts)
        fx = dom_x(k)
    st = D_STATE.setdefault("s", (Damped(fx, 0.35), Damped(k, 0.45)))
    if ts < hit0:
        # 衝突までは転がるビー玉にぴったり追従（スムーザーの状態も合わせておく）
        st[0].x, st[0].v = fx, 0.45
        st[1].x, st[1].v = 0.0, 0.0
        ks = 0.0
    else:
        fx = st[0].step(fx, 1 / FPS)
        ks = st[1].step(k, 1 / FPS)
    s = dom_s(ks + 0.6)
    off = Vector((-0.45, -1.0, 0.33)).normalized() * 3.0 * s
    loc = Vector((fx, 0, 0)) + off
    tgt = Vector((fx + (0.2 if ts < hit0 else 0.9) * s, 0, 0.35 * s))
    fpt = Vector((marble_x(ts), 0, MR)) if ts < hit0 else Vector((fx + 0.5 * s, 0, 0.3 * s))
    focus = (fpt - loc).length
    return dict(loc=loc + handheld(tv, 0.03 * s), target=tgt, lens=38, focus=focus, fstop=5.6)


def cam_E(tv, u):
    loc = vlerp((X12 + 3.25, -2.2, 0.36), (X12 + 3.0, -2.0, 0.33), smooth(u))
    tgt = Vector((X12 - 0.5, 0, 0.8))
    loc = loc + shake(tv, TV_IMPACT, 0.07, decay=3.0, freq=16) + handheld(tv, 0.01)
    focus = (Vector((X12 + 0.3, 0, 0.8)) - loc).length
    return dict(loc=loc, target=tgt + shake(tv, TV_IMPACT, 0.05, decay=3.0, freq=14, seed=4), lens=22, focus=focus, fstop=5.6)


def cam_F(tv, u):
    s = shot_by_id["F_replay"]
    # スロー再生中の衝突時刻（映像時間）
    t_imp = s["start"] + (IMPACT - s["sim_from"]) / (s["sim_to"] - s["sim_from"]) * (s["end"] - s["start"])
    loc = vlerp((X12 + 1.25, -2.35, 0.07), (X12 + 1.1, -2.15, 0.065), smooth(u))
    loc = loc + shake(tv, t_imp, 0.03, decay=2.0, freq=6)
    tgt = Vector((X12 + 1.05, 0, 0.42))
    return dict(loc=loc, target=tgt, lens=28, focus=(Vector((X12 + 1.0, 0, 0.2)) - loc).length, fstop=4.0)


def cam_G1(tv, u):
    # 倒れた巨大ドミノの先端側から、列を振り返る（G2 の逆向き）
    loc = vlerp((X12 + 3.5, -0.95, 2.35), (X12 + 2.75, -0.62, 1.45), smoother(u))
    tgt = vlerp((X12 - 0.6, 0, 0.0), (X12 - 1.5, 0, 0.12), smoother(u))
    focus = (Vector((X12 + 0.9, 0, 0.15)) - loc).length
    return dict(loc=loc + handheld(tv, 0.006), target=tgt, lens=24, focus=focus, fstop=6.3)


def cam_G2(tv, u):
    # 1枚目の真上付近から、列全体が縦に収まるまで引いていく（Powers of Ten 風）
    e = smoother(clamp(u / 0.92))
    S0, S1 = 0.05, 4.1
    S = S0 * (S1 / S0) ** e
    xm = X12 * 0.62
    c = Vector((lerp(X0 + 0.004, xm, (S - S0) / (S1 - S0)), 0, 0))
    d = Vector((-1.0, -0.22, 0.78)).normalized()
    loc = c + d * S
    return dict(loc=loc + handheld(tv, 0.01 * S), target=c, lens=24, focus=S * 0.98, fstop=lerp(4.0, 8.0, e))


shot_by_id = {s["id"]: s for s in EDIT["shots"]}
CAMS = {"A1_tiny": cam_A1, "A2_giant": cam_A2, "B_dolly": cam_B, "C1_tiny": cam_C1, "C2_giant": cam_C2, "D_chain": cam_D,
        "E_final": cam_E, "F_replay": cam_F, "G1_aerial": cam_G1, "G2_outro": cam_G2}

for s in EDIT["shots"]:
    cd = bpy.data.cameras.new(f"Cam_{s['id']}")
    cd.sensor_fit = "AUTO"
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.dof.aperture_blades = 7
    cd.dof.aperture_rotation = math.radians(10)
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
    m = sc.timeline_markers.new(s["id"], frame=f0)
    m.camera = cam
    if f0 == 1:
        sc.camera = cam

# ---------------------------------------------------------------- ライティング
SUN_EL, SUN_AZ = 34.0, 205.0  # 太陽の高度・方位（+X から反時計回り）。奥の窓から差し込む
sun_dir = Vector((math.cos(math.radians(SUN_AZ - 180)) * math.cos(math.radians(SUN_EL)),
                  math.sin(math.radians(SUN_AZ - 180)) * math.cos(math.radians(SUN_EL)),
                  math.sin(math.radians(SUN_EL))))  # 光源の方向（太陽のある方）
sund = bpy.data.lights.new("Sun", "SUN")
sund.energy = SUN_W
sund.angle = math.radians(1.2)
sund.color = (1.0, 0.95, 0.88)
sun = bpy.data.objects.new("Sun", sund)
sc.collection.objects.link(sun)
sun.rotation_mode = "QUATERNION"
sun.rotation_quaternion = (-sun_dir).to_track_quat("-Z", "Y")

world = bpy.data.worlds.new("World")
sc.world = world
world.use_nodes = True
wn, wl = world.node_tree.nodes, world.node_tree.links
bg = wn["Background"]
sky = wn.new("ShaderNodeTexSky")
sky.sky_type = "NISHITA"
sky.sun_disc = False
sky.sun_elevation = math.radians(SUN_EL)
sky.sun_rotation = math.radians(SUN_AZ - 90)
sky.altitude = 200
sky.air_density = 1.0
sky.dust_density = 1.5
wl.new(sky.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.22

# 天井
ceil = box("Ceiling", (ROOM["x1"] - ROOM["x0"] + 0.4, ROOM["y1"] - ROOM["y0"] + 0.4, 0.2), (cx, cy, H + 0.1), plaster_material("CeilingPlaster", (0.9, 0.9, 0.89), 2.0, 0.9))
# 窓からの天空光（窓の開口に置いたエリアライト。カメラには映らない）
for wx, ww in WINDOWS:
    wl_ = bpy.data.lights.new("WindowLight", "AREA")
    wl_.shape = "RECTANGLE"
    wl_.size, wl_.size_y = ww - 0.1, WIN_Z1 - WIN_Z0 - 0.1
    wl_.energy = WINDOW_W
    wl_.color = (0.93, 0.96, 1.0)
    wo = bpy.data.objects.new("WindowLight", wl_)
    wo.location = (wx, ROOM["y1"] + 0.12, (WIN_Z0 + WIN_Z1) / 2)
    wo.rotation_euler = (math.radians(90), 0, 0)  # -Z が -Y（部屋の内側）を向く
    wo.visible_camera = False
    wo.visible_glossy = False
    sc.collection.objects.link(wo)
# 天井からの照り返しを模したごく弱い補助光
fill = bpy.data.lights.new("Fill", "AREA")
fill.shape = "RECTANGLE"
fill.size, fill.size_y = 12.0, 7.0
fill.energy = FILL_W
fill.color = (1.0, 0.98, 0.96)
fo = bpy.data.objects.new("Fill", fill)
fo.location = (cx + 1.0, cy + 1.0, H - 0.05)
fo.visible_camera = False
fo.visible_glossy = False
sc.collection.objects.link(fo)

# ---------------------------------------------------------------- レンダー設定
r = sc.render
r.engine = "CYCLES"
r.resolution_x, r.resolution_y = EDIT["width"], EDIT["height"]
r.resolution_percentage = 30 if PREVIEW else 100
r.use_motion_blur = True
r.motion_blur_shutter = 0.5
r.motion_blur_position = "START"
r.film_transparent = False
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "8"
r.use_persistent_data = True
cy_ = sc.cycles
cy_.device = "CPU"
cy_.samples = 12 if PREVIEW else 6
cy_.use_adaptive_sampling = True
cy_.adaptive_threshold = 0.05
cy_.use_denoising = True
cy_.denoiser = "OPENIMAGEDENOISE"
cy_.denoising_input_passes = "RGB_ALBEDO_NORMAL"
cy_.denoising_prefilter = "ACCURATE"
cy_.max_bounces = 5
cy_.diffuse_bounces = 1
cy_.glossy_bounces = 2
cy_.transmission_bounces = 4
cy_.transparent_max_bounces = 2
cy_.volume_bounces = 0
cy_.caustics_reflective = False
cy_.caustics_refractive = False
cy_.blur_glossy = 1.0
cy_.sample_clamp_indirect = 6.0
cy_.use_light_tree = True
cy_.filter_width = 1.5
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except TypeError:
    pass
sc.view_settings.exposure = EXPOSURE

# コンポジット: 軽いブルーム
sc.use_nodes = True
nt = sc.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
rl = nt.nodes.new("CompositorNodeRLayers")
gl = nt.nodes.new("CompositorNodeGlare")
gl.glare_type = "FOG_GLOW"
gl.quality = "HIGH"
gl.mix = -0.9
gl.threshold = 0.9
gl.size = 8
comp = nt.nodes.new("CompositorNodeComposite")
nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
nt.links.new(gl.outputs["Image"], comp.inputs["Image"])

out = ROOT / "data" / ("domino_preview.blend" if PREVIEW else "domino.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
