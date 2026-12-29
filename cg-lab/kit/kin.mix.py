c=C['hook'];b=c[1]-.05
for i in range(6):brushs(b+i/12,-8,.1);tick(b+i/12+.06,700+90*i,-13)
put(sfx,shimmer(),c[2],db(-6));pop(c[2],-5);boom(c[2],-7);wh(c[3],-9)
c=C['lick'];l0=c[2]-.15
for i in range(3):squish(l0+i*.36,-4,.3);water(l0+i*.36,l0+i*.36+.3,-13)
sprg(c[3]+.1,-11,240)
c=C['each'];h=c[2]-.08
for j in range(int((h-S['each'])/.17)):brushs(S['each']+j*.17,-12,.1);pop(S['each']+j*.17+.05,-17)
wh(h,-7)
for i in range(5):tick(h+.1+i*.1,520-50*i,-7);
sprg(c[3],-12,200)
c=C['idea'];put(sfx,shimmer(),c[1]-.05,db(-10));wh(c[2]-.1,-5);squish(c[2]-.05,-6,.6);n=int(.8*SR);q=np.arange(n)/SR;y=np.sin(2*np.pi*np.cumsum(np.linspace(180,620,n))/SR)*np.exp(-q/.5);put(sfx,fade(np.stack([y,y],1),.02,.2),c[2]-.05,db(-15));boom(c[3]+.45,-7)
c=C['eye'];squish(c[1]-.05,-4,.7);squish(c[1]+.55,-6,.7);put(sfx,clank(600,.3,.5),c[2]+.05,db(-6));wh(c[2]+.1,-9);pop(c[3]+.05,-5);put(sfx,shimmer(),c[3]+.05,db(-11))
c=C['parts']
for t0,f in((c[1],520),(c[2],640),(c[2]+.14,720),(c[2]+.54,420)):wh(t0,-12);pop(t0+.2,-6);tick(t0+.22,f,-6)
wh(c[3]-.05,-5);squish(c[3]-.05,-7,.5);put(sfx,shimmer(),c[3]+.05,db(-9))
c=C['stack']
for k in range(6):t=c[2]-.05+k*.24+.1;wh(t-.18,-15);tick(t,480+70*k,-3);put(sfx,wood(150+12*k),t,db(-6))
put(sfx,shimmer(),c[2]+1.5,db(-10))
c=C['fill'];a=S['fill']+.2;b=c[2]+.25
for i in range(24):pop(a+(b-a)*i/24,-12);tick(a+(b-a)*i/24,600+18*i,-15)
squish(b+.1,-5,.35);put(sfx,shimmer(),b+.12,db(-9))
c=C['wrap'];a=c[2]-.1;b=c[3]+.55;squish(a,-9,b-a)
for i in range(5):wh(a+(b-a)*i/5,-11,i%4)
pop(b,-5);put(sfx,shimmer(),b,db(-9))
c=C['huge'];wh(c[1]-.3,-8);boom(c[1]+.05,-1);rattle(c[1]+.1,c[1]+.8,-18,.09);wh(c[2]-.05,-10);ratch(c[2]-.05,c[2]+.3,12,-12)
for i in range(8):tick(c[3]-.1+i*.07,1200,-14)
sprg(c[3]+.5,-10,180)
c=C['mouth'];T=.42;b=c[1]-.1
for i in range(5):crunch(b+T*(i+.5),-9);tick(b+T*(i+.5),760,-9)
sprg(c[2]+.45,-11,230)
c=C['roll'];a=c[1]-.1;b=E['roll'];n=int((b-a)*SR);q=np.arange(n)/SR;y=lp(rng.normal(0,1,n),420)*(1+.6*np.sin(2*np.pi*3.2*q));put(sfx,fade(np.stack([y,y],1)/np.abs(y).max(),.15,.25),a,db(-9))
for i in range(4):wh(a+i*.5,-12,i%4)
squish(c[2]-.1,-6,.5);squish(c[3],-6,.6)
c=C['same'];n=int(1.0*SR);q=np.arange(n)/SR;y=np.sin(2*np.pi*np.cumsum(np.linspace(900,260,n))/SR);put(sfx,fade(np.stack([y,y],1),.1,.3),S['same']+.1,db(-19));wh(c[2]-.3,-4);put(sfx,shimmer(),c[3],db(-5));pop(c[3],-6)
c=C['reveal']
for i in range(4):brushs(S['reveal']+.15+i*.25,-13,.16)
sprg(c[1]+.2,-13,200);t=c[2]-.02;wh(t-.02,-3);boom(t,-2);put(sfx,shimmer(),t,db(-4))
for i in range(8):pop(t+i*.05,-11);tick(t+i*.05,500+80*i,-11)
c=C['cut'];T=.21
for i in range(int((E['cut']-S['cut'])/T)):t=S['cut']+i*T+.05;put(sfx,wood(190),t,db(-4));tick(t,980,-6);tick(t+.45,[1300,1500,1180][i%3],-15)
c=C['end'];put(sfx,shimmer(),S['end']+.05,db(-11));put(sfx,thud(48,.6,.6),S['end']+.08,db(-6));q=np.tile(load('bsb/0813.mp3'),(2,1));q/=np.abs(q).max();put(sfx,fade(q[:int((E['end']-S['end']+.1)*SR)],.05,.25),S['end']+.1,db(-9))
for i in range(26):tick(S['end']+.3+i*.075,rng.uniform(900,1700),-19)
c=C['gag'];boom(S['gag']+.3,-8);boom(c[1]+.05,-8);k=c[2]-.02;boom(k,-3);sprg(k+.05,-5,150)
n=int(1.0*SR);q=np.arange(n)/SR
for f in(233,247,349):y=np.sin(2*np.pi*f*q+3*np.sin(2*np.pi*6*q))*np.exp(-q/.5);put(sfx,np.stack([y,y],1),k,db(-15))
