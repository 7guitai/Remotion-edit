
# ---------------------------------------------------------------- 装置用のキーライト（左手前の上から）
kl = bpy.data.lights.new("RigKey", "AREA")
kl.shape = "RECTANGLE"
kl.size, kl.size_y = 1.0, 0.7
kl.energy = arg("key", 60.0)
kl.color = (1.0, 0.97, 0.93)
klo = bpy.data.objects.new("RigKey", kl)
klo.location = (-0.9, -1.3, PZ + 0.8)
klo.rotation_mode = "QUATERNION"
klo.rotation_quaternion = (CEN - klo.location).to_track_quat("-Z", "Y")
klo.visible_camera = False
sc.collection.objects.link(klo)

out = ROOT / "data" / ("pendwave_preview.blend" if PREVIEW else "pendwave.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
