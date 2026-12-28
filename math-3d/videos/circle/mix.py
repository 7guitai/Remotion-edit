import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
air(.05,.18,1);tap(.12,.2);[pick(.35+i*.09,.12) for i in range(9)];air(.5,.14);big(1.42,.32)
a=A('ans');air(a-.05,.08);tap(a+.05);tap(P('ans',1),.16);pick(P('ans',1)+.05,.15)
b=A('a1');air(b+.1,.12,2);[pick(b+.3+i*.12,.1) for i in range(8)];tap(P('a1',1),.17)
c=A('b1');air(c,.15,1);tap(c+.3,.2);d=P('b1',1);[(air(d+.1+i*.25,.07,i),pick(d+.25+i*.25,.15)) for i in range(4)];big(d+1.2,.2)
e=A('b2');air(e-.05,.07);[tap(e+.1+i*.17,.09) for i in range(8)]
f=A('b3');[pick(f+x+j*.05,.13) for x in(.15,.7) for j in range(5)];air(f,.1);air(f+.55,.1,1);h=P('b3',1);air(h-.1,.12,2);big(h+.25,.3)
i=A('b4');air(i-.03,.07);pick(i+.4,.15);air(P('b4',1),.11,1);tap(P('b4',1),.16);pick(P('b4',1)+.7,.15)
j=A('b5');air(j-.05,.07);tap(j+.1);air(j+.55,.12,2);[pick(j+.7+x*.1,.11) for x in range(8)]
k=A('c0');[(air(k+.2+x*.4,.06,x),big(k+.55+x*.4,.16)) for x in range(3)];pick(P('c0',1)+.65,.18);tap(P('c0',1),.15)
l=A('c1');air(l-.1,.14,1);big(l+.08,.34);tap(l+.35,.17);tap(P('c1',1),.2);air(P('c1',1)+.75,.12)
air(A('how')-.05,.07,2);tap(A('how')+.05);tap(P('how',1),.16)
m=A('u1');air(m-.05,.07);pick(m+.15,.17);pick(m+.8,.17);big(P('u1',1)+.12,.26)
n=A('u2');air(n-.02,.1);[tick(n+x*.045,.09) for x in range(14)];big(n+.75,.22);tap(P('u2',1),.16)
o=A('next');air(o-.05,.08);rumble(o,o+3.4,.09);tap(o+.35);[tick(o+.1+x*.11,.07) for x in range(14)];air(P('next',1)+.5,.13,1);tap(P('next',1)+.1);x=P('next',2);tap(x-.05);se(2520,x+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(A('c1')-.1,A('c1')+.4)])
