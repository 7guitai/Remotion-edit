import re,json
s=open('scene.js').read();E=re.search(r'END=([\d.]+)',open('lines.js').read())[1]
import os
n=[f for f in sorted(os.listdir('img')) if re.search(r"'"+f.rsplit('.',1)[0]+r"'",s) or f[:5] in('heel.',) or (re.search(r'_[fm]\.png$',f) and (f[:3] in [x+y for x in 'smgh' for y in('a1','a4')] or re.search("'"+f[:3]+"'",s)))]
h=open('index.html').read() if '__END__' in open('index.html').read() else open('index.tpl').read()
open('index.tpl','w').write(h)
open('index.html','w').write(h.replace('__END__',E).replace('__IMGS__','\n'.join(f'<img class="p" data-n="{f.rsplit(".",1)[0]}" src="img/{f}">' for f in n)))
print(len(n),E)
