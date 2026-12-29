import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '金属の棒に/ギザギザをつければ/それはもう/ネジです', None), ('carve', 'でも/1本ずつ/ギザギザを削ると/削りくずの山で/日が暮れます', None), ('waste', 'さらに/頭の分まで/太い棒から削ると/ほとんどくずです', None), ('glue', 'そこで/細い棒に/頭を接着剤でつけると/ポキッと取れます', None), ('cut', 'それなら/まず針金を/頭の分だけ長めに/切り分けます', None), ('bend', 'ところが/端を金づちで叩くと/ぐにゃっと/曲がります', None), ('die', 'だから/穴の開いた型に/はめてから/上からドンと叩きます', None), ('head', 'すると/はみ出た端だけ/つぶれて広がり/頭になります', None), ('cross', 'さらに/叩く棒の先を/十字にしておけば/溝も同時にできます', None), ('twist', 'ただ/ギザギザは/針金をねじっても/飴のようによじれます', None), ('press', 'かといって/溝のある型で/上から押すと/片側にしかつきません', None), ('roll', 'それなら/斜めの溝がある/2枚の板で/はさんで転がします', None), ('spin', 'そして/片方の板を動かすと/ネジが転がって/ぐるっと溝がつきます', None), ('reveal', 'ネジのギザギザは/削ったんじゃなくて/押して盛り上げたんです', None), ('strong', 'だから/削りくずが出ず/金属の筋も切れないので/丈夫です', None), ('end', 'おめでとう/あなたは/ネジを作りました', None), ('gag', 'なお/ギザギザの山は/元の針金より/太くなっています', None)]
READ={' 金づち': 'かなづち', ' 叩く': 'たたく', ' 丈夫': 'じょうぶ', ' 飴': 'あめ', ' 筋': 'すじ', '溝': 'みぞ'}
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
