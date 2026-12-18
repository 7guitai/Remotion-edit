"""「計量のソラくん」（keiryo-chokotto-short）— 台本：Zenbook の Gemini Neon 執筆・Helium 採点 7.8（2026-12-19）。
Helium の指摘どおり 16 を「本命は保温庫／先生にも許可済」に。
  .venv/bin/python scripts/props/make_keiryo_episode.py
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
ID = "keiryo-chokotto-short"


def props():
    pot = Image.open(S / "sr_curry.png").convert("RGBA")
    # 香り鍋（付箋つき）
    im = Image.new("RGBA", (1000, 900), (0, 0, 0, 0))
    p2 = pot.copy(); p2.thumbnail((900, 700)); im.paste(p2, (50, 200), p2)
    d = ImageDraw.Draw(im)
    note = Image.new("RGBA", (440, 300), (255, 236, 90, 255))
    dn = ImageDraw.Draw(note)
    dn.text((220, 95), "香り検証用", font=F(GOTH, 66), fill=(40, 40, 40, 255), anchor="mm")
    dn.text((220, 210), "無塩", font=F(GOTH, 110), fill=(216, 37, 28, 255), anchor="mm")
    note = note.rotate(-8, expand=True, resample=Image.BICUBIC)
    im.paste(note, (520, 20), note)
    im.save(S / "kr_kaori.png")
    # 2 つの鍋
    im = Image.new("RGBA", (1000, 560), (0, 0, 0, 0))
    p3 = pot.copy(); p3.thumbnail((480, 400))
    im.paste(p3, (0, 120), p3); im.paste(p3, (510, 120), p3)
    d = ImageDraw.Draw(im)
    for x, t, c in [(240, "香り用", (230, 160, 40)), (750, "本命", (216, 37, 28))]:
        d.rounded_rectangle([x - 130, 0, x + 130, 110], 20, fill=c + (255,), outline="white", width=6)
        d.text((x, 55), t, font=F(GOTH, 64), fill="white", anchor="mm")
    im.save(S / "kr_nabe2.png")
    # ポスター
    po = Image.new("RGBA", (860, 1000), (0, 0, 0, 0))
    d = ImageDraw.Draw(po)
    d.rectangle([10, 10, 850, 990], fill=(255, 245, 220, 255), outline=(200, 90, 20, 255), width=12)
    d.text((430, 130), "特製カレー", font=F(GOTH, 110), fill=(200, 60, 20, 255), anchor="mm")
    d.text((430, 270), "コンテスト！", font=F(GOTH, 110), fill=(200, 60, 20, 255), anchor="mm")
    p4 = pot.copy(); p4.thumbnail((600, 500)); po.paste(p4, (130, 380), p4)
    d.text((430, 910), "6月  料理教室", font=F(GOTH, 64), fill=(60, 60, 60, 255), anchor="mm")
    po.save(S / "kr_poster.png")
    # 録画画面（すり替えの瞬間）
    rec = Image.new("RGBA", (1000, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(rec)
    d.rounded_rectangle([10, 10, 990, 750], 30, fill=(25, 25, 30, 255), outline=(90, 90, 90, 255), width=10)
    scr = Image.new("RGBA", (920, 600), (70, 80, 70, 255))
    rk = Image.open(S / "rk_laugh.png").convert("RGBA"); rk.thumbnail((420, 520))
    p5 = pot.copy(); p5.thumbnail((300, 240))
    scr.paste(rk, (60, 600 - rk.height), rk); scr.paste(p5, (420, 300), p5); scr.paste(p5, (610, 330), p5)
    ds = ImageDraw.Draw(scr)
    ds.line([(560, 330), (650, 300)], fill=(255, 220, 0, 255), width=12)
    ds.polygon([(650, 280), (680, 300), (645, 325)], fill=(255, 220, 0, 255))
    scr = Image.blend(scr, Image.new("RGBA", scr.size, (120, 140, 120, 255)), 0.25)
    rec.paste(scr, (40, 40))
    d = ImageDraw.Draw(rec)
    d.ellipse([70, 70, 120, 120], fill=(230, 20, 20, 255))
    d.text((140, 95), "REC", font=F(GOTH, 56), fill="white", anchor="lm")
    d.text((950, 690), "6/14 15:59", font=F(GOTH, 50), fill="white", anchor="rm")
    rec.save(S / "kr_rec.png")
    # 退会届
    t = Image.new("RGBA", (760, 900), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rectangle([10, 10, 750, 890], fill="white", outline=(60, 60, 60, 255), width=8)
    d.text((380, 150), "退会のお知らせ", font=F(GOTH, 80), fill=(30, 30, 30, 255), anchor="mm")
    for i, s in enumerate(["不正行為のため", "退会処分とします"]):
        d.text((380, 380 + i * 120), s, font=F(GOTH, 66), fill=(216, 37, 28, 255), anchor="mm")
    t.save(S / "kr_taikai.png")


props()
SORA, REIKO, SEN = "sora", "reiko", "sen"
CAST = {
    SORA: {"spk": ZUNDA["normal"], "cap": "green"},
    REIKO: {"spk": METAN["tsun"], "cap": "red"},
    SEN: {"spk": METAN["normal"], "cap": "orange", "speed": 1.35},
}
KI = "bg_kitchen.jpg"
CUTS = [
    dict(who=REIKO, m="angry", text="そんな腕で本当に\nカレー出す気？", sp="そんな腕で、ほんとうに、カレー出す気？", L=[B("rk_angry.png", "l"), B("sr_smile.png", "r")]),
    dict(who=SORA, m="happy", text="はい！お皿が全部\n空になる自信あり", sp="はい！お皿が全部、からになる自信あり", L=[B("sr_laugh.png")]),
    dict(who=REIKO, m="angry", text="はぁ？新人なのに\n生意気だわね！", sp="はぁ？新人なのに、なまいきだわね！", L=[B("rk_angry.png")], se="stupid3.mp3"),
    dict(who=SORA, m="calm", bg=KI, text="趣味で通い始めた\n街の料理教室", sp="しゅみで通いはじめた、街の料理教室", L=[P("sr_ryouri.png", 860, 900)]),
    dict(who=SORA, m="gloom", text="古株のレイコさんは\n新人にキツい", sp="フルカブのレイコさんは、新人にキツい", L=[B("rk_angry.png")]),
    dict(who=REIKO, m="smug", text="切った野菜と出汁\nあたしが使うわ！", sp="切った野菜とだし、あたしが使うわ！", L=[B("rk_laugh.png", "l"), B("sr_surprise.png", "r")]),
    dict(who=REIKO, m="smug", text="あたしの皿の方が\n映えるからね！", sp="あたしの皿のほうが、ばえるからね！", L=[B("rk_laugh.png")]),
    dict(who=SORA, m="happy", text="僕の野菜が\n出世しましたね！", sp="ぼくの野菜が、しゅっせしましたね！", L=[B("sr_laugh.png")], se="tsukkomi-1.mp3"),
    dict(who=REIKO, m="shock", text="変な奴…まあ\n便利だからいいか", sp="へんなやつ…まあ、べんりだからいいか", L=[B("rk_smile.png")]),
    dict(who=SORA, m="reveal", text="そして6月\nカレー対決の日", sp="そして、ろくがつ。カレー対決の日", L=[P("kr_poster.png", 760, 720)]),
    dict(who=REIKO, m="shock", text="いい匂い…まずい\n負けるかも…", sp="いいにおい…まずい、負けるかも…", L=[B("rk_cry.png", "l"), P("sr_curry.png", 1100, 460, x=800)]),
    dict(who=REIKO, m="angry", text="負けたら1か月\nずっと皿洗いね！", sp="負けたら、いっかげつ、ずっと皿洗いね！", L=[B("rk_angry.png")]),
    dict(who=SORA, m="happy", text="いいですよ！\n全力で楽しみます", sp="いいですよ！全力で楽しみます", L=[B("sr_smile.png")]),
    dict(who=SORA, m="reveal", text="実は香り用の\n比較鍋を作ったよ", sp="じつは、香り用の、ひかくなべを作ったよ", L=[P("kr_nabe2.png", 860, 980)], flash=False),
    dict(who=SORA, m="smug", text="香りスパイスだけ\n塩も旨みもゼロ！", sp="香りスパイスだけ。塩もうまみもゼロ！", L=[P("kr_kaori.png", 780, 860)]),
    dict(who=SORA, m="calm", bg=KI, text="本命は保温庫\n先生にも許可済", sp="本命は保温庫。先生にも許可ずみ", L=[B("sr_idea.png", "l"), B("ks_smile.png", "r")]),
    dict(who=REIKO, m="smug", text="終了間際に交換\nこれで勝てるわ！", sp="終了まぎわに交換。これで勝てるわ！", L=[B("rk_laugh.png", "l"), P("sr_curry.png", 1100, 460, x=800)], se="gogogogo1.mp3"),
    dict(who=SORA, m="reveal", text="終了ブザーが鳴り\nいざ試食審査！", sp="終了ブザーが鳴り、いざ、ししょく審査！", L=[P("sr_shinsa.png", 820, 640)]),
    dict(who=REIKO, m="smug", text="すり替え完了！\n香りも最高よ！", sp="すりかえ完了！香りも最高よ！", L=[B("rk_laugh.png")]),
    dict(who=REIKO, m="smug", text="さあ審査員の方々\n絶品カレーよ！", sp="さあ、審査員のかたがた、ぜっぴんカレーよ！", L=[B("rk_smile.png", "l"), P("sr_curry.png", 1100, 460, x=800)]),
    dict(who=REIKO, m="shock", text="えっ！？味がゼロ\nうそでしょ！？", sp="えっ！？味がゼロ、うそでしょ！？", L=[B("rk_cry.png")], marks=[{"type": "shock", "x": 540, "y": 900, "size": 240}]),
    dict(who=REIKO, m="angry", text="ちょっ、あんたの\n鍋なのに何これ！", sp="ちょっ、あんたの鍋なのに、なにこれ！", L=[B("rk_angry.png", "l"), B("sr_surprise.png", "r")]),
    dict(who=SORA, m="smug", text="あれ？僕の鍋だと\n知ってたんですか", sp="あれ？ぼくの鍋だと、知ってたんですか", L=[B("sr_smile.png")], se="tsukkomi-1.mp3"),
    dict(who=SORA, m="reveal", text="それ香り検証用で\n塩も旨みもゼロ", sp="それ、香り検証用で、塩もうまみもゼロ", L=[P("kr_kaori.png", 780, 860, anim="stretch")]),
    dict(who=REIKO, m="cry", text="ぎゃあああ！\nやらかしたぁ！！", sp="ぎゃああああ！やらかしたぁ！", L=[B("rk_cry.png")], se="shock2.mp3"),
    dict(who=SORA, m="happy", text="本命の鍋を披露！\n審査員は満点！", sp="本命の鍋をひろう！審査員は満点！", L=[B("sr_laugh.png", "l"), P("sr_shinsa.png", 900, 460, x=800)], se="chan-chan1.mp3"),
    dict(who=SEN, m="calm", bg=KI, text="レイコさん\nここを見なさい", sp="レイコさん、ここを見なさい", L=[B("ks_angry.png")], se="shock1.mp3"),
    dict(who=SEN, m="reveal", text="録画カメラに\n全部映ってたわよ", sp="録画カメラに、全部うつってたわよ", L=[P("kr_rec.png", 820, 980)]),
    dict(who=SEN, m="angry", text="不正行為なので\n退会処分です！", sp="不正行為なので、退会処分です！", L=[B("ks_angry.png", "l"), P("kr_taikai.png", 960, 420, x=800)], inton=1.2),
    dict(who=REIKO, m="cry", text="待って先生！\nそれだけは勘弁！", sp="まって先生！それだけはかんべん！", L=[B("rk_cry.png", "l"), B("ks_angry.png", "r")]),
    dict(who=REIKO, m="gloom", text="こんな恥かいて\nもう通えないわ…", sp="こんな恥かいて、もう通えないわ…", L=[B("rk_cry.png")]),
    dict(who=SORA, m="smug", text="そんな腕でも\n優勝できちゃった", sp="そんな腕でも、優勝できちゃった", L=[B("sr_laugh.png")], hold=0.3),
]

if __name__ == "__main__":
    build(ID, "計量のソラくん",
          "料理教室で俺の下ごしらえを横取りする古株「そんな腕で出す気？」→カレー対決の審査で絶叫した理由 #shorts",
          "「そんな腕で本当にカレー出す気？」新人の僕の野菜も出汁も横取りする古株のレイコさん。カレー対決の日、僕は鍋を2つ作った。",
          ["ちょこっと日和", "スカッと", "スカッとする話", "料理教室", "カレー", "創作", "Shorts"],
          CAST, CUTS,
          {"file": "crazy-cooking.mp3", "title": "クレイジークッキング", "credit": "稿屋 隆", "opentracks": 95, "page": "https://opentracks.com/bgm/detail/95"},
          {"style": "vs", "quote": "お皿が全部\n空になります♪", "other": "sr_laugh.png", "hero": "rk_angry.png", "hook": "カレー対決の結果…", "label": "下ごしらえを横取りする古株", "bg": "red"},
          "sr_laugh.png", SORA)
