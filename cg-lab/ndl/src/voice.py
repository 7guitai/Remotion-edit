import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '金属の棒に/穴をあければ/それはもう/注射針です', None), ('drill', 'でも/細いドリルは/すぐに/ぽきっと折れます', None), ('straw', 'かといって/太いドリルだと/針というより/ストローです', None), ('roll', 'そこで/薄い金属の板を/くるっと丸めて/管にします', None), ('seam', 'でも/合わせ目がぱっくり/開いたままで/薬がだだ漏れです', None), ('weld', 'それなら/合わせ目を/溶接して/ぴったりふさぎます', None), ('fat', 'ところが/この管は/針と呼ぶには/太すぎます', None), ('draw', 'だから/穴のあいた型に/通して/ぐいっと引っぱります', None), ('thin', 'すると/管はびよーんと/細く長く/伸びます', None), ('hard', 'ただ/何度も引くうちに/固くなって/ぴしっと割れます', None), ('anneal', 'そこで/ときどき熱を加えて/やわらかく/戻します', None), ('repeat', 'これを/何度もくり返し/やっと針の/細さになります', None), ('blunt', 'でも/先が平らで/皮ふに/刺さりません', None), ('bevel', 'それなら/先をななめに/けずって/とがらせます', None), ('reveal', '注射針の穴は/あけたんじゃなくて/伸ばして細くしたんです', None), ('end', 'おめでとう/あなたは/注射針を作りました', None), ('gag', 'なお/穴をあけた人は/最後まで/いませんでした', None)]
READ={'刺さりません': 'ささりません', '合わせ目': 'あわせめ', 'だだ漏れ': 'だだもれ', '注射針': 'ちゅうしゃばり', '加えて': 'くわえて', '溶接': 'ようせつ', '型': 'かた'}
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
