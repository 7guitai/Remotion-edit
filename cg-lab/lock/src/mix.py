import json,subprocess,numpy as np,os,wave
os.chdir('/home/user/lock/audio');SR=48000;T=json.load(open('timing.json'));L=T['lines'];END=T['end'];N=int(END*SR)+SR
def load(f,mono=False):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy();return a
def one(f,length=1.2,k=0,pre=.012):
    a=load(f);e=np.abs(a).max(1);w=480;env=e[:len(e)//w*w].reshape(-1,w).max(1);th=env.max()*.35
    on=[i for i in range(1,len(env)) if env[i]>th and env[max(0,i-20):i].max(initial=0)<th*.6] or [int(env.argmax())]
    s=max(0,int(on[k%len(on)]*w-pre*SR));x=a[s:s+int(length*SR)];f_=min(len(x),int(.12*SR));x[-f_:]*=np.linspace(1,0,f_)[:,None];x[:96]*=np.linspace(0,1,96)[:,None];return x/np.abs(x).max()
rs=np.random.default_rng(4)
def lp(x,a): # one-pole via fft shaping
    X=np.fft.rfft(x,axis=0);f=np.fft.rfftfreq(len(x),1/SR);H=1/np.sqrt(1+(f/a)**4);return np.fft.irfft(X*(H if x.ndim==1 else H[:,None]),len(x),axis=0)
def thud(f0=70,d=.35,n=.5,br=900):
    t=np.arange(int(d*SR))/SR;x=np.sin(2*np.pi*(f0*t+f0*.9*.03*(1-np.exp(-t/.03))))*np.exp(-t/(d*.28));z=lp(rs.standard_normal(len(t)),br);z/=np.abs(z).max();x=x+n*z*np.exp(-t/.035);x/=np.abs(x).max();return np.stack([x,x],1)
def wood(f0):
    t=np.arange(int(.22*SR))/SR;x=sum(a*np.sin(2*np.pi*f0*r*t)*np.exp(-t/dd) for r,a,dd in[(1,1,.045),(2.4,.5,.025),(4.1,.25,.014)]);z=lp(rs.standard_normal(len(t)),2500);x+=.5*z/np.abs(z).max()*np.exp(-t/.006);x/=np.abs(x).max();return np.stack([x,x],1)
def shimmer():
    t=np.arange(int(1.5*SR))/SR;o=np.zeros((len(t),2))
    for i,f in enumerate([1046.5,1318.5,1568,2093,2637,3136]):
        s=int(i*.055*SR);u=t[:len(t)-s];y=np.sin(2*np.pi*f*u)*np.exp(-u/.35)+.3*np.sin(4*np.pi*f*u)*np.exp(-u/.15);o[s:,0]+=y*(.5+.1*i);o[s:,1]+=y*(1-.1*i)
    return o/np.abs(o).max()
sfx=np.zeros((N,2));bed=np.zeros((N,2));voice=np.zeros((N,2))
def put(b,x,t,g,pan=0):
    s=int(t*SR)
    if s<0:x=x[-s:];s=0
    x=x[:max(0,len(b)-s)];b[s:s+len(x)]+=x*g*np.array([1-max(0,pan),1+min(0,pan)])
db=lambda d:10**(d/20)
SPB=[one(f'bsb/{i}.mp3',1.6) for i in(1519,1521)];SPS=[one(f'bsb/{i}.mp3',.9) for i in(1529,1530,1531,1532)]
WH=[one('bsb/1795.mp3',.9),one('bsb/1796.mp3',1.0),one('bsb/0572.mp3',.9),one('bsb/0573.mp3',.9)];ST=[one('bsb/1022.mp3',.7,k) for k in range(6)];MUD=one('bsb/0495.mp3',.6);GAV=one('bsb/1588.mp3',.34)
rng=np.random.default_rng(9)
S={l['id']:l['t']-.06 for l in L};S['hook']=0;C={l['id']:[c[0] for c in l['caps']] for l in L};ids=[l['id'] for l in L];E={a:(S[ids[i+1]] if i+1<len(ids) else END) for i,a in enumerate(ids)}
def stones(a,b,n,g=-13):
    for k in range(n):
        t=a+(b-a)*(k+rng.random()*.7)/n;put(sfx,thud(62+rng.random()*45,.3,.7,1400),t,db(g-3*rng.random()),rng.uniform(-.4,.4))
        if k%2==0:put(sfx,ST[k%6],t,db(g-3),rng.uniform(-.5,.5))
def woods(a,b,n,g=-13,lo=150,hi=320):
    for k in range(n):put(sfx,wood(rng.uniform(lo,hi)),a+(b-a)*(k+rng.random()*.6)/n,db(g-3*rng.random()),rng.uniform(-.5,.5))
def splash(t,g=-12,big=False):put(sfx,(SPB if big else SPS)[rng.integers(2 if big else 4)],t,db(g),rng.uniform(-.4,.4))
def wh(t,g=-15,k=None):put(sfx,WH[rng.integers(4) if k is None else k],t-.12,db(g))

def clank(f0=900,d=.5,br=.5):
    t=np.arange(int(d*SR))/SR;x=sum(a*np.sin(2*np.pi*f0*r*t+r)*np.exp(-t/(d*dd)) for r,a,dd in[(1,1,.30),(1.51,.7,.22),(2.27,.6,.16),(3.13,.5,.10),(4.6,.35,.06)]);z=lp(rs.standard_normal(len(t)),7000);x=x+br*z/np.abs(z).max()*3*np.exp(-t/.006);x/=np.abs(x).max();return np.stack([x,x],1)
def stretch(x,k): # tape speed: k<1 slower and lower
    n=int(len(x)/k);p=np.arange(n)*k;return np.stack([np.interp(p,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
def trim(f):
    a=load(f);e=np.abs(a).max(1);th=e.max()*.06;i=np.where(e>th)[0];a=a[max(0,i[0]-400):i[-1]+2000];a/=np.abs(a).max();return a
Z=[trim(f'zs/{i}.mp3') for i in('0270','0271','1861','1862')]
def fade(x,a=.02,b=.12):
    x=x.copy();n=min(len(x)//2,int(a*SR));m=min(len(x)//2,int(b*SR));x[:n]*=np.linspace(0,1,n)[:,None];x[-m:]*=np.linspace(1,0,m)[:,None];return x
TK=[clank(f,.09,.9) for f in(1500,1720,1950,2200)]
def zipp(t0,d,g=-9,k=0,rate=26):
    z=Z[k%4];put(sfx,fade(stretch(z,len(z)/SR/d)),t0,db(g));z=Z[(k+1)%4];put(sfx,fade(stretch(z,len(z)/SR/d)),t0,db(g-5))
    n=int(d*rate)
    for i in range(n):put(sfx,TK[rng.integers(4)],t0+d*i/n,db(g-9-3*rng.random()),rng.uniform(-.3,.3))
def clicks(a,b,n,g=-12,lo=1100,hi=2100,d=.16):
    for k in range(n):put(sfx,clank(rng.uniform(lo,hi),d,.7),a+(b-a)*(k+rng.random()*.5)/n,db(g-3*rng.random()),rng.uniform(-.5,.5))
FIRE=load('zs/0987.mp3');FIRE/=np.sqrt((FIRE**2).mean())
def lava(a,b,g=-34):
    n=int((b-a)*SR);x=np.tile(FIRE,(n//len(FIRE)+2,1))[:n];r=lp(rs.standard_normal((n,2)),130);r/=np.sqrt((r**2).mean());put(bed,fade(x*.7+r*1.1,.15,.2),a,db(g))
ANV=[trim(f'zs/{i}.mp3') for i in('3589','3590')];ANV=[fade(a[:int(1.1*SR)],.001,.4) for a in ANV]
SLR=trim('zs/1818.mp3')
for i,a in enumerate(ids):
    if i:wh(S[a]-.03,-18)
def sprg(t,g=-12,f=500):
    n=int(.45*SR);q=np.arange(n)/SR;x=np.sin(2*np.pi*(f*q+f*.12*np.sin(2*np.pi*17*q)/17))*np.exp(-q/.11);put(sfx,np.stack([x,x],1),t,db(g))
def rattle(a,b,g=-10,dt=.085):
    t=a
    while t<b:put(sfx,clank(rng.uniform(420,620),.16,.9),t,db(g-2*rng.random()),rng.uniform(-.3,.3));t+=dt
def ratch(a,b,n,g=-13):
    for k in range(n):put(sfx,clank(1350,.07,.9),a+(b-a)*k/n,db(g))
c=C['hook'];put(sfx,shimmer(),.05,db(-13));put(sfx,thud(60,.35,.4),c[1]-.1,db(-10));stones(S['hook']+1.0,c[3]-.1,20,-9);put(sfx,thud(44,.9,.8),c[3]-.28,db(-5));put(sfx,ANV[1],c[3]-.02,db(-8))
c=C['bar'];put(sfx,wood(120),c[1]+.33,db(-6));put(sfx,thud(60,.4,.6),c[1]+.33,db(-7));put(sfx,fade(stretch(SLR,.7)),c[2]-.05,db(-7));woods(c[2],c[3]-.1,6,-12,110,200);put(sfx,wood(85),c[3]+.65,db(-8));wh(c[3],-11,1)
c=C['drum'];put(sfx,thud(44,.8,.7),S['drum']+.13,db(-6));put(sfx,ANV[0],S['drum']+.13,db(-13));ratch(c[1],c[2]-.15,14,-15);wh(c[2]+.1,-11,0);put(sfx,ANV[1],c[2]+.55,db(-7));put(sfx,thud(62,.4,.7),c[2]+.55,db(-7))
c=C['stuck'];rattle(S['stuck']+.05,c[1]+.6,-10);put(sfx,thud(75,.3,.5),c[2],db(-10))
c=C['split'];cu=c[1]+.15;wh(cu-.32,-8,2);put(sfx,clank(1700,.5,.9),cu,db(-7));put(sfx,thud(70,.3,.6),c[2]-.05,db(-10));sprg(c[2]+.32,-9,420)
c=C['shear'];al=c[1]+.55;ratch(S['shear']+.1,al,10,-16);put(sfx,clank(2100,.35,.5),al,db(-9));put(sfx,shimmer(),al,db(-16));ratch(c[2]-.05,c[2]+.5,9,-11);put(sfx,ANV[0],c[2]+.52,db(-11))
c=C['name'];put(sfx,shimmer(),c[1]-.1,db(-13));put(sfx,thud(50,.6,.4),c[1]-.08,db(-8));ratch(c[1]+.4,E['name']-.1,14,-19)
c=C['wire'];put(sfx,fade(stretch(SLR,1.2)),c[1]-.1,db(-10));clicks(c[1],c[2]+.6,9,-16,1500,2300,.1);put(sfx,clank(1900,.3,.8),c[2]+.62,db(-9));ratch(c[3]-.05,c[3]+.4,8,-11);put(sfx,thud(46,.7,.7),c[3]+.35,db(-6))
c=C['five'];put(sfx,thud(44,.8,.7),S['five']+.15,db(-7))
for i in range(5):put(sfx,clank(700+i*130,.35,.8),c[1]+.25+i*.27,db(-8),-.4+.2*i);put(sfx,thud(75,.25,.5),c[1]+.25+i*.27,db(-11));sprg(c[2]+.4+i*.06,-16,400+60*i)
c=C['one'];rattle(c[1]-.1,E['one']-.1,-9);put(sfx,thud(52,.5,.7),c[2],db(-9))
c=C['key'];a=c[1]-.1;b=E['key']-.45;d_=(b-a)/5
for i in range(5):
    n=int(d_*.75*SR);q=np.arange(n)/SR;z=rs.standard_normal(n);z=z-lp(z,2500);z/=np.abs(z).max();x=(z*.7+.35*np.sign(np.sin(2*np.pi*(310+30*i)*q))*np.sin(2*np.pi*2900*q))*np.sin(np.pi*np.arange(n)/n)**.6;put(sfx,np.stack([x,x],1),a+i*d_+.05,db(-12),-.3+.15*(4-i))
put(sfx,shimmer(),b+.05,db(-14))
c=C['insert'];al=c[2]+.35;put(sfx,fade(stretch(SLR[:int(1.3*SR)],.6)),S['insert']+.1,db(-12))
for k in range(20):put(sfx,clank(900+k*55,.12,.9),S['insert']+.5+(al-S['insert']-.6)*k/20,db(-11),.4-.03*k)
put(sfx,ANV[0],al,db(-9));put(sfx,shimmer(),al+.02,db(-12))
c=C['turn'];ratch(S['turn']+.25,c[1]+.2,12,-10);put(sfx,ANV[1],c[1]+.25,db(-8));put(sfx,thud(48,.6,.7),c[1]+.25,db(-6));put(sfx,wood(85),c[2]+.0,db(-9));put(sfx,fade(stretch(SLR,.5)),c[2],db(-11));put(sfx,shimmer(),c[2]+.4,db(-12))
c=C['wrong'];clicks(S['wrong'],c[1]+.1,10,-12,900,1500,.12);put(sfx,thud(52,.5,.8),c[1]+.15,db(-7));rattle(c[2]-.15,E['wrong']-.1,-9)
c=C['end'];put(sfx,shimmer(),S['end']+.05,db(-12));put(sfx,wood(80),c[2]-.12,db(-7));put(sfx,thud(44,.9,.8),c[2]-.12,db(-5));put(sfx,ANV[1],c[2]+.35,db(-8));put(sfx,shimmer(),c[2]+.4,db(-14));q=np.tile(load('bsb/0813.mp3'),(2,1));q/=np.abs(q).max();q=fade(q[:int((END-S['end'])*SR)],.05,.6);put(sfx,q,S['end']+.1,db(-9))
bi=load('bsb/0097.mp3')[SR*2:SR*2+N];put(bed,bi/np.sqrt((bi**2).mean()),0,db(-42))
for i,l in enumerate(L):
    v=load(f'v/{i:02d}.wav');put(voice,v,l['t'],1)
voice*=db(-17)/np.sqrt((voice[np.abs(voice).max(1)>.01]**2).mean())
bgm=load('bgm.mp3')[:N];bgm/=np.sqrt((bgm**2).mean());fo=int(1.2*SR);e=int(END*SR);bgm[e-fo:e]*=np.linspace(1,0,fo)[:,None];bgm[e:]=0
env=np.convolve(np.abs(voice).max(1)[::480],np.ones(12)/12,'same');duck=np.interp(np.arange(N),np.arange(len(env))*480,1-.35*np.clip(env/.06,0,1))[:,None]
m=voice+sfx*db(-1.5)*(duck*.6+.4)+bed*1.0+bgm*db(-32.5)*duck
m=np.tanh(m*1.05)[:e]
with wave.open('mix.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(m,-1,1)*32767).astype('<i2').tobytes())
r=lambda x:round(20*np.log10(np.sqrt((x[:e]**2).mean())+1e-9),1);print('voice',r(voice),'sfx',r(sfx*db(-1.5)),'bed',r(bed),'bgm',r(bgm*db(-32.5)))
