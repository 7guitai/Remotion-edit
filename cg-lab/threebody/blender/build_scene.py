"""「3つの星を、重力だけで動かすと？」の Blender シーンを組み立てて data/threebody.blend に保存する。

  blender -b -P blender/build_scene.py              # 本番設定
  blender -b -P blender/build_scene.py -- --preview # 低解像度のプレビュー設定

宇宙（星空と星雲）に、重力の強さを表す網目のシート（星の下がへこむ）。星は光る球で、通った道を光の軌跡で残す。
星の動きは sim/threebody.py の計算結果（plan.py で動画の時刻に対応づけ）を毎フレームのキーフレームとして焼き込む。
場面: 2体の楕円（two）→ ピタゴラスの三体問題（pyth）→ 8の字解（eight）。
Remotion 用に、各フレームの星の画面上の位置を data/screen.json に書き出す。
"""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector, Quaternion, noise

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = "--preview" in ARGS


def arg(name, default):
    for a in ARGS:
        if a.startswith(f"--{name}="):
            return float(a.split("=", 1)[1])
    return default


SPP = int(arg("spp", 48))
EDIT = plan.EDIT
FPS = EDIT["fps"]
NFR = int(round(EDIT["duration"] * FPS))
W, H = EDIT["width"], EDIT["height"]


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


def tv_of(f):
    return (f - 1) / FPS


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nd = m.node_tree.nodes
    for n in list(nd):
        nd.remove(n)
    return m, nd, m.node_tree.links


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, NFR
sc.render.fps = FPS

# ---------------------------------------------------------------- 場面ごとの設定
# K: へこみの深さの係数（質量に掛ける）、E: へこみのなだらかさ、LIFT: 星をシートから浮かせる高さ
SCN = {
    "two":   dict(K=0.10, E=0.24, rad=[0.085, 0.068], col=[(1.0, 0.78, 0.36), (0.45, 0.68, 1.0)], trail_r=0.011),
    "pyth":  dict(K=0.05, E=0.30, rad=[0.082, 0.092, 0.102],
                  col=[(1.0, 0.42, 0.22), (1.0, 0.80, 0.34), (0.42, 0.66, 1.0)], trail_r=0.013),
    "eight": dict(K=0.075, E=0.16, rad=[0.052, 0.052, 0.052],
                  col=[(1.0, 0.42, 0.22), (1.0, 0.80, 0.34), (0.42, 0.66, 1.0)], trail_r=0.0075),
}
LIFT = 0.10


def depth(sname, pts, starpos, m):
    """シートの高さ（星の位置 starpos [n,2]・質量 m で、点 pts [...,2] の高さ）"""
    c = SCN[sname]
    z = np.zeros(pts.shape[:-1])
    for i in range(len(m)):
        d2 = ((pts - starpos[i]) ** 2).sum(-1)
        z -= c["K"] * m[i] / np.sqrt(d2 + c["E"] ** 2)
    return z


def star_z(sname, P, m):
    """星の高さ [n]: 自分の位置でのシートの高さ + 浮かせる分"""
    return depth(sname, P, P, m) + LIFT + np.array(SCN[sname]["rad"])


# ---------------------------------------------------------------- 背景（星空と淡い星雲）: カメラから見えるときだけ
world = bpy.data.worlds.new("Space")
sc.world = world
world.use_nodes = True
wn, wl = world.node_tree.nodes, world.node_tree.links
for n in list(wn):
    wn.remove(n)
wout = wn.new("ShaderNodeOutputWorld")
tc = wn.new("ShaderNodeTexCoord")


def starlayer(scale, size, power, gain):
    vo = wn.new("ShaderNodeTexVoronoi")
    vo.voronoi_dimensions = "3D"
    vo.feature = "F1"
    vo.inputs["Scale"].default_value = scale
    vo.inputs["Randomness"].default_value = 1.0
    wl.new(tc.outputs["Generated"], vo.inputs["Vector"])
    dot = wn.new("ShaderNodeMapRange")
    dot.inputs["From Min"].default_value = 0.0
    dot.inputs["From Max"].default_value = size
    dot.inputs["To Min"].default_value = 1.0
    dot.inputs["To Max"].default_value = 0.0
    wl.new(vo.outputs["Distance"], dot.inputs["Value"])
    sep = wn.new("ShaderNodeSeparateColor")
    wl.new(vo.outputs["Color"], sep.inputs["Color"])
    pw = wn.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = power
    wl.new(sep.outputs["Red"], pw.inputs[0])
    mul = wn.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    wl.new(dot.outputs["Result"], mul.inputs[0])
    wl.new(pw.outputs["Value"], mul.inputs[1])
    g = wn.new("ShaderNodeMath")
    g.operation = "MULTIPLY"
    g.inputs[1].default_value = gain
    wl.new(mul.outputs["Value"], g.inputs[0])
    # 星の色: 青白〜橙を少しだけ
    tint = wn.new("ShaderNodeValToRGB")
    tint.color_ramp.elements[0].color = (1.0, 0.82, 0.66, 1)
    tint.color_ramp.elements[1].color = (0.72, 0.84, 1.0, 1)
    wl.new(sep.outputs["Green"], tint.inputs["Fac"])
    col = wn.new("ShaderNodeMix")
    col.data_type = "RGBA"
    col.blend_type = "MULTIPLY"
    col.inputs["Factor"].default_value = 1.0
    wl.new(tint.outputs["Color"], col.inputs[6])
    wl.new(g.outputs["Value"], col.inputs[7])
    return col.outputs[2]


s1 = starlayer(260.0, 0.07, 7.0, 6.0)
s2 = starlayer(90.0, 0.045, 14.0, 30.0)
# 星雲: ノイズを紫〜青の色にして、ごく薄く
nz = wn.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 1.6
nz.inputs["Detail"].default_value = 10.0
nz.inputs["Roughness"].default_value = 0.62
wl.new(tc.outputs["Generated"], nz.inputs["Vector"])
nr = wn.new("ShaderNodeValToRGB")
nr.color_ramp.elements[0].position = 0.45
nr.color_ramp.elements[0].color = (0, 0, 0, 1)
nr.color_ramp.elements[1].position = 0.85
nr.color_ramp.elements[1].color = (0.10, 0.05, 0.22, 1)
e_mid = nr.color_ramp.elements.new(0.66)
e_mid.color = (0.02, 0.035, 0.09, 1)
wl.new(nz.outputs["Fac"], nr.inputs["Fac"])
add1 = wn.new("ShaderNodeMix")
add1.data_type = "RGBA"
add1.blend_type = "ADD"
add1.inputs["Factor"].default_value = 1.0
wl.new(s1, add1.inputs[6])
wl.new(s2, add1.inputs[7])
add2 = wn.new("ShaderNodeMix")
add2.data_type = "RGBA"
add2.blend_type = "ADD"
add2.inputs["Factor"].default_value = 1.0
wl.new(add1.outputs[2], add2.inputs[6])
wl.new(nr.outputs["Color"], add2.inputs[7])
bg = wn.new("ShaderNodeBackground")
wl.new(add2.outputs[2], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.0
black = wn.new("ShaderNodeBackground")
black.inputs["Color"].default_value = (0, 0, 0, 1)
lp = wn.new("ShaderNodeLightPath")
wmix = wn.new("ShaderNodeMixShader")
wl.new(lp.outputs["Is Camera Ray"], wmix.inputs["Fac"])
wl.new(black.outputs["Background"], wmix.inputs[1])
wl.new(bg.outputs["Background"], wmix.inputs[2])
wl.new(wmix.outputs["Shader"], wout.inputs["Surface"])

# ---------------------------------------------------------------- へこみの中心（3つ）: 位置 = 星、scale.x = K·質量、scale.y = E
wells = []
for i in range(3):
    e = bpy.data.objects.new(f"Well{i}", None)
    sc.collection.objects.link(e)
    wells.append(e)

# ---------------------------------------------------------------- 重力のシート（網目）: ジオメトリノードで3つのへこみを足す
SHEET = 24.0
NSUB = 360 if PREVIEW else 720
bpy.ops.mesh.primitive_grid_add(x_subdivisions=NSUB, y_subdivisions=NSUB, size=2 * SHEET)
sheet = bpy.context.object
sheet.name = "Sheet"
def wellz_group():
    """位置 → シートの高さ（3つのへこみの和）。シート・軌跡・ガイドで共通に使う"""
    g = bpy.data.node_groups.new("WellZ", "GeometryNodeTree")
    g.interface.new_socket("Position", in_out="INPUT", socket_type="NodeSocketVector")
    g.interface.new_socket("Z", in_out="OUTPUT", socket_type="NodeSocketFloat")
    N_, L_ = g.nodes, g.links
    gi, go = N_.new("NodeGroupInput"), N_.new("NodeGroupOutput")
    acc = None
    for i in range(3):
        oi = N_.new("GeometryNodeObjectInfo")
        oi.inputs["Object"].default_value = wells[i]
        oi.transform_space = "ORIGINAL"
        sl = N_.new("ShaderNodeSeparateXYZ")
        L_.new(oi.outputs["Scale"], sl.inputs["Vector"])
        d = N_.new("ShaderNodeVectorMath")
        d.operation = "SUBTRACT"
        L_.new(gi.outputs["Position"], d.inputs[0])
        L_.new(oi.outputs["Location"], d.inputs[1])
        dxy = N_.new("ShaderNodeVectorMath")
        dxy.operation = "MULTIPLY"
        dxy.inputs[1].default_value = (1, 1, 0)
        L_.new(d.outputs["Vector"], dxy.inputs[0])
        dot = N_.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        L_.new(dxy.outputs["Vector"], dot.inputs[0])
        L_.new(dxy.outputs["Vector"], dot.inputs[1])
        e2 = N_.new("ShaderNodeMath")
        e2.operation = "MULTIPLY"
        L_.new(sl.outputs["Y"], e2.inputs[0])
        L_.new(sl.outputs["Y"], e2.inputs[1])
        s_ = N_.new("ShaderNodeMath")
        s_.operation = "ADD"
        L_.new(dot.outputs["Value"], s_.inputs[0])
        L_.new(e2.outputs["Value"], s_.inputs[1])
        isq = N_.new("ShaderNodeMath")
        isq.operation = "INVERSE_SQRT"
        L_.new(s_.outputs["Value"], isq.inputs[0])
        k_ = N_.new("ShaderNodeMath")
        k_.operation = "MULTIPLY"
        L_.new(isq.outputs["Value"], k_.inputs[0])
        L_.new(sl.outputs["X"], k_.inputs[1])
        if acc is None:
            acc = k_
        else:
            a2 = N_.new("ShaderNodeMath")
            a2.operation = "ADD"
            L_.new(acc.outputs["Value"], a2.inputs[0])
            L_.new(k_.outputs["Value"], a2.inputs[1])
            acc = a2
    neg = N_.new("ShaderNodeMath")
    neg.operation = "MULTIPLY"
    neg.inputs[1].default_value = -1.0
    L_.new(acc.outputs["Value"], neg.inputs[0])
    L_.new(neg.outputs["Value"], go.inputs["Z"])
    return g


WZ = wellz_group()


def on_sheet(N_, L_, geo_socket, lift_socket):
    """geo の各点を (x, y, シートの高さ + lift) に置く Set Position を作って出力ソケットを返す"""
    pos = N_.new("GeometryNodeInputPosition")
    wz = N_.new("GeometryNodeGroup")
    wz.node_tree = WZ
    L_.new(pos.outputs["Position"], wz.inputs["Position"])
    sx = N_.new("ShaderNodeSeparateXYZ")
    L_.new(pos.outputs["Position"], sx.inputs["Vector"])
    add = N_.new("ShaderNodeMath")
    add.operation = "ADD"
    L_.new(wz.outputs["Z"], add.inputs[0])
    if isinstance(lift_socket, float):
        add.inputs[1].default_value = lift_socket
    else:
        L_.new(lift_socket, add.inputs[1])
    cmb = N_.new("ShaderNodeCombineXYZ")
    L_.new(sx.outputs["X"], cmb.inputs["X"])
    L_.new(sx.outputs["Y"], cmb.inputs["Y"])
    L_.new(add.outputs["Value"], cmb.inputs["Z"])
    sp = N_.new("GeometryNodeSetPosition")
    L_.new(geo_socket, sp.inputs["Geometry"])
    L_.new(cmb.outputs["Vector"], sp.inputs["Position"])
    return sp.outputs["Geometry"]


ng = bpy.data.node_groups.new("Sheet", "GeometryNodeTree")
ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
N_, L_ = ng.nodes, ng.links
gi, go = N_.new("NodeGroupInput"), N_.new("NodeGroupOutput")
pos = N_.new("GeometryNodeInputPosition")
store = N_.new("GeometryNodeStoreNamedAttribute")
store.data_type = "FLOAT_VECTOR"
store.domain = "POINT"
store.inputs["Name"].default_value = "gp"
L_.new(gi.outputs["Geometry"], store.inputs["Geometry"])
L_.new(pos.outputs["Position"], store.inputs["Value"])
g_ = on_sheet(N_, L_, store.outputs["Geometry"], 0.0)
ssm = N_.new("GeometryNodeSetShadeSmooth")
L_.new(g_, ssm.inputs["Geometry"])
L_.new(ssm.outputs["Geometry"], go.inputs["Geometry"])
sheet.modifiers.new("wells", "NODES").node_group = ng

# シートの材質: ほぼ黒の面（星の光で照らされる）+ 光る網目（遠くほど薄く）
m, nd, ln = new_mat("Sheet")
out = nd.new("ShaderNodeOutputMaterial")
at = nd.new("ShaderNodeAttribute")
at.attribute_name = "gp"


def gridmask(spacing, width):
    sc_ = nd.new("ShaderNodeVectorMath")
    sc_.operation = "SCALE"
    sc_.inputs["Scale"].default_value = 1 / spacing
    ln.new(at.outputs["Vector"], sc_.inputs[0])
    sx = nd.new("ShaderNodeSeparateXYZ")
    ln.new(sc_.outputs["Vector"], sx.inputs["Vector"])
    outs = []
    for ax in ("X", "Y"):
        fr = nd.new("ShaderNodeMath")
        fr.operation = "PINGPONG"
        fr.inputs[1].default_value = 0.5
        ln.new(sx.outputs[ax], fr.inputs[0])
        mr = nd.new("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value = 0.0
        mr.inputs["From Max"].default_value = width / spacing
        mr.inputs["To Min"].default_value = 1.0
        mr.inputs["To Max"].default_value = 0.0
        ln.new(fr.outputs["Value"], mr.inputs["Value"])
        outs.append(mr.outputs["Result"])
    mx = nd.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    ln.new(outs[0], mx.inputs[0])
    ln.new(outs[1], mx.inputs[1])
    return mx.outputs["Value"]


minor = gridmask(0.25, 0.006)
major = gridmask(1.0, 0.010)
gsum = nd.new("ShaderNodeMath")
gsum.operation = "MULTIPLY_ADD"
gsum.inputs[1].default_value = 0.4
ln.new(minor, gsum.inputs[0])
ln.new(major, gsum.inputs[2])
# 遠くほど薄く（原点からの距離）
ln_len = nd.new("ShaderNodeVectorMath")
ln_len.operation = "LENGTH"
ln.new(at.outputs["Vector"], ln_len.inputs[0])
fall = nd.new("ShaderNodeMapRange")
fall.interpolation_type = "SMOOTHSTEP"
fall.inputs["From Min"].default_value = 3.0
fall.inputs["From Max"].default_value = 16.0
fall.inputs["To Min"].default_value = 1.0
fall.inputs["To Max"].default_value = 0.0
ln.new(ln_len.outputs["Value"], fall.inputs["Value"])
gm = nd.new("ShaderNodeMath")
gm.operation = "MULTIPLY"
ln.new(gsum.outputs["Value"], gm.inputs[0])
ln.new(fall.outputs["Result"], gm.inputs[1])
GRID_STRENGTH = nd.new("ShaderNodeValue")
GRID_STRENGTH.name = "GridStrength"
GRID_STRENGTH.outputs[0].default_value = 0.22
gm2 = nd.new("ShaderNodeMath")
gm2.operation = "MULTIPLY"
ln.new(gm.outputs["Value"], gm2.inputs[0])
ln.new(GRID_STRENGTH.outputs[0], gm2.inputs[1])
em = nd.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (0.30, 0.46, 1.0, 1)
ln.new(gm2.outputs["Value"], em.inputs["Strength"])
bs = nd.new("ShaderNodeBsdfPrincipled")
bs.inputs["Base Color"].default_value = (0.03, 0.035, 0.05, 1)
bs.inputs["Roughness"].default_value = 0.45
bs.inputs["Specular IOR Level"].default_value = 0.35
addsh = nd.new("ShaderNodeAddShader")
ln.new(bs.outputs["BSDF"], addsh.inputs[0])
ln.new(em.outputs["Emission"], addsh.inputs[1])
ln.new(addsh.outputs["Shader"], out.inputs["Surface"])
sheet.data.materials.append(m)
sheet.cycles.use_motion_blur = False
SHEET_MAT = m

# ---------------------------------------------------------------- 星（光る球）と、その下を照らす点光源


def star_material(name, col):
    m, nd, ln = new_mat(name)
    out = nd.new("ShaderNodeOutputMaterial")
    lw = nd.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    ramp = nd.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (1.0, 0.97, 0.92, 1)
    ramp.color_ramp.elements[1].color = (*col, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ln.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    # 表面の粒々（ゆらぎ）
    nz = nd.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 26.0
    nz.inputs["Detail"].default_value = 6.0
    tco = nd.new("ShaderNodeTexCoord")
    ln.new(tco.outputs["Object"], nz.inputs["Vector"])
    gr = nd.new("ShaderNodeMapRange")
    gr.inputs["To Min"].default_value = 0.75
    gr.inputs["To Max"].default_value = 1.2
    ln.new(nz.outputs["Fac"], gr.inputs["Value"])
    st = nd.new("ShaderNodeMath")
    st.operation = "MULTIPLY"
    st.inputs[1].default_value = 14.0
    ln.new(gr.outputs["Result"], st.inputs[0])
    em = nd.new("ShaderNodeEmission")
    ln.new(ramp.outputs["Color"], em.inputs["Color"])
    ln.new(st.outputs["Value"], em.inputs["Strength"])
    ln.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


STARS = {}
for sname, c in SCN.items():
    lst = []
    for i, (r, col) in enumerate(zip(c["rad"], c["col"])):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r)
        o = bpy.context.object
        o.name = f"Star_{sname}{i}"
        o.data.shade_smooth()
        o.data.materials.append(star_material(f"StarMat_{sname}{i}", col))
        o.visible_shadow = False
        ld = bpy.data.lights.new(f"StarLight_{sname}{i}", "POINT")
        ld.energy = 0.0
        ld.shadow_soft_size = r
        ld.color = col
        lo = bpy.data.objects.new(f"StarLight_{sname}{i}", ld)
        lo.parent = o
        sc.collection.objects.link(lo)
        lst.append((o, ld))
    STARS[sname] = lst
LIGHT_W = {"two": [9.0, 6.0], "pyth": [6.0, 7.5, 9.0], "eight": [3.0, 3.0, 3.0]}

# ---------------------------------------------------------------- 毎フレームの焼き込み（星・へこみ・表示の切り替え）
BLANK = Vector((0, 0, -500))
frame_info = []
for f in range(1, NFR + 1):
    tv = tv_of(f)
    sname, tau, P, V = plan.at(tv)
    m_ = plan.sim(sname)["m"]
    zs = star_z(sname, P, m_)
    frame_info.append((sname, [(float(P[i, 0]), float(P[i, 1]), float(zs[i])) for i in range(len(m_))]))
    for k, lst in STARS.items():
        for i, (o, ld) in enumerate(lst):
            on = k == sname
            o.hide_render = not on
            o.keyframe_insert("hide_render", frame=f)
            o.location = (float(P[i, 0]), float(P[i, 1]), float(zs[i])) if on else BLANK
            o.keyframe_insert("location", frame=f)
            ld.energy = LIGHT_W[k][i] if on else 0.0
            ld.keyframe_insert("energy", frame=f)
    c = SCN[sname]
    for i in range(3):
        if i < len(m_):
            wells[i].location = (float(P[i, 0]), float(P[i, 1]), 0)
            wells[i].scale = (c["K"] * float(m_[i]), c["E"], 1)
        else:
            wells[i].location = (0, 0, 0)
            wells[i].scale = (0, 1, 1)
        wells[i].keyframe_insert("location", frame=f)
        wells[i].keyframe_insert("scale", frame=f)
    if f % 240 == 0:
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


def set_interp(id_, mode="LINEAR"):
    for fc in fcurves_of(id_):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT" if fc.data_path == "hide_render" else mode


for lst in STARS.values():
    for o, ld in lst:
        set_interp(o)
        set_interp(ld)
for w_ in wells:
    set_interp(w_)

# ---------------------------------------------------------------- 光の軌跡（ジオメトリノード）: 点ごとに「動画の何秒に通ったか」t を持たせ、
# 今から Length 秒前までの点だけを残してチューブにする（古いほど細く・暗く）。Length と Radius はフレームごとに変える。


def trail_group():
    ng = bpy.data.node_groups.new("Trail", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    sl = ng.interface.new_socket("Length", in_out="INPUT", socket_type="NodeSocketFloat")
    sl.default_value = 2.0
    sr = ng.interface.new_socket("Radius", in_out="INPUT", socket_type="NodeSocketFloat")
    sr.default_value = 0.01
    sl2 = ng.interface.new_socket("Lift", in_out="INPUT", socket_type="NodeSocketFloat")
    sl2.default_value = 0.2
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N_, L_ = ng.nodes, ng.links
    gi, go = N_.new("NodeGroupInput"), N_.new("NodeGroupOutput")
    st = N_.new("GeometryNodeInputSceneTime")
    ta = N_.new("GeometryNodeInputNamedAttribute")
    ta.data_type = "FLOAT"
    ta.inputs["Name"].default_value = "t"
    age = N_.new("ShaderNodeMath")
    age.operation = "SUBTRACT"
    L_.new(st.outputs["Seconds"], age.inputs[0])
    L_.new(ta.outputs["Attribute"], age.inputs[1])
    lt = N_.new("ShaderNodeMath")
    lt.operation = "LESS_THAN"
    lt.inputs[1].default_value = -1e-4
    L_.new(age.outputs["Value"], lt.inputs[0])
    gt = N_.new("FunctionNodeCompare")
    gt.data_type = "FLOAT"
    gt.operation = "GREATER_THAN"
    L_.new(age.outputs["Value"], gt.inputs[0])
    L_.new(gi.outputs["Length"], gt.inputs[1])
    orr = N_.new("FunctionNodeBooleanMath")
    orr.operation = "OR"
    L_.new(lt.outputs["Value"], orr.inputs[0])
    L_.new(gt.outputs["Result"], orr.inputs[1])
    dele = N_.new("GeometryNodeDeleteGeometry")
    dele.domain = "POINT"
    L_.new(gi.outputs["Geometry"], dele.inputs["Geometry"])
    L_.new(orr.outputs["Boolean"], dele.inputs["Selection"])
    fade = N_.new("ShaderNodeMath")
    fade.operation = "DIVIDE"
    L_.new(age.outputs["Value"], fade.inputs[0])
    L_.new(gi.outputs["Length"], fade.inputs[1])
    store = N_.new("GeometryNodeStoreNamedAttribute")
    store.data_type = "FLOAT"
    store.domain = "POINT"
    store.inputs["Name"].default_value = "age"
    L_.new(dele.outputs["Geometry"], store.inputs["Geometry"])
    L_.new(fade.outputs["Value"], store.inputs["Value"])
    m2c = N_.new("GeometryNodeMeshToCurve")
    L_.new(on_sheet(N_, L_, store.outputs["Geometry"], gi.outputs["Lift"]), m2c.inputs["Mesh"])
    prof = N_.new("GeometryNodeCurvePrimitiveCircle")
    prof.mode = "RADIUS"
    prof.inputs["Resolution"].default_value = 8
    L_.new(gi.outputs["Radius"], prof.inputs["Radius"])
    a2 = N_.new("GeometryNodeInputNamedAttribute")
    a2.data_type = "FLOAT"
    a2.inputs["Name"].default_value = "age"
    sc_ = N_.new("ShaderNodeMapRange")
    sc_.inputs["To Min"].default_value = 1.0
    sc_.inputs["To Max"].default_value = 0.3
    L_.new(a2.outputs["Attribute"], sc_.inputs["Value"])
    c2m = N_.new("GeometryNodeCurveToMesh")
    L_.new(m2c.outputs["Curve"], c2m.inputs["Curve"])
    L_.new(prof.outputs["Curve"], c2m.inputs["Profile Curve"])
    L_.new(sc_.outputs["Result"], c2m.inputs["Scale"])
    ssm = N_.new("GeometryNodeSetShadeSmooth")
    L_.new(c2m.outputs["Mesh"], ssm.inputs["Geometry"])
    smat = N_.new("GeometryNodeSetMaterial")
    smat.name = "SetMat"
    L_.new(ssm.outputs["Geometry"], smat.inputs["Geometry"])
    L_.new(smat.outputs["Geometry"], go.inputs["Geometry"])
    return ng


def trail_material(name, col, strength=3.2, power=1.4):
    m, nd, ln = new_mat(name)
    out = nd.new("ShaderNodeOutputMaterial")
    at = nd.new("ShaderNodeAttribute")
    at.attribute_name = "age"
    fd = nd.new("ShaderNodeMapRange")
    fd.inputs["To Min"].default_value = 1.0
    fd.inputs["To Max"].default_value = 0.0
    ln.new(at.outputs["Fac"], fd.inputs["Value"])
    pw = nd.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = power
    ln.new(fd.outputs["Result"], pw.inputs[0])
    em = nd.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = strength
    tr = nd.new("ShaderNodeBsdfTransparent")
    mix = nd.new("ShaderNodeMixShader")
    ln.new(pw.outputs["Value"], mix.inputs["Fac"])
    ln.new(tr.outputs["BSDF"], mix.inputs[1])
    ln.new(em.outputs["Emission"], mix.inputs[2])
    ln.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def scene_points(sname):
    """場面の全点列: 動画の時刻 t [N]、位置 [N, n, 3]"""
    e = EDIT[sname]
    s = plan.sim(sname)
    rec = s["rec"]
    if sname == "pyth":
        tau_arr, vt, k = plan._pyth_warp()
        tau_end = plan.tau_of(e["to"] - 1e-6)
        i1 = int(tau_end * rec) + 2
        idx = np.arange(0, i1)
        tvs = np.where(idx <= k, np.interp(idx / rec, tau_arr, vt), vt[k] + (idx / rec - tau_arr[k]) / e["post_rate"])
    else:
        tau0 = e["tau0"]
        tau_end = tau0 + (e["to"] - e["from"]) * e["rate"]
        idx = np.arange(int(tau0 * rec), int(tau_end * rec) + 2)
        tvs = e["from"] + (idx / rec - tau0) / e["rate"]
    P = s["P"][idx]
    m_ = s["m"]
    Z = np.stack([star_z(sname, P[j], m_) for j in range(len(idx))])
    return tvs, np.concatenate([P, Z[..., None]], axis=-1)


TG = trail_group()
TRAILS = {}
for sname, c in SCN.items():
    tvs, PP = scene_points(sname)
    # 点が多すぎないよう、動きの少ない所は間引く（動画の 1/96 秒より細かい点は、隣と離れているときだけ残す）
    lst = []
    for i in range(PP.shape[1]):
        keep = [0]
        for j in range(1, len(tvs)):
            if tvs[j] - tvs[keep[-1]] >= 1 / 96 or np.linalg.norm(PP[j, i] - PP[keep[-1], i]) > 0.01:
                keep.append(j)
        keep = np.array(keep)
        me = bpy.data.meshes.new(f"TrailPts_{sname}{i}")
        verts = [tuple(map(float, PP[j, i])) for j in keep]
        me.from_pydata(verts, [(a, a + 1) for a in range(len(verts) - 1)], [])
        at = me.attributes.new("t", "FLOAT", "POINT")
        at.data.foreach_set("value", [float(tvs[j]) for j in keep])
        me.update()
        o = bpy.data.objects.new(f"Trail_{sname}{i}", me)
        sc.collection.objects.link(o)
        mod = o.modifiers.new("trail", "NODES")
        tm = trail_material(f"TrailMat_{sname}{i}", c["col"][i])
        mod.node_group = TG.copy()
        mod.node_group.nodes["SetMat"].inputs["Material"].default_value = tm
        mod[mod.node_group.interface.items_tree["Lift"].identifier] = LIFT + c["rad"][i]
        o.data.materials.append(tm)
        o.visible_shadow = False
        o.cycles.use_motion_blur = False
        lst.append((o, mod))
        print("trail", sname, i, len(keep), flush=True)
    TRAILS[sname] = lst

# 8の字のガイド（うっすら光る線）: 星0の1周分の道すじ
tv8, P8 = scene_points("eight")
per = 6.32591398 / EDIT["eight"]["rate"]
sel = tv8 <= tv8[0] + per + 1 / 48
pts8 = P8[sel, 0]
gme = bpy.data.meshes.new("EightGuide")
gme.from_pydata([(float(p[0]), float(p[1]), 0.0) for p in pts8], [(j, (j + 1) % len(pts8)) for j in range(len(pts8))], [])
guide = bpy.data.objects.new("EightGuide", gme)
gg = bpy.data.node_groups.new("Guide", "GeometryNodeTree")
gg.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
gg.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
GN_, GL_ = gg.nodes, gg.links
ggi, ggo = GN_.new("NodeGroupInput"), GN_.new("NodeGroupOutput")
gsock = on_sheet(GN_, GL_, ggi.outputs["Geometry"], LIFT + SCN["eight"]["rad"][0] - 0.012)
gm2c = GN_.new("GeometryNodeMeshToCurve")
GL_.new(gsock, gm2c.inputs["Mesh"])
gprof = GN_.new("GeometryNodeCurvePrimitiveCircle")
gprof.mode = "RADIUS"
gprof.inputs["Resolution"].default_value = 6
gprof.inputs["Radius"].default_value = 0.006
gc2m = GN_.new("GeometryNodeCurveToMesh")
GL_.new(gm2c.outputs["Curve"], gc2m.inputs["Curve"])
GL_.new(gprof.outputs["Curve"], gc2m.inputs["Profile Curve"])
gsm = GN_.new("GeometryNodeSetMaterial")
gsm.name = "SetMat"
GL_.new(gc2m.outputs["Mesh"], gsm.inputs["Geometry"])
GL_.new(gsm.outputs["Geometry"], ggo.inputs["Geometry"])
guide.modifiers.new("guide", "NODES").node_group = gg
sc.collection.objects.link(guide)
gm_, gnd, gln = new_mat("EightGuide")
gout = gnd.new("ShaderNodeOutputMaterial")
gem = gnd.new("ShaderNodeEmission")
gem.inputs["Color"].default_value = (0.85, 0.9, 1.0, 1)
gem.inputs["Strength"].default_value = 0.0
gtr = gnd.new("ShaderNodeBsdfTransparent")
gadd = gnd.new("ShaderNodeAddShader")
gln.new(gtr.outputs["BSDF"], gadd.inputs[0])
gln.new(gem.outputs["Emission"], gadd.inputs[1])
gln.new(gadd.outputs["Shader"], gout.inputs["Surface"])
guide.data.materials.append(gm_)
gg.nodes["SetMat"].inputs["Material"].default_value = gm_
guide.visible_shadow = False


# ---------------------------------------------------------------- 軌跡の長さ・太さ、網目の明るさ、ガイドの明るさ（フレームごと）
def trail_len(tv):
    if tv < EDIT["two"]["to"]:
        return 6.2
    if tv < 34.2:
        return 2.4
    if tv < 42.0:
        return lerp(2.4, 9.0, smooth((tv - 34.2) / 6.0))
    if tv < EDIT["pyth"]["to"]:
        return lerp(9.0, 40.0, smooth((tv - 42.4) / 2.2))
    return 4.6


def guide_strength(tv):
    return 1.6 * smooth((tv - 51.6) / 1.2)


for f in range(1, NFR + 1):
    tv = tv_of(f)
    sname = plan.scene_at(tv)
    L = trail_len(tv)
    for k, lst in TRAILS.items():
        for o, mod in lst:
            o.hide_render = k != sname
            o.keyframe_insert("hide_render", frame=f)
    gem.inputs["Strength"].default_value = guide_strength(tv) if sname == "eight" else 0.0
    gem.inputs["Strength"].keyframe_insert("default_value", frame=f)
    guide.hide_render = sname != "eight"
    guide.keyframe_insert("hide_render", frame=f)
# 長さ・太さはモディファイアの入力をキーフレーム（場面ごとに太さを変える）
for k, lst in TRAILS.items():
    for o, mod in lst:
        idL = mod.node_group.interface.items_tree["Length"].identifier
        idR = mod.node_group.interface.items_tree["Radius"].identifier
        for f in range(1, NFR + 1):
            tv = tv_of(f)
            mod[idL] = float(trail_len(tv))
            mod[idR] = float(SCN[k]["trail_r"] * (1.0 + 1.6 * smooth((tv - 35.0) / 7.0) if k == "pyth" else 1.0))
            o.keyframe_insert(f'modifiers["trail"]["{idL}"]', frame=f)
            o.keyframe_insert(f'modifiers["trail"]["{idR}"]', frame=f)
        set_interp(o)
set_interp(guide)
set_interp(gm_.node_tree)

# ---------------------------------------------------------------- カメラ


def look_quat(loc, target, roll=0.0):
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat("-Z", "Y")
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    return q


def drift(tv, amp, freq=0.12, seed=0.0):
    p = Vector((tv * freq, seed, 7.7))
    return Vector((noise.noise(p), noise.noise(p + Vector((5.1, 0, 0))), noise.noise(p + Vector((0, 9.7, 0))))) * amp


def orbit(target, az, el, dist):
    t = Vector(target)
    a, e = math.radians(az), math.radians(el)
    return t + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * dist


def cam_A(tv, u):
    e = smooth(u)
    tgt = Vector((0.15, 0.0, -0.25))
    return dict(loc=orbit(tgt, lerp(186, 204, e), lerp(40, 33, e), lerp(5.4, 5.0, e)), target=tgt, lens=32)


def cam_B(tv, u):
    e = smooth(u)
    tgt = Vector((-0.35, 0.75, -0.3))
    return dict(loc=orbit(tgt, lerp(-96, -88, e), lerp(54, 48, e), lerp(8.6, 7.6, e)), target=tgt, lens=32)


def cam_C(tv, u):
    e = smooth(u)
    tgt = vlerp((-0.3, 0.6, -0.3), (0.0, 0.0, -0.3), smooth(u * 2.5))
    return dict(loc=orbit(tgt, lerp(-88, -66, e), lerp(48, 40, e), lerp(8.4, 8.8, e)), target=tgt, lens=30)


def cam_D(tv, u):
    e = smooth(u)
    tgt = vlerp((-0.3, -0.6, -0.3), (-0.6, -1.3, -0.3), e)
    return dict(loc=orbit(tgt, lerp(-124, -104, e), lerp(30, 38, e), lerp(9.6, 10.4, e)), target=tgt, lens=30)


def cam_E(tv, u):
    e = smoother(clamp((tv - 35.2) / 6.6))
    tgt = vlerp((0.0, 0.0, -0.3), (2.4, 7.2, 0.0), e)
    return dict(loc=orbit(tgt, lerp(-98, -82, e), lerp(42, 56, e), lerp(9.0, 27.0, e)), target=tgt, lens=30)


def cam_F(tv, u):
    e = smooth(u)
    tgt = Vector((0.0, 0.2, -0.3))
    return dict(loc=orbit(tgt, -90 + lerp(-6, 6, e), lerp(74, 80, e), lerp(13.5, 12.0, e)), target=tgt, lens=30)


def cam_G(tv, u):
    e = smooth(u)
    tgt = Vector((0.0, 0.0, -0.35))
    return dict(loc=orbit(tgt, lerp(178, 198, e), lerp(64, 54, e), lerp(3.5, 3.1, e)), target=tgt, lens=32)


def cam_H(tv, u):
    e = smoother(u)
    tgt = Vector((0.0, 0.0, -0.35))
    return dict(loc=orbit(tgt, lerp(198, 226, e), lerp(54, 76, e), lerp(3.1, 6.4, e)), target=tgt, lens=32)


CAMS = {"A_two": cam_A, "B_setup": cam_B, "C_chaos": cam_C, "D_chaos2": cam_D, "E_eject": cam_E,
        "F_history": cam_F, "G_eight": cam_G, "H_end": cam_H}

SENSOR = 36.0
cam_frames = {}
for s in EDIT["shots"]:
    cd = bpy.data.cameras.new(f"Cam_{s['id']}")
    cd.sensor_fit = "AUTO"
    cd.sensor_width = SENSOR
    cd.clip_start = 0.01
    cd.clip_end = 500
    cam = bpy.data.objects.new(f"Cam_{s['id']}", cd)
    sc.collection.objects.link(cam)
    f0 = int(round(s["start"] * FPS)) + 1
    f1 = int(round(s["end"] * FPS))
    for f in range(f0, f1 + 1):
        tv = tv_of(f)
        u = (f - f0) / max(1, f1 - f0)
        c = CAMS[s["id"]](tv, u)
        loc = c["loc"] + drift(tv, 0.02 * (c["loc"] - c["target"]).length / 8)
        q = look_quat(loc, c["target"])
        cam.location = loc
        cam.rotation_mode = "QUATERNION"
        cam.rotation_quaternion = q
        cd.lens = c["lens"]
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cd.keyframe_insert("lens", frame=f)
        cam_frames[f] = (Vector(loc), q.copy(), c["lens"])
    set_interp(cam)
    set_interp(cd)
    mk = sc.timeline_markers.new(s["id"], frame=f0)
    mk.camera = cam
    if f0 == 1:
        sc.camera = cam


# ---------------------------------------------------------------- Remotion 用: 星の画面上の位置（左上 0,0 〜 右下 1,1）
def project(loc, q, lens, p):
    d = q.inverted() @ (Vector(p) - loc)
    if d.z >= -1e-6:
        return None
    half_h = (SENSOR / 2) / lens
    half_w = half_h * W / H
    x = (d.x / -d.z) / half_w
    y = (d.y / -d.z) / half_h
    return [round(0.5 + x / 2, 5), round(0.5 - y / 2, 5)]


screen = []
for f in range(1, NFR + 1):
    sname, ps = frame_info[f - 1]
    loc, q, lens = cam_frames[f]
    screen.append(dict(sc=sname, p=[project(loc, q, lens, p) for p in ps]))
json.dump(screen, open(ROOT / "data" / "screen.json", "w"))

# ---------------------------------------------------------------- レンダー設定
r = sc.render
r.engine = "CYCLES"
r.resolution_x, r.resolution_y = W, H
r.resolution_percentage = 30 if PREVIEW else 100
r.use_motion_blur = True
r.motion_blur_shutter = 0.5
r.motion_blur_position = "CENTER"
r.image_settings.file_format = "PNG"
r.image_settings.color_mode = "RGB"
r.image_settings.color_depth = "8"
r.use_persistent_data = True
cy_ = sc.cycles
cy_.device = "CPU"
cy_.samples = SPP
cy_.use_adaptive_sampling = True
cy_.adaptive_threshold = 0.03
cy_.use_denoising = True
cy_.denoiser = "OPENIMAGEDENOISE"
cy_.denoising_input_passes = "RGB_ALBEDO_NORMAL"
cy_.denoising_prefilter = "ACCURATE"
cy_.max_bounces = 4
cy_.diffuse_bounces = 1
cy_.glossy_bounces = 1
cy_.transmission_bounces = 0
cy_.transparent_max_bounces = 16
cy_.volume_bounces = 0
cy_.caustics_reflective = False
cy_.caustics_refractive = False
cy_.sample_clamp_indirect = 4.0
cy_.use_light_tree = True
cy_.filter_width = 1.5
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except TypeError:
    pass
sc.view_settings.exposure = arg("exposure", 0.0)

sc.use_nodes = True
nt = sc.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
rl = nt.nodes.new("CompositorNodeRLayers")
gl = nt.nodes.new("CompositorNodeGlare")
gl.glare_type = "FOG_GLOW"
gl.quality = "HIGH"
gl.mix = -0.45
gl.threshold = 1.0
gl.size = 9
comp = nt.nodes.new("CompositorNodeComposite")
nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
nt.links.new(gl.outputs["Image"], comp.inputs["Image"])

# 光る網目・軌跡・星の面は「照明」として使わない（見た目はそのまま。照明は星の点光源が受け持つ）。
# 面が光源の扱いになると、毎フレーム数十万枚の光る面を光源として計算することになり、とても遅くなる。
for mt in bpy.data.materials:
    mt.cycles.emission_sampling = "NONE"

sc["cut_frames"] = sorted(int(round(s["end"] * FPS)) for s in EDIT["shots"])
out = ROOT / "data" / ("threebody_preview.blend" if PREVIEW else "threebody.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
