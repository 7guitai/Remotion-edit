

# ---------------------------------------------------------------- ボード用のキーライト（左手前の上から、板の正面を照らす）
kl = bpy.data.lights.new("BoardKey", "AREA")
kl.shape = "RECTANGLE"
kl.size, kl.size_y = 1.2, 0.8
kl.energy = arg("key", 70.0)
kl.color = (1.0, 0.97, 0.93)
klo = bpy.data.objects.new("BoardKey", kl)
klo.location = (-0.9, -1.6, BZ + 1.1)
klo.rotation_mode = "QUATERNION"
klo.rotation_quaternion = (Vector((0, 0, BZ + 0.35)) - klo.location).to_track_quat("-Z", "Y")
klo.visible_camera = False
sc.collection.objects.link(klo)

out = ROOT / "data" / ("galton_preview.blend" if PREVIEW else "galton.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
