"""「見舞いはいらん」（mimai-chokotto-short）の台本 JSON を作る。

  .venv/bin/python scripts/props/make_mimai_episode.py && .venv/bin/python scripts/jiwatto.py mimai-chokotto-short

「一番最後の患者」型。Gemini が上限で止まっていた 12/12 夜に Claude が書いた台本（投稿前に Gemini の第三者採点 7 点以上が条件）。
主人公＝就活中の大学 4 年の僕（いらすとや「いろいろなマスクを付けた人の表情のイラスト（男性）」mask_*）、
相手＝入院中の祖父（「いろいろな表情の入院中の人のイラスト（おじいさん）」jii2_*・ベッドごとの絵）。
背景＝いらすとや「病室のイラスト（背景素材）」を縦にした bg_byoshitsu_v.jpg ほか。小物は make_mimai_props.py。
声：僕（ナレと僕）＝白上虎太郎 12、祖父＝麒ヶ島宗麟 53。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "mimai-chokotto-short"

KOTARO, SORIN = 12, 53
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
ROOM = "bg_byoshitsu_v.jpg"
SOTO = "bg_byoin_soto.jpg"
HOME = "bg_living.jpg"
TOWN = "bg_town_evening.jpg"

READ = {
    "大学4年": "だいがくよねん",
    "全滅": "ぜんめつ",
    "1社": "いっしゃ",
    "最終面接": "さいしゅうめんせつ",
    "共働き": "ともばたらき、",
    "母や": "ははや",
    "の冬": "のふゆ、",
    "次の日": "つぎのひ、",
    "叔母": "おば",
    "手帳": "てちょう",
    "日程": "にってい",
    "説明会": "せつめいかい",
    "見舞い": "みまい",
    "一日2回": "いちにちにかい",
    "内定": "ないてい",
    "下さい": "ください",
    "退院": "たいいん",
    "一週間後": "いっしゅうかんご、",
    "震える字": "ふるえるじ",
    "応援団": "おうえんだん",
    "母さん": "かあさん",
    "僕": "ぼく",
    "お前": "おまえ",
}


def L(src, x=540, y=640, w=1000, **kw):
    return {"src": src, "x": x, "y": y, "w": w, **kw}


def P(src, x, y, w, **kw):
    return {"src": src, "x": x, "y": y, "w": w, "outline": False, **kw}


def wide(src, x=540, y=900, w=640, **kw):  # 引き（jiwatto で大きくしない）
    return L(src, x=x, y=y, w=w, keep=True, **kw)


def two(b, j, **kw):  # 左に僕、右にベッドの祖父
    return [L(b, x=270, y=930, w=520, keep=True, anim="none"), L(j, x=760, y=880, w=620, keep=True, **kw)]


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


TECHO = lambda **kw: P("mimai_techo.png", kw.pop("x", 540), kw.pop("y", 700), kw.pop("w", 1000), **kw)

slides = [
    # ---- A：理不尽（0 フレーム目＝病室の 2 ショット）
    cut("J", "お前の見舞いは\nもういらん", two("mask_cry.png", "jii2_angry.png", anim="none"), bg=ROOM,
        marks=[mk("anger", 900, 900, 130)], se=se("don-1.mp3", 0, 0.5), intonation=0.7, pitch=-0.03),
    cut("W", "また\n僕だけ…？", [L("mask_cry.png")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)],
        se=se("shock1.mp3", 0, 0.45), intonation=0.85),
    cut("N", "大学4年の冬\n就活は全滅", [wide("mask_cry.png", y=980)], bg=TOWN, bgBlur=True,
        marks=[mk("word", 820, 1150, 120, text="ズーン", at=0.2)], se=se("shock2.mp3", 0, 0.35)),
    cut("N", "残るは1社\n最終面接だけ", [wide("mask_surprise.png", x=600, y=960, w=600)], bg=TOWN, bgBlur=True,
        marks=[mk("exclaim", 880, 940, 140, at=0.2)], se=se("surprise1.mp3", 0.1, 0.45)),
    cut("N", "育ててくれた\nじいちゃんが入院", [wide("jii2_smile.png", w=720, y=860)], bg=ROOM, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "両親は共働き\n見舞いは僕の役目", [wide("mask_smile.png", x=540, y=940, w=600, anim="hop")], bg=SOTO, bgBlur=True,
        marks=[mk("sparkle", 830, 940, 120, at=0.15)], se=se("kira2.mp3", 0, 0.4)),
    cut("N", "なのに僕だけ\n毎回 追い返す", two("mask_cry.png", "jii2_angry.png"), bg=ROOM, bgBlur=True,
        se=se("don-1.mp3", 0, 0.45)),
    cut("J", "来るな\n帰って寝ろ", [L("jii2_angry.png")], fx="burstRed", marks=[mk("anger", 880, 760, 150)],
        se=se("tsukkomi-1.mp3", 0, 0.6), intonation=1.2, speed=1.2),
    cut("N", "母や叔母には\n笑って話すのに", [wide("jii2_laugh.png", w=720, y=860)], bg=ROOM, bgBlur=True,
        marks=[mk("word", 820, 1180, 120, text="ハハハ", at=0.2)], se=se("heart2.mp3", 0.1, 0.35)),
    cut("W", "僕が来るのが\nそんなに嫌か…", [L("mask_cry.png")], fx="gloom", se=se("shock1.mp3", 0, 0.4), intonation=0.85),
    # ---- 面接の前日・爆発
    cut("N", "面接の前日\nそれでも病院へ", [wide("mask_smile.png", x=700, y=980, w=520, enter="slideL")], bg=SOTO,
        se=se("papa1.mp3", 0, 0.4)),
    cut("N", "好物のみかんを\n買って行った", [P("mimai_mikan.png", 540, 900, 760, enter="drop"),
                                      wide("mask_smile.png", x=820, y=1240, w=320, at=0.2, enter="slideR")], bg=ROOM, bgBlur=True,
        se=se("kira2.mp3", 0, 0.4)),
    cut("J", "なんで来た\n帰れと言ったろ", [L("jii2_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 880, 760, 150)], se=se("tsukkomi-1.mp3", 0, 0.6), intonation=1.3, speed=1.25),
    cut("W", "僕だけ嫌う\n理由を言ってよ！", [L("mask_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 880, 760, 150)], se=se("text-impact3.mp3", 0, 0.65), intonation=1.45, pitch=0.04, speed=1.2),
    cut("J", "……\n帰れ", [L("jii2_cry.png")], fx="gloom", se=se("shock2.mp3", 0, 0.4), intonation=0.8, hold=0.3),
    cut("W", "もう二度と\n来ないから！", [L("mask_angry.png", x=540, y=560, w=1500, anim="shake")], fx="shuchu",
        fxColor="#b3121b", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.05, speed=1.2, camera="shake"),
    cut("N", "みかんを置いて\n病室を飛び出した", [P("mimai_mikan.png", 300, 1150, 440, keep=True, enter="drop"),
                                        wide("mask_cry.png", x=760, y=960, w=480, at=0.2, enter="slideR")], bg=ROOM, bgBlur=True,
        se=se("shock2.mp3", 0, 0.5)),
    # ---- B：真相（僕が自分で見つける）
    cut("N", "エレベーターで\nスマホがない", [wide("mask_surprise.png", y=960)], bg=SOTO, bgBlur=True,
        marks=[mk("word", 820, 1150, 130, text="あっ", at=0.2)], se=se("surprise1.mp3", 0.15, 0.5)),
    cut("N", "戻ると祖父は\nリハビリ中で留守", [wide("mask_cry.png", x=760, y=980, w=440, enter="slideL")], bg=ROOM,
        se=se("papa1.mp3", 0, 0.4)),
    cut("N", "スマホの下に\n開いた手帳", [P("mimai_techo.png", 540, 900, 700, enter="fade")], bg=ROOM, bgBlur=True,
        se=se("papa1.mp3", 0, 0.4)),
    cut("N", "見ると 僕の\n説明会の日に赤丸", [TECHO(enter="pop", keep=True), wide("mask_surprise.png", x=860, y=1380, w=300)],
        bg=ROOM, bgBlur=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("W", "えっ…！？\nじいちゃんが？", [L("mask_surprise.png")], fx="shuchu", fxColor="#1b1b1b", flash=True,
        se=se("surprise1.mp3", 0, 0.55), intonation=1.3, hold=0.4),
    cut("N", "最後のページに\n震える字", [P("mimai_last.png", 540, 760, 900, enter="drop")], bg=ROOM, bgBlur=True,
        se=se("don-1.mp3", 0, 0.5)),
    cut("N", "わしの見舞いで\n夢を捨てさせるな", [P("mimai_last.png", 540, 720, 980, keep=True),
                                         wide("mask_cry.png", x=860, y=1420, w=280, at=0.3)], bg=ROOM, bgBlur=True,
        marks=[mk("sparkle", 860, 760, 130, at=0.2)], se=se("kira2.mp3", 0.05, 0.5), hold=0.3),
    cut("W", "説明会を休んで\n来てたの…", [L("mask_cry.png")], fx="gloom", flash=True, se=se("surprise1.mp3", 0, 0.5),
        intonation=1.0, hold=0.3),
    cut("J", "……\n見たのか", [wide("jii2_cry.png", w=760, y=840, enter="slideR")], bg=ROOM, bgBlur=True,
        se=se("don-1.mp3", 0, 0.4), intonation=0.9),
    cut("J", "かばんの予定表\n見えたんだ", [L("jii2_cry.png")], bg=ROOM, bgBlur=True, intonation=1.0, speed=1.15),
    cut("J", "お前 説明会を\n何度も休んだな", [L("jii2_cry.png", anim="shake")], fx="gloom", intonation=1.0, speed=1.15),
    cut("J", "わしのせいで\n落ちたら困る", [L("jii2_cry.png")], bg=ROOM, bgBlur=True, intonation=1.05, speed=1.15),
    cut("J", "リハビリを\n一日2回に増やした", [wide("jii2_smile.png", w=720, y=860)], bg=ROOM, bgBlur=True, intonation=1.1,
        speed=1.15),
    cut("J", "早く歩いて\n家に帰るためだ", [L("jii2_smile.png", anim="nod")], bg=ROOM, bgBlur=True, intonation=1.1, speed=1.15),
    cut("J", "だから来るな\n面接に行け", [L("jii2_cry.png")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)],
        se=se("shock2.mp3", 0, 0.4), intonation=0.95, speed=1.1, hold=0.4),
    cut("W", "ひどいこと言って\nごめん…", [wide("mask_cry.png", w=560, y=960, anim="bow")], bg=ROOM,
        marks=[mk("sweat", 760, 980, 110)], intonation=0.9, speed=1.05, hold=0.3),
    cut("J", "いい 言わなかった\nわしが悪い", two("mask_cry.png", "jii2_smile.png"), bg=ROOM, intonation=1.15, speed=1.1),
    # ---- C：二つ目の山・回収
    cut("N", "次の日\n最終面接", [wide("mask_smile.png", y=960)], bg="bg_office.jpg", bgBlur=True,
        se=se("don-1.mp3", 0, 0.4)),
    cut("N", "一週間後\n内定の電話", [L("mask_laugh.png", anim="hop")], fx="burstYellow",
        marks=[mk("word", 820, 1250, 140, text="やった！", at=0.2)], se=se("correct2.mp3", 0, 0.5)),
    cut("N", "すぐ病院へ\n走った", [wide("mask_smile.png", x=700, y=980, w=520, enter="slideL")], bg=SOTO, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "病室は\n空っぽだった", [P("mimai_memo.png", 540, 1150, 380, keep=True, at=0.6)], bg=ROOM, flash=True,
        se=se("shock2.mp3", 0, 0.5), hold=0.3),
    cut("W", "じいちゃん…？", [L("mask_surprise.png")], fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.5),
        intonation=1.2, hold=0.3),
    cut("N", "「先に帰る」と\n一枚のメモ", [P("mimai_memo.png", 540, 760, 860, enter="drop")], bg=ROOM, bgBlur=True,
        marks=[mk("sparkle", 880, 800, 130, at=0.2)], se=se("kira2.mp3", 0, 0.5)),
    cut("N", "家に走ると\n玄関に祖父の靴", [P("mimai_kutsu.png", 540, 900, 700, enter="pop"),
                                       wide("mask_surprise.png", x=860, y=1300, w=300, at=0.2)], bg=HOME, bgBlur=True,
        se=se("correct2.mp3", 0, 0.45)),
    cut("J", "お前の見舞いは\nもういらん", [P("mimai_kutsu.png", 300, 1100, 440, keep=True), wide("mask_surprise.png", x=760, y=960, w=480)], bg=HOME, bgBlur=True,
        se=se("kira2.mp3", 0, 0.45), intonation=1.35, pitch=0.02, speed=1.0, hold=0.2),
    cut("J", "これからは\n毎日 家に来い", [L("mask_laugh.png")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)],
        se=se("heart2.mp3", 0.05, 0.45), intonation=1.3, speed=1.0),
    cut("N", "いちばん不器用な\n応援団だった", [P("mimai_kutsu.png", 300, 1100, 440, keep=True), wide("mask_laugh.png", x=760, y=940, w=500, anim="hop")], bg=HOME,
        fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], speed=1.2),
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
    "title": "入院中の祖父が僕の見舞いだけ追い返す→最終面接の前日に怒鳴って飛び出した結果...",
    "storyTitle": ["ちょこっと日和", "見舞いはいらん"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "白上虎太郎"},
    "voiceNames": ["麒ヶ島宗麟"],
    "bgm": BGM("hoshi_hasen.mp3", "星の破線", "稿屋 隆", 119),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "mask", "type": "teen-boy", "others": ["jii2"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"char": "mask_angry.png", "text": "なんで\n僕だけ！？", "cap": "pink", "bg": "red", "mark": "anger"},
    "description": "大学4年の冬、就活は全滅で残るは最終面接だけ。育ててくれた祖父が入院したのに、なぜか僕の見舞いだけ毎回追い返される。面接の前日、ついに怒鳴って病室を飛び出し――。\n忘れ物を取りに戻った病室の棚で見つけた、古い手帳とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "祖父", "就活", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
