"""ワイングラスの形と、割れ方（ボロノイの破片）・破片の物理（Bullet）。build_scene.py と試験用スクリプトの両方から使う。

- make_glass(): 回転体のワイングラス（台・脚・ボウル）。ボウルとそれ以外を別のオブジェクトにする。
- fracture(bowl, n): ボウルを n 個の破片に切る（種の点を面の上にばらまき、となりの種との垂直二等分面で切る）。
- simulate(shards, ...): 破片を外向きに飛ばし、机に落とす。Bullet で 240Hz で計算し、毎ステップの行列を返す。
"""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, Quaternion

# 寸法 [m]（机の上面を z=0 とする相対の値。呼ぶ側で平行移動する）
BASE_R, BASE_H = 0.036, 0.004
STEM_R, STEM_TOP = 0.0035, 0.085
BOWL_TOP = 0.200
WALL = 0.0012


def bowl_profile():
    """ボウルの外側の輪郭 (r, z)。下は脚につながり、ふくらんで、ふちで少しすぼまる"""
    pts = []
    n = 48
    for i in range(n + 1):
        u = i / n
        z = STEM_TOP + (BOWL_TOP - STEM_TOP) * u
        r = 0.006 + 0.0395 * math.sin(math.pi * min(1.0, u * 0.78 + 0.02)) ** 0.75 * (1 - 0.12 * u * u)
        if u > 0.65:
            r = r - 0.006 * ((u - 0.65) / 0.35) ** 2
        pts.append((max(r, 0.004), z))
    return pts


def lathe(name, prof_out, prof_in, seg=96, cap_bottom=False):
    """外側と内側の輪郭を回して、厚みのある回転体（閉じた形）を作る"""
    bm = bmesh.new()
    rings_o, rings_i = [], []
    for prof, rings in ((prof_out, rings_o), (prof_in, rings_i)):
        for r, z in prof:
            ring = [bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)]
            rings.append(ring)
    for rings, flip in ((rings_o, False), (rings_i, True)):
        for a, b in zip(rings[:-1], rings[1:]):
            for k in range(seg):
                q = [a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]]
                bm.faces.new(q[::-1] if flip else q)
    # ふち（上で外と内をつなぐ）と、下（内側の底を閉じる）
    a, b = rings_o[-1], rings_i[-1]
    for k in range(seg):
        bm.faces.new([a[k], b[k], b[(k + 1) % seg], a[(k + 1) % seg]])
    a, b = rings_o[0], rings_i[0]
    for k in range(seg):
        bm.faces.new([b[k], a[k], a[(k + 1) % seg], b[(k + 1) % seg]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def make_glass(mat):
    prof = bowl_profile()
    # 内側: 法線の向きに WALL だけ内側。底は脚の上で厚く（内側の底は少し上）
    inner = []
    for i, (r, z) in enumerate(prof):
        if i == 0:
            inner.append((0.0005, STEM_TOP + 0.012))
            continue
        r0, z0 = prof[max(i - 1, 0)]
        r1, z1 = prof[min(i + 1, len(prof) - 1)]
        tz, tr = z1 - z0, r1 - r0
        ln = math.hypot(tz, tr) or 1
        nr, nz = tz / ln, -tr / ln            # 外向きの法線 (r, z)
        ri, zi = r - nr * WALL, z - nz * WALL
        zi = max(zi, STEM_TOP + 0.012)
        inner.append((max(ri, 0.0005), zi))
    bowl = lathe("Bowl", prof, inner)
    # 台と脚（ひとつながり）
    out = [(STEM_R, STEM_TOP + 0.002), (STEM_R * 1.15, STEM_TOP - 0.01), (STEM_R, 0.04), (STEM_R * 1.3, 0.012),
           (BASE_R * 0.5, BASE_H + 0.002), (BASE_R, BASE_H * 0.6), (BASE_R - 0.001, 0.0)]
    inn = [(0.0003, STEM_TOP + 0.002), (0.0003, STEM_TOP - 0.01), (0.0003, 0.04), (0.0003, 0.012),
           (0.0003, BASE_H + 0.001), (0.0003, BASE_H * 0.5), (0.0003, 0.0002)]
    stem = lathe("Stem", out, inn, seg=64)
    for o in (bowl, stem):
        o.data.materials.append(mat)
    return bowl, stem


def _cell(src_bm, seed, others):
    bm = src_bm.copy()
    for o in others:
        n = (o - seed).normalized()
        mid = (o + seed) / 2
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=mid, plane_no=n, clear_outer=True)
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if edges:
            try:
                bmesh.ops.holes_fill(bm, edges=edges, sides=0)
            except Exception:
                pass
        if len(bm.verts) == 0:
            break
    return bm


def fracture(bowl, n=90, seed=7):
    """ボウルを n 個の破片に。種はふち寄りに多く（ふちが大きく揺れて割れる）"""
    rnd = random.Random(seed)
    me = bowl.data
    src = bmesh.new()
    src.from_mesh(me)
    src.transform(bowl.matrix_world)
    # 種: ボウルの外側の面上（高さで重みづけ）
    prof = bowl_profile()
    seeds = []
    while len(seeds) < n:
        u = rnd.random() ** 0.7
        i = min(int(u * (len(prof) - 1)), len(prof) - 2)
        r, z = prof[i]
        a = rnd.random() * 2 * math.pi
        if z < STEM_TOP + 0.02 and rnd.random() < 0.7:
            continue
        seeds.append(Vector((r * math.cos(a), r * math.sin(a), z)) + bowl.matrix_world.translation)
    shards = []
    for k, s in enumerate(seeds):
        others = sorted((o for o in seeds if o is not s), key=lambda o: (o - s).length)[:18]
        bm = _cell(src, s, others)
        if len(bm.faces) < 4:
            bm.free()
            continue
        c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
        bm.transform(Matrix.Translation(-c))
        m2 = bpy.data.meshes.new(f"Shard{k:03d}")
        bm.to_mesh(m2)
        bm.free()
        for p in m2.polygons:
            p.use_smooth = False
        o = bpy.data.objects.new(f"Shard{k:03d}", m2)
        bpy.context.scene.collection.objects.link(o)
        o.location = c
        o.data.materials.append(bowl.data.materials[0])
        shards.append(o)
    src.free()
    return shards


def simulate(shards, passive, center, t_end=2.5, hz=240, seed=3, speed=(0.6, 1.6)):
    """Bullet で破片を計算する。はじめの 2 ステップだけ「動かされる物体」として外向きに動かし、その速さを持たせて放す。
    返り値: [ステップ, 破片, 7]（位置 xyz と四元数 wxyz）"""
    sc = bpy.context.scene
    rnd = random.Random(seed)
    K = 10.0                                   # Bullet は小さすぎる物体が苦手なので、10倍の大きさで計算する
    g0 = sc.gravity.copy()
    sc.gravity = (0, 0, -9.81 * K)
    center = center * K
    saved = {}
    for o in passive + shards:
        saved[o.name] = (o.location.copy(), o.scale.copy())
        o.location = o.location * K
        o.scale = o.scale * K
    bpy.context.view_layer.update()
    fps0 = sc.render.fps
    sc.render.fps = hz
    sc.frame_start, sc.frame_end = 1, int(t_end * hz) + 3
    if sc.rigidbody_world is None:
        bpy.ops.rigidbody.world_add()
    rw = sc.rigidbody_world
    rw.substeps_per_frame = 4
    rw.solver_iterations = 20
    rw.point_cache.frame_start = 1
    rw.point_cache.frame_end = sc.frame_end
    if rw.collection is None:
        rw.collection = bpy.data.collections.new("RigidBodyWorld")
    for o in passive:
        rw.collection.objects.link(o)
        o.rigid_body if o.rigid_body else None
    vels = []
    for o in shards:
        rw.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in passive + shards:
        if o.rigid_body is None:
            # コレクションに入れると rigid_body が作られる（作られないときは ops で）
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            bpy.ops.rigidbody.object_add()
            o.select_set(False)
    # ぶつかる組み合わせ: 破片は机（passive[0]）とだけ。破片どうし・脚とはぶつけない
    # （曲がった殻の破片の凸包は、はじめから互いに重なっていて、ぶつけると弾け飛んでしまう）
    for j, o in enumerate(passive):
        cc = [False] * 20
        cc[0] = True
        if j == 0:
            cc[1] = True
        o.rigid_body.collision_collections = cc
    for o in passive:
        o.rigid_body.type = "PASSIVE"
        o.rigid_body.collision_shape = "MESH"
        o.rigid_body.friction = 0.6
        o.rigid_body.restitution = 0.2
    for o in shards:
        rb = o.rigid_body
        rb.type = "ACTIVE"
        rb.collision_shape = "CONVEX_HULL"
        cc = [False] * 20
        cc[1] = True
        rb.collision_collections = cc
        rb.collision_margin = 0.0004 * K
        rb.friction = 0.45
        rb.restitution = 0.25
        rb.linear_damping = 0.02
        rb.angular_damping = 0.08
        vol = sum(abs(p.area) for p in o.data.polygons) / 2 * 0.0012 + 1e-7
        rb.mass = max(2500 * vol, 0.0002) * K ** 3
        p = o.matrix_world.translation
        d = Vector((p.x - center.x, p.y - center.y, 0))
        d = d.normalized() if d.length > 1e-6 else Vector((1, 0, 0))
        hgt = (p.z - center.z)
        sp = rnd.uniform(*speed) * (0.6 + 0.8 * max(0.0, hgt) / 0.12)
        v = (d * sp + Vector((0, 0, rnd.uniform(0.1, 0.8)))) * K
        w = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * rnd.uniform(10, 40)
        vels.append((v, w))
        # 「動かされる物体」として 1→3 ステップで動かし、3 ステップ目から自由に
        rb.kinematic = True
        rb.keyframe_insert("kinematic", frame=1)
        o.keyframe_insert("location", frame=1)
        o.rotation_mode = "QUATERNION"
        o.keyframe_insert("rotation_quaternion", frame=1)
        q0 = o.rotation_quaternion.copy()
        o.location = p + v * (2 / hz)
        o.rotation_quaternion = Quaternion(w.normalized(), w.length * 2 / hz) @ q0 if w.length > 0 else q0
        o.keyframe_insert("location", frame=3)
        o.keyframe_insert("rotation_quaternion", frame=3)
        o.location = p
        o.rotation_quaternion = q0
        rb.kinematic = False
        rb.keyframe_insert("kinematic", frame=4)
    nstep = int(t_end * hz)
    out = np.zeros((nstep, len(shards), 7), np.float32)
    rw.point_cache.frame_end = nstep + 3
    sc.frame_end = nstep + 3
    sc.frame_set(1)
    sc.frame_set(2)
    for f in range(1, nstep + 1):
        sc.frame_set(f + 2)
        for j, o in enumerate(shards):
            m = o.matrix_world
            loc, rot, _ = m.decompose()
            out[f - 1, j, :3] = loc / K
            out[f - 1, j, 3:] = rot
    sc.render.fps = fps0
    sc.gravity = g0
    sc.frame_set(1)
    for o in passive + shards:
        if o.rigid_body:
            bpy.context.view_layer.objects.active = o
            for x in bpy.context.view_layer.objects:
                x.select_set(False)
            o.select_set(True)
            bpy.ops.rigidbody.object_remove()
        o.location, o.scale = saved[o.name]
    # 物理の設定を外す（あとで毎フレームのキーを入れ直す）
    for o in shards:
        o.animation_data_clear()
    return out
