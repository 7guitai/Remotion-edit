"""「子どもたちだけ見て」（hoiku-chokotto-short）。Gemini 執筆（7.71）＋指摘 3 行を反映、保護者のセリフはナレに。僕＝エプロン男性 am_*（玄野武宏 11）、主任＝エプロン女性 aw_*（春日部つむぎ 8）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "hoiku-chokotto-short"

KOTARO, SORIN = 11, 8  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "hk_bg.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "23歳": "にじゅうさんさい、",
    "1年目": "いちねんめ",
    "2か月": "にかげつ",
    "21時": "にじゅういちじ",
    "保育士": "ほいくし",
    "名札": "なふだ",
    "主任": "しゅにん",
    "同期": "どうき",
    "退勤": "たいきん",
    "打刻": "だこく",
    "担任": "たんにん",
    "来春": "らいしゅん",
    "僕": "ぼく",
    "私": "わたし",
}


def L(src, x=540, y=640, w=1000, **kw):
    return {"src": src, "x": x, "y": y, "w": w, **kw}


def P(src, x, y, w, **kw):
    return {"src": src, "x": x, "y": y, "w": w, "outline": False, **kw}


def wide(src, x=540, y=900, w=640, **kw):  # 引き（jiwatto で大きくしない）
    return L(src, x=x, y=y, w=w, keep=True, **kw)


def two(b, j, **kw):  # 左に僕、右に主任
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




OF = "hk_bg_office.jpg"
KIDS = lambda **kw: P("hk_kids.png", kw.pop("x", 540), kw.pop("y", 820), kw.pop("w", 860), keep=True, **kw)
PR = lambda src, w=800, y=800, **kw: P(src, 540, y, w, keep=True, **kw)

slides = [
    cut("J", "あなたは\n子どもたちだけ見て", two("am_cry.png", "aw_angry.png", anim="none"), bg=PH,
        marks=[mk("sweat", 420, 960, 110)], se=se("don-1.mp3", 0, 0.5), intonation=0.7, pitch=-0.03),
    cut("W", "親と話すな\nってこと…？", [L("am_cry.png")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)],
        se=se("shock1.mp3", 0, 0.45), intonation=0.85),
    cut("N", "23歳\n新人の男性保育士", [wide("am_smile.png", y=900, w=600)], bg=PH, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "子どもが好きで\n夢を叶えた", [KIDS(enter="pop")], bg=PH, bgBlur=True, noChar=True, se=se("kira2.mp3", 0, 0.35)),
    cut("N", "来春の担任を目指す\n必死な1年目", [wide("am_smile.png", x=620, y=920, w=560)], bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.4)),
    cut("N", "なのに朝夕の\nお迎えの時間は", [wide("aw_angry.png", x=760, y=900, w=540), wide("am_surprise.png", x=280, y=960, w=480)],
        bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.4)),
    cut("J", "あなたは\n子どもたちだけ見て", [L("aw_angry.png")], bg=PH, bgBlur=True, intonation=0.8),
    cut("N", "同期は笑顔で\n親と話すのに", [wide("aw_smile.png", x=760, y=900, w=520), wide("am_cry.png", x=280, y=960, w=480)],
        bg=PH, bgBlur=True, se=se("shock2.mp3", 0, 0.35)),
    cut("N", "僕だけ毎回\n奥の部屋へ", [wide("am_cry.png", x=600, y=920, w=560)], bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.4)),
    cut("W", "男だから僕だけ\n信用ないのか…", [L("am_cry.png")], fx="gloom", marks=[mk("sweat", 860, 780, 120)],
        se=se("shock1.mp3", 0, 0.4)),
    cut("N", "保護者からも\n避けられる気がした", [L("am_cry.png")], bg=PH, bgBlur=True, se=se("shock2.mp3", 0, 0.35)),
    cut("N", "ある夕方 母親に\n話しかけられ", [wide("am_smile.png", x=600, y=920, w=560)], bg=PH, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "答えた瞬間\n主任が割り込んだ", [wide("aw_angry.png", x=760, y=900, w=560, enter="slideR"), wide("am_surprise.png", x=280, y=960, w=480)],
        bg=PH, bgBlur=True, marks=[mk("anger", 900, 820, 120)], se=se("tsukkomi-1.mp3", 0, 0.5)),
    cut("J", "奥の片付けを\nお願いね", [L("aw_angry.png")], bg=PH, bgBlur=True, intonation=0.85),
    cut("N", "お迎えが終わり\n我慢が切れた", [L("am_angry.png")], fx="gloom", se=se("shock1.mp3", 0, 0.45)),
    cut("W", "同期はみんな\n任されてるのに！", [L("am_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 880, 760, 150)], se=se("tsukkomi-1.mp3", 0, 0.6), intonation=1.3, speed=1.2),
    cut("W", "男だから僕だけ\n邪魔なんですか！", [L("am_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 880, 760, 150)], se=se("text-impact3.mp3", 0, 0.65), intonation=1.45, pitch=0.04, speed=1.2),
    cut("W", "もう\n辞めます！", [L("am_angry.png", x=540, y=560, w=1450, anim="shake")], fx="shuchu",
        fxColor="#b3121b", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.05, speed=1.2, camera="shake"),
    cut("N", "職員室で\n名札を机に置いた", [PR("hk_nafuda.png", w=620, y=900, enter="drop")], bg=OF, bgBlur=True, noChar=True,
        se=se("shock2.mp3", 0, 0.5)),
    cut("N", "名札が当たり\nファイルが落下", [PR("hk_file.png", w=600, y=820, enter="drop")], bg=OF, bgBlur=True, noChar=True,
        marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("surprise1.mp3", 0.1, 0.5)),
    cut("N", "苦情対応記録\n僕の名前があった", [PR("hk_file_open.png", w=820, enter="pop"), wide("am_surprise.png", x=860, y=1400, w=300)],
        bg=OF, bgBlur=True, noChar=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("N", "2か月前\n保護者からの抗議", [PR("hk_file_open.png", w=880)], bg=OF, bgBlur=True, noChar=True, se=se("shock2.mp3", 0, 0.4)),
    cut("N", "男の先生は不安\n名前をネットに書く", [PR("hk_file_open.png", w=880)], bg=OF, bgBlur=True, noChar=True,
        marks=[mk("gloomLines", 250, 760, 120)], se=se("shock1.mp3", 0, 0.45)),
    cut("W", "えっ…！？\nそんなことが…", [L("am_surprise.png")], fx="shuchu", fxColor="#1b1b1b", flash=True,
        se=se("surprise1.mp3", 0, 0.55), intonation=1.3, hold=0.4),
    cut("N", "主任の字で\n本人には伏せる", [PR("hk_file_open.png", w=880)], bg=OF, bgBlur=True, noChar=True,
        marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("surprise1.mp3", 0.1, 0.5)),
    cut("N", "どの家庭かも伏せる\nその子のために", [PR("hk_file_open.png", w=880)], bg=OF, bgBlur=True, noChar=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "間には\n21時台の退勤打刻", [PR("hk_dakoku.png", w=640, enter="drop")], bg=OF, bgBlur=True, noChar=True,
        marks=[mk("sparkle", 880, 760, 130, at=0.2)], se=se("kira2.mp3", 0.05, 0.5)),
    cut("N", "2か月間 主任は\nひとりで門に立ち", [wide("aw_cry.png", w=620, y=900)], bg=PH, bgBlur=True, se=se("shock2.mp3", 0, 0.35)),
    cut("N", "怒鳴られながら\n僕の保育を伝え", [L("aw_cry.png")], bg=PH, bgBlur=True, fx="gloom", se=se("shock1.mp3", 0, 0.4)),
    cut("N", "遅れた事務を\n毎晩残ってしていた", [wide("aw_cry.png", w=600, y=900)], bg=OF, bgBlur=True, se=se("shock2.mp3", 0, 0.35)),
    cut("N", "最後のページに\n昨日の日付", [PR("hk_shazai.png", w=820, enter="drop")], bg=OF, bgBlur=True, noChar=True,
        se=se("papa1.mp3", 0, 0.4)),
    cut("N", "保護者より謝罪\n来週から制限解除", [PR("hk_shazai.png", w=880)], bg=OF, bgBlur=True, noChar=True,
        marks=[mk("sparkle", 880, 760, 130, at=0.2)], se=se("kira2.mp3", 0.05, 0.5)),
    cut("W", "僕はずっと\n守られてたんだ…", [L("am_cry.png")], fx="gloom", flash=True, intonation=1.0, hold=0.3),
    cut("N", "翌朝\n声が震えた", two("am_cry.png", "aw_smile.png", enter="slideR"), bg=PH, se=se("don-1.mp3", 0, 0.4)),
    cut("W", "何も知らずに\n怒鳴ってしまって", [wide("am_cry.png", w=560, y=940, anim="bow")], bg=PH,
        marks=[mk("sweat", 760, 960, 110)], intonation=0.9, speed=1.05, hold=0.3),
    cut("J", "いいのよ\nあなたの保育が一番", [L("aw_smile.png", anim="nod")], bg=PH, bgBlur=True, intonation=1.15, speed=1.1),
    cut("J", "それを伝える\n時間が欲しかったの", [L("aw_cry.png")], bg=PH, bgBlur=True, intonation=1.1, speed=1.15),
    cut("N", "夕方 ある母親が\n深く頭を下げた", [wide("am_surprise.png", x=600, y=920, w=560)], bg=PH, bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "うちの子 先生が\n一番好きなんです", [KIDS()], bg=PH, bgBlur=True, noChar=True, fx="sparkle",
        marks=[mk("heart", 860, 820, 130, at=0.15)], se=se("heart2.mp3", 0.05, 0.45)),
    cut("N", "春 僕はついに\n担任を任された", [wide("am_laugh.png", y=920, w=600, anim="hop")], bg=PH, bgBlur=True,
        marks=[mk("sparkle", 830, 940, 120, at=0.15)], se=se("correct2.mp3", 0, 0.45)),
    cut("N", "緊張する僕に\n主任がそっと笑う", two("am_surprise.png", "aw_smile.png", enter="pop"), bg=PH, se=se("papa1.mp3", 0, 0.4)),
    cut("J", "大変な大人は\n私が引き受ける", [L("aw_smile.png")], bg=PH, bgBlur=True, intonation=1.15, speed=1.1),
    cut("J", "あなたは\n子どもたちだけ見て", [L("aw_laugh.png", anim="nod")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)],
        se=se("kira2.mp3", 0, 0.45), intonation=1.3, speed=1.0),
    cut("N", "僕を守る\n一番強い言葉", two("am_laugh.png", "aw_laugh.png", at=0.15, enter="pop"), bg=PH,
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
    "title": "新人の男性保育士の僕だけ「子どもたちだけ見て」と親と話させてもらえない→辞めると言った日に落ちたファイル...",
    "storyTitle": ["ちょこっと日和", "僕だけ親と話せない"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "玄野武宏"},
    "voiceNames": ["春日部つむぎ"],
    "bgm": BGM("hirusagari.mp3", "昼下がり気分", "KK", 4695),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "am", "type": "man-20s", "others": ["aw"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"char": "am_angry.png", "text": "なんで\n僕だけ！？", "cap": "pink", "bg": "red", "mark": "anger"},
    "description": "子どもが好きで夢を叶えた新人の男性保育士。なのにお迎えの時間になると、主任は僕にだけ「あなたは子どもたちだけ見て」。同期は笑顔で親と話しているのに――。辞めると名札を置いたとき、机から落ちた赤いファイルとは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "保育士", "保育園", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
