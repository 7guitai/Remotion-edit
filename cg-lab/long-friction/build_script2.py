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


TITLE = {"type": "title", "title": "車輪はなぜ最強なのか？", "sub": "10円玉と生卵で暴く、摩擦の秘密"}

# ===== オープニング（つかみ） =====
M("ずんだもん、問題よ。本1冊を引っぱるのに、10円玉は何枚いると思う？", "normal",
  {"type": "question", "q": "本1冊（0.9kg）を\n引くのに\n10円玉は何枚？"}, D("coins", 10.4, 23.5), se=["quiz_q"], chapter="オープニング",
  speech="ずんだもん、問題よ。本1冊を、引っぱるのに、10円玉は、何枚いると思う？")
Z("そんなの楽勝なのだ。10枚もあれば十分なのだ！", "wink", demo="keep", se=["piko"])
M("ブッブー。正解は……70枚！", "happy", {"type": "big", "value": "70枚", "note": "約320gで、やっと動く", "at": "end"}, D("coins", 24.6, 27.4),
  se=["wrong", "@end:dodon"], fx=["zoom"], speech="ブッブー。正解は、、70枚！")
Z("な、70枚！？ 本って、そんなに重かったのだ！？", "alert", demo="keep", se=["shock"], fx=["shake", "lines"], pop="70枚！？")
M("でもね、同じ本を車輪の上にのせると……\nたった4枚で動くの。", "normal", {"type": "big", "value": "4枚", "note": "車輪つき", "at": "end"}, D("coins", 34.6, 38.8),
  se=["@end:jean"], fx=["zoom"], speech="でもね、同じ本を、車輪の上にのせると、たった4枚で、動くの。")
Z("ええっ、70枚が4枚に！？ 意味がわからないのだ！", "question", demo="keep", se=["me_ten"], pop="なんで！？")
M("ほかにも、角ばった形は何角形から転がるのか。", "think", speech="ほかにも、かくばった形は、なんかくけいから、転がるのか。", slide= {"type": "question", "q": "何角形から\n転がる？"}, demo=D("polygon", 0.0, 12.0), se=["pa"])
M("ゆで卵と生卵、長く回るのはどっちか。", "think", {"type": "question", "q": "ゆで卵と生卵\n長く回るのは？"}, D("eggspin", 11.4, 19.5), se=["pa"])
M("今日は、摩擦と回転のふしぎを、3DCGの実験で暴いていくわよ。", "happy", TITLE, None, se=["jajan"],
  speech="今日は、摩擦と回転のふしぎを、3DCGの実験で、暴いていくわよ。")
Z("おもしろそうなのだ！ よろしくなのだ！", "happy", se=["kira"])

# ===== 1 摩擦ってなに？ =====
M("まずは摩擦。物がすべるのを、じゃまする力ね。", "normal", {"type": "chapter", "no": 1, "title": "摩擦ってなに？"}, None,
  se=["switch"], chapter="01 摩擦ってなに？", speech="まずは、摩擦。物が、すべるのを、じゃまする力ね。")
Z("ぼくのほっぺみたいにツルツルなら、摩擦ゼロなのだ。", "wink", se=["kira"])
M("残念。机も本も、ほっぺも、うんと拡大すると……でこぼこなの。", "think", {"type": "teeth", "label": "拡大すると、表面はでこぼこ"}, None,
  se=["nyu"], fx=["zoom"], speech="残念。机も本も、ほっぺも、うんと拡大すると、でこぼこなの。")
Z("ぼくのほっぺ、ギザギザだったのだ！？", "alert", se=["shock"], fx=["shake"], pop="ギザギザ！？")
M("そう。ひっかかったり、くっついたりして、動きをじゃまするの。", "happy", {"type": "teeth", "label": "ひっかかる・くっつく → 摩擦", "push": True}, None,
  se=["pa"])
M("止まっている物を動かすときが「静止摩擦」、動いている間が「動摩擦」。", "normal",
  {"type": "twobox", "a": ["静止摩擦", "止まっている物を\n動かすとき"], "b": ["動摩擦", "動いている\nあいだ"]}, None,
  se=["pa"], speech="止まっている物を、動かすときが、静止摩擦。動いている間が、動摩擦。")
M("動き出す瞬間がいちばん大きくて、動き出すと少し小さくなるの。", "normal", {"type": "graph"}, D("coins", 24.0, 27.4),
  speech="動き出す瞬間が、いちばん大きくて、動き出すと、少し、小さくなるの。")
Z("だから最初のひと押しが、いちばん重いのだ！", "hirameki", demo="keep", se=["hirameki"])

# ===== 2 摩擦の大きさ =====
M("摩擦の大きさは、かんたんな式で計算できるのよ。", "normal", {"type": "chapter", "no": 2, "title": "摩擦の大きさを計算する"}, None,
  se=["switch"], chapter="02 摩擦の大きさを計算する")
Z("け、計算……ぼく、算数は苦手なのだ。", "question", se=["manuke"])
M("大丈夫。摩擦力は、摩擦係数ミュー、かける、押しつける力。これだけ。", "happy", speech="大丈夫。摩擦力は、摩擦係数ミューかける、押しつける力。これだけ。", slide=
  {"type": "formula", "f": "摩擦力 ＝ μ × 押しつける力", "note": "μ（ミュー）＝ 摩擦係数"}, demo=None, se=["shakin"], fx=["zoom"])
M("本と机の摩擦係数は、およそ0.35。本は0.9kgだから……", "think", {"type": "formula", "f": "0.35 × 0.9kg ＝ ？", "note": "本と机（μ ≒ 0.35）"}, None,
  speech="本と机の摩擦係数は、およそ0.35。本は、0.9キロだから、")
Z("えーと、0.35かける0.9は……3.15kgなのだ！", "wink", se=["piko"], speech="えーと、0.35かける0.9は、3.15キロなのだ！")
M("桁がずれてる！ 0.32kgよ！", "think", se=["tsukkomi"], fx=["shake", "stop"], slide={"type": "formula", "f": "0.35 × 0.9kg ≒ 0.32kg", "note": "本と机（μ ≒ 0.35）"}, pop="桁ちがい！", speech="けたがずれてる！ 0.32キロよ！")
M("気を取り直して。10円玉1枚は4.5g。320gを割ると……", "normal", {"type": "formula", "f": "320g ÷ 4.5g ＝ ？", "note": "10円玉1枚 ＝ 4.5g"},
  D("coins", 20.0, 27.4), se=["drumroll"], speech="気を取り直して。10円玉1枚は、4.5グラム。320グラムを割ると、")
M("約70枚！ 計算どおりね！", slide={"type": "formula", "f": "320g ÷ 4.5g ≒ 70枚", "note": "これが「70枚」の正体"}, emo="happy", demo="keep", se=["rollend"], fx=["zoom", "lines"], pop="約70枚！")
M("おもしろいのは、面積が関係ないこと。\n本を立てても寝かせても、\n摩擦はほぼ同じなの。", "normal", {"type": "area"}, None,
  speech="おもしろいのは、面積が、関係ないこと。本を立てても、寝かせても、摩擦は、ほぼ同じなの。")
Z("え、広いほうがこすれて重そうなのだ……", "question", se=["me_ten"])
M("広いと1か所あたりの力が弱くなるの。合計すると、同じになるのよ。", "happy", se=["kira"],
  speech="広いと、1か所あたりの力が、弱くなるの。合計すると、同じになるのよ。")
M("ちなみに摩擦係数は、組み合わせでこんなに変わるわ。", "normal",
  {"type": "table", "rows": [["ゴムとアスファルト", 0.8], ["木と木", 0.4], ["本と机", 0.35], ["鉄と鉄（油あり）", 0.1], ["スケートと氷", 0.01]]}, None,
  se=["pa"])
Z("氷は0.01！ そりゃツルっとすべるのだ。", "wink", se=["tsuru"], pop="ツルッ")

# ===== 3 転がると、なぜ楽？ =====
Z("じゃあ、車輪だと4枚で動いたのはなんでなのだ？", "question", {"type": "chapter", "no": 3, "title": "転がると、なぜ楽？"},
  D("coins", 30.8, 39.0), se=["switch"], chapter="03 転がると、なぜ楽？")
M("車輪が転がるとき、地面に触れている点は、その瞬間だけ止まっているの。", "normal", {"type": "wheel"}, None,
  speech="車輪が転がるとき、地面に触れている点は、その瞬間だけ、止まっているの。")
Z("止まってる！？ 回ってるのに！？", "alert", se=["odoroku"], fx=["shake"], pop="止まってる！？")
M("そう。こすれないから、すべり摩擦はほとんど働かないのよ。", "happy", demo=D("coins", 36.0, 39.5), se=["kira"])
M("残るのは「転がり抵抗」。\n車輪や床が、ほんの少しへこむことで\n生まれる小さな抵抗ね。", "normal", {"type": "wheel", "dent": True}, None,
  speech="残るのは、転がり抵抗。車輪や床が、ほんの少し、へこむことで生まれる、小さな抵抗ね。")
M("今回の台車だと、重さのわずか2%。すべるときの35%と比べたら……", "normal",
  {"type": "bars", "rows": [["すべる（本と机）", 35], ["転がる（台車）", 2]], "unit": "%"}, None,
  speech="今回の台車だと、重さの、わずか2パーセント。すべるときの、35パーセントと比べたら、")
Z("17分の1以下なのだ！ 車輪すごいのだ！", "happy", se=["dodon"], fx=["zoom"], pop="1/17以下！", speech="じゅうななぶんのいち以下なのだ！ 車輪すごいのだ！")
M("鉄道の車輪とレールなら0.2%。だから、30トンの電車も人の力で動かせるのよ。", "normal",
  {"type": "bars", "rows": [["すべる（本と机）", 35], ["転がる（台車）", 2], ["鉄道の車輪とレール", 0.2]], "unit": "%", "hl": 2, "cont": True}, None,
  speech="鉄道の車輪とレールなら、0.2パーセント。だから、30トンの電車も、人の力で、動かせるのよ。")
Z("ぼくでも電車を押せるのだ！？ ……ちょっと押してくるのだ。", "wink", se=["@end:manuke2"])
M("線路に入っちゃダメ！", "think", se=["tsukkomi"], fx=["shake", "stop"], pop="ダメ！")

# ===== 4 何角形から転がる？ =====
Z("車輪って、なんで丸いのだ？ 四角じゃダメなのだ？", "question", speech="車輪って、なんで丸いのだ？ しかくじゃダメなのだ？", slide={"type": "chapter", "no": 4, "title": "何角形から転がる？"}, demo=None,
  se=["switch"], chapter="04 何角形から転がる？")
M("じゃあ実験。傾き12度の坂に、\n真ちゅうの正多角形を、3角形から\n順に置いてみるわ。", "normal",
  {"type": "question", "q": "傾き12°の坂\n何角形から転がる？"}, D("polygon", 0.0, 5.2), se=["quiz_q"],
  speech="じゃあ、実験。傾き12度の坂に、真ちゅうの、せいたかくけいを、さんかくけいから、順に置いてみるわ。")
Z("3角形、4角形、6角形、8角形、12角形……びくともしないのだ。", "question", {"type": "polys", "upto": 12, "step": 1.2}, D("polygon", 1.5, 9.2),
  se=["pokupoku"], speech="さんかくけい、しかくけい、ろっかくけい、はっかくけい、じゅうにかくけい、、びくともしないのだ。")
M("そして16角形で……", "think", demo=D("polygon", 9.0, 12.3, 0.6), se=["drumroll"], speech="そして、じゅうろっかくけいで、")
Z("転がったのだー！！", "alert", slide={"type": "polys", "upto": 16, "cont": True}, demo="keep", se=["rollend", "@end:kirakira"], fx=["zoom", "lines"], pop="転がった！！")
M("転がり出すには、重心が、下の角の真上を越えないといけないの。", "normal", {"type": "tip"}, None,
  speech="転がり出すには、重心が、下のかどの、真上を、越えないといけないの。")
M("条件は、坂の角度が\n「180度÷辺の数」より大きいこと。", "normal",
  {"type": "formula", "f": "坂の角度 ＞ 180° ÷ 辺の数", "note": "これを超えると、ひとりでに転がる"}, None, se=["shakin"], fx=["zoom"],
  speech="条件は、坂の角度が、180度わる、へんの数より、大きいこと。")
Z("12角形なら15度、16角形なら11.25度……\nあっ、12度の坂で転がるのは\n16角形からなのだ！", "hirameki", speech="じゅうにかくけいなら15度、じゅうろっかくけいなら11.25度。あっ、12度の坂で転がるのは、じゅうろっかくけいからなのだ！", slide=
  {"type": "table", "rows": [["3角形", "60°"], ["6角形", "30°"], ["12角形", "15°"], ["16角形", "11.25°"], ["36角形", "5°"]], "hl": 3,
   "head": ["形", "転がり出す坂"]}, demo=None, se=["hirameki"])
M("大正解。辺が増えるほど円に近づいて、\nゆるい坂でも転がるの。\n円は、どんな坂でも転がる形なのよ。", "happy",
  {"type": "polys", "upto": 0}, D("polygon", 14.2, 18.2), se=["correct"],
  speech="大正解。へんが増えるほど、円に近づいて、ゆるい坂でも転がるの。円は、どんな坂でも、転がる形なのよ。")
Z("じゃあ100角形のタイヤを作れば、最強なのだ！", "wink", se=["piko"], speech="じゃあ、ひゃっかくけいのタイヤを作れば、最強なのだ！")
M("それ、ほぼ丸よ！", "think", se=["tsukkomi"], fx=["shake", "stop"], pop="ほぼ丸！")

# ===== 5 ゆで卵と生卵 =====
M("最後は回転。見た目がそっくりな、ゆで卵と生卵を、同時に回すわよ。", "normal", {"type": "chapter", "no": 5, "title": "ゆで卵と生卵"},
  D("eggspin", 10.0, 13.5), se=["switch"], chapter="05 ゆで卵と生卵",
  speech="最後は、回転。見た目がそっくりな、ゆで卵と生卵を、同時に、回すわよ。")
Z("どっちも卵なのだ。同じに決まってるのだ。", "wink", demo="keep", se=["piko"])
M("それが……", "think", demo=D("eggspin", 15.8, 20.6), se=["drumroll"])
Z("生卵だけ、すぐ止まったのだ！ ゆで卵は立ち上がったのだ！？", "alert", slide={"type": "big", "value": "ゆで卵の勝ち", "note": "生卵はすぐ止まる"}, demo="keep", se=["rollend"], fx=["zoom", "lines"],
  pop="立った！？", fxat=2.0)
M("回っている物は、回り続けようとするの。これを「回転の慣性」というわ。", "normal",
  {"type": "formula", "f": "回っている物は、回り続けようとする", "note": "回転の慣性"}, None, se=["shakin"],
  speech="回っている物は、回り続けようとするの。これを、回転の慣性というわ。")
M("ゆで卵は、殻も中身も固まっていて、全体がいっしょに回るの。", "normal", {"type": "egg", "raw": False}, None)
M("でも生卵は中身が液体。殻のほうだけ回って、中身がついてこないのよ。", "normal", {"type": "egg", "raw": True}, None,
  speech="でも、生卵は、中身が液体。からのほうだけ回って、中身が、ついてこないのよ。")
Z("わかったのだ！ 中身がこすれて、ブレーキになってるのだ！", "hirameki", {"type": "egg", "raw": True, "brake": True}, None, se=["hirameki"], fx=["zoom"],
  pop="中身がブレーキ！")
M("さらに。回っている生卵を一瞬止めて、離すと……", "think", {"type": "question", "q": "一瞬止めて\n離すと？"}, D("eggspin", 31.0, 35.8, 0.6),
  se=["quiz_q"], pop="一瞬ストップ！", speech="さらに。回っている生卵を、一瞬止めて、離すと、")
Z("ひとりでに動き出したのだ！？ おばけなのだ！？", "alert", demo=D("eggspin", 33.2, 38.0), se=["shock"], fx=["shake", "lines"],
  pop="おばけ！？")
M("おばけじゃないわ。", "think", se=["tsukkomi"], fx=["stop"])
M("中の液体が、まだ回っていたのよ。割らずに見分けたいとき、試してみてね。", "happy",
  {"type": "egg", "raw": True, "inner": True}, "keep", se=["@end:chanchan"],
  speech="中の液体が、まだ回っていたのよ。割らずに見分けたいとき、試してみてね。")

# ===== まとめ =====
SUM = ["摩擦力 ＝ μ × 押しつける力（面積は関係ない）", "転がれば、こすれないので抵抗はとても小さい", "正多角形は、坂が 180°÷辺の数 を超えると転がる",
       "生卵は、中身がブレーキになって早く止まる"]
M("まとめ！ 摩擦は、ミューかける押しつける力。転がれば、ほとんどこすれない。", "happy", {"type": "summary", "items": SUM, "n": 2}, None,
  se=["switch"], chapter="まとめ", speech="まとめ！ 摩擦は、ミューかける、押しつける力。転がれば、ほとんど、こすれない。")
Z("多角形は坂しだい、生卵は中身がブレーキ、なのだ！", "happy", {"type": "summary", "items": SUM, "n": 4, "cont": True}, None, se=["pa"], speech="たかくけいは坂しだい、生卵は中身がブレーキ、なのだ！")
Z("身の回りで「これ実は転がってる！」ってもの、コメントで教えてほしいのだ！", "wink", {"type": "question", "q": "身の回りの\n「実は転がってる」もの\nコメント欄で教えて！"}, None, se=["kira"])
M("ご視聴ありがとう。チャンネル登録もよろしくね。", "happy", se=["@end:chanchan"])

out = {"title": "すべる・転がる・回るの物理（コミカル版）",
       "voices": {"z": {"name": "ずんだもん", "speaker": 3, "speed": 1.2, "pitch": 0.0, "intonation": 1.3},
                  "m": {"name": "四国めたん", "speaker": 2, "speed": 1.18, "pitch": 0.0, "intonation": 1.2}},
       "lines": L}
Path(__file__).with_name("script2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(len(L), "lines", sum(len(l["text"]) for l in L), "chars")
