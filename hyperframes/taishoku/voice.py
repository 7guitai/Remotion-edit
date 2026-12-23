import json,urllib.request,urllib.parse,wave,numpy as np,subprocess
VV='http://127.0.0.1:50021';Z,T,G,N2=3,2,2,2;M='morph';O='old'
# (声, 速さ, 高さ, 抑揚, 読み, 前の間, 後の間, 字幕, 字幕の縁色)
B,R,PK,GR,PU='#1c3fa8','#d01818','#c2187a','#0c7a3e','#5a2aa0'
K,E='#0c7a3e','#c2187a'
L=[
(Z,1.34,0,1.1,'退職代行から、電話が来た。辞めるのは、俺らしい。',0,0.45,'退職代行から\n電話が来た/辞めるのは\n俺らしい',B),
(Z,1.34,0,1.1,'今月、サンケンメ。受けるのは、総務課長の、俺の仕事だ。',0.02,0.2,'今月、3件目/受けるのは\n総務課長の、俺の仕事だ',B),
(T,1.2,0,1.05,'退職される、カタの件で、お電話しました。',0.1,0.2,'退職される方の件で/お電話しました',E),
(Z,1.24,0,1.1,'はい。どなたですか。',0.02,0.2,'はい。どなたですか',K),
(T,1.12,0,1.05,'総務課長の、サエキ様です。',0.08,0.75,'総務課長の/佐伯様です',R),
(Z,1.12,0,1.1,'サエキは、私ですが。',0.2,0.45,'……佐伯は\n私ですが',K),
(T,1.2,0,1.05,'ご本人様とは、直接お話しできない決まりでして。',0.08,0.4,'ご本人様とは/直接お話しできない\n決まりでして',E),
(Z,1.18,0,1.1,'もう、話してますよね。',0.4,0.5,'もう、話してますよね',K),
(Z,1.32,0,1.1,'誰の嫌がらせだ。心当たりなら、ある。',0.02,0.3,'誰の嫌がらせだ/心当たりなら、ある',B),
(Z,1.32,0,1.05,'来月、うちは50代を、30人減らす。その名簿を作っているのが、俺だ。',0.02,0.25,'来月、うちは/50代を30人減らす/その名簿を\n作っているのが俺だ',PU),
(Z,1.28,0,1.05,'29人まで、決めた。あと、ひとり。',0.02,0.45,'29人まで決めた/あと、ひとり',PU),
(Z,1.16,0,1.1,'頼んだのは、誰です。',0.1,0.35,'頼んだのは\n誰です',K),
(T,1.1,0,1.05,'ご本人様です。今朝の、2時47分に。',0.1,0.75,'ご本人様です/今朝の、2時47分に',R),
(Z,1.28,0,1.05,'2時47分。終電を逃して、机に突っ伏していた時間だ。',0.02,0.3,'2時47分/終電を逃して/机に突っ伏していた\n時間だ',B),
(Z,1.28,0,1.05,'携帯を見た。カード決済、2万2千円。自分で、押していた。',0.02,0.4,'携帯を見た/カード決済\n2万2千円/自分で押していた',B),
(Z,1.24,0,1.05,'退職理由の欄には、ひと言。眠い。',0.02,0.7,'退職理由の欄には\nひと言/「眠い」',B),
(T,1.16,0,1.05,'備考欄も、お読みします。',0.1,0.25,'備考欄も\nお読みします',E),
(T,1.06,0,1.05,'引き止めないでください。たぶん、断れないので。',0.1,0.85,'「引き止めないで\nください/たぶん\n断れないので」',PU),
(Z,1.18,0,1.1,'すみません。寝ぼけてたんです。取り消してください。',0.15,0.3,'……すみません/寝ぼけてたんです/取り消してください',K),
(T,1.16,0,1.05,'お取り消しは、ご本人様からお願いします。',0.08,0.2,'お取り消しは/ご本人様から\nお願いします',E),
(Z,1.22,0,1.15,'だから、私が本人です。',0.02,0.25,'だから\n私が本人です',K),
(T,1.04,0,1.0,'ご本人様とは、お話しできない決まりでして。',0.15,0.5,'ご本人様とは/お話しできない\n決まりでして',E),
(Z,1.24,0,1.05,'電話の向こうで、息を吸う音がした。',0.02,0.5,'電話の向こうで/息を吸う音がした',B),
(T,1.06,0,1.05,'有給、11日、残ってます。全部つけます。ゆっくり寝てくださいって、伝えて。',0.35,1.1,'「有給、11日\n残ってます/全部つけます/ゆっくり寝て\nくださいって/伝えて」',R),
(Z,1.1,0,1.1,'え。',0.1,0.8,'……え',K),
(T,1.1,0,1.05,'2年前、この番号で、総務のカタに、言われた言葉です。',0.1,0.45,'2年前、この番号で/総務の方に/言われた言葉です',E),
(Z,1.26,0,1.05,'机に、胃薬だけ残して辞めた、新人がいた。',0.02,0.4,'机に/胃薬だけ残して/辞めた新人がいた',B),
(Z,1.06,0,1.05,'モリシタさん、ですか。',0.5,0.8,'……森下さん\nですか',K),
(T,1.0,0,1.0,'担当者の名前は、お答えできない、決まりでして。',0.3,1.2,'担当者の名前は/お答えできない\n決まりでして',E),
(Z,1.24,0,1.05,'俺は、名簿を開いた。30人目の欄に、サエキ、と書いた。',0.02,0.55,'俺は、名簿を開いた/30人目の欄に/「佐伯」と書いた',PU),
(Z,1.12,0,1.05,'総務の、サエキです。退職の件、承りました。',0.15,0.35,'総務の佐伯です/退職の件\n承りました',K),
(Z,1.06,0,1.05,'有給、38日、残ってます。全部つけます。',0.1,0.8,'有給、38日\n残ってます/全部つけます',K),
(T,1.04,0,1.0,'ご本人様に、ご伝言は、ありますか。',0.2,0.5,'……ご本人様に/ご伝言は\nありますか',E),
(Z,1.02,0,1.0,'ゆっくり寝ろ、と。',0.5,1.7,'……ゆっくり寝ろ、と',R),
(Z,1.18,0,1.05,'翌日の、午後2時47分。俺は、まだ、寝ていた。',0.05,2.2,'翌日の\n午後2時47分/俺は、まだ\n寝ていた',PU),
(Z,1.2,0,1.05,'少しでも沁みたら、チャンネル登録、お願いします。',0,1.0,'少しでも沁みたら/チャンネル登録\nお願いします',B)]
SR=48000;V=[];t=.0;pcm=[]
for i,(s,sp,pi,it,x,pre,post,cap,col) in enumerate(L):
    sp=round(sp*(1.06),3);post*=.85
    if 23<=i<=34: sp=round(sp*.88,3);it*=.92
    s0=s;s={'morph':3,'old':2}.get(s,s)
    q=json.load(urllib.request.urlopen(urllib.request.Request(f'{VV}/audio_query?text={urllib.parse.quote(x)}&speaker={s}',method='POST')))
    q.update(speedScale=sp,pitchScale=pi,intonationScale=it,prePhonemeLength=.02,postPhonemeLength=.04,outputSamplingRate=SR,pauseLengthScale=1.0 if i in(4,12,17,21,23,28,30,31,33,34) else .7)
    if 23<=i<=34:
        # 後半は語尾をゆるめて、静かに言い終える
        for ap in q['accent_phrases'][-1:]+[p for p in q['accent_phrases'] if p['pause_mora']]:
            for k,m in enumerate(ap['moras'][-3:]):
                m['vowel_length']*=1.0+.10*(k+1)
                if m['pitch']>0: m['pitch']*=1-.008*(k+1)
    b=urllib.request.urlopen(urllib.request.Request((f'{VV}/synthesis_morphing?base_speaker=3&target_speaker=76&morph_rate=0.45' if s0==M else f'{VV}/synthesis?speaker={s}'),data=json.dumps(q).encode(),headers={'Content-Type':'application/json'},method='POST')).read()
    open(f'wv/{i:02d}.wav','wb').write(b);w=wave.open(f'wv/{i:02d}.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    if s0 in(O,M): r0=.93 if s0==O else .95;a=np.interp(np.arange(0,len(a),r0),np.arange(len(a)),a).astype(np.float32);q['speedScale']=sp=sp*r0  # 声の太さごと少し下げる
    r=np.sqrt((a[np.abs(a)>.02]**2).mean());a=np.clip(a*(.135 if 23<=i<=34 else .16)/r,-.95,.95);np.save(f'wv/{i:02d}.npy',a);d=len(a)/SR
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
