"""「早起きのマヤさん」（hayaoki-chokotto-short）— 台本：Zenbook の Gemini Neon 執筆・Helium 採点 7.3（2026-12-19）。
Helium の指摘どおり 27「私も毎朝ずっと／マヤさんを見てた」、28「罰の当番を／決を採りましょう」に直した。
  .venv/bin/python scripts/props/make_hayaoki_episode.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from skatto import METAN, ZUNDA, B, P, S, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
FUDE = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
F = lambda p, s: ImageFont.truetype(p, s)
ID = "hayaoki-chokotto-short"


def box(label=True):
    im = Image.new("RGBA", (900, 720), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(60, 260), (450, 140), (840, 260), (450, 380)], fill=(222, 178, 120, 255), outline=(140, 95, 50, 255))
    d.polygon([(60, 260), (450, 380), (450, 700), (60, 580)], fill=(200, 150, 95, 255), outline=(140, 95, 50, 255))
    d.polygon([(450, 380), (840, 260), (840, 580), (450, 700)], fill=(184, 135, 82, 255), outline=(140, 95, 50, 255))
    for x in (70, 120):
        d.ellipse([x + 300, 60, x + 360, 230], fill=(120, 200, 230, 200), outline=(60, 120, 160, 255), width=4)  # ペットボトル
    if label:
        lb = Image.new("RGBA", (360, 230), (255, 255, 255, 255))
        dl = ImageDraw.Draw(lb)
        dl.rectangle([0, 0, 359, 229], outline=(40, 40, 40, 255), width=6)
        dl.text((180, 50), "お届け先", font=F(GOTH, 40), fill=(80, 80, 80, 255), anchor="mm")
        dl.text((180, 150), "ゴロウ 様", font=F(GOTH, 70), fill=(216, 37, 28, 255), anchor="mm")
        im.paste(lb, (90, 380), lb)
    return im


def props():
    box().save(S / "hy_box.png")
    # 防犯カメラの映像
    rec = Image.new("RGBA", (1000, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(rec)
    d.rounded_rectangle([10, 10, 990, 750], 30, fill=(25, 25, 30, 255), outline=(90, 90, 90, 255), width=10)
    scr = Image.new("RGBA", (920, 600), (40, 50, 70, 255))
    g = Image.open(S / "hy_gomi.png").convert("RGBA"); g.thumbnail((520, 360)); scr.paste(g, (380, 220), g)
    m = Image.open(S / "gr_laugh.png").convert("RGBA"); m.thumbnail((360, 460)); scr.paste(m, (40, 600 - m.height), m)
    b = box(False); b.thumbnail((260, 220)); scr.paste(b, (330, 360), b)
    scr = Image.blend(scr, Image.new("RGBA", scr.size, (60, 80, 110, 255)), 0.35)
    rec.paste(scr, (40, 40))
    d = ImageDraw.Draw(rec)
    d.ellipse([70, 70, 120, 120], fill=(230, 20, 20, 255))
    d.text((140, 95), "REC", font=F(GOTH, 56), fill="white", anchor="lm")
    d.text((950, 690), "AM 2:14", font=F(GOTH, 56), fill="white", anchor="rm")
    rec.save(S / "hy_rec.png")
    # 回覧板に挟まったメモ
    k = Image.open(S / "hy_kairan.png").convert("RGBA"); k.thumbnail((760, 900))
    im = Image.new("RGBA", (900, 1000), (0, 0, 0, 0)); im.paste(k, (0, 60), k)
    memo = Image.new("RGBA", (520, 300), (255, 250, 200, 255))
    dm = ImageDraw.Draw(memo)
    dm.text((260, 90), "違反の犯人は", font=F(GOTH, 64), fill=(216, 37, 28, 255), anchor="mm")
    dm.text((260, 200), "新入り", font=F(GOTH, 100), fill=(216, 37, 28, 255), anchor="mm")
    memo = memo.rotate(10, expand=True, resample=Image.BICUBIC)
    im.paste(memo, (340, 560), memo)
    im.save(S / "hy_kairan2.png")
    # 当番表
    t = Image.new("RGBA", (860, 900), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rectangle([10, 10, 850, 890], fill="white", outline=(60, 60, 60, 255), width=8)
    d.rectangle([10, 10, 850, 150], fill=(40, 110, 180, 255))
    d.text((430, 80), "ゴミ当番表", font=F(GOTH, 80), fill="white", anchor="mm")
    for i, mth in enumerate(["5月", "6月", "7月", "8月", "9月", "10月"]):
        y = 190 + i * 115
        d.text((80, y), mth, font=F(GOTH, 60), fill=(60, 60, 60, 255))
        d.text((780, y), "ゴロウ", font=F(GOTH, 60), fill=(216, 37, 28, 255), anchor="ra")
    t.save(S / "hy_toban.png")


props()
MAYA, GORO, KAI = "maya", "goro", "kai"
CAST = {
    MAYA: {"spk": METAN["normal"], "cap": "pink"},
    GORO: {"spk": ZUNDA["tsun"], "cap": "blue"},
    KAI: {"spk": ZUNDA["normal"], "cap": "green", "speed": 1.35},
}
JU, KO = "bg_jutaku.jpg", "bg_school_room.jpg"
CUTS = [
    dict(who=GORO, m="angry", text="朝のゴミ当番は\n新入りの役目だろ！", sp="朝のゴミ当番は、新入りの役目だろ！", L=[B("gr_angry.png", "l"), B("my_smile.png", "r")], bg=JU, fx="burstRed"),
    dict(who=MAYA, m="happy", text="朝の運動になって\n健康になれますね", sp="朝の運動になって、健康になれますね", L=[B("my_laugh.png")]),
    dict(who=GORO, m="angry", text="けっ、変な奴め\nサボるなよ絶対！", sp="けっ、へんなやつめ。サボるなよ、ぜったい！", L=[B("gr_angry.png")], se="stupid3.mp3"),
    dict(who=MAYA, m="calm", bg=JU, text="引っ越したばかり\n集積所は目の前", sp="引っこしたばかり。集積所は目の前", L=[P("hy_gomi.png", 900, 900)]),
    dict(who=MAYA, m="gloom", text="隣のゴロウさんが\n当番を押し付ける", sp="となりのゴロウさんが、当番をおしつける", L=[B("gr_laugh.png")]),
    dict(who=GORO, m="angry", text="おい！違反ゴミの\n段ボールがあるぞ", sp="おい！違反ゴミの、だんボールがあるぞ", L=[B("gr_angry.png", "l"), P("hy_box.png", 1000, 480, x=800)]),
    dict(who=GORO, m="angry", text="お前の管理不足だ\n全部片付けろよ！", sp="おまえの管理不足だ。全部かたづけろよ！", L=[B("gr_angry.png", "l"), B("my_sad.png", "r")], bg=JU, fx="burstRed"),
    dict(who=MAYA, m="happy", text="ご指摘感謝です\nメモしときますね", sp="ごしてき、かんしゃです。メモしときますね", L=[B("my_smile.png", "l"), P("hy_box.png", 1000, 480, x=800)], se="papa1.mp3"),
    dict(who=GORO, m="smug", text="夜中に俺が\n捨てたとも知らず", sp="夜中におれが、すてたとも知らず", L=[B("gr_laugh.png")], se="gogogogo1.mp3"),
    dict(who=MAYA, m="reveal", text="翌週の朝\n回覧板が届いた", sp="よくしゅうの朝、回覧板がとどいた", L=[P("hy_kairan2.png", 760, 760)], flash=False, se="papa1.mp3"),
    dict(who=GORO, m="smug", text="違反の犯人は\nお前と書いといた", sp="違反の犯人は、おまえと書いといた", L=[B("gr_laugh.png")]),
    dict(who=GORO, m="angry", text="次の町内総会で\n追い出してやる！", sp="次の町内総会で、追い出してやる！", L=[B("gr_angry.png")]),
    dict(who=MAYA, m="happy", text="総会楽しみですね\n私も資料作ります", sp="総会たのしみですね。わたしも資料つくります", L=[B("my_laugh.png")], se="tsukkomi-1.mp3"),
    dict(who=MAYA, m="reveal", text="実は違反の箱に\n宛名の伝票が", sp="じつは違反の箱に、あてなの伝票が", L=[P("hy_box.png", 760, 900, anim="stretch")]),
    dict(who=MAYA, m="reveal", text="玄関の防犯カメラ\n集積所も映る", sp="玄関の防犯カメラ。集積所もうつる", L=[P("hy_rec.png", 820, 980)], flash=False),
    dict(who=MAYA, m="calm", bg=JU, text="映像も写真も\n会長に提出済み", sp="映像も写真も、会長に提出ずみ", L=[B("my_smile.png", "l"), B("kc_think.png", "r")]),
    dict(who=GORO, m="smug", text="よーし今度こそ\n新入りを追い出す", sp="よーし、今度こそ、新入りを追い出す", L=[B("gr_laugh.png")]),
    dict(who=MAYA, m="reveal", text="そして4月\n町内総会の日", sp="そして、しがつ。町内総会の日", L=[P("hy_kominkan.png", 800, 800)], bg=JU),
    dict(who=GORO, m="angry", text="ゴミ違反の犯人は\nこの新入りだ！", sp="ゴミ違反の犯人は、この新入りだ！", L=[B("gr_angry.png", "l"), B("my_smile.png", "r")], bg=KO, fx="burstRed"),
    dict(who=GORO, m="smug", text="みんな賛成だろ？\nペナルティ決定！", sp="みんな賛成だろ？ペナルティ決定！", L=[B("gr_laugh.png")]),
    dict(who=MAYA, m="happy", text="すみません、では\n記録をどうぞ！", sp="すみません、では、記録をどうぞ！", L=[B("my_smile.png")], se="papa1.mp3"),
    dict(who=MAYA, m="reveal", text="違反箱の伝票に\nお名前ここですね", sp="違反箱の伝票に、お名前ここですね", L=[P("hy_box.png", 760, 900)]),
    dict(who=MAYA, m="reveal", text="深夜に置く姿も\nカメラに映ってます", sp="深夜に置くすがたも、カメラにうつってます", L=[P("hy_rec.png", 820, 980)], flash=False),
    dict(who=GORO, m="shock", text="なっ…それは！\n誰かの嫌がらせだ", sp="なっ…それは！だれかのいやがらせだ", L=[B("gr_shock.png")], marks=[{"type": "shock", "x": 540, "y": 900, "size": 240}]),
    dict(who=MAYA, m="smug", text="同じお名前の方が\n置いたのかな？", sp="同じお名前のかたが、置いたのかな？", L=[B("my_smile.png")], se="tsukkomi-1.mp3"),
    dict(who=KAI, m="calm", bg=KO, text="そこまでになさい\nもう確認済みだよ", sp="そこまでになさい。もう確認ずみだよ", L=[B("kc_think.png")], se="shock1.mp3"),
    dict(who=KAI, m="calm", bg=JU, text="私も毎朝ずっと\nマヤさんを見てた", sp="わたしも毎朝ずっと、マヤさんを見てた", L=[B("kc_idea.png", "l"), B("my_laugh.png", "r")]),
    dict(who=KAI, m="reveal", text="罰の当番を\n決を採りましょう", sp="ばつの当番を、決をとりましょう", L=[B("kc_surprise.png")], flash=False),
    dict(who=GORO, m="cry", text="す、すみません！\n俺がやりました", sp="す、すみません！おれがやりました", L=[P("hy_dogeza.png", 900, 900, anim="shake")], se="shock2.mp3"),
    dict(who=KAI, m="reveal", text="総会の決議です\n半年間の当番を", sp="総会の決議です。はんとしかんの当番を", L=[P("hy_toban.png", 800, 760)]),
    dict(who=GORO, m="gloom", text="半年間も毎日…\n腰が砕けそうだ…", sp="はんとしかんも毎日…腰がくだけそうだ…", L=[B("gr_cry.png")]),
    dict(who=MAYA, m="smug", text="新入りの役目\nお返ししますね！", sp="新入りの役目、お返ししますね！", L=[B("my_laugh.png")], bg=JU, fx="sparkle", hold=0.3),
]

if __name__ == "__main__":
    build(ID, "早起きのマヤさん",
          "ゴミ当番を新入りに押し付け、違反までなすりつけた隣人→町内総会で土下座することになった理由 #shorts",
          "「朝のゴミ当番は新入りの役目だろ！」引っ越したばかりの私に当番を押し付け、違反ゴミまでなすりつける隣のゴロウさん。私は笑顔でメモを取り続けた。",
          ["ちょこっと日和", "スカッと", "スカッとする話", "ご近所", "町内会", "創作", "Shorts"],
          CAST, CUTS,
          {"file": "harikiri.mp3", "title": "はりきっちゃう時のテーマ", "credit": "こおろぎ", "opentracks": 465, "page": "https://opentracks.com/bgm/detail/465"},
          {"style": "vs", "quote": "健康に\nなれますね♪", "other": "my_laugh.png", "hero": "gr_angry.png", "hook": "町内総会で…", "label": "ゴミ当番を押し付ける隣人", "bg": "red"},
          "my_laugh.png", MAYA)
