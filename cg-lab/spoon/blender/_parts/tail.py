
# ---------------------------------------------------------------- テーブルまわりの光（窓側からのやわらかい光と、手前からの弱い返し）
for nm, loc, size, en, glossy in [("TableKey", (B_W.x - 0.15, Y0 + 0.75, T + 0.55), (0.9, 0.6), arg("key", 28.0), True),
                                  ("TableBounce", (B_W.x - 0.2, Y0 - 0.9, T + 0.35), (1.2, 0.6), arg("bounce", 6.0), False)]:
    ld = bpy.data.lights.new(nm, "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = size
    ld.energy = en
    ld.color = (1.0, 0.97, 0.93)
    lo = bpy.data.objects.new(nm, ld)
    lo.location = loc
    lo.rotation_mode = "QUATERNION"
    lo.rotation_quaternion = (MID - lo.location).to_track_quat("-Z", "Y")
    lo.visible_camera = False
    lo.visible_glossy = glossy
    sc.collection.objects.link(lo)

# カットの最後のフレームはモーションブラーを切る
sc["cut_frames"] = sorted(int(round(s["end"] * FPS)) for s in EDIT["shots"])

out = ROOT / "data" / ("spoon_preview.blend" if PREVIEW else "spoon.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(out))
print("saved", out, "frames", NFR)
