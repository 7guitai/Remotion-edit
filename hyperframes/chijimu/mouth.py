# 口だけを切り出す（声の大きさで開閉させる）。顔・髪はそのまま
import numpy as np,cv2,json
from PIL import Image
from scipy import ndimage as N
M={}
for p in 'smgh':
  for g in 'abc':
    for i in '1234':
        n=p+g+i;im=Image.open(f'img/{n}.png').convert('RGBA');a=np.asarray(im).copy();b=a.astype(int);h,w=a.shape[:2]
        r=(b[...,0]>120)&(b[...,1]<115)&(b[...,2]<135)&(b[...,0]-b[...,1]>75)&(b[...,2]>25)&(b[...,3]>200);r[:int(h*.45)]=0;r[int(h*.69):]=0
        l,k=N.label(r);c=np.bincount(l.ravel());c[0]=0;m=l==c.argmax();ys,xs=np.where(m);bh,bw=np.ptp(ys)+1,np.ptp(xs)+1
        op=bh/bw>=.42 and c.max()>1500
        m=N.binary_fill_holes(m);d=N.binary_dilation(m,iterations=9)
        rgb=cv2.inpaint(cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2BGR),d.astype(np.uint8)*255,9,cv2.INPAINT_TELEA)
        o=a.copy();o[...,:3]=cv2.cvtColor(rgb,cv2.COLOR_BGR2RGB);Image.fromarray(o).save(f'img/{n}_f.png')
        s=a.copy();s[...,3]=(N.gaussian_filter(N.binary_dilation(m,iterations=2).astype(np.float32),1)*255).astype(np.uint8)
        y0,y1,x0,x1=ys.min()-5,ys.max()+6,xs.min()-5,xs.max()+6;Image.fromarray(s[y0:y1,x0:x1]).save(f'img/{n}_m.png');M[n]=[int(x0),int(y0),int(x1-x0),int(y1-y0),int(op),w,h]
open('mouth.js','w').write('const MO='+json.dumps(M)+';');print(M)
