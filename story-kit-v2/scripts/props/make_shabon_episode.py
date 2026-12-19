"""「シャボン玉戦争」（shabon-chokotto-short）— ジワっと「違法駐車の対処法」型（開き直る迷惑な人→主人公の作戦 第1波・第2波→意外な結末）を手本に Claude が書いた。
背景はみんちりえ（公園）。上の帯は短いキーワード 1 行。
  .venv/bin/python scripts/props/make_shabon_episode.py
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from skatto import METAN, ZUNDA, B, P, S, build  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
ID = "shabon-chokotto-short"


def label(text, name, fill=(230, 40, 40), w=760):
    im = Image.new("RGBA", (w, 230), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, w - 10, 220], 40, fill=fill + (255,), outline=(255, 255, 255, 255), width=12)
    d.text((w // 2, 115), text, font=ImageFont.truetype(GOTH, 130), fill="white", anchor="mm")
    im.save(S / name)


label("第1波", "sb_wave1.png", fill=(40, 120, 230))
label("第2波", "sb_wave2.png", fill=(230, 40, 40))
# ジャンボシャボン玉：シャボン玉の絵を大きく 1 つ切り出す
sb = Image.open(S / "sb_syabondama.png").convert("RGBA")
bb = sb.getbbox(); sb = sb.crop(bb)
big = sb.crop((int(sb.width * 0.35), 0, sb.width, int(sb.height * 0.85)))
big.save(S / "sb_big.png")

ME, OJI, KID = "me", "oji", "kid"
CAST = {
    ME: {"spk": ZUNDA["normal"], "cap": "blue"},
    OJI: {"spk": ZUNDA["tsun"], "cap": "red", "speed": 1.4},
    KID: {"spk": METAN["ama"], "cap": "pink", "speed": 1.5},
}
BENCH = dict(bg="mc_small_playground_1.jpg", bgPos="30% 50%")
GAZ = dict(bg="mc_park_gazebo_bench_1.jpg", bgPos="55% 50%")
PLAY = dict(bg="mc_playground_1.jpg", bgPos="40% 50%")

CUTS = [
    dict(who=OJI, m="angry", text="ガキは\nあっち行け！", sp="ガキは、あっち行け！", L=[B("tj_angry.png")], **BENCH),
    dict(who=ME, m="calm", text="近所の公園の\n困ったおじさん", sp="近所の公園の、困ったおじさん", L=[B("tj_smile.png")], **BENCH),
    dict(who=ME, m="gloom", text="ベンチを毎日\n独り占めして", sp="ベンチを毎日、ひとりじめして", L=[B("tj_laugh.png")], **BENCH),
    dict(who=ME, m="shock", text="大声で電話して\n子どもを追い払う", sp="大声で電話して、子どもを追い払う", L=[B("tj_angry.png")], fx="spiralBlue"),
    dict(who=ME, m="calm", text="娘とベビーカーで\n休みたいだけなのに", sp="娘とベビーカーで、休みたいだけなのに", L=[B("bp_sad.png")], **PLAY),
    dict(who=ME, m="calm", text="少しだけ\n座らせてください", sp="少しだけ、座らせてください", L=[B("bp_smile.png", "l"), B("tj_smile.png", "r")], **BENCH),
    dict(who=OJI, m="smug", text="先に座ったもん\n勝ちだろうが", sp="先に座ったもん勝ちだろうが", L=[B("tj_laugh.png")], se="stupid3.mp3"),
    dict(who=ME, m="calm", text="…と開き直り", sp="…と、ひらきなおり", L=[B("tj_laugh.png")], fx="gloom"),
    dict(who=ME, m="smug", text="そこで\n作戦を考えた", sp="そこで、作戦を考えた", L=[B("bp_laugh.png")]),
    dict(who=ME, m="reveal", text="武器は100円の\nシャボン玉", sp="武器は、ひゃくえんのシャボン玉", L=[P("sb_syabondama.png", 820, 860)], flash=False),
    dict(who=ME, m="calm", text="ベンチの風上で\nひたすら吹く", sp="ベンチの風上で、ひたすら吹く", L=[P("sb_wave1.png", 760, 600), P("sb_syabondama.png", 1080, 760, anim="float")], se="kira2.mp3", **BENCH),
    dict(who=OJI, m="angry", text="なんだこれ！\nやめろ！", sp="なんだこれ！やめろ！", L=[B("tj_angry.png", "l"), P("sb_syabondama.png", 1000, 520, x=800)], **BENCH),
    dict(who=ME, m="calm", text="でも\nやめなかった", sp="でも、やめなかった", L=[B("bp_smile.png")], **BENCH),
    dict(who=ME, m="reveal", text="そして\nジャンボ作戦", sp="そして、ジャンボ作戦", L=[P("sb_wave2.png", 760, 600), P("sb_big.png", 1020, 700, anim="float")], fx="burstRed", se="gogogogo1.mp3"),
    dict(who=OJI, m="shock", text="電話の声が\n聞こえん！", sp="電話の声が、きこえん！", L=[B("tj_cry.png")], shot="face"),
    dict(who=ME, m="calm", text="すると子どもが\n集まってきた", sp="すると、子どもが集まってきた", L=[P("sb_boy.png", 980, 520, x=300), P("sb_girl.png", 1040, 520, x=780)], se="papa1.mp3", **PLAY),
    dict(who=KID, m="happy", text="すごーい！\nぼくもやる！", sp="すごーい！ぼくもやる！", L=[P("sb_boy.png", 940, 860, anim="hop")], **PLAY),
    dict(who=ME, m="calm", text="ベンチのまわりは\nシャボン玉だらけ", sp="ベンチのまわりは、シャボン玉だらけ", L=[P("sb_syabondama.png", 860, 900, anim="float")], **BENCH),
    dict(who=OJI, m="angry", text="もういい！\n帰る！", sp="もういい！かえる！", L=[B("tj_angry.png")], **BENCH),
    dict(who=ME, m="calm", text="これで平和に\nなったと思ったら", sp="これで平和に、なったと思ったら", L=[B("bp_laugh.png")], **BENCH),
    dict(who=ME, m="shock", text="翌日もベンチに\nおじさんがいた", sp="翌日もベンチに、おじさんがいた", L=[B("tj_smile.png")], **GAZ),
    dict(who=ME, m="reveal", text="手には\nシャボン玉セット", sp="手には、シャボン玉セット", L=[B("tj_smile.png", "l"), P("sb_syabondama.png", 1000, 520, x=800)], **GAZ),
    dict(who=OJI, m="calm", text="昨日のでかいの\nどうやるんだ", sp="昨日のでかいの、どうやるんだ", L=[B("tj_smile.png")], inton=0.9, **GAZ),
    dict(who=OJI, m="happy", text="来週\n孫が遊びに来るんだ", sp="来週、孫が遊びに来るんだ", L=[B("tj_laugh.png")], **GAZ),
    dict(who=ME, m="calm", text="…電話の相手は\nお孫さんだった", sp="…電話の相手は、おまごさんだった", L=[B("bp_smile.png")], se="papa1.mp3", **GAZ),
    dict(who=ME, m="happy", text="ジャンボの作り方を\n全部教えた", sp="ジャンボの作り方を、全部教えた", L=[B("bp_laugh.png", "l"), B("tj_laugh.png", "r")], **GAZ),
    dict(who=ME, m="calm", text="今ではベンチは\nシャボン玉教室", sp="今ではベンチは、シャボン玉教室", L=[B("tj_laugh.png", "l"), P("sb_girl.png", 1060, 480, x=800)], **PLAY),
    dict(who=OJI, m="smug", text="ほら、ガキども\n一列に並べ！", sp="ほら、ガキども、いちれつに並べ！", L=[B("tj_laugh.png")], **PLAY),
    dict(who=ME, m="smug", text="口の悪さだけは\n治らない", sp="口の悪さだけは、なおらない", L=[B("bp_laugh.png")], hold=0.3),
]

if __name__ == "__main__":
    build(ID, "シャボン玉戦争",
          "🫧公園のベンチを独り占めして「ガキはあっち行け！」と怒鳴るおじさんに、シャボン玉で対抗したら…",
          "公園のベンチを毎日独り占めして、大声の電話で子どもを追い払うおじさん。100円のシャボン玉で作戦を立てたら、思わぬ結末に…",
          ["ちょこっと日和", "スカッと", "ほっこり", "公園", "子育て", "シャボン玉", "創作", "Shorts"],
          CAST, CUTS,
          {"file": "dotabata.mp3", "title": "どたばたハプニング！", "credit": "MATSU", "opentracks": 4647, "page": "https://opentracks.com/bgm/detail/4647"},
          None, "bp_laugh.png", ME, head="one", blur=False, credit="みんちりえ",
          cta={"text": "クスッとしたら\nチャンネル登録♪", "speech": "クスッとしたら、チャンネル登録してね！"})
