"""「夜10時の足音」（nawatobi-chokotto-short）— ジワっと「一人暮らしを始めた途端、30分以上ピンポンが…」型
（毎晩続く迷惑の正体を確かめに行く→意外な理由→手を貸す→思わぬオチ）を手本に Claude が書いた。
背景は agy（Gemini）で作った夜の部屋・内廊下・冬の公園。上の帯は短いキーワード 1 行。
  .venv/bin/python scripts/props/make_nawatobi_episode.py
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from skatto import METAN, ZUNDA, B, P, S, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
ID = "nawatobi-chokotto-short"

# 縄跳び（持ち手 2 本＋縄）
im = Image.new("RGBA", (800, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
pts = [(160 + 480 * t, 160 + 430 * math.sin(math.pi * t)) for t in [i / 60 for i in range(61)]]
d.line(pts, fill=(60, 60, 60, 255), width=26, joint="curve"); d.line(pts, fill=(240, 120, 40, 255), width=16, joint="curve")
for x in (160, 640):
    d.rounded_rectangle([x - 34, 20, x + 34, 190], 30, fill=(230, 60, 60, 255), outline=(110, 40, 30, 255), width=6)
im.save(S / "nw_nawa.png")
# 擬音「ドンドン」
w = Image.new("RGBA", (900, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(w)
d.text((450, 190), "ドンドン！", font=ImageFont.truetype(GOTH, 190), fill=(255, 230, 60, 255), anchor="mm", stroke_width=16, stroke_fill=(60, 20, 0, 255))
w.save(S / "nw_don.png")

ME, KID = "me", "kid"
CAST = {
    ME: {"spk": METAN["normal"], "cap": "pink"},
    KID: {"spk": ZUNDA["ama"], "cap": "blue", "speed": 1.5},
}
ROOM = dict(bg="ag_yoru_room.jpg", bgPos="50% 40%")
ROU = dict(bg="ag_yoru_rouka.jpg", bgPos="50% 55%")
PARK = dict(bg="ag_fuyu_koen.jpg", bgPos="50% 55%")

CUTS = [
    dict(who=ME, m="shock", text="毎晩10時\n天井が鳴る", sp="毎晩じゅうじ、天井が鳴る", L=[P("nw_don.png", 760, 860, anim="shake")], se="don-1.mp3", **ROOM),
    dict(who=ME, m="gloom", text="赤ちゃんが\nやっと寝たのに", sp="赤ちゃんが、やっと寝たのに", L=[B("my_sad.png")], **ROOM),
    dict(who=ME, m="calm", text="もう1週間\nずっと続いている", sp="もういっしゅうかん、ずっと続いている", L=[B("my_sad.png")], fx="gloom"),
    dict(who=ME, m="angry", text="今日こそ\n文句を言ってやる", sp="今日こそ、文句を言ってやる", L=[B("my_angry.png")]),
    dict(who=ME, m="calm", text="上の階の\nチャイムを押した", sp="上の階の、チャイムを押した", L=[P("nw_button.png", 860, 640)], se="papa1.mp3", **ROU),
    dict(who=ME, m="shock", text="出てきたのは\n小学生の男の子", sp="出てきたのは、小学生の男の子", L=[B("rn2_cry.png")], **ROU),
    dict(who=KID, m="cry", text="ご、ごめん\nなさい…", sp="ご、ごめんなさい…", L=[B("rn2_cry.png")]),
    dict(who=ME, m="reveal", text="手には\n縄跳びがあった", sp="手には、なわとびがあった", L=[P("nw_nawa.png", 820, 760)], flash=False, **ROU),
    dict(who=KID, m="calm", text="明日 二重跳びの\nテストなんです", sp="あした、にじゅうとびの、テストなんです", L=[B("rn2_cry.png", "l"), P("nw_nawa.png", 1080, 420, x=800)], **ROU),
    dict(who=KID, m="cry", text="できないの\nクラスで僕だけ", sp="できないの、クラスで、ぼくだけ", L=[B("rn2_cry.png")], fx="spiral"),
    dict(who=KID, m="calm", text="お母さん\n夜まで仕事で…", sp="お母さん、夜まで仕事で…", L=[B("rn2_cry.png")], **ROU),
    dict(who=KID, m="gloom", text="一人で公園は\nダメって言われてて", sp="一人で公園は、ダメって言われてて", L=[B("rn2_cry.png")]),
    dict(who=ME, m="calm", text="…怒る気が\nなくなった", sp="…おこる気が、なくなった", L=[B("my_smile.png")], **ROU),
    dict(who=ME, m="happy", text="明日の朝\n公園で練習しよう", sp="あしたの朝、公園で練習しよう", L=[B("my_smile.png")], **ROU),
    dict(who=KID, m="shock", text="えっ？", sp="えっ？", L=[B("rn2_smile.png")]),
    dict(who=ME, m="smug", text="私 昔は\n二重跳びの女王", sp="わたし、むかしは、にじゅうとびの女王", L=[B("my_laugh.png")], fx="burstYellow"),
    dict(who=ME, m="calm", text="翌朝6時\n公園で特訓", sp="よくあさろくじ、公園で特訓", L=[B("my_smile.png", "l"), B("rn2_smile.png", "r")], se="papa1.mp3", **PARK),
    dict(who=ME, m="calm", text="コツは手首\n腕は回さない", sp="コツは手首。腕は回さない", L=[P("nw_nawa.png", 820, 760, anim="shake")], **PARK),
    dict(who=KID, m="happy", text="できた！\n1回できた！", sp="できた！いっかいできた！", L=[B("rn2_laugh.png")], fx="burstRed", se="correct2.mp3"),
    dict(who=ME, m="calm", text="その日の夕方\nチャイムが鳴った", sp="その日の夕方、チャイムが鳴った", L=[P("nw_button.png", 860, 640)], se="papa1.mp3", **ROU),
    dict(who=KID, m="happy", text="テスト\n合格しました！", sp="テスト、ごうかくしました！", L=[B("rn2_laugh.png")], fx="sparkle"),
    dict(who=KID, m="smug", text="師匠に教わったって\nみんなに言った！", sp="ししょうに教わったって、みんなに言った！", L=[B("rn2_laugh.png")], **ROU),
    dict(who=ME, m="shock", text="師匠…？", sp="ししょう…？", L=[B("my_smile.png")], se="stupid3.mp3"),
    dict(who=ME, m="shock", text="次の朝\n公園に行くと", sp="次の朝、公園に行くと", L=[B("my_smile.png")], **PARK),
    dict(who=ME, m="reveal", text="子どもが10人\n並んでいた", sp="子どもが、じゅうにん、並んでいた", L=[P("nw_oonawa.png", 820, 900)], **PARK),
    dict(who=KID, m="happy", text="師匠！よろしく\nお願いします！", sp="ししょう！よろしくおねがいします！", L=[B("rn2_laugh.png")], **PARK),
    dict(who=ME, m="happy", text="今では毎朝\n縄跳び教室", sp="今では毎朝、なわとび教室", L=[B("my_laugh.png")], **PARK),
    dict(who=ME, m="calm", text="天井の音は\n止まった", sp="天井の音は、止まった", L=[B("my_smile.png")], **ROOM),
    dict(who=ME, m="gloom", text="代わりに私が\n毎日筋肉痛", sp="代わりに私が、毎日筋肉痛", L=[B("my_sad.png")], hold=0.3),
]

if __name__ == "__main__":
    build(ID, "夜10時の足音",
          "🏢毎晩10時、上の階から「ドンドン！」→赤ちゃんが起きるので文句を言いに行ったら…",
          "毎晩10時になると、上の階から響くドンドンという音。やっと寝た赤ちゃんが起きてしまう。今日こそ文句を言おうとチャイムを押したら、出てきたのは…",
          ["ちょこっと日和", "ほっこり", "マンション", "騒音", "子育て", "縄跳び", "創作", "Shorts"],
          CAST, CUTS,
          {"file": "yume-ippai.mp3", "title": "夢いっぱいをもう一度", "credit": "稿屋 隆", "opentracks": 114, "page": "https://opentracks.com/bgm/detail/114"},
          None, "my_laugh.png", ME, head="one", blur=False, credit="みんちりえ",
          cta={"text": "ほっこりしたら\nチャンネル登録♪", "speech": "ほっこりしたら、チャンネル登録してね！"})
