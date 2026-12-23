import re,os
s=open('scene.js').read();E=re.search(r'END=([\d.]+)',open('lines.js').read())[1]
n=[f for f in sorted(os.listdir('img')) if re.search(r"'"+re.escape(f.rsplit('.',1)[0])+r"'",s) or re.search(r'\.'+f.rsplit('.',1)[0]+r'\b',s) or (f[-6:-4] in('_f','_m'))]
h=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'index.tpl')).read();open('index.html','w').write(h.replace('__END__',E).replace('__IMGS__','\n'.join(f'<img class="p" data-n="{f.rsplit(".",1)[0]}" src="img/{f}">' for f in n)))
print(len([f for f in n if f.endswith('.png') and not re.search('_[fm]',f)]),E)
