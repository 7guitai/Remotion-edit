"""水曜の遠回り（台本 v3・Gemini 修正版）。座標は scripts/jiwatto.py が組み直す。
声：俺とナレ＝剣崎雌雄 21、おばあさん＝冥鳴ひまり 14、おじいさん＝ちび式じい 42。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "mizuyo-sakura-chokotto-short"
ME, KIKU, OTTO = 21, 14, 42
READ = {"遠回り": "とおまわり", "近道": "ちかみち", "百円玉": "ひゃくえんだま", "川ぞい": "かわぞい", "俺": "おれ", "旦那": "だんな", "葉桜": "はざくら"}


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
        s["speaker"] = KIKU
        s.setdefault("pitch", -0.03)
        s["speed"] = kw.pop("speed", 1.15)
    if cap == "orange":
        s["speaker"] = OTTO
        s["speed"] = kw.pop("speed", 1.0)
    s["layers"] = [{"src": p[0], "x": 540, "y": 700, "w": p[1]} for p in props] + [{"src": c, "x": 540, "y": 900, "w": 700} for c in chars]
    if se:
        s["se"] = {"file": se[0], "at": 0, "volume": se[1]}
    s.update(kw)
    return s


BY, KW, SK, EV = "bg_byoin_soto.jpg", "bg_kawazoi.jpg", "bg_sakura_namiki.jpg", "bg_town_evening.jpg"
NIGHT = "bg_sakura_yoru.jpg"
MEMO, CAL = ("memo_v3.png", 860), ("calendar_3.png", 860)
slides = [
    S("green", "川ぞいの道で\nお願いね", ["unten_angry.png", "kiku_smile.png"], bg=KW, se=("text-impact3.mp3", 0.7), intonation=0.8),
    S("pink", "また\n遠回りか…", ["unten_angry.png"], fx="gloom", se=("tsukkomi-1.mp3", 0.6), marks=[{"type": "sweat", "x": 0, "y": 0, "size": 90}]),
    S("navy", "タクシー運転手\n38歳", ["unten_smile.png"], props=[("taxi.png", 420)], bg=EV, se=("papa1.mp3", 0.5), speech="タクシーうんてんしゅ、さんじゅうはっさい"),
    S("navy", "2年前 会社が\nつぶれた", ["unten_cry.png"], fx="gloom", speech="にねんまえにかいしゃがつぶれて、このしごとをはじめた"),
    S("navy", "売上は\nノルマの8割", ["unten_cry.png"], fx="burstRed", camera="shake", se=("gogogogo1.mp3", 0.45), speech="うりあげは、ノルマのはちわり"),
    S("navy", "足りなければ\n昼の担当を外される", ["unten_cry.png"], fx="gloom", speech="こんげつたりなければ、ひるのたんとうをはずされる"),
    S("navy", "見ているのは\nメーターだけ", ["unten_angry.png"], bg=EV, speech="けしきなんてみたことがない。みているのはメーターだけだ"),
    S("navy", "毎週水曜の昼\n病院の前で", ["kiku_smile.png"], bg=BY, se=("papa1.mp3", 0.45), speech="そんなおれを、まいしゅうすいようのひる、びょういんのまえでまっているきゃくがいる"),
    S("pink", "まっすぐなら10分\n川ぞいだと25分", ["unten_angry.png"], bg=KW, speech="まっすぐならじゅっぷんですよ。かわぞいだと、にじゅうごふんかかります"),
    S("green", "いいのよ\nゆっくりで", ["kiku_smile.png"], bg=KW),
    S("navy", "窓の外ばかり\n見て黙っている", ["kiku_smile.png"], bg=SK, speech="まどのそとばかりみて、ずっとだまっている"),
    S("navy", "百円玉を数えて\n出す", ["kiku_smile.png"], props=[("gamaguchi.png", 420)], bg=BY, se=("papa1.mp3", 0.4), speech="おりるときはいつも、ちいさなさいふから、ひゃくえんだまをかぞえてだす"),
    S("pink", "駅前で回した方が\n稼げるのに…", ["unten_angry.png"], fx="gloom", marks=[{"type": "anger", "x": 0, "y": 0, "size": 110}], speech="かわぞいはこむ。えきまえでまわしたほうが、よっぽどかせげるのに…"),
    S("navy", "その水曜\n黙って近道に", ["unten_angry.png"], fx="burstRed", camera="shake", se=("don-1.mp3", 0.6), speech="そのすいよう、おれはだまってちかみちにはいった"),
    S("green", "あら…\n川ぞいは？", ["kiku_cry.png"], fx="shuchu", fxColor="#1b1b1b", se=("surprise1.mp3", 0.5)),
    S("pink", "急いでるんで\nこっちが早いです", ["unten_angry.png"], fx="burstRed", se=("tsukkomi-1.mp3", 0.6), intonation=1.3),
    S("green", "…そうね\nごめんなさいね", ["kiku_cry.png"], fx="gloom", intonation=0.85),
    S("navy", "小銭を置いて\n静かに降りた", ["kiku_cry.png"], props=[("gamaguchi.png", 420)], bg=BY, se=("shock2.mp3", 0.45), speech="こぜにをおいて、しずかにおりていった"),
    # メモ帳
    S("navy", "その夜 座席の\nすき間に", ["unten_cry.png"], props=[("memo_cover.png", 420)], bg=NIGHT, se=("surprise1.mp3", 0.55), speech="そのよる、しゃないをふいていて、ざせきのすきまに、ちいさなメモちょうをみつけた"),
    S("navy", "3月4日\nつぼみ3こ", ["unten_cry.png"], props=[MEMO], bgColor="#f6ecd8", se=("kira2.mp3", 0.45), speech="さんがつよっか、つぼみみっつ"),
    S("navy", "3月11日\nつぼみ12こ", ["unten_cry.png"], props=[MEMO], bgColor="#f6ecd8", speech="さんがつじゅういちにち、つぼみじゅうにこ"),
    S("navy", "3月18日\n近道。見られず", ["unten_cry.png"], props=[MEMO], bgColor="#f6ecd8", fx="shuchu", fxColor="#1a4fd6", flash=True, se=("don-1.mp3", 0.65), speech="さんがつじゅうはちにち。ちかみち。みられず"),
    S("pink", "…俺の\nせいだ", ["unten_cry.png"], fx="gloom", hold=0.3, speech="…おれのせいだ"),
    S("navy", "最初のページに\n「お父さんへ」", ["unten_cry.png"], props=[MEMO], bgColor="#f6ecd8", se=("kira2.mp3", 0.5), speech="さいしょのページに、ふるえるじで、おとうさんへとかいてあった"),
    S("navy", "次の水曜\n病院の前で待った", ["unten_smile.png"], bg=BY, speech="つぎのすいよう、かえそうとおもって、びょういんのまえでまった"),
    S("navy", "おばあさんは\n来なかった", ["unten_cry.png"], bg=BY, se=("shock1.mp3", 0.45), speech="でも、おばあさんはこなかった"),
    S("green", "あら…\n見られちゃったわね", ["unten_surprise.png", "kiku_smile.png"], bg=BY, se=("surprise1.mp3", 0.5), speech="あら…みられちゃったわね"),
    S("green", "うちの人\nここに入院してるの", ["kiku_cry.png"], bg=BY, speech="うちのひと、ここににゅういんしてるの。もう、そとにはでられなくてね"),
    S("green", "毎週つぼみを\n数えて教えてるの", ["kiku_smile.png"], fx="sparkle", se=("kira2.mp3", 0.45), speech="はるのかわぞいがだいすきなひとだから、まいしゅうつぼみをかぞえて、おしえてあげてるの"),
    S("navy", "百円玉を数えてまで\nあの道に…", ["unten_cry.png"], props=[("gamaguchi.png", 420)], fx="gloom", speech="ひゃくえんだまをかぞえてまで、まいしゅうあのみちに、のっていたのか"),
    S("pink", "すみません\n俺 何も知らずに", ["unten_cry.png"], bg=BY, speech="すみません…おれ、なにもしらずに"),
    S("green", "いいのよ\nでもね…", ["kiku_smile.png"], bg=BY),
    S("green", "桜まで持つか\n分からないって", ["kiku_cry.png"], fx="gloom", se=("shock2.mp3", 0.5), hold=0.3, speech="せんせいがね、さくらまでもつか、わからないって"),
    S("navy", "満開まで\nあと2週間", ["unten_cry.png"], props=[CAL], bgColor="#fbeef2", se=("don-1.mp3", 0.55), speech="まんかいまで、あとにしゅうかん"),
    S("pink", "伝えるだけじゃ\n間に合わない", ["unten_cry.png"], fx="shuchu", fxColor="#1b1b1b", speech="かぞえてつたえるだけじゃ、まにあわないかもしれない"),
    S("navy", "メーターより先に\nカレンダーを見た", ["unten_smile.png"], props=[CAL], bgColor="#fbeef2", se=("kira2.mp3", 0.5), speech="おれははじめて、メーターよりさきに、カレンダーをみた"),
    S("pink", "旦那さんも\n一緒に乗せませんか", ["unten_smile.png", "kiku_cry.png"], bg=BY, speech="まんかいのひ、だんなさんもいっしょに、のせられませんか"),
    S("green", "車いすで\n病院の外へ？", ["kiku_cry.png"], fx="shuchu", fxColor="#ffffff", se=("surprise1.mp3", 0.5)),
    S("pink", "外出の許可を\nもらいましょう", ["unten_laugh.png"], fx="burstYellow", se=("correct2.mp3", 0.5), speech="いちじかんだけ、がいしゅつのきょかをもらいましょう。くるまいす、トランクにはいりますから"),
    # 満開
    S("navy", "3月最後の水曜\n川ぞいは満開", ["unten_smile.png"], bg=SK, fx="sparkle", se=("chan-chan1.mp3", 0.5), speech="さんがつのさいごのすいよう。かわぞいは、まんかいだった"),
    S("navy", "自分の財布から\n払って", ["unten_laugh.png"], props=[("taxi.png", 420)], bg=SK, speech="そのひ、おれはじぶんのさいふからりょうきんをだして、メーターをたおした"),
    S("orange", "…ああ\nきれいだなあ", ["otto_smile.png"], bg=SK, fx="sparkle", se=("kira2.mp3", 0.45), intonation=0.9, speech="…ああ。きれいだなあ"),
    S("green", "ほらね 毎週\n言ってたでしょう", ["kiku_laugh.png"], bg=SK, speech="ほらね。まいしゅう、いってたでしょう"),
    S("orange", "数より ずっと\n多いじゃないか", ["otto_smile.png", "kiku_laugh.png"], bg=SK, fx="sparkle", se=("heart2.mp3", 0.45), speech="かずより、ずっとおおいじゃないか"),
    S("navy", "2人はずっと\n手をつないでいた", ["kiku_cry.png"], bg=SK, speech="うしろのせきで、ふたりはずっと、てをつないでいた"),
    S("navy", "4月の水曜\n病院の前に…", ["unten_cry.png"], bg=BY, hold=0.4, speech="しがつのすいよう。びょういんのまえに、もうおばあさんのすがたはなかった"),
    S("navy", "売上は\n相変わらずギリギリ", ["unten_smile.png"], bg=EV, speech="おれのうりあげは、あいかわらずギリギリだ"),
    S("navy", "それでも水曜の昼\n少しだけ川ぞいを", ["unten_smile.png"], bg=KW, speech="それでもすいようのひる、きゃくがいないときだけ、すこしだけかわぞいをはしる"),
    S("navy", "葉桜の道を\nメーターを止めて", ["unten_smile.png"], bg=KW, fx="sparkle", se=("kira2.mp3", 0.4), hold=0.6, speech="はざくらになったなみきみちを、メーターをとめたまま、ゆっくりぬけていく"),
]
for s in slides:
    for ln in s["text"].split("\n"):
        assert len(ln) <= 10, ln

ep = {
    "id": ID, "style": "chokotto", "fps": 60, "head": "one", "seriesLabel": "感動の名セリフ集", "camera": "jiwatto", "capStyle": "outline",
    "title": "毎週わざと遠回りさせるおばあさん→近道した夜、座席のすき間から出てきたメモ帳には...",
    "storyTitle": ["ちょこっと日和", "水曜の遠回り"],
    "voice": {"speaker": ME, "speed": 1.3, "name": "剣崎雌雄"},
    "voiceNames": ["冥鳴ひまり", "ちび式じい"],
    "bgm": {"file": "yurikago.mp3", "title": "ゆりかご", "credit": "もっぴーさうんど", "page": "https://opentracks.com/bgm/detail/1374", "opentracks": 1374},
    "bgmVolume": 0.2, "seCredit": "効果音ラボ", "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "unten", "type": "man-30s", "others": ["kiku", "otto"], "firstFrame": "two", "thumbAt": 40.0},
    "thumb": {"char": "kiku_cry.png", "text": "3月18日\n近道。見られず", "cap": "navy", "bg": "blue"},
    "description": "ノルマに追われるタクシー運転手。毎週水曜の昼、病院の前から「川ぞいの道で」と遠回りを頼むおばあさん。ある日、黙って近道をした夜、座席のすき間から出てきたメモ帳には――。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "タクシー", "桜", "Shorts"],
    "slides": slides,
}
(ROOT / "src" / "episodes" / f"{ID}.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n")
print(ID, len(slides), "cuts")
