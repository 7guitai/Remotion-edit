import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
def water(a,b,g=.05): # 水の音：短い粒を細かく重ねる
    t=a;k=0
    while t<b:add(fx,fade(stretch(SE[3124][0][:int(.12*SR)],.55+.5*((k*37)%10)/10),.004,.05),t,g*(.6+.4*((k*13)%7)/7));t+=.045;k+=1
w0=P('q',1)+.75
air(.05,.12);rumble(0,.7,.05);water(.4,w0,.055);big(w0,.26);tap(.1)
a=A('ans');air(a+.5,.1,1);air(a+1.4,.07,2);water(a+1.3,a+2.7,.045);tap(P('ans',0)+.5);big(P('ans',1)+.05,.18)
air(A('sq')-.05,.07);tap(A('sq')+.1);[pick(P('sq',1)+x,.13) for x in(.1,.35,.6)]
s=A('sum');air(s+.6,.1,1);[tap(s+x,.08) for x in(.2,.35,.5)];water(s+1.1,s+2.9,.05);big(s+2.9,.24)
air(A('how')-.05,.07,2);tap(A('how')+.1);tap(P('how',1)+.05,.16)
p=A('p1');air(p-.05,.07);[(tap(p+.35+i*.42+.26,.14),pick(p+.35+i*.42+.28,.1)) for i in range(4)]
big(P('p2',1),.18)
q=P('p3',1)+.1;air(q+.3,.13);air(q+.9,.13,1);air(q+1.5,.13,2);[(big(q+x,.2),pick(q+x,.12)) for x in(.58,1.18,1.78)]
pick(P('p4',1)-.08,.15);pick(P('p4',1)+.1,.15)
tap(A('p5')+.05);big(P('p5',1)+.1,.3)
air(A('use')-.05,.07);tap(A('use')+.3);tap(P('use',1)+.1,.16)
u=P('u1',0);air(A('u1')-.05,.07,2);[pick(u+x,.13) for x in(.02,.32,.62)];air(P('u1',1)+.1,.13);tap(P('u1',1)+.45,.18)
pick(P('u2',0)-.05,.12);big(P('u2',1),.26)
h=A('u3');air(h-.05,.08,1);rumble(h,h+1.1,.07);big(h+1.05,.24);tap(P('u3',1)+.02)
air(A('next')-.05,.08);tap(A('next')+.35);tap(P('next',1)+.02);n=P('next',2);tap(n-.05);se(2520,n+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(w0-.02,w0+.35),(q-.1,q+1.85)])
