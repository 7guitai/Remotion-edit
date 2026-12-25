import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[
("hook","薄いプラスチックを/瓶の形にすれば/それはもう/ペットボトルです",None),
("carry","でも/空っぽの瓶を運ぶと/トラックの中身は/ほとんど空気です",None),
("pre","そこで/先に小さな試験管を作れば/同じトラックに/何十倍も積めます",None),
("tube","ペットボトルは最初/手のひらサイズの/試験管なんです",None),
("heat","工場に着いたら/口だけ冷やして/胴体を温めて/柔らかくします",None),
("blow","そこに棒を入れて/縦に伸ばしながら/空気を吹き込むと/風船みたいに膨らみます",None),
("wob","ところが/そのままだと/形がバラバラです",None),
("mold","だから/金型の中で膨らませて/形をそろえます",None),
("bulge","でも/炭酸を入れると/平らな底が押し出されて/倒れます",None),
("round","それなら/底を丸くすれば/圧力には勝てます",None),
("fall","ただ/丸い底だと/そもそも立てません",None),
("petal","そこで/丸い底から/足を五本/生やします",None),
("reveal","あの花びらは/模様じゃなくて/足だったんです",None),
("vent","ところが/ふたを開けると/ガスに押されて/飛んでいきます",None),
("slit","だから/ネジに縦の溝を入れて/先にガスを/逃がします",None),
("end","おめでとう/あなたは/ペットボトルを作りました",None),
("gag","なお/振ってから開けると/溝も足も/間に合いません",None),
]
READ={"薄い":"うすい","瓶の形":"びんのかたち","瓶を":"びんを","空っぽ":"からっぽ","運ぶ":"はこぶ","中身":"なかみ","空気":"くうき","先に":"さきに","小さな":"ちいさな","試験管":"しけんかん","作れば":"つくれば","作り":"つくり","同じ":"おなじ","何十倍":"なんじゅうばい","積め":"つめ","最初":"さいしょ","手のひら":"てのひら","工場":"こうじょう","着いた":"ついた","口だけ":"くちだけ","冷や":"ひや","胴体":"どうたい","温め":"あたため","柔らか":"やわらか","棒を":"ぼうを","入れ":"いれ","縦に":"たてに","縦の":"たての","伸ば":"のば","吹き込む":"ふきこむ","風船":"ふうせん","膨ら":"ふくら","形が":"かたちが","形を":"かたちを","金型":"かながた","中で":"なかで","炭酸":"たんさん","平ら":"たいら","底":"そこ","押し出":"おしだ","倒れ":"たおれ","丸く":"まるく","丸い":"まるい","圧力":"あつりょく","勝て":"かて","立て":"たて","足":"あし","五本":"ごほん","生やし":"はやし","花びら":"はなびら","模様":"もよう","開ける":"あける","押され":"おされ","飛ん":"とん","溝":"みぞ","逃が":"にが","振って":"ふって","間に合":"まにあ"}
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
        q["accent_phrases"][e]["pause_mora"]["vowel_length"]=0.2 if c in("そこで","ところが","それなら","でも","ただ","だから","そう","なお","すると") else 0.06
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
