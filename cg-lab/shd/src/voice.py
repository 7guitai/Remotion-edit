import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', '地面に/横穴を掘れば/それはもう/地下鉄のトンネルです', None), ('fall', 'でも/掘ったそばから/天井が/崩れてきます', None), ('road', 'かといって/上から掘ると/道路が/工事だらけです', None), ('pit', 'そこで/まず縦穴を掘って/巨大な機械を/降ろします', None), ('shell', 'この機械は/鉄の筒でできていて/まわりの土を/支えます', None), ('face', 'そして/前の円盤を/ぐるぐる回して/土を削ります', None), ('stuck', 'ところが/前に進もうにも/つかまる所が/ありません', None), ('ring', 'それなら/機械のお尻で/コンクリートの壁を/輪に組みます', None), ('push', 'そして/その壁を/うしろへ押して/前に進みます', None), ('rep', '押しながら掘って/壁を組むのを/繰り返すと/トンネルが伸びていきます', None), ('goal', 'ただ/ゴールに着くと/困ったことに/なります', None), ('back', 'うしろは/自分で作った壁が/機械より細くて/戻れません', None), ('strip', 'だから/中身だけを/ばらして/運び出します', None), ('reveal', '機械は/帰ったんじゃなくて/トンネルの壁になったんです', None), ('rail', 'あとは/線路を敷いて/電車を/走らせます', None), ('end', 'おめでとう/あなたは/地下鉄のトンネルを作りました', None), ('gag', 'なお/機械の片道切符は/ものすごく高いです', None)]
READ={'地面': 'じめん', '横穴': 'よこあな', '縦穴': 'たてあな', '掘': 'ほ', '地下鉄': 'ちかてつ', '天井': 'てんじょう', '崩れ': 'くずれ', '上から': 'うえから', '道路': 'どうろ', '通れ': 'とおれ', '巨大': 'きょだい', '機械': 'きかい', '降ろし': 'おろし', '鉄の筒': 'てつのつつ', '工事': 'こうじ', '支え': 'ささえ', '壁を組': 'かべをく', '土が': 'つちが', '土を': 'つちを', '平気': 'へいき', '前の円盤': 'まえのえんばん', '回して': 'まわして', '削り': 'けずり', '前に': 'まえに', '進': 'すす', '所が': 'ところが', 'お尻': 'おしり', '壁を': 'かべを', '壁が': 'かべが', '壁に': 'かべに', '輪に組み': 'わにくみ', '組む': 'くむ', '押': 'お', '繰り返す': 'くりかえす', '伸びて': 'のびて', '着くと': 'つくと', '困った': 'こまった', '自分': 'じぶん', '作った': 'つくった', '作り': 'つくり', '細くて': 'ほそくて', '戻れ': 'もどれ', '中身': 'なかみ', '運び出': 'はこびだ', '帰った': 'かえった', '線路': 'せんろ', '敷いて': 'しいて', '電車': 'でんしゃ', '走ら': 'はしら', '片道切符': 'かたみちきっぷ', '高い': 'たかい'}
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
