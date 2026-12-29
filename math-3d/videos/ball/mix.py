import sys;sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *
def water(a,b,g=.05): # 水の音：短い粒を細かく重ねる
    t=a;k=0
    while t<b:add(fx,fade(stretch(SE[3124][0][:int(.12*SR)],.55+.5*((k*37)%10)/10),.004,.05),t,g*(.6+.4*((k*13)%7)/7));t+=.045;k+=1
# 0秒: 2つの器から注いで満杯
tf=P('q',1)+1.05
air(.05,.1);water(0,tf-.05,.06);big(tf,.26);tap(.1)
a=A('ans');[tap(a+x,.08) for x in(0,.15,.3,.45,.6)];big(P('ans',1)+.05,.18)
# 3つの器と r
r0=P('r',0);tap(r0+.05);pick(r0+.35,.12);pick(r0+.9,.12);c2=P('r',1);air(c2-.45,.09,1);[pick(c2+x,.12) for x in(0,.55,1.15)]
# 円すい1杯 → 3分の1
c=A('cone');air(c,.08,2);water(c+.8,P('cone',1)+.9,.05);pick(P('cone',1)+.1,.14);tap(c+.05)
# 半球1杯 → 満杯
s=A('semi');air(s,.08);water(s+.8,P('semi',1)+1.45,.055);big(P('semi',1)+1.45,.24);tap(s+.3)
# 半分2つで球
k=A('calc');[tap(k+x,.08) for x in(.1,.25,.4,.55)];c2=P('calc',1);air(c2+.1,.1,1);big(c2+.8,.24);tap(c2+.9,.12)
air(A('how')-.05,.07,2);tap(A('how')+.05);tap(P('how',1)+.05,.16)
# 円柱から円すいを抜く
m=A('cmp');tap(m+.05);rumble(m+.4,m+1.3,.05);pick(m+1.3,.12);air(P('cmp',1)-.3,.1,1);pick(P('cmp',1)+.05,.15)
# 横に切る
u=A('cut');tap(u+.05);c2=P('cut',1);rise(c2-.1,c2+.75,.05);pick(c2+.75,.16);air(c2+.8,.08,2)
n=P('num',0);air(A('num'),.08);pick(n+.2,.12);tap(n+.25);c2=P('num',1);pick(c2+.1,.12);pick(c2+.7,.14)
e=A('same');air(e,.1,1);[tap(e+x,.1) for x in(.7,.8,.9)];big(P('same',1),.24)
# どこで切っても
v=A('every');c2=P('every',1);t=v+.1
while t<c2-.15:tick(t,.05);t+=.12
[tap(c2-.05+i*.16+.28,.11) for i in range(6)];pick(c2+.7,.12)
air(A('use')-.05,.07);tap(A('use')+.2);tap(P('use',1)+.1,.16)
# ボール
b=A('u1');air(b-.05,.08,2);pick(b+.3,.13);tap(b+.6,.14);water(P('u1',1)+.1,P('u1',1)+1.2,.04)
w=A('u2');air(w,.1,1);a0,a1=w+.5,P('u2',1)+.9;water(a0,a1,.045)
for i in range(1,6):
    lo,hi=a0,a1   # 箱が1つ満杯になる時刻（ss の逆）
    for _ in range(30):
        mid=(lo+hi)/2;x=(mid-a0)/(a1-a0);(lo:=mid) if 5.6*x*x*(3-2*x)<i else (hi:=mid)
    pick(lo,.1)
big(P('u2',1)+.1,.22)
# 次は e
x=A('next');tap(x+.1);tap(x+.3,.14)
for j in range(4):
    g0=x+.2+j*.55;[tick(g0+q*.55/8,.04) for q in range(8)]
pick(x+2.45,.12);tap(P('next',1));p=P('next',2);tap(p-.05);se(2520,p+.47,.17)
finish(bgm=BGM,g=.034,cuts=[(tf-.02,tf+.35)])
