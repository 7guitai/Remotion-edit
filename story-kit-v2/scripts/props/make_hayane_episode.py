"""「特技は早寝」（hayane-chokotto-short）— ジワっと「コーラのすごさ」型（面接でおかしな特技→熱弁→まさかの採用）を手本に Claude が書いた。
背景は agy（Gemini）で作った面接室・寝具テスト室と、みんちりえ。上の帯は短いキーワード 1 行。
  .venv/bin/python scripts/props/make_hayane_episode.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from skatto import METAN, ZUNDA, B, P, S, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
F = lambda s: ImageFont.truetype(GOTH, s)
ID = "hayane-chokotto-short"

# 履歴書（特技欄）
r = Image.new("RGBA", (900, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(r)
d.rectangle([10, 10, 890, 630], fill=(255, 255, 255, 255), outline=(60, 60, 60, 255), width=8)
d.text((450, 80), "履歴書", font=F(80), fill=(30, 30, 30, 255), anchor="mm")
d.line([40, 150, 860, 150], fill=(60, 60, 60, 255), width=4)
d.text((60, 200), "特技", font=F(64), fill=(90, 90, 90, 255))
d.text((450, 400), "早寝", font=F(190), fill=(216, 37, 28, 255), anchor="mm")
d.ellipse([230, 290, 670, 520], outline=(216, 37, 28, 255), width=10)
r.save(S / "ms2_rireki.png")
# 3 秒のカウント
for n in (3, 2, 1):
    c = Image.new("RGBA", (500, 500), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.ellipse([10, 10, 490, 490], fill=(255, 255, 255, 235), outline=(40, 120, 230, 255), width=18)
    d.text((250, 250), str(n), font=F(300), fill=(40, 120, 230, 255), anchor="mm")
    c.save(S / f"ms2_count{n}.png")
# Zzz
z = Image.new("RGBA", (600, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(z)
for i, (x, y, s) in enumerate([(60, 250, 120), (230, 140, 160), (420, 20, 200)]):
    d.text((x, y), "Z", font=F(s), fill=(60, 90, 200, 255), stroke_width=10, stroke_fill="white")
z.save(S / "ms2_zzz.png")

ME, BUCHO, MEN = "me", "bucho", "men"
CAST = {
    ME: {"spk": METAN["normal"], "cap": "pink"},
    BUCHO: {"spk": ZUNDA["tsun"], "cap": "blue", "speed": 1.35},
    MEN: {"spk": METAN["sexy"], "cap": "green"},
}
MEN_R = dict(bg="ag_mensetsu.jpg", bgPos="50% 50%")
TEST = dict(bg="ag_shingu.jpg", bgPos="50% 50%")
HALL = dict(bg="mc_building_hallway_1.jpg", bgPos="50% 50%")

CUTS = [
    dict(who=BUCHO, m="shock", text="特技は…\n早寝！？", sp="特技は…はやね！？", L=[B("gr_shock.png")], **MEN_R),
    dict(who=ME, m="gloom", text="就活30社目\nもうネタ切れだった", sp="就活さんじゅっしゃめ。もうネタ切れだった", L=[B("ms_cry.png", bust=True)], **HALL),
    dict(who=ME, m="calm", text="だから正直に\n書いた", sp="だから、正直に書いた", L=[P("ms2_rireki.png", 820, 860)], se="papa1.mp3"),
    dict(who=BUCHO, m="angry", text="ふざけてるのかね", sp="ふざけてるのかね", L=[B("gr_angry.png")], **MEN_R),
    dict(who=ME, m="angry", text="ふざけてません！", sp="ふざけてません！", L=[B("ms_angry.png", bust=True)]),
    dict(who=ME, m="smug", text="布団に入って\n3秒で眠れます", sp="布団に入って、さんびょうで眠れます", L=[B("ms_smile.png", "l", bust=True), P("ms2_makura.png", 1100, 400, x=800)], **MEN_R),
    dict(who=MEN, m="shock", text="3秒…？", sp="さんびょう…？", L=[P("ms2_mensetsu.png", 880, 820)], **MEN_R),
    dict(who=ME, m="calm", text="修学旅行では\n枕投げ前に寝た", sp="修学旅行では、まくらなげ前に寝た", L=[B("ms_tehe.png", bust=True)], fx="sparkle"),
    dict(who=BUCHO, m="gloom", text="それは\n自慢なのか…", sp="それは、自慢なのか…", L=[B("gr_think.png")]),
    dict(who=ME, m="reveal", text="寝不足は\n日本の損失です！", sp="寝不足は、日本の損失です！", L=[B("ms_angry.png", bust=True)], fx="shuchu"),
    dict(who=BUCHO, m="calm", text="…君\nちょっと待ちたまえ", sp="…きみ、ちょっと待ちたまえ", L=[B("gr_think.png")], **MEN_R),
    dict(who=ME, m="gloom", text="部長は\n部屋を出ていった", sp="部長は、部屋を出ていった", L=[P("ms2_mensetsu.png", 880, 820)], se="shock1.mp3", **MEN_R),
    dict(who=ME, m="cry", text="終わった…\n31社目決定…", sp="終わった…さんじゅういっしゃめ、けってい…", L=[B("ms_cry.png", bust=True)]),
    dict(who=ME, m="shock", text="と思ったら\n枕を抱えて戻った", sp="と思ったら、まくらを抱えて戻った", L=[B("gr_smile.png", "l"), P("ms2_makura.png", 1100, 420, x=800)], **MEN_R),
    dict(who=BUCHO, m="reveal", text="今ここで\n寝てみなさい", sp="今ここで、寝てみなさい", L=[B("gr_idea.png")], fx="burstYellow"),
    dict(who=ME, m="shock", text="えっ！？", sp="えっ！？", L=[B("ms_surprise.png", bust=True)], hold=0.2),
    dict(who=MEN, m="calm", text="部長、さすがに\nそれは…", sp="部長、さすがにそれは…", L=[P("ms2_mensetsu.png", 880, 820)], **MEN_R),
    dict(who=ME, m="smug", text="…やります", sp="…やります", L=[B("ms_idea.png", bust=True)], **MEN_R),
    dict(who=ME, m="calm", text="3", sp="さん", L=[P("ms2_count3.png", 860, 600)], se="papa1.mp3"),
    dict(who=ME, m="calm", text="2", sp="に", L=[P("ms2_count2.png", 860, 600)], se="papa1.mp3"),
    dict(who=ME, m="calm", text="1", sp="いち", L=[P("ms2_count1.png", 860, 600)], se="papa1.mp3"),
    dict(who=MEN, m="shock", text="本当に\n寝た…！", sp="本当に、寝た…！", L=[B("ms_sleep.png", bust=True), P("ms2_zzz.png", 760, 420, x=800)], **MEN_R),
    dict(who=BUCHO, m="happy", text="合格だ！", sp="ごうかくだ！", L=[B("gr_laugh.png")], fx="burstRed", se="correct2.mp3"),
    dict(who=ME, m="shock", text="えっ\nなんで！？", sp="えっ、なんで！？", L=[B("ms_surprise.png", bust=True)]),
    dict(who=BUCHO, m="smug", text="うちは\n寝具メーカーでね", sp="うちは、寝具メーカーでね", L=[B("gr_smile.png")], **TEST),
    dict(who=BUCHO, m="happy", text="枕のテスト係を\n探していたんだ", sp="まくらのテスト係を、探していたんだ", L=[B("gr_laugh.png", "l"), P("ms2_makura.png", 1100, 420, x=800)], **TEST),
    dict(who=ME, m="happy", text="今の仕事は\n会社で寝ること", sp="今の仕事は、会社で寝ること", L=[B("ms_laugh.png", bust=True)], **TEST),
    dict(who=ME, m="smug", text="お給料をもらって\nお昼寝している", sp="おきゅうりょうをもらって、お昼寝している", L=[B("ms_sleep.png", bust=True), P("ms2_zzz.png", 760, 420, x=800)], **TEST),
    dict(who=ME, m="calm", text="ただ\n査定はきびしい", sp="ただ、査定はきびしい", L=[B("ms_think.png", bust=True)], **TEST),
    dict(who=BUCHO, m="angry", text="今日は寝つきが\n0.5秒遅い！", sp="今日は寝つきが、れいてんごびょう遅い！", L=[B("gr_angry.png")], hold=0.3, **TEST),
]

if __name__ == "__main__":
    build(ID, "特技は早寝",
          "👔面接で特技を聞かれ「早寝です」と答えたら、部長が枕を持って戻ってきたんだが…",
          "就活30社目、もうネタ切れで履歴書の特技欄に「早寝」と書いた。ふざけてるのかと言われ、部屋を出ていった部長が持って戻ってきたのは…",
          ["ちょこっと日和", "クスッと", "就活", "面接", "会社員", "創作", "Shorts"],
          CAST, CUTS,
          {"file": "nantoiukoto.mp3", "title": "なんということはない日常", "credit": "こおろぎ", "opentracks": 353, "page": "https://opentracks.com/bgm/detail/353"},
          None, "ms_laugh.png", ME, head="one", blur=False, credit="みんちりえ",
          cta={"text": "クスッとしたら\nチャンネル登録♪", "speech": "クスッとしたら、チャンネル登録してね！"})
