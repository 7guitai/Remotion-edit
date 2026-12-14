"""「あんたは今日も揉まない」（seikotsu-chokotto-short）。一番最後の患者の型の再現版（Gemini 8.29）。俺＝スーツ男性 sm3_*（玄野武宏 11）、院長＝整体師 sk_sensei（青山龍星 13）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "seikotsu-chokotto-short"

KOTARO, SORIN = 11, 13  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "sk_bg.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "揉まない": "もまない",
    "揉ま": "もま",
    "揉ん": "もん",
    "揉む": "もむ",
    "揉み": "もみ",
    "48歳": "よんじゅうはっさい、",
    "脱サラ": "だつさら",
    "来月1日": "らいげつついたち",
    "退職金": "たいしょくきん",
    "麺打ち": "めんうち",
    "仕込み": "しこみ",
    "整骨院": "せいこついん",
    "院長": "いんちょう",
    "19時": "じゅうくじ",
    "回数券": "かいすうけん",
    "炎症": "えんしょう",
    "施術": "せじゅつ",
    "師匠": "ししょう",
    "暖簾": "のれん",
    "堪忍袋": "かんにんぶくろ",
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






SH = "sk_shutter.jpg"
UD = "bg_town_evening.jpg"
KIT = "bg_kitchen.jpg"
PR = lambda src, w=760, y=820, **kw: P(src, 540, y, w, keep=True, **kw)
H, A, C, Lg = "sm3_smile.png", "sm3_angry.png", "sm3_cry.png", "sm3_laugh.png"
S = "sk_sensei.png"

slides = [
    cut("J", "あんたは\n今日も揉まない", two(C, S, anim="none"), bg=PH, marks=[mk("sweat", 420, 960, 110)], se=se("text-impact3.mp3", 0, 0.6), intonation=0.75, pitch=-0.03),
    cut("W", "えっ…また\n俺だけ！？", [L(C)], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("tsukkomi-1.mp3", 0, 0.55), intonation=0.9),
    cut("N", "48歳\n脱サラした俺", [wide(H, w=600, y=900)], bg=KIT, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "来月1日 ついに\n念願のうどん屋を開く", [P("sk_udon.png", 540, 900, 680, keep=True, enter="pop")], bg=UD, bgBlur=True, noChar=True, fx="burstYellow", se=se("don-1.mp3", 0, 0.5)),
    cut("N", "退職金も貯金も\n全部つぎ込んだ大勝負", [L(H)], bg=KIT, bgBlur=True),
    cut("N", "なのに仕込みで\n腰を痛めた", [L(C, anim="shake")], fx="burstRed", camera="shake", se=se("shock2.mp3", 0, 0.5)),
    cut("N", "立つのもやっとで\n近所の整骨院へ", [wide(C, x=540, y=960, w=520)], bg=PH, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("W", "開店まであと2週間\n頼みます！", [L(C, anim="bow")], bg=PH, bgBlur=True, intonation=1.2),
    cut("N", "ところが初日から\nおかしな対応だった", [wide(S, w=560, y=920)], bg=PH, bgBlur=True),
    cut("J", "あんたは\n揉まないでおく", [L(S)], bg=PH, bgBlur=True, intonation=0.8, se=se("text-impact3.mp3", 0, 0.45)),
    cut("N", "電気を5分当てて\n軽い体操だけで終了", [wide(C, x=540, y=960, w=520)], bg=PH, bgBlur=True),
    cut("N", "なのに隣のベッドでは\n30分しっかり揉む", [P("sk_sejutsu.png", 540, 880, 720, keep=True)], bg=PH, bgBlur=True, noChar=True, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.5)),
    cut("N", "俺には毎回\n指一本触れない", [L(A)], fx="gloom", marks=[mk("anger", 860, 780, 110)]),
    cut("W", "腰が重いんです\n少し揉んでくださいよ", [L(C)], bg=PH, bgBlur=True, marks=[mk("sweat", 820, 760, 110)]),
    cut("J", "今揉んだら終わりだ\n今日はここまで", [L(S)], bg=PH, bgBlur=True, intonation=0.85),
    cut("N", "同じ料金で\n毎回10分で帰される", [L(A)], fx="burstRed", se=se("gogogogo1.mp3", 0, 0.45)),
    cut("N", "開店まであと5日\n焦りは限界だった", [wide(C, x=540, y=960, w=520)], bg=KIT, bgBlur=True, se=se("shock2.mp3", 0, 0.4)),
    cut("J", "あんたは\n今日も揉まない", [L(S)], bg=PH, bgBlur=True, intonation=0.75, se=se("text-impact3.mp3", 0, 0.5)),
    cut("N", "俺の堪忍袋の緒が\nついに切れた", [L(A)], fx="burstRed", se=se("shock1.mp3", 0, 0.5)),
    cut("W", "ふざけるな！\n何なんだあんたは！", [L(A, anim="shake")], fx="burstRed", camera="shake", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.06),
    cut("W", "金だけ取って\n俺の腰は後回しか！", [L(A, anim="shake")], fx="shuchu", fxColor="#b3121b", intonation=1.5, pitch=0.05),
    cut("W", "俺の人生が\n懸かってるんだよ！", [L(A, x=540, y=560, w=1450, anim="shake")], fx="shuchu", fxColor="#b3121b", se=se("shock1.mp3", 0, 0.6), intonation=1.5, pitch=0.06),
    cut("N", "院内が\n一瞬で凍りついた", [wide(S, w=560, y=920)], bg=PH, bgBlur=True, fx="gloom"),
    cut("J", "……いや\n待て", [L(S)], bg=PH, bgBlur=True, intonation=0.9),
    cut("W", "もう二度と\n来ない！", [L(A, anim="shake")], fx="burstRed", se=se("shock1.mp3", 0, 0.6), intonation=1.5),
    cut("N", "ドアを乱暴に閉め\n外へ飛び出した", [wide(C, x=760, y=960, w=480, enter="slideR")], bg=UD, bgBlur=True, se=se("shock2.mp3", 0, 0.5)),
    cut("N", "翌日\n回数券を払い戻しに", [wide(C, x=540, y=960, w=520)], bg=UD, bgBlur=True),
    cut("N", "シャッターに\n1枚の張り紙", [PR("sk_hari.png", w=600, enter="drop")], bg=SH, bgBlur=True, noChar=True, marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("don-1.mp3", 0, 0.5)),
    cut("N", "当面\n19時で閉めます", [PR("sk_hari.png", w=780)], bg=SH, bgBlur=True, noChar=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("N", "炎症の強い腰痛に効く\n新技術を習うため", [PR("sk_hari.png", w=840)], bg=SH, bgBlur=True, noChar=True),
    cut("N", "揉むと楽でも\n直後に悪化する恐れ", [PR("sk_hari.png", w=860)], bg=SH, bgBlur=True, noChar=True, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.55)),
    cut("N", "毎晩 師匠の院へ\n無痛施術を習っています", [PR("sk_hari.png", w=880)], bg=SH, bgBlur=True, noChar=True, fx="sparkle", se=se("kira2.mp3", 0.05, 0.5)),
    cut("W", "……っ！", [L(C)], fx="shuchu", fxColor="#1b1b1b", flash=True, se=se("surprise1.mp3", 0, 0.5), hold=0.3),
    cut("N", "悪化させないため\nあえて揉まなかった", [wide(S, w=600, y=900)], bg=PH, bgBlur=True, past=True),
    cut("N", "店を早く閉めて\n毎晩勉強してくれていた", [L(C)], fx="gloom", flash=True, hold=0.3),
    cut("N", "開いたばかりの扉を\n勢いよく開けた", [wide(C, x=300, y=980, w=440, enter="slideL")], bg=PH, se=se("papa1.mp3", 0, 0.4)),
    cut("W", "先生 昨日は\nすみませんでした！", [wide(C, w=560, y=960, anim="bow")], bg=PH, marks=[mk("sweat", 760, 960, 110)], intonation=0.9),
    cut("J", "……いいんだ\n黙ってた俺が悪い", two(C, S), bg=PH, intonation=1.15, speed=1.1),
    cut("J", "昨夜やっと掴んだぞ\nさあ 横になれ", [L(S, anim="nod")], bg=PH, bgBlur=True, intonation=1.2),
    cut("N", "初めて受けた\n不思議なほど軽い施術", [P("sk_sejutsu.png", 540, 880, 720, keep=True)], bg=PH, bgBlur=True, noChar=True, fx="sparkle"),
    cut("N", "嘘のように腰が伸び\n仕込みに戻れた", [L(Lg, anim="bounce")], bg=KIT, bgBlur=True, se=se("kira2.mp3", 0, 0.5)),
    cut("N", "そして迎えた\n開店初日", [P("sk_udon.png", 540, 900, 700, keep=True)], bg=UD, bgBlur=True, noChar=True, fx="burstYellow", se=se("don-1.mp3", 0, 0.5)),
    cut("N", "朝から行列ができ\n夜まで立ち切れた", [L(Lg)], fx="burstYellow", marks=[mk("sparkle", 860, 760, 130)]),
    cut("N", "翌日 暖簾を下ろし\n整骨院へ走った", [wide(Lg, x=300, y=980, w=440)], bg=PH, bgBlur=True),
    cut("W", "先生！\n無事に開店できました！", [L(Lg, anim="bounce")], fx="burstYellow", se=se("heart2.mp3", 0, 0.5), intonation=1.4),
    cut("J", "おう 聞いたぞ\nだがな", [L(S)], bg=PH, bgBlur=True, intonation=1.1),
    cut("J", "あんたは\n今日も揉まない", [L(S)], bg=PH, bgBlur=True, intonation=1.0, hold=0.3),
    cut("W", "えっ…先生？", [L(C)], bg=PH, bgBlur=True, marks=[mk("sweat", 820, 760, 110)]),
    cut("J", "その代わり今夜は\nうどん食わせてくれ", [L(S, anim="nod")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)], se=se("heart2.mp3", 0.05, 0.45), intonation=1.25),
    cut("N", "揉まないは\n夢を守る言葉だった", two(Lg, S, at=0.15, enter="pop"), bg=PH, fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], speed=1.2),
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
    "title": "予約しても毎回俺だけ「今日も揉まない」で帰す整骨院→怒って出ていった翌日、シャッターの張り紙には...",
    "storyTitle": ["ちょこっと日和", "揉まない院長"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "玄野武宏"},
    "voiceNames": ["青山龍星"],
    "bgm": BGM("kuchibue.mp3", "口笛は遠くへ", "稿屋 隆", 55),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "sm3", "type": "man-40s", "others": ["sk"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"char": "sm3_angry.png", "text": "なんで\n俺だけ！？", "cap": "navy", "bg": "red", "mark": "anger"},
    "description": "48歳、脱サラして来月うどん屋を開く俺。仕込みで腰を痛めて駆け込んだ整骨院の院長は、予約しても毎回俺だけ「今日も揉まない」。開店5日前に怒鳴って飛び出した翌日、シャッターに貼られていた一枚の張り紙とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "整骨院", "うどん屋", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
