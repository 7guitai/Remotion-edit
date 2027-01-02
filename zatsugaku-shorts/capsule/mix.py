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
for i,l in enumerate(L):
    v=load(f'voice/{i:02d}.wav');put(vo,v,l['t'])
    if i:put(sfx,wh(.32,500+rs.integers(0,300),3200,i%2==0),S[l['id']]-.16,-17)
t=C('hook',3)-.02;put(sfx,clank(520,.25),0,-12);put(sfx,thud(150,.25,1,4000),t,-5);put(sfx,pop(600),t+.02,-12)
put(sfx,slam(),C('dark',1)+.55,-2)
for i in range(4):put(sfx,clank([420,480,390,450][i],.35,.9),C('dark',3)+.15+i*.3,-8,[-.3,.3,-.3,.3][i])
put(sfx,boing(210,.9,11),C('long',1)+.1,-5);put(sfx,nz(ns(.3,150,1200)*np.exp(-q(.3)/.07)),C('long',2)+.1,-9)
for i,a in enumerate([C('bump',1)-.25,C('bump',1)+.35,C('bump',2)+.1,C('bump',2)+.75]):put(sfx,wood([330,290,350,230][i]),a,[-5,-4,-5,-1][i]);put(sfx,thud(90,.3,.4),a,-7)
r1=C('round',1)-.5;put(sfx,pop(260,.3),r1,-3);put(sfx,thud(80,.35,.5),r1,-7);t=q(1.2);f=ns(1.2,200,3500)*np.minimum(1,t/.1)*np.exp(-t/.35);put(sfx,f,C('round',1)+.05,-8);put(sfx,chime([1318,1760]),C('round',2)+.02,-13)
n=10
for i in range(n):put(sfx,pop(330*1.06**i,.14),S['full']+.12+i*(C('full',1)-.1-S['full']-.12)/n,-11,(-1)**i*.35)
put(sfx,nz(chime([392,311],.16,.3)),C('full',1)+.25,-10)
for i in range(8):put(sfx,thud(85+7*i,.25,.8,1800),S['stack']+.15+i*.18,-7+.3*i,(-1)**i*.2)
g=C('fall',1);put(sfx,wood(260),g-.3,-9);t=q(.85);put(sfx,nz(osc(1500*np.exp(-t/.7))*np.minimum(1,t/.03)*(1-t/.85)),g+.08,-10);put(sfx,thud(60,.5,.8,1500),C('fall',2)-.08,-4);put(sfx,chime([784,1047]),C('fall',2)+.5,-13)
for i,a in enumerate([C('step',1)+.35,C('step',2)+.15,C('step',2)+.62]):put(sfx,squeak([820,950,700][i],.24),a,-7);put(sfx,thud(120,.2,.5),a,-7)
for i in range(3):put(sfx,clank(1250,.1,.5),S['step']+.2+i*.28,-16)
k=C('ladder',1);put(sfx,clank(780,.5,.9),k+.05,-4)
for i in range(4):put(sfx,clank(1250,.1,.5),k+.45+i*.13,-15)
a2=C('alarm',1)-.25;a3=C('alarm',2)-.05;d=a3-a2+.95;t=q(d);ring=nz((np.sin(2*np.pi*2100*t)+.7*np.sin(2*np.pi*2840*t)+.4*np.sin(2*np.pi*4300*t))*(.35+.65*(np.sin(2*np.pi*19*t)>0))*np.minimum(1,(d-t)/.08));put(sfx,bp(ring,200,9000),a2,-11)
for i in range(6):put(sfx,pop(300+60*i,.14),a3+.02+i*.06,-10,(-1)**i*.5)
put(sfx,chime([523,659,784,1047,1319],.16,.7),C('light',1)-.05,-11)
t=q(.28)
for i in range(3):put(sfx,nz(ns(.28,300,1800)*np.sin(np.pi*t/.28)**2),S['air']+.3+i*.34,-13)
d=S['lock']-C('air',1);t=q(d);put(sfx,nz((ns(d,250,2600)+.15*osc(150+0*t))*np.minimum(1,t/.3)*np.minimum(1,(d-t)/.15)),C('air',1),-13);put(sfx,pop(700),C('air',2)+.05,-12)
o=C('lock',1)-.05;put(sfx,clank(620,.4,1),o,-3);put(sfx,clank(1500,.15,1),o+.09,-8);put(sfx,chime([880,1109,1319]),o+.25,-13)
put(sfx,whistle(.5),S['ban']+.08,-10);put(sfx,nz(sum(np.sign(np.sin(2*np.pi*f*q(.4)))for f in(196,207))*np.minimum(1,(.4-q(.4))/.05)),C('ban',1)+.2,-15)
b2=C('ban',2)-.05;d=S['why']-b2;t=q(d);fr=ns(d,60,700)+.5*ns(d,1500,6000)*(rs.random(len(t))<.0009).astype(float)*6;put(sfx,nz(fr)*np.minimum(1,t/.1)*np.minimum(1,(d-t)/.05),b2,-10)
for i in range(4):put(sfx,thud(130,.25,.7,1200),b2+.35+i*.36,-5,(-1)**i*.3)
w=C('why',1);put(sfx,curtain(.38),w-.05,-4);put(sfx,curtain(.3),w+.06,-10,.4);put(sfx,chime([1047,1319,1568]),w+.35,-13)
for i in range(4):put(sfx,wood(180+30*(i%2)),S['bag']+.12+i*.17,-13)
put(sfx,wh(.45,500,4000),C('bag',1)+.5,-8);put(sfx,chime([988,1319],.07,.2),C('bag',1)+.87,-9)
c=C('coin',2)+.12;put(sfx,thud(100,.3,.6),C('coin',1)+.15,-9);put(sfx,slam(),c,-5);put(sfx,clank(2300,.3,.3),c+.14,-11)
e=C('end',2);put(sfx,chime([523,659,784,1047,1319,1568],.07,.6),e,-8);d=1.4;t=q(d);cl=ns(d,900,6000)*(.3+nz(np.abs(ns(d,8,30))))*np.minimum(1,t/.1)*np.minimum(1,(d-t)/.5);put(sfx,nz(cl),e-.1,-15)
put(sfx,snore(1.0),S['snore']+.02,-4);put(sfx,step(),C('snore',1)+.1,-9);put(sfx,step(),C('snore',1)+.3,-9);put(sfx,clank(520,.25),END-.2,-14)
# music: a = bouncy, silence on dark / alarm / fire / snore, c = scary part of the fire
A=load('bgm/a/bgm.mp3');X=load('bgm/c/bgm.mp3');st=A[:SR*20];on=int(np.argmax(np.abs(A).max(1)>.05));A=A[on:]
rms=lambda x:np.sqrt((x**2).mean());A/=rms(A[:SR*50]);cst=int(np.argmax(np.abs(X).max(1)>.05));X=X[cst:];X/=rms(X[:SR*12])
def seg(src,a,b,o,g,fi=.03,fo=.12):
    x=src[int(o*SR):int((o+b-a)*SR)].copy();i=int(fi*SR);j=int(fo*SR);x[:i]*=np.linspace(0,1,i)[:,None];x[-j:]*=np.linspace(1,0,j)[:,None];put(bg,x,a,g)
G=-31;seg(A,0,C('dark',1)+.55,0,G);seg(A,S['long'],a2,S['long'],G);seg(A,C('light',1),S['ban']+.08,C('light',1),G);seg(X,b2,S['why'],0,G+1);seg(A,w,S['snore'],w,G);seg(A,C('snore',1),END,C('snore',1),G-1,.05,.02)
# voice ducking of sfx
env=np.convolve((np.abs(vo).max(1)>.02).astype(float),np.ones(2400)/2400,'same')[:,None]
vo/=rms(vo[np.abs(vo).max(1)>.02]);m=vo*db(-17)+sfx*db(-7)*(1-.30*env)+bg
m=m[:N];print('peak',np.abs(m).max(),'sfx rms',rms(sfx*db(-7)),'vo',rms(vo*db(-17)))
m=np.tanh(m*1.0)
import wave
w_=wave.open('mix.wav','wb');w_.setnchannels(2);w_.setsampwidth(2);w_.setframerate(SR);w_.writeframes((np.clip(m,-1,1)*32767).astype('<i2').tobytes());w_.close()
