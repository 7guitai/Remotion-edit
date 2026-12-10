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


O, LV = "bg_office.jpg", "bg_living.jpg"
slides = [
    S("green", "今週の電気代は\nいくらかね", ["op_angry.png", "toku_smile.png"], bg=O, se=("text-impact3.mp3", 0.7), speech="こんしゅうのでんきだいは、いくらかね", intonation=0.75, pitch=-0.04),
    S("pink", "また\nこの人か…", ["op_angry.png"], speech="またこのひとか…", fx="gloom", se=("tsukkomi-1.mp3", 0.6), marks=[{"type": "sweat", "x": 0, "y": 0, "size": 90}]),
    S("navy", "僕は電力会社の\nオペレーター", ["op_smile.png"], bg=O, se=("papa1.mp3", 0.5), speech="ぼくはでんりょくがいしゃの、オペレーター"),
    S("navy", "毎週月曜\n朝9時ちょうど", ["op_smile.png"], props=[("clock_9.png", 420)], bg=O, speech="まいしゅうげつよう、あさくじちょうど"),
    S("navy", "必ずかけてくる\nおじいさん", ["toku_smile.png"], bg=LV, se=("papa1.mp3", 0.45), speech="かならずかけてくる、おじいさん"),
    S("green", "先週の使用量を\n教えてくれんか", ["toku_smile.png"], bg=LV, speech="せんしゅうのしようりょうを、おしえてくれんか"),
    S("navy", "請求書を見れば\n分かるのに", ["op_angry.png"], bg=O, speech="せいきゅうしょを見れば、わかるのに"),
    S("navy", "しかも住所は\n自分の家じゃない", ["op_angry.png"], fx="shuchu", fxColor="#1b1b1b", se=("don-1.mp3", 0.6), marks=[{"type": "question", "x": 0, "y": 0, "size": 140}], speech="しかもじゅうしょは、じぶんのいえじゃない"),
    S("navy", "東京の\nアパートの分", ["op_angry.png"], props=[("smartmeter.png", 420)], bg=O, speech="とうきょうの、アパートのぶん"),
    S("pink", "ひまつぶしの\n電話だろうな", ["op_angry.png"], fx="gloom", se=("shock1.mp3", 0.45), marks=[{"type": "anger", "x": 0, "y": 0, "size": 110}]),
    S("navy", "後ろには\n待ちの電話が20件", ["op_cry.png"], fx="burstRed", camera="shake", se=("gogogogo1.mp3", 0.5), speech="うしろには、まちのでんわがにじゅっけん"),
    S("navy", "ある月曜\n僕はつい", ["op_angry.png"], bg=O, speech="あるげつよう、ぼくはつい"),
    S("pink", "請求書を\nご覧ください！", ["op_angry.png"], fx="burstRed", camera="shake", se=("tsukkomi-1.mp3", 0.7), intonation=1.3, speech="せいきゅうしょを、ごらんください！"),
    S("green", "そうか…\nすまんかった", ["toku_cry.png"], fx="gloom", se=("shock2.mp3", 0.45), intonation=0.9),
    S("navy", "電話は\n静かに切れた", ["toku_cry.png"], bg=LV, speech="でんわは、しずかにきれた"),
    S("navy", "次の月曜\n電話は鳴らなかった", ["op_cry.png"], props=[("clock_9.png", 420)], bg=O, se=("shock1.mp3", 0.4), speech="つぎのげつよう、でんわはならなかった"),
    S("navy", "気になって\n契約を開いた", ["op_cry.png"], bg=O, speech="きになって、けいやくをひらいた"),
    S("navy", "古い受付メモが\n残っていた", ["op_cry.png"], props=[("screen_memo.png", 880)], bgColor="#e8eef5", se=("surprise1.mp3", 0.55), speech="ふるいうけつけメモが、のこっていた"),
    S("navy", "娘さんと\n3年話していない", ["op_cry.png"], props=[("screen_memo.png", 880)], bgColor="#e8eef5", flash=True, se=("kira2.mp3", 0.5), speech="むすめさんと、さんねんはなしていない"),
    S("navy", "電気が動けば\n元気な証拠", ["op_cry.png"], props=[("screen_memo.png", 880)], bgColor="#e8eef5", se=("shock2.mp3", 0.5), speech="でんきがうごけば、げんきなしょうこ"),
    S("pink", "だから毎週\n使用量を…！", ["op_cry.png"], fx="shuchu", fxColor="#1a4fd6", se=("don-1.mp3", 0.6), hold=0.3, intonation=1.2, speech="だからまいしゅう、しようりょうを…！"),
    S("navy", "何も知らずに\nあんなことを…", ["op_cry.png"], fx="gloom", speech="なにもしらずに、あんなことを…"),
    S("navy", "次の月曜\n8時59分", ["op_cry.png"], props=[("clock_9.png", 420)], bg=O, speech="つぎのげつよう、はちじごじゅうきゅうふん"),
    S("navy", "電話が\n鳴った", ["op_smile.png"], fx="burstYellow", se=("chan-chan1.mp3", 0.5), speech="でんわが、なった"),
    S("green", "今週の電気代は\nいくらかね", ["toku_smile.png"], bg=LV, speech="こんしゅうのでんきだいは、いくらかね"),
    S("pink", "先週は\nすみませんでした", ["op_cry.png"], bg=O, speech="せんしゅうは、すみませんでした"),
    S("green", "いや わしこそ\n迷惑かけたな", ["toku_cry.png"], bg=LV, speech="いや、わしこそ、めいわくかけたな"),
    S("green", "娘とケンカして\n3年話しとらん", ["toku_cry.png"], fx="gloom", speech="むすめとケンカして、さんねんはなしとらん"),
    S("green", "電話をしても\n出てくれんのだ", ["toku_cry.png"], fx="gloom", speech="でんわをしても、でてくれんのだ"),
    S("green", "電気が動いとれば\n元気だと分かる", ["toku_smile.png"], bg=LV, speech="でんきがうごいとれば、げんきだとわかる"),
    S("pink", "先週は先月より\n増えてますよ", ["op_smile.png"], bg=O, se=("correct2.mp3", 0.5), speech="せんしゅうはせんげつより、ふえてますよ"),
    S("pink", "自炊してる\nみたいですよ", ["op_laugh.png"], fx="sparkle", se=("kira2.mp3", 0.45), speech="じすいしてる、みたいですよ"),
    S("green", "そうか…\nそうか…！", ["toku_cry.png"], fx="sparkle", se=("heart2.mp3", 0.45), intonation=1.2),
    S("navy", "その日から\n月曜9時は僕の係", ["op_laugh.png"], fx="burstYellow", se=("kira2.mp3", 0.5), speech="そのひから、げつようくじは、ぼくのかかり"),
    S("navy", "半年後の\n月曜9時", ["op_smile.png"], props=[("clock_9.png", 420)], bg=O, speech="はんとしごの、げつようくじ"),
    S("green", "今週の電気代は\nいくらかね", ["toku_laugh.png"], bg=LV, se=("heart2.mp3", 0.45), intonation=1.3, speed=1.0, speech="こんしゅうのでんきだいは、いくらかね"),
    S("green", "娘が帰ってきて\n倍になってな！", ["op_laugh.png", "toku_laugh.png"], fx="sparkle", se=("chan-chan1.mp3", 0.5), intonation=1.3, speech="むすめがかえってきて、ばいになってな！"),
]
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
    "title": "毎週月曜9時、電気代だけ聞いてくるおじいさん→怒って切った翌週わかった理由...",
    "storyTitle": ["ちょこっと日和", "月曜9時の電話"],
    "voice": {"speaker": ME, "speed": 1.3, "name": "玄野武宏"},
    "voiceNames": ["ちび式じい"],
    "bgm": {"file": "mata_ashita.mp3", "title": "また、あした", "credit": "稿屋 隆", "page": "https://opentracks.com/bgm/detail/62", "opentracks": 62},
    "bgmVolume": 0.2,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "op", "type": "man-30s", "others": ["toku"], "firstFrame": "two", "thumbAt": 24.0},
    "description": "電力会社のコールセンターに、毎週月曜の朝9時ちょうど「今週の電気代はいくらかね」と電話してくるおじいさん。しかも聞くのは自分の家ではない、東京のアパートの分――。\n忙しさに追われ、つい冷たく電話を切った翌週、古い受付メモに残っていたのは。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "ほっこり", "誤解", "親子", "Shorts"],
    "slides": slides,
}
(ROOT / "src" / "episodes" / f"{ID}.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n")
print(ID, len(slides), "cuts")
