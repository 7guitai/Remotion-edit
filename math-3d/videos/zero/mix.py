import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
Q0=A('z2')-.35;o1=Z('old')
cnt=lambda u:u/.58 if u<1.75 else 3.02+(math.exp((u-1.75)*2.3)-1)*1.4
def grind(a,b,r0,r1,g=.07): # gears speeding up
    t=a
    while t<b:u=(t-a)/(b-a);se(2585,t,g);se(2568,t,g*.8);t+=1/(r0+(r1-r0)*u)
grind(0,2.35,13,16,.075);[air(k*.55,.05,k) for k in range(4)];rumble(0,2.4,.05);big(.02,.16);tap(.12)
air(A('ans')-.05,.12,1);tap(A('ans')+.18,.14)
air(A('d2')-.05,.07);[tap(A('d2')+.05+k*.1,.09) for k in range(3)]
T2=A('d2a')-.33
for k in range(3):tick(T2+k*.52+.1,.09);pick(T2+k*.52+.37,.13)
tap(P('d2a',1)+.05);se(2364,P('d2a',1)+.18,.14)
air(A('z1')-.05,.07,2);[tap(A('z1')+.33+k*.12,.09) for k in range(3)]
t=Q0;n=0
while t<o1:
    n+=1;
    u=t-Q0;r=min(15,1/.58 if u<1.75 else 1.4*2.3*math.exp((u-1.75)*2.3));tick(t+.1,.09);se(2568,t+.3/ r**.5*.6,.07);t+=1/r
rumble(Q0+1.8,o1+.1,.06,1.5);tap(A('old')+.05);big(P('old',1),.2)
air(A('inf')-.05,.1,1);tap(A('inf')+.12);pick(P('inf',1)+.15,.15)
air(A('near')-.05,.07);tap(P('near',1)+.28)
for k in range(3):pick(P('up',k)+.12,.13);tick(P('up',k)+.02,.07)
rise(P('up',2)+.2,A('upz')+2.5,.055);air(P('upz',1),.09,1);big(P('upz',0)+.55,.2)
air(A('dn')-.05,.08,2);[pick(A('dn')+x,.12) for x in(.4,.8,1.2)]
rise(A('dnz')-.1,A('dnz')+1.6,.06,down=True);big(A('dnz')+1.65,.24)
air(A('cut')-.05,.08);c=P('cut',1)+.45;big(c+.05,.36);se(2299,c+.25,.18);rumble(c,c+.9,.09)
air(A('no')-.08,.12,1);big(P('no',1),.28);pick(A('ok')+.05,.12)
air(A('next')-.05,.08,2);tap(A('next')+.32);tap(P('next',1)+.02);p=P('next',2);tap(p-.05);se(2520,p+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(Q0+1.75,A('inf')-.05)])
