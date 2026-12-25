import json,subprocess,numpy as np,os,wave
os.chdir('/home/user/cup/audio');SR=48000;T=json.load(open('timing.json'));L=T['lines'];END=T['end'];N=int(END*SR)+SR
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
def hiss(a,b,g,lo=2500,hi=11000,att=.03,rel=.2,crk=0):
    n=int((b-a)*SR);z=rs.standard_normal((n,2));z=lp(z,hi)-lp(z,lo);z/=np.abs(z).max()
    if crk:z=z*(.45+.55*lp(np.abs(rs.standard_normal(n)),60)[:,None]/.8);k=rs.random((n,1))<crk/SR;q=lp(k*1.0,6000);z+=q/np.abs(q).max()*rs.standard_normal((n,1))*.9
    put(sfx,fade(z,att,rel),a,db(g))
def water(a,b,g=-15): # pouring: filtered noise + random bubble chirps
    hiss(a,b,g-6,500,5000,.08,.25);t=a
    while t<b-.1:
        f=rng.uniform(380,1100);n=int(.06*SR);q=np.arange(n)/SR;x=np.sin(2*np.pi*(f*q+f*4*q*q))*np.exp(-q/.018);put(sfx,np.stack([x,x],1),t,db(g-4*rng.random()),rng.uniform(-.4,.4));t+=rng.uniform(.015,.05)
def crunch(t,g=-6,n=9,d=.16):
    for k in range(n):put(sfx,wood(rng.uniform(600,1500)),t+d*rng.random(),db(g-5*rng.random()),rng.uniform(-.3,.3))
    hiss(t,t+.10,g-3,1500,7000,.001,.08)
def fizz(a,b,n,g=-20):
    for k in range(n):hiss(a+(b-a)*k/n,a+(b-a)*k/n+.22,g-3*rng.random(),1800,9000,.005,.18)
c=C['hook'];put(sfx,shimmer(),.02,db(-15));woods(c[1]-.2,c[1]+.5,12,-10,420,760);put(sfx,wood(150),c[1]+.4,db(-9));water(c[2]+.15,c[4]+.2,-13);put(sfx,shimmer(),c[4]-.05,db(-12))
c=C['hard'];h=c[2]+.05;ratch(c[1]+.1,h-.05,8,-22)
for k in range(4):crunch(h+k*.24,-5 if k==0 else -9)
put(sfx,clank(1250,.5,.6),h,db(-9))
c=C['fry'];d=c[2]-.02;hiss(S['fry'],d,-29,2000,9000,.1,.05,40);put(sfx,thud(48,.6,.9),d,db(-6));splash(d-.02,-7,True);hiss(d,E['fry']+.15,-11,1800,12000,.04,.3,220)
c=C['hole'];fizz(S['hole']+.1,E['hole']-.3,12,-15);hiss(S['hole'],E['hole'],-24,2500,12000,.05,.3,120)
for k in range(26):put(sfx,wood(rng.uniform(700,1700)),c[0]+.4+(E['hole']-c[0]-.9)*(k+rng.random())/26,db(-19),rng.uniform(-.5,.5))
c=C['soak'];water(c[0]+.2,c[2]-.1,-17);put(sfx,shimmer(),c[2]-.05,db(-11));put(sfx,thud(60,.35,.4),c[2]-.05,db(-10))
c=C['crush'];a_=S['crush'];b_=E['crush'];n=int((b_-a_)*SR);q=np.arange(n)/SR;f=52+6*np.sin(q*2.1);ph=np.cumsum(f)/SR;x=lp(np.sign(np.sin(2*np.pi*ph))+.5*np.sign(np.sin(4*np.pi*ph)),420);x/=np.abs(x).max();put(sfx,fade(np.stack([x,x],1),.1,.2),a_,db(-15))
X0,X1=-9.5,8.5
for p in(-6.6,-2.6,1.6,5.6):
    for w in(3.7,-3.4):
        t=a_+(p-w-X0)/(X1-X0)*(b_-a_)
        if a_<t<b_:put(sfx,thud(58,.35,.8,1600),t,db(-8));put(sfx,wood(rng.uniform(110,170)),t+.03,db(-11))
br=c[3]-.12
for k in range(3):crunch(br+k*.1,-5-2*k,12,.2)
woods(br,b_-.1,14,-15,700,1500)
c=C['wedge'];wh(c[1]-.05,-12,2);sprg(c[1]+.1,-14,300);l=c[2]+.12;put(sfx,thud(60,.45,.6),l,db(-6));put(sfx,wood(190),l,db(-8));put(sfx,shimmer(),c[3]-.1,db(-12))
c=C['gap'];put(sfx,shimmer(),c[2]-.1,db(-10));put(sfx,thud(48,.7,.5),c[2]-.08,db(-8))
c=C['drop'];l=c[2]+.08;wh(c[1]+.3,-11,0);put(sfx,thud(52,.5,.8),l,db(-6));put(sfx,wood(130),l+.02,db(-8));sprg(l+.1,-12,210)
for k in range(3):put(sfx,wood(230-30*k),l+.28+k*.2,db(-14))
c=C['flip'];wh(c[1]-.05,-9,1);sprg(c[1]+.3,-13,520);put(sfx,thud(66,.35,.6),c[2]+.12,db(-9));wh(c[4]-.3,-9,3);l=c[4]-.02;put(sfx,thud(42,.9,.9),l,db(-4));put(sfx,wood(95),l,db(-7));put(sfx,shimmer(),l+.05,db(-13));wh(l+.75,-11,1);put(sfx,wood(120),E['flip']-.14,db(-10))
c=C['dense'];water(c[1]-.4,E['dense']-.05,-13);put(sfx,thud(55,.5,.5),c[2],db(-9))
c=C['loose'];put(sfx,wood(420),c[1],db(-10));put(sfx,wood(560),c[2],db(-10));w=c[3]-.35;water(w,E['loose'],-11);water(w+.3,E['loose'],-15);put(sfx,shimmer(),w+.5,db(-13))
c=C['top'];
for k in range(26):t=c[1]-.15+.75*rng.random();put(sfx,wood(rng.uniform(240,620)),t,db(-13-3*rng.random()),rng.uniform(-.5,.5))
l=c[2]+.3;put(sfx,thud(50,.6,.7),l,db(-6));put(sfx,clank(820,.5,.7),l,db(-10));hiss(l,l+.25,-14,3000,12000,.002,.2);put(sfx,shimmer(),l+.05,db(-13))
c=C['world'];
for k in range(46):put(sfx,wood(rng.uniform(160,420)),S['world']+.05+(c[2]+.3-S['world'])*(k+rng.random())/46,db(-15-3*rng.random()),rng.uniform(-.7,.7))
put(sfx,thud(42,.9,.8),c[2],db(-5));put(sfx,shimmer(),c[2],db(-11))
c=C['end'];put(sfx,shimmer(),S['end']+.05,db(-12));put(sfx,thud(48,.6,.6),S['end']+.03,db(-8));q=np.tile(load('bsb/0813.mp3'),(2,1));q/=np.abs(q).max();put(sfx,fade(q[:int((E['end']-S['end']+.1)*SR)],.05,.25),S['end']+.1,db(-9))
c=C['gag'];h=c[2]-.1
for k in range(5):crunch(h+k*.22,-4 if k==0 else -8)
put(sfx,clank(1250,.6,.6),h,db(-8));put(sfx,clank(620,.9,.3),h+.02,db(-11))
bi=load('bsb/0097.mp3')[SR*2:SR*2+N];put(bed,bi/np.sqrt((bi**2).mean()),0,db(-42))
for i,l in enumerate(L):
    v=load(f'v/{i:02d}.wav');put(voice,v,l['t'],1)
voice*=db(-17)/np.sqrt((voice[np.abs(voice).max(1)>.01]**2).mean())
bgm=load('bgm.mp3')[:N];bgm/=np.sqrt((bgm**2).mean());fo=int(1.2*SR);e=int(END*SR);bgm[e-fo:e]*=np.linspace(1,0,fo)[:,None];bgm[e:]=0
dull=lp(bgm,420);op=np.ones(N)
def seg(a,b,v):op[int(a*SR):int(b*SR)]=v
seg(S['hard'],S['fry'],0);seg(C['crush'][1],S['wedge'],0);seg(S['drop'],S['flip'],0);seg(S['dense'],S['loose'],0)
gate=np.ones(N)
def cut(a,b):gate[int(a*SR):int(b*SR)]=0
cut(C['hard'][2],S['fry']);cut(C['crush'][3]-.12,S['wedge']);cut(C['gap'][2]-.35,C['gap'][2]-.08);cut(S['flip'],C['flip'][1]);cut(C['gag'][2]-.15,END)
sm=lambda v,ms:np.convolve(np.pad(v,(int(ms*24),int(ms*24)),'edge'),np.ones(int(ms*48))/int(ms*48),'same')[int(ms*24):int(ms*24)+N]
op=sm(op,120)[:,None];gate=sm(gate,30)[:,None];lift=np.ones(N);lift[int(S['world']*SR):int(S['gag']*SR)]=1.35;lift=sm(lift,300)[:,None]
bgm=(bgm*op+dull*1.1*(1-op))*gate*lift
env=np.convolve(np.abs(voice).max(1)[::480],np.ones(12)/12,'same');duck=np.interp(np.arange(N),np.arange(len(env))*480,1-.35*np.clip(env/.06,0,1))[:,None]
m=voice+sfx*db(-1.5)*(duck*.6+.4)+bed*1.0+bgm*db(-28.5)*duck
m=np.tanh(m*1.05)[:e]
with wave.open('mix.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(m,-1,1)*32767).astype('<i2').tobytes())
r=lambda x:round(20*np.log10(np.sqrt((x[:e]**2).mean())+1e-9),1);print('voice',r(voice),'sfx',r(sfx*db(-1.5)),'bed',r(bed),'bgm',r(bgm*db(-28.5)))
