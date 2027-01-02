import json,subprocess,numpy as np,glob
SR=48000;T=json.load(open('timing.json'));L=T['lines'];END=T['end'];N=int(END*SR);P=SR*2
rs=np.random.default_rng(3);db=lambda d:10**(d/20)
def load(f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
sfx=np.zeros((N+P,2));vo=np.zeros((N+P,2));bg=np.zeros((N+P,2))
def put(b,x,t,g=0,pan=0):
    if x.ndim==1:x=np.stack([x,x],1)
    s=max(0,int(t*SR));x=x[:len(b)-s];b[s:s+len(x)]+=x*db(g)*np.array([1-max(0,pan),1+min(0,pan)])
nz=lambda x:x/(np.abs(x).max()+1e-9);q=lambda d:np.arange(int(d*SR))/SR
def bp(x,a,b):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);H=1/np.sqrt(1+(f/b)**6)*(1/np.sqrt(1+(a/np.maximum(f,1))**6));return np.fft.irfft(X*H,len(x))
ns=lambda d,a,b:nz(bp(rs.standard_normal(int(d*SR)),a,b))
def osc(f):return np.sin(2*np.pi*np.cumsum(f)/SR)
def thud(f=75,d=.4,n=.5,br=1200):t=q(d);return nz(osc(f*(1+1.2*np.exp(-t/.025)))*np.exp(-t/(d*.28))+n*ns(d,80,br)*np.exp(-t/.03))
def wood(f):t=q(.22);return nz(sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/e) for r,a,e in[(1,1,.05),(2.4,.5,.025),(4.1,.3,.014)])+.5*ns(.22,300,5000)*np.exp(-t/.006))
def clank(f=900,d=.5,br=.5):t=q(d);return nz(sum(a*np.sin(2*np.pi*f*r*t+r)*np.exp(-t/(d*e)) for r,a,e in[(1,1,.3),(1.51,.7,.22),(2.27,.6,.16),(3.13,.5,.1),(4.6,.35,.06)])+br*2*ns(d,2000,12000)*np.exp(-t/.005))
def wh(d=.35,lo=400,hi=3500,up=True):
    t=q(d);u=t/d;a=ns(d,lo,lo*3);b=ns(d,hi/2,hi*2);k=u if up else 1-u;return nz((a*(1-k)+b*k)*np.sin(np.pi*u)**2)
def boing(f=260,d=.7,w=13):t=q(d);return nz(osc(f*(1+.35*np.sin(2*np.pi*w*t)*np.exp(-t/.3)+.5*t))*np.exp(-t/(d*.35)))
def pop(f=420,d=.18):t=q(d);return nz(osc(f*(1+5*t/d))*np.exp(-t/.05))
def squeak(f=900,d=.25):t=q(d);x=osc(f*(1.3-.6*t/d+.05*np.sin(2*np.pi*35*t)));return nz((x+.4*np.sign(x)*.5)*np.sin(np.pi*t/d)**.5)
def chime(fs,st=.06,dec=.4):
    o=np.zeros(int((dec*3+st*len(fs))*SR))
    for i,f in enumerate(fs):
        t=q(dec*3);y=(np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t)*np.exp(-t/.1))*np.exp(-t/dec);s=int(i*st*SR);o[s:s+len(y)]+=y[:len(o)-s]
    return nz(o)
def slam():return nz(np.pad(thud(95,.5,1,3000),(0,0))+.5*clank(330,.5,1)[:int(.5*SR)])
def whistle(d):
    t=q(d);x=osc(2700+160*np.sign(np.sin(2*np.pi*28*t)))+.25*ns(d,2000,6000);e=np.minimum(1,np.minimum(t/.02,(d-t)/.04));return nz(x*e)
def snore(d=.9):
    t=q(d);p=np.maximum(0,np.sin(2*np.pi*27*t))**3;return nz((ns(d,120,900)*p+.5*osc(85+12*np.sin(np.pi*t/d))*p)*np.sin(np.pi*t/d)**.7)
def curtain(d=.35):
    o=ns(d,1500,9000)*np.sin(np.pi*q(d)/d)**.5*.8
    for i in range(9):y=clank(2600+rs.integers(0,900),.06,.3);s=int(i*d/10*SR);o[s:s+len(y)]+=.35*y[:len(o)-s]
    return nz(o)
def step():return thud(110,.16,.9,2500)
B={l['id']:l for l in L};C=lambda i,k=0:B[i]['caps'][k][0];S={l['id']:l['t']-.03 for l in L};ids=[l['id'] for l in L]
def flush(d=1.0,g0=1):
    t=q(d);x=ns(d,300,5000)*np.minimum(1,t/.04)*np.exp(-np.maximum(0,t-.35)/.16)+.5*osc(190+260*np.minimum(1,t/.4))*np.exp(-np.maximum(0,t-.3)/.12)*np.minimum(1,t/.05);return nz(x)
def splash(d=.8):
    t=q(d);x=ns(d,400,7000)*np.minimum(1,t/.02)*np.exp(-t/.2)
    for _ in range(22):
        a=rs.integers(0,int(d*.7*SR));u=q(.05);y=osc(rs.uniform(500,1500)*(1+6*u))*np.exp(-u/.015)*.5;x[a:a+len(y)]+=y[:len(x)-a]
    return nz(x)
def plop(f=300):t=q(.2);return nz(osc(f*(1+5*t))*np.exp(-t/.05)+.3*ns(.2,500,3000)*np.exp(-t/.02))
def wet():t=q(.4);return nz(ns(.4,150,1800)*np.exp(-t/.07)+.8*osc(140*np.exp(-t/.1)+50)*np.exp(-t/.1))
def ding():t=q(1.3);return nz(sum(np.sin(2*np.pi*f*t)*np.exp(-t/e) for f,e in[(784,.5),(1568,.25),(2352,.12)]))
def hum(d,f=95):t=q(d);return nz((ns(d,60,420)+.35*osc(f+0*t)+.15*osc(2*f+0*t))*np.minimum(1,t/.2)*np.minimum(1,(d-t)/.2))
for i,l in enumerate(L):
    v=load(f'voice/{i:02d}.wav');put(vo,v,l['t'])
    if i:put(sfx,wh(.32,500+rs.integers(0,300),3200,i%2==0),S[l['id']]-.16,-17)
def cabin(a,b,g=-21):put(sfx,hum(b-a),a,g)
cabin(0,S['dry']);cabin(S['press'],S['speed'],-24);cabin(S['loop'],END,-21)
put(sfx,splash(.6),0,-8);put(sfx,thud(80,.4,.6),0,-6);t=C('hook',3)-.02;put(sfx,thud(150,.25,1,4000),t,-4);put(sfx,pop(600),t+.02,-12)
s1=C('slosh',1)-.4;put(sfx,thud(60,.6,.7),s1,-3)
for a,g in[(s1,-3),(s1+.45,-6),(s1+.95,-5)]:put(sfx,splash(.9),a,g)
d=C('dry',1)+.05;put(sfx,nz(osc(700*np.exp(-q(.7)/.5))*np.sin(np.pi*q(.7)/.7)),S['dry']+.25,-15);put(sfx,pop(300,.3),d,-3);put(sfx,clank(900,.4,.4),d+.03,-10)
put(sfx,wet(),S['stuck']+.1,-8);put(sfx,boing(180,.5,9),S['stuck']+.12,-12)
for i in range(4):put(sfx,clank([1500,1700][i%2],.08,1),C('stuck',1)+.1+i*.28,-9)
k=C('suck',1)+.05;put(sfx,hum(k-S['suck'],160),S['suck'],-16);put(sfx,flush(1.15),k-.05,-1)
put(sfx,pop(260,.25),C('press',2)-.03,-3);put(sfx,nz(ns(.7,1500,9000)*np.exp(-q(.7)/.3)),C('press',2)-.03,-11)
d=S['roar']-S['speed'];t=q(d);put(sfx,nz(ns(d,400,3800)*(.55+.45*np.sin(2*np.pi*9*t))*np.minimum(1,t/.1)),S['speed'],-9);put(sfx,nz(osc(300+500*np.minimum(1,t/.8))*np.minimum(1,t/.1)*(d-t)/d),S['speed'],-17)
for i in range(6):put(sfx,wh(.22,700,5000),S['speed']+.15+i*.37,-10,(-1)**i*.6)
r=C('roar',1);put(sfx,flush(r-S['roar']+.25),S['roar'],-3)
f1=C('fall',1)-.1;f2=C('fall',1)+.62;d=f2-S['fall']-.4;t=q(d);put(sfx,nz(osc(1700*np.exp(-t/1.2))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.05)),S['fall']+.4,-12);put(sfx,wet(),f2,0);put(sfx,thud(90,.3,.5),f2,-5);put(sfx,chime([392,370,349],.15,.2),f2+.35,-13)
for i in range(6):put(sfx,plop(260+40*(i%3)),S['tank']+.42+i*.27,-7,(-1)**i*.3)
put(sfx,chime([659,523],.25,.5),S['ground']+.1,-9);put(sfx,hum(C('ground',1)-S['ground'],120),S['ground'],-18)
for i in range(3):put(sfx,clank(1600,.08,1),C('ground',2)+i*.16,-9)
m1=C('pump',1)-.05;d=m1+1.1-S['pump']-.4;t=q(d);put(sfx,nz((osc(90+140*np.minimum(1,t/.5))+.6*ns(d,300,2500))*np.minimum(1,t/.15)*np.minimum(1,(d-t)/.2)),S['pump']+.42,-11);put(sfx,pop(300),S['pump']+.05,-9);put(sfx,flush(.8),m1+.1,-5);put(sfx,plop(),m1+.68,-7)
o=C('door',1)-.22;put(sfx,slam(),o+.12,0);put(sfx,wood(300),o+.14,-5)
for i in range(4):put(sfx,step(),S['door']+.25+i*.25,-13)
e=C('fold',1)-.1;put(sfx,wood(420),e-.1,-8);put(sfx,wood(300),e+.03,-5);put(sfx,wh(.3,400,2500),e-.3,-12)
a=C('faint',0)+.55;put(sfx,nz(osc(500*np.exp(-q(.4)/.4))*np.sin(np.pi*q(.4)/.4)),a-.1,-14);put(sfx,thud(70,.5,.8,1200),a+.32,-2)
for i in range(6):put(sfx,wood(190),C('faint',1)+.1+i*.15,-6)
w=C('open',1);put(sfx,clank(1400,.15,1),w-.1,-5);put(sfx,wood(420),w+.1,-9);put(sfx,chime([784,988,1175,1568]),w+.6,-10)
put(sfx,nz(ns(.6,600,3500)*np.sin(np.pi*q(.6)/.6)**2),C('smoke',1)+.35,-9);put(sfx,nz(ns(.25,2500,8000)),S['smoke']+.35,-19)
n=C('sensor',1)-.35
for i in range(9):
    b=n+i*.155
    if b<S['trash']-.08:t=q(.09);put(sfx,nz(np.sign(np.sin(2*np.pi*2300*t))*np.minimum(1,(.09-t)/.01)),b,-13)
z1=C('trash',1)+.35;z2=C('trash',2)-.3;put(sfx,wh(.25,700,4000),z1,-9);put(sfx,clank(800,.2,.8),z1+.27,-8);put(sfx,thud(60,.6,1,1500),z2,-2);d=S['ash']-z2;t=q(d);put(sfx,nz(ns(d,60,800)+.6*ns(d,1500,7000)*(rs.random(len(t))<.0012)*6)*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.05),z2,-7)
a=C('ash',1)-.03;put(sfx,clank(1250,.3,.9),a,-2);put(sfx,chime([1047,1319,1568]),C('ash',2),-11)
e=C('end',2);put(sfx,thud(150,.25,1,4000),e,-6);put(sfx,chime([523,659,784,1047,1319,1568],.07,.6),e,-8);d=1.3;t=q(d);cl=ns(d,900,6000)*(.3+nz(np.abs(ns(d,8,30))))*np.minimum(1,t/.1)*np.minimum(1,(d-t)/.5);put(sfx,nz(cl),e-.1,-15)
x=C('loop',0)+.5;put(sfx,ding(),x,-4);put(sfx,nz(hum(END-C('loop',2),45)*(.6+.4*np.sin(2*np.pi*13*q(END-C('loop',2))))),C('loop',2),-6);put(sfx,splash(.5),END-.3,-8)
# music: a = bouncy, silence on dark / alarm / fire / snore, c = scary part of the fire
A=load('bgm/a/bgm.mp3');X=load('bgm/c/bgm.mp3');st=A[:SR*20];on=int(np.argmax(np.abs(A).max(1)>.05));A=A[on:]
rms=lambda x:np.sqrt((x**2).mean());A/=rms(A[:SR*50]);cst=int(np.argmax(np.abs(X).max(1)>.05));X=X[cst:];X/=rms(X[:SR*12])
def seg(src,a,b,o,g,fi=.03,fo=.12):
    x=src[int(o*SR):int((o+b-a)*SR)].copy();i=int(fi*SR);j=int(fo*SR);x[:i]*=np.linspace(0,1,i)[:,None];x[-j:]*=np.linspace(1,0,j)[:,None];put(bg,x,a,g)
G=-31;seg(A,0,C('slosh',1)-.4,0,G);seg(A,S['dry'],C('suck',1),S['dry'],G);seg(A,S['press'],C('ground',1),S['press'],G);seg(A,S['pump'],C('door',1)-.22,S['pump'],G);seg(A,S['fold'],C('faint',0)+.55,S['fold'],G);seg(A,C('open',1),C('sensor',1)-.35,C('open',1),G);seg(X,S['trash'],S['ash'],0,G+1);seg(A,C('ash',1),C('loop',2),C('ash',1),G)
# voice ducking of sfx
env=np.convolve((np.abs(vo).max(1)>.02).astype(float),np.ones(2400)/2400,'same')[:,None]
vo/=rms(vo[np.abs(vo).max(1)>.02]);m=vo*db(-17)+sfx*db(-7)*(1-.30*env)+bg
m=m[:N];print('peak',np.abs(m).max(),'sfx rms',rms(sfx*db(-7)),'vo',rms(vo*db(-17)))
m=np.tanh(m*1.0)
import wave
w_=wave.open('mix.wav','wb');w_.setnchannels(2);w_.setsampwidth(2);w_.setframerate(SR);w_.writeframes((np.clip(m,-1,1)*32767).astype('<i2').tobytes());w_.close()
