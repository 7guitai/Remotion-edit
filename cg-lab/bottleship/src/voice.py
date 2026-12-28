import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '瓶に/船を入れれば/それはもう/ボトルシップです', None), ('big', 'でも/船は/瓶の口より/ずっと大きいです', None), ('cutb', 'そこで/瓶の底を切って/入れてみると/つなぎ目が丸見えです', None), ('inside', 'かといって/瓶の中で/一から組み立てると/気が遠くなります', None), ('hull', 'でも/よく見ると/船の体は/瓶の口より細いんです', None), ('mast', 'じゃまなのは/高く伸びた/マストだけです', None), ('hinge', 'それなら/マストの根元を/折れるようにして/ぺたんと倒します', None), ('thread', 'さらに/マストの先に/糸を結んで/外まで伸ばしておきます', None), ('sea', '次に/瓶の中に/青い粘土で/海を作ります', None), ('put', 'そこへ/ぺたんこの船を/そっと/差し込みます', None), ('pull', 'そして/外から糸を引くと/マストが/次々と立ち上がります', None), ('reveal', 'ボトルシップは/大きい船を入れたんじゃなくて/中で広げたんです', None), ('glue', 'あとは/糸を接着剤で止めて/余りを/切り落とします', None), ('cork', '最後に/コルクで/ふたをします', None), ('end', 'おめでとう/あなたは/ボトルシップを作りました', None), ('gag', 'なお/糸が切れると/最初からです', None)]
READ={'瓶': 'びん', '船は': 'ふねは', '船を': 'ふねを', '船の': 'ふねの', '体は': 'からだは', '底を': 'そこを', 'つなぎ目': 'つなぎめ', '丸見え': 'まるみえ', '一から': 'いちから', '組み立てる': 'くみたてる', '気が遠く': 'きがとおく', '細い': 'ほそい', '高く': 'たかく', '根元': 'ねもと', '折れる': 'おれる', '倒し': 'たおし', '糸': 'いと', '結んで': 'むすんで', '外まで': 'そとまで', '外から': 'そとから', '伸ばし': 'のばし', '伸びた': 'のびた', '青い': 'あおい', '粘土': 'ねんど', '海を': 'うみを', '差し込み': 'さしこみ', '次々': 'つぎつぎ', '立ち上が': 'たちあが', '大きい': 'おおきい', '中で': 'なかで', '広げた': 'ひろげた', '接着剤': 'せっちゃくざい', '止めて': 'とめて', '余りを': 'あまりを', '切り落': 'きりお', '最後': 'さいご', '最初': 'さいしょ', '作り': 'つくり', '入れ': 'いれ'}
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
        q["accent_phrases"][e]["pause_mora"]["vowel_length"]=0.2 if c in("そこで","ところが","それなら","でも","ただ","だから","そう","なお","すると","さらに","しかも","まず","次に","最後に","これを","かといって","そして","あとは","そこへ","その間に") else 0.06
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
