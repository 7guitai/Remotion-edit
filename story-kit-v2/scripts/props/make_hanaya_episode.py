"""「その花束は客に売るな」（hanaya-chokotto-short）。Gemini 執筆（7.29）＋指摘 3 行。僕＝居酒屋の店員(男性) hn_*（白上虎太郎 12）、店長＝おじさん ow_*（青山龍星 13）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "hanaya-chokotto-short"

KOTARO, SORIN = 12, 13  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "hn_bg.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "水揚げ": "みずあげ",
    "式典": "しきてん",
    "装花": "そうか",
    "来月": "らいげつ",
    "自腹": "じばら",
    "大口": "おおぐち",
    "新人作": "しんじんさく",
    "売約済み": "ばいやくずみ",
    "見習い": "みならい",
    "僕": "ぼく",
}


def L(src, x=540, y=640, w=1000, **kw):
    return {"src": src, "x": x, "y": y, "w": w, **kw}


def P(src, x, y, w, **kw):
    return {"src": src, "x": x, "y": y, "w": w, "outline": False, **kw}


def wide(src, x=540, y=900, w=640, **kw):  # 引き（jiwatto で大きくしない）
    return L(src, x=x, y=y, w=w, keep=True, **kw)


def two(b, j, **kw):  # 左に俺、右にリーダー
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




CAFE = "bg_cafe_v.jpg"
PR = lambda src, w=700, y=820, **kw: P(src, 540, y, w, keep=True, **kw)
BQ = "hn_bouquet.png"

slides = [
    cut("J", "その花束は\n客に売るな", two("hn_cry.png", "ow_angry.png", anim="none"), bg=PH,
        marks=[mk("sweat", 420, 960, 110)], se=se("don-1.mp3", 0, 0.5), intonation=0.7, pitch=-0.03),
    cut("W", "また\n僕だけ…？", [L("hn_cry.png")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("shock1.mp3", 0, 0.45), intonation=0.85),
    cut("N", "僕は花屋の\n見習いスタッフ", [wide("hn_smile.png", y=900, w=600)], bg=PH, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "独立を目指して\n修行中だ", [PR(BQ, enter="pop"), wide("hn_smile.png", x=860, y=1400, w=300)], bg=PH, bgBlur=True, noChar=True, se=se("kira2.mp3", 0, 0.35)),
    cut("N", "来月の式典装花を\n任されたい", [wide("hn_smile.png", x=620, y=920, w=560)], bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.4)),
    cut("J", "値札は貼るな\n奥へ下げろ", [L("ow_angry.png")], bg=PH, bgBlur=True, intonation=0.85),
    cut("W", "早朝から組んだ\n自信作なのに", [PR(BQ, w=640), wide("hn_cry.png", x=860, y=1400, w=300)], bg=PH, bgBlur=True, noChar=True, intonation=0.9),
    cut("J", "ダメなものは\nダメなんだ", [L("ow_angry.png")], bg=PH, bgBlur=True, marks=[mk("anger", 860, 820, 120)], intonation=0.85),
    cut("N", "毎日 僕の花束は\n店頭に出ない", [wide("hn_cry.png", x=600, y=920, w=560)], bg=PH, bgBlur=True, se=se("shock2.mp3", 0, 0.35)),
    cut("N", "同期の作品は\nすぐ売れるのに", [wide("hn_cry.png", x=280, y=960, w=480), wide("ow_smile.png", x=760, y=900, w=520)], bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.4)),
    cut("W", "僕のセンスが\n嫌いなんですか", [L("hn_angry.png", anim="shake")], fx="burstRed", marks=[mk("anger", 880, 760, 150)],
        se=se("tsukkomi-1.mp3", 0, 0.6), intonation=1.3, speed=1.2),
    cut("J", "今は売れない\n下げろ", [L("ow_angry.png")], bg=PH, bgBlur=True, intonation=0.8),
    cut("W", "もう\n辞めます！", [L("hn_angry.png", x=540, y=560, w=1450, anim="shake")], fx="shuchu",
        fxColor="#b3121b", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.05, speed=1.2, camera="shake"),
    cut("N", "エプロンを脱ぎ\n店を飛び出した", [wide("hn_cry.png", x=760, y=960, w=480, enter="slideR")], bg="bg_town_evening.jpg", bgBlur=True, se=se("shock2.mp3", 0, 0.5)),
    cut("N", "駅前のカフェの\n前を通りかかる", [wide("hn_cry.png", x=700, y=960, w=480)], bg=CAFE, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "入口の花束に\n目を奪われた", [PR(BQ, enter="fade")], bg=CAFE, bgBlur=True, noChar=True, marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("surprise1.mp3", 0.1, 0.5)),
    cut("W", "これ…今朝僕が\n組んだ花束？", [L("hn_cry.png")], fx="shuchu", fxColor="#1b1b1b", flash=True, se=se("surprise1.mp3", 0, 0.55), intonation=1.3, hold=0.3),
    cut("N", "茎の切り口が\n整え直され", [PR(BQ, w=760)], bg=CAFE, bgBlur=True, noChar=True, marks=[mk("sparkle", 860, 760, 120, at=0.2)], se=se("kira2.mp3", 0.05, 0.45)),
    cut("N", "「新人作」の\n札が添えてある", [PR(BQ, w=600, y=760), P("hn_fuda.png", 540, 1300, 520, keep=True, enter="drop")], bg=CAFE, bgBlur=True, noChar=True,
        flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("N", "慌てて花屋へ\n引き返した", [wide("hn_cry.png", x=720, y=940, w=520, enter="slideL")], bg=PH, se=se("papa1.mp3", 0, 0.4)),
    cut("W", "カフェの花束\nなぜあそこに", two("hn_cry.png", "ow_cry.png"), bg=PH, intonation=1.1),
    cut("J", "お前の花束は\n水揚げが甘い", [L("ow_cry.png")], bg=PH, bgBlur=True, intonation=1.05, speed=1.15),
    cut("J", "半日でしおれる\n売れば苦情だ", [PR("hn_bouquet_w.png", w=640), wide("ow_cry.png", x=860, y=1400, w=320)], bg=PH, bgBlur=True, noChar=True,
        intonation=1.05, speed=1.15),
    cut("W", "だから奥へ\n下げてたんですか", [L("hn_cry.png")], fx="gloom", intonation=1.0),
    cut("J", "昔 式典で\n花を枯らしてな", [L("ow_cry.png")], bg="bg_city_rain.jpg", bgBlur=True, past=True, intonation=1.0, speed=1.15),
    cut("J", "店を潰しかけた\nことがあるんだ", [L("ow_cry.png", anim="shake")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("shock2.mp3", 0, 0.4),
        intonation=0.95, speed=1.1, hold=0.3),
    cut("N", "オーナーは毎日\n自腹を切り", [wide("ow_cry.png", w=620, y=900)], bg=PH, bgBlur=True, se=se("shock2.mp3", 0, 0.35)),
    cut("N", "水揚げを直して\n近所に配ってた", [PR(BQ, w=700), wide("ow_smile.png", x=860, y=1400, w=320)], bg=CAFE, bgBlur=True, noChar=True, se=se("kira2.mp3", 0, 0.4)),
    cut("J", "お前のデザインを\n広めたくてな", [L("ow_smile.png", anim="nod")], bg=PH, bgBlur=True, intonation=1.15, speed=1.1),
    cut("W", "浅はかでした\nすみません", [wide("hn_cry.png", w=560, y=940, anim="bow")], bg=PH, marks=[mk("sweat", 760, 960, 110)], intonation=0.9, hold=0.2),
    cut("W", "基本からもう一度\n教えてください", [L("hn_smile.png")], bg=PH, bgBlur=True, intonation=1.0),
    cut("J", "よし ハサミを\n持ち直せ", [L("ow_laugh.png")], bg=PH, bgBlur=True, intonation=1.2, speed=1.1),
    cut("N", "数日後 カフェの\n客が来店した", [wide("hn_smile.png", x=600, y=920, w=560)], bg=PH, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "あの新人の花を\nと大口の注文", [PR(BQ, enter="pop")], bg=PH, bgBlur=True, noChar=True, marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("surprise1.mp3", 0.1, 0.5)),
    cut("N", "納品は夕方\n時間がない", [L("hn_cry.png")], fx="shuchu", fxColor="#1b1b1b", se=se("shock1.mp3", 0, 0.45)),
    cut("W", "今度こそ完璧に\n水揚げする！", [L("hn_angry.png", anim="shake")], fx="burstRed", se=se("text-impact3.mp3", 0, 0.6), intonation=1.3, speed=1.2),
    cut("N", "教わった手順で\n一輪ずつ仕上げた", [PR(BQ, w=760)], bg=PH, bgBlur=True, noChar=True, marks=[mk("sparkle", 860, 760, 120, at=0.2)], se=se("kira2.mp3", 0.05, 0.45)),
    cut("N", "客は涙ぐむほど\n喜んでくれた", [wide("hn_laugh.png", y=920, w=600, anim="hop")], bg=PH, bgBlur=True, se=se("heart2.mp3", 0.05, 0.45)),
    cut("N", "式典の装花も\n任された", [wide("hn_laugh.png", y=920, w=600)], fx="burstYellow", marks=[mk("sparkle", 830, 940, 120, at=0.15)], se=se("correct2.mp3", 0, 0.5)),
    cut("J", "その花束は\n客に売るな…", [L("ow_smile.png")], bg=PH, bgBlur=True, intonation=1.0, hold=0.2),
    cut("W", "えっ\nまた…？", [L("hn_cry.png")], fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.5), intonation=1.2),
    cut("J", "もう予約で\n売約済みだ", [PR(BQ, w=600, y=760), P("hn_baiyaku.png", 540, 1300, 520, keep=True, enter="pop")], bg=PH, bgBlur=True, noChar=True,
        marks=[mk("heart", 860, 820, 130, at=0.15)], se=se("kira2.mp3", 0, 0.45), intonation=1.3, speed=1.0),
    cut("N", "いちばん温かい\n花束だった", two("hn_laugh.png", "ow_laugh.png", at=0.15, enter="pop"), bg=PH,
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
    "title": "見習いの僕の花束だけ「客に売るな」と奥へ下げる店長→辞めて飛び出した帰り道、駅前のカフェで見たもの...",
    "storyTitle": ["ちょこっと日和", "僕の花束だけ売るな"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "白上虎太郎"},
    "voiceNames": ["青山龍星"],
    "bgm": BGM("sharou_223am.mp3", "2:23 AM", "しゃろう", 13494),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "hn", "type": "man-20s", "others": ["ow"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"char": "hn_angry.png", "text": "なんで\n僕だけ！？", "cap": "pink", "bg": "red", "mark": "anger"},
    "description": "独立を目指して花屋で修行中の僕。早朝から組んだ自信作なのに、店長は僕の花束だけ「客に売るな」と奥へ下げてしまう。同期の作品はすぐ売れるのに――。辞めて飛び出した帰り道、駅前のカフェの入口で見たものとは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "花屋", "師匠", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
