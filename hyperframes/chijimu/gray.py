# 同じ絵の髪だけを塗り替える（顔・服はそのまま）
import numpy as np
from PIL import Image
from scipy import ndimage as N
def mask(im,hue,vmax,smin):
    h=np.asarray(im.convert('RGB').convert('HSV')).astype(np.float32);H,S,V=h[...,0]*360/255,h[...,1]/255,h[...,2]/255
    a=np.asarray(im)[...,3]>120
    m=a&hue(H)&(V<vmax)&(S>smin);l,n=N.label(m);c=np.bincount(l.ravel());c[0]=0
    keep=c>max(1500,0);m=keep[l]
    m=N.binary_closing(m,iterations=4)
    return N.gaussian_filter(m.astype(np.float32),1.6)
def lum(a): return (a@np.array([.3,.59,.11],np.float32))/255
def paint(im,m,f):
    a=np.asarray(im).astype(np.float32);rgb=a[...,:3];o=rgb*(1-m[...,None])+f(lum(rgb))*m[...,None]
    a[...,:3]=np.clip(o,0,255);return Image.fromarray(a.astype(np.uint8),'RGBA')
def grey(L):
    k=np.clip((L-.10)/.30,0,1)[...,None];return np.array([150,142,152])*(1-k)+np.array([238,234,226])*k
def mix(L): # 白髪まじり：暗い束だけ白く
    k=np.clip((L-.19)/.05,0,1)[...,None];b=np.array([112,78,62])*(L[...,None]/.30);return np.array([196,188,186])*(1-k)+b*k
def wr(im,m): # ほうれい線
    a=np.asarray(im).astype(int);h,w=m.shape;r=(a[...,0]>150)&(a[...,1]<75)&(a[...,2]<110)&(a[...,2]>35)&(a[...,3]>200);r[:int(h*.45)]=0;r[int(h*.68):]=0
    l,n=N.label(r);c=np.bincount(l.ravel());c[0]=0;ys,xs=np.where(l==c.argmax());cx,y0=xs.mean(),ys.min()
    S=4;o=Image.new('RGBA',(w*2,h*2));from PIL import ImageDraw as D;d=D.Draw(o);W=w*.125
    for s in(-1,1):
        p=[(2*(cx+s*(W+w*.045*t+w*.012*np.sin(t*3.14))),2*(y0-h*.018+h*.075*t)) for t in np.linspace(0,1,14)]
        d.line(p,fill=(196,146,92,255),width=int(w*.024),joint='curve')
        for q in(p[0],p[-1]):
            R=w*.011;d.ellipse((q[0]-R,q[1]-R,q[0]+R,q[1]+R),fill=(196,146,92,255))
    im.alpha_composite(o.resize((w,h),Image.LANCZOS));return im
def brown(L):
    k=np.clip((L-.10)/.22,0,1)[...,None];return np.array([44,24,18])*(1-k)+np.array([96,60,44])*k
for g in 'abc':
    for i in '1234':
        im=Image.open(f'img/m{g}{i}.png').convert('RGBA');m=mask(im,lambda H:(H<42)|(H>348),.62,.3)
        o=paint(im,m,grey);o=o if g+i=='c2' else wr(o,m);o.save(f'img/g{g}{i}.png');paint(im,m,mix).save(f'img/h{g}{i}.png')
        k=Image.open(f'img/k{g}{i}.png').convert('RGBA');H0=k.height
        mk=np.maximum(mask(k,lambda H:(H>195)&(H<260),.42,.12),mask(k,lambda H:H>-1,.26,-1));mk[int(H0*.6):]=0
        paint(k,mk,brown).save(f'img/n{g}{i}.png')
