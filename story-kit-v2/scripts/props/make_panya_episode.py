"""「あなたには焼きたては売れない」（panya-chokotto-short）。一番最後の患者の型（Claude 執筆）。私＝ベビーカーのお母さん bmom_*（もち子さん 20）、店主＝パン職人 pn_man（白上虎太郎 12）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "panya-chokotto-short"

KOTARO, SORIN = 20, 12  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "pn_bg.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "焼きたて": "やきたて",
    "34歳": "さんじゅうよんさい、",
    "5歳": "ごさい",
    "卵": "たまご",
    "乳": "にゅう",
    "窯": "かま",
    "店主": "てんしゅ",
    "翌朝": "よくあさ",
    "毎朝5時": "まいあさごじ",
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






HOME = "bg_living.jpg"
SOTO = "bg_town_evening.jpg"
PR = lambda src, w=760, y=820, **kw: P(src, 540, y, w, keep=True, **kw)
H, A, C, Lg = "bmom_smile.png", "bmom_angry.png", "bmom_cry.png", "bmom_laugh.png"
M = "pn_man.png"

slides = [
    cut("J", "あなたには\n焼きたては売れない", two(C, M, anim="none"), bg=PH, marks=[mk("sweat", 420, 960, 110)], se=se("text-impact3.mp3", 0, 0.6), intonation=0.75, pitch=-0.03),
    cut("W", "えっ…また\n私だけ！？", [L(C)], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("tsukkomi-1.mp3", 0, 0.55), intonation=0.9),
    cut("N", "34歳\n5歳の息子の母", [wide(H, w=600, y=920)], bg=HOME, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "息子は卵と乳の\nアレルギー", [L(C)], bg=HOME, bgBlur=True, fx="gloom"),
    cut("N", "友だちと同じパンを\n食べたことがない", [PR("pn_set.png", w=700)], bg=HOME, bgBlur=True, noChar=True, se=se("shock1.mp3", 0, 0.4)),
    cut("N", "来週の土曜は\n息子の誕生日", [L(Lg, anim="bounce")], fx="burstYellow", marks=[mk("heart", 860, 820, 120)], se=se("don-1.mp3", 0, 0.5)),
    cut("W", "一度でいいから\n焼きたてを食べさせたい", [L(H)], bg=SOTO, bgBlur=True, intonation=1.2),
    cut("N", "町で評判の\n小さなパン屋へ通った", [wide(H, x=540, y=960, w=560)], bg=PH, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "なのに店主は\n毎回こう言う", [wide(M, w=520, y=900)], bg=PH, bgBlur=True),
    cut("J", "焼きたての棚は\nあなたは駄目だ", [L(M)], bg=PH, bgBlur=True, intonation=0.8, se=se("text-impact3.mp3", 0, 0.45)),
    cut("N", "渡されるのは\n翌朝渡しの冷めたパン", [PR("pn_tag.png", w=640, enter="drop")], bg=PH, bgBlur=True, noChar=True, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.5)),
    cut("N", "他のお客さんは\n焼きたてを買っていく", [PR("pn_set.png", w=700)], bg=PH, bgBlur=True, noChar=True),
    cut("W", "どうして\n私だけ…", [L(A)], fx="gloom", marks=[mk("anger", 860, 780, 110)]),
    cut("N", "しかも受け取りは\n毎回 朝7時", [wide(C, x=540, y=960, w=520)], bg=SOTO, bgBlur=True),
    cut("W", "ベビーカーで朝早く\n来るのは大変なのに", [L(C)], bg=SOTO, bgBlur=True),
    cut("N", "誕生日まで\nあと3日", [wide(C, x=540, y=960, w=520)], bg=HOME, bgBlur=True, se=se("gogogogo1.mp3", 0, 0.45)),
    cut("W", "誕生日だけは\n焼きたてを…", [L(H)], bg=PH, bgBlur=True),
    cut("J", "あなたには\n焼きたては売れない", [L(M)], bg=PH, bgBlur=True, intonation=0.75, se=se("text-impact3.mp3", 0, 0.5)),
    cut("N", "張り詰めた糸が\n切れた", [L(A)], fx="burstRed", se=se("shock1.mp3", 0, 0.5)),
    cut("W", "いい加減に\nしてください！", [L(A, anim="shake")], fx="burstRed", camera="shake", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.06),
    cut("W", "子連れだからって\n冷めたパンですか！", [L(A, anim="shake")], fx="shuchu", fxColor="#b3121b", intonation=1.5, pitch=0.05),
    cut("W", "息子の誕生日\nなんですよ！", [L(A, x=540, y=560, w=1450, anim="shake")], fx="shuchu", fxColor="#b3121b", se=se("shock1.mp3", 0, 0.6), intonation=1.5, pitch=0.06),
    cut("N", "店の中が\nしんと静まる", [wide(M, w=520, y=900)], bg=PH, bgBlur=True, fx="gloom"),
    cut("J", "……いや\nそれは", [L(M)], bg=PH, bgBlur=True, intonation=0.9),
    cut("W", "もう\n来ません！", [L(A, anim="shake")], fx="burstRed", se=se("shock1.mp3", 0, 0.6), intonation=1.5),
    cut("N", "ベビーカーを押して\n店を飛び出した", [wide(C, x=760, y=960, w=480, enter="slideR")], bg=SOTO, bgBlur=True, se=se("shock2.mp3", 0, 0.5)),
    cut("N", "翌日 予約を\n取り消しに行くと", [wide(C, x=540, y=960, w=520)], bg=SOTO, bgBlur=True),
    cut("N", "入口のガラスに\n1枚の張り紙", [PR("pn_hari.png", w=600, enter="drop")], bg=SOTO, bgBlur=True, noChar=True, marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("don-1.mp3", 0, 0.5)),
    cut("N", "焼きたての棚は\n卵と乳の生地と同じ窯", [PR("pn_hari.png", w=800)], bg=SOTO, bgBlur=True, noChar=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("N", "アレルギーの子の分は\n毎朝5時に窯を洗い", [PR("pn_hari.png", w=860)], bg=SOTO, bgBlur=True, noChar=True, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.55)),
    cut("N", "別に焼いています", [PR("pn_hari.png", w=880)], bg=SOTO, bgBlur=True, noChar=True, fx="sparkle", se=se("kira2.mp3", 0.05, 0.5)),
    cut("W", "……っ！", [L(C)], fx="shuchu", fxColor="#1b1b1b", flash=True, se=se("surprise1.mp3", 0, 0.5), hold=0.3),
    cut("N", "初めて来た日\n息子のアレルギーを話した", [wide(C, w=520, y=960)], bg=PH, bgBlur=True, past=True),
    cut("N", "朝7時の受け取りは\n焼き上がりの時間だった", [PR("pn_tag.png", w=640)], bg=PH, bgBlur=True, noChar=True, past=True),
    cut("N", "店のドアを開け\n頭を下げた", [wide(C, w=520, y=960, anim="bow")], bg=PH),
    cut("W", "昨日は本当に\nごめんなさい！", [wide(C, w=520, y=960, anim="bow")], bg=PH, marks=[mk("sweat", 760, 960, 110)], intonation=0.9),
    cut("J", "……いや\n黙ってた俺が悪い", two(C, M), bg=PH, intonation=1.15, speed=1.1),
    cut("J", "うちの娘も\nアレルギーだった", [L(M)], bg=HOME, bgBlur=True, past=True, intonation=1.05),
    cut("J", "店のパンを一度も\n食べさせてやれなくてな", [L(M)], bg=HOME, bgBlur=True, past=True, intonation=1.05, hold=0.3),
    cut("W", "店主さん…", [L(C)], fx="gloom", flash=True, hold=0.2),
    cut("N", "そして\n誕生日の朝7時", [wide(H, w=560, y=940)], bg=PH, fx="burstYellow", se=se("don-1.mp3", 0, 0.5)),
    cut("J", "あなたには\n焼きたては売れない", [L(M)], bg=PH, bgBlur=True, intonation=1.0, hold=0.3),
    cut("W", "えっ…\n今日も？", [L(C)], bg=PH, bgBlur=True, marks=[mk("sweat", 820, 760, 110)]),
    cut("J", "これは売り物じゃない\n息子さんへの贈り物だ", [PR("pn_kame.png", w=620, enter="pop")], bg=PH, bgBlur=True, noChar=True, fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)], se=se("heart2.mp3", 0.05, 0.45), intonation=1.25),
    cut("N", "息子は湯気の立つパンを\n両手で食べた", [L(Lg, anim="bounce")], bg=HOME, fx="sparkle", se=se("kira2.mp3", 0, 0.5)),
    cut("N", "売れない焼きたては\n一番あたたかいパンだった", two(Lg, M, at=0.15, enter="pop"), bg=PH, fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], speed=1.15),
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
    "title": "何度通っても私だけ「焼きたては売れない」と断るパン屋→怒って出ていった翌日、入口の張り紙には...",
    "storyTitle": ["ちょこっと日和", "売れない焼きたて"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "もち子さん"},
    "voiceNames": ["白上虎太郎"],
    "bgm": BGM("haru_kitchen.mp3", "春のキッチン", "もっぴーさうんど", 2881),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "bmom", "type": "woman-30s", "others": ["pn"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"style": "vs", "quote": "あなたには\n焼きたては売れない", "other": "pn_man.png", "hero": "bmom_angry.png", "prop": "pn_tag.png", "propW": 300, "hook": "翌日、入口の張り紙に…", "label": "何度通っても私だけ", "bg": "green"},
    "description": "5歳の息子は卵と乳のアレルギー。誕生日に一度でいいから焼きたてのパンを食べさせたいのに、評判のパン屋の店主は私にだけ「焼きたては売れない」。怒って店を飛び出した翌日、入口に貼られていた一枚の張り紙とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "パン屋", "子育て", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
