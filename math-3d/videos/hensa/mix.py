import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
air(.0,.08);[pick(.1+i*.06,.1) for i in range(9)];tap(.55,.16);tap(.67,.16);c=P('q',1);big(c+.36,.26);big(c+.96,.34)
def st(t):air(t,.1,1);tap(t+.42,.24)
a=A('ans');air(a-.05,.08);tap(a+.4,.16);b=P('ans',1);tap(b,.14);st(b+.1);st(b+.6)
d=A('a1');[pick(d+.1+i*.06,.09) for i in range(8)];air(d+.45,.12,2);big(d+.8,.26);tap(P('a1',1),.2)
e=A('b1');air(e-.05,.07);rise(e+.1,e+2.7,.06);tap(e+.1,.14);tap(P('b1',1)+.05,.16)
f=A('b2');air(f-.05,.07);tap(f+.1,.16);[tick(f+.2+i*.09,.05) for i in range(12)];g=P('b2',1);[tap(g+x,.17) for x in(0,.2,.35)]
h=A('b3');air(h-.05,.07);tap(h+.3,.13);air(h+.15,.1,1);tap(h+.82,.24);i=P('b3',1);[tap(i+x,.18) for x in(0,.8,.95)]
j=A('c1');air(j-.05,.08);rise(j+.1,j+1.2,.07);tap(j+.1,.13);tap(P('c1',1),.18)
k=A('c2');air(k-.05,.07);[tap(k+x,.16) for x in(.1,.4,.55)];l=P('c2',1);tap(l,.16);st(l+.1);st(l+.6)
m=A('c3');air(m-.1,.12);[pick(m+x,.2) for x in(.02,.25,.6)];big(P('c3',1),.42)
n=A('d1');air(n-.05,.07,2);tap(n+.05);tap(P('d1',1),.18)
o=A('d2');air(o-.05,.07);tap(o+.1,.13);tap(o+1.0,.12);p=P('d2',1);air(p+.05,.16,1);tap(p,.16);pick(p+.65,.24)
q=A('d3');air(q-.05,.07);[tap(q+x,.13) for x in(.1,.3,.65)];r=P('d3',1);tap(r,.2);tap(r+.3,.2)
s=A('u1');[pick(s+.1+i*.06,.09) for i in range(8)];tap(s+.1,.14);t=P('u1',1);tap(t+.8,.16);st(t+.95)
o=A('next');air(o-.05,.08);tap(o+.35);p=P('next',1);air(p+.05,.18,1);pick(p+.55,.24);tap(p+.1,.12);x=P('next',2);tap(x-.05);se(2520,x+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(P('c3',1)-.15,P('c3',1)+.35)])
