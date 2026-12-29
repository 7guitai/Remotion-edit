import sys
sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *

def pour(t,length):
    # 小さな水滴の音を重ね、流れが細くなるところで引く
    for j in range(int(length/.039)):
        v=.63+.48*((j*19)%23)/23
        x=stretch(SE[3124][0][:int(SR*.115)],v)
        add(fx,fade(x,.004,.044),t+j*.039,.041*(1-.52*j*.039/length))
    pick(t+length,.105)

air(.03,.08)
pour(0,1.25)
big(1.32,.16)
air(A('ans'),.08,1)
tap(P('ans',1),.11)
for j in range(3):
    t=A('pour')-.14+j*.71
    tap(t,.08)
    pour(t+.03,.49)
big(A('pour')+1.87,.16)
air(A('why'),.075,2)
tap(P('why',1),.11)
air(A('cut'),.09)
for j in range(3):
    tick(P('cut',1)+j*.34,.075)
a=A('open')
rumble(a-.55,a,.043,1)
big(a+.15,.23)
air(a+.31,.13,1)
pick(a+.93,.1)
b=A('back')
air(b+.51,.11,2)
big(b+1.04,.23)
tap(P('back',1),.105)
s=A('slide')
for j in range(8):
    tick(s+.065*j,.041)
air(s+1.28,.085,1)
pick(s+3.26,.1)
air(A('pair'),.08)
tap(P('pair',1),.1)
air(A('half')+.21,.07,2)
pick(A('half')+.95,.12)
tick(P('half',1),.08)
air(A('area')+.15,.085,1)
pick(P('area',1),.13)
air(A('scan')+.43,.07)
air(A('scan')+1.26,.07,2)
tap(P('scan',1),.12)
big(A('result'),.17)
air(A('use'),.08)
pick(A('use')+.79,.13)
air(A('end'),.085,2)
big(P('end',1),.18)
tap(A('end')+1.72,.09)
air(A('next'),.08)
for j in range(1,7):
    pick(A('next')+j/1.75,.1*.81**j)
n=P('next',2)
tap(n-.05,.09)
se(2520,n+.47,.15)
finish(bgm=BGM,g=.033,cuts=[(a-.39,a+.58),(b+.78,b+1.2)])
