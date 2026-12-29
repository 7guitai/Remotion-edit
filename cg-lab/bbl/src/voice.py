import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '丸い玉に/革をかぶせれば/それはもう/野球ボールです', None), ('rubber', 'でも/よく弾むゴムだと/打った瞬間/客席の外まで飛びます', None), ('wood', 'そこで/かたい木の玉にすると/打った手が/じんじんしびれます', None), ('core', 'それなら/コルクとゴムの/小さな芯に/毛糸を巻きつけます', None), ('loose', 'ところが/ゆるく巻くと/ぶよぶよで/糸がずるずるほどけます', None), ('tight', 'だから/機械で/強く引っぱりながら/何百メートルも巻きます', None), ('layer', 'さらに/種類の違う糸を/何層にも/巻き重ねます', None), ('wrap', '次は革ですが/1枚で包むと/しわしわです', None), ('bowl', 'かといって/おわん形2つでは/つなぎ目で/ボコッと出っぱります', None), ('eight', 'そこで/ひょうたん形の革2枚を/ぐるりと/かみ合わせます', None), ('glue', 'ただ/接着剤で/貼るだけだと/打つたびに/ぺろっとめくれます', None), ('sew', 'それなら/赤い糸で/手で1針ずつ/縫い合わせます', None), ('seam', 'すると/縫い目は/全部で108個に/なります', None), ('reveal', '硬式ボールは/固めた玉じゃなくて/糸を巻いた玉なんです', None), ('check', '最後に/重さと大きさを/はかって/合格です', None), ('end', 'おめでとう/あなたは/野球ボールを作りました', None), ('gag', 'なお/108は/除夜の鐘と/同じ数です', None)]
READ={' 縫い目': 'ぬいめ', '1針ずつ': 'ひとはりずつ', ' 毛糸': 'けいと', ' 何層': 'なんそう', ' 除夜': 'じょや', '硬式': 'こうしき', ' 芯': 'しん'}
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
