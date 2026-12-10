"""月曜9時の電話（電力会社のオペレーター 20 代 × 電話をする高齢男性）の台本を作る。
座標は scripts/jiwatto.py が組み直すので、ここでは人物・物・背景・字幕・声・効果音だけ書く。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "getsuyo-denwa-chokotto-short"
ME, KIKU = 11, 42  # 声：オペレーター（ナレーションも）、おじいさん


def L(*srcs):
    return [{"src": s, "x": 540, "y": 900, "w": 700} for s in srcs]


def P(src, w=800):
    return {"src": src, "x": 540, "y": 700, "w": w}


def S(cap, text, chars=(), bg=None, fx=None, se=None, speech=None, props=(), **kw):
    s = {"type": "story", "cap": cap, "text": text, "speech": speech or text.replace("\n", ""), "seconds": 1.4}
    if bg:
        s["bg"] = bg
    if fx:
        s["fx"] = fx
    if cap == "green":
        s["speaker"] = KIKU
        s.setdefault("pitch", 0.0)
        s["speed"] = kw.pop("speed", 1.15)
    s["layers"] = [P(*p) if isinstance(p, tuple) else P(p) for p in props] + L(*chars)
    if se:
        f, v = se
        s["se"] = {"file": f, "at": 0, "volume": v}
    s.update(kw)
    return s


O, LV, NT = "bg_office.jpg", "bg_living.jpg", "bg_jutaku_yoru.jpg"
ON = "bg_office_night.jpg"
MEMO = ("screen_memo.png", 880)
GRAPH = ("graph_zero.png", 880)
slides = [
    # 1 つかみ
    S("green", "今週の電気代は\nいくらかね", ["op_angry.png", "toku_smile.png"], bg=O, se=("text-impact3.mp3", 0.7), speech="こんしゅうのでんきだいは、いくらかね", intonation=0.75, pitch=-0.04),
    S("pink", "また\nこの人か…", ["op_angry.png"], speech="またこのひとか…", fx="gloom", se=("tsukkomi-1.mp3", 0.6), marks=[{"type": "sweat", "x": 0, "y": 0, "size": 90}]),
    # 2 主人公の事情
    S("navy", "電力会社の\nコールセンター", ["op_smile.png"], bg=O, se=("papa1.mp3", 0.5), speech="でんりょくがいしゃの、コールセンター"),
    S("navy", "電話は1日\n200件", ["op_cry.png"], bg=O, speech="でんわはいちにち、にひゃっけん"),
    S("navy", "怒鳴られるのは\nそのうち30件", ["op_cry.png"], fx="burstRed", camera="shake", se=("gogogogo1.mp3", 0.45), speech="どなられるのは、そのうちさんじゅっけん"),
    S("navy", "辞表はもう\nカバンの中", ["op_cry.png"], props=[("jihyo.png", 420)], fx="gloom", se=("shock1.mp3", 0.45), speech="じひょうはもう、カバンのなか"),
    S("navy", "そんな僕に\n毎週月曜9時", ["op_smile.png"], props=[("clock_9.png", 420)], bg=O, speech="そんなぼくに、まいしゅうげつようくじ"),
    S("navy", "必ずかかってくる\n電話がある", ["toku_smile.png"], bg=LV, se=("papa1.mp3", 0.45), speech="かならずかかってくる、でんわがある"),
    S("green", "東京のアパートの\n使用量を頼む", ["toku_smile.png"], bg=LV, speech="とうきょうのアパートの、しようりょうをたのむ"),
    S("navy", "契約者は\n地方のおじいさん", ["toku_smile.png"], bg=LV, speech="けいやくしゃは、ちほうのおじいさん"),
    S("navy", "でも住んでいるのは\n別の人らしい", ["op_angry.png"], props=[("smartmeter.png", 420)], bg=O, marks=[{"type": "question", "x": 0, "y": 0, "size": 140}], speech="でもすんでいるのは、べつのひとらしい"),
    S("pink", "ひまつぶしなら\nよそでやってくれ", ["op_angry.png"], fx="gloom", se=("shock1.mp3", 0.45), marks=[{"type": "anger", "x": 0, "y": 0, "size": 110}], speech="ひまつぶしなら、よそでやってくれ"),
    # 3 事件
    S("navy", "その月曜は\n朝から最悪だった", ["op_cry.png"], bg=O, speech="そのげつようは、あさからさいあくだった"),
    S("navy", "クレーム3件\n待ちは20件", ["op_cry.png"], fx="burstRed", camera="shake", se=("gogogogo1.mp3", 0.5), speech="クレームさんけん、まちはにじゅっけん"),
    S("green", "今週の…", ["toku_smile.png"], bg=LV, speech="こんしゅうの…"),
    S("pink", "請求書を\nご覧ください！", ["op_angry.png"], fx="burstRed", camera="shake", se=("tsukkomi-1.mp3", 0.7), intonation=1.3, speech="せいきゅうしょを、ごらんください！"),
    S("navy", "受話器の向こうが\n静かになった", ["toku_cry.png"], bg=LV, se=("shock2.mp3", 0.45), speech="じゅわきのむこうが、しずかになった"),
    S("green", "忙しいところ\nすまんかったね", ["toku_cry.png"], fx="gloom", intonation=0.9, speech="いそがしいところ、すまんかったね"),
    # 4 鳴らない電話
    S("navy", "次の月曜\n9時", ["op_smile.png"], props=[("clock_9.png", 420)], bg=O, speech="つぎのげつよう、くじ"),
    S("navy", "電話は\n鳴らなかった", ["op_cry.png"], bg=O, se=("shock1.mp3", 0.4), speech="でんわは、ならなかった"),
    S("navy", "その次の\n月曜も", ["op_cry.png"], props=[("clock_9.png", 420)], fx="gloom", speech="そのつぎの、げつようも"),
    # 5 受付メモ
    S("navy", "契約の画面に\n古いメモがあった", ["op_cry.png"], props=[MEMO], bgColor="#e8eef5", se=("surprise1.mp3", 0.55), speech="けいやくのがめんに、ふるいメモがあった"),
    S("navy", "娘さんと\n3年話していない", ["op_cry.png"], props=[MEMO], bgColor="#e8eef5", flash=True, se=("kira2.mp3", 0.5), speech="むすめさんと、さんねんはなしていない"),
    S("navy", "電気が動けば\n元気な証拠", ["op_cry.png"], props=[MEMO], bgColor="#e8eef5", se=("shock2.mp3", 0.5), speech="でんきがうごけば、げんきなしょうこ"),
    S("navy", "担当\n佐々木", ["op_cry.png"], props=[MEMO], bgColor="#e8eef5", fx="shuchu", fxColor="#1a4fd6", se=("don-1.mp3", 0.6), speech="たんとう、ささき"),
    S("navy", "去年 定年で\n辞めた先輩だ", ["op_cry.png"], bg=ON, speech="きょねん、ていねんでやめたせんぱいだ"),
    S("navy", "最後の日に\n言われた", ["op_cry.png"], bg=ON, speech="さいごのひに、いわれた"),
    S("orange", "この電話だけは\nていねいにな", ["op_cry.png"], bg=ON, speaker=53, speed=1.05, se=("kira2.mp3", 0.45), speech="このでんわだけは、ていねいにな"),
    S("pink", "ひまつぶしじゃ\nなかったんだ…", ["op_cry.png"], fx="gloom", hold=0.3, speech="ひまつぶしじゃ、なかったんだ…"),
    # 6 二つ目の山
    S("navy", "使用量の\nグラフを開く", ["op_cry.png"], props=[GRAPH], bgColor="#e8eef5", speech="しようりょうの、グラフをひらく"),
    S("navy", "先週だけ\nゼロだった", ["op_cry.png"], props=[GRAPH], bgColor="#e8eef5", fx="shuchu", fxColor="#d62020", flash=True, se=("don-1.mp3", 0.65), speech="せんしゅうだけ、ゼロだった"),
    S("navy", "しかも\n今月末で解約", ["op_cry.png"], props=[GRAPH], bgColor="#e8eef5", se=("shock2.mp3", 0.55), speech="しかも、こんげつまつでかいやく"),
    S("pink", "娘さん\nまた遠くへ…？", ["op_cry.png"], fx="gloom", speech="むすめさん、またとおくへ…？"),
    S("navy", "僕は初めて\n自分から電話した", ["op_cry.png"], bg=O, se=("papa1.mp3", 0.45), speech="ぼくははじめて、じぶんからでんわした"),
    # 7 電話
    S("pink", "先日は\n失礼しました", ["op_cry.png", "toku_smile.png"], bg=O, speech="せんじつは、しつれいしました"),
    S("green", "わしこそ\n迷惑かけたね", ["toku_smile.png"], bg=LV, speech="わしこそ、めいわくかけたね"),
    S("green", "娘とケンカして\nもう3年だ", ["toku_cry.png"], fx="gloom", speech="むすめとケンカして、もうさんねんだ"),
    S("green", "電話しても\n出てくれん", ["toku_cry.png"], fx="gloom", speech="でんわしても、でてくれん"),
    S("green", "電気が動けば\n生きとると分かる", ["toku_smile.png"], bg=LV, speech="でんきがうごけば、いきとるとわかる"),
    S("pink", "先週はゼロで\n解約の申し込みも", ["op_cry.png"], bg=O, speech="せんしゅうはゼロで、かいやくのもうしこみも"),
    S("green", "…そうか\nまた遠くへ行くか", ["toku_cry.png"], fx="gloom", hold=0.3, intonation=0.8, speech="…そうか。またとおくへいくか"),
    S("pink", "一度だけ\n電話しませんか", ["op_smile.png"], bg=O, speech="いちどだけ、でんわしませんか"),
    S("green", "出てくれんよ", ["toku_cry.png"], fx="gloom", speech="でてくれんよ"),
    S("pink", "かけたことは\nきっと伝わります", ["op_cry.png", "toku_cry.png"], fx="sparkle", se=("kira2.mp3", 0.5), intonation=1.15, speech="でてくれなくても、かけたことは、きっとつたわります"),
    S("navy", "それは自分への\n言葉だった", ["op_cry.png"], bg=ON, hold=0.2, speech="それはじぶんへの、ことばだった"),
    # 8 主人公が変わる
    S("navy", "その夜\n辞表を破った", ["op_cry.png"], props=[("jihyo.png", 420)], bg=NT, se=("shock1.mp3", 0.45), speech="そのよる、じひょうをやぶった"),
    S("navy", "5年かけていない\n番号を押した", ["op_cry.png"], bg=NT, speech="ごねんかけていない、ばんごうをおした"),
    S("orange", "…もしもし", ["op_cry.png"], bg=NT, speaker=53, speed=1.0, speech="…もしもし"),
    S("pink", "父さん\n…元気？", ["op_cry.png"], fx="sparkle", hold=0.3, intonation=0.9, speech="とうさん。…げんき？"),
    S("orange", "電気代でも\n聞きに来たんか", ["op_laugh.png"], bg=NT, speaker=53, speed=1.05, se=("heart2.mp3", 0.45), speech="でんきだいでも、ききにきたんか"),
    # 9 回収
    S("navy", "半年後の\n月曜9時", ["op_smile.png"], props=[("clock_9.png", 420)], bg=O, speech="はんとしごの、げつようくじ"),
    S("green", "今週の電気代は\nいくらかね", ["toku_laugh.png"], bg=LV, se=("heart2.mp3", 0.45), intonation=1.3, speed=1.0, speech="こんしゅうのでんきだいは、いくらかね"),
    S("pink", "東京のお部屋は\nもうないですよ", ["op_smile.png"], bg=O, speech="とうきょうのおへやは、もうないですよ"),
    S("green", "今週は\nうちの分だ", ["toku_laugh.png"], bg=LV, speech="こんしゅうは、うちのぶんだ"),
    S("green", "娘が帰ってきて\n倍になってな！", ["op_laugh.png", "toku_laugh.png"], fx="sparkle", se=("chan-chan1.mp3", 0.5), intonation=1.3, speech="むすめがかえってきてな。ばいになっとるはずだ！"),
    S("navy", "親から子への\n小さな「元気か」", ["toku_laugh.png"], fx="sparkle", se=("kira2.mp3", 0.45), hold=0.6, speech="おやからこへの、いちばんちいさな、げんきか"),
]
for s in slides:
    if s["cap"] in ("navy", "pink"):
        s.pop("speaker", None)
    if s["cap"] == "orange":
        s.setdefault("pitch", -0.03)

ep = {
    "id": ID,
    "style": "chokotto",
    "fps": 60,
    "head": "one",
    "seriesLabel": "感動の名セリフ集",
    "camera": "jiwatto",
    "capStyle": "outline",
    "title": "毎週月曜9時、電気代だけ聞いてくるおじいさん→怒鳴った翌週、受付メモに残っていたのは...",
    "storyTitle": ["ちょこっと日和", "月曜9時の電話"],
    "voice": {"speaker": ME, "speed": 1.3, "name": "玄野武宏"},
    "voiceNames": ["ちび式じい", "麒ヶ島宗麟"],
    "bgm": {"file": "mata_ashita.mp3", "title": "また、あした", "credit": "稿屋 隆", "page": "https://opentracks.com/bgm/detail/62", "opentracks": 62},
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "op", "type": "man-30s", "others": ["toku"], "firstFrame": "two", "thumbAt": 30.0},
    "description": "電力会社のコールセンターに、毎週月曜の朝9時ちょうど「今週の電気代はいくらかね」と電話してくるおじいさん。しかも聞くのは自分の家ではない、東京のアパートの分――。\n辞めるつもりだった僕が、つい怒鳴ってしまった翌週。古い受付メモと、ゼロになった使用量が教えてくれたこと。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "ほっこり", "誤解", "親子", "Shorts"],
    "slides": slides,
}
(ROOT / "src" / "episodes" / f"{ID}.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n")
print(ID, len(slides), "cuts")
