import sys
sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *

def roll(a,b,count):
    # 台車が等距離の目印を通るたびに鳴らす
    for i in range(count):
        t=a+(b-a)*math.acos(1-2*(i+.5)/count)/math.pi
        tick(t,.042 if i%2 else .057)

air(.04,.115,1)
roll(0,1.48,8)
pick(1.5)
roll(1.5,A('ans'),5)
air(A('ans'),.08)
roll(A('ans'),P('ans',2),10)
tap(P('ans',1))
pick(P('ans',2))
big(A('name')+.12,.16)
air(A('why'),.075,2)
tap(P('why',1)-.06)
air(A('one'),.08)
roll(A('one'),A('one')+1.8,9)
pick(A('one')+1.7)
air(A('two')-.23,.08,1)
roll(A('two')+.24,A('two')+1.4,6)
for t in (A('double'),P('double',1)):
    tap(t+.09,.09)
    pick(t+.46,.105)
tap(A('ratio'))
big(A('ratio')+.93,.17)
air(P('ratio',1)+.4,.09,2)
pick(A('sixty'))
for a,b in [(A('sixty')+.4,P('sixty',1)+.25),(A('high')-.15,A('high')+1.09)]:
    roll(a,b,6)
    air((a+b)/2,.07,1)
    pick(b,.14)
hit=A('wall')-.32
rise(A('limit'),hit,.046)
big(hit,.25)
air(A('sign'),.105,2)
tap(P('sign',1)-.24)
air(A('road'),.065)
roll(A('road'),A('calc'),10)
pick(P('road',1)+.1)
tap(A('calc'))
pick(P('calc',1)+.68,.16)
big(P('deg',1),.18)
air(A('next'),.1,1)
pick(A('next')+1.46)
tap(P('next',2)-.02)
se(2520,P('next',2)+.46,.16)
finish(BGM,g=.032,cuts=[(hit-.07,A('sign'))])
