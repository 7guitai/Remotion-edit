"""「ぬか床の遺産」（nukadoko-chokotto-short）— ジワっと系の参考（qPa2DNCljXI）に寄せた 1 本。
全身のかわいい主人公（いらすとや 地雷系女子）・派手な fx（渦・集中線・放射・どんより・キラキラ）・大きい動き。
いつもの「私だけ〇〇→張り紙」ではなく、遺産（取り分ゼロ）→ スカッと（百年ぬか床）→ 感動（樽の底の通帳と手紙）の 2 山。

  .venv/bin/python scripts/props/make_nukadoko_episode.py
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
FUDE = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
F = lambda p, s: ImageFont.truetype(p, s)
ID = "nukadoko-chokotto-short"

# ---------- 小道具 ----------

def hide_hand(im):
    """樽の上に残った元の人の手を消す：手の肌色（220,168,116 付近）と、その輪郭線を、ぬかの色で塗る"""
    import numpy as np
    from PIL import ImageFilter
    a = np.array(im).astype(int)
    h, w = a.shape[:2]
    d = np.abs(a[..., :3] - np.array([220, 168, 116])).sum(-1)
    skin = (d < 14) & (a[..., 3] > 0)
    skin[int(h * 0.4):] = False
    m = Image.fromarray((skin * 255).astype("uint8")).filter(ImageFilter.MaxFilter(9))  # 輪郭線までふくらませる
    mm = np.array(m) > 0
    mm[int(h * 0.42):] = False
    nuka = np.array([201, 164, 111])
    a[mm, :3] = nuka
    a[mm, 3] = np.where(a[mm, 3] > 0, 255, 0)
    a = a.astype("uint8")
    return Image.fromarray(a)


def props():
    # 樽：いらすとや「ぬか漬けのイラスト」（樽まるごと。手などの切れ端が無い絵）
    Image.open(S / "nk_zuke.png").convert("RGBA").save(S / "nk_taru.png")
    # 手紙
    p = Image.new("RGBA", (900, 1100), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle([20, 20, 880, 1080], 24, fill=(252, 248, 236, 255), outline=(150, 130, 100, 255), width=8)
    for y in range(200, 1040, 110):
        d.line([70, y, 830, y], fill=(205, 190, 165, 255), width=3)
    lines = ["ゆいへ", "", "毎日まぜてくれる子にしか", "見つけられない場所よ", "", "日曜に来てくれるたび", "千円ずつ貯めました", "その服、よく似合ってるよ"]
    for i, t in enumerate(lines):
        d.text((90, 95 + i * 110), t, font=F(FUDE, 62), fill=(50, 40, 30, 255))
    p.save(S / "nk_tegami.png")
    # 通帳
    t = Image.new("RGBA", (1000, 700), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rounded_rectangle([10, 10, 990, 690], 30, fill=(46, 92, 170, 255), outline=(20, 40, 90, 255), width=8)
    d.rectangle([60, 140, 940, 640], fill=(250, 250, 245, 255))
    d.text((500, 78), "普通預金通帳", font=F(GOTH, 64), fill="white", anchor="mm")
    d.text((100, 190), "ゆい 様", font=F(GOTH, 64), fill=(40, 40, 40, 255))
    d.text((100, 300), "預入 1,000 × 624回", font=F(GOTH, 56), fill=(60, 60, 60, 255))
    d.text((900, 500), "624,000円", font=F(GOTH, 110), fill=(216, 37, 28, 255), anchor="rm")
    t.save(S / "nk_tsucho.png")
    # 封筒（ビニールに包んだ）
    e = Image.new("RGBA", (800, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(e)
    d.rounded_rectangle([10, 10, 790, 550], 40, fill=(225, 238, 245, 200), outline=(150, 180, 200, 255), width=8)
    d.rectangle([90, 90, 710, 470], fill=(245, 236, 210, 255), outline=(150, 120, 80, 255), width=6)
    d.polygon([(90, 90), (400, 300), (710, 90)], outline=(150, 120, 80, 255), fill=(236, 224, 192, 255))
    d.text((400, 400), "ゆいへ", font=F(FUDE, 70), fill=(60, 40, 30, 255), anchor="mm")
    e.save(S / "nk_futo.png")
    # 料亭からの手紙
    r = Image.new("RGBA", (900, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(r)
    d.rounded_rectangle([10, 10, 890, 630], 20, fill=(255, 252, 240, 255), outline=(120, 30, 30, 255), width=10)
    d.text((450, 110), "老舗料亭 はなむら", font=F(GOTH, 64), fill=(120, 30, 30, 255), anchor="mm")
    for i, s in enumerate(["百年続くぬか床を", "ぜひお譲りください", "謝礼 三百万円"]):
        d.text((450, 260 + i * 110), s, font=F(GOTH, 70 if i < 2 else 86), fill=(40, 30, 30, 255) if i < 2 else (216, 37, 28, 255), anchor="mm")
    r.save(S / "nk_ryotei.png")


# ---------- 台本 ----------
HERO, AUNT, BABA = 8, 497929760, 1717361472  # 春日部つむぎ（VOICEVOX）・morioki／みちのくあいり（AivisSpeech）

# (話者, 字幕, 読み, 画づくり)
def L(src, x=540, y=1000, w=640, **kw):
    d = {"src": src, "x": x, "y": y, "w": w, "keep": True, "char": True}
    d.update(kw)
    return d


def P(src, x=540, y=1000, w=700, **kw):
    d = {"src": src, "x": x, "y": y, "w": w, "keep": True, "char": False, "outline": True}
    d.update(kw)
    return d


WA, KI = "bg_washitsu.png", "bg_kitchen.jpg"
CUTS = [
    # 0 フレーム目：伯母のドヤ顔＋一言（渦）
    dict(who=AUNT, cap="red", text="あんたの取り分？\nゼロよ", speech="あんたのとりぶん？ゼロよ", fx="spiral",
         layers=[L("ob_doya.png", 330, 980, 600, anim="laugh", enter="none"), L("jr_cry.png", 800, 1060, 520, anim="tremble", enter="none")],
         marks=[{"type": "wavy", "x": 800, "y": 700, "size": 150}], se="shock1.mp3", shot="hook", intonation=1.3),
    dict(who=HERO, cap="pink", text="えっ…\nゼロ！？", fx="spiralBlue",
         layers=[L("jr_cry.png", 540, 1020, 820, anim="tremble", enter="pop")], marks=[{"type": "shock", "x": 540, "y": 620, "size": 220}],
         se="surprise1.mp3", shot="face", intonation=1.4),
    dict(who=HERO, cap="navy", text="祖母の葬式の翌日\n親戚が家に集まった", speech="そぼのそうしきのよくじつ、しんせきが家にあつまった", bg=WA,
         layers=[P("shinseki.png", 540, 1000, 980, anim="breathe")], shot="bust"),
    dict(who=AUNT, cap="red", text="家と預金は\n全部うちがもらうわ", speech="家とよきんは全部うちがもらうわ", fx="burstRed",
         layers=[L("ob_doya.png", 540, 1000, 760, anim="wobble")], marks=[{"type": "anger", "x": 760, "y": 640, "size": 150}],
         se="don-1.mp3", shot="bust", intonation=1.3),
    dict(who=AUNT, cap="red", text="そんな格好の子に\n渡せるわけない", speech="そんなかっこうの子に、わたせるわけない", bg=WA,
         layers=[L("ob_doya.png", 300, 1000, 560, anim="laugh"), L("jr_cry.png", 800, 1070, 480, anim="shake")],
         marks=[{"type": "gloomLines", "x": 800, "y": 760, "size": 300}], se="stupid3.mp3", shot="panR"),
    dict(who=HERO, cap="navy", text="この服のせいで\nずっと笑われてきた", speech="この服のせいで、ずっとわらわれてきた", fx="gloom",
         layers=[L("jr_cry.png", 540, 1040, 760, anim="breathe")], shot="bust", intonation=0.8),
    dict(who=HERO, cap="green", text="でも祖母だけは\n「かわいいね」って", speech="でもそぼだけは、かわいいねって", fx="sparkle",
         layers=[L("ba_smile.png", 300, 980, 560, anim="nod"), L("jr_peace.png", 790, 1040, 560, anim="hop")],
         marks=[{"type": "heart", "x": 540, "y": 640, "size": 130}], se="kira2.mp3", shot="bust"),
    dict(who=HERO, cap="green", text="毎週日曜は祖母と\nぬか床を混ぜた", speech="まいしゅう日曜、そぼとぬかどこをまぜた", bg=KI,
         layers=[L("ba_smile.png", 290, 900, 520, anim="nod"), L("jr_stand.png", 780, 960, 520, anim="bob"), P("nk_taru.png", 540, 1330, 520, outline=False)],
         shot="bust"),
    dict(who=BABA, cap="orange", text="ぬか床はね 毎日\n混ぜないと死ぬのよ", speech="ぬかどこはね、毎日まぜないとしぬのよ", bg=KI,
         layers=[L("ba_laugh.png", 540, 980, 760, anim="nod")], shot="face", speed=1.05),
    dict(who=AUNT, cap="red", text="あんたには\nこれで十分よ", speech="あんたには、これでじゅうぶんよ", fx="burstRed",
         layers=[L("ob_doya.png", 320, 960, 560, anim="laugh"), P("nk_taru.png", 780, 1220, 520, outline=False, enter="drop")],
         se="papa1.mp3", shot="bust"),
    dict(who=HERO, cap="navy", text="渡されたのは\n古いぬか床の樽だけ", speech="わたされたのは、ふるいぬかどこのたるだけ", fx="gloom",
         layers=[L("jr_cry.png", 540, 900, 620, anim="breathe"), P("nk_taru.png", 540, 1400, 520, outline=False)], shot="bust"),
    dict(who=HERO, cap="pink", text="おばあちゃん…", fx="gloom",
         layers=[L("jr_cry.png", 540, 1020, 860, anim="breathe")], marks=[{"type": "sweat", "x": 760, "y": 700, "size": 110}], shot="face", intonation=0.7),
    # 山 1：スカッと
    dict(who=HERO, cap="navy", text="ひと月後\n伯母から電話が来た", speech="ひとつきご、おばから電話がきた", fx="shuchu",
         layers=[L("ob_tel_angry.png", 540, 1000, 700, anim="rage")], se="surprise1.mp3", shot="bust"),
    dict(who=AUNT, cap="red", text="ちょっと！\nぬか床を返して！", speech="ちょっと！ぬかどこをかえして！", fx="burstRed",
         layers=[L("ob_tel_angry.png", 540, 1000, 800, anim="rage")], marks=[{"type": "anger", "x": 780, "y": 640, "size": 170}],
         se="don-1.mp3", shot="face", intonation=1.5),
    dict(who=HERO, cap="navy", text="老舗の料亭が\nぬか床を探してた", speech="しにせのりょうていが、ぬかどこを探してた", bg=WA,
         layers=[P("nk_ryotei.png", 540, 960, 900, enter="drop")], se="papa1.mp3", shot="bust"),
    dict(who=HERO, cap="orange", text="百年続くぬか床に\n謝礼三百万円", speech="ひゃくねん続くぬかどこに、しゃれいさんびゃくまんえん", fx="burstYellow",
         layers=[P("nk_taru.png", 540, 1120, 760, outline=False, anim="stretch")], marks=[{"type": "exclaim", "x": 860, "y": 760, "size": 160}],
         se="chan-chan1.mp3", shot="face"),
    dict(who=AUNT, cap="red", text="あれはうちの物よ！\n今すぐ持ってきて！", speech="あれはうちのものよ！今すぐもってきて！", fx="burstRed",
         layers=[L("ob_tel_angry.png", 540, 1000, 800, anim="rage")], se="shock2.mp3", shot="face", intonation=1.5),
    dict(who=HERO, cap="pink", text="取り分ゼロって\n言ったよね？", speech="とりぶんゼロって、言ったよね？", fx="shuchu",
         layers=[L("jr_peace.png", 540, 1040, 780, anim="wobble")], marks=[{"type": "sparkle", "x": 820, "y": 640, "size": 140}],
         se="tsukkomi-1.mp3", shot="bust", intonation=1.2),
    dict(who=AUNT, cap="blue", text="うっ…", fx="spiralBlue",
         layers=[L("ob_tel_cry.png", 540, 1000, 800, anim="tremble")], marks=[{"type": "sweat", "x": 760, "y": 660, "size": 130}],
         se="shock1.mp3", shot="face"),
    dict(who=HERO, cap="navy", text="ぬか床は毎日\n混ぜないと死ぬ", speech="ぬかどこは毎日、まぜないとしぬ", bg=KI,
         layers=[L("jr_stand.png", 540, 980, 620, anim="bob"), P("nk_taru.png", 540, 1380, 520, outline=False)], shot="bust"),
    dict(who=HERO, cap="navy", text="私は一日も\n休まず混ぜてきた", speech="わたしはいちにちも、やすまずまぜてきた", bg=KI,
         layers=[L("jr_stand.png", 540, 960, 600, anim="hop"), P("nk_taru.png", 540, 1380, 520, outline=False)], shot="bust"),
    # 山 2：感動
    dict(who=HERO, cap="navy", text="その夜、樽の底で\n指に何かが当たった", speech="その夜、たるのそこで、ゆびになにかがあたった", fx="shuchu",
         layers=[P("nk_taru.png", 540, 1060, 820, outline=False)], marks=[{"type": "question", "x": 840, "y": 700, "size": 170}],
         se="surprise1.mp3", shot="face"),
    dict(who=HERO, cap="navy", text="ビニールに包まれた\n封筒だった", speech="ビニールにつつまれた、ふうとうだった", fx="sparkle",
         layers=[P("nk_futo.png", 540, 1000, 820, enter="rise")], se="kira2.mp3", shot="bust"),
    dict(who=HERO, cap="navy", text="私の名前の通帳と\n祖母の手紙", speech="わたしの名前の通帳と、そぼの手紙", bg=KI,
         layers=[P("nk_tsucho.png", 540, 900, 900, enter="drop")], se="papa1.mp3", shot="bust"),
    dict(who=BABA, cap="green", text="毎日混ぜる子しか\n見つけられないよ", speech="まいにちまぜる子しか、みつけられないよ", fx="sparkle",
         layers=[P("nk_tegami.png", 540, 1000, 760, anim="float")], shot="bust", speed=1.0),
    dict(who=BABA, cap="green", text="日曜に来るたび\n千円ずつ貯めたよ", speech="日曜にくるたび、千円ずつためたよ", fx="sparkle",
         layers=[L("ba_smile.png", 540, 980, 760, anim="nod")], shot="face", speed=1.0),
    dict(who=HERO, cap="orange", text="12年で624回\n62万4千円", speech="じゅうにねんで、ろっぴゃくにじゅうよんかい。ろくじゅうにまんよんせんえん", fx="burstYellow",
         layers=[P("nk_tsucho.png", 540, 1000, 900, anim="stretch")], se="chan-chan1.mp3", shot="face"),
    dict(who=BABA, cap="green", text="その服\nよく似合ってるよ", speech="その服、よくにあってるよ", fx="sparkle",
         layers=[L("ba_cry.png", 300, 980, 560, anim="nod"), L("jr_cry.png", 790, 1050, 560, anim="breathe")],
         marks=[{"type": "heart", "x": 540, "y": 640, "size": 140}], se="heart2.mp3", shot="bust", speed=0.95, intonation=1.2),
    dict(who=HERO, cap="pink", text="ゼロなんかじゃ\nなかったよ", speech="ゼロなんかじゃ、なかったよ", fx="sparkle",
         layers=[L("jr_jump.png", 540, 1000, 860, anim="jump")], marks=[{"type": "sparkle", "x": 860, "y": 640, "size": 160}],
         se="kira2.mp3", shot="face", intonation=1.3),
    dict(who=HERO, cap="navy", text="ぬか床は 売らない\n今日も混ぜてる", speech="ぬかどこは、うらない。きょうもまぜてる", bg=KI,
         layers=[L("ba_smile.png", 260, 880, 380, anim="float", outline=True), L("jr_peace.png", 720, 980, 600, anim="hop"), P("nk_taru.png", 720, 1400, 480, outline=False)],
         shot="bust", intonation=1.1),
]


def main():
    props()
    slides = []
    for c in CUTS:
        s = {"type": "story", "cap": c["cap"], "text": c["text"], "speech": c.get("speech", c["text"].replace("\n", "")),
             "seconds": 1.4, "speaker": c["who"], "layers": [], "shot": c.get("shot", "bust")}
        for l in c["layers"]:
            l = dict(l)
            l["enter"] = "none" if l.get("enter") in (None, "pop", "rise") else l["enter"]
            l["srcW"] = Image.open(S / l["src"]).size[0]
            # 人物を大きく（参考：画面の下半分いっぱいに全身）。y は上端
            if l.get("char"):
                l["w"] = min(1040, round(l["w"] * 1.4))
                l["y"] = max(640, l["y"] - 300)
            elif l["src"] != "shinseki.png":
                l["y"] = max(700, l["y"] - 120)
            s["layers"].append(l)
        if "bg" in c:
            s["bg"] = c["bg"]
            s["bgBlur"] = True
        if "fx" in c:
            s["fx"] = c["fx"]
        for k in ("marks", "intonation", "speed", "pitch"):
            if k in c:
                s[k] = c[k]
        if c["who"] == AUNT:  # AivisSpeech は自然な速さが 1.0 前後
            s["speed"] = 1.12
            s["intonation"] = min(1.3, c.get("intonation", 1.1))
        if c["who"] == BABA:
            s["speed"] = 0.98
            s["pitchShift"] = -2
            s.pop("intonation", None)
        if "se" in c:
            s["se"] = {"file": c["se"], "at": 0.0, "volume": 0.6}
        slides.append(s)
    ep = {
        "id": ID, "style": "chokotto", "fps": 30, "head": "one", "camera": "jiwatto", "seriesLabel": "スカッと感動",
        "capStyle": "outline",
        "title": "祖母の遺産「あんたの取り分はゼロ」と笑った伯母→1か月後、古いぬか床の樽を返せと電話してきた理由",
        "storyTitle": ["ちょこっと日和", "ぬか床の遺産"],
        "voice": {"speaker": HERO, "speed": 1.33, "name": "春日部つむぎ"},
        "voiceNames": [], "voiceCredit": "AivisSpeech（morioki・みちのくあいり）",
        "bgm": {"file": "parade.mp3", "title": "Parade", "credit": "しゃろう", "opentracks": 9638, "page": "https://opentracks.com/bgm/detail/9638"},
        "bgmVolume": 0.18, "seCredit": "効果音ラボ", "illustrations": {"story": {"credit": "いらすとや"}},
        "cast": {"protagonist": "jr", "type": "auto", "others": ["ob_doya"], "firstFrame": "two", "thumbAt": 0.5, "generated": []},
        "thumb": {"style": "vs", "quote": "あんたの取り分？\nゼロよ", "other": "ob_doya.png", "hero": "jr_cry.png", "prop": "nk_taru.png",
                  "hook": "1か月後、伯母から電話が…", "label": "祖母の遺産", "bg": "red"},
        "description": "祖母の葬式の翌日。「そんな格好の子に渡せるわけない」と、伯母は家も預金も持っていった。私に残されたのは、古いぬか床の樽だけ。\n\n※このお話はオリジナルのフィクションです。",
        "hashtags": ["ちょこっと日和", "スカッと", "感動", "2ch", "遺産", "おばあちゃん", "Shorts"],
        "slides": slides,
    }
    (ROOT / "src" / "episodes" / f"{ID}.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(slides), "cuts")


if __name__ == "__main__":
    main()
