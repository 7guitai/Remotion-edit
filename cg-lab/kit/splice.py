# splice.py PROJECT result.md : BUILD / MAIN / MIX blocks -> project src
import sys,re
n,f=sys.argv[1:3];t=open(f).read();K='/home/user/kit/';D=f'/home/user/{n}/src/'
def blk(k):
    m=re.search(r"=+\s*"+k+r"\s*=+\s*\n(.*?)(?=\n=+\s*(?:BUILD|MAIN|MIX|END)\s*=+|\Z)",t,re.S);s=m.group(1)
    s=re.sub(r"^\s*```\w*\n","",s);s=re.sub(r"\n```\s*$","",s.rstrip());return s+"\n"
r=lambda x:open(K+x).read()
open(D+'build.js','w').write(r('build.head.js')+blk('BUILD'))
open(D+'main.js','w').write(r('main.head.js')+blk('MAIN')+r('main.tail.js'))
m=blk('MIX');seg=re.search(r"^SEG=(.*)$",m,re.M);cut=re.search(r"^CUT=(.*)$",m,re.M);body=re.sub(r"^(SEG|CUT)=.*$","",m,flags=re.M)
x=r('mix.a.py').replace('/home/user/kin',f'/home/user/{n}')+body+r('mix.b.py')+f"for p,q in {seg.group(1)}:seg(S[p],S[q],0)\n"+r('mix.c.py')+f"for a_,b_ in {cut.group(1)}:cut(a_,b_)\n"+r('mix.d.py')
open(D+'mix.py','w').write(x)
