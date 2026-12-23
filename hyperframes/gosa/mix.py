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
E="""0.0 surprise1.mp3 -10;0.0 text-impact3.mp3 -13;0.1 ring -10;1.0 papa1.mp3 -15;2.1 tsun -40;3.0 gogogogo1.mp3 -13 1.0;4.1 don-1.mp3 -8;5.0 surprise1.mp3 -10;6.0 papa1.mp3 -13;6.0 peta1.mp3 -13;7.0 shock2.mp3 -14 1.2;7.1 don-1.mp3 -8;8.0 stupid2.mp3 -13;9.0 correct2.mp3 -12 1.2;9.1 don-1.mp3 -9;10.0 pafu1.mp3 -12;11.0 papa1.mp3 -15;11.1 gogogogo1.mp3 -10 1.1;12.0 se_whoosh.wav -16;13.0 rback -12;13.0 rback -12;14.0 shock1.mp3 -13;14.1 se_whoosh.wav -9;15.0 text-impact3.mp3 -10;15.0 surprise1.mp3 -13;16.1 stupid3.mp3 -13;17.1 tin1.mp3 -13 1.6;18.0 powerdown -14;18.2 shock1.mp3 -13;19.0 se_whoosh.wav -16;19.1 text-impact3.mp3 -13;21.0 peta1.mp3 -15;25.0 don-1.mp3 -11;27.1 ring -12;28.0 papa1.mp3 -16;32.0 kira2.mp3 -14;32.1 papa1.mp3 -14;33.0 don-1.mp3 -13;34.0 pafu1.mp3 -13;34.1 kira2.mp3 -13"""
tm=np.arange(int(.7*SR))/SR;f=np.linspace(900,220,len(tm));x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tm*2.5);C['powerdown']=np.stack([x,x],1).astype(np.float32)
for e in E.split(';'):
    p=e.split()
    if p[1]=='tsun':se('gacha',T(p[0])+.72,-7);[se('busy',T(p[0])+.98+k*.0,-16) for k in range(1)];continue
    se(p[1],T(p[0])+.02,float(p[2]),float(p[3]) if len(p)>3 else 1.4)
for k in range(12): se('se_tick.wav',T('12.0')+.1+k*.27,-12)
for k in range(4): se('se_tick.wav',T('27.0')+.05+k*.27,-12)
se('rback',T('13.0')+.95,-14)
for id,d in(('22.0',.05),('22.1',.1),('22.2',.1),('30.1',.05),('31.0',.05)): se('se_pencil.wav',T(id)+d,-9,.7)
se('gacha',T('19.1')+.0,-16)
for k in range(5): se('busy',T('33.0')+.5+k*.45,-11)
b=rd('bgm.mp3')[:n];tt=np.arange(n)/SR;q=T('12.0')
k=int(.3*SR);cs=np.cumsum(np.insert(act,0,np.zeros(k)));dk=(cs[k:]-cs[:-k])[:n]/k;dk=np.pad(dk,(0,n-len(dk)))
lv=np.interp(tt,[0,q-.5,q+.5,T('15.0'),T('18.1'),T('22.0'),T('24.0'),T('26.0'),T('29.0'),T('31.0'),T('32.0'),END-.6,END],[-12,-12,-21,-21,-15,-12,-13,-13,-12,-9,-11,-11,-22])-dk*7
M=O*1.0+S*.75+b*10**(lv/20)[:,None];M.astype(np.float32).tofile('/tmp/m2.f32')
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i /tmp/m2.f32 -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 mix.wav',shell=True)
print(subprocess.run('ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout)
