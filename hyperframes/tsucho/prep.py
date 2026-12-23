import cv2,json,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as N
def outl(im,k=9,H=1400):
    im=im.crop(im.getbbox());s=min(3,H/im.height);im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    c=Image.new('RGBA',(im.width+2*k+4,im.height+k+4));c.paste(im,(k+2,k+2),im);a=c.split()[3].filter(ImageFilter.MaxFilter(2*k+1)).filter(ImageFilter.GaussianBlur(1.2))
    o=Image.new('RGBA',c.size,(255,255,255,0));o.putalpha(a);o.alpha_composite(c);return o
CH=dict(ma='ob1_2',mc='ob1_4',mp='ob2_2',mh='ob2_3',mt='ob2_4',ms='ob1_3',Ma='ob1_2',Mc='ob1_4',Mp='ob2_2',Mh='ob2_3',Mt='ob2_4',sn='oj1_4',si='oj2_1',sh='oj2_3',st='oj2_4',sc='oj1_2')
M={}
def mofuku(im):
    # 服（首から下）だけを黒の喪服に。明るさの差は残す
    a=np.asarray(im.convert('RGBA')).copy();h=a.shape[0];b=a.astype(int);m=(b[...,3]>0)&(b[...,0]-b[...,1]>38)&(b[...,0]<205);m[:int(h*.70)]=0
    sk=(b[...,0]>215);m&=~sk;mo=(b[...,0]>140)&(b[...,1]<75);mo[int(h*.77):]=0;mo=N.binary_dilation(mo,iterations=4);m=N.binary_closing(m,iterations=2)&(b[...,3]>0)&~sk&~mo;m[:int(h*.70)]=0
    l=a[...,:3].mean(2);inner=(b[...,0]>140)&(b[...,1]<90)
    for c,o in enumerate((0,0,6)): a[...,c]=np.where(m,np.where(l>95,l*.42-4+o,l*.30+o).clip(18,90),a[...,c])
    return Image.fromarray(a)
for n,f in CH.items():
    im=Image.open(f'raw/{f}.png').convert('RGBA');outl(mofuku(im) if n[0]=='M' else im).save(f'img/{n}.png')
for n,f in dict(iei='iei_0',butu='butu_0',den='den_0').items(): outl(Image.open(f'raw/{f}.png').convert('RGBA'),7,1000).save(f'img/{n}.png')
Image.open('raw/mama_0.png').convert('RGBA').save('img/mama.png')
# 父：遺影の絵から人物だけを抜く
im=Image.open('raw/iei_0.png').convert('RGB');w,h=im.size;im=im.crop((int(w*.19),int(h*.215),int(w*.81),int(h*.862)));a=np.asarray(im).copy();b=a.astype(int)
bg=np.median(b[int(b.shape[0]*.9):int(b.shape[0]*.96),int(b.shape[1]*.16):int(b.shape[1]*.2)].reshape(-1,3),0);print('bg',bg,a.shape)
fg=(np.abs(b-bg).max(2)>16)&~((b.min(2)>225));fg=N.binary_opening(fg,iterations=3);l,k=N.label(fg);cn=np.bincount(l.ravel());cn[0]=0;al=N.binary_fill_holes(l==cn.argmax());al=N.binary_dilation(al,iterations=1)
o=Image.fromarray(np.dstack([a,cv2.GaussianBlur((al*255).astype(np.uint8),(3,3),0)]));o.save('raw/chichi.png');outl(o,7,1200).save('img/chichi.png')
for n in CH:
    if n=='ms': pass
    im=Image.open(f'img/{n}.png');a=np.asarray(im).copy();b=a.astype(int);h,w=a.shape[:2]
    r=(b[...,0]>120)&(b[...,1]<115)&(b[...,2]<135)&(b[...,0]-b[...,1]>75)&(b[...,2]>25)&(b[...,3]>200);r[:int(h*.42)]=0;r[int(h*.75):]=0;r[:,:int(w*.2)]=0
    l,k=N.label(r);c=np.bincount(l.ravel());c[0]=0;m=l==c.argmax();ys,xs=np.where(m)
    m=N.binary_fill_holes(m);d=N.binary_dilation(m,iterations=9)
    rgb=cv2.inpaint(cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2BGR),d.astype(np.uint8)*255,9,cv2.INPAINT_TELEA)
    o=a.copy();o[...,:3]=cv2.cvtColor(rgb,cv2.COLOR_BGR2RGB);Image.fromarray(o).save(f'img/{n}_f.png')
    s=a.copy();s[...,3]=(N.gaussian_filter(N.binary_dilation(m,iterations=2).astype(np.float32),1)*255).astype(np.uint8)
    y0,y1,x0,x1=ys.min()-5,ys.max()+6,xs.min()-5,xs.max()+6;Image.fromarray(s[y0:y1,x0:x1]).save(f'img/{n}_m.png');M[n]=[int(x0),int(y0),int(x1-x0),int(y1-y0),round((y1-y0)/(x1-x0),2),w,h]
open('mouth.js','w').write('const MO='+json.dumps(M)+';');print(M)

# 父の口を結んだ顔
a=np.asarray(Image.open('img/chichi.png')).copy();b=a.astype(int);h,w=a.shape[:2];r=(b[...,0]>120)&(b[...,1]<115)&(b[...,2]<135)&(b[...,0]-b[...,1]>75)&(b[...,3]>200);r[:int(h*.6)]=0
l,k=N.label(r);c=np.bincount(l.ravel());c[0]=0;m=l==c.argmax();ys,xs=np.where(m);d=N.binary_dilation(m,iterations=9)
f=cv2.inpaint(cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2BGR),d.astype(np.uint8)*255,9,cv2.INPAINT_TELEA);cx,cy=int(xs.mean()),int(ys.mean());cv2.ellipse(f,(cx,cy+16),(int((xs.max()-xs.min())*.30),12),0,200,340,(69,32,184),13,cv2.LINE_AA)
a[...,:3]=cv2.cvtColor(f,cv2.COLOR_BGR2RGB);Image.fromarray(a).save('img/chichi2.png')

# ママの手のグラスを服の地で消す（開店準備の場面に合わせる）
a=np.asarray(Image.open('raw/mama_0.png').convert('RGBA')).copy();x0,y0,x1,y1=446,606,548,722;f=a[y0:y1,x0:x1].astype(int);R,G,B=f[...,0],f[...,1],f[...,2];xx=np.mgrid[y0:y1,x0:x1][1]
dr=(abs(R-196)<30)&(abs(G-80)<30)&(abs(B-155)<35);sk=N.binary_opening((R>225)&(G>165)&(B>125)&(B<200)&(R-B>45)&(xx>503));mk=N.binary_dilation(~N.binary_dilation(sk)&~dr,iterations=2)&~sk;src=a[725:785,443:563].copy()
for y,x in zip(*np.where(mk)): a[y0+y,x0+x]=src[y%60,x%120]
Image.fromarray(a).save('img/mama.png')
