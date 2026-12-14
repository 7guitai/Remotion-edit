"""「あんたは一番風呂に入れない」（sento-chokotto-short）。一番最後の患者の型（Claude 執筆）。俺＝電話するおじいさん toku_*（麒ヶ島宗麟 53）、番台＝おばあさん se_*（波音リツ 9）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "sento-chokotto-short"

KOTARO, SORIN = 53, 9  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "sn_bg.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "一番風呂": "いちばんぶろ",
    "72歳": "ななじゅうにさい、",
    "番台": "ばんだい",
    "銭湯": "せんとう",
    "女房": "にょうぼう",
    "15時": "さんじ",
    "回数券": "かいすうけん",
    "心臓": "しんぞう",
    "湯": "ゆ",
    "孫": "まご",
    "1枚": "いちまい",
    "俺": "おれ",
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






NR = "sn_noren.jpg"
HOME = "bg_living.jpg"
PR = lambda src, w=760, y=820, **kw: P(src, 540, y, w, keep=True, **kw)
H, A, C, Lg = "toku_smile.png", "toku_angry.png", "toku_cry.png", "toku_laugh.png"
SN, SS, SI = "se_think.png", "se_surprise.png", "se_idea.png"

slides = [
    cut("J", "あんたは\n一番風呂に入れない", two(C, SN, anim="none"), bg=NR, marks=[mk("sweat", 420, 960, 110)], se=se("text-impact3.mp3", 0, 0.6), intonation=0.75, pitch=-0.05),
    cut("W", "えっ…また\n俺だけか！？", [L(C)], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("tsukkomi-1.mp3", 0, 0.55), intonation=0.9),
    cut("N", "72歳\n一人暮らしの俺", [wide(H, w=560, y=920)], bg=HOME, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "去年 女房に\n先立たれた", [L(C)], bg=HOME, bgBlur=True, fx="gloom"),
    cut("N", "楽しみは\n町の小さな銭湯だけ", [wide(H, w=560, y=940)], bg=NR, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "来週の日曜は\n孫と初めて来る約束", [L(Lg, anim="bounce")], fx="burstYellow", marks=[mk("heart", 860, 820, 120)], se=se("don-1.mp3", 0, 0.5)),
    cut("W", "一番風呂に\n孫を入れてやりたい", [L(H)], bg=NR, bgBlur=True, intonation=1.2),
    cut("N", "だから毎日\n15時の開店前に並ぶ", [wide(H, x=540, y=960, w=520)], bg=NR),
    cut("N", "なのに番台の\nおばあさんは", [wide(SN, w=520, y=920)], bg=NR, bgBlur=True),
    cut("J", "あんたは\nそこで待ってな", [L(SN)], bg=NR, bgBlur=True, intonation=0.8, se=se("text-impact3.mp3", 0, 0.45)),
    cut("N", "後ろの客ばかり\n先に入っていく", [wide(C, x=540, y=960, w=520)], bg=NR, bgBlur=True, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.5)),
    cut("N", "俺が入れるのは\nいつも10分後", [L(A)], fx="gloom", marks=[mk("anger", 860, 780, 110)]),
    cut("W", "一番に並んでるのは\n俺だぞ…", [L(C)], bg=NR, bgBlur=True),
    cut("N", "しかも番台は\n毎回 湯船をのぞきに行く", [wide(SN, w=520, y=920)], bg=PH, bgBlur=True),
    cut("W", "年寄りの俺は\n邪魔者扱いか", [L(C)], fx="gloom"),
    cut("N", "孫が来るまで\nあと3日", [wide(C, x=540, y=960, w=520)], bg=HOME, bgBlur=True, se=se("gogogogo1.mp3", 0, 0.45)),
    cut("N", "この日も\n一番に並んだのに", [wide(H, x=540, y=960, w=520)], bg=NR),
    cut("J", "あんたは\n一番風呂に入れない", [L(SN)], bg=NR, bgBlur=True, intonation=0.75, se=se("text-impact3.mp3", 0, 0.5)),
    cut("N", "俺の中で\n何かが切れた", [L(A)], fx="burstRed", se=se("shock1.mp3", 0, 0.5)),
    cut("W", "いい加減に\nしてくれ！", [L(A, anim="shake")], fx="burstRed", camera="shake", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.04),
    cut("W", "毎日一番に並んで\nなんで俺だけ後回しだ！", [L(A, anim="shake")], fx="shuchu", fxColor="#b3121b", intonation=1.5, pitch=0.04),
    cut("W", "年寄りが\nそんなに迷惑か！", [L(A, x=540, y=560, w=1450, anim="shake")], fx="shuchu", fxColor="#b3121b", se=se("shock1.mp3", 0, 0.6), intonation=1.5, pitch=0.05),
    cut("N", "脱衣所が\nしんと静まり返る", [wide(SS, w=520, y=920)], bg=NR, bgBlur=True, fx="gloom"),
    cut("J", "……あんた\nそれは", [L(SS)], bg=NR, bgBlur=True, intonation=0.9),
    cut("W", "もう二度と\n来るもんか！", [L(A, anim="shake")], fx="burstRed", se=se("shock1.mp3", 0, 0.6), intonation=1.5),
    cut("N", "のれんを払って\n飛び出した", [wide(C, x=760, y=960, w=480, enter="slideR")], bg="bg_town_evening.jpg", bgBlur=True, se=se("shock2.mp3", 0, 0.5)),
    cut("N", "翌日 回数券を\n返しに行くと", [PR("sn_ken.png", w=640, enter="pop")], bg=NR, bgBlur=True, noChar=True),
    cut("N", "のれんの横に\n1枚の張り紙", [PR("sn_hari.png", w=600, enter="drop")], bg=NR, bgBlur=True, noChar=True, marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("don-1.mp3", 0, 0.5)),
    cut("N", "開店すぐのお湯は\nとても熱い", [PR("sn_hari.png", w=780)], bg=NR, bgBlur=True, noChar=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("N", "心臓の弱い方は\n湯を足してからご案内", [PR("sn_hari.png", w=860)], bg=NR, bgBlur=True, noChar=True, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.55)),
    cut("W", "心臓…\n俺のことか…", [L(C)], fx="shuchu", fxColor="#1b1b1b", flash=True, se=se("surprise1.mp3", 0, 0.5), hold=0.3),
    cut("N", "去年 俺は\n心臓の手術をした", [L(C)], bg=HOME, bgBlur=True, past=True),
    cut("N", "毎回湯船をのぞいたのは\n湯を足すためだった", [wide(SN, w=520, y=920)], bg=PH, bgBlur=True, past=True, fx="sparkle", se=se("kira2.mp3", 0.05, 0.5)),
    cut("N", "震える手で\nのれんをくぐった", [wide(C, w=520, y=960)], bg=NR),
    cut("W", "昨日は\nすまなかった！", [wide(C, w=520, y=960, anim="bow")], bg=NR, marks=[mk("sweat", 760, 960, 110)], intonation=0.9),
    cut("J", "……いいんだよ\n黙ってた私が悪い", two(C, SN), bg=NR, intonation=1.15, speed=1.05),
    cut("J", "奥さんに\n頼まれてたんだ", [L(SI)], bg=NR, bgBlur=True, intonation=1.1),
    cut("J", "うちの人は心臓が弱い\n熱い湯から守ってって", [L(SI)], bg=HOME, bgBlur=True, past=True, intonation=1.1),
    cut("W", "あいつ…\nそんなことを…", [L(C)], fx="gloom", flash=True, hold=0.3),
    cut("N", "そして日曜\n孫と銭湯へ来た", [wide(Lg, w=560, y=940)], bg=NR, fx="burstYellow", se=se("don-1.mp3", 0, 0.5)),
    cut("N", "番台は今日も\n湯船をのぞきに行く", [wide(SN, w=520, y=920)], bg=PH, bgBlur=True),
    cut("J", "あんたは\n一番風呂に入れない", [L(SN)], bg=NR, bgBlur=True, intonation=1.0, hold=0.3),
    cut("W", "えっ…\nまたか？", [L(C)], bg=NR, bgBlur=True, marks=[mk("sweat", 820, 760, 110)]),
    cut("J", "一番ぬるい湯だよ\nお孫さんと入りな", [L(SI, anim="nod")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)], se=se("heart2.mp3", 0.05, 0.45), intonation=1.25),
    cut("N", "湯気の向こうで\n孫が笑った", [L(Lg, anim="bounce")], bg=PH, fx="sparkle", se=se("kira2.mp3", 0, 0.5)),
    cut("N", "入れない一番風呂は\n女房の最後の頼みだった", two(Lg, SI, at=0.15, enter="pop"), bg=PH, fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], speed=1.15),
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
    "title": "毎日一番に並んでも俺だけ「一番風呂に入れない」と止める銭湯の番台→怒って出ていった翌日、のれんの横の張り紙には...",
    "storyTitle": ["ちょこっと日和", "入れない一番風呂"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "麒ヶ島宗麟"},
    "voiceNames": ["波音リツ"],
    "bgm": BGM("yurikago.mp3", "ゆりかご", "もっぴーさうんど", 1374),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "toku", "type": "man-70s", "others": ["se"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"style": "vs", "quote": "あんたは\n一番風呂に入れない", "other": "se_think.png", "hero": "toku_angry.png", "prop": "sn_ken.png", "propW": 300, "hook": "翌日、のれんの横の張り紙に…", "label": "毎日一番に並んでも", "bg": "navy"},
    "description": "去年女房に先立たれた72歳の俺。楽しみは町の銭湯だけ。来週は孫と初めて来る約束なのに、番台のおばあさんは毎日一番に並ぶ俺だけ「一番風呂に入れない」。怒って飛び出した翌日、のれんの横に貼られていた一枚の張り紙とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "銭湯", "夫婦", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
