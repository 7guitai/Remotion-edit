import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
def pour(a,b,n,g=.07): # 箱がばらばらと落ちて並ぶ音
    for i in range(n):tap(a+(b-a)*((i*.618)%1),g*(.5+.5*((i*7)%5)/4));tick(a+(b-a)*((i*.382+.1)%1),g*.5)
rumble(0,1.4,.09);air(.1,.1);pour(.25,1.45,46);big(1.5,.28);pick(P('q',1),.13)
a=A('ans');air(a-.08,.12,1);big(a+.05,.3);big(a+1.1,.3)
for i,(x,y) in enumerate(((A('a1'),P('a1',1)),(A('a2'),P('a2',1)),(A('a3'),A('a3')+.35),(P('a3',0)+.75,P('a3',0)+1.1))):air(x-.05,.09,i);pour(x+.05,x+.7,24,.08);big(x+.7,.17);tap(x);pick(y+(.3 if i<2 else 0),.15)
air(P('a3',1)-.1,.06);se(2520,P('a3',1)+.05,.1)
b=A('b1');air(b-.05,.07);[tick(b+.1+i*.05,.07) for i in range(30)];tap(P('b1',1),.15)
c=A('b2');air(c-.05,.1,1);pour(c+.05,c+1.05,40);big(c+1.1,.24);tap(c+.05);p=P('b2',1);[tap(p+x,.12) for x in(0,.3,.5)];big(p+1.25,.2)
d=A('b3');air(d-.05,.07,2);tap(d+.05);air(d+.9,.13);big(d+1.45,.18);tap(P('b3',1)+.3)
e=A('b4');air(e-.05,.08);[ (pick(e+i*.105,.11),tick(e+i*.105+.05,.07)) for i in range(14)];big(P('b4',1),.3);tap(P('b4',1)-.05)
f=A('c1');air(f-.05,.08,1);[big(f+x+.3,g) for x,g in((.05,.15),(.6,.28),(1.35,.15))];tap(P('c1',1)+.1)
air(A('how')-.05,.07,2);tap(A('how')+.05);tap(P('how',1)+.3,.16)
u=A('u1');air(u-.05,.08);tap(u+.3);big(u+.6,.17);z=P('u1',1);tap(z);pick(z+.74,.2);big(z+.76,.26)
n=A('ny');air(n-.08,.13,1);big(n+.05,.3);[big(n+.36*k,.13) for k in(1,2,4,5)];big(P('ny',1),.28);[tap(n+i*.21,.1) for i in range(12)]
q=A('next');air(q-.05,.08);tap(q+.45);air(q+1.1,.09,2);tap(P('next',1));x=P('next',2);tap(x-.05);se(2520,x+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(a-.1,a+.5)])
