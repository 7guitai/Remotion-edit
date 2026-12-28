import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
air(.1,.14);rumble(0,1,.07);big(1.05,.26);[tap(1.1+i*.35,.1) for i in range(5)];pick(P('q',1),.13)
a=A('ans');air(a-.05,.08,1);tap(a+.1);air(P('ans',1),.07);pick(P('ans',1)+.35,.16)
for k,n in(('a1',4),('a2',9)):
    x=A(k);air(x-.05,.07);[pick(x+.12+i*.07,.13) for i in range(n)];air(P(k,1)+.05,.08,2);big(P(k,1)+.33,.2)
air(A('a3')-.05,.07);tap(A('a3')+.4);tap(P('a3',1),.15)
b=A('b1');air(b-.05,.07,1);pick(b+.12,.15);pick(b+.52,.15);c=P('b1',1)+.1;air(c+.05,.15,1);tap(c+.1,.2)
d=A('b2');[air(d+.15+i*.2,.09,i) for i in range(5)];[pick(d+1.0+i*.09,.14) for i in range(4)];big(d+1.32,.28)
e=A('b3');air(e-.05,.07);air(e+.2,.09,2);pick(e+.6,.17);tap(P('b3',1),.15)
f=A('c1');rise(f,f+3.4,.07);[tick(f+.3+i*.068,.09) for i in range(48)]
h=A('c2');air(h-.08,.13,1);big(h+.05,.24);z=P('c2',0)+.77;air(z-.1,.1);big(z,.34);tap(P('c2',1))
air(A('how')-.05,.07,2);tap(A('how')+.05);tap(P('how',1),.16)
u=A('u1');air(u+.15,.12);pick(u+.5,.14);v=P('u1',1);air(v,.06);pick(v+.25,.13);air(v+.3,.06,1);pick(v+.6,.15);tap(v+.4)
w=A('u2');air(w-.05,.07);[(air(w+.15+i*.3,.07,i),pick(w+.4+i*.3,.15)) for i in range(7)];tap(P('u2',1),.15)
n=A('next');air(n-.05,.08);[tap(n+.15+i*.25,.15) for i in range(4)];tap(n+.4);se(2520,P('next',1)-.2,.1);big(P('next',1)+.17,.2);x=P('next',2);tap(x-.05);se(2520,x+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(A('c2')-.1,A('c2')+.4)])
