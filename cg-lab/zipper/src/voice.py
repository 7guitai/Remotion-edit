import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[
("hook","地面に開いた/巨大な裂け目は/ファスナーがあれば/一気に閉じられます",None),
("rope","もしロープで縛ったら/一か所ずつ結ぶだけで/日が暮れてしまいます",None),
("hooks","そこで/両側にフックを並べて/順番に引っ掛けます",None),
("pop","うまくいきそうですが/少し曲がっただけで/次々と外れてしまいます",None),
("teeth","そのためフックをやめて/小さな歯を/左右半分ずつずらして並べます",None),
("bump","歯の表には出っ張り/裏にはくぼみがあり/隣どうしがぴったりはまります",None),
("name","これが/1913年に売り出された/現代のファスナーの原型です",None),
("jam","ただ問題があります/真っすぐ押しても/歯どうしがぶつかって/入りません",None),
("tilt","でも歯を斜めに傾けると/すき間が広がり/するりと入ります",None),
("slider","そこで/Y字の通り道を持つ/スライダーを作ります",None),
("run","走らせるだけで/歯が勝手に傾き/次々と噛み合います",None),
("tug","閉じた歯は/両側から引っ張っても/もう開きません",None),
("slip","ただし手を離すと/スライダーが滑って/また開いてしまいます",None),
("lock","そこで引き手に爪を付け/倒すと歯に引っ掛かり/ぴたりと止まります",None),
("end","おめでとうございます/あなたの上着と同じ/ファスナーが完成しました",None),
]
READ={"開いた":"あいた","縛ったら":"しばったら","外れて":"はずれて","歯の表":"はのおもて","歯どうし":"はどうし","噛み合い":"かみあい","引き手":"ひきて","爪":"つめ","Y字":"わいじ","1913年":"せんきゅうひゃくじゅうさんねん","裏には":"うらには","また開いて":"またひらいて","もう開き":"もうひらき","上着":"うわぎ"}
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
            pm=0.16 if c in("しかし","そこで","これが") else 0.05
            last["pause_mora"]={"text":"、","consonant":None,"consonant_length":None,"vowel":"pau","vowel_length":pm,"pitch":0}
    q["accent_phrases"]=json.loads(post("mora_data",{"speaker":SP},phr))
    # mora_data resets pause length: set again
    k=0
    for j,c in enumerate(ch[:-1]):
        e=marks[j+1]-1
        q["accent_phrases"][e]["pause_mora"]["vowel_length"]=0.2 if c in("しかし","そこで","これが","ただ問題があります") else 0.06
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
