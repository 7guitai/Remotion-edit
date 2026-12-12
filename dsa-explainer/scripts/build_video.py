#!/usr/bin/env python3
"""
Paper Tech Studio v2 build pipeline (Portable for macOS / Linux / Claude Code):
1. Synthesizes narration WAVs with VOICEVOX (auto-detects local VOICEVOX Engine HTTP API
   at VOICEVOX_API_URL=http://127.0.0.1:50021, with fallback to voicevox_core Python bindings)
2. Measures exact durations with ffprobe and computes beat2Frame & timeline
3. Renders thumbnail (PaperTechThumb) via Remotion CLI
4. Renders 1080p30 video (PaperTechVideo) via Remotion CLI (--concurrency=2)
5. Runs FFmpeg 2-pass loudnorm (I=-14.0, TP=-1.5, linear=true) -> out/<id>-final.mp4
6. Builds 3-column scene contact sheet (out/<id>-sheet.png) from out/<id>-final.mp4
"""
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_DIR = ROOT / "public"
OUT_DIR = ROOT / "out"

VOICEVOX_API_URL = os.environ.get("VOICEVOX_API_URL", "http://127.0.0.1:50021").rstrip("/")
VV_ORT = os.environ.get(
    "VOICEVOX_ORT_PATH",
    str(Path.home() / ".cache/voicevox/voicevox_core/onnxruntime/lib/libvoicevox_onnxruntime.so.1.17.3"),
)
VV_DICT = os.environ.get(
    "VOICEVOX_DICT_PATH",
    str(Path.home() / ".cache/voicevox/voicevox_core/dict/open_jtalk_dic_utf_8-1.11"),
)
VV_VVM_DIR = os.environ.get("VOICEVOX_VVM_DIR", "")


def run_cmd(cmd, env=None, capture=False):
    full_env = os.environ.copy()
    full_env.setdefault("NODE_OPTIONS", "--dns-result-order=ipv4first")
    if env:
        full_env.update(env)
    print(f"[CMD] {' '.join(str(c) for c in cmd)}", flush=True)
    return subprocess.run(
        cmd,
        cwd=str(ROOT),
        env=full_env,
        capture_output=capture,
        text=True,
        check=True,
    )


def ffprobe_duration(path: Path) -> float:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


def is_voicevox_http_available() -> bool:
    try:
        with urllib.request.urlopen(f"{VOICEVOX_API_URL}/version", timeout=2) as resp:
            return resp.status == 200
    except Exception:
        return False


def synth_via_http(text: str, speaker_id: int, speed_scale: float) -> bytes:
    params = urllib.parse.urlencode({"text": text, "speaker": speaker_id})
    req1 = urllib.request.Request(f"{VOICEVOX_API_URL}/audio_query?{params}", method="POST")
    with urllib.request.urlopen(req1, timeout=30) as resp:
        query = json.loads(resp.read().decode("utf-8"))
    query["speedScale"] = speed_scale
    query["intonationScale"] = 1.04
    query["prePhonemeLength"] = 0.04
    query["postPhonemeLength"] = 0.06
    payload = json.dumps(query).encode("utf-8")
    req2 = urllib.request.Request(
        f"{VOICEVOX_API_URL}/synthesis?speaker={speaker_id}",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req2, timeout=60) as resp:
        return resp.read()


def init_voicevox_core():
    from voicevox_core.blocking import Onnxruntime, OpenJtalk, Synthesizer, VoiceModelFile

    ort = Onnxruntime.load_once(filename=VV_ORT)
    ojt = OpenJtalk(VV_DICT)
    synth = Synthesizer(ort, ojt)
    vvm_candidates = []
    if VV_VVM_DIR and Path(VV_VVM_DIR).is_dir():
        vvm_candidates.extend(sorted(Path(VV_VVM_DIR).glob("*.vvm")))
    for default_vvm in [
        Path("/tmp/vv_models/15.vvm"),
        Path.home() / ".cache/voicevox/voicevox_core/models/vvms/15.vvm",
        Path.home() / ".cache/voicevox/voicevox_core/models/vvms/0.vvm",
    ]:
        if default_vvm.exists() and default_vvm not in vvm_candidates:
            vvm_candidates.append(default_vvm)
    for vvm_path in vvm_candidates:
        with VoiceModelFile.open(str(vvm_path)) as m:
            synth.load_voice_model(m)
    return synth


def register_user_dict():
    f = ROOT / "voicevox_dict.json"
    if not f.exists() or not is_voicevox_http_available():
        return
    try:
        with urllib.request.urlopen(f"{VOICEVOX_API_URL}/user_dict", timeout=5) as r:
            existing = {v["surface"] for v in json.loads(r.read()).values()}
    except Exception:
        existing = set()
    for w in json.loads(f.read_text(encoding="utf-8")):
        # VOICEVOX stores surfaces as full-width
        q = urllib.parse.urlencode({"surface": w["surface"], "pronunciation": w["pronunciation"], "accent_type": w.get("accent", 0), "word_type": "PROPER_NOUN", "priority": 10})
        if w["surface"] in existing:
            continue
        try:
            urllib.request.urlopen(urllib.request.Request(f"{VOICEVOX_API_URL}/user_dict_word?{q}", method="POST"), timeout=5)
        except Exception as e:
            print("[DICT] failed", w, e)


def synth_narration(brief: dict) -> dict:
    register_user_dict()
    vid = brief["id"]
    fps = int(brief.get("fps", 30))
    speaker_id = int(brief.get("speakerId", 13))
    speed_scale = float(brief.get("speedScale", 1.12))

    audio_rel_dir = Path("audio") / vid
    audio_abs_dir = PUBLIC_DIR / audio_rel_dir
    audio_abs_dir.mkdir(parents=True, exist_ok=True)

    use_http = None
    core_synth = None
    cur_scene_start = 0

    for scene in brief["scenes"]:
        sid = scene["id"]
        lead_frames = 10
        gap_frames = 8
        tail_frames = 16

        chunk_cursor = lead_frames
        resolved_chunks = []

        for c_idx, chunk in enumerate(scene["narration"]):
            speech_text = chunk.get("speech") or chunk["text"]
            h = hashlib.md5(
                f"{speaker_id}:{speed_scale}:{speech_text}".encode("utf-8")
            ).hexdigest()[:10]
            wav_name = f"{sid}_c{c_idx:02d}_{h}.wav"
            wav_abs = audio_abs_dir / wav_name
            wav_rel = f"{audio_rel_dir.as_posix()}/{wav_name}"

            if not wav_abs.exists() or wav_abs.stat().st_size < 1000:
                if use_http is None:
                    use_http = is_voicevox_http_available()
                    if use_http:
                        print(f"[TTS] Using VOICEVOX HTTP Engine at {VOICEVOX_API_URL}", flush=True)
                    else:
                        print("[TTS] VOICEVOX HTTP Engine not found; initializing voicevox_core...", flush=True)
                        core_synth = init_voicevox_core()

                if use_http:
                    wav_bytes = synth_via_http(speech_text, speaker_id, speed_scale)
                else:
                    q = core_synth.create_audio_query(speech_text, style_id=speaker_id)
                    q.speed_scale = speed_scale
                    q.intonation_scale = 1.04
                    q.pre_phoneme_length = 0.04
                    q.post_phoneme_length = 0.06
                    wav_bytes = core_synth.synthesis(q, style_id=speaker_id)
                wav_abs.write_bytes(wav_bytes)

            dur_sec = ffprobe_duration(wav_abs)
            dur_frames = max(15, math.ceil(dur_sec * fps))

            resolved_chunks.append(
                {
                    "text": chunk["text"],
                    "speech": speech_text,
                    "audioFile": wav_rel,
                    "startFrame": chunk_cursor,
                    "durationFrames": dur_frames,
                }
            )
            chunk_cursor += dur_frames + gap_frames

        scene_dur = max(chunk_cursor - gap_frames + tail_frames, 60)
        beat2_frame = resolved_chunks[1]["startFrame"] if len(resolved_chunks) >= 2 else scene_dur // 2

        scene["startFrame"] = cur_scene_start
        scene["durationFrames"] = scene_dur
        scene["beat2Frame"] = beat2_frame
        scene["narration"] = resolved_chunks
        cur_scene_start += scene_dur

        print(
            f"[SYNC] {sid}: start={scene['startFrame']} dur={scene_dur}f ({scene_dur/fps:.2f}s) beat2={beat2_frame}f",
            flush=True,
        )

    brief["totalFrames"] = cur_scene_start
    print(f"[SYNC] Total: {cur_scene_start} frames ({cur_scene_start/fps:.2f}s)", flush=True)
    return brief


def loudnorm_two_pass(in_mp4: Path, out_mp4: Path):
    cmd1 = [
        "ffmpeg",
        "-y",
        "-i",
        str(in_mp4),
        "-af",
        "loudnorm=I=-14.0:TP=-2.0:LRA=11:print_format=json",
        "-f",
        "null",
        "-",
    ]
    res1 = subprocess.run(cmd1, capture_output=True, text=True, check=True)
    m = re.search(r"\{\s*\"input_i\".*?\}", res1.stderr, re.DOTALL)
    if not m:
        raise RuntimeError(f"Failed to parse loudnorm pass-1 JSON:\n{res1.stderr[-800:]}")
    stats = json.loads(m.group(0))
    print(
        f"[LOUDNORM] Pass 1: input_i={stats['input_i']} input_tp={stats['input_tp']} input_lra={stats['input_lra']}",
        flush=True,
    )

    af = (
        f"loudnorm=I=-14.0:TP=-2.0:LRA=11:linear=true:"
        f"measured_I={stats['input_i']}:"
        f"measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:"
        f"measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}"
    )
    cmd2 = [
        "ffmpeg",
        "-y",
        "-i",
        str(in_mp4),
        "-c:v",
        "copy",
        "-af",
        af,
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ar",
        "48000",
        "-movflags",
        "+faststart",
        str(out_mp4),
    ]
    run_cmd(cmd2)


def make_contact_sheet(brief: dict, final_mp4: Path, sheet_png: Path):
    fps = brief["fps"]
    scenes = brief["scenes"]
    thumbs = []

    with tempfile.TemporaryDirectory(prefix="paper_sheet_") as tmp:
        tmp_dir = Path(tmp)
        for scene in scenes:
            sample_frame = scene["startFrame"] + int(scene["durationFrames"] * 0.72)
            t_sec = sample_frame / fps
            frame_png = tmp_dir / f"{brief['id']}_{scene['id']}.png"
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-ss",
                    f"{t_sec:.3f}",
                    "-i",
                    str(final_mp4),
                    "-frames:v",
                    "1",
                    str(frame_png),
                ],
                capture_output=True,
                check=True,
            )
            img = Image.open(frame_png).convert("RGB").resize((640, 360), Image.Resampling.LANCZOS)
            thumbs.append((scene["id"], scene["template"], t_sec, img))

    cols = 3
    rows = math.ceil(len(thumbs) / cols)
    pad = 16
    header_h = 34
    cell_w = 640
    cell_h = 360 + header_h

    sheet = Image.new(
        "RGB",
        (cols * cell_w + (cols + 1) * pad, rows * cell_h + (rows + 1) * pad),
        (244, 240, 232),
    )
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(str(PUBLIC_DIR / "fonts" / "BIZUDPGothic-Bold.ttf"), 20)
    except Exception:
        font = ImageFont.load_default()

    for idx, (sid, tmpl, t_sec, img) in enumerate(thumbs):
        r = idx // cols
        c = idx % cols
        x = pad + c * (cell_w + pad)
        y = pad + r * (cell_h + pad)
        draw.rectangle([x, y, x + cell_w, y + header_h], fill=(59, 53, 46))
        draw.text((x + 12, y + 7), f"{sid} | {tmpl} ({t_sec:.1f}s)", fill=(250, 248, 242), font=font)
        sheet.paste(img, (x, y + header_h))

    sheet.save(sheet_png)
    print(f"[SHEET] Saved {sheet_png}", flush=True)


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/build_video.py briefs/<id>.json")
        sys.exit(1)

    brief_path = Path(sys.argv[1])
    if not brief_path.is_absolute():
        brief_path = ROOT / brief_path
    brief = json.loads(brief_path.read_text(encoding="utf-8"))
    vid = brief["id"]
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    resolved = synth_narration(brief)
    props_path = OUT_DIR / f"{vid}-props.json"
    props_path.write_text(json.dumps({"brief": resolved}, ensure_ascii=False, indent=2), encoding="utf-8")

    remotion_bin = str(ROOT / "node_modules" / ".bin" / "remotion")
    if os.environ.get("STILLS_ONLY"):
        run_cmd(["node", "scripts/stills.mjs", str(props_path), str(OUT_DIR / f"{vid}-stills")])
        return

    thumb_png = OUT_DIR / f"{vid}-thumb.png"
    bx = os.environ.get("REMOTION_BROWSER", "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell")
    bargs = [f"--browser-executable={bx}"] if Path(bx).exists() else []
    run_cmd([remotion_bin, "still", "src/index.ts", "PaperTechThumb", str(thumb_png), f"--props={props_path}"] + bargs)

    raw_mp4 = OUT_DIR / f"{vid}-raw.mp4"
    run_cmd([remotion_bin, "render", "src/index.ts", "PaperTechVideo", str(raw_mp4), f"--props={props_path}", f"--concurrency={os.environ.get('CONC','4')}"] + bargs)

    final_mp4 = OUT_DIR / f"{vid}-final.mp4"
    loudnorm_two_pass(raw_mp4, final_mp4)

    sheet_png = OUT_DIR / f"{vid}-sheet.png"
    make_contact_sheet(resolved, final_mp4, sheet_png)

    print(f"[DONE] Built {vid}: {final_mp4}, {thumb_png}, {sheet_png}", flush=True)


if __name__ == "__main__":
    main()
