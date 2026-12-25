import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[
("hook","乾いた麺を/紙コップに入れて/お湯をかければ/それはもう/カップ麺です",None),
("hard","でも/3分待っても/麺はカチカチです",None),
("fry","そこで/麺を熱い油に/ドボンと沈めます",None),
("hole","水分が一気に飛び出して/麺に無数の穴が開きます",None),
("soak","この穴に/お湯が染み込むから/たった3分で戻るんです",None),
("crush","ところが/トラックで運ぶと/ガタガタ揺れて/麺が粉々です",None),
("wedge","それなら/麺をカップの底より大きくして/真ん中で/宙づりにします",None),
("gap","そう/カップ麺の下は/実は空っぽなんです",None),
("drop","でも今度は/上から麺を落とすと/斜めに引っかかります",None),
("flip","そこで/逆に考えます/麺を先に置いて/カップの方を/上からかぶせるんです",None),
("dense","ただ/麺がぎっしりだと/お湯が底まで届きません",None),
("loose","だから/上はぎゅうぎゅう/下はスカスカにして/お湯の通り道を作ります",None),
("top","平らな麺の上に/具を乗せて/ふたで湿気を締め出します",None),
("world","こうして即席麺は/世界で1年に/およそ1242億食も/食べられています",None),
("end","おめでとう/あなたは/カップ麺を作りました",None),
("gag","なお/3分待てない人は/後を絶ちません",None),
]
READ={"乾いた":"かわいた","麺":"めん","3分":"さんぷん","開きます":"あきます","染み":"しみ","粉々":"こなごな","真ん中":"まんなか","宙づり":"ちゅうづり","空っぽ":"からっぽ","上から":"うえから","上は":"うえは","上に":"うえに","下は":"したは","の方を":"のほうを","熱い":"あつい","具を":"ぐを","1年":"いちねん","1242億食":"せんにひゃくよんじゅうにおくしょく","後を絶ち":"あとをたち","逆に":"ぎゃくに","カップめんの下":"カップめんのした"}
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
        q["accent_phrases"][e]["pause_mora"]["vowel_length"]=0.2 if c in("そこで","ところが","それなら","でも","ただ","だから","そう","なお") else 0.06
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
