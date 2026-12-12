#!/usr/bin/env python3
"""
Paper Tech Studio v2 — 6-Gate Automated Quality Verification:
Gate 1: Zero FFmpeg decode errors
Gate 2: Resolution 1920x1080 & 30fps
Gate 3: Timeline continuity (zero gaps/overlaps, matches MP4 duration)
Gate 4: Subtitle bounds (chunks within scene duration, non-empty)
Gate 5: Integrated Loudness (-14.0 +/- 1.5 LUFS, parsed after Summary:)
Gate 6: True Peak (< -0.5 dBTP, parsed after Summary:)
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "out"


def evaluate(vid: str) -> bool:
    mp4 = OUT_DIR / f"{vid}-final.mp4"
    props_path = OUT_DIR / f"{vid}-props.json"
    if not mp4.exists() or not props_path.exists():
        print(f"[ERROR] Missing output files for {vid}")
        return False

    brief = json.loads(props_path.read_text(encoding="utf-8"))["brief"]
    results = []

    # Gate 1: Zero decode errors
    dec = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(mp4), "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    g1_ok = dec.returncode == 0 and dec.stderr.strip() == ""
    results.append(("Gate 1: Zero Decode Errors", g1_ok, "0 errors" if g1_ok else dec.stderr.strip()[:120]))

    # Gate 2: Resolution & FPS
    probe = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height,r_frame_rate",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(mp4),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    pdata = json.loads(probe.stdout)
    st = pdata["streams"][0]
    w, h, rfps = st["width"], st["height"], st["r_frame_rate"]
    mp4_dur = float(pdata["format"]["duration"])
    g2_ok = w == 1920 and h == 1080 and rfps in ("30/1", "30")
    results.append(("Gate 2: 1920x1080 @ 30fps", g2_ok, f"{w}x{h} @ {rfps} ({mp4_dur:.2f}s)"))

    # Gate 3: Timeline continuity
    cursor = 0
    cont_ok = True
    for sc in brief["scenes"]:
        if sc["startFrame"] != cursor or sc["durationFrames"] <= 0:
            cont_ok = False
        cursor += sc["durationFrames"]
    expected_dur = brief["totalFrames"] / brief["fps"]
    dur_diff = abs(mp4_dur - expected_dur)
    g3_ok = cont_ok and cursor == brief["totalFrames"] and dur_diff <= 0.25
    results.append(
        (
            "Gate 3: Timeline Continuity",
            g3_ok,
            f"{len(brief['scenes'])} scenes, {cursor}f, diff={dur_diff:.3f}s",
        )
    )

    # Gate 4: Subtitle bounds
    sub_ok = True
    max_len = 0
    for sc in brief["scenes"]:
        for ch in sc["narration"]:
            txt = ch["text"].strip()
            max_len = max(max_len, len(txt))
            if not txt or ch["startFrame"] < 0 or ch["startFrame"] + ch["durationFrames"] > sc["durationFrames"]:
                sub_ok = False
    results.append(("Gate 4: Subtitle Bounds", sub_ok, f"max_chars={max_len}, all within scene bounds"))

    # Gates 5 & 6: EBU R128 Integrated Loudness & True Peak (parsed strictly after Summary:)
    ebur = subprocess.run(
        ["ffmpeg", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    summary_idx = ebur.stderr.rfind("Summary:")
    summary_block = ebur.stderr[summary_idx:] if summary_idx != -1 else ebur.stderr
    m_i = re.search(r"I:\s*(-?\d+\.\d+)\s*LUFS", summary_block)
    m_tp = re.search(r"Peak:\s*(-?\d+\.\d+)\s*dBFS", summary_block)
    lufs = float(m_i.group(1)) if m_i else -99.0
    tp = float(m_tp.group(1)) if m_tp else 0.0

    g5_ok = -15.5 <= lufs <= -12.5
    g6_ok = tp < -0.5
    results.append(("Gate 5: Integrated Loudness (-14.0 +/- 1.5 LUFS)", g5_ok, f"{lufs:.1f} LUFS"))
    results.append(("Gate 6: True Peak (< -0.5 dBTP)", g6_ok, f"{tp:.1f} dBTP"))

    passed = sum(1 for _, ok, _ in results if ok)
    print(f"\n=== EVALUATION REPORT: {vid} ({passed}/6 PASS) ===")
    for name, ok, detail in results:
        status = "PASS" if ok else "FAIL"
        print(f"  [{status}] {name}: {detail}")

    return passed == 6


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/evaluate_video.py <video_id>")
        sys.exit(1)
    ok = evaluate(sys.argv[1])
    sys.exit(0 if ok else 1)
