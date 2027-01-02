# 台本 → voice/*.wav, timing.json   ページは / 区切り、[ ]=強調語、{表示|読み}
import io,json,os,re,sys,urllib.parse,urllib.request,wave
SRC=open('script.txt').read().strip().split('\n');SPK=int(os.environ.get('SPK',30));SP=float(os.environ.get('SP',1.3));os.makedirs('voice',exist_ok=True);U='http://127.0.0.1:50021'
def post(p,b=None,**q):return urllib.request.urlopen(urllib.request.Request(f"{U}/{p}?{urllib.parse.urlencode(q)}",data=json.dumps(b).encode() if b else b"",headers={"Content-Type":"application/json"},method="POST")).read()
t=.03;out=[]
for i,l in enumerate(SRC):
    idn,body=l.split(':',1);gap=.07
    if '+' in idn:idn,g=idn.split('+');gap=float(g)
    P=[]
    for x in body.split('/'):
        disp=re.sub(r'\{([^|]*)\|[^}]*\}',r'\1',x);yomi=re.sub(r'\{[^|]*\|([^}]*)\}',r'\1',x).replace('[','').replace(']','')
        hot=re.findall(r'\[([^\]]*)\]',disp);P.append((disp.replace('[','').replace(']',''),yomi,hot))
    q=json.loads(post('audio_query',text=''.join(p[1] for p in P),speaker=SPK));q.update(speedScale=SP,intonationScale=1.35,prePhonemeLength=.02,postPhonemeLength=.04,outputSamplingRate=48000,outputStereo=False)
    for p in q['accent_phrases']:
        if p['pause_mora']:p['pause_mora']['vowel_length']=min(p['pause_mora']['vowel_length'],.15)
    d=post('synthesis',q,speaker=SPK);open(f'voice/{i:02d}.wav','wb').write(d);w=wave.open(io.BytesIO(d));dur=w.getnframes()/48000
    cnt=lambda x:sum(len(p['moras']) for p in json.loads(post('audio_query',text=x,speaker=SPK))['accent_phrases'])
    T=[];c=.02
    for p in q['accent_phrases']:
        for m in p['moras']:T.append(c);c+=((m['consonant_length'] or 0)+m['vowel_length'])/SP
        if p['pause_mora']:c+=p['pause_mora']['vowel_length']/SP
    T.append(c);n=0;caps=[]
    for a,y,h in P:caps.append([round(t+T[min(n,len(T)-1)],3),a,h]);n+=cnt(y)
    if n!=len(T)-1:print('MORA?',idn,n,len(T)-1)
    out.append(dict(id=idn,t=round(t,3),dur=round(dur,3),caps=caps));print(idn,round(t,2),round(dur,2),q['kana']);t+=dur+gap
json.dump(dict(end=round(out[-1]['t']+out[-1]['dur']+.02,3),lines=out),open('timing.json','w'),ensure_ascii=False,indent=1);print('END',t+.25)
