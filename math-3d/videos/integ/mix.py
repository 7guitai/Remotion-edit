import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
t=.12
for i in range(9):tap(t,.17);se(2364,t,.07);air(t+.1,.05,i);t+=1/3.4
a=A('ans');[tick(a+.15+i*.09,.1) for i in range(12)];tap(P('ans',1)+.05);tap(P('ans',1)+.75);rise(a+1.6,a+2.5,.05);big(a+2.5,.22)
h=A('a1');air(h-.05,.08);[tap(h+.1+i*.24,.08) for i in range(6)];tap(h+.1);tap(P('a1',1),.1)
air(A('a2')-.05,.08,1);tap(A('a2')+.1)
c=A('a3');air(c-.05,.09,2);[pick(c+.15+i*.07,.14) for i in range(6)];[pick(P('a3',1)+i*.08,.13) for i in range(6)];big(P('a3',1)+.6,.16)
air(A('b1')-.05,.1);tap(P('b1',1),.14)
for i,x in enumerate((A('b2')+.35,P('b2',1)-.05,P('b2',1)+.5,P('b2',1)+1)):big(x,.15+.03*i);[tick(x+k*(.03-.004*i),.05) for k in range(6+i*2)]
air(A('b3')-.05,.1,1);se(2520,P('b3',1),.13)
s=A('s1');air(s-.05,.07);[tick(s+k*.035,.05) for k in range(24)];big(s+.9,.24);tap(P('s1',1)+.1)
s=A('s2');air(s-.08,.13,1);big(s+.05,.28);tap(s+.45);c=P('s2',1);rise(c+.5,c+1.2,.06);big(c+1.2,.26)
air(A('how')-.05,.07,2);tap(A('how')+.05);tap(P('how',1),.16)
u=A('u1');air(u-.05,.08);rumble(u,u+2.9,.06);[tick(u+.2+i*.062,.06) for i in range(46)];pick(A('u2')+.1);rise(A('u2')+.05,A('u2')+.7,.05);big(P('u2',1)-.05,.24)
n=A('next');air(n-.05,.08);tap(n+.3);x=P('next',1);rumble(x-.3,x+1.2,.07);[tick(x-.2+i*.12,.08) for i in range(11)];q=P('next',2);tap(q-.05);se(2520,q+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(A('s2')-.1,A('s2')+.45)])
