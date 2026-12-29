# python3 voice.py <id>  … videos/<id>/script.json → v/*.wav と timing.json
# script.json: {"gap":{"行id":秒}, "speed":1.2, "lines":[["z|m","行id","字幕/字幕","よみ/よみ"], …]}  よみは省ける
import json,sys,os,urllib.request as R,urllib.parse as Q,wave,concurrent.futures as F
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'videos',sys.argv[1]));os.makedirs('v',exist_ok=True)
J=json.load(open('script.json'));L=J['lines'];SP=dict(z=3,m=2);G=J.get('gap',{});SPD=J.get('speed',1.2)
def post(p,q,b=None): return R.urlopen(R.Request('http://localhost:50021/'+p+'?'+Q.urlencode(q),data=json.dumps(b).encode() if b is not None else b'',headers={'Content-Type':'application/json'})).read()
def one(i):
    who,id,txt,*rd=L[i];caps=[c.replace('¦','/') for c in txt.split('/')];rs=(rd[0] if rd else txt).split('/');assert len(caps)==len(rs),id;q=None;st=[];ph=[]
    for n,r in enumerate(rs):
        x=json.loads(post('audio_query',dict(text=r,speaker=SP[who])));st.append(len(ph));ph+=x['accent_phrases'];q=q or x
        if n<len(rs)-1 and not ph[-1]['pause_mora']: ph[-1]['pause_mora']=dict(text='、',consonant=None,consonant_length=None,vowel='pau',vowel_length=.2,pitch=0)
    for p in ph:
        if p['pause_mora']: p['pause_mora']['vowel_length']=min(.24,p['pause_mora']['vowel_length'])
    q.update(accent_phrases=ph,speedScale=SPD,intonationScale=1.2,prePhonemeLength=.03,postPhonemeLength=.05,outputSamplingRate=48000)
    f=f'v/{i:02d}.wav';open(f,'wb').write(post('synthesis',dict(speaker=SP[who]),q));w=wave.open(f);d=w.getnframes()/w.getframerate();t=.03/SPD;ct=[]
    for k,p in enumerate(ph):
        if k in st: ct.append(t)
        for m in p['moras']+([p['pause_mora']] if p['pause_mora'] else []): t+=((m['consonant_length'] or 0)+m['vowel_length'])/SPD
    return d,ct,caps,''.join(m['text'] for p in ph for m in p['moras'])
with F.ThreadPoolExecutor(3) as ex: Os=list(ex.map(one,range(len(L))))
t=.05;out=[]
for l,(d,ct,caps,k) in zip(L,Os):
    out.append(dict(id=l[1],who=l[0],t=round(t,3),dur=round(d,3),caps=[[round(t+a,3),c] for a,c in zip(ct,caps)]));print(f'{t:6.2f} {d:5.2f} {l[1]:6}',k);t+=d+G.get(l[1],.1)
json.dump(dict(end=round(t+.3,2),lines=out),open('timing.json','w'),ensure_ascii=False,indent=0);print('END',round(t+.3,2))
