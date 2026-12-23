<!doctype html><html lang="ja" data-resolution="portrait"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<script src="gsap.min.js"></script><script src="lines.js"></script><script src="mouth.js"></script><script src="scene.js"></script>
<style>@font-face{font-family:Klee;src:url(f/KleeOne-SemiBold.ttf)}@font-face{font-family:Noto;font-weight:900;src:url(f/Noto900.ttf)}@font-face{font-family:Dela;src:url(f/Dela.ttf);font-weight:900}
*{margin:0;padding:0}html,body{width:1080px;height:1920px;overflow:hidden;background:#000}canvas{display:block}.p{position:absolute;opacity:0}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="__END__" data-width="1080" data-height="1920">
<canvas id="c" width="1080" height="1920"></canvas><span class="p" style="font-family:Klee">線</span><span class="p" style="font-family:Noto;font-weight:900">1</span><span class="p" style="font-family:Dela;font-weight:900">母</span>
__IMGS__<audio id="a" src="mix.wav" data-start="0" data-duration="__END__" data-track-index="1" data-volume="1"></audio></div>
<script>
g=document.getElementById('c').getContext('2d');const S={t:0};const tl=gsap.timeline({paused:true});let ok=0;
tl.to(S,{t:END,duration:END,ease:'none',onUpdate:()=>{if(ok)draw(S.t)}},0);
window.__timelines=window.__timelines||{};window.__timelines['main']=tl;
document.querySelectorAll('img.p').forEach(i=>IM[i.dataset.n]=i);
const go=()=>{ok=1;window.fr=1;draw(S.t)};
if(document.readyState==='complete')go();else addEventListener('load',()=>Promise.all(['900 40px Noto','40px Klee','900 40px Dela'].map(f=>document.fonts.load(f,'母線1あ'))).then(go));
</script></body></html>
