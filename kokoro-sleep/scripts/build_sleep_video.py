#!/usr/bin/env python3
"""60分対応 睡眠用動画・サムネイル・確認シート・目次付き概要欄ジェネレーター。

使い方:
    python3 scripts/build_sleep_video.py --script episodes/<id>.json

特徴:
- 300セグメント超（60分以上）でもメモリ・ファイル記述子上限に引っかからないよう、
  音声タイムラインをPythonのwaveモジュールで単一WAVへ結合してからBGMと2トラック合成します。
- 各セグメントクリップは --resume 対応（既存正常MP4は自動スキップ）。
- 実測タイムスタンプからYouTube目次（0:00 はじめに...）と .meta.json を自動生成します。
"""
import argparse
import datetime
import json
import os
import subprocess
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
PHOTOS = ASSETS / "photos"
FONTS = ASSETS / "fonts"
BGM_DIR = ASSETS / "bgm"

ENV = os.environ.copy()
ENV["PATH"] = f"/opt/homebrew/bin:/usr/local/bin:{ENV.get('PATH', '')}"

W, H, FPS = 1920, 1080, 30
SR = 44100


def fmt_ts(sec: float) -> str:
    s = max(0, int(round(sec)))
    h, rem = divmod(s, 3600)
    m, s2 = divmod(rem, 60)
    return f"{h}:{m:02d}:{s2:02d}" if h > 0 else f"{m}:{s2:02d}"


def load_font(name: str, size: int):
    return ImageFont.truetype(str(FONTS / name), size)


def prepare_photo(photo_id: str, build_dir: Path) -> Path:
    dst = build_dir / f"bg_{photo_id}.jpg"
    if dst.exists() and dst.stat().st_size > 20_000:
        return dst
    im = Image.open(PHOTOS / f"{photo_id}.jpg").convert("RGB")
    tw, th = 2160, 1215
    sr = im.width / im.height
    tr = tw / th
    if sr > tr:
        nw = int(im.height * tr)
        x0 = (im.width - nw) // 2
        im = im.crop((x0, 0, x0 + nw, im.height))
    else:
        nh = int(im.width / tr)
        y0 = (im.height - nh) // 2
        im = im.crop((0, y0, im.width, y0 + nh))
    im = im.resize((tw, th), Image.Resampling.LANCZOS)
    dark = Image.new("RGB", (tw, th), (10, 14, 24))
    im = Image.blend(im, dark, 0.56)

    scrim = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    dr = ImageDraw.Draw(scrim)
    for y in range(th):
        ny = y / th
        a = 0
        if ny < 0.22:
            a = int(115 * (1 - ny / 0.22) ** 1.4)
        elif ny > 0.60:
            a = int(175 * ((ny - 0.60) / 0.40) ** 1.25)
        if a > 0:
            dr.line([(0, y), (tw, y)], fill=(6, 9, 16, a))
    im = Image.alpha_composite(im.convert("RGBA"), scrim).convert("RGB")
    im.save(dst, quality=92)
    return dst


def draw_text_shadow(draw, xy, text, font, fill, anchor="mm", align="center", spacing=14):
    x, y = xy
    for ox, oy, a in [(0, 3, 150), (0, 1, 180), (2, 2, 110)]:
        draw.multiline_text((x + ox, y + oy), text, font=font, fill=(4, 6, 12, a), anchor=anchor, align=align, spacing=spacing)
    draw.multiline_text((x, y), text, font=font, fill=fill, anchor=anchor, align=align, spacing=spacing)


def draw_header(draw, eyebrow: str, chapter_label: str):
    f_top = load_font("ShipporiMincho-Regular.ttf", 23)
    draw_text_shadow(draw, (72, 54), eyebrow, f_top, (226, 220, 206, 175), anchor="lm", align="left")
    if chapter_label:
        f_ch = load_font("ShipporiMincho-Regular.ttf", 22)
        bbox = draw.textbbox((0, 0), chapter_label, font=f_ch)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        px, py = 24, 12
        rx2 = W - 72
        rx1 = rx2 - tw - px * 2
        ry1 = 54 - (th // 2) - py
        ry2 = 54 + (th // 2) + py
        draw.rounded_rectangle([rx1, ry1, rx2, ry2], radius=22, fill=(10, 14, 24, 130), outline=(218, 198, 162, 105), width=1)
        draw.text(((rx1 + rx2) // 2, 53), chapter_label, font=f_ch, fill=(235, 228, 212, 215), anchor="mm")


def draw_progress(draw, frac: float):
    y = H - 5
    draw.rectangle([0, y, W, H], fill=(255, 255, 255, 20))
    pw = int(W * max(0.0, min(1.0, frac)))
    if pw > 0:
        draw.rectangle([0, y, pw, H], fill=(218, 198, 162, 140))


def make_overlay(idx: int, seg: dict, ep: dict, progress_frac: float, build_dir: Path) -> Path:
    dst = build_dir / f"ov_{idx:04d}.png"
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    st = seg["type"]
    eyebrow = ep.get("eyebrow", "ちょこっと日和  |  夜の心理学・脳科学")

    if st == "title_card":
        draw.rectangle([0, 0, W, H], fill=(6, 9, 16, 70))
        f_eye = load_font("ShipporiMincho-Regular.ttf", 26)
        f_main = load_font("ShipporiMincho-SemiBold.ttf", 70)
        f_sub = load_font("ShipporiMincho-Regular.ttf", 34)
        draw_text_shadow(draw, (W // 2, 395), eyebrow, f_eye, (218, 204, 178, 215))
        draw.line([(W // 2 - 140, 438), (W // 2 + 140, 438)], fill=(218, 198, 162, 135), width=1)
        draw_text_shadow(draw, (W // 2, 520), seg["title"], f_main, (244, 239, 228, 245))
        draw_text_shadow(draw, (W // 2, 618), seg["subtitle"], f_sub, (218, 212, 198, 220))
        f_note = load_font("MPLUSRounded1c-Regular.ttf", 21)
        draw_text_shadow(draw, (W // 2, 955), "音量を少し小さめにして、目を閉じてお聴きください", f_note, (200, 195, 184, 155))

    elif st == "chapter_card":
        draw.rectangle([0, 0, W, H], fill=(6, 9, 16, 75))
        draw_header(draw, eyebrow, "")
        f_num = load_font("ShipporiMincho-Regular.ttf", 26)
        num = seg["chapterNum"]
        nb = draw.textbbox((0, 0), num, font=f_num)
        nw = nb[2] - nb[0]
        draw.rounded_rectangle(
            [W // 2 - nw // 2 - 32, 392, W // 2 + nw // 2 + 32, 444],
            radius=24,
            fill=(12, 16, 28, 145),
            outline=(218, 198, 162, 140),
            width=1,
        )
        draw.text((W // 2, 417), num, font=f_num, fill=(232, 218, 190, 235), anchor="mm")
        f_t = load_font("ShipporiMincho-SemiBold.ttf", 58)
        draw_text_shadow(draw, (W // 2, 555), seg["title"], f_t, (244, 239, 228, 245), spacing=22)
        draw_progress(draw, progress_frac)

    elif st == "narration":
        draw_header(draw, eyebrow, seg.get("chapter", ""))
        f_sub = load_font("ShipporiMincho-Medium.ttf", 42)
        draw_text_shadow(draw, (W // 2, 895), seg["text"], f_sub, (242, 237, 226, 238), spacing=18)
        draw_progress(draw, progress_frac)

    elif st == "outro_music":
        draw.rectangle([0, 0, W, H], fill=(5, 7, 14, 95))
        f_main = load_font("ShipporiMincho-Regular.ttf", 58)
        f_sub = load_font("ShipporiMincho-Regular.ttf", 26)
        draw_text_shadow(draw, (W // 2, 500), seg.get("title", "おやすみなさい"), f_main, (240, 235, 224, 230))
        draw.line([(W // 2 - 90, 560), (W // 2 + 90, 560)], fill=(218, 198, 162, 115), width=1)
        draw_text_shadow(draw, (W // 2, 608), seg.get("subtitle", eyebrow), f_sub, (206, 200, 188, 185))
        draw_progress(draw, 1.0)

    img.save(dst)
    return dst


def make_thumbnail(ep: dict, bg_map: dict, out_path: Path):
    photo_id = ep.get("thumbnailPhoto") or ep["photos"][0]["id"]
    bg_file = bg_map.get(photo_id) or next(iter(bg_map.values()))
    bg = Image.open(bg_file).convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    bg = Image.alpha_composite(bg, Image.new("RGBA", (W, H), (6, 10, 20, 60)))
    draw = ImageDraw.Draw(bg)

    pill = ep.get("thumbnailPill", "睡眠導入・聞き流し")
    f_pill = load_font("ShipporiMincho-Medium.ttf", 44)
    pb = draw.textbbox((0, 0), pill, font=f_pill)
    pw = pb[2] - pb[0]
    draw.rounded_rectangle([120, 125, 120 + pw + 72, 205], radius=14, fill=(18, 26, 44, 210), outline=(228, 204, 154, 220), width=3)
    draw.text((120 + (pw + 72) // 2, 163), pill, font=f_pill, fill=(242, 224, 184, 255), anchor="mm")

    headline = ep.get("thumbnailHeadline") or ep["mainTitle"]
    f_big = load_font("ShipporiMincho-SemiBold.ttf", 104)
    draw_text_shadow(draw, (120, 390), headline, f_big, (248, 244, 234, 255), anchor="lm", align="left", spacing=26)

    f_sub = load_font("ShipporiMincho-Medium.ttf", 54)
    draw_text_shadow(draw, (120, 665), ep["subTitle"], f_sub, (232, 212, 168, 255), anchor="lm", align="left")

    f_br = load_font("ShipporiMincho-Regular.ttf", 36)
    draw_text_shadow(draw, (120, 935), ep.get("eyebrow", "ちょこっと日和  |  夜の心理学・脳科学"), f_br, (216, 210, 198, 220), anchor="lm", align="left")

    bg.convert("RGB").save(out_path, quality=95)
    print(f"[thumb] saved {out_path}")


def build_master_voice_wav(ep: dict, timings: dict, voice_dir: Path, dst_wav: Path) -> list[tuple[float, str]]:
    """全セリフを44.1kHz mono 16-bit PCMの単一WAVに正確に結合し、章タイムスタンプを返す。"""
    lead_sec = float(timings.get("lead", 0.35))
    durations = timings["durations"]
    chapters = []
    seen_chapters = set()
    elapsed = 0.0

    with wave.open(str(dst_wav), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(SR)

        for i, seg in enumerate(ep["segments"]):
            dur = float(durations[str(i)])
            target_frames = int(round(dur * SR))

            # Track YouTube chapter timestamps
            if seg["type"] == "title_card" and "はじめに" not in seen_chapters:
                chapters.append((0.0, "はじめに"))
                seen_chapters.add("はじめに")
            elif seg["type"] == "chapter_card":
                ch_title = seg["title"].replace("\n", "")
                if ch_title not in seen_chapters:
                    chapters.append((elapsed, ch_title))
                    seen_chapters.add(ch_title)
            elif seg["type"] == "narration" and seg.get("chapter") == "おわりに" and "おわりに" not in seen_chapters:
                chapters.append((elapsed, "おわりに"))
                seen_chapters.add("おわりに")
            elif seg["type"] == "outro_music" and "音楽だけの時間" not in seen_chapters:
                chapters.append((elapsed, "音楽だけの時間"))
                seen_chapters.add("音楽だけの時間")

            if seg["type"] != "narration":
                out.writeframes(b"\x00\x00" * target_frames)
            else:
                lead_frames = int(round(lead_sec * SR))
                wav_path = voice_dir / f"{i:04d}.wav"
                with wave.open(str(wav_path), "rb") as w:
                    raw = w.readframes(w.getnframes())
                    n_wav = w.getnframes()
                pad_frames = max(0, target_frames - lead_frames - n_wav)
                out.writeframes(b"\x00\x00" * lead_frames)
                out.writeframes(raw[: max(0, target_frames - lead_frames) * 2])
                if pad_frames > 0:
                    out.writeframes(b"\x00\x00" * pad_frames)

            elapsed += dur

    print(f"[audio] built master voice track: {dst_wav} ({elapsed:.2f}s)")
    return chapters


def build_description(ep: dict, chapters: list[tuple[float, str]]) -> str:
    intro = ep.get(
        "descriptionIntro",
        "眠れない夜や、考えごとが止まらない夜のための心理学・脳科学の聞き流し動画です。\n"
        "覚えようとしなくて大丈夫です。途中で眠ってしまっても、そのままラジオのように流しておいて構いません。",
    )
    toc = "\n".join(f"{fmt_ts(ts)} {title}" for ts, title in chapters)
    bgm = ep["bgm"]
    tags = " ".join(f"#{t.lstrip('#')}" for t in ep.get("hashtags", ["睡眠導入", "心理学", "脳科学", "聞き流し", "ちょこっと日和"]))
    return (
        f"{intro}\n\n"
        f"・音量は、少し小さいと感じるくらいがおすすめです\n"
        f"・夜中に目が覚めたときは、途中から聞き流しても構いません\n\n"
        f"──────────────────\n"
        f"目次\n"
        f"{toc}\n\n"
        f"──────────────────\n"
        f"クレジット\n"
        f"・音声：VOICEVOX:青山龍星\n"
        f"・BGM：{bgm.get('credit', '')}『{bgm.get('title', '')}』（OpenTracks / DOVA-SYNDROME）\n"
        f"・背景写真：Unsplash（Free License）\n\n"
        f"※本動画は一般的な心理学・脳科学の知見をもとにしたリラクゼーション向けコンテンツであり、医療・診断・治療を目的としたものではありません。\n\n"
        f"{tags}\n"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--script", required=True, help="Path to episode JSON")
    parser.add_argument("--force", action="store_true", help="Re-render existing segment clips")
    args = parser.parse_args()

    ep = json.loads(Path(args.script).resolve().read_text(encoding="utf-8"))
    ep_id = ep["id"]
    work_dir = ROOT / "work" / ep_id
    voice_dir = work_dir / "voice"
    build_dir = work_dir / "build"
    out_dir = ROOT / "out" / ep_id
    for d in (build_dir, out_dir):
        d.mkdir(parents=True, exist_ok=True)

    timings = json.loads((work_dir / "timings.json").read_text(encoding="utf-8"))
    total_dur = float(timings["total"])

    # Prepare all referenced photos
    photo_ids = {p["id"] for p in ep.get("photos", [])}
    for s in ep["segments"]:
        if s.get("photo"):
            photo_ids.add(s["photo"])
    if ep.get("thumbnailPhoto"):
        photo_ids.add(ep["thumbnailPhoto"])
    bg_map = {pid: prepare_photo(pid, build_dir) for pid in sorted(photo_ids)}

    thumb_path = out_dir / f"{ep_id}-thumbnail.png"
    make_thumbnail(ep, bg_map, thumb_path)

    # Render each segment clip (resume-safe)
    segs = ep["segments"]
    elapsed = 0.0
    seg_clips = []
    for i, seg in enumerate(segs):
        dur = float(timings["durations"][str(i)])
        mid_frac = (elapsed + dur * 0.5) / total_dur
        clip_path = build_dir / f"seg_{i:04d}.mp4"

        if not args.force and clip_path.exists() and clip_path.stat().st_size > 10_000:
            seg_clips.append(clip_path)
            elapsed += dur
            continue

        ov_path = make_overlay(i, seg, ep, mid_frac, build_dir)
        bg_path = bg_map[seg["photo"]]

        fade_in = 0.8 if seg["type"] in ("title_card", "chapter_card", "outro_music") else 0.25
        fade_out = 4.0 if seg["type"] == "outro_music" else (0.7 if seg["type"] in ("title_card", "chapter_card") else 0.20)
        vfilter = (
            "[0:v]scale=2160:1215,crop=w=1920:h=1080:x=(iw-1920)/2+sin(t*0.18)*14:y=(ih-1080)/2+cos(t*0.14)*8[bg];"
            f"[1:v]format=rgba,fade=t=in:st=0:d={fade_in:.2f}:alpha=1,fade=t=out:st={max(0.1, dur - fade_out):.2f}:d={fade_out:.2f}:alpha=1[ov];"
            "[bg][ov]overlay=0:0:shortest=1"
        )
        if i == 0:
            vfilter += ",fade=t=in:st=0:d=1.2"
        if seg["type"] == "outro_music":
            vfilter += f",fade=t=out:st={max(0.1, dur - 4.0):.2f}:d=4.0"

        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error",
                "-loop", "1", "-t", f"{dur:.3f}", "-i", str(bg_path),
                "-loop", "1", "-t", f"{dur:.3f}", "-i", str(ov_path),
                "-filter_complex", vfilter,
                "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
                "-maxrate", "1400k", "-bufsize", "2800k", "-pix_fmt", "yuv420p",
                str(clip_path),
            ],
            check=True,
            env=ENV,
        )
        seg_clips.append(clip_path)
        elapsed += dur
        if i % 10 == 0 or i == len(segs) - 1:
            print(f"[video] rendered {i + 1}/{len(segs)} segments ({elapsed / 60:.1f} / {total_dur / 60:.1f} min)")

    # Concat all video segments (stream copy = instant)
    concat_txt = build_dir / "concat.txt"
    q = "'"
    concat_txt.write_text("\n".join(f"file {q}{c.as_posix()}{q}" for c in seg_clips), encoding="utf-8")
    vid_only = build_dir / "video_only.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(vid_only)],
        check=True,
        env=ENV,
    )

    # Build master voice WAV + chapters
    master_voice = build_dir / "master_voice.wav"
    chapters = build_master_voice_wav(ep, timings, voice_dir, master_voice)

    # Final mux: stream-copy video + mix 2 audio inputs (looped BGM + master_voice)
    bgm_path = BGM_DIR / ep["bgm"]["file"]
    final_mp4 = out_dir / f"{ep_id}.mp4"
    mix_filter = (
        f"[0:a]aloop=loop=-1:size=2e+09,atrim=0:{elapsed:.3f},lowpass=f=6500,volume=0.17,"
        f"afade=t=in:st=0:d=2.5,afade=t=out:st={max(1.0, elapsed - 5.0):.2f}:d=5.0[bgm];"
        "[1:a]volume=1.05[vo];"
        "[bgm][vo]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(bgm_path),
            "-i", str(master_voice),
            "-i", str(vid_only),
            "-filter_complex", mix_filter,
            "-map", "2:v:0", "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
            "-shortest",
            str(final_mp4),
        ],
        check=True,
        env=ENV,
    )

    # Contact sheet (6 frames across timeline)
    sample_ts = [
        min(3.0, elapsed * 0.05),
        elapsed * 0.12,
        elapsed * 0.30,
        elapsed * 0.55,
        elapsed * 0.80,
        max(1.0, elapsed - min(12.0, elapsed * 0.05)),
    ]
    thumbs = []
    for k, ts in enumerate(sample_ts):
        snap = build_dir / f"snap_{k}.png"
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{ts:.2f}", "-i", str(final_mp4), "-vframes", "1", str(snap)],
            check=True,
            env=ENV,
        )
        thumbs.append(Image.open(snap).resize((640, 360), Image.Resampling.LANCZOS))
    sheet = Image.new("RGB", (640 * 3, 360 * 2), (8, 10, 16))
    for k, im in enumerate(thumbs):
        sheet.paste(im, ((k % 3) * 640, (k // 3) * 360))
    sheet_path = out_dir / f"{ep_id}-contact-sheet.png"
    sheet.save(sheet_path)

    # Write description & metadata JSON
    desc = build_description(ep, chapters)
    desc_path = out_dir / f"{ep_id}-description.txt"
    desc_path.write_text(desc, encoding="utf-8")

    meta = {
        "id": ep_id,
        "channel": ep.get("channel", "kokoro_story"),
        "title": ep["title"],
        "description": desc,
        "hashtags": ep.get("hashtags", ["睡眠導入", "心理学", "脳科学", "聞き流し", "ちょこっと日和"]),
        "categoryId": "22",
        "privacyStatus": "private",
        "mp4Path": str(final_mp4),
        "thumbnailPath": str(thumb_path),
        "contactSheetPath": str(sheet_path),
        "durationSec": round(elapsed, 2),
        "createdAt": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).isoformat(timespec="seconds"),
    }
    meta_path = out_dir / f"{ep_id}.meta.json"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    size_mb = final_mp4.stat().st_size / (1024 * 1024)
    print(f"=== COMPLETE ===")
    print(f"MP4       : {final_mp4} ({size_mb:.1f} MB, {elapsed / 60:.2f} min)")
    print(f"Thumbnail : {thumb_path}")
    print(f"Sheet     : {sheet_path}")
    print(f"Meta      : {meta_path}")


if __name__ == "__main__":
    main()
