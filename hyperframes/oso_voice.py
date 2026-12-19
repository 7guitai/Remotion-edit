import json,urllib.request,urllib.parse,wave,sys
M,W,TEN,OBA,OJI=3,2,8,14,13
L=[(M,"初デートで、服がまるかぶりした",1.4),(M,"…話は、三日前にさかのぼる",1.0),(M,"デートの服を探しに、駅ビルへ",1.2),
(TEN,"こちら、今年いちばん人気の色です！",1.4),(M,"試着してみたら、悪くない",1.2),(M,"その場で、即決した",1.3),(TEN,"お似合いですよー！",1.4),
(M,"そして、デート当日",1.1),(W,"おまたせー！",1.5),(M,"…え？",1.4),(M,"服が、完全におそろい",1.4),
(OBA,"あらやだ、ペアルックよ",1.3),(OJI,"おう兄ちゃん、仲ええなあ！",1.5),(M,"顔から、火が出そうだ",1.3),(M,"着替えてくる！",1.6),
(M,"さっきの店に、駆け込んだ",1.2),(TEN,"あら、さっきの…",1.2),(M,"別の色を、ください！",1.5),(TEN,"では、こちらのオレンジを",1.2),
(M,"これでもう、かぶらない！",1.4),(M,"…あれ？",1.3),(M,"しかも、また同じ色！？",1.6),
(M,"ひとまず、カフェに入った",1.1),(W,"…ごめん。実はね",1.0),(W,"三日前、駅ビルで、あなたを見かけたの",1.1),(W,"同じ服を着たら、喜ぶかなって",1.2),
(W,"さっきも、店員さんに、聞いちゃった",1.2),(TEN,"彼氏さん、オレンジにされましたよ",1.3),
(M,"かぶったんじゃなくて…",1.1),(W,"そろえたの",1.2),(M,"顔から、また火が出た",1.3),
(M,"今では、服は二人で買いに行く",1.2),(TEN,"本日も、おそろいで？",1.3),(W,"ほっこりしたら、チャンネル登録してね！",1.3)]
only=set(int(x) for x in sys.argv[1:])
try: out=json.load(open("dur.json"))
except: out=[0]*len(L)
if len(out)<len(L): out+= [0]*(len(L)-len(out))
for i,(sp,t,inton) in enumerate(L):
    if only and i not in only: continue
    q=json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:50021/audio_query?speaker={sp}&text="+urllib.parse.quote(t),method="POST")))
    q["speedScale"]=1.4 if sp in (M,W) else 1.3;q["prePhonemeLength"]=0.02;q["postPhonemeLength"]=0.05;q["intonationScale"]=inton
    d=urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:50021/synthesis?speaker={sp}",data=json.dumps(q).encode(),headers={"Content-Type":"application/json"})).read()
    open(f"w{i:02d}.wav","wb").write(d);w=wave.open(f"w{i:02d}.wav");sec=w.getnframes()/w.getframerate()
    out[i]=sec;print(i,round(sec,2),t,"|",q["kana"])
json.dump(out,open("dur.json","w"))
print("total voice",round(sum(out),1))
