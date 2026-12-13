"""「店頭に立つな」（wagashi-chokotto-short）。Gemini 執筆（7.14）＋指摘 3 行。私＝居酒屋の店員(女性) iw_*（WhiteCUL 23）、女将＝おばさん ok_*（No.7 29）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "wagashi-chokotto-short"

KOTARO, SORIN = 23, 29  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "wg_bg.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "女将": "おかみ",
    "老舗": "しにせ",
    "和菓子屋": "わがしや",
    "店長候補": "てんちょうこうほ",
    "査定": "さてい",
    "箱折り": "はこおり",
    "常連客": "じょうれんきゃく",
    "菓子折": "かしおり",
    "罵声": "ばせい",
    "湿布": "しっぷ",
    "直伝": "じきでん",
    "毅然": "きぜん",
    "新店": "しんてん",
    "店頭": "てんとう",
    "私": "わたし",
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




BK = "wg_back.jpg"
TOWN = "bg_town_evening.jpg"
PR = lambda src, w=700, y=820, **kw: P(src, 540, y, w, keep=True, **kw)

slides = [
    cut("J", "あんたはもう\n店頭に立つな", two("iw_cry.png", "ok_angry.png", anim="none"), bg=PH,
        marks=[mk("sweat", 420, 960, 110)], se=se("don-1.mp3", 0, 0.5), intonation=0.7, pitch=-0.03),
    cut("W", "また\n私だけ…？", [L("iw_cry.png")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("shock1.mp3", 0, 0.45), intonation=0.85),
    cut("N", "私は老舗の\n和菓子屋の店員", [wide("iw_smile.png", y=900, w=600)], bg=PH, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "新店の店長候補\n査定の時期だ", [PR("wg_kashi.png", w=640, enter="pop"), wide("iw_smile.png", x=860, y=1400, w=300)], bg=PH, bgBlur=True, noChar=True, se=se("kira2.mp3", 0, 0.35)),
    cut("N", "接客の評価が\nどうしても要る", [wide("iw_smile.png", x=620, y=920, w=560)], bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.4)),
    cut("J", "箱折りだけ\nやってなさい", [L("ok_angry.png")], bg=PH, bgBlur=True, intonation=0.85),
    cut("W", "接客させて\nください！", [L("iw_angry.png")], bg=PH, bgBlur=True, intonation=1.2),
    cut("J", "いいから\n裏へ下がりなさい", [L("ok_angry.png")], bg=PH, bgBlur=True, marks=[mk("anger", 860, 820, 120)], intonation=0.85),
    cut("N", "連日 私だけ\n裏方ばかり", [PR("wg_box.png", w=660), wide("iw_cry.png", x=860, y=1400, w=300)], bg=BK, bgBlur=True, noChar=True, se=se("shock2.mp3", 0, 0.35)),
    cut("N", "常連さんが来ても\n呼ばれない", [wide("iw_cry.png", x=600, y=920, w=560)], bg=BK, bgBlur=True, se=se("don-1.mp3", 0, 0.4)),
    cut("W", "私に辞めろって\nことですか！", [L("iw_angry.png", anim="shake")], fx="burstRed", marks=[mk("anger", 880, 760, 150)],
        se=se("tsukkomi-1.mp3", 0, 0.6), intonation=1.3, speed=1.2),
    cut("J", "今は黙って\n裏にいなさい", [L("ok_angry.png")], bg=PH, bgBlur=True, intonation=0.8),
    cut("W", "もう我慢\nできません！", [L("iw_angry.png", x=540, y=560, w=1450, anim="shake")], fx="shuchu",
        fxColor="#b3121b", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.05, speed=1.2, camera="shake"),
    cut("N", "エプロンを置き\n店を飛び出した", [wide("iw_cry.png", x=760, y=960, w=480, enter="slideR")], bg=TOWN, bgBlur=True, se=se("shock2.mp3", 0, 0.5)),
    cut("N", "商店街を歩き\nふと振り返る", [wide("iw_cry.png", x=700, y=960, w=480)], bg=TOWN, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "ガラス越しに\n怒鳴る男がいた", [L("iw_cry.png")], fx="shuchu", fxColor="#1b1b1b", flash=True, marks=[mk("exclaim", 860, 780, 140, at=0.2)], se=se("surprise1.mp3", 0.1, 0.5)),
    cut("N", "女将が深々と\n頭を下げている", [wide("ok_cry.png", w=620, y=900, anim="bow")], bg=PH, bgBlur=True, se=se("shock2.mp3", 0, 0.45)),
    cut("N", "床には割れた\n菓子折", [PR("wg_box_broken.png", w=760, enter="drop")], bg=PH, bgBlur=True, noChar=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("N", "男が去ったあと\n店へ戻った", [wide("iw_cry.png", x=720, y=940, w=520, enter="slideL")], bg=PH, se=se("papa1.mp3", 0, 0.4)),
    cut("W", "女将さん\nあれは一体…？", two("iw_cry.png", "ok_cry.png"), bg=PH, intonation=1.1),
    cut("J", "あんたを名指しする\n悪質な客よ", [L("ok_cry.png")], bg=PH, bgBlur=True, intonation=1.05, speed=1.15),
    cut("J", "警察が動くまで\n隠したのよ", [L("ok_cry.png")], bg=PH, bgBlur=True, intonation=1.05, speed=1.15),
    cut("W", "私を守るため\nだったんですか", [L("iw_cry.png")], fx="gloom", flash=True, intonation=1.0, hold=0.3),
    cut("J", "昔 私も同じような\n客に壊されてね", [L("ok_cry.png")], bg="bg_city_rain.jpg", bgBlur=True, past=True, intonation=1.0, speed=1.15),
    cut("J", "店を辞めかけた\nことがあるの", [L("ok_cry.png", anim="shake")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("shock2.mp3", 0, 0.4),
        intonation=0.95, speed=1.1, hold=0.3),
    cut("N", "女将は一人で\n罵声を浴び続け", [wide("ok_cry.png", w=620, y=900)], bg=PH, bgBlur=True, se=se("shock2.mp3", 0, 0.35)),
    cut("N", "手首の湿布を\n巻き直していた", [PR("wg_shippu.png", w=700, enter="pop"), wide("ok_cry.png", x=860, y=1400, w=320)], bg=PH, bgBlur=True, noChar=True,
        marks=[mk("sparkle", 860, 760, 120, at=0.2)], se=se("kira2.mp3", 0.05, 0.45)),
    cut("J", "あんたには\n傷ついてほしくない", [L("ok_smile.png", anim="nod")], bg=PH, bgBlur=True, intonation=1.15, speed=1.1),
    cut("W", "私 何も\n見えてなかった", [L("iw_cry.png")], fx="gloom", intonation=1.0),
    cut("W", "ひどい言葉を\nぶつけました", [wide("iw_cry.png", w=560, y=940, anim="bow")], bg=PH, marks=[mk("sweat", 760, 960, 110)], intonation=0.9, hold=0.2),
    cut("J", "いいのよ\n戻ってくれて", [L("ok_smile.png")], bg=PH, bgBlur=True, intonation=1.15, speed=1.1),
    cut("N", "翌日 また\nあの男が来た", [L("iw_cry.png")], fx="shuchu", fxColor="#1b1b1b", se=se("don-1.mp3", 0, 0.5)),
    cut("N", "女将が一人で\n追い詰められる", [wide("ok_cry.png", w=600, y=900)], bg=PH, bgBlur=True, fx="gloom", se=se("shock1.mp3", 0, 0.45)),
    cut("W", "これ以上は\n警察を呼びます", [L("iw_angry.png", anim="shake")], fx="burstRed", se=se("text-impact3.mp3", 0, 0.6), intonation=1.2, speed=1.1),
    cut("N", "女将直伝の礼で\n毅然と言い切った", [wide("iw_smile.png", y=920, w=600)], bg=PH, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "男は舌打ちして\n逃げていった", [PR("wg_kashi.png", w=640)], bg=PH, bgBlur=True, noChar=True, marks=[mk("sparkle", 860, 760, 120, at=0.2)], se=se("kira2.mp3", 0.05, 0.45)),
    cut("N", "その対応が\n店主たちに届き", [wide("iw_laugh.png", y=920, w=600, anim="hop")], bg=TOWN, bgBlur=True, se=se("correct2.mp3", 0, 0.45)),
    cut("N", "新店の店長に\n決まった", [wide("iw_laugh.png", y=920, w=600)], fx="burstYellow", marks=[mk("sparkle", 830, 940, 120, at=0.15)], se=se("correct2.mp3", 0, 0.5)),
    cut("J", "あんたはもう\n店頭に立つな…", [L("ok_smile.png")], bg=PH, bgBlur=True, intonation=1.0, hold=0.2),
    cut("W", "えっ\nまた…？", [L("iw_cry.png")], fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.5), intonation=1.2),
    cut("J", "新店の店頭に\n立つのよ", [L("ok_laugh.png")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)],
        se=se("kira2.mp3", 0, 0.45), intonation=1.3, speed=1.0),
    cut("N", "いちばん強い\n盾だった", two("iw_laugh.png", "ok_laugh.png", at=0.15, enter="pop"), bg=PH,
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
    "title": "店長候補の私だけ「もう店頭に立つな」と裏へ下げる女将→辞めて飛び出した商店街で振り返ると...",
    "storyTitle": ["ちょこっと日和", "店頭に立つな"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "WhiteCUL"},
    "voiceNames": ["No.7"],
    "bgm": BGM("hoshi_hasen.mp3", "星の破線", "稿屋 隆", 119),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "iw", "type": "woman-30s", "others": ["ok"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"char": "iw_angry.png", "text": "なんで\n私だけ！？", "cap": "pink", "bg": "red", "mark": "anger"},
    "description": "老舗の和菓子屋で働く私。新店の店長候補の査定が迫っているのに、女将は私にだけ「もう店頭に立つな」。常連さんが来ても呼ばれず、箱折りばかり――。辞めて飛び出した商店街で、ふと振り返ると。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "和菓子屋", "女将", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
