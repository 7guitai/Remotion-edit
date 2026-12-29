import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '野球場に/屋根をかければ/それはもう/ドーム球場です', None), ('pillar', 'でも/柱を立てると/ボールが/ガンと当たります', None), ('heavy', 'そこで/柱なしで/重い屋根をのせると/ドスンと落ちます', None), ('cloth', 'それなら/軽い布にすると/だらんと/垂れ下がります', None), ('rain', 'さらに/雨がたまって/ざぶんと/あふれ落ちます', None), ('air', 'そこで/送風機で/中に空気を/送り込みます', None), ('rise', 'すると/布がふわっと/持ち上がります', None), ('balloon', 'ところが/ふくらみすぎて/風船みたいに/ぼよんと揺れます', None), ('cable', 'だから/膜には先に/鋼のケーブルを/網のように張っておきます', None), ('membr', '屋根の布は/ガラスの糸で織った/丈夫な膜です', None), ('door', 'ただ/ドアを開けると/空気が/ビューッと逃げます', None), ('revolv', 'それなら/入り口を/回転ドアにして/空気を閉じこめます', None), ('press', '中の気圧は/外より/ほんの0.3%/高いだけです', None), ('reveal', 'このドームは/柱で支えたんじゃなくて/空気で持ち上げたんです', None), ('fan', 'そして/送風機は/試合中もずっと/回り続けます', None), ('end', 'おめでとう/あなたは/ドーム球場を作りました', None), ('gag', 'なお/帰りの出口では/中の空気に/背中を押されます', None)]
READ={' 0.3%': 'れいてんさんパーセント', '送風機': 'そうふうき', ' 気圧': 'きあつ', ' 丈夫': 'じょうぶ', '膜には': 'まくには', ' 鋼': 'はがね', ' 膜': 'まく', '鋼': 'はがね'}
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
        q["accent_phrases"][e]["pause_mora"]["vowel_length"]=0.2 if c in("そこで","ところが","それなら","でも","ただ","だから","そう","なお","すると","かといって","これを") else 0.06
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
