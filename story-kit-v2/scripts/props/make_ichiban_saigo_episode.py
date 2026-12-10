"""一番最後の患者（台本 v3・Gemini 修正版）。座標は scripts/jiwatto.py が組み直す。
声：僕とナレ＝白上虎太郎 12、先生＝青山龍星 13、看護師＝九州そら 16。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "ichiban-saigo-chokotto-short"
ME, DOC, NURSE = 12, 13, 16
READ = {"整形外科": "せいけいげか", "一番最後": "いちばんさいご", "15分": "じゅうごふん", "後ろ": "うしろ", "待合室": "まちあいしつ",
        "君": "きみ", "私": "わたし", "閉院": "へいいん", "診る": "みる", "合格": "ごうかく", "通知": "つうち"}


def S(cap, text, chars=(), bg=None, fx=None, se=None, speech=None, props=(), **kw):
    sp = speech or text.replace("\n", "")
    if not speech:
        for k in sorted(READ, key=len, reverse=True):
            sp = sp.replace(k, READ[k])
    s = {"type": "story", "cap": cap, "text": text, "speech": sp, "seconds": 1.4}
    if bg:
        s["bg"] = bg
    if fx:
        s["fx"] = fx
    if cap == "green":
        s["speaker"] = DOC
        s.setdefault("intonation", 1.1)
    if cap == "orange":
        s["speaker"] = NURSE
        s.setdefault("speed", 1.2)
        s.setdefault("intonation", 1.2)
    s["layers"] = [{"src": p[0], "x": 540, "y": 700, "w": p[1]} for p in props] + [{"src": c, "x": 540, "y": 900, "w": 700} for c in chars]
    if se:
        s["se"] = {"file": se[0], "at": 0, "volume": se[1]}
    s.update(kw)
    return s


SOTO, SHIN, HOME, E = "bg_byoin_soto.jpg", "bg_shinsatsu.jpg", "bg_jutaku_yoru.jpg", "bg_town_evening.jpg"
NOTE, RULE, HARI, GOK = ("note_open.png", 880), ("note_rule.png", 880), ("harigami_heiin.png", 700), ("gokaku.png", 880)
slides = [
    S("green", "君は\n一番最後だ", ["kaku_m_angry.png", "isha_think.png"], bg=SHIN, se=("text-impact3.mp3", 0.7), intonation=0.8, pitch=-0.03),
    S("pink", "また\n僕だけ…？", ["kaku_m_cry.png"], fx="gloom", se=("tsukkomi-1.mp3", 0.6), marks=[{"type": "sweat", "x": 0, "y": 0, "size": 90}]),
    S("navy", "30歳\n会社を辞めた", ["kaku_m_cry.png"], bg=HOME, se=("papa1.mp3", 0.5), speech="さんじゅっさい。かいしゃをやめた"),
    S("navy", "資格の勉強を\nしている", ["kaku_m_smile.png"], bg=HOME),
    S("navy", "試験は今年で\n3回目", ["kaku_m_cry.png"], fx="burstYellow", se=("don-1.mp3", 0.55), speech="しけんはことしで、さんかいめ"),
    S("navy", "落ちたら\nあきらめる", ["kaku_m_cry.png"], fx="gloom"),
    S("navy", "母には\n嘘をついたままだ", ["kaku_m_cry.png"], bg=HOME, se=("shock1.mp3", 0.45), speech="ははには、うそをついたままだ"),
    S("navy", "試験まで1か月\nなのに", ["kaku_m_cry.png"], props=[NOTE], bgColor="#efe4cf", speech="しけんまでいっかげつ。なのに"),
    S("navy", "右手首が痛くて\nペンが握れない", ["kaku_m_cry.png"], fx="burstRed", camera="shake", se=("shock2.mp3", 0.5), speech="みぎてくびがいたくて、ペンがにぎれない"),
    S("navy", "通い始めた\n町の整形外科", ["kaku_m_smile.png"], bg=SOTO, se=("papa1.mp3", 0.45)),
    S("navy", "毎回ちゃんと\n予約してるのに", ["kaku_m_smile.png"], props=[("clock.png", 420)], bg=SOTO),
    S("green", "次の方…\n君は最後だ", ["isha_think.png"], bg=SHIN, speech="つぎのかた。…きみはさいごだ"),
    S("navy", "後から来た人が\n先に呼ばれる", ["kaku_m_cry.png"], fx="shuchu", fxColor="#1b1b1b", se=("surprise1.mp3", 0.55), speech="あとからきたひとが、さきによばれる"),
    S("pink", "平日昼の僕は\n暇だと思われてる？", ["kaku_m_angry.png"], fx="gloom", marks=[{"type": "anger", "x": 0, "y": 0, "size": 110}], speech="へいじつのひるまにくるぼくなんて、ひまだとおもわれてるのか…"),
    S("navy", "試験まで\nあと2週間", ["kaku_m_cry.png"], props=[("clock.png", 420)], bg=SOTO, speech="しけんまで、あとにしゅうかん"),
    S("navy", "待合室には\nまた僕だけ", ["kaku_m_cry.png"], fx="burstRed", se=("gogogogo1.mp3", 0.45)),
    S("pink", "どうして僕だけ\nいつも最後！", ["kaku_m_angry.png"], fx="burstRed", camera="shake", se=("text-impact3.mp3", 0.7), intonation=1.6, pitch=0.06, speech="どうしてぼくだけ、いつもさいごなんですか！"),
    S("pink", "もう二度と\n来ません！", ["kaku_m_angry.png", "isha_surprise.png"], bg=SHIN, se=("shock1.mp3", 0.6), intonation=1.5, pitch=0.06),
    S("navy", "先生は黙って\n深く頭を下げた", ["isha_cry.png"], bg=SHIN, speech="せんせいはだまって、ふかくあたまをさげた"),
    S("orange", "待って！\nこれだけ見て", ["kango_shock.png"], fx="shuchu", fxColor="#ffffff", se=("surprise1.mp3", 0.6), speech="まって！これだけみていって"),
    S("navy", "僕の試験の日に\n赤い丸", ["kaku_m_cry.png"], props=[NOTE], bgColor="#efe4cf", flash=True, se=("don-1.mp3", 0.6), speech="ノートに、ぼくのしけんのひが、あかいまるでかこんであった"),
    S("navy", "その横に\n小さな書き込み", ["kaku_m_cry.png"], props=[RULE], bgColor="#efe4cf", se=("kira2.mp3", 0.5), speech="そのよこに、まいかいじゅうごふん。さいごのわくなら、うしろをまたせない"),
    S("orange", "先生ね\n昼休みを削ってたの", ["kango_cry.png"], bg=SHIN, speech="せんせいね、あなたのてくびをていねいにみるために、ひるやすみをけずってたの"),
    S("navy", "机のはしに\n冷めたおにぎり", ["kaku_m_cry.png"], props=[("onigiri.png", 420)], bg=SHIN, se=("shock2.mp3", 0.45), speech="つくえのはしに、ひとくちだけかじった、さめたおにぎり"),
    S("pink", "だから僕だけ\n診察が長かった…", ["kaku_m_cry.png"], fx="shuchu", fxColor="#ffffff", flash=True, se=("surprise1.mp3", 0.55), speech="だからぼくのしんさつだけ、いつもながかったんだ…"),
    S("navy", "謝れないまま\n家に帰った", ["kaku_m_cry.png"], bg=HOME, fx="gloom"),
    # 二つ目の山
    S("navy", "翌日 謝りに\n行くと", ["kaku_m_smile.png"], bg=SOTO, se=("papa1.mp3", 0.45), speech="よくじつ、あやまりにいくと"),
    S("navy", "入口に\n張り紙", ["kaku_m_cry.png"], props=[HARI], bg=SOTO, se=("don-1.mp3", 0.6), speech="びょういんのいりぐちに、はりがみがあった"),
    S("navy", "来月末で\n閉院します", ["kaku_m_cry.png"], props=[HARI], bg=SOTO, fx="shuchu", fxColor="#d62020", flash=True, se=("shock2.mp3", 0.6), speech="らいげつまつをもって、へいいんいたします"),
    S("navy", "先生の手は\nもう震えていた", ["isha_cry.png"], fx="gloom", speech="せんせいは、てのふるえで、もうこまかいしょちができなくなっていた"),
    S("orange", "最後の患者は\n自分で決めたいって", ["kango_cry.png"], bg=SOTO, speech="さいごのかんじゃさんはね、じぶんできめたいって"),
    S("orange", "あの子の手を\n試験に間に合わせる", ["kango_cry.png"], fx="sparkle", se=("kira2.mp3", 0.5), speech="あのこのてを、しけんにまにあわせて、おわりにするって"),
    S("pink", "僕は そんな\n人に…", ["kaku_m_cry.png"], fx="gloom", hold=0.3, speech="ぼくは、そんなひとに…"),
    S("navy", "もう一度\n予約を入れた", ["kaku_m_cry.png"], bg=SOTO, speech="ぼくはもういちど、うけつけにあたまをさげて、よやくをいれた"),
    S("pink", "先生 本当に\nすみませんでした", ["kaku_m_cry.png", "isha_smile.png"], bg=SHIN, se=("papa1.mp3", 0.4)),
    S("green", "いや 黙っていた\n私が悪い", ["isha_smile.png"], bg=SHIN),
    S("green", "試験は今年で\n最後にするのか", ["isha_think.png"], bg=SHIN),
    S("pink", "…落ちたら\nやめます", ["kaku_m_cry.png"], fx="gloom"),
    S("green", "私もこれで最後だ\n最後まで書いてこい", ["isha_laugh.png"], fx="burstYellow", se=("correct2.mp3", 0.5), intonation=1.2, speech="わたしもこれでさいごだ。だから、さいごまでかいてこい"),
    S("navy", "その夜 母に\n打ち明けた", ["kaku_m_cry.png"], bg=HOME, speech="そのよる、ぼくはははにでんわして、かいしゃをやめたことをうちあけた"),
    S("navy", "母は「知ってたよ」\nと笑った", ["kaku_m_smile.png"], bg=HOME, fx="sparkle", se=("heart2.mp3", 0.45), speech="ははは、しってたよと、すこしだけわらった"),
    S("navy", "右手は最後まで\n止まらなかった", ["kaku_m_smile.png"], fx="burstYellow", se=("kira2.mp3", 0.5), speech="しけんのひ。みぎては、さいごのいちもんまで、とまらずにうごいた"),
    S("navy", "合格通知を\n握りしめて", ["kaku_m_smile.png"], props=[GOK], bgColor="#efe4cf", flash=True, se=("chan-chan1.mp3", 0.5), speech="よくげつまつ。ごうかくのつうちをにぎりしめて、びょういんへはしった"),
    S("navy", "閉院の日は\n今日だった", ["kaku_m_cry.png"], props=[HARI], bg=SOTO, se=("don-1.mp3", 0.5), speech="はりがみにかかれたへいいんのひは、まさにきょうだった"),
    S("green", "君は――", ["isha_smile.png"], bg=SHIN, hold=0.3, speech="きみは"),
    S("green", "この病院の\n一番最後の患者だ", ["kaku_m_cry.png", "isha_laugh.png"], fx="sparkle", se=("text-impact3.mp3", 0.6), intonation=1.15, speech="このびょういんの、いちばんさいごのかんじゃだ"),
    S("green", "今日は後ろを\n気にしなくていい", ["isha_laugh.png"], bg=SHIN, speech="きょうはうしろをきにしなくていい。ゆっくりはなしをきかせてくれ"),
    S("navy", "震える手で\n何度も読み返した", ["isha_cry.png"], props=[GOK], bgColor="#efe4cf", speech="せんせいは、ふるえるてで、ごうかくつうちをなんども、よみかえした"),
    S("navy", "いちばん長く\n向き合ってくれる席", ["kaku_m_smile.png", "isha_laugh.png"], fx="sparkle", se=("kira2.mp3", 0.45), hold=0.6, speech="いちばんさいごは、いちばんながく、むきあってくれるせきだった"),
]
for s in slides:
    for ln in s["text"].split("\n"):
        assert len(ln) <= 10, ln

ep = {
    "id": ID, "style": "chokotto", "fps": 60, "head": "one", "seriesLabel": "感動の名セリフ集", "camera": "jiwatto", "capStyle": "outline",
    "title": "予約しても毎回僕だけ「一番最後」に回す町医者→怒って出ていった翌日、病院の張り紙には...",
    "storyTitle": ["ちょこっと日和", "一番最後の患者"],
    "voice": {"speaker": ME, "speed": 1.3, "name": "白上虎太郎"},
    "voiceNames": ["青山龍星", "九州そら"],
    "bgm": {"file": "itsukanoyume.mp3", "title": "いつかの夢", "credit": "稿屋 隆", "page": "https://opentracks.com/bgm/detail/78", "opentracks": 78},
    "bgmVolume": 0.2, "seCredit": "効果音ラボ", "illustrations": {"story": {"credit": "いらすとや"}},
    "cast": {"protagonist": "kaku_m", "type": "man-30s", "others": ["isha", "kango"], "firstFrame": "two", "thumbAt": 40.0},
    "description": "会社を辞めて3回目の資格試験。手首を治しに通う整形外科で、予約しても毎回僕だけ「一番最後」。ついに先生に怒鳴って出ていった翌日、病院の入口に張られていたのは――。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "泣ける話", "感動", "病院", "資格試験", "Shorts"],
    "slides": slides,
}
(ROOT / "src" / "episodes" / f"{ID}.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n")
print(ID, len(slides), "cuts")
