"""「味噌汁戦争」（miso-chokotto-short）— ジワっと「揚げたてしか食べない夫に…」型
（わがままな要求→本人にやらせる→本人がハマりすぎる→第三者の一言でひっくり返る→オチ）を手本に Claude が書いた。
語り手は妻。背景は agy（Gemini）で作った朝の台所・乾物だらけの台所と、みんちりえの和室・台所。
  .venv/bin/python scripts/props/make_miso_episode.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from skatto import METAN, ZUNDA, B, P, S, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
ID = "miso-chokotto-short"

# 昆布（いらすとや風：濃い緑の帯、茶色いふち、白い粉）
im = Image.new("RGBA", (900, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle([40, 120, 860, 300], 60, fill=(52, 72, 48, 255), outline=(40, 30, 20, 255), width=8)
d.rounded_rectangle([80, 150, 820, 190], 20, fill=(78, 102, 70, 255))
for x, y in [(160, 240), (300, 210), (480, 260), (640, 225), (760, 255), (220, 270)]:
    d.ellipse([x - 9, y - 6, x + 9, y + 6], fill=(235, 235, 225, 255))
im.save(S / "ms3_konbu.png")
# 顆粒だしの袋（文字は 1 つ「だし」だけ大きく）
im = Image.new("RGBA", (620, 820), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.polygon([(70, 90), (550, 90), (580, 780), (40, 780)], fill=(230, 160, 40, 255), outline=(110, 60, 20, 255))
d.line([(70, 90), (550, 90), (580, 780), (40, 780), (70, 90)], fill=(110, 60, 20, 255), width=8)
d.rectangle([60, 60, 560, 110], fill=(200, 60, 40, 255), outline=(110, 40, 20, 255), width=6)
d.ellipse([140, 200, 480, 540], fill=(255, 245, 220, 255), outline=(110, 60, 20, 255), width=6)
d.text((310, 370), "だし", font=ImageFont.truetype(GOTH, 130), fill=(200, 50, 30, 255), anchor="mm")
d.text((310, 650), "顆粒", font=ImageFont.truetype(GOTH, 110), fill=(255, 255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(110, 40, 20, 255))
im.save(S / "ms3_kanryu.png")
# 擬音「ズズッ」
w = Image.new("RGBA", (900, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(w)
d.text((450, 180), "ズズッ…", font=ImageFont.truetype(GOTH, 180), fill=(255, 255, 255, 255), anchor="mm", stroke_width=16, stroke_fill=(40, 40, 40, 255))
w.save(S / "ms3_zuzu.png")

ME, OTTO, GIBO = "me", "otto", "gibo"
CAST = {
    ME: {"spk": METAN["normal"], "cap": "pink"},
    OTTO: {"spk": ZUNDA["normal"], "cap": "green"},
    GIBO: {"spk": METAN["ama"], "cap": "orange", "pitch": -0.05},
}
ASA = dict(bg="ag_daidokoro_asa.jpg", bgPos="50% 60%")
KAN = dict(bg="ag_daidokoro_kanbutsu.jpg", bgPos="50% 55%")
WA = dict(bg="mc_single_room3_1.jpg", bgPos="40% 50%")

CUTS = [
    dict(who=OTTO, m="angry", text="この味噌汁\nダシが死んでる", sp="この味噌汁、ダシが死んでる", L=[B("ot_angry.png", bust=True), P("ms3_zuzu.png", 700, 520, x=330, anim="shake")], **ASA),
    dict(who=OTTO, m="smug", text="ダシは昆布と\nかつおで取れよ", sp="ダシは、昆布とかつおで取れよ", L=[B("ot_angry.png", bust=True)]),
    dict(who=ME, m="calm", text="結婚3年目\n夫は口だけ番長", sp="結婚さんねんめ。夫は、口だけ番長", L=[B("tz_think.png")], **ASA),
    dict(who=ME, m="angry", text="朝6時に起きて\n作ってるのに", sp="朝ろくじに起きて、作ってるのに", L=[B("tz_angry.png")], fx="burstRed"),
    dict(who=ME, m="reveal", text="…そうだ", sp="…そうだ", L=[B("tz_idea.png")], se="kira2.mp3"),
    dict(who=ME, m="smug", text="じゃあ明日から\nダシ係はあなたね", sp="じゃあ明日から、ダシ係は、あなたね", L=[B("tz_laugh.png")], fx="burstYellow"),
    dict(who=OTTO, m="shock", text="えっ\nおれが？", sp="えっ、おれが？", L=[B("ot_cry.png", bust=True)]),
    dict(who=ME, m="calm", text="翌朝5時\n昆布を水に漬ける夫", sp="翌朝ごじ。昆布を水に漬ける夫", L=[P("ms3_konbu.png", 820, 900)], **ASA),
    dict(who=OTTO, m="gloom", text="眠い…\nあと30分待つの？", sp="ねむい…あとさんじっぷん待つの？", L=[B("ot_cry.png", bust=True)], **ASA),
    dict(who=ME, m="calm", text="3日でやめると\n思っていた", sp="みっかでやめると、思っていた", L=[B("tz_smile.png")], **ASA),
    dict(who=ME, m="shock", text="1週間後\n台所がこうなった", sp="いっしゅうかんご、台所がこうなった", L=[], se="gogogogo1.mp3", **KAN),
    dict(who=OTTO, m="smug", text="今日は干し椎茸と\n煮干しの合わせ", sp="今日は、ほししいたけと、にぼしの合わせ", L=[B("ot_laugh.png", "l", bust=True), P("ot2_shiitake.png", 760, 400, x=800, anim="float")], **KAN),
    dict(who=OTTO, m="happy", text="昆布は\n60度で1時間だ", sp="こんぶは、ろくじゅうどで、いちじかんだ", L=[B("ot_laugh.png", bust=True)], fx="sparkle"),
    dict(who=ME, m="shock", text="ハマりすぎ…", sp="ハマりすぎ…", L=[B("tz_surprise.png")], se="stupid3.mp3"),
    dict(who=ME, m="calm", text="給料日には\n利尻昆布まで登場", sp="給料日には、りしりこんぶまで登場", L=[P("ms3_konbu.png", 880, 860, anim="float")], **KAN),
    dict(who=OTTO, m="smug", text="母さんの味に\nやっと近づいた", sp="母さんの味に、やっと近づいた", L=[B("ot_smile.png", bust=True)], **WA),
    dict(who=ME, m="calm", text="そこへ\n義母から電話", sp="そこへ、義母から電話", L=[B("gb_smile.png", bust=True)], se="papa1.mp3", **WA),
    dict(who=OTTO, m="happy", text="母さん！おれも\nダシ取ってる！", sp="かあさん！おれもダシとってる！", L=[B("ot_laugh.png", bust=True)], **WA),
    dict(who=GIBO, m="calm", text="ダシなんて\n取ってたの？", sp="あら、ダシなんて取ってたの？", L=[B("gb_laugh.png", bust=True)], **WA),
    dict(who=GIBO, m="happy", text="うちは昔から\n顆粒だしよ", sp="うちは昔から、かりゅうだしよ", L=[P("ms3_kanryu.png", 620, 860)], fx="burstYellow", se="tsukkomi-1.mp3"),
    dict(who=OTTO, m="shock", text="え…", sp="え…", L=[B("ot_cry.png", bust=True)], fx="spiral", hold=0.3),
    dict(who=GIBO, m="happy", text="あんた昔\nこの味が一番って", sp="あんた昔、この味が一番って", L=[B("gb_laugh.png", bust=True)], **WA),
    dict(who=ME, m="calm", text="夫は\n膝から崩れ落ちた", sp="夫は、ひざから崩れ落ちた", L=[B("ot_cry.png", bust=True)], fx="gloom"),
    dict(who=ME, m="calm", text="次の朝\n台所に行くと", sp="次の朝、台所に行くと", L=[], **KAN),
    dict(who=OTTO, m="calm", text="昆布の水出し\n仕込んどいた", sp="昆布の水出し、仕込んどいた", L=[B("ot_smile.png", bust=True)], **ASA),
    dict(who=OTTO, m="smug", text="もう顆粒には\n戻れない体だ", sp="もう顆粒には、戻れない体だ", L=[B("ot_laugh.png", bust=True)], fx="burstRed"),
    dict(who=ME, m="happy", text="ダシ係は\n一生あなたね", sp="ダシ係は、一生あなたね", L=[B("tz_laugh.png")], **ASA),
    dict(who=ME, m="smug", text="私は\n30分長く寝ている", sp="わたしは、さんじっぷん長く寝ている", L=[B("tz_smile.png")], hold=0.3),
]

if __name__ == "__main__":
    build(ID, "味噌汁戦争",
          "🥢「ダシから取れよ」と文句を言う夫に、ダシ係を任せてみたら…",
          "「この味噌汁、ダシが死んでる」と文句ばかりの夫。それなら明日からダシ係はあなたね、と任せてみたら、夫は思わぬ方向に…",
          ["ちょこっと日和", "クスッと", "夫婦", "味噌汁", "だし", "義母", "創作", "Shorts"],
          CAST, CUTS,
          {"file": "crazy-cooking.mp3", "title": "クレイジークッキング", "credit": "稿屋 隆", "opentracks": 95, "page": "https://opentracks.com/bgm/detail/95"},
          None, "tz_laugh.png", ME, head="one", blur=False, credit="みんちりえ",
          cta={"text": "クスッとしたら\nチャンネル登録♪", "speech": "クスッとしたら、チャンネル登録してね！"})
