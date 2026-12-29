import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '小さな箱を/3段に積めば/それはもう/立体パズルです', None), ('apart', 'でも/回そうとすると/バラバラと/崩れ落ちます', None), ('glue', 'そこで/接着剤でくっつけると/今度は/一ミリも回りません', None), ('rubber', 'かといって/ゴムでしばると/からまって/ビヨンと飛びます', None), ('magnet', 'さらに/磁石でくっつけると/回せるけど/すぐポロリです', None), ('axis', 'それなら/まん中に/六方向に伸びる/十字の軸を置きます', None), ('center', '軸の先には/各面の真ん中の部品を/ねじで留めます', None), ('fall', 'ところが/角と辺の部品は/つかまる所がなく/ポロポロ落ちます', None), ('foot', 'だから/角と辺の部品の裏に/小さな足を/つけます', None), ('grab', 'すると/足どうしが/内側でかみ合い/抜けなくなります', None), ('tight', 'ただ/きつく組むと/ギシギシ鳴って/回りません', None), ('loose', 'かといって/ゆるくすると/角がポンと/はじけ飛びます', None), ('spring', 'そこで/軸のねじとバネで/きつさを/ちょうどよくします', None), ('reveal', '立体パズルは/つないだんじゃなくて/抱き合っているんです', None), ('color', '最後に/6つの面に/色を貼り分けます', None), ('end', 'おめでとう/あなたは/立体パズルを作りました', None), ('gag', 'なお/色の並び方は/約4325京通り/適当に回しても/まず戻りません', None)]
READ={' 留めます': 'とめます', '立方体': 'りっぽうたい', ' 十字': 'じゅうじ', ' 辺': 'へん', ' 軸': 'じく', ' 京': 'けい'}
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
