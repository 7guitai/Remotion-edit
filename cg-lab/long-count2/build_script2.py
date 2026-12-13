"""コミカル版（v3）台本 → script2.json
ずんだもん（Z: ボケ・質問役）と四国めたん（M: 解説役）の掛け合い。
各行: who, emo, text, speech, slide（None なら前のスライドを続ける）, demo（"keep" で前の実験映像を続ける）,
      se（効果音名のリスト。行の頭で鳴る。"@end:name" は行の終わり）, fx（zoom / shake / lines / flash）, pop（画面に出す大きな反応文字）。
数字・事実は v2 台本（build_script.py）と同じ。"""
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


TITLE = {"type": "title", "title": "数で勝負！ 第2弾", "sub": "輪ゴムと紙で、3DCGの実験"}


def Q(src, a, b=None, rate=0.01):
    """止め絵（quiet）または、ほぼ止め。b を省くと a で止める"""
    return {"src": src, "from": a, "to": (b if b is not None else a + 0.005), "rate": rate, "quiet": True}


# 段の頭のフレーム（frameOf は floor なので、24fps の格子にそろえる）
R2, R3, R4 = 2.626, 5.334, 8.918        # 輪ゴム 2本・3本・4本の段の頭（まだ手をはなす前）
P2 = 3.334                               # 紙: じゃばらの段の頭

# ===== オープニング =====
M("ずんだもん、クイズよ。輪ゴムに1kgのおもりをつけて、上から落とすの。", "normal",
  {"type": "question", "q": "輪ゴム何本で\n落ちる1kgを\n止められる？"}, Q("rubber", R3, 6.5, 0.2), se=["quiz_q"], chapter="オープニング",
  speech="ずんだもん、クイズよ。輪ゴムに、1キロの、おもりをつけて、上から落とすの。")
Z("1本で十分なのだ。輪ゴムはよく伸びるのだ！", "wink", demo=Q("rubber", 6.5, 6.68, 0.05), se=["piko"],
  speech="1本で、十分なのだ。輪ゴムは、よく伸びるのだ！")
M("ブッブー。1本だと、一瞬でブチッ。", "happy", {"type": "big", "value": "1本 ×", "note": "落ちた瞬間に、ブチッ", "at": 0.3}, D("rubber", 0.0, 2.5, 0.6),
  fx=["zoom"], fxat=0.3, pre=0.5, speech="ブッブー。1本だと、一瞬で、ブチッ。")
Z("1本じゃダメなのだ！？ じゃあ、どれだけいるのだ！？", "alert", {"type": "big", "value": "？本", "note": "落ちる1kgを止めるには？"}, Q("rubber", 0.4, 2.5, 0.5),
  se=["shock"], fx=["shake", "lines"], pop="何本！？", speech="1本じゃ、ダメなのだ！？ じゃあ、どれだけ、いるのだ！？")
M("もう1問。紙を1枚、本の山に渡して、10円玉をのせていくわ。", "think",
  {"type": "question", "q": "紙1枚の橋に\n10円玉は\n何枚のせられる？"}, Q("paper", 0.0, 1.45, 0.3), se=["pa"],
  speech="もう1問。紙を1枚、本の山に、渡して、10円玉を、のせていくわ。")
M("平らなままだと、2枚目でグシャッ。", "normal", {"type": "big", "value": "平ら 2枚目 ×", "note": "1枚しかのらない", "at": 0.3}, D("paper", 1.45, 3.25, 0.8),
  fx=["shake"], fxat=0.3, pre=0.4, speech="平らなままだと、2枚目で、グシャッ。")
M("今日は「数で勝負」の第2弾。2問とも、3DCGの実験で確かめるわよ。", "happy", TITLE, None, se=["jajan"],
  speech="今日は、数で勝負の、第2弾。2問とも、3DCGの実験で、確かめるわよ。")
Z("今度こそ2問とも当てて、ずんだ餅をおごってもらうのだ！", "happy", se=["kira"], speech="今度こそ、2問とも当てて、ずんだもちを、おごってもらうのだ！")

# ===== 1 輪ゴム =====
M("まずは輪ゴム。木のスタンドの横棒に輪ゴムをかけて、\n1kgのおもりを、横棒の高さから落とすわ。", "normal",
  {"type": "chapter", "no": 1, "title": "輪ゴム何本で、落ちる1kgを止められる？"}, None, se=["switch"],
  chapter="01 輪ゴム何本で落ちる1kgを止められる？", speech="まずは、輪ゴム。木のスタンドの、横棒に、輪ゴムをかけて、1キロの、おもりを、横棒の高さから、落とすわ。")
M("1本はダメだった。ずんだもん、何本だと思う？", "think", {"type": "question", "q": "落ちる1kgを止めるには\n輪ゴム何本？"}, Q("rubber", 0.0, 0.6, 0.15), se=["quiz_q"],
  speech="1本は、ダメだった。ずんだもん、なんぼんだと、思う？")
Z("うーん……2本！ 2倍なら、きっと大丈夫なのだ！", "wink", demo=Q("rubber", 0.6, 2.5, 0.5), se=["piko"],
  speech="うーん、、にほん！ 2倍なら、きっと、大丈夫なのだ！")
M("じゃあ、ずんだもんの2本。", "think", {"type": "big", "value": "2本 …", "note": "1kgを落とすと…"}, Q("rubber", R2), se=["pa"],
  speech="じゃあ、ずんだもんの、にほん。")
Z("……ブチッて切れたのだ！", "question", {"type": "big", "value": "2本 ×", "note": "一瞬で、ブチッ", "at": 0.3}, D("rubber", R2 + 0.005, 5.25, 0.8), pop="ブチッ！", fxat=0.3, pre=0.5,
  speech="ブチッて、切れたのだ！")
M("ずんだもんの読み、2問目もあやしいわね。", "happy", demo="keep", se=["tsukkomi"], fx=["shake", "stop"], pop="あやしい！",
  speech="ずんだもんの読み、2問目も、あやしいわね。")
M("3本だと……スローで見てみましょう。", "think", {"type": "big", "value": "3本 …", "note": "スローで見ると…"}, Q("rubber", R3), se=["pa"],
  speech="3本だと、、スローで、見てみましょう。")
Z("伸びて……伸びて……！", "alert", demo=Q("rubber", R3 + 0.005, 6.62, 0.6), se=["drumroll"], fx=["lines"], speech="伸びて、、伸びて、、！")
Z("ああっ、切れたのだー！", "alert", {"type": "big", "value": "3本 ×", "note": "伸びきって、ブチッ", "at": 0.25}, D("rubber", 6.62, 8.85, 0.7),
  fx=["zoom", "shake"], pop="ブチッ！", fxat=0.25, pre=0.5, speech="ああっ！ 切れたのだあー！")
M("そして4本……", "think", {"type": "big", "value": "4本 …", "note": "これでどうだ"}, Q("rubber", R4), se=["drumroll"], speech="そして、4本、、")
Z("伸びる……机にぶつかるのだ……！", "alert", demo=Q("rubber", R4 + 0.005, 10.22, 0.5), fx=["lines"], speech="伸びる、、机に、ぶつかるのだ、、！")
Z("止まったのだー！！", "happy", {"type": "big", "value": "4本 ○", "note": "机のすぐ上で止まった！"}, D("rubber", 10.22, 12.5), se=["@end:correct"],
  fx=["zoom", "lines"], pop="止まった！！", speech="止まったのだあー！！")
M("机まで、あと6cmくらい。ギリギリだったわね。", "happy", demo=D("rubber", 12.5, 16.9, 0.8), speech="机まで、あと、6センチくらい。ギリギリだったわね。")
M("この輪ゴムは、1本で、約780gぶんの力まで耐えられるの。", "normal", {"type": "formula", "f": "輪ゴム1本 ≒ 780gまで", "note": "そっと吊るしたとき（ここより伸びると切れる）"}, None, se=["shakin"],
  speech="この輪ゴムは、1本で、やく780グラムぶんの、力まで、耐えられるの。")
M("だから、そっと吊るすだけなら、2本で足りるわ。", "normal", {"type": "formula", "f": "1kg → 2本で足りる", "note": "そっと吊るしたとき"}, None,
  speech="だから、そっと、吊るすだけなら、2本で、足りるわ。")
Z("じゃあ、落としたら4本もいったのは、なんでなのだ？", "question", speech="じゃあ、落としたら、4本もいったのは、なんでなのだ？")
M("落ちてくる勢いを止めるとき、輪ゴムには、\n重さの何倍もの力がかかるからよ。", "normal",
  {"type": "twobox", "a": ["そっと吊るす", "1kgぶんの力"], "b": ["落として止める", "約2.7kgぶんの力"]}, D("rubber", 9.6, 10.22, 0.2), se=["hirameki"],
  speech="落ちてくる、勢いを、止めるとき、輪ゴムには、重さの、何倍もの、力が、かかるからよ。")
Z("2.7倍！？ そんなにかかるのだ！？", "alert", se=["shock"], pop="2.7倍！？", speech="2.7倍！？ そんなに、かかるのだ！？")
M("一番伸びたときにね。4本なら、1本あたり約670g。\nギリギリ耐えたのよ。", "normal", {"type": "formula", "f": "2.7kg ÷ 4本 ≒ 670g", "note": "1本の限界 780g に、あと少し"}, None,
  speech="一番、伸びたときにね。4本なら、1本あたり、やく670グラム。ギリギリ、耐えたのよ。")
Z("わかったのだ！ だからバンジージャンプのゴムは、太くて長いのだ！", "hirameki", se=["hirameki"],
  speech="わかったのだ！ だから、バンジージャンプのゴムは、太くて、長いのだ！")
M("正解。長く伸びるゴムで、ゆっくり止めると、\n体にかかる力が小さくなるの。", "happy", {"type": "formula", "f": "長く伸びる → ゆっくり止まる → 力が小さい", "note": "バンジージャンプ・エアバッグと同じ"}, None,
  speech="正解。長く伸びるゴムで、ゆっくり止めると、体に、かかる力が、小さくなるの。")

# ===== 2 紙 =====
M("次は紙。本の山のすき間12cmに、コピー用紙を1枚渡して、\n10円玉をのせていくわ。", "normal",
  {"type": "chapter", "no": 2, "title": "紙1枚の橋に、10円玉は何枚のせられる？"}, None, se=["switch"],
  chapter="02 紙1枚の橋に10円玉は何枚？", speech="次は、紙。本の山の、すき間、12センチに、コピー用紙を、1枚渡して、10円玉を、のせていくわ。")
M("平らな紙は、1枚でもうギリギリ。2枚目でグシャッだった。", "normal", demo=Q("paper", 0.0, 1.45, 0.4),
  speech="平らな紙は、1枚で、もうギリギリ。2枚目で、グシャッだった。")
M("じゃあ、同じ紙をじゃばらに折ったら、何枚のせられると思う？", "think", {"type": "question", "q": "じゃばらに折ったら\n10円玉 何枚？"}, Q("paper", P2, 4.0, 0.25), se=["quiz_q"],
  speech="じゃあ、同じ紙を、じゃばらに、折ったら、何枚、のせられると、思う？")
Z("折っただけで、変わるわけないのだ。……3枚！", "wink", demo=Q("paper", 4.0, 5.2, 0.4), se=["piko"],
  speech="折っただけで、変わるわけ、ないのだ。、、3枚！")
M("じゃあ、のせていくわよ。", "think", {"type": "big", "value": "じゃばら …", "note": "10円玉を、どんどんのせると…"}, D("paper", 5.2, 8.0), se=["pa"],
  speech="じゃあ、のせていくわよ。")
Z("10枚……20枚……まだ落ちないのだ！？", "alert", demo=D("paper", 8.0, 11.2), fx=["lines"], pop="まだ！？", speech="10枚、、20枚、、まだ、落ちないのだ！？")
Z("50枚……ど、どこまでいくのだ……！", "alert", demo=D("paper", 11.2, 14.4), se=["drumroll"], speech="50枚、、ど、どこまで、いくのだ、、！")
M("そして……100枚！", "happy", {"type": "big", "value": "じゃばら ○", "note": "100枚のせても平気！", "at": 0.6}, D("paper", 14.4, 16.6), se=["@end:correct"],
  fx=["zoom", "lines"], pop="100枚！！", fxat=0.6, speech="そして、、100枚！")
Z("3枚どころか、100枚なのだ……", "question", demo=D("paper", 16.6, 19.0, 0.8), speech="3枚どころか、100枚なのだ、、")
M("平らな紙は1枚、じゃばらは100枚。同じ紙なのに、100倍よ。", "happy",
  {"type": "twobox", "a": ["平らな紙", "1枚まで"], "b": ["じゃばら", "100枚でも平気"]}, None, se=["shakin"],
  speech="平らな紙は、1枚、じゃばらは、100枚。同じ紙なのに、100倍よ。")
Z("なんで、折るだけで、そんなに強くなるのだ？", "question", speech="なんで、折るだけで、そんなに、強くなるのだ？")
M("曲がりにくさは、曲げる向きの「高さ」で決まるの。\n平らな紙は、高さが0.1mmしかない。", "normal",
  {"type": "formula", "f": "平らな紙: 高さ 0.1mm", "note": "曲げる向きに、うすい"}, None,
  speech="曲がりにくさは、曲げる向きの、高さで、決まるの。平らな紙は、高さが、0.1ミリしか、ない。")
M("じゃばらに折ると、紙が立って、高さ8mmの板になる。\n高さが大きいほど、ぐんと曲がりにくくなるのよ。", "normal",
  {"type": "twobox", "a": ["平らな紙", "高さ 0.1mm"], "b": ["じゃばら", "高さ 8mm"]}, Q("paper", P2, 3.9, 0.15),
  speech="じゃばらに折ると、紙が立って、高さ、8ミリの、板になる。高さが、大きいほど、ぐんと、曲がりにくく、なるのよ。")
Z("前のパスタと同じなのだ！ 太くすると強いのだ！", "hirameki", se=["hirameki"], speech="前の、パスタと、同じなのだ！ 太くすると、強いのだ！")
M("そう。太くするかわりに、折って高さを出したのね。\nしかも紙は1枚のまま。材料はふやしていないの。", "happy",
  {"type": "formula", "f": "材料はそのまま → 形で強くする", "note": "段ボールの中の波・トタン屋根・コップのすじ"}, None,
  speech="そう。太くする、かわりに、折って、高さを、出したのね。しかも、紙は、1枚のまま。材料は、ふやしていないの。")
Z("段ボールの中が波々なのも、そのためなのだ！", "happy", speech="段ボールの中が、なみなみなのも、そのためなのだ！")
M("その通り。軽くて強い、形の工夫ね。", "happy", speech="その通り。軽くて、強い、形の工夫ね。")

# ===== まとめ =====
SUM = ["落とすと輪ゴムに約2.7倍の力（4本で止まった）", "そっと吊るすなら2本でOK（1本 約780gまで）",
       "紙はじゃばらに折ると、10円玉100枚でも平気", "材料はそのまま、形で強くする（段ボール）"]
M("まとめ！ 落ちる物を止めると、重さの何倍もの力がかかる。\n輪ゴムは4本で止まったわ。", "happy", {"type": "summary", "items": SUM, "n": 1}, None,
  se=["switch"], chapter="まとめ", speech="まとめ！ 落ちる物を、止めると、重さの、何倍もの力が、かかる。輪ゴムは、4本で、止まったわ。")
M("そっと吊るすだけなら、2本で足りる。", "normal", {"type": "summary", "items": SUM, "n": 2, "cont": True}, None, se=["pa"],
  speech="そっと、吊るすだけなら、2本で、足りる。")
Z("紙はじゃばらに折ると、100枚でも平気なのだ！", "happy", {"type": "summary", "items": SUM, "n": 3, "cont": True}, None, se=["pa"],
  speech="紙は、じゃばらに、折ると、100枚でも、平気なのだ！")
M("材料をふやさずに、形で強くする。段ボールと同じね。", "normal", {"type": "summary", "items": SUM, "n": 4, "cont": True}, None, se=["pa"],
  speech="材料を、ふやさずに、形で、強くする。段ボールと、同じね。")
M("で、ずんだもんの予想は、2本と3枚。", "think", {"type": "big", "value": "2問とも ×", "note": "2本 → 4本 ／ 3枚 → 100枚"}, None, se=["tsukkomi"], pop="2問とも外れ！",
  speech="で、ずんだもんの、予想は、2本と、3枚。")
Z("……ずんだ餅を、じゃばらに折って、強くするのだ！", "wink", {"type": "big", "value": "じゃばら餅？", "note": "……強くなるのだ？"}, None, se=["piko"],
  speech="ずんだもちを、じゃばらに、折って、強くするのだ！")
M("それは、ただの、つぶれたお餅よ！", "think", se=["tsukkomi"], fx=["shake", "stop"], pop="つぶれただけ！", speech="それは、ただの、つぶれた、おもちよ！")
Z("……やっぱり、1個ほしいのだ。", "question", {"type": "big", "value": "ずんだ餅 ×1", "note": "……1個だけでいいのだ"}, None, se=["manuke"],
  speech="やっぱり、1個、ほしいのだ。")
M("……しかたないわね。今日も1個だけよ。", "happy", {"type": "big", "value": "ずんだ餅 ×1 ○", "note": "しかたないわね"}, None, se=["kira"],
  speech="しかたないわね。今日も、1個だけよ。")
Z("やったのだー！", "happy", pop="やった！", speech="やったのだあー！")
M("みんなは何本、何枚だと思った？ コメントで教えてね。", "happy", {"type": "question", "q": "何本・何枚だと思った？\nコメント欄で教えて！"}, None, se=["kira"],
  speech="みんなは、なんぼん、何枚だと思った？ コメントで、教えてね。")
Z("チャンネル登録もよろしくなのだ！", "happy", se=["@end:chanchan"])

out = {"title": "数で勝負！第2弾",
       "voices": {"z": {"name": "ずんだもん", "speaker": 3, "speed": 1.3, "pitch": 0.0, "intonation": 1.3},
                  "m": {"name": "四国めたん", "speaker": 2, "speed": 1.27, "pitch": 0.0, "intonation": 1.2}},
       "lines": L}
Path(__file__).with_name("script2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(len(L), "lines", sum(len(l["text"]) for l in L), "chars")
