import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
air(.0,.12);rise(0,2.4,.09);[pick(.1+i*.22,.1+.012*i) for i in range(10)];big(2.45,.34)
a=A('ans');air(a-.05,.1,1);tap(a+.1);tap(P('ans',1),.15)
b=A('a3');air(b-.05,.08);[(air(b+.12+i*.38,.08,i),pick(b+.3+i*.38,.17)) for i in range(3)]
c=A('a2');air(c-.02,.1,2);pick(c+.25,.15);d=P('a2',1);air(d-.02,.1);pick(d+.3,.15)
e=A('a0');air(e-.05,.16,1);se(2520,P('a0',1),.12);tap(P('a0',1),.15)
f=A('b1');air(f+.3,.12);tap(f+1.1,.14);tap(P('b1',1),.14);pick(P('b1',1)+.55,.15)
h=A('b2');air(h-.1,.12,1);big(h+.08,.36)
i=A('b3');air(i-.05,.07);[pick(i+x,.16) for x in(.05,.25,.6)];j=P('b3',1);[pick(j+x,.17) for x in(0,.2,.5)];rumble(j+.5,j+1.1,.06)
k=A('b4');[pick(k+.1+x*.15,.17) for x in range(3)];big(P('b4',1)+.05,.22)
air(A('how')-.05,.07,2);tap(A('how')+.05);tap(P('how',1),.16)
l=A('u1');air(l-.05,.07);m=P('u1',1);[(air(m+x*.42,.06,x),big(m+.27+x*.42,.13+.04*x)) for x in range(4)]
n=A('u2');air(n-.02,.1,1);tap(n+.05);[pick(P('u2',1)+x*.2,.16) for x in(0,1)]
o=A('u3');air(o-.05,.07,2);tap(o+.05);[tap(P('u3',1)-.1+x*.17,.13) for x in range(8)]
q=A('next');air(q-.05,.1);pick(q+.1,.16);tap(q+.4);r=P('next',1);air(r+.15,.12,1);tap(r+.25,.17);x=P('next',2);tap(x-.05);se(2520,x+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(A('a0')-.05,A('b1')+.2),(A('b2')-.1,A('b2')+.4)])
