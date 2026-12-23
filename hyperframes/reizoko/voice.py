import json,urllib.request,urllib.parse,wave,numpy as np,subprocess
VV='http://127.0.0.1:50021';Z,T,G,N2=3,2,2,2;M='morph';O='old'
# (声, 速さ, 高さ, 抑揚, 読み, 前の間, 後の間, 字幕, 字幕の縁色)
B,R,PK,GR,PU='#1c3fa8','#d01818','#c2187a','#0c7a3e','#5a2aa0'
K,E='#0c7a3e','#c2187a'
L=[
(Z,1.36,0,1.25,'うちの母、俺が帰省するたび、冷蔵庫が、からなんだが。',0,.3,'うちの母、俺が\n帰省するたび/冷蔵庫が\n空なんだが',B),
(Z,1.36,0,1.2,'一人暮らし、8年目。去年までは、好物だらけ。',.02,.15,'一人暮らし8年目/去年までは\n好物だらけ',B),
(Z,1.34,0,1.3,'甘口カレー、少し、残しただけだろ？',.02,.3,'甘口カレー\n少し残しただけだろ？',K),
(Z,1.34,0,1.2,'今年5月の、帰省。',.02,.1,'今年5月の帰省',B),
(Z,1.28,0,1.2,'開けた冷蔵庫は、マヨと、氷だけ。',.05,.45,'開けた冷蔵庫は/マヨと氷だけ',B),
(Z,1.34,0,1.5,'無人島かよ！',.02,.3,'無人島かよ！',R),
(T,1.2,0,1.25,'はい、狩りに行ってきな。',.05,.2,'はい\n狩りに行ってきな',E),
(Z,1.32,0,1.2,'笑顔で、エコバッグ。',.02,.35,'笑顔で\nエコバッグ',B),
(Z,1.28,0,1.2,'8月。今度は、氷だけ。',.05,.4,'8月/今度は氷だけ',B),
(Z,1.38,0,1.45,'マヨすら、消えた！南極かよ！',.02,.3,'マヨすら消えた！/南極かよ！',R),
(T,1.2,0,1.25,'はい、現地調達で。',.05,.3,'はい\n現地調達で',E),
(Z,1.3,0,1.2,'ただ、変なことがあった。',.02,.2,'ただ\n変なことがあった',PU),
(Z,1.36,0,1.25,'レシートだけ、鑑定士みたいに、ガン見する。',.02,.2,'レシートだけ/鑑定士みたいに\nガン見する',B),
(T,1.1,0,1.2,'ふむ。なるほど。',.05,.25,'ふむ……/なるほど',E),
(Z,1.34,0,1.35,'経理部長かよ。',.02,.45,'経理部長かよ',R),
(Z,1.28,0,1.2,'迎えた、年末年始。',.02,.15,'迎えた\n年末年始',B),
(Z,1.2,0,1.2,'冷蔵庫は、ついに、完全な、無。',.05,.75,'冷蔵庫は/ついに\n完全な無',B),
(Z,1.28,0,1.15,'つい、本音が出た。',.02,.2,'つい、本音が出た',PU),
(Z,1.18,0,1.2,'俺が帰るの、迷惑なの？',.1,.6,'俺が帰るの/迷惑なの？',K),
(T,1.0,0,1.05,'そんなこと、ないよ。',.35,.7,'……そんなこと\nないよ',E),
(Z,1.32,0,1.15,'気まずくて、買い出しのあと、夕飯を作ろうとした。',.02,.2,'気まずくて/買い出しのあと\n夕飯を作ろうとした',B),
(Z,1.28,0,1.15,'母の、レシピノートを開いた。',.02,.3,'母の\nレシピノートを開いた',B),
(Z,1.26,0,1.15,'5月と8月のレシートが、貼ってある。',.05,.35,'5月と8月の\nレシートが貼ってある',B),
(Z,1.22,0,1.1,'その下に、母の字で、メモ。',.05,.35,'その下に\n母の字でメモ',B),
(T,1.1,0,1.1,'去年の甘口カレー、残ってた。',.1,.4,'去年の甘口カレー\n残ってた',E),
(T,1.12,0,1.1,'5月、辛口カレーと、ピーマン。',.05,.3,'5月、辛口カレーと\nピーマン',E),
(T,1.12,0,1.1,'8月、わさびと、ブラックコーヒー。',.05,.45,'8月、わさびと\nブラック珈琲',E),
(T,1.04,0,1.05,'私の記憶、8年前で、止まってた。',.15,.6,'私の記憶\n8年前で止まってた',E),
(T,1.0,0,1.05,'今のケンタ、覚え直す。',.15,3.3,'今のケンタ\n覚え直す',E),
(Z,1.3,0,1.2,'そして翌月、母が、俺の部屋に来た。',.05,.2,'そして翌月/母が俺の部屋に来た',B),
(Z,1.28,0,1.2,'開けた冷蔵庫は、マヨと、氷だけ。',.05,.45,'開けた冷蔵庫は/マヨと氷だけ',B),
(T,1.15,0,1.35,'えっ？',.02,.3,'えっ……？',E),
(Z,1.24,0,1.25,'はい、狩りに行ってきな。',.05,.35,'はい\n狩りに行ってきな',K),
(T,1.2,0,1.45,'無人島かよ！',.35,1.5,'……無人島かよ！',E)]
SR=48000;V=[];t=.0;pcm=[]
for i,(s,sp,pi,it,x,pre,post,cap,col) in enumerate(L):
    sp=round(sp*(1.06),3);post*=.85
    s0=s;s={'morph':3,'old':2}.get(s,s)
    q=json.load(urllib.request.urlopen(urllib.request.Request(f'{VV}/audio_query?text={urllib.parse.quote(x)}&speaker={s}',method='POST')))
    q.update(speedScale=sp,pitchScale=pi,intonationScale=it,prePhonemeLength=.02,postPhonemeLength=.04,outputSamplingRate=SR,pauseLengthScale=1.0 if 17<=i<=28 else .7)
    b=urllib.request.urlopen(urllib.request.Request((f'{VV}/synthesis_morphing?base_speaker=3&target_speaker=76&morph_rate=0.45' if s0==M else f'{VV}/synthesis?speaker={s}'),data=json.dumps(q).encode(),headers={'Content-Type':'application/json'},method='POST')).read()
    open(f'wv/{i:02d}.wav','wb').write(b);w=wave.open(f'wv/{i:02d}.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    if s0 in(O,M): r0=.93 if s0==O else .95;a=np.interp(np.arange(0,len(a),r0),np.arange(len(a)),a).astype(np.float32);q['speedScale']=sp=sp*r0  # 声の太さごと少し下げる
    r=np.sqrt((a[np.abs(a)>.02]**2).mean());a=np.clip(a*.16/r,-.95,.95);np.save(f'wv/{i:02d}.npy',a);d=len(a)/SR
    # 読点・句点の位置で字幕を切り替える
    mor=[];tt=q['prePhonemeLength']/sp
    for ap in q['accent_phrases']:
        for m in ap['moras']: tt+=((m['consonant_length'] or 0)+m['vowel_length'])/sp
        if ap['pause_mora']: mor.append(tt+ap['pause_mora']['vowel_length']*q['pauseLengthScale']/sp); tt=mor[-1]
    n=cap.count('/');brk=[]
    if n:
        ch=cap.replace('\n','').split('/');ln=[len(c)+.5 for c in ch];tot=sum(ln);ac=0
        for c in ln[:-1]:
            ac+=c;e=d*ac/tot;near=min(mor,key=lambda m:abs(m-e)) if mor else e;brk.append(near if abs(near-e)<.6 else e)
        if len(mor)==n: brk=mor[:]
        if cap[0]=='/': brk=[-.05]
    V.append(dict(i=i,t=round(t+pre,3),d=round(d,3),s=round(t,3),b=[round(x,3) for x in brk],cap=cap,c=col,k=q['kana'],sp=s,e=[round(float(min(1,np.sqrt((a[j:j+1600]**2).mean())/.2)),2) for j in range(0,len(a),1600)]));t=t+pre+d+post
json.dump(V,open('lines.json','w'),ensure_ascii=False);open('lines.js','w').write('const V='+json.dumps(V,ensure_ascii=False)+',END='+str(round(t,2))+';')
print(round(t,2))
for v in V: print(v['i'],v['s'],v['d'],v['b'],v['k'])
