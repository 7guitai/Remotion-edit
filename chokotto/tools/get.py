import urllib.request as u,urllib.parse as p,json,re,sys,glob,os
os.makedirs('raw',exist_ok=True)
from concurrent.futures import ThreadPoolExecutor as X
from PIL import Image,ImageDraw
# 使い方: get.py 出力.jpg 名前=検索語=題名の一部 ...
def g(a):
    k,q,t=a.split('=');d=json.load(u.urlopen('https://www.irasutoya.com/feeds/posts/default?alt=json&max-results=30&q='+p.quote(q),timeout=40))
    for e in d['feed'].get('entry',[]):
        if t in e['title']['$t']:
            L=[]
            for m in re.findall(r'src="(https?://[^"]+?\.(?:png|jpg))"',e['content']['$t']):
                if m not in L: L.append(m)
            for i,m in enumerate(L[:12]): open(f'raw/{k}_{i}.png','wb').write(u.urlopen(re.sub(r'/s\d+(-h)?/|/w\d+[^/]*/','/s0/',m),timeout=40).read())
            return k,e['title']['$t'],len(L)
    return k,'NONE',[e['title']['$t'][:30] for e in d['feed'].get('entry',[])][:8]
os.makedirs(os.path.dirname(sys.argv[1]) or '.',exist_ok=True);ks=[a.split('=')[0] for a in sys.argv[2:]]
BAD=0
for r in X(5).map(g,sys.argv[2:]): print(r);BAD|=r[1]=='NONE'
F=[f for k in ks for f in sorted(glob.glob(f'raw/{k}_*.png'))];S=Image.new('RGB',(9*190,((len(F)-1)//9+1)*215),'#8ac');d=ImageDraw.Draw(S)
for i,f in enumerate(F):
    m=Image.open(f).convert('RGBA');s=m.size;m.thumbnail((180,190));x,y=i%9*190,i//9*215;S.paste(m,(x,y+14),m);d.text((x,y),f'{f[4:-4]} {s[0]}x{s[1]}',fill='black')
S.save(sys.argv[1])
if BAD: sys.exit('見つからない絵があります。検索語か題名を変えてください（NONE の行の右が候補）')
