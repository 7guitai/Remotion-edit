import json,re,io,urllib.request
from PIL import Image,ImageFilter
from concurrent.futures import ThreadPoolExecutor as P
W='/home/user/w/';UA={"User-Agent":"Mozilla/5.0"}
get=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
def outl(im,k=9):
    im=im.crop(im.getbbox());s=min(3,1400/im.height);im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    c=Image.new('RGBA',(im.width+2*k+4,im.height+k+4));c.paste(im,(k+2,k+2),im);a=c.split()[3].filter(ImageFilter.MaxFilter(2*k+1)).filter(ImageFilter.GaussianBlur(1.2))
    o=Image.new('RGBA',c.size,(255,255,255,0));o.putalpha(a);o.alpha_composite(c);return o
def one(n):
    outl(Image.open(f'{W}A/{n}.png')).save(f'img/{n}.png')
names=[c+g+i for c in 'ksmb' for g in 'abc' for i in '1234']
list(P(4).map(one,names))
def pick(f,i,n):
    u=json.load(open(f'{W}cand/{f}.json'))[i][2];outl(Image.open(io.BytesIO(get(re.sub(r"/s\d+(-[a-z0-9-]+)?/","/s0/",u)))).convert('RGBA')).save(f'img/{n}.png')
for a in [('e',3,'card'),('e',7,'feet'),('b',11,'hankou'),('d',69,'grow'),('d',61,'shincho'),('b',34,'pencil'),('d',87,'trip'),('d',63,'nuita')]: pick(*a)
for b in 'retro_living_1 japanese_corridor_1 house_hallway_1 jp_entrance_hall_1 tatami_tv_1 local_station_1 country_road_1'.split():
    Image.open(io.BytesIO(get(f'https://min-chi.material.jp/wp-content/uploads/{b}.jpg'))).convert('RGB').save(f'img/{b}.jpg',quality=92)
import glob
from PIL import ImageDraw
F=sorted(glob.glob('img/*.jpg'))+[f'img/{n}.png' for n in 'card feet hankou grow shincho pencil trip nuita'.split()]
S=Image.new('RGB',(8*240,2*330),'#9bc');D=ImageDraw.Draw(S)
for i,f in enumerate(F):
    m=Image.open(f).convert('RGBA');z=m.size;m.thumbnail((236,300));S.paste(m,(i%8*240,i//8*330+20),m);D.text((i%8*240,i//8*330+4),f[4:]+str(z),fill='black')
S.save('prep.jpg')
