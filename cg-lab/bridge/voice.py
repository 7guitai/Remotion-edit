import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[
("hook","川の真ん中に/石の柱を立てて/アーチを架ければ/頑丈な石橋になります",None),
("sweep","しかし/石をそのまま積んでも/川の流れに/あっけなく流されます",None),
("logs","そこで/丸太を川底に打ち込み/ぐるりと囲います",None),
("leak","うまくいきそうですが/丸太の隙間から/水が入ってきます",None),
("clay","そのため囲いを二重にして/間に粘土を/ぎっしり詰め込みます",None),
("name","これが/コッファーダムと呼ばれる/古代ローマの技術です",None),
("pump","中の水をくみ出すと/川の真ん中に/乾いた地面が現れます",None),
("sink","ただ問題があります/川底の泥は柔らかく/石の重みで/柱が傾いてしまいます",None),
("piles","そこで/先を尖らせた杭を/何十本も打ち込み/硬い地層まで届かせます",None),
("pier","その上に石を積み/上流側を/船の先のように尖らせれば/水は左右に分かれます",None),
("arch","次はアーチです/木の型枠を組み/両側から石を並べます",None),
("fall","でもこのまま型枠を外すと/石は全部落ちてしまいます",None),
("key","そこで最後に/てっぺんへ/くさび形の要石を打ち込みます",None),
("load","すると石どうしが押し合い/型枠を外しても/重い荷車が通っても/びくともしません",None),
("end","おめでとうございます/石の重さを/そのまま強さに変える/石橋が完成しました",None),
]
READ={"荷車":"にぐるま","要石":"かなめいし","間に粘土":"あいだに粘土","杭":"くい","上流側":"じょうりゅうがわ","架ければ":"かければ","型枠":"かたわく"}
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
