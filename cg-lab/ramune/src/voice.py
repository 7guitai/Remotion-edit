import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[
("hook","瓶に/甘い炭酸水を入れれば/それはもう/ラムネです",None),
("flat","でも/ふたがないと/泡が全部逃げて/ただの甘い水です",None),
("cork","そこで/コルクを詰めると/ガスに押されて/吹っ飛んでいきます",None),
("force","それなら/ガスの力に/ふたを押さえさせましょう",None),
("ball","ビー玉を瓶の中に入れて/内側から/栓にするんです",None),
("big","ところが/ビー玉は/瓶の口より大きくて/入りません",None),
("neck","だから/口が広いうちに入れて/あとから火で熱して/細く絞ります",None),
("fall","でも/入れただけだと/ビー玉は/底に沈んだままです",None),
("flip","そこで/炭酸水を入れたら/瓶ごと逆さまにします",None),
("seal","すると/ガスがビー玉を/口に押し付けるので/戻しても落ちてきません",None),
("open","飲む時は/ビー玉を押し込めば/プシュッと開きます",None),
("spout","ただ/底まで落ちると/泡が暴れて/噴き出します",None),
("waist","だから/真ん中をくびれさせて/途中で受け止めます",None),
("deco","あのくびれは/飾りじゃ/なかったんです",None),
("block","ところが/傾けると/ビー玉が転がって/また口をふさぎます",None),
("dent","そこで/首にくぼみを二つ付けて/ビー玉を引っかけます",None),
("end","おめでとう/あなたは/ラムネを作りました",None),
("gag","なお/くぼみを上にして飲むと/一滴も出てきません",None),
]
READ={"瓶":"びん","甘い":"あまい","炭酸水":"たんさんすい","逃げて":"にげて","吹っ飛んで":"ふっとんで","ビー玉":"びーだま","内側":"うちがわ","栓に":"せんに","口が":"くちが","口より":"くちより","口に":"くちに","口を":"くちを","細く絞り":"ほそくしぼり","底":"そこ","逆さま":"さかさま","開きます":"あきます","押し込め":"おしこめ","暴れて":"あばれて","噴き出し":"ふきだし","首に":"くびに","二つ":"ふたつ","上にして":"うえにして","一滴":"いってき","飾り":"かざり","傾け":"かたむけ","真ん中":"まんなか","途中":"とちゅう","ガスの力":"ガスのちから"}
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
