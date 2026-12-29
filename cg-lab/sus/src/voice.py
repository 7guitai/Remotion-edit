import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '谷に/ロープを張れば/それはもう/吊り橋です', None), ('sag', 'でも/車が乗ると/ぐにゃっと曲がって/落ちてしまいます', None), ('tower', 'そこで/高い塔を二本/立てて/上から吊ります', None), ('thick', 'ただ/吊るには/太さ一メートルもある/鉄のケーブルが要ります', None), ('heavy', 'ところが/重すぎて/誰にも/持ち上げられません', None), ('sea', 'しかも/下は深い海で/足場も/作れません', None), ('heli', 'それなら/細いロープを一本/ヘリコプターで/渡してしまいます', None), ('swap', 'その端に/少し太いロープを結んで/ぐるぐる/引っ張ります', None), ('grow', 'これを繰り返すと/ロープが/どんどん/太くなります', None), ('walk', '次に/ロープに網を敷いて/空中に/歩道を作ります', None), ('wire', 'そして/細い針金を/何万本も/渡していきます', None), ('squeeze', '最後に/ぎゅっと締めると/太い一本に/なります', None), ('reveal', 'あのケーブルは/持ち上げたんじゃなくて/空中で束ねたんです', None), ('deck', 'あとは/ケーブルから/道を順番に/吊るすだけです', None), ('end', 'おめでとう/あなたは/吊り橋を作りました', None), ('gag', 'なお/風の日は/ちゃんと揺れます', None)]
READ={'谷に': 'たにに', '吊り橋': 'つりばし', '張れば': 'はれば', '車が': 'くるまが', '乗ると': 'のると', '曲がって': 'まがって', '落ちて': 'おちて', '高い塔': 'たかいとう', '二本': 'にほん', '上から': 'うえから', '吊': 'つ', '一メートル': 'いちメートル', '太さ': 'ふとさ', '要ります': 'いります', '重すぎ': 'おもすぎ', '誰にも': 'だれにも', '持ち上げ': 'もちあげ', '下は': 'したは', '深い海': 'ふかいうみ', '足場': 'あしば', '作れ': 'つくれ', '作り': 'つくり', '細い': 'ほそい', '一本': 'いっぽん', '渡して': 'わたして', '少し太い': 'すこしふとい', '太い': 'ふとい', '太く': 'ふとく', '引っ張': 'ひっぱ', '繰り返す': 'くりかえす', '網を敷いて': 'あみをしいて', '空中': 'くうちゅう', '歩道': 'ほどう', '針金': 'はりがね', '何万本': 'なんまんぼん', '最後': 'さいご', '締める': 'しめる', '束ねた': 'たばねた', '道を': 'みちを', '順番': 'じゅんばん', '風の日': 'かぜのひ', '揺れ': 'ゆれ'}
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
