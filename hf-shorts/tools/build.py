"""python3 build.py <フォルダ> <node_modules> <立ち絵フォルダ>: 書き出し用の <フォルダ>/build/ を組む（自分で完結、コミットしない）"""
import json, os, re, shutil, sys
from PIL import Image
D, NM, CH = (os.path.abspath(a) for a in sys.argv[1:4])
B = f"{D}/build"
shutil.rmtree(B, ignore_errors=True); os.makedirs(f"{B}/f"); os.makedirs(f"{B}/c")
s = json.load(open(f"{D}/script.json")); t = json.load(open(f"{D}/timing.json"))
open(f"{B}/data.js", "w").write("const DATA=" + json.dumps({"script": s, "timing": t}, ensure_ascii=False))
css = ""
for pkg, w in [("line-seed-jp", 700), ("line-seed-jp", 800), ("ibm-plex-mono", 600)]:
    c = open(f"{NM}/@fontsource/{pkg}/{w}.css").read()
    for f in re.findall(r"url\(\./files/([^)]+\.woff2)\)", c):
        shutil.copy(f"{NM}/@fontsource/{pkg}/files/{f}", f"{B}/f/{f}")
    css += re.sub(r",\s*url\([^)]+\.woff\) format\('woff'\)", "", c).replace("./files/", "f/")
open(f"{B}/fonts.css", "w").write(css)
def bust(src, dst):
    """立ち絵を胸から上（上から75%）だけにして、大きすぎるものは縮める"""
    a = Image.open(src).convert("RGBA")
    if a.height > 1200: a = a.resize((round(a.width * 1200 / a.height), 1200), Image.LANCZOS)
    a.crop((0, 0, a.width, int(a.height * 0.75))).save(dst)
im = {}
for who, d in (("z", "zundamon-ahiru"), ("m", "metan-ahiru")):
    for f in sorted(x for x in os.listdir(f"{CH}/{d}") if x.endswith(".png")):
        bust(f"{CH}/{d}/{f}", f"{B}/c/{who}_{f}"); im[f"{who}_{f[:-4]}"] = f"c/{who}_{f}"
shutil.copy(f"{NM}/gsap/dist/gsap.min.js", B); shutil.copy(f"{D}/scene.js", B)
shutil.copy(f"{D}/../kit.js", B)
clips = {}
if os.path.isdir(f"{D}/clips"):  # 引用映像。<名前>/0001.jpg … を30コマ毎秒で置く
    shutil.copytree(f"{D}/clips", f"{B}/clips", ignore=shutil.ignore_patterns(".*")); clips = {c: len(os.listdir(f"{B}/clips/{c}")) for c in os.listdir(f"{B}/clips")}
if os.path.exists(f"{D}/mix.wav"): shutil.copy(f"{D}/mix.wav", B)
T = t["total"]
open(f"{B}/index.html", "w").write(f"""<!doctype html><html lang="ja" data-resolution="portrait"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<link rel="stylesheet" href="fonts.css"><script src="gsap.min.js"></script><script src="data.js"></script><script>const IMAGES={json.dumps(im)},CLIPS={json.dumps(clips)};</script><script src="kit.js"></script><script src="scene.js"></script>
<style>*{{margin:0;padding:0}}html,body{{width:1080px;height:1920px;overflow:hidden;background:#DCE8EE}}canvas{{display:block}}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{T}" data-width="1080" data-height="1920">
<canvas id="c" width="1080" height="1920"></canvas>
<audio id="a" src="mix.wav" data-start="0" data-duration="{T}" data-track-index="1" data-volume="1"></audio></div>
<script>
setup(document.getElementById("c")).then(()=>{{
const S={{t:0}},tl=gsap.timeline({{paused:true}});
tl.to(S,{{t:{T},duration:{T},ease:"none",onUpdate:()=>draw(S.t)}},0);
draw(0);window.__timelines=window.__timelines||{{}};window.__timelines["main"]=tl;}});
</script></body></html>""")
