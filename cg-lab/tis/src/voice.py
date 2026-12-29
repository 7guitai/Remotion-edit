import json,urllib.request,urllib.parse,wave,re,sys
SP=30
# (shot, caption chunks separated by /, reading override)
L=[('hook', 'くしゃみが/出そうなのに/次の1枚が/出てきません', None), ('stack', 'ただの紙を/平らに/重ねただけだと/1枚取るたび/指で掘ることになります', None), ('roll', 'そこで/巻いた紙を箱に入れると/引くたびに/止まらず出てきます', None), ('fold', 'それなら/1枚ずつ/半分に折って/重ねてみます', None), ('hide', 'ところが/取ったあとは/次の1枚が/箱の中に隠れたままです', None), ('glue', 'かといって/のりでつなぐと/引いた瞬間/まん中でビリッと破れます', None), ('inter', 'そこで/折った紙の半分を/次の紙の間に/はさみ込みます', None), ('zig', 'こうして/互い違いに/かみ合わせて/どんどん重ねます', None), ('pop', 'すると/1枚引くと/次の紙の半分が/ふわっと顔を出します', None), ('thin', 'ただ/紙1枚では/薄すぎて/鼻をかむと/指が突き抜けます', None), ('ply', 'だから/薄い紙を/2枚重ねて/1組にしてあります', None), ('mach', '工場では/大きなロールから/何本も紙を流し/機械が一気に折ります', None), ('log', 'そして/長く重なった束を/箱の長さに/切り分けます', None), ('reveal', '次の1枚は/勝手に出るんじゃなくて/前の紙が連れてくるんです', None), ('box', '最後に/取り出し口に/フィルムを貼って/箱に詰めます', None), ('end', 'おめでとう/あなたは/ティッシュを作りました', None), ('gag', 'なお/最後の1組だけは/次がないので/顔を出しません', None)]
READ={' 突き抜けます': 'つきぬけます', '互い違い': 'たがいちがい', ' 隠れた': 'かくれた', ' 掘る': 'ほる'}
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
