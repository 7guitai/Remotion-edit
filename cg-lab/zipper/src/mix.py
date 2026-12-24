import json,subprocess,numpy as np,os,wave
os.chdir('/home/user/zip/audio');SR=48000;T=json.load(open('timing.json'));L=T['lines'];END=T['end'];N=int(END*SR)+SR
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
lava(0,S['end'],-35)
c=C['hook'];zipp(.0,E['hook']-.1,-7,2,30);put(sfx,thud(45,.8,.5),.05,db(-8));put(sfx,shimmer(),c[3]+.1,db(-15))
c=C['rope'];T0=S['rope']-.35;dt=(c[2]+.7-T0)/8
for k in range(8):put(sfx,wood(150+rng.random()*60),T0+k*dt+.18,db(-9),(-1)**k*.3);put(sfx,fade(SLR[:int(.4*SR)]),T0+k*dt+.15,db(-10));put(sfx,thud(90,.2,.6,700),T0+k*dt+.5,db(-14))
c=C['hooks'];clicks(S['hooks']-.1,c[2]-.2,18,-13,700,1300,.25);a=c[2]-.1;b=E['hooks']-.45
for k in range(16):put(sfx,clank(1000+k*45,.22,.8),a+(b-a)*k/16,db(-10),(-1)**k*.25)
c=C['pop'];t0=c[1]+.62;r=lp(rs.standard_normal((int(.9*SR),2)),160);r/=np.abs(r).max();put(sfx,fade(r,.3,.2),c[1]-.1,db(-7))
for k in range(16):put(sfx,clank(rng.uniform(800,1900),.35,.9),t0+(k/15)**.9*1.1,db(-8-3*rng.random()),rng.uniform(-.6,.6))
put(sfx,thud(46,.7,.7),t0,db(-6))
c=C['teeth'];clicks(S['teeth']+.02,S['teeth']+.4,5,-13,900,1500,.3)
for off in(.35,.9):
    for k in range(20):put(sfx,clank(1150+300*(off>.5)+rng.random()*120,.14,.8),S['teeth']+off+.32+k*.052*1.9,db(-14),-.35 if off>.5 else .35)
c=C['bump'];wh(S['bump']-.0,-10,2);put(sfx,shimmer(),c[0]+.35,db(-18));wh(c[1]-.15,-12,3);put(sfx,shimmer(),c[1]+.25,db(-19));put(sfx,ANV[0],c[2]+.82,db(-8));put(sfx,thud(70,.4,.6),c[2]+.82,db(-8))
c=C['name'];zipp(S['name'],E['name']-S['name']-.3,-15,1,16);put(sfx,shimmer(),c[1]-.1,db(-13));put(sfx,thud(50,.6,.4),c[1]-.08,db(-8))
c=C['jam']
for k,x in enumerate((c[1]+.55,c[2]+.25,c[3]+.12)):put(sfx,ANV[k%2],x,db(-8+k*.7));put(sfx,clank(520,.5,.8),x,db(-10));put(sfx,thud(52,.45,.8,1600),x,db(-6))
c=C['tilt'];a=c[0]+.2;b=E['tilt']-.1
for k in range(22):put(sfx,clank(900+k*42,.18,.7),a+(b-a)*(.5-np.sin(np.arcsin(1-2*(k+.5)/22)/3)),db(-12),(-1)**k*.3)
c=C['slider'];put(sfx,ANV[0],S['slider']+.33,db(-10));put(sfx,thud(48,.6,.7),S['slider']+.33,db(-6));put(sfx,clank(600,.5,.6),c[1]-.02,db(-9));put(sfx,shimmer(),c[1]+.05,db(-15));clicks(c[1]+.6,c[1]+1.1,8,-13);put(sfx,ANV[1],c[2]+.7,db(-7));put(sfx,thud(42,.8,.7),c[2]+.7,db(-5));put(sfx,clank(1300,.4,.6),c[2]+.97,db(-10))
c=C['run'];zipp(S['run'],E['run']-S['run']-.05,-7,3,34)
c=C['tug'];put(sfx,fade(stretch(SLR[:int(1.6*SR)],.8)),c[1]-.1,db(-9));r=lp(rs.standard_normal((int((E['tug']-c[1])*SR),2)),120);r/=np.abs(r).max();put(sfx,fade(r,.3,.1),c[1],db(-9));clicks(c[1],E['tug']-.1,9,-17,500,900,.2);put(sfx,thud(60,.3,.6),c[1]+.1,db(-9))
c=C['slip'];t0=c[1]-.1;zipp(t0,E['slip']-t0-.05,-7,0,30);wh(c[2]-.1,-9,1);put(sfx,thud(44,.9,.8),c[2]+.1,db(-7))
c=C['lock'];dn=c[1]+.55;wh(dn-.35,-11,0);put(sfx,ANV[1],dn,db(-6));put(sfx,thud(60,.4,.8),dn,db(-6));put(sfx,clank(1500,.3,.8),dn+.02,db(-9));x=c[2]+.55;put(sfx,clank(700,.5,.8),x,db(-10));put(sfx,shimmer(),x+.1,db(-15))
c=C['end'];put(sfx,shimmer(),S['end']+.05,db(-12));put(sfx,thud(50,.6,.5),S['end'],db(-9));zipp(c[1]-.2,c[2]-c[1]+.35,-8,2,22);put(sfx,shimmer(),c[2]+.15,db(-14));q=np.tile(load('bsb/0813.mp3'),(2,1));q/=np.abs(q).max();q=fade(q[:int((END-S['end'])*SR)],.05,.6);put(sfx,q,S['end']+.1,db(-9))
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
