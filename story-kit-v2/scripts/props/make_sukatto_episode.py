import json
# 人物の置き方（顔が字幕の下 y≈650〜800 に来る大きさ）
def P(src, x=540, y=380, w=1150, **k): return dict(src=src, x=x, y=y, w=w, **k)
SEN = dict(speaker=11, speed=1.25); SEN_JOY = dict(speaker=39, speed=1.25); SEN_SAD = dict(speaker=41, speed=1.2)
BU = dict(speaker=16, speed=1.2); BU_ANG = dict(speaker=18, speed=1.2)
def se(f, v=0.6, at=0): return {"file": f, "volume": v, "at": at}
S = []
def cut(cap, text, speech, **k):
    d = {"type": "story", "cap": cap, "text": text, "speech": speech, "seconds": 1.3}; d.update(k); S.append(d)

cut("red", "私の企画書を\n先輩が盗んだ", "私の企画書を、先輩が盗んだ。", bg="bg_office.jpg", fx="shuchu", fxColor="#2f62c9",
    layers=[P("senpai_laugh.png"), P("kikakusho.png", x=800, y=1080, w=420, rot=-14, enter="drop", anim="float", outline=True)],
    marks=[{"type": "exclaim", "x": 190, "y": 640, "size": 190, "at": 0.15}], se=se("text-impact3.mp3", 0.7))
cut("red", "先輩は\n手柄泥棒の常習犯", "先輩は、手柄泥棒の、常習犯。", bg="bg_office.jpg",
    layers=[P("senpai_smile.png", x=300, y=640, w=760, enter="slideL", anim="sway"), P("kouhai_angry.png", x=800, y=720, w=720, at=0.2, enter="slideR", anim="shake")],
    marks=[{"type": "anger", "x": 960, "y": 760, "size": 120, "at": 0.4}], se=se("papa1.mp3"))
cut("blue", "お前の資料\n使っといたからw", "お前の資料、使っといたから。", bg="bg_office.jpg", fx="sparkle",
    layers=[P("senpai_laugh.png", y=420, w=1100, flip=True, anim="hop")],
    marks=[{"type": "sparkle", "x": 200, "y": 760, "size": 110}], se=se("stupid3.mp3"), **SEN_JOY)
cut("orange", "それ\n私の企画です！", "それ、私の企画です！", bg="bg_office.jpg", fx="burstRed", camera="shake",
    layers=[P("kouhai_angry.png", y=400, anim="shake")],
    marks=[{"type": "anger", "x": 860, "y": 640, "size": 150}], se=se("tsukkomi-1.mp3", 0.7))
cut("blue", "証拠\nあんの？", "証拠、あんの？", bg="bg_office.jpg", fx="shuchu", fxColor="#2f62c9",
    layers=[P("senpai_smile.png", y=250, w=1400, enter="fade", anim="none")],
    marks=[{"type": "question", "x": 900, "y": 620, "size": 170, "at": 0.2}], se=se("surprise1.mp3"), **SEN)
cut("red", "悔しいけど\n言い返せなかった", "悔しいけど、言い返せなかった。", bg="bg_office.jpg", fx="gloom",
    layers=[P("kouhai_cry.png", y=430, w=1100, enter="rise", anim="breathe")],
    marks=[{"type": "gloomLines", "x": 200, "y": 700, "size": 140}], se=se("shock2.mp3", 0.4))
cut("red", "そして\n企画会議の日", "そして、企画会議の日。", bg="bg_kaigi.jpg",
    layers=[P("kikakusho.png", x=540, y=760, w=700, rot=-5, enter="drop", anim="float")], se=se("papa1.mp3"))
cut("red", "先輩が私の企画を\nドヤ顔で発表", "先輩が、私の企画を、ドヤ顔で発表。", bg="bg_kaigi.jpg", fx="burstYellow",
    layers=[P("senpai_laugh.png", y=420, w=1100, anim="bob")],
    marks=[{"type": "sparkle", "x": 170, "y": 720, "size": 120}, {"type": "sparkle", "x": 920, "y": 900, "size": 90, "at": 0.2}], se=se("kira2.mp3"))
cut("blue", "徹夜で\n考えました！", "徹夜で、考えました！", bg="bg_kaigi.jpg", fx="shuchu", fxColor="#fff6c0",
    layers=[P("senpai_laugh.png", y=300, w=1300, flip=True, anim="hop", enter="fade")], **SEN_JOY)
cut("red", "部長は\nじっと聞いている", "部長は、じっと聞いている。", bg="bg_kaigi.jpg",
    layers=[P("bucho_shikaru.png", x=540, y=470, w=760, enter="slideR", anim="breathe")])
cut("red", "私は静かに\n手を挙げた", "私は静かに、手を挙げた。", bg="bg_kaigi.jpg", fx="shuchu", fxColor="#2f62c9",
    layers=[P("kouhai_smile.png", y=420, w=1100, enter="rise", anim="breathe")],
    marks=[{"type": "sparkle", "x": 880, "y": 700, "size": 120, "at": 0.2}], se=se("kira2.mp3"))
cut("orange", "3ページ目の\nグラフの元データは？", "さんページ目の、グラフの、元のデータは、どこですか？", bg="bg_kaigi.jpg",
    layers=[P("kouhai_smile.png", x=380, y=560, w=900, anim="nod"), P("kikakusho.png", x=840, y=980, w=440, rot=10, at=0.2, enter="pop", anim="float")])
cut("blue", "え…\nそれは…", "え、それは…", bg="bg_kaigi.jpg", fx="gloom",
    layers=[P("senpai_smile.png", y=360, w=1200, anim="shake")],
    marks=[{"type": "sweat", "x": 930, "y": 640, "size": 130}, {"type": "sweat", "x": 150, "y": 700, "size": 90, "at": 0.2}], se=se("surprise1.mp3"), **SEN_SAD)
cut("red", "答えられる\nはずがない", "答えられる、はずがない。", bg="bg_kaigi.jpg",
    layers=[P("senpai_cry.png", x=540, y=520, w=980, anim="shake")],
    marks=[{"type": "gloomLines", "x": 860, "y": 640, "size": 130}, {"type": "shock", "x": 210, "y": 700, "size": 120}], se=se("shock1.mp3", 0.5))
cut("red", "私が全部\n説明すると", "私が全部、説明すると。", bg="bg_kaigi.jpg", fx="burstYellow",
    layers=[P("kouhai_laugh.png", y=420, w=1100, anim="bob")],
    marks=[{"type": "sparkle", "x": 180, "y": 700, "size": 130}], se=se("correct2.mp3", 0.45))
cut("green", "あなたが\n作ったのね？", "あなたが、作ったのね？", bg="bg_kaigi.jpg", fx="shuchu", fxColor="#2f62c9",
    layers=[P("bucho_shikaru.png", x=540, y=380, w=900, enter="fade", anim="none")], **BU)
cut("red", "部長がファイルの\n作成者を確認", "部長が、ファイルの作成者を確認。", bg="bg_office.jpg", bgBlur=True,
    layers=[P("pc_property.png", x=540, y=700, w=960, enter="pop", anim="none", outline=False)], se=se("papa1.mp3"))
cut("red", "作成者の欄には\n私の名前", "作成者の欄には、私の名前。", bg="bg_office.jpg", bgBlur=True, fx="shuchu", fxColor="#fff2a8",
    layers=[P("pc_property.png", x=600, y=560, w=1250, enter="fade", anim="none", outline=False), P("pc_circle.png", x=600, y=560, w=1250, at=0.3, enter="pop", anim="none", outline=False)],
    se=[se("text-impact3.mp3", 0.7, 0.3)])
cut("green", "徹夜で\n何を考えたの？", "徹夜で、何を考えたの？", bg="bg_kaigi.jpg", fx="burstRed",
    layers=[P("bucho_okoru.png", x=560, y=330, w=1050, anim="shake")],
    marks=[{"type": "anger", "x": 880, "y": 560, "size": 140, "at": 0.1}], se=se("gogogogo1.mp3", 0.35), **BU_ANG)
cut("blue", "す、すみません\nでした…", "す、すみませんでした…", bg="bg_kaigi.jpg", fx="gloom",
    layers=[P("senpai_cry.png", y=400, w=1150, anim="shake")],
    marks=[{"type": "sweat", "x": 930, "y": 650, "size": 140}], se=se("shock1.mp3", 0.5), **SEN_SAD)
cut("green", "人の手柄を盗むなんて\n最低よ！", "人の手柄を盗むなんて、最低よ！", bg="bg_kaigi.jpg", fx="burstRed", camera="shake",
    layers=[P("bucho_gekido.png", x=540, y=270, w=1080, anim="shake")],
    marks=[{"type": "anger", "x": 170, "y": 820, "size": 150}], se=se("don-1.mp3", 0.7), **BU_ANG)
cut("red", "先輩は\n真っ青になった", "先輩は、真っ青になった。", bg="bg_kaigi.jpg", fx="gloom",
    layers=[P("senpai_cry.png", x=540, y=560, w=920, enter="drop", anim="shake")],
    marks=[{"type": "gloomLines", "x": 180, "y": 760, "size": 150}, {"type": "gloomLines", "x": 900, "y": 760, "size": 150}], se=se("heart2.mp3", 0.7))
cut("red", "企画は\n私の担当に！", "企画は、私の担当に！", bg="bg_office.jpg", fx="burstYellow",
    layers=[P("kouhai_laugh.png", y=400, w=1150, anim="hop")],
    marks=[{"type": "sparkle", "x": 170, "y": 720, "size": 130}, {"type": "sparkle", "x": 910, "y": 820, "size": 100, "at": 0.2}], se=se("correct2.mp3", 0.45))
cut("red", "先輩は\n資料整理係になった", "先輩は、資料せいりがかりに、なったらしい。", bg="bg_office.jpg",
    layers=[P("kikakusho.png", x=230, y=1000, w=360, rot=-20, anim="none"), P("kikakusho.png", x=860, y=1040, w=340, rot=16, anim="none"),
            P("senpai_cry.png", x=540, y=640, w=760, anim="breathe", at=0.1), P("kikakusho.png", x=560, y=1250, w=400, rot=-4, at=0.3, enter="drop", anim="none")],
    se=se("chan-chan1.mp3", 0.6, 0.3))
cut("red", "スッキリした\n一日だった", "スッキリした、一日だった。", bg="bg_office.jpg", fx="sparkle", seconds=1.8,
    layers=[P("kouhai_laugh.png", y=420, w=1100, anim="hop")],
    marks=[{"type": "sparkle", "x": 180, "y": 720, "size": 130}, {"type": "sparkle", "x": 900, "y": 760, "size": 110, "at": 0.15}], se=se("kira2.mp3"))

ep = {
  "id": "tegara-dorobou-sukatto-short",
  "style": "sukatto",
  "title": "私の企画を盗んだ先輩の末路…【スカッと】",
  "storyTitle": ["スカッと", "手柄泥棒"],
  "voice": {"speaker": 14, "speed": 1.25, "name": "冥鳴ひまり"},
  "voiceNames": ["玄野武宏", "九州そら"],
  "bgm": {"file": "nandeshou.mp3", "title": "なんでしょう？", "credit": "KK", "page": "https://opentracks.com/bgm/detail/710", "opentracks": 710},
  "bgmVolume": 0.16,
  "seCredit": "効果音ラボ",
  "illustrations": {"story": {"credit": "いらすとや"}},
  "description": "私の企画書を、自分の名前で発表した先輩。\n企画会議でのひとつの質問が、すべてをひっくり返した。\n\n※このお話はオリジナルのフィクションです。",
  "hashtags": ["スカッと", "スカッとする話", "職場", "手柄泥棒", "2ch", "Shorts"],
  "slides": S,
}
open("src/episodes/tegara-dorobou-sukatto-short.json", "w", encoding="utf-8").write(json.dumps(ep, ensure_ascii=False, indent=1))
print(len(S), "cuts")
