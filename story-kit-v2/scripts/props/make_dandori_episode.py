"""「段取りのナナさん」（dandori-chokotto-short）— 台本：Zenbook の Gemini Neon が執筆・Helium 採点 8.3（2026-12-19）。
  .venv/bin/python scripts/props/make_dandori_episode.py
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
ID = "dandori-chokotto-short"


def props():
    # 家計簿「兄ツケ」
    p = Image.new("RGBA", (900, 1000), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle([20, 20, 880, 980], 20, fill=(255, 253, 240, 255), outline=(170, 110, 60, 255), width=10)
    d.rectangle([20, 20, 880, 150], fill=(230, 120, 80, 255))
    d.text((450, 85), "兄ツケ", font=F(GOTH, 76), fill="white", anchor="mm")
    rows = [("大掃除の洗剤", "3,200"), ("年末の買い出し", "12,800"), ("去年のおせち代", "40,000"), ("親戚のお茶菓子", "4,500")]
    for i, (a, b) in enumerate(rows):
        y = 210 + i * 170
        d.line([60, y + 130, 840, y + 130], fill=(220, 200, 170, 255), width=3)
        d.text((70, y + 30), a, font=F(FUDE, 62), fill=(40, 40, 40, 255))
        d.text((830, y + 30), b, font=F(GOTH, 62), fill=(216, 37, 28, 255), anchor="ra")
    p.save(S / "dd_tsuke.png")
    # 家族 LINE
    ph = Image.new("RGBA", (760, 1240), (0, 0, 0, 0))
    d = ImageDraw.Draw(ph)
    d.rounded_rectangle([10, 10, 750, 1230], 70, fill=(30, 30, 30, 255))
    d.rounded_rectangle([40, 90, 720, 1180], 30, fill=(140, 171, 216, 255))
    d.rectangle([40, 90, 720, 200], fill=(40, 60, 90, 255))
    d.text((380, 145), "家族グループ", font=F(GOTH, 50), fill="white", anchor="mm")
    d.rounded_rectangle([200, 260, 700, 640], 30, fill=(140, 230, 120, 255))
    for i, t in enumerate(["兄名義で", "おせちと寿司", "元日に代引き", "8万円でいい？"]):
        d.text((230, 285 + i * 88), t, font=F(GOTH, 58), fill=(20, 20, 20, 255))
    d.rounded_rectangle([70, 700, 520, 830], 30, fill="white")
    d.text((100, 725), "おう任せろ", font=F(GOTH, 64), fill=(20, 20, 20, 255))
    d.text((90, 860), "ケンジ  既読2", font=F(GOTH, 42), fill=(30, 40, 60, 255))
    ph.save(S / "dd_line.png")
    # 代引き伝票
    t = Image.new("RGBA", (1000, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rectangle([10, 10, 990, 630], fill=(255, 250, 235, 255), outline=(200, 40, 40, 255), width=10)
    d.rectangle([10, 10, 990, 130], fill=(200, 40, 40, 255))
    d.text((500, 70), "代金引換", font=F(GOTH, 76), fill="white", anchor="mm")
    d.text((60, 190), "注文主  ケンジ 様", font=F(GOTH, 70), fill=(30, 30, 30, 255))
    d.text((60, 310), "おせち三段重・特上寿司", font=F(GOTH, 58), fill=(60, 60, 60, 255))
    d.text((940, 540), "80,000円", font=F(GOTH, 130), fill=(216, 37, 28, 255), anchor="rm")
    t.save(S / "dd_denpyo.png")
    # カレンダー
    c = Image.new("RGBA", (820, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rectangle([10, 10, 810, 750], fill="white", outline=(80, 80, 80, 255), width=8)
    d.rectangle([10, 10, 810, 150], fill=(40, 120, 70, 255))
    d.text((410, 80), "12月", font=F(GOTH, 90), fill="white", anchor="mm")
    for k in range(28):
        x, y = 60 + (k % 7) * 105, 200 + (k // 7) * 130
        d.text((x, y), str(k + 1), font=F(GOTH, 46), fill=(80, 80, 80, 255))
    d.ellipse([585, 520, 735, 650], outline=(216, 37, 28, 255), width=10)
    d.text((410, 700), "おせち・寿司 予約しめきり", font=F(GOTH, 50), fill=(216, 37, 28, 255), anchor="mm")
    c.save(S / "dd_calendar.png")


props()
NANA, KEN, HAHA = "nana", "ken", "haha"
CAST = {
    NANA: {"spk": METAN["normal"], "cap": "pink"},
    KEN: {"spk": ZUNDA["tsun"], "cap": "blue"},
    HAHA: {"spk": METAN["sexy"], "cap": "green", "speed": 1.35},
}
LV, WA = "bg_living.jpg", "bg_washitsu.png"
CUTS = [
    dict(who=KEN, m="angry", text="実家の準備くらい\n妹が全部やれよ！", sp="実家の準備くらい、妹が全部やれよ！",
         L=[B("kj_angry.png", "l"), B("nn_smile.png", "r")]),
    dict(who=NANA, m="happy", text="了解！お兄ちゃん\nお財布担当だね", sp="りょうかい！お兄ちゃん、おさいふたんとうだね", L=[B("nn_laugh.png")]),
    dict(who=KEN, m="shock", text="は？何言ってんだ\nさっさと動けよ", sp="はぁ？なに言ってんだ。さっさとうごけよ", L=[B("kj_surprise.png")]),
    dict(who=NANA, m="calm", bg=LV, text="毎年の大掃除も\n買い出しも私だけ", sp="毎年の大そうじも、買い出しも、わたしだけ", L=[B("nn_think.png")]),
    dict(who=NANA, m="gloom", text="兄は口だけ出して\n一円も払わない", sp="兄は口だけ出して、いちえんも払わない", L=[B("kj_laugh.png")]),
    dict(who=KEN, m="smug", text="料理代？\nあとで払うって！", sp="料理代？あとで払うって！", L=[B("kj_laugh.png")]),
    dict(who=KEN, m="angry", text="細かいこと言うと\n嫁に行けないぞ！", sp="こまかいこと言うと、嫁に行けないぞ！", L=[B("kj_angry.png", "l"), B("nn_shock.png", "r")], se="stupid3.mp3"),
    dict(who=NANA, m="happy", text="ツケ払い了解！\nきっちりメモるね", sp="ツケばらい、りょうかい！きっちりメモるね", L=[B("nn_idea.png", "l"), P("dd_tsuke.png", 1000, 460, x=800)], se="papa1.mp3"),
    dict(who=KEN, m="smug", text="妹って便利だな\nタダ働き最高！", sp="妹ってべんりだな。タダばたらき、さいこう！", L=[B("kj_laugh.png")]),
    dict(who=NANA, m="reveal", text="そして年末\n予約しめきり前", sp="そして年末、予約しめきり前", L=[P("dd_calendar.png", 860, 860)], flash=False, se="papa1.mp3"),
    dict(who=KEN, m="angry", text="正月料理は俺が\n用意したと言えよ", sp="正月料理は、おれが用意したと言えよ", L=[B("kj_angry.png")]),
    dict(who=KEN, m="smug", text="長男のメンツを\n立てるのが筋だろ", sp="長男のメンツを、立てるのがすじだろ", L=[B("kj_smile.png")]),
    dict(who=NANA, m="happy", text="太っ腹なお兄様！\nみんな喜ぶよ", sp="ふとっぱらな、おにいさま！みんなよろこぶよ", L=[B("nn_laugh.png")], se="tsukkomi-1.mp3"),
    dict(who=NANA, m="reveal", text="家族ラインで\n兄名義の代引きを", sp="家族ラインで、兄めいぎの、ダイビキを", L=[P("dd_line.png", 760, 600)], flash=False),
    dict(who=NANA, m="smug", text="8万円と送ったら\n即「おう任せろ」", sp="はちまんえんと送ったら、即、おうまかせろ", L=[B("kj_laugh.png", "l"), P("dd_line.png", 900, 420, x=800)]),
    dict(who=NANA, m="happy", text="三段重とお寿司\n代引きで確定よ！", sp="三段重とおすし、ダイビキでかくていよ！", L=[P("nn_jubako.png", 820, 560, x=360), P("nn_sushi.png", 1180, 560, x=740)], se="chan-chan1.mp3"),
    dict(who=KEN, m="smug", text="元日が楽しみだ\n褒められまくり！", sp="元日が楽しみだ。ほめられまくり！", L=[B("kj_laugh.png")]),
    dict(who=NANA, m="reveal", text="そして1月1日\n親戚大集合の日", sp="そして、いちがつついたち。親戚だいしゅうごうの日", L=[P("nn_shinseki.png", 820, 960)], bg=WA),
    dict(who=KEN, m="smug", text="もうすぐ届くぞ\n全部俺の手配だ！", sp="もうすぐ届くぞ。全部おれの手配だ！", L=[B("kj_laugh.png")], bg=WA, fx="burstYellow"),
    dict(who=KEN, m="smug", text="長男なんでね！\n気前よく出したよ", sp="長男なんでね！きまえよく出したよ", L=[B("kj_smile.png", "l"), B("hh_smile.png", "r")], bg=WA),
    dict(who=NANA, m="happy", text="あっお兄ちゃん\n配達が届いたよ！", sp="あっ、お兄ちゃん、配達が届いたよ！", L=[P("nn_daibiki.png", 820, 860)], se="papa1.mp3"),
    dict(who=NANA, m="reveal", text="注文主ケンジ様\n代引き8万円です", sp="注文主、ケンジさま。ダイビキ、はちまんえんです", L=[P("dd_denpyo.png", 820, 960, anim="stretch")]),
    dict(who=KEN, m="shock", text="はっ！？8万円？\n聞いてないぞ！", sp="はっ！？はちまんえん？聞いてないぞ！", L=[B("kj_shock.png")], marks=[{"type": "shock", "x": 540, "y": 900, "size": 240}]),
    dict(who=NANA, m="smug", text="家族ライン見た？\n「任せろ」だよね", sp="家族ライン見た？まかせろ、だよね", L=[B("nn_smile.png", "l"), P("dd_line.png", 900, 420, x=800)]),
    dict(who=KEN, m="cry", text="いや、それは…\n現金が足りないよ", sp="いや、それは…現金が足りないよ", L=[B("kj_cry.png")]),
    dict(who=HAHA, m="angry", text="今回は立て替える\nすぐ返してもらう", sp="今回は立てかえる。すぐ返してもらう", L=[B("hh_angry.png")], se="shock2.mp3", inton=1.2),
    dict(who=HAHA, m="reveal", text="去年の料理代も\nまだ未払いよね？", sp="去年の料理代も、まだみばらいよね？", L=[B("hh_think.png", "l"), P("dd_tsuke.png", 1000, 460, x=800)], flash=False),
    dict(who=KEN, m="shock", text="や、やめて母さん\nみんなの前で…！", sp="や、やめて母さん。みんなの前で…！", L=[B("kj_shock.png", "l"), B("hh_angry.png", "r")], bg=WA, fx="spiralBlue"),
    dict(who=HAHA, m="happy", text="今年の正月準備も\n全部ナナのおかげ", sp="今年の正月準備も、全部ナナのおかげ", L=[B("hh_smile.png", "l"), B("nn_laugh.png", "r")], bg=WA, fx="sparkle"),
    dict(who=NANA, m="happy", text="ありがとう！\n大事にするね", sp="ありがとう！大事にするね", L=[B("nn_laugh.png", "l"), P("nn_pochi.png", 960, 380, x=800)], se="heart2.mp3", marks=[{"type": "heart", "x": 540, "y": 980, "size": 150}]),
    dict(who=KEN, m="gloom", text="借金が増えた上に\n信用もゼロだ…", sp="しゃっきんがふえた上に、しんようもゼロだ…", L=[B("kj_cry.png")]),
    dict(who=NANA, m="smug", text="実家の準備は\nお兄ちゃんだもんね", sp="実家の準備は、お兄ちゃんだもんね", L=[B("nn_laugh.png")], hold=0.3),
]

if __name__ == "__main__":
    build(ID, "段取りのナナさん",
          "正月準備を全部妹に丸投げした兄「長男のメンツを立てろ」→元日、親戚の前で代引き8万円が届いた理由 #shorts",
          "「実家の準備くらい妹が全部やれよ！」口だけ出して一円も払わない兄。妹のナナは笑顔で「お財布担当だね」と返した。",
          ["ちょこっと日和", "スカッと", "スカッとする話", "正月", "兄妹", "創作", "Shorts"],
          CAST, CUTS,
          {"file": "kaeru-piano.mp3", "title": "かえるのピアノ", "credit": "こおろぎ", "opentracks": 568, "page": "https://opentracks.com/bgm/detail/568"},
          {"style": "vs", "quote": "お財布担当\nだね♪", "other": "nn_laugh.png", "hero": "kj_angry.png", "hook": "元日、親戚の前で…", "label": "正月準備を丸投げした兄", "bg": "red"},
          "nn_laugh.png", NANA)
