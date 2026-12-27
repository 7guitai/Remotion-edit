import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '小麦粉の生地に/穴をあければ/それはもう/マカロニです', None), ('poke', 'でも/一個ずつ棒を刺していたら/日が暮れます', None), ('solid', 'そこで/丸い穴から/生地を押し出せば/一気に作れます', None), ('full', 'ところが/これだと/中までぎっしり/ただの太い麺です', None), ('pin', 'それなら/穴の真ん中に/ピンを置けば/そこだけ空洞になります', None), ('who', 'でも/そのピン/誰が持ってるんですか', None), ('fly', '宙に浮かせると/生地に押されて/飛んでいきます', None), ('legs', 'だから/金型の奥から/足を伸ばして/ピンを支えます', None), ('split', 'ただ/足にぶつかった生地は/三つに/割れてしまいます', None), ('fuse', 'ところが/出口に向かって/ぎゅっと絞られると/もう一度くっつくんです', None), ('reveal', 'マカロニの穴は/あけたんじゃなくて/最初から空いてるんです', None), ('curve', 'さらに/片側だけ速く流すと/勝手に/曲がって出てきます', None), ('cut', 'あとは/出てきたそばから/カッターで/切り落とします', None), ('dry', '最後に/ゆっくり乾かして/カチカチにします', None), ('end', 'おめでとう/あなたは/マカロニを作りました', None), ('gag', 'なお/フォークの先にはめるのは/全員やります', None)]
READ={'小麦粉': 'こむぎこ', '生地': 'きじ', '穴': 'あな', '一個': 'いっこ', '棒': 'ぼう', '刺して': 'さして', '日が暮れ': 'ひがくれ', '丸い': 'まるい', '押し出': 'おしだ', '一気': 'いっき', '作れ': 'つくれ', '作り': 'つくり', '中まで': 'なかまで', '太い麺': 'ふといめん', '真ん中': 'まんなか', '置けば': 'おけば', '空洞': 'くうどう', '誰が': 'だれが', '持って': 'もって', '宙に': 'ちゅうに', '浮かせ': 'うかせ', '押され': 'おされ', '飛んで': 'とんで', '金型': 'かながた', '奥から': 'おくから', '足': 'あし', '伸ばして': 'のばして', '支え': 'ささえ', '三つ': 'みっつ', '割れて': 'われて', '出口': 'でぐち', '向かって': 'むかって', '絞ら': 'しぼら', '最初': 'さいしょ', '空いてる': 'あいてる', '片側': 'かたがわ', '速く流す': 'はやくながす', '勝手': 'かって', '曲がって': 'まがって', '出てき': 'でてき', '刃で': 'はで', '切り落と': 'きりおと', '最後': 'さいご', '乾か': 'かわか', '先に': 'さきに', '全員': 'ぜんいん'}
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
