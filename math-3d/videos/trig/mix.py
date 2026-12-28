import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
def swing(a,b,g=.09): # 棒が上がり下がりするたびに風の音
    k=0;t=a
    while t<b:air(t,g,k);k+=1;t+=math.pi/2.6
swing(.25,A('s1')-.2);rumble(0,.6,.05);big(.03,.18);pick(P('ans',1)+.5,.14);tap(P('ans',1))
s=A('s1');air(s-.05,.07);tap(s+.1);air(P('s1',1)+.05,.12,1);big(P('s1',1)+.42,.18)
for i,(l,k) in enumerate((('s2',.45),('s3',.4))):
    a=A(l);air(a-.05,.07,i);rise(a+.1,a+1.1,.045);pick(a+1.1,.15);tap(P(l,1)-.05);big(P(l,1)+k,.17)
air(A('s4')-.05,.08);tap(A('s4')+.1);tap(A('s4')+.35);pick(P('s4',1)+.05,.1)
a=A('t1');air(a-.05,.07,1);tap(a+.4);[tick(a+.3+i*.07,.06) for i in range(14)];pick(P('t1',1),.12);big(P('t1',1)+.7,.2)
b=A('t2');[tick(b+.1+i*.055,.06) for i in range(32)];rise(b+.1,Z('t2')-.1,.05);big(Z('t2')-.08,.26);se(2520,P('t3',1),.12)
air(A('how')-.05,.07,2);tap(A('how')+.15);tap(P('how',1)+.1,.16)
u=A('u1');air(u-.05,.08);[tap(u+.15+i*.17,.09) for i in range(10)];se(2520,u+1.85,.1);air(P('u1',1)+.1,.09,1);pick(P('u1',1)+.5,.15);air(P('u1',1)+.7,.09,2);pick(P('u1',1)+1.1,.15);tap(A('u2')+.05);tap(A('u2')+.35)
w=A('w1');air(w-.05,.1);swing(w+.2,Z('w2'),.07);rise(P('w1',1)-.5,P('w1',1)+.8,.04);big(P('w1',1),.2);tap(A('w2')+.05);big(P('w2',1),.18)
n=A('next');air(n-.05,.08);tap(n+.3);[tap(P('next',1)-.1+i*.07,.13) for i in range(9)];q=P('next',2);tap(q-.05);se(2520,q+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(Z('t2')-.12,A('t3')+.05)])
