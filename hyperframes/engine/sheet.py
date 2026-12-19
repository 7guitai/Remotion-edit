import sys,glob
from PIL import Image,ImageDraw
fs=sys.argv[2:]; W=220
o=Image.new('RGB',(W*min(8,len(fs)),(W+30)*((len(fs)+7)//8)),'white');d=ImageDraw.Draw(o)
for i,f in enumerate(fs):
    try: im=Image.open(f).convert('RGBA');im.thumbnail((W-10,W-10))
    except Exception: continue
    x,y=(i%8)*W,(i//8)*(W+30);o.paste(im,(x+5,y+5),im);d.text((x+5,y+W),f.split('/')[-1][-22:],fill='black')
o.save(sys.argv[1])
