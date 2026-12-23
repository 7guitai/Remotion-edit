# 素材づくり：縁取り、白髪まじり、口パク用の顔と口
import cv2,json,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as N
def outl(im,k=9,H=1400):
    im=im.crop(im.getbbox());s=min(3,H/im.height);im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    c=Image.new('RGBA',(im.width+2*k+4,im.height+k+4));c.paste(im,(k+2,k+2),im);a=c.split()[3].filter(ImageFilter.MaxFilter(2*k+1)).filter(ImageFilter.GaussianBlur(1.2))
    o=Image.new('RGBA',c.size,(255,255,255,0));o.putalpha(a);o.alpha_composite(c);return o
def gray(im):
    # 52歳に見せる：髪だけ白髪まじりに（こめかみほど明るく）
    a=np.asarray(im.convert('RGBA')).copy();h,w=a.shape[:2];b=a[...,:3].astype(float);l=b.max(2);m=(l<75)&(a[...,3]>120)
    m[int(h*.5):]=0;lb,_=N.label(m);c=np.bincount(lb.ravel());c[0]=0;m=lb==c.argmax();m=N.binary_dilation(m,iterations=2)&(l<120)&(a[...,3]>0)
    ys=np.where(m)[0];y0,y1=ys.min(),ys.max();k=np.clip((np.arange(h)-y0)/(y1-y0),0,1)[:,None]
    v=l*1.25+48+62*k
    for i,o in enumerate((0,1,5)): a[...,i]=np.where(m,np.clip(v+o,0,225),a[...,i])
    return Image.fromarray(a)
CH=dict(s0='su_1',sz='su_11',sc='su_3',ss='su_5',sp='su_6',sh='su_7',st='su_8',sq='su_9',o0='op_1',oa='op_2',oc='op_3',ol='op_4')
M={}
for n,f in CH.items():
    im=Image.open(f'raw/{f}.png').convert('RGBA')
    if n[0]=='s': im=gray(im)
    if n=='sz':
        # 鼻ちょうちんを消して、静かな寝顔にする
        q=np.asarray(im).copy();h_,w_=q.shape[:2];wh=(q[...,:3].min(2)>225)&(q[...,3]>200);wh[int(h_*.62):]=0;wh=N.binary_dilation(wh,iterations=7)
        z=cv2.inpaint(cv2.cvtColor(q[...,:3],cv2.COLOR_RGB2BGR),wh.astype(np.uint8)*255,7,cv2.INPAINT_TELEA);q[...,:3]=cv2.cvtColor(z,cv2.COLOR_BGR2RGB);im=Image.fromarray(q)
    im=outl(im);im.save(f'img/{n}.png');a=np.asarray(im).copy();b=a.astype(int);h,w=a.shape[:2]
    lo,hi=(.36,.62) if n[0]=='s' else (.36,.60)
    r=(b[...,0]>120)&(b[...,1]<115)&(b[...,2]<135)&(b[...,0]-b[...,1]>75)&(b[...,2]>25)&(b[...,3]>200);r[:int(h*lo)]=0;r[int(h*hi):]=0;r[:,:int(w*.2)]=0;r[:,int(w*.75):]=0
    l,k=N.label(r);c=np.bincount(l.ravel());c[0]=0
    if k==0: print('no mouth',n);continue
    m=l==c.argmax();ys,xs=np.where(m);m=N.binary_fill_holes(m);d=N.binary_dilation(m,iterations=9)
    rgb=cv2.inpaint(cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2BGR),d.astype(np.uint8)*255,9,cv2.INPAINT_TELEA);o=a.copy();o[...,:3]=cv2.cvtColor(rgb,cv2.COLOR_BGR2RGB);Image.fromarray(o).save(f'img/{n}_f.png')
    s=a.copy();s[...,3]=(N.gaussian_filter(N.binary_dilation(m,iterations=2).astype(np.float32),1)*255).astype(np.uint8)
    y0,y1,x0,x1=ys.min()-5,ys.max()+6,xs.min()-5,xs.max()+6;Image.fromarray(s[y0:y1,x0:x1]).save(f'img/{n}_m.png');M[n]=[int(x0),int(y0),int(x1-x0),int(y1-y0),round((y1-y0)/(x1-x0),2),w,h]
open('mouth.js','w').write('const MO='+json.dumps(M)+';')
for n,f in dict(office='mc_medium_office_1',room='mc_single_room3_1').items(): Image.open(f'/home/user/w/pub/story/{f}.jpg').convert('RGB').save(f'img/{n}.jpg',quality=95)
print(M);S=Image.new('RGB',(12*160,460),'#8ac')
for i,n in enumerate(CH):
    m=Image.open(f'img/{n}.png');m.thumbnail((156,230));S.paste(m,(i*160,0),m)
    if n in M: m=Image.open(f'img/{n}_f.png');m.thumbnail((156,230));S.paste(m,(i*160,230),m)
S.save('/tmp/p.jpg')
