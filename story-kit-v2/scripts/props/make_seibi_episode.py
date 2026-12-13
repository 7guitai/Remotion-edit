"""「お前の車は一番最後だ」（seibi-chokotto-short）。一番最後の患者の構成をそのまま型にした再現版（Claude 執筆）。私＝mai_*（九州そら 16）、整備士＝男性作業員 sm_*（玄野武宏 11）、母＝kiku_*。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "seibi-chokotto-short"

KOTARO, SORIN = 16, 11  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "sb_bg.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "一番最後": "いちばんさいご",
    "38歳": "さんじゅうはっさい、",
    "介護": "かいご",
    "軽自動車": "けいじどうしゃ",
    "整備工場": "せいびこうじょう",
    "整備士": "せいびし",
    "廃業": "はいぎょう",
    "代金": "だいきん",
    "部品代": "ぶひんだい",
    "母ちゃん": "かあちゃん",
    "朝7時": "あさしちじ",
    "工場": "こうじょう",
    "私": "わたし",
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




HOME = "bg_jutaku_yoru.jpg"
PR = lambda src, w=760, y=820, **kw: P(src, 540, y, w, keep=True, **kw)
CAR = lambda **kw: P("sb_car.png", kw.pop("x", 540), kw.pop("y", 900), kw.pop("w", 760), keep=True, **kw)

slides = [
    cut("J", "お前の車は\n一番最後だ", two("mai_cry.png", "sm_angry.png", anim="none"), bg=PH,
        marks=[mk("sweat", 420, 960, 110)], se=se("text-impact3.mp3", 0, 0.6), intonation=0.75, pitch=-0.03),
    cut("W", "また\n私だけ…？", [L("mai_cry.png")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("tsukkomi-1.mp3", 0, 0.55), intonation=0.85),
    cut("N", "38歳\n母の介護で帰郷", [wide("mai_cry.png", y=900, w=600)], bg=HOME, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "毎朝 母を\nデイサービスへ送る", [wide("kiku_smile.png", x=760, y=920, w=520), wide("mai_smile.png", x=280, y=960, w=480)], bg=HOME, bgBlur=True),
    cut("N", "頼りは\n古い軽自動車", [CAR(enter="pop")], bg=HOME, bgBlur=True, noChar=True, fx="burstYellow", se=se("don-1.mp3", 0, 0.5)),
    cut("N", "ブレーキから\n嫌な音がする", [P("sb_car_bad.png", 540, 900, 760, keep=True)], bg=HOME, bgBlur=True, noChar=True, fx="burstRed", camera="shake", se=se("shock2.mp3", 0, 0.5)),
    cut("N", "母を乗せるのが\n怖くなった", [L("mai_cry.png")], fx="gloom", se=se("shock1.mp3", 0, 0.45)),
    cut("N", "町の小さな\n整備工場へ", [wide("mai_smile.png", x=280, y=1000, w=440)], bg=PH, se=se("papa1.mp3", 0, 0.45)),
    cut("N", "毎回ちゃんと\n予約してるのに", [wide("mai_smile.png", x=600, y=960, w=520)], bg=PH, bgBlur=True),
    cut("J", "次の車…\nお前のは最後だ", [L("sm_angry.png")], bg=PH, bgBlur=True, intonation=0.85),
    cut("N", "後から来た車が\n先に出ていく", [CAR(x=700, w=620), wide("mai_cry.png", x=260, y=1000, w=420)], bg=PH, bgBlur=True, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.55)),
    cut("W", "女だから\nなめられてる？", [L("mai_angry.png")], fx="gloom", marks=[mk("anger", 860, 780, 110)]),
    cut("N", "母の送迎は\n明日も朝7時", [wide("kiku_cry.png", x=700, y=920, w=520)], bg=HOME, bgBlur=True, se=se("shock2.mp3", 0, 0.4)),
    cut("N", "工場の前で\nまた私だけ待つ", [L("mai_cry.png")], fx="burstRed", se=se("gogogogo1.mp3", 0, 0.45)),
    cut("W", "どうして私だけ\nいつも最後！", [L("mai_angry.png", anim="shake")], fx="burstRed", camera="shake", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.06),
    cut("W", "もう二度と\n頼みません！", [L("mai_angry.png", x=540, y=560, w=1450, anim="shake")], fx="shuchu", fxColor="#b3121b", se=se("shock1.mp3", 0, 0.6), intonation=1.5, pitch=0.06),
    cut("N", "整備士は黙って\n油の手を拭いた", [wide("sm_cry.png", w=620, y=900)], bg=PH, bgBlur=True),
    cut("N", "鍵をひったくり\n家に帰った", [wide("mai_cry.png", x=760, y=960, w=480, enter="slideR")], bg=HOME, bgBlur=True, se=se("shock2.mp3", 0, 0.5)),
    cut("N", "車に乗ると\n助手席に一枚の紙", [PR("sb_memo.png", w=600, enter="drop")], bg=HOME, bgBlur=True, noChar=True, marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("surprise1.mp3", 0.1, 0.5)),
    cut("N", "ブレーキは\nすり減って限界", [PR("sb_memo.png", w=820)], bg=HOME, bgBlur=True, noChar=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("N", "部品を取り寄せ\n夜に交換済み", [PR("sb_memo.png", w=860)], bg=HOME, bgBlur=True, noChar=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "代金は\n部品代だけ", [PR("sb_memo.png", w=860)], bg=HOME, bgBlur=True, noChar=True, marks=[mk("sparkle", 880, 760, 130, at=0.2)], se=se("kira2.mp3", 0.05, 0.5)),
    cut("N", "裏返すと\n小さな字", [PR("sb_memo_ura.png", w=760, enter="drop")], bg=HOME, bgBlur=True, noChar=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "一番最後に\n一番長く見る", [PR("sb_memo_ura.png", w=880)], bg=HOME, bgBlur=True, noChar=True, flash=True, fx="sparkle", se=se("surprise1.mp3", 0, 0.55)),
    cut("W", "だから私だけ\n時間がかかった…", [L("mai_cry.png")], fx="gloom", flash=True, intonation=1.0, hold=0.3),
    cut("N", "謝れないまま\n夜が明けた", [wide("mai_cry.png", x=600, y=960, w=520)], bg=HOME, bgBlur=True),
    cut("N", "翌朝 謝りに\n行くと", [wide("mai_cry.png", x=720, y=960, w=480, enter="slideL")], bg=PH, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "シャッターに\n張り紙", [PR("sb_hari.png", w=640, enter="drop")], bg=PH, bgBlur=True, noChar=True, se=se("don-1.mp3", 0, 0.5)),
    cut("N", "年内で\n廃業します", [PR("sb_hari.png", w=800)], bg=PH, bgBlur=True, noChar=True, flash=True, fx="shuchu", fxColor="#1b1b1b", se=se("text-impact3.mp3", 0, 0.6)),
    cut("J", "…見たか", [wide("sm_cry.png", w=640, y=880, enter="slideR")], bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.4), intonation=0.9),
    cut("J", "俺も昔 お袋を\n毎朝送ってた", [L("sm_cry.png")], bg="bg_city_rain.jpg", bgBlur=True, past=True, intonation=1.0, speed=1.15),
    cut("J", "ブレーキの故障で\n事故を起こした", [L("sm_cry.png", anim="shake")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("shock2.mp3", 0, 0.4), intonation=0.95, speed=1.1, hold=0.3),
    cut("J", "同じ思いは\nさせたくなくてな", [L("sm_cry.png")], bg=PH, bgBlur=True, intonation=1.1, speed=1.15),
    cut("W", "私 そんな人に…", [L("mai_cry.png")], fx="gloom", intonation=1.0, hold=0.2),
    cut("W", "ひどいこと言って\nすみません", [wide("mai_cry.png", w=560, y=960, anim="bow")], bg=PH, marks=[mk("sweat", 760, 960, 110)], intonation=0.9),
    cut("J", "いや 黙ってた\n俺が悪い", two("mai_cry.png", "sm_smile.png"), bg=PH, intonation=1.15, speed=1.1),
    cut("N", "廃業の日\nもう一度預けた", [CAR(w=700)], bg=PH, bgBlur=True, noChar=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "母が助手席で\nいい音ねと笑った", [wide("kiku_laugh.png", x=700, y=920, w=520)], bg=HOME, bgBlur=True, marks=[mk("heart", 860, 820, 120, at=0.15)], se=se("heart2.mp3", 0.05, 0.45)),
    cut("J", "お前の車は――", [L("sm_smile.png")], bg=PH, bgBlur=True, intonation=1.0, hold=0.3),
    cut("J", "この工場の\n一番最後の車だ", [L("sm_laugh.png")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)], se=se("kira2.mp3", 0, 0.45), intonation=1.25),
    cut("J", "急がなくていい\nゆっくり帰れ", [L("sm_laugh.png", anim="nod")], bg=PH, bgBlur=True, se=se("heart2.mp3", 0.05, 0.45), intonation=1.2, speed=1.0),
    cut("N", "いちばん長く\n向き合う工場だった", two("mai_laugh.png", "sm_laugh.png", at=0.15, enter="pop"), bg=PH, fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], speed=1.2),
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
    "title": "予約しても毎回私の車だけ「一番最後だ」と後回しにする整備士→怒って帰った夜、助手席の紙に...",
    "storyTitle": ["ちょこっと日和", "一番最後の車"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "九州そら"},
    "voiceNames": ["玄野武宏"],
    "bgm": BGM("tegami_sayonara.mp3", "手紙のさよなら", "もっぴーさうんど", 1773),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "mai", "type": "woman-30s", "others": ["sm", "kiku"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"char": "mai_angry.png", "text": "なんで\n私だけ！？", "cap": "pink", "bg": "red", "mark": "anger"},
    "description": "母の介護で地元に戻った38歳。毎朝母を送る古い軽自動車のブレーキから嫌な音が――。なのに町の整備工場は、予約しても毎回私の車だけ「一番最後だ」。怒って鍵をひったくった夜、助手席に置かれていた一枚の紙とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "介護", "整備工場", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
