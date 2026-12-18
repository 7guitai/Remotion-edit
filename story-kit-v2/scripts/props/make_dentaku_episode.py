"""「電卓のミオさん」（dentaku-chokotto-short）— 台本：Zenbook の Gemini Neon 執筆・Helium 採点 7.5（2026-12-19）。
いらすとやに高校生の表情シリーズがないので、舞台を大学の学園祭に、担任を教授にした。
  .venv/bin/python scripts/props/make_dentaku_episode.py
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
ID = "dentaku-chokotto-short"


def slip(title, body, amount, sign="タイガ"):
    t = Image.new("RGBA", (900, 600), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rectangle([10, 10, 890, 590], fill=(255, 252, 240, 255), outline=(90, 90, 90, 255), width=8)
    d.text((450, 80), title, font=F(GOTH, 70), fill=(30, 30, 30, 255), anchor="mm")
    d.text((60, 190), body, font=F(GOTH, 52), fill=(70, 70, 70, 255))
    d.text((840, 330), amount, font=F(GOTH, 110), fill=(216, 37, 28, 255), anchor="rm")
    d.text((60, 470), "受け取り", font=F(GOTH, 48), fill=(70, 70, 70, 255))
    d.text((300, 450), sign, font=F(FUDE, 96), fill=(20, 40, 140, 255))
    return t


def props():
    # 茶封筒（受領サイン）
    f = Image.open(S / "dt_futo.png").convert("RGBA").rotate(-25, expand=True, resample=Image.BICUBIC); f.thumbnail((820, 1000))
    im = Image.new("RGBA", (900, 1000), (0, 0, 0, 0)); im.paste(f, ((900 - f.width) // 2, 0), f)
    d = ImageDraw.Draw(im)
    d.rectangle([180, 380, 720, 700], fill=(255, 250, 235, 255), outline=(120, 90, 50, 255), width=6)
    d.text((450, 450), "買い出し元手", font=F(GOTH, 56), fill=(30, 30, 30, 255), anchor="mm")
    d.text((450, 560), "10,000円", font=F(GOTH, 90), fill=(216, 37, 28, 255), anchor="mm")
    d.text((450, 660), "受領 タイガ", font=F(FUDE, 56), fill=(20, 40, 140, 255), anchor="mm")
    im.save(S / "dt_futo2.png")
    slip("両替票", "売上金庫から 両替", "5,000円").save(S / "dt_ryogae.png")
    # 黒板（不足の内訳）
    b = Image.new("RGBA", (1000, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    d.rectangle([10, 10, 990, 630], fill=(40, 90, 60, 255), outline=(150, 110, 60, 255), width=20)
    d.text((80, 90), "元手 未精算", font=F(GOTH, 76), fill="white")
    d.text((920, 90), "1万円", font=F(GOTH, 76), fill=(255, 230, 90, 255), anchor="ra")
    d.text((80, 250), "売上 不足", font=F(GOTH, 76), fill="white")
    d.text((920, 250), "5千円", font=F(GOTH, 76), fill=(255, 230, 90, 255), anchor="ra")
    d.line([80, 400, 920, 400], fill="white", width=6)
    d.text((80, 450), "合計", font=F(GOTH, 76), fill="white")
    d.text((920, 450), "1万5千円", font=F(GOTH, 86), fill=(255, 120, 120, 255), anchor="ra")
    b.save(S / "dt_kokuban.png")
    # 価格照合表
    t = Image.new("RGBA", (900, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rectangle([10, 10, 890, 750], fill="white", outline=(60, 60, 60, 255), width=8)
    d.rectangle([10, 10, 890, 140], fill=(40, 110, 180, 255))
    d.text((450, 75), "お金の照合", font=F(GOTH, 76), fill="white", anchor="mm")
    rows = [("実際の買い出し", "3,000円"), ("元手の使い込み", "7,000円"), ("売上の抜き取り", "5,000円")]
    for i, (a, v) in enumerate(rows):
        y = 190 + i * 130
        d.text((60, y), a, font=F(GOTH, 58), fill=(40, 40, 40, 255))
        d.text((840, y), v, font=F(GOTH, 58), fill=(40, 40, 40, 255), anchor="ra")
    d.line([60, 590, 840, 590], fill=(60, 60, 60, 255), width=5)
    d.text((60, 625), "不足", font=F(GOTH, 70), fill=(216, 37, 28, 255))
    d.text((840, 620), "12,000円", font=F(GOTH, 80), fill=(216, 37, 28, 255), anchor="ra")
    t.save(S / "dt_shogo.png")
    # 巡回メモ
    m = Image.new("RGBA", (760, 600), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    d.rectangle([10, 10, 750, 590], fill=(255, 250, 210, 255), outline=(150, 130, 60, 255), width=6)
    for i, s in enumerate(["巡回記録 13:42", "タイガさん", "別の売店で", "5千円札を使用"]):
        d.text((50, 50 + i * 125), s, font=F(FUDE, 74), fill=(30, 30, 30, 255))
    m.save(S / "dt_junkai.png")
    # 学園祭の看板
    k = Image.new("RGBA", (1000, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(k)
    d.rounded_rectangle([10, 10, 990, 410], 40, fill=(255, 230, 120, 255), outline=(230, 90, 40, 255), width=14)
    d.text((500, 130), "学園祭", font=F(GOTH, 100), fill=(230, 90, 40, 255), anchor="mm")
    d.text((500, 295), "やきそば屋", font=F(GOTH, 130), fill=(216, 37, 28, 255), anchor="mm")
    k.save(S / "dt_kanban.png")


props()
MIO, TAIGA, PROF = "mio", "taiga", "prof"
CAST = {
    MIO: {"spk": METAN["normal"], "cap": "pink"},
    TAIGA: {"spk": ZUNDA["tsun"], "cap": "blue"},
    PROF: {"spk": ZUNDA["normal"], "cap": "green", "speed": 1.35},
}
ROOM = "bg_school_room.jpg"
CUTS = [
    dict(who=TAIGA, m="angry", text="1円でもズレたら\nお前の責任だぞ！", sp="いちえんでもズレたら、おまえの責任だぞ！", L=[B("tg_angry.png", "l"), B("mo_smile.png", "r")], bg=ROOM, fx="burstRed"),
    dict(who=MIO, m="happy", text="了解です！\n1円単位で記録ね", sp="りょうかいです！いちえんたんいで記録ね", L=[B("mo_laugh.png", "l"), P("dt_dentaku.png", 1000, 360, x=800)], se="papa1.mp3"),
    dict(who=TAIGA, m="shock", text="ちっ、真面目かよ\n融通きかせろよ", sp="ちっ、まじめかよ。ゆうずうきかせろよ", L=[B("tg_angry.png")]),
    dict(who=MIO, m="calm", bg=ROOM, text="学園祭の模擬店\n私は会計係", sp="学園祭の模擬店。わたしは会計係", L=[P("dt_kanban.png", 800, 900), P("dt_yakisoba.png", 1250, 460)]),
    dict(who=MIO, m="gloom", text="委員長のタイガは\nお金にルーズ", sp="委員長のタイガは、お金にルーズ", L=[B("tg_laugh.png", "l"), P("dt_kinko.png", 1150, 440, x=800)]),
    dict(who=TAIGA, m="smug", text="買い出し1万円\nレシートは捨てた", sp="買い出しいちまんえん。レシートは捨てた", L=[B("tg_laugh.png")], se="stupid3.mp3"),
    dict(who=TAIGA, m="angry", text="細かいこと言うな\n俺を疑うのか！", sp="こまかいこと言うな。おれをうたがうのか！", L=[B("tg_angry.png")]),
    dict(who=MIO, m="happy", text="信用してるから\n封筒に残しますね", sp="信用してるから、封筒に残しますね", L=[B("mo_smile.png", "l"), P("dt_futo2.png", 960, 460, x=800)], se="tsukkomi-1.mp3"),
    dict(who=TAIGA, m="smug", text="俺が委員長だ\n逆らえるわけない", sp="おれが委員長だ。さからえるわけない", L=[B("tg_laugh.png")]),
    dict(who=MIO, m="reveal", text="さらに当日\n昼のピーク時", sp="さらに当日、昼のピーク時", L=[P("dt_yakisoba.png", 820, 760)], flash=False),
    dict(who=TAIGA, m="angry", text="両替だ！\n5千円もらうぞ！", sp="両替だ！ごせんえんもらうぞ！", L=[B("tg_angry.png", "l"), P("dt_kinko.png", 1150, 440, x=800)], se="gogogogo1.mp3"),
    dict(who=MIO, m="happy", text="両替の時刻と\nサインも完璧です", sp="両替の、じかんと、サインも完璧です", L=[B("mo_laugh.png", "l"), P("dt_ryogae.png", 1050, 460, x=800)]),
    dict(who=MIO, m="reveal", text="実は買い出しから\n教授に相談済み", sp="じつは買い出しから、教授に相談ずみ", L=[B("mo_smile.png", "l"), B("ky_smile.png", "r")], bg=ROOM, flash=False),
    dict(who=MIO, m="reveal", text="1万円を渡した\nサイン入り封筒", sp="いちまんえんを渡した、サイン入り封筒", L=[P("dt_futo2.png", 760, 860)]),
    dict(who=TAIGA, m="smug", text="へへっ、使い込み\n全部こいつのせい", sp="へへっ、使いこみ、全部こいつのせい", L=[B("tg_laugh.png")]),
    dict(who=MIO, m="reveal", text="そして10月\n後夜祭前の精算会", sp="そして、じゅうがつ。後夜祭前の精算会", L=[P("dt_kinko.png", 860, 760)], bg=ROOM),
    dict(who=TAIGA, m="angry", text="1万5千円ない！\nミオの横領だ！", sp="いちまんごせんえんない！ミオの横領だ！", L=[B("tg_angry.png", "l"), B("mo_cry.png", "r")], bg=ROOM, fx="burstRed"),
    dict(who=TAIGA, m="smug", text="これで俺の穴も\n帳消し確定だな", sp="これでおれの穴も、ちょうけし確定だな", L=[B("tg_laugh.png")]),
    dict(who=MIO, m="calm", bg=ROOM, text="元手の1万円と\n売上5千円ですね", sp="元手のいちまんえんと、売上ごせんえんですね", L=[P("dt_kokuban.png", 820, 960)], se="papa1.mp3"),
    dict(who=MIO, m="reveal", text="ほら、1万円の\nサイン入り封筒", sp="ほら、いちまんえんの、サイン入り封筒", L=[B("mo_smile.png", "l"), P("dt_futo2.png", 960, 460, x=800)]),
    dict(who=MIO, m="reveal", text="売上5千円分も\nサイン入り両替票", sp="売上ごせんえんぶんも、サイン入り両替票", L=[P("dt_ryogae.png", 820, 920, anim="stretch")], flash=False),
    dict(who=TAIGA, m="shock", text="なっ…それは\n後で返す予定で！", sp="なっ…それは、あとで返す予定で！", L=[B("tg_cry.png")], marks=[{"type": "shock", "x": 540, "y": 900, "size": 240}]),
    dict(who=MIO, m="smug", text="じゃあお釣りと\nレシートを見せて？", sp="じゃあ、おつりと、レシートを見せて？", L=[B("mo_laugh.png")], se="tsukkomi-1.mp3"),
    dict(who=PROF, m="calm", bg=ROOM, text="話は全部聞いた\n確認は終わったぞ", sp="話は全部きいた。確認は終わったぞ", L=[B("ky_angry.png")], se="shock1.mp3"),
    dict(who=PROF, m="reveal", text="別の売店で使用\n巡回係が見ていた", sp="べつの売店で使用。巡回係が見ていた", L=[P("dt_junkai.png", 820, 820)]),
    dict(who=PROF, m="reveal", text="買い出しは3千円\n1万2千円の不足", sp="買い出しはさんぜんえん。いちまんにせんえんの不足", L=[P("dt_shogo.png", 800, 900)], flash=False),
    dict(who=TAIGA, m="cry", text="ちょっ、教授！\n単位だけは勘弁！", sp="ちょっ、教授！単位だけはかんべん！", L=[B("tg_cry.png", "l"), B("ky_angry.png", "r")]),
    dict(who=PROF, m="angry", text="学生課に報告だ\n全額弁償しなさい", sp="学生課に報告だ。全額弁償しなさい", L=[B("ky_angry.png")], inton=1.2),
    dict(who=TAIGA, m="gloom", text="後夜祭どころか\n反省文の山だ…", sp="後夜祭どころか、反省文の山だ…", L=[B("tg_cry.png")]),
    dict(who=MIO, m="smug", text="1円もズレずに\n責任とってもらう", sp="いちえんもズレずに、責任とってもらう", L=[B("mo_laugh.png", "l"), P("dt_dentaku.png", 1000, 360, x=800)], hold=0.3),
]

if __name__ == "__main__":
    build(ID, "電卓のミオさん",
          "学園祭の会計を押し付けて売上をごまかした委員長「1円でもズレたらお前の責任」→精算会で青ざめた理由 #shorts",
          "「1円でもズレたらお前の責任だぞ！」お金にルーズな委員長に会計を押し付けられたミオ。彼女は笑顔で電卓をはじき、すべてを記録した。",
          ["ちょこっと日和", "スカッと", "スカッとする話", "学園祭", "大学生", "創作", "Shorts"],
          CAST, CUTS,
          {"file": "pappa-parappa.mp3", "title": "Pappa Parappa", "credit": "Phalene", "opentracks": 9671, "page": "https://opentracks.com/bgm/detail/9671"},
          {"style": "vs", "quote": "1円単位で\n記録しますね♪", "other": "mo_laugh.png", "hero": "tg_angry.png", "hook": "後夜祭の前の精算会で…", "label": "会計を押し付けた委員長", "bg": "red"},
          "mo_laugh.png", MIO)
