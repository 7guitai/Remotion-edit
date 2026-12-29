import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', 'ゴムで/袋を作れば/それはもう/風船です', None), ('sheet', 'でも/ゴムの板を/貼り合わせると/つなぎ目が弱点です', None), ('pour', 'そこで/風船形の型に/ゴムを流し込むと/取り出せません', None), ('dip', 'それなら/型の外側を/ゴムの液に/漬けてみます', None), ('drip', 'ところが/液はたれて/ゴムの膜が/薄すぎます', None), ('coag', 'だから/先に固める薬に/漬けておくと/液がぴたっとつきます', None), ('tear', 'ただ/型から/はがそうとすると/ふちがビリッと裂けます', None), ('roll', 'そこで/ふちをくるくる/巻き上げて/太い輪にします', None), ('mouth', 'この輪が/あとで結ぶ/風船の口に/なるんです', None), ('sticky', 'でも/焼かないゴムは/べたべたで/みんなくっつきます', None), ('oven', 'それなら/熱いオーブンで/焼き固めると/さらっと強くなります', None), ('strip', 'そして/巻いた口を/ブラシで押して/型からつるんと外します', None), ('reveal', '風船は/貼り合わせたんじゃなくて/型に着せたんです', None), ('wash', 'あとは/よく洗って/乾かしたら/袋に詰めます', None), ('end', 'おめでとう/あなたは/ゴム風船を作りました', None), ('gag', 'なお/ゴム手袋も/ほぼ同じ方法で/作られます', None)]
READ={' 漬けて': 'つけて', ' 剥がす': 'はがす', '薄すぎ': 'うすすぎ', '弱点': 'じゃくてん', '型': 'かた', '膜': 'まく'}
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
