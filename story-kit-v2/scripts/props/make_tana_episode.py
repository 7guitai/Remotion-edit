"""「【誤解】毎朝、私の棚だけ崩していく先輩」（chokotto v2 の試作）の台本 JSON を作る。

  .venv/bin/python scripts/props/make_tana_episode.py   → src/episodes/tana-kuzushi-chokotto-short.json

台本の下書きは Gemini（agy-ask）、Claude が手直し（字幕 15 字以内・真相 4 割の位置・最後の一言が頭にループ）。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "tana-kuzushi-chokotto-short"

M, T, K = "red", "blue", "green"  # ミサキ（ナレーター兼）・田村先輩・店長
HIMARI = 14
TAMURA, TAMURA_SOFT = 82, 13  # 青山龍星 不機嫌 / ノーマル
TENCHO = 53  # 麒ヶ島宗麟


def bust(src, x=540, y=640, w=1000, **kw):
    return {"src": src, "x": x, "y": y, "w": w, **kw}


def se(file, at=0.0, volume=0.6):
    return {"file": file, "at": at, "volume": volume}


def cut(text, speech, cap, layers, bg="bg_super.jpg", speaker=None, **kw):
    c = {"type": "story", "cap": cap, "text": text, "speech": speech, "seconds": 1.5, "bg": bg, "layers": layers}
    if speaker is not None:
        c["speaker"] = speaker
    c.update(kw)
    return c


STAND = lambda src, **kw: {"src": src, "x": 540, "y": 820, "w": 980, "outline": False, **kw}

slides = [
    # 0：0 秒目から完成画面。怒るミサキ＋集中線＋怒りマーク
    cut("先輩！また\n棚を崩したでしょ！", "せんぱい！また、たなをくずしたでしょ！", M,
        [bust("misaki_angry.png", w=1060, y=600, anim="shake")],
        fx="shuchu", fxColor="#e8121e", marks=[{"type": "anger", "x": 860, "y": 760, "size": 150}],
        se=se("text-impact3.mp3", 0, 0.7), zoom="in"),
    cut("新商品の棚は\n私が任されてるのに", "新商品のたなは、わたしが任されてるのに。", M,
        [STAND("tokusetsu_full.png"), bust("misaki_smile.png", x=250, y=1150, w=560, at=0.3, enter="rise")],
        se=se("kira2.mp3", 0.1, 0.5)),
    cut("毎朝ピシッと\n角までそろえてる", "毎朝ピシッと、かどまでそろえてる。", M,
        [bust("misaki_laugh.png", anim="hop")], fx="sparkle",
        marks=[{"type": "sparkle", "x": 200, "y": 760, "size": 110}]),
    cut("なのに無愛想な\n田村先輩が", "なのに、ぶあいそうな、たむら先輩が。", M,
        [bust("tamura_think.png", w=1040, enter="slideR", anim="none")],
        fx="gloom", se=se("don-1.mp3", 0, 0.5)),
    cut("真ん中から\n２個だけ抜いていく", "まんなかから、にこだけ、ぬいていく。", M,
        [STAND("tokusetsu_gap.png"), {"src": "box_pair.png", "x": 320, "y": 700, "w": 320, "at": 0.2, "enter": "slideL", "anim": "float", "outline": True}],
        bgBlur=True, se=se("tsukkomi-1.mp3", 0.2, 0.7)),
    cut("しかも\nこれで３日連続！", "しかも、これで、みっか連続！", M,
        [bust("misaki_angry.png", anim="shake")], fx="burstRed", camera="shake",
        marks=[{"type": "anger", "x": 850, "y": 780, "size": 140}, {"type": "anger", "x": 230, "y": 900, "size": 100, "at": 0.3}],
        se=se("shock1.mp3", 0, 0.5)),
    cut("もう我慢できない！", "もう、がまんできない！", M,
        [bust("misaki_angry.png", x=700, w=900, flip=True), bust("tamura_think.png", x=240, y=900, w=620, anim="none")],
        fx="shuchu", fxColor="#2b2b2b", se=se("papa1.mp3", 0, 0.6)),
    cut("私の並べ方\nダメなんですか！？", "わたしのならべかた、だめなんですか！？", M,
        [bust("misaki_cry.png", anim="shake")],
        marks=[{"type": "exclaim", "x": 880, "y": 760, "size": 170}], se=se("surprise1.mp3", 0, 0.5)),
    cut("…いや\n別に", "いや、べつに。", T,
        [bust("tamura_think.png", w=1060, anim="none")], bg="bg_super.jpg", bgBlur=True,
        speaker=TAMURA, se=se("flee1.mp3", 0.4, 0.5), zoom="out"),
    cut("なにそれ！\n嫌がらせ！？", "なにそれ！いやがらせ！？", M,
        [bust("misaki_cry.png", anim="shake")], fx="gloom",
        marks=[{"type": "gloomLines", "x": 270, "y": 820, "size": 120}], se=se("shock2.mp3", 0, 0.5)),
    cut("ミサキさん\nちょっと来てごらん", "ミサキさん、ちょっと来てごらん。", K,
        [{"src": "tencho.png", "x": 540, "y": 560, "w": 640, "enter": "slideL", "anim": "bob"}],
        speaker=TENCHO, se=se("chan-chan1.mp3", 0, 0.4)),
    cut("え…お客さんが\nあの隙間から！", "え、お客さんが、あのすきまから！", M,
        [STAND("tokusetsu_gap.png", w=900, x=600), {"src": "kyaku_woman.png", "x": 230, "y": 700, "w": 560, "enter": "slideL", "anim": "bob"},
         bust("misaki_surprise.png", x=860, y=1180, w=480, at=0.4, enter="pop")],
        marks=[{"type": "shock", "x": 860, "y": 1160, "size": 110, "at": 0.5}], se=se("surprise1.mp3", 0.4, 0.5)),
    cut("次々とカゴに\n入れていく！", "つぎつぎと、カゴに入れていく！", M,
        [{"src": "kyaku_woman.png", "x": 540, "y": 560, "w": 780, "anim": "hop", "flip": True}], fx="burstYellow",
        se=se("papa1.mp3", 0.1, 0.5)),
    # 13：真相（ここで BGM 切り替え）
    cut("棚が完璧すぎるとね", "たなが、かんぺきすぎるとね。", K,
        [{"src": "tencho.png", "x": 540, "y": 560, "w": 700, "anim": "nod"}], fx="sparkle",
        speaker=TENCHO, se=se("correct2.mp3", 0, 0.5), zoom="in"),
    cut("お客さんは\n手を出しにくいんだ", "お客さんは、手を出しにくいんだ。", K,
        [STAND("tokusetsu_full.png"), {"src": "kyaku_woman.png", "x": 860, "y": 1000, "w": 420, "anim": "sway"}],
        marks=[{"type": "sweat", "x": 920, "y": 1040, "size": 80}], speaker=TENCHO),
    cut("だから毎朝\nわざと抜いてたんだ", "だから毎朝、わざとぬいてたんだ。", K,
        [bust("tamura_smile.png", w=1040, anim="breathe")], fx="sparkle",
        marks=[{"type": "sparkle", "x": 860, "y": 800, "size": 120}], speaker=TENCHO, se=se("kira2.mp3", 0, 0.5)),
    cut("最初の１個を\n取りやすくね", "さいしょのいっこを、取りやすくね。", K,
        [STAND("tokusetsu_gap.png"), {"src": "box_pair.png", "x": 540, "y": 640, "w": 300, "anim": "float"}],
        bgColor="#fff3d6", bg=None, speaker=TENCHO),
    cut("えっ…\n私のために！？", "えっ、わたしのために！？", M,
        [bust("misaki_surprise.png", w=1060)], fx="shuchu", fxColor="#1a4fd6", camera="shake",
        marks=[{"type": "shock", "x": 540, "y": 640, "size": 160}], se=se("shock1.mp3", 0, 0.45)),
    cut("初日は１個も\n売れなかったっけ…", "しょにちは、いっこも、売れなかったっけ。", M,
        [STAND("tokusetsu_full.png", w=900), bust("misaki_cry.png", x=240, y=1180, w=480)], past=True),
    cut("私、なんてことを\n言ったの…！", "わたし、なんてことを、言ったの！", M,
        [bust("misaki_aseri.png", anim="shake")], fx="gloom",
        marks=[{"type": "sweat", "x": 870, "y": 820, "size": 110}, {"type": "blush", "x": 540, "y": 1110, "size": 300}],
        se=se("stupid3.mp3", 0, 0.5)),
    cut("先輩！さっきは\nごめんなさい！", "せんぱい！さっきは、ごめんなさい！", M,
        [bust("misaki_cry.png", x=330, y=780, w=760, rot=-8), bust("tamura_question.png", x=820, y=820, w=620, at=0.3, enter="slideR")],
        bg="bg_backyard.jpg", se=se("tsukkomi-1.mp3", 0, 0.6)),
    cut("…別に\n気にしてない", "べつに、きにしてない。", T,
        [bust("tamura_think.png", w=1040, anim="none")], bg="bg_backyard.jpg",
        marks=[{"type": "blush", "x": 540, "y": 1120, "size": 330, "at": 0.5}], speaker=TAMURA_SOFT, zoom="in"),
    cut("お前の棚\nきれいすぎるんだよ", "おまえのたな、きれいすぎるんだよ。", T,
        [bust("tamura_smile.png", w=1040)], bg="bg_backyard.jpg", bgBlur=True,
        speaker=TAMURA_SOFT, se=se("heart2.mp3", 0.2, 0.5)),
    cut("誰かが最初に\n崩してやらないと", "誰かが最初に、くずしてやらないと。", T,
        [bust("tamura_think.png", x=380, w=860, anim="none"), STAND("tokusetsu_full.png", x=820, y=1150, w=520)],
        bg="bg_backyard.jpg", speaker=TAMURA_SOFT),
    cut("頑張りが\nもったいないだろ", "がんばりが、もったいないだろ。", T,
        [bust("tamura_smile.png", x=330, w=760), bust("misaki_laugh.png", x=800, y=760, w=640, at=0.4, anim="hop")],
        bg="bg_backyard.jpg", fx="sparkle", speaker=TAMURA_SOFT, se=se("kira2.mp3", 0.4, 0.5)),
    cut("ね？口下手な\nだけなんだよ", "ね？くちべたな、だけなんだよ。", K,
        [{"src": "tencho.png", "x": 800, "y": 620, "w": 520, "enter": "slideR", "anim": "bob"}, bust("tamura_think.png", x=300, y=820, w=620, anim="none")],
        bg="bg_backyard.jpg", marks=[{"type": "blush", "x": 300, "y": 1170, "size": 200, "at": 0.3}],
        speaker=TENCHO, se=se("chan-chan1.mp3", 0, 0.4)),
    cut("…店長\n余計なことを", "てんちょう、よけいなことを。", T,
        [bust("tamura_tehe.png", w=1040)], bg="bg_backyard.jpg",
        marks=[{"type": "sweat", "x": 870, "y": 820, "size": 100}], speaker=TAMURA_SOFT, se=se("stupid3.mp3", 0, 0.4)),
    cut("先輩…ありがとう\nございます！", "せんぱい、ありがとうございます！", M,
        [bust("misaki_laugh.png", w=1040, anim="hop")], fx="burstYellow",
        marks=[{"type": "sparkle", "x": 180, "y": 760, "size": 120}], se=se("correct2.mp3", 0, 0.35)),
    cut("次の朝も\nピシッと並べた棚に", "つぎの朝も、ピシッとならべた、たなに。", M,
        [STAND("tokusetsu_full.png"), bust("misaki_smile.png", x=240, y=1150, w=540, at=0.2)], zoom="out"),
    cut("先輩がすっと\n手を伸ばす", "先輩がすっと、手をのばす。", M,
        [STAND("tokusetsu_gap.png", x=600), bust("tamura_think.png", x=230, y=1100, w=560, enter="slideL", anim="none")],
        se=se("tsukkomi-1.mp3", 0.3, 0.6)),
    # 最後：言い切ったら即終わり（頭の「先輩！また棚を崩したでしょ！」へループ）
    cut("ほら今日も\n２個抜いといたぞ", "ほら、きょうも、にこぬいといたぞ。", T,
        [bust("tamura_tehe.png", w=1040), {"src": "box_pair.png", "x": 800, "y": 1380, "w": 330, "anim": "float", "outline": True}],
        speaker=TAMURA_SOFT),
]

for s in slides:
    if s.get("bg") is None:
        s.pop("bg", None)

ep = {
    "id": ID,
    "style": "chokotto",
    "title": "【誤解】毎朝、私の棚だけ崩していく先輩",
    "storyTitle": ["ちょこっと日和", "毎朝、棚を崩す先輩"],
    "voice": {"speaker": HIMARI, "speed": 1.25, "name": "冥鳴ひまり"},
    "voiceNames": ["青山龍星", "麒ヶ島宗麟"],
    "bgm": {"file": "oyaoya.mp3", "title": "おやおや？", "credit": "KK", "page": "https://opentracks.com/bgm/detail/4639", "opentracks": 4639},
    "bgmVolume": 0.16,
    "bgm2": {"file": "taainonaihanashi.mp3", "title": "他愛のない話", "credit": "KK", "page": "https://opentracks.com/bgm/detail/6596", "opentracks": 6596},
    "bgm2At": 13,
    "bgm2Volume": 0.16,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "description": "新商品の棚を任された私。なのに毎朝、無愛想な先輩が真ん中から箱を抜いていく。\nある朝、店長に呼ばれて見たものは――。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "職場", "誤解", "いい話", "スーパー", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out, len(slides), "カット")
for i, s in enumerate(slides):
    n = len(s["text"].replace("\n", ""))
    if n > 15:
        print("  字幕が長い", i, n, s["text"])
