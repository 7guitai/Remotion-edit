"""アリストテレスの車輪（大小同軸車輪）の 3DCG シーンを Blender 4.5 で構築する。
  blender -b -P blender/build_scene.py → data/wheel.blend
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
SIM = json.loads((ROOT / "data" / "sim.json").read_text(encoding="utf-8"))
EDIT = json.loads((ROOT / "edit.json").read_text(encoding="utf-8"))

R = SIM["R"]          # 1.0
r = SIM["r"]          # 0.5
L_BIG = SIM["L_big"]
X0 = SIM["X0"]
Y_BLUE = 0.28
Y_COPPER = -0.26
Z_BLUE_TRACK = 0.0
Z_COPPER_TRACK = R - r  # 0.5
Z_AXLE = R              # 1.0


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, color, metallic=0.0, roughness=0.4, coat=0.0, emission=None, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 0.35
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
    return m


def add_bevel(obj, width=0.012, segments=2):
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"


def smooth_shade(obj):
    if obj.type == "MESH" and obj.data:
        for p in obj.data.polygons:
            p.use_smooth = True


def make_cylinder(name, radius, depth, loc=(0, 0, 0), rot=(0, 0, 0), verts=64, mat=None, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if mat:
        o.data.materials.append(mat)
    if parent:
        o.parent = parent
    smooth_shade(o)
    return o


def make_box(name, size, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        add_bevel(o, bevel, 2)
    if mat:
        o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o


def build_wheel(prefix, radius, inner_r, width, y_pos, n_ticks, rim_mat, steel_mat, tick_mat, mark_mat):
    """回転軸（Y軸回り）を持つ精密機械風の車輪アセンブリを作成する。"""
    empty = bpy.data.objects.new(f"{prefix}_Root", None)
    bpy.context.collection.objects.link(empty)
    empty.location = (X0, y_pos, Z_AXLE)

    # 外周リム（トーラス＋円筒リングの代わりに中空リングをメッシュで構築）
    bm_mesh = bpy.data.meshes.new(f"{prefix}_RimMesh")
    rim = bpy.data.objects.new(f"{prefix}_Rim", bm_mesh)
    bpy.context.collection.objects.link(rim)
    rim.parent = empty

    import bmesh
    bm = bmesh.new()
    segs = 96
    hw = width / 2.0
    rings = []
    # 断面4点（面取り用に8点）
    c = 0.016
    profile = [
        (inner_r + c, -hw),
        (radius - c, -hw),
        (radius, -hw + c),
        (radius, hw - c),
        (radius - c, hw),
        (inner_r + c, hw),
        (inner_r, hw - c),
        (inner_r, -hw + c),
    ]
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for rad, yy in profile:
            v = bm.verts.new((rad * ca, yy, rad * sa))
            ring.append(v)
        rings.append(ring)
    n_p = len(profile)
    for i in range(segs):
        r0 = rings[i]
        r1 = rings[(i + 1) % segs]
        for j in range(n_p):
            jn = (j + 1) % n_p
            bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
    bm.normal_update()
    bm.to_mesh(bm_mesh)
    bm.free()
    rim.data.materials.append(rim_mat)
    smooth_shade(rim)

    # ハブ
    hub_r = max(0.14, inner_r * 0.34)
    make_cylinder(
        f"{prefix}_Hub",
        radius=hub_r,
        depth=width * 1.12,
        loc=(0, 0, 0),
        rot=(math.pi / 2, 0, 0),
        verts=48,
        mat=steel_mat,
        parent=empty,
    )

    # スポーク6本
    spoke_len = inner_r - hub_r * 0.7
    spoke_thick = 0.055 if radius > 0.7 else 0.042
    for k in range(6):
        ang = k * math.pi / 3.0
        mid = (inner_r + hub_r * 0.7) * 0.5
        sx = mid * math.sin(ang)
        sz = -mid * math.cos(ang)
        make_box(
            f"{prefix}_Spoke_{k}",
            size=(spoke_thick, width * 0.45, spoke_len),
            loc=(sx, 0, sz),
            rot=(0, -ang, 0),
            mat=rim_mat,
            parent=empty,
            bevel=0.008,
        )

    # 外周の目盛りピン（-Z が初期接点 θ=0）
    for k in range(n_ticks):
        ang = k * (2.0 * math.pi / n_ticks)
        px = (radius - 0.01) * math.sin(ang)
        pz = -(radius - 0.01) * math.cos(ang)
        is_zero = (k == 0)
        mat = mark_mat if is_zero else tick_mat
        sx = 0.045 if is_zero else 0.026
        sz = 0.075 if is_zero else 0.048
        make_box(
            f"{prefix}_Tick_{k}",
            size=(sx, width * 1.06, sz),
            loc=(px, 0, pz),
            rot=(0, -ang, 0),
            mat=mat,
            parent=empty,
            bevel=0.004,
        )

    # 基準点マーカー（前面に分かりやすい丸ピン）
    make_cylinder(
        f"{prefix}_ZeroPin",
        radius=0.055 if radius > 0.7 else 0.045,
        depth=0.06,
        loc=(0, -width * 0.52, -(radius - 0.11)),
        rot=(math.pi / 2, 0, 0),
        verts=32,
        mat=mark_mat,
        parent=empty,
    )

    return empty


def build_track(prefix, z_top, y_center, width, thickness, rail_mat, tick_mat, post_mat, trail_mat):
    """精密目盛り付きレールと動的軌跡バーを作成する。"""
    rail_len = L_BIG + 1.4
    make_box(
        f"{prefix}_Rail",
        size=(rail_len, width, thickness),
        loc=(0.0, y_center, z_top - thickness / 2.0),
        mat=rail_mat,
        bevel=0.012,
    )

    # レール上の13目盛り（0..12、間隔 = L_BIG/12）
    for i in range(13):
        tx = X0 + L_BIG * (i / 12.0)
        is_major = i in (0, 6, 12)
        tw = 0.032 if is_major else 0.018
        th = 0.014 if is_major else 0.010
        mat = post_mat if is_major else tick_mat
        make_box(
            f"{prefix}_Scale_{i}",
            size=(tw, width * 0.96, th),
            loc=(tx, y_center, z_top + th / 2.0 - 0.002),
            mat=mat,
            bevel=0.002,
        )

    # 動的軌跡バー（原点 X0 にピボットを置き、Xスケールで伸ばす）
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.5, 0.0, 0.0))
    bar = bpy.context.active_object
    bar.name = f"{prefix}_Trail"
    # 頂点を [0, 1] にシフトして X0 基準でスケールできるようにする
    for v in bar.data.vertices:
        v.co.x += 0.5
    bar.location = (X0, y_center, z_top + 0.007)
    bar.scale = (0.001, width * 0.42, 0.012)
    bar.data.materials.append(trail_mat)
    return bar


def setup_studio_and_lights():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 64
    sc.cycles.use_denoising = True
    sc.render.resolution_x = EDIT["width"]
    sc.render.resolution_y = EDIT["height"]
    sc.render.fps = EDIT["fps"]
    sc.frame_start = 1
    sc.frame_end = SIM["n_frames"]

    # 明るいクリーム背景（@nazenotane 風の原理模型スタジオ）
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("CreamStudio")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    # Linear RGB for warm cream #F2EEE5 (~0.88, 0.85, 0.78 linear)
    bg.inputs["Color"].default_value = (0.87, 0.84, 0.78, 1.0)
    bg.inputs["Strength"].default_value = 1.0

    # シャドウキャッチャー床（クリーム背景に自然な接地影だけ落とす）
    bpy.ops.mesh.primitive_plane_add(size=30.0, location=(0, 0, -0.22))
    floor = bpy.context.active_object
    floor.name = "ShadowFloor"
    floor.is_shadow_catcher = True

    # 3点ソフトスタジオ照明
    def add_area(name, loc, rot_deg, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        bpy.context.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        return lo

    add_area("KeyLight", (-4.5, -7.5, 6.8), (48, 0, -30), energy=820, size=5.0, color=(1.0, 0.98, 0.94))
    add_area("FillLight", (5.5, -6.5, 4.2), (60, 0, 38), energy=340, size=5.5, color=(0.94, 0.97, 1.0))
    add_area("RimLight", (0.5, 5.5, 5.5), (125, 0, 175), energy=520, size=4.5, color=(1.0, 0.99, 0.96))


def make_camera(name, loc, target, lens=52.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36.0
    cd.sensor_fit = "HORIZONTAL"
    co = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(co)
    co.location = loc
    direction = Vector(target) - Vector(loc)
    co.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return co


def main():
    clear_scene()
    setup_studio_and_lights()

    # マテリアル（青：一定 / 銅：比較対象 / つや消しスチール / 落ち着いたダークスレートレール）
    mat_blue = make_mat("SteelBlue", (0.035, 0.16, 0.35), metallic=0.72, roughness=0.26, coat=0.25)
    mat_copper = make_mat("SatinCopper", (0.62, 0.21, 0.065), metallic=0.84, roughness=0.24, coat=0.20)
    mat_steel = make_mat("BrushedSteel", (0.58, 0.60, 0.63), metallic=0.88, roughness=0.24)
    mat_tick = make_mat("BrightSilver", (0.90, 0.91, 0.93), metallic=0.65, roughness=0.22)
    mat_mark = make_mat("GoldMarker", (0.95, 0.72, 0.14), metallic=0.50, roughness=0.20, emission=(0.95, 0.72, 0.14))
    mat_rail = make_mat("RailSlate", (0.28, 0.27, 0.25), metallic=0.22, roughness=0.48)
    mat_rail_dark = make_mat("RailPillar", (0.18, 0.17, 0.16), metallic=0.35, roughness=0.42)
    mat_scale = make_mat("ScaleTick", (0.85, 0.83, 0.78), metallic=0.1, roughness=0.4)
    mat_post = make_mat("ScaleMajor", (0.98, 0.96, 0.92), metallic=0.15, roughness=0.3)
    mat_trail_blue = make_mat("TrailBlue", (0.09, 0.36, 0.68), metallic=0.1, roughness=0.30, emission=(0.09, 0.36, 0.68))
    mat_trail_copper = make_mat("TrailCopper", (0.82, 0.30, 0.10), metallic=0.1, roughness=0.30, emission=(0.82, 0.30, 0.10))

    # 2段レール構築
    blue_trail = build_track(
        "Lower", Z_BLUE_TRACK, Y_BLUE, width=0.46, thickness=0.22,
        rail_mat=mat_rail, tick_mat=mat_scale, post_mat=mat_post, trail_mat=mat_trail_blue,
    )
    copper_trail = build_track(
        "Upper", Z_COPPER_TRACK, Y_COPPER, width=0.34, thickness=0.14,
        rail_mat=mat_rail, tick_mat=mat_scale, post_mat=mat_post, trail_mat=mat_trail_copper,
    )

    # 上段レールを支えるスマートな支柱（左右端）
    for px in (-L_BIG / 2.0 - 0.55, L_BIG / 2.0 + 0.55):
        make_box(
            f"UpperPillar_{px:.1f}",
            size=(0.14, 0.28, Z_COPPER_TRACK - 0.14 + 0.22),
            loc=(px, Y_COPPER, (Z_COPPER_TRACK - 0.14 - 0.22) / 2.0),
            mat=mat_rail_dark,
            bevel=0.008,
        )

    # 大小車輪の構築
    blue_wheel = build_wheel(
        "BlueWheel", R, inner_r=0.78, width=0.24, y_pos=Y_BLUE, n_ticks=12,
        rim_mat=mat_blue, steel_mat=mat_steel, tick_mat=mat_tick, mark_mat=mat_mark,
    )
    copper_wheel = build_wheel(
        "CopperWheel", r, inner_r=0.33, width=0.22, y_pos=Y_COPPER, n_ticks=6,
        rim_mat=mat_copper, steel_mat=mat_steel, tick_mat=mat_tick, mark_mat=mat_mark,
    )

    # 連結シャフト（同軸モードのときに大小の車輪をつなぐ）
    axle = make_cylinder(
        "CouplingAxle",
        radius=0.095,
        depth=(Y_BLUE - Y_COPPER) + 0.32,
        loc=(X0, (Y_BLUE + Y_COPPER) / 2.0, Z_AXLE),
        rot=(math.pi / 2, 0, 0),
        verts=48,
        mat=mat_steel,
    )

    # カメラ作成
    # 全体俯瞰（立体感ある軽い3/4アングル、モデルが画面中央に大きく収まる）
    cam_main = make_camera("Cam_Main", loc=(-1.9, -9.2, 2.75), target=(0.0, 0.0, 0.65), lens=38.0)
    # 接点クローズアップ（青・銅の2つの接点とレール目盛りを追従するカメラ）
    cam_close = make_camera("Cam_Closeup", loc=(X0 - 0.45, -4.1, 1.15), target=(X0, 0.0, 0.48), lens=44.0)

    sc = bpy.context.scene
    sc.camera = cam_main

    # タイムラインマーカー（ショットごとにカメラ切替）
    for shot in EDIT["shots"]:
        f_start = int(round(shot["start"] * EDIT["fps"])) + 1
        m = sc.timeline_markers.new(shot["id"], frame=f_start)
        m.camera = cam_close if shot["id"] == "C_closeup" else cam_main

    # キーフレーム設定
    for idx, fr in enumerate(SIM["frames"]):
        f = idx + 1
        # 大輪（青）
        blue_wheel.location = (fr["blue_x"], Y_BLUE, Z_AXLE)
        # 右へ転がる（+X方向）= Y軸回りの正回転（-Zの点が-X側へ持ち上がる）
        blue_wheel.rotation_euler = (0.0, fr["blue_theta"], 0.0)
        blue_wheel.keyframe_insert("location", frame=f)
        blue_wheel.keyframe_insert("rotation_euler", frame=f)

        # 小輪（銅）
        copper_wheel.location = (fr["copper_x"], Y_COPPER, Z_AXLE)
        copper_wheel.rotation_euler = (0.0, fr["copper_theta"], 0.0)
        copper_wheel.keyframe_insert("location", frame=f)
        copper_wheel.keyframe_insert("rotation_euler", frame=f)

        # 連結シャフト（alone モード時は隠す）
        if fr["mode"] == "coupled":
            axle.location = (fr["blue_x"], (Y_BLUE + Y_COPPER) / 2.0, Z_AXLE)
            axle.scale = (1.0, 1.0, 1.0)
        else:
            axle.location = (fr["blue_x"], (Y_BLUE + Y_COPPER) / 2.0, -5.0)
            axle.scale = (0.001, 0.001, 0.001)
        axle.keyframe_insert("location", frame=f)
        axle.keyframe_insert("scale", frame=f)

        # 軌跡バーの長さ
        blue_trail.scale.x = max(0.001, fr["blue_trail"])
        blue_trail.keyframe_insert("scale", index=0, frame=f)
        copper_trail.scale.x = max(0.001, fr["copper_trail"])
        copper_trail.keyframe_insert("scale", index=0, frame=f)

        # クローズアップカメラの追従
        if fr["shot"] == "C_closeup":
            cx = fr["blue_x"]
            cam_close.location = (cx - 0.55, -4.1, 1.15)
            direction = Vector((cx + 0.08, 0.0, 0.48)) - Vector(cam_close.location)
            cam_close.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
            cam_close.keyframe_insert("location", frame=f)
            cam_close.keyframe_insert("rotation_euler", frame=f)

    out_path = ROOT / "data" / "wheel.blend"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out_path), compress=True)
    print("saved", out_path)


if __name__ == "__main__":
    main()
