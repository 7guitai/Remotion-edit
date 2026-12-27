import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', 'アルミの板を丸めて/底とふたを付ければ/それはもう/アルミ缶です', None), ('leak', 'でも/つなぎ目だらけだと/炭酸の力で/漏れやすくなります', None), ('cup', 'そこで/丸く切った板を/型に押し込むと/コップになります', None), ('short', 'ところが/これだと/背が低くて/壁も分厚いままです', None), ('iron', 'だから/狭い輪っかに通して/壁をしごくと/ぐんぐん伸びます', None), ('thin', '壁の薄いところは/たった0.1ミリ/ほぼコピー用紙です', None), ('reveal', '缶の底と壁は/くっつけたんじゃなくて/一枚の板なんです', None), ('bulge', 'でも/炭酸を入れると/平らな底が/ボコッと膨らみます', None), ('dome', 'それなら/先に底を/内側へへこませて/押し返します', None), ('lid', 'ただ/ふたは壁より/ずっと分厚くて/お金がかかります', None), ('neck', 'だから/缶の首を細くして/ふたを小さくします', None), ('fold', '最後に/缶とふたの端を/一緒に巻き込んで/押し潰します', None), ('fold2', '溶接したんじゃなくて/折り紙みたいに/折ってあるんです', None), ('end', 'おめでとう/あなたは/アルミ缶を作りました', None), ('gag', 'なお/飲み終わると/片手で潰れます', None)]
READ={'板': 'いた', '丸めて': 'まるめて', '底': 'そこ', '付ければ': 'つければ', 'アルミ缶': 'アルミかん', 'つなぎ目': 'つなぎめ', '炭酸': 'たんさん', '力で': 'ちからで', '漏れて': 'もれて', '丸く': 'まるく', '切った': 'きった', '型に': 'かたに', '押し込む': 'おしこむ', '背が低': 'せがひく', '壁': 'かべ', '分厚': 'ぶあつ', '薄い': 'うすい', '狭い': 'せまい', '輪っか': 'わっか', '通して': 'とおして', '伸び': 'のび', '厚さ': 'あつさ', '0.1ミリ': 'れいてんいちみり', '用紙': 'ようし', '缶の': 'かんの', '一枚': 'いちまい', '入れる': 'いれる', '平ら': 'たいら', '膨らみ': 'ふくらみ', '先に': 'さきに', '内側': 'うちがわ', '押し返し': 'おしかえし', 'お金': 'おかね', '首を': 'くびを', '細くして': 'ほそくして', '小さく': 'ちいさく', '最後': 'さいご', '缶と': 'かんと', '端を': 'はしを', '一緒': 'いっしょ', '巻き込んで': 'まきこんで', '押し潰し': 'おしつぶし', '溶接': 'ようせつ', '折り紙': 'おりがみ', '折って': 'おって', '飲み終わる': 'のみおわる', '片手': 'かたて', '潰れ': 'つぶれ', '作り': 'つくり'}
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
