"""「お土産は二度と買うな」（akikan-chokotto-short）。Gemini 執筆（8.29）＋微調整 2 行。私＝business_woman1_*（冥鳴ひまり 14）、義母＝おばあさん gb_*（小夜 46）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "akikan-chokotto-short"

KOTARO, SORIN = 14, 46  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "bg_living.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "義母": "ぎぼ",
    "義姉": "ぎし",
    "義実家": "ぎじっか",
    "お義母さん": "おかあさん",
    "2年目": "にねんめ",
    "30代": "さんじゅうだい",
    "デパ地下": "デパちか",
    "手土産": "てみやげ",
    "裁縫箱": "さいほうばこ",
    "巾着": "きんちゃく",
    "手ぶら": "てぶら",
    "帰省": "きせい",
    "嫁ぎ先": "とつぎさき",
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




HOME = "bg_jutaku_yoru.jpg"
KIT = "bg_kitchen.jpg"
PR = lambda src, w=700, y=820, **kw: P(src, 540, y, w, keep=True, **kw)
S_, A_, C_, LA_ = "business_woman1_1_smile.png", "business_woman1_2_angry.png", "business_woman1_3_cry.png", "business_woman1_4_laugh.png"

slides = [
    cut("J", "お土産は\n二度と買うな", two(C_, "gb_angry.png", anim="none"), bg=HOME,
        marks=[mk("sweat", 420, 960, 110)], se=se("don-1.mp3", 0, 0.5), intonation=0.7, pitch=-0.03),
    cut("W", "また\n私だけ…？", [L(C_)], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("shock1.mp3", 0, 0.45), intonation=0.85),
    cut("N", "結婚2年目の\n30代の私", [wide(S_, y=900, w=600)], bg=PH, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "義母と仲良くなり\n正月を迎えたい", [wide(S_, x=620, y=920, w=560)], bg=PH, bgBlur=True, se=se("kira2.mp3", 0, 0.35)),
    cut("N", "毎回デパ地下で\n高い菓子を選ぶ", [PR("ak_bag.png", w=560, enter="pop"), wide(S_, x=860, y=1400, w=300)], bg=PH, bgBlur=True, noChar=True, se=se("don-1.mp3", 0, 0.4)),
    cut("N", "なのに毎回\n受け取ってもらえず", [wide("gb_angry.png", x=760, y=900, w=520), wide(C_, x=280, y=960, w=480)], bg=HOME, bgBlur=True, se=se("shock2.mp3", 0, 0.4)),
    cut("W", "有名な店の\n焼き菓子なんです", [PR("ak_kan.png", w=640), wide(C_, x=860, y=1400, w=300)], bg=HOME, bgBlur=True, noChar=True, intonation=1.0),
    cut("J", "高い物はいらない\n持って帰って", [L("gb_angry.png")], bg=HOME, bgBlur=True, marks=[mk("anger", 860, 820, 120)], intonation=0.85),
    cut("N", "義姉のお土産は\n受け取るのに", [wide("gb_smile.png", x=760, y=900, w=520), wide(C_, x=280, y=960, w=480)], bg=HOME, bgBlur=True, se=se("don-1.mp3", 0, 0.4)),
    cut("W", "私が選んだ物が\n嫌なんですか！", [L(A_, anim="shake")], fx="burstRed", marks=[mk("anger", 880, 760, 150)],
        se=se("text-impact3.mp3", 0, 0.65), intonation=1.45, pitch=0.04, speed=1.2),
    cut("J", "……もう\n買ってこないで", [L("gb_angry.png")], fx="gloom", se=se("shock2.mp3", 0, 0.4), intonation=0.8, hold=0.2),
    cut("N", "涙をこらえて\n義実家を飛び出した", [L(C_, x=540, y=560, w=1450, anim="shake")], fx="shuchu", fxColor="#1b1b1b", se=se("shock1.mp3", 0, 0.5), camera="shake"),
    cut("N", "帰宅後 夫に\n愚痴をこぼした", [wide(C_, x=600, y=920, w=560)], bg=PH, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "すると夫が\n一枚の写真を見せた", [PR("ak_phone.png", w=560, y=760, enter="pop")], bg=PH, bgBlur=True, noChar=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "義母の部屋の\n古びた裁縫箱", [PR("ak_phone.png", w=620, y=760)], bg=PH, bgBlur=True, noChar=True, marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("surprise1.mp3", 0.1, 0.5)),
    cut("N", "結婚当初に私が\n贈った菓子の缶だ", [PR("ak_saiho.png", w=760, enter="drop")], bg=PH, bgBlur=True, noChar=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("W", "これ 私の\nお土産の缶…？", [L(C_)], fx="shuchu", fxColor="#1b1b1b", flash=True, se=se("surprise1.mp3", 0, 0.55), intonation=1.3, hold=0.3),
    cut("N", "母さんは昔\n苦労したんだと夫", [wide(S_, x=600, y=920, w=560)], bg=PH, bgBlur=True, se=se("shock2.mp3", 0, 0.35)),
    cut("N", "翌日 一人で\n義実家を訪ねた", [wide(C_, x=720, y=940, w=520, enter="slideL")], bg=HOME, se=se("papa1.mp3", 0, 0.4)),
    cut("W", "お義母さん\nあの缶のこと…", two(C_, "gb_cry.png"), bg=KIT, intonation=1.1),
    cut("J", "……見られたのね", [wide("gb_cry.png", w=640, y=880)], bg=KIT, bgBlur=True, se=se("don-1.mp3", 0, 0.4), intonation=0.9),
    cut("J", "昔 私も嫁ぎ先の\n手土産で泣いたの", [L("gb_cry.png")], bg="bg_city_rain.jpg", bgBlur=True, past=True, intonation=1.0, speed=1.15),
    cut("J", "高い物を選び続け\n家計が苦しかった", [L("gb_cry.png", anim="shake")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("shock2.mp3", 0, 0.4),
        intonation=0.95, speed=1.1, hold=0.3),
    cut("J", "義姉は地元だから\n安い野菜だけなの", [L("gb_smile.png")], bg=KIT, bgBlur=True, intonation=1.05, speed=1.15),
    cut("J", "あなたには無理を\nさせたくなくて", [L("gb_cry.png", anim="nod")], bg=KIT, bgBlur=True, intonation=1.1, speed=1.15),
    cut("W", "お義母さんの\n気持ちも知らず", [L(C_)], fx="gloom", flash=True, intonation=1.0, hold=0.2),
    cut("W", "勝手な誤解を\nしてました", [wide(C_, w=560, y=940, anim="bow")], bg=KIT, marks=[mk("sweat", 760, 960, 110)], intonation=0.9, hold=0.2),
    cut("N", "そして迎えた\n正月の帰省の日", [wide(S_, y=920, w=600)], bg=HOME, bgBlur=True, se=se("don-1.mp3", 0, 0.45)),
    cut("N", "勇気を出して\n手ぶらで向かった", [wide(S_, x=600, y=920, w=560)], bg=HOME, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "親戚も集まる日\n玄関で足がすくむ", [L(C_)], fx="gloom", marks=[mk("sweat", 860, 780, 120)], se=se("shock1.mp3", 0, 0.4)),
    cut("W", "やっぱり手ぶらは\n失礼だったかも…", [L(C_)], bg=HOME, bgBlur=True, intonation=0.9),
    cut("N", "引き返そうとした\nその時", [wide(C_, x=760, y=960, w=480, enter="slideR")], bg=HOME, bgBlur=True, se=se("don-1.mp3", 0, 0.45)),
    cut("N", "玄関が開き\n義母が駆け出てきた", [wide("gb_laugh.png", w=640, y=880, enter="pop")], bg=HOME, bgBlur=True, flash=True, se=se("surprise1.mp3", 0, 0.5)),
    cut("J", "よく来たわね！\n待ってたのよ", [L("gb_laugh.png", anim="hop")], fx="burstYellow", se=se("kira2.mp3", 0, 0.45), intonation=1.3),
    cut("J", "手ぶらが一番\nうれしいのよ", [L("gb_smile.png", anim="nod")], bg=PH, bgBlur=True, intonation=1.2, speed=1.1),
    cut("N", "そしてあの缶を\n開けてくれた", [PR("ak_kan.png", w=640, enter="pop")], bg=PH, bgBlur=True, noChar=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "中には私への\n手作りの巾着", [PR("ak_kinchaku.png", w=600, enter="drop")], bg=PH, bgBlur=True, noChar=True, fx="sparkle",
        marks=[mk("heart", 860, 760, 130, at=0.15)], se=se("heart2.mp3", 0.05, 0.45)),
    cut("W", "お義母さん…！\nうれしいです", [L(LA_)], fx="burstYellow", marks=[mk("sparkle", 830, 760, 120, at=0.15)], se=se("correct2.mp3", 0, 0.45), intonation=1.3),
    cut("N", "張り詰めていた\n肩の力が抜けた", [wide(LA_, y=920, w=600)], bg=PH, bgBlur=True, se=se("heart2.mp3", 0.05, 0.4)),
    cut("J", "さあ上がって\nゆっくりしてね", [L("gb_smile.png")], bg=PH, bgBlur=True, intonation=1.15, speed=1.1),
    cut("J", "お土産は\n顔だけでいい", [L("gb_laugh.png", anim="nod")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)],
        se=se("kira2.mp3", 0, 0.45), intonation=1.3, speed=1.0),
    cut("N", "いちばん気楽な\n実家になった", two(LA_, "gb_laugh.png", at=0.15, enter="pop"), bg=PH,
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
    "title": "嫁の私のお土産だけ「二度と買うな」と突き返す義母→泣いて帰った夜、夫が見せた一枚の写真...",
    "storyTitle": ["ちょこっと日和", "お土産は買うな"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "冥鳴ひまり"},
    "voiceNames": ["小夜/SAYO"],
    "bgm": BGM("shumatsu_kyoto.mp3", "週末京都現実逃避", "しゃろう", 10943),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "business_woman1", "type": "woman-30s", "others": ["gb"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"char": "business_woman1_2_angry.png", "text": "なんで\n私だけ！？", "cap": "pink", "bg": "red", "mark": "anger"},
    "description": "結婚2年目。義母と仲良くなりたくて、毎回デパ地下で高いお菓子を選ぶ私。なのに義母は私のお土産だけ「二度と買うな」と突き返す。義姉のお土産は受け取るのに――。泣いて帰った夜、夫が見せた一枚の写真とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "義母", "嫁姑", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
