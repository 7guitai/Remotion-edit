"""「紙で出して」（kami-chokotto-short）。Gemini 執筆（7.86）＋指摘 3 行を反映。俺＝おじいさん oj_*（麒ヶ島宗麟 53）、リーダー＝pc_w_*（九州そら 16）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "kami-chokotto-short"

KOTARO, SORIN = 53, 16  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "bg_office.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "64歳": "ろくじゅうよんさい、",
    "26歳": "にじゅうろくさい",
    "40年": "よんじゅうねん",
    "1年": "いちねん",
    "2週間": "にしゅうかん",
    "2時間": "にじかん",
    "夜8時": "よるはちじ",
    "雇い止め": "やといどめ",
    "老眼": "ろうがん",
    "稟議書": "りんぎしょ",
    "Bライン": "ビーライン",
    "年甲斐": "としがい",
    "伝票": "でんぴょう",
    "PC": "パソコン",
    "俺": "おれ",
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




NIGHT_OF = "bg_office_night.jpg"
DEN = lambda **kw: P(kw.pop("src", "km_denpyo.png"), kw.pop("x", 540), kw.pop("y", 820), kw.pop("w", 760), keep=True, **kw)
SCR = lambda **kw: P("km_screen.png", kw.pop("x", 540), kw.pop("y", 760), kw.pop("w", 860), keep=True, **kw)

slides = [
    # ---- A：理不尽（0 フレーム目＝2 ショット）
    cut("J", "あなたの分だけ\n紙で出して", two("oj_cry.png", "pc_w_angry.png", anim="none"), bg=PH,
        marks=[mk("sweat", 420, 960, 110)], se=se("don-1.mp3", 0, 0.5), intonation=0.7, pitch=-0.03),
    cut("W", "また\n俺だけか…", [L("oj_cry.png")], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)],
        se=se("shock1.mp3", 0, 0.45), intonation=0.85),
    cut("N", "64歳\n工場一筋40年", [wide("oj_smile.png", y=900, w=600)], bg="bg_town_evening.jpg", bgBlur=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "定年後の再雇用で\n本社の事務へ", [wide("oj_surprise.png", x=620, y=920, w=560)], bg=PH, bgBlur=True,
        se=se("don-1.mp3", 0, 0.4)),
    cut("N", "妻の通院費のため\nあと1年は働きたい", [L("oj_smile.png")], bg="bg_living.jpg", bgBlur=True, se=se("papa1.mp3", 0, 0.35)),
    cut("N", "だが画面は\n極小の文字ばかり", [SCR(enter="pop"), wide("oj_surprise.png", x=860, y=1380, w=300)], bg=PH, bgBlur=True,
        noChar=True, se=se("shock2.mp3", 0, 0.4)),
    cut("N", "老眼の目を\n目薬で隠した", [L("oj_cry.png")], fx="gloom", marks=[mk("sweat", 860, 780, 120)],
        se=se("shock1.mp3", 0, 0.4)),
    cut("N", "弱音は吐けない\n雇い止めが怖い", [wide("oj_cry.png", x=600, y=920, w=560)], bg=PH, bgBlur=True,
        se=se("don-1.mp3", 0, 0.4)),
    cut("N", "更新の条件は\nデジタル対応", [SCR(), wide("oj_cry.png", x=860, y=1380, w=300)], bg=PH, bgBlur=True, noChar=True,
        se=se("shock2.mp3", 0, 0.35)),
    cut("N", "毎晩 家で練習し\nやっと入力したのに", [wide("oj_smile.png", x=600, y=920, w=560)], bg="bg_living.jpg", bgBlur=True,
        se=se("papa1.mp3", 0, 0.4)),
    cut("N", "26歳のリーダーは\n画面を閉じた", [wide("pc_w_angry.png", x=760, y=900, w=560), wide("oj_surprise.png", x=280, y=960, w=480)],
        bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.45)),
    cut("J", "あなたの分だけ\n紙で出して", [L("pc_w_angry.png")], bg=PH, bgBlur=True, intonation=0.8),
    cut("W", "年寄りはPCを\n触るなってことか", [L("oj_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 880, 760, 150)], se=se("tsukkomi-1.mp3", 0, 0.6), intonation=1.3, speed=1.2),
    cut("N", "若手はみんな\nシステムで送信", [wide("pc_w_smile.png", x=760, y=900, w=540), wide("oj_cry.png", x=280, y=960, w=480)],
        bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.4)),
    cut("N", "俺だけ毎回\n手書きの紙伝票", [DEN(enter="pop"), wide("oj_cry.png", x=860, y=1400, w=300)], bg=PH, bgBlur=True,
        noChar=True, marks=[mk("anger", 900, 980, 120)], se=se("tsukkomi-1.mp3", 0, 0.45)),
    cut("N", "更新面談まで\nあと2週間", [L("oj_cry.png")], fx="gloom", se=se("shock1.mp3", 0, 0.4)),
    # ---- 爆発
    cut("N", "2時間かけた表を\nまた止められた", [SCR(), wide("pc_w_angry.png", x=860, y=1380, w=320)], bg=PH, bgBlur=True,
        noChar=True, se=se("shock2.mp3", 0, 0.5)),
    cut("J", "言いましたよね\n紙で出してって", [L("pc_w_angry.png")], bg=PH, bgBlur=True, marks=[mk("anger", 860, 820, 120)],
        intonation=0.9, speed=1.25),
    cut("W", "毎晩練習したのに\nなんで俺だけ！", [L("oj_angry.png", anim="shake")], fx="burstRed",
        marks=[mk("anger", 880, 760, 150)], se=se("text-impact3.mp3", 0, 0.65), intonation=1.45, pitch=0.04, speed=1.2),
    cut("W", "邪魔なら今日で\n辞めます！", [L("oj_angry.png", x=540, y=560, w=1450, anim="shake")], fx="shuchu",
        fxColor="#b3121b", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.05, speed=1.2, camera="shake"),
    cut("N", "荷物をまとめ\n会社を飛び出した", [wide("oj_cry.png", x=760, y=960, w=480, enter="slideR")], bg="bg_town_evening.jpg", bgBlur=True,
        se=se("shock2.mp3", 0, 0.5)),
    # ---- B：真相
    cut("N", "駅で気づいた\n社員証がない", [wide("oj_surprise.png", y=920, w=600)], bg="bg_town_evening.jpg", bgBlur=True,
        marks=[mk("exclaim", 860, 820, 140, at=0.2)], se=se("surprise1.mp3", 0.1, 0.5)),
    cut("N", "夜8時 無人の\nオフィスへ戻ると", [wide("oj_cry.png", x=720, y=940, w=520, enter="slideL")], bg=NIGHT_OF, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "リーダーの机だけ\n明かりがついていた", [SCR(enter="fade")], bg=NIGHT_OF, bgBlur=True, noChar=True,
        marks=[mk("sparkle", 860, 700, 120, at=0.2)], se=se("kira2.mp3", 0.05, 0.4)),
    cut("N", "机の上に\n俺の伝票の束", [DEN(enter="drop")], bg=NIGHT_OF, bgBlur=True, noChar=True,
        marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("surprise1.mp3", 0.1, 0.5)),
    cut("N", "画面には\n俺の数字の入力跡", [SCR(enter="pop"), wide("oj_surprise.png", x=860, y=1380, w=300)], bg=NIGHT_OF, bgBlur=True,
        noChar=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("W", "えっ…！？\n打ち直してた？", [L("oj_surprise.png")], fx="shuchu", fxColor="#1b1b1b", flash=True,
        se=se("surprise1.mp3", 0, 0.55), intonation=1.3, hold=0.4),
    cut("N", "横に承認済みの\n稟議書", [P("km_ringi.png", 540, 800, 760, enter="drop", keep=True)], bg=NIGHT_OF, bgBlur=True,
        noChar=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "大型画面と\n新端末の導入", [P("km_ringi.png", 540, 800, 820, keep=True)], bg=NIGHT_OF, bgBlur=True, noChar=True,
        marks=[mk("sparkle", 880, 760, 130, at=0.2)], se=se("kira2.mp3", 0.05, 0.5)),
    cut("N", "付箋には\n老眼は絶対伏せて", [P("km_memo.png", 540, 780, 860, enter="drop", keep=True)], bg=NIGHT_OF, bgBlur=True,
        noChar=True, flash=True, se=se("surprise1.mp3", 0, 0.5)),
    cut("N", "導入まで全部\n私が打ち直す", [P("km_memo.png", 540, 780, 860, keep=True), wide("oj_cry.png", x=860, y=1400, w=300)],
        bg=NIGHT_OF, bgBlur=True, noChar=True, se=se("shock2.mp3", 0, 0.4)),
    cut("W", "俺のために\n毎晩残って…", [L("oj_cry.png")], fx="gloom", flash=True, intonation=1.0, hold=0.3),
    cut("N", "彼女が戻り\n目が合った", two("oj_cry.png", "pc_w_cry.png", enter="slideR"), bg=NIGHT_OF, se=se("don-1.mp3", 0, 0.4)),
    cut("W", "年甲斐もなく\n怒鳴ってしまった", [wide("oj_cry.png", w=560, y=940, anim="bow")], bg=NIGHT_OF,
        marks=[mk("sweat", 760, 960, 110)], intonation=0.9, speed=1.05, hold=0.3),
    cut("J", "違うんです\nこれを見てください", [L("pc_w_cry.png")], bg=NIGHT_OF, bgBlur=True, intonation=1.1, speed=1.15),
    # ---- C：二つ目の山・回収
    cut("N", "俺の伝票の余白に\n走り書き", [DEN(src="km_denpyo_m.png", enter="pop")], bg=NIGHT_OF, bgBlur=True, noChar=True,
        se=se("papa1.mp3", 0, 0.4)),
    cut("N", "Bライン 軸の異音\n梅雨前に点検", [DEN(src="km_denpyo_m.png", w=880)], bg=NIGHT_OF, bgBlur=True, noChar=True,
        marks=[mk("exclaim", 880, 700, 140, at=0.2)], flash=True, se=se("surprise1.mp3", 0.1, 0.5)),
    cut("J", "この一言で\n事故ゼロでした", [L("pc_w_smile.png", anim="nod")], bg=NIGHT_OF, bgBlur=True, intonation=1.2, speed=1.15),
    cut("J", "あなたの現場の目が\n一番必要なんです", [L("pc_w_smile.png")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)],
        se=se("kira2.mp3", 0, 0.45), intonation=1.3, speed=1.1),
    cut("N", "翌月 画面が大きく\n契約も更新された", [wide("oj_laugh.png", y=920, w=600, anim="hop")], bg=PH, bgBlur=True,
        marks=[mk("sparkle", 830, 940, 120, at=0.15)], se=se("correct2.mp3", 0, 0.45)),
    cut("N", "機械の異変に\n気づいた日", [wide("oj_surprise.png", x=600, y=920, w=560)], bg=PH, bgBlur=True, se=se("don-1.mp3", 0, 0.4)),
    cut("N", "彼女が笑って\n机に紙を置いた", two("oj_surprise.png", "pc_w_smile.png", enter="pop"), bg=PH, se=se("papa1.mp3", 0, 0.4)),
    cut("J", "大事な気づきは…", [L("pc_w_smile.png")], bg=PH, bgBlur=True, intonation=1.0, hold=0.2),
    cut("J", "あなたの分だけ\n紙で出して", [L("pc_w_smile.png", anim="nod")], fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)],
        se=se("kira2.mp3", 0, 0.45), intonation=1.3, speed=1.0),
    cut("N", "年寄り扱いじゃない\n誇りを守る言葉", two("oj_laugh.png", "pc_w_smile.png", at=0.15, enter="pop"), bg=PH,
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
    "title": "ペーパーレスの職場で64歳の俺だけ「紙で出して」→辞めると飛び出した夜、誰もいない机で見たもの...",
    "storyTitle": ["ちょこっと日和", "俺だけ紙で出せ"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "麒ヶ島宗麟"},
    "voiceNames": ["九州そら"],
    "bgm": BGM("kuchibue.mp3", "口笛は遠くへ", "稿屋 隆", 55),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "oj", "type": "man-60s", "others": ["pc_w"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"char": "oj_angry.png", "text": "なんで\n俺だけ！？", "cap": "pink", "bg": "red", "mark": "anger"},
    "description": "工場一筋40年、定年後の再雇用で本社の事務へ。毎晩家で練習してやっと入力したのに、26歳のリーダーは俺の分だけ「紙で出して」。ついに辞めると飛び出した夜、社員証を取りに戻ると――。\n誰もいない机に残っていた、俺の伝票の束とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "再雇用", "職場", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
