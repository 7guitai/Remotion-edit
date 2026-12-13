"""「あんただけ裏口に回ってくれ」（takuhai-chokotto-short）。一番最後の患者の型の再現版（Gemini 8.29）。俺＝居酒屋男性 hn_*（白上虎太郎 12）、佐藤さん＝配達員 td_nimotsu（剣崎雌雄 21）。"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "takuhai-chokotto-short"

KOTARO, SORIN = 12, 21  # 主人公の声・相手の声
ROLE = {"N": ("navy", KOTARO), "W": ("pink", KOTARO), "J": ("green", SORIN)}
PH = "td_bg.jpg"
HOME = "bg_living.jpg"
WORK = "bg_office.jpg"
NIGHT = "bg_jutaku_yoru.jpg"

READ = {
    "裏口": "うらぐち",
    "脱サラ": "だつさら",
    "陶器工房": "とうきこうぼう",
    "初出荷": "はつしゅっか",
    "試作品": "しさくひん",
    "営業所": "えいぎょうしょ",
    "班長": "はんちょう",
    "佐藤": "さとう",
    "東京": "とうきょう",
    "搬入用": "はんにゅうよう",
    "8時50分": "はちじごじっぷん",
    "9時": "くじ",
    "自動仕分け": "じどうしわけ",
    "手積み": "てづみ",
    "仕入れ先": "しいれさき",
    "営業所止め": "えいぎょうしょどめ",
    "腑に落ちた": "ふにおちた",
    "器": "うつわ",
    "出発口": "しゅっぱつぐち",
    "一個": "いっこ",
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






BACK = "td_ura.jpg"
KOBO = "bg_kitchen.jpg"
SOTO = "bg_town_evening.jpg"
PR = lambda src, w=760, y=820, **kw: P(src, 540, y, w, keep=True, **kw)
H, A, C, Lg = "hn_smile.png", "hn_angry.png", "hn_cry.png", "hn_laugh.png"
S = "td_nimotsu.png"
BOX = lambda x=540, y=1000, w=420, **kw: P("td_box.png", x, y, w, keep=True, **kw)

slides = [
    cut("J", "あんただけ\n裏口に回ってくれ", two(C, S, anim="none"), bg=PH,
        marks=[mk("sweat", 420, 960, 110)], se=se("text-impact3.mp3", 0, 0.6), intonation=0.75, pitch=-0.03),
    cut("W", "えっ…また\n俺だけ！？", [L(C)], fx="gloom", marks=[mk("gloomLines", 250, 760, 120)], se=se("tsukkomi-1.mp3", 0, 0.55), intonation=0.9),
    cut("N", "脱サラして始めた\n小さな陶器工房", [P("td_tougei.png", 540, 900, 680, keep=True, enter="pop")], bg=KOBO, bgBlur=True, noChar=True, se=se("papa1.mp3", 0, 0.4)),
    cut("N", "今度の日曜が\n初出荷のオープン日", [wide(Lg, w=580, y=940)], bg=KOBO, bgBlur=True, fx="burstYellow", se=se("don-1.mp3", 0, 0.5)),
    cut("N", "試作品の発送で\n近所の営業所に通った", [wide(H, x=300, y=980, w=440), BOX(x=780)], bg=PH, bgBlur=True),
    cut("N", "なのに班長の佐藤さんは\n俺を正面で受け付けない", [wide(S, x=540, y=920, w=600)], bg=PH, bgBlur=True, se=se("shock2.mp3", 0, 0.4)),
    cut("N", "他の客はみんな\nきれいな正面窓口", [wide(C, x=260, y=1000, w=420), wide(S, x=780, y=920, w=460)], bg=PH, bgBlur=True),
    cut("W", "俺も普通に\n並んでるのに…", [L(C)], fx="gloom"),
    cut("N", "呼ばれるのはいつも\n薄暗い搬入用の裏口", [wide(C, x=540, y=980, w=520)], bg=BACK, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.5)),
    cut("J", "ほら 箱の角\nちゃんと押さえて", [wide(S, x=700, y=920, w=520), BOX(x=280)], bg=BACK, intonation=0.9),
    cut("W", "あっ…はい", [L(C)], bg=BACK, bgBlur=True, marks=[mk("sweat", 820, 760, 110)]),
    cut("N", "扱いは丁寧だけど\nまるで邪魔者扱い", [L(A)], fx="gloom", marks=[mk("anger", 860, 780, 110)]),
    cut("N", "そしてオープン日の\n3日前の朝", [BOX(y=900, w=600, enter="drop")], bg=KOBO, bgBlur=True, noChar=True, fx="burstRed", se=se("don-1.mp3", 0, 0.5)),
    cut("N", "大事な注文品を抱え\n9時前に列に並んだ", [wide(H, x=300, y=980, w=440), BOX(x=780)], bg=PH, bgBlur=True),
    cut("W", "今日は時間がない\n正面でサッと出したい", [L(H)], bg=PH, bgBlur=True),
    cut("J", "あんたは今日も\n裏口に回ってくれ", [L(S)], bg=PH, bgBlur=True, intonation=0.75, se=se("text-impact3.mp3", 0, 0.5)),
    cut("W", "俺も普通に\n並んでますよ！？", [L(A)], fx="burstRed", se=se("shock1.mp3", 0, 0.45), intonation=1.3),
    cut("J", "いいから早く！\n時間がねえんだ！", [L(S, anim="shake")], bg=PH, bgBlur=True, camera="shake", intonation=1.2),
    cut("N", "その瞬間\n我慢の限界を超えた", [L(A)], fx="burstRed", se=se("gogogogo1.mp3", 0, 0.5)),
    cut("W", "俺の箱が汚いから\n人目につけたくないのか！", [L(A, anim="shake")], fx="burstRed", camera="shake", se=se("text-impact3.mp3", 0, 0.7), intonation=1.6, pitch=0.06),
    cut("W", "小さな客だから\n見下してるんだろ！", [L(A, x=540, y=560, w=1450, anim="shake")], fx="shuchu", fxColor="#b3121b", se=se("shock1.mp3", 0, 0.6), intonation=1.5, pitch=0.06),
    cut("J", "おい 違うんだ\n話を…", [wide(S, w=600, y=900)], bg=PH, bgBlur=True, intonation=0.9),
    cut("W", "もういい！\n他の会社に頼む！", [L(A, anim="shake")], fx="burstRed", se=se("shock1.mp3", 0, 0.6), intonation=1.5),
    cut("N", "荷物を抱え直し\n営業所を出た", [wide(C, x=760, y=960, w=480, enter="slideR")], bg=SOTO, bgBlur=True, se=se("shock2.mp3", 0, 0.5)),
    cut("N", "翌日 仕入れ先の資材が\n営業所止めで届いた", [wide(C, x=540, y=960, w=520)], bg=KOBO, bgBlur=True),
    cut("W", "資材だけ受け取って\nすぐ帰ろう…", [L(C)], bg=SOTO, bgBlur=True),
    cut("N", "ガラス扉の張り紙が\nふと目に入った", [PR("td_hari.png", w=600, enter="drop")], bg=SOTO, bgBlur=True, noChar=True, marks=[mk("exclaim", 880, 760, 140, at=0.2)], se=se("don-1.mp3", 0, 0.5)),
    cut("N", "正面受付は\n自動仕分け", [PR("td_hari.png", w=780)], bg=SOTO, bgBlur=True, noChar=True, flash=True, se=se("text-impact3.mp3", 0, 0.6)),
    cut("N", "手積みは8時50分まで\n裏口のみで対応", [PR("td_hari.png", w=860)], bg=SOTO, bgBlur=True, noChar=True, fx="shuchu", fxColor="#1b1b1b", se=se("surprise1.mp3", 0, 0.55)),
    cut("W", "俺の器を…\n手積みしてたの！？", [L(C)], fx="shuchu", fxColor="#1b1b1b", flash=True, intonation=1.2),
    cut("N", "その瞬間\nすべてが腑に落ちた", [L(C)], fx="gloom", hold=0.2),
    cut("N", "正面から出せば\nベルトコンベアに乗る", [P("td_box.png", 540, 860, 520, keep=True, anim="shake")], bg=PH, noChar=True, camera="shake", se=se("shock2.mp3", 0, 0.45)),
    cut("N", "繊細な俺の器は\n衝撃で割れる", [BOX(y=900, w=600)], bg=PH, bgBlur=True, noChar=True, fx="burstRed", flash=True, se=se("shock1.mp3", 0, 0.5)),
    cut("N", "佐藤さんは毎朝早く来て\n準備時間を削っていた", [wide(S, x=540, y=920, w=600)], bg=BACK, past=True),
    cut("N", "俺の器を機械にかけず\n手で積むために", [wide(S, x=700, y=920, w=520), BOX(x=280)], bg=BACK, past=True, fx="sparkle", se=se("kira2.mp3", 0.05, 0.5)),
    cut("W", "俺…\nなんてことを…", [L(C)], fx="gloom", hold=0.3),
    cut("N", "慌てて\n裏口へ駆け寄った", [wide(C, x=300, y=980, w=440, enter="slideL")], bg=BACK, se=se("papa1.mp3", 0, 0.4)),
    cut("W", "昨日は本当に\nすみませんでした！", [wide(C, w=560, y=960, anim="bow")], bg=BACK, marks=[mk("sweat", 760, 960, 110)], intonation=0.9),
    cut("J", "いや 黙ってた\n俺が悪いんだよ", two(C, S), bg=BACK, intonation=1.15, speed=1.1),
    cut("J", "特別扱いだろ\n他には言えねえよ", [L(S, anim="nod")], bg=BACK, bgBlur=True, intonation=1.1),
    cut("N", "その日も佐藤さんは\n丁寧に手積みしてくれた", [wide(S, x=700, y=920, w=520), BOX(x=280)], bg=BACK, fx="sparkle"),
    cut("N", "そして迎えた\n初出荷のオープン日", [P("td_tougei.png", 540, 900, 680, keep=True)], bg=KOBO, bgBlur=True, noChar=True, fx="burstYellow", se=se("don-1.mp3", 0, 0.5)),
    cut("N", "すべての器が\n破損ゼロで大成功", [L(Lg, anim="bounce")], fx="burstYellow", marks=[mk("sparkle", 860, 760, 130)], se=se("kira2.mp3", 0, 0.55)),
    cut("N", "翌日 お礼のため\n営業所へ行った", [wide(Lg, x=300, y=980, w=440), BOX(x=780)], bg=PH, bgBlur=True),
    cut("W", "佐藤さん！\n一個も割れませんでした！", [L(Lg, anim="bounce")], fx="burstYellow", se=se("heart2.mp3", 0, 0.5), intonation=1.4),
    cut("J", "あんただけ\n裏口に回ってくれ", [L(S)], bg=PH, bgBlur=True, intonation=1.0, hold=0.3),
    cut("W", "えっ…また！？", [L(C)], bg=PH, bgBlur=True, marks=[mk("sweat", 820, 760, 110)]),
    cut("J", "あんたの器専用で\n一番安全な場所空けとく", [L(S, anim="nod")], bg=BACK, fx="burstYellow", marks=[mk("heart", 860, 820, 130, at=0.15)], se=se("heart2.mp3", 0.05, 0.45), intonation=1.2),
    cut("W", "はいっ…！\nよろしくお願いします！", [L(Lg)], bg=BACK, bgBlur=True, intonation=1.3),
    cut("N", "裏口は\n俺の夢の出発口だった", two(Lg, S, at=0.15, enter="pop"), bg=BACK, fx="sparkle", marks=[mk("sparkle", 540, 760, 130, at=0.3)], speed=1.2),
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
    "title": "列に並んでも毎回俺だけ「裏口」に回す宅配の営業所→怒って出ていった翌日、入口の張り紙には...",
    "storyTitle": ["ちょこっと日和", "裏口の約束"],
    "voice": {"speaker": KOTARO, "speed": 1.3, "name": "白上虎太郎"},
    "voiceNames": ["剣崎雌雄"],
    "bgm": BGM("erica.mp3", "Erica", "もっぴーさうんど", 1545),
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "hn", "type": "man-40s", "others": ["td"], "firstFrame": "two", "thumbAt": 30.0, "generated": []},
    "thumb": {"char": "hn_angry.png", "text": "なんで\n俺だけ！？", "cap": "navy", "bg": "red", "mark": "anger"},
    "description": "脱サラして開いた小さな陶器工房。初出荷のオープン日を前に、近所の宅配営業所に通うけれど、列に並んでも毎回俺だけ「裏口」に回される。怒って営業所を飛び出した翌日、ガラス扉に貼られていた一枚の張り紙とは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "宅配", "陶芸", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out.relative_to(ROOT), len(slides), "カット", sum(len(s["speech"]) for s in slides), "字")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if max(map(len, lines)) > 9 or len(lines) > 2:
        print("  字幕の目安を超える", i, repr(s["text"]))
