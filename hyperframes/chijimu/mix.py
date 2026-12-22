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
E='''0.0 surprise1.mp3 -9;0.1 text-impact3.mp3 -11;1.0 papa1.mp3 -14;1.1 powerdown -10;2.0 gogogogo1.mp3 -9 1.2;3.0 papa1.mp3 -10;3.1 shock1.mp3 -11;4.0 don-1.mp3 -7;4.1 don-1.mp3 -10;5.0 pafu1.mp3 -14;5.1 stupid3.mp3 -11;6.0 surprise1.mp3 -10;6.1 incorrect1.mp3 -8;6.1 don-1.mp3 -10;7.0 stupid2.mp3 -13;8.0 text-impact3.mp3 -11;8.1 se_whoosh.wav -12;9.0 papa1.mp3 -14;9.1 kira2.mp3 -12;10.0 papa1.mp3 -14;10.1 pafu1.mp3 -13;11.0 papa1.mp3 -14;11.1 kira2.mp3 -12;12.0 peta1.mp3 -13;12.1 papa1.mp3 -15;13.0 surprise1.mp3 -13;14.1 tin1.mp3 -10 2.2;17.0 se_whoosh.wav -16;18.0 text-impact3.mp3 -15;18.1 shock2.mp3 -15 1.6;20.1 kira2.mp3 -17;21.1 se_whoosh.wav -14;22.0 surprise1.mp3 -11;24.0 stupid3.mp3 -11;24.1 text-impact3.mp3 -14;25.0 tin1.mp3 -12 1.6;25.0 stupid2.mp3 -10;26.0 peta1.mp3 -12;27.1 correct2.mp3 -9 1.6;27.0 surprise1.mp3 -13;27.1 don-1.mp3 -10;28.0 pafu1.mp3 -13;28.1 kira2.mp3 -13'''
tm=np.arange(int(.7*SR))/SR;f=np.linspace(900,220,len(tm));x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tm*2.5);C['powerdown']=np.stack([x,x],1).astype(np.float32)
for e in E.split(';'):
    p=e.split();se(p[1],T(p[0])+(.02),float(p[2]),float(p[3]) if len(p)>3 else 1.4)
se('se_pencil.wav',T('23.1')+.1,-5)
for i in range(10): se('se_tick.wav',T('17.1')+i*.155,-17)
# オチの「ポク・ポク・ポク・チーン」
tw=np.arange(int(.16*SR))/SR;x=(np.sin(2*np.pi*620*tw)+.5*np.sin(2*np.pi*1390*tw))*np.exp(-tw*42);C['poku']=np.stack([x,x],1).astype(np.float32)
for i in range(3): se('poku',T('24.0')+.35+i*.24,-8)
b=rd('bgm.mp3')[:n];tt=np.arange(n)/SR;q=T('14.1')
k=int(.3*SR);cs=np.cumsum(np.insert(act,0,np.zeros(k)));dk=(cs[k:]-cs[:-k])[:n]/k;dk=np.pad(dk,(0,n-len(dk)))
lv=np.interp(tt,[0,q-1,q,q+2,T('17.0'),T('18.0'),T('20.1'),T('21.0'),T('26.0'),END-.6,END],[-13,-13,-18,-17,-13,-11,-9,-11,-11,-11,-22])-dk*7
M=O*1.0+S*.75+b*10**(lv/20)[:,None];M.astype(np.float32).tofile('/tmp/m2.f32')
subprocess.run('ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i /tmp/m2.f32 -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 mix.wav',shell=True)
print(subprocess.run('ffmpeg -hide_banner -i mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:"',shell=True,capture_output=True,text=True).stdout)
