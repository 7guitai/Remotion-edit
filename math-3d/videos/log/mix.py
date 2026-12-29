import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
FT=[P('a1',0)+.75,P('a1',1)+.2,P('a1',1)+1.05]
rise(0,2.1,.09);rumble(0,2.1,.07);[tick(i*.055,.06) for i in range(38)];big(2.1,.32);se(2520,2.15,.12)
a=A('ans');air(a-.05,.09);[(air(a+.2+k*.667,.07,k),pick(a+.55+k*.667,.13)) for k in range(3)];tap(a+.1);big(P('ans',1)+.3,.18)
air(A('a1')-.05,.07,1);[(air(x+.12,.12,k),big(x+.42,.13+.05*k)) for k,x in enumerate(FT)]
air(A('a2')-.05,.07,2);tap(A('a2')+.4);tap(P('a2',1));pick(A('a3'),.16);se(2520,A('a3')+.05,.14)
b=P('a4',1)-.55;air(A('a4')-.05,.07);[tap(b+x,.13) for x in(0,.15,.3,.45)];big(b+.7,.24);tap(P('a5',0)+.35);tap(P('a5',0)+.75)
air(A('b1')-.05,.1,1);tap(A('b1')+.1)
c=A('b2');e=P('b2',1)+.75;air(c-.05,.1);rise(c-.1,e,.09);rumble(c,e,.08,1.2);n=38;[tick(c-.1+(e-c+.1)*i/n,.09) for i in range(n)];big(e,.34);air(e+.1,.12,2)
air(A('b3')-.05,.08);tap(A('b3')+.05);q=P('b3',1);air(q,.13,1);big(q+.1,.3);se(2520,q+.2,.12)
u=A('u1');air(u-.05,.07);rumble(u+.1,Z('u1')+.2,.13);[tap(u+.25+i*.11,.06) for i in range(20)];tap(P('u1',1),.15)
u=A('u2');air(u-.05,.07,1);tap(u+.1);pick(u+.2,.12);z=P('u2',1);air(z-.05,.13);big(z+.28,.36);rumble(z+.3,z+1.1,.09);tap(z+.3)
s=A('next');air(s-.05,.08);tap(s+.35);[tap(s+.45+i*.055,.05+.03*(i%3)) for i in range(36)];x=P('next',2);tap(x-.05);se(2520,x+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(e-.05,e+.5)])
