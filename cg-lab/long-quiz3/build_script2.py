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


TITLE = {"type": "title", "title": "その予想、たぶん外れます", "sub": "3DCGで確かめる 物理クイズ3連発"}

# ===== オープニング =====
M("ずんだもん、クイズよ。卵4個の上に板をのせて、本を積んでいくの。何冊まで耐えると思う？", "normal",
  {"type": "question", "q": "卵4個の上に\n本は何冊\nのせられる？"}, D("eggs", 0.0, 11.6), se=["quiz_q"], chapter="オープニング",
  speech="ずんだもん、クイズよ。卵4個の上に、板をのせて、本を積んでいくの。何冊まで、耐えると思う？")
Z("卵なんてすぐ割れるのだ。1冊でパリーンなのだ！", "wink", demo="keep", se=["piko"])
M("ブッブー。1冊どころか、10冊のせても、まだ割れないの。", "happy", {"type": "big", "value": "？冊", "note": "10冊（9kg）でも、まだ割れない"}, D("eggs", 13.0, 17.2),
  se=["@end:dodon"], fx=["zoom"], speech="ブッブー。1冊どころか、10冊のせても、まだ、割れないの。")
Z("10冊でも！？ じゃあ何冊までいくのだ！？", "alert", demo=D("eggs", 17.2, 19.6, 0.5), se=["shock"], fx=["shake", "lines"], pop="10冊でも！？",
  speech="10冊でも！？ じゃあ、何冊まで、いくのだ！？")
M("ほかにも、板を傾けていって、最後まですべらないのはどれか。", "think", {"type": "question", "q": "最後まで\nすべらないのは？"}, D("tilt", 0.0, 6.5), se=["pa"],
  speech="ほかにも、板を傾けていって、最後まで、すべらないのはどれか。")
M("ボールを何段重ねて落とせば、天井まで届くか。", "think", {"type": "question", "q": "何段重ねたら\n天井に届く？"}, D("ballstack", 7.0, 12.4), se=["pa"])
M("今日は、直感が裏切られる物理を、3DCGの実験で確かめていくわよ。", "happy", TITLE, None, se=["jajan"],
  speech="今日は、直感が、裏切られる物理を、3DCGの実験で、確かめていくわよ。")
Z("全問正解して、めたんをギャフンと言わせるのだ！", "happy", se=["kira"], speech="ぜんもん正解して、めたんを、ギャフンと言わせるのだ！")

# ===== 1 卵 =====
M("まずは卵。卵パックに卵を4個立てて、板をのせたわ。", "normal", {"type": "chapter", "no": 1, "title": "卵4個に、本は何冊？"},
  D("eggs", 4.9, 9.9), se=["switch"], chapter="01 卵4個に、本は何冊？", speech="まずは、卵。卵パックに、卵を4個立てて、板をのせたわ。")
M("本は1冊0.9kg。1冊ずつ積んでいくわよ。", "normal", {"type": "formula", "f": "本1冊 ＝ 0.9kg", "note": "1冊ずつ、そっと積む"}, D("eggs", 10.0, 14.3),
  speech="本は、1冊、0.9キロ。1冊ずつ、積んでいくわよ。")
Z("5冊……10冊……まだ割れないのだ。", "question", {"type": "big", "value": "10冊", "note": "9kg"}, D("eggs", 13.6, 17.2), se=["pokupoku"],
  speech="5冊、、10冊、、まだ、割れないのだ。")
Z("15冊、18冊……！ ぼくより重いんじゃないのだ！？", "alert", {"type": "big", "value": "18冊", "note": "16.2kg"}, D("eggs", 21.5, 26.5), se=["odoroku"], fx=["shake"],
  pop="まだ耐える！", speech="15冊、18冊、、！ ぼくより、重いんじゃないのだ！？")
M("そして19冊目で……", "think", demo=D("eggs", 27.6, 30.2, 0.5), se=["drumroll"], speech="そして、19冊目で、")
Z("割れたのだー！！", "alert", slide={"type": "big", "value": "19冊目で", "note": "17.1kg で、ついに割れた"}, demo=D("eggs", 29.9, 32.2), se=["impact", "@end:kirakira"],
  fx=["zoom", "lines"], pop="パリーン！！")
M("1個あたり、およそ4kg。卵の殻は、たった0.3mmしかないのにね。", "normal",
  {"type": "formula", "f": "16.2kg ÷ 4個 ≒ 約4kg", "note": "殻の厚さは わずか0.3mm"}, D("eggs", 32.2, 38.0), se=["shakin"],
  speech="1個あたり、およそ4キロ。卵のからは、たった0.3ミリしか、ないのにね。")
Z("0.3ミリ……ぼくのやる気より、薄いのだ。", "wink", se=["piko"], speech="0.3ミリ、、ぼくのやる気より、薄いのだ。")
M("自覚あるのね！", "think", se=["tsukkomi"], fx=["shake", "stop"], pop="自覚あり！")
M("強さのひみつは、形。卵のとがった端は、アーチと同じ形なの。", "normal",
  {"type": "twobox", "a": ["アーチ形", "上からの力を\n殻全体に分ける"], "b": ["平らな板", "1か所に\n力が集まる"]}, None,
  speech="強さのひみつは、形。卵の、とがった端は、アーチと同じ形なの。")
M("上から押されると、力が殻全体に分かれるの。\n殻は、押される力にとても強いのよ。", "normal", slide={"type": "formula", "f": "上からの力 → 殻全体に分かれる", "note": "殻は「押される力」にとても強い"}, demo=D("eggs", 38.0, 45.0),
  speech="上から押されると、力が、から全体に、分かれるの。からは、押される力に、とても強いのよ。")
Z("じゃあ、卵は無敵なのだ！ ハンマーで叩いても平気なのだ！", "wink", se=["piko"])
M("一点を強く叩かれると弱いの。机の角でコンと割れるでしょ。", "think", se=["tsukkomi"], fx=["shake", "stop"], pop="割れます！",
  speech="一点を、強く叩かれると、弱いの。机のかどで、コンと割れるでしょ。")
M("それに、内側からは弱い。\nだからヒナは、中から殻を割って出てこられるの。", "happy",
  {"type": "twobox", "a": ["外から押す", "とても強い"], "b": ["内から押す", "わりと弱い\n→ ヒナが出られる"]}, None, se=["kira"],
  speech="それに、内側からは弱い。だから、ヒナは、なかから、からを割って、出てこられるのよ。")
Z("外には強くて、中のヒナにはやさしい……\n卵、よくできてるのだ。", "hirameki", se=["hirameki"],
  speech="外には強くて、中のヒナには、やさしい、、卵、よくできてるのだ。")

# ===== 2 板を傾ける =====
M("次は摩擦。板の上に、氷、スマホ、積み木、消しゴムをのせて、少しずつ傾けるわ。", "normal",
  {"type": "chapter", "no": 2, "title": "最後まですべらないのは？"}, {"src": "tilt", "from": 0.0, "to": 0.85, "rate": 0.06, "quiet": True}, se=["switch"], chapter="02 最後まですべらないのは？",
  speech="次は、摩擦。板の上に、氷、スマホ、積み木、消しゴムをのせて、少しずつ、傾けるわ。")
M("最後まで残るのは、どれだと思う？", "think", {"type": "question", "q": "氷・スマホ・積み木・消しゴム\n最後まで残るのは？"}, "keep", se=["quiz_q"])
Z("いちばん重いスマホなのだ！ ぼくの新品スマホで勝負なのだ！", "wink", demo="keep", se=["piko"])
M("さあ、どうかしら。まずは……", "think", demo=D("tilt", 0.0, 2.2), se=["drumroll"], speech="さあ、どうかしら。まずは、")
Z("氷がもうすべったのだ！ まだ3度なのだ！", "alert", {"type": "big", "value": "氷 3°", "note": "ほとんど平らでも、すべる", "at": 0.5}, D("tilt", 0.6, 4.6), se=["tsuru"], fx=["zoom"], pop="ツルッ", fxat=0.5,
  speech="氷が、もう、すべったのだ！ まだ、3度なのだ！")
M("続いて、16度で……", "think", demo=D("tilt", 3.2, 6.2), se=["drumroll"], speech="つづいて、16度で、")
Z("ぼくのスマホがー！！", "alert", {"type": "big", "value": "スマホ 16°", "note": "ガラスはすべりやすい", "at": 0.5}, D("tilt", 4.8, 6.4), se=["shock"], fx=["shake", "lines"], pop="スマホー！", fxat=0.5,
  speech="ぼくのスマホがー！！")
M("自分でのせたんでしょ！", "think", demo=D("tilt", 6.0, 9.0), se=["tsukkomi"], fx=["shake", "stop"], pop="自業自得！")
M("24度で積み木。残るは消しゴムだけ。", "normal", {"type": "big", "value": "積み木 24°", "note": "木と木"}, D("tilt", 9.0, 11.0),
  speech="24度で、積み木。残るは、消しゴムだけ。")
M("消しゴムは、30度を超えてもまだ耐える。そして……", "think", {"type": "big", "value": "消しゴム …", "note": "30°を超えても、まだ耐える"}, D("tilt", 12.4, 17.5), se=["drumroll"],
  speech="消しゴムは、30度を超えても、まだ耐える。そして、")
Z("37度で、ついに落ちたのだ！", "alert", {"type": "big", "value": "消しゴム 37°", "note": "最後まで残った", "at": 0.8}, D("tilt", 17.5, 21.0), se=["rollend", "@end:correct"],
  fx=["zoom", "lines"], pop="37°！", fxat=0.8, speech="37度で、ついに、落ちたのだ！")
M("すべり出す角度は、「静止摩擦係数」で決まるの。", "normal",
  {"type": "formula", "f": "tan（すべり出す角度）＝ μ", "note": "μ（ミュー）＝ 静止摩擦係数"}, None, se=["shakin"], fx=["zoom"],
  speech="すべり出す角度は、静止摩擦係数で、決まるの。")
M("角度のタンジェントが、ちょうどミューになる。表にすると、こうね。", "normal",
  {"type": "table", "rows": [["氷", "3°", "μ 0.05"], ["スマホ（ガラス）", "16°", "μ 0.29"], ["積み木（木）", "24°", "μ 0.45"], ["消しゴム（ゴム）", "37°", "μ 0.75"]],
   "hl": 3}, None, se=["pa"],
  speech="角度の、タンジェントが、ちょうど、ミューになる。表にすると、こうね。")
Z("でも、重いほうが、すべりにくいはずなのだ。", "question", se=["me_ten"], speech="でも、重いほうが、すべりにくいはずなのだ。")
M("それが、重さは関係ないの。重くなると\nすべらせる力も摩擦も、同じ割合で増えるのよ。", "normal",
  {"type": "twobox", "a": ["すべらせる力", "重さ × sinθ"], "b": ["最大摩擦力", "重さ × cosθ × μ"]}, None,
  speech="それが、重さは、関係ないの。重くなると、すべらせる力も、摩擦の力も、同じ割合で、増えるのよ。")
Z("じゃあ、スマホを消しゴムでくるめば、最強なのだ！", "wink", se=["piko"])
M("それ、ケースのことね！ ゴムのケースは、本当にすべりにくいわよ。", "happy", se=["tsukkomi"], fx=["shake", "stop"], pop="それケース！",
  speech="それ、ケースのことね！ ゴムのケースは、本当に、すべりにくいわよ。")

# ===== 3 ボールを重ねる =====
M("最後はボール。バスケットボールの上に\nテニスボールなどを重ねて、20cmから落とすわ。", "normal",
  {"type": "chapter", "no": 3, "title": "何段重ねたら天井に届く？"}, {"src": "ballstack", "from": 0.0, "to": 0.12, "rate": 0.02, "quiet": True}, se=["switch"], chapter="03 何段重ねたら天井に届く？",
  speech="最後は、ボール。バスケットボールの上に、テニスボールなどを重ねて、20センチから、落とすわ。")
M("天井は3m。何段重ねたら、天井まで届くと思う？", "think", {"type": "question", "q": "何段重ねたら\n天井（3m）に届く？"}, "keep", se=["quiz_q"],
  speech="天井は、3メートル。何段重ねたら、天井まで、届くと思う？")
Z("20cmから3mなんて、100段は必要なのだ！", "wink", demo="keep", se=["piko"], speech="20センチから、3メートルなんて、100段は、必要なのだ！")
M("1段だと、20cmから落として14cmまで戻るだけ。", "normal", {"type": "big", "value": "1段 14cm", "note": "落とした20cmより低い"}, D("ballstack", 0.0, 3.2),
  speech="1段だと、20センチから落として、14センチまで、戻るだけ。")
M("でも、テニスボールを1つのせると……", "think", demo=D("ballstack", 3.0, 5.0), se=["drumroll"], speech="でも、テニスボールを、1つのせると、")
Z("1mまで跳んだのだ！？", "alert", {"type": "big", "value": "2段 1.0m", "note": "テニスボールが1mまで", "at": 0.6}, D("ballstack", 3.4, 6.4), se=["odoroku"],
  fx=["shake"], pop="1m！？", fxat=0.6, speech="1メートルまで、跳んだのだ！？")
M("スーパーボールものせて、3段だと……", "think", demo=D("ballstack", 7.0, 9.2, 0.7), se=["drumroll"], speech="スーパーボールものせて、3段だと、")
Z("2.5m！ 天井まで、あと50cmなのだ！", "alert", {"type": "big", "value": "3段 2.5m", "note": "天井（3m）まで、あと50cm", "at": 0.85},
  D("ballstack", 7.4, 11.0), se=["shock"], fx=["shake", "lines"], pop="あと50cm！", fxat=0.85, speech="2.5メートル！ 天井まで、あと、50センチなのだ！")
M("じゃあ、ピンポン玉をのせて4段にすると……", "think", demo=D("ballstack", 10.8, 12.55, 0.7), se=["drumroll"], speech="じゃあ、ピンポン玉をのせて、4段にすると、")
Z("ゴンッ！ 天井に当たったのだー！！", "alert", {"type": "big", "value": "4段で天井", "note": "20cmから落としただけ", "at": 1.0}, D("ballstack", 12.55, 15.6),
  se=["@end:correct"], fx=["zoom", "lines"], pop="天井！！", fxat=1.0, speech="ゴン！ 天井に、当たったのだー！！")
M("計算だと、天井がなければ5mを超える勢いだったわ。", "normal", {"type": "big", "value": "5m 超え", "note": "天井がなかったら"}, D("ballstack", 15.8, 19.5),
  speech="計算だと、天井がなければ、5メートルを超える、勢いだったわ。")
Z("なんでなのだ！？ ボールが増えただけなのだ！", "question", se=["me_ten"], speech="なんでなのだ！？ ボールが、増えただけなのだ！")
M("ポイントは、重いボールから軽いボールへの、勢いのバトンタッチ。", "normal",
  {"type": "formula", "f": "重いボール → 軽いボール", "note": "床ではね返った勢いを、上へ上へと手渡す"}, None, se=["shakin"], fx=["zoom"],
  speech="ポイントは、重いボールから、軽いボールへの、勢いの、バトンタッチ。")
M("床ではね返った重いバスケットボールが\n落ちてくる軽いテニスボールと正面衝突して、はじき返すの。", "normal", demo=D("ballstack", 3.3, 4.8, 0.3),
  speech="床で、はね返った、重いバスケットボールが、落ちてくる、軽いテニスボールと、正面衝突して、はじき返すの。")
M("下がずっと重いと、軽いボールは理想的には\n3倍の速さで飛び出す。高さは速さの2乗で、9倍よ。", "normal",
  {"type": "formula", "f": "速さ 3倍 → 高さ 9倍", "note": "下のボールがずっと重いとき（理想）"}, None, se=["pa"],
  speech="下がずっと重いと、軽いボールは、理想的には、3倍の速さで、飛び出す。高さは、速さの2乗で、9倍よ。")
Z("それを段ごとにくり返すから、どんどん速くなるのだ！", "hirameki", se=["hirameki"], speech="それを、段ごとに、くり返すから、どんどん、速くなるのだ！")
M("そのかわり、勢いを渡したバスケットボールは\n1段のときより低くしか跳ねないのよ。", "happy", demo=D("ballstack", 3.3, 6.5, 0.6),
  speech="そのかわり、勢いを渡した、バスケットボールは、1段のときより、低くしか、跳ねないのよ。")
Z("よーし、10段重ねて、宇宙までとばすのだ！", "wink", se=["piko"], speech="よーし、10段重ねて、宇宙まで、とばすのだ！")
M("10段目、米つぶサイズになるわよ！", "think", se=["tsukkomi"], fx=["shake", "stop"], pop="米つぶ！",
  speech="10段目、こめつぶサイズに、なるわよ！")
M("それに危ないから、試すなら外で、2段からね。", "normal", speech="それに、危ないから、試すなら、外で、2段からね。")

# ===== まとめ =====
SUM = ["卵はアーチ形で力を分ける（4個で本18冊）", "すべり出す角度は μ で決まる（重さは無関係）",
       "重い→軽いへ勢いを渡すと、高く跳ぶ"]
M("まとめ！ 卵はアーチ形で力を分ける。\nすべり出す角度は、重さじゃなくてμで決まる。", "happy", {"type": "summary", "items": SUM, "n": 2}, None,
  se=["switch"], chapter="まとめ", speech="まとめ！ 卵は、アーチ形で、力を分ける。すべり出す角度は、重さじゃなくて、ミューで決まる。")
Z("重いボールから軽いボールへ、勢いのバトンタッチなのだ！", "happy", {"type": "summary", "items": SUM, "n": 3, "cont": True}, None, se=["pa"])
M("ずんだもん、何問正解した？", "normal", se=["piko"])
Z("……0問なのだ。", "question", se=["manuke"], pop="0問…")
M("ギャフンと言ったのは、あなたのほうね。", "happy", se=["tsukkomi"], fx=["shake", "stop"], pop="ギャフン！")
M("でしょうね。みんなは何問当たったか、コメントで教えてね。", "happy", {"type": "question", "q": "何問当たった？\nコメント欄で教えて！"}, None, se=["kira"],
  speech="でしょうね。みんなは、何問当たったか、コメントで、教えてね。")
Z("チャンネル登録もよろしくなのだ！", "happy", se=["@end:chanchan"])

out = {"title": "物理クイズ3連発（コミカル版）",
       "voices": {"z": {"name": "ずんだもん", "speaker": 3, "speed": 1.3, "pitch": 0.0, "intonation": 1.3},
                  "m": {"name": "四国めたん", "speaker": 2, "speed": 1.27, "pitch": 0.0, "intonation": 1.2}},
       "lines": L}
Path(__file__).with_name("script2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(len(L), "lines", sum(len(l["text"]) for l in L), "chars")
