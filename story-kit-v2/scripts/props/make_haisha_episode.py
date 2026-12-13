"""「あなたは一番古い椅子だ」（haisha-chokotto-short）。一番最後の患者の型の再現版（Gemini 7.29）。私＝スーツ女性 sw2_*（冥鳴ひまり 14）、院長＝isha_*（青山龍星 13）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "haisha-chokotto-short"

KOTARO, SORIN = 14, 13  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "hs_bg.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "一番古い": "いちばんふるい",
    "32歳": "さんじゅうにさい、",
    "事務職": "じむしょく",
    "最終面接": "さいしゅうめんせつ",
    "歯ぎしり": "はぎしり",
    "奥歯": "おくば",
    "顎": "あご",
    "診察台": "しんさつだい",
    "5番台": "ごばんだい",
    "旧型": "きゅうがた",
    "1ミリ": "いちミリ",
    "院長": "いんちょう",
    "診察券": "しんさつけん",
    "紹介状": "しょうかいじょう",
    "採用通知": "さいようつうち",
    "医院": "いいん",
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






HOME = "bg_living.jpg"
OFF = "bg_office.jpg"
SOTO = "bg_town_evening.jpg"
PR = lambda src, w=760, y=820, **kw: P(src, 540, y, w, keep=True, **kw)
H, A, C, Lg = "sw2_smile.png", "sw2_angry.png", "sw2_cry.png", "sw2_laugh.png"

slides = [
    cut("J", "あなたは\n一番古い椅子だ", two(C, "isha_think.png", anim="none"), bg=PH,
        marks=[mk("sweat", 420, 960, 110)], se=se("text-impact3.mp3", 0, 0.6), intonation=0.75, pitch=-0.03),
    cut("W", "えっ…また\n私だけ！？", [L(C)], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("tsukkomi-1.mp3", 0, 0.55), intonation=0.9),
    cut("N", "32歳\n事務職の私", [wide(H, y=900, w=600)], bg=OFF, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "来週は憧れの会社の\n最終面接", [wide(H, x=540, y=940, w=560)], bg=OFF, bgBlur=True, fx="burstYellow", se=se("don-1.mp3", 0, 0.5)),
    cut("N", "これで落ちたら\nもう後がない", [L(C)], fx="gloom", se=se("shock1.mp3", 0, 0.45)),
    cut("N", "プレッシャーで\n歯ぎしりが悪化", [wide(C, x=540, y=960, w=520)], bg=HOME, bgBlur=True, fx="burstRed", camera="shake", se=se("shock2.mp3", 0, 0.5)),
    cut("N", "口を開けるたび\n顎に激痛が走る", [L(C, anim="shake")], fx="burstRed", camera="shake", se=se("gogogogo1.mp3", 0, 0.45)),
    cut("W", "面接までに\n治さないと…", [L(C)], bg=HOME, bgBlur=True),
    cut("N", "駆け込んだのは\n近所の古い歯医者", [P("hs_build.png", 540, 900, 700, keep=True, enter="pop")], bg=SOTO, bgBlur=True, noChar=True, se=se("papa1.mp3", 0, 0.45)),
    cut("N", "最新式の診察台が\n4台並んでいる", [P("hs_chiryo.png", 540, 900, 720, keep=True)], bg=PH, bgBlur=True, noChar=True),
    cut("N", "一番奥にだけ\n黄ばんだ古い椅子", [P("hs_old.png", 540, 900, 700, keep=True, enter="drop")], bg=PH, bgBlur=True, noChar=True, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.5)),
    cut("J", "はい次の方\n奥の5番台へ", [L("isha_smile.png")], bg=PH, bgBlur=True),
    cut("W", "予約したのに\nまたあそこですか？", [L(C)], bg=PH, bgBlur=True, marks=[mk("sweat", 820, 760, 110)]),
    cut("J", "君はあそこだ\nさあ座って", [L("isha_think.png")], bg=PH, bgBlur=True, intonation=0.85),
    cut("N", "他の患者さんは\nみんな綺麗な最新台", [P("hs_chiryo.png", 700, 900, 600, keep=True), wide(C, x=240, y=1000, w=420)], bg=PH, bgBlur=True),
    cut("N", "私だけ毎回\nギシギシ鳴る椅子", [P("hs_old.png", 540, 900, 700, keep=True, anim="shake")], bg=PH, bgBlur=True, noChar=True, camera="shake", se=se("shock2.mp3", 0, 0.4)),
    cut("N", "毎回座る前に10分\n院長がネジを回す", [wide("isha_think.png", x=320, y=920, w=520), P("hs_old.png", 800, 980, 440, keep=True)], bg=PH, bgBlur=True),
    cut("W", "いい加減\n新しくていいのに…", [L(A)], fx="gloom", marks=[mk("anger", 860, 780, 110)]),
    cut("N", "面接まであと5日\n痛みは少し減った", [wide(H, x=540, y=960, w=520)], bg=HOME, bgBlur=True),
    cut("N", "この日も予約したのに\n30分待たされた", [wide(A, x=540, y=960, w=520)], bg=PH, bgBlur=True, se=se("gogogogo1.mp3", 0, 0.45)),
    cut("J", "あなたは\n一番古い椅子だ", [L("isha_think.png")], bg=PH, bgBlur=True, intonation=0.75, se=se("text-impact3.mp3", 0, 0.5)),
    cut("N", "私の中で\nついに何かが切れた", [L(A)], fx="burstRed", se=se("shock1.mp3", 0, 0.5)),
    cut("W", "いい加減に\nしてください！", [L(A, anim="shake")], fx="burstRed", camera="shake", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.06),
    cut("W", "毎回予約してるのに\nなんで私だけ！", [L(A, anim="shake")], fx="shuchu", fxColor="#b3121b", intonation=1.5, pitch=0.05),
    cut("W", "ボロい椅子に回して\n見下してるんですか！", [L(A, x=540, y=560, w=1450, anim="shake")], fx="shuchu", fxColor="#b3121b", se=se("shock1.mp3", 0, 0.6), intonation=1.5, pitch=0.06),
    cut("N", "待合室が\nシーンと静まり返る", [wide("isha_surprise.png", w=600, y=900)], bg=PH, bgBlur=True, fx="gloom"),
    cut("J", "……いや\nそれは", [L("isha_surprise.png")], bg=PH, bgBlur=True, intonation=0.9),
    cut("W", "もう来ません！\n別の病院に行きます！", [L(A, anim="shake")], fx="burstRed", se=se("shock1.mp3", 0, 0.6), intonation=1.5),
    cut("N", "診察券を叩きつけ\n医院を飛び出した", [wide(C, x=760, y=960, w=480, enter="slideR")], bg=SOTO, bgBlur=True, se=se("shock2.mp3", 0, 0.5)),
    cut("N", "けれど翌日\n痛む顎を押さえて", [wide(C, x=540, y=960, w=520)], bg=HOME, bgBlur=True),
    cut("N", "紹介状をもらいに\n仕方なく医院へ", [wide(C, x=300, y=1000, w=420), P("hs_build.png", 760, 860, 520, keep=True)], bg=SOTO, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "入口のガラスに\n1枚の張り紙", [PR("hs_hari.png", w=600, enter="drop")], bg=SOTO, bgBlur=True, noChar=True, marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("don-1.mp3", 0, 0.5)),
    cut("N", "5番台の旧型チェア\n撤去見送りのお知らせ", [PR("hs_hari.png", w=760)], bg=SOTO, bgBlur=True, noChar=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("N", "部品供給終了で\n廃棄予定でしたが", [PR("hs_hari.png", w=800)], bg=SOTO, bgBlur=True, noChar=True),
    cut("N", "角度を1ミリ単位で\n手動調整できる唯一の台", [PR("hs_hari.png", w=860)], bg=SOTO, bgBlur=True, noChar=True, fx="sparkle", se=se("kira2.mp3", 0.05, 0.5)),
    cut("N", "顎の痛みが強い方の\n負担を減らすため", [PR("hs_hari.png", w=860)], bg=SOTO, bgBlur=True, noChar=True),
    cut("N", "毎朝の手動点検で\n開始が遅れる場合あり", [PR("hs_hari.png", w=880)], bg=SOTO, bgBlur=True, noChar=True, flash=True, se=se("surprise1.mp3", 0, 0.55)),
    cut("N", "お待たせする事\nどうかご容赦ください", [PR("hs_hari.png", w=880)], bg=SOTO, bgBlur=True, noChar=True),
    cut("W", "……っ！", [L(C)], fx="shuchu", fxColor="#1b1b1b", flash=True, se=se("surprise1.mp3", 0, 0.5), hold=0.3),
    cut("N", "毎回10分いじってた\nあの時間も", [wide("isha_think.png", w=620, y=900)], bg=PH, bgBlur=True, past=True),
    cut("N", "毎朝の早出も\n全部 私のためだった", [L(C)], fx="gloom", flash=True, hold=0.3),
    cut("N", "震える手でドアを開け\n頭を下げた", [wide(C, w=560, y=960, anim="bow")], bg=PH),
    cut("W", "先生 昨日は\nごめんなさい！", [wide(C, w=560, y=960, anim="bow")], bg=PH, marks=[mk("sweat", 760, 960, 110)], intonation=0.9),
    cut("J", "……いいんだ\n黙ってた私が悪い", two(C, "isha_smile.png"), bg=PH, intonation=1.15, speed=1.1),
    cut("J", "面接近いんだろ\nしっかり治すぞ", [L("isha_laugh.png", anim="nod")], bg=PH, bgBlur=True, intonation=1.2),
    cut("N", "そして迎えた\n最終面接の日", [wide(H, w=580, y=940)], bg=OFF, bgBlur=True, fx="burstYellow", se=se("don-1.mp3", 0, 0.5)),
    cut("N", "顎の痛みは消え\n笑顔で話し切れた", [L(Lg)], bg=OFF, bgBlur=True, fx="sparkle"),
    cut("N", "1週間後\n届いた採用通知", [PR("hs_saiyo.png", w=760, enter="drop")], bg=HOME, bgBlur=True, noChar=True, flash=True, fx="burstYellow", se=se("kira2.mp3", 0, 0.55)),
    cut("N", "お礼を言いに\nあの歯医者へ", [wide(Lg, x=300, y=1000, w=420), P("hs_build.png", 760, 860, 520, keep=True)], bg=SOTO, bgBlur=True),
    cut("W", "先生！\n受かりました！", [L(Lg, anim="bounce")], fx="burstYellow", marks=[mk("sparkle", 860, 760, 130)], se=se("heart2.mp3", 0, 0.5), intonation=1.4),
    cut("J", "おお そうか！\nなら座れ", [L("isha_laugh.png")], bg=PH, bgBlur=True, intonation=1.3),
    cut("J", "あなたは\n一番古い椅子だ", [L("isha_smile.png")], bg=PH, bgBlur=True, intonation=1.0, hold=0.3),
    cut("W", "えっ…先生？", [L(C)], bg=PH, bgBlur=True, marks=[mk("sweat", 820, 760, 110)]),
    cut("J", "祝いのクリーニングだ\nもう痛まない角度でな", [L("isha_laugh.png", anim="nod")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)], se=se("heart2.mp3", 0.05, 0.45), intonation=1.2),
    cut("N", "一番古い椅子は\n一番優しい席だった", two(Lg, "isha_laugh.png", at=0.15, enter="pop"), bg=PH, fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], speed=1.2),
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
    "title": "予約しても毎回私だけ「一番古い椅子」に回す歯医者→怒って出ていった翌日、入口の張り紙には...",
    "storyTitle": ["ちょこっと日和", "一番古い椅子"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "冥鳴ひまり"},
    "voiceNames": ["青山龍星"],
    "bgm": BGM("itsukanoyume.mp3", "いつかの夢", "稿屋 隆", 78),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "sw2", "type": "woman-30s", "others": ["isha"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"char": "sw2_angry.png", "text": "なんで\n私だけ！？", "cap": "pink", "bg": "red", "mark": "anger"},
    "description": "32歳、事務職。来週は憧れの会社の最終面接なのに、歯ぎしりで顎と奥歯に激痛が――。駆け込んだ近所の歯医者は、予約しても毎回私だけ一番奥の黄ばんだ古い椅子。怒って診察券を叩きつけた翌日、入口のガラスに貼られていた一枚の張り紙とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "歯医者", "面接", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
