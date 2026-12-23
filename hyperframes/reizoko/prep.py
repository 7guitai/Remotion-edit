import cv2,json,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as N
def outl(im,k=9,H=1400):
    im=im.crop(im.getbbox());s=min(3,H/im.height);im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    c=Image.new('RGBA',(im.width+2*k+4,im.height+k+4));c.paste(im,(k+2,k+2),im);a=c.split()[3].filter(ImageFilter.MaxFilter(2*k+1)).filter(ImageFilter.GaussianBlur(1.2))
    o=Image.new('RGBA',c.size,(255,255,255,0));o.putalpha(a);o.alpha_composite(c);return o
CH=dict(yl='yo1_1',ya='yo1_2',ys='yo1_3',yc='yo1_4',yh='yo2_3',yt='yo2_4',ml='mo1_1',ms='mo1_3',mh='mo2_3',mt='mo2_4',mi='mo2_1')
M={}
for n,f in CH.items(): outl(Image.open(f'raw/{f}.png').convert('RGBA')).save(f'img/{n}.png')
m=np.asarray(Image.open('raw/mayo_0.png').convert('RGBA')).copy();h,w=m.shape[:2];r=(m[...,0]>120)&(m[...,1]<60)&(m[...,2]<70)&(m[...,3]>200);ys,xs=np.where(r)
# 口の赤いキャップより先（左下）を透明にする
x0=xs[ys.argmax()];d=(np.arange(w)[None]*.69-np.arange(h)[:,None]*.72);m[d<(xs*.69-ys*.72).min()-2]=0;Image.fromarray(m).save('raw/mayo_cap.png')
for n,f in dict(full='fr3_0',mayo='mayo_cap',bag='bag_1',curry='cur_0',piman='pi2_0',coffee='cof_4',wasabi='wa2_0').items(): outl(Image.open(f'raw/{f}.png').convert('RGBA'),7,900).save(f'img/{n}.png')
im=Image.open('raw/ice_0.png').convert('RGBA');outl(im.crop((int(im.width*.505),0,im.width,im.height)),7,700).save('img/ice.png')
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
