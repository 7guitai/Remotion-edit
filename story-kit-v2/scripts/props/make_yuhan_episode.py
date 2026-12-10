"""「夕飯だけ聞く娘」（yuhan-kiku-chokotto-short）の台本 JSON を作る。4 本目（2026-12-13 公開）。

  .venv/bin/python scripts/props/make_yuhan_episode.py

配役の幅（AGENTS.md「配役の幅」）を入れた最初の回：主人公＝一人暮らしの 70 代の父（いらすとや「いろいろな表情の電話をする人（高齢男性）」jii_*、
電話をしている絵なので話と絵が合う）、娘＝「電話をする会社員（女性）」を茶髪・ベージュの上着に塗り替え musume_*。
0 フレーム目は scene（和室・カップめん・電話する父）。Gemini の画像生成で段ボールのおかず gen_box.png・夜の台所 gen_sakuoki.png。
企画は Neon の A-2（8.4）。声：父（ナレと父）＝麒ヶ島宗麟 53、娘＝冥鳴ひまり 14。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "yuhan-kiku-chokotto-short"

SORIN, HIMARI = 53, 14
ROLE = {  # 話し手 → (字幕のフチの色, 声)
    "N": ("navy", SORIN),  # ナレーション（父の心の声）
    "W": ("pink", SORIN),  # 父のセリフ
    "M": ("green", HIMARI),  # 娘
}
WA, GEN, KIT, NOF = "bg_washitsu.jpg", "bg_genkan.png", "bg_kitchen_yoru.jpg", "bg_office_night.jpg"

READ = {
    "晩ごはん": "ばんごはん",
    "何食べた": "なにたべた",
    "何？": "なに？",
    "7時": "しちじ",
    "23時": "にじゅうさんじ",
    "11時": "じゅういちじ",
    "3年": "さんねん",
    "三日後": "みっかご、",
    "作りおき": "つくりおき",
    "煮魚": "にざかな",
    "卵焼き": "たまごやき",
    "肉じゃが": "にくじゃが",
    "献立": "こんだて",
    "毎日ちゃんと": "まいにち、ちゃんと",
    "補う": "おぎなう",
    "1分": "いっぷん",
    "残業前": "ざんぎょうまえ",
    "温め方": "あたためかた",
    "倒れるまで": "たおれるまで、",
    "平気": "へいき",
    "強がる": "つよがる",
    "一枚": "いちまい",
    "俺": "おれ",
    "妻": "つま",
    "娘": "むすめ",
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


def box(x=540, y=820, w=900, **kw):
    return P("gen_box.png", x, y, w, **kw)


def memo(x=540, y=760, w=860, **kw):
    return P("memo_kondate.png", x, y, w, **kw)


slides = [
    # ---- A：日常・モヤモヤ（0 フレーム目＝和室で電話する父とカップめん）
    cut("M", "お父さん\n晩ごはん何食べた？",
        [L("musume_smile.png", x=290, y=820, w=560, anim="none"), L("jii_angry.png", x=770, y=760, w=640, anim="none"),
         P("cupmen.png", 560, 1260, 300, anim="none")],
        bg=WA, marks=[mk("anger", 900, 820, 130)], se=se("tsukkomi-1.mp3", 0, 0.6), zoom="in", intonation=0.8, speed=1.2),
    cut("W", "またそれか…\nカップめんだ", [face("jii_angry.png")], fx="gloom",
        marks=[mk("gloomLines", 250, 760, 120)], se=se("shock1.mp3", 0, 0.4), intonation=0.8),
    cut("M", "そう\nじゃあね", [bust("musume_smile.png", anim="none")], bg=NOF, bgBlur=True,
        se=se("papa1.mp3", 0, 0.5), intonation=0.8, zoom="left"),
    cut("N", "電話はそれだけで\n切れた", [P("cupmen.png", 540, 860, 560, anim="float")], bg=WA, bgBlur=True,
        marks=[mk("sweat", 820, 860, 120)], se=se("stupid3.mp3", 0, 0.45)),
    cut("N", "妻が亡くなって\n3年", [P("butsudan.png", 540, 800, 620, anim="none")], bg=WA, bgBlur=True, zoom="out"),
    cut("N", "娘は毎晩7時に\n電話をよこす",
        [L("musume_smile.png", x=300, y=860, w=560, enter="slideL"), L("jii_angry.png", x=790, y=860, w=560, at=0.15, enter="slideR")],
        bgColor="#f3e6cf", se=se("papa1.mp3", 0.15, 0.45)),
    cut("N", "世間話もせず\n聞くのは夕飯だけ", [bust("jii_angry.png", anim="none")], bg=WA, bgBlur=True, zoom="right"),
    cut("N", "たまには話したい\n俺の気持ちも知らず", [L("jii_cry.png", x=540, y=880, w=660, anim="none")], bg=WA, bgBlur=True,
        se=se("shock1.mp3", 0, 0.35), zoom="left"),
    cut("W", "ボケてないか\n試してるのか…", [face("jii_angry.png", anim="shake")], fx="shuchu", fxColor="#1b1b1b",
        marks=[mk("anger", 880, 760, 150)], se=se("don-1.mp3", 0, 0.55), intonation=0.9),
    cut("N", "その晩も\n7時ちょうど", [P("cupmen.png", 540, 860, 520, enter="drop")], bg=WA, bgBlur=True,
        marks=[mk("exclaim", 860, 860, 140, at=0.2)], se=se("surprise1.mp3", 0.1, 0.5)),
    cut("M", "お父さん\n今日は何食べた？", [bust("musume_smile.png", anim="nod")], bg=NOF, bgBlur=True,
        intonation=0.85, zoom="in"),
    cut("W", "いい加減に\nしろ！", [face("jii_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 880, 760, 170)], se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.04, speed=1.2, camera="shake"),
    cut("W", "見張るなら\nもう電話するな！", [face("jii_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 880, 760, 170)], se=se("text-impact3.mp3", 0, 0.65), intonation=1.7, pitch=0.06, speed=1.2, camera="shake"),
    cut("M", "…ごめん", [face("musume_cry.png")], fx="gloom",
        marks=[mk("gloomLines", 250, 760, 120)], se=se("shock2.mp3", 0, 0.45), intonation=0.7, hold=0.4),
    # ---- B：真相（切ない）
    cut("N", "その晩から\n電話は鳴らない", [L("jii_cry.png", x=540, y=880, w=660, anim="none")], bg=WA, bgBlur=True,
        se=se("shock1.mp3", 0, 0.4), zoom="in"),
    cut("N", "三日後\n娘から荷物が届いた", [box(enter="drop")], bg=GEN, bgBlur=True,
        se=se("don-1.mp3", 0, 0.5)),
    cut("N", "手作りのおかずが\nぎっしり", [box(w=1000, x=540, y=780)], bg=GEN, bgBlur=True,
        marks=[mk("sparkle", 880, 820, 130, at=0.15)], se=se("kira2.mp3", 0.05, 0.55), zoom="in"),
    cut("N", "肉じゃが 煮魚\n卵焼き…", [P("nikujaga.png", 540, 880, 720, enter="pop", anim="float")], bg=GEN, bgBlur=True,
        se=se("papa1.mp3", 0, 0.45), zoom="right", speech="にくじゃが、にざかな、たまごやき"),
    cut("N", "温め方のメモの\n裏を見ると…", [box(w=1000, x=540, y=780), P("ring_red.png", 640, 980, 300, at=0.25, enter="pop")], bg=GEN, bgBlur=True,
        se=se("surprise1.mp3", 0.2, 0.5)),
    cut("N", "俺が毎晩答えた\n夕飯だった", [memo(enter="drop")], bg=GEN, bgBlur=True, flash=True,
        marks=[mk("exclaim", 920, 780, 150, at=0.2)], se=se("text-impact3.mp3", 0, 0.6)),
    cut("W", "えっ…！？", [face("jii_cry.png")], fx="shuchu", fxColor="#1b1b1b", flash=True,
        se=se("surprise1.mp3", 0, 0.55), intonation=1.3, hold=0.4),
    cut("N", "赤い字で\n野菜ゼロ！", [P("memo_kondate.png", 640, 560, 1500)], bg=GEN, bgBlur=True,
        marks=[mk("word", 900, 1720, 150, text="ハッ", at=0.2)], se=se("shock1.mp3", 0, 0.5), zoom="in"),
    cut("N", "その下に\n届いたおかずの名前", [P("memo_kondate.png", 540, 420, 1150)], bg=GEN, bgBlur=True,
        se=se("surprise1.mp3", 0, 0.5), zoom="out", hold=0.2),
    cut("W", "あいつ…\nこのために…", [face("jii_cry.png")], fx="shuchu", fxColor="#ffffff",
        se=se("shock2.mp3", 0, 0.45), intonation=1.0),
    cut("N", "足りない栄養を\n補うためだった", [memo(w=760, x=540, y=820, anim="float")], bg=WA, bgBlur=True, zoom="right"),


    cut("N", "初めて俺から\n電話をかけた", [bust("jii_cry.png", anim="none")], bg=WA, bgBlur=True,
        se=se("papa1.mp3", 0, 0.45), zoom="left"),
    cut("W", "いつ作ったんだ\nこんなに", [face("jii_cry.png")], fx="gloom", intonation=1.0),
    cut("M", "仕事のあと\n夜にちょっとね", [bust("musume_smile.png", anim="nod")], bg=KIT, bgBlur=True, intonation=1.1, speed=1.2),
    cut("N", "夜中の台所が\n目に浮かんだ", [P("gen_sakuoki.png", 540, 700, 960, enter="fade")], bg=KIT, bgBlur=True,
        se=se("gogogogo1.mp3", 0, 0.35), zoom="in"),
    cut("M", "残業前の1分しか\n電話できなくて", [P("clock_7.png", 540, 760, 640, enter="pop")], bg=NOF, bgBlur=True,
        marks=[mk("sweat", 860, 820, 120, at=0.2)], se=se("papa1.mp3", 0, 0.4), intonation=1.1, speed=1.2),
    cut("M", "心配って言うと\n怒るでしょ", [bust("musume_cry.png")], bg=KIT, bgBlur=True, intonation=1.15, speed=1.2),
    cut("M", "だから夕飯だけ\n聞いてたの", [memo(w=720, x=540, y=800, anim="float")], bg=KIT, bgBlur=True, intonation=1.2, speed=1.2),
    cut("M", "お母さん倒れるまで\n平気って隠してた", [P("butsudan.png", 540, 800, 620, anim="none")], bg=WA, bgBlur=True,
        se=se("shock2.mp3", 0, 0.4), intonation=0.95, speed=1.15, zoom="in"),
    cut("M", "私…\n気づけなかったから", [face("musume_cry.png", anim="shake")], fx="gloom",
        marks=[mk("gloomLines", 250, 760, 120)], intonation=0.9, speed=1.1, hold=0.4),
    cut("W", "すまなかった\n本当に…", [bust("jii_cry.png", anim="bow")], bg=WA, bgBlur=True,
        marks=[mk("sweat", 860, 820, 110)], intonation=0.9, speed=1.05, bgmMute=True, hold=0.3),
    # ---- C：和解・後日談（温かい）
    cut("M", "明日も7時に\n電話していい？", [bust("musume_smile.png", anim="nod")], bg=KIT, bgBlur=True, intonation=1.25),
    cut("W", "ああ\n待ってる",
        [L("musume_smile.png", x=300, y=860, w=560), L("jii_smile.png", x=790, y=860, w=560, anim="nod")], bgColor="#f3e6cf",
        marks=[mk("blush", 790, 1180, 220)], se=se("kira2.mp3", 0, 0.45)),
    cut("N", "次の晩\n7時ちょうど", [bust("jii_smile.png", anim="hop")], bg=WA, bgBlur=True,
        marks=[mk("sparkle", 860, 880, 120, at=0.15)], se=se("correct2.mp3", 0, 0.45)),
    cut("M", "お父さん\n晩ごはん何食べた？", [bust("musume_laugh.png", anim="nod")], bg=KIT, bgBlur=True,
        intonation=1.35, pitch=0.02, speed=1.05, hold=0.2),
    cut("W", "お前の\n肉じゃがだ", [L("jii_laugh.png", x=650, y=760, w=780), P("nikujaga.png", 260, 1180, 380, at=0.15, enter="pop")],
        bg=WA, se=se("kira2.mp3", 0, 0.5), intonation=1.3),
    cut("W", "毎日ちゃんと\n食べてるぞ", [P("nikujaga.png", 540, 860, 760, anim="float")], bg=WA, bgBlur=True,
        marks=[mk("sparkle", 860, 860, 130, at=0.1)], se=se("kira2.mp3", 0, 0.45), intonation=1.3),
    cut("W", "うまかったぞ", [face("jii_laugh.png", anim="hop")], fx="burstYellow",
        marks=[mk("sparkle", 880, 740, 140)], se=se("correct2.mp3", 0, 0.45), intonation=1.35, hold=0.2),
    cut("M", "…うん！", [face("musume_laugh.png", anim="hop")], fx="sparkle",
        marks=[mk("blush", 560, 1040, 320)], se=se("chan-chan1.mp3", 0.1, 0.4), intonation=1.4, pitch=0.04, hold=0.3),
    # 最後：言い切ったら終わり（冒頭の「何食べた？」に戻る）
    cut("N", "「何食べた？」は\n「元気？」だった",
        [L("jii_laugh.png", x=300, y=740, w=640, enter="fade"), L("musume_laugh.png", x=790, y=740, w=640, enter="fade")],
        fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], speed=1.2, speech="なにたべたは、げんき、だった"),
]

BGM = lambda f, t, c, n: {"file": f, "title": t, "credit": c, "page": f"https://opentracks.com/bgm/detail/{n}", "opentracks": n}
ep = {
    "id": ID,
    "style": "chokotto",
    "fps": 60,
    "head": "two",
    "capStyle": "outline",
    "title": "毎晩7時、夕飯だけ聞いてすぐ切る娘→怒鳴った3日後に届いた箱の中身...",
    "storyTitle": ["ちょこっと日和", "夕飯だけ聞く娘"],
    "voice": {"speaker": SORIN, "speed": 1.3, "name": "麒ヶ島宗麟"},
    "voiceNames": ["冥鳴ひまり"],
    "bgm": BGM("honwaka_puppu.mp3", "ほんわかぷっぷー", "もっぴーさうんど", 1854),
    "bgmVolume": 0.14,
    "bgm2": BGM("lost_sharou.mp3", "lost", "しゃろう", 2442),
    "bgm2At": next(i for i, x in enumerate(slides) if x["text"].startswith("その晩から")),
    "bgm2Volume": 0.24,
    "bgm3": BGM("manabiya.mp3", "学び舎の風景", "稿屋 隆", 204),
    "bgm3At": next(i for i, x in enumerate(slides) if x["text"].startswith("明日も7時")),
    "bgm3Volume": 0.22,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや（一部の背景・物は画像生成AIで作成）"}},
    "cast": {"protagonist": "jii", "type": "elderly-man", "others": ["musume"], "firstFrame": "two",
             "thumbAt":29.5, "generated": ["gen_box.png", "gen_sakuoki.png"]},
    "description": "妻を亡くして一人暮らしの父に、娘は毎晩7時に電話をかけてくる。でも聞くのは「晩ごはん何食べた？」だけ。見張られている気がして、ついに怒鳴ってしまい――。\n三日後に届いた荷物のすき間に、一枚のメモがはさまっていた。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "ほっこり", "親子", "一人暮らし", "Shorts"],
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
