import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
air(.1,.1,1);[pick(.25+i*.075+.32,.13) for i in range(12)];big(1.58,.32)
a=A('ans');air(a-.05,.08);tap(a+.3,.16);tap(P('ans',1),.2);[tick(a+.1+i*.07,.05) for i in range(20)]
b=A('a1');air(b-.05,.09,1);tap(b+.1,.18);tap(b+.75,.16);tap(b+1.15,.16)
c=A('a2');air(c-.05,.08);tap(c+.05,.16);tap(c+.5,.14);tap(c+1.0,.14);pick(P('a2',1)+.1,.2)
d=A('a3');air(d-.05,.14,2);[pick(d+.2+i*.07,.12) for i in range(12)];[tap(d+x,.14) for x in(0,.3,1.0)]
e=A('b1');rumble(e,Z('b1'),.05);air(e-.05,.12);tap(e+.1,.2)
f=A('b2');air(f-.05,.08);[pick(f+.35+i*.13+.3,.18) for i in range(1,4)];[pick(f+.8+(i-3)*.16+.3,.18) for i in(4,5)]
g=A('b3');air(g,.12,1);[tick(g+.2+i*.06,.07) for i in range(6)];tap(g+.6,.16);h=P('b3',1);[pick(h+i*.13+.25,.18) for i in range(6)];big(h+1.05,.32)
i=A('b4');air(i-.05,.07);tap(i+.1,.16);tap(i+.9,.16);big(P('b4',1)+.02,.4)
j=A('c1');air(j-.05,.1);[pick(j+.3+q*.05,.1) for q in range(5)];tap(P('c1',1),.18)
k=A('c2');air(k-.05,.07);[pick(k+.3+q*.13,.17) for q in range(4)];l=P('c2',1);tap(l+.28,.26);tap(l+.4,.26);tap(l+.75,.1)
air(A('how')-.05,.07,2);tap(A('how')+.05);tap(P('how',1),.16)
m=A('u1');air(m-.05,.09,1);tap(m+.5,.16);n=P('u1',1);tap(n+.1,.16);air(n+.35,.2,2);rumble(n+.3,n+1.3,.07)
o=A('u2');[tick(o+.15+q*.045,.07) for q in range(25)];big(P('u2',1)+.02,.28);tap(P('u2',1)+.75,.2)
o=A('next');air(o-.05,.08);[pick(o+.3+q*.12,.12) for q in range(8)];tap(o+.35);tap(P('next',1)+.1);x=P('next',2);tap(x-.05);se(2520,x+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(P('b4',1)-.12,P('b4',1)+.35)])
