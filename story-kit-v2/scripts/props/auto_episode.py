"""台本テキスト（spec）から一番最後型ショートのエピソードを自動で組む。
  .venv/bin/python scripts/props/auto_episode.py specs/<name>.txt

spec の書式（# で始まる行はコメント）:
  id: laundry
  title: YouTube タイトル
  band: 帯の題（4〜8字）
  place: コインランドリー        … 背景の看板の文字
  placeColor: 60,140,190         … 看板の色（省略可）
  hero: aw 8 女性                … 表情シリーズの頭・VOICEVOX 話者・性別（女性/男性）
  other: cl_kanri.png 52         … 相手の絵（1枚）か表情シリーズの頭（_ で終わる）・話者
  third: 3                       … 第三者の話者（省略で相手と同じ）
  item: cl_laundry.png           … 場所を表す小物の絵（省略可）
  bgm: itsukanoyume.mp3|いつかの夢|稿屋 隆|78
  thumb: navy|毎週通っても私だけ|翌日、店の張り紙に…
  desc: 概要欄の本文
  tags: コインランドリー,家族
  read: 槽=そう,3番機=さんばんき     … 読み
  ---
  相手|その機械は使うな
  主人公|えっ…また／私だけ！？
  ナレ|…
  第三者|…
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_biyo_bg import LINE, S, W, H, room  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
F = lambda s: ImageFont.truetype(GOTH, s)
PEN, RED = "#3b3f46", "#d8251c"
ANGRY = ("いい加減", "ふざけ", "二度と", "嫌がらせ", "差別", "バカ", "なんで", "なぜ", "もう結構", "もういい", "もう我慢", "もう限界",
         "見下", "迷惑", "邪魔", "いじめ", "厄介払い", "もうやめ", "勝手", "別の", "他の店", "他で", "後回し")
HAPPY = ("合格", "大成功", "できました", "受かり", "内定", "ありがとう", "おかげ", "はい…！", "はいっ", "喜んで", "お願いします！", "成功")
PAPER = ("張り紙", "掲示", "ハガキ", "明細", "封筒", "履歴", "料金表", "案内", "札", "シフト表", "レシート", "メモ", "お知らせ")


def parse(path):
    head, lines = {}, []
    body = False
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.startswith("#"):
            continue
        if raw.strip() == "---":
            body = True
            continue
        if body:
            who, _, text = raw.partition("|")
            lines.append((who.strip(), text.strip()))
        else:
            k, _, v = raw.partition(":")
            head[k.strip()] = v.strip()
    return head, lines


def wrap(text):
    """／ を改行に。無ければ 10 字を超える文だけ読点か真ん中で 2 行に。"""
    t = text.replace("（", "").replace("）", "")
    if "／" in t:
        return "\n".join(p.strip() for p in t.split("／"))
    if len(t) <= 10:
        return t
    m = len(t) // 2
    for k in range(0, m):
        for j in (m + k, m - k):
            if 0 < j < len(t) - 1 and t[j - 1] in "、。…！？":
                return t[:j] + "\n" + t[j:].lstrip("、")
    return t[:m] + "\n" + t[m:]


def place_bg(pfx, name, color):
    im, d = room(1240)
    d.rectangle([0, 0, W, 250], fill=color)
    d.text((W // 2, 125), name, font=F(min(110, int(980 / max(1, len(name))))), fill="white", anchor="mm")
    d.rectangle([60, 360, 520, 760], fill=(214, 232, 240, 255), outline=LINE, width=8)  # 窓
    d.line([(290, 360), (290, 760)], fill=LINE, width=6)
    d.rectangle([640, 420, 1000, 900], fill=(236, 228, 214, 255), outline=LINE, width=6)  # 掲示板
    for y in range(470, 880, 90):
        d.rectangle([680, y, 960, y + 56], fill=(255, 255, 255, 255), outline=(200, 190, 170, 255), width=3)
    im.convert("RGB").save(S / f"{pfx}_bg.jpg", quality=92)
    im2, d2 = room(1300)
    d2.rectangle([0, 0, W, 1300], fill=(170, 176, 182, 255))
    d2.rectangle([0, 0, W, 300], fill=color)
    d2.text((W // 2, 150), name, font=F(min(110, int(980 / max(1, len(name))))), fill="white", anchor="mm")
    d2.rectangle([120, 380, 960, 1260], fill=(230, 236, 240, 255), outline=LINE, width=10)  # 入口のガラス
    d2.line([(540, 380), (540, 1260)], fill=LINE, width=8)
    im2.convert("RGB").save(S / f"{pfx}_door.jpg", quality=92)


def paper(pfx, notes):
    lines = []
    for n in notes:
        for p in n.split("／"):
            p = p.strip().strip("『』").strip()
            if p:
                lines.append(p)
    lines = lines[:9]
    w, h = 860, 200 + 110 * len(lines)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, w - 16, h - 16], fill="#fbfbf6", outline=LINE, width=6)
    d.text((w // 2, 95), "お知らせ", font=F(70), fill="#2b3440", anchor="mm")
    d.line([(60, 160), (w - 60, 160)], fill="#7a8a96", width=4)
    for i, t in enumerate(lines):
        s = min(58, int(760 / max(1, len(t))))
        d.text((w // 2, 230 + i * 110), t, font=F(s), fill=RED if i % 3 == 1 else PEN, anchor="mm")
    im.save(S / f"{pfx}_hari.png")


def main(spec):
    head, lines = parse(spec)
    eid = head["id"] + "-chokotto-short"
    pfx = "au_" + head["id"]
    hero, hv, sex = (head["hero"].split() + ["女性"])[:3]
    hv = int(hv)
    oth = head["other"].split()
    other, ov = oth[0], int(oth[1])
    tv = int(head.get("third", ov))
    color = tuple(int(c) for c in head.get("placeColor", "60,120,170").split(",")) + (255,)
    me = "私" if sex == "女性" else ("わし" if "わし" in "".join(t for _, t in lines[:4]) else ("僕" if "僕" in "".join(t for _, t in lines) else "俺"))
    place_bg(pfx, head["place"], color)
    notes = [t for w, t in lines if "『" in t]
    paper(pfx, notes or [t for w, t in lines if any(k in t for k in PAPER)][:4])

    def face(kind):
        if other.endswith("_"):
            return f"{other}{kind}.png"
        return other

    O = face("smile")
    HS, HA, HC, HL = (f"{hero}_{k}.png" for k in ("smile", "angry", "cry", "laugh"))
    if not (S / HL).exists() and not (S / "hi" / HL).exists():
        HL = HS
    item = head.get("item")
    PH, DOOR, HOME, SOTO = f"{pfx}_bg.jpg", f"{pfx}_door.jpg", "bg_living.jpg", "bg_town_evening.jpg"

    def L(src, x=540, y=640, w=1000, **kw):
        return {"src": src, "x": x, "y": y, "w": w, **kw}

    def P(src, x, y, w, **kw):
        return {"src": src, "x": x, "y": y, "w": w, "outline": False, "keep": True, **kw}

    def wide(src, x=540, y=940, w=560, **kw):
        return L(src, x=x, y=y, w=w, keep=True, **kw)

    def two(a, b, **kw):
        return [L(a, x=290, y=900, w=560, keep=True, anim="none"), L(b, x=790, y=880, w=580, keep=True, **kw)]

    def se(f, at=0.0, v=0.6):
        return {"file": f, "at": at, "volume": v}

    def mk(t, x, y, s, **kw):
        return {"type": t, "x": x, "y": y, "size": s, **kw}

    reads = dict(p.split("=", 1) for p in head.get("read", "").split(",") if "=" in p)
    reads.setdefault("私", "わたし")
    reads.setdefault("俺", "おれ")
    n = len(lines)
    first = lines[0][1].replace("／", "")
    note_idx = [i for i, (w, t) in enumerate(lines) if "『" in t]
    reveal = note_idx[0] if note_idx else next((i for i, (w, t) in enumerate(lines) if any(k in t for k in PAPER) and i > n * 0.35), int(n * 0.5))
    blow = [i for i, (w, t) in enumerate(lines) if w == "主人公" and any(k in t for k in ANGRY) and "！" in t and n * 0.25 < i < reveal]
    blow_set = set(blow[-3:]) if blow else set()
    callback = max((i for i, (w, t) in enumerate(lines) if w == "相手" and i > n * 0.7 and t.replace("／", "")[:6] == first[:6]), default=-1)
    success = next((i for i, (w, t) in enumerate(lines) if i > reveal and any(k in t for k in HAPPY)), n)

    slides = []
    rot = 0
    for i, (who, text) in enumerate(lines):
        role = {"相手": "J", "主人公": "W", "第三者": "T"}.get(who, "N")
        cap = {"J": "green", "W": "pink", "T": "orange", "N": "navy"}[role]
        spk = {"J": ov, "W": hv, "T": tv, "N": hv}[role]
        speech = text.replace("／", "").replace("（", "").replace("）", "").replace("『", "").replace("』", "")
        for k in sorted(reads, key=len, reverse=True):
            speech = speech.replace(k, reads[k])
        c = {"type": "story", "cap": cap, "text": wrap(text), "speech": speech, "seconds": 1.4}
        if spk != hv:
            c["speaker"] = spk
        happy = i >= success
        if i == 0:
            c.update(layers=two(HC, O, anim="none"), bg=PH, marks=[mk("sweat", 420, 960, 110)], se=se("text-impact3.mp3"), intonation=0.75, pitch=-0.03)
        elif i == n - 1:
            c.update(layers=two(HL, O, at=0.15, enter="pop"), bg=PH, fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], speed=1.15)
        elif i == callback:
            c.update(layers=[L(O)], bg=PH, bgBlur=True, intonation=1.0, hold=0.3)
        elif callback > 0 and i == callback + 1 and role == "W":
            c.update(layers=[L(HC)], bg=PH, bgBlur=True, marks=[mk("sweat", 820, 760, 110)])
        elif callback > 0 and i > callback + 1 and role == "J":
            c.update(layers=[L(face("laugh") if other.endswith("_") else O, anim="nod")], fx="burstYellow",
                     marks=[mk("heart", 860, 820, 130, at=0.15)], se=se("heart2.mp3", 0.05, 0.45), intonation=1.25)
        elif "『" in text:
            k = note_idx.index(i)
            c.update(layers=[P(f"{pfx}_hari.png", 540, 800, min(900, 600 + 70 * k), **({"enter": "drop"} if k == 0 else {}))], bg=DOOR, bgBlur=True, noChar=True)
            if k == 0:
                c.update(marks=[mk("exclaim", 900, 760, 140, at=0.2)], se=se("don-1.mp3", 0, 0.5))
            elif k in (1, len(note_idx) - 1):
                c.update(flash=True, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.55))
        elif i in blow_set:
            big = i == max(blow_set)
            c.update(layers=[L(HA, x=540, y=560, w=1450, anim="shake") if big else L(HA, anim="shake")],
                     fx="shuchu" if big else "burstRed", fxColor="#b3121b", camera="shake",
                     se=se("text-impact3.mp3" if not big else "shock1.mp3", 0, 0.65), intonation=1.55, pitch=0.05)
        elif role == "J":
            c.update(layers=[L(O)] if rot % 2 else [wide(O, w=560, y=900)], bg=PH, bgBlur=True, intonation=0.85 if i < reveal else 1.15)
            if i < reveal and first[:5] in text.replace("／", ""):
                c.update(intonation=0.75, se=se("text-impact3.mp3", 0, 0.5))
            if 0 < i - reveal < 12 and "悪い" in text:
                c.update(layers=two(HC, O), bg=PH)
            rot += 1
        elif role == "W":
            ang = any(k in text for k in ANGRY) and i < reveal
            f = HL if happy else (HA if ang else HC)
            c.update(layers=[L(f, anim="bounce" if happy else ("shake" if ang else "breathe"))],
                     fx="burstYellow" if happy else ("burstRed" if ang else "gloom"))
            if "すみません" in text or "ごめん" in text or "悪かった" in text:
                c.update(layers=[wide(HC, w=540, y=960, anim="bow")], bg=PH, fx=None)
            if text.startswith("……") or "っ！" in text:
                c.update(flash=True, fx="shuchu", fxColor="#1b1b1b", hold=0.3, se=se("surprise1.mp3", 0, 0.5))
            c = {k: v for k, v in c.items() if v is not None}
        elif role == "T":
            c.update(layers=[P(item, 540, 860, 680)] if item else [wide(HC, x=260, y=1000, w=420)], bg=PH, bgBlur=True, noChar=bool(item))
        else:  # ナレ
            if reveal < i < reveal + 12 and not happy:
                c.update(layers=[L(HC)], fx="gloom", flash=(i == reveal + len(note_idx) + 1))
            elif happy:
                c.update(layers=[L(HL, anim="bounce")] if rot % 2 else [wide(HL, w=580, y=940)], bg=PH if rot % 2 == 0 else HOME,
                         fx="burstYellow" if any(k in text for k in HAPPY) else "sparkle")
                rot += 1
            elif any(k in text for k in PAPER) and i >= reveal - 3:
                c.update(layers=[P(f"{pfx}_hari.png", 540, 820, 560, enter="drop")], bg=DOOR, bgBlur=True, noChar=True,
                         marks=[mk("exclaim", 900, 760, 140, at=0.2)], se=se("don-1.mp3", 0, 0.5))
            else:
                shots = [
                    dict(layers=[wide(HS if i < 8 else HC, w=560, y=940)], bg=PH),
                    dict(layers=[L(HC)], fx="gloom"),
                    dict(layers=[P(item, 540, 860, 700)] if item else [wide(HC, x=300, y=980, w=440)], bg=PH, bgBlur=True, noChar=bool(item)),
                    dict(layers=[wide(HS if i < 8 else HC, x=540, y=960, w=520)], bg=HOME, bgBlur=True),
                    dict(layers=[wide(O, w=520, y=900), wide(HC, x=240, y=1000, w=400)], bg=PH, bgBlur=True),
                ]
                c.update(shots[rot % len(shots)])
                if i in (2, 3) and any(k in text for k in ("来週", "来月", "控え", "試験", "大会", "式", "開店", "面接", "開業")):
                    c.update(fx="burstYellow", se=se("don-1.mp3", 0, 0.5))
                rot += 1
        slides.append(c)

    O_ang = face("angry") if other.endswith("_") and (S / face("angry")).exists() else O
    tl = head["thumb"].split("|")
    ep = {
        "id": eid, "style": "chokotto", "fps": 60, "head": "one", "camera": "jiwatto", "seriesLabel": "感動の名セリフ集", "capStyle": "outline",
        "title": head["title"], "storyTitle": ["ちょこっと日和", head["band"]],
        "voice": {"speaker": hv, "speed": 1.3, "name": head.get("heroName", "")}, "voiceNames": [n for n in head.get("voiceNames", "").split(",") if n],
        "bgm": dict(zip(("file", "title", "credit", "opentracks"), head["bgm"].split("|"))),
        "bgmVolume": 0.2, "seCredit": "効果音ラボ", "illustrations": {"story": {"credit": "いらすとや"}},
        "cast": {"protagonist": hero, "type": "auto", "others": [other.rstrip("_").split(".")[0]], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
        "thumb": {"style": "vs", "quote": wrap(lines[0][1]), "other": O_ang, "hero": HA, "hook": tl[2] if len(tl) > 2 else "翌日、張り紙に…",
                  "label": tl[1] if len(tl) > 1 else "", "bg": tl[0] or "red"},
        "description": head.get("desc", "") + "\\n\\n※このお話はオリジナルのフィクションです。",
        "hashtags": ["ちょこっと日和", "泣ける話", "感動"] + [t for t in head.get("tags", "").split(",") if t] + ["Shorts"],
        "slides": slides,
    }
    ep["bgm"]["opentracks"] = int(ep["bgm"]["opentracks"])
    ep["bgm"]["page"] = f"https://opentracks.com/bgm/detail/{ep['bgm']['opentracks']}"
    ep["description"] = ep["description"].replace("\\n", "\n")
    out = ROOT / "src" / "episodes" / f"{eid}.json"
    out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(out.relative_to(ROOT), n, "カット", sum(len(s["speech"]) for s in slides), "字", "reveal", reveal, "blow", sorted(blow_set), "callback", callback)
    idx = ROOT / "src" / "episodes" / "index.ts"
    s = idx.read_text()
    var = re.sub(r"-(\w)", lambda m: m.group(1).upper(), eid)
    if var not in s:
        s = re.sub(r"(\nimport [^\n]*\n)(?!import)", lambda m: m.group(1) + f'import {var} from "./{eid}.json";\n', s, count=1)
        s = s.replace("  tokoyaChokottoShort,", f"  tokoyaChokottoShort,\n  {var},") if "  tokoyaChokottoShort," in s else s
        idx.write_text(s)


if __name__ == "__main__":
    main(sys.argv[1])
