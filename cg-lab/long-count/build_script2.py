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


TITLE = {"type": "title", "title": "数で勝負！ 何本・何枚クイズ", "sub": "3DCGで確かめる「重ねると強くなる」の物理"}

# ===== オープニング =====
FZP = {"src": "pasta", "from": 0.0, "to": 0.03, "rate": 0.01, "quiet": True}       # おもりが落ちる直前で止める
FZT = {"src": "tissue", "from": 0.08, "to": 0.1, "rate": 0.01, "quiet": True}
M("ずんだもん、クイズよ。本の山のあいだにパスタを渡して、1kgのおもりを落とすの。", "normal",
  {"type": "question", "q": "パスタ何本で\n1kgのおもりを\n支えられる？"}, {"src": "pasta", "from": 4.8, "to": 6.0, "rate": 0.3, "quiet": True}, se=["quiz_q"], chapter="オープニング",
  speech="ずんだもん、クイズよ。本の山のあいだに、パスタを渡して、1キロの、おもりを落とすの。")
Z("1本で十分なのだ。パスタはかたいのだ！", "wink", demo={"src": "pasta", "from": 6.0, "to": 7.8, "rate": 0.6, "quiet": True}, se=["piko"], speech="1本で、十分なのだ。パスタは、かたいのだ！")
M("ブッブー。1本だと、一瞬でポキッ。", "happy", {"type": "big", "value": "1本 ×", "note": "落ちた瞬間に、ポキッ", "at": 0.2}, D("pasta", 0.0, 2.2, 0.6),
  fx=["zoom"], fxat=0.2, speech="ブッブー。1本だと、一瞬で、ポキッ。")
Z("1本じゃダメなのだ！？ じゃあ、どれだけいるのだ！？", "alert", {"type": "big", "value": "？本", "note": "1kgを支えるには？"}, {"src": "pasta", "from": 13.12, "to": 13.5, "rate": 0.1, "quiet": True},
  se=["shock"], fx=["shake", "lines"], pop="何本！？", speech="1本じゃ、ダメなのだ！？ じゃあ、どれだけ、いるのだ！？")
M("もう1問。ティッシュを張ったびんに、鉄球を落とすわ。", "think",
  {"type": "question", "q": "ティッシュ何枚で\n鉄球を\n受け止められる？"}, {"src": "tissue", "from": 0.0, "to": 0.17, "rate": 0.06, "quiet": True}, se=["pa"],
  speech="もう1問。ティッシュを張ったびんに、鉄球を落とすわ。")
M("1枚だと、スポッと突きぬける。", "normal", demo={"src": "tissue", "from": 0.17, "to": 1.9, "rate": 0.8, "quiet": True}, speech="1枚だと、スポッと、突きぬける。")
M("今日は「数で勝負」。2問とも、3DCGの実験で確かめるわよ。", "happy", TITLE, None, se=["jajan"],
  speech="今日は、数で勝負。2問とも、3DCGの実験で、確かめるわよ。")
Z("2問とも当てて、ずんだ餅をおごってもらうのだ！", "happy", se=["kira"], speech="2問とも当てて、ずんだもちを、おごってもらうのだ！")

# ===== 1 パスタ =====
M("まずはパスタ。すき間は20cm。スパゲッティを並べて、\n4.5cmの高さから、1kgのおもりを落とすわ。", "normal",
  {"type": "chapter", "no": 1, "title": "パスタ何本で1kgを支えられる？"}, {"src": "pasta", "from": 7.9, "to": 9.2, "rate": 0.2, "quiet": True}, se=["switch"],
  chapter="01 パスタ何本で1kgを支えられる？", speech="まずは、パスタ。すき間は、20センチ。スパゲッティを並べて、4.5センチの高さから、1キロの、おもりを落とすわ。")
M("1本はダメだった。ずんだもん、何本だと思う？", "think", {"type": "question", "q": "1kgを支えるには\nパスタ何本？"}, {"src": "pasta", "from": 0.0, "to": 0.6, "rate": 0.2, "quiet": True}, se=["quiz_q"],
  speech="1本は、ダメだった。ずんだもん、なんぼんだと、思う？")
Z("んー……5本！ 5本あれば、ぼくの体重だって支えられるのだ！", "wink", demo={"src": "pasta", "from": 0.6, "to": 2.2, "rate": 0.5, "quiet": True}, se=["piko"], speech="んー、、ごほん！ ごほんあれば、ぼくの体重だって、支えられるのだ！")
M("じゃあ、ずんだもんの5本。", "think", {"type": "big", "value": "5本 …", "note": "1kgを落とすと…"}, {"src": "pasta", "from": 2.3, "to": 2.38, "rate": 0.05, "quiet": True}, se=["pa"],
  speech="じゃあ、ずんだもんの、ごほん。")
Z("あっ、ダメなのだ……", "question", {"type": "big", "value": "5本 ×", "note": "0.2秒しかもたない", "at": 0.25}, D("pasta", 2.38, 4.7, 0.8), pop="ダメ…", fxat=0.25, pre=0.5,
  speech="あっ、ダメなのだ、、")
M("ずんだもんの体重どころか、1kgも無理ね。", "happy", demo=D("pasta", 2.5, 4.0, 0.6), se=["tsukkomi"], fx=["shake", "stop"], pop="1kgも無理！",
  speech="ずんだもんの、体重どころか、1キロも、無理ね。")
M("10本だと……", "think", {"type": "big", "value": "10本 …", "note": "少しだけ耐えて…"}, {"src": "pasta", "from": 4.8, "to": 5.3, "rate": 0.4, "quiet": True}, se=["pa"],
  speech="じゅっぽんだと、、")
Z("やっぱり折れたのだ！", "alert", {"type": "big", "value": "10本 ×", "note": "0.6秒で折れた", "at": 0.15}, D("pasta", 5.35, 7.8), fx=["shake"], pop="ポキッ！", fxat=0.15, pre=0.5,
  speech="やっぱり、折れたのだ！")
M("20本。今度は、しなりながら耐えているわ。", "normal", {"type": "big", "value": "20本 …", "note": "しなって、ミシミシ"}, {"src": "pasta", "from": 7.9, "to": 9.6, "rate": 0.7, "quiet": True},
  speech="にじゅっぽん。今度は、しなりながら、耐えているわ。")
Z("耐えるのだ、がんばるのだー！", "alert", demo={"src": "pasta", "from": 9.6, "to": 10.6, "rate": 0.4, "quiet": True}, se=["drumroll"], fx=["lines"], speech="耐えるのだ！ がんばるのだあー！")
Z("ああっ、3秒もって折れたのだ！", "alert", {"type": "big", "value": "20本 ×", "note": "3秒耐えて、ポキッ", "at": 0.05}, D("pasta", 10.62, 13.05, 0.9),
  fx=["zoom", "shake"], pop="ポキッ！", fxat=0.05, pre=0.5, speech="ああっ！ 3秒もって、折れたのだ！")
M("そして25本……", "think", {"type": "big", "value": "25本 …", "note": "これでどうだ"}, {"src": "pasta", "from": 13.1, "to": 13.2, "rate": 0.06, "quiet": True}, se=["drumroll"], speech="そして、25本、、")
Z("1秒……2秒……3秒……！", "alert", demo=D("pasta", 13.2, 16.6), fx=["lines"], speech="いちびょう、、にびょう、、さんびょう、、！")
Z("耐えたのだー！！", "happy", {"type": "big", "value": "25本 ○", "note": "1kgを支えた！"}, D("pasta", 16.6, 18.5), se=["@end:correct"],
  fx=["zoom", "lines"], pop="耐えた！！", speech="耐えたのだあー！！")
M("しなりながらも、1kgをしっかり支えているわね。", "happy", demo=D("pasta", 18.5, 19.95, 0.5), speech="しなりながらも、1キロを、しっかり、支えているわね。")
M("パスタ1本が、真ん中で支えられるのは、そっとのせても40〜50g。", "normal", {"type": "formula", "f": "1本 ≒ 40〜50g", "note": "すき間20cm・真ん中に、そっとのせたとき"}, None, se=["shakin"],
  speech="パスタ1本が、真ん中で、支えられるのは、そっと、のせても、40から、50グラム。")
M("並べると、強さはパスタの数に比例するの。\nそっとのせるだけでも、22本は必要ね。", "normal", {"type": "formula", "f": "1000g ÷ 45g ≒ 22本", "note": "そっとのせたとき（並べただけなら、数に比例）"}, None,
  speech="並べると、強さは、パスタの数に、比例するの。そっと、のせるだけでも、22本は、必要ね。")
Z("落としたのに25本で耐えたのは、なんでなのだ？", "question", speech="落としたのに、25本で、耐えたのは、なんでなのだ？")
M("パスタがしなって、落ちた勢いを吸いとったからよ。\nかたいままだったら、もっと本数がいるわ。", "normal", {"type": "formula", "f": "しなる → 勢いを吸いとる", "note": "この実験の条件では 25本で耐えた"}, D("pasta", 13.1, 15.0, 0.5),
  speech="パスタが、しなって、落ちた勢いを、吸いとったからよ。かたいままだったら、もっと、本数がいるわ。")
Z("じゃあ、太いパスタなら、1本でも強いのだ？", "question", speech="じゃあ、太いパスタなら、1本でも、強いのだ？")
M("いい質問。折れにくさは、太さの3乗で増えるの。太さが2倍なら、8倍よ。", "normal",
  {"type": "twobox", "a": ["太さ 2倍", "折れにくさ 8倍"], "b": ["本数 2倍", "折れにくさ 2倍"]}, None, se=["hirameki"],
  speech="いい質問。折れにくさは、太さの、3乗で増えるの。太さが2倍なら、8倍よ。")
Z("8倍！？ 2倍じゃないのだ！？", "alert", se=["shock"], pop="8倍！？", speech="8倍！？ 2倍じゃ、ないのだ！？")
M("4本をたばねると、太さはおよそ2倍になるの。", "normal",
  {"type": "twobox", "a": ["ばらばら4本", "強さ 4本ぶん"], "b": ["たばねた4本", "強さ 8本ぶん"]}, None,
  speech="4本を、たばねると、太さは、およそ2倍に、なるの。")
M("だから、たばねた4本は、\nばらばらの4本より、ずっと強いのよ。", "happy",
  speech="だから、たばねた4本は、ばらばらの4本より、ずっと、強いのよ。")
Z("わかったのだ！ パスタをのりでくっつけて、ラザニアにするのだ！", "wink", se=["piko"], speech="わかったのだ！ スパゲッティを、のりで、くっつけて、ラザニアにするのだ！")
M("ラザニアは最初から板よ！", "think", se=["tsukkomi"], fx=["shake", "stop"], pop="最初から板！", speech="ラザニアは、最初から、板よ！")
M("でも考え方は正解。細い板をはり合わせた「集成材」も、\nくっつけて1つの太い木にして、強くしているの。", "happy",
  {"type": "formula", "f": "細い材料をくっつける → 太い部材", "note": "集成材（はり合わせた木）・橋のけた"}, None,
  speech="でも、考え方は、正解。細い板を、はり合わせた、集成材も、くっつけて、1つの、太い木にして、強くしているの。")

# ===== 2 ティッシュ =====
M("次はティッシュ。びんの口に張って、32cmの高さから、\n直径4cm、263gの鉄球を落とすわ。", "normal",
  {"type": "chapter", "no": 2, "title": "ティッシュ何枚で鉄球を受け止める？"}, {"src": "tissue", "from": 6.54, "to": 7.0, "rate": 0.06, "quiet": True}, se=["switch"],
  chapter="02 ティッシュ何枚で鉄球を受け止める？", speech="次は、ティッシュ。びんの口に張って、32センチの高さから、直径4センチ、263グラムの、鉄球を落とすわ。")
M("1枚は突きぬけた。今度は、何枚だと思う？", "think", {"type": "question", "q": "鉄球を受け止めるには\nティッシュ何枚？"}, {"src": "tissue", "from": 0.17, "to": 0.6, "rate": 0.15, "quiet": True}, se=["quiz_q"], speech="1枚は、突きぬけた。今度は、何枚だと思う？")
Z("さっきの失敗で学んだのだ。多めに……100枚なのだ！", "wink", demo={"src": "tissue", "from": 0.6, "to": 1.9, "rate": 0.4, "quiet": True}, se=["piko"], speech="さっきの失敗で、学んだのだ。多めに、、、100枚なのだ！")
M("箱ごと使う気ね。まずは2枚。", "happy", {"type": "big", "value": "2枚 …", "note": "32cmから落とすと…"}, {"src": "tissue", "from": 2.0, "to": 2.02, "rate": 0.01, "quiet": True}, se=["pa"],
  speech="箱ごと、使う気ね。まずは、2枚。")
Z("ビリッ！ 2枚もダメなのだ！", "alert", {"type": "big", "value": "2枚 ×", "note": "一瞬でビリッ", "at": 0.15}, {"src": "tissue", "from": 2.02, "to": 4.0, "rate": 1.0}, fx=["shake"], pop="ビリッ！", fxat=0.3, pre=0.55,
  speech="ビリッ！ 2枚も、ダメなのだ！")
M("4枚だと……", "think", {"type": "big", "value": "4枚 …", "note": "少し減速して…"}, {"src": "tissue", "from": 4.14, "to": 4.16, "rate": 0.01, "quiet": True}, se=["pa"], speech="4枚だと、、")
Z("またやぶれたのだ！", "alert", {"type": "big", "value": "4枚 ×", "note": "少し遅くなっただけ", "at": 0.4}, {"src": "tissue", "from": 4.16, "to": 6.4, "rate": 1.0}, fx=["shake"], pop="ビリッ！", fxat=0.3, pre=0.55,
  speech="また、やぶれたのだ！")
M("8枚にすると、一度、止まりかけて……", "think", {"type": "big", "value": "8枚 …", "note": "止まりかけて…"}, {"src": "tissue", "from": 6.54, "to": 6.95, "rate": 0.2, "quiet": True}, se=["pa"],
  speech="8枚にすると、一度、止まりかけて、、")
Z("やぶれたのだー！ おしいのだ！", "alert", {"type": "big", "value": "8枚 ×", "note": "止まりかけて、ビリッ", "at": 0.45}, {"src": "tissue", "from": 6.95, "to": 8.4, "rate": 1.0}, 
  fx=["zoom", "shake"], pop="ビリッ！", fxat=0.45, pre=0.5, speech="やぶれたのだあー！ おしいのだ！")
M("じゃあ倍にして、16枚。", "think", {"type": "big", "value": "16枚 …", "note": "倍にすると…"}, {"src": "tissue", "from": 9.96, "to": 9.98, "rate": 0.01, "quiet": True}, se=["drumroll"], speech="じゃあ、倍にして、16枚。")
Z("受け止めたのだー！！", "happy", {"type": "big", "value": "16枚 ○", "note": "鉄球を受け止めた！", "at": 0.2}, D("tissue", 9.98, 13.0), se=["@end:correct"],
  fx=["zoom", "lines"], pop="受け止めた！！", fxat=0.2, speech="受け止めたのだあー！！")
M("ぐーっと沈んで、はね返って、ちゃんと止まったわね。", "happy", demo=D("tissue", 10.2, 13.6, 0.7), speech="ぐーっと沈んで、はね返って、ちゃんと、止まったわね。")
Z("……100枚って言ったから、ぼくの勝ちなのだ！", "wink", demo=D("tissue", 13.6, 16.4), se=["piko"], speech="100枚って、言ったから、ぼくの、勝ちなのだ！")
M("多すぎても正解にはなりません！", "think", se=["tsukkomi"], fx=["shake", "stop"], pop="多すぎ！", speech="多すぎても、正解には、なりません！")
M("ティッシュは、1枚ずつ同じ深さまでのびると破れるの。\n枚数が多いほど、破れるまでに吸いとれるエネルギーが増える。", "normal",
  {"type": "formula", "f": "吸いとれるエネルギー ∝ 枚数", "note": "どの枚数も、同じ深さ（約5cm）まで のびると破れる"}, None, se=["shakin"],
  speech="ティッシュは、1枚ずつ、同じ深さまで、のびると、やぶれるの。枚数が多いほど、やぶれるまでに、吸いとれる、エネルギーが、増える。")
M("鉄球のエネルギーを100とすると、受け止められるのはこう。\n8枚だと少し足りなくて、16枚なら足りたのね。", "normal",
  {"type": "table", "rows": [["1枚", "12", "×"], ["4枚", "48", "×"], ["8枚", "96", "×"], ["16枚", "192", "○"]], "hl": 3}, None,
  speech="鉄球の、エネルギーを、100とすると、受け止められるのは、こう。8枚だと、少し足りなくて、16枚なら、足りたのね。")
M("じゃあ問題。鉄球を落とさずに、そっとのせたら、\nティッシュは何枚いると思う？", "think",
  {"type": "question", "q": "そっとのせたら\nティッシュ何枚？"}, None, se=["quiz_q"],
  speech="じゃあ問題。鉄球を、落とさずに、そっと、のせたら、ティッシュは、何枚いると思う？")
Z("そっとなら……1枚でいけるのだ！", "hirameki", se=["hirameki"], speech="そっとなら、、1枚で、いけるのだ！")
M("正解！ 263gの重さだけなら、1枚でも破れないの。\nこわいのは重さじゃなくて、落ちてくる勢いなのよ。", "happy",
  {"type": "twobox", "a": ["そっと", "1枚でOK"], "b": ["落とす", "16枚いる"]}, None, se=["correct"], pop="正解！",
  speech="正解！ 263グラムの、重さだけなら、1枚でも、やぶれないの。こわいのは、重さじゃなくて、落ちてくる、勢いなのよ。")
M("吸いとれるエネルギーは、力×止まるまでの距離。\nティッシュは、枚数をふやして、力を大きくしたのね。", "normal",
  {"type": "formula", "f": "エネルギー ＝ 力 × 距離", "note": "ティッシュ: 距離は同じ（約5cm）で、力を枚数倍"}, None,
  speech="吸いとれるエネルギーは、力かける、止まるまでの距離。ティッシュは、枚数をふやして、力を大きくしたのね。")
Z("じゃあ、距離を長くしたらどうなるのだ？", "question", speech="じゃあ、距離を、長くしたら、どうなるのだ？")
M("同じエネルギーを、小さな力で受け止められる。\nそれがエアバッグ。ふくらんで、ゆっくりちぢんで止めるの。", "happy",
  {"type": "twobox", "a": ["ティッシュ", "距離そのまま\n力を大きく"], "b": ["エアバッグ", "距離を長く\n力を小さく"]}, None,
  speech="同じエネルギーを、小さな力で、受け止められる。それが、エアバッグ。ふくらんで、ゆっくり、ちぢんで、止めるの。")
Z("だから、ぶつかっても、ケガしにくいのだ！", "hirameki", {"type": "formula", "f": "止まる距離 長い → 体にかかる力 小さい", "note": "エアバッグ・クッション・着地でひざを曲げる"}, None, se=["hirameki"],
  speech="だから、ぶつかっても、ケガしにくいのだ！")
M("そう。ひざを曲げて着地するのも、同じしくみよ。", "happy", speech="そう。ひざを曲げて、着地するのも、同じしくみよ。")

# ===== まとめ =====
SUM = ["パスタは並べた数に比例（落とすと25本で耐えた）", "たばねて太くすると、もっと強い（太さ2倍で8倍）",
       "ティッシュは枚数ぶん勢いを吸う（落とすと16枚）", "止まる距離が長いと、力は小さい（エアバッグ）"]
M("まとめ！ パスタは並べると、数に比例して強くなる。\n落とした1kgは、25本で耐えたわ。", "happy", {"type": "summary", "items": SUM, "n": 1}, None,
  se=["switch"], chapter="まとめ", speech="まとめ！ パスタは、並べると、数に、比例して、強くなる。落とした1キロは、25本で、耐えたわ。")
M("たばねて太くすると、もっと強い。", "normal", {"type": "summary", "items": SUM, "n": 2, "cont": True}, None, se=["pa"],
  speech="たばねて、太くすると、もっと強い。")
Z("ティッシュは、枚数ぶん勢いを吸うのだ！ 落とすと16枚いったのだ！", "happy", {"type": "summary", "items": SUM, "n": 3, "cont": True}, None, se=["pa"],
  speech="ティッシュは、枚数ぶん、勢いを、吸うのだ！ 落とすと、16枚、いったのだ！")
M("止まる距離を長くすると、力は小さくなる。それがエアバッグね。", "normal", {"type": "summary", "items": SUM, "n": 4, "cont": True}, None, se=["pa"],
  speech="止まる距離を、長くすると、力は、小さくなる。それが、エアバッグね。")
Z("そっとのせる問題は当たったから、ずんだ餅をおごってほしいのだ！", "wink", se=["piko"], speech="そっとのせる問題は、当たったから、ずんだもちを、おごってほしいのだ！")
M("本番の2問は、どっちも外れよね。", "think", {"type": "big", "value": "2問とも ×", "note": "5本 → 25本 ／ 100枚 → 16枚"}, None, se=["tsukkomi"], fx=["shake", "stop"], pop="2問とも外れ！", speech="本番の2問は、どっちも、はずれよね。")
Z("……ずんだ餅、1個だけでいいのだ。", "question", {"type": "big", "value": "ずんだ餅 ×1", "note": "……1個だけでいいのだ"}, None, se=["manuke"], speech="ずんだもち、1個だけで、いいのだ。")
M("……しかたないわね。1個だけよ。", "happy", {"type": "big", "value": "ずんだ餅 ×1 ○", "note": "しかたないわね"}, None, se=["kira"], speech="しかたないわね。1個だけよ。")
Z("やったのだー！", "happy", pop="やった！", speech="やったのだあー！")
M("みんなは何本、何枚だと思った？ コメントで教えてね。", "happy", {"type": "question", "q": "何本・何枚だと思った？\nコメント欄で教えて！"}, None, se=["kira"],
  speech="みんなは、なんぼん、何枚だと思った？ コメントで、教えてね。")
Z("チャンネル登録もよろしくなのだ！", "happy", se=["@end:chanchan"])

out = {"title": "数で勝負！何本・何枚クイズ",
       "voices": {"z": {"name": "ずんだもん", "speaker": 3, "speed": 1.3, "pitch": 0.0, "intonation": 1.3},
                  "m": {"name": "四国めたん", "speaker": 2, "speed": 1.27, "pitch": 0.0, "intonation": 1.2}},
       "lines": L}
Path(__file__).with_name("script2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(len(L), "lines", sum(len(l["text"]) for l in L), "chars")
