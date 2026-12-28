import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '飴に/顔を描けば/それはもう/金太郎飴です', None), ('lick', 'でも/描いた顔は/舐めると/すぐに消えます', None), ('each', 'かといって/一粒ずつ/中まで描くのは/無理があります', None), ('idea', 'それなら/顔のほうを/長い棒に/してしまいましょう', None), ('eye', 'まず/黒い飴を伸ばして/目の棒を/作ります', None), ('parts', '同じように/口も/ほっぺも髪の毛も/全部棒にします', None), ('stack', '次に/切り口が顔になるように/棒を/積み上げます', None), ('fill', 'すき間は/肌色の飴で/埋めます', None), ('wrap', 'さらに/外側を/白い飴で/ぐるっと巻きます', None), ('huge', 'ところが/できた飴は/太さ三十五センチ/重さ五十キロです', None), ('mouth', 'このままだと/どう頑張っても/口に入りません', None), ('roll', 'だから/転がしながら/引っ張って/どんどん細くします', None), ('same', 'すると/二センチまで細くしても/中の顔は/そのままです', None), ('reveal', '金太郎飴の顔は/描いたんじゃなくて/積んであるんです', None), ('cut', 'あとは/固まったら/端から/切るだけです', None), ('end', 'おめでとう/あなたは/金太郎飴を作りました', None), ('gag', 'なお/たまに/すごい顔が出ます', None)]
READ={'金太郎飴': 'きんたろうあめ', '飴': 'あめ', '顔': 'かお', '描': 'か', '舐める': 'なめる', '消えます': 'きえます', '一粒': 'ひとつぶ', '中まで': 'なかまで', '無理': 'むり', '長い棒': 'ながいぼう', '黒い': 'くろい', '伸ばして': 'のばして', '目の棒': 'めのぼう', '口も': 'くちも', '口に': 'くちに', '髪の毛': 'かみのけ', '全部棒': 'ぜんぶぼう', '切り口': 'きりくち', '棒を': 'ぼうを', '積み': 'つみ', '積んで': 'つんで', '肌色': 'はだいろ', '埋め': 'うめ', '外側': 'そとがわ', '白い': 'しろい', '巻き': 'まき', '太さ': 'ふとさ', '三十五': 'さんじゅうご', '重さ': 'おもさ', '五十': 'ごじゅう', '頑張': 'がんば', '入りません': 'はいりません', '転がし': 'ころがし', '引っ張': 'ひっぱ', '細く': 'ほそく', '二センチ': 'にセンチ', '中の': 'なかの', '固まった': 'かたまった', '端から': 'はしから', '切る': 'きる', '出ます': 'でます', '作り': 'つくり'}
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
