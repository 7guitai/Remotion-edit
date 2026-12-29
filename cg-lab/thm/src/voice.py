import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '細い管に/赤い液を入れれば/それはもう/温度計です', None), ('hole', 'でも/ガラス管の穴は/縫い針よりも/細いんです', None), ('drill', 'そこで/ガラスに穴を/あけようとすると/パリンと割れます', None), ('pull', 'それなら/太いガラス管を/熱して/びよーんと伸ばします', None), ('shrink', 'すると/中の穴も/いっしょに/細く伸びるんです', None), ('bulb', 'さらに/管の端を/ぷくっとふくらませ/玉を作ります', None), ('pour', 'ところが/上から注いでも/空気がじゃまで/あふれます', None), ('push', 'かといって/注射器で押すと/液が飛び散ります', None), ('heat', 'そこで/玉を温めて/中の空気を/追い出します', None), ('dip', 'そして/管の口を/赤い液につけたまま/冷やすと', None), ('rise', '中の空気が縮んで/液がスーッと/のぼっていきます', None), ('reveal', '赤い液は/上から注いだんじゃなくて/下からのぼらせたんです', None), ('gap', 'ただ/泡が残ると/液が途中で/切れてしまいます', None), ('seal', 'だから/液を温めて空気を追い出し/先を閉じます', None), ('scale', '最後に/本物と比べながら/目盛りを入れます', None), ('end', 'おめでとう/あなたは/温度計を作りました', None), ('gag', 'なお/赤いのは/見やすいように/つけた色です', None)]
READ={' 注射器': 'ちゅうしゃき', ' 目盛り': 'めもり', '縫い針': 'ぬいばり', ' 灯油': 'とうゆ', ' 端': 'はし'}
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
