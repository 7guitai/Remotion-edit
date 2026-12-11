"""「予約できない客」（biyo-chokotto-short）の台本 JSON を作る。2026-12-13 公開用。

  .venv/bin/python scripts/props/make_biyo_episode.py && .venv/bin/python scripts/jiwatto.py biyo-chokotto-short

台本は Gemini（agy-ask・Neon）が「一番最後の患者」の型で書き、第三者採点 7.0 → Gemini の修正案（設定のリアリティ）を入れた版。
主人公＝38 歳で再就職を目指す母（いらすとや「ベビーカーを押すお母さんの表情イラスト『喜怒哀楽』」bmom_*・全身でベビーカー）、
店長＝「いろいろな表情の紙に何かを書く人（男性）」biyo_*（予約帳に書く）。
背景は Gemini の画像生成（人物なし・文字なし）：biyo_bg1.jpg（店内）、biyo_bg2.jpg（受付）。小物は make_biyo_props.py。
声：私（ナレと私）＝春日部つむぎ 8、店長＝玄野武宏 11。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "biyo-chokotto-short"

TSUMUGI, KURONO = 8, 11
ROLE = {
    "N": ("navy", TSUMUGI),
    "W": ("pink", TSUMUGI),
    "M": ("green", KURONO),
}
SALON = "biyo_bg1.jpg"
UKE = "biyo_bg2.jpg"
HOME = "bg_living.jpg"

READ = {
    "38歳": "さんじゅうはっさい",
    "再就職": "さいしゅうしょく、",
    "3年": "さんねん",
    "3日前": "みっかまえ",
    "最終面接": "さいしゅうめんせつ",
    "伸びた": "のびた",
    "当日": "とうじつ",
    "取消": "とりけし",
    "3千円": "さんぜんえん",
    "12時": "じゅうにじ",
    "10分": "じゅっぷん",
    "子持ち": "こもち",
    "本部": "ほんぶ",
    "靴": "くつ",
    "付箋": "ふせん",
    "隅": "すみ",
    "鉛筆": "えんぴつ",
    "佐藤様": "さとうさま",
    "昼過ぎ": "ひるすぎ",
    "扉": "とびら",
    "手つかず": "てつかず",
        "店長": "てんちょう",
    "世界一": "せかいいち",
    "翌朝": "よくあさ",
    "一週間後": "いっしゅうかんご、",
    "娘": "むすめ",
    "私": "わたし",
    "俺": "おれ",
}


def L(src, x=540, y=640, w=1000, **kw):
    return {"src": src, "x": x, "y": y, "w": w, **kw}


def P(src, x, y, w, **kw):
    return {"src": src, "x": x, "y": y, "w": w, "outline": False, **kw}


def face(src, **kw):  # 店長の顔のアップ
    return L(src, x=560, y=640, w=1250, **kw)


def bust(src, **kw):  # 店長（机で書いている上半身）
    return L(src, x=540, y=720, w=960, **kw)


def pface(src, **kw):  # 私（ベビーカーごとの全身絵）の上半身アップ
    return L(src, x=540, y=600, w=1400, **kw)


def full(src, x=420, y=700, w=480, **kw):  # 私の全身（ベビーカーごと）
    return L(src, x=x, y=y, w=w, **kw)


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
    if spk != TSUMUGI:
        c["speaker"] = spk
    if role == "M":
        c.setdefault("intonation", 1.1)
    c.update(kw)
    return c


BOOK = lambda **kw: P("biyo_book.png", kw.pop("x", 540), kw.pop("y", 820), kw.pop("w", 1000), **kw)
BOOK_TOP = lambda **kw: P("biyo_book_top.png", kw.pop("x", 540), kw.pop("y", 900), kw.pop("w", 1000), **kw)

slides = [
    # ---- A：理不尽（0 フレーム目＝受付で予約を断る店長と、ベビーカーの私）
    cut("M", "予約はもう\n受けられません",
        [full("bmom_cry.png", x=310, y=700, w=470, anim="none"), L("biyo_smile.png", x=790, y=900, w=560, anim="none")],
        bg=UKE, marks=[mk("sweat", 430, 760, 110)], se=se("don-1.mp3", 0, 0.5), zoom="in", intonation=0.7, pitch=-0.03),
    cut("W", "面接3日前なのに\nまた私だけ拒否…", [pface("bmom_cry.png")], fx="gloom",
        marks=[mk("gloomLines", 250, 760, 120)], se=se("shock1.mp3", 0, 0.45), intonation=0.85),
    cut("N", "38歳で再就職\nブランクは3年", [full("bmom_smile.png", x=540, y=720, w=470, anim="none")], bg=HOME, bgBlur=True, zoom="left"),
    cut("N", "やっと届いた\n最終面接の案内", [full("bmom_laugh.png", x=540, y=720, w=470, anim="hop")], bg=HOME, bgBlur=True,
        marks=[mk("sparkle", 820, 900, 130, at=0.15)], se=se("kira2.mp3", 0, 0.45), zoom="in"),
    cut("N", "伸びた髪を切りに\n駅前の美容室へ", [full("bmom_smile.png", x=700, y=760, w=430, anim="none", enter="slideL")], bg=SALON,
        se=se("papa1.mp3", 0, 0.4), zoom="right"),
    cut("N", "先月 娘の熱で\n当日キャンセルした", [pface("bmom_cry.png", anim="nod")], fx="gloom",
        marks=[mk("sweat", 860, 760, 120)], se=se("shock2.mp3", 0, 0.35)),
    cut("N", "それから電話しても\n予約が取れない", [full("bmom_angry.png", x=540, y=720, w=470, anim="none")], bg=HOME, bgBlur=True,
        marks=[mk("word", 820, 1150, 120, text="プツッ", at=0.2)], se=se("don-1.mp3", 0.15, 0.5), zoom="in"),
    cut("M", "予約はちょっと…\n空いてたらどうぞ", [bust("biyo_cry.png", anim="none")], bg=UKE, bgBlur=True,
        marks=[mk("sweat", 820, 800, 110)], intonation=0.8),
    cut("N", "目の前で他の人は\n予約していくのに", [BOOK_TOP(enter="pop"), L("biyo_smile.png", x=800, y=1180, w=380, at=0.2, enter="slideR")],
        bg=UKE, bgBlur=True, se=se("don-1.mp3", 0, 0.45), zoom="left"),
    cut("W", "私だけ嫌われた…\nでも行くしかない", [pface("bmom_cry.png")], fx="gloom",
        marks=[mk("gloomLines", 250, 760, 120)], se=se("shock1.mp3", 0, 0.45), intonation=0.85),
    # ---- 面接の 3 日前・爆発
    cut("N", "面接3日前の昼\n娘を連れて店へ", [full("bmom_smile.png", x=540, y=720, w=470, anim="hop")], bg=SALON,
        se=se("papa1.mp3", 0, 0.4), zoom="in"),
    cut("W", "今日だけ\nお願いできますか", [full("bmom_smile.png", x=320, y=720, w=440, anim="nod"),
                                     L("biyo_cry.png", x=790, y=900, w=540, at=0.2, enter="slideR")], bg=UKE, intonation=1.15),
    cut("M", "今はちょっと\n手が離せない", [face("biyo_cry.png", anim="none")], fx="gloom",
        marks=[mk("sweat", 860, 820, 120)], se=se("don-1.mp3", 0, 0.5), intonation=0.85, speed=1.2),
    cut("N", "時計はまだ11時半\n待合はガラガラ", [P("biyo_book_top.png", 540, 860, 1000)], bg=SALON, bgBlur=True,
        marks=[mk("exclaim", 880, 860, 150, at=0.2)], se=se("surprise1.mp3", 0.15, 0.5), zoom="right"),
    cut("W", "子持ちは迷惑って\nことですよね…", [pface("bmom_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 880, 760, 150)], se=se("tsukkomi-1.mp3", 0, 0.65), intonation=1.45, pitch=0.04, speed=1.2),
    cut("M", "今は無理なんだ\n12時に来てくれ", [bust("biyo_cry.png", anim="shake")], bg=UKE, bgBlur=True,
        marks=[mk("sweat", 820, 800, 120)], intonation=1.2, speed=1.3),
    cut("W", "もう結構です！\n二度と来ません！", [L("bmom_angry.png", x=540, y=560, w=1650, anim="shake")], fx="shuchu", fxColor="#b3121b",
        se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.05, speed=1.2, camera="shake"),
    cut("N", "娘の靴を忘れたまま\n店を飛び出した", [P("baby_shoes.png", 540, 900, 620, enter="drop"),
                                       full("bmom_cry.png", x=820, y=960, w=330, at=0.25, enter="slideR")], bg=UKE, bgBlur=True,
        se=se("shock2.mp3", 0, 0.5)),
    # ---- B：真相（私が自分で見つける）
    cut("N", "昼過ぎ 取りに戻り\nそっと扉を開けた", [full("bmom_cry.png", x=760, y=860, w=380, anim="none", enter="slideL")], bg=SALON,
        se=se("papa1.mp3", 0, 0.4), zoom="in"),
    cut("N", "店長は奥で電話中\n受付に予約帳", [BOOK(enter="fade")], bg=UKE, bgBlur=True, zoom="in"),
    cut("N", "毎日12時の欄に\n鉛筆で佐藤様", [P("biyo_book.png", 540, 640, 1900), P("ring_red.png", 540, 1000, 380, at=0.25, enter="pop")],
        bg=UKE, bgBlur=True, flash=True, se=se("text-impact3.mp3", 0, 0.6), zoom="in"),
    cut("W", "えっ…！？\n全部 私の名前", [pface("bmom_cry.png")], fx="shuchu", fxColor="#1b1b1b", flash=True,
        se=se("surprise1.mp3", 0, 0.55), intonation=1.3, hold=0.4),
    cut("N", "横には本部の規定\n当日取消3千円", [P("biyo_rule.png", 540, 800, 820, enter="drop")], bg=UKE, bgBlur=True,
        marks=[mk("exclaim", 900, 820, 150, at=0.2)], se=se("don-1.mp3", 0, 0.5)),
    cut("N", "隅の付箋には\n予約にしない", [P("biyo_fusen.png", 540, 800, 700, enter="pop", rot=-4)], bg=UKE, bgBlur=True,
        marks=[mk("sparkle", 860, 820, 130, at=0.2)], se=se("kira2.mp3", 0.05, 0.5), zoom="right"),
    cut("N", "奥の机には\n手つかずのパン", [P("pan_tetsukazu.png", 540, 860, 640, enter="fade")], bg=SALON, bgBlur=True,
        se=se("papa1.mp3", 0, 0.4), zoom="in"),
    cut("W", "私のため毎日\n昼を空けてた…", [pface("bmom_cry.png")], fx="gloom", flash=True,
        se=se("surprise1.mp3", 0, 0.5), intonation=1.0, hold=0.4),
    cut("M", "あ…\n戻ってきたのか", [bust("biyo_smile.png", anim="none", enter="slideR")], bg=UKE, bgBlur=True,
        se=se("don-1.mp3", 0, 0.4), intonation=1.0),
    cut("W", "どうして\n黙ってたんですか", [pface("bmom_cry.png", anim="shake")], fx="gloom", intonation=1.1),
    cut("M", "予約しなけりゃ\n取消料は出ない", [bust("biyo_smile.png", anim="nod")], bg=UKE, bgBlur=True, intonation=1.2, speed=1.2),
    cut("M", "急な熱でも\n誰にも謝らずにすむ", [BOOK(w=900, y=860), L("biyo_smile.png", x=820, y=1220, w=340, at=0.2, enter="pop")],
        bg=UKE, bgBlur=True, intonation=1.2, speed=1.2),
    cut("M", "俺も昔 娘の熱で\n何度も頭を下げた", [bust("biyo_cry.png")], bg="bg_city_rain.jpg", bgBlur=True, past=True,
        intonation=1.0, speed=1.15),
    cut("M", "あんな思いだけは\nさせたくなくて", [face("biyo_cry.png", anim="shake")], fx="gloom",
        marks=[mk("gloomLines", 250, 760, 120)], se=se("shock2.mp3", 0, 0.4), intonation=0.95, speed=1.1, hold=0.4),
    cut("N", "こらえていた涙が\n一気にあふれた", [pface("bmom_cry.png")], fx="gloom", se=se("shock2.mp3", 0, 0.35)),
    cut("W", "ひどいこと言って\nごめんなさい", [full("bmom_cry.png", x=540, y=720, w=470, anim="bow")], bg=SALON,
        marks=[mk("sweat", 760, 760, 110)], intonation=0.9, speed=1.05, hold=0.3),
    # ---- C：二つ目の山・回収
    cut("M", "ほら座って\n面接用に切ろう", [L("biyo_laugh.png", x=540, y=720, w=900, anim="nod")], bg=SALON, bgBlur=True,
        se=se("kira2.mp3", 0, 0.45), intonation=1.3),
    cut("N", "鏡の中の私が\n3年ぶりに笑ってた", [full("bmom_laugh.png", x=540, y=720, w=470, anim="hop")], bg=SALON,
        fx="sparkle", marks=[mk("sparkle", 830, 880, 130, at=0.15)], se=se("correct2.mp3", 0, 0.45)),
    cut("N", "一週間後\n採用の電話が鳴った", [pface("bmom_laugh.png", anim="hop")], fx="burstYellow",
        marks=[mk("word", 820, 1250, 140, text="やった！", at=0.2)], se=se("correct2.mp3", 0, 0.5), intonation=1.3),
    cut("W", "店長！ 来週の\n予約をお願いします", [full("bmom_laugh.png", x=320, y=720, w=440, anim="none"),
                                         L("biyo_laugh.png", x=790, y=900, w=540, at=0.15, enter="pop")], bg=UKE,
        intonation=1.35),
    cut("M", "予約はもう\n受けられません", [bust("biyo_laugh.png", anim="nod")], bg=UKE, bgBlur=True,
        se=se("kira2.mp3", 0, 0.45), intonation=1.35, pitch=0.02, speed=1.0, hold=0.2),
    cut("M", "しんどい日の12時\nいつでもおいで", [face("biyo_laugh.png")], fx="burstYellow",
        marks=[mk("heart", 860, 820, 130, at=0.15)], se=se("heart2.mp3", 0.05, 0.45), intonation=1.3, speed=1.0),
    cut("N", "世界一あたたかい\n予約拒否だった",
        [full("bmom_laugh.png", x=310, y=700, w=470), L("biyo_laugh.png", x=790, y=900, w=540, at=0.15, enter="pop")],
        bg=SALON, fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], speed=1.2),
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
    "title": "子連れの私だけ予約を受けない美容室の店長→面接3日前に怒鳴って飛び出した結果...",
    "storyTitle": ["ちょこっと日和", "予約できない客"],
    "voice": {"speaker": TSUMUGI, "speed": 1.3, "name": "春日部つむぎ"},
    "voiceNames": ["玄野武宏"],
    "bgm": BGM("morning_sharou.mp3", "Morning", "しゃろう", 2445),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや（一部の背景は画像生成AIで作成）"}},
    "cast": {"protagonist": "bmom", "type": "mother-30s", "others": ["biyo"], "firstFrame": "scene",
             "thumbAt": 0.0, "generated": ["biyo_bg1.jpg", "biyo_bg2.jpg"]},
    "description": "38歳、3年ぶりの再就職。やっと届いた最終面接の案内。なのに駅前の美容室の店長は、子連れの私の予約だけ受けてくれない。面接3日前、ついに声を荒げて店を飛び出し――。\n忘れ物を取りに戻った昼過ぎ、受付の予約帳で見たものとは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "美容室", "ママ", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
n = sum(len(s["speech"]) for s in slides)
print(out.relative_to(ROOT), len(slides), "カット", n, "字（読み上げ）", sum(1 for s in slides if s.get("se")), "カットに効果音")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
