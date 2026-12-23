import os as _os
ROOT=_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
import json, os
# 実演ショート #2：条件と形をつけて3回聞いたら、答えはそろう？（縦・デッキ部品）
Z,M="zundamon","metan"
S=[]
def L(sp,speech,vis=None,**k):
    d={"speaker":sp,"speech":speech,"text":speech}
    if vis is None: d["keep"]=True
    else: d.update(vis)
    d.update(k); S.append(d)
def screen(f,title):
    return {"type":"screen","title":title,"still":f"capture/demo_{f}_final.png","url":"chatgpt.com","video":f"capture/demo_{f}.mp4","videoDur":21.1,"aspect":1.15}
INPUT=[0.38,0.40,0.42,0.17]
Q=[0.48,0.06,0.35,0.13]
F=[0.325,0.17,0.22,0.17]
def mk(w): return [0.333,0.245,w,0.042]
L(Z,"条件をつけて3回聞いたら、答えがそろってきたのだ！",
  {"type":"shots","title":"条件をつけて3回聞いたら…","items":[{"image":"capture/shot_e.png","head":"1回目","big":"きな"},{"image":"capture/shot_f.png","head":"2回目","big":"もち","tone":"sub"},{"image":"capture/shot_g.png","head":"3回目","big":"きな"}]},reveal=3,expression="alert",se="impact_soft")
L(Z,"前回バラバラだった猫の名前。今度は、条件と形をつけて聞くのだ。",screen("e","1回目"),at=5.0,focus=INPUT,expression="question")
L(M,"ひらがな2文字、食べ物が由来、理由は15字以内、1行だけ、ね。",at=10.6,focus=Q)
L(M,"1回目の答えは、きな。きなこが由来ね。",at=14.6,focus=F,marks=[{"r":mk(0.15),"label":"きな"}],markDelay=0.3)
L(Z,"同じ文面で、2回目…もち！ちがうのだ！",screen("f","2回目"),at=13.4,focus=F,marks=[{"r":mk(0.13),"label":"もち"}],markDelay=1.4,expression="alert")
L(M,"3回目は…また、きな！理由はちがうけど、名前は同じね。",screen("g","3回目"),at=14.2,focus=F,marks=[{"r":mk(0.125),"label":"きな"}],markDelay=0.4,expression="happy")
L(Z,"3回中2回は、きな。全部バラバラだった前回より、ぐっとそろったのだ！",
  {"type":"statement","title":"結果","big":"3回中【2回】\nそろった","sub":"前回は3回とも別の名前"},se="chime_up",expression="happy")
L(M,"でも、完全には同じにならないわ。条件は、くじ引きの箱を小さくするだけ。大事な答えは、何回か聞いて確かめてね。",
  {"type":"statement","title":"コツ","big":"条件で\n【くじの箱を小さく】","sub":"それでも完全には同じにならない"},se="outro_chime")
src=json.load(open(ROOT+'/src/episodes/jitsuen-01.json'))
ep={k:src[k] for k in ["voice","sounds","soundCredit","character","speakers","bgm","bgmVolume","look","readings","sources","hashtags"]}
ep.update({"id":"jitsuen-02","format":"short","title":"ChatGPTに条件をつけて3回聞いたら、答えはそろう？【ずんだもん】","pr":False,
"headline":"条件をつけて3回聞いたら\n答えは【そろう？】","illustrations":{},"slides":S,
"description":"前回、ChatGPTに「猫の名前を1つだけ考えて」と3回聞いたら全部ちがう答えでした。今回は「ひらがな2文字・食べ物が由来・理由15字以内・1行だけ」と条件と形をつけて、同じ文面で3回聞いてみました。結果は「きな」「もち」「きな」。3回中2回そろいましたが、完全には同じになりません。大事な答えは何回か聞いて確かめるのがおすすめなのだ。\n\n画面はログインなしのChatGPTで実際に操作して録画したものです（2026年12月12日）。前回：https://youtube.com/shorts/E_5TLxsmBOE"})
json.dump(ep,open(ROOT+'/src/episodes/jitsuen-02.json','w'),ensure_ascii=False,indent=2)
print(len(S))
