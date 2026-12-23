import json,subprocess,numpy as np,re
SR=48000;V=json.load(open('lines.json'));END=float(re.search(r'END=([\d.]+)',open('lines.js').read())[1]);n=int(END*SR)
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2)
def T(id):
    i,j=map(int,id.split('.'));v=V[i];return v['s'] if j==0 else v['t']+v['b'][j-1]
O=np.zeros((n,2),np.float32);S=O.copy();act=np.zeros(n)
def put(B,x,t,db=0,cut=None):
    if cut: x=x[:int(cut*SR)].copy();k=min(int(min(.15,cut/3)*SR),len(x));x[-k:]*=np.linspace(1,0,k)[:,None]
    i=int(max(0,t)*SR);x=x[:max(0,n-i)];B[i:i+len(x)]+=x*10**(db/20)
for v in V:
    a=np.load(f"wv/{v['i']:02d}.npy");put(O,np.stack([a,a],1),v['t']);act[int((v['t']-.1)*SR):int((v['t']+v['d']+.15)*SR)]=1
C={}
def se(f,t,peak=-9,cut=1.4):
    if f not in C:
        x=rd(f'se/{f}');k=np.argmax(np.abs(x).max(1)>.02);x=x[k:];C[f]=x/np.abs(x).max()
    put(S,C[f],t,peak,cut)
def tone(f,on,tot,am=0,db=0):
    t=np.arange(int(tot*SR))/SR;x=np.sin(2*np.pi*f*t)*(1+.8*np.sign(np.sin(2*np.pi*am*t)) if am else 1);k=int(on*SR);env=np.zeros(len(t));env[:k]=1;e=int(.006*SR);env=np.convolve(env,np.ones(e)/e,'same');x=x*env;return np.stack([x,x],1).astype(np.float32)/np.abs(x).max()
rng=np.random.default_rng(1)
bell=np.arange(int(.9*SR))/SR;x=(np.sin(2*np.pi*1320*bell)+.7*np.sin(2*np.pi*1660*bell)+.3*np.sin(2*np.pi*2900*bell))*(.55+.45*np.sin(2*np.pi*18*bell))*np.minimum(1,(.9-bell)*12);C['ring']=np.stack([x,x],1).astype(np.float32)/np.abs(x).max()
C['rback']=tone(400,.85,.9,16);C['busy']=tone(400,.32,.4)
t_=np.arange(int(.22*SR))/SR;x=rng.normal(size=len(t_))*(np.exp(-t_*70)+.8*np.exp(-np.maximum(0,t_-.075)*60)*(t_>.075))+np.sin(2*np.pi*170*t_)*np.exp(-t_*30);C['gacha']=np.stack([x,x],1).astype(np.float32)/np.abs(x).max()
E="""0.0 text-impact3.mp3 -12;0.1 don-1.mp3 -8;0.1 stupid3.mp3 -14;1.1 correct2.mp3 -12 1.2;1.1 papa1.mp3 -14;2.0 stupid2.mp3 -15;3.0 papa1.mp3 -13;4.1 peta1.mp3 -14;5.0 tsukkomi-1.mp3 -7;5.0 surprise1.mp3 -14;7.0 stupid3.mp3 -15;8.0 pafu1.mp3 -13;8.0 se_whoosh.wav -14;9.0 surprise1.mp3 -10;9.1 tsukkomi-1.mp3 -8;9.1 se_whoosh.wav -10;11.0 shock2.mp3 -16 1.2;12.0 peta1.mp3 -13;12.1 gogogogo1.mp3 -14 1.2;13.1 kira2.mp3 -10;14.0 tsukkomi-1.mp3 -8;15.0 don-1.mp3 -13;17.0 se_whoosh.wav -17;18.0 text-impact3.mp3 -14;20.1 papa1.mp3 -17;21.0 se_whoosh.wav -14;21.0 peta1.mp3 -15;29.0 correct1.mp3 -13 1.2;29.0 don-1.mp3 -12;31.0 surprise1.mp3 -8;33.0 pafu1.mp3 -40"""
tm=np.arange(int(.7*SR))/SR;f=np.linspace(900,220,len(tm));x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tm*2.5);C['powerdown']=np.stack([x,x],1).astype(np.float32)
for e in E.split(';'):
    p=e.split()
    if p[1]=='tsun':se('gacha',T(p[0])+.72,-7);[se('busy',T(p[0])+.98+k*.0,-16) for k in range(1)];continue
    se(p[1],T(p[0])+.02,float(p[2]),float(p[3]) if len(p)>3 else 1.4)
for id,d,pk in(('4.1',.55,-10),('8.1',.85,-10),('30.1',.55,-10)): se('tin1.mp3',T(id)+d,pk,1.8)
for id in('6.0','10.0','32.0'): se('se_whoosh.wav',T(id)+.32,-7);se('pafu1.mp3',T(id)+.45,-13)
for id,d in(('4.0',.55),('8.1',.02),('16.0',.35),('30.0',.55),('0.0',.0)): se('gacha',T(id)+d,-12)
se('don-1.mp3',T('16.1')+.55,-5);se('powerdown',T('16.1')+.7,-14)
for k in range(7): se('se_tick.wav',T('20.1')+.25+k*.2856,-9)
for i in range(24,29): se('se_pencil.wav',V[i]['t'],-11,min(1.6,V[i]['d']))
for i,d in((24,.35),(25,.35),(25,1.3),(26,.35),(26,1.2)): se('papa1.mp3',V[i]['s']+d,-18)
se('tin1.mp3',T('29.1')+.15,-13,1.2);se('tsukkomi-1.mp3',V[33]['t']+.35,-6);se('kira2.mp3',T('33.0')+1.5,-13)
b0=rd('bgm.mp3');b=np.concatenate([b0,b0])[:n];tt=np.arange(n)/SR
k=int(.3*SR);cs=np.cumsum(np.insert(act,0,np.zeros(k)));dk=(cs[k:]-cs[:-k])[:n]/k;dk=np.pad(dk,(0,n-len(dk)))
lv=np.interp(tt,[0,T('15.0'),T('16.1'),T('17.0'),T('20.0'),T('22.0'),T('28.0')+2.2,T('28.0')+2.9,T('29.0'),END-.5,END],[-12,-12,-16,-20,-20,-15,-14,-9,-11,-11,-20])-dk*7
M=O*1.0+S*.75+b*10**(lv/20)[:,None];M.astype(np.float32).tofile('/tmp/m2.f32')
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i /tmp/m2.f32 -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 mix.wav',shell=True)
print(subprocess.run('ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout)
