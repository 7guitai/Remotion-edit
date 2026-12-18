"""「色鉛筆のソウタくん」（iroenpitsu-chokotto-short）— 台本：Zenbook の Gemini Neon 執筆・Helium 採点 7.0（2026-12-19）。
元の台本の主人公ヒナ（女の子）を、絵のかぶりを避けるため男の子ソウタに。班長レイナは「敬語のエマちゃん」のリナと同じ絵（同じ学校のいじわるな子）。
  .venv/bin/python scripts/props/make_iroenpitsu_episode.py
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
ID = "iroenpitsu-chokotto-short"


def props():
    # 工作のお城（台＋旗）
    sh = Image.open(S / "ir_shiro.png").convert("RGBA"); sh.thumbnail((760, 700))
    im = Image.new("RGBA", (900, 900), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([40, 700, 860, 820], fill=(190, 150, 100, 255), outline=(120, 85, 50, 255), width=6)
    im.paste(sh, ((900 - sh.width) // 2, 700 - sh.height + 20), sh)
    im.save(S / "ir_castle.png")
    im2 = im.copy(); d = ImageDraw.Draw(im2)
    d.line([(450, 80), (450, 260)], fill=(80, 60, 40, 255), width=8)
    d.polygon([(456, 80), (600, 120), (456, 160)], fill=(230, 30, 30, 255))
    im2.save(S / "ir_castle_flag.png")
    # 名札（表：レイナ大／裏：ソウタ小）
    t = Image.new("RGBA", (900, 460), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rounded_rectangle([10, 10, 890, 450], 24, fill="white", outline=(60, 60, 60, 255), width=8)
    d.text((450, 90), "作品名  夢のお城", font=F(GOTH, 54), fill=(80, 80, 80, 255), anchor="mm")
    d.text((450, 280), "レイナ", font=F(GOTH, 200), fill=(30, 30, 30, 255), anchor="mm")
    d.text((840, 420), "そうた", font=F(GOTH, 22), fill=(120, 120, 120, 255), anchor="rm")
    t.save(S / "ir_nafuda.png")
    # 丸投げメモ
    m = Image.new("RGBA", (700, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    d.rectangle([10, 10, 690, 550], fill=(255, 250, 210, 255), outline=(150, 130, 60, 255), width=6)
    for i, s in enumerate(["材料ぜんぶ", "買っといて！", "作るのも", "全部よろしく！"]):
        d.text((50, 50 + i * 110), s, font=F(FUDE, 76), fill=(30, 30, 30, 255))
    d.text((650, 510), "レイナ", font=F(FUDE, 60), fill=(216, 37, 28, 255), anchor="rm")
    m.save(S / "ir_memo.png")
    # レシートの束
    r = Image.new("RGBA", (900, 760), (0, 0, 0, 0))
    for k, (shop, yen) in enumerate([("文房具のまるや", "1,280"), ("画材のアトリエ", "2,340"), ("百円ショップ", "880")]):
        rc = Image.new("RGBA", (380, 600), (255, 255, 255, 255))
        dr = ImageDraw.Draw(rc)
        dr.rectangle([0, 0, 379, 599], outline=(170, 170, 170, 255), width=4)
        dr.text((190, 60), shop, font=F(GOTH, 36), fill=(40, 40, 40, 255), anchor="mm")
        for y in range(130, 420, 50):
            dr.line([30, y, 350, y], fill=(200, 200, 200, 255), width=3)
        dr.text((350, 500), yen + "円", font=F(GOTH, 64), fill=(216, 37, 28, 255), anchor="rm")
        rc = rc.rotate((k - 1) * 9, expand=True, resample=Image.BICUBIC)
        r.paste(rc, (40 + k * 230, 60 + abs(k - 1) * 30), rc)
    r.save(S / "ir_receipt.png")
    # タブレットの作業写真
    tb = Image.new("RGBA", (1000, 720), (0, 0, 0, 0))
    d = ImageDraw.Draw(tb)
    d.rounded_rectangle([10, 10, 990, 710], 50, fill=(30, 30, 30, 255))
    d.rectangle([60, 60, 940, 660], fill=(235, 240, 245, 255))
    so = Image.open(S / "rn2_smile.png").convert("RGBA")
    c = Image.open(S / "ir_castle.png").convert("RGBA")
    for k in range(3):
        cell = Image.new("RGBA", (270, 380), (255, 255, 255, 255))
        a = so.copy(); a.thumbnail((200, 200)); cell.paste(a, (20, 170), a)
        b = c.copy(); b.thumbnail((150, 150)); cell.paste(b, (115, 200), b)
        dc = ImageDraw.Draw(cell)
        dc.text((135, 40), f"11/{10 + k * 3}", font=F(GOTH, 44), fill=(216, 37, 28, 255), anchor="mm")
        tb.paste(cell, (90 + k * 285, 160), cell)
    d.text((500, 110), "作業の記録", font=F(GOTH, 56), fill=(40, 40, 40, 255), anchor="mm")
    tb.save(S / "ir_tablet.png")
    # 金賞の垂れ幕
    k = Image.new("RGBA", (1000, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    d.rectangle([10, 10, 990, 410], fill=(200, 30, 40, 255), outline=(255, 210, 60, 255), width=14)
    d.text((500, 140), "作品展", font=F(GOTH, 100), fill="white", anchor="mm")
    d.text((500, 300), "金賞", font=F(GOTH, 170), fill=(255, 220, 60, 255), anchor="mm")
    k.save(S / "ir_kinsho.png")
    # 直った名札
    t = Image.new("RGBA", (900, 460), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rounded_rectangle([10, 10, 890, 450], 24, fill="white", outline=(200, 160, 30, 255), width=12)
    d.text((450, 90), "金賞  夢のお城", font=F(GOTH, 60), fill=(200, 140, 0, 255), anchor="mm")
    d.text((450, 270), "3班 みんなの作品", font=F(GOTH, 96), fill=(30, 30, 30, 255), anchor="mm")
    t.save(S / "ir_nafuda2.png")


props()
SOTA, REINA, SEN = "sota", "reina", "sen"
CAST = {
    SOTA: {"spk": ZUNDA["normal"], "cap": "green"},
    REINA: {"spk": METAN["tsun"], "cap": "red"},
    SEN: {"spk": METAN["sexy"], "cap": "orange", "speed": 1.35},
}
ROOM, GYM = "bg_school_room.jpg", "bg_taiikukan.jpg"
CUTS = [
    dict(who=REINA, m="angry", text="材料も作業も\n全部あんた担当ね", sp="材料も作業も、全部あんた担当ね！", L=[B("rn_angry.png", "l"), B("rn2_smile.png", "r")], bg=ROOM, fx="burstRed"),
    dict(who=SOTA, m="happy", text="やったー！\n全部まかされた", sp="やったー！全部まかされた！", L=[B("rn2_laugh.png", "l"), P("ir_iroenpitsu.png", 1000, 440, x=800)]),
    dict(who=REINA, m="shock", text="は？普通そこで\n泣くとこでしょ！", sp="はぁ？ふつうそこで、泣くとこでしょ！", L=[B("rn_surprise.png")]),
    dict(who=SOTA, m="calm", bg=ROOM, text="班でお城を作る\n図工の課題なんだ", sp="班でお城を作る、図工の課題なんだ", L=[P("ir_castle.png", 820, 860)]),
    dict(who=REINA, m="smug", text="これ買っといて\nお金はあとでね", sp="これ買っといて。お金はあとでね", L=[B("rn_laugh.png", "l"), P("ir_memo.png", 1000, 440, x=800)]),
    dict(who=REINA, m="angry", text="失敗したら全部\nあんたのせいよ！", sp="失敗したら全部、あんたのせいよ！", L=[B("rn_angry.png")], se="stupid3.mp3"),
    dict(who=SOTA, m="happy", text="責任重大だね！\n腕が鳴るなあ", sp="責任重大だね！腕がなるなあ", L=[B("rn2_laugh.png")], se="tsukkomi-1.mp3"),
    dict(who=REINA, m="shock", text="なんで毎回\n嬉しそうなのよ…", sp="なんで毎回、うれしそうなのよ…", L=[B("rn_shock.png")]),
    dict(who=SOTA, m="reveal", text="仕上げの放課後\n名札を書く日", sp="仕上げの放課後、名札を書く日", L=[P("ir_castle.png", 820, 860)], bg=ROOM, flash=False),
    dict(who=REINA, m="smug", text="主役は私だから\n大きく書くわよ", sp="主役はわたしだから、大きく書くわよ", L=[B("rn_laugh.png", "l"), P("ir_nafuda.png", 1050, 460, x=800)]),
    dict(who=REINA, m="smug", text="あんたは裏側に\n極小で書いとくね", sp="あんたは裏側に、ごくしょうで書いとくね", L=[P("ir_nafuda.png", 800, 960, anim="stretch")], marks=[{"type": "question", "x": 900, "y": 1180, "size": 140}]),
    dict(who=SOTA, m="happy", text="隠れキャラみたい\n探すの楽しそう", sp="かくれキャラみたい。さがすのたのしそう", L=[B("rn2_smile.png")]),
    dict(who=SOTA, m="reveal", text="実は買い出しの\nレシートは全部", sp="じつは買い出しの、レシートは全部", L=[P("ir_receipt.png", 800, 900)]),
    dict(who=SOTA, m="reveal", text="レイナのメモと\n一緒に保管済み", sp="レイナのメモと、いっしょに保管ずみ", L=[P("ir_memo.png", 820, 720)], flash=False),
    dict(who=SOTA, m="calm", bg=ROOM, text="毎回の作業写真も\n先生が撮ってた", sp="毎回の作業写真も、先生がとってた", L=[B("sensei_smile.png", "l"), P("ir_tablet.png", 1050, 520, x=780)]),
    dict(who=REINA, m="smug", text="旗だけ刺せば\n私のお城で完成", sp="旗だけさせば、わたしのお城で完成", L=[P("ir_castle_flag.png", 820, 860)], se="gogogogo1.mp3"),
    dict(who=SOTA, m="reveal", text="翌週の作品展\n班は金賞に決定", sp="よくしゅうの作品展。班は金賞に決定", L=[P("ir_kinsho.png", 860, 960)], bg=GYM, se="chan-chan1.mp3"),
    dict(who=REINA, m="smug", text="お城も設計も\nほぼ私一人です！", sp="お城も設計も、ほぼわたし一人です！", L=[B("rn_laugh.png")], bg=GYM, fx="burstYellow"),
    dict(who=REINA, m="smug", text="金賞の主役は\nこの私なのよね", sp="金賞の主役は、このわたしなのよね", L=[B("rn_laugh.png", "l"), B("rn2_smile.png", "r")]),
    dict(who=SOTA, m="happy", text="ねえ、この屋根\nどう組んだの？", sp="ねえ、この屋根、どう組んだの？", L=[B("rn2_smile.png", "l"), P("ir_castle.png", 1000, 480, x=800)], se="tsukkomi-1.mp3"),
    dict(who=REINA, m="shock", text="えっ、それは…\n気合とセンスよ！", sp="えっ、それは…気合とセンスよ！", L=[B("rn_shock.png")]),
    dict(who=SOTA, m="reveal", text="レシートと君の\n丸投げメモだよ！", sp="レシートと君の、丸投げメモだよ！", L=[P("ir_receipt.png", 760, 640, x=330), P("ir_memo.png", 1060, 480, x=780)]),
    dict(who=REINA, m="shock", text="なっ、それは！\n私の字だけど…！", sp="なっ、それは！わたしの字だけど…！", L=[B("rn_surprise.png")], marks=[{"type": "shock", "x": 540, "y": 900, "size": 240}]),
    dict(who=SEN, m="calm", bg=GYM, text="ちょっと待ちなさい\n記録があるわ", sp="ちょっと待ちなさい。記録があるわ", L=[B("sensei_angry.png")], se="shock1.mp3"),
    dict(who=SEN, m="reveal", text="作業写真に\nあなたは一度もない", sp="作業写真に、あなたは一度もない", L=[P("ir_tablet.png", 800, 980)]),
    dict(who=SEN, m="angry", text="名札の書き換えも\nみんな見てたわよ", sp="名札の書きかえも、みんな見てたわよ", L=[B("sensei_angry.png", "l"), B("rn_cry.png", "r")], inton=1.2),
    dict(who=REINA, m="cry", text="ち、違うの！\nこれはその…！", sp="ち、ちがうの！これはその…！", L=[B("rn_cry.png")]),
    dict(who=SEN, m="happy", text="名札は班の名前に\n材料費も返すわ", sp="名札は班の名前に。材料費も返すわ", L=[P("ir_nafuda2.png", 860, 960)], se="kira2.mp3"),
    dict(who=REINA, m="gloom", text="ううっ…もう\n何も言えない…", sp="ううっ…もう、なにも言えない…", L=[B("rn_cry.png")]),
    dict(who=SOTA, m="smug", text="材料も作業も\nやり切れたよ！", sp="材料も作業も、やりきれたよ！", L=[B("rn2_laugh.png", "l"), P("ir_iroenpitsu.png", 1000, 440, x=800)], hold=0.3),
]

if __name__ == "__main__":
    build(ID, "色鉛筆のソウタくん",
          "図工の班で材料も作業も全部丸投げした班長「失敗したらあんたのせい」→作品展の金賞発表で言葉を失った理由 #shorts",
          "「材料も作業も全部あんた担当ね！」班長のレイナに丸投げされた図工のお城づくり。ソウタは「やったー！」と笑って、レシートを全部取っておいた。",
          ["ちょこっと日和", "スカッと", "スカッとする話", "学校", "小学生", "創作", "Shorts"],
          CAST, CUTS,
          {"file": "kakekko.mp3", "title": "かけっこ競争", "credit": "ハヤシユウ", "opentracks": 1272, "page": "https://opentracks.com/bgm/detail/1272"},
          {"style": "vs", "quote": "やったー！\n全部まかされた", "other": "rn2_laugh.png", "hero": "rn_angry.png", "hook": "作品展の金賞発表で…", "label": "全部丸投げした班長", "bg": "red"},
          "rn2_laugh.png", SOTA)
