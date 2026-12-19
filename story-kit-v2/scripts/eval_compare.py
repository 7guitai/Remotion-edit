"""v3 動画と参考動画（Xtjfw3uTlXA）の直接比較・定量検査スクリプト。

  .venv/bin/python scripts/eval_compare.py <id> [--round 1] [--cuts 0,5,22,34]

出力:
  1. out/<id>-vs-ref.png      上段: 参考動画 4フレーム (0s / 序盤 / 転換 / クライマックス)
                              下段: 自動画 4代表フレーム
  2. out/<id>-metrics.json    尺・カット数・カット/秒・文字/秒・LUFS・TP・無音・SE回数・
                              いらすとや点数・話者IDチェック・BGMチェック・字幕長チェック
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
REF_DIR = OUT / "ref_Xtjfw3uTlXA"
FONT = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")

# 許可された VOICEVOX 話者 ID（四国めたん / ずんだもん / 青山龍星 の全スタイル）
ALLOWED_SPEAKERS = {
    0, 2, 4, 6, 36, 37,          # 四国めたん
    1, 3, 5, 7, 22, 38, 75, 76,  # ずんだもん
    13, 81, 82, 83, 84, 85, 86,  # 青山龍星
}


def ff(*args: str) -> str:
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True).stderr


def pick_representative_cuts(ep: dict, explicit: list[int] | None) -> list[int]:
    slides = ep["slides"]
    n = len(slides)
    if explicit and len(explicit) == 4:
        return [max(0, min(n - 1, c)) for c in explicit]
    c0 = 0
    c1 = next((i for i in range(3, max(4, int(n * 0.3))) if slides[i].get("fx") or slides[i].get("marks")), max(1, int(n * 0.16)))
    c2 = next((i for i in range(int(n * 0.45), int(n * 0.8)) if slides[i].get("flash") or slides[i].get("card") or slides[i].get("fx") in ("burstManga", "burstYellow", "spiralBlue")), int(n * 0.6))
    c3 = next((i for i in range(int(n * 0.72), n) if slides[i].get("fx") in ("burstManga", "burstRed", "burstYellow", "sparkle", "warmGlow")), max(0, n - 2))
    return [c0, c1, c2, c3]


def cut_times(ep: dict) -> list[tuple[float, float]]:
    eid = ep["id"]
    v2 = ep.get("style") == "chokotto"
    lead = 0 if v2 else (2 if ep.get("style") == "sukatto" else 6)
    tail = 0.05 if v2 else (0.25 if ep.get("style") == "sukatto" else 0.8)
    fps = ep.get("fps", 30)
    last = len(ep["slides"]) - 1
    res = []
    t = 0.0
    for i, s in enumerate(ep["slides"]):
        w = ROOT / "public" / "voice" / eid / f"{i:03d}.wav"
        if w.exists():
            with wave.open(str(w)) as f:
                vs = f.getnframes() / f.getframerate()
            sec = (vs + (0 if i == last else tail) + s.get("hold", 0)) if v2 else max(s["seconds"], vs + tail)
        else:
            sec = s["seconds"]
        n = lead + (round(sec * fps) if v2 and i == last else math.ceil(sec * fps))
        dt = n / fps
        res.append((t, t + dt))
        t += dt
    return res


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("id")
    p.add_argument("--round", type=int, default=1)
    p.add_argument("--cuts", help="4 comma-separated cut indices (e.g. 0,6,22,35)")
    a = p.parse_args()

    eid = a.id
    ep = json.loads((ROOT / "src" / "episodes" / f"{eid}.json").read_text(encoding="utf-8"))
    mp4 = OUT / f"{eid}-share.mp4"
    if not mp4.exists():
        raise SystemExit(f"Missing mp4: {mp4}")

    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4)], capture_output=True, text=True).stdout)
    dur = float(probe["format"]["duration"])

    # 音声・ラウドネス・無音
    ln = ff("-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-")
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", ln)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", ln)[-1])
    sd = ff("-i", str(mp4), "-af", "silencedetect=n=-45dB:d=0.05", "-f", "null", "-")
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", sd)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", sd)]
    head_sil = ends[0] if starts and starts[0] <= 0.01 else 0.0
    tail_sil = dur - starts[-1] if starts and len(ends) < len(starts) else 0.0

    # カット・SE・話者・字幕・BGM・いらすとや検証
    slides = ep["slides"]
    se_count = sum(len(s["se"]) if isinstance(s.get("se"), list) else (1 if s.get("se") else 0) for s in slides)
    chars = sum(len(re.sub(r"[、。！？!?\s*]", "", s.get("speech", s["text"]))) for s in slides)
    vsec = 0.0
    speakers_used = set()
    bad_speakers = []
    default_spk = ep.get("voice", {}).get("speaker")
    if default_spk is not None:
        speakers_used.add(default_spk)
    line_overflows = []
    cut_overflows = []

    for i, s in enumerate(slides):
        wp = ROOT / "public" / "voice" / eid / f"{i:03d}.wav"
        if wp.exists():
            with wave.open(str(wp)) as f:
                vsec += f.getnframes() / f.getframerate()
        spk = s.get("speaker", default_spk)
        speakers_used.add(spk)
        if spk not in ALLOWED_SPEAKERS:
            bad_speakers.append({"cut": i, "speaker": spk})
        plain = s["text"].replace("**", "")
        total_c = len(plain.replace("\n", ""))
        max_line = max(len(ln_txt) for ln_txt in plain.split("\n"))
        if max_line > 10:
            line_overflows.append({"cut": i, "max_line": max_line, "text": plain})
        if total_c > 18:
            cut_overflows.append({"cut": i, "chars": total_c, "text": plain})

    bgm_count = sum(1 for k in ("bgm", "bgm2", "bgm3") if ep.get(k))
    bgm_mutes = sum(1 for s in slides if s.get("bgmMute"))
    irasutoya_count = ep.get("cast", {}).get("irasutoyaCount")
    if irasutoya_count is None:
        srcs = {l["src"] for s in slides for l in s.get("layers", []) if "v3_ir/" in l["src"]}
        irasutoya_count = len(srcs)

    metrics = {
        "id": eid,
        "round": a.round,
        "duration_sec": round(dur, 2),
        "cut_count": len(slides),
        "cuts_per_sec": round(len(slides) / dur, 2),
        "speech_chars": chars,
        "speech_chars_per_sec": round(chars / max(0.1, vsec), 2),
        "lufs": lufs,
        "true_peak_db": tp,
        "head_silence_sec": round(head_sil, 2),
        "tail_silence_sec": round(tail_sil, 2),
        "se_count": se_count,
        "speakers_used": sorted(x for x in speakers_used if x is not None),
        "voice_cast_valid": len(bad_speakers) == 0,
        "bad_speakers": bad_speakers,
        "bgm_count": bgm_count,
        "bgm_mutes": bgm_mutes,
        "irasutoya_count": irasutoya_count,
        "line_overflows": line_overflows,
        "cut_overflows": cut_overflows,
    }
    (OUT / f"{eid}-metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4代表フレーム抽出 & 参考動画 2x4 比較シート生成
    explicit = [int(x) for x in a.cuts.split(",")] if a.cuts else None
    rep = pick_representative_cuts(ep, explicit)
    times = cut_times(ep)
    tmp = OUT / f".cmp_{eid}"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    ours_ims = []
    for k, ci in enumerate(rep):
        t0, t1 = times[ci]
        ts = 0.0 if ci == 0 else t0 + (t1 - t0) * 0.55
        png = tmp / f"o{k}.png"
        ff("-y", "-ss", f"{ts:.3f}", "-i", str(mp4), "-vframes", "1", str(png))
        ours_ims.append((ci, ts, Image.open(png).convert("RGB").resize((540, 960))))
    shutil.rmtree(tmp, ignore_errors=True)

    ref_files = ["oar1.jpg", "oardefault.jpg", "oar2.jpg", "oar3.jpg"]
    ref_labels = ["REF Start (0s)", "REF Early", "REF Mid/Turn", "REF Climax"]
    cw, ch, bar = 540, 960, 44
    canvas = Image.new("RGB", (cw * 4, (ch + bar) * 2), (245, 245, 245))
    d = ImageDraw.Draw(canvas)
    fnt = ImageFont.truetype(FONT, 24)
    for k, (rf, lb) in enumerate(zip(ref_files, ref_labels)):
        im = Image.open(REF_DIR / rf).convert("RGB").resize((cw, ch))
        x = k * cw
        d.rectangle([x, 0, x + cw, bar], fill=(30, 30, 36))
        d.text((x + 14, 22), lb, font=fnt, fill="white", anchor="lm")
        canvas.paste(im, (x, bar))
    for k, (ci, ts, im) in enumerate(ours_ims):
        x = k * cw
        y = ch + bar
        d.rectangle([x, y, x + cw, y + bar], fill=(20, 60, 120))
        d.text((x + 14, y + 22), f"R{a.round} #{ci} ({ts:.1f}s) | {eid[:16]}", font=fnt, fill="white", anchor="lm")
        canvas.paste(im, (x, y + bar))

    out_cmp = OUT / f"{eid}-vs-ref.png"
    canvas.save(out_cmp)
    print(json.dumps(metrics, ensure_ascii=False))
    print("Saved:", out_cmp)


if __name__ == "__main__":
    main()
