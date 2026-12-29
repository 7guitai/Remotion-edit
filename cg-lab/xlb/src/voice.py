import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '皮にスープを/包めば/それはもう/小籠包です', None), ('spill', 'でも/スープをのせた瞬間/皮から/だばっとあふれます', None), ('pour', 'そこで/皮を袋にして/上から注ぎます', None), ('soggy', 'ところが/口を閉じる前に/皮がふやけて/破れます', None), ('inject', 'それなら/包んでから/注射器で/入れてみます', None), ('squirt', 'すると/あけた穴から/ぴゅーっと/噴き出します', None), ('ice', 'かといって/氷にして包むと/溶けた水で/皮がべちゃべちゃです', None), ('broth', 'そこで/豚の皮や鶏ガラを/じっくり/煮込みます', None), ('cool', 'このスープを/冷やすと/ぷるぷるに/固まります', None), ('mince', '固まったら/細かく刻んで/ひき肉に/混ぜます', None), ('thin', 'でも/皮が薄いと/包むときに/ぺりっと破れます', None), ('roll', 'だから/皮のふちは薄く/真ん中は/少し厚くします', None), ('pleat', 'そして/ひだを寄せながら/上でぎゅっと/閉じます', None), ('steam', 'すると/蒸しているうちに/中のゼリーが/スープに戻ります', None), ('reveal', 'スープは/液体で包んだんじゃなくて/固めて包んだんです', None), ('end', 'おめでとう/あなたは/小籠包を作りました', None), ('gag', 'なお/いきなりかぶりつくと/スープが/ぴゅっと飛びます', None)]
READ={'噴き出します': 'ふきだします', '煮込みます': 'にこみます', '小籠包': 'しょうろんぽう', '注射器': 'ちゅうしゃき', '鶏ガラ': 'とりがら', '刻んで': 'きざんで', '蒸して': 'むして', '瞬間': 'しゅんかん', '豚': 'ぶた'}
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
