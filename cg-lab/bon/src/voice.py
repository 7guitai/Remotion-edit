import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', 'チョコで/お酒を包めば/それはもう/ウイスキーボンボンです', None), ('wrap', 'でも/お酒は液体なので/包む前に/流れていきます', None), ('freeze', 'そこで/凍らせようとしても/お酒は/なかなか凍りません', None), ('inject', 'かといって/注射器で入れると/穴から/漏れてきます', None), ('idea', 'それなら/お酒に/自分で/殻を作ってもらいます', None), ('powder', 'まず/でんぷんの粉に/型を押して/くぼみを作ります', None), ('syrup', '次に/砂糖を煮詰めて/お酒と/混ぜます', None), ('pour', 'そこへ/甘いお酒を/そっと/流し込みます', None), ('cover', 'さらに/上からも/粉をかけて/埋めてしまいます', None), ('crystal', 'すると/溶けきれない砂糖が/外側から/固まっていきます', None), ('thin', 'ところが/上だけ/殻が薄くて/すぐに割れます', None), ('flip', 'だから/四時間ほどで/そっと/ひっくり返します', None), ('day', '丸一日待つと/砂糖の殻の中に/お酒が/閉じ込められます', None), ('reveal', 'お酒は/入れたんじゃなくて/自分で殻を作ったんです', None), ('choco', 'あとは/粉を払って/チョコを/かけるだけです', None), ('end', 'おめでとう/あなたは/ウイスキーボンボンを作りました', None), ('gag', 'なお/食べたら/運転はできません', None)]
READ={'お酒': 'おさけ', '包': 'つつ', '液体': 'えきたい', '前に': 'まえに', '流れて': 'ながれて', '流し込': 'ながしこ', '凍': 'こお', '注射器': 'ちゅうしゃき', '入れ': 'いれ', '穴': 'あな', '漏れ': 'もれ', '自分': 'じぶん', '殻': 'から', '作': 'つく', '砂糖': 'さとう', '煮詰めて': 'につめて', '混ぜ': 'まぜ', '次に': 'つぎに', '粉': 'こな', '型を押して': 'かたをおして', '甘い': 'あまい', '上から': 'うえから', '上だけ': 'うえだけ', '埋めて': 'うめて', '溶けきれ': 'とけきれ', '外側': 'そとがわ', '固まって': 'かたまって', '薄くて': 'うすくて', '割れ': 'われ', '四時間': 'よじかん', '返し': 'かえし', '丸一日待つ': 'まるいちにちまつ', '中に': 'なかに', '閉じ込め': 'とじこめ', '払って': 'はらって', '食べたら': 'たべたら', '運転': 'うんてん'}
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
