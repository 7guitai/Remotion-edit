"""完成動画の音声をラウドネス正規化する（FFmpeg loudnorm 2 パス。映像は再エンコードしない）。

    python3 scripts/master_audio.py out/raw.mp4 out/final.mp4 --lufs -14 --tp -1.5
YouTube は再生時に約 -14 LUFS へ揃えるため、小さすぎる音声は聞こえにくくなる。
"""
import argparse
import json
import re
import subprocess
import sys


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--lufs", type=float, default=-14.0)
    ap.add_argument("--tp", type=float, default=-1.5)
    ap.add_argument("--lra", type=float, default=11.0)
    a = ap.parse_args()
    target = f"I={a.lufs}:TP={a.tp}:LRA={a.lra}"
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.src, "-af", f"loudnorm={target}:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr)
    if p.returncode != 0 or not m:
        print("loudnorm の測定に失敗しました", file=sys.stderr)
        return 1
    s = json.loads(m.group(0))
    af = (f"loudnorm={target}:measured_I={s['input_i']}:measured_TP={s['input_tp']}:measured_LRA={s['input_lra']}"
          f":measured_thresh={s['input_thresh']}:offset={s['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-y", "-i", a.src, "-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy",
                    "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.dst], check=True)
    print(f"loudness: {s['input_i']} LUFS → {a.lufs} LUFS（true peak 上限 {a.tp} dBTP）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
