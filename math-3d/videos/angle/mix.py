import sys
sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *

# Opening lap, then the direction cue
air(.18,.085)
for t in (1.18,2.5,3.69):
    pick(t,.074)
air(A('arrow'),.07,2)
tap(P('arrow',1),.1)
air(A('start'),.08,1)
# Step accents follow the distance travelled on each leg
for a,b,steps in [(7.55,9.8,5),(12.97,15.29,11),(17.96,20.69,9),(22.16,23.69,5)]:
    for k in range(steps):
        q=(k+.5)/steps
        u=q
        for _ in range(5):
            u+=(q-.75*u-.25*u*u*(3-2*u))*.9
        tap(a+(b-a)*u,.038 if k%2 else .054)
for i,(a,b) in enumerate([(11.45,12.8),(16.22,17.65),(20.76,22.06)]):
    air((a+b)/2,.086,i)
    for j in range(1,6):
        tick(a+(b-a)*j/6,.025)
    pick(b,.106)
big(A('home'),.15)
pick(24.85,.14)
air(A('why'),.085,2)
for i,t in enumerate([12.8,17.65,22.06]):
    tick(A('why')+(t-7.55)/16.15*(A('sum')-A('why')),.082)
for j in range(3):
    air(29.86+j*.52,.05,j)
    pick(30.27+j*.52,.095)
big(P('sum',2),.2)
air(A('flat'),.07,1)
tap(A('earth'),.085)
air(P('earth',1)+.27,.125,2)
for i,t in enumerate([A('pole'),P('pole',1),P('pole',2),A('right')]):
    pick(t,.09)
    if i<3:
        air(t+.61,.05,i)
for t in (43.65,44.1,44.55):
    tap(t,.11)
big(P('wow',1)-.1,.215)
air(A('next'),.085)
tap(P('next',1),.085)
p=P('next',2)
tap(p-.05)
se(2520,p+.46,.15)
finish(BGM,g=.032,cuts=[(23.61,24.2),(46.38,46.91)],start=8)
