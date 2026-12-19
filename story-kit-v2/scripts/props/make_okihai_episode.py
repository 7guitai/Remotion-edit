"""「置き配泥棒」（okihai-chokotto-short）— ジワっと「勧誘の撃退法」型（困った出来事が続く→罠→意外な犯人→オチ）を手本に Claude が書いた。
背景はみんちりえ（写実系）をくっきりのまま使う。上の帯は短いキーワード 1 行（head one）。
  .venv/bin/python scripts/props/make_okihai_episode.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from skatto import METAN, ZUNDA, B, P, S, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
FUDE = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
F = lambda p, s: ImageFont.truetype(p, s)
ID = "okihai-chokotto-short"


def memo(lines, name, color=(255, 250, 215), font=FUDE, size=84, w=820):
    h = 90 + len(lines) * (size + 40)
    m = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(m)
    d.rectangle([10, 10, w - 10, h - 10], fill=color + (255,), outline=(150, 130, 70, 255), width=6)
    d.rectangle([w // 2 - 90, 0, w // 2 + 90, 40], fill=(230, 210, 150, 200))  # テープ
    for i, s in enumerate(lines):
        d.text((60, 60 + i * (size + 40)), s, font=F(font, size), fill=(30, 30, 30, 255))
    m.save(S / name)


memo(["この箱は", "見張っています"], "ok_memo1.png", color=(255, 255, 255), font=GOTH, size=90)
memo(["毎日カップ麺じゃ", "体こわすよ", "　　　　　１階より"], "ok_memo2.png", size=78, w=900)
# 鍋と肉じゃが：鍋の上に肉じゃがの皿をのせた 1 枚
nabe = Image.open(S / "ok_nabe.png").convert("RGBA")
nk = Image.open(S / "ok_nikujaga.png").convert("RGBA"); nk.thumbnail((520, 520))
im = Image.new("RGBA", (760, 900), (0, 0, 0, 0)); nb = nabe.copy(); nb.thumbnail((700, 700))
im.paste(nb, ((760 - nb.width) // 2, 900 - nb.height), nb); im.paste(nk, ((760 - nk.width) // 2, 40), nk)
im.save(S / "ok_nabe2.png")

ME, TOMI, DRV = "me", "tomi", "drv"
CAST = {
    ME: {"spk": ZUNDA["normal"], "cap": "blue"},
    TOMI: {"spk": METAN["ama"], "cap": "pink", "speed": 1.4},
    DRV: {"spk": METAN["normal"], "cap": "green"},
}
ANGRY = {"spk": ZUNDA["tsun"], "cap": "red"}
CAST["me_t"] = ANGRY
HALL = dict(bg="mc_apartment_hallway_1.jpg", bgPos="62% 50%")
ROOM = dict(bg="mc_cluttered_room_1.jpg", bgPos="40% 50%")
CORR = dict(bg="ag_corridor.jpg", bgPos="50% 60%")
APT = dict(bg="mc_apartment_1.jpg", bgPos="45% 50%")
TATAMI = dict(bg="mc_retro_living_1.jpg", bgPos="50% 50%")

CUTS = [
    dict(who=ME, m="shock", text="置き配が\n3回連続で消えた", sp="置き配が、さんかい連続で消えた", L=[B("hr_shock.png")], **HALL),
    dict(who=ME, m="calm", text="一人暮らしを\n始めて半年", L=[B("hr_smile.png")], **ROOM),
    dict(who=ME, m="calm", text="1回目は\nカップ麺1箱", sp="いっかいめは、カップめん、ひとはこ", L=[B("hr_think.png", "l"), P("ok_cup.png", 1050, 420, x=790)], se="papa1.mp3", **ROOM),
    dict(who=ME, m="shock", text="2回目は\nお米10キロ", sp="にかいめは、おこめ、じゅっキロ", L=[B("hr_surprise.png", "l"), P("ok_kome.png", 1050, 440, x=790)], **ROOM),
    dict(who=ME, m="shock", text="3回目は\nトイレットペーパー", sp="さんかいめは、トイレットペーパー", L=[B("hr_shock.png", "l"), P("ok_toilet.png", 1050, 440, x=790)], fx="spiralBlue"),
    dict(who=ME, m="gloom", text="全部\n生活必需品だ…", sp="ぜんぶ、生活必需品だ…", L=[B("hr_cry.png")]),
    dict(who=DRV, m="calm", text="確かに\n置きましたよ", L=[P("ok_haitatsu.png", 1000, 900)], **HALL),
    dict(who=DRV, m="calm", text="写真も\n残ってますし", L=[P("ok_haitatsu.png", 1000, 900)], se="correct2.mp3", **HALL),
    dict(who=ME, m="reveal", text="犯人は\nアパートの誰か", sp="犯人は、このアパートの誰か", L=[B("hr_angry.png")], **APT),
    dict(who=ME, m="smug", text="そこで\n罠をしかけた", sp="そこで、わなを、しかけた", L=[B("hr_niyari.png")]),
    dict(who=ME, m="calm", text="空き箱に\n紙を1枚入れて", sp="空き箱に、紙をいちまい入れて", L=[B("hr_niyari.png", "l")], bgPos="50% 70%", bg="ag_corridor.jpg"),
    dict(who=ME, m="reveal", text="「この箱は\n見張っています」", sp="この箱は、見張っています", L=[P("ok_memo1.png", 840, 860)], flash=False),
    dict(who=ME, m="calm", text="翌朝\nドアを開けると", sp="翌朝、ドアを開けると", L=[B("hr_kangaechu.png", "l")], se="papa1.mp3", **CORR),
    dict(who=ME, m="shock", text="箱の横に\n鍋が置いてある", sp="箱の横に、なべが置いてある", L=[B("hr_surprise.png", "l"), P("ok_nabe2.png", 1100, 470, x=820)], **CORR),
    dict(who=ME, m="calm", text="中身は…\n肉じゃが！？", sp="中身は…にくじゃが！？", L=[P("ok_nikujaga.png", 900, 820)], se="surprise1.mp3"),
    dict(who=TOMI, m="calm", text="毎日カップ麺じゃ\n体こわすよ", sp="毎日カップめんじゃ、体こわすよ", L=[P("ok_memo2.png", 860, 900)], se="papa1.mp3"),
    dict(who=ME, m="reveal", text="１階…？\nまさか", sp="いっかい…？まさか", L=[B("hr_idea.png")], **APT),
    dict(who=ME, m="calm", text="1階に住む\n大家のトミさん", sp="いっかいに住む、大家のトミさん", L=[B("oba_smile.png")], **TATAMI),
    dict(who=TOMI, m="smug", text="あら\nバレちゃった？", sp="あら、バレちゃった？", L=[B("oba_tehe.png")], **TATAMI),
    dict(who="me_t", m="angry", text="僕の荷物\n返してください！", sp="ぼくの荷物、返してください！", L=[B("hr_angry.png", "l"), B("oba_tehe.png", "r")], **TATAMI),
    dict(who=TOMI, m="happy", text="カップ麺は\n押し入れにあるよ", sp="カップめんは、押し入れにあるよ", L=[B("oba_laugh.png", "l"), P("ok_cup.png", 1050, 420, x=790)], **TATAMI),
    dict(who=TOMI, m="happy", text="お米は炊いて\n冷凍しといた", sp="おこめは炊いて、冷凍しといた", L=[B("oba_laugh.png", "l"), P("ok_kome.png", 1050, 440, x=790)], **TATAMI),
    dict(who=ME, m="calm", text="…トイレット\nペーパーは？", sp="…トイレットペーパーは？", L=[B("hr_question.png")], se="stupid3.mp3", **TATAMI),
    dict(who=TOMI, m="smug", text="共用トイレに\n補充しといた♪", sp="共用トイレに、補充しといた", L=[B("oba_tehe.png", "l"), P("ok_toilet.png", 1050, 440, x=790)]),
    dict(who="me_t", m="angry", text="それはもう\nただの泥棒です！", sp="それはもう、ただのどろぼうです！", L=[B("hr_angry.png")]),
    dict(who=TOMI, m="calm", text="だってあんた\n痩せてく一方だもの", sp="だってあんた、やせてく一方だもの", L=[B("oba_think.png")], **TATAMI),
    dict(who=TOMI, m="happy", text="今夜から\nうちで食べな", sp="今夜から、うちで食べな", L=[B("oba_smile.png")], **TATAMI),
    dict(who=ME, m="calm", text="…断れなかった", sp="…ことわれなかった", L=[B("hr_tehe.png")], se="papa1.mp3", **TATAMI),
    dict(who=ME, m="happy", text="今では毎晩\n大家さんちで夕飯", sp="今では毎晩、大家さんちで夕飯", L=[B("hr_laugh.png", "l"), B("oba_laugh.png", "r")], **TATAMI),
    dict(who=ME, m="smug", text="食費が\n月2万円浮いた", sp="食費が、つきにまんえん浮いた", L=[B("hr_niyari.png")], hold=0.3),
]

if __name__ == "__main__":
    build(ID, "置き配泥棒",
          "📦置き配が3回連続で消えたので、罠をしかけたら…",
          "置き配が3回連続で消えた。カップ麺、お米、トイレットペーパー。犯人をあぶり出すため、空き箱に紙を1枚入れて置いてみたら…",
          ["ちょこっと日和", "スカッと", "ほっこり", "置き配", "一人暮らし", "大家さん", "創作", "Shorts"],
          CAST, CUTS,
          {"file": "honwaka-puppu.mp3", "title": "ほんわかぷっぷー", "credit": "もっぴーさうんど", "opentracks": 1854, "page": "https://opentracks.com/bgm/detail/1854"},
          None, "hr_laugh.png", ME, head="one", blur=False, credit="みんちりえ",
          cta={"text": "クスッとしたら\nチャンネル登録♪", "speech": "クスッとしたら、チャンネル登録してね！"})
