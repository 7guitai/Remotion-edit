"""「棚くずし v2」（tana-kuzushi-v2-chokotto-short）の台本 JSON を作る。旧版 tana-kuzushi-chokotto-short の作り直し。

  .venv/bin/python scripts/props/make_tana_v2_episode.py   → src/episodes/tana-kuzushi-v2-chokotto-short.json

旧版への Gemini Neon の辛口レビュー（総合 4.0）と Claude の自己評価をもとに、Neon が改訂台本を下書き、Claude が手直し：
- 店長を出さない（田村先輩と同じ顔だった）。話し手は 3 人とも別の絵・別の声・字幕の色＋名札
- 賭け金（今週売れないと担当を外される）を 3 秒以内、誤解の代償（朝礼でみんなの前で責める）
- 真相は 1 回だけ：目で見える証拠（低い段の 2 箱をシルバーカーのおばあさんが取る）＋おばあさん・先輩の短い一言
- 字幕は 1 行 8 字以内・2 行まで（大きさ固定 118px）
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ID = "tana-kuzushi-v2-chokotto-short"

M, T, G = "red", "blue", "green"  # ミサキ（語り兼）・田村先輩・おばあさん
HIMARI = 14
TAMURA, TAMURA_SOFT = 82, 13  # 青山龍星 不機嫌 / ノーマル
OBA = 80  # もち子さん のんびり


def bust(src, x=540, y=640, w=1000, **kw):
    return {"src": src, "x": x, "y": y, "w": w, **kw}


def se(file, at=0.0, volume=0.6):
    return {"file": file, "at": at, "volume": volume}


def cut(text, speech, cap, layers, bg="bg_super.jpg", speaker=None, who=None, **kw):
    c = {"type": "story", "cap": cap, "text": text, "speech": speech, "seconds": 1.5, "bg": bg, "layers": layers}
    if who:
        c["who"] = who
    if speaker is not None:
        c["speaker"] = speaker
    c.update(kw)
    return c


def TANA(kind, x=540, y=660, w=760, **kw):  # 特設台（900x1130）。w 760 なら手前の低い段は y≈1380〜1500（下の UI より上）
    return {"src": f"tokusetsu2_{kind}.png", "x": x, "y": y, "w": w, "outline": False, **kw}


slides = [
    # 0：0 秒目から完成画面。てっぺんが欠けた台の前で怒るミサキ
    cut("先輩！また棚を\n崩したでしょ！", "せんぱい！また、たなを、くずしたでしょ！", M,
        [TANA("top", x=640, y=620, w=820), bust("misaki_angry.png", x=290, y=980, w=600, anim="shake")],
        who="ミサキ", fx="shuchu", fxColor="#e8121e", marks=[{"type": "anger", "x": 500, "y": 1040, "size": 130}],
        se=se("text-impact3.mp3", 0, 0.7), zoom="in"),
    cut("今週売れないと\n担当を外される", "今週売れないと、たんとうを、はずされる。", M,
        [bust("misaki_aseri.png", w=1000)], fx="gloom",
        marks=[{"type": "sweat", "x": 860, "y": 820, "size": 110}], se=se("don-1.mp3", 0, 0.5)),
    cut("毎朝きれいに\n積んでるのに", "毎朝きれいに、つんでるのに。", M,
        [TANA("full", x=600, y=680, w=800), bust("misaki_smile.png", x=230, y=1180, w=460, at=0.3, enter="rise")],
        fx="sparkle", se=se("kira2.mp3", 0.1, 0.5)),
    cut("無愛想な先輩が\nてっぺんを抜く", "ぶあいそうな、たむら先輩が、てっぺんを、ぬいていく。", M,
        [TANA("top", x=640, y=700, w=720, outline=False), bust("tamura_think.png", x=260, y=1000, w=560, enter="slideL", anim="none"),
         {"src": "box_pair.png", "x": 790, "y": 1380, "w": 280, "at": 0.4, "enter": "slideR", "anim": "float", "outline": True}],
        bgBlur=True, se=se("tsukkomi-1.mp3", 0.4, 0.7)),
    cut("もう３日連続！\n我慢できない！", "もう、みっか連続！がまんできない！", M,
        [bust("misaki_angry.png", w=1000, anim="shake")], fx="burstRed", camera="shake",
        marks=[{"type": "anger", "x": 850, "y": 780, "size": 140}, {"type": "anger", "x": 230, "y": 900, "size": 100, "at": 0.3}],
        se=se("shock1.mp3", 0, 0.5)),
    cut("朝礼で\nみんなの前で…", "ちょうれいで、みんなの前で。", M,
        [bust("tamura_think.png", x=270, y=900, w=600, anim="none"), bust("misaki_angry.png", x=760, y=760, w=760, flip=True, enter="slideR")],
        fx="shuchu", fxColor="#2b2b2b", se=se("papa1.mp3", 0, 0.6)),
    cut("嫌がらせなら\nやめてください！", "いやがらせなら、やめてください！", M,
        [bust("misaki_cry.png", w=1000, anim="shake")],
        marks=[{"type": "exclaim", "x": 880, "y": 760, "size": 170}], se=se("surprise1.mp3", 0, 0.5)),
    cut("…別に", "べつに。", T, [bust("tamura_think.png", w=1060, anim="none")],
        who="田村先輩", speaker=TAMURA, bgBlur=True, se=se("flee1.mp3", 0.5, 0.5), zoom="out"),
    cut("空気が凍って\n先輩は去った", "空気がこおって、先輩は、去った。", M,
        [bust("misaki_aseri.png", w=1000)], fx="gloom",
        marks=[{"type": "gloomLines", "x": 270, "y": 820, "size": 120}], se=se("shock2.mp3", 0, 0.5)),
    # 9：真相の始まり（BGM 切り替え）。開店直後、低い段に 2 箱
    cut("開店直後\n台の下に２箱！？", "開店ちょくご、だいの下に、ふた箱！？", M,
        [TANA("low", x=540, y=660, w=800), bust("misaki_surprise.png", x=860, y=1180, w=420, at=0.3, enter="pop")],
        marks=[{"type": "exclaim", "x": 580, "y": 1330, "size": 150, "at": 0.4}, {"type": "sparkle", "x": 140, "y": 1400, "size": 110, "at": 0.4}],
        se=se("surprise1.mp3", 0.4, 0.5), zoom="in"),
    cut("シルバーカーの\nおばあさんが", "シルバーカーの、おばあさんが。", M,
        [TANA("low", x=420, y=680, w=700), bust("obaasan_silvercar.png", x=740, y=1000, w=540, flip=True, enter="slideR", anim="bob")],
        se=se("chan-chan1.mp3", 0, 0.4)),
    cut("毎朝ここに\n置いてくれるの", "まいあさ、ここに、おいてくれるのよ。", G,
        [bust("obaasan_silvercar.png", x=540, y=680, w=1000, anim="breathe")],
        who="お客さん", speaker=OBA, fx="sparkle", se=se("heart2.mp3", 0.2, 0.5)),
    cut("上はもう\n手が届かなくて", "上はもう、手がとどかなくてね。", G,
        [TANA("full", x=620, y=640, w=700), bust("obaasan_silvercar.png", x=260, y=1060, w=500, anim="sway")],
        who="お客さん", speaker=OBA, marks=[{"type": "sweat", "x": 430, "y": 1060, "size": 80}]),
    cut("先輩…この人の\nために…！", "先輩、この人の、ために！", M,
        [bust("misaki_cry.png", w=1040)], fx="shuchu", fxColor="#1a4fd6", camera="shake",
        marks=[{"type": "shock", "x": 540, "y": 640, "size": 160}], se=se("shock1.mp3", 0, 0.45)),
    cut("先輩！さっきは\nごめんなさい！", "せんぱい！さっきは、ごめんなさい！", M,
        [bust("misaki_cry.png", x=330, y=780, w=760, rot=-8), bust("tamura_question.png", x=820, y=820, w=620, at=0.3, enter="slideR")],
        bg="bg_backyard.jpg", se=se("tsukkomi-1.mp3", 0, 0.6)),
    cut("…かごの高さなら\n届くだろ", "かごの高さなら、届くだろ。", T,
        [bust("tamura_think.png", w=1040, anim="none")], bg="bg_backyard.jpg",
        who="田村先輩", speaker=TAMURA_SOFT, zoom="in"),
    cut("お前の棚も\n売れるしな", "おまえのたなも、売れるしな。", T,
        [bust("tamura_smile.png", w=1040)], bg="bg_backyard.jpg", bgBlur=True,
        who="田村先輩", speaker=TAMURA_SOFT,
        marks=[{"type": "blush", "x": 540, "y": 1120, "size": 330, "at": 0.4}], se=se("kira2.mp3", 0.3, 0.5)),
    cut("先輩…ありがとう\nございます！", "せんぱい、ありがとうございます！", M,
        [bust("tamura_smile.png", x=300, y=820, w=600), bust("misaki_laugh.png", x=760, y=720, w=700, at=0.2, anim="hop")],
        bg="bg_backyard.jpg", fx="burstYellow", se=se("correct2.mp3", 0, 0.35)),
    # 最後：言い切ったら即終わり（頭の「先輩！また棚を崩したでしょ！」へループ）
    cut("…明日も２箱\n抜いとくからな", "あしたも、ふた箱、ぬいとくからな。", T,
        [TANA("low", x=740, y=760, w=600), bust("tamura_smile.png", x=320, y=760, w=720)],
        who="田村先輩", speaker=TAMURA_SOFT, marks=[{"type": "blush", "x": 320, "y": 1180, "size": 240, "at": 0.3}]),
]

ep = {
    "id": ID,
    "style": "chokotto",
    "title": "【誤解】毎朝てっぺんの2箱を抜く先輩を、みんなの前で責めた結果",
    "storyTitle": ["ちょこっと日和", "毎朝消える２箱"],
    "voice": {"speaker": HIMARI, "speed": 1.25, "name": "冥鳴ひまり"},
    "voiceNames": ["青山龍星", "もち子(cv 明日葉よもぎ)"],
    "bgm": {"file": "oyaoya.mp3", "title": "おやおや？", "credit": "KK", "page": "https://opentracks.com/bgm/detail/4639", "opentracks": 4639},
    "bgmVolume": 0.16,
    "bgm2": {"file": "jitakunite.mp3", "title": "自宅にて", "credit": "KK", "page": "https://opentracks.com/bgm/detail/4041", "opentracks": 4041},
    "bgm2At": 11,
    "bgm2Volume": 0.16,
    "seCredit": "効果音ラボ",
    "illustrations": {"story": {"credit": "いらすとや"}},
    "description": "今週売れなければ担当を外される、新商品の棚。なのに毎朝、無愛想な先輩がてっぺんの2箱を抜いていく。\nみんなの前で責めた朝、開店直後の売り場で見たものは――。\n\n※このお話はオリジナルのフィクションです。",
    "hashtags": ["ちょこっと日和", "職場", "誤解", "いい話", "スーパー", "Shorts"],
    "slides": slides,
}
out = ROOT / "src" / "episodes" / f"{ID}.json"
out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(out, len(slides), "カット")
for i, s in enumerate(slides):
    lines = s["text"].split("\n")
    if len(s["text"].replace("\n", "")) > 15 or max(map(len, lines)) > 8 or len(lines) > 2:
        print("  字幕の決まり違反", i, repr(s["text"]))
