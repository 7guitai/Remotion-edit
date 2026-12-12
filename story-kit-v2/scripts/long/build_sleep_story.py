"""睡眠朗読ロング「寝落ちするまで聞く 心がほどける話」を台本 md と設定 json から作る（クラウド用・Remotion を使わない）。

  python3 scripts/long/build_sleep_story.py <設定.json> [--only-voice] [--sheet]

設定 json（例：src/long/sleep-story-01.json）
  {"id": "...", "script": "台本.md のパス（キットからの相対）", "bgm": "public/bgm/xxx.mp3",
   "voice": {"speaker": 14, "speed": 0.9, "intonation": 0.9, "pitch": 0},
   "sections": {"オープニング": {"bgs": [["", "bg_xxx.jpg"]]}, "第一話": {"bgs": [["", "bg_a.jpg"], ["キーワード", "bg_b.jpg"]]}, ...}}
  bgs：段落にキーワードが出たら、そこから背景を切り替える（最初の要素は話の頭の背景）。

台本の書式（Gemini に書かせる・docs は chokotto/long/sleep-story-01/brief.md）
  ## オープニング / ## 第一話　タイトル / ## エンディング
  段落（空行区切り）。会話は地の文の中に「」。1人の語り手が読む。
  > 一言       … 話のあいだの深呼吸の一言（話の最後に置く）

画面：いらすとやの背景を暗めにして、左上に話の題、下に字幕（1文ずつ）。声は VOICEVOX 1人。
BGM は1曲をループ（クロスフェード）し、声の下で小さく流す。最後はフェードアウト。
出力：out/long/<id>/<id>.mp4（1920x1080）、chapters.txt、sheet.jpg（確認用）
"""
import array, json, re, subprocess, sys, urllib.parse, urllib.request, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ST = ROOT / "public" / "story"
FONT = str(ROOT / "public/fonts/NotoSansJP-700.ttf")
FONTB = str(ROOT / "public/fonts/NotoSansJP-900.ttf")
FONTR = str(ROOT / "public/fonts/MPLUSRounded1c-ExtraBold.ttf")
W, H = 1920, 1080
SR = 24000
VV = "http://127.0.0.1:50021"
GAP_SENT, GAP_PARA, GAP_BREATH, GAP_STORY = 0.65, 1.1, 2.5, 2.0


def parse(md):
    secs, cur, para = [], None, []
    def flush():
        if cur is not None and para:
            cur["paras"].append(("p", " ".join(para)))
        para.clear()
    for raw in Path(md).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        m = re.match(r"^##\s*(.+)$", line)
        if m:
            flush()
            name = m.group(1).strip()
            key = re.split(r"[　 ]", name)[0]
            title = name[len(key):].strip(" 　")
            cur = dict(name=name, key=key, title=title, paras=[]); secs.append(cur); continue
        if cur is None or line.startswith("```") or line.startswith("---") or line.startswith("# "):
            continue
        if not line:
            flush(); continue
        if line.startswith(">"):
            flush(); cur["paras"].append(("breath", line.lstrip("> 　"))); continue
        para.append(line)
    flush()
    return secs


def sentences(t):
    t = re.sub(r"\s+", "", t)
    out, buf, depth = [], "", 0
    for c in t:
        buf += c
        if c in "「『": depth += 1
        if c in "」』": depth = max(0, depth - 1)
        if (c in "。！？" and depth == 0) or (c in "」』" and depth == 0 and len(buf) > 1 and buf[-2] in "。！？…"):
            out.append(buf); buf = ""
    if buf.strip():
        out.append(buf)
    # 閉じかっこだけの断片はくっつける
    res = []
    for s in out:
        if res and (len(s) <= 2 or s[0] in "」』"):
            res[-1] += s
        else:
            res.append(s)
    return res


def post(path, js=None):
    data = json.dumps(js).encode() if js is not None else b""
    req = urllib.request.Request(VV + path, data=data, method="POST", headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=300).read()


def vkey(text, v):
    import hashlib
    return hashlib.md5(json.dumps([text, v.get("speaker"), v.get("speed", 0.9), v.get("pitch", 0), v.get("intonation", 0.9)], ensure_ascii=False).encode()).hexdigest()[:16]


def speak(text, v, out):
    if out.exists() and out.stat().st_size > 1000:
        return
    say = re.sub(r"[「」『』]", "", text).replace("……", "、").replace("…", "、").replace("——", "、").replace("―", "、")
    q = json.loads(post("/audio_query?" + urllib.parse.urlencode({"text": say, "speaker": v["speaker"]})))
    q["speedScale"] = v.get("speed", 0.9)
    q["intonationScale"] = v.get("intonation", 0.9)
    q["pitchScale"] = v.get("pitch", 0.0)
    q["volumeScale"] = 1.0
    q["prePhonemeLength"], q["postPhonemeLength"] = 0.1, 0.2
    q["outputSamplingRate"] = SR
    tmp = out.with_suffix(".tmp")
    tmp.write_bytes(post(f"/synthesis?speaker={v['speaker']}", js=q))
    tmp.rename(out)


def wav_len(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


_cache = {}
def bgimg(rel):
    if rel not in _cache:
        im = Image.open(ST / rel).convert("RGB")
        s = max(W / im.width, H / im.height)
        im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
        x, y = (im.width - W) // 2, int((im.height - H) * 0.45)
        im = im.crop((x, y, x + W, y + H))
        night = Image.new("RGB", (W, H), (18, 20, 38))
        im = Image.blend(im, night, 0.38)
        # 四隅を少し暗く
        vig = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(vig)
        d.ellipse((-W * 0.15, -H * 0.25, W * 1.15, H * 1.25), fill=255)
        vig = vig.filter(ImageFilter.GaussianBlur(160))
        im = Image.composite(im, Image.blend(im, Image.new("RGB", (W, H), (5, 6, 14)), 0.6), vig)
        _cache[rel] = im
    return _cache[rel]


def wrap(t, n=26):
    if len(t) <= n:
        return [t]
    best = None
    for i, c in enumerate(t[:n]):
        if c in "、，「" and 8 <= i + 1 <= n:
            best = i + 1 if c != "「" else i
    k = best or n
    while k < len(t) and t[k] in "、。」！？…』":
        k += 1
    return [t[:k]] + wrap(t[k:], n)


def frame(bg, label, sub):
    im = bgimg(bg).copy().convert("RGBA")
    d = ImageDraw.Draw(im)
    if label:
        f = ImageFont.truetype(FONT, 38)
        tw = d.textlength(label, font=f)
        d.rounded_rectangle((40, 34, 40 + tw + 48, 34 + 66), 16, fill=(10, 12, 28, 150))
        d.text((64, 42), label, font=f, fill=(235, 225, 200))
    if sub:
        lines = wrap(sub)[:3]
        f = ImageFont.truetype(FONTR, 58)
        lh = 82
        top = H - 50 - lh * len(lines) - 24
        band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(band).rounded_rectangle((180, top - 18, W - 180, H - 46), 26, fill=(8, 10, 24, 150))
        im.alpha_composite(band)
        for i, ln in enumerate(lines):
            tw = d.textlength(ln, font=f)
            d.text(((W - tw) / 2, top + i * lh), ln, font=f, fill=(250, 246, 235), stroke_width=3, stroke_fill=(10, 10, 20))
    return im.convert("RGB")


def title_card(kicker, title, bg):
    im = bgimg(bg).filter(ImageFilter.GaussianBlur(8))
    im = Image.blend(im, Image.new("RGB", (W, H), (12, 14, 30)), 0.35)
    d = ImageDraw.Draw(im)
    for t, f, y, c in ((kicker, ImageFont.truetype(FONT, 60), 400, (240, 215, 160)),
                       (title, ImageFont.truetype(FONTB, 110), 490, (255, 252, 245))):
        if not t:
            continue
        tw = d.textlength(t, font=f)
        d.text(((W - tw) / 2, y), t, font=f, fill=c, stroke_width=4, stroke_fill=(15, 15, 30))
    return im


def main():
    cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    eid = cfg["id"]
    v = cfg.get("voice", {"speaker": 14, "speed": 0.9, "intonation": 0.9})
    out = ROOT / "out" / "long" / eid
    (out / "voice").mkdir(parents=True, exist_ok=True)
    (out / "img").mkdir(exist_ok=True)
    secs = parse(ROOT / cfg["script"])
    # 1) 読み上げの一覧
    items = []  # dict(kind, text, sec, bg, wav)
    n = 0
    for sec in secs:
        sc = cfg["sections"].get(sec["key"], {})
        bgs = sc.get("bgs") or [["", cfg.get("defaultBg", "bg_town_evening.jpg")]]
        bg = bgs[0][1]
        label = f"{sec['key']}　{sec['title']}" if sec["title"] else ""
        if sec["title"]:
            n += 1
            items.append(dict(kind="title", text=f"{sec['key']}。{sec['title']}。", sec=sec, bg=bg, label="", wav=None))
        for kind, para in sec["paras"]:
            for kw, b in bgs[1:]:
                if kw and kw in para:
                    bg = b
            ss = sentences(para)
            for i, s in enumerate(ss):
                n += 1
                items.append(dict(kind=kind, text=s, sec=sec, bg=bg, label=label, wav=None,
                                  last=(i == len(ss) - 1)))
    for it in items:
        it["wav"] = out / "voice" / f"{vkey(it['text'], v)}.wav"
    print(len(items), "items,", sum(len(it["text"]) for it in items), "chars", flush=True)
    # 2) 声（2 本並行）
    def job(it):
        speak(it["text"], v, it["wav"])
    with ThreadPoolExecutor(2) as ex:
        for k, _ in enumerate(ex.map(job, items)):
            if k % 100 == 0:
                print("voice", k, flush=True)
    if "--only-voice" in sys.argv:
        return
    # 3) 絵と尺
    clips, chapters, t = [], [], 0.0
    for k, it in enumerate(items):
        p = out / "img" / f"{k + 1:04d}.jpg"
        if it["kind"] == "title":
            chapters.append((t, f"{it['sec']['key']}　{it['sec']['title']}"))
            title_card(it["sec"]["key"], it["sec"]["title"], it["bg"]).save(p, quality=88)
            pre = 1.5
            dur = pre + wav_len(it["wav"]) + GAP_STORY
            clips.append((p, it["wav"], dur, pre)); t += dur
            continue
        if not chapters or chapters[-1][1].split("　")[0] != it["sec"]["key"]:
            if not it["sec"]["title"]:
                chapters.append((t, it["sec"]["key"]))
        frame(it["bg"], it["label"], it["text"]).save(p, quality=88)
        gap = GAP_SENT
        if it.get("last"):
            gap = GAP_PARA
        if it["kind"] == "breath":
            gap = GAP_BREATH
        pre = 0.6 if it["kind"] == "breath" else 0.0
        dur = pre + wav_len(it["wav"]) + gap
        clips.append((p, it["wav"], dur, pre)); t += dur
    # 最後の余韻
    tail = 12.0
    p = out / "img" / "tail.jpg"
    bgimg(items[-1]["bg"]).save(p, quality=88)
    clips.append((p, None, tail, 0)); t += tail
    with open(out / "frames.txt", "w") as f:
        for p, _, d, _ in clips:
            f.write(f"file '{p}'\nduration {d:.3f}\n")
        f.write(f"file '{clips[-1][0]}'\n")
    pcm = array.array("h")
    for _, w, d, pre in clips:
        total = int(round(d * SR))
        seg = array.array("h", [0] * int(pre * SR))
        if w:
            with wave.open(str(w)) as wf:
                assert wf.getframerate() == SR, wf.getframerate()
                seg.extend(array.array("h", wf.readframes(wf.getnframes())))
        seg = seg[:total]
        seg.extend([0] * (total - len(seg)))
        pcm.extend(seg)
    with wave.open(str(out / "voice.wav"), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm.tobytes())
    def ts(s):
        s = int(s); return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"
    (out / "chapters.txt").write_text("\n".join(f"{ts(s)} {nm}" for s, nm in chapters) + "\n", encoding="utf-8")
    print("total", round(t / 60, 2), "min", len(clips), "clips", flush=True)
    # 確認用シート（各話の頭と真ん中）
    picks = [c[0] for c in clips[:: max(1, len(clips) // 24)]][:24]
    sheet = Image.new("RGB", (480 * 4, 270 * 6), "black")
    for i, pth in enumerate(picks):
        sheet.paste(Image.open(pth).resize((480, 270)), (480 * (i % 4), 270 * (i // 4)))
    sheet.save(out / "sheet.jpg", quality=85)
    if "--sheet" in sys.argv:
        return
    # 4) 書き出し：BGM をループして声の下に
    bgm = out / "bgm_loop.wav"
    src = ROOT / cfg["bgm"]
    blen = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout)
    reps = int(t // (blen - 4)) + 2
    ins = sum([["-i", str(src)] for _ in range(reps)], [])
    chain, last = [], "[0:a]"
    for i in range(1, reps):
        chain.append(f"{last}[{i}:a]acrossfade=d=4:c1=tri:c2=tri[x{i}]"); last = f"[x{i}]"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *ins, "-filter_complex", ";".join(chain), "-map", last,
                    "-ar", "48000", "-ac", "2", str(bgm)], check=True)
    vol = cfg.get("bgmVolume", 0.16)
    dur = t
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
           "-f", "concat", "-safe", "0", "-i", str(out / "frames.txt"),
           "-i", str(out / "voice.wav"),
           "-i", str(bgm),
           "-filter_complex",
           f"[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume=1.0[v];"
           f"[2:a]aresample=48000,volume={vol},afade=t=in:d=3,afade=t=out:st={dur - 10:.2f}:d=10[b];"
           f"[v][b]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-18:TP=-2:LRA=11[a]",
           "-map", "0:v", "-map", "[a]", "-t", f"{dur:.2f}",
           "-r", "24", "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage", "-crf", "24", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out / f"{eid}.mp4")]
    subprocess.run(cmd, check=True)
    print("wrote", out / f"{eid}.mp4")


if __name__ == "__main__":
    main()
