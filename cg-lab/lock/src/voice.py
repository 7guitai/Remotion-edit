import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[
("hook","最後のプリンを/絶対に/取られたくないなら/鍵を作りましょう",None),
("bar","しかし/扉にかんぬきを掛けても/横に引くだけで/開いてしまいます",None),
("drum","そこで/かんぬきを動かす筒を作り/上からピンを落とします",None),
("stuck","これで筒は回りません/でも自分も/プリンを食べられません",None),
("split","そのためピンを/上下二つに切り分けて/バネで押さえます",None),
("shear","切れ目が/筒のふちと揃った時だけ/くるりと回ります",None),
("name","これが/古代エジプトにもあった/ピン錠という仕組みです",None),
("wire","ただ問題があります/ピン一本では/針金で押し上げるだけで/開いてしまいます",None),
("five","そこで/長さの違うピンを/五本並べます",None),
("one","一本でもずれていれば/筒は/びくともしません",None),
("key","あとは金属の板を/ピンの長さに合わせて/ギザギザに削ります",None),
("insert","差し込むと/ピンが次々と持ち上がり/切れ目が一直線に揃います",None),
("turn","そのまま回せば/かんぬきが引っ込み/扉が開きます",None),
("wrong","似た鍵を作っても/谷が一つ違うだけで/もう回りません",None),
("end","おめでとうございます/プリンを守る/鍵が完成しました",None),
]
READ={"最後の":"さいごの","取られ":"とられ","掛けても":"かけても","開いて":"あいて","開きます":"ひらきます","筒":"つつ","自分も":"じぶんも","上下二つ":"じょうげふたつ","切れ目":"きれめ","揃った時":"そろったとき","ピン錠":"ピンじょう","一本でも":"いっぽんでも","一本では":"いっぽんでは","五本":"ごほん","金属の板":"きんぞくのいた","谷が一つ":"たにがひとつ","一直線":"いっちょくせん","針金":"はりがね","上からピン":"うえからピン"}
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
            pm=0.16 if c in("しかし","そこで","これが") else 0.05
            last["pause_mora"]={"text":"、","consonant":None,"consonant_length":None,"vowel":"pau","vowel_length":pm,"pitch":0}
    q["accent_phrases"]=json.loads(post("mora_data",{"speaker":SP},phr))
    # mora_data resets pause length: set again
    k=0
    for j,c in enumerate(ch[:-1]):
        e=marks[j+1]-1
        q["accent_phrases"][e]["pause_mora"]["vowel_length"]=0.2 if c in("しかし","そこで","これが","ただ問題があります") else 0.06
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
