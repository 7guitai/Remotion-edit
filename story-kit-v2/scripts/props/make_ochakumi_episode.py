"""「お茶汲みはあなただけよ」（ochakumi-chokotto-short）。Gemini 執筆（7.71）＋指摘 3 行。私＝女性オペレーター of_*（雨晴はう 10）、支店長＝businesswoman1_*（四国めたん 2）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "ochakumi-chokotto-short"

KOTARO, SORIN = 10, 2  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "bk_bg.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "40代": "よんじゅうだい",
    "地方銀行": "ちほうぎんこう",
    "正社員": "せいしゃいん",
    "応接室": "おうせつしつ",
    "融資": "ゆうし",
    "支店長": "してんちょう",
    "支店": "してん",
    "本部": "ほんぶ",
    "法人営業部": "ほうじんえいぎょうぶ",
    "大口": "おおぐち",
    "10年": "じゅうねん",
    "緑茶": "りょくちゃ",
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




OS = "bk_osetsu.jpg"
PR = lambda src, w=700, y=820, **kw: P(src, 540, y, w, keep=True, **kw)
J_ = "businesswoman1_"

slides = [
    cut("J", "お茶汲みは\nあなただけよ", two("of_cry.png", J_+"angry.png", anim="none"), bg=PH,
        marks=[mk("sweat", 420, 960, 110)], se=se("don-1.mp3", 0, 0.5), intonation=0.7, pitch=-0.03),
    cut("W", "また\n私だけ…？", [L("of_cry.png")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("shock1.mp3", 0, 0.45), intonation=0.85),
    cut("N", "地方銀行で働く\n40代のパート", [wide("of_smile.png", y=900, w=600)], bg=PH, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "来月の正社員試験が\n人生の賭けだった", [wide("of_smile.png", x=620, y=920, w=560)], bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.4)),
    cut("N", "後輩は窓口で\n融資を学んでいる", [wide(J_+"smile.png", x=760, y=900, w=520), wide("of_cry.png", x=280, y=960, w=480)], bg=PH, bgBlur=True, se=se("shock2.mp3", 0, 0.35)),
    cut("N", "私だけ毎日\n応接室のお茶汲み", [PR("bk_cha.png", w=640, enter="pop"), wide("of_cry.png", x=860, y=1400, w=300)], bg=OS, bgBlur=True, noChar=True, se=se("don-1.mp3", 0, 0.4)),
    cut("W", "私にも融資の\n勉強をさせて！", [L("of_angry.png")], bg=PH, bgBlur=True, intonation=1.2),
    cut("J", "いいから早く\nお茶を運んで", [L(J_+"angry.png")], bg=PH, bgBlur=True, marks=[mk("anger", 860, 820, 120)], intonation=0.85),
    cut("N", "今日も大事なお客の\n応接室へ", [PR("bk_cha.png", w=600), wide("of_cry.png", x=860, y=1400, w=300)], bg=OS, bgBlur=True, noChar=True, se=se("shock2.mp3", 0, 0.35)),
    cut("W", "便利な雑用扱い\nですか！", [L("of_angry.png", anim="shake")], fx="burstRed", marks=[mk("anger", 880, 760, 150)],
        se=se("text-impact3.mp3", 0, 0.65), intonation=1.45, pitch=0.04, speed=1.2),
    cut("J", "……今日は\n帰っていいわ", [L(J_+"angry.png")], fx="gloom", se=se("shock2.mp3", 0, 0.4), intonation=0.8, hold=0.2),
    cut("N", "悔しくて\n支店を飛び出した", [L("of_cry.png", x=540, y=560, w=1450, anim="shake")], fx="shuchu", fxColor="#1b1b1b", se=se("shock1.mp3", 0, 0.5), camera="shake"),
    cut("N", "翌朝 ポストに\n封筒が届いた", [PR("bk_tsuchi.png", w=560, enter="drop")], bg="bg_jutaku_yoru.jpg", bgBlur=True, noChar=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "銀行本部からの\n正式な通知", [PR("bk_tsuchi.png", w=680)], bg="bg_living.jpg", bgBlur=True, noChar=True, se=se("don-1.mp3", 0, 0.4)),
    cut("N", "開くとそこには\n特別推薦の通知", [PR("bk_tsuchi.png", w=820)], bg="bg_living.jpg", bgBlur=True, noChar=True, flash=True,
        marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("text-impact3.mp3", 0, 0.6)),
    cut("N", "推薦先はなんと\n法人営業部", [PR("bk_tsuchi.png", w=880)], bg="bg_living.jpg", bgBlur=True, noChar=True, marks=[mk("sparkle", 880, 760, 130, at=0.2)], se=se("kira2.mp3", 0.05, 0.5)),
    cut("W", "え…どうして\n私が？", [L("of_cry.png")], fx="shuchu", fxColor="#1b1b1b", flash=True, se=se("surprise1.mp3", 0, 0.55), intonation=1.3, hold=0.3),
    cut("N", "封筒を握り\n支店へ走った", [wide("of_cry.png", x=720, y=940, w=520, enter="slideL")], bg=PH, se=se("papa1.mp3", 0, 0.4)),
    cut("W", "支店長 これ\n間違いですよね", two("of_cry.png", J_+"smile.png"), bg=PH, intonation=1.1),
    cut("J", "昔 私も女だからと\n営業を外された", [L(J_+"cry.png")], bg="bg_city_rain.jpg", bgBlur=True, past=True, intonation=1.0, speed=1.15),
    cut("J", "悔しくて10年\nお茶汲みをしたわ", [L(J_+"cry.png", anim="shake")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("shock2.mp3", 0, 0.4),
        intonation=0.95, speed=1.1, hold=0.3),
    cut("J", "でもそれで社長の\n顔を全部覚えたの", [L(J_+"smile.png")], bg=OS, bgBlur=True, intonation=1.1, speed=1.15),
    cut("J", "あなたを一番の\n近道に乗せたのよ", [L(J_+"smile.png", anim="nod")], bg=PH, bgBlur=True, intonation=1.15, speed=1.1),
    cut("J", "融資の勉強より\n大事な武器よ", [PR("bk_cha.png", w=600), wide(J_+"smile.png", x=860, y=1400, w=320)], bg=OS, bgBlur=True, noChar=True, intonation=1.15, speed=1.1),
    cut("W", "決めつけて\nごめんなさい", [wide("of_cry.png", w=560, y=940, anim="bow")], bg=PH, marks=[mk("sweat", 760, 960, 110)], intonation=0.9, hold=0.2),
    cut("W", "ずっと守られて\nいたんですね", [L("of_cry.png")], fx="gloom", flash=True, intonation=1.0, hold=0.2),
    cut("N", "その時 気難しい\n大口の社長が来店", [L("of_cry.png")], fx="shuchu", fxColor="#1b1b1b", se=se("don-1.mp3", 0, 0.5)),
    cut("N", "解約をにおわせ\n応接室が凍る", [PR("bk_cha.png", w=560)], bg=OS, bgBlur=True, noChar=True, fx="gloom", se=se("shock1.mp3", 0, 0.45)),
    cut("J", "まずい…私は\n別件で動けない", [L(J_+"cry.png")], bg=PH, bgBlur=True, marks=[mk("sweat", 860, 820, 120)], intonation=1.1, speed=1.2),
    cut("W", "私に お茶を\n運ばせてください", [L("of_angry.png")], bg=PH, bgBlur=True, intonation=1.2),
    cut("N", "社長好みの\nぬるめの緑茶を", [PR("bk_cha.png", w=700, enter="pop")], bg=OS, bgBlur=True, noChar=True, se=se("papa1.mp3", 0, 0.4)),
    cut("W", "お疲れですか？\n今日はぬるめに", [L("of_smile.png", anim="nod")], bg=OS, bgBlur=True, intonation=1.15),
    cut("N", "社長の険しい顔が\nふっと緩んだ", [wide("of_smile.png", y=920, w=600)], bg=OS, bgBlur=True, marks=[mk("sparkle", 830, 760, 120, at=0.15)], se=se("kira2.mp3", 0.05, 0.45)),
    cut("N", "自然な会話の中で\n本音を聞き出し", [wide("of_smile.png", x=600, y=920, w=560)], bg=OS, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "解約は\n白紙に戻った", [wide("of_laugh.png", y=920, w=600, anim="hop")], fx="burstYellow", marks=[mk("sparkle", 830, 940, 120, at=0.15)], se=se("correct2.mp3", 0, 0.5)),
    cut("W", "支店長…\nつながりました！", [L("of_laugh.png")], bg=PH, bgBlur=True, intonation=1.3),
    cut("N", "支店長は誇らしげに\nうなずいた", [wide(J_+"laugh.png", w=620, y=900)], bg=PH, bgBlur=True, se=se("heart2.mp3", 0.05, 0.4)),
    cut("J", "社長の心を\n開けるのは", [L(J_+"smile.png")], bg=PH, bgBlur=True, intonation=1.1, hold=0.2),
    cut("J", "この支店で\nあなただけ", [L(J_+"laugh.png", anim="nod")], bg=PH, bgBlur=True, intonation=1.2),
    cut("J", "お茶を任せるのは\nあなただけよ", [L(J_+"laugh.png")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)],
        se=se("kira2.mp3", 0, 0.45), intonation=1.3, speed=1.0),
    cut("N", "いちばん誇らしい\nお茶汲みだった", two("of_laugh.png", J_+"laugh.png", at=0.15, enter="pop"), bg=PH,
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
    "title": "40代パートの私だけ「お茶汲みはあなただけ」と言う支店長→悔しくて飛び出した翌朝、ポストに届いた封筒...",
    "storyTitle": ["ちょこっと日和", "お茶汲みは私だけ"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "雨晴はう"},
    "voiceNames": ["四国めたん"],
    "bgm": BGM("mata_ashita.mp3", "また、あした", "稿屋 隆", 62),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "of", "type": "woman-40s", "others": ["businesswoman1"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"char": "of_angry.png", "text": "なんで\n私だけ！？", "cap": "pink", "bg": "red", "mark": "anger"},
    "description": "地方銀行で働く40代のパート。来月の正社員試験が人生の賭けなのに、後輩が融資を学ぶ横で、支店長は私にだけ「お茶汲みはあなただけよ」。悔しくて支店を飛び出した翌朝、ポストに届いていた封筒とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "銀行", "パート", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
