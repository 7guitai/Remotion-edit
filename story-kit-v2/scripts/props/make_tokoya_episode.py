"""「あんたの髪は今日も切らない」（tokoya-chokotto-short）。一番最後の患者の型（Claude 執筆）。俺＝紙に書く男性 kaku_m_*（玄野武宏 11）、店主＝理容師 tk_man（青山龍星 13）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "tokoya-chokotto-short"

KOTARO, SORIN = 11, 13  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "tk_bg.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "52歳": "ごじゅうにさい、",
    "一人娘": "ひとりむすめ",
    "床屋": "とこや",
    "店主": "てんしゅ",
    "前夜": "ぜんや",
    "夜10時": "よるじゅうじ",
    "1枚": "いちまい",
    "1センチ": "いっセンチ",
    "2週間": "にしゅうかん",
    "髪": "かみ",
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






HOME = "bg_living.jpg"
SOTO = "bg_town_evening.jpg"
OFF = "bg_office.jpg"
PR = lambda src, w=760, y=820, **kw: P(src, 540, y, w, keep=True, **kw)
H, A, C, Lg = "kaku_m_smile.png", "kaku_m_angry.png", "kaku_m_cry.png", "kaku_m_smile.png"
M = "tk_man.png"
KZ = lambda **kw: P("tk_kaozori.png", kw.pop("x", 540), kw.pop("y", 880), kw.pop("w", 700), keep=True, **kw)

slides = [
    cut("J", "あんたの髪は\n今日も切らない", two(C, M, anim="none"), bg=PH, marks=[mk("sweat", 420, 960, 110)], se=se("text-impact3.mp3", 0, 0.6), intonation=0.75, pitch=-0.03),
    cut("W", "えっ…また\n俺だけ！？", [L(C)], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("tsukkomi-1.mp3", 0, 0.55), intonation=0.9),
    cut("N", "52歳\n経理一筋の俺", [wide(H, w=580, y=920)], bg=OFF, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "妻を亡くしてから\n一人娘を育ててきた", [L(H)], bg=HOME, bgBlur=True, fx="gloom"),
    cut("N", "その娘が\n2週間後に結婚する", [PR("tk_card.png", w=680, enter="pop")], bg=HOME, bgBlur=True, noChar=True, fx="burstYellow", se=se("don-1.mp3", 0, 0.5)),
    cut("W", "バージンロードは\nきちんとした姿で歩きたい", [L(H)], bg=HOME, bgBlur=True, intonation=1.2),
    cut("N", "伸び放題の髪を\n切りに町の床屋へ", [wide(H, x=540, y=960, w=520)], bg=PH, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "ところが\n店主は首を振った", [wide(M, w=520, y=900)], bg=PH, bgBlur=True),
    cut("J", "あんたの髪は\n今日は切らない", [L(M)], bg=PH, bgBlur=True, intonation=0.8, se=se("text-impact3.mp3", 0, 0.45)),
    cut("N", "顔をそって\n毛先を1センチだけ", [KZ()], bg=PH, bgBlur=True, noChar=True),
    cut("N", "隣の客は\nさっぱり短く切ってもらう", [KZ(x=700, w=560), wide(A, x=260, y=1000, w=420)], bg=PH, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.5)),
    cut("W", "俺も短くして\nくださいよ", [L(C)], bg=PH, bgBlur=True, marks=[mk("sweat", 820, 760, 110)]),
    cut("J", "まだ早い\n今日はここまでだ", [L(M)], bg=PH, bgBlur=True, intonation=0.85),
    cut("N", "翌週も\nその翌週も同じだった", [L(A)], fx="gloom", marks=[mk("anger", 860, 780, 110)]),
    cut("N", "料金は同じなのに\n毎回ほとんど切らない", [L(A)], fx="burstRed", se=se("gogogogo1.mp3", 0, 0.45)),
    cut("W", "冴えない親父だと\n馬鹿にしてるのか…", [L(C)], fx="gloom"),
    cut("N", "式まであと5日\n会社でも笑われた", [wide(C, x=540, y=960, w=520)], bg=OFF, bgBlur=True, se=se("shock2.mp3", 0, 0.4)),
    cut("N", "この日こそと\n床屋の椅子に座った", [wide(H, x=540, y=960, w=520)], bg=PH),
    cut("J", "あんたの髪は\n今日も切らない", [L(M)], bg=PH, bgBlur=True, intonation=0.75, se=se("text-impact3.mp3", 0, 0.5)),
    cut("N", "我慢していた何かが\nぷつりと切れた", [L(A)], fx="burstRed", se=se("shock1.mp3", 0, 0.5)),
    cut("W", "いい加減に\nしてくれ！", [L(A, anim="shake")], fx="burstRed", camera="shake", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.05),
    cut("W", "金を払ってるのに\nなんで俺だけ切らない！", [L(A, anim="shake")], fx="shuchu", fxColor="#b3121b", intonation=1.5, pitch=0.05),
    cut("W", "娘の一生に一度の\n日なんだぞ！", [L(A, x=540, y=560, w=1450, anim="shake")], fx="shuchu", fxColor="#b3121b", se=se("shock1.mp3", 0, 0.6), intonation=1.5, pitch=0.06),
    cut("N", "店の中が\nしんと静まる", [wide(M, w=520, y=900)], bg=PH, bgBlur=True, fx="gloom"),
    cut("J", "……いや\n待ってくれ", [L(M)], bg=PH, bgBlur=True, intonation=0.9),
    cut("W", "もう\n他の店で切る！", [L(A, anim="shake")], fx="burstRed", se=se("shock1.mp3", 0, 0.6), intonation=1.5),
    cut("N", "ケープを外して\n店を飛び出した", [wide(C, x=760, y=960, w=480, enter="slideR")], bg=SOTO, bgBlur=True, se=se("shock2.mp3", 0, 0.5)),
    cut("N", "翌日 預けていた\n傘を取りに行くと", [wide(C, x=540, y=960, w=520)], bg=SOTO, bgBlur=True),
    cut("N", "ドアに\n1枚の張り紙", [PR("tk_hari.png", w=600, enter="drop")], bg=SOTO, bgBlur=True, noChar=True, marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("don-1.mp3", 0, 0.5)),
    cut("N", "式の前のお客様へ", [PR("tk_hari.png", w=760)], bg=SOTO, bgBlur=True, noChar=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("N", "早く切りすぎると\n当日に形が崩れます", [PR("tk_hari.png", w=840)], bg=SOTO, bgBlur=True, noChar=True, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.55)),
    cut("N", "式の前夜は\n夜10時まで開けて", [PR("tk_hari.png", w=880)], bg=SOTO, bgBlur=True, noChar=True),
    cut("N", "お待ちしています", [PR("tk_hari.png", w=900)], bg=SOTO, bgBlur=True, noChar=True, fx="sparkle", se=se("kira2.mp3", 0.05, 0.5)),
    cut("W", "……っ！", [L(C)], fx="shuchu", fxColor="#1b1b1b", flash=True, se=se("surprise1.mp3", 0, 0.5), hold=0.3),
    cut("N", "1センチずつ\n形を整えていたのは", [KZ()], bg=PH, bgBlur=True, noChar=True, past=True),
    cut("N", "式の日に一番\nきれいに見せるためだった", [L(C)], fx="gloom", flash=True, hold=0.3),
    cut("N", "震える手で\nドアを開けた", [wide(C, x=300, y=980, w=440, enter="slideL")], bg=PH, se=se("papa1.mp3", 0, 0.4)),
    cut("W", "昨日は\n本当にすまなかった！", [wide(C, w=520, y=960, anim="bow")], bg=PH, marks=[mk("sweat", 760, 960, 110)], intonation=0.9),
    cut("J", "……いや\n黙ってた俺が悪い", two(C, M), bg=PH, intonation=1.15, speed=1.1),
    cut("J", "俺は娘の式の前に\n慌てて自分で切ってな", [L(M)], bg=HOME, bgBlur=True, past=True, intonation=1.05),
    cut("J", "写真の中の俺は\n今も変な頭のままだ", [L(M)], bg=HOME, bgBlur=True, past=True, intonation=1.0, hold=0.3),
    cut("W", "店主…", [L(C)], fx="gloom", flash=True, hold=0.2),
    cut("N", "そして\n式の前夜9時", [wide(H, w=560, y=940)], bg=PH, fx="burstYellow", se=se("don-1.mp3", 0, 0.5)),
    cut("J", "あんたの髪は\n今日も切らない", [L(M)], bg=PH, bgBlur=True, intonation=1.0, hold=0.3),
    cut("W", "えっ…\n今夜もか？", [L(C)], bg=PH, bgBlur=True, marks=[mk("sweat", 820, 760, 110)]),
    cut("J", "今夜は切るんじゃない\n仕上げるんだ", [L(M, anim="nod")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)], se=se("heart2.mp3", 0.05, 0.45), intonation=1.25),
    cut("N", "翌日 鏡の中の俺は\n別人のようだった", [L(Lg, anim="bounce")], bg=PH, fx="sparkle", se=se("kira2.mp3", 0, 0.5)),
    cut("N", "娘の隣を\n胸を張って歩いた", [PR("tk_card.png", w=640)], bg=HOME, bgBlur=True, noChar=True, fx="burstYellow"),
    cut("N", "切らない髪は\n父親を仕上げる時間だった", two(Lg, M, at=0.15, enter="pop"), bg=PH, fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], speed=1.15),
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
    "title": "毎週通っても俺だけ「今日も切らない」と追い返す床屋→怒って出ていった翌日、ドアの張り紙には...",
    "storyTitle": ["ちょこっと日和", "切らない床屋"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "玄野武宏"},
    "voiceNames": ["青山龍星"],
    "bgm": BGM("hoshi_hasen.mp3", "星の破線", "稿屋 隆", 119),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "kaku_m", "type": "man-50s", "others": ["tk"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"style": "vs", "quote": "あんたの髪は\n今日も切らない", "other": "tk_man.png", "hero": "kaku_m_angry.png", "prop": "tk_card.png", "propW": 300, "hook": "翌日、ドアの張り紙に…", "label": "毎週通っても俺だけ", "bg": "teal"},
    "description": "妻を亡くし一人娘を育ててきた52歳。2週間後の娘の結婚式に向けて町の床屋に通うのに、店主は俺の髪だけ「今日も切らない」。怒ってケープを外した翌日、ドアに貼られていた一枚の張り紙とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "床屋", "結婚式", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
