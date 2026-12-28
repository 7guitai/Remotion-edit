# 音の共通部品。videos/<id>/mix.py から from mixlib import * 。VID は mix.py の場所から決まる
import json,subprocess,math,sys,os,numpy as np
ROOT=os.path.dirname(os.path.abspath(__file__));os.chdir(os.path.dirname(os.path.abspath(sys.argv[0])))
SR=48000;T=json.load(open('timing.json'));L=T['lines'];END=T['end'];N=int(END*SR);I={l['id']:l for l in L}
BGM=os.environ.get('BGM') or f"{ROOT}/bgm/{json.load(open('script.json'))['bgm']}.mp3"
A=lambda i:I[i]['t'];P=lambda i,j:I[i]['caps'][j][0];Z=lambda i:A(i)+I[i]['dur']
load=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def add(b,x,t,g):
    a=int(t*SR)
    if a<0:x=x[-a:];a=0
    x=x[:max(0,N-a)];b[a:a+len(x)]+=x*g
voice=np.zeros(N,np.float32);fx=voice.copy();V=[]
for i,l in enumerate(L):
    v=load(f'v/{i:02d}.wav');v*=.11/np.sqrt(np.mean(v[np.abs(v)>.01]**2));V.append(v);add(voice,v,l['t'],1)
def sm(n):
    x=load(f'{ROOT}/se/{n}.mp3');e=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'));return x/e.max(),e.argmax()/SR
SE={n:sm(n) for n in(1468,1471,1461,1143,2299,2568,3124,2364,2585,2520)}
def se(n,t,g):x,p=SE[n];add(fx,x,t-p,g)          # 音のいちばん強い所を t に合わせる
air=lambda t,g=.09,k=0:se((1468,1471,1461)[k%3],t,g) # 場面の送り
tap=lambda t,g=.12:se(2568,t,g)                     # 字が出る・足音
pick=lambda t,g=.12:se(3124,t,g)                    # 物が決まる
tick=lambda t,g=.05:se(2585,t,g)                    # 数字が進む
def big(t,g=.24):se(2299,t,g);se(2364,t,g*.45)      # 大きな場面
def stretch(x,r):return np.interp(np.arange(0,len(x),r),np.arange(len(x)),x).astype(np.float32)
def fade(x,a=.05,b=.1):n,m=int(a*SR),int(b*SR);x=x.copy();x[:n]*=np.linspace(0,1,n);x[-m:]*=np.linspace(1,0,m);return x
def rumble(a,b,g,up=0): # 低いうなり（2299 をゆっくり重ねる）
    x=stretch(SE[2299][0],.6);x=x[:int(.7*SR)];t=a
    while t<b-.2:add(fx,fade(x,.05,.3),t,g*(1+up*(t-a)/(b-a)));t+=.16
def rise(a,b,g,down=False): # 風の音を伸ばして、上がる・落ちる
    x=SE[1471][0];n=int((b-a)*SR);r=np.linspace(.35,1.1,n);r=r[::-1] if down else r;ix=np.cumsum(r);ix=ix%(len(x)-1) if ix[-1]>len(x)-1 else ix;add(fx,fade(np.interp(ix,np.arange(len(x)),x).astype(np.float32),.1,.1),a,g*3)
    k=0;t=a
    while t<b:tick(t,.05);t+=.16*(1-.6*(t-a)/(b-a))
def finish(bgm,g=.036,cuts=[],start=0):
    bg=load(bgm)[int(start*SR):];bg=np.tile(bg,int(N/len(bg))+1)[:N];bg=bg/np.sqrt(np.mean(bg**2))*g;env=np.ones(N,np.float32)
    for l in L:env[int(l['t']*SR):int((l['t']+l['dur'])*SR)]=.62
    for a,b in cuts:env[int(a*SR):int(b*SR)]=0      # 曲を止めて間を作る
    k=int(.12*SR);env=np.convolve(env,np.ones(k)/k,'same')*np.clip((END-np.arange(N)/SR)/.25,0,1)
    x=np.tanh((voice+fx+bg*env)*1.4).astype(np.float32)
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000','-ac','2','mix.wav'],input=x.tobytes())
