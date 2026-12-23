import json,urllib.request,urllib.parse,wave,numpy as np,subprocess
VV='http://127.0.0.1:50021';Z,T,G,N2=3,7,2,6;M='morph';O='old'
# (声, 速さ, 高さ, 抑揚, 読み, 前の間, 後の間, 字幕, 字幕の縁色)
B,R,PK,GR,PU='#1c3fa8','#d01818','#c2187a','#0c7a3e','#5a2aa0'
K,E='#0c7a3e','#c2187a'
L=[
(Z,1.4,0,1.25,'ばあちゃんから毎晩9時に、間違い電話がくる。',0,.12,'ばあちゃんから\n毎晩9時に/間違い電話がくる',B),
(Z,1.35,.01,1.3,'もしもし？',.02,.12,'もしもし？',K),
(N2,1.18,0,1.35,'あら。間違えたわ。',.05,.45,'あら/間違えたわ',E),
(Z,1.38,0,1.25,'これが、もう3年。',.02,.12,'これが\nもう3年',B),
(Z,1.38,.01,1.4,'ばあちゃん、誰にかけてんだよ！',.02,.12,'ばあちゃん/誰にかけてんだよ！',K),
(N2,1.3,.02,1.5,'すっ、寿司屋よ！',.12,.12,'……す、寿司屋よ！',E),
(Z,1.42,0,1.3,'毎晩、寿司とる気か。',.02,.2,'毎晩\n寿司とる気か',B),
(Z,1.42,0,1.2,'俺がかぜひいた次の日、みかんが10キロ届いた。',.02,.1,'俺が風邪ひいた\n次の日/みかんが\n10キロ届いた',B),
(N2,1.25,0,1.35,'送り先、間違えたわ。',.02,.15,'送り先\n間違えたわ',E),
(Z,1.42,0,1.2,'昇進した次の日は、赤飯が、山盛り。',.02,.1,'昇進した\n次の日は/赤飯が山盛り',B),
(N2,1.25,0,1.35,'量を、間違えたわ。',.02,.2,'量を\n間違えたわ',E),
(Z,1.32,0,1.25,'俺、どっちも、言ってないんだけど。',.05,.4,'俺、どっちも/言ってないんだけど',K),
(Z,1.32,0,1.15,'ところが先週。9時になっても、電話が鳴らない。',.05,.35,'ところが先週/9時になっても\n電話が鳴らない',B),
(Z,1.32,0,1.15,'かけても、出ない。',.05,.3,'かけても\n出ない',B),
(Z,1.4,0,1.2,'気づいたら、車で2時間、走ってた。',.02,.15,'気づいたら/車で2時間\n走ってた',B),
(Z,1.3,.02,1.5,'ばあちゃん！',.02,.35,'ばあちゃん！',K),
(T,1.12,0,1.15,'ごめん。ぎっくり腰で。',.05,.2,'……ごめん/ぎっくり腰で',E),
(T,1.12,0,1.15,'今日はまだ、間違えてないの。',.05,.45,'今日はまだ/間違えてないの',E),
(Z,1.3,0,1.15,'力が抜けて、電話を見て、固まった。',.05,.3,'力が抜けて/電話を見て/固まった',B),
(Z,1.25,0,1.15,'登録は、1件だけ。俺だ。',.05,.35,'登録は\n1件だけ/……俺だ',PU),
(Z,1.2,0,1.1,'間違えようが、なかった。',.05,.45,'間違えようが\nなかった',PU),
(Z,1.28,0,1.1,'となりに、古いノート。',.05,.25,'隣に\n古いノート',B),
(T,1.12,0,1.1,'声、元気。声、鼻声。みかん送る。声、うれしそう。赤飯炊く。',.1,.5,'声、元気/声、鼻声\nみかん送る/声、うれしそう\n赤飯炊く',E),
(Z,1.2,0,1.15,'なんで、間違いなんて言うんだよ。',.05,.3,'なんで/間違いなんて\n言うんだよ',K),
(T,1.12,0,1.1,'だってあんた、言ったじゃない。',.05,.2,'だってあんた\n言ったじゃない',E),
(Z,1.35,.02,1.5,'用がないなら、かけてくんな！',.05,.45,'用がないなら/かけてくんな！',R),
(Z,1.15,0,1.05,'3年前の、俺だった。',.1,.5,'3年前の\n俺だった',PU),
(Z,1.25,0,1.1,'次の夜9時。俺から、かけた。',.05,.25,'次の夜9時/俺からかけた',B),
(T,1.2,0,1.2,'もしもし？',.1,.3,'もしもし？',E),
(Z,1.1,0,1.1,'ごめん、間違えた。',.35,.6,'……ごめん/間違えた',K),
(Z,1.25,0,1.1,'その日のノートに、こうあった。',.05,.3,'その日のノートに/こうあった',B),
(T,1.05,0,1.05,'声、泣いてる。',.15,2.3,'声、泣いてる',E),
(Z,1.32,0,1.2,'今は毎晩9時、ふたり同時に間違えるから、',.05,.1,'今は毎晩9時/ふたり同時に\n間違えるから',B),
(Z,1.22,0,1.25,'ずっと、はなしちゅうだ。',.1,1.0,'ずっと\n話し中だ',B),
(N2,1.25,0,1.4,'間違えて、チャンネル登録しても、いいのよ？',.02,.4,'間違えて/チャンネル登録しても\nいいのよ？',E)]
SR=48000;V=[];t=.0;pcm=[]
for i,(s,sp,pi,it,x,pre,post,cap,col) in enumerate(L):
    sp=round(sp*(1.12 if i==22 else 1.08),3);post*=.85
    s0=s;s={'morph':3,'old':2}.get(s,s)
    q=json.load(urllib.request.urlopen(urllib.request.Request(f'{VV}/audio_query?text={urllib.parse.quote(x)}&speaker={s}',method='POST')))
    q.update(speedScale=sp,pitchScale=pi,intonationScale=it,prePhonemeLength=.02,postPhonemeLength=.04,outputSamplingRate=SR,pauseLengthScale=1.0 if i>=16 and i not in(25,34) else .7)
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
