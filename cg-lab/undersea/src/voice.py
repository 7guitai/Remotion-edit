import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '海の底に/筒を通せば/それはもう/海底トンネルです', None), ('leak', 'でも/海の底に/いきなり穴を掘ると/水が流れ込みます', None), ('land', 'そこで/トンネルを/陸の上で/先に作ってしまいます', None), ('heavy', 'ところが/ひとつで/何万トンもあって/持ち上がりません', None), ('float', 'それなら/両端にふたをして/まわりに水を入れると/ぷかっと浮きます', None), ('tow', 'あとは/船で引っ張って/海の上を/運びます', None), ('trench', 'その間に/海の底に/長い溝を/掘っておきます', None), ('sink', 'そして/中に水を入れて/ゆっくり/溝へ沈めます', None), ('gap', 'ただ/並べただけだと/すき間から/水が漏れます', None), ('rubber', 'だから/つなぎ目に/太いゴムを/挟みます', None), ('pump', 'さらに/ふたとふたの間の/水だけを/抜きます', None), ('press', 'すると/反対側から/海の水が全力で/押しつけてくれます', None), ('reveal', 'このトンネルは/掘ったんじゃなくて/沈めてあるんです', None), ('cover', '最後に/ふたを外して/上から土を/かぶせます', None), ('end', 'おめでとう/あなたは/海底トンネルを作りました', None), ('gag', 'なお/走っていても/魚は見えません', None)]
READ={'海の底': 'うみのそこ', '筒を': 'つつを', '通せば': 'とおせば', '海底': 'かいてい', '穴を': 'あなを', '掘': 'ほ', '水が': 'みずが', '水を': 'みずを', '水だけ': 'みずだけ', '流れ込': 'ながれこ', '陸の上': 'りくのうえ', '先に': 'さきに', '何万': 'なんまん', '持ち上が': 'もちあが', '両端': 'りょうはし', '浮き': 'うき', '船で': 'ふねで', '引っ張って': 'ひっぱって', '海の上': 'うみのうえ', '運び': 'はこび', 'その間': 'そのあいだ', '間の': 'あいだの', '間から': 'まから', '長い溝': 'ながいみぞ', '溝へ': 'みぞへ', '中に': 'なかに', '沈': 'しず', '並べた': 'ならべた', '漏れ': 'もれ', 'つなぎ目': 'つなぎめ', '太い': 'ふとい', '挟み': 'はさみ', '抜き': 'ぬき', '反対側': 'はんたいがわ', '海の水': 'うみのみず', '全力': 'ぜんりょく', '押し': 'おし', '最後': 'さいご', '外して': 'はずして', '上から': 'うえから', '土を': 'つちを', '走って': 'はしって', '魚': 'さかな', '見えません': 'みえません', '作り': 'つくり'}
def post(p,q,b=None):
    u="http://localhost:50021/"+p+"?"+urllib.parse.urlencode(q)
    r=urllib.request.Request(u,data=json.dumps(b).encode() if b is not None else b"",headers={"Content-Type":"application/json"})
    return urllib.request.urlopen(r).read()
out=[];t=0.05
SPEED=float(sys.argv[1]) if len(sys.argv)>1 else 1.2
for i,(sid,txt,_) in enumerate(L):
    ch=txt.split("/")
    # one query per caption chunk, merged so the line keeps natural flow
    phr=[];marks=[]
    q=None
    for c in ch:
        r=c
        for a,b in READ.items(): r=r.replace(a,b)
        qq=json.loads(post("audio_query",{"text":r,"speaker":SP}))
        marks.append(len(phr)); phr+=qq["accent_phrases"]
        if q is None:q=qq
        last=phr[-1]
        if c is not ch[-1]:
            pm=0.16 if c in("そこで","でも") else 0.05
            last["pause_mora"]={"text":"、","consonant":None,"consonant_length":None,"vowel":"pau","vowel_length":pm,"pitch":0}
    q["accent_phrases"]=json.loads(post("mora_data",{"speaker":SP},phr))
    # mora_data resets pause length: set again
    k=0
    for j,c in enumerate(ch[:-1]):
        e=marks[j+1]-1
        q["accent_phrases"][e]["pause_mora"]["vowel_length"]=0.2 if c in("そこで","ところが","それなら","でも","ただ","だから","そう","なお","すると","さらに","しかも","まず","次に","最後に","これを","かといって") else 0.06
    q["speedScale"]=SPEED;q["intonationScale"]=1.25;q["prePhonemeLength"]=0.02;q["postPhonemeLength"]=0.05
    q["outputSamplingRate"]=48000
    d=post("synthesis",{"speaker":SP},q); f=f"v/{i:02d}.wav"; open(f,"wb").write(d)
    w=wave.open(f); dur=w.getnframes()/w.getframerate()
    # caption times
    tt=0.02;st=[]
    for pi,p in enumerate(q["accent_phrases"]):
        if pi in marks: st.append(tt)
        for m in p["moras"]+([p["pause_mora"]] if p["pause_mora"] else []):
            tt+=((m["consonant_length"] or 0)+m["vowel_length"])/SPEED
    kana="".join(m["text"] for p in q["accent_phrases"] for m in p["moras"])
    out.append(dict(id=sid,t=round(t,3),dur=round(dur,3),caps=[[round(t+s,3),c] for s,c in zip(st,ch)],kana=kana))
    print(sid,round(t,2),round(dur,2),kana)
    t+=dur+0.10
end=t+0.55
json.dump(dict(end=round(end,2),lines=out),open("timing.json","w"),ensure_ascii=False,indent=1);print("end",end)
