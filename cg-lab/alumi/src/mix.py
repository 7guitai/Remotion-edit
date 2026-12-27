import json,subprocess,numpy as np,os,wave
os.chdir('/home/user/alu/audio');SR=48000;T=json.load(open('timing.json'));L=T['lines'];END=T['end'];N=int(END*SR)+SR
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
    if crk:z=z*(.45+.55*lp(np.abs(rs.standard_normal(n)),60)[:,None]/.8);k=rs.random((n,1))<crk/SR;q=lp(k*1.0,6000);z+=q/(np.abs(q).max()+1e-9)*rs.standard_normal((n,1))*.9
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
def pop(t,g=-6):
    n=int(.25*SR);q=np.arange(n)/SR;y=np.sin(2*np.pi*(260*q+900*q*q))*np.exp(-q/.045);put(sfx,np.stack([y,y],1),t,db(g));hiss(t,t+.5,g-5,2500,12000,.002,.4)
def glass(t,g=-9,f=2300,d=.35):
    put(sfx,clank(f,d,.35),t,db(g));put(sfx,clank(f*1.42,d*.7,.2),t+.004,db(g-5))
def roll(a,b,g=-15):
    t=a
    while t<b:put(sfx,clank(rng.uniform(1500,2100),.09,.5),t,db(g-3*rng.random()),rng.uniform(-.2,.2));t+=.07
def bubs(a,b,g=-24,r=34):
    for k in range(int((b-a)*r)):
        t=a+(b-a)*rng.random();f=rng.uniform(700,2400);n=int(.04*SR);q=np.arange(n)/SR;y=np.sin(2*np.pi*(f*q+f*5*q*q))*np.exp(-q/.012);put(sfx,np.stack([y,y],1),t,db(g-5*rng.random()),rng.uniform(-.6,.6))
def bounce(t,g=-9):
    for k,d in enumerate((0,.22,.4)):glass(t+d,g-5*k,2000+200*k,.3);put(sfx,thud(90,.2,.3),t+d,db(g-4-5*k))
def boom(t,g=-5):put(sfx,thud(52,.5,.7),t,db(g))
def air(a,b,g=-9):hiss(a,b,g,500,8000,.06,.25,60)
def clunk(t,g=-6):put(sfx,clank(420,.5,.7),t,db(g));put(sfx,thud(60,.45,.6),t,db(g-1))
def sheet(t,g=-10,d=.7): # wobbling thin metal
    n=int(d*SR);q=np.arange(n)/SR;y=sum(np.sin(2*np.pi*(f*q+4*np.sin(2*np.pi*7*q)))*a for f,a in((160,1),(243,.7),(391,.5),(610,.3)))*np.exp(-q/(d*.4));put(sfx,fade(np.stack([y,y],1)/np.abs(y).max(),.01,.1),t,db(g))
def scrape(a,b,g=-14): # metal through a ring
    hiss(a,b,g,1800,9000,.05,.12,200);n=int((b-a)*SR);q=np.arange(n)/SR;y=np.sin(2*np.pi*(420*q+130*q*q/(b-a)))*(.6+.4*np.sin(2*np.pi*23*q));put(sfx,fade(np.stack([y,y],1),.05,.1),a,db(g-7))
c=C['hook'];sheet(.05,-11,.9);sheet(c[0]+.5,-10,.8);put(sfx,clank(560,.5,.5),c[1]+.45,db(-7));put(sfx,clank(700,.5,.5),c[1]+.8,db(-6));put(sfx,thud(70,.3,.4),c[1]+.8,db(-9));pop(c[2]+.05,-7);put(sfx,shimmer(),c[2]+.05,db(-9))
c=C['leak'];sprg(c[1]-.05,-14,360);hiss(c[2]-.1,E['leak'],-6,1200,9000,.03,.15);water(c[2],E['leak'],-13);rattle(c[2],E['leak']-.1,-18)
c=C['cup'];l=c[1]+.2;sheet(l,-9,.6);put(sfx,clank(480,.6,.5),l,db(-8));a=c[2]-.05;put(sfx,thud(52,.6,.7),a,db(-5));scrape(a,c[3]+.05,-13);put(sfx,clank(330,.8,.5),c[3]+.05,db(-5));put(sfx,thud(58,.4,.6),c[3]+.05,db(-6));put(sfx,shimmer(),c[3]+.1,db(-12))
c=C['short'];wh(c[2]-.1,-13,0);sprg(c[2],-13,300);put(sfx,thud(60,.4,.6),c[3],db(-8));sprg(c[3],-14,220)
c=C['iron'];u0=c[1]-.35;u1=E['iron']-.25;scrape(u0,u1,-11)
for i in range(3):k=u0+(u1-u0)*(.32+.12*i);put(sfx,clank(520+120*i,.6,.5),k,db(-7));put(sfx,thud(62,.35,.6),k,db(-8))
put(sfx,clank(900,.7,.3),u1,db(-7));put(sfx,shimmer(),u1,db(-11))
c=C['thin'];glass(c[1],-7,2500);put(sfx,shimmer(),c[1]+.02,db(-10));sheet(S['thin']+.1,-14,.7);wh(c[2]-.2,-10,2);hiss(c[2]-.1,c[2]+.3,-13,1800,7000,.02,.15,140)
c=C['reveal'];wh(S['reveal']+.02,-11,3);put(sfx,thud(48,.6,.8),c[2]-.05,db(-3));put(sfx,shimmer(),c[2]-.03,db(-7));put(sfx,clank(780,1.0,.2),c[2]-.05,db(-8))
c=C['bulge'];water(c[1]-.2,c[1]+.6,-10);fizz(c[1],c[3],18,-15);h=c[3]-.02;put(sfx,thud(46,.7,.9),h,db(-2));put(sfx,clank(260,.9,.6),h,db(-5));sheet(h+.02,-8,.9);sprg(h+.1,-12,200)
c=C['dome'];a=c[2]-.1;wh(a-.1,-13,1);put(sfx,thud(52,.6,.7),a+.42,db(-3));put(sfx,clank(420,.8,.5),a+.42,db(-5));put(sfx,shimmer(),c[3]+.02,db(-10));fizz(c[3]-.1,E['dome']-.1,8,-17)
c=C['lid'];wh(S['lid']+.05,-13,0);put(sfx,clank(500,.7,.4),c[1],db(-9));put(sfx,thud(56,.5,.7),c[2]-.1,db(-6))
for i in range(42):put(sfx,clank(rng.uniform(2600,4200),.3,.15),c[3]+.65+i*.025*rng.uniform(.7,1.3)-.1,db(-13-4*rng.random()),rng.uniform(-.6,.6))
c=C['neck'];scrape(c[1]-.05,c[1]+.95,-13);put(sfx,clank(600,.6,.4),c[1]+.95,db(-9));wh(c[2]-.1,-13,2);n=int(.4*SR);q=np.arange(n)/SR;y=np.sin(2*np.pi*(500*q+900*q*q));put(sfx,fade(np.stack([y,y],1),.03,.08),c[2]-.05,db(-17));put(sfx,clank(1100,.6,.2),c[2]+.4,db(-9))
c=C['fold'];wh(c[1]-.05,-14,1);scrape(c[2]-.15,c[3],-12);ratch(c[2]-.1,c[3],12,-15);k=c[3]+.42;put(sfx,thud(50,.6,.8),k,db(-3));put(sfx,clank(360,.8,.6),k,db(-5));put(sfx,shimmer(),k+.05,db(-12))
c=C['fold2']
for i in range(4):hiss(c[1]-.35+i*.24,c[1]-.23+i*.24,-13,1800,7000,.01,.06,160)
put(sfx,clank(880,.9,.2),c[2]-.05,db(-8));put(sfx,shimmer(),c[2]-.03,db(-7));put(sfx,thud(52,.5,.6),c[2]-.05,db(-6))
c=C['end'];put(sfx,shimmer(),S['end']+.05,db(-11));put(sfx,thud(48,.6,.6),S['end']+.08,db(-6));q=np.tile(load('bsb/0813.mp3'),(2,1));q/=np.abs(q).max();put(sfx,fade(q[:int((E['end']-S['end']+.1)*SR)],.05,.25),S['end']+.1,db(-9))
for i in range(16):put(sfx,clank(rng.uniform(600,1100),.25,.5),S['end']+.7+rng.random()*(E['end']-S['end']-.9),db(-16-4*rng.random()),rng.uniform(-.6,.6))
c=C['gag'];h=c[2]+.12;wh(h-.2,-11,1);crunch(h,-5,16,.22);sheet(h,-5,.8);put(sfx,thud(48,.7,.9),h,db(-2));put(sfx,clank(310,.5,.9),h+.02,db(-5));put(sfx,clank(420,.3,.9),h+.11,db(-9))
bi=load('bsb/0097.mp3')[SR*2:SR*2+N];put(bed,bi/np.sqrt((bi**2).mean()),0,db(-42))
for i,l in enumerate(L):
    v=load(f'v/{i:02d}.wav');put(voice,v,l['t'],1)
voice*=db(-17)/np.sqrt((voice[np.abs(voice).max(1)>.01]**2).mean())
bgm=load('bgm.mp3')[:N];bgm/=np.sqrt((bgm**2).mean());fo=int(1.2*SR);e=int(END*SR);bgm[e-fo:e]*=np.linspace(1,0,fo)[:,None];bgm[e:]=0
dull=lp(bgm,420);op=np.ones(N)
def seg(a,b,v):op[int(a*SR):int(b*SR)]=v
for p,q in(('leak','cup'),('short','iron'),('bulge','dome'),('lid','neck')):seg(S[p],S[q],0)
gate=np.ones(N)
def cut(a,b):gate[int(a*SR):int(b*SR)]=0
cut(C['reveal'][1]+.05,C['reveal'][2]-.06);cut(C['bulge'][3]-.3,S['dome']-.05);cut(C['gag'][2]-.05,END)
sm=lambda v,ms:(lambda k,c:(c[k:]-c[:-k])[:N]/k)(int(ms*48),np.cumsum(np.pad(v,(int(ms*24)+1,int(ms*24)+1),'edge')))
op=sm(op,120)[:,None];gate=sm(gate,30)[:,None];lift=np.ones(N);lift[int(S['end']*SR):int(S['gag']*SR)]=1.35;lift=sm(lift,300)[:,None]
bgm=(bgm*op+dull*1.1*(1-op))*gate*lift
env=np.convolve(np.abs(voice).max(1)[::480],np.ones(12)/12,'same');duck=np.interp(np.arange(N),np.arange(len(env))*480,1-.35*np.clip(env/.06,0,1))[:,None]
m=voice+sfx*db(-1.5)*(duck*.6+.4)+bed*1.0+bgm*db(-28.5)*duck
m=np.tanh(m*1.05)[:e]
with wave.open('mix.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(m,-1,1)*32767).astype('<i2').tobytes())
r=lambda x:round(20*np.log10(np.sqrt((x[:e]**2).mean())+1e-9),1);print('voice',r(voice),'sfx',r(sfx*db(-1.5)),'bed',r(bed),'bgm',r(bgm*db(-28.5)))
