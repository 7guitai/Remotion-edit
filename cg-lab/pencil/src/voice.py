import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[
("hook","黒い石で/紙に線を引けば/それはもう/鉛筆です",None),
("dirty","でも/黒鉛はもろくて/すぐ崩れるし/手が真っ黒です",None),
("mix","そこで/黒鉛を粉にして/粘土と混ぜて/細長く押し出します",None),
("fire","これを/千度で焼けば/お茶碗みたいに/硬くなります",None),
("scr","ところが/焼いただけの芯は/ガリガリ引っかかって/うまく滑りません",None),
("oil","だから/油に漬けて/中まで染み込ませると/なめらかになります",None),
("snap","でも/細い芯は/握った瞬間/ポキッと折れます",None),
("wrap","それなら/木で包んで/守りましょう",None),
("drill","ところが/こんなに細長い穴は/まっすぐ/開けられません",None),
("groove","だから/板に溝を掘って/芯を並べて/もう一枚でふたをします",None),
("cut","すると/切り分けるだけで/何本も一気に/作れます",None),
("reveal","鉛筆の芯は/通したんじゃなくて/挟んであったんです",None),
("square","ただ/四角いままだと/角が指に/食い込みます",None),
("round","かといって/丸く削ると/机から転がって/落ちていきます",None),
("hexa","そこで/支える指は三本なので/三の倍数の/六角形にします",None),
("end","おめでとう/あなたは/鉛筆を作りました",None),
("gag","なお/一本で五十キロ書けますが/その前に/なくします",None),
]
READ={"黒い石":"くろいいし","紙に":"かみに","線を":"せんを","鉛筆":"えんぴつ","黒鉛":"こくえん","崩れ":"くずれ","手が":"てが","真っ黒":"まっくろ","粉に":"こなに","粘土":"ねんど","混ぜて":"まぜて","細長く":"ほそながく","細長い":"ほそながい","押し出し":"おしだし","千度":"せんど","焼けば":"やけば","お茶碗":"おちゃわん","硬く":"かたく","焼いた":"やいた","芯":"しん","滑り":"すべり","油":"あぶら","漬けて":"つけて","中まで":"なかまで","染み込":"しみこ","細い":"ほそい","握った":"にぎった","瞬間":"しゅんかん","折れ":"おれ","木で":"きで","包んで":"つつんで","守り":"まもり","穴":"あな","開けられ":"あけられ","板に":"いたに","溝":"みぞ","掘って":"ほって","並べて":"ならべて","一枚":"いちまい","切り分ける":"きりわける","何本":"なんぼん","一気":"いっき","作れ":"つくれ","作り":"つくり","通した":"とおした","挟んで":"はさんで","四角い":"しかくい","角が":"かどが","指":"ゆび","食い込":"くいこ","丸く":"まるく","削る":"けずる","机":"つくえ","転が":"ころが","落ちて":"おちて","支える":"ささえる","三本":"さんぼん","三の倍数":"さんのばいすう","六角形":"ろっかっけい","一本":"いっぽん","五十キロ":"ごじゅっきろ","書け":"かけ","前に":"まえに"}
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
