
# ---------------------------------------------------------------- スリンキー用のキーライト（左手前の上から）
kl = bpy.data.lights.new("SlinkyKey", "AREA")
kl.shape = "RECTANGLE"
kl.size, kl.size_y = 1.4, 1.0
kl.energy = arg("key", 120.0)
kl.color = (1.0, 0.97, 0.93)
klo = bpy.data.objects.new("SlinkyKey", kl)
klo.location = (-1.3, -1.6, 2.2)
klo.rotation_mode = "QUATERNION"
klo.rotation_quaternion = (Vector((0, 0, 1.1)) - klo.location).to_track_quat("-Z", "Y")
klo.visible_camera = False
klo.visible_glossy = False
sc.collection.objects.link(klo)

# カットの最後のフレームはモーションブラーを切る（次のカットの状態へ流れないように）
sc["cut_frames"] = sorted(int(round(s["end"] * FPS)) for s in EDIT["shots"])

out = ROOT / "data" / ("slinky_preview.blend" if PREVIEW else "slinky.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
