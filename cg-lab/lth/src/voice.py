import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '海の岩に/石を積めば/それはもう/灯台です', None), ('wave', 'でも/積んだ石は/波がひとつ来るだけで/ぽんぽん飛びます', None), ('wood', 'そこで/木で建てると/大嵐の夜に/塔ごと流されます', None), ('fire', 'さらに/建て直した木の塔は/灯りの部屋から/火が出て燃えます', None), ('slide', 'だから/重い石を/積み直しますが/大波で横にずれます', None), ('key', 'それなら/石をパズルのように/かみ合わせて/横にずれなくします', None), ('tide', 'ところが/岩が水の上に出るのは/潮が引いた/短い時間だけです', None), ('rush', 'その場で/石を削っていると/すぐ潮が満ちて/みんな逃げ帰ります', None), ('land', 'そこで/石は全部/陸で先に削り/一度組み立ててみます', None), ('num', '一つずつ/番号をつけて/船に積んで/岩まで運びます', None), ('place', 'すると/岩の上では/番号どおりに/組んで固めるだけです', None), ('base', 'さらに/根元は太く/上は細い/木の幹の形にします', None), ('reveal', '海の灯台は/いきなり積んだんじゃなくて/先に陸で組んだんです', None), ('light', '最後に/てっぺんに/明かりを灯す/部屋を載せます', None), ('end', 'おめでとう/あなたは/海の灯台を作りました', None), ('gag', 'なお/お手本の塔は/上半分だけ/陸へ引っ越しました', None)]
READ={' 載せます': 'のせます', '灯りの部屋': 'あかりのへや', '火が出て': 'ひがでて', ' 削る': 'けずる', ' 干潮': 'かんちょう', ' 根元': 'ねもと', '灯す': 'ともす'}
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
