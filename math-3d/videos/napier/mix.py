import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
def coins(a,b,g=.07,dt=.06): # コインが積もる音：pick を細かく重ねる
    t=a;k=0
    while t<b:se(3124,t,g*(.6+.4*((k*13)%7)/7));t+=dt*(.8+.4*((k*37)%10)/10);k+=1
# 0秒: 分け方が増えるたびに塔が伸び、天井に当たる
ST0,STD=.15,.27;HIT=ST0+STD*6+.15
air(.05,.1);tap(.1)
for i in range(6):pick(ST0+STD*i+.05,.1);tick(ST0+STD*i+.1,.05)
coins(.1,HIT-.1,.05);big(HIT,.26)
a=A('ans');air(a,.09,1);tap(a+.1);tap(a+.3);pick(a+.5,.12);big(P('ans',0)+.9,.16);tap(P('ans',1)+.05,.14)
# 1年で2倍
T1,T1e=A('box')+.15,P('box',1)+.35
air(A('box')-.05,.08,2);tap(A('box')+.05);rise(T1,T1e,.035);coins(T1e+.3,T1e+.55,.09,.04);big(T1e+.42,.18);tap(P('box',1),.1);tap(P('box',1)+.2,.14)
# 半年ごと
H1,H1e=A('half')+.2,P('half',1)+.25
air(A('half')-.05,.08);tap(A('half')+.05);rise(H1,H1e,.03);coins(H1e+.3,H1e+.5,.08,.045);pick(H1e+.42,.14)
[tap(P('half',1)+x,.08) for x in(0,.15,.3)];tap(H1e+.3,.09);tap(H1e+.45,.12)
H2,H2e=A('half2')+.05,A('half2')+1.05
tap(A('half2')+.05,.08);rise(H2,H2e,.03);coins(H2e+.3,H2e+.55,.09,.04);big(H2e+.42,.2);[tap(H2e+x,.08) for x in(0,.1,.2,.3)];tap(H2e+.55,.08);tap(P('half2',1)+.12,.16)
# 毎月・毎日
m=A('more');air(m-.05,.1,1);tap(m+.05);rise(m+.15,m+1.15,.035);coins(m+.15,m+1.15,.045,.09);pick(P('more',0)+.85,.14)
m2=P('more',1);air(m2,.07,2);tap(m2);rise(m2+.05,m2+.95,.035);coins(m2+.05,m2+.95,.04,.07);pick(m2+.85,.14)
air(A('how')-.05,.08);tap(A('how')+.05);tap(P('how',1)+.05,.16)
# 色分け
p=A('p1');air(p-.05,.08,1);tap(p+.05);tap(P('p1',0)+.6);t0=P('p1',1)-.05;air(t0,.1,2)
for k in range(7):pick(t0+k*.12+.5,.12*(1-k*.1))
tap(P('p1',1),.12)
q=A('p2');air(q-.05,.06);tap(q+.05,.12);tap(q+.7,.07);tap(q+.9,.12);c=P('p2',1);tap(c+.4,.07);pick(c+.9,.13)
r=A('p3');air(r-.05,.07,1);pick(r+.2,.12);tap(P('p3',1)+.2,.07);pick(P('p3',1)+.5,.1)
s=A('p4');air(s-.05,.07,2);tap(s+.05);pick(s+.6,.08);tap(P('p4',0)+.6,.14);pick(P('p4',1),.06)
# 全部足して天井
b=A('p5')+.1;air(b,.12);air(b+.3,.1,1)
for k in range(7):pick(b+(6-k)*.08+.5,.1)
c=P('p5',1);rise(c-.25,c+.1,.03);big(c+.1,.26);tap(c+.15,.14)
air(A('use')-.05,.08,1);tap(A('use')+.1);tap(P('use',1)+.05,.16)
# コーヒー
u=A('u1');air(u-.05,.08,2);tap(u+.1);c=P('u1',1);tap(c,.12);rise(c+.1,Z('u1'),.03,down=True)
v=A('u2');air(v-.05,.08);tap(v+.05)
for i in range(4):pick(v-.45+i*.22+.25,.11)
c=P('u2',1);[tap(c+x,.08) for x in(-.1,0,.05,.1)];big(c+.15,.16);tap(c+.25,.1)
# 次は f(x)
n=A('next');air(n-.05,.08,1);tap(n+.05);tap(n+.2,.14);tap(P('next',1))
k=0
while n+k/.75<END:
    t=n+k/.75;tick(t+.45,.05);pick(t+.55,.1);tap(t+.75,.08);k+=1
p=P('next',2);tap(p-.05);se(2520,p+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(HIT-.02,HIT+.35)])
