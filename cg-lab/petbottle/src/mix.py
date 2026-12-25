import json,subprocess,numpy as np,os,wave
os.chdir('/home/user/pet/audio');SR=48000;T=json.load(open('timing.json'));L=T['lines'];END=T['end'];N=int(END*SR)+SR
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
c=C['hook'];k=c[1]+.35;put(sfx,shimmer(),.02,db(-15));fizz(0,c[1],7,-19);wh(c[1],-10,1);pop(k,-6);put(sfx,shimmer(),k+.03,db(-9))
c=C['carry'];n=int(1.5*SR);q=np.arange(n)/SR;y=((q*(62-14*q))%1*2-1)*.5;y=np.convolve(y,np.ones(60)/60,'same');put(sfx,fade(np.stack([y,y],1),.05,.5),S['carry'],db(-6));hiss(S['carry']+.7,S['carry']+1.1,-15,1500,5000,.02,.2);rattle(S['carry']+.1,S['carry']+.9,-22);air(c[3]-.1,E['carry'],-19)
c=C['pre'];wh(c[1]-.25,-11,2);put(sfx,shimmer(),c[1]-.02,db(-11));k=c[2]-.1
for i in range(34):put(sfx,clank(rng.uniform(1100,1900),.10,.6),k+.05+i*.042,db(-15-3*rng.random()),rng.uniform(-.4,.4))
clunk(k+1.5,-9);put(sfx,shimmer(),c[3]+.1,db(-11))
c=C['tube'];wh(S['tube']+.05,-11,0);put(sfx,thud(60,.4,.4),S['tube']+.45,db(-10));put(sfx,shimmer(),c[2],db(-10))
c=C['heat'];wh(c[1],-11,1);clunk(c[1]+.5,-11);hiss(c[1],c[2],-19,5000,14000,.1,.3,160);n=int((E['heat']-c[2]+.2)*SR);f=np.tile(FIRE,(n//len(FIRE)+2,1))[:n];put(sfx,fade(f/np.abs(f).max(),.3,.3),c[2]-.1,db(-13));put(sfx,shimmer(),c[3]+.1,db(-15))
c=C['blow'];wh(S['blow']+.1,-11,3);put(sfx,clank(900,.4,.4),c[1]-.1,db(-10));n=int((c[2]-c[1]+.2)*SR);q=np.arange(n)/SR;y=np.sin(2*np.pi*(150*q+90*q*q))*.6;put(sfx,fade(np.stack([y,y],1),.05,.1),c[1]-.05,db(-14));air(c[2],c[3]+.8,-7);pop(c[3]+.7,-6);put(sfx,shimmer(),c[3]+.75,db(-10))
c=C['wob']
for i in range(1,7):
    t=S['wob']+i*.42
    if t<E['wob']-.1:pop(t,-12);sprg(t,-13,170+45*(i%3))
c=C['mold'];wh(S['mold']+.05,-10,2);clunk(c[1]+.02,-3);air(c[1]+.15,c[1]+.8,-8);wh(c[2]+.15,-10,3);put(sfx,shimmer(),c[2]+.3,db(-9))
c=C['bulge'];water(S['bulge']+.1,c[1]+.6,-12);bubs(c[1],c[3],-17,46);sprg(c[2],-11,90);put(sfx,thud(70,.4,.4),c[2]+.1,db(-7));l=c[3]+.39;wh(l-.35,-9,1);boom(l,-2);put(sfx,wood(150),l,db(-5));put(sfx,thud(80,.3,.4),l+.25,db(-9))
c=C['round'];sprg(c[1],-14,140);put(sfx,shimmer(),c[1]+.3,db(-10));bubs(S['round'],E['round'],-21,30)
c=C['fall'];boom(S['fall']+.35,-9)
for i in range(3):put(sfx,wood(210),S['fall']+.55+i*.24,db(-14))
l=c[2]+.17;wh(l-.35,-10,0);boom(l,-3);put(sfx,wood(140),l,db(-6));put(sfx,thud(85,.3,.4),l+.25,db(-10))
c=C['petal']
for j in range(5):pop(c[2]+.05+j*.07,-11);put(sfx,clank([880,990,1100,1320,1480][j],.4,.05),c[2]+.05+j*.07,db(-11))
l=c[3]+.1;boom(l,-4);put(sfx,wood(160),l,db(-7));put(sfx,shimmer(),l+.05,db(-10))
c=C['reveal'];wh(S['reveal']+.05,-11,2)
for j in range(5):put(sfx,clank([880,1100,1320,1480,1760][j],.5,.05),c[2]+j*.06,db(-9))
put(sfx,shimmer(),c[2],db(-9))
c=C['vent'];h=c[2]+.25;ratch(c[1],h,9,-12);hiss(c[1]+.2,h,-22,4000,13000,.3,.05);pop(h,-1);boom(h,-3);hiss(h,E['vent']+.1,-9,1500,12000,.005,.6,160);wh(h+.12,-9,1)
c=C['slit'];cu=c[1]+.25
for j in range(5):put(sfx,ANV[j%2],cu+j*.05,db(-15));hiss(cu+j*.05,cu+j*.05+.2,-13,2500,11000,.01,.1)
g=c[2]-.05;clunk(g-.12,-12);hiss(g,E['slit']+.1,-9,2500,13000,.02,.7);put(sfx,shimmer(),c[3],db(-12))
c=C['end'];put(sfx,shimmer(),S['end']+.05,db(-12));boom(S['end']+.03,-8);q=np.tile(load('bsb/0813.mp3'),(2,1));q/=np.abs(q).max();put(sfx,fade(q[:int((E['end']-S['end']+.1)*SR)],.05,.25),S['end']+.1,db(-9))
c=C['gag'];h=c[2]-.08
t=S['gag']+.1
while t<h-.05:splash(t,-15);wh(t,-17);t+=.185
pop(h,0);boom(h,-1);air(h,END-.1,-5);splash(h+.3,-8,True);splash(h+.75,-9,True);wh(h+.2,-8,1)
bi=load('bsb/0097.mp3')[SR*2:SR*2+N];put(bed,bi/np.sqrt((bi**2).mean()),0,db(-42))
for i,l in enumerate(L):
    v=load(f'v/{i:02d}.wav');put(voice,v,l['t'],1)
voice*=db(-17)/np.sqrt((voice[np.abs(voice).max(1)>.01]**2).mean())
bgm=load('bgm.mp3')[:N];bgm/=np.sqrt((bgm**2).mean());fo=int(1.2*SR);e=int(END*SR);bgm[e-fo:e]*=np.linspace(1,0,fo)[:,None];bgm[e:]=0
dull=lp(bgm,420);op=np.ones(N)
def seg(a,b,v):op[int(a*SR):int(b*SR)]=v
for p,q in(('carry','pre'),('wob','mold'),('bulge','round'),('fall','petal'),('vent','slit')):seg(S[p],S[q],0)
gate=np.ones(N)
def cut(a,b):gate[int(a*SR):int(b*SR)]=0
cut(C['carry'][3]-.05,S['pre']);cut(C['bulge'][3]+.3,S['round']);cut(C['fall'][2]+.1,S['petal']);cut(C['reveal'][1],C['reveal'][2]-.05);cut(C['vent'][2],C['vent'][2]+.25);cut(C['gag'][2]-.1,END)
sm=lambda v,ms:(lambda k,c:(c[k:]-c[:-k])[:N]/k)(int(ms*48),np.cumsum(np.pad(v,(int(ms*24)+1,int(ms*24)+1),'edge')))
op=sm(op,120)[:,None];gate=sm(gate,30)[:,None];lift=np.ones(N);lift[int(S['end']*SR):int(S['gag']*SR)]=1.35;lift=sm(lift,300)[:,None]
bgm=(bgm*op+dull*1.1*(1-op))*gate*lift
env=np.convolve(np.abs(voice).max(1)[::480],np.ones(12)/12,'same');duck=np.interp(np.arange(N),np.arange(len(env))*480,1-.35*np.clip(env/.06,0,1))[:,None]
m=voice+sfx*db(-1.5)*(duck*.6+.4)+bed*1.0+bgm*db(-28.5)*duck
m=np.tanh(m*1.05)[:e]
with wave.open('mix.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(m,-1,1)*32767).astype('<i2').tobytes())
r=lambda x:round(20*np.log10(np.sqrt((x[:e]**2).mean())+1e-9),1);print('voice',r(voice),'sfx',r(sfx*db(-1.5)),'bed',r(bed),'bgm',r(bgm*db(-28.5)))
