"""30〜40分の「感動する話」朗読ロングを台本 md と設定 json から作る（クラウド用・Remotion を使わない）。

  python3 scripts/long/build_kando_long.py src/long/kando-01.json [--sheet]

台本（Gemini が書く・chokotto/long/kando-01/brief.md の書式）
  # タイトル案 / # 登場人物 … 読み飛ばす
  ## つかみ / ## 第一章　題 …  … 章の区切り（題があれば章の頭に題カード）
  ナレ　地の文      … 主人公の語り（声は narrator）
  名前「セリフ」    … 役のセリフ（cast の声）。私「…」は主人公
設定 json
  {"id", "script", "bgm", "bgmVolume",
   "narrator": {"speaker", "speed", "pitch", "intonation"},
   "hero": "私",
   "cast": {"私": {"img": "setsu", "speaker": 20, "speed": 1.0, "pitch": 0, "color": [255,214,170]}, ...},
   "exprs": {"setsu": "smile cry laugh surprise", ...},
   "sections": {"つかみ": {"bgs": [["", "sl_mise.jpg"], ["キーワード", "sl_xxx.jpg"]], "other": "美穂"}, ...}}
画面：背景＋主人公（左）＋いま話している相手（右）、話している人を少し大きく。下に字幕（話し手の名前つき）、左上に章の題。
出力：out/long/<id>/<id>.mp4、chapters.txt、sheet.jpg
"""
import array, json, re, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import build_sleep_story as S  # speak / wav_len / bgimg / wrap / title_card を使い回す

ROOT, ST, W, H, SR = S.ROOT, S.ST, S.W, S.H, S.SR
S.GAP_SENT = 0.35

CRY = "すみません|ごめん|申し訳|泣|涙|震え|詰ま|ありがとう"
ANGRY = "困り|やめて|お断り|口を出さ|押しつけ|品格|追い返|貧乏|うろうろ|いりません|台無し|散らか|ため息|黙って"
SURPRISE = "えっ|まさか|間違いない|息をのみ|ぴたりと|青ざめ|直筆|血の気|そんな|ほんとだ"
LAUGH = "美味しい|おめでとう|笑|うれしい|ぱあっと|輝き|よかった"


KW_EXTRA = {}  # 設定 json の "kw": {"angry": "給料泥棒|…", ...} で足す


def expr(prefix, text, have, default="smile"):
    have = have.split()
    pats = [(SURPRISE, "surprise", ["surprise"]), (CRY, "cry", ["cry"]), (ANGRY, "angry", ["angry"]), (LAUGH, "laugh", ["laugh", "smile"])]
    for base, k, cands in pats:
        pat = base + ("|" + KW_EXTRA[k] if KW_EXTRA.get(k) else "")
        if re.search(pat, text):
            for c in cands:
                if c in have:
                    return c
    return default if default in have else have[0]


def parse(md):
    secs, cur = [], None
    for raw in Path(md).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("# ") or not line:
            if line.startswith("# "):
                cur = None
            continue
        m = re.match(r"^##\s*(.+)$", line)
        if m:
            name = m.group(1).strip()
            key = re.split(r"[　 ]", name)[0]
            cur = dict(name=name, key=key, title=name[len(key):].strip(" 　"), lines=[]); secs.append(cur); continue
        if cur is None:
            continue
        m = re.match(r"^ナレ[　 ](.+)$", line)
        if m:
            cur["lines"].append(("ナレ", m.group(1))); continue
        m = re.match(r"^([^「　 ]{1,8})「(.+)」$", line)
        if m:
            cur["lines"].append((m.group(1), m.group(2))); continue
        cur["lines"].append(("ナレ", line))
    return secs


_c = {}
def charimg(prefix, e, h):
    key = (prefix, e, h)
    if key not in _c:
        p = ST / "hi" / f"{prefix}_{e}.png"
        if not p.exists():
            p = ST / "hi" / f"{prefix}_smile.png"
        im = Image.open(p).convert("RGBA")
        im = im.crop(im.getbbox())
        s = h / im.height
        _c[key] = im.resize((int(im.width * s), h), Image.LANCZOS)
    return _c[key]


def frame(bg, left, right, speaking, label, sub, who, color):
    base = S.bgimg(bg).copy().convert("RGBA")
    for side, c in (("L", left), ("R", right)):
        if not c:
            continue
        prefix, e = c
        h = 800 if speaking == side else 720
        im = charimg(prefix, e, h)
        if speaking and speaking != side:
            im = Image.blend(Image.new("RGBA", im.size, (0, 0, 0, 0)), im, 0.85)
        cx = 360 if side == "L" else 1560
        base.alpha_composite(im, (max(0, min(W - im.width, cx - im.width // 2)), H - im.height + 30))
    d = ImageDraw.Draw(base)
    if label:
        f = ImageFont.truetype(S.FONT, 40)
        tw = d.textlength(label, font=f)
        d.rounded_rectangle((36, 30, 36 + tw + 52, 30 + 70), 16, fill=(255, 250, 240, 230))
        d.text((62, 39), label, font=f, fill=(90, 55, 35))
    if sub:
        lines = S.wrap(sub, 25)[:3]
        f = ImageFont.truetype(S.FONTR, 62)
        lh = 86
        top = H - 44 - lh * len(lines) - 22
        band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(band).rounded_rectangle((150, top - 20, W - 150, H - 36), 26, fill=(10, 10, 22, 175))
        base.alpha_composite(band)
        if who:
            fw = ImageFont.truetype(S.FONTB, 40)
            ww = d.textlength(who, font=fw)
            d.rounded_rectangle((170, top - 78, 170 + ww + 44, top - 22), 14, fill=tuple(color) + (255,))
            d.text((192, top - 74), who, font=fw, fill=(30, 25, 30))
        for i, ln in enumerate(lines):
            tw = d.textlength(ln, font=f)
            d.text(((W - tw) / 2, top + i * lh), ln, font=f, fill=(255, 255, 255) if not who else tuple(color),
                   stroke_width=4, stroke_fill=(15, 12, 20))
    return base.convert("RGB")


def main():
    cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    KW_EXTRA.update(cfg.get("kw", {}))
    eid, cast, hero = cfg["id"], cfg["cast"], cfg.get("hero", "私")
    out = ROOT / "out" / "long" / eid
    (out / "voice").mkdir(parents=True, exist_ok=True)
    (out / "img").mkdir(exist_ok=True)
    secs = parse(ROOT / cfg["script"])
    items, n = [], 0
    for sec in secs:
        sc = cfg["sections"].get(sec["key"], {})
        bgs = sc.get("bgs") or [["", cfg.get("defaultBg")]]
        bg, other = bgs[0][1], sc.get("other")
        label = f"{sec['key']}　{sec['title']}" if sec["title"] else ""
        if sec["title"]:
            n += 1
            items.append(dict(kind="title", text=f"{sec['key']}。{sec['title']}。", voice=cfg["narrator"], sec=sec, bg=bg, wav=None))
        for role, text in sec["lines"]:
            for kw, b in bgs[1:]:
                if kw and kw in text:
                    bg = b
            pieces = S.sentences(text) if role == "ナレ" else [text]
            for piece in pieces:
                n += 1
                if role == "ナレ":
                    v = cfg["narrator"]
                else:
                    c = cast.get(role) or cast.get(cfg.get("fallbackRole", hero))
                    v = c
                    if role != hero and role in cast:
                        other = role
                items.append(dict(kind="line", role=role, text=piece, voice=v, sec=sec, bg=bg, other=other, label=label,
                                  wav=None))
    for it in items:
        it["wav"] = out / "voice" / f"{S.vkey(it['text'], it['voice'])}.wav"
    print(len(items), "items,", sum(len(it["text"]) for it in items), "chars", flush=True)
    with ThreadPoolExecutor(2) as ex:
        for k, _ in enumerate(ex.map(lambda it: S.speak(it["text"], it["voice"], it["wav"]), items)):
            if k % 100 == 0:
                print("voice", k, flush=True)
    clips, chapters, t = [], [], 0.0
    hc = cast[hero]
    state = {}
    for k, it in enumerate(items):
        p = out / "img" / f"{k + 1:04d}.jpg"
        if it["kind"] == "title":
            chapters.append((t, f"{it['sec']['key']}　{it['sec']['title']}"))
            S.title_card(it["sec"]["key"], it["sec"]["title"], it["bg"]).save(p, quality=88)
            dur = 0.8 + S.wav_len(it["wav"]) + 1.0
            clips.append((p, it["wav"], dur, 0.8)); t += dur
            continue
        if not chapters or not chapters[-1][1].startswith(it["sec"]["key"]):
            chapters.append((t, it["sec"]["key"]))
        role, text = it["role"], it["text"]
        hp = hc["img"]
        op = cast[it["other"]]["img"] if it["other"] in cast else None
        if role == "ナレ":
            state[hp] = expr(hp, text, cfg["exprs"][hp], state.get(hp, "smile"))
            speaking, who, color = None, "", (255, 255, 255)
        elif role == hero:
            state[hp] = expr(hp, text, cfg["exprs"][hp], "smile")
            speaking, who, color = "L", role if role != "私" else hc.get("name", "私"), hc["color"]
        else:
            if op:
                state[op] = expr(op, text, cfg["exprs"][op], "smile")
            speaking, who, color = "R", role, cast.get(role, hc)["color"]
        L = (hp, state.get(hp, "smile"))
        R = (op, state.get(op, "smile")) if op else None
        sub = text if role == "ナレ" else f"「{text}」"
        frame(it["bg"], L, R, speaking, it["label"], sub, who, color).save(p, quality=88)
        gap = 0.4 if role == "ナレ" else 0.3
        dur = S.wav_len(it["wav"]) + gap
        clips.append((p, it["wav"], dur, 0.0)); t += dur
    tail = 4.0
    clips.append((clips[-1][0], None, tail, 0)); t += tail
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
                seg.extend(array.array("h", wf.readframes(wf.getnframes())))
        seg = seg[:total]; seg.extend([0] * (total - len(seg))); pcm.extend(seg)
    with wave.open(str(out / "voice.wav"), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(pcm.tobytes())
    def ts(s):
        s = int(s); return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"
    (out / "chapters.txt").write_text("\n".join(f"{ts(s)} {nm}" for s, nm in chapters) + "\n", encoding="utf-8")
    print("total", round(t / 60, 2), "min", len(clips), "clips", flush=True)
    picks = [c[0] for c in clips[:: max(1, len(clips) // 24)]][:24]
    sheet = Image.new("RGB", (480 * 4, 270 * 6), "black")
    for i, pth in enumerate(picks):
        sheet.paste(Image.open(pth).resize((480, 270)), (480 * (i % 4), 270 * (i // 4)))
    sheet.save(out / "sheet.jpg", quality=85)
    if "--sheet" in sys.argv:
        return
    src = ROOT / cfg["bgm"]
    bgm = out / "bgm_loop.wav"
    blen = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout)
    reps = int(t // (blen - 4)) + 2
    ins = sum([["-i", str(src)] for _ in range(reps)], [])
    chain, last = [], "[0:a]"
    for i in range(1, reps):
        chain.append(f"{last}[{i}:a]acrossfade=d=4:c1=tri:c2=tri[x{i}]"); last = f"[x{i}]"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *ins, "-filter_complex", ";".join(chain), "-map", last, "-ar", "48000", "-ac", "2", str(bgm)], check=True)
    vol = cfg.get("bgmVolume", 0.12)
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "concat", "-safe", "0", "-i", str(out / "frames.txt"), "-i", str(out / "voice.wav"), "-i", str(bgm),
                    "-filter_complex",
                    f"[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0[v];[2:a]volume={vol},afade=t=out:st={t - 4:.2f}:d=4[b];"
                    f"[v][b]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11[a]",
                    "-map", "0:v", "-map", "[a]", "-t", f"{t:.2f}", "-r", "24", "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage",
                    "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out / f"{eid}.mp4")], check=True)
    print("wrote", out / f"{eid}.mp4")


if __name__ == "__main__":
    main()
