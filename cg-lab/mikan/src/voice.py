import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '剥いたみかんを/甘い汁に漬ければ/それはもう/みかんの缶詰です', None), ('skin', 'でも/薄皮が残っていると/口の中が/モサモサします', None), ('hand', 'そこで/一房ずつ手で剥くと/実が破れて/ぐちゃぐちゃです', None), ('many', 'しかも/それを/何万缶も/作ります', None), ('idea', 'それなら/薄皮だけ/溶かしてしまいましょう', None), ('outer', 'まず/お湯で外の皮を緩めて/ローラーで/巻き取ります', None), ('part', '次に/水の勢いで揺らして/一房ずつ/ばらばらにします', None), ('glue', '薄皮は/ペクチンという糊で/くっついています', None), ('acid', 'だから/薄い塩酸に漬けて/糊を緩めます', None), ('alk', 'さらに/薄いアルカリに漬けると/薄皮だけが/溶けて剥がれます', None), ('reveal', '缶詰のみかんは/剥いたんじゃなくて/溶かしてあったんです', None), ('fear', 'でも/塩酸に漬けて/食べても大丈夫なんですか', None), ('wash', 'だから/そのあと一時間近く/水で洗って/薬を全部流します', None), ('can', '最後に/甘い汁と一緒に詰めて/ふたをして/缶ごと温めます', None), ('end', 'おめでとう/あなたは/みかんの缶詰を作りました', None), ('gag', 'なお/一番大変なのは/缶切りを探すことです', None)]
READ={'剥いた': 'むいた', '剥く': 'むく', '甘い汁': 'あまいしる', '漬けて': 'つけて', '漬ければ': 'つければ', '漬ける': 'つける', '缶詰': 'かんづめ', '薄皮': 'うすかわ', '残って': 'のこって', '口の中': 'くちのなか', '一房': 'ひとふさ', '手で': 'てで', '実が': 'みが', '破れて': 'やぶれて', '何万缶': 'なんまんかん', '作り': 'つくり', '溶かし': 'とかし', '溶けて': 'とけて', '剥がれ': 'はがれ', 'お湯': 'おゆ', '外の皮': 'そとのかわ', '緩め': 'ゆるめ', '巻き取り': 'まきとり', '次に': 'つぎに', '水の勢い': 'みずのいきおい', '揺らして': 'ゆらして', '糊': 'のり', '薄い塩酸': 'うすいえんさん', '塩酸': 'えんさん', '薄いアル': 'うすいアル', '食べて': 'たべて', '大丈夫': 'だいじょうぶ', '一時間': 'いちじかん', '近く': 'ちかく', '水で': 'みずで', '洗って': 'あらって', '薬を': 'くすりを', '全部': 'ぜんぶ', '流し': 'ながし', '最後': 'さいご', '一緒': 'いっしょ', '詰めて': 'つめて', '缶ごと': 'かんごと', '温め': 'あたため', '一番': 'いちばん', '大変': 'たいへん', '缶切り': 'かんきり', '探す': 'さがす'}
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
