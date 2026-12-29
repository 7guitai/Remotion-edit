import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
T1=.42;T2=P('q',1)+.38
def feed(t,hold=.1,out=None):
    air(t-.35,.1,1);pick(t,.2);air(t+hold,.12,2);tap(t+hold+.25,.2)
air(.0,.05)
for T in(T1,T2): feed(T);big(T+.5,.3);pick(T+.85,.14)
a=A('ans');air(a-.05,.08);tap(a+.05,.2);tap(a+.3,.18);b=P('ans',1);air(b-.1,.12,1);tap(b,.2)
c=A('a1');air(c-.05,.07);tap(c+.05,.14);feed(c+.25,P('a1',1)-c+.7);tap(P('a1',1)+.05,.18)
d=A('a2');big(d+.05,.26);tap(d+.3,.14);d=P('a2',1);tap(d+.1,.12);tap(d+.4,.22)
e=A('c1');air(e-.05,.1,2);[tap(e+i*.12,.15) for i in range(3)];tap(P('c1',1),.18)
f=A('c2');air(f-.05,.07);tap(f+.05,.18);f=P('c2',1);tap(f,.16);air(f+.15,.18,1)
g=A('b1');[pick(g+.1+i*.06,.13) for i in range(3)];air(g+.4,.1);[pick(g+.7+i*.05,.13) for i in range(3)];h=P('b1',1);pick(h+.35,.24);tap(h+.7,.16)
i=A('b2');air(i-.05,.07);tap(i+.1,.18);[tap(i+.4+j*.4,.12) for j in range(3)];j=P('b2',1);[tap(j+q,.15) for q in(0,.12,.3,.5)]
k=A('y1');air(k-.05,.07,2);tap(k+.05,.17)
l=A('y2');air(l-.05,.07);tap(l+.15,.14);tap(l+.4,.2)
m=A('y3');air(m-.1,.12);big(m+.08,.4);n=P('y3',1);pick(n,.18);pick(n+.25,.18)
air(A('how')-.05,.07,2);tap(A('how')+.05);tap(P('how',1),.16)
o=A('u1');air(o-.05,.07);tap(o+.1,.16);o=A('u2');o2=P('u2',1);rise(o+.1,o2+.9,.09);[pick(o+.2+q*.14,.07) for q in range(int((o2+.8-o-.2)/.14))];tap(o2+.15,.2)
s=A('sum');air(s-.05,.07);feed(s+.35,P('sum',1)-s+.45);tap(P('sum',1),.2)
o=A('next');air(o-.05,.08);tap(o+.35);p=P('next',1);air(p,.14,1);[pick(p+.45+q*.09,.13) for q in range(6)];x=P('next',2);tap(x-.05);se(2520,x+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(A('y3')-.1,A('y3')+.4)])
