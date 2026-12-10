"""「私だけ止める誘導員」（yudoin-tomaru-chokotto-short）の台本 JSON を作る。

  .venv/bin/python scripts/props/make_yudo_episode.py   → src/episodes/yudoin-tomaru-chokotto-short.json

伸びている 2ch 風ショート（2chおもしろ料理店）の演出の型に寄せた最初の 1 本（2026-12-10）：
- 上の帯 2 行（シリーズ名＋題）、字幕は「白い文字＋話し手の色のフチ」（ナレ＝紺・私＝ピンク・誘導員＝緑・作業員の女性＝橙）、名札なし
- 60fps、1 カット ≈1.4 秒（44 カット・約 62 秒）、声 1.3 倍・文の間 ≈0.1 秒
- 背景 4 種＋色背景（集中線・放射・どんより・キラキラ）、漫符と書き文字、効果音 30 回以上、白フラッシュ
- BGM 3 段（日常 → 切ない → 温かい）、決めの一言だけ BGM を止める
- 字幕と読み上げは同じ文（読みのためにひらがなにするのは speech だけ）
- 話し手ごとに声は 1 つ（私とナレ＝冥鳴ひまり 14、誘導員＝青山龍星ノーマル 13、作業員の女性＝春日部つむぎ 8）。感情は intonation/pitch で付ける
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "yudoin-tomaru-chokotto-short"

HIMARI, RYUSEI, TSUMUGI = 14, 13, 8
ROLE = {  # 話し手 → (字幕のフチの色, 声)
    "N": ("navy", HIMARI),  # ナレーション（私の心の声）
    "W": ("pink", HIMARI),  # 私のセリフ
    "Y": ("green", RYUSEI),  # 誘導員
    "S": ("orange", TSUMUGI),  # 作業員の女性
}
J, E, O, G = "bg_jutaku_hiru.jpg", "bg_town_evening.jpg", "bg_office.jpg", "bg_genkan.png"

# 読み上げの読み（字幕はそのまま、speech だけ置き換える）
READ = {
    "誘導員": "ゆうどういん",
    "反対側": "はんたいがわ",
    "３分": "さんぷん",
    "継ぎ目": "つぎめ",
    "足元": "あしもと",
    "口下手": "くちべた",
    "今朝": "けさ",
    "翌朝": "よくあさ",
    "駆け寄った": "かけよった",
    "駆け寄ってきた": "かけよってきた",
    "挟まっちゃう": "はさまっちゃう",
    "片づけ中": "かたづけちゅう",
    "おろしたて": "おろしたて",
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
    c.update(kw)
    return c


ROAD = P("road_strip.png", 540, 1230, 1080)
GENBA = P("kouji_genba.png", 820, 560, 520)
STICK = P("yudoubou.png", 860, 980, 330, rot=28)

slides = [
    # ---- A：日常（0〜17）
    cut("Y", "そこの人！\n止まって！",
        [GENBA, ROAD, L("yudo_angry.png", x=470, y=640, w=900, anim="shake"), STICK],
        bg=J, fx="shuchu", fxColor="#ffffff", marks=[mk("exclaim", 880, 760, 180)],
        se=se("text-impact3.mp3", 0, 0.7), zoom="in", intonation=1.5, pitch=0.04, speed=1.2),
    cut("W", "えっ…また\n私だけ！？", [face("dau_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 860, 800, 150)], se=se("tsukkomi-1.mp3", 0, 0.7), intonation=1.6, pitch=0.06, speed=1.2, camera="shake"),
    cut("N", "毎朝通る\n駅までの近道",
        [GENBA, ROAD, L("yudo_angry.png", x=700, y=900, w=420, anim="none"), L("dau_smile.png", x=290, y=880, w=470, enter="slideL")],
        bg=J, se=se("papa1.mp3", 0, 0.5), zoom="left"),
    cut("N", "工事中の歩道で\n誘導員さんが", [bust("yudo_angry.png", anim="none"), P("yudoubou.png", 880, 1050, 340, rot=30)],
        bg=J, bgBlur=True, se=se("don-1.mp3", 0, 0.5)),
    cut("N", "ほかの人は\n笑顔で通すのに",
        [L("yudo_smile.png", x=540, y=640, w=1000, anim="nod")],
        bg=J, bgBlur=True, marks=[mk("sparkle", 900, 720, 120)], se=se("kira2.mp3", 0.1, 0.5), zoom="right"),
    cut("N", "私の番だけ\nピタッと止める", [face("yudo_angry.png", anim="none")], fx="shuchu", fxColor="#1b1b1b",
        marks=[mk("word", 830, 1350, 150, text="ピタッ", at=0.2)], se=se("text-impact3.mp3", 0.2, 0.6), camera="shake"),
    cut("Y", "反対側を\n回ってください", [bust("yudo_think.png", anim="none")], bg=J, bgBlur=True,
        se=se("gogogogo1.mp3", 0, 0.45), zoom="out", intonation=0.9),
    cut("N", "遠回りで\n毎朝３分のロス", [bust("dau_shock.png")], fx="gloom",
        marks=[mk("sweat", 860, 820, 110)], se=se("shock2.mp3", 0, 0.5)),
    cut("N", "声も顔も\nぶっきらぼう",
        [L("yudo_think.png", x=320, y=820, w=640, anim="none"), L("dau_angry.png", x=780, y=820, w=600, flip=True, at=0.15, enter="slideR")],
        bg=J, marks=[mk("anger", 930, 880, 120, at=0.3)], se=se("tsukkomi-1.mp3", 0.15, 0.6)),
    cut("W", "私 何か\nしましたっけ…", [face("dau_cry.png")], fx="gloom",
        marks=[mk("gloomLines", 250, 760, 130)], se=se("shock2.mp3", 0, 0.4), intonation=0.85),
    cut("N", "そして\n大事なプレゼンの朝", [P("pumps.png", 540, 900, 760, enter="drop", anim="float")], bg=G, bgBlur=True,
        marks=[mk("sparkle", 840, 900, 120, at=0.3)], se=se("papa1.mp3", 0, 0.5), flash=True),
    cut("N", "おろしたての\nパンプスで出た",
        [bust("dau_smile.png", anim="hop"), P("pumps.png", 830, 1300, 340, at=0.2, enter="pop")],
        bg=G, bgBlur=True, marks=[mk("sparkle", 230, 760, 110)], se=se("kira2.mp3", 0.2, 0.5), zoom="right"),
    cut("N", "時間はギリギリ\n急いで現場へ", [face("dau_shock.png")], fx="shuchu", fxColor="#ffffff",
        marks=[mk("sweat", 880, 760, 130)], se=se("flee1.mp3", 0, 0.5), camera="shake"),
    cut("N", "なのに\nまた私だけ…！", [face("yudo_angry.png", anim="none"), STICK], fx="shuchu", fxColor="#e8121e",
        marks=[mk("exclaim", 880, 760, 170)], se=se("gogogogo1.mp3", 0, 0.55)),
    cut("W", "いい加減に\nしてください！", [face("dau_angry.png", anim="shake")], fx="burstRed", camera="shake",
        marks=[mk("anger", 870, 780, 160), mk("anger", 220, 900, 110, at=0.25)], se=se("text-impact3.mp3", 0, 0.7),
        intonation=1.7, pitch=0.08, speed=1.2),
    cut("W", "嫌がらせ\nですか！？",
        [L("yudo_think.png", x=790, y=860, w=560, anim="none"), L("dau_angry.png", x=330, y=760, w=700, anim="shake")],
        fx="shuchu", fxColor="#e8121e", se=se("don-1.mp3", 0, 0.6), intonation=1.7, pitch=0.08, speed=1.2),
    # ---- B：すれ違い（18〜32）
    cut("N", "彼は黙って\n頭を下げた", [bust("yudo_think.png", anim="bow")], bg=J, bgBlur=True,
        se=se("shock1.mp3", 0, 0.4), zoom="out"),
    cut("N", "私は返事も待たず\n走り去った", [L("dau_cry.png", x=540, y=700, w=820, enter="slideR")], bg=J,
        marks=[mk("sweat", 820, 780, 110)], se=se("flee1.mp3", 0, 0.5)),
    cut("N", "その日は一日\n胸が重かった", [bust("dau_cry.png")], bg=O, fx="gloom", zoom="in"),
    cut("N", "その帰り道\n現場を通ると",
        [GENBA, ROAD, L("dau_cry.png", x=300, y=900, w=440, enter="slideL")], bg=E, zoom="right"),
    cut("S", "あっ！\n今朝のお姉さん！", [bust("sagyo_w_idea_h.png", anim="hop")], bg=E, bgBlur=True,
        se=se("surprise1.mp3", 0, 0.5), intonation=1.25),
    cut("N", "作業員の女性が\n駆け寄ってきた",
        [L("sagyo_w_smile_h.png", x=300, y=800, w=620, enter="slideL"), L("dau_surprise.png", x=790, y=820, w=600)],
        bg=E, se=se("papa1.mp3", 0, 0.5)),
    cut("S", "ちょっと\n足元を見て", [bust("sagyo_w_smile_h.png")], fx="burstYellow",
        marks=[mk("sparkle", 860, 760, 120)], se=se("kira2.mp3", 0, 0.5), zoom="in"),
    cut("N", "鉄板の継ぎ目に\n細いすき間",
        [P("tetsuban_gap.png", 540, 760, 1000), P("ring_red.png", 540, 830, 460, at=0.35, enter="pop")],
        bg=E, bgBlur=True, flash=True, se=se("text-impact3.mp3", 0.35, 0.6), zoom="in"),
    cut("S", "ヒールだと\n挟まっちゃうの",
        [P("tetsuban_gap.png", 540, 760, 1000), P("pumps.png", 560, 720, 520, rot=-28, at=0.1, enter="drop")],
        bg=E, bgBlur=True, marks=[mk("shock", 560, 740, 150, at=0.35)], se=se("shock1.mp3", 0.35, 0.5)),
    cut("N", "前の人の足元は\nスニーカー", [P("sneaker.png", 540, 840, 900, anim="float")], fx="burstYellow", flash=True,
        marks=[mk("exclaim", 900, 760, 160, at=0.2)], se=se("surprise1.mp3", 0, 0.5)),
    cut("N", "私だけ\nパンプスだった", [P("pumps.png", 540, 760, 820, anim="float")], fx="shuchu", fxColor="#ffffff", bgColor="#ffe9a8",
        marks=[mk("word", 830, 720, 150, text="ハッ！", at=0.15)], se=se("correct2.mp3", 0.1, 0.4)),
    cut("S", "先週 ヒールで\n転んだ人がいてね", [bust("sagyo_w_idea_h.png", anim="none")], fx="gloom",
        marks=[mk("sweat", 860, 820, 110)], se=se("shock2.mp3", 0, 0.45), intonation=0.95),
    cut("S", "マットが届くまで\n止めてたのよ",
        [P("tetsuban_mat.png", 540, 800, 1000, enter="drop")], bg=E, bgBlur=True,
        marks=[mk("sparkle", 860, 760, 120, at=0.3)], se=se("kira2.mp3", 0.2, 0.5)),
    cut("S", "あの人 口下手で\n言えなくてね", [bust("sagyo_w_smile_h.png", anim="nod")], bg=E, bgBlur=True, zoom="left"),
    cut("W", "嫌がらせじゃ\nなかった…", [face("dau_surprise.png")], fx="shuchu", fxColor="#1d3aa6", flash=True,
        se=se("shock1.mp3", 0, 0.45), intonation=0.8, speed=1.1),
    # 決めの一言：BGM を止める
    cut("N", "毎朝 私の足を\n守ってくれてた", [face("dau_cry.png", anim="none")], fx="sparkle", bgmMute=True, zoom="in",
        intonation=0.9, speed=1.15),
    # ---- C：和解〜後日談（33〜43）
    cut("N", "片づけ中の彼に\n駆け寄った",
        [L("yudo_think.png", x=770, y=840, w=600, anim="none"), L("dau_cry.png", x=300, y=820, w=600, enter="slideL")],
        bg=E, se=se("flee1.mp3", 0, 0.45)),
    cut("W", "今朝は本当に\nすみません！", [bust("dau_cry.png", anim="bow")], bg=E, bgBlur=True,
        marks=[mk("sweat", 860, 800, 110)], se=se("papa1.mp3", 0, 0.45), intonation=1.1, speed=1.12),
    cut("Y", "いや…\n言わない俺が悪い", [bust("yudo_think.png", anim="none")], bg=E, bgBlur=True,
        marks=[mk("blush", 540, 1150, 300, at=0.3)], intonation=0.9, zoom="in"),
    cut("Y", "転ばなくて\nよかった", [face("yudo_smile.png")], fx="sparkle",
        marks=[mk("blush", 540, 1150, 360, at=0.2), mk("sparkle", 880, 740, 120)], se=se("kira2.mp3", 0, 0.5), intonation=1.1),
    cut("N", "怖いと思ってた目は\nすごく優しかった", [face("yudo_laugh.png")], bg=E, bgBlur=True,
        marks=[mk("sparkle", 880, 760, 130, at=0.2)], se=se("kira2.mp3", 0.2, 0.45), zoom="out"),
    cut("N", "翌朝\nいつもの現場へ",
        [GENBA, P("tetsuban_mat.png", 540, 1220, 760), P("cone.png", 90, 1300, 150), P("cone.png", 990, 1300, 150),
         L("dau_smile.png", x=300, y=820, w=480, enter="slideL")],
        bg=J, se=se("papa1.mp3", 0, 0.5), zoom="right"),
    cut("Y", "そこの人！", [bust("yudo_laugh.png"), STICK], fx="shuchu", fxColor="#ffffff",
        marks=[mk("exclaim", 880, 760, 170)], se=se("text-impact3.mp3", 0, 0.65), intonation=1.3, pitch=0.03),
    cut("Y", "どうぞ！\n今日から通れますよ", [face("yudo_laugh.png")], fx="burstYellow",
        marks=[mk("sparkle", 870, 740, 130), mk("blush", 540, 1150, 360, at=0.3)], se=se("correct2.mp3", 0, 0.45), intonation=1.2),
    cut("N", "黒いマットの上を\nまっすぐ歩いた",
        [P("tetsuban_mat.png", 540, 860, 1000), P("pumps.png", 560, 800, 460, at=0.15, enter="drop")],
        bg=J, bgBlur=True, marks=[mk("sparkle", 860, 820, 120, at=0.3)], se=se("kira2.mp3", 0.3, 0.5)),
    # 最後：言い切ったら終わり（冒頭の「止まって！」に戻る）
    cut("N", "あの「止まって」は\n「気をつけて」だった",
        [L("yudo_laugh.png", x=300, y=700, w=720), L("dau_smile.png", x=800, y=720, w=680, at=0.15, enter="pop")],
        fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], se=se("chan-chan1.mp3", 0.4, 0.35), speed=1.2),
]

BGM = lambda f, t, c, n: {"file": f, "title": t, "credit": c, "page": f"https://opentracks.com/bgm/detail/{n}", "opentracks": n}
ep = {
    "id": ID,
    "style": "chokotto",
    "fps": 60,
    "head": "two",
    "capStyle": "outline",
    "title": "【泣ける話】毎朝、私だけ止める工事現場の誘導員→理由を知った結果...",
    "storyTitle": ["ちょこっと日和", "私だけ止める男"],
    "voice": {"speaker": HIMARI, "speed": 1.3, "name": "冥鳴ひまり"},
    "voiceNames": ["青山龍星", "春日部つむぎ"],
    "bgm": BGM("shuffle_shuffle.mp3", "shuffle shuffle", "KK", 5598),
    "bgmVolume": 0.16,
    "bgm2": BGM("jinrou_komoriuta.mp3", "人狼の為の子守唄", "しゃろう", 2853),
    "bgm2At": next(i for i, x in enumerate(slides) if x["text"].startswith("彼は黙って")),
    "bgm2Volume": 0.24,
    "bgm3": BGM("hirahira.mp3", "HIRAHIRA", "もっぴーさうんど", 2307),
    "bgm3At": next(i for i, x in enumerate(slides) if x["text"].startswith("片づけ中")),
    "bgm3Volume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "description": "毎朝、通勤路の工事現場で、なぜか私だけを止める無愛想な誘導員。大事なプレゼンの朝、ついに怒りをぶつけてしまい――。\nその夕方、足元で見つけた「細いすき間」の意味とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "ほっこり", "誤解", "通勤", "Shorts"],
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
