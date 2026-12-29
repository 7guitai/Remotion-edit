import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '魚のすり身を/赤く塗れば/それはもう/カニカマです', None), ('block', 'でも/塊のまま/固めると/裂けずにボキッと/割れます', None), ('shred', 'そこで/固めた身を/包丁で細く切ると/今度はばらばらです', None), ('noodle', 'それなら/細いひも状に/絞り出して/束ねてみます', None), ('apart', 'ところが/ひも同士がくっつかず/持ち上げると/ばらばら落ちます', None), ('sheet', 'だから/すり身を/紙のように薄く/のばして加熱します', None), ('slit', 'そこへ/ギザギザのローラーで/何本も/切り目を入れます', None), ('roll', 'そして/切り目の入ったシートを/くるくる束ねて/1本の棒にします', None), ('tear', 'すると/切り目の向きに沿って/すーっと/裂けるようになります', None), ('dyeall', 'ただ/全部を/赤く染めると/中まで真っ赤で/作り物っぽいです', None), ('paint', 'かといって/あとから色を塗ると/指が真っ赤に/なります', None), ('coat', 'そこで/赤い色を混ぜた/すり身を/表面にだけ重ねます', None), ('wrap', 'さらに/フィルムで包んで/もう一度/加熱して形を決めます', None), ('reveal', 'カニカマは/裂けるんじゃなくて/先に切ってあるんです', None), ('cut', '最後に/食べやすい長さに/切りそろえます', None), ('end', 'おめでとう/あなたは/カニカマを作りました', None), ('gag', 'なお/海外では/カニカマのことを/スリミと呼ぶ国もあります', None)]
READ={' 絞り出して': 'しぼりだして', ' 束ねて': 'たばねて', ' 裂ける': 'さける', ' 加熱': 'かねつ', '塊': 'かたまり'}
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
