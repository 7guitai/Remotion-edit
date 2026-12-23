import json,re,sys,urllib.request,urllib.parse,cv2,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as N
P='/home/user/w/pub/story/';D='/home/user/w/dl/'
UA={"User-Agent":"Mozilla/5.0"};g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
for e in json.loads(g('https://www.irasutoya.com/feeds/posts/default?alt=json&max-results=40&q='+urllib.parse.quote('みかん')))['feed']['entry']:
    for u in re.findall(r'src="([^"]+)"',e['content']['$t']):
        if u.endswith('fruit_mikan_set.png'): open(D+'mikan.png','wb').write(g(re.sub(r'/s\d+/','/s0/',u)))
def outl(im,k=9,H=1400):
    im=im.crop(im.getbbox());s=min(3,H/im.height);im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    c=Image.new('RGBA',(im.width+2*k+4,im.height+k+4));c.paste(im,(k+2,k+2),im);a=c.split()[3].filter(ImageFilter.MaxFilter(2*k+1)).filter(ImageFilter.GaussianBlur(1.2))
    o=Image.new('RGBA',c.size,(255,255,255,0));o.putalpha(a);o.alpha_composite(c);return o
CH={'t1':'telm_smile','t2':'telm_angry','t3':'telm_cry','h1':'hr_surprise','h2':'hr_shock','h3':'hr_question','b1':'oba_smile','b2':'oba_angry','b3':'oba_cry','b4':'oba_tehe','b5':'oba_shock' if 0 else 'oba_schok','b6':'oba_surprise'}
import os
M={}
for n,f in CH.items(): outl(Image.open(P+f+'.png').convert('RGBA')).save(f'img/{n}.png')
for n,f in dict(phone=D+'phone.png',kotatsu=D+'kotatsu.png',sekihan=D+'sekihan.png',mikan=D+'mikan.png',car=D+'car.png',sushi=D+'sushi.png',box=P+'ok_box.png').items(): outl(Image.open(f).convert('RGBA'),7,900).save(f'img/{n}.png')
for n in CH:
    im=Image.open(f'img/{n}.png');a=np.asarray(im).copy();b=a.astype(int);h,w=a.shape[:2]
    r=(b[...,0]>120)&(b[...,1]<115)&(b[...,2]<135)&(b[...,0]-b[...,1]>75)&(b[...,2]>25)&(b[...,3]>200);r[:int(h*.42)]=0;r[int(h*.75):]=0;r[:,:int(w*.2)]=0
    l,k=N.label(r);c=np.bincount(l.ravel());c[0]=0;m=l==c.argmax();ys,xs=np.where(m)
    m=N.binary_fill_holes(m);d=N.binary_dilation(m,iterations=9)
    rgb=cv2.inpaint(cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2BGR),d.astype(np.uint8)*255,9,cv2.INPAINT_TELEA)
    o=a.copy();o[...,:3]=cv2.cvtColor(rgb,cv2.COLOR_BGR2RGB);Image.fromarray(o).save(f'img/{n}_f.png')
    s=a.copy();s[...,3]=(N.gaussian_filter(N.binary_dilation(m,iterations=2).astype(np.float32),1)*255).astype(np.uint8)
    y0,y1,x0,x1=ys.min()-5,ys.max()+6,xs.min()-5,xs.max()+6;Image.fromarray(s[y0:y1,x0:x1]).save(f'img/{n}_m.png');M[n]=[int(x0),int(y0),int(x1-x0),int(y1-y0),round((y1-y0)/(x1-x0),2),w,h]
open('mouth.js','w').write('const MO='+json.dumps(M)+';');print(M)
