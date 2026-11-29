"""テスト用の合成動画を生成する（自作の図形のみ。第三者素材を含まない）。

正解の境界時刻を <out>.truth.json に書き出す。
"""
from __future__ import annotations

import random
import shutil
import tempfile
from pathlib import Path

from .common import atomic_write_json, require_tool, run

W, H, FPS = 360, 640, 30

PRESETS: dict[str, dict] = {
    # 9:16 / 30fps / 6 秒 / 2 秒と 4 秒にカット。2 カット目はズーム（ease-out）、3 カット目はパン
    "basic": {"audio": True, "segments": [
        {"seed": 1, "dur": 2.0, "motion": "static", "tone": 440},
        {"seed": 2, "dur": 2.0, "motion": "zoom", "tone": None},
        {"seed": 3, "dur": 2.0, "motion": "pan", "tone": 880},
    ]},
    "no-audio": {"audio": False, "segments": [
        {"seed": 1, "dur": 2.0, "motion": "static"},
        {"seed": 2, "dur": 2.0, "motion": "zoom"},
        {"seed": 3, "dur": 2.0, "motion": "pan"},
    ]},
    "fade": {"audio": False, "segments": [
        {"seed": 4, "dur": 2.0, "motion": "static", "fade_out": 0.5},
        {"seed": 5, "dur": 2.0, "motion": "static", "fade_in": 0.5, "boundary": "fade"},
    ]},
    "subtitle-only": {"audio": False, "segments": [
        {"seed": 6, "dur": 4.0, "motion": "static", "box_toggle": True},
    ]},
    "short-cut": {"audio": False, "segments": [
        {"seed": 7, "dur": 2.0, "motion": "static"},
        {"seed": 8, "dur": 0.1, "motion": "static"},  # 3 フレーム
        {"seed": 9, "dur": 1.9, "motion": "static"},
    ]},
    "single": {"audio": True, "segments": [
        {"seed": 10, "dur": 3.0, "motion": "zoom", "tone": 660},
    ]},
    "still": {"audio": False, "segments": [
        {"seed": 11, "dur": 3.0, "motion": "static"},
    ]},
    "vfr": {"audio": False, "vfr": True, "segments": [
        {"seed": 1, "dur": 2.0, "motion": "static"},
        {"seed": 2, "dur": 2.0, "motion": "static"},
        {"seed": 3, "dur": 2.0, "motion": "static"},
    ]},
    "corrupt": {"audio": False, "corrupt": True, "segments": [
        {"seed": 1, "dur": 2.0, "motion": "static"},
    ]},
}


def make_image(path: Path, seed: int, w: int, h: int) -> None:
    from PIL import Image, ImageDraw

    rnd = random.Random(seed)
    base = tuple(rnd.randint(30, 225) for _ in range(3))
    im = Image.new("RGB", (w, h), base)
    d = ImageDraw.Draw(im)
    for _ in range(260):
        x, y = rnd.randint(-20, w), rnd.randint(-20, h)
        s = rnd.randint(6, 60)
        col = tuple(rnd.randint(0, 255) for _ in range(3))
        if rnd.random() < 0.5:
            d.rectangle([x, y, x + s, y + rnd.randint(6, 60)], fill=col)
        else:
            d.ellipse([x, y, x + s, y + s], fill=col, outline=(0, 0, 0))
    im.save(path)


def _segment(tmp: Path, k: int, seg: dict, audio: bool) -> Path:
    dur = seg["dur"]
    img = tmp / f"img{k}.png"
    scale = 1.5 if seg["motion"] == "pan" else 1.0
    make_image(img, seg["seed"], int(W * scale), H)
    if seg["motion"] == "zoom":
        # ease-out で 1.0 → 1.25 倍
        k_expr = f"(1+0.25*(1-pow(1-t/{dur},2)))"
        vf = f"scale=w='trunc({W}*{k_expr}/2)*2':h='trunc({H}*{k_expr}/2)*2':eval=frame,crop={W}:{H}"
    elif seg["motion"] == "pan":
        vf = f"crop={W}:{H}:x='(iw-{W})*t/{dur}':y=0"
    else:
        vf = f"crop={W}:{H}"
    if seg.get("box_toggle"):
        vf += f",drawbox=x=40:y=520:w=280:h=60:color=white@1:t=fill:enable='lt(mod(t,1),0.5)'"
    if seg.get("fade_in"):
        vf += f",fade=t=in:st=0:d={seg['fade_in']}"
    if seg.get("fade_out"):
        vf += f",fade=t=out:st={dur - seg['fade_out']}:d={seg['fade_out']}"
    vf += ",format=yuv420p"
    out = tmp / f"seg{k}.mp4"
    cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(img)]
    if audio:
        tone = seg.get("tone")
        src = f"sine=f={tone}:sample_rate=48000:d={dur}" if tone else f"anullsrc=r=48000:cl=mono:d={dur}"
        cmd += ["-f", "lavfi", "-i", src]
    cmd += ["-vf", vf, "-r", str(FPS), "-frames:v", str(round(dur * FPS)), "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "18", "-g", str(FPS)]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "96k", "-ac", "1", "-t", str(dur)]
    cmd.append(str(out))
    run(cmd)
    return out


def synth(preset: str, out: Path) -> dict:
    require_tool("ffmpeg")
    spec = PRESETS[preset]
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="vr_synth_"))
    try:
        segs = [_segment(tmp, k, s, spec["audio"]) for k, s in enumerate(spec["segments"])]
        lst = tmp / "list.txt"
        lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in segs), encoding="utf-8")
        joined = tmp / "joined.mp4"
        run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
             str(joined)])
        if spec.get("vfr"):
            # 3 枚に 1 枚落としてフレーム間隔を不均一にする（タイムスタンプは維持）
            run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-i", str(joined), "-vf", "select='not(eq(mod(n\\,3)\\,2))'",
                 "-fps_mode", "vfr", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", str(out)])
        else:
            shutil.copyfile(joined, out)
        if spec.get("corrupt"):
            data = out.read_bytes()
            out.write_bytes(data[: len(data) // 3])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    bounds, types, t = [], [], 0.0
    for k, s in enumerate(spec["segments"]):
        if k > 0:
            bounds.append(int(round(t * 1000)))
            types.append(s.get("boundary", "hard-cut"))
        t += s["dur"]
    truth = {"preset": preset, "width": W, "height": H, "fps": FPS, "duration_ms": int(round(t * 1000)),
             "boundaries_ms": bounds, "boundary_types": types, "has_audio": spec["audio"],
             "motions": [s["motion"] for s in spec["segments"]], "corrupt": bool(spec.get("corrupt")),
             "vfr": bool(spec.get("vfr"))}
    atomic_write_json(out.with_name(out.name + ".truth.json"), truth)
    return truth
