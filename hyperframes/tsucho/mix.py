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
E="""0.0 tin1.mp3 -12 2.6;0.1 shock2.mp3 -19 1.2;1.0 se_whoosh.wav -20;1.1 text-impact3.mp3 -15;4.0 don-1.mp3 -13;4.1 don-1.mp3 -8;5.1 text-impact3.mp3 -13;7.0 peta1.mp3 -20;9.1 se_whoosh.wav -20;16.1 se_tick.wav -30;18.0 don-1.mp3 -14;19.1 peta1.mp3 -20;22.0 don-1.mp3 -10;30.0 don-1.mp3 -15;33.1 tin1.mp3 -17 2.6"""
tm=np.arange(int(.7*SR))/SR;f=np.linspace(900,220,len(tm));x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tm*2.5);C['powerdown']=np.stack([x,x],1).astype(np.float32)
for e in E.split(';'):
    p=e.split()
    if p[1]=='tsun':se('gacha',T(p[0])+.72,-7);[se('busy',T(p[0])+.98+k*.0,-16) for k in range(1)];continue
    se(p[1],T(p[0])+.02,float(p[2]),float(p[3]) if len(p)>3 else 1.4)
x=rng.normal(size=int(1.1*SR));t2=np.arange(len(x))/SR;x=np.convolve(x,np.ones(5)/5,'same')*(np.exp(-t2*6)+.35*np.exp(-t2*2.5))+1.6*np.sin(2*np.pi*(62-18*t2)*t2)*np.exp(-t2*7);C['crash']=np.stack([x,x],1).astype(np.float32)/np.abs(x).max()
f=V[13]['s'];eng=np.arange(int(2.2*SR))/SR;x=sum(np.sin(2*np.pi*38*k*eng+k)/k for k in range(1,9))*np.minimum(1,eng*5)*np.minimum(1,(2.2-eng)*2);C['eng']=np.stack([x,x],1).astype(np.float32)/np.abs(x).max()
b_=np.arange(int(1.3*SR))/SR;x=sum(a*np.sin(2*np.pi*q*b_)*np.exp(-b_*d) for q,a,d in((2350,1,5),(3120,.7,6),(4700,.4,9)))*(.6+.4*np.sin(2*np.pi*11*b_));C['chime']=np.stack([x,x],1).astype(np.float32)/np.abs(x).max()
se('eng',T('7.1')+.05,-17,1.6);se('eng',T('9.0')+.05,-20,2)
se('chime',T('14.0')+.2,-13,1.3);se('gacha',T('14.0')+.12,-13)
se('crash',T('18.2')+.2,-4,1.4);se('crash',T('25.0')+1.1,-8,1.2)
se('don-1.mp3',T('19.1')+.3,-9);se('rback',T('22.2')+.02,-20)
for k in range(9): se('se_tick.wav',T('1.2')+.1+k*.11,-17)
se('peta1.mp3',T('30.1')+.6,-24,.5)
se('se_tick.wav',T('34.1')+1.15,-14)
b0=rd('bgm.mp3');b=np.concatenate([b0,b0])[:n];tt=np.arange(n)/SR
k=int(.3*SR);cs=np.cumsum(np.insert(act,0,np.zeros(k)));dk=(cs[k:]-cs[:-k])[:n]/k;dk=np.pad(dk,(0,n-len(dk)))
q=V[16]['t']+V[16]['d'];lv=np.interp(tt,[0,T('16.0')-.2,T('16.0')+.3,q+.9,T('18.0'),T('24.0'),T('28.2')+1.6,T('28.2')+2.2,T('30.0'),T('31.0'),V[33]['t']+V[33]['d'],V[33]['t']+V[33]['d']+.5,END-.4,END],[-14,-14,-24,-24,-14,-13,-12,-7,-13,-13,-12,-6,-8,-24])-dk*7
M=O*1.0+S*.75+b*10**(lv/20)[:,None];M.astype(np.float32).tofile('/tmp/m2.f32')
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i /tmp/m2.f32 -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 mix.wav',shell=True)
print(subprocess.run('ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout)
