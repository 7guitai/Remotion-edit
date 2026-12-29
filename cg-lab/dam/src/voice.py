import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '川に壁を/立てれば/それはもう/ダムです', None), ('flow', 'でも/流れる川に/壁を立てると/全部流されます', None), ('tunnel', 'そこで/山に穴を掘って/川の水の/逃げ道を作ります', None), ('back', 'ところが/穴を掘っただけでは/水は元の川を/流れます', None), ('shime', 'それなら/川上と川下を/壁で囲って/水を穴へ回します', None), ('sand', 'ただ/砂利の川底では/壁の下を/水がすり抜けます', None), ('rock', 'だから/砂利を掘りのけて/かたい岩盤に/建てます', None), ('heat', 'ところが/一気に流し込むと/中が熱くなって/ひびが入ります', None), ('block', 'そこで/ブロックに分けて/少しずつ/積み上げます', None), ('pipe', 'さらに/中にパイプを通し/冷たい水で/冷やします', None), ('gap', 'でも/ブロックの継ぎ目は/水がぴゅっと/漏れる弱点です', None), ('seal', 'だから/作るときに/止水板を/埋め込んでおきます', None), ('plug', 'そして/最後にトンネルを/ふさぐと/水がたまり始めます', None), ('reveal', 'ダムは/川を止めたんじゃなくて/よけて作ったんです', None), ('end', 'おめでとう/あなたは/ダムを作りました', None), ('gag', 'なお/ダムを作るのに/最初に掘るのは/トンネルです', None)]
READ={'漏れ出します': 'もれだします', '掘って': 'ほって', '止水板': 'しすいばん', '逃げ道': 'にげみち', '継ぎ目': 'つぎめ', '元の川': 'もとのかわ', '下流': 'かりゅう', '川上': 'かわかみ', '川下': 'かわしも', '砂利': 'じゃり', '川底': 'かわぞこ', '岩盤': 'がんばん', '一気': 'いっき', '弱点': 'じゃくてん'}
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
