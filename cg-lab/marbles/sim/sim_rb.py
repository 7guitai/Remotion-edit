"""ビー玉が1秒ごとに2倍に増えて、コップに落ちる剛体シミュレーション（bpy 5.x、ローカル）。
python3 sim/sim_rb.py → data/sim.npz（位置[m]・回転クオータニオン、48fps）
Bullet は小さい物が苦手なので、長さを10倍・重力を10倍にして計算する（時間はそのまま同じ動きになる）。"""
import bpy, math, random, sys
import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan
S = 10.0
SFPS = plan.SFPS
NF = int(plan.SIM_T * SFPS) + 2
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = SFPS
sc.frame_start, sc.frame_end = 1, NF
bpy.ops.rigidbody.world_add()
rw = sc.rigidbody_world
rw.point_cache.frame_start, rw.point_cache.frame_end = 1, NF
rw.substeps_per_frame = 20
rw.solver_iterations = 30
sc.gravity = (0, 0, -9.81 * S)

# 机（上面 z=0）
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -0.05 * S))
tb = bpy.context.object
tb.scale = (1.7 * S, 1.0 * S, 0.1 * S)
bpy.ops.object.transform_apply(scale=True)
zt = max((tb.matrix_world @ __import__("mathutils").Vector(c)).z for c in tb.bound_box)
tb.location.z -= zt
print("table top was", zt)
bpy.ops.rigidbody.object_add(type="PASSIVE")
tb.rigid_body.friction = 0.5
tb.rigid_body.restitution = 0.3
tb.rigid_body.collision_shape = "CONVEX_HULL"

# お盆（底板＋4辺のふち）。コップはお盆の上
def pbox(name, size, loc):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(loc[0] * S, loc[1] * S, loc[2] * S))
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] * S, size[1] * S, size[2] * S)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.rigidbody.object_add(type="PASSIVE")
    o.rigid_body.collision_shape = "CONVEX_HULL"
    o.rigid_body.friction = 0.5
    o.rigid_body.restitution = 0.25
    o.rigid_body.collision_margin = 0.0004 * S
    return o
TX, TY, TB, TR, TH = plan.TRAY
pbox("TrayBase", (TX, TY, TB), (0, 0, TB / 2))
for sx in (-1, 1):
    pbox("TrayX", (TR, TY, TH), (sx * (TX / 2 - TR / 2), 0, TB + TH / 2))
for sy in (-1, 1):
    pbox("TrayY", (TX - 2 * TR, TR, TH), (0, sy * (TY / 2 - TR / 2), TB + TH / 2))
GZ = TB
# コップ（厚みのある筒＋底）。メッシュの衝突形
import bmesh
bm = bmesh.new()
n = 64
ri, ro, h, hb = plan.GL_RI * S, (plan.GL_RI + plan.GL_W) * S, plan.GL_H * S, plan.GL_B * S
def ring(r, z):
    return [bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)) for k in range(n)]
o0, o1, i1, i0 = ring(ro, 0), ring(ro, h), ring(ri, h), ring(ri, hb)
for a, b in ((o0, o1), (o1, i1), (i1, i0)):
    for k in range(n):
        bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
bm.faces.new(list(reversed(o0)))
bm.faces.new(i0)
me = bpy.data.meshes.new("Glass")
bm.to_mesh(me)
gl = bpy.data.objects.new("Glass", me)
sc.collection.objects.link(gl)
gl.location.z = GZ * S
bpy.context.view_layer.objects.active = gl
gl.select_set(True)
bpy.ops.rigidbody.object_add(type="PASSIVE")
gl.rigid_body.collision_shape = "MESH"
gl.rigid_body.mesh_source = "BASE"
gl.rigid_body.friction = 0.3
gl.rigid_body.restitution = 0.35
gl.rigid_body.collision_margin = 0.0005 * S

R = plan.MR * S
SP = plan.spawns()
objs = []
for k, (ts, x, y, z) in enumerate(SP):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=R, location=(0, 0, 0))
    o = bpy.context.object
    bpy.ops.rigidbody.object_add(type="ACTIVE")
    rb = o.rigid_body
    rb.collision_shape = "SPHERE"
    rb.mass = 0.005
    rb.friction = 0.35
    rb.restitution = 0.12
    rb.linear_damping = 0.25
    rb.angular_damping = 0.7
    rb.collision_margin = 0.0004 * S
    fs = int(round(ts * SFPS)) + 1
    park = (3 * S + (k % 16) * 0.3, 3 * S + (k // 16) * 0.3, -5.0 * S)
    # 待機（遠く）→ fs-2 で出現位置へ → fs で放す
    rb.kinematic = True
    o.location = park
    for f in (1, max(1, fs - 3)):
        o.keyframe_insert("location", frame=f)
        rb.keyframe_insert("kinematic", frame=f)
    o.location = (x * S, y * S, (z + GZ) * S)
    o.keyframe_insert("location", frame=max(2, fs - 2))
    o.keyframe_insert("location", frame=max(3, fs))
    rb.keyframe_insert("kinematic", frame=max(3, fs))
    rb.kinematic = False
    rb.keyframe_insert("kinematic", frame=max(4, fs + 1))
    objs.append(o)
for o in objs:
    for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
try:
    from bpy_extras import anim_utils
    for o in objs:
        cb = anim_utils.action_get_channelbag_for_slot(o.animation_data.action, o.animation_data.action_slot)
        for fc in cb.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
except Exception as e:
    print("interp", e)

P = np.zeros((NF, len(objs), 3), np.float32)
Q = np.zeros((NF, len(objs), 4), np.float32)
for f in range(1, NF + 1):
    sc.frame_set(f)
    for k, o in enumerate(objs):
        mw = o.matrix_world
        P[f - 1, k] = np.array(mw.translation) / S
        Q[f - 1, k] = np.array(mw.to_quaternion())
    if f % 48 == 0:
        inside = int(((np.hypot(P[f - 1, :, 0], P[f - 1, :, 1]) < plan.GL_RI) & (P[f - 1, :, 2] > GZ) & (P[f - 1, :, 2] < plan.GL_H + GZ)).sum())
        print("frame", f, "inside", inside, "zmax", round(float(P[f - 1, :, 2][P[f - 1, :, 2] > -1].max()), 3), flush=True)
(ROOT / "data").mkdir(exist_ok=True)
np.savez_compressed(ROOT / "data/sim.npz", P=P, Q=Q, spawn=np.array([s[0] for s in SP]))
print("saved", P.shape)
