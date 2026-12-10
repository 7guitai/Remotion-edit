"""
2026-12-10 作り直し：主人公を「パソコンを使う人（女性）」pc_w_*（髪を茶色に塗り替え・元絵 src_pc_w_*）に。最初は dau_*。
「金曜は君だけ帰れ」（kinyo-kaere-chokotto-short）の台本 JSON を作る。

  .venv/bin/python scripts/props/make_kinyo_episode.py

型は make_yudo_episode.py と同じ（AGENTS.md「v2 の演出オプション」と「台本で Neon に減点されたこと」）。3 本目（2026-12-10）。
人物は 2 人だけ（私＝dau_*、課長＝サラリーマンの表情 kacho_*）。種明かしは第三者の説明ではなく、私が夜のオフィスで物（資料・付箋・時計）を見つける形。
声：私とナレ＝冥鳴ひまり 14、課長＝剣崎雌雄 21。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "kinyo-kaere-chokotto-short"

HIMARI, KENZAKI = 14, 21
ROLE = {  # 話し手 → (字幕のフチの色, 声)
    "N": ("navy", HIMARI),  # ナレーション（私の心の声）
    "W": ("pink", HIMARI),  # 私のセリフ
    "B": ("green", KENZAKI),  # 課長（剣崎雌雄）
}
O, NIGHT, E = "bg_office.jpg", "bg_office_night.jpg", "bg_town_evening.jpg"

READ = {
    "金曜": "きんよう",
    "6時": "ろくじ",
    "9時": "くじ、",
    "課長": "かちょう",
    "佐藤くん": "さとうくん",
    "子持ち": "こもち",
    "企画": "きかく",
    "付箋": "ふせん",
    "翌月": "よくげつ",
    "発表者": "はっぴょうしゃ",
    "息子": "むすこ",
    "同期": "どうき",
    "一度も": "いちども",
    "俺": "おれ",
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
    if role == "B":
        c.setdefault("intonation", 1.15)
    c.update(kw)
    return c




def kface(src, **kw):  # 課長の顔アップ（髪が字幕にかからないよう少し下げる）
    return L(src, x=540, y=640, w=1180, **kw)


def clk(name, x=540, y=820, w=640, **kw):
    return P(name, x, y, w, **kw)


slides = [
    # ---- A：日常・モヤモヤ
    cut("B", "金曜は\n君だけ帰れ", [L("pc_w_cry.png", x=330, y=900, w=540, anim="none"), L("kacho_angry.png", x=780, y=820, w=520, anim="none")], bg=O,
        marks=[mk("exclaim", 880, 760, 180)], se=se("text-impact3.mp3", 0, 0.7), zoom="in", intonation=0.75, pitch=-0.04, speed=1.15),
    cut("W", "また私だけ\n外されるの…？", [face("pc_w_cry.png", anim="shake")], fx="burstRed",
        marks=[mk("sweat", 860, 800, 140)], se=se("tsukkomi-1.mp3", 0, 0.7), intonation=1.4, pitch=0.04, camera="shake"),
    cut("N", "毎週金曜は\n大きな企画の会議",
        [L("kacho_think.png", x=320, y=820, w=560, anim="none"), L("pc_w_smile.png", x=780, y=820, w=600, at=0.15, enter="slideR")],
        bg=O, se=se("papa1.mp3", 0, 0.5), zoom="left"),
    cut("N", "みんなは\n夜まで残るのに", [bust("kacho_think.png", anim="none")], bg=NIGHT, bgBlur=True,
        se=se("gogogogo1.mp3", 0, 0.45)),
    cut("B", "佐藤くんは\n6時で帰りなさい", [kface("kacho_think.png"), clk("clock_6.png", 860, 1250, 300, at=0.2, enter="pop")],
        fx="shuchu", fxColor="#1b1b1b", se=se("don-1.mp3", 0, 0.55), intonation=0.9),
    cut("N", "理由も言わず\nいつもこれ", [bust("pc_w_angry.png", anim="shake")], bg=O, bgBlur=True,
        marks=[mk("anger", 860, 800, 140)], se=se("tsukkomi-1.mp3", 0, 0.6), zoom="right"),
    cut("N", "うちには\n小学生の息子", [P("soccer_ball.png", 540, 860, 600, anim="float")], bg=E, bgBlur=True,
        marks=[mk("sparkle", 860, 860, 120, at=0.2)], se=se("kira2.mp3", 0.1, 0.5)),
    cut("N", "金曜はサッカーの\nお迎えがある", [bust("pc_w_smile.png", anim="nod"), P("soccer_ball.png", 860, 1250, 300, at=0.2, enter="pop")],
        bg=E, bgBlur=True, se=se("papa1.mp3", 0, 0.5), zoom="left"),
    cut("W", "子どもがいるから\n外されたの…？", [face("pc_w_cry.png")], fx="gloom",
        marks=[mk("gloomLines", 250, 760, 130)], se=se("shock1.mp3", 0, 0.45), intonation=0.85),
    cut("N", "そして発表の\n前の週", [face("pc_w_cry.png")], fx="burstYellow", flash=True,
        marks=[mk("exclaim", 880, 760, 150)], se=se("don-1.mp3", 0, 0.6)),
    cut("W", "私も\n残ります！", [face("pc_w_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 860, 800, 150)], se=se("text-impact3.mp3", 0, 0.65), intonation=1.5, pitch=0.05, speed=1.2),
    cut("W", "企画に\n入れてください！",
        [L("pc_w_angry.png", x=320, y=820, w=620, anim="shake"), L("kacho_surprise.png", x=780, y=840, w=560, at=0.15, enter="pop")],
        bg=O, marks=[mk("exclaim", 960, 860, 120, at=0.3)], se=se("surprise1.mp3", 0.15, 0.55), intonation=1.5, pitch=0.05, speed=1.2),
    cut("B", "だめだ\n金曜は帰れ", [kface("kacho_angry.png")], fx="shuchu", fxColor="#1b1b1b",
        se=se("don-1.mp3", 0, 0.6), intonation=1.3, camera="shake"),
    cut("W", "子持ちだから\n外すんですか！", [face("pc_w_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 860, 800, 160)], se=se("text-impact3.mp3", 0, 0.7), intonation=1.7, pitch=0.08, speed=1.2, camera="shake"),
    # ---- B：真相（切ない）
    cut("N", "課長は黙って\n目をそらした", [bust("kacho_think.png", anim="none")], bg=O, bgBlur=True, zoom="out"),
    cut("N", "私は泣きながら\n会社を出た", [bust("pc_w_cry.png")], bg=E, bgBlur=True,
        se=se("shock2.mp3", 0, 0.45), zoom="in"),
    cut("N", "その夜9時\n忘れ物に気づいた", [clk("clock_9.png", y=760, w=720, enter="drop")], bg=E, bgBlur=True,
        marks=[mk("word", 800, 1350, 150, text="ハッ", at=0.2)], se=se("surprise1.mp3", 0.2, 0.5)),
    cut("N", "真っ暗なオフィスに\n明かりがひとつ", [L("kacho_think.png", x=700, y=1000, w=380, anim="none")], bg=NIGHT,
        se=se("don-1.mp3", 0, 0.45), zoom="in"),
    cut("N", "課長の机に\n私の名前", [P("shiryo_sato.png", 540, 820, 920, enter="drop")], bg=NIGHT, bgBlur=True, flash=True,
        marks=[mk("exclaim", 900, 800, 150, at=0.2)], se=se("text-impact3.mp3", 0, 0.6)),
    cut("N", "私の分の資料を\n課長が作ってた", [bust("kacho_think.png", anim="none"), P("shiryo_sato.png", 820, 1250, 380, at=0.15, enter="pop")],
        bg=NIGHT, bgBlur=True, se=se("surprise1.mp3", 0, 0.5), zoom="right"),
    cut("N", "パソコンの横に\n黄色い付箋", [P("fusen_kinyo.png", 540, 800, 820, enter="pop")], bgColor="#efe4cf",
        marks=[mk("sparkle", 900, 800, 130, at=0.2)], se=se("kira2.mp3", 0.1, 0.55), zoom="in", hold=0.4),
    cut("W", "課長…\nどうして…", [face("pc_w_cry.png")], fx="shuchu", fxColor="#ffffff",
        se=se("surprise1.mp3", 0, 0.5), intonation=1.1),
    cut("B", "金曜は息子さんの\nサッカーだろう", [bust("kacho_smile.png", anim="nod"), P("soccer_ball.png", 860, 1250, 280, at=0.2, enter="pop")],
        bg=NIGHT, bgBlur=True, intonation=1.0),
    cut("B", "前に電話で\n話してるのを聞いた", [bust("kacho_think.png", anim="none")], bg=NIGHT, bgBlur=True, zoom="left"),
    cut("B", "うちは昔\n一度も行けなくてな", [kface("kacho_cry.png")], fx="gloom",
        marks=[mk("gloomLines", 250, 760, 120)], se=se("shock2.mp3", 0, 0.4), intonation=0.9, speed=1.1, hold=0.4),
    cut("B", "企画は君の案だ\n名前も君で出す", [kface("kacho_smile.png")], fx="burstYellow",
        marks=[mk("sparkle", 880, 740, 130)], se=se("correct2.mp3", 0, 0.45)),
    cut("N", "毎週金曜\n課長はひとりで",
        [L("kacho_think.png", x=320, y=820, w=560, anim="none"), clk("clock_9.png", 800, 1000, 380, at=0.15, enter="pop")],
        bg=NIGHT, se=se("papa1.mp3", 0, 0.45)),
    cut("N", "私の分まで\n残ってくれていた", [face("pc_w_cry.png")], fx="gloom", zoom="in"),
    cut("W", "なのに私\nひどいことを…", [face("pc_w_cry.png", anim="shake")], fx="gloom",
        marks=[mk("gloomLines", 250, 760, 130)], se=se("shock1.mp3", 0, 0.45), intonation=0.8, speed=1.1, bgmMute=True),
    # ---- C：和解・後日談（温かい）
    cut("W", "課長 本当に\nすみませんでした", [bust("pc_w_cry.png", anim="bow")], bg=NIGHT, bgBlur=True,
        marks=[mk("sweat", 860, 800, 110)], se=se("papa1.mp3", 0, 0.4), intonation=1.0, speed=1.05, hold=0.3),
    cut("B", "謝るのは\n俺の方だ", [bust("kacho_smile.png", anim="nod")], bg=NIGHT, bgBlur=True, zoom="right"),
    cut("B", "明日の試合\n応援してるぞ", [kface("kacho_laugh.png")], fx="sparkle",
        marks=[mk("sparkle", 880, 740, 130)], se=se("correct2.mp3", 0, 0.45), intonation=1.2),
    cut("N", "翌月 企画は\n通った", [bust("pc_w_smile.png", anim="hop")], fx="burstYellow", flash=True,
        marks=[mk("word", 820, 1260, 170, text="採用！", at=0.15)], se=se("chan-chan1.mp3", 0.1, 0.45)),
    cut("N", "発表者の名前は\n私だった", [P("shiryo_sato.png", 540, 820, 900, anim="float")], bg=O, bgBlur=True,
        marks=[mk("sparkle", 900, 820, 130, at=0.2)], se=se("kira2.mp3", 0.1, 0.5)),
    cut("N", "次の金曜\n課長の机に", [P("fusen_thanks.png", 420, 780, 680, enter="pop"), P("coffee.png", 850, 1150, 380, at=0.2, enter="pop")],
        bg=O, bgBlur=True, se=se("kira2.mp3", 0, 0.5)),
    cut("B", "金曜は\n君だけ帰れ", [kface("kacho_laugh.png")], fx="shuchu", fxColor="#ffffff",
        marks=[mk("sparkle", 880, 740, 150)], se=se("kira2.mp3", 0, 0.5), intonation=1.3, pitch=0.02, speed=1.0, hold=0.3),
    cut("W", "はい！\n行ってきます！", [bust("pc_w_smile.png", anim="hop")], fx="burstYellow",
        marks=[mk("blush", 540, 1130, 340)], se=se("correct2.mp3", 0, 0.45), intonation=1.3, pitch=0.04),
    # 最後：言い切ったら終わり（冒頭の「君だけ帰れ」に戻る）
    cut("N", "金曜の「帰れ」は\n課長の贈り物だった",
        [L("kacho_laugh.png", x=300, y=700, w=700), L("pc_w_smile.png", x=800, y=720, w=680, at=0.15, enter="pop")],
        fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], se=se("chan-chan1.mp3", 0.4, 0.35), speed=1.2),
]

THUMB = 31.0  # 資料の横の付箋のカット（下で計算）
BGM = lambda f, t, c, n: {"file": f, "title": t, "credit": c, "page": f"https://opentracks.com/bgm/detail/{n}", "opentracks": n}
ep = {
    "id": ID,
    "style": "chokotto",
    "fps": 60,
    "head": "two",
    "capStyle": "outline",
    "title": "毎週金曜、私だけ定時で帰らせる課長→夜のオフィスで理由を知った結果...",
    "storyTitle": ["ちょこっと日和", "私だけ帰される"],
    "voice": {"speaker": HIMARI, "speed": 1.3, "name": "冥鳴ひまり"},
    "voiceNames": ["剣崎雌雄"],
    "bgm": BGM("haru_kitchen.mp3", "春のキッチン", "もっぴーさうんど", 2881),
    "bgmVolume": 0.15,
    "bgm2": BGM("tegami_sayonara.mp3", "手紙のさよなら", "もっぴーさうんど", 1773),
    "bgm2At": next(i for i, x in enumerate(slides) if x["text"].startswith("課長は黙って")),
    "bgm2Volume": 0.26,
    "bgm3": BGM("mata_ashita.mp3", "また、あした", "稿屋 隆", 62),
    "bgm3At": next(i for i, x in enumerate(slides) if x["text"].startswith("課長 本当に")),
    "bgm3Volume": 0.22,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "pc_w", "type": "mother-30s", "others": ["kacho"], "firstFrame": "scene", "thumbAt": THUMB},
    "description": "毎週金曜、大事な企画の会議なのに、なぜか私だけ「6時で帰れ」と言う課長。子どもがいるから外されたんだと思い、ついに声を荒げてしまい――。\nその夜、忘れ物を取りに戻った真っ暗なオフィスで見たものとは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "ほっこり", "誤解", "職場", "Shorts"],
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
