import sys
sys.path.insert(0,sys.path[0]+'/../..')
from mixlib import *

def landing(t,g):
    air(t-.22,.11,1)
    big(t,g)
    # 低い衝撃と、わずかに跳ね返るタイル
    x,p=SE[2299]
    add(fx,stretch(x,.53),t-p/.53,.48*g)
    pick(t+.03,.105)
    tap(t+.21,.075)

impact=Z('corner')+.08
landing(.48,.235)
air(A('ans'),.08)
tap(P('ans',1),.11)
air(A('area'),.09,2)
pick(P('area',1),.11)
tap(A('split'),.085)
cut=P('split',1)
air(cut,.1,1)
pick(cut+.54,.12)
join=P('fit',1)
for dt in (.05,.55,1.14):
    air(join+dt-.24,.055)
    pick(join+dt,.12)
tap(A('corner'),.13)
tick(P('corner',1),.08)
rumble(impact-1.14,impact-.26,.045,.5)
landing(impact,.30)
tap(A('add'),.12)
pick(P('add',1),.16)
tap(A('side'),.09)
pick(P('side',1),.13)
air(A('why'),.09,2)
tap(P('why',1),.12)
air(A('roots'),.075)
for i in range(2):
    t=A('roots')+.72+.94*i
    air(t+.27,.09,i)
    pick(t+.81,.14)
tap(A('solve'),.09)
tap(P('solve',1),.13)
air(A('check'),.075,1)
big(P('check',1),.16)
air(A('use'),.09,2)
pick(P('use',1),.11)
air(A('rule'),.11)
big(P('rule',1),.19)
air(A('close')+.64,.09,1)
big(A('close')+1.4,.2)
air(A('next'),.095)
for i in range(4):
    for j in range(i+1):
        tick(A('next')+.16+.14*i+.12*j,.065)
tap(P('next',1),.09)
n=P('next',2)
tap(n-.05)
se(2520,n+.47,.16)
finish(BGM,g=.034,cuts=[(.17,.65),(impact-.6,impact+.39),(A('why'),P('why',1))])
