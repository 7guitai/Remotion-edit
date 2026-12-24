import json,subprocess,numpy as np,os,wave
os.chdir('/home/user/bridge/audio');SR=48000;T=json.load(open('timing.json'));L=T['lines'];END=T['end'];N=int(END*SR)+SR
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
for i,a in enumerate(ids):
    if i:wh(S[a]-.03,-17)
c=C['hook'];wh(.1,-14);stones(.15,c[1]+.7,8);[splash(t) for t in(.1,.5,.95,1.4)];stones(c[1]+.8,c[3]-.2,10);stones(c[3]-.2,c[3]+1,9);put(sfx,thud(48,.6,.6),c[3]+1.0,db(-8))
c=C['sweep'];stones(S['sweep']+.1,c[1]+.9,6,-11);[splash(S['sweep']+x) for x in(.15,.6,1.1)];splash(c[2]-.05,-7,True);splash(c[2]+.5,-9,True);splash(c[3],-10,True);stones(c[2]+.1,c[3]+.7,9,-12)
c=C['logs'];[ (put(sfx,thud(58,.4,.8,700),c[1]-.62+k*.15+.42,db(-9)),put(sfx,wood(130+k*6),c[1]-.62+k*.15+.42,db(-14))) for k in range(int((c[2]-c[1]+.2)/.15))];put(bed,lp(load('bsb/0149.mp3')[:int((c[2]-S['logs'])*SR)],1500),S['logs'],db(-6))
woods(c[2],E['logs']-.5,14,-10,110,210);[splash(c[2]+k*.22,-13) for k in range(6)];put(sfx,wood(100),E['logs']-.5,db(-7))
c=C['leak'];x=load('bsb/0507.mp3')[:int((E['leak']-c[1]+.1)*SR)];x[:int(.2*SR)]*=np.linspace(0,1,int(.2*SR))[:,None];x[-9600:]*=np.linspace(1,0,9600)[:,None];put(sfx,x,c[1],db(-11));[splash(c[1]+.05+k*.17,-15) for k in range(9)]
c=C['clay'];woods(S['clay']+.02,c[1]-.5,13,-10,110,210);[splash(S['clay']+k*.25,-14) for k in range(4)];[put(sfx,MUD if k%3==0 else thud(80+rng.random()*40,.2,.8,500),c[1]+.1+k*.125,db(-12),rng.uniform(-.5,.5)) for k in range(int((E['clay']-c[1]-.4)/.125))]
c=C['name'];put(sfx,shimmer(),c[1]-.15,db(-13));put(sfx,thud(50,.6,.4),c[1]-.12,db(-8))
c=C['pump'];x=load('bsb/0871.mp3')[SR:int((c[1]-S['pump']+1.1)*SR)];x[-14400:]*=np.linspace(1,0,14400)[:,None];put(sfx,x,S['pump']+.1,db(-13));q=load('bsb/2516.mp3')[SR*3:int((c[1]-S['pump']+3)*SR)];put(sfx,q,S['pump'],db(-14));woods(S['pump']+.02,S['pump']+.3,3,-9,100,160);put(sfx,shimmer(),c[2]-.1,db(-16))
c=C['sink'];stones(S['sink']+.05,c[1]-.1,8,-10);r=lp(rs.standard_normal((int((E['sink']-c[2]+.2)*SR),2)),110);r/=np.abs(r).max();r*=np.hanning(len(r))[:,None]**.5;put(sfx,r,c[2]-.15,db(-5));[put(sfx,MUD,c[2]+k*.27,db(-11)) for k in range(5)];stones(c[2]+.2,E['sink']-.3,5,-15)
c=C['piles'];a=S['piles']+.45;b=E['piles']-.7;n=int((b-a)/.17)
for k in range(n):put(sfx,wood(120+rng.random()*70),a+k*.17,db(-10-2*rng.random()),rng.uniform(-.4,.4));put(sfx,thud(66,.22,.4),a+k*.17,db(-12))
put(sfx,thud(45,.7,.5),b+.1,db(-6))
c=C['pier'];stones(S['pier']+.05,c[1]+.5,11,-10);stones(c[1]+.6,c[2]+.6,6,-10);wh(c[3]-.6,-10,2);splash(c[3]-.3,-7,True);splash(c[3]+.3,-12,True)
c=C['arch'];woods(c[1]-.1,c[2]+.1,16,-10,200,420);stones(c[2]+.1,E['arch']-.05,10,-10)
c=C['fall'];wh(c[0]+.8,-9,1);woods(c[0]+.8,c[0]+1.5,6,-13,180,360);stones(c[1]-.1,c[1]+.6,8,-10);[splash(c[1]+.75+k*.16,-7 if k%2==0 else -9,k%2==0) for k in range(6)]
c=C['key'];a=c[2]-.05;wh(a+.05,-11,0);put(sfx,thud(70,.4,.8),a+.32,db(-7));[ (put(sfx,GAV,a+x,db(-7+i)),put(sfx,thud(60-i*6,.5,.8,1800),a+x,db(-7+1.5*i))) for i,x in enumerate((.45,.85,1.25))];put(sfx,shimmer(),a+1.35,db(-15))
c=C['load'];wh(c[1]+.2,-10,1);woods(c[1]+.1,c[1]+.8,6,-13,180,360);[splash(c[1]+.45+k*.14,-13) for k in range(3)];stones(c[1]+.6,c[2]+.35,12,-11);q=load('bsb/2516.mp3')[SR*8:int(8*SR+(E['load']-c[2]+.2)*SR)];put(sfx,q,c[2]-.1,db(-11));[put(sfx,thud(58,.2,.6,500),c[2]+k*.31,db(-13)) for k in range(int((E['load']-c[2])/.31))]
c=C['end'];put(sfx,shimmer(),S['end']+.05,db(-12));put(sfx,thud(50,.6,.5),S['end'],db(-9));q=np.tile(load('bsb/0813.mp3'),(2,1));q/=np.abs(q).max();q=q[:int((END-S['end'])*SR)];q[-19200:]*=np.linspace(1,0,19200)[:,None];put(sfx,q,S['end']+.1,db(-9))
# river bed + birds
riv=load('bsb/2754.mp3')[SR*5:SR*5+N];put(bed,riv/np.sqrt((riv**2).mean()),0,db(-33));bi=load('bsb/0097.mp3')[SR*2:SR*2+N];put(bed,bi/np.sqrt((bi**2).mean()),0,db(-40))
for i,l in enumerate(L):
    v=load(f'v/{i:02d}.wav');put(voice,v,l['t'],1)
voice*=db(-17)/np.sqrt((voice[np.abs(voice).max(1)>.01]**2).mean())
bgm=load('bgm.mp3')[:N];bgm/=np.sqrt((bgm**2).mean());fo=int(1.2*SR);e=int(END*SR);bgm[e-fo:e]*=np.linspace(1,0,fo)[:,None];bgm[e:]=0
env=np.convolve(np.abs(voice).max(1)[::480],np.ones(12)/12,'same');duck=np.interp(np.arange(N),np.arange(len(env))*480,1-.35*np.clip(env/.06,0,1))[:,None]
m=voice+sfx*db(-1.5)*(duck*.6+.4)+bed*1.0+bgm*db(-32.5)*duck
m=np.tanh(m*1.05)[:e]
with wave.open('mix.wav','wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(m,-1,1)*32767).astype('<i2').tobytes())
r=lambda x:round(20*np.log10(np.sqrt((x[:e]**2).mean())+1e-9),1);print('voice',r(voice),'sfx',r(sfx*db(-1.5)),'bed',r(bed),'bgm',r(bgm*db(-32.5)))
