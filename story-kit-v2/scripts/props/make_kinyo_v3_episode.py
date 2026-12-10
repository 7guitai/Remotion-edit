"""金曜は君だけ帰れ（台本 v3・Gemini 修正版）。座標は scripts/jiwatto.py が組み直す。
声：私とナレ＝もち子さん 20、課長＝麒ヶ島宗麟 53、部長＝青山龍星（不機嫌）82。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "kinyo-v3-chokotto-short"
ME, KACHO, BUCHO = 20, 53, 82
READ = {"課長": "かちょう", "部長": "ぶちょう", "私": "わたし", "君": "きみ", "退職届": "たいしょくとどけ", "佐藤": "さとう", "付箋": "ふせん"}


def S(cap, text, chars=(), bg=None, fx=None, se=None, speech=None, props=(), **kw):
    sp = speech or text.replace("\n", "")
    for k in sorted(READ, key=len, reverse=True):
        sp = sp.replace(k, READ[k])
    s = {"type": "story", "cap": cap, "text": text, "speech": sp, "seconds": 1.4}
    if bg:
        s["bg"] = bg
    if fx:
        s["fx"] = fx
    if cap == "green":
        s["speaker"] = KACHO
        s.setdefault("speed", 1.1)
    if cap == "black":
        s["speaker"] = BUCHO
        s.setdefault("speed", 1.15)
    s["layers"] = [{"src": p[0], "x": 540, "y": 700, "w": p[1]} for p in props] + [{"src": c, "x": 540, "y": 900, "w": 700} for c in chars]
    if se:
        s["se"] = {"file": se[0], "at": 0, "volume": se[1]}
    s.update(kw)
    return s


O, ON, EV, SC = "bg_office.jpg", "bg_office_night.jpg", "bg_town_evening.jpg", "bg_soccer.jpg"
TAI, SHI, FU = ("taishoku.png", 420), ("shiryo_sato.png", 860), ("fusen_happyo.png", 760)
slides = [
    S("green", "金曜は\n君だけ帰れ", ["pc_w_angry.png", "kacho_think.png"], bg=O, se=("text-impact3.mp3", 0.7), intonation=0.8),
    S("pink", "また私だけ\n外される…", ["pc_w_cry.png"], fx="gloom", se=("tsukkomi-1.mp3", 0.6), marks=[{"type": "sweat", "x": 0, "y": 0, "size": 90}]),
    S("navy", "34歳\nシングルマザー", ["pc_w_smile.png"], bg=O, se=("papa1.mp3", 0.5), speech="さんじゅうよんさい。しょうがくせいのむすこを、ひとりでそだてている"),
    S("navy", "金曜の夜は\nサッカーのお迎え", ["pc_w_smile.png"], props=[("soccer_ball.png", 420)], bg=EV, speech="きんようのよるは、むすこのサッカーのおむかえ"),
    S("navy", "引き出しには\n書きかけの退職届", ["pc_w_cry.png"], props=[TAI], fx="gloom", se=("shock1.mp3", 0.45), speech="ひきだしには、かきかけのたいしょくとどけ。りょうりつは、もうげんかいだった"),
    S("navy", "金曜は大きな\n企画の会議", ["pc_w_cry.png"], props=[("clock_9.png", 420)], bg=O, speech="まいしゅうきんようは、おおきなきかくのかいぎ。みんなよるまでのこる"),
    S("green", "佐藤くんは\n6時で帰りなさい", ["kacho_think.png"], bg=O, speech="さとうくんは、ろくじでかえりなさい"),
    S("pink", "子どもがいるから\n戦力外…？", ["pc_w_angry.png"], fx="gloom", marks=[{"type": "anger", "x": 0, "y": 0, "size": 110}], speech="こどもがいるから、せんりょくがいってことか…"),
    S("navy", "検討メンバーに\n私の名前はなかった", ["pc_w_cry.png"], fx="shuchu", fxColor="#1b1b1b", se=("surprise1.mp3", 0.55), speech="はっぴょうのまえのしゅう。きんようよるのけんとうメンバーに、わたしのなまえはなかった"),
    S("pink", "私も残ります！\n入れてください！", ["pc_w_angry.png"], fx="burstRed", camera="shake", se=("tsukkomi-1.mp3", 0.7), intonation=1.5, speech="わたしものこります！このきかくにいれてください！"),
    S("green", "だめだ\n金曜は帰れ", ["kacho_angry.png"], fx="burstRed", se=("don-1.mp3", 0.6)),
    S("pink", "子持ちだから\n外すんですか！", ["pc_w_angry.png", "kacho_surprise.png"], fx="burstRed", camera="shake", se=("text-impact3.mp3", 0.7), intonation=1.6, pitch=0.05),
    S("navy", "泣きながら\n会社を出た", ["pc_w_cry.png"], bg=EV, fx="gloom", speech="かちょうはだまって、めをそらした。わたしはなきながら、かいしゃをでた"),
    S("navy", "夜9時\n練習着を忘れた", ["pc_w_cry.png"], props=[("clock_9.png", 420)], bg=EV, speech="よるくじ。むすこのれんしゅうぎを、かいしゃにわすれたときづいた"),
    S("navy", "真っ暗なオフィスに\n明かりがひとつ", ["pc_w_cry.png"], bg=ON, se=("surprise1.mp3", 0.5), speech="とりにもどると、まっくらなオフィスに、あかりがひとつ"),
    S("navy", "課長の机に\n私の名前の資料", ["pc_w_cry.png"], props=[SHI], bg=ON, flash=True, se=("don-1.mp3", 0.6), speech="かちょうのつくえに、わたしのなまえがかかれた、しりょうのやまがあった"),
    S("navy", "前にボツになった\n私の企画だった", ["pc_w_cry.png"], props=[SHI], bg=ON, speech="まえにわたしがだして、ボツになったきかくだった"),
    S("navy", "付箋には\n「発表者 佐藤」", ["pc_w_cry.png"], props=[FU], bg=ON, fx="shuchu", fxColor="#ffffff", se=("kira2.mp3", 0.55), speech="ふせんには、はっぴょうしゃ、さとう"),
    S("pink", "課長…\nどうして…", ["pc_w_cry.png", "kacho_think.png"], bg=ON, hold=0.2),
    S("green", "金曜は息子さんの\nサッカーだろう", ["kacho_smile.png"], bg=ON, speech="きんようは、むすこさんのサッカーだろう"),
    S("green", "金曜の作業は\n私が引き受ける", ["kacho_smile.png"], bg=ON, speech="もとはきみのきかくだ。きんようのさぎょうぶんは、わたしがひきうける"),
    S("navy", "その時\n部長から電話", ["kacho_surprise.png"], bg=ON, se=("shock2.mp3", 0.5), speech="そのとき、かちょうのスマホがなった。ぶちょうからだった"),
    S("black", "部下を帰すチームに\n大口は任せられん", ["kacho_cry.png"], fx="burstRed", camera="shake", se=("gogogogo1.mp3", 0.5), speech="きょうのかいぎにも、さとうがいないな。きんようにぶかをかえすチームに、おおぐちはまかせられんぞ"),
    S("green", "結果で返します\n責任は私が", ["kacho_angry.png"], fx="shuchu", fxColor="#1b1b1b", se=("don-1.mp3", 0.6), intonation=1.2, speech="けっかでかえします。だめなら、わたしがせきにんをとります"),
    S("navy", "評価をかけて\n私の金曜を", ["pc_w_cry.png"], fx="sparkle", se=("kira2.mp3", 0.5), speech="かちょうは、じぶんのひょうかをかけて、わたしのきんようをまもっていた"),
    S("pink", "私 何も\n知らずに…", ["pc_w_cry.png"], fx="gloom", hold=0.3, speech="わたし、なにもしらずに…"),
    S("green", "昔な 息子の試合に\n行けなかった", ["kacho_cry.png"], bg=ON, speech="むかしな、むすこのしあいに、いちどもいけなかった"),
    S("green", "もう何年も\n話していない", ["kacho_cry.png"], fx="gloom", speech="きづいたら、もうなんねんも、ろくにはなしをしていない"),
    S("green", "部下には\nさせたくなかった", ["kacho_smile.png"], bg=ON, speech="おなじおもいを、ぶかにはさせたくなかった"),
    S("navy", "家に帰って\n退職届を破った", ["pc_w_smile.png"], props=[TAI], bg=EV, se=("shock1.mp3", 0.45), speech="いえにかえって、ひきだしのたいしょくとどけを、やぶった"),
    S("navy", "発表の日\n全力でプレゼン", ["pc_w_smile.png"], bg=O, fx="burstYellow", se=("don-1.mp3", 0.55), speech="はっぴょうのひ。かちょうとねりあげたきかくを、わたしはぜんりょくでプレゼンした"),
    S("pink", "残業の長さでなく\n中身で判断を", ["pc_w_angry.png"], fx="shuchu", fxColor="#1a4fd6", intonation=1.2, speech="ざんぎょうのながさではなく、このすうじとなかみで、はんだんしてください"),
    S("navy", "部長は小さく\nうなずいた", ["pc_w_smile.png"], bg=O, speech="ぶちょうは、しばらくしりょうをみつめたあと、ちいさくうなずいた"),
    S("navy", "企画は通った\n発表者は私", ["pc_w_laugh.png" if False else "pc_w_smile.png"], fx="burstYellow", flash=True, se=("chan-chan1.mp3", 0.5), speech="きかくはとおった。はっぴょうしゃのなまえは、わたしだった"),
    S("navy", "次の金曜\n6時", ["pc_w_smile.png"], props=[("clock_6.png", 420)], bg=O, speech="つぎのきんよう、ろくじ"),
    S("green", "金曜は\n君だけ――", ["kacho_smile.png"], bg=O, speech="きんようは、きみだけ"),
    S("pink", "課長も帰って！\n今日は全員定時", ["pc_w_smile.png", "kacho_surprise.png"], fx="sparkle", se=("kira2.mp3", 0.5), intonation=1.3, speech="かちょうもかえってください。きょうは、チームぜんいんていじです"),
    S("green", "…そうか\n息子に連絡するか", ["kacho_smile.png"], bg=O, speech="…そうか。じゃあ、ひさしぶりに、むすこにれんらくしてみるか"),
    S("navy", "週末 観客席に\n課長の姿", ["kacho_laugh.png"], bg=SC, se=("chan-chan1.mp3", 0.45), speech="そのしゅうまつ、サッカーじょうのかんきゃくせきに、かちょうのすがたがあった"),
    S("navy", "隣には照れた顔の\n大人の男の人", ["kacho_laugh.png", "musuko_laugh.png"], bg=SC, speech="となりには、すこしてれたかおの、おとなのおとこのひと"),
    S("green", "なぜか あいつも\nついてきてな", ["kacho_laugh.png", "musuko_laugh.png"], bg=SC, fx="sparkle", se=("heart2.mp3", 0.45), speech="ぶかのこのしあいをみにいくといったら、なぜかあいつもついてきてな"),
    S("navy", "昔の自分に\n言いたかった言葉", ["pc_w_smile.png", "kacho_laugh.png"], fx="sparkle", se=("kira2.mp3", 0.45), hold=0.6, speech="きんようのかえれは、かちょうがむかしのじぶんに、いいたかったことばだった"),
]
for s in slides:
    for ln in s["text"].split("\n"):
        assert len(ln) <= 9, ln

ep = {
    "id": ID, "style": "chokotto", "fps": 60, "head": "one", "seriesLabel": "感動の名セリフ集", "camera": "jiwatto", "capStyle": "outline",
    "title": "毎週金曜、私だけ定時で帰らせる課長→「子持ちだから外すんですか」と泣いた夜、オフィスで見たものは...",
    "storyTitle": ["ちょこっと日和", "金曜は君だけ帰れ"],
    "voice": {"speaker": ME, "speed": 1.3, "name": "もち子さん"},
    "voiceNames": ["麒ヶ島宗麟", "青山龍星"],
    "bgm": {"file": "tegami_sayonara.mp3", "title": "手紙のさよなら", "credit": "もっぴーさうんど", "page": "https://opentracks.com/bgm/detail/1773", "opentracks": 1773},
    "bgmVolume": 0.2, "seCredit": "効果音ラボ", "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "pc_w", "type": "mother-30s", "others": ["kacho"], "firstFrame": "two", "thumbAt": 40.0},
    "thumb": {"char": "pc_w_angry.png", "text": "子持ちだから\n外すんですか！", "cap": "pink", "bg": "red"},
    "description": "小学生の息子をひとりで育てる34歳。毎週金曜、なぜか私だけ定時で帰らせる課長。「子持ちだから外すんですか」と泣いた夜、真っ暗なオフィスで見たものは――。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "ワーママ", "上司", "Shorts"],
    "slides": slides,
}
(ROOT / "src" / "episodes" / f"{ID}.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n")
print(ID, len(slides), "cuts")
