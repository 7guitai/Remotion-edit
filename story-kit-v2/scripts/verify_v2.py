"""v2（chokotto）の書き出しを ffmpeg で確かめる。

  .venv/bin/python scripts/verify_v2.py <id>     （out/<id>-share.mp4 を見る）

出すもの：out/<id>-frame0.png（0 フレーム目）、out/<id>-last.png（最後の 3 フレーム）、
out/<id>-contact.png（約 1 秒ごとのコマ）と、尺・カット数/秒・ラウドネス・声の字数/秒・頭と最後の無音。
"""
import json
import math
import re
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent


def ff(*a: str) -> str:
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *a], capture_output=True, text=True).stderr


def main(eid: str) -> None:
    mp4 = ROOT / "out" / f"{eid}-share.mp4"
    out = ROOT / "out"
    ep = json.loads((ROOT / "src" / "episodes" / f"{eid}.json").read_text(encoding="utf-8"))
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)], capture_output=True, text=True).stdout)
    v = next(s for s in probe["streams"] if s["codec_type"] == "video")
    a = next(s for s in probe["streams"] if s["codec_type"] == "audio")
    nf = int(v.get("nb_frames", 0))
    dur = float(probe["format"]["duration"])
    print(f"尺 {dur:.2f} 秒（映像 {float(v['duration']):.2f}・音声 {float(a['duration']):.2f}）・{nf} フレーム・{mp4.stat().st_size / 1e6:.1f} MB")

    # 0 フレーム目・最後の 3 フレーム
    ff("-y", "-i", str(mp4), "-vf", "select=eq(n\\,0)", "-vframes", "1", str(out / f"{eid}-frame0.png"))
    tiles = []
    for k in (3, 2, 1):
        p = out / f".last{k}.png"
        ff("-y", "-i", str(mp4), "-vf", f"select=eq(n\\,{nf - k})", "-vframes", "1", str(p))
        tiles.append(Image.open(p))
    w, h = 360, 640
    last = Image.new("RGB", (w * 3, h), "white")
    for i, t in enumerate(tiles):
        last.paste(t.resize((w, h)), (i * w, 0))
    last.save(out / f"{eid}-last.png")
    for k in (1, 2, 3):
        (out / f".last{k}.png").unlink()

    # カット数（シーン検出 0.25）
    sc = ff("-i", str(mp4), "-vf", "select='gt(scene,0.25)',showinfo", "-f", "null", "-")
    cuts = len(re.findall(r"pts_time:", sc))
    print(f"画の切り替わり（scene>0.25）{cuts} 回 ＝ {cuts / dur:.2f} 回/秒（台本のカット {len(ep['slides'])}・{len(ep['slides']) / dur:.2f} 個/秒）")

    # ラウドネス
    ln = ff("-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-")
    i_ = re.findall(r"I:\s+(-?[\d.]+) LUFS", ln)[-1]
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", ln)[-1]
    print(f"ラウドネス {i_} LUFS・トゥルーピーク {tp} dBFS")

    # 頭と最後の無音（-45 dB）
    sd = ff("-i", str(mp4), "-af", "silencedetect=n=-45dB:d=0.05", "-f", "null", "-")
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", sd)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", sd)]
    head = ends[0] if starts and starts[0] <= 0.01 else 0.0
    tail = dur - starts[-1] if starts and (len(ends) < len(starts)) else 0.0
    print(f"頭の無音 {head:.2f} 秒・最後の無音 {tail:.2f} 秒（BGM 込みで -45dB 以下）")

    # 声の字数/秒（声の wav の合計時間で割る）
    chars = sum(len(re.sub(r"[、。！？!?\s]", "", s.get("speech", s["text"]))) for s in ep["slides"])
    vsec = 0.0
    for i in range(len(ep["slides"])):
        p = ROOT / "public" / "voice" / eid / f"{i:03d}.wav"
        if p.exists():
            with wave.open(str(p)) as f:
                vsec += f.getnframes() / f.getframerate()
    print(f"読み上げ {chars} 字・声 {vsec:.1f} 秒 → {chars / vsec:.1f} 字/秒（動画全体では {chars / dur:.1f} 字/秒）")

    # BGM の切り替え位置
    if ep.get("bgm2At") is not None:
        t = 0.0
        for i in range(ep["bgm2At"]):
            p = ROOT / "public" / "voice" / eid / f"{i:03d}.wav"
            with wave.open(str(p)) as f:
                fr = ep.get("fps", 30)
                t += math.ceil((f.getnframes() / f.getframerate() + 0.05 + ep["slides"][i].get("hold", 0)) * fr) / fr
        print(f"真相・BGM 切り替え {t:.1f} 秒（全体の {t / dur * 100:.0f}%）")

    # コンタクトシート（約 1 秒ごと）
    step = 1.0
    n = int(dur / step)
    cols = 10
    tw, th = 216, 384
    sheet = Image.new("RGB", (cols * tw, math.ceil(n / cols) * (th + 20)), "white")
    d = ImageDraw.Draw(sheet)
    tmp = out / ".contact"
    tmp.mkdir(exist_ok=True)
    ff("-y", "-i", str(mp4), "-vf", f"fps=1/{step},scale={tw}:{th}", str(tmp / "c%03d.png"))
    for k, p in enumerate(sorted(tmp.glob("c*.png"))):
        x, y = (k % cols) * tw, (k // cols) * (th + 20)
        sheet.paste(Image.open(p), (x, y + 20))
        d.text((x + 4, y + 4), f"{k * step:.0f}s", fill="black")
        p.unlink()
    tmp.rmdir()
    sheet.save(out / f"{eid}-contact.png")
    print(out / f"{eid}-contact.png")


if __name__ == "__main__":
    main(sys.argv[1])
