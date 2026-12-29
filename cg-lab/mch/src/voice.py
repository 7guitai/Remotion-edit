import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '棒の先に/燃える薬をつければ/それはもう/マッチです', None), ('nofire', 'でも/こすっても/ちっとも/火がつきません', None), ('any', 'そこで/どこでもつく薬にすると/ポケットの中で/ボッと燃えます', None), ('drop', 'しかも/箱を落とした拍子に/中でこすれて/燃えることもあります', None), ('weak', 'かといって/薬を弱くすると/こんどは/まったくつきません', None), ('split', 'それなら/火がつく仕組みを/頭と箱に/分けてしまいます', None), ('head', 'マッチの頭には/燃やすのを助ける/薬を入れます', None), ('side', 'そして/箱の横には/赤リンと/ガラスの粉を塗ります', None), ('wax', 'さらに/軸の木には/先にろうを/しみこませてあります', None), ('safe', 'すると/壁でこすっても/箱を落としても/もう燃えません', None), ('strike', 'こすった瞬間だけ/二つが出会って/シュッと火がつきます', None), ('reveal', '安全マッチは/一人でつくんじゃなくて/箱とペアでつくんです', None), ('snap', 'ただ/強くこすりすぎると/頭がポキッと/折れます', None), ('tip', 'だから/力を入れずに/さっと/こするのがコツです', None), ('end', 'おめでとう/あなたは/マッチを作りました', None), ('gag', 'なお/頭が赤いのは/火の色ではなく/ただの色づけです', None)]
READ={'赤リン': 'あかりん', ' 軸': 'じく', ' 頭': 'あたま'}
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
