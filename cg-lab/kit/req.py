# req.py PROJECT NAME : writes the Kiro scene request
import sys,json
n,name=sys.argv[1:3];note=open(f'/home/user/{n}/note.txt').read()
T=json.load(open(f'/home/user/{n}/audio/timing.json'));L=T['lines']
s=open('/home/user/kit/KIT.md').read()+'\n# 今回の台本（id / 秒数 / 字幕と開始秒）\n'
for l in L:s+=f"{l['id']} S={l['t']-.06:.2f} 長さ{l['dur']+.1:.1f}s: "+' '.join(f"[{i}]{c[1]}" for i,c in enumerate(l['caps']))+'\n'
s+='\n# 絵の指示（参考。もっと良くしてよい）\n'+note+'''
# 出力形式（この順で、区切り行もこのまま。説明文は一切書かない）
=====BUILD=====
（必要な定数・補助関数のexportと function buildMac(scene){…}）
=====MAIN=====
（補助関数と const SH={…};  全カットのidを必ず実装）
=====MIX=====
（全カットの音の合図。最後に SEG=(…) と CUT=(…) の2行）
=====END=====
'''
o=f'/mnt/project-files/kiro/requests/zatsugaku_scene_{name}.md';open(o,'w').write(s);print(o,len(s))
