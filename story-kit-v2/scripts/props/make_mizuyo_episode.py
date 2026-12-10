"""水曜の遠回り（タクシー運転手 38 歳 × 車いすのおばあさん）の台本を作る。
座標は scripts/jiwatto.py が組み直すので、ここでは人物・物・背景・字幕・声・効果音だけ書く。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "mizuyo-toomawari-chokotto-short"
ME, KIKU = 21, 14  # 声：運転手（ナレーションも）、おばあさん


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
        s.setdefault("pitch", -0.03)
        s["speed"] = kw.pop("speed", 1.15)
    s["layers"] = [P(*p) if isinstance(p, tuple) else P(p) for p in props] + L(*chars)
    if se:
        f, v = se
        s["se"] = {"file": f, "at": 0, "volume": v}
    s.update(kw)
    return s


R, T, BY, SK = "bg_kawazoi.jpg", "bg_town_evening.jpg", "bg_byoin_soto.jpg", "bg_sakura_namiki.jpg"
slides = [
    S("green", "川ぞいを\n遠回りして", ["unten_angry.png", "kiku_smile.png"], bg=R, se=("text-impact3.mp3", 0.7), speech="かわぞいを、とおまわりして", intonation=0.75, pitch=-0.05),
    S("pink", "また\n遠回りか…", ["unten_angry.png"], fx="gloom", se=("tsukkomi-1.mp3", 0.6), marks=[{"type": "sweat", "x": 0, "y": 0, "size": 90}]),
    S("navy", "俺はタクシー\n運転手 38歳", ["unten_smile.png"], bg=T, se=("papa1.mp3", 0.5), speech="おれはタクシー運転手、さんじゅうはっさい"),
    S("navy", "毎週水曜の昼\n病院から乗る客", ["kiku_smile.png"], bg=BY, speech="まいしゅうすいようのひる、病院から乗るきゃく"),
    S("green", "川ぞいの道で\nお願いね", ["kiku_smile.png"], bg=R, se=("papa1.mp3", 0.45), speech="かわぞいの道でおねがいね"),
    S("navy", "まっすぐなら\n家まで10分", ["unten_angry.png"], bg=T, speech="まっすぐなら、いえまでじゅっぷん"),
    S("navy", "川ぞいだと\n25分かかる", ["unten_surprise.png"], fx="shuchu", fxColor="#1b1b1b", se=("don-1.mp3", 0.6), speech="かわぞいだと、にじゅうごふんかかる"),
    S("pink", "料金 倍ですよ\nいいんですか", ["unten_angry.png"], bg=R, speech="りょうきん、ばいですよ。いいんですか"),
    S("green", "いいのよ\nゆっくりで", ["kiku_laugh.png"], bg=R, se=("kira2.mp3", 0.4)),
    S("navy", "窓の外を見て\nずっと黙ってる", ["kiku_smile.png"], bg=R, speech="まどのそとを見て、ずっとだまってる"),
    S("navy", "水曜の昼は\n駅が一番混む", ["unten_angry.png"], bg=T, se=("gogogogo1.mp3", 0.45), speech="すいようのひるは、えきがいちばんこむ"),
    S("pink", "暇つぶしに\n付き合わされてる", ["unten_angry.png"], fx="gloom", se=("shock1.mp3", 0.45), marks=[{"type": "anger", "x": 0, "y": 0, "size": 110}], speech="ひまつぶしにつきあわされてる"),
    S("navy", "ある水曜\n俺は黙って", ["unten_angry.png"], bg=T, speech="あるすいよう、おれはだまって"),
    S("navy", "近道を\n走った", ["unten_angry.png"], fx="burstRed", camera="shake", se=("don-1.mp3", 0.7), speech="ちかみちを、はしった"),
    S("green", "あら…\n川ぞいは？", ["kiku_cry.png"], bg=T, se=("surprise1.mp3", 0.5), speech="あら…かわぞいは？"),
    S("pink", "急いでるんで\nこっちが早いです", ["unten_angry.png"], fx="burstRed", camera="shake", se=("tsukkomi-1.mp3", 0.7), intonation=1.3, speech="いそいでるんで、こっちがはやいです"),
    S("green", "そう…\nごめんなさいね", ["kiku_cry.png"], fx="gloom", se=("shock2.mp3", 0.45), intonation=0.9),
    S("navy", "お金を置いて\n静かに降りた", ["kiku_cry.png"], bg=T, speech="おかねをおいて、しずかにおりた"),
    S("navy", "次の水曜\n呼び出しはなかった", ["unten_cry.png"], bg=BY, se=("shock1.mp3", 0.4), speech="つぎのすいよう、よびだしはなかった"),
    S("navy", "後ろの座席に\n小さなメモ帳", ["unten_surprise.png"], props=[("memo_cover.png", 720)], bgColor="#f3e6cf", se=("surprise1.mp3", 0.55), speech="うしろのざせきに、ちいさなメモちょう"),
    S("navy", "開くと\n震える字で", ["unten_surprise.png"], props=[("memo_open.png", 860)], bgColor="#f3e6cf", speech="ひらくと、ふるえる字で"),
    S("navy", "3月4日\nつぼみ 3こ", ["unten_surprise.png"], props=[("memo_open.png", 860)], bgColor="#f3e6cf", flash=True, se=("kira2.mp3", 0.5), speech="さんがつよっか、つぼみみっつ"),
    S("navy", "一番上に\n「お父さんへ」", ["unten_cry.png"], props=[("memo_open.png", 860)], bgColor="#f3e6cf", se=("shock2.mp3", 0.5), speech="いちばんうえに、おとうさんへ"),
    S("pink", "これ…\n桜のつぼみ…？", ["unten_surprise.png"], fx="shuchu", fxColor="#e2307c", se=("don-1.mp3", 0.6), hold=0.3, intonation=1.2, speech="これ…さくらのつぼみ…？"),
    S("navy", "次の水曜\nあの病院へ行った", ["unten_cry.png"], bg=BY, speech="つぎのすいよう、あの病院へいった"),
    S("pink", "メモ帳\n忘れてましたよ", ["unten_smile.png", "kiku_cry.png"], bg=BY, props=[("memo_cover.png", 300)], speech="メモちょう、わすれてましたよ"),
    S("green", "見られちゃった\nわね", ["kiku_laugh.png"], bg=BY, se=("heart2.mp3", 0.4), marks=[{"type": "blush", "x": 0, "y": 0, "size": 200}], speech="見られちゃったわね"),
    S("green", "うちの人\nもう歩けないの", ["kiku_cry.png"], fx="gloom", se=("shock1.mp3", 0.35), speech="うちのひと、もうあるけないの"),
    S("green", "春の川ぞいが\n大好きな人でね", ["kiku_smile.png"], bg=R, past=True, speech="はるのかわぞいが、だいすきなひとでね"),
    S("green", "毎週つぼみを\n数えて教えてるの", ["kiku_smile.png"], bg=R, speech="まいしゅうつぼみを、かぞえておしえてるの"),
    S("green", "ぜいたくだと\n思われたくなくて", ["kiku_cry.png"], bg=BY, speech="ぜいたくだと、おもわれたくなくて"),
    S("navy", "遠回りの分は\n食費を削っていた", ["kiku_cry.png"], props=[("gamaguchi.png", 420)], bgColor="#f3e6cf", se=("shock2.mp3", 0.45), speech="とおまわりのぶんは、しょくひをけずっていた"),
    S("pink", "すみません\n俺 何も知らずに", ["unten_cry.png"], fx="gloom", intonation=1.2, speech="すみません、おれ、なにもしらずに"),
    S("pink", "乗ってください\n川ぞいで", ["unten_smile.png", "kiku_cry.png"], bg=BY, se=("correct2.mp3", 0.5), speech="のってください、かわぞいで"),
    S("navy", "メーターは\n近道の分だけ", ["unten_laugh.png"], fx="burstYellow", se=("kira2.mp3", 0.5), speech="メーターは、ちかみちのぶんだけ"),
    S("navy", "2週間後\n川ぞいは満開", ["kiku_laugh.png"], bg=SK, se=("chan-chan1.mp3", 0.5), speech="にしゅうかんご、かわぞいはまんかい"),
    S("green", "満開よって\n伝えるわね", ["kiku_laugh.png"], fx="sparkle", se=("kira2.mp3", 0.45), speech="まんかいよって、つたえるわね"),
    S("pink", "川ぞいを\n遠回りしましょう", ["unten_laugh.png", "kiku_laugh.png"], bg=SK, fx="sparkle", se=("heart2.mp3", 0.45), intonation=1.3, speed=1.0, speech="かわぞいを、とおまわりしましょう"),
]
# 声の番号：ナレーションと運転手は既定の声（ME）
for s in slides:
    if s["cap"] in ("navy", "pink"):
        s.pop("speaker", None)

ep = {
    "id": ID,
    "style": "chokotto",
    "fps": 60,
    "head": "one",
    "seriesLabel": "感動の名セリフ集",
    "camera": "jiwatto",
    "capStyle": "outline",
    "title": "毎週わざと遠回りさせる車いすのおばあさん→座席に落ちたメモ帳を開いた結果...",
    "storyTitle": ["ちょこっと日和", "水曜の遠回り"],
    "voice": {"speaker": ME, "speed": 1.3, "name": "剣崎雌雄"},
    "voiceNames": ["冥鳴ひまり"],
    "bgm": {"file": "atelier.mp3", "title": "アトリエと電脳世界", "credit": "しゃろう", "page": "https://opentracks.com/bgm/detail/10000", "opentracks": 10000},
    "bgmVolume": 0.15,
    "bgm2": {"file": "lost.mp3", "title": "lost", "credit": "しゃろう", "page": "https://opentracks.com/bgm/detail/2442", "opentracks": 2442},
    "bgm2At": 18,
    "bgm2Volume": 0.24,
    "bgm3": {"file": "yurikago.mp3", "title": "ゆりかご", "credit": "もっぴーさうんど", "page": "https://opentracks.com/bgm/detail/1374", "opentracks": 1374},
    "bgm3At": 33,
    "bgm3Volume": 0.22,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "unten", "type": "man-30s", "others": ["kiku"], "firstFrame": "two", "thumbAt": 26.0},
    "description": "毎週水曜、病院から乗ってきては「川ぞいを遠回りして」と頼む車いすのおばあさん。稼ぎどきを邪魔されると思った運転手は、ある日だまって近道を走ってしまい――。\n座席に残された小さなメモ帳に書かれていたのは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "ほっこり", "誤解", "タクシー", "Shorts"],
    "slides": slides,
}
(ROOT / "src" / "episodes" / f"{ID}.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n")
print(ID, len(slides), "cuts")
