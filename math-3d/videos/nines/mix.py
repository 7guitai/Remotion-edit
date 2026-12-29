import sys
sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *

air(.08,.11,1)
air(.56,.095,2)
big(.88,.22)
pick(.92,.12)
tap(P('ans',1)+.07)
air(A('cut'),.07)
# Two cracks, then lift the central piece.
c=P('cut',1)
for t in (c+.09,c+.18):
    tap(t,.14)
    pick(t+.015,.095)
air(c+.38,.07,2)
air(A('one')+.57,.09,1)
tap(P('one',1))
for i in range(4): tick(P('three',1)+i/3,.055)
air(A('sum'),.08,2)
s=P('sum',1)
for i in range(3): pick(s+i/2.6,.10)
tap(s+1.19,.14)
air(A('whole'),.08)
j=P('whole',1)-.1
air(j-.48,.095,1)
big(j,.2)
pick(j+.02)
tap(A('gap'))
air(P('gap',1)+.74,.075)
air(A('lens')+.22,.095,2)
pick(A('lens')+.84,.085)
tap(P('lens',1)+.05)
# Invert the camera's easing to time the six passes.
a,b=A('fall')-.55,A('none')
def crossing(d):
    lo,hi=0,1
    for _ in range(28):
        u=(lo+hi)/2
        if 6*(u-.085*math.sin(2*math.pi*u))<d: lo=u
        else: hi=u
    return a+(b-a)*u
rumble(a,b-.4,.021,.6)
for i in range(6):
    air(crossing(i+.68),.075+i*.006,i)
    tick(crossing(i+.05),.07)
big(b+.07,.18)
pick(P('none',1),.11)
air(A('tags'),.085,1)
tap(P('tags',1)+.08)
pick(A('close')+.06,.115)
tap(P('close',1)-.27,.115)
air(A('next'),.09,2)
pick(P('next',1),.12)
n=P('next',2)
tap(n-.03)
se(2520,n+.46,.16)
finish(bgm=BGM,g=.034,cuts=[(.78,1.12),(j-.17,j+.16),(b-.42,b+.25)])
