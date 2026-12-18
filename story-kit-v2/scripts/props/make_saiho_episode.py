"""「裁縫のリコさん」（saiho-chokotto-short）— 台本：Zenbook の Gemini Neon 執筆・Helium 採点 7.5（2026-12-19）。
  .venv/bin/python scripts/props/make_saiho_episode.py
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
ID = "saiho-chokotto-short"


def tote(color=(220, 80, 110), w=420):
    t = Image.open(S / "sw_tote.png").convert("RGBA")
    import numpy as np
    a = np.array(t).astype(int)
    red = (a[..., 0] > 120) & (a[..., 1] < 90) & (a[..., 2] < 90)
    a[red, 0], a[red, 1], a[red, 2] = color
    t = Image.fromarray(a.astype("uint8")); t.thumbnail((w, w))
    return t


def props():
    # 手作りバッグ 10 個
    im = Image.new("RGBA", (1000, 760), (0, 0, 0, 0))
    cols = [(220, 80, 110), (70, 130, 200), (80, 170, 110), (240, 170, 60), (150, 100, 200)]
    for k in range(10):
        t = tote(cols[k % 5], 300)
        im.paste(t, (20 + (k % 5) * 190, 40 + (k // 5) * 340), t)
    im.save(S / "sw_bags.png")
    # 内側の刺しゅうタグ
    t = Image.new("RGBA", (900, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rounded_rectangle([10, 10, 890, 630], 30, fill=(250, 240, 225, 255), outline=(170, 120, 80, 255), width=8)
    d.rounded_rectangle([170, 160, 730, 480], 20, fill="white", outline=(220, 80, 110, 255), width=10)
    for x in range(190, 720, 34):
        d.line([x, 175, x + 14, 175], fill=(220, 80, 110, 255), width=5)
        d.line([x, 465, x + 14, 465], fill=(220, 80, 110, 255), width=5)
    d.text((450, 270), "リコ♡", font=F(GOTH, 120), fill=(220, 80, 110, 255), anchor="mm")
    d.text((450, 400), "園バザー用", font=F(GOTH, 64), fill=(220, 80, 110, 255), anchor="mm")
    d.text((450, 80), "バッグの内ポケットの裏", font=F(GOTH, 50), fill=(120, 90, 60, 255), anchor="mm")
    t.save(S / "sw_tag.png")
    # フリマアプリ
    ph = Image.new("RGBA", (700, 1200), (0, 0, 0, 0))
    d = ImageDraw.Draw(ph)
    d.rounded_rectangle([10, 10, 690, 1190], 70, fill=(30, 30, 30, 255))
    d.rounded_rectangle([40, 90, 660, 1140], 30, fill="white")
    d.rectangle([40, 90, 660, 200], fill=(230, 60, 60, 255))
    d.text((350, 145), "フリマ", font=F(GOTH, 60), fill="white", anchor="mm")
    for k in range(4):
        x, y = 70 + (k % 2) * 300, 240 + (k // 2) * 440
        tt = tote(cols[k], 250); ph.paste(tt, (x, y), tt)
        d.text((x + 130, y + 330), "3,800円", font=F(GOTH, 48), fill=(216, 37, 28, 255), anchor="mm")
    ph.save(S / "sw_app.png")
    # 値札
    n = Image.new("RGBA", (600, 360), (0, 0, 0, 0))
    d = ImageDraw.Draw(n)
    d.polygon([(10, 180), (110, 10), (590, 10), (590, 350), (110, 350)], fill=(255, 245, 200, 255), outline=(150, 110, 40, 255))
    d.ellipse([70, 160, 110, 200], fill=(150, 110, 40, 255))
    d.text((360, 180), "3,000円", font=F(GOTH, 110), fill=(216, 37, 28, 255), anchor="mm")
    n.save(S / "sw_nefuda.png")
    n2 = Image.new("RGBA", (600, 360), (0, 0, 0, 0))
    d = ImageDraw.Draw(n2)
    d.polygon([(10, 180), (110, 10), (590, 10), (590, 350), (110, 350)], fill=(220, 245, 220, 255), outline=(60, 130, 60, 255))
    d.ellipse([70, 160, 110, 200], fill=(60, 130, 60, 255))
    d.text((360, 180), "500円", font=F(GOTH, 130), fill=(30, 120, 40, 255), anchor="mm")
    n2.save(S / "sw_nefuda500.png")
    # 工程写真（日時入り）
    tb = Image.new("RGBA", (1000, 720), (0, 0, 0, 0))
    d = ImageDraw.Draw(tb)
    d.rounded_rectangle([10, 10, 990, 710], 50, fill=(30, 30, 30, 255))
    d.rectangle([60, 60, 940, 660], fill=(235, 240, 245, 255))
    d.text((500, 110), "制作の記録", font=F(GOTH, 56), fill=(40, 40, 40, 255), anchor="mm")
    mi = Image.open(S / "sw_mishin.png").convert("RGBA"); mi.thumbnail((220, 200))
    for k in range(3):
        cell = Image.new("RGBA", (270, 400), (255, 255, 255, 255))
        dc = ImageDraw.Draw(cell)
        dc.text((135, 40), f"10/{12 + k * 4}", font=F(GOTH, 44), fill=(216, 37, 28, 255), anchor="mm")
        if k == 0:
            cell.paste(mi, (25, 120), mi)
        else:
            tt = tote(cols[k], 200 if k == 1 else 220); cell.paste(tt, (35, 110), tt)
        tb.paste(cell, (90 + k * 285, 160), cell)
    tb.save(S / "sw_photo.png")
    # バザーの看板
    k = Image.new("RGBA", (1000, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    d.rounded_rectangle([10, 10, 990, 410], 40, fill=(255, 240, 200, 255), outline=(230, 120, 60, 255), width=14)
    d.text((500, 140), "ひまわり幼稚園", font=F(GOTH, 80), fill=(230, 120, 60, 255), anchor="mm")
    d.text((500, 300), "バザー", font=F(GOTH, 160), fill=(216, 37, 28, 255), anchor="mm")
    k.save(S / "sw_kanban.png")


props()
RIKO, MISA, EN = "riko", "misa", "en"
CAST = {
    RIKO: {"spk": ZUNDA["ama"], "cap": "pink", "speed": 1.55},
    MISA: {"spk": METAN["sexy"], "cap": "red", "speed": 1.5},
    EN: {"spk": METAN["normal"], "cap": "green", "speed": 1.45},
}
ROOM = "bg_school_room.jpg"
CUTS = [
    dict(who=MISA, m="angry", text="あんたの雑な袋\nバザーに出すな！", sp="あんたの雑な袋、バザーに出すな！", L=[B("ms_angry.png", "l"), B("rc_smile.png", "r")]),
    dict(who=RIKO, m="happy", text="わぁ厳しい審査！\nプロみたいですね", sp="わぁ、きびしい審査！プロみたいですね", L=[B("rc_laugh.png")]),
    dict(who=MISA, m="angry", text="皮肉言ってるの？\nこれだから新人は", sp="ひにく言ってるの？これだから新人は", L=[B("ms_angry.png")], se="stupid3.mp3"),
    dict(who=RIKO, m="calm", bg=ROOM, text="幼稚園のバザー\n私は裁縫が得意", sp="幼稚園のバザー。わたしは裁縫が得意", L=[B("rc_smile.png", "l"), P("sw_mishin.png", 1050, 460, x=800)]),
    dict(who=RIKO, m="gloom", text="でも役員長の\nミサが目をつけた", sp="でも役員長の、ミサが目をつけた", L=[P("sw_bags.png", 860, 980)]),
    dict(who=MISA, m="smug", text="出来が悪いから\n私が手直しするわ", sp="できが悪いから、わたしが手直しするわ", L=[B("ms_laugh.png", "l"), P("sw_bags.png", 1100, 500, x=800)]),
    dict(who=MISA, m="smug", text="タダで直してやる\n感謝しなさいね！", sp="タダで直してやる。感謝しなさいね！", L=[B("ms_laugh.png")]),
    dict(who=RIKO, m="happy", text="感謝しますね！\n可愛がってあげて", sp="感謝しますね！かわいがってあげて", L=[B("rc_laugh.png")], se="tsukkomi-1.mp3"),
    dict(who=MISA, m="smug", text="チョロいわね…\n高く売れそうだわ", sp="チョロいわね…高く売れそうだわ", L=[B("ms_tehe.png", "l"), P("sw_app.png", 1000, 360, x=800)], se="gogogogo1.mp3"),
    dict(who=MISA, m="angry", text="あんたは当日\n裏のゴミ係で十分", sp="あんたは当日、裏のゴミ係でじゅうぶん", L=[B("ms_angry.png", "l"), B("rc_smile.png", "r")]),
    dict(who=MISA, m="smug", text="華やかな売り場は\n私に任せときな！", sp="はなやかな売り場は、わたしにまかせときな！", L=[B("ms_heart.png")]),
    dict(who=RIKO, m="reveal", text="実は持ち去り後\n園長に相談済み", sp="じつは持ち去りのあと、園長に相談ずみ", L=[B("rc_smile.png", "l"), B("ks_think.png", "r")], bg=ROOM, flash=False),
    dict(who=RIKO, m="reveal", text="内側に縫い込んだ\n刺しゅうのタグと", sp="内側にぬいこんだ、ししゅうのタグと", L=[P("sw_tag.png", 800, 960)]),
    dict(who=RIKO, m="reveal", text="工程写真も提出\n当日は黙って待機", sp="工程写真も提出。当日はだまって待機", L=[P("sw_photo.png", 820, 980)], flash=False),
    dict(who=MISA, m="smug", text="園では1個3千円\n残りはネット出品", sp="園では一個さんぜんえん。残りはネット出品", L=[P("sw_nefuda.png", 800, 520, x=330), P("sw_app.png", 1000, 360, x=800)]),
    dict(who=RIKO, m="reveal", text="そして11月\n園のバザー当日", sp="そして、じゅういちがつ。園のバザー当日", L=[P("sw_kanban.png", 860, 960)], bg=ROOM),
    dict(who=MISA, m="smug", text="私の新作バッグ\n1個3千円よ！", sp="わたしの新作バッグ、一個さんぜんえんよ！", L=[B("ms_laugh.png", "l"), P("sw_nefuda.png", 1050, 420, x=800)], bg=ROOM, fx="burstYellow"),
    dict(who=RIKO, m="happy", text="わぁ素敵な売り場\n中も見せていい？", sp="わぁ、すてきな売り場。中も見せていい？", L=[B("rc_laugh.png", "l"), B("ms_surprise.png", "r")], bg=ROOM, fx="sparkle"),
    dict(who=MISA, m="angry", text="邪魔しないでよ！\nお客さんが逃げる", sp="じゃましないでよ！お客さんがにげる", L=[B("ms_angry.png")]),
    dict(who=RIKO, m="reveal", text="内ポケットの裏に\n名前がありますよ", sp="内ポケットの裏に、名前がありますよ", L=[P("sw_tag.png", 800, 960, anim="stretch")]),
    dict(who=MISA, m="shock", text="ち、違うわよ！\n勝手に名前なんて", sp="ち、ちがうわよ！勝手に名前なんて", L=[B("ms_shock.png")], marks=[{"type": "shock", "x": 540, "y": 900, "size": 240}]),
    dict(who=EN, m="calm", bg=ROOM, text="ミサさん、そこで\n手を止めなさい", sp="ミサさん、そこで、手を止めなさい", L=[B("ks_angry.png")], se="shock1.mp3"),
    dict(who=EN, m="reveal", text="制作時の写真と\nこのタグが一致ね", sp="制作時の写真と、このタグが一致ね", L=[P("sw_photo.png", 760, 640, x=330), P("sw_tag.png", 1100, 460, x=780)]),
    dict(who=EN, m="reveal", text="昨日の出品画面も\n柄が完全一致よ", sp="きのうの出品画面も、がらが完全一致よ", L=[B("ks_angry.png", "l"), P("sw_app.png", 1000, 360, x=800)], flash=False),
    dict(who=EN, m="angry", text="園の寄付品を\n転売なんてダメよ", sp="園の寄付品を、転売なんてダメよ", L=[B("ks_angry.png", "l"), B("ms_cry.png", "r")], inton=1.2),
    dict(who=MISA, m="cry", text="園長先生、待って\n魔が差したのよ！", sp="園長先生、まって！魔がさしたのよ！", L=[B("ms_cry.png")]),
    dict(who=RIKO, m="happy", text="出品は取り下げ\n500円で完売", sp="出品は取り下げ。ごひゃくえんで完売", L=[P("sw_nefuda500.png", 760, 600, x=330), P("sw_bags.png", 1080, 520, x=780)], se="chan-chan1.mp3"),
    dict(who=RIKO, m="smug", text="私の「雑な袋」\n高値で売れました？", sp="わたしの雑な袋、高値で売れました？", L=[B("rc_laugh.png")], hold=0.3),
]

if __name__ == "__main__":
    build(ID, "裁縫のリコさん",
          "バザーの手作りバッグを「雑な袋」と奪い転売を狙ったボスママ→バザー当日、園長の前で震えた理由 #shorts",
          "「あんたの雑な袋、バザーに出すな！」手作りバッグを全部持ち去ったボスママのミサさん。リコは笑顔で「可愛がってあげて」と送り出した。",
          ["ちょこっと日和", "スカッと", "スカッとする話", "ママ友", "幼稚園", "創作", "Shorts"],
          CAST, CUTS,
          {"file": "clap.mp3", "title": "CLAP!", "credit": "稿屋 隆", "opentracks": 182, "page": "https://opentracks.com/bgm/detail/182"},
          {"style": "vs", "quote": "可愛がって\nあげてね♪", "other": "rc_laugh.png", "hero": "ms_angry.png", "hook": "バザー当日…", "label": "手作りバッグを奪うボスママ", "bg": "red"},
          "rc_laugh.png", RIKO)
