import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
air(.05,.12);[pick(.12+3.3*(i/34)**.62,.09+.002*i) for i in range(34)];rise(.4,3.5,.09);big(3.75,.32);tap(P('q',1),.14)
a=A('ans');air(a-.05,.08);tap(a+.45,.2);tap(P('ans',1)+.35,.19)
b=A('a1');air(b-.05,.07,1);tap(b+.1,.16);tap(P('a1',1),.18)
c=A('a2');air(c-.05,.07);[pick(c+.2+i*.32,.17) for i in range(4)];big(P('a2',1)+.38,.2)
d=A('b1');air(d-.05,.1,2);tap(d+.2,.18);rumble(d,Z('b1'),.05)
e=A('b2');air(e,.16,1);big(e+.7,.18);f=P('b2',1);air(f,.18,2);rise(f,f+1,.08);tap(f,.14);g=A('b3');big(g+.05,.38);tap(P('b3',1),.15)
h=A('b4');air(h-.05,.07);pick(h+.4,.18);pick(h+1.35,.18);i=P('b4',1);air(i+.5,.16,1);tap(i+.52,.18)
j=A('b5');air(j-.1,.12);big(j+.08,.4);[pick(j+.15+x*.1,.12) for x in range(14)]
air(A('how')-.05,.07,2);tap(A('how')+.05);tap(P('how',1),.16)
k=A('u1');air(k-.05,.07);tap(k+.1);tap(k+1.15,.26);pick(k+1.25,.18);l=P('u1',1);air(l-.05,.12,1);tap(l+.02,.17)
o=A('next');air(o-.05,.08);tap(o+.35);[tap(o+.4+x*.3,.08) for x in range(8)];tap(P('next',1)+.1);x=P('next',2);tap(x-.05);se(2520,x+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(A('b5')-.1,A('b5')+.4)])
