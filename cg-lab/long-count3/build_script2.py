"""コミカル版（v3）台本 → script2.json
ずんだもん（Z: ボケ・質問役）と四国めたん（M: 解説役）の掛け合い。
各行: who, emo, text, speech, slide（None なら前のスライドを続ける）, demo（"keep" で前の実験映像を続ける）,
      se（効果音名のリスト。行の頭で鳴る。"@end:name" は行の終わり）, fx（zoom / shake / lines / flash）, pop（画面に出す大きな反応文字）。
数字は cg-lab/cups・cg-lab/marbles のショートと同じ。"""
import json
from pathlib import Path

L = []
CH = None
SAME = object()


def ln(who, text, emo="normal", slide=None, demo=None, se=(), fx=(), pop=None, chapter=None, speech=None, fxat=0.0, pre=0.0):
    global CH
    if chapter:
        CH = chapter
    L.append({"id": f"c{len(L)+1:02d}", "who": who, "emo": emo, "text": text, "speech": speech or text.replace("\n", ""),
              "slide": slide, "demo": demo, "se": list(se), "fx": list(fx), "pop": pop, "fxat": fxat, "pre": pre, "chapter": CH})


def Z(*a, **k): ln("z", *a, **k)
def M(*a, **k): ln("m", *a, **k)
def D(src, a, b, rate=1.0): return {"src": src, "from": a, "to": b, "rate": rate}


TITLE = {"type": "title", "title": "数で勝負！ 第3弾", "sub": "紙コップとビー玉で、3DCGの実験"}


def Q(src, a, b=None, rate=0.01):
    """止め絵（quiet）または、ほぼ止め。b を省くと a で止める"""
    return {"src": src, "from": a, "to": (b if b is not None else a + 0.005), "rate": rate, "quiet": True}


# 段の頭のフレーム（frameOf は floor なので、24fps の格子にそろえる）
C2, C3, C4 = 1.917, 4.0, 7.5             # 紙コップ 2個・3個・4個の段の頭

# ===== オープニング =====
M("ずんだもん、クイズよ。逆さにした紙コップに板をのせて、60kgの鉄をのせるの。", "normal",
  {"type": "question", "q": "紙コップ何個で\n60kgを\n支えられる？"}, Q("cups", 0.0, 0.2, 0.05), se=["quiz_q"], chapter="オープニング",
  speech="ずんだもんクイズよ。逆さにした紙コップに板をのせて60キロの鉄をのせるの。")
Z("紙コップなんて、指でつぶせるのだ。何十個もいるのだ！", "wink", demo=Q("cups", 0.2, 0.28, 0.03), se=["piko"],
  speech="紙コップなんて指でつぶせるのだ。何十個もいるのだ！")
M("1個だと、一瞬でグシャッ。", "happy", {"type": "big", "value": "1個 ×", "note": "のせた瞬間に、グシャッ", "at": 0.3}, D("cups", 0.0, 1.85, 0.6),
  fx=["zoom"], fxat=0.3, pre=0.8, speech="いっこだと一瞬でグシャッ。")
Z("やっぱり弱いのだ！ じゃあ何個いるのだ！？", "alert", {"type": "big", "value": "？個", "note": "60kgを支えるには？"}, Q("cups", 0.8, 1.85, 0.5),
  se=["shock"], fx=["shake", "lines"], pop="何個！？", speech="やっぱり弱いのだ！ じゃあなんこいるのだ！？")
M("もう1問。ビー玉が1秒ごとに2倍に増えたら、何秒でコップからあふれる？", "think",
  {"type": "question", "q": "ビー玉が1秒ごとに2倍\n何秒で\nあふれる？"}, Q("marbles", 0.0, 0.75, 0.3), se=["pa"],
  speech="もう1問。ビー玉が1秒ごとに2倍に増えたら何秒でコップからあふれる？")
Z("数で勝負の第3弾！ 今度こそ2問とも当てて、ずんだ餅をおごってもらうのだ！", "happy", TITLE, None, se=["jajan"],
  speech="数で勝負の第3弾！ 今度こそ2問とも当ててずんだもちをおごってもらうのだ！")

# ===== 1 紙コップ =====
M("では1問目。", "normal", {"type": "chapter", "no": 1, "title": "紙コップ何個で60kgを支える？"}, None, se=["switch"],
  chapter="01 紙コップ何個で60kgを支える？", speech="では1問目。")
M("1個はダメだった。ずんだもん、何個だと思う？", "think", {"type": "question", "q": "60kgを支えるには\n紙コップ何個？"}, Q("cups", 1.0, 1.85, 0.4), se=["quiz_q"],
  speech="いっこはダメだった。ずんだもんなんこだと思う？")
Z("うーん……10個！ 10個あれば、さすがに大丈夫なのだ！", "wink", demo="keep", se=["piko"], speech="うーん、、じゅっこ！ じゅっこあればさすがに大丈夫なのだ！")
M("じゃあ、2個から。", "think", {"type": "big", "value": "2個 …", "note": "60kgをのせると…"}, Q("cups", C2), se=["pa"], speech="じゃあにこから。")
Z("……グシャッてなったのだ！", "question", {"type": "big", "value": "2個 ×", "note": "一瞬で、グシャッ", "at": 0.3}, Q("cups", C2 + 0.005, 3.95, 0.8), pop="グシャッ！", fxat=0.3, pre=0.8,
  speech="グシャッてなったのだ！")
M("3個だと……スローで見てみましょう。", "think", {"type": "big", "value": "3個 …", "note": "スローで見ると…"}, Q("cups", C3), se=["pa"], speech="さんこだと、、スローで見てみましょう。")
Z("耐えてる……耐えてるのだ……！", "alert", demo={**Q("cups", C3 + 0.005, 5.28, 0.5), "slow": True}, se=["drumroll"], fx=["lines"], speech="耐えてる、、耐えてるのだ、、！")
Z("ああっ、つぶれたのだー！", "alert", {"type": "big", "value": "3個 ×", "note": "しばらく耐えて、グシャッ", "at": 0.25}, {**D("cups", 5.28, 7.45, 0.7), "slow": True},
  fx=["zoom", "shake"], pop="グシャッ！", fxat=0.25, pre=0.8, speech="ああっ！ つぶれたのだあー！")
M("そして4個……", "think", {"type": "big", "value": "4個 …", "note": "これでどうだ"}, Q("cups", C4), se=["drumroll"], speech="そしてよんこ、、")
Z("のった……！", "alert", demo={**Q("cups", C4 + 0.005, 8.5, 0.5), "slow": True}, fx=["lines"], speech="のった、、！")
Z("耐えたのだー！！", "happy", {"type": "big", "value": "4個 ○", "note": "60kgを支えた！"}, D("cups", 8.5, 11.5), se=["@end:correct"],
  fx=["zoom", "lines"], pop="耐えた！！", speech="耐えたのだあー！！")
M("10個もいらなかったわね。ずんだもんの読み、今回もあやしいわ。", "happy", demo=D("cups", 11.6, 15.05), se=["tsukkomi"], fx=["shake"], pop="あやしい！",
  speech="じゅっこもいらなかったわね。ずんだもんの読み今回もあやしいわ。")
M("この紙コップは、真上から押すと、1個で約18kgまで耐えられるの。", "normal", {"type": "formula", "f": "紙コップ1個 ≒ 18kgまで", "note": "真上から、まっすぐ押したとき"}, None, se=["shakin"],
  speech="この紙コップは真上から押すといっこでやく18キロまで耐えられるの。")
M("3個だと1個あたり20kg。だからつぶれた。\n4個なら1個あたり15kg。だから耐えたのよ。", "normal",
  {"type": "twobox", "a": ["3個", "1個あたり 20kg ×"], "b": ["4個", "1個あたり 15kg ○"]}, None,
  speech="さんこだといっこあたり20キロ。だからつぶれた。よんこならいっこあたり15キロ。だから耐えたのよ。")
Z("でも紙コップって、指でつまむとすぐへこむのだ？", "question", speech="でも紙コップって指でつまむとすぐへこむのだ？")
M("横から押すと弱いの。でも真上から押すと、\n力がぐるっと一周の壁に分かれるのよ。", "normal",
  {"type": "twobox", "a": ["横から", "1か所に力 → へこむ"], "b": ["真上から", "壁ぜんたいで支える"]}, Q("cups", 8.6, 11.0, 0.4), se=["hirameki"],
  speech="横から押すと弱いの。でも真上から押すと力がぐるっと一周の壁に分かれるのよ。")
M("ただし、壁がどこか1か所でも曲がると、一気につぶれる。\nこれを「座屈」というの。", "normal",
  {"type": "formula", "f": "座屈（ざくつ）", "note": "がまんしていた壁が、一気に折れること"}, {**Q("cups", 4.9, 6.3, 0.4), "slow": True},
  speech="ただし壁がどこか1か所でも曲がると一気につぶれる。これをざくつというの。")
Z("3個のとき、しばらく耐えてから一気につぶれたのは、それなのだ！", "hirameki", se=["hirameki"],
  speech="さんこのときしばらく耐えてから一気につぶれたのはそれなのだ！")
M("そう。空き缶も同じ。上に人が立てるくらい強いけど、\n横を指でつつくと、一瞬でぺしゃんこよ。", "happy",
  {"type": "formula", "f": "空き缶に乗れる → 横をつつくと一気につぶれる", "note": "どちらも「座屈」"}, None,
  speech="そう。空き缶も同じ。上に人が立てるくらい強いけど横を指でつつくと一瞬でぺしゃんこよ。")
Z("こわいのだ……乗ってるときは、絶対つつかないのだ。", "question", speech="こわいのだ、、乗ってるときは絶対つつかないのだ。")

# ===== 2 ビー玉 =====
M("2問目。ビー玉が1秒ごとに2倍。", "normal", {"type": "chapter", "no": 2, "title": "ビー玉が1秒ごとに2倍、何秒であふれる？"}, None, se=["switch"],
  chapter="02 ビー玉が1秒ごとに2倍、何秒であふれる？", speech="2問目。ビー玉が1秒ごとに2倍。")
M("コップの大きさは400mlくらい。0秒で1個、1秒で2個、\n2秒で4個。何秒であふれると思う？", "think", {"type": "question", "q": "0秒 1個 → 1秒 2個 → …\n何秒であふれる？"}, Q("marbles", 0.0, 0.75, 0.3), se=["quiz_q"],
  speech="コップの大きさは400ミリリットルくらい。0秒でいっこ。1秒でにこ。2秒でよんこ。何秒であふれると思う？")
Z("2倍なんて、ちょっとずつなのだ。……30秒！", "wink", demo="keep", se=["piko"], speech="2倍なんてちょっとずつなのだ。、、30秒！")
M("じゃあ、見てみましょう。", "think", {"type": "big", "value": "スタート …", "note": "1秒ごとに2倍"}, D("marbles", 0.0, 6.6, 0.59), se=["pa"], speech="じゃあ見てみましょう。")
Z("2個、4個、8個……まだ底のほうなのだ。余裕なのだ！", "wink", {"type": "big", "value": "8個 …", "note": "まだ底のほう"}, "keep", speech="にこ、よんこ、はっこ、、まだ底のほうなのだ。余裕なのだ！")
Z("16個、32個、64個……あれ、急にふえてきたのだ！", "alert", {"type": "big", "value": "64個 …", "note": "1秒ごとに2倍"}, "keep", fx=["lines"], pop="急に！？", speech="じゅうろっこ、さんじゅうにこ、ろくじゅうよんこ、、あれ？ 急にふえてきたのだ！")
M("そして7秒……", "think", {"type": "big", "value": "7秒 …", "note": "128個"}, {**Q("marbles", 6.92, 7.9, 0.5), "slow": True}, se=["drumroll"], speech="そして7秒、、")
Z("あふれたのだー！！", "alert", {"type": "big", "value": "7秒 ○", "note": "128個で、あふれた！"}, {**D("marbles", 7.9, 9.8, 0.6), "slow": True}, se=["@end:correct"],
  fx=["zoom", "lines"], pop="あふれた！！", speech="あふれたのだあー！！")
M("8秒では256個。お盆がビー玉だらけね。", "happy", {"type": "big", "value": "8秒 256個", "note": "お盆がビー玉だらけ"}, D("marbles", 9.9, 14.6), speech="8秒では256個。お盆がビー玉だらけね。")
Z("30秒どころか、7秒だったのだ……", "question", speech="30秒どころか7秒だったのだ、、")
M("ポイントは6秒のとき。64個で、コップはまだ6割ちょっとだったでしょ？", "normal",
  {"type": "twobox", "a": ["6秒", "64個 まだ6割"], "b": ["7秒", "128個 あふれた"]}, Q("marbles", 6.7), se=["hirameki"],
  speech="ポイントは6秒のとき。ろくじゅうよんこでコップはまだ6割ちょっとだったでしょ？")
Z("「まだ余裕なのだ」と思った1秒後に、あふれたのだ！", "alert", se=["shock"], pop="1秒後！？", speech="まだ余裕なのだと思った1秒後にあふれたのだ！")
M("2倍ずつふえるものは、いっぱいになる1つ前でも、\nまだ半分くらいなの。", "normal", {"type": "formula", "f": "いっぱいの1つ前 ＝ まだ半分", "note": "2倍ずつふえるものの、こわいところ"}, None,
  speech="2倍ずつふえるものはいっぱいになる1つ前でもまだ半分くらいなの。")
M("たとえば厚さ0.1mmの紙を、42回折れたとすると、\n月まで届く計算よ。", "think", {"type": "formula", "f": "0.1mm を 2倍×42回 ≒ 44万km", "note": "月までの距離は 約38万km"}, None,
  speech="たとえば厚さ0.1ミリの紙を42回折れたとすると月まで届く計算よ。")
Z("月まで！？ そんなのウソなのだ！", "alert", se=["shock"], fx=["shake"], pop="月まで！？", speech="月まで！？ そんなのウソなのだ！")
M("計算では本当よ。実際の紙は、そんなに折れないけどね。", "happy", speech="計算では本当よ。実際の紙はそんなに折れないけどね。")
Z("ひらめいたのだ！ ずんだ餅を1日1個から、毎日2倍もらうのだ！", "wink", se=["hirameki"], speech="ひらめいたのだ！ ずんだもちを1日いっこから毎日2倍もらうのだ！")
M("30日目には、その日だけで5億個以上よ。", "think", {"type": "formula", "f": "30日目 ＝ 2を29回かける ≒ 5億3687万個", "note": "1日目 1個 → 2日目 2個 → …"}, None, se=["shakin"],
  pop="5億個！？", speech="30日目にはその日だけで5億個以上よ。")
Z("……さすがに食べきれないのだ。", "question", se=["manuke"], speech="さすがに食べきれないのだ。")

# ===== まとめ =====
SUM = ["紙コップは4個で60kgを支えた（1個 約18kgまで）", "真上からは強い。でも座屈すると一気につぶれる",
       "ビー玉は7秒（128個）であふれた", "2倍ずつふえるものは、1つ前でもまだ半分くらい"]
M("まとめ！ 紙コップは4個で60kgを支えたわ。", "happy", {"type": "summary", "items": SUM, "n": 1}, None,
  se=["switch"], chapter="まとめ", speech="まとめ！ 紙コップはよんこで60キロを支えたわ。")
M("真上からは強いけど、座屈すると一気につぶれる。", "normal", {"type": "summary", "items": SUM, "n": 2, "cont": True}, None, se=["pa"],
  speech="真上からは強いけどざくつすると一気につぶれる。")
Z("ビー玉は7秒であふれたのだ！", "happy", {"type": "summary", "items": SUM, "n": 3, "cont": True}, None, se=["pa"], speech="ビー玉は7秒であふれたのだ！")
M("2倍ずつふえるものは、1つ前でもまだ半分くらい。", "normal", {"type": "summary", "items": SUM, "n": 4, "cont": True}, None, se=["pa"],
  speech="2倍ずつふえるものは1つ前でもまだ半分くらい。")
M("で、ずんだもんの予想は10個と30秒。", "think", {"type": "big", "value": "2問とも ×", "note": "10個 → 4個 ／ 30秒 → 7秒"}, None, se=["tsukkomi"], pop="2問とも外れ！",
  speech="でずんだもんの予想はじゅっこと30秒。")
Z("……ずんだ餅、今日は1個でいいのだ。倍々はこわいのだ。", "question", {"type": "big", "value": "ずんだ餅 ×1", "note": "……1個だけでいいのだ"}, None, se=["manuke"],
  speech="ずんだもち今日はいっこでいいのだ。倍々はこわいのだ。")
M("えらいわね。じゃあ1個だけよ。", "happy", {"type": "big", "value": "ずんだ餅 ×1 ○", "note": "えらいわね"}, None, se=["kira"], speech="えらいわね。じゃあいっこだけよ。")
Z("やったのだー！", "happy", pop="やった！", speech="やったのだあー！")
M("みんなは何個、何秒だと思った？ コメントで教えてね。", "happy", {"type": "question", "q": "何個・何秒だと思った？\nコメント欄で教えて！"}, None, se=["kira"],
  speech="みんなはなんこ何秒だと思った？ コメントで教えてね。")
Z("チャンネル登録もよろしくなのだ！", "happy", se=["@end:chanchan"])

out = {"title": "数で勝負！第3弾",
       "voices": {"z": {"name": "ずんだもん", "speaker": 3, "speed": 1.3, "pitch": 0.0, "intonation": 1.3},
                  "m": {"name": "四国めたん", "speaker": 2, "speed": 1.27, "pitch": 0.0, "intonation": 1.2}},
       "lines": L}
Path(__file__).with_name("script2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(len(L), "lines", sum(len(l["text"]) for l in L), "chars")
