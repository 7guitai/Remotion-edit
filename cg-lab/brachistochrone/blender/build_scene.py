"""最速降下曲線（サイクロイド）＋等時性の 8カット・シネマティック 3DCG シーンを構築する。
  blender -b -P blender/build_scene.py → data/brachistochrone.blend
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Quaternion, Vector, noise

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
SIM = json.loads((ROOT / "data" / "sim.json").read_text(encoding="utf-8"))
EDIT = json.loads((ROOT / "edit.json").read_text(encoding="utf-8"))

FPS = EDIT["fps"]
R_CYC = SIM["R_cyc"]
H = SIM["H"]
W = SIM["W"]
X0 = SIM["X_START"]
Z_GOAL = SIM["Z_GOAL"]
BALL_R = SIM["BALL_R"]

# 3本のレーン配置（Y: カメラは -Y 側から +Y 方向を見る）
# 手前: 金の玉用サブレーン（等時性テストで銅のサイクロイドと並行に並走）
# 中央手前: 銅のサイクロイド（主役）
# 奥: 青の直線レール
Y_BLUE = 0.085
Y_COPPER = -0.025
Y_GOLD = -0.095


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def smooth(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def smoother(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * u * (u * (u * 6.0 - 15.0) + 10.0)


def vlerp(a: Vector, b: Vector, t: float) -> Vector:
    return a.lerp(b, t)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def handheld(tv: float, amp: float, freq: float = 0.35, seed: float = 0.0) -> Vector:
    p = Vector((tv * freq, seed, 2.7))
    return Vector((
        noise.noise(p),
        noise.noise(p + Vector((5.1, 0, 0))),
        noise.noise(p + Vector((0, 9.7, 0))),
    )) * amp


def look(cam, loc: Vector, target: Vector, roll: float = 0.0):
    cam.location = loc
    d = target - loc
    q = d.to_track_quat("-Z", "Y")
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    cam.rotation_mode = "QUATERNION"
    cam.rotation_quaternion = q


def make_metal_mat(name, color, metallic=0.85, rough_lo=0.18, rough_hi=0.30, coat=0.22, bump_str=0.02):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nd, ln = nt.nodes, nt.links
    bsdf = nd["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat

    tex = nd.new("ShaderNodeTexCoord")
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (18.0, 60.0, 18.0)
    ns = nd.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.5
    ns.inputs["Detail"].default_value = 6.0
    mr = nd.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.25
    mr.inputs["From Max"].default_value = 0.75
    mr.inputs["To Min"].default_value = rough_lo
    mr.inputs["To Max"].default_value = rough_hi
    bmp = nd.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.002

    ln.new(tex.outputs["Object"], mp.inputs["Vector"])
    ln.new(mp.outputs["Vector"], ns.inputs["Vector"])
    ln.new(ns.outputs["Fac"], mr.inputs["Value"])
    ln.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    ln.new(ns.outputs["Fac"], bmp.inputs["Height"])
    ln.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_walnut_mat(name="WalnutWood"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nd, ln = nt.nodes, nt.links
    bsdf = nd["Principled BSDF"]
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.18
        bsdf.inputs["Coat Roughness"].default_value = 0.22

    tex = nd.new("ShaderNodeTexCoord")
    mp = nd.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 4.5, 22.0)
    wave = nd.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 2.4
    wave.inputs["Distortion"].default_value = 3.0
    wave.inputs["Detail"].default_value = 6.0

    ramp = nd.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.20
    ramp.color_ramp.elements[0].color = (0.062, 0.034, 0.017, 1.0)
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = (0.118, 0.068, 0.034, 1.0)

    mr = nd.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.30
    mr.inputs["To Max"].default_value = 0.46

    bmp = nd.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.035
    bmp.inputs["Distance"].default_value = 0.0015

    ln.new(tex.outputs["Object"], mp.inputs["Vector"])
    ln.new(mp.outputs["Vector"], wave.inputs["Vector"])
    ln.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    ln.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    ln.new(wave.outputs["Fac"], mr.inputs["Value"])
    ln.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    ln.new(wave.outputs["Fac"], bmp.inputs["Height"])
    ln.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_glow_mat(name, color, strength=5.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nd, ln = nt.nodes, nt.links
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    em = nd.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1.0)
    em.inputs["Strength"].default_value = strength
    ln.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def smooth_shade(obj):
    if obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True


def add_bevel(obj, width=0.003, segments=2):
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"


def make_box(name, size, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, bevel=0.003):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        add_bevel(o, bevel, 2)
    if mat:
        o.data.materials.append(mat)
    return o


def make_cyl(name, r, d, loc=(0, 0, 0), rot=(0, 0, 0), verts=48, mat=None, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if mat:
        o.data.materials.append(mat)
    if parent:
        o.parent = parent
    smooth_shade(o)
    return o


def build_channel_rail(name, points, y_center, half_w, rail_mat, side_mat=None):
    """点列 [(x, z, nx, nz)] に沿って、球が収まる精密な U 字溝レールを押し出す。"""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()
    # U字断面プロファイル (dy, dn): dn=0 が球の接地面、左右にわずかなガイド縁
    rim_h = 0.008
    wall_t = 0.006
    base_d = 0.018
    prof = [
        (-half_w - wall_t, -base_d),
        (-half_w - wall_t, rim_h),
        (-half_w, rim_h),
        (-half_w * 0.72, 0.0),
        (half_w * 0.72, 0.0),
        (half_w, rim_h),
        (half_w + wall_t, rim_h),
        (half_w + wall_t, -base_d),
    ]
    rings = []
    for (x, z, nx, nz) in points:
        ring = []
        for dy, dn in prof:
            v = bm.verts.new((x + nx * dn, y_center + dy, z + nz * dn))
            ring.append(v)
        rings.append(ring)

    n_p = len(prof)
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(n_p):
            jn = (j + 1) % n_p
            bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
    # 両端キャップ
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(rail_mat)
    smooth_shade(obj)
    return obj


def build_walnut_support(name, points, y_center, thickness, mat):
    """レール下から土台 (z=0.025) までを支えるクルミ材のアーチ側板を作る。"""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    z_bot = 0.025
    hy = thickness / 2.0
    front_top = []
    front_bot = []
    back_top = []
    back_bot = []
    for (x, z, nx, nz) in points:
        zt = max(z_bot + 0.008, z - 0.014)
        front_top.append(bm.verts.new((x, y_center - hy, zt)))
        front_bot.append(bm.verts.new((x, y_center - hy, z_bot)))
        back_top.append(bm.verts.new((x, y_center + hy, zt)))
        back_bot.append(bm.verts.new((x, y_center + hy, z_bot)))
    for i in range(len(points) - 1):
        bm.faces.new((front_bot[i], front_bot[i + 1], front_top[i + 1], front_top[i]))
        bm.faces.new((back_top[i], back_top[i + 1], back_bot[i + 1], back_bot[i]))
        bm.faces.new((front_top[i], front_top[i + 1], back_top[i + 1], back_top[i]))
        bm.faces.new((back_bot[i], back_bot[i + 1], front_bot[i + 1], front_bot[i]))
    bm.faces.new((front_bot[0], front_top[0], back_top[0], back_bot[0]))
    bm.faces.new((back_bot[-1], back_top[-1], front_top[-1], front_bot[-1]))
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def make_ball(name, ball_mat, ring_mat):
    """回転が視覚的に分かる赤道リング付きの精密鋼球。"""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=BALL_R, location=(0, 0, 0))
    sp = bpy.context.active_object
    sp.name = name + "_Sphere"
    sp.data.materials.append(ball_mat)
    smooth_shade(sp)
    sp.parent = root

    # 回転が見えるように極小の白銀マーキングピンを4点配置
    for k in range(4):
        a = k * math.pi / 2.0
        px = (BALL_R - 0.001) * math.cos(a)
        pz = (BALL_R - 0.001) * math.sin(a)
        make_cyl(
            f"{name}_Pin_{k}",
            r=0.0032,
            d=0.005,
            loc=(px, -BALL_R * 0.35, pz),
            rot=(math.pi / 2, 0, 0),
            verts=16,
            mat=ring_mat,
            parent=root,
        )
    return root


def cycloid_pts(n=96):
    pts = []
    for i in range(n + 1):
        th = math.pi * i / n
        x = X0 + R_CYC * (th - math.sin(th))
        z = Z_GOAL + H - R_CYC * (1.0 - math.cos(th))
        dx = R_CYC * (1.0 - math.cos(th))
        dz = -R_CYC * math.sin(th)
        m = math.hypot(dx, dz)
        tx, tz = (0.0, -1.0) if m < 1e-6 else (dx / m, dz / m)
        nx, nz = -tz, tx
        pts.append((x, z, nx, nz))
    return pts


def straight_pts(n=48):
    pts = []
    L = math.hypot(W, H)
    tx, tz = W / L, -H / L
    nx, nz = -tz, tx
    for i in range(n + 1):
        u = i / n
        pts.append((X0 + W * u, Z_GOAL + H * (1.0 - u), nx, nz))
    return pts


def build_glow_reveal(pts, y_pos, t_from, t_to, glow_mat):
    """H_end でサイクロイド曲線を光でなぞる Geometry Nodes リビール（galton の BellReveal 準拠）。"""
    ng = bpy.data.node_groups.new("CycloidReveal", "GeometryNodeTree")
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
    prof.inputs["Radius"].default_value = 0.0038
    c2m = N_.new("GeometryNodeCurveToMesh")
    L_.new(m2c.outputs["Curve"], c2m.inputs["Curve"])
    L_.new(prof.outputs["Curve"], c2m.inputs["Profile Curve"])
    smat = N_.new("GeometryNodeSetMaterial")
    smat.inputs["Material"].default_value = glow_mat
    L_.new(c2m.outputs["Mesh"], smat.inputs["Geometry"])
    L_.new(smat.outputs["Geometry"], go.inputs["Geometry"])

    me = bpy.data.meshes.new("CycloidGlowPts")
    verts = [(x + nx * 0.010, y_pos - 0.028, z + nz * 0.010) for (x, z, nx, nz) in pts]
    edges = [(i, i + 1) for i in range(len(verts) - 1)]
    me.from_pydata(verts, edges, [])
    at = me.attributes.new("t", "FLOAT", "POINT")
    at.data.foreach_set("value", [t_from + (t_to - t_from) * i / max(1, len(verts) - 1) for i in range(len(verts))])
    me.update()
    obj = bpy.data.objects.new("CycloidGlow", me)
    bpy.context.collection.objects.link(obj)
    mod = obj.modifiers.new("Reveal", "NODES")
    mod.node_group = ng
    me.materials.append(glow_mat)
    obj.visible_shadow = False
    return obj


def setup_studio():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 24
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.use_denoising = True
    sc.render.resolution_x = EDIT["width"]
    sc.render.resolution_y = EDIT["height"]
    sc.render.fps = FPS
    sc.frame_start = 1
    sc.frame_end = SIM["n_frames"]

    # 明るいクリームスタジオ（Standard で透明感ある明度＋自然なコントラスト）
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("CreamAtelier")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.88, 0.85, 0.79, 1.0)
    bg.inputs["Strength"].default_value = 0.95

    # シャドウキャッチャー床（接地影を自然に落とす）
    bpy.ops.mesh.primitive_plane_add(size=10.0, location=(0, 0, 0.0))
    floor = bpy.context.active_object
    floor.name = "ShadowFloor"
    floor.is_shadow_catcher = True

    # 4点ソフトスタジオライティング（窓光キー＋ソフトフィル＋リム＋トップハイライト）
    def add_area(name, loc, target, energy, sx, sy, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size, ld.size_y = sx, sy
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = Vector(loc)
        lo.rotation_mode = "QUATERNION"
        lo.rotation_quaternion = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
        lo.visible_camera = False
        return lo

    add_area("KeyWindow", (-0.95, -1.45, 1.35), (0.0, 0.0, 0.28), energy=60.0, sx=1.1, sy=0.9, color=(1.0, 0.97, 0.92))
    add_area("FillSoft", (1.15, -1.35, 0.85), (0.0, 0.0, 0.25), energy=28.0, sx=1.3, sy=1.0, color=(0.93, 0.96, 1.0))
    add_area("RimBack", (0.10, 1.35, 1.15), (0.0, 0.0, 0.30), energy=38.0, sx=1.4, sy=0.6, color=(1.0, 0.98, 0.94))
    add_area("TopSpec", (0.0, -0.25, 1.85), (0.0, 0.0, 0.25), energy=20.0, sx=1.2, sy=0.4, color=(1.0, 1.0, 1.0))


def main():
    clear_scene()
    setup_studio()

    # 高品質 PBR マテリアル
    mat_walnut = make_walnut_mat("WalnutWood")
    mat_blue = make_metal_mat("SteelBlueRail", (0.032, 0.145, 0.34), metallic=0.78, rough_lo=0.20, rough_hi=0.30, coat=0.25)
    mat_copper = make_metal_mat("SatinCopperRail", (0.64, 0.21, 0.06), metallic=0.86, rough_lo=0.18, rough_hi=0.28, coat=0.22)
    mat_copper_sub = make_metal_mat("SubCopperRail", (0.52, 0.34, 0.14), metallic=0.84, rough_lo=0.22, rough_hi=0.32, coat=0.18)
    mat_brass = make_metal_mat("MachinedBrass", (0.76, 0.56, 0.19), metallic=0.94, rough_lo=0.16, rough_hi=0.24, coat=0.25)
    mat_steel = make_metal_mat("BrushedSteel", (0.65, 0.67, 0.70), metallic=0.92, rough_lo=0.16, rough_hi=0.26, coat=0.2)

    mat_ball_blue = make_metal_mat("BallBlue", (0.04, 0.24, 0.58), metallic=0.90, rough_lo=0.07, rough_hi=0.12, coat=0.45, bump_str=0.005)
    mat_ball_copper = make_metal_mat("BallCopper", (0.78, 0.26, 0.07), metallic=0.94, rough_lo=0.07, rough_hi=0.12, coat=0.45, bump_str=0.005)
    mat_ball_gold = make_metal_mat("BallGold", (0.94, 0.70, 0.16), metallic=0.96, rough_lo=0.06, rough_hi=0.11, coat=0.45, bump_str=0.005)
    mat_ring = make_metal_mat("BrightPin", (0.94, 0.95, 0.96), metallic=0.85, rough_lo=0.10, rough_hi=0.15)
    mat_glow = make_glow_mat("CycloidGlowMat", (1.0, 0.58, 0.12), strength=6.0)

    # クルミ材の重厚な土台プレート＋真鍮の脚4本
    base_len = W + 0.18
    make_box("BasePlinth", (base_len, 0.28, 0.024), loc=(0.0, 0.0, 0.017), mat=mat_walnut, bevel=0.004)
    for fx in (-base_len / 2 + 0.05, base_len / 2 - 0.05):
        for fy in (-0.10, 0.10):
            make_cyl(f"Foot_{fx:.2f}_{fy:.2f}", r=0.016, d=0.006, loc=(fx, fy, 0.003), mat=mat_brass)

    # 3本の精密レール＋クルミ材アーチ支持体
    pts_str = straight_pts(48)
    pts_cyc = cycloid_pts(96)
    build_channel_rail("Rail_Blue_Straight", pts_str, Y_BLUE, half_w=0.018, rail_mat=mat_blue)
    build_walnut_support("Support_Blue", pts_str, Y_BLUE, thickness=0.022, mat=mat_walnut)

    build_channel_rail("Rail_Copper_Cycloid", pts_cyc, Y_COPPER, half_w=0.018, rail_mat=mat_copper)
    build_walnut_support("Support_Copper", pts_cyc, Y_COPPER, thickness=0.022, mat=mat_walnut)

    # 等時性テスト用（金の玉用サイクロイド並走サブレール：手前に低く美しく配置）
    build_channel_rail("Rail_Gold_Cycloid", pts_cyc, Y_GOLD, half_w=0.016, rail_mat=mat_copper_sub)
    build_walnut_support("Support_Gold", pts_cyc, Y_GOLD, thickness=0.018, mat=mat_walnut)

    # スタート側の真鍮ピボット支柱＋開閉ゲート
    z_top = Z_GOAL + H
    for gy in (Y_GOLD - 0.032, Y_BLUE + 0.032):
        make_box(f"GatePost_{gy:.2f}", (0.016, 0.014, 0.11), loc=(X0 + 0.032, gy, z_top + 0.025), mat=mat_brass, bevel=0.002)
    gate_pivot = bpy.data.objects.new("StartGate_Pivot", None)
    bpy.context.collection.objects.link(gate_pivot)
    gate_pivot.location = (X0 + 0.032, 0.0, z_top + 0.070)
    make_cyl("GateAxle", r=0.005, d=0.26, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), mat=mat_steel, parent=gate_pivot)
    gate_bar = make_box("GateBar", (0.008, 0.22, 0.075), loc=(0, 0, -0.040), mat=mat_brass, bevel=0.002)
    gate_bar.parent = gate_pivot

    # ゴール側の真鍮フィニッシュベル＋ストッパー
    x_goal = X0 + W
    for label, gy in (("Blue", Y_BLUE), ("Copper", Y_COPPER), ("Gold", Y_GOLD)):
        make_box(f"GoalStop_{label}", (0.018, 0.036, 0.055), loc=(x_goal + 0.032, gy, Z_GOAL + 0.022), mat=mat_brass, bevel=0.002)
        make_cyl(f"GoalBell_{label}", r=0.018, d=0.010, loc=(x_goal + 0.022, gy, Z_GOAL + 0.030), rot=(0, math.pi / 2, 0), mat=mat_brass)

    # 鋼球3個（青・銅・金）
    ball_blue = make_ball("Ball_Blue", mat_ball_blue, mat_ring)
    ball_copper = make_ball("Ball_Copper", mat_ball_copper, mat_ring)
    ball_gold = make_ball("Ball_Gold", mat_ball_gold, mat_ring)

    # H_end で光るサイクロイド曲線リビール
    h_start = next(s["start"] for s in EDIT["shots"] if s["id"] == "H_end")
    build_glow_reveal(pts_cyc, Y_COPPER, h_start + 0.5, h_start + 3.2, mat_glow)

    # 球・ゲートのキーフレーム焼き込み
    for idx, fr in enumerate(SIM["frames"]):
        f = idx + 1
        b, c, g = fr["blue"], fr["copper"], fr["gold"]

        ball_blue.location = (b["x"], Y_BLUE, b["z"])
        ball_blue.rotation_euler = (0.0, b["rot"], 0.0)
        ball_blue.keyframe_insert("location", frame=f)
        ball_blue.keyframe_insert("rotation_euler", frame=f)

        ball_copper.location = (c["x"], Y_COPPER, c["z"])
        ball_copper.rotation_euler = (0.0, c["rot"], 0.0)
        ball_copper.keyframe_insert("location", frame=f)
        ball_copper.keyframe_insert("rotation_euler", frame=f)

        if fr["show_gold"]:
            ball_gold.location = (g["x"], Y_GOLD, g["z"])
            ball_gold.rotation_euler = (0.0, g["rot"], 0.0)
            ball_gold.scale = (1.0, 1.0, 1.0)
        else:
            ball_gold.location = (g["x"], Y_GOLD, -1.0)
            ball_gold.scale = (0.001, 0.001, 0.001)
        ball_gold.keyframe_insert("location", frame=f)
        ball_gold.keyframe_insert("rotation_euler", frame=f)
        ball_gold.keyframe_insert("scale", frame=f)

        # スタートゲート開閉（+Y回りに持ち上がる）
        gate_pivot.rotation_euler = (0.0, -fr["gate"] * math.radians(68.0), 0.0)
        gate_pivot.keyframe_insert("rotation_euler", frame=f)

    # ---------------------------------------------------------------- 8カット・シネマティックカメラ（galton/pendulum 準拠）
    def fr_at(f):
        return SIM["frames"][min(max(0, f - 1), len(SIM["frames"]) - 1)]

    def cam_A_hook(tv, u, f):
        # 全体像を左斜め前からゆっくりドリー（2本の坂の形が一目で分かる）
        e = smooth(u)
        loc = vlerp(Vector((-0.36, -1.48, 0.56)), Vector((-0.14, -1.36, 0.48)), e)
        tgt = Vector((0.0, 0.0, 0.30))
        return dict(loc=loc + handheld(tv, 0.003), target=tgt, lens=36, focus=(tgt - loc).length, fstop=4.0)

    def cam_B_gate(tv, u, f):
        # スタートゲートと2つの鋼球をマクロ接写（f/2.6 浅いボケ）
        e = smooth(u)
        loc = vlerp(Vector((X0 - 0.16, -0.44, z_top + 0.10)), Vector((X0 + 0.08, -0.40, z_top + 0.06)), e)
        tgt = Vector((X0 + 0.02, 0.02, z_top + 0.01))
        return dict(loc=loc + handheld(tv, 0.0012), target=tgt, lens=52, focus=(tgt - loc).length, fstop=2.6)

    def cam_C_drop(tv, u, f):
        # スタート直後の急降下を低い位置から銅球追従（一気に加速する迫力）
        fr = fr_at(f)
        cx, cz = fr["copper"]["x"], fr["copper"]["z"]
        e = smooth(u)
        loc = Vector((lerp(X0 + 0.06, cx + 0.16, e), -0.56, lerp(z_top - 0.06, cz + 0.08, e)))
        tgt = Vector((cx, Y_COPPER + 0.03, cz + 0.02))
        return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=44, focus=(tgt - loc).length, fstop=3.0)

    def cam_D_overtake(tv, u, f):
        # 中盤：やや高い斜め3/4から2球の差が広がる様子を追従
        fr = fr_at(f)
        mx = 0.5 * (fr["copper"]["x"] + fr["blue"]["x"])
        mz = 0.5 * (fr["copper"]["z"] + fr["blue"]["z"])
        e = smoother(u)
        loc = Vector((lerp(mx - 0.25, mx + 0.22, e), -0.82, lerp(0.58, 0.44, e)))
        tgt = Vector((mx, 0.02, mz))
        return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=40, focus=(tgt - loc).length, fstop=3.8)

    def cam_E_finish(tv, u, f):
        # ゴール地点の真鍮ベルをローアングル接写（銅の圧勝→青の遅れを写真判定アングルで）
        e = smooth(u)
        loc = vlerp(Vector((x_goal + 0.18, -0.46, Z_GOAL + 0.12)), Vector((x_goal + 0.06, -0.42, Z_GOAL + 0.10)), e)
        tgt = Vector((x_goal - 0.02, 0.01, Z_GOAL + 0.03))
        return dict(loc=loc + handheld(tv, 0.0012), target=tgt, lens=50, focus=(tgt - loc).length, fstop=2.6)

    def cam_F_compare(tv, u, f):
        # 真横に近いクリーンな全体俯瞰（下段HUDと合わせて速度差・距離差を一目瞭然に）
        e = smoother(u)
        loc = vlerp(Vector((-0.05, -1.52, 0.42)), Vector((0.05, -1.46, 0.40)), e)
        tgt = Vector((0.0, 0.0, 0.31))
        return dict(loc=loc + handheld(tv, 0.0015), target=tgt, lens=36, focus=(tgt - loc).length, fstop=5.6)

    def cam_G_tautochrone(tv, u, f):
        # 等時性テスト：銅の玉（頂上）と金の玉（途中）が同時にゴールへ吸い込まれるスイープ
        e = smoother(u)
        loc = vlerp(Vector((-0.24, -1.48, 0.62)), Vector((0.30, -1.06, 0.36)), e)
        tgt = vlerp(Vector((-0.02, -0.04, 0.29)), Vector((x_goal - 0.08, -0.04, Z_GOAL + 0.06)), e)
        return dict(loc=loc + handheld(tv, 0.002), target=tgt, lens=lerp(36, 42, e), focus=(tgt - loc).length, fstop=3.5)

    def cam_H_end(tv, u, f):
        # ヒーローの引きカット＋光るサイクロイド曲線で余韻を残して終了
        e = smoother(u)
        loc = vlerp(Vector((0.08, -1.36, 0.48)), Vector((0.28, -1.78, 0.64)), e)
        tgt = Vector((0.0, 0.0, 0.29))
        return dict(loc=loc + handheld(tv, 0.0025), target=tgt, lens=lerp(38, 34, e), focus=(tgt - loc).length, fstop=5.0)

    CAMS = {
        "A_hook": cam_A_hook,
        "B_gate": cam_B_gate,
        "C_drop": cam_C_drop,
        "D_overtake": cam_D_overtake,
        "E_finish": cam_E_finish,
        "F_compare": cam_F_compare,
        "G_tautochrone": cam_G_tautochrone,
        "H_end": cam_H_end,
    }

    sc = bpy.context.scene
    for s in EDIT["shots"]:
        cd = bpy.data.cameras.new(f"Cam_{s['id']}")
        cd.sensor_fit = "HORIZONTAL"
        cd.sensor_width = 36.0
        cd.dof.use_dof = True
        cd.dof.aperture_blades = 7
        cd.clip_start = 0.005
        cd.clip_end = 50.0
        cam = bpy.data.objects.new(f"Cam_{s['id']}", cd)
        sc.collection.objects.link(cam)
        f0 = int(round(s["start"] * FPS)) + 1
        f1 = int(round(s["end"] * FPS))
        for f in range(f0, f1 + 1):
            tv = (f - 1) / FPS
            u = (f - f0) / max(1, f1 - f0)
            c = CAMS[s["id"]](tv, u, f)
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

    out = ROOT / "data" / "brachistochrone.blend"
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print("saved", out, "frames", SIM["n_frames"])


if __name__ == "__main__":
    main()
