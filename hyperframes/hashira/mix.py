# 声・BGM・効果音を1本に。声が鳴る間はBGMを下げる
import re,json,wave,subprocess,numpy as np
SR=48000;src=open('film/scene.js').read()
st=[float(x) for x in re.findall(r"\[(\d*\.\d+),[NMB],'",src)];END=71.2;assert len(st)==29
def rd(f):
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32).reshape(-1,2)
n=int(END*SR);V=np.zeros((n,2),np.float32);S=V.copy();act=np.zeros(n,np.float32)
def put(B,x,t,db=0,pan=0):
    i=int(t*SR);x=x[:max(0,n-i)]*10**(db/20)*np.array([1-max(0,pan),1+min(0,pan)],np.float32);B[i:i+len(x)]+=x
for i,t in enumerate(st,1):
    x=rd(f'assets/v{i:02d}.wav');put(V,x,t);act[int((t-.12)*SR):int((t+len(x)/SR+.2)*SR)]=1
    if i<29 and t+len(x)/SR>st[i]: print('OVERLAP',i,t+len(x)/SR-st[i])
E={k:rd(f'assets/se_{k}.wav') for k in 'pencil pencil2 step creak whoosh tick cicada wind'.split()}
for t in (11.95,17.75,24.2,29.6,63.0): put(S,E['pencil'],t,-5)
for t in np.linspace(3.0,5.1,14): put(S,E['tick'],t,-17,.0)
for t in np.linspace(5.75,6.5,9): put(S,E['tick'],t,-15)
for t in np.linspace(51.1,53.1,14): put(S,E['tick'],t,-15)
for t in (5.7,13.55,18.0,22.95,27.2,31.3,33.55,42.0,48.75,53.55,58.2,67.9): put(S,E['whoosh'],t,-12)
for t in (10.5,14.9,66.05): put(S,E['whoosh'],t,-16)
for a,b,d in ((6.5,8.0,.33),(20.1,21.1,.3),(31.9,33.6,.32),(34.0,35.6,.32),(59.5,60.4,.34)):
    for t in np.arange(a,b,d): put(S,E['step'],t,-12)
for t in np.linspace(46.8,48.2,6): put(S,E['pencil2'],t,-13)
put(S,E['whoosh'],46.05,-13)
for t in (15.0,61.6): put(S,E['creak'],t,-12)
for t,d in ((17.22,-6),(69.24,-3)): put(S,E['step'],t,d)
for t in (39.75,40.55,41.3): put(S,E['whoosh'],t,-14)
c=E['cicada'].copy();f=np.ones(len(c));k=int(.6*SR);f[:k]=np.linspace(0,1,k);f[-k:]=np.linspace(1,0,k);c=c*f[:,None].astype(np.float32)
for t in (33.8,37.2,): put(S,c,t,-19)
w=E['wind']*f[:len(E['wind']),None].astype(np.float32);put(S,w,42.0,-20)
k=int(.25*SR);cs=np.cumsum(np.insert(act,0,np.zeros(k)));duck=(cs[k:]-cs[:-k])[:n]/k;duck=np.pad(duck,(0,n-len(duck)))
b=rd('assets/bgm.mp3')[:n];T=np.arange(n)/SR
lv=np.interp(T,[0,6,31,34,42,48.5,49.3,53,57.5,58.5,68,69.3,70.0,71.2],[-14,-13,-13,-13,-16,-19,-14,-11,-10,-12,-15,-11,-10,-16])-duck*7
B=b*10**(lv/20)[:,None];B[-int(.25*SR):]*=np.linspace(1,0,int(.25*SR))[:,None]
M=(V*1.25+S*.9+B).astype(np.float32);M.tofile('/tmp/m.f32')
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i /tmp/m.f32 -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 film/mix.wav',shell=True)
print(subprocess.run('ffmpeg -hide_banner -i film/mix.wav -af ebur128=peak=true -f null - 2>&1 | tail -9',shell=True,capture_output=True,text=True).stdout)
