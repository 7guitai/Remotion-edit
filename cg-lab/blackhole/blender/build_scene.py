"""超巨大ブラックホール（TON 618）への連続対数ズームアウト 3DCG シーンを Blender 4.5 で構築する。
  blender -b -P blender/build_scene.py → data/blackhole.blend
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Quaternion, Vector, noise

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
SIM = json.loads((ROOT / "data" / "sim.json").read_text(encoding="utf-8"))
EDIT = json.loads((ROOT / "edit.json").read_text(encoding="utf-8"))
FPS = EDIT["fps"]


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def smooth_shade(obj):
    if obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True


def make_space_world(sc):
    """深宇宙の星々＋淡い銀河帯のワールドシェーダー。"""
    world = bpy.data.worlds.new("DeepSpace")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nd, ln = nt.nodes, nt.links
    for n in list(nd):
        nd.remove(n)

    out = nd.new("ShaderNodeOutputWorld")
    bg = nd.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.0

    tc = nd.new("ShaderNodeTexCoord")

    # 星（Voronoi の Distance を鋭い ColorRamp で点光源化）
    vor = nd.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 160.0
    ramp_star = nd.new("ShaderNodeValToRGB")
    ramp_star.color_ramp.elements[0].position = 0.0
    ramp_star.color_ramp.elements[0].color = (1.0, 0.98, 0.95, 1.0)
    ramp_star.color_ramp.elements[1].position = 0.045
    ramp_star.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)

    # 銀河の淡い星雲ダスト
    ns = nd.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.2
    ns.inputs["Detail"].default_value = 6.0
    ramp_neb = nd.new("ShaderNodeValToRGB")
    ramp_neb.color_ramp.elements[0].position = 0.48
    ramp_neb.color_ramp.elements[0].color = (0.002, 0.003, 0.007, 1.0)
    ramp_neb.color_ramp.elements[1].position = 0.85
    ramp_neb.color_ramp.elements[1].color = (0.014, 0.020, 0.042, 1.0)

    mix = nd.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "ADD"
    mix.inputs["Factor"].default_value = 0.85

    ln.new(tc.outputs["Generated"], vor.inputs["Vector"])
    ln.new(vor.outputs["Distance"], ramp_star.inputs["Fac"])
    ln.new(tc.outputs["Generated"], ns.inputs["Vector"])
    ln.new(ns.outputs["Fac"], ramp_neb.inputs["Fac"])
    ln.new(ramp_neb.outputs["Color"], mix.inputs[6])
    ln.new(ramp_star.outputs["Color"], mix.inputs[7])
    ln.new(mix.outputs[2], bg.inputs["Color"])
    ln.new(bg.outputs["Background"], out.inputs["Surface"])


def make_earth_mat():
    m = bpy.data.materials.new("EarthMat")
    m.use_nodes = True
    nt = m.node_tree
    nd, ln = nt.nodes, nt.links
    bsdf = nd["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.38

    tc = nd.new("ShaderNodeTexCoord")
    ns = nd.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.2
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Roughness"].default_value = 0.6

    ramp = nd.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.46
    ramp.color_ramp.elements[0].color = (0.02, 0.12, 0.42, 1.0)  # Ocean
    e_land = ramp.color_ramp.elements.new(0.54)
    e_land.color = (0.10, 0.34, 0.14, 1.0)                       # Land
    ramp.color_ramp.elements[2].position = 0.78
    ramp.color_ramp.elements[2].color = (0.78, 0.84, 0.90, 1.0)  # Clouds/Ice

    # 大気のリム発光（Layer Weight Fresnel）
    lw = nd.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    ramp_atm = nd.new("ShaderNodeValToRGB")
    ramp_atm.color_ramp.elements[0].position = 0.45
    ramp_atm.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp_atm.color_ramp.elements[1].position = 0.92
    ramp_atm.color_ramp.elements[1].color = (0.18, 0.58, 1.0, 1.0)

    ln.new(tc.outputs["Object"], ns.inputs["Vector"])
    ln.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    ln.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    ln.new(lw.outputs["Facing"], ramp_atm.inputs["Fac"])
    ln.new(ramp_atm.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 2.4
    return m


def make_sun_mat():
    m = bpy.data.materials.new("SunMat")
    m.use_nodes = True
    nt = m.node_tree
    nd, ln = nt.nodes, nt.links
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    em = nd.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 7.5

    tc = nd.new("ShaderNodeTexCoord")
    ns = nd.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 7.5
    ns.inputs["Detail"].default_value = 8.0
    ramp = nd.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.85, 0.22, 0.02, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (1.0, 0.85, 0.35, 1.0)

    ln.new(tc.outputs["Object"], ns.inputs["Vector"])
    ln.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    ln.new(ramp.outputs["Color"], em.inputs["Color"])
    ln.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def make_event_horizon_mat():
    m = bpy.data.materials.new("EventHorizon")
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 1.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    return m


def make_photon_ring_mat():
    """どの角度から見ても事象の地平面の縁に沿う重力レンズ・フォトンリング。"""
    m = bpy.data.materials.new("PhotonRingMat")
    m.use_nodes = True
    nt = m.node_tree
    nd, ln = nt.nodes, nt.links
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    mix_sh = nd.new("ShaderNodeMixShader")
    transp = nd.new("ShaderNodeBsdfTransparent")
    em = nd.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.84, 0.48, 1.0)
    em.inputs["Strength"].default_value = 6.5

    lw = nd.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25
    ramp = nd.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.58
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.88
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    ln.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    ln.new(ramp.outputs["Color"], mix_sh.inputs["Fac"])
    ln.new(transp.outputs["BSDF"], mix_sh.inputs[1])
    ln.new(em.outputs["Emission"], mix_sh.inputs[2])
    ln.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def make_accretion_mat(name, inner_col=(1.0, 0.86, 0.45), outer_col=(0.82, 0.20, 0.02), strength=3.4):
    """半径方向＋渦巻きノイズで輝くブラックホール降着円盤シェーダー。"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nd, ln = nt.nodes, nt.links
    for n in list(nd):
        nd.remove(n)

    out = nd.new("ShaderNodeOutputMaterial")
    mix_sh = nd.new("ShaderNodeMixShader")
    transp = nd.new("ShaderNodeBsdfTransparent")
    em = nd.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength

    tc = nd.new("ShaderNodeTexCoord")
    vec_len = nd.new("ShaderNodeVectorMath")
    vec_len.operation = "LENGTH"
    ln.new(tc.outputs["Object"], vec_len.inputs[0])

    ns = nd.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 5.5
    ns.inputs["Detail"].default_value = 7.0
    ns.inputs["Distortion"].default_value = 3.2
    ln.new(tc.outputs["Object"], ns.inputs["Vector"])

    mr_col = nd.new("ShaderNodeMapRange")
    mr_col.inputs["From Min"].default_value = 0.60
    mr_col.inputs["From Max"].default_value = 1.75
    ln.new(vec_len.outputs["Value"], mr_col.inputs["Value"])

    ramp_col = nd.new("ShaderNodeValToRGB")
    ramp_col.color_ramp.elements[0].position = 0.0
    ramp_col.color_ramp.elements[0].color = (*inner_col, 1.0)
    ramp_col.color_ramp.elements[1].position = 0.80
    ramp_col.color_ramp.elements[1].color = (*outer_col, 1.0)
    ln.new(mr_col.outputs["Result"], ramp_col.inputs["Fac"])
    ln.new(ramp_col.outputs["Color"], em.inputs["Color"])

    mr_fade = nd.new("ShaderNodeMapRange")
    mr_fade.inputs["From Min"].default_value = 0.58
    mr_fade.inputs["From Max"].default_value = 1.85
    mr_fade.inputs["To Min"].default_value = 0.92
    mr_fade.inputs["To Max"].default_value = 0.0
    ln.new(vec_len.outputs["Value"], mr_fade.inputs["Value"])

    mult = nd.new("ShaderNodeMath")
    mult.operation = "MULTIPLY"
    ln.new(mr_fade.outputs["Result"], mult.inputs[0])
    ln.new(ns.outputs["Fac"], mult.inputs[1])

    ln.new(mult.outputs["Value"], mix_sh.inputs["Fac"])
    ln.new(transp.outputs["BSDF"], mix_sh.inputs[1])
    ln.new(em.outputs["Emission"], mix_sh.inputs[2])
    ln.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def make_glow_mat(name, color, strength=4.0):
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


def make_jet_mat():
    """両極へ伸びて先端に向かって自然に消える相対論的プラズマジェット。"""
    m = bpy.data.materials.new("RelativisticJet")
    m.use_nodes = True
    nt = m.node_tree
    nd, ln = nt.nodes, nt.links
    for n in list(nd):
        nd.remove(n)
    out = nd.new("ShaderNodeOutputMaterial")
    mix_sh = nd.new("ShaderNodeMixShader")
    transp = nd.new("ShaderNodeBsdfTransparent")
    em = nd.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.35, 0.68, 1.0, 1.0)
    em.inputs["Strength"].default_value = 2.8

    tc = nd.new("ShaderNodeTexCoord")
    sep = nd.new("ShaderNodeSeparateXYZ")
    ln.new(tc.outputs["Object"], sep.inputs["Vector"])
    abs_z = nd.new("ShaderNodeMath")
    abs_z.operation = "ABSOLUTE"
    ln.new(sep.outputs["Z"], abs_z.inputs[0])
    mr_z = nd.new("ShaderNodeMapRange")
    mr_z.inputs["From Min"].default_value = 0.0
    mr_z.inputs["From Max"].default_value = 1.25
    mr_z.inputs["To Min"].default_value = 0.55
    mr_z.inputs["To Max"].default_value = 0.0
    ln.new(abs_z.outputs["Value"], mr_z.inputs["Value"])

    lw = nd.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.45
    inv = nd.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    ln.new(lw.outputs["Facing"], inv.inputs[1])

    mul = nd.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    ln.new(inv.outputs["Value"], mul.inputs[0])
    ln.new(mr_z.outputs["Result"], mul.inputs[1])

    ln.new(mul.outputs["Value"], mix_sh.inputs["Fac"])
    ln.new(transp.outputs["BSDF"], mix_sh.inputs[1])
    ln.new(em.outputs["Emission"], mix_sh.inputs[2])
    ln.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def build_blackhole_assembly(name, eh_mat, ring_mat, disk_mat, jet_mat=None):
    """単位直径 = 1.0 BU（半径 0.5 BU）のブラックホール一式を作る。"""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)

    # 事象の地平面（直径 1.0）
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=0.5, location=(0, 0, 0))
    eh = bpy.context.active_object
    eh.name = name + "_EH"
    eh.data.materials.append(eh_mat)
    smooth_shade(eh)
    eh.parent = root

    # フォトンリング（Fresnel 縁発光シェル）
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=0.535, location=(0, 0, 0))
    pr = bpy.context.active_object
    pr.name = name + "_PhotonRing"
    pr.data.materials.append(ring_mat)
    pr.visible_shadow = False
    smooth_shade(pr)
    pr.parent = root

    # 降着円盤（平らなリング：内径 0.58 〜 外径 1.85）
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=1.85, depth=0.018, location=(0, 0, 0))
    disk = bpy.context.active_object
    disk.name = name + "_Disk"
    disk.rotation_euler = (math.radians(11), math.radians(-6), 0)
    disk.data.materials.append(disk_mat)
    disk.visible_shadow = False
    smooth_shade(disk)
    disk.parent = root

    # 相対論的ジェット（TON 618 用）
    if jet_mat is not None:
        for sign, lbl in ((1, "Top"), (-1, "Bot")):
            bpy.ops.mesh.primitive_cone_add(
                vertices=32, radius1=0.03, radius2=0.18, depth=2.5,
                location=(0, 0, sign * 1.40),
                rotation=(0 if sign > 0 else math.pi, 0, 0),
            )
            jet = bpy.context.active_object
            jet.name = f"{name}_Jet_{lbl}"
            jet.data.materials.append(jet_mat)
            jet.visible_shadow = False
            smooth_shade(jet)
            jet.parent = root

    return root


def build_solar_system(orbit_mat, sun_mat, earth_mat):
    """単位直径 = 1.0 BU（海王星軌道直径 = 1.0 BU）の太陽系軌道群。"""
    root = bpy.data.objects.new("SolarSystem_Root", None)
    bpy.context.collection.objects.link(root)

    # 中心の小さな太陽（実寸比は極小だが視認性のためわずかに発光点を配置）
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.012, location=(0, 0, 0))
    s = bpy.context.active_object
    s.name = "Solar_CenterSun"
    s.data.materials.append(sun_mat)
    s.parent = root

    # 惑星軌道（海王星=0.5, 天王星=0.32, 土星=0.16, 木星=0.087, 火星=0.025, 地球=0.017）
    for idx, rad in enumerate((0.50, 0.32, 0.16, 0.087)):
        bpy.ops.mesh.primitive_torus_add(
            major_segments=96, minor_segments=8,
            major_radius=rad, minor_radius=0.0022,
            location=(0, 0, 0),
        )
        tor = bpy.context.active_object
        tor.name = f"Orbit_{idx}"
        tor.data.materials.append(orbit_mat)
        smooth_shade(tor)
        tor.parent = root
    return root


def main():
    clear_scene()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 24
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transparent_max_bounces = 6
    sc.cycles.use_denoising = True
    sc.render.resolution_x = EDIT["width"]
    sc.render.resolution_y = EDIT["height"]
    sc.render.fps = FPS
    sc.frame_start = 1
    sc.frame_end = SIM["n_frames"]

    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.15

    make_space_world(sc)

    # キー太陽光（地球や軌道に立体的な明暗をつける）
    sun_d = bpy.data.lights.new("CosmicSun", type="SUN")
    sun_d.energy = 4.2
    sun_d.color = (1.0, 0.96, 0.90)
    sun_o = bpy.data.objects.new("CosmicSun", sun_d)
    bpy.context.collection.objects.link(sun_o)
    sun_o.rotation_euler = (math.radians(55), math.radians(-20), math.radians(-35))

    # マテリアル
    mat_earth = make_earth_mat()
    mat_sun = make_sun_mat()
    mat_eh = make_event_horizon_mat()
    mat_ring = make_photon_ring_mat()
    mat_disk_st = make_accretion_mat("DiskStellar", (1.0, 0.85, 0.45), (0.95, 0.30, 0.04), strength=3.4)
    mat_disk_m87 = make_accretion_mat("DiskM87", (1.0, 0.78, 0.35), (0.85, 0.22, 0.03), strength=3.2)
    mat_disk_ton = make_accretion_mat("DiskTON618", (1.0, 0.88, 0.55), (0.90, 0.28, 0.03), strength=3.6)
    mat_orbit = make_glow_mat("OrbitGlow", (0.28, 0.68, 1.0), strength=3.2)
    mat_jet = make_jet_mat()

    # 天体アセット（すべて単位直径 = 1.0 BU 基準）
    bh_stellar = build_blackhole_assembly("BH_Stellar", mat_eh, mat_ring, mat_disk_st)
    bh_stellar.location = (-0.85, 0.0, 0.0)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=0.5, location=(0, 0, 0))
    earth = bpy.context.active_object
    earth.name = "Earth"
    earth.data.materials.append(mat_earth)
    smooth_shade(earth)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=0.5, location=(0, 0, 0))
    sun = bpy.context.active_object
    sun.name = "Sun"
    sun.data.materials.append(mat_sun)
    smooth_shade(sun)

    solar_sys = build_solar_system(mat_orbit, mat_sun, mat_earth)
    solar_sys.rotation_euler = (math.radians(18), 0, 0)

    bh_m87 = build_blackhole_assembly("BH_M87", mat_eh, mat_ring, mat_disk_m87)
    bh_ton = build_blackhole_assembly("BH_TON618", mat_eh, mat_ring, mat_disk_ton, jet_mat=mat_jet)

    # カメラ（滑らかな宇宙空間の周回ドリフト＋浅いボケ）
    cd = bpy.data.cameras.new("CosmicCam")
    cd.sensor_fit = "HORIZONTAL"
    cd.sensor_width = 36.0
    cd.lens = 38.0
    cd.dof.use_dof = True
    cd.dof.aperture_blades = 7
    cd.dof.aperture_fstop = 4.0
    cam = bpy.data.objects.new("CosmicCam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def set_scale(obj, s):
        if s <= 0.0:
            obj.scale = (0.0001, 0.0001, 0.0001)
            obj.hide_render = True
        else:
            obj.scale = (s, s, s)
            obj.hide_render = False

    # 毎フレームのアニメーション焼き込み
    for idx, fr in enumerate(SIM["frames"]):
        f = idx + 1
        t = fr["t"]

        # 恒星質量ブラックホールは地球の横に少しずらして比較配置
        s_st = fr["s_bh_st"]
        set_scale(bh_stellar, s_st)
        bh_stellar.location = (-0.75 * max(fr["s_earth"], 0.15) - 0.55 * s_st, 0.0, 0.0)
        bh_stellar.rotation_euler = (0.0, 0.0, t * 0.45)
        bh_stellar.keyframe_insert("scale", frame=f)
        bh_stellar.keyframe_insert("location", frame=f)
        bh_stellar.keyframe_insert("rotation_euler", frame=f)
        bh_stellar.keyframe_insert("hide_render", frame=f)

        # 地球
        set_scale(earth, fr["s_earth"])
        earth.rotation_euler = (math.radians(23.4), 0.0, t * 0.25)
        earth.keyframe_insert("scale", frame=f)
        earth.keyframe_insert("rotation_euler", frame=f)
        earth.keyframe_insert("hide_render", frame=f)

        # 太陽（地球の後ろ側へ自然に重なる）
        set_scale(sun, fr["s_sun"])
        sun.location = (0.0, 0.15 * fr["s_sun"], 0.0)
        sun.rotation_euler = (0.0, 0.0, t * 0.12)
        sun.keyframe_insert("scale", frame=f)
        sun.keyframe_insert("location", frame=f)
        sun.keyframe_insert("rotation_euler", frame=f)
        sun_key = sun.keyframe_insert("hide_render", frame=f)

        # 太陽系
        set_scale(solar_sys, fr["s_solar"])
        solar_sys.rotation_euler = (math.radians(18), 0.0, t * 0.08)
        solar_sys.keyframe_insert("scale", frame=f)
        solar_sys.keyframe_insert("rotation_euler", frame=f)
        solar_sys.keyframe_insert("hide_render", frame=f)

        # M87*
        set_scale(bh_m87, fr["s_m87"])
        bh_m87.location = (0.0, 0.25 * fr["s_m87"], 0.0)
        bh_m87.rotation_euler = (0.0, 0.0, t * 0.22)
        bh_m87.keyframe_insert("scale", frame=f)
        bh_m87.keyframe_insert("location", frame=f)
        bh_m87.keyframe_insert("rotation_euler", frame=f)
        bh_m87.keyframe_insert("hide_render", frame=f)

        # TON 618
        set_scale(bh_ton, fr["s_ton"])
        bh_ton.location = (0.0, 0.35 * fr["s_ton"], 0.0)
        bh_ton.rotation_euler = (0.0, 0.0, t * 0.16)
        bh_ton.keyframe_insert("scale", frame=f)
        bh_ton.keyframe_insert("location", frame=f)
        bh_ton.keyframe_insert("rotation_euler", frame=f)
        bh_ton.keyframe_insert("hide_render", frame=f)

        # カメラのシネマティックな緩やかな旋回
        ang = 0.06 * math.sin(t * 0.18)
        cam_loc = Vector((1.6 * math.sin(t * 0.07), -9.6, 1.35 + 0.55 * math.sin(t * 0.11)))
        tgt = Vector((0.0, 0.0, 0.0))
        cam.location = cam_loc
        d = tgt - cam_loc
        q = d.to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), ang * 0.25)
        cam.rotation_mode = "QUATERNION"
        cam.rotation_quaternion = q
        cd.dof.focus_distance = d.length
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cd.dof.keyframe_insert("focus_distance", frame=f)

    out = ROOT / "data" / "blackhole.blend"
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    print("saved", out, "frames", SIM["n_frames"])


if __name__ == "__main__":
    main()
