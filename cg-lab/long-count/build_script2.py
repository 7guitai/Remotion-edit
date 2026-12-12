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


def ln(who, text, emo="normal", slide=None, demo=None, se=(), fx=(), pop=None, chapter=None, speech=None, fxat=0.0):
    global CH
    if chapter:
        CH = chapter
    L.append({"id": f"c{len(L)+1:02d}", "who": who, "emo": emo, "text": text, "speech": speech or text.replace("\n", ""),
              "slide": slide, "demo": demo, "se": list(se), "fx": list(fx), "pop": pop, "fxat": fxat, "chapter": CH})


def Z(*a, **k): ln("z", *a, **k)
def M(*a, **k): ln("m", *a, **k)
def D(src, a, b, rate=1.0): return {"src": src, "from": a, "to": b, "rate": rate}


TITLE = {"type": "title", "title": "数で勝負！ 何本・何枚クイズ", "sub": "3DCGで確かめる「重ねると強くなる」の物理"}

# ===== オープニング =====
M("ずんだもん、クイズよ。本の山のあいだにパスタを渡して、1kgのおもりを落とすの。", "normal",
  {"type": "question", "q": "パスタ何本で\n1kgのおもりを\n支えられる？"}, D("pasta", 0.0, 2.3), se=["quiz_q"], chapter="オープニング",
  speech="ずんだもん、クイズよ。本の山のあいだに、パスタを渡して、1キロの、おもりを落とすの。")
Z("1本で十分なのだ。パスタはかたいのだ！", "wink", demo=D("pasta", 2.3, 4.6, 0.8), se=["piko"], speech="1本で、十分なのだ。パスタは、かたいのだ！")
M("ブッブー。1本どころか、10本でもポキッと折れるの。", "happy", {"type": "big", "value": "？本", "note": "10本でも、ポキッ"}, D("pasta", 4.8, 7.6),
  se=["@end:dodon"], fx=["zoom"], speech="ブッブー。1本どころか、10本でも、ポキッと折れるの。")
Z("10本でも！？ じゃあ何本いるのだ！？", "alert", demo=D("pasta", 7.9, 10.2), se=["shock"], fx=["shake", "lines"], pop="10本でも！？",
  speech="10本でも！？ じゃあ、何本いるのだ！？")
M("もう1問。ガラスびんの口にティッシュを張って、上から鉄球を落とすわ。", "think",
  {"type": "question", "q": "ティッシュ何枚で\n鉄球を\n受け止められる？"}, D("tissue", 0.0, 2.0), se=["pa"],
  speech="もう1問。ガラスびんの口に、ティッシュを張って、上から、鉄球を落とすわ。")
M("今日は「数で勝負」。何本、何枚で耐えられるか、3DCGの実験で確かめるわよ。", "happy", TITLE, None, se=["jajan"],
  speech="今日は、数で勝負。何本、何枚で、耐えられるか、3DCGの実験で、確かめるわよ。")
Z("2問とも当てて、めたんにずんだ餅をおごってもらうのだ！", "happy", se=["kira"], speech="2問とも当てて、めたんに、ずんだもちを、おごってもらうのだ！")
M("当たったらね。", "normal", speech="当たったらね。")

# ===== 1 パスタ =====
M("まずはパスタ。すき間は20cm。ふつうのスパゲッティを並べて、真ん中に1kgのおもりを落とすわ。", "normal",
  {"type": "chapter", "no": 1, "title": "パスタ何本で1kgを支えられる？"}, {"src": "pasta", "from": 13.2, "to": 14.0, "rate": 0.05, "quiet": True}, se=["switch"],
  chapter="01 パスタ何本で1kgを支えられる？", speech="まずは、パスタ。すき間は、20センチ。ふつうの、スパゲッティを並べて、真ん中に、1キロの、おもりを落とすわ。")
M("ずんだもん、何本だと思う？", "think", {"type": "question", "q": "1kgを支えるには\nパスタ何本？"}, "keep", se=["quiz_q"])
Z("うーん……5本！ 5本あれば、ぼくの体重だって支えられるのだ！", "wink", demo="keep", se=["piko"], speech="うーん、、5本！ 5本あれば、ぼくの体重だって、支えられるのだ！")
M("じゃあ、1本からいくわよ。", "normal", demo={"src": "pasta", "from": 0.0, "to": 0.05, "rate": 0.05, "quiet": True}, se=["pa"], speech="じゃあ、1本から、いくわよ。")
Z("一瞬で折れたのだー！", "alert", {"type": "big", "value": "1本 ×", "note": "落ちた瞬間に、ポキッ", "at": 0.1}, D("pasta", 0.0, 2.25, 0.6), se=["shock"], fx=["shake"],
  pop="ポキッ！", fxat=0.1, speech="一瞬で、折れたのだー！")
M("じゃあ、ずんだもんの5本。", "think", demo={"src": "pasta", "from": 2.3, "to": 2.42, "rate": 0.1, "quiet": True}, se=["pa"], speech="じゃあ、ずんだもんの、5本。")
Z("あっ、ダメなのだ……", "question", {"type": "big", "value": "5本 ×", "note": "0.2秒しかもたない", "at": 0.2}, D("pasta", 2.42, 4.75), se=["manuke"], pop="ダメ…", fxat=0.2,
  speech="あっ、ダメなのだ、、")
M("ほら、ずんだもんの体重どころか、1kgも無理ね。", "happy", demo=D("pasta", 4.8, 5.3, 0.5), se=["tsukkomi"], fx=["shake", "stop"], pop="1kgも無理！",
  speech="ほら、ずんだもんの体重どころか、1キロも、無理ね。")
M("10本だと、少しだけ耐えて……", "think", {"type": "big", "value": "10本 ×", "note": "0.6秒で折れた", "at": 1.3}, D("pasta", 5.3, 7.85), se=["pa"],
  speech="10本だと、少しだけ、耐えて、")
M("20本。今度は、しなりながら耐えているわ。", "normal", {"type": "big", "value": "20本 …", "note": "しなって、ミシミシ"}, D("pasta", 7.9, 10.4),
  speech="20本。今度は、しなりながら、耐えているわ。")
Z("耐えるのだ、がんばるのだー！", "alert", demo={"src": "pasta", "from": 9.6, "to": 10.6, "rate": 0.35, "quiet": True}, se=["drumroll"], fx=["lines"], speech="耐えるのだ、がんばるのだー！")
Z("ああっ、3秒もって折れたのだ！", "alert", {"type": "big", "value": "20本 ×", "note": "3秒耐えて、ポキッ", "at": 0.1}, D("pasta", 10.62, 13.05, 0.9), se=["impact"],
  fx=["zoom", "shake"], pop="ポキッ！", fxat=0.1, speech="ああっ、3秒もって、折れたのだ！")
M("そして25本……", "think", demo={"src": "pasta", "from": 13.1, "to": 13.3, "rate": 0.15, "quiet": True}, se=["drumroll"], speech="そして、25本、、")
Z("耐えたのだー！！", "happy", {"type": "big", "value": "25本 ○", "note": "1kgを支えた！", "at": 0.15}, D("pasta", 13.3, 18.0), se=["@end:correct"],
  fx=["zoom", "lines"], pop="耐えた！！", fxat=0.15)
M("パスタ1本が、真ん中で支えられるのは、だいたい40から50g。", "normal", {"type": "formula", "f": "1本 ≒ 40〜50g", "note": "すき間20cm・真ん中に重さをかけたとき"}, None, se=["shakin"],
  speech="パスタ1本が、真ん中で、支えられるのは、だいたい、40から、50グラム。")
M("並べると、強さは本数に比例するの。1kgなら、20本ちょっとが必要ね。", "normal", {"type": "formula", "f": "1000g ÷ 45g ≒ 22本", "note": "並べただけなら、強さは本数に比例"}, None,
  speech="並べると、強さは、本数に、比例するの。1キロなら、20本ちょっとが、必要ね。")
Z("じゃあ、太いパスタ1本なら、何本ぶんなのだ？", "question", se=["me_ten"], speech="じゃあ、太いパスタ1本なら、何本ぶんなのだ？")
M("いい質問。曲げる強さは、太さの3乗で増えるの。太さが2倍なら、強さは8倍。", "normal",
  {"type": "twobox", "a": ["太さ 2倍", "曲げる強さ 8倍"], "b": ["本数 2倍", "曲げる強さ 2倍"]}, None, se=["hirameki"],
  speech="いい質問。曲げる強さは、太さの、3乗で増えるの。太さが2倍なら、強さは、8倍。")
M("だから、4本をぴったりくっつけて1本の太い棒にすると、\nばらばらの4本より強くなるのよ。", "normal",
  {"type": "formula", "f": "くっつけた4本 ＞ ばらばらの4本", "note": "一緒に曲がると、外側がのびにくい"}, None,
  speech="だから、4本を、ぴったりくっつけて、1本の、太い棒にすると、ばらばらの4本より、強くなるのよ。")
Z("わかったのだ！ パスタをのりでくっつけて、ラザニアにするのだ！", "wink", se=["piko"], speech="わかったのだ！ パスタを、のりでくっつけて、ラザニアにするのだ！")
M("ラザニアは最初から板よ！", "think", se=["tsukkomi"], fx=["shake", "stop"], pop="最初から板！", speech="ラザニアは、最初から、板よ！")
M("でも考え方は正解。橋や建物の柱も、細い材料を\nくっつけて、1つの太い部材にして強くしているの。", "happy", demo=D("pasta", 15.0, 20.0, 0.6),
  speech="でも、考え方は、正解。橋や、建物の柱も、細い材料を、くっつけて、1つの、太い部材にして、強くしているの。")

# ===== 2 ティッシュ =====
M("次はティッシュ。びんの口に張って、32cmの高さから、263gの鉄球を落とすわ。", "normal",
  {"type": "chapter", "no": 2, "title": "ティッシュ何枚で鉄球を受け止める？"}, {"src": "tissue", "from": 0.0, "to": 0.1, "rate": 0.03, "quiet": True}, se=["switch"],
  chapter="02 ティッシュ何枚で鉄球を受け止める？", speech="次は、ティッシュ。びんの口に張って、32センチの高さから、263グラムの、鉄球を落とすわ。")
M("今度は、何枚だと思う？", "think", {"type": "question", "q": "鉄球を受け止めるには\nティッシュ何枚？"}, "keep", se=["quiz_q"], speech="今度は、何枚だと思う？")
Z("さっきの失敗で学んだのだ。多めに……100枚なのだ！", "wink", demo="keep", se=["piko"], speech="さっきの失敗で、学んだのだ。多めに、、100枚なのだ！")
M("箱ごと使う気ね。じゃあ、1枚から。", "happy", demo={"src": "tissue", "from": 0.1, "to": 0.12, "rate": 0.05, "quiet": True}, se=["pa"], speech="箱ごと、使う気ね。じゃあ、1枚から。")
Z("スポッと突きぬけたのだ！", "alert", {"type": "big", "value": "1枚 ×", "note": "ほとんど減速しない", "at": 0.3}, D("tissue", 0.1, 1.95), se=["shock"], fx=["shake"],
  pop="スポッ！", fxat=0.3, speech="スポッと、突きぬけたのだ！")
M("2枚、4枚でも……", "normal", {"type": "big", "value": "2枚 × 4枚 ×", "note": "どちらも一瞬でビリッ", "at": 0.5}, D("tissue", 2.0, 4.65), se=["pa"],
  speech="2枚、4枚でも、、")
M("8枚にすると、一度止まりかけて……", "think", demo={"src": "tissue", "from": 6.5, "to": 6.95, "rate": 0.6, "quiet": True}, se=["pa"], speech="8枚にすると、一度、止まりかけて、")
Z("やぶれたのだー！ おしいのだ！", "alert", {"type": "big", "value": "8枚 ×", "note": "止まりかけて、ビリッ", "at": 0.3}, D("tissue", 6.95, 8.4), se=["impact"],
  fx=["zoom", "shake"], pop="ビリッ！", fxat=0.3, speech="やぶれたのだー！ おしいのだ！")
M("じゃあ倍にして、16枚。", "think", demo={"src": "tissue", "from": 9.9, "to": 10.1, "rate": 0.4, "quiet": True}, se=["drumroll"], speech="じゃあ、倍にして、16枚。")
Z("受け止めたのだー！！", "happy", {"type": "big", "value": "16枚 ○", "note": "鉄球を受け止めた！", "at": 0.2}, D("tissue", 10.1, 13.5), se=["@end:correct"],
  fx=["zoom", "lines"], pop="受け止めた！！", fxat=0.2)
Z("……100枚って言ったから、ぼくの勝ちなのだ！", "wink", demo=D("tissue", 13.5, 16.4), se=["piko"], speech="、、100枚って言ったから、ぼくの勝ちなのだ！")
M("多すぎても正解にはなりません！", "think", se=["tsukkomi"], fx=["shake", "stop"], pop="多すぎ！", speech="多すぎても、正解には、なりません！")
M("ティッシュは、1枚ずつ同じ深さまでのびると破れるの。\n枚数が多いほど、破れるまでに受け止められる勢いが増える。", "normal",
  {"type": "formula", "f": "受け止められる勢い ∝ 枚数", "note": "どの枚数も、同じ深さ（約5cm）まで のびると破れる"}, None, se=["shakin"],
  speech="ティッシュは、1枚ずつ、同じ深さまで、のびると、やぶれるの。枚数が多いほど、やぶれるまでに、受け止められる勢いが、増える。")
M("鉄球の勢いを100とすると、こうなるわ。\n8枚だと少し足りなくて、16枚なら足りたのね。", "normal",
  {"type": "table", "rows": [["1枚", "12", "×"], ["4枚", "48", "×"], ["8枚", "96", "×"], ["16枚", "192", "○"]],
   "hl": 3}, None,
  speech="鉄球の、勢いを100とすると、受け止められる勢いは、こう。8枚だと、少し足りなくて、16枚なら、足りたのね。")
M("じゃあ問題。鉄球を、高いところから落とさずに、\nそっとのせたら、ティッシュは何枚いると思う？", "think",
  {"type": "question", "q": "そっとのせたら\nティッシュ何枚？"}, D("tissue", 12.0, 16.4, 0.5), se=["quiz_q"],
  speech="じゃあ問題。鉄球を、高いところから、落とさずに、そっと、のせたら、ティッシュは、何枚いると思う？")
Z("そっとなら……1枚でいけるのだ！", "hirameki", se=["hirameki"], speech="そっとなら、、1枚で、いけるのだ！")
M("正解！ 263gの重さだけなら、1枚でも破れないの。\nこわいのは重さじゃなくて、落ちてくる勢いなのよ。", "happy",
  {"type": "twobox", "a": ["そっと", "1枚でOK"], "b": ["落とす", "16枚いる"]}, None, se=["correct"], pop="正解！",
  speech="正解！ 263グラムの、重さだけなら、1枚でも、破れないの。こわいのは、重さじゃなくて、落ちてくる、勢いなのよ。")
M("車のエアバッグや、ヘルメットの中のクッションも、\nゆっくり受け止めて、勢いを吸いとる仕組みね。", "normal",
  demo=D("tissue", 9.9, 13.0, 0.5), speech="車のエアバッグや、ヘルメットの中の、クッションも、ゆっくり受け止めて、勢いを、吸いとる仕組みね。")

# ===== まとめ =====
SUM = ["パスタは本数に比例して強くなる（1kgに約22本）", "くっつけて太くすると、もっと強い（太さ2倍で8倍）",
       "ティッシュは枚数ぶん勢いを吸う"]
M("まとめ！ パスタは並べると、本数に比例して強くなる。\nくっつけて太くすると、もっと強い。", "happy", {"type": "summary", "items": SUM, "n": 2}, None,
  se=["switch"], chapter="まとめ", speech="まとめ！ パスタは、並べると、本数に比例して、強くなる。くっつけて、太くすると、もっと強い。")
Z("ティッシュは、重さより、落ちてくる勢いがこわいのだ！", "happy", {"type": "summary", "items": SUM, "n": 3, "cont": True}, None, se=["pa"],
  speech="ティッシュは、重さより、落ちてくる、勢いが、こわいのだ！")
Z("そっとのせる問題は当たったから、ずんだ餅をおごってほしいのだ！", "wink", se=["piko"], speech="そっとのせる問題は、当たったから、ずんだもちを、おごってほしいのだ！")
M("本番の2問は、どっちも外れよね。", "think", se=["tsukkomi"], fx=["shake", "stop"], pop="2問とも外れ！", speech="本番の2問は、どっちも、はずれよね。")
Z("……ずんだ餅、1個だけでいいのだ。", "question", se=["manuke"], speech="、、ずんだもち、1個だけで、いいのだ。")
M("みんなは何本、何枚だと思った？ コメントで教えてね。", "happy", {"type": "question", "q": "何本・何枚だと思った？\nコメント欄で教えて！"}, None, se=["kira"],
  speech="みんなは、何本、何枚だと思った？ コメントで、教えてね。")
Z("チャンネル登録もよろしくなのだ！", "happy", se=["@end:chanchan"])

out = {"title": "数で勝負！何本・何枚クイズ",
       "voices": {"z": {"name": "ずんだもん", "speaker": 3, "speed": 1.3, "pitch": 0.0, "intonation": 1.3},
                  "m": {"name": "四国めたん", "speaker": 2, "speed": 1.27, "pitch": 0.0, "intonation": 1.2}},
       "lines": L}
Path(__file__).with_name("script2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(len(L), "lines", sum(len(l["text"]) for l in L), "chars")
