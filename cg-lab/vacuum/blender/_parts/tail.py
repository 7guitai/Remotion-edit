
# ---------------------------------------------------------------- 筒と羽のためのキーライト（左手前の上から）
kl = bpy.data.lights.new("TubeKey", "AREA")
kl.shape = "RECTANGLE"
kl.size, kl.size_y = 1.4, 1.0
kl.energy = arg("key", 110.0)
kl.color = (1.0, 0.97, 0.93)
klo = bpy.data.objects.new("TubeKey", kl)
klo.location = (-1.3, -1.6, 2.3)
klo.rotation_mode = "QUATERNION"
klo.rotation_quaternion = (Vector((0, 0, 1.0)) - klo.location).to_track_quat("-Z", "Y")
klo.visible_camera = False
klo.visible_glossy = False
sc.collection.objects.link(klo)

# 筒（面4枚）と羽（アルファ）を通るので、透明の反射回数を多めに
sc.cycles.transparent_max_bounces = 16

# カットの最後のフレームはモーションブラーを切る（次のカットの状態へ流れないように）
sc["cut_frames"] = sorted(int(round(s["end"] * FPS)) for s in EDIT["shots"])

out = ROOT / "data" / ("vacuum_preview.blend" if PREVIEW else "vacuum.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
