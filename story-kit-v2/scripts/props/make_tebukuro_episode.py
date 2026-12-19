"""「白い手袋」（tebukuro-chokotto-short）— ジワっと「厳しいトメが…」型（義実家でいびる姑→嫁の隠れた本職→思わぬ物が出てくる→オチ）を手本に Claude が書いた。
背景は agy（Gemini）で作った正月の玄関と、みんちりえ。上の帯は短いキーワード 1 行。
  .venv/bin/python scripts/props/make_tebukuro_episode.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from skatto import METAN, ZUNDA, B, P, S, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
ID = "tebukuro-chokotto-short"


def glove(name, dirty=False):
    """白い手袋（人差し指を立てた形）。dirty=True で指先が黒い"""
    im = Image.new("RGBA", (520, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    o = (120, 100, 80, 255); w = (252, 252, 250, 255)
    d.rounded_rectangle([130, 300, 430, 620], 90, fill=w, outline=o, width=8)   # 手のひら
    d.rounded_rectangle([200, 40, 290, 380], 45, fill=w, outline=o, width=8)    # 人差し指
    for x in (300, 360):
        d.rounded_rectangle([x - 10, 250, x + 60, 420], 35, fill=w, outline=o, width=8)
    d.rounded_rectangle([70, 380, 200, 470], 45, fill=w, outline=o, width=8)    # 親指
    d.rectangle([150, 600, 410, 690], fill=(235, 235, 230, 255), outline=o, width=8)
    if dirty:
        d.rounded_rectangle([206, 46, 284, 140], 38, fill=(40, 35, 30, 255))
    im.save(S / name)


# へそくりの封筒（1万円札がのぞく）
fu = Image.new("RGBA", (760, 620), (0, 0, 0, 0)); d = ImageDraw.Draw(fu)
for i in range(4):
    d.rectangle([150 + i * 18, 40 + i * 10, 610 + i * 18, 300 + i * 10], fill=(214, 200, 160, 255), outline=(110, 90, 50, 255), width=5)
    d.text((380 + i * 18, 170 + i * 10), "10000", font=ImageFont.truetype(GOTH, 90), fill=(120, 95, 60, 255), anchor="mm")
d.rounded_rectangle([60, 220, 700, 600], 20, fill=(196, 150, 90, 255), outline=(110, 75, 35, 255), width=8)
d.text((380, 420), "ヒミツ", font=ImageFont.truetype(GOTH, 130), fill=(90, 50, 20, 255), anchor="mm")
fu.save(S / "tm2_futo.png")
glove("tm2_glove.png")
glove("tm2_glove_dirty.png", dirty=True)

ME, TOME, TOU = "me", "tome", "tou"
CAST = {
    ME: {"spk": METAN["normal"], "cap": "pink"},
    TOME: {"spk": METAN["tsun"], "cap": "green", "speed": 1.4},
    TOU: {"spk": ZUNDA["normal"], "cap": "blue", "speed": 1.4, "pitch": -0.04},
}
GEN = dict(bg="ag_genkan.jpg", bgPos="50% 60%")
WASHI = dict(bg="mc_tatami_tv_1.jpg", bgPos="100% 50%")
KIT = dict(bg="mc_island_kitchen_1.jpg", bgPos="50% 50%")
ROU = dict(bg="mc_japanese_corridor_1.jpg", bgPos="50% 50%")

CUTS = [
    dict(who=TOME, m="smug", text="嫁の掃除は\n私がチェックするわ", sp="嫁の掃除は、私がチェックするわ", L=[B("tm_laugh.png", "l"), P("tm2_glove.png", 1000, 360, x=800)], **GEN),
    dict(who=ME, m="calm", text="年末\n義実家の大掃除", sp="年末、ぎじっかの大掃除", L=[B("iz_smile.png", bust=True)], **GEN),
    dict(who=ME, m="calm", text="トメは白い手袋で\nサッシをなぞる人", sp="トメは白い手袋で、サッシをなぞる人", L=[B("tm_smile.png", "l"), P("tm2_glove.png", 1000, 360, x=800)], **ROU),
    dict(who=TOME, m="angry", text="ほら\n真っ黒じゃない", sp="ほら、まっくろじゃない", L=[P("tm2_glove_dirty.png", 820, 620)], fx="burstRed"),
    dict(who=ME, m="smug", text="でも私には\n秘密がある", sp="でも私には、秘密がある", L=[B("iz_laugh.png", bust=True)]),
    dict(who=ME, m="reveal", text="本職は掃除の\nプロなのだ", sp="本職は、掃除のプロなのだ", L=[B("iz_laugh.png", "l", bust=True), P("tm2_dougu.png", 1040, 460, x=800)], fx="shuchu"),
    dict(who=TOME, m="calm", text="そんなに道具を\n持ってきて何よ", sp="そんなに道具を持ってきて、何よ", L=[B("tm_question.png")], **WASHI),
    dict(who=ME, m="happy", text="まずは窓\n15分で終了", sp="まずは窓。じゅうごふんで終了", L=[B("iz_smile.png", bust=True)], fx="sparkle", **WASHI),
    dict(who=TOME, m="shock", text="…白い\n手袋が白い", sp="…白い。手袋が白い", L=[B("tm_shock.png", "l"), P("tm2_glove.png", 1000, 360, x=800)], **WASHI),
    dict(who=TOME, m="smug", text="じゃあ\n換気扇は？", sp="じゃあ、かんきせんは？", L=[B("tm_tehe.png")], **KIT),
    dict(who=ME, m="calm", text="油汚れは\nお湯につけ置き", sp="油汚れは、お湯につけおき", L=[B("iz_smile.png", bust=True)], se="papa1.mp3", **KIT),
    dict(who=TOME, m="shock", text="…ピカピカ", sp="…ピカピカ", L=[B("tm_surprise.png")], fx="sparkle"),
    dict(who=TOME, m="smug", text="エアコンの中は\nさすがに無理よね", sp="エアコンの中は、さすがに無理よね", L=[B("tm_laugh.png")], **WASHI),
    dict(who=ME, m="smug", text="分解します", sp="分解します", L=[B("iz_laugh.png", "l", bust=True), P("tm2_eakon.png", 1040, 460, x=800)], **WASHI),
    dict(who=TOU, m="shock", text="ちょ、ちょっと\n待って！", sp="ちょ、ちょっと待って！", L=[B("kc_shock.png")], **WASHI),
    dict(who=ME, m="calm", text="義父がなぜか\nあせっている", sp="義父が、なぜか、あせっている", L=[B("kc_surprise.png")], fx="spiralBlue"),
    dict(who=ME, m="reveal", text="フィルターの奥から\n封筒が出てきた", sp="フィルターの奥から、封筒が出てきた", L=[P("tm2_futo.png", 820, 640)]),
    dict(who=ME, m="shock", text="中身は\n1万円札が30枚", sp="中身は、いちまんえんさつが、さんじゅうまい", L=[P("tm2_futo.png", 820, 640)], fx="burstYellow"),
    dict(who=TOME, m="angry", text="あなた！\nこれは何！？", sp="あなた！これは何！？", L=[B("tm_angry.png", "l"), B("kc_shock.png", "r")], **WASHI),
    dict(who=TOU, m="cry", text="釣り竿を\n買うつもりで…", sp="つりざおを、買うつもりで…", L=[B("kc_think.png")]),
    dict(who=TOME, m="angry", text="全額\n没収です！", sp="全額、没収です！", L=[B("tm_angry.png")], fx="burstRed"),
    dict(who=TOU, m="gloom", text="そんなぁ…", sp="そんなぁ…", L=[B("kc_think.png")]),
    dict(who=TOME, m="calm", text="…あなた\n掃除うまいのね", sp="…あなた、掃除うまいのね", L=[B("tm_smile.png")], inton=0.9, **WASHI),
    dict(who=TOME, m="happy", text="来年も\nお願いできる？", sp="来年も、お願いできる？", L=[B("tm_heart.png")], **WASHI),
    dict(who=ME, m="smug", text="はい\n料金は3万円です", sp="はい。料金は、さんまんえんです", L=[B("iz_laugh.png", bust=True)], se="chan-chan1.mp3"),
    dict(who=TOME, m="smug", text="払うわ\nこの封筒から", sp="払うわ。この封筒から", L=[B("tm_laugh.png", "l"), P("tm2_futo.png", 1000, 420, x=800)], **WASHI),
    dict(who=TOU, m="shock", text="それ僕の\nへそくり！", sp="それ、ぼくのへそくり！", L=[B("kc_shock.png")], hold=0.3, fx="spiralBlue"),
]

if __name__ == "__main__":
    build(ID, "白い手袋",
          "🧤年末、義実家の大掃除で「嫁の掃除は私がチェックするわ」と白い手袋をはめたトメ。本職の私が本気を出したら…",
          "年末の義実家の大掃除。白い手袋でサッシをなぞってはダメ出しするトメ。でも私の本職は掃除のプロ。本気を出したら、エアコンの奥から思わぬ物が…",
          ["ちょこっと日和", "スカッと", "クスッと", "義実家", "トメ", "大掃除", "創作", "Shorts"],
          CAST, CUTS,
          {"file": "harachame.mp3", "title": "パーティーはハチャメチャ大騒ぎ", "credit": "スエノブ", "opentracks": 7120, "page": "https://opentracks.com/bgm/detail/7120"},
          None, "iz_laugh.png", ME, head="one", blur=False, credit="みんちりえ",
          cta={"text": "スカッとしたら\nチャンネル登録♪", "speech": "スカッとしたら、チャンネル登録してね！"})
