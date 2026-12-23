import json,urllib.request,urllib.parse,wave,numpy as np,subprocess
VV='http://127.0.0.1:50021';Z,T,G,N2=3,2,2,2;M='morph';O='old'
# (声, 速さ, 高さ, 抑揚, 読み, 前の間, 後の間, 字幕, 字幕の縁色)
B,R,PK,GR,PU='#1c3fa8','#d01818','#c2187a','#0c7a3e','#5a2aa0'
K,E='#0c7a3e','#c2187a'
L=[
(Z,1.34,0,1.1,'父の、しじゅうくにちの夜、通帳を開いた母が、固まった。',0,0.2,'父の四十九日の夜/通帳を開いた母が\n固まった',B),
(Z,1.34,0,1.1,'毎月25日、知らない女に、3万円。10年近く、続いていた。',0.02,0.3,'毎月25日/知らない女に\n3万円/10年近く\n続いていた',B),
(T,1.14,0,1.1,'ヤマシタ、メグミ。誰よ、これ。',0.1,0.3,'ヤマシタ メグミ/……誰よ、これ',E),
(Z,1.34,0,1.1,'仕事一筋で無口、趣味は庭いじり。その父に、女。',0.02,0.35,'仕事一筋で無口/趣味は庭いじり/その父に、女',B),
(Z,1.28,0,1.05,'118回、計、354万円。',0.02,0.4,'118回/計354万円',PU),
(T,1.14,0,1.05,'香典返しより先に、慰謝料ね。',0.1,0.5,'香典返しより先に/慰謝料ね',E),
(Z,1.34,0,1.1,'翌日の夕方、72歳の母は、喪服を着た。',0.02,0.25,'翌日の夕方/72歳の母は\n喪服を着た',B),
(Z,1.34,0,1.1,'父の住所録を頼りに、俺が車を出した。',0.02,0.15,'父の住所録を頼りに/俺が車を出した',B),
(T,1.16,0,1.1,'顔くらい、拝んでやるわ。',0.05,0.35,'顔くらい\n拝んでやるわ',E),
(Z,1.32,0,1.05,'駅を過ぎたあたりで、母が、黙った。',0.02,0.3,'駅を過ぎたあたりで/母が黙った',B),
(Z,1.32,0,1.05,'商店街に入ると、目を伏せた。',0.02,0.4,'商店街に入ると/目を伏せた',B),
(T,1.08,0,1.1,'ねえ。やっぱり今日は、やめない？',0.25,0.3,'……ねえ/やっぱり今日は\nやめない？',E),
(Z,1.32,0,1.15,'さっきまで、乗り込む勢いだったろ。',0.02,0.25,'さっきまで\n乗り込む勢いだったろ',K),
(Z,1.3,0,1.05,'着いたのは、古いスナック。母は、降りない。',0.02,0.3,'着いたのは\n古いスナック/母は降りない',B),
(Z,1.32,0,1.05,'開店準備のママが、出てきた。品のいい人だ。',0.02,0.2,'開店準備のママが\n出てきた/品のいい人だ',B),
(Z,1.3,0,1.05,'母を見るなり、柔らかく笑った。',0.02,0.35,'母を見るなり/柔らかく笑った',B),
(Z,1.16,0,1.1,'あら、奥さん。今日は、ドアから入るのね。',0.05,1.25,'「あら奥さん/今日は\nドアから入るのね」',R),
(Z,1.15,0,1.15,'今日は？',0.15,0.45,'……今日は？',K),
(Z,1.32,0,1.1,'10年前、母は踏み間違え、この壁に、突っ込んでいた。',0.02,0.3,'10年前/母は踏み間違え/この壁に\n突っ込んでいた',R),
(Z,1.32,0,1.05,'しかも、任意保険が、切れていた。',0.02,0.35,'しかも/任意保険が\n切れていた',B),
(T,1.08,0,1.1,'お父さんには、電柱に、こすったって、言ったの。',0.1,0.35,'お父さんには/……電柱に\nこすったって言ったの',E),
(Z,1.26,0,1.1,'電柱にしちゃ、立派な店構えだな。',0.05,0.45,'電柱にしちゃ/立派な店構えだな',K),
(Z,1.32,0,1.05,'修理代、360万。ところが、母が謝った翌日、ママから、店の保険で直る、と電話が来た。',0.02,0.2,'修理代 360万/ところが\n母が謝った翌日/ママから「店の保険で\n直る」と電話が来た',B),
(Z,1.28,0,1.05,'母はそれを、10年、信じていた。',0.02,0.45,'母はそれを\n10年信じていた',B),
(Z,1.26,0,1.05,'本当は、前の晩。父が、ひとりで、謝りに来ていた。',0.1,0.3,'本当は前の晩/父がひとりで\n謝りに来ていた',PU),
(Z,1.32,0,1.05,'ドラレコに、店ごと映っていたらしい。',0.02,0.4,'ドラレコに\n店ごと映っていたらしい',B),
(Z,1.18,0,1.05,'毎月3万、払わせてください。妻には、内緒で。',0.05,0.4,'「毎月3万\n払わせてください/妻には内緒で」',K),
(Z,1.3,0,1.05,'理由を聞かれて、父は、こう言った。',0.02,0.35,'理由を聞かれて\n父はこう言った',B),
(Z,1.1,0,1.05,'あいつ、隠せたと思って、ほっとしてるんです。そのままに、してやりたくて。',0.1,1.7,'「あいつ\n隠せたと思って/ほっとしてるんです/そのままに\nしてやりたくて」',K),
(T,1.0,0,1.0,'知ってたの。あの人。',0.2,0.9,'……知ってたの/あの人',E),
(Z,1.28,0,1.05,'残りは2回、6万円。母は黙って、財布を出した。',0.02,0.45,'残りは2回、6万円/母は黙って\n財布を出した',B),
(Z,1.26,0,1.05,'その晩、仏壇の前から、声がした。',0.05,0.35,'その晩/仏壇の前から\n声がした',B),
(T,1.0,0,1.05,'お父さん、あのね。あれ、電柱じゃ、なかったの。',0.15,0.75,'お父さん、あのね/あれ……電柱じゃ\nなかったの',E),
(Z,1.15,0,1.05,'父さん、頼む。初めて聞いた顔を、してやってくれ。',0.1,1.5,'父さん、頼む/初めて聞いた顔を\nしてやってくれ',PU),
(Z,1.2,0,1.05,'少しでも沁みたら、チャンネル登録、お願いします。',0,1.0,'少しでも沁みたら/チャンネル登録\nお願いします',B)]
SR=48000;V=[];t=.0;pcm=[]
for i,(s,sp,pi,it,x,pre,post,cap,col) in enumerate(L):
    sp=round(sp*(1.06),3);post*=.85
    s0=s;s={'morph':3,'old':2}.get(s,s)
    q=json.load(urllib.request.urlopen(urllib.request.Request(f'{VV}/audio_query?text={urllib.parse.quote(x)}&speaker={s}',method='POST')))
    q.update(speedScale=sp,pitchScale=pi,intonationScale=it,prePhonemeLength=.02,postPhonemeLength=.04,outputSamplingRate=SR,pauseLengthScale=1.0 if i in(5,16,17,24,26,28,29,32,33) else .7)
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
