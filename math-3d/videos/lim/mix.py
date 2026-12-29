import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
foot=lambda a,b,g=.09,s=.26:[tap(a+i*s,g) for i in range(max(0,int((b-a)/s)))]
foot(.05,.85,.12,.18);big(.88,.36);tap(1.5,.14)
a=A('ans');air(a-.05,.07);rise(a+.4,a+1.1,.05);tap(a+.4,.15);tap(P('ans',1)+.2,.22)
a=A('a1');air(a-.05,.07,1);foot(a+.1,a+1.0);tap(a+.35,.18);tap(P('a1',1),.16)
a=A('b1');air(a-.05,.07);[tick(a+i*.13,.08) for i in range(13)];tap(P('b1',1),.18)
a=A('b2');air(a-.05,.08);pick(a+.35,.18);tap(a+.75,.18);b=P('b2',1);air(b-.05,.1,1);pick(b+.35,.18);tap(b+.75,.18)
a=A('b3');air(a-.05,.07);foot(a+.1,a+1.2);tap(a+.2,.16)
a=A('b4');air(a-.05,.07,2);[tap(a+x,.16) for x in(.05,.5,.62)];b=P('b4',1);air(b,.16,1);tap(b+.22,.24)
a=A('b5');air(a-.05,.1);big(P('b5',1)-.05,.3)
a=A('c1');air(a-.05,.07);tap(a+.2,.15);air(a+.5,.1,1)
for i in('c2','c4'):
    a=A(i);b=P(i,1);air(a-.05,.07);foot(a,b-.35);[tap(a+x,.16) for x in(.05,.5)];rise(b,b+.95,.06);foot(b,b+.9,.07,.3);[tap(b+x,.18) for x in(.05,.5)]
a=A('c3');air(a-.05,.07,1);tap(a+.1,.16)
a=A('c5');air(a-.05,.07);foot(a+.1,a+1.8);tap(a+.15,.13);b=P('c5',1);tap(b,.2);rise(b,b+.5,.05)
a=A('c6');air(a-.1,.12);tap(a+.3,.18);big(a+1.1,.42)
a=A('d1');air(a-.05,.07);[tap(a+x,.17) for x in(.1,.4,.7)];b=P('d1',1);pick(b,.18);pick(b+1.0,.24)
a=A('e1');air(a-.05,.07,2);tap(a+.05,.13);tap(P('e1',1),.15)
a=A('e2');air(a-.05,.08);foot(a+.2,a+1.4);tap(a+.2,.15);b=P('e2',1);[tap(b+x,.17) for x in(0,.6,.7)]
a=A('e3');air(a-.05,.07);tap(a+.05,.13);big(P('e3',1)+.03,.34)
air(A('how')-.05,.07,2);tap(A('how')+.05);tap(P('how',1),.16)
a=A('u1');air(a-.05,.12);rumble(a,Z('u3'),.045);tap(a+.3,.16);a=A('u2');tap(a+.35,.15);tap(P('u2',1)+.5,.2);big(P('u3',1)-.05,.28)
a=A('u4');T3=[a,a+1.15,P('u4',1)]
for i,x in enumerate(T3):air(x,.13,i);tap(x+.02,.14);pick(x+.38,.2)
a=A('u5');air(a,.18,1);tap(a+.05,.13);big(a+.76,.3)
a=A('u6');air(a-.05,.07);pick(a+.1,.18);pick(a+.6,.18);tap(P('u6',1),.18)
a=A('sum');air(a-.05,.08);foot(a,a+1.6,.09,.2);tap(a+.2,.17);b=P('sum',1);tap(b+.8,.18);rise(b+.9,b+1.3,.05)
a=A('next');air(a-.05,.08);tap(a+.35,.2);[tick(a+.5+i*.35,.06) for i in range(9)];x=P('next',2);tap(x-.05);se(2520,x+.47,.17)
finish(bgm=BGM,g=.032,cuts=[(.85,1.25),(A('c6')+.95,A('c6')+1.45),(P('e3',1)-.1,P('e3',1)+.3)])
