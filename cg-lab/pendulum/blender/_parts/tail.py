
# ---------------------------------------------------------------- 振り子用のキーライト（左手前の上から、腕の正面を照らす）
kl = bpy.data.lights.new("PendKey", "AREA")
kl.shape = "RECTANGLE"
kl.size, kl.size_y = 1.2, 0.8
kl.energy = arg("key", 90.0)
kl.color = (1.0, 0.97, 0.93)
klo = bpy.data.objects.new("PendKey", kl)
klo.location = (-1.1, -1.5, AZ + 0.9)
klo.rotation_mode = "QUATERNION"
klo.rotation_quaternion = (Vector((0, 0, AZ - 0.1)) - klo.location).to_track_quat("-Z", "Y")
klo.visible_camera = False
sc.collection.objects.link(klo)

out = ROOT / "data" / ("pendulum_preview.blend" if PREVIEW else "pendulum.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
