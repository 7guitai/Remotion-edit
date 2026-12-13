"""「今日は出せません」（yakkyoku-chokotto-short）の台本 JSON を作る。

  .venv/bin/python scripts/props/make_yakkyoku_episode.py && .venv/bin/python scripts/jiwatto.py yakkyoku-chokotto-short

「一番最後の患者」型。12/12 夜に Claude が書いた台本（投稿前に Gemini の第三者採点 7 点以上が条件）。
主人公＝ぜんそくの息子を育てるシングルマザー（いらすとや「いろいろな表情の電話をする人のイラスト（女性）」pmom_*）、
相手＝調剤薬局の薬剤師（「いろいろな表情の白衣を着た人のイラスト（女性）」yaku_*）。背景・小物は make_yakkyoku_props.py。
声：私（ナレと私）＝冥鳴ひまり 14、薬剤師＝四国めたん ノーマル 2。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "yakkyoku-chokotto-short"

KOTARO, SORIN = 14, 2  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "yk_bg.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "6歳": "ろくさい",
    "息子": "むすこ",
    "吸入薬": "きゅうにゅうやく",
    "処方せん": "しょほうせん",
    "処方箋": "しょほうせん",
    "重複": "ちょうふく",
    "成分": "せいぶん",
    "付箋": "ふせん",
    "大人": "おとな",
    "翌朝": "よくあさ",
    "一か月後": "いっかげつご、",
    "薬剤師": "やくざいし",
    "薬局": "やっきょく",
    "明日の朝": "あしたのあさ、",
    "42歳": "よんじゅうにさい、",
    "止んだ": "やんだ",
    "薬": "くすり",
    "店長": "てんちょう",
    "私": "わたし",
}


def L(src, x=540, y=640, w=1000, **kw):
    return {"src": src, "x": x, "y": y, "w": w, **kw}


def P(src, x, y, w, **kw):
    return {"src": src, "x": x, "y": y, "w": w, "outline": False, **kw}


def wide(src, x=540, y=900, w=640, **kw):  # 引き（jiwatto で大きくしない）
    return L(src, x=x, y=y, w=w, keep=True, **kw)


def two(b, j, **kw):  # 左に私、右に薬剤師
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


FUSEN = lambda **kw: P("yk_fusen.png", kw.pop("x", 540), kw.pop("y", 720), kw.pop("w", 900), **kw)
BOY = lambda **kw: P("yk_boy_kyunyu.png", kw.pop("x", 540), kw.pop("y", 820), kw.pop("w", 860), keep=True, **kw)

slides = [
    # ---- A：理不尽（0 フレーム目＝受付の 2 ショット）
    cut("J", "あなたの薬だけ\n今日は出せません", two("pmom_cry.png", "yaku_smile.png", anim="none"), bg=PH,
        marks=[mk("sweat", 420, 960, 110)], se=se("don-1.mp3", 0, 0.5), intonation=0.7, pitch=-0.03),
    cut("W", "また\n私だけ…？", [L("pmom_cry.png")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)],
        se=se("shock1.mp3", 0, 0.45), intonation=0.85),
    cut("N", "42歳\nシングルマザー", [wide("pmom_smile.png", y=900, w=620)], bg=HOME, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "6歳の息子は\nぜんそく持ち", [BOY(enter="pop")], bg=HOME, bgBlur=True, noChar=True, se=se("shock2.mp3", 0, 0.35)),
    cut("N", "パートの仕事は\n休めない", [wide("pmom_cry.png", x=620, y=920, w=600)], bg=WORK, bgBlur=True,
        se=se("don-1.mp3", 0, 0.4)),
    cut("N", "次に休んだら\nクビだと言われた", [L("pmom_cry.png")], fx="gloom", marks=[mk("sweat", 860, 780, 120)],
        se=se("shock1.mp3", 0, 0.4)),
    cut("N", "なのに毎月\nこの薬局だけ", [wide("yaku_smile.png", x=760, y=900, w=560), wide("pmom_angry.png", x=280, y=960, w=520)],
        bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.45)),
    cut("N", "後の人は先に\n薬をもらって帰る", [P("yk_envelope.png", 300, 840, 420, keep=True, enter="pop"),
                                         wide("pmom_angry.png", x=760, y=960, w=520)], bg=PH, bgBlur=True,
        marks=[mk("anger", 900, 980, 120)], se=se("tsukkomi-1.mp3", 0, 0.45)),
    cut("J", "明日の朝\n取りに来てください", [L("yaku_cry.png")], bg=PH, bgBlur=True, marks=[mk("sweat", 860, 820, 120)],
        intonation=0.85),
    cut("W", "シングルの私は\n後回しってこと？", [L("pmom_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 880, 760, 150)], se=se("tsukkomi-1.mp3", 0, 0.6), intonation=1.3, speed=1.2),
    cut("N", "その夜\n息子がせきこんだ", [BOY()], bg=NIGHT, bgBlur=True, noChar=True,
        marks=[mk("word", 820, 1150, 130, text="ゴホッ", at=0.2)], se=se("shock2.mp3", 0, 0.45)),
    cut("N", "吸入薬は\nあと少ししかない", [L("pmom_cry.png")], fx="gloom", se=se("shock1.mp3", 0, 0.4)),
    # ---- 爆発
    cut("N", "翌朝 仕事を\n抜けて薬局へ", [wide("pmom_angry.png", x=720, y=940, w=520, enter="slideL")], bg=PH,
        se=se("papa1.mp3", 0, 0.4)),
    cut("J", "すみません\nもう少しだけ…", [L("yaku_cry.png")], bg=PH, bgBlur=True, marks=[mk("sweat", 860, 820, 120)],
        intonation=0.85, speed=1.25),
    cut("W", "いつも私だけ！\n何なんですか！", [L("pmom_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 880, 760, 150)], se=se("text-impact3.mp3", 0, 0.65), intonation=1.45, pitch=0.04, speed=1.2),
    cut("W", "もう\nよそで出します！", [L("pmom_angry.png", x=540, y=560, w=1450, anim="shake")], fx="shuchu",
        fxColor="#b3121b", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.05, speed=1.2, camera="shake"),
    cut("N", "処方箋をつかみ\n店を飛び出した", [P("yk_shohosen.png", 300, 1000, 400, keep=True, enter="drop"),
                                       wide("pmom_cry.png", x=760, y=960, w=480, at=0.2, enter="slideR")], bg=PH, bgBlur=True,
        se=se("shock2.mp3", 0, 0.5)),
    # ---- B：真相（私が自分で見つける）
    cut("N", "駅前の薬局で\n処方箋を出すと", [P("yk_shohosen.png", 540, 760, 560, enter="fade")], bg="bg_town_evening.jpg", bgBlur=True,
        se=se("papa1.mp3", 0, 0.4)),
    cut("N", "黄色い付箋が\nひらりと落ちた", [P("yk_fusen.png", 540, 860, 760, enter="drop", keep=True)], bg="bg_town_evening.jpg", bgBlur=True,
        marks=[mk("exclaim", 880, 900, 140, at=0.2)], se=se("surprise1.mp3", 0.1, 0.5)),
    cut("N", "別の薬と重複？\n病院に確認中", [FUSEN(enter="pop", keep=True), wide("pmom_cry.png", x=860, y=1400, w=280)],
        bg="bg_town_evening.jpg", bgBlur=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("W", "えっ…！？\n薬が重なってた？", [L("pmom_cry.png")], fx="shuchu", fxColor="#1b1b1b", flash=True,
        se=se("surprise1.mp3", 0, 0.55), intonation=1.3, hold=0.4),
    cut("N", "裏には\n毎月の日付", [P("yk_fusen_ura.png", 540, 720, 900, enter="drop")], bg="bg_town_evening.jpg", bgBlur=True,
        marks=[mk("sparkle", 880, 760, 130, at=0.2)], se=se("kira2.mp3", 0.05, 0.5)),
    cut("W", "毎月 病院に\n確認してくれてた…", [L("pmom_cry.png")], fx="gloom", flash=True, se=se("surprise1.mp3", 0, 0.5),
        intonation=1.0, hold=0.3),
    cut("N", "走って\n薬局に戻った", [wide("pmom_cry.png", x=720, y=940, w=520, enter="slideL")], bg=PH, se=se("papa1.mp3", 0, 0.4)),
    cut("J", "付箋 つけたまま\nでしたね…", [wide("yaku_cry.png", w=640, y=880, enter="slideR")], bg=PH, bgBlur=True,
        se=se("don-1.mp3", 0, 0.4), intonation=0.9),
    cut("J", "別の薬と成分が\n重なっていて", [L("yaku_cry.png")], bg=PH, bgBlur=True, intonation=1.1, speed=1.2),
    cut("J", "病院の返事は\nいつも夕方なの", [P("yk_techo.png", 300, 900, 420, keep=True), wide("yaku_cry.png", x=760, y=900, w=520)],
        bg=PH, bgBlur=True, intonation=1.1, speed=1.2),
    cut("W", "どうして\n言ってくれないの", [L("pmom_cry.png", anim="shake")], fx="gloom", intonation=1.1),
    cut("J", "夜も診てくれる\n病院はあそこだけ", [L("yaku_smile.png", anim="nod")], bg=PH, bgBlur=True, intonation=1.15, speed=1.2),
    cut("J", "先生を疑ったら\n通えなくなるでしょ", [L("yaku_cry.png")], bg=PH, bgBlur=True, intonation=1.1, speed=1.2),
    cut("N", "閉店後も\n残って電話してた", [wide("yaku_cry.png", w=600, y=900)], bg=NIGHT, bgBlur=True, se=se("shock2.mp3", 0, 0.35)),
    cut("J", "うちの子も\nぜんそくだったの", [L("yaku_cry.png")], bg="bg_city_rain.jpg", bgBlur=True, past=True, intonation=1.0, speed=1.15),
    cut("J", "量の間違いで\n一度 入院させた", [L("yaku_cry.png", anim="shake")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)],
        se=se("shock2.mp3", 0, 0.4), intonation=0.95, speed=1.1, hold=0.4),
    cut("W", "怒鳴って\nごめんなさい", [wide("pmom_cry.png", w=560, y=940, anim="bow")], bg=PH,
        marks=[mk("sweat", 760, 960, 110)], intonation=0.9, speed=1.05, hold=0.3),
    cut("J", "いいの 黙ってた\n私が悪いの", two("pmom_cry.png", "yaku_smile.png"), bg=PH, intonation=1.15, speed=1.1),
    # ---- C：二つ目の山・回収
    cut("N", "その夜\n息子のせきが止んだ", [BOY()], bg=NIGHT, bgBlur=True, noChar=True,
        marks=[mk("word", 820, 1150, 120, text="すやぁ", at=0.2)], se=se("heart2.mp3", 0.1, 0.4)),
    cut("N", "一か月後\n仕事も続いている", [wide("pmom_laugh.png", y=920, w=600, anim="hop")], bg=WORK, bgBlur=True,
        marks=[mk("sparkle", 830, 940, 120, at=0.15)], se=se("correct2.mp3", 0, 0.45)),
    cut("J", "あなたの薬だけ…", [L("yaku_smile.png")], bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.4), intonation=1.0, hold=0.2),
    cut("W", "えっ\nまた…？", [L("pmom_cry.png")], fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.5), intonation=1.2),
    cut("J", "間違えたまま\n出したりしません", [L("yaku_laugh.png")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)],
        se=se("kira2.mp3", 0, 0.45), intonation=1.35, speed=1.0),
    cut("J", "だから\n安心して", [L("yaku_laugh.png", anim="nod")], bg=PH, bgBlur=True, se=se("heart2.mp3", 0.05, 0.45),
        intonation=1.3, speed=1.0),
    cut("N", "いちばん慎重な\n味方だった", two("pmom_laugh.png", "yaku_laugh.png", at=0.15, enter="pop"), bg=PH,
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
    "title": "毎月、私の薬だけ「今日は出せません」と言う薬剤師→仕事を抜けた朝に怒鳴った結果...",
    "storyTitle": ["ちょこっと日和", "今日は出せません"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "冥鳴ひまり"},
    "voiceNames": ["四国めたん"],
    "bgm": BGM("shumatsu_kyoto.mp3", "週末京都現実逃避", "しゃろう", 10943),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "pmom", "type": "woman-50s", "others": ["yaku"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"char": "pmom_angry.png", "text": "なんで\n私だけ！？", "cap": "pink", "bg": "red", "mark": "anger"},
    "description": "ぜんそくの息子を一人で育てる42歳。次に休んだらクビと言われているのに、近所の薬局はなぜか毎月、私の薬だけ「今日は出せません」。仕事を抜けた朝、ついに怒鳴って店を飛び出し――。\n処方箋からひらりと落ちた、黄色い付箋とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "薬局", "シングルマザー", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
