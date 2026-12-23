import os as _os
ROOT=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import json, os
# 「ChatGPTは同じ質問でも、なぜ毎回答えが違うのか」デッキ版 v2（実演録画・図解入り）
Z,M="zundamon","metan"
S=[]
CAP=json.load(open(os.path.join(os.path.dirname(__file__),"deck_v2_capture.json")))  # 録画の位置・長さ・注目枠
def L(sp,speech,vis=None,**k):
    d={"speaker":sp,"speech":speech,"text":speech}
    if vis is None: d["keep"]=True
    else: d.update(vis)
    d.update(k); S.append(d)
def it(head=None,body=None,big=None,**k):
    d={}
    if head: d["head"]=head
    if big: d["big"]=big
    if body: d["body"]=body
    d.update(k); return d
def screen(key,title,**k):
    c=CAP[key]; d={"type":"screen","title":title,"still":c["still"],"url":c.get("url")}
    if c.get("video"): d["video"]=c["video"]; d["videoDur"]=c["dur"]
    d.update(k); return d

L(Z,"めたん、大変なのだ！ChatGPTに同じ質問をしたのに、毎回ちがう答えが返ってくるのだ！",
  {"type":"statement","title":"同じ質問なのに、答えが違う","big":"同じ質問でも\n答えは【毎回ちがう】","sub":"こわれているの？"},chapter="同じ質問なのに、答えが違う",expression="alert",se="impact_soft")
L(M,"本当に？じゃあ、実際に試してみましょう。",expression="wink")

A,B,C=CAP["demo_a"],CAP["demo_b"],CAP["demo_c"]
L(Z,"ChatGPTに、猫の名前を1つだけ考えて、と聞いてみるのだ。",
  screen("demo_a","実際に3回聞いてみた"),chapter="実際に3回聞いてみた",at=A["typeAt"],focus=A["inputFocus"])
L(M,"送信すると…答えが出てきたわね。",at=A["answerAt"],focus=A["answerFocus"],marks=[{"r":A["answerMark"],"label":"1回目"}],markDelay=2.0)
L(Z,"もう一度、まったく同じ質問をしてみるのだ。",screen("demo_b","実際に3回聞いてみた"),at=B["answerAt"],focus=B["answerFocus"])
L(M,"あら、今度は別の名前ね。",marks=[{"r":B["answerMark"],"label":"2回目"}])
L(Z,"3回目も…やっぱり違うのだ！",screen("demo_c","実際に3回聞いてみた"),at=C["answerAt"],focus=C["answerFocus"],marks=[{"r":C["answerMark"],"label":"3回目"}],markDelay=1.4,expression="alert")
L(M,"並べてみると、よくわかるわね。もち、モナ、こむぎ。3回とも違う名前よ。",
  {"type":"shots","title":"同じ質問「猫の名前を1つだけ考えて」の答え","items":[{"image":"capture/shot_a.png","head":"1回目","big":CAP["names"][0]},{"image":"capture/shot_b.png","head":"2回目","big":CAP["names"][1]},{"image":"capture/shot_c.png","head":"3回目","big":CAP["names"][2],"tone":"sub"}],"note":"ログインなしのChatGPTで、新しいチャットごとに質問（2026年12月）"},reveal=3,se="chime_up")
L(Z,"やっぱりこわれてるのだ？",expression="question")
L(M,"こわれてないわ。これは、AIのしくみ通りの動きなの。",expression="normal")

L(M,"AIは文章を、一気に考えているわけじゃないの。次に来る言葉を、ひとつずつ選んでつなげているのよ。",
  {"type":"steps","title":"AIは「次の言葉」を選び続ける","items":[it("「今日は」","まで書いた"),it("次の言葉の候補","をいくつも考える"),it("ひとつ選んで","つなげる")]},chapter="AIは次の言葉を選び続ける",reveal=1)
L(Z,"今日は、のあとに何が来るか、候補を考えるのだ。",reveal=2)
L(M,"そう。そして一つを選んで、またその次を選ぶ。これをくり返して文章になるの。",reveal=3)
T=CAP["tokenizer"]
L(M,"ちなみに、AIが選ぶ言葉は、正確にはトークンという小さなかたまりなの。OpenAIの公式ツールで見てみましょう。",
  screen("tokenizer","OpenAI公式ツール「Tokenizer」で見てみた"),at=T["typeAt"],focus=T["inputFocus"])
L(Z,"今日はいい天気ですね。猫の名前はもちです。と入れると…21文字が、13トークンに分かれたのだ！",at=T["resultAt"],focus=T["resultFocus"],
  marks=[{"r":T["countMark"]},{"r":T["lineMark"]}],markDelay=1.5,expression="alert")
L(M,"大きくするとこう。今日は、や、ですね、は1つのかたまり。でも天気は、天と気の2つに分かれているわね。",
  {"type":"split","title":"トークンに分けるとこうなる","pieces":["今日は","いい","天","気","ですね","。","猫","の","名前","は","もち","です","。"],"hl":[2,3],
   "stats":"21文字 → 13トークン（GPT-5.x & O1/3）"},cite="OpenAI Tokenizer（2026年12月に確認）")
L(Z,"AIは、このかたまりを1つずつ選んで、文章をつくっているのだ。",expression="happy")

L(M,"ポイントは、いつも一番の候補を選ぶとは限らないこと。くじ引きのように、確率で選んでいるの。",
  {"type":"tokens","title":"次の言葉は「くじ引き」で選ばれる","prefix":"今日は",
   "cands":[{"w":"いい天気","p":60},{"w":"晴れ","p":30},{"w":"雨","p":10}],
   "runs":[{"pick":"いい天気","result":"今日はいい天気ですね"},{"pick":"晴れ","result":"今日は晴れて暖かい"},{"pick":"雨","result":"今日は雨が降りそう"}],
   "note":"確率はイメージです（実際の値ではありません）"},reveal=0)
L(Z,"1回目は…いい天気、が出たのだ。",reveal=1)
L(Z,"もう1回引くと…今度は、晴れ、なのだ！",reveal=2,expression="happy")
L(M,"確率の低い、雨が出ることもある。途中で一つ違う言葉を選ぶと、その先の文章もまるごと変わっていくのよ。",reveal=3)
L(Z,"だから同じ質問でも、答えが毎回変わるのだ！",expression="happy",se="chime_up")
D=CAP["demo_d"]
L(Z,"ChatGPT本人にも、今日は、に続く言葉を聞いてみたのだ。",screen("demo_d","ChatGPT本人にも聞いてみた"),at=D["answerAt"],focus=D["answerFocus"])
L(M,"いい天気ですね、が一番上で、ほかにも候補がいくつもあるわね。ただしこれはAIが考えた例で、本当の確率の値ではないわ。",marks=[{"r":D["answerMark"],"label":"候補がいくつもある"}])

L(M,"このくじ引きのゆらぎ具合を決める設定が、温度、テンパラチャーよ。開発者向けの公式ドキュメントにも説明があるわ。",
  screen("docs","公式ドキュメントでは「temperature」",aspect=CAP["docs"].get("aspect",16/9)),chapter="ゆらぎを決める「温度」",focus=CAP["docs"].get("focus"),
  marks=[{"r":CAP["docs"]["mark"]}],quote={"pos":"bottom","text":CAP["docs"]["quote"],"src":"OpenAI API リファレンス（Chat Completions／temperature）より要約"})
L(M,"温度が低いと、一番の候補ばかり選ぶから、答えがそろいやすい。",
  {"type":"compare","title":"ゆらぎを決める「温度」","items":[it("温度が低い",tone="accent"),it("温度が高い",tone="sub"),it(body="一番の候補を選びやすい"),it(body="いろいろな候補を選ぶ"),it(body="答えがそろいやすい"),it(body="答えがバラバラ・発想が広がる")]},reveal=2,cite="OpenAI API リファレンス（temperature）")
L(M,"温度が高いと、いろんな候補を選ぶから、答えはバラバラになるけど、発想は広がるの。",reveal=3)
L(Z,"アイデア出しなら高め、決まった答えがほしいなら低め、なのだ。",expression="happy")

L(Z,"でもボク、ふだんはアプリで聞いてるだけなのだ。答えをそろえたいときはどうするのだ？",
  {"type":"chips","title":"答えをそろえたいときのコツ","items":[it("条件","人数・長さ・相手をはっきり書く",tone="accent"),it("形","箇条書き・表など、出し方を決める",tone="accent"),it("確認","大事な答えは、もう一度聞いて比べる",tone="sub")]},chapter="答えをそろえるコツ",reveal=0,expression="question")
L(M,"一つ目は、条件をはっきり書くこと。あいまいな質問ほど、くじ引きの幅が広がるの。",reveal=1)
L(M,"二つ目は、出し方の形を決めること。表で、三つまで、と決めると答えのブレが小さくなるわ。",reveal=2)
L(M,"そして大事な答えは、もう一度聞いて比べてみて。答えが変わるところは、AIも自信がないところかもしれないわ。",reveal=3)
L(Z,"なるほどなのだ！答えが違うのは、こわれてるんじゃなくて、くじ引きのしくみだったのだ。",
  {"type":"statement","title":"まとめ","big":"答えが違うのは\n【くじ引きのしくみ】","sub":"条件と形をはっきり書くと、ブレは小さくなる"},chapter="まとめ",expression="happy")
L(M,"次は、AIがもっともらしいウソをつく理由も解説するわね。チャンネル登録して待っていてね。",expression="wink",se="outro_chime")

src=json.load(open(ROOT+'/src/episodes/deck-proto.json'))
ep={k:src[k] for k in ["voice","sounds","soundCredit","character","speakers","bgm","bgmVolume"]}
for k,t in [("drum-roll1","ドラムロール1"),("pa1","パッ1"),("sceneswitch1","場面転換1")]:
    ep["sounds"][k.replace("-","_")]={"file":f"se/{k}.mp3","url":f"https://soundeffect-lab.info/sound/anime/mp3/{k}.mp3","title":t}
ep.update({"id":"deck-v2","title":"ChatGPTは同じ質問でも、なぜ毎回答えが違うのか【ずんだもん解説】","pr":False,
"look":{"layout":"deck","label":"ずんだもんのAIノート"},
"readings":{"ChatGPT":"チャットジーピーティー","AI":"エーアイ","OpenAI":"オープンエーアイ"},
"illustrations":{},"slides":S,
"description":"ChatGPTに同じ質問を3回してみたら、答えは3回とも違いました。こわれているのではなく、AIが「次の言葉」を確率で選んでいるから。実際の画面と図解で、しくみと答えをそろえるコツを解説するのだ。",
"hashtags":["ずんだもん","ChatGPT","AI","生成AI","ずんだもん解説"],
"sources":[{"label":"OpenAI API リファレンス（temperature）","url":"https://developers.openai.com/api/reference/resources/chat"},{"label":"OpenAI Tokenizer","url":"https://platform.openai.com/tokenizer"}]})
json.dump(ep,open(ROOT+'/src/episodes/deck-v2.json','w'),ensure_ascii=False,indent=2)
print(len(S),"lines")
