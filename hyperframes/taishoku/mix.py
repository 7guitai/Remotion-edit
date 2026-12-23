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
E="""0.1 shock2.mp3 -21 1.2;1.0 don-1.mp3 -21;4.1 don-1.mp3 -15;5.0 shock2.mp3 -19 1.2;9.0 se_whoosh.wav -22;9.1 don-1.mp3 -18;12.1 don-1.mp3 -14;13.0 se_tick.wav -26;15.1 don-1.mp3 -17;18.0 se_whoosh.wav -26;34.0 tin1.mp3 -19 2.4"""
tm=np.arange(int(.7*SR))/SR;f=np.linspace(900,220,len(tm));x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tm*2.5);C['powerdown']=np.stack([x,x],1).astype(np.float32)
for e in E.split(';'):
    p=e.split()
    if p[1]=='tsun':se('gacha',T(p[0])+.72,-7);[se('busy',T(p[0])+.98+k*.0,-16) for k in range(1)];continue
    se(p[1],T(p[0])+.02,float(p[2]),float(p[3]) if len(p)>3 else 1.4)
# 会社の電話の呼び出し音、息、筆記、打鍵
tr=np.arange(int(.95*SR))/SR;x=np.sign(np.sin(2*np.pi*16*tr))*.5+.5;x=(np.sin(2*np.pi*784*tr)*x+np.sin(2*np.pi*988*tr)*(1-x))*np.minimum(1,tr*80)*np.minimum(1,(.95-tr)*30);C['bell']=np.stack([x,x],1).astype(np.float32)/np.abs(x).max()
tb=np.arange(int(.9*SR))/SR;x=np.convolve(rng.normal(size=len(tb)),np.ones(9)/9,'same');x=np.diff(x,prepend=0)+.25*x;x*=np.sin(np.pi*np.clip(tb/.9,0,1))**2.2;C['iki']=np.stack([x,x],1).astype(np.float32)/np.abs(x).max()
se('bell',.0,-15,.95);se('bell',1.1,-22,.6)
se('gacha',T('1.1')-.12,-14)
se('se_tick.wav',T('14.2')+.5,-14)
for k in range(9): se('se_tick.wav',T('17.0')+.1+k*.09,-20)
for k in range(9): se('se_tick.wav',T('17.1')+.1+k*.11,-22)
se('iki',T('22.1')+.12,-15,.9);se('iki',V[27]['t']-.75,-25,.7);se('iki',V[33]['t']-.75,-25,.7)
se('peta1.mp3',T('23.1')+.12,-18);se('peta1.mp3',T('31.0')+1.6,-15)
se('se_pencil.wav',T('29.2')+.1,-13,1.0)
se('se_tick.wav',T('35.1')+1.15,-14)
b0=rd('bgm.mp3');b=np.concatenate([b0,b0])[:n];tt=np.arange(n)/SR
k=int(.3*SR);cs=np.cumsum(np.insert(act,0,np.zeros(k)));dk=(cs[k:]-cs[:-k])[:n]/k;dk=np.pad(dk,(0,n-len(dk)))
e=lambda i:V[i]['t']+V[i]['d']
P=[(0,-13),(T('4.1')-.2,-13),(T('4.1')+.2,-22),(e(5),-22),(T('6.0')+.3,-13),(T('15.1')-.2,-13),(T('15.1')+.1,-24),(e(15)+.6,-24),(T('16.0')+.5,-13),(T('22.0')-.1,-14),(T('22.0')+.4,-26),(T('23.0'),-24),(T('23.2'),-10),(T('28.0'),-10),(e(28)+.1,-9),(e(28)+.5,-5),(T('29.0')+.3,-11),(T('32.0'),-9),(e(33)+.1,-8),(e(33)+.6,-3),(T('34.0')+.2,-10),(e(34)+.1,-9),(e(34)+.6,-4),(T('35.0')+.2,-11),(END-.5,-8),(END,-24)]
lv=np.interp(tt,[p[0] for p in P],[p[1] for p in P])-dk*7
assert all(P[i][0]<P[i+1][0] for i in range(len(P)-1))
M=O*1.0+S*.75+b*10**(lv/20)[:,None];M.astype(np.float32).tofile('/tmp/m2.f32')
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i /tmp/m2.f32 -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 mix.wav',shell=True)
print(subprocess.run('ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -14 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout)
