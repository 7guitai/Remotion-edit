"""「あなたは30分で上がって」（pool-chokotto-short）。一番最後の患者の型の再現版（Gemini 7.0＋直し）。私＝電話するお母さん pmom_*（後鬼 27）、監視員＝ライフセーバー pl_kanshi（雀松朱司 52）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "pool-chokotto-short"

KOTARO, SORIN = 27, 52  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "pl_bg.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "30分": "さんじっぷん",
    "58歳": "ごじゅうはっさい、",
    "膝": "ひざ",
    "杖": "つえ",
    "一人娘": "ひとりむすめ",
    "結婚式": "けっこんしき",
    "第1レーン": "だいいちレーン",
    "市民プール": "しみんプール",
    "監視員": "かんしいん",
    "入場料": "にゅうじょうりょう",
    "回数券": "かいすうけん",
    "水温": "すいおん",
    "開館": "かいかん",
    "朝イチ": "あさイチ",
    "2週間": "にしゅうかん",
    "1枚": "いちまい",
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






LB = "pl_lobby.jpg"
HOME = "bg_living.jpg"
PR = lambda src, w=760, y=820, **kw: P(src, 540, y, w, keep=True, **kw)
H, A, C, Lg = "pmom_smile.png", "pmom_angry.png", "pmom_cry.png", "pmom_laugh.png"
S = "pl_kanshi.png"
WALK = lambda **kw: P("pl_walk.png", kw.pop("x", 540), kw.pop("y", 900), kw.pop("w", 640), keep=True, **kw)

slides = [
    cut("J", "あなたは\n30分で上がって", two(C, S, anim="none"), bg=PH, marks=[mk("sweat", 420, 960, 110)], se=se("text-impact3.mp3", 0, 0.6), intonation=0.75, pitch=-0.03),
    cut("W", "えっ…また\n私だけ！？", [L(C)], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("tsukkomi-1.mp3", 0, 0.55), intonation=0.9),
    cut("N", "58歳\nパート主婦の私", [wide(H, w=580, y=920)], bg=HOME, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "来月 一人娘の\n結婚式がある", [PR("pl_photo.png", w=700, enter="pop")], bg=HOME, bgBlur=True, noChar=True, fx="burstYellow", se=se("don-1.mp3", 0, 0.5)),
    cut("N", "けれど半年前に\n膝を手術したばかり", [L(C)], fx="gloom", se=se("shock1.mp3", 0, 0.45)),
    cut("N", "杖なしでは\n10分も歩けない", [L(C, anim="shake")], fx="burstRed", camera="shake", se=se("shock2.mp3", 0, 0.5)),
    cut("W", "式の日だけは\n自分の足で歩きたい", [L(C)], bg=HOME, bgBlur=True, intonation=1.1),
    cut("N", "医師に勧められ\n市民プールへ", [wide(H, x=540, y=960, w=520)], bg=LB, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "水の中なら膝に優しく\n筋力がつく", [WALK()], bg=PH, bgBlur=True, noChar=True),
    cut("N", "歩行専用の第1レーン\n毎日必死に歩いた", [WALK(w=560, x=420), wide(C, x=820, y=1000, w=360)], bg=PH),
    cut("N", "なのに決まって\n30分で笛が鳴る", [P("pl_dai.png", 540, 860, 640, keep=True, enter="drop")], bg=PH, bgBlur=True, noChar=True, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.5)),
    cut("J", "はい そこまで\n今日は上がって", [L(S)], bg=PH, bgBlur=True, intonation=0.85),
    cut("W", "来月 娘の式なんです\nあと少しだけ…", [L(C)], bg=PH, bgBlur=True, marks=[mk("sweat", 820, 760, 110)]),
    cut("J", "だめです\n30分で上がって", [L(S)], bg=PH, bgBlur=True, intonation=0.8),
    cut("N", "他の人たちは\n1時間以上歩いている", [WALK(w=600)], bg=PH, bgBlur=True, noChar=True),
    cut("N", "同じ入場料で\nなぜ私だけ", [L(A)], fx="gloom", marks=[mk("anger", 860, 780, 110)]),
    cut("W", "年寄りだからって\n邪魔扱いなの…？", [L(C)], fx="gloom"),
    cut("N", "式まであと2週間\n焦りばかり募る", [wide(C, x=540, y=960, w=520)], bg=HOME, bgBlur=True, se=se("gogogogo1.mp3", 0, 0.45)),
    cut("J", "あなたは\n30分で上がって", [L(S)], bg=PH, bgBlur=True, intonation=0.75, se=se("text-impact3.mp3", 0, 0.5)),
    cut("N", "張り詰めた糸が\nぷつんと切れた", [L(A)], fx="burstRed", se=se("shock1.mp3", 0, 0.5)),
    cut("W", "いい加減に\nしてください！", [L(A, anim="shake")], fx="burstRed", camera="shake", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.06),
    cut("W", "同じお金を払って\nなんで私だけ！", [L(A, anim="shake")], fx="shuchu", fxColor="#b3121b", intonation=1.5, pitch=0.05),
    cut("W", "歩けないのが\nそんなに迷惑ですか！", [L(A, x=540, y=560, w=1450, anim="shake")], fx="shuchu", fxColor="#b3121b", se=se("shock1.mp3", 0, 0.6), intonation=1.5, pitch=0.06),
    cut("N", "プールサイドが\n静まり返る", [wide(S, w=520, y=900)], bg=PH, bgBlur=True, fx="gloom"),
    cut("J", "……いや\n奥さん", [L(S)], bg=PH, bgBlur=True, intonation=0.9),
    cut("W", "もう二度と\n来ません！", [L(A, anim="shake")], fx="burstRed", se=se("shock1.mp3", 0, 0.6), intonation=1.5),
    cut("N", "涙をこらえて\nプールを飛び出した", [wide(C, x=760, y=960, w=480, enter="slideR")], bg=LB, bgBlur=True, se=se("shock2.mp3", 0, 0.5)),
    cut("N", "翌日\n回数券を払い戻しに", [wide(C, x=540, y=960, w=520)], bg=LB, bgBlur=True),
    cut("N", "受付の横に\n1枚の張り紙", [PR("pl_hari.png", w=600, enter="drop")], bg=LB, bgBlur=True, noChar=True, marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("don-1.mp3", 0, 0.5)),
    cut("N", "開館30分間限定\n水温アップのお知らせ", [PR("pl_hari.png", w=780)], bg=LB, bgBlur=True, noChar=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("N", "膝のリハビリの方の\n冷えを防ぐため", [PR("pl_hari.png", w=840)], bg=LB, bgBlur=True, noChar=True),
    cut("N", "毎朝 開館前に\n手動で調整しています", [PR("pl_hari.png", w=860)], bg=LB, bgBlur=True, noChar=True, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.55)),
    cut("N", "最初の30分だけ\n少し温かくしています", [PR("pl_hari.png", w=880)], bg=LB, bgBlur=True, noChar=True, fx="sparkle", se=se("kira2.mp3", 0.05, 0.5)),
    cut("W", "……っ！", [L(C)], fx="shuchu", fxColor="#1b1b1b", flash=True, se=se("surprise1.mp3", 0, 0.5), hold=0.3),
    cut("N", "朝イチに来る私の\n膝が冷えないように", [WALK(w=600)], bg=PH, bgBlur=True, noChar=True, past=True),
    cut("N", "冷える前に止めるため\n30分で上げていた", [L(C)], fx="gloom", flash=True, hold=0.3),
    cut("N", "受付の奥の監視員さんに\n頭を下げた", [wide(C, w=520, y=960, anim="bow")], bg=LB),
    cut("W", "昨日は本当に\nごめんなさい！", [wide(C, w=520, y=960, anim="bow")], bg=LB, marks=[mk("sweat", 760, 960, 110)], intonation=0.9),
    cut("J", "……いいんです\n黙ってた私が悪い", two(C, S), bg=LB, intonation=1.15, speed=1.1),
    cut("J", "娘さんの結婚式\n間に合わせましょう", [L(S, anim="nod")], bg=LB, bgBlur=True, intonation=1.2),
    cut("N", "それからは毎日\n温かい30分を歩いた", [WALK()], bg=PH, noChar=True, fx="sparkle"),
    cut("N", "そして迎えた\n娘の結婚式", [PR("pl_photo.png", w=700)], bg=HOME, bgBlur=True, noChar=True, fx="burstYellow", se=se("don-1.mp3", 0, 0.5)),
    cut("N", "杖を持たずに\n娘の隣を歩き切った", [L(Lg, anim="bounce")], fx="burstYellow", marks=[mk("sparkle", 860, 760, 130)], se=se("kira2.mp3", 0, 0.55)),
    cut("N", "式の翌日\n写真を持って戻った", [wide(Lg, x=300, y=980, w=440), PR("pl_photo.png", w=380, y=1000)], bg=LB, bgBlur=True),
    cut("W", "お兄さん！\n自分の足で歩けました！", [L(Lg, anim="bounce")], fx="burstYellow", se=se("heart2.mp3", 0, 0.5), intonation=1.4),
    cut("J", "よかった！\nでも今日も", [L(S)], bg=LB, bgBlur=True, intonation=1.2),
    cut("J", "あなたは\n30分で上がって", [L(S)], bg=LB, bgBlur=True, intonation=1.0, hold=0.3),
    cut("W", "えっ…？", [L(C)], bg=LB, bgBlur=True, marks=[mk("sweat", 820, 760, 110)]),
    cut("J", "冷える前に上がって\nロビーで写真見せて", [L(S, anim="nod")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)], se=se("heart2.mp3", 0.05, 0.45), intonation=1.25),
    cut("N", "30分で上がっては\n私を温める言葉だった", two(Lg, S, at=0.15, enter="pop"), bg=LB, fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], speed=1.2),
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
    "title": "何度通っても毎回私だけ「30分で上がって」と止める市民プール→怒って出ていった翌日、ロビーの張り紙には...",
    "storyTitle": ["ちょこっと日和", "30分の約束"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "後鬼"},
    "voiceNames": ["雀松朱司"],
    "bgm": BGM("hirusagari.mp3", "昼下がり気分", "KK", 4695),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "pmom", "type": "woman-50s", "others": ["pl"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"style": "vs", "quote": "あなたは\n30分で上がって", "other": "pl_kanshi.png", "hero": "pmom_angry.png", "prop": "pl_photo.png", "propW": 300, "hook": "翌日、ロビーの張り紙に…", "label": "何度通っても毎回", "bg": "blue"},
    "description": "来月は一人娘の結婚式。膝の手術から半年、杖なしでは10分も歩けない私は、市民プールで歩く練習を始めた。なのに監視員は毎回私だけ「30分で上がって」。怒って飛び出した翌日、ロビーに貼られていた一枚の張り紙とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "結婚式", "プール", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
