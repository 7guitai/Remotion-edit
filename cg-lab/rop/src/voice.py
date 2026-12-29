import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '長い糸を/束ねれば/それはもう/ロープです', None), ('short', 'でも/綿の繊維は/数センチほどの/長さしかありません', None), ('knot', 'そこで/端と端を/結んでつなぐと/こぶだらけです', None), ('snap', 'ところが/引っぱると/結び目から/プチッと切れます', None), ('glue', 'かといって/のりでつなぐと/固まって/パキッと折れます', None), ('slide', 'それなら/ずらして重ねて/束ねるだけにすると/スルスル抜けます', None), ('twist', 'そこで/繊維の束を/ぐるぐると/ねじってみます', None), ('grip', 'すると/繊維どうしが/ぎゅっと締めつけ合い/抜けなくなります', None), ('unrav', 'ところが/手を離すと/くるくる回って/ほどけます', None), ('ply', 'だから/ねじった糸を三本/逆向きに/より合わせます', None), ('cancel', 'すると/ほどける力が/おたがいに/打ち消し合います', None), ('reveal', 'ロープは/結んだんじゃなくて/ねじり合わせたんです', None), ('thick', 'さらに/その束を/もう一度逆にねじると/太い綱になります', None), ('whip', '最後に/端がほどけないよう/糸で巻いて止めます', None), ('end', 'おめでとう/あなたは/ロープを作りました', None), ('gag', 'なお/泥棒を見てから/これを始めるのを/泥縄といいます', None)]
READ={' 結び目': 'むすびめ', ' 泥縄': 'どろなわ', '繊維': 'せんい', ' 綱': 'つな', ' 端': 'はし'}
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
