"""「裏方だけして」（suizoku-chokotto-short）。Gemini 執筆（7.43）＋指摘 3 行を反映。私＝女性作業員 sw_*（もち子さん 20）、先輩＝白衣の女性 yaku_*（波音リツ 9）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "suizoku-chokotto-short"

KOTARO, SORIN = 20, 9  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "sz_bg.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "飼育員": "しいくいん",
    "同期": "どうき",
    "来月": "らいげつ",
    "半年間": "はんとしかん",
    "一匹": "いっぴき",
    "館長": "かんちょう",
    "初舞台": "はつぶたい",
    "裏方": "うらかた",
    "私": "わたし",
}


def L(src, x=540, y=640, w=1000, **kw):
    return {"src": src, "x": x, "y": y, "w": w, **kw}


def P(src, x, y, w, **kw):
    return {"src": src, "x": x, "y": y, "w": w, "outline": False, **kw}


def wide(src, x=540, y=900, w=640, **kw):  # 引き（jiwatto で大きくしない）
    return L(src, x=x, y=y, w=w, keep=True, **kw)


def two(b, j, **kw):  # 左に私、右に先輩
    return [L(b, x=290, y=900, w=560, keep=True, anim="none"), L(j, x=790, y=880, w=580, keep=True, **kw)]


def se(file, at=0.0, volume=0.6):
    return {"file": file, "at": at, "volume": volume}


def mk(i, x, y, size, **kw):
    return {"type": i, "x": x, "y": y, "size": size, **kw}


def cut(role, text, layers, bg=None, **kw):
    cap, spk = ROLE[role]
    speech = text.replace("\n", "")
    for k in sorted(READ, key=len, reverse=True):
        speech = speech.replace(k, READ[k])
    c = {"type": "story", "cap": cap, "text": text, "speech": speech, "seconds": 1.4, "layers": layers}
    if bg:
        c["bg"] = bg
    if spk != KOTARO:
        c["speaker"] = spk
    if role == "J":
        c.setdefault("intonation", 1.0)
    c.update(kw)
    return c




BK = "sz_bg_back.jpg"
PR = lambda src, w=800, y=800, **kw: P(src, 540, y, w, keep=True, **kw)

slides = [
    cut("J", "あんたは\n裏方だけして", two("sw_cry.png", "yaku_angry.png", anim="none"), bg=PH,
        marks=[mk("sweat", 420, 960, 110)], se=se("don-1.mp3", 0, 0.5), intonation=0.7, pitch=-0.03),
    cut("W", "また\n私だけ…？", [L("sw_cry.png")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)],
        se=se("shock1.mp3", 0, 0.45), intonation=0.85),
    cut("N", "水族館の新人\n飼育員の私", [wide("sw_smile.png", y=900, w=600)], bg=PH, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "来月のショーの\nデビュー枠は", [PR("sz_show.png", w=720, enter="pop")], bg=PH, bgBlur=True, noChar=True, se=se("kira2.mp3", 0, 0.35)),
    cut("N", "同期の中で\n一人だけ", [wide("sw_smile.png", x=620, y=920, w=560)], bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.4)),
    cut("N", "なのに先輩は\n私をプールに", [wide("yaku_angry.png", x=760, y=900, w=540), wide("sw_surprise.png", x=280, y=960, w=480)],
        bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.4)),
    cut("N", "立たせて\nくれない", [L("sw_cry.png")], bg=PH, bgBlur=True, se=se("shock2.mp3", 0, 0.35)),
    cut("J", "同期は合図の練習\nあんたは魚を切れ", [L("yaku_angry.png")], bg=PH, bgBlur=True, intonation=0.85, speed=1.2),
    cut("W", "私だって\nイルカと組みたい", [L("sw_cry.png")], fx="gloom", marks=[mk("sweat", 860, 780, 120)], se=se("shock1.mp3", 0, 0.4)),
    cut("J", "いいから\n裏方だけして", [L("yaku_angry.png")], bg=PH, bgBlur=True, intonation=0.8),
    cut("N", "毎日バケツ洗いと\n餌の仕分けばかり", [PR("sz_bucket.png", w=560, y=860, enter="pop"), wide("sw_cry.png", x=860, y=1400, w=300)],
        bg=BK, bgBlur=True, noChar=True, se=se("shock2.mp3", 0, 0.4)),
    cut("N", "悔しさが溢れ\nついに叫んだ", [L("sw_angry.png")], fx="gloom", se=se("shock1.mp3", 0, 0.45)),
    cut("W", "もう無理です！\n辞めます！", [L("sw_angry.png", x=540, y=560, w=1450, anim="shake")], fx="shuchu",
        fxColor="#b3121b", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.05, speed=1.2, camera="shake"),
    cut("N", "バケツを置いて\n裏口へ向かった", [wide("sw_cry.png", x=760, y=960, w=480, enter="slideR")], bg=BK, bgBlur=True,
        se=se("shock2.mp3", 0, 0.5)),
    cut("N", "だが作業台の\n小皿に目が止まる", [PR("sz_sara.png", w=760, y=900, enter="fade")], bg=BK, bgBlur=True, noChar=True,
        marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("surprise1.mp3", 0.1, 0.5)),
    cut("N", "私がさばいた\n魚から外された", [PR("sz_sara.png", w=860, y=900)], bg=BK, bgBlur=True, noChar=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "細い硬い骨が\n何本も並んでいた", [PR("sz_sara.png", w=900, y=900), wide("sw_surprise.png", x=860, y=1400, w=300)],
        bg=BK, bgBlur=True, noChar=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("W", "えっ…！？\nこれ私の…？", [L("sw_surprise.png")], fx="shuchu", fxColor="#1b1b1b", flash=True,
        se=se("surprise1.mp3", 0, 0.55), intonation=1.3, hold=0.4),
    cut("J", "…見ちゃったか", [wide("yaku_cry.png", w=640, y=880, enter="slideR")], bg=BK, bgBlur=True, se=se("don-1.mp3", 0, 0.4), intonation=0.9),
    cut("N", "先輩の手は\n冷水で真っ赤だった", [L("yaku_cry.png")], bg=BK, bgBlur=True, se=se("shock2.mp3", 0, 0.35)),
    cut("J", "あんたの骨取り\nまだ甘いんだ", [L("yaku_cry.png")], bg=BK, bgBlur=True, intonation=1.05, speed=1.15),
    cut("J", "私ね 新人の頃\nそれを見落として", [L("yaku_cry.png")], bg="bg_city_rain.jpg", bgBlur=True, past=True, intonation=1.0, speed=1.15),
    cut("J", "イルカの喉を\n傷つけたの", [L("yaku_cry.png", anim="shake")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)],
        se=se("shock2.mp3", 0, 0.4), intonation=0.95, speed=1.1, hold=0.3),
    cut("J", "半年間 プールから\n外されたわ", [L("yaku_cry.png")], bg="bg_city_rain.jpg", bgBlur=True, past=True, intonation=1.0, speed=1.15),
    cut("J", "自信を奪いたく\nなかったの", [L("yaku_cry.png")], bg=BK, bgBlur=True, intonation=1.1, speed=1.15),
    cut("J", "毎日あんたの魚を\n手で確かめてた", [PR("sz_bucket.png", w=520, y=900), wide("yaku_cry.png", x=860, y=1400, w=320)],
        bg=BK, bgBlur=True, noChar=True, intonation=1.1, speed=1.15),
    cut("W", "軽率でした\nごめんなさい", [wide("sw_cry.png", w=560, y=940, anim="bow")], bg=BK,
        marks=[mk("sweat", 760, 960, 110)], intonation=0.9, speed=1.05, hold=0.3),
    cut("N", "その日から\n一匹ずつ確かめた", [wide("sw_smile.png", x=600, y=920, w=560)], bg=BK, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "そして\n選考テスト当日", [PR("sz_show.png", w=720)], bg=PH, bgBlur=True, noChar=True, se=se("don-1.mp3", 0, 0.45)),
    cut("N", "給餌の途中\n指先に硬い感触", [L("sw_surprise.png")], fx="shuchu", fxColor="#1b1b1b", flash=True,
        se=se("surprise1.mp3", 0, 0.5)),
    cut("W", "危ない…\n骨が残ってる！", [L("sw_surprise.png", anim="shake")], fx="burstRed", se=se("text-impact3.mp3", 0, 0.6),
        intonation=1.3, speed=1.2),
    cut("N", "とっさに取り除き\n無事に与え終えた", [PR("sz_iruka.png", w=860, y=900, enter="pop")], bg=PH, bgBlur=True, noChar=True,
        marks=[mk("sparkle", 860, 760, 120, at=0.2)], se=se("kira2.mp3", 0.05, 0.45)),
    cut("N", "その丁寧さが\n館長の目に留まった", [wide("sw_smile.png", y=920, w=600)], bg=PH, bgBlur=True, se=se("correct2.mp3", 0, 0.45)),
    cut("N", "ショーの担当に\n選ばれた", [wide("sw_laugh.png", y=920, w=600, anim="hop")], fx="burstYellow",
        marks=[mk("sparkle", 830, 940, 120, at=0.15)], se=se("correct2.mp3", 0, 0.5)),
    cut("N", "初舞台のあと\n涙ぐむ私に", [PR("sz_show.png", w=760)], bg=PH, bgBlur=True, noChar=True, se=se("heart2.mp3", 0.05, 0.4)),
    cut("J", "あんたは\n裏方だけして…", [L("yaku_smile.png")], bg=PH, bgBlur=True, intonation=1.0, hold=0.2),
    cut("W", "えっ\nまた…？", [L("sw_surprise.png")], fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.5), intonation=1.2),
    cut("J", "裏方だけの\n毎日は終わり", [L("yaku_laugh.png")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)],
        se=se("kira2.mp3", 0, 0.45), intonation=1.3, speed=1.0),
    cut("J", "次は私が\n裏方だけするよ", [L("yaku_laugh.png", anim="nod")], bg=PH, bgBlur=True, se=se("heart2.mp3", 0.05, 0.45),
        intonation=1.3, speed=1.0),
    cut("N", "いちばん命を\n守る先輩だった", two("sw_laugh.png", "yaku_laugh.png", at=0.15, enter="pop"), bg=PH,
        fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], speed=1.2),
]

BGM = lambda f, t, c, n: {"file": f, "title": t, "credit": c, "page": f"https://opentracks.com/bgm/detail/{n}", "opentracks": n}
ep = {
    "id": ID,
    "style": "chokotto",
    "fps": 60,
    "head": "one",
    "camera": "jiwatto",
    "seriesLabel": "感動の名セリフ集",
    "capStyle": "outline",
    "title": "新人飼育員の私だけ「あんたは裏方だけして」とプールに立たせない先輩→辞めると叫んだ日、作業台の小皿に...",
    "storyTitle": ["ちょこっと日和", "私だけ裏方"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "もち子さん"},
    "voiceNames": ["波音リツ"],
    "bgm": BGM("sharou_10do.mp3", "10℃", "しゃろう", 12420),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "sw", "type": "woman-20s", "others": ["yaku"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"char": "sw_angry.png", "text": "なんで\n私だけ！？", "cap": "pink", "bg": "red", "mark": "anger"},
    "description": "イルカと組むのが夢だった新人飼育員。ショーのデビュー枠は同期で一人だけなのに、先輩は私にだけ「あんたは裏方だけして」。毎日バケツ洗いと魚の仕分けばかり――。辞めると叫んだ日、作業台の小皿に並んでいたものとは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "水族館", "イルカ", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
