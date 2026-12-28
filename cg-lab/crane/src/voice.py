import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '鉄骨を/上へ上へと積めば/それはもう/超高層ビルです', None), ('low', 'でも/地上のクレーンだと/すぐに/届かなくなります', None), ('inb', 'そこで/クレーンを/ビルの中に/立ててしまいます', None), ('bury', 'ところが/ビルが伸びると/クレーンが/埋もれてしまいます', None), ('grab', 'それなら/クレーンの体を/一番上の階に/つかまらせます', None), ('leg', 'そして/自分の足を/ぐいっと/上の階へ引き上げます', None), ('climb', '足を固定したら/今度は体が/柱を/よじ登ります', None), ('rep', 'これを繰り返すと/ビルと一緒に/どこまでも登れます', None), ('left', 'ただ/ビルが完成すると/クレーンだけ/屋上に取り残されます', None), ('mid', 'だから/大きいクレーンで/中くらいのクレーンを/組み立てます', None), ('eat', 'そして/中くらいのが/大きいのをばらして/地上へ降ろします', None), ('small', '次に/中くらいのが/小さいのを組み立てて/自分もばらされます', None), ('reveal', '屋上のクレーンは/降りたんじゃなくて/どんどん小さくなったんです', None), ('lift', '最後の一台は/手でばらして/エレベーターで/降ろします', None), ('end', 'おめでとう/あなたは/超高層ビルを作りました', None), ('gag', 'なお/運転手は毎朝/はしごで出勤します', None)]
READ={'鉄骨': 'てっこつ', '上へ上へ': 'うえへうえへ', '積めば': 'つめば', '超高層': 'ちょうこうそう', '地上': 'ちじょう', '届かなく': 'とどかなく', '中に': 'なかに', '伸びる': 'のびる', '埋もれて': 'うもれて', '体を': 'からだを', '体が': 'からだが', '一番上': 'いちばんうえ', '階に': 'かいに', '上の階': 'うえのかい', '自分の足': 'じぶんのあし', '足を': 'あしを', '引き上げ': 'ひきあげ', '固定': 'こてい', '今度': 'こんど', '柱を': 'はしらを', '登り': 'のぼり', '登れ': 'のぼれ', '繰り返す': 'くりかえす', '一緒': 'いっしょ', '完成': 'かんせい', '屋上': 'おくじょう', '取り残': 'とりのこ', '大きい': 'おおきい', '中くらい': 'ちゅうくらい', '組み立て': 'くみたて', '降ろし': 'おろし', '降りた': 'おりた', '小さい': 'ちいさい', '小さく': 'ちいさく', '最後': 'さいご', '一台': 'いちだい', '手で': 'てで', '運転手': 'うんてんしゅ', '毎朝': 'まいあさ', '出勤': 'しゅっきん', '作り': 'つくり'}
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
        q["accent_phrases"][e]["pause_mora"]["vowel_length"]=0.2 if c in("そこで","ところが","それなら","でも","ただ","だから","そう","なお","すると","さらに","しかも","まず","次に","最後に","これを","かといって") else 0.06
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
