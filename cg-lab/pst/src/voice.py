import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '白と赤を/チューブに入れれば/それはもう/しましまです', None), ('stack', 'でも/重ねて入れると/白が出たあと/赤だけ出ます', None), ('alt', 'そこで/白と赤を/交互に何段も/重ねてみます', None), ('blink', 'すると/白、赤、白と/かわるがわる/出てきます', None), ('brush', 'それなら/出すたびに/筆で赤い線を/描き足します', None), ('mess', 'ところが/毎朝これでは/手も洗面台も/真っ赤です', None), ('twin', '今度は/チューブを2本/テープでまとめます', None), ('lump', 'でも/片方だけ多く出て/赤い山が/できます', None), ('side', 'だから/1本の中に/白と赤を/縦に並べて詰めます', None), ('fill', '詰めるときは/口の反対側から/細いノズルで/流し込みます', None), ('watery', 'ただ/水っぽいと/せっかくのしまが/崩れてしまいます', None), ('thick', 'そこで/どちらも/ねっとり固めの/ペーストにします', None), ('flow', 'すると/しぼっても/並んだまま/まっすぐ進みます', None), ('seal', '最後に/お尻をぎゅっと/熱でくっつけて/ふさぎます', None), ('reveal', 'しましまは/出口でつけたんじゃなくて/中で並んでいたんです', None), ('end', 'おめでとう/あなたは/しましまを作りました', None), ('gag', 'なお/チューブを切りひらくと/中までしましまです', None)]
READ={'描き足します': 'かきたします', '詰めます': 'つめます', '洗面台': 'せんめんだい', '真っ赤': 'まっか', '交互': 'こうご', '瞬間': 'しゅんかん', 'お尻': 'おしり', '縦': 'たて'}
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
