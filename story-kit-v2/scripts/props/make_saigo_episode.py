"""「私だけ一番最後」（saigo-junban-chokotto-short）の台本 JSON を作る。

  .venv/bin/python scripts/props/make_saigo_episode.py

型は make_yudo_episode.py と同じ（AGENTS.md「v2 の演出オプション」）。誘導員の回の Neon 採点（5.2）の反省を入れた 2 本目（2026-12-10）：
帯の題はオチをにおわせない、相手が言わなかった理由と払った代償（昼休み・冷めたおにぎり）を見せる、ハートを使わない、冒頭の一言を後日談で回収。
声：僕とナレ＝白上虎太郎 12（12/10 作り直し。最初は私＝スーツ女性 dau・冥鳴ひまり）、先生＝玄野武宏 11、看護師＝九州そら 16。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "saigo-junban-chokotto-short"

HIMARI, TAKEHIRO, SORA = 12, 11, 16  # HIMARI＝主人公の声（2026-12-10 の作り直しで白上虎太郎 12 に）
ROLE = {  # 話し手 → (字幕のフチの色, 声)
    "N": ("navy", HIMARI),  # ナレーション（私の心の声）
    "W": ("pink", HIMARI),  # 私のセリフ
    "D": ("green", TAKEHIRO),  # 先生（玄野武宏）
    "K": ("orange", SORA),  # 看護師（九州そら）
}
SOTO, SHIN, O, E = "bg_byoin_soto.jpg", "bg_shinsatsu.jpg", "bg_office.jpg", "bg_town_evening.jpg"

READ = {
    "整形外科": "せいけいげか",
    "一番最後": "いちばんさいご",
    "朝一番": "あさ いちばん",
    "15分": "じゅうごふん",
    "診よう": "みよう",
    "後回し": "あとまわし",
    "待合室": "まちあいしつ",
    "一冊": "いっさつ",
    "片づけ中": "かたづけちゅう",
    "駆け寄った": "かけよった",
    "一週間後": "いっしゅうかんご、",
    "特等席": "とくとうせき",
    "後ろ": "うしろ",
    "黙ってた": "だまってた",
    "冷めた": "さめた",
    "内緒": "ないしょ",
    "君": "きみ",
    "私": "わたし",
}


def L(src, x=540, y=640, w=1000, **kw):
    return {"src": src, "x": x, "y": y, "w": w, **kw}


def P(src, x, y, w, **kw):  # 物（白フチなし）
    return {"src": src, "x": x, "y": y, "w": w, "outline": False, **kw}


def face(src, **kw):  # 顔のアップ（画面の横幅より大きく）
    return L(src, x=540, y=540, w=1240, **kw)


def bust(src, **kw):
    return L(src, x=540, y=640, w=1000, **kw)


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
    if spk != HIMARI:
        c["speaker"] = spk
    if role == "K":
        c.setdefault("speed", 1.2)
        c.setdefault("intonation", 1.25)
    if role == "D":
        c.setdefault("intonation", 1.15)
    c.update(kw)
    return c



CLOCK = lambda **kw: P("clock.png", kw.pop("x", 540), kw.pop("y", 820), kw.pop("w", 640), **kw)

slides = [
    # ---- A：日常・モヤモヤ
    cut("D", "君は\n一番最後だ", [L("isha_think.png", x=320, y=820, w=560, anim="none"), L("kaku_m_angry.png", x=770, y=900, w=540, anim="none")], bg=SHIN,
        marks=[mk("exclaim", 880, 760, 180)], se=se("text-impact3.mp3", 0, 0.7), zoom="in", intonation=0.8, pitch=-0.03),
    cut("W", "えっ…また\n僕だけ！？", [face("kaku_m_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 860, 800, 150)], se=se("tsukkomi-1.mp3", 0, 0.7), intonation=1.6, pitch=0.06, speed=1.2, camera="shake"),
    cut("N", "手首が痛くて\n通う整形外科", [bust("kaku_m_cry.png")], bg=SOTO, bgBlur=True,
        marks=[mk("word", 830, 1250, 150, text="ズキッ", color="#e02a2a", at=0.15)], se=se("shock2.mp3", 0.15, 0.5), zoom="left"),
    cut("N", "毎回ちゃんと\n予約してるのに", [bust("kaku_m_smile.png", anim="nod"), CLOCK(x=860, y=1150, w=300, at=0.2, enter="pop")],
        bg=SOTO, bgBlur=True, se=se("papa1.mp3", 0, 0.5), zoom="right"),
    cut("N", "後から来た人が\n先に呼ばれる", [face("kaku_m_cry.png")], fx="shuchu", fxColor="#1b1b1b",
        marks=[mk("exclaim", 870, 760, 150)], se=se("surprise1.mp3", 0, 0.55), camera="shake"),
    cut("K", "すみません\nまた最後で", [bust("kango_shock.png", enter="slideR")], bg=SHIN, bgBlur=True,
        marks=[mk("sweat", 860, 800, 110)], se=se("don-1.mp3", 0, 0.5)),
    cut("N", "先生は無口で\nそっけない", [bust("isha_think.png", anim="none")], bg=SHIN, bgBlur=True,
        se=se("gogogogo1.mp3", 0, 0.45), zoom="out"),
    cut("W", "僕 何か\n嫌われてる…？", [face("kaku_m_cry.png")], fx="gloom",
        marks=[mk("sweat", 860, 820, 110)], se=se("shock2.mp3", 0, 0.4), intonation=0.85),
    cut("N", "しかも来週は\n資格試験", [bust("kaku_m_cry.png")], fx="burstYellow",
        marks=[mk("word", 700, 1250, 140, text="あと7日", at=0.15)], se=se("don-1.mp3", 0, 0.55), flash=True),
    cut("N", "一年かけて\n勉強してきた", [bust("kaku_m_smile.png", anim="hop")], bg=O, bgBlur=True,
        marks=[mk("sparkle", 230, 760, 110)], se=se("kira2.mp3", 0.1, 0.5), zoom="right"),
    cut("N", "なのに右手が\nペンも握れない", [face("kaku_m_cry.png", anim="shake")], fx="gloom",
        marks=[mk("word", 830, 1250, 150, text="ズキッ", color="#e02a2a", at=0.1)], se=se("shock2.mp3", 0.1, 0.5)),
    cut("N", "試験の前日も\nまた最後に回された", [CLOCK(y=760, w=760, enter="drop")], bg=SOTO, bgBlur=True,
        se=se("papa1.mp3", 0, 0.5), zoom="in"),
    cut("N", "待合室には\nもう僕だけ", [CLOCK(y=740, w=860, anim="shake")], fx="burstRed",
        marks=[mk("word", 540, 1420, 130, text="カチ…カチ…", at=0.1)], se=se("shock2.mp3", 0, 0.5)),
    cut("W", "どうして僕だけ\n後回しなんですか！", [face("kaku_m_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 860, 800, 160)], se=se("text-impact3.mp3", 0, 0.7), intonation=1.7, pitch=0.08, speed=1.2, camera="shake"),
    cut("W", "もう二度と\n来ません！",
        [L("kaku_m_angry.png", x=320, y=820, w=620, anim="shake"), L("isha_surprise.png", x=780, y=840, w=560, at=0.15, enter="pop")],
        bg=SHIN, marks=[mk("exclaim", 960, 860, 120, at=0.3)], se=se("shock1.mp3", 0, 0.6), intonation=1.6, pitch=0.07, speed=1.2),
    # ---- B：真相（切ない）
    cut("N", "先生は黙って\n頭を下げた", [bust("isha_cry.png", anim="bow")], bg=SHIN, bgBlur=True, zoom="out"),
    cut("K", "待って！\nこれを見て", [bust("kango_shock.png", enter="slideR")], fx="shuchu", fxColor="#ffffff",
        marks=[mk("exclaim", 870, 760, 160)], se=se("surprise1.mp3", 0, 0.6), intonation=1.4, pitch=0.04),
    cut("N", "診察室の机に\n一冊のノート", [P("note_open.png", 540, 820, 960, enter="drop")], bg=SHIN, bgBlur=True,
        se=se("text-impact3.mp3", 0, 0.55)),
    cut("N", "僕の試験日が\n赤丸で囲まれてた", [P("note_open.png", 280, 700, 1500)], bgColor="#efe4cf", flash=True,
        marks=[mk("exclaim", 900, 760, 160, at=0.2)], se=se("surprise1.mp3", 0, 0.6), zoom="in"),
    cut("K", "最後の枠なら\n後ろを待たせない", [bust("kango_think.png")], bg=SHIN, bgBlur=True,
        se=se("don-1.mp3", 0, 0.45)),
    cut("K", "先生ね 昼休みを\n削ってたの", [CLOCK(y=760, w=720)], fx="gloom",
        marks=[mk("sweat", 880, 800, 110)], se=se("shock2.mp3", 0, 0.45)),
    cut("K", "あなたの番だけ\n15分 取るために", [bust("kango_cry.png")], fx="burstYellow",
        marks=[mk("sparkle", 880, 740, 120)], se=se("papa1.mp3", 0, 0.45), intonation=1.1),
    cut("W", "だから診察が\nいつも長かったんだ", [face("kaku_m_cry.png")], fx="shuchu", fxColor="#ffffff", flash=True,
        marks=[mk("word", 820, 1250, 150, text="ハッ！", at=0.1)], se=se("surprise1.mp3", 0, 0.55), intonation=1.2),
    cut("N", "机のはしに\n冷めたおにぎり", [P("onigiri.png", 540, 900, 560, anim="float")], bg=SHIN, bgBlur=True,
        se=se("shock2.mp3", 0, 0.45), zoom="in"),
    cut("K", "気をつかわせたく\nないって 内緒で", [bust("kango_cry.png")], bg=SHIN, bgBlur=True, zoom="left"),
    cut("N", "ノートのすみに\n小さな文字", [P("note_corner.png", 540, 800, 940, enter="pop")], bgColor="#efe4cf", flash=True,
        marks=[mk("sparkle", 900, 780, 130, at=0.2)], se=se("kira2.mp3", 0.1, 0.55)),
    cut("W", "なのに僕\nあんなことを…", [face("kaku_m_cry.png", anim="shake")], fx="gloom",
        marks=[mk("gloomLines", 250, 760, 130)], se=se("shock1.mp3", 0, 0.45), intonation=0.8, speed=1.1, bgmMute=True),
    cut("N", "片づけ中の先生に\n駆け寄った",
        [L("isha_think.png", x=760, y=840, w=560), L("kaku_m_cry.png", x=320, y=820, w=620, enter="slideL")],
        bg=SHIN, se=se("papa1.mp3", 0, 0.5)),
    cut("W", "先生 本当に\nごめんなさい", [bust("kaku_m_cry.png", anim="bow")], bg=SHIN, bgBlur=True,
        marks=[mk("sweat", 860, 800, 110)], se=se("papa1.mp3", 0, 0.4), intonation=1.0, speed=1.1),
    cut("D", "いや\n黙ってた私が悪い", [bust("isha_smile.png", anim="nod")], bg=SHIN, bgBlur=True, intonation=0.95, zoom="right"),
    cut("D", "さあ座って\n15分 診よう", [face("isha_smile.png")], fx="sparkle",
        marks=[mk("sparkle", 880, 740, 130)], se=se("correct2.mp3", 0, 0.45), intonation=1.1),
    cut("D", "明日は思いきり\n書いておいで", [face("isha_laugh.png", anim="nod")], fx="burstYellow",
        marks=[mk("sparkle", 880, 740, 130)], se=se("correct2.mp3", 0, 0.4), intonation=1.15),
    cut("W", "はい！\n絶対受かります", [bust("kaku_m_smile.png", anim="hop")], fx="sparkle",
        marks=[mk("blush", 540, 1130, 340)], se=se("kira2.mp3", 0, 0.45), intonation=1.3, pitch=0.04),
    cut("N", "一週間後\n試験に合格した", [bust("kaku_m_smile.png", anim="hop")], fx="burstYellow", flash=True,
        marks=[mk("word", 820, 1260, 170, text="合格！", at=0.15)], se=se("chan-chan1.mp3", 0.1, 0.45)),
    cut("N", "お礼を言いに\n病院へ", [L("kaku_m_smile.png", x=320, y=840, w=560, enter="slideL")], bg=SOTO,
        se=se("papa1.mp3", 0, 0.5), zoom="right"),
    cut("D", "君は\n一番最後だ", [face("isha_laugh.png")], fx="shuchu", fxColor="#ffffff",
        marks=[mk("sparkle", 880, 740, 150)], se=se("text-impact3.mp3", 0, 0.6), intonation=1.2),
    cut("W", "えっ…！？", [face("kaku_m_cry.png")], fx="shuchu", fxColor="#1b1b1b",
        marks=[mk("exclaim", 870, 760, 150)], se=se("surprise1.mp3", 0, 0.5), intonation=1.3, hold=0.6),
    cut("D", "祝いのコーヒー\nゆっくり飲もう", [L("isha_laugh.png", x=330, y=740, w=700), P("coffee.png", 800, 1060, 460, at=0.15, enter="pop")],
        bg=SHIN, bgBlur=True, marks=[mk("sparkle", 900, 1000, 120, at=0.3)], se=se("kira2.mp3", 0.2, 0.45), intonation=1.15),
    # 最後：言い切ったら終わり（冒頭の「一番最後だ」に戻る）
    cut("N", "「一番最後」は\n僕の特等席だった",
        [L("isha_laugh.png", x=300, y=700, w=700), L("kaku_m_smile.png", x=800, y=720, w=680, at=0.15, enter="pop")],
        fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], se=se("chan-chan1.mp3", 0.4, 0.35), speed=1.2),
]

THUMB = 30.1  # 下で計算し直す（ノートの赤丸のカット）
BGM = lambda f, t, c, n: {"file": f, "title": t, "credit": c, "page": f"https://opentracks.com/bgm/detail/{n}", "opentracks": n}
ep = {
    "id": ID,
    "style": "chokotto",
    "fps": 60,
    "head": "two",
    "capStyle": "outline",
    "title": "予約しても毎回僕だけ「一番最後」に回す町医者→理由を知った結果...",
    "storyTitle": ["ちょこっと日和", "僕だけ一番最後"],
    "voice": {"speaker": HIMARI, "speed": 1.3, "name": "白上虎太郎"},
    "voiceNames": ["玄野武宏", "九州そら"],
    "bgm": BGM("hirusagari.mp3", "昼下がり気分", "KK", 4695),
    "bgmVolume": 0.15,
    "bgm2": BGM("itsukanoyume.mp3", "いつかの夢", "稿屋 隆", 78),
    "bgm2At": next(i for i, x in enumerate(slides) if x["text"].startswith("先生は黙って")),
    "bgm2Volume": 0.24,
    "bgm3": BGM("kuchibue.mp3", "口笛は遠くへ", "稿屋 隆", 55),
    "bgm3At": next(i for i, x in enumerate(slides) if x["text"].startswith("片づけ中")),
    "bgm3Volume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "kaku_m", "type": "man-30s", "others": ["isha", "kango"], "firstFrame": "two", "thumbAt": THUMB},
    "description": "手首を治しに通う整形外科。予約しても、なぜか毎回僕だけ「一番最後」。大事な試験の前日、ついに先生に怒鳴ってしまい――。\n診察室の机で見つけた一冊のノートの意味とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "ほっこり", "誤解", "病院", "Shorts"],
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
