import json,urllib.request,urllib.parse,wave,numpy as np,subprocess
VV='http://127.0.0.1:50021';Z,T,G,N2=3,7,2,6;M='morph';O='old'
# (声, 速さ, 高さ, 抑揚, 読み, 前の間, 後の間, 字幕, 字幕の縁色)
B,R,PK,GR,PU='#1c3fa8','#d01818','#c2187a','#0c7a3e','#5a2aa0'
L=[
(Z,1.42,0,1.25,'じっかの柱に、なぞの線が20本。',0,.1,'実家の柱に/謎の線が20本',B),
(Z,1.42,0,1.25,'しかも、毎年さがってる。',0,.1,'しかも毎年/下がってる',B),
(Z,1.35,-.02,1.3,'怖すぎるだろ。',0,.25,'怖すぎるだろ',PU),
(Z,1.42,0,1.2,'うちの母ちゃんは昔から、身長測定ガチぜいだった。',0,.05,'うちの母ちゃんは\n昔から/身長測定\nガチ勢だった',B),
(N2,1.35,.02,1.5,'動くな！かかとつけろ！',.02,.2,'動くな！/かかとつけろ！',R),
(Z,1.42,0,1.2,'5歳の俺が、こっそり背伸びすると、',0,.05,'5歳の俺が/こっそり背伸びすると',B),
(N2,1.35,.02,1.5,'かかと浮いてる！失格！',.02,.3,'かかと浮いてる！/失格！',R),
(Z,1.42,0,1.2,'反抗期は、逃げたけど、',0,.02,'反抗期は\n逃げたけど',B),
(Z,1.42,0,1.2,'15で母ちゃんを抜いて、18で、家を出た。',0,.22,'15で\n母ちゃんを抜いて/18で家を出た',B),
(G,1.3,0,1.45,'あんた、また大きくなったねえ！',.02,.1,'あんた/また大きくなったねえ！',PK),
(Z,1.42,0,1.35,'もう伸びてねえよ。いいとしだぞ！',.02,.1,'もう伸びてねえよ/いい歳だぞ！',GR),
(G,1.25,-.02,1.45,'いーや、大きくなった！',.02,.12,'いーや/大きくなった！',PK),
(Z,1.42,0,1.2,'帰るたびにこれ。適当だなあって、笑ってた。',0,.4,'帰るたびに\nこれ/適当だなあって\n笑ってた',B),
(Z,1.35,0,1.15,'で、今年見つけた、なぞの20本。',.05,.15,'で、今年見つけた/謎の20本',B),
(Z,1.27,0,1.1,'横の日付は、全部、俺の誕生日だった。',.05,.5,'横の日付は/全部俺の誕生日だった',PU),
(Z,1.3,0,1.1,'母ちゃん、これ、なに？',.05,.12,'母ちゃん/これ、何？',GR),
(O,1.12,-.05,1.3,'ああ、それ。母ちゃんの身長。',.05,.15,'ああ、それ/母ちゃんの身長',PK),
(O,1.05,-.05,1.35,'あんたがいないと、柱がさみしそうでね。',.05,.65,'あんたがいないと/柱がさみしそうでね',PK),
(Z,1.18,-.03,1.15,'158センチが、152センチになってた。',.05,.35,'158センチが/152センチになってた',B),
(M,1.05,-.04,1.45,'俺が、大きくなったんじゃない。',.35,.45,'俺が\n大きくなったんじゃない',PU),
(M,.93,-.05,1.6,'母ちゃんが、小さくなってたんだ。',.35,.9,'母ちゃんが/小さくなってたんだ',PU),
(M,1.02,-.03,1.5,'母ちゃん。動くな。かかとつけろ。',.05,.25,'母ちゃん/動くな/かかとつけろ',GR),
(O,1.15,-.03,1.6,'ええっ？',.02,.35,'ええっ！？',PK),
(Z,1.3,0,1.1,'21本目の線は、俺が引いた。',.05,.5,'21本目の線は/俺が引いた',B),
(Z,1.3,.01,1.3,'あれ？去年より、3センチ高い。',.1,.45,'あれ？/去年より\n3センチ高い',B),
(Z,1.15,-.01,1.45,'母ちゃん。かかと浮いてる。',.05,.55,'母ちゃん/かかと浮いてる',GR),
(O,1.1,-.03,1.6,'バレた？',.1,.35,'……バレた？',PK),
(T,1.25,.02,1.5,'失格！',.02,1.0,'失格！',R),
(O,1.35,-.02,1.45,'背伸びした人は、チャンネル登録してね！',.05,.3,'背伸びした人は/チャンネル登録してね♪',PK)]
SR=48000;V=[];t=.0;pcm=[]
for i,(s,sp,pi,it,x,pre,post,cap,col) in enumerate(L):
    s0=s;s={'morph':3,'old':2}.get(s,s)
    q=json.load(urllib.request.urlopen(urllib.request.Request(f'{VV}/audio_query?text={urllib.parse.quote(x)}&speaker={s}',method='POST')))
    q.update(speedScale=sp,pitchScale=pi,intonationScale=it,prePhonemeLength=.02,postPhonemeLength=.04,outputSamplingRate=SR,pauseLengthScale=1.7 if s0==M else 1.15 if s0==O else .7)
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
    V.append(dict(i=i,t=round(t+pre,3),d=round(d,3),s=round(t,3),b=[round(x,3) for x in brk],cap=cap,c=col,k=q['kana'],sp=s,e=[round(float(min(1,np.sqrt((a[j:j+1600]**2).mean())/.2)),2) for j in range(0,len(a),1600)]));t=t+pre+d+post
json.dump(V,open('lines.json','w'),ensure_ascii=False);open('lines.js','w').write('const V='+json.dumps(V,ensure_ascii=False)+',END='+str(round(t,2))+';')
print(round(t,2))
for v in V: print(v['i'],v['s'],v['d'],v['b'],v['k'])
