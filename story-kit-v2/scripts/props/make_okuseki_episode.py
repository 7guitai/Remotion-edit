"""「僕だけ奥の席」（okuseki-chokotto-short）の台本 JSON を作る。5 本目（2026-12-14 公開）。

  .venv/bin/python scripts/props/make_okuseki_episode.py

主人公＝育休中の 30 代の父（いらすとや「ベビーカーを押すお父さんの表情イラスト『喜怒哀楽』」papa_*・全身でベビーカーを押す絵）、
店長＝「いろいろな表情の居酒屋の店員（女性）」master_*（バンダナ・黒い T シャツ）。0 フレーム目は scene（喫茶店・ベビーカーの父）。
Gemini の画像生成で奥の席 gen_okuseki.png・窓ぎわ gen_madogiwa.png。企画は Neon の B-1（8.3）。
声：父（ナレと父）＝雀松朱司 52、店長＝もち子さん 20。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "okuseki-chokotto-short"

SORIN, MOCHI = 52, 20  # SORIN＝主人公の声（雀松朱司）
ROLE = {  # 話し手 → (字幕のフチの色, 声)
    "N": ("navy", SORIN),  # ナレーション（父の心の声）
    "W": ("pink", SORIN),  # 父のセリフ
    "M": ("green", MOCHI),  # 店長
}
CAFE = "bg_cafe_v.jpg"  # bg_cafe.jpg（横長）を縦に組み直した物（make_okuseki_props.py）

READ = {
    "一番奥": "いちばんおく",
    "特別扱い": "とくべつあつかい",
    "同士": "どうし",
    "稼ぎ": "かせぎ",
    "「予約席」": "よやくせき",
    "すみません": "すみません、",
    "陰": "かげ",
    "他を断り": "ほかをことわり",
    "土曜昼": "どようひる、",
    "混む": "こむ",
    "育休中": "いくきゅうちゅう",
    "窓ぎわ": "まどぎわ",
    "目ざわり": "めざわり",
    "店長": "てんちょう",
    "閉店前": "へいてんまえ",
    "優先": "ゆうせん",
    "直撃": "ちょくげき",
    "翌週": "よくしゅう、",
    "土曜": "どよう",
    "昔": "むかし",
    "席": "せき",
    "娘": "むすめ",
    "僕": "ぼく",
}


def L(src, x=540, y=640, w=1000, **kw):
    return {"src": src, "x": x, "y": y, "w": w, **kw}


def P(src, x, y, w, **kw):  # 物（白フチなし）
    return {"src": src, "x": x, "y": y, "w": w, "outline": False, **kw}


def face(src, **kw):  # 顔のアップ
    return L(src, x=560, y=600, w=1180, **kw)


def bust(src, **kw):
    return L(src, x=560, y=700, w=960, **kw)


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
    if spk != SORIN:
        c["speaker"] = spk
    if role == "M":
        c.setdefault("intonation", 1.1)
    c.update(kw)
    return c


def pface(src, **kw):  # 全身の絵（ベビーカー）の上半身アップ
    return L(src, x=540, y=560, w=1500, **kw)


def full(src, x=420, y=700, w=560, **kw):  # 全身（ベビーカーごと）
    return L(src, x=x, y=y, w=w, **kw)


OKU = lambda **kw: P("gen_okuseki.png", kw.pop("x", 540), kw.pop("y", 690), kw.pop("w", 900), **kw)
MADO = lambda **kw: P("gen_madogiwa.png", kw.pop("x", 540), kw.pop("y", 690), kw.pop("w", 900), **kw)

TOP = lambda **kw: P("gen_okuseki_top.png", kw.pop("x", 540), kw.pop("y", 760), kw.pop("w", 900), **kw)  # ストーブの映らない上半分

slides = [
    # ---- A：日常・モヤモヤ（0 フレーム目＝喫茶店でベビーカーを押す父と店長）
    cut("M", "ベビーカーの方は\n一番奥へどうぞ",
        [full("papa_cry.png", x=330, y=700, w=500, anim="none"), L("master_smile.png", x=800, y=880, w=520, anim="none")],
        bg=CAFE, marks=[mk("sweat", 470, 760, 110)], se=se("papa1.mp3", 0, 0.5), zoom="in", intonation=0.7, pitch=-0.03),
    cut("W", "また一番奥の\n角の席…", [pface("papa_cry.png")], fx="gloom",
        marks=[mk("sweat", 860, 780, 130)], se=se("shock1.mp3", 0, 0.4), intonation=0.85),
    cut("N", "育休中の僕の\n息抜きはこの店", [full("papa_smile.png", x=540, y=700, w=520, anim="hop")], bg=CAFE, bgBlur=True,
        marks=[mk("sparkle", 840, 900, 120, at=0.15)], se=se("kira2.mp3", 0, 0.45), zoom="left"),
    cut("N", "娘はなぜか\nこの店だとよく寝る", [full("papa_laugh.png", x=540, y=760, w=480, anim="none")], bg=CAFE, bgBlur=True,
        marks=[mk("word", 830, 1250, 130, text="すやぁ", at=0.2)], se=se("heart2.mp3", 0.1, 0.4), zoom="in"),
    cut("N", "窓ぎわは\n明るい人気の席", [MADO(enter="fade")], bg=CAFE, bgBlur=True, zoom="right"),
    cut("N", "なのに僕だけ\n毎回 一番奥", [TOP(enter="pop"), P("yoyaku_omote.png", 560, 1100, 400, at=0.2, enter="pop")], bg=CAFE, bgBlur=True,
        se=se("don-1.mp3", 0, 0.5), zoom="in"),
    cut("W", "ママばかりの店で\n僕はじゃまかな…", [pface("papa_cry.png")], fx="gloom",
        marks=[mk("gloomLines", 250, 760, 120)], se=se("shock1.mp3", 0, 0.45), intonation=0.85),
    cut("N", "ある土曜の昼\n窓ぎわが空いた", [MADO(w=1000, y=640)], bg=CAFE, bgBlur=True,
        marks=[mk("exclaim", 880, 820, 150, at=0.2)], se=se("surprise1.mp3", 0.15, 0.5), zoom="in"),
    cut("W", "あの窓ぎわに\n移れますか？", [full("papa_smile.png", x=540, y=700, w=520, anim="nod")], bg=CAFE, bgBlur=True,
        intonation=1.15),
    cut("M", "すみません\n窓ぎわはちょっと…", [bust("master_cry.png", anim="none")], bg=CAFE, bgBlur=True,
        marks=[mk("sweat", 860, 820, 120)], se=se("don-1.mp3", 0, 0.5), intonation=0.8, speed=1.35),
    cut("W", "空いてますよね？\n僕だけダメですか", [pface("papa_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 880, 760, 150)], se=se("tsukkomi-1.mp3", 0, 0.65), intonation=1.45, pitch=0.04, speed=1.2),
    cut("W", "子連れの男は\n迷惑ですよね！", [face("papa_angry.png", anim="shake")], fx="shuchu", fxColor="#b3121b",
        se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.05, speed=1.2, camera="shake"),
    cut("W", "もう\n来ません", [full("papa_cry.png", x=540, y=700, w=520, anim="shake")], fx="gloom",
        se=se("shock2.mp3", 0, 0.5), intonation=0.8, speed=1.1),
    # ---- B：真相（切ない）
    cut("N", "店長は黙って\n頭を下げた", [bust("master_cry.png", anim="bow")], bg=CAFE, bgBlur=True, zoom="out"),
    cut("N", "夜 家に着いて\n忘れ物に気づいた", [full("papa_angry.png", x=540, y=760, w=480, anim="none")], bg="bg_jutaku_yoru.jpg", bgBlur=True,
        marks=[mk("word", 820, 1250, 150, text="あっ", at=0.2)], se=se("surprise1.mp3", 0.15, 0.5)),
    cut("N", "娘のお気に入りの\nおしゃぶり…", [P("oshaburi.png", 540, 820, 460, enter="drop")], bg="bg_jutaku_yoru.jpg", bgBlur=True,
        se=se("papa1.mp3", 0, 0.45)),
    cut("N", "気まずくて閉店前に\nそっと戻ると", [full("papa_cry.png", x=780, y=880, w=380, anim="none", enter="slideL")], bg=CAFE,
        se=se("papa1.mp3", 0, 0.4), zoom="in"),
    cut("N", "奥の席の足元に\n小さなストーブ", [OKU(enter="fade")], bg=CAFE, bgBlur=True, flash=True,
        se=se("text-impact3.mp3", 0, 0.55), zoom="in"),
    cut("N", "ベビーカーの陰で\n見えなかった", [P("gen_okuseki.png", 520, 120, 1700)], bg=CAFE, bgBlur=True,
        marks=[mk("sparkle", 760, 1500, 130, at=0.15)], se=se("kira2.mp3", 0.05, 0.5), zoom="right"),
    cut("W", "だからいつも\nすぐ寝たのか…！", [pface("papa_cry.png")], fx="shuchu", fxColor="#1b1b1b", flash=True,
        se=se("surprise1.mp3", 0, 0.55), intonation=1.3, hold=0.5),
    cut("N", "あの「予約席」の\n札を裏返すと", [P("yoyaku_omote.png", 540, 800, 760, enter="drop")], bg=CAFE, bgBlur=True,
        se=se("papa1.mp3", 0, 0.5)),
    cut("N", "土曜昼\nベビーカー優先", [P("yoyaku_ura.png", 540, 780, 960, enter="pop")], bg=CAFE, bgBlur=True, flash=True,
        marks=[mk("exclaim", 930, 780, 150, at=0.2)], se=se("text-impact3.mp3", 0, 0.6), hold=0.2),
    cut("W", "えっ…！？", [pface("papa_cry.png")], fx="shuchu", fxColor="#1b1b1b",
        se=se("surprise1.mp3", 0, 0.5), intonation=1.3, hold=0.4),
    cut("M", "窓ぎわは\nすき間風が寒いの", [MADO(), L("master_smile.png", x=820, y=1140, w=380, at=0.2, enter="slideR")], bg=CAFE, bgBlur=True,
        intonation=1.2, speed=1.2),
    cut("M", "ドアのベルでも\n起きちゃうでしょ", [P("gen_madogiwa.png", 200, 300, 1700), P("ring_red.png", 600, 820, 260, at=0.2, enter="pop")],
        bg=CAFE, bgBlur=True, intonation=1.2, speed=1.2),
    cut("N", "混む土曜の昼も\n他を断り空けてた", [OKU(w=800, y=760)], bg=CAFE, bgBlur=True,
        se=se("shock2.mp3", 0, 0.35), zoom="left"),
    cut("M", "お昼は一番の\nかせぎどきだけどね", [bust("master_laugh.png", anim="nod")], bg=CAFE, bgBlur=True, intonation=1.15, speed=1.2),
    cut("W", "なんで\n黙ってたんですか", [pface("papa_cry.png")], fx="gloom", intonation=1.0),
    cut("M", "特別扱いって\n思われたら嫌でしょ", [bust("master_smile.png", anim="nod")], bg=CAFE, bgBlur=True, intonation=1.15, speed=1.2),
    cut("M", "私も昔ね\n赤ちゃん連れで", [bust("master_cry.png")], bg="bg_city_rain.jpg", bgBlur=True, past=True, intonation=1.0, speed=1.15),
    cut("M", "お店を\n追い出されたの", [face("master_cry.png", anim="shake")], fx="gloom",
        marks=[mk("gloomLines", 250, 760, 120)], se=se("shock2.mp3", 0, 0.4), intonation=0.9, speed=1.1, hold=0.4),
    cut("W", "ひどいこと言って\nすみませんでした", [full("papa_cry.png", x=540, y=700, w=520, anim="bow")], bg=CAFE, bgBlur=True,
        marks=[mk("sweat", 820, 760, 110)], intonation=0.9, speed=1.05, bgmMute=True, hold=0.3),
    # ---- C：和解・後日談（温かい）
    cut("M", "また来てね\n席 空けとくから", [bust("master_laugh.png", anim="nod")], bg=CAFE, bgBlur=True, intonation=1.3,
        speech="また来てね、せき、あけとくから"),
    cut("N", "翌週\n土曜の昼", [full("papa_smile.png", x=540, y=700, w=520, anim="hop")], bg=CAFE,
        marks=[mk("sparkle", 860, 880, 120, at=0.15)], se=se("correct2.mp3", 0, 0.45)),
    cut("M", "ベビーカーの方は\n一番奥へどうぞ", [bust("master_laugh.png", anim="nod")], bg=CAFE, bgBlur=True,
        se=se("kira2.mp3", 0, 0.45), intonation=1.35, pitch=0.02, speed=1.05, hold=0.2),
    cut("W", "はい！\nいつもの席で", [pface("papa_laugh.png", anim="hop")], fx="burstYellow",
        marks=[mk("blush", 560, 1000, 300)], se=se("correct2.mp3", 0, 0.45), intonation=1.35),
    cut("N", "ストーブの前で\n娘がすやすや", [full("papa_laugh.png", x=420, y=700, w=500, anim="none"), P("stove.png", 820, 1260, 300, at=0.15, enter="pop")],
        bg=CAFE, bgBlur=True, marks=[mk("word", 820, 1100, 120, text="すやぁ", at=0.3)], se=se("heart2.mp3", 0.1, 0.4), hold=0.3),
    # 最後：言い切ったら終わり（冒頭の「一番奥へどうぞ」に戻る）
    cut("N", "奥の席は\n一番あったかかった",
        [full("papa_laugh.png", x=330, y=700, w=500), L("master_laugh.png", x=790, y=880, w=520, at=0.15, enter="pop")],
        bg=CAFE, fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], speed=1.2),
]

BGM = lambda f, t, c, n: {"file": f, "title": t, "credit": c, "page": f"https://opentracks.com/bgm/detail/{n}", "opentracks": n}
ep = {
    "id": ID,
    "style": "chokotto",
    "fps": 60,
    "head": "two",
    "capStyle": "outline",
    "title": "毎週、ベビーカーの僕だけ一番奥の席に通す店長→窓ぎわを頼んで怒鳴った結果...",
    "storyTitle": ["ちょこっと日和", "僕だけ奥の席"],
    "voice": {"speaker": SORIN, "speed": 1.3, "name": "雀松朱司"},
    "voiceNames": ["もち子さん"],
    "bgm": BGM("shumatsu_kyoto.mp3", "週末京都現実逃避", "しゃろう", 10943),
    "bgmVolume": 0.13,
    "bgm2": BGM("erica.mp3", "Erica", "もっぴーさうんど", 1545),
    "bgm2At": next(i for i, x in enumerate(slides) if x["text"].startswith("店長は黙って")),
    "bgm2Volume": 0.24,
    "bgm3": BGM("hoshi_hasen.mp3", "星の破線", "稿屋 隆", 119),
    "bgm3At": next(i for i, x in enumerate(slides) if x["text"].startswith("また来てね")),
    "bgm3Volume": 0.22,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや（一部の背景は画像生成AIで作成）"}},
    "cast": {"protagonist": "papa", "type": "father-30s", "others": ["master"], "firstFrame": "scene",
             "thumbAt": 35.9, "generated": ["gen_okuseki.png", "gen_madogiwa.png"]},
    "description": "育休中、ベビーカーで通う近所の喫茶店。なぜか僕だけ、毎回いちばん奥の角の席に通される。窓ぎわが空いた日、移りたいと頼んでも断られ、ついに声を荒げてしまい――。\n忘れ物を取りに戻った閉店前、奥の席の足元で見たものとは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "ほっこり", "育休", "パパ", "Shorts"],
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
