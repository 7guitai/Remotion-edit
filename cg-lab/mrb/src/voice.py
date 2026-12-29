import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', 'ガラスを/丸く固めれば/それはもう/ビー玉です', None), ('paint', 'でも/模様を外に描くと/ぶつかるたびに/はげてしまいます', None), ('hole', 'かといって/あとから穴をあけて/色を入れると/割れやすいです', None), ('melt', 'それなら/ガラスを/どろどろに/溶かしてしまいましょう', None), ('inject', 'そこへ/色のついたガラスを/すーっと/流し込みます', None), ('swirl', 'すると/混ざりきる前に/きれいな/模様になります', None), ('cut', 'これを/ハサミで/ちょきちょき/切っていきます', None), ('lump', 'ところが/切ったガラスは/丸くない/ただの塊です', None), ('mold', '型で挟むと/今度は/真ん中に/つなぎ目が残ります', None), ('table', 'かといって/台に置いて冷ますと/下が/ぺたんこです', None), ('roll', 'だから/溝のついた/二本のローラーで/転がし続けます', None), ('round', '固まるまで/ずっと回っていると/勝手に/まん丸になります', None), ('reveal', 'ビー玉の模様は/あとから入れたんじゃなくて/先に流してあるんです', None), ('slow', '最後に/ゆっくり冷まして/割れにくくします', None), ('end', 'おめでとう/あなたは/ビー玉を作りました', None), ('gag', 'なお/落とすと/だいたい家具の下です', None)]
READ={'丸く': 'まるく', '固めれば': 'かためれば', '固まる': 'かたまる', 'ビー玉': 'ビーだま', '模様': 'もよう', '外に': 'そとに', '描く': 'かく', '穴': 'あな', '色': 'いろ', '割れ': 'われ', '溶か': 'とか', '流し込': 'ながしこ', '混ざり': 'まざり', '切': 'き', '塊': 'かたまり', '型で': 'かたで', '挟む': 'はさむ', '今度': 'こんど', '真ん中': 'まんなか', 'つなぎ目': 'つなぎめ', '残り': 'のこり', '台に置いて': 'だいにおいて', '冷ま': 'さま', '下が': 'したが', '下です': 'したです', '溝': 'みぞ', '二本': 'にほん', '転がし続け': 'ころがしつづけ', '回って': 'まわって', '勝手': 'かって', 'まん丸': 'まんまる', '入れ': 'いれ', '先に': 'さきに', '流して': 'ながして', '最後': 'さいご', '作り': 'つくり', '落とす': 'おとす', '家具': 'かぐ'}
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
