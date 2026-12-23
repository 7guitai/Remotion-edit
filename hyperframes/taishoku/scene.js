// 退職代行から電話が来た。辞めるのは、俺だった — いらすとや素材を、時刻 t だけから動かす
const W=1080,H=1920,GY=1920;
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),lerp=(a,b,k)=>a+(b-a)*k,pr=(t,a,b)=>clamp((t-a)/(b-a));
const out=k=>1-Math.pow(1-clamp(k),3),io=k=>{k=clamp(k);return k*k*(3-2*k)},bk=(k,c=1.9)=>{k=clamp(k);return 1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2)};
const bounce=k=>{k=clamp(k);const n=7.56,d=2.75;return k<1/d?n*k*k:k<2/d?n*(k-=1.5/d)*k+.75:k<2.5/d?n*(k-=2.25/d)*k+.9375:n*(k-=2.625/d)*k+.984};
function rng(s){return()=>{s=(s*16807)%2147483647;return s/2147483647}}
let g,IM={},TT=0;
const load=ns=>Promise.all(ns.map(n=>new Promise((r,j)=>{const i=new Image();i.onload=()=>{IM[n.replace(/\..*/,'')]=i;r()};i.onerror=j;i.src='img/'+n})));
// ---------- 背景 ----------
function room(n,u,o={}){const i=IM[n],z=(o.z||1)*(1+.07*u),h=1620*z,w=h*i.width/i.height,px=o.x===undefined?.5:o.x;g.save();g.beginPath();g.rect(0,300,W,1620);g.clip();if(o.blur)g.filter=`blur(${o.blur}px)`;g.drawImage(i,-(w-W)*clamp(px+(o.pan||0)*u),300-(h-1620)/2,w,h);g.filter='none';
 if(o.tint){g.globalCompositeOperation=o.mode||'multiply';g.fillStyle=o.tint;g.fillRect(0,300,W,1620);g.globalCompositeOperation='source-over'}g.restore()}
const P={red:['#ff2a1a','#ffb31a'],yel:['#ffd21a','#fff3a8'],blue:['#1b2a6b','#3f5fc0'],pink:['#ff8fc0','#ffd9ea'],pur:['#4a1a86','#8a45c8'],gold:['#ffc93a','#fff6c8'],green:['#1f8f56','#7fdca4']};
function vig(a,c='0,0,0'){const G=g.createRadialGradient(540,1120,350,540,1120,1150);G.addColorStop(0,`rgba(${c},0)`);G.addColorStop(1,`rgba(${c},${a})`);g.fillStyle=G;g.fillRect(0,300,W,1620)}
function soft(u,c1='#ffe9c4',c2='#ffc58f'){const G=g.createLinearGradient(0,300,0,1920);G.addColorStop(0,c1);G.addColorStop(1,c2);g.fillStyle=G;g.fillRect(0,300,W,1620);const r=rng(9);for(let i=0;i<22;i++){const x=r()*W,y=300+((r()*1620-u*(40+r()*60)+3240)%1620),s=30+r()*90;g.globalAlpha=.16+.12*Math.sin(u*2+i);g.fillStyle='#fff';g.beginPath();g.arc(x,y,s,0,7);g.fill()}g.globalAlpha=1}
function speed(u,a=.75){g.save();g.translate(540,1150);const r=rng(1+Math.floor(TT*14));g.fillStyle=`rgba(255,255,255,${a})`;for(let i=0;i<60;i++){const an=r()*6.283,w=.006+r()*.018,q=620+r()*260;g.beginPath();g.moveTo(q*Math.cos(an),q*Math.sin(an));g.lineTo(1700*Math.cos(an-w),1700*Math.sin(an-w));g.lineTo(1700*Math.cos(an+w),1700*Math.sin(an+w));g.fill()}g.restore()}
// ---------- 人・物 ----------
function spr(n,u,o){const i=IM[n];let x=o.x===undefined?540:o.x,y=(o.y||1935),h=o.h||1250,rot=o.rot||0,sx=1,sy=1,a=1;const k=pr(u,0,o.et||.26);{const w0=h*i.width/i.height;if(w0<1060&&!o.free)x=clamp(x,w0/2+26,1054-w0/2)}
 if(o.in==='L')x-=(1-bk(k))*760;if(o.in==='R')x+=(1-bk(k))*760;if(o.in==='pop'){const s=lerp(.6,1,bk(k,2.4));sx*=s;sy*=s}if(o.in==='drop')y-=(1-bounce(pr(u,0,.5)))*1500;if(o.in==='up')y+=(1-(y>1890?out(k):bk(k)))*900;if(o.in==='zoom'){const s=lerp(1.5,1,out(k));sx*=s;sy*=s;a=clamp(k*3)}
 const m=o.m||'';if(!m){rot+=Math.sin(TT*2.4+x)*.018;sy*=1+.008*Math.sin(TT*3.4)}if(y>1890&&/laugh|hop|walk/.test(m))y+=88;const tl=o.talk;if(tl){const s=Math.abs(Math.sin(TT*13));sy*=1+.032*s;sx*=1-.015*s}
 if(m.includes('hop')){const q=pr(u,.05,.42);y-=Math.sin(q*3.14159)*(y>1890?75:130);sy*=1+.05*Math.sin(q*3.14159)}
 if(m.includes('shake'))x+=Math.sin(u*75)*9*Math.exp(-u*.8);if(m.includes('trem')){x+=Math.sin(u*92)*4.5}
 if(m.includes('laugh')){y-=Math.abs(Math.sin(u*9))*34;rot+=Math.sin(u*9)*.025}if(m.includes('sway'))rot+=Math.sin(u*2.6)*.035;if(m.includes('sob')){y+=14+Math.abs(Math.sin(u*5))*13;rot-=.02}
 if(m.includes('breath'))sy*=1+.009*Math.sin(u*3.2);if(m.includes('grow')){const s=1+.1*io(u/(o.gd||2));sx*=s;sy*=s}if(m.includes('stretch')){const q=out(pr(u,.35,.75));sy*=1+.13*q;sx*=1-.05*q}
 if(m.includes('walk')){y-=Math.abs(Math.sin(u*8))*26;rot+=Math.sin(u*8)*.045}
 const w=h*i.width/i.height;g.save();g.globalAlpha=a*(o.a===undefined?1:o.a);g.translate(x,y);g.rotate(rot);g.scale(sx*(o.flip?-1:1),sy);g.filter=o.f||'none';g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=22;g.shadowOffsetY=10;let mo=tl&&MO[n];if(mo&&IM[n+'_f']){const v=V[CI],q=v.e[Math.max(0,Math.floor((TT-v.t)*30))]||0,k=clamp((q-.12)*1.5),sc=h/i.height;if(k<.06&&n!=='s0')g.drawImage(i,-w/2,-h,w,h);else{const op={s0:1,st:1,sz:1,sc:1,o0:1,oa:1}[n],m=op?{s:'sp',o:'oc'}[n[0]]:n,M2=MO[m];g.drawImage(IM[n+'_f'],-w/2,-h,w,h);const mw=M2[2]*sc*(1-.12*k)*(op?.8:1),mh2=M2[3]*sc*(.32+.85*k);g.drawImage(IM[m+'_m'],-w/2+(mo[0]+mo[2]/2)*sc-mw/2,-h+mo[1]*sc,mw,mh2)}}else g.drawImage(i,-w/2,-h,w,h);g.restore()}
function sepia(u){g.globalCompositeOperation='multiply';g.fillStyle='#f0cf9a';g.fillRect(0,300,W,1620);g.globalCompositeOperation='color';g.globalAlpha=.45;g.fillStyle='#b98a50';g.fillRect(0,300,W,1620);g.globalAlpha=1;g.globalCompositeOperation='source-over';vig(.45,'70,35,5')}
function motes(u,c='255,250,220'){const r=rng(21);for(let i=0;i<26;i++){const x=(r()*W+u*(50+r()*110))%W,y=1850-((r()*1450+u*(30+r()*90))%1450),q=5+r()*11;g.globalAlpha=.35+.35*Math.sin(TT*3+i);g.fillStyle=`rgb(${c})`;g.beginPath();g.arc(x+Math.sin(TT*2+i)*18,y,q,0,7);g.fill()}g.globalAlpha=1}
function tears(u,x,y,s=1){for(let i=0;i<6;i++){const q=(u*1.5+i/6)%1,sd=i%2?1:-1;g.save();g.globalAlpha=1-q;g.fillStyle='#8fd3ff';g.strokeStyle='#fff';g.lineWidth=5;g.beginPath();const X=x+sd*(120+q*70)*s,Y=y+q*420*s;g.ellipse(X,Y,17*s,27*s,sd*.2,0,7);g.stroke();g.fill();g.restore()}}
function ang(x,y,s,u){g.save();g.translate(x,y);g.scale(s*(1+.14*Math.sin(u*14)),s*(1+.14*Math.sin(u*14)));g.strokeStyle='#e01717';g.lineWidth=17;g.lineCap='round';for(let i=0;i<4;i++){g.rotate(1.5708);g.beginPath();g.moveTo(16,58);g.quadraticCurveTo(18,18,58,16);g.stroke()}g.restore()}
function zap(x,y,u,c='#ffe14d'){g.save();g.translate(x,y);g.lineCap='round';for(const w of[26,15]){g.strokeStyle=w>20?'#7a2a00':c;g.lineWidth=w;for(let i=-1;i<2;i++){const a=-1.57+i*.45,l=70+20*Math.sin(u*18+i);g.beginPath();g.moveTo(50*Math.cos(a),50*Math.sin(a));g.lineTo((50+l)*Math.cos(a),(50+l)*Math.sin(a));g.stroke()}}g.restore()}
function gloom(u,x,y,w){g.save();g.globalAlpha=.8*clamp(u*4);g.strokeStyle='#27306e';g.lineWidth=9;for(let i=0;i<9;i++){g.beginPath();g.moveTo(x-w/2+i*w/8,y);g.lineTo(x-w/2+i*w/8,y+150+(i*53%90));g.stroke()}g.restore()}
function kira(u,c='#fff7b0'){const r=rng(4);for(let i=0;i<14;i++){let x=60+r()*960,y=620+r()*1150;if(Math.abs(x-540)<440&&y>820&&y<1560)x=x<540?50+r()*50:1030-r()*50;const s=(18+r()*34)*Math.abs(Math.sin(u*4+i*1.3));g.fillStyle=c;g.beginPath();for(let k=0;k<8;k++){const a=k*.7854,q=k%2?s*.28:s;g.lineTo(x+q*Math.cos(a),y+q*Math.sin(a))}g.fill()}}
function st(s,x,y,sz,o={}){g.save();g.font=`900 ${sz}px ${o.f||'Noto'}`;g.textAlign=o.al||'center';g.textBaseline='middle';g.lineJoin='round';if(o.rot){g.translate(x,y);g.rotate(o.rot);x=y=0}if(o.o2){g.strokeStyle=o.o2;g.lineWidth=sz*.42;g.strokeText(s,x,y)}if(o.glow){g.shadowColor=o.glow;g.shadowBlur=34}g.strokeStyle=o.o||'#000';g.lineWidth=sz*(o.w||.26);g.strokeText(s,x,y);if(o.glow)g.strokeText(s,x,y);g.shadowBlur=0;g.fillStyle=o.c||'#fff';g.fillText(s,x,y);g.restore()}
function slam(s,u,y,sz,c='#fff200',oc='#d01010',rot=-.06){const k=out(pr(u,0,.16)),z=lerp(2.6,1,k)*(1+.025*Math.sin(u*22));g.save();g.globalAlpha=clamp(k*3);g.translate(540+Math.sin(u*70)*7*Math.exp(-u*5),y);g.scale(z,z);st(s,0,0,sz,{c,o:oc,o2:'#fff',f:'Dela',rot});g.restore()}
function chip(s,u){const k=bk(pr(u,0,.24));g.save();g.translate(50,700);g.rotate(-.04);g.scale(Math.max(.01,k),1);g.font='900 74px Noto';const w=g.measureText(s).width+70;g.fillStyle='#ffe14d';g.strokeStyle='#222';g.lineWidth=9;g.beginPath();g.roundRect(0,-60,w,120,18);g.fill();g.stroke();g.fillStyle='#222';g.textBaseline='middle';g.fillText(s,35,4);g.restore()}

// ---------- この話の小道具 ----------
const RR=(x,y,w,h,r,c,s,lw)=>{g.beginPath();g.roundRect(x,y,w,h,r);if(c){g.fillStyle=c;g.fill()}if(s){g.strokeStyle=s;g.lineWidth=lw||8;g.stroke()}};
const tx=(s,x,y,sz,c,f='Noto',al='left')=>{g.font=`900 ${sz}px ${f}`;g.textAlign=al;g.textBaseline='middle';g.fillStyle=c;g.fillText(s,x,y)};
function shade(a,c='6,8,40'){g.fillStyle=`rgba(${c},${a})`;g.fillRect(0,300,W,1620)}
function sticker(s,x,y,sz,c,o,rot,u){const k=bk(pr(u,0,.2),2.6);if(k<=0.01)return;{g.save();g.font=`900 ${sz}px Dela`;const hw=g.measureText(s).width/2+sz*.42;g.restore();x=clamp(x,hw,W-hw)}g.save();g.translate(x+Math.sin(TT*38)*3,y);g.scale(k,k);st(s,0,0,sz,{c,o,o2:'#fff',f:'Dela',rot});g.restore()}
function split(L,R,k=1){const d=(1-out(k))*700;if(d>1){const q=CUTS[CUTS.findIndex(c=>TT<c.b)-1];if(q){const ci=CI;CI=q.i;C[q.i][q.j](q.b-q.a);CI=ci}}const P=(p)=>{g.beginPath();p.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.closePath()};g.save();g.translate(-d,0);P([[0,300],[620,300],[460,1920],[0,1920]]);g.clip();L();g.restore();g.save();g.translate(d,0);P([[620,300],[W,300],[W,1920],[460,1920]]);g.clip();R();g.restore();if(d>1)return;g.strokeStyle='#fff';g.lineWidth=20;g.beginPath();g.moveTo(622,290);g.lineTo(458,1930);g.stroke()}
function snow(u,n=60){const r=rng(5);g.fillStyle='#fff';for(let i=0;i<n;i++){const x=(r()*W+Math.sin(TT+i)*30+W)%W,y=300+(r()*1620+u*(120+r()*160))%1620;g.globalAlpha=.35+r()*.5;g.beginPath();g.arc(x,y,4+r()*8,0,7);g.fill()}g.globalAlpha=1}



let CI=0;const say=()=>{const v=V[CI];return TT>v.t&&TT<v.t+v.d-.05};
const pan=(u,z0,z1,d,cx,cy,f)=>{const z=lerp(z0,z1,io(u/d));g.save();g.beginPath();g.rect(-80,296,1240,1640);g.clip();g.translate(cx,cy);g.scale(z,z);g.translate(-cx,-cy);f();g.restore()};
const LAY={};function layer(k,f){if(!LAY[k]){const c=document.createElement('canvas');c.width=1240;c.height=1760;const G0=g;g=c.getContext('2d');g.translate(80,-250);f();g=G0;LAY[k]=c}g.drawImage(LAY[k],-80,250)}
// ---------- 場所 ----------
const day=(u,o={})=>room('office',u,{x:.62,blur:3,tint:'#e6e2d6',...o}),night=(u,o={})=>{room('office',u,{x:.62,blur:2,tint:'#2c3a74',...o});vig(.6,'4,6,30')};
// 相手の職場。仕切りと、手元の灯り
function booth(u,o={}){const w=o.warm||0;layer('booth'+w,()=>{const G=g.createLinearGradient(0,300,0,1920);G.addColorStop(0,w?'#4a4660':'#4f6f86');G.addColorStop(1,w?'#a98468':'#a9c0c8');g.fillStyle=G;g.fillRect(-80,250,1240,1760);g.filter='blur(6px)';for(const [x,k]of[[-60,.9],[780,1.1]]){g.fillStyle=w?'#5d5570':'#6f8fa3';g.fillRect(x,760,380*k,1200);g.fillStyle=w?'#7a6f88':'#8fabba';g.fillRect(x,760,380*k,26)}g.fillStyle=w?'#e8c9a0':'#e9f0ee';for(const [x,y,r]of[[70,900,-.05],[180,980,.06],[880,900,.04],[960,1040,-.07]]){g.save();g.translate(x,y);g.rotate(r);g.fillRect(-45,-55,90,110);g.restore()}g.filter='none';const L=g.createRadialGradient(540,700,30,540,900,800);L.addColorStop(0,w?'rgba(255,214,150,.6)':'rgba(255,255,255,.5)');L.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=L;g.fillRect(-80,250,1240,1760)});vig(o.v===undefined?.3:o.v,'10,14,40')}
const memo=()=>{sepiaOn()};function sepiaOn(){g.globalCompositeOperation='multiply';g.fillStyle='#f0cf9a';g.fillRect(0,300,W,1620);g.globalCompositeOperation='color';g.globalAlpha=.45;g.fillStyle='#b98a50';g.fillRect(0,300,W,1620);g.globalAlpha=1;g.globalCompositeOperation='source-over';vig(.45,'70,35,5')}
// ---------- 小道具 ----------
// 受話器を持った俺。n:絵
function me(n,u,o={}){const h=o.h||1200,y=o.y||1935,x=o.x===undefined?560:o.x,i=IM[n],w=h*812/1413;spr(n,u+9,{...o,x:x+(i.width-812)/2*h/1413*0,y,h,m:o.m||'breath',talk:o.talk});if(o.nop)return;
 const hx=x-i.width*h/1413/2+w*.085,hy=y-h*.5,s=h/1200;g.save();g.translate(hx,hy);g.scale(s,s);g.fillStyle='#2b3547';g.strokeStyle='#fff';g.lineWidth=9;g.beginPath();g.moveTo(-62,120);g.quadraticCurveTo(-75,420,30,640);g.lineTo(190,640);g.quadraticCurveTo(70,420,62,110);g.closePath();g.stroke();g.fill();
 g.save();g.rotate(-.16);const hs=()=>{g.beginPath();g.roundRect(-34,-150,68,330,34);g.roundRect(-46,-178,104,96,30);g.roundRect(-46,118,112,92,30)};hs();g.strokeStyle='#fff';g.lineWidth=14;g.stroke();hs();g.fillStyle='#23252b';g.fill();g.fillStyle='rgba(255,255,255,.16)';g.beginPath();g.roundRect(-24,-120,14,270,7);g.fill();g.restore();
 g.fillStyle='#fbd0ab';g.strokeStyle='#d79c74';g.lineWidth=5;g.beginPath();g.roundRect(-66,18,128,112,46);g.fill();g.stroke();for(let k=0;k<3;k++){g.beginPath();g.moveTo(8,42+k*27);g.lineTo(56,42+k*27);g.stroke()}g.restore()}
// 通話の表示
function call(u,name='退職代行　担当者'){g.save();g.translate(540,712);g.globalAlpha=.94;RR(-330,-46,660,92,46,'rgba(16,22,40,.82)');g.fillStyle='#3ddc84';g.beginPath();g.arc(-280,0,14+3*Math.sin(TT*5),0,7);g.fill();tx(name,24,2,44,'#fff','Noto','center');g.restore();g.globalAlpha=1}
const she=(n,u,o={})=>{booth(u,o);spr(n,u+9,{h:1180,y:1945,m:'breath',...o,talk:o.talk===undefined?say():o.talk})};
// 会社の電話機
function desk(u,ring,o={}){g.fillStyle='#8a6a4c';g.fillRect(-80,296,1240,1640);layer('desk',()=>{const G=g.createLinearGradient(0,300,0,1920);G.addColorStop(0,'#5d4632');G.addColorStop(1,'#a88360');g.fillStyle=G;g.fillRect(-80,250,1240,1760);g.fillStyle='#f4f1e6';g.save();g.translate(150,1660);g.rotate(-.12);g.fillRect(-220,-170,460,560);g.restore()});const k=ring?Math.sin(TT*70)*7*(Math.sin(TT*5)>-.35?1:0):0;g.save();g.translate(560+k,1240);g.rotate(-.05+k*.0012);g.scale(1.12,1.12);g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=46;g.shadowOffsetY=26;RR(-400,-330,800,720,46,'#d9dbd6');g.shadowBlur=0;g.shadowOffsetY=0;RR(-400,-330,800,720,46,null,'#b3b6b0',8);
 RR(-360,-290,190,640,60,'#2a2c33');RR(-352,-282,174,190,54,'#383b44');RR(-352,152,174,190,54,'#383b44');RR(-120,-280,480,190,18,'#9fb79a','#4b5148',10);tx('外線1　着信',-96,-226,50,'#1f2b1c');tx('退職代行サービス',-96,-150,50,'#1f2b1c');for(let r=0;r<4;r++)for(let c=0;c<3;c++){RR(-116+c*118,-50+r*98,100,78,14,'#f7f7f3','#b7b9b3',5);tx('123456789*0#'[r*3+c],-66+c*118,-9+r*98,46,'#333','Noto','center')}const on=Math.sin(TT*14)>0;for(let r=0;r<4;r++)RR(250,-50+r*98,100,78,14,r===0&&ring&&on?'#ff4433':'#c9cbc5','#a9aca5',5);if(ring&&on){g.shadowColor='#ff4433';g.shadowBlur=50;RR(250,-50,100,78,14,'#ff4433');g.shadowBlur=0}g.restore();vig(.45,'20,10,0')}
// 名簿。w:30人目に名前を書く進み
function roster(u,o={}){g.fillStyle='#4b3a2c';g.fillRect(-80,296,1240,1640);g.save();g.beginPath();g.rect(-80,296,1240,1640);g.clip();g.translate(540,1160);g.rotate(o.rot===undefined?-.025:o.rot);const z=o.z||1;g.scale(z,z);g.translate(-540,-1160-(o.dy||0));g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=50;RR(60,420,960,4250,8,'#fcfbf6');g.shadowBlur=0;tx('早期退職　候補者名簿',110,520,66,'#222');RR(790,480,190,74,8,null,'#c01818',7);tx('社外秘',885,518,50,'#c01818','Noto','center');const H=112;g.fillStyle='#2f4a6b';g.fillRect(100,600,880,84);tx('No.',125,643,44,'#fff');tx('氏名',280,643,44,'#fff');tx('年齢',660,643,44,'#fff');tx('部署',810,643,44,'#fff');const N='青木 池田 上野 江口 大西 加納 岸本 久保 小松 坂井 島田 杉浦 関口 田所 千葉 塚本 手塚 戸川 中西 西野 沼田 野口 橋本 平井 福田 星野 牧野 三浦 村上'.split(' '),D='営業 製造 経理 物流 開発'.split(' ');for(let i=0;i<30;i++){const y=740+i*H;g.fillStyle=i%2?'#eef1f5':'#fcfbf6';g.fillRect(100,y-H/2,880,H);if(i===29){g.fillStyle='rgba(255,214,70,.5)';g.fillRect(100,y-H/2,880,H)}tx(String(i+1),130,y,52,'#444');if(i<29){tx(N[i],280,y,58,'#222');tx(String(50+(i*7)%10),672,y,50,'#444');tx(D[i%5],810,y,50,'#444')}g.strokeStyle='#c3cad3';g.lineWidth=3;g.beginPath();g.moveTo(100,y+H/2);g.lineTo(980,y+H/2);g.stroke()}if(o.mark){g.fillStyle='rgba(255,120,90,.4)';g.fillRect(470,740+30*H+28,520*o.mark,66)}tx('作成　総務課長　佐伯',980,740+30*H+60,46,'#555','Noto','right');if(o.w>0){const y=740+29*H;g.save();g.beginPath();g.rect(250,y-60,730*o.w,120);g.clip();tx('佐 伯',280,y,86,'#1b2d6b','Klee');tx('52',672,y,64,'#1b2d6b','Klee');tx('総務',810,y,64,'#1b2d6b','Klee');g.restore();if(o.w<1){const x=270+680*o.w,yy=y+22*Math.sin(TT*26);g.save();g.translate(x,yy);g.rotate(.6);g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=14;g.shadowOffsetX=14;RR(-24,-400,48,190,[24,24,6,6],'#16181f');RR(-22,-205,44,130,6,'#262a35');g.shadowBlur=0;g.shadowOffsetX=0;g.fillStyle='#d9b45a';g.fillRect(-25,-216,50,14);RR(12,-385,12,130,6,'#d9b45a');g.fillStyle='rgba(255,255,255,.22)';g.fillRect(-14,-385,7,300);g.fillStyle='#3a3f4d';g.beginPath();g.moveTo(-20,-76);g.lineTo(20,-76);g.lineTo(13,-44);g.lineTo(-13,-44);g.fill();g.fillStyle='#d9b45a';g.beginPath();g.moveTo(-13,-44);g.lineTo(13,-44);g.lineTo(0,4);g.fill();g.restore()}}g.restore();vig(.4,'20,10,0')}
// 夜明け前の時計／昼の時計
function clock(u,am){const G=g.createLinearGradient(0,300,0,1920);G.addColorStop(0,am?'#070a22':'#bfe0f2');G.addColorStop(1,am?'#1b2452':'#fff3d6');g.fillStyle=G;g.fillRect(-80,296,1240,1640);const s=1+.03*u;g.save();g.translate(540,1130);g.scale(s,s);g.shadowColor='rgba(0,0,0,.45)';g.shadowBlur=50;RR(-450,-250,900,500,50,am?'#0e1018':'#f2efe6',am?'#343849':'#cfc8b6',14);g.shadowBlur=0;const c=am?'#ff5a4a':'#3a3428';if(am){g.shadowColor=c;g.shadowBlur=36}tx(am?'午前':'午後',-390,-160,72,c);g.font='900 300px Noto';g.textAlign='center';g.textBaseline='middle';g.fillStyle=c;g.fillText('2',-215,50);g.fillText('47',165,50);if(Math.sin(TT*6)>-.3){g.beginPath();g.arc(-75,5,20,0,7);g.arc(-75,105,20,0,7);g.fill()}g.shadowBlur=0;g.restore();vig(am?.6:.12,am?'0,0,20':'120,90,30')}
// 夜の机で寝ている
function doze(u,o={}){night(u,o);g.fillStyle='rgba(120,170,255,.16)';g.beginPath();g.moveTo(1080,1150);g.lineTo(1080,1650);g.lineTo(150,1650);g.lineTo(420,980);g.fill();spr('sz',9+u,{x:480,h:1080,y:2010+8*Math.sin(TT*1.6),rot:.2,free:1,m:'x',f:'brightness(.72) saturate(.8)'});g.fillStyle='#20263f';g.fillRect(-80,1560,1240,400);g.fillStyle='#38406a';g.fillRect(-80,1560,1240,14);RR(730,1230,330,250,16,'#141828','#3b4468',8);RR(752,1252,286,196,8,'#b9d2ff');g.fillStyle='#141828';g.fillRect(870,1480,50,84);for(let i=0;i<5;i++)RR(120+i*4,1530-i*26,300,24,4,i%2?'#a9b1cc':'#c5cce2');vig(.35,'4,6,30')}
// 携帯の画面
function phone(u,f,o={}){g.fillStyle=o.bg||'#1a2140';g.fillRect(-80,296,1240,1640);vig(.5,'0,0,20');g.save();g.translate(540,1270+(o.dy||0));g.rotate(o.rot||0);const z=(o.z||1)*(1+.025*u);g.scale(z,z);g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=60;RR(-400,-620,800,1500,80,'#0c0d12','#4a4e5c',10);g.shadowBlur=0;RR(-368,-588,736,1440,56,'#f6f7fa');g.fillStyle='#23408f';g.beginPath();g.roundRect(-368,-588,736,130,[56,56,0,0]);g.fill();tx('退職代行　お申し込み',0,-520,56,'#fff','Noto','center');f();g.restore()}
const field=(l,v,y,o={})=>{tx(l,-320,y,44,'#68728a');RR(-326,y+36,652,o.h||100,14,o.hot?'#fff6cf':'#fff',o.hot?'#e0a91a':'#c5ccda',6);(v.split?v.split('\n'):[v]).forEach((s,i)=>tx(s,-300,y+36+((o.sz||54)>100?(o.h||100)/2:52)+i*(o.sz>70?104:78)+(o.sz>70&&o.sz<100?20:0),o.sz||54,'#1c2130'))};
// 有給の手続き用紙。同じ書式を2年前と今で使う
function leave(u,n,yr,o={}){g.fillStyle=o.bg||'#4b3a2c';g.fillRect(-80,296,1240,1640);g.save();g.translate(540,1230);g.rotate(-.03);const z=1+.03*u;g.scale(z,z);g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=46;RR(-440,-470,880,1100,8,'#fdfcf7');g.shadowBlur=0;tx('退職手続き',0,-370,82,'#222','Noto','center');g.fillStyle='#222';g.fillRect(-370,-300,740,6);tx(yr,370,-240,46,'#555','Noto','right');tx('有給休暇　残',-370,-150,60,'#444');tx(n,360,-10,180,'#1b2d6b','Dela','right');tx('消化',-370,190,60,'#444');const k=out(pr(u,o.at===undefined?.5:o.at,(o.at===undefined?.5:o.at)+.18));if(k>0){g.save();g.globalAlpha=k;g.translate(170,200);const q=lerp(1.9,1,k);g.scale(q,q);g.rotate(-.1);RR(-200,-76,400,152,16,null,'#c01818',13);tx('全　部',0,4,104,'#c01818','Noto','center');g.restore()}tx('担当　総務課',-370,440,50,'#555');g.restore();vig(.4,'20,10,0')}
function big(u,s,y=1130,sz=250,c='#fff',o='#14205a'){const k=out(pr(u,0,.2));g.save();g.globalAlpha=k;g.translate(540,y);g.scale(lerp(1.25,1,k),lerp(1.25,1,k));st(s,0,0,sz,{c,o,w:.16,f:'Dela'});g.restore()}
// 声の波。amp:0で無音
function wave(u,amp,c='#7fd6ff'){g.fillStyle='#0b1024';g.fillRect(-80,296,1240,1640);const G=g.createRadialGradient(540,1130,40,540,1130,800);G.addColorStop(0,'rgba(70,110,200,.35)');G.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=G;g.fillRect(0,300,W,1620);const r=rng(6);for(let i=0;i<41;i++){const d=Math.abs(i-20)/20,h=10+amp(i,u)*(1-d*d)*(120+r()*190);RR(540+(i-20)*24-7,1130-h,14,h*2,7,c)}vig(.5,'0,0,20')}
// 空いた机と胃薬
function pills(x,y,s){g.save();g.translate(x,y);g.scale(s,s);g.rotate(-.04);g.shadowColor='rgba(0,0,0,.4)';g.shadowBlur=30;g.shadowOffsetY=12;RR(-210,-150,420,300,14,'#fff','#c9ced6',6);g.shadowBlur=0;g.shadowOffsetY=0;g.fillStyle='#2f9e6b';g.fillRect(-207,-147,414,84);tx('胃　薬',0,18,118,'#1d5c40','Noto','center');tx('食後 2錠',0,108,44,'#5b6b63','Noto','center');tx('錠剤',0,-103,50,'#fff','Noto','center');g.restore()}
function empty(u,z=1){day(u,{x:.62,z:1.15,blur:5});g.fillStyle='#d8d4c8';g.fillRect(-80,1480,1240,500);g.fillStyle='#f0ede4';g.fillRect(-80,1480,1240,22);pills(560,1420,z)}
// 昼の布団。上から見た絵
function futon(u){const G=g.createLinearGradient(0,300,1080,1920);G.addColorStop(0,'#e9dcc0');G.addColorStop(1,'#d6c19a');g.fillStyle=G;g.fillRect(-80,296,1240,1640);g.strokeStyle='rgba(150,120,70,.25)';g.lineWidth=5;for(let i=0;i<26;i++){g.beginPath();g.moveTo(-80,320+i*64);g.lineTo(1160,320+i*64);g.stroke()}g.save();g.translate(540,1180);g.rotate(-.05);g.shadowColor='rgba(80,50,10,.4)';g.shadowBlur=50;RR(-440,-560,880,1500,50,'#fbfbf8');g.shadowBlur=24;RR(-330,-500,660,430,130,'#fff','#e3e6ee',8);g.shadowBlur=0;g.save();g.beginPath();g.rect(-600,-900,1200,1120);g.clip();const i=IM.sz,h=1000,w=h*i.width/i.height;g.save();g.translate(0,-20);g.rotate(.05+.01*Math.sin(TT*1.3));g.drawImage(IM.sz_f,-w/2,-430,w,h);{const q=h/i.height,m=MO.sz,m2=MO.s0,W2=m2[2]*q*.92;g.drawImage(IM.s0_m,-w/2+(m[0]+m[2]/2)*q-W2/2,-430+m[1]*q-10,W2,m2[3]*q*.92)}g.restore();g.restore();const b=30+6*Math.sin(TT*1.5);g.shadowColor='rgba(60,60,90,.3)';g.shadowBlur=30;RR(-470,150+b,940,1000,70,'#8fb0d8');g.shadowBlur=0;RR(-470,150+b,940,130,[70,70,10,10],'#f7f9fc');g.strokeStyle='rgba(255,255,255,.4)';g.lineWidth=8;for(let k=0;k<6;k++){g.beginPath();g.moveTo(-470+k*190,290+b);g.lineTo(-470+k*190-160,1100);g.moveTo(-470+k*190-160,290+b);g.lineTo(-470+k*190,1100);g.stroke()}g.restore();g.save();g.globalCompositeOperation='soft-light';g.fillStyle='rgba(255,236,170,.75)';g.beginPath();g.moveTo(620,296);g.lineTo(1160,296);g.lineTo(700,1930);g.lineTo(-80,1930);g.fill();g.restore();vig(.18,'120,80,20')}
// 登録ボタン。押されると「登録済み」に変わる
function subscribe(u){const k=bk(pr(u,.02,.3)),on=u>1.15,p=1-.07*Math.exp(-Math.pow((u-1.15)*12,2));g.save();g.translate(540,800);g.scale(Math.max(.01,k)*p,Math.max(.01,k)*p);g.shadowColor='rgba(0,0,0,.45)';g.shadowBlur=30;g.shadowOffsetY=10;RR(-400,-85,800,170,85,on?'#e9e9ec':'#d61f1f');g.shadowBlur=0;g.shadowOffsetY=0;tx(on?'登録済み':'チャンネル登録',0,4,88,on?'#3a3a40':'#fff','Noto','center');g.restore()}
const T9=()=>say();
const C=[
// 0
[(u)=>{pan(u,1.0,1.14,1.6,620,1080,()=>desk(u,1));},(u)=>{room('office',u,{x:.62,blur:4,tint:'#8a88a8'});me('sh',u,{h:1300,y:1985,m:'x'});vig(.5)}],
// 1
[(u)=>{desk(u,0);shade(.45,'10,5,0');big(u,'3件目',1130,260)},(u)=>{day(u);me('s0',u,{h:1180});vig(.25)}],
// 2
[(u)=>{she('o0',u);call(u)},(u)=>{she('o0',u,{h:1260,y:1990});call(u)}],
// 3
[(u)=>{day(u);me('s0',u,{h:1200,talk:T9()});vig(.25)}],
// 4
[(u)=>{she('o0',u,{h:1180});call(u)},(u)=>{pan(u,1.0,1.1,2,540,1100,()=>she('o0',u,{h:1360,y:2040,v:.6}));call(u)}],
// 5
[(u)=>{day(u,{tint:'#b9b6c4'});me('sh',u,{h:1260,y:1960,talk:T9(),x:570});vig(.45)}],
// 6
[(u)=>{she('oa',u,{h:1200});call(u)},(u)=>{split(()=>{booth(u);spr('oa',9+u,{x:270,h:880,y:1950,free:1,talk:T9()})},()=>{day(u,{tint:'#b9b6c4'});me('sq',u,{x:806,h:830,y:1950,free:1})},pr(u,0,.22))}],
// 7
[(u)=>{day(u);me('s0',u,{h:1240,talk:T9()});vig(.3)}],
// 8
[(u)=>{day(u,{tint:'#a8a6b8'});me('st',u,{h:1200,nop:1,x:540});vig(.4)},(u)=>{room('office',u,{x:.5,blur:4,tint:'#6a6a90'});me('sp',u,{h:1300,y:1985,m:'grow',nop:1});vig(.6)}],
// 9
[(u)=>{room('office',u,{x:.75,blur:0,tint:'#c9c6cf'});vig(.35)},(u)=>{roster(u,{z:1.02+.03*u});shade(.42,'10,5,0');big(u,'30人',1130,280,'#fff','#7a0f1c')},(u)=>{if(u<.9){day(u,{tint:'#8f8ca6'});spr('st',9+u,{h:1180+60*u,m:'breath'});vig(.5)}else{roster(u,{z:1.02+.04*(u-.9),dy:2950,mark:out(pr(u,1.0,1.35))})}}],
// 10
[(u)=>{roster(u,{z:1.02,dy:150+2350*io(pr(u,.05,1.5))})},(u)=>{roster(u,{z:1.06+.03*u,dy:2700})}],
// 11
[(u)=>{day(u,{tint:'#b9b6c4'});me('sq',u,{h:1200,talk:T9()});vig(.35)}],
// 12
[(u)=>{she('o0',u,{h:1200});call(u)},(u)=>{clock(u,1)}],
// 13
[(u)=>{clock(1.5+u,1)},(u)=>{night(u,{x:.75,blur:0})},(u)=>{pan(u,1.0,1.07,2.2,500,1300,()=>doze(u))}],
// 14
[(u)=>{day(u,{tint:'#a8a6b8'});me('sp',u,{h:1220,nop:1});vig(.45)},(u)=>{phone(u,()=>{field('お名前','佐伯 様',-390);field('ご利用料金','22,000円（税込）',-190,{hot:1});field('お支払い','クレジットカード',10);RR(-300,260,600,140,70,'#d61f1f');tx('申し込む',0,333,68,'#fff','Noto','center')})},(u)=>{phone(1.5+u,()=>{field('お名前','佐伯 様',-390);field('ご利用料金','22,000円（税込）',-190);field('お支払い',u>.8?'カード決済　完了':'クレジットカード',10,{hot:u>.8});if(u>.8)tx('受付　午前2時47分',0,480,52,'#c01818','Noto','center');const p=1-.06*Math.exp(-Math.pow((u-.5)*10,2));g.save();g.translate(0,330);g.scale(p,p);RR(-300,-70,600,140,70,u>.5?'#8d97ab':'#d61f1f');tx(u>.5?'申込済み':'申し込む',0,3,68,'#fff','Noto','center');g.restore();if(u>.5){g.strokeStyle=`rgba(214,31,31,${1-pr(u,.5,1)})`;g.lineWidth=12;g.beginPath();g.arc(120,340,60+200*pr(u,.5,1),0,7);g.stroke()}})}],
// 15
[(u)=>{phone(u,()=>{field('お名前','佐伯 様',-390);field('退職理由','',-190,{hot:1,h:240});if(Math.sin(TT*9)>0){g.fillStyle='#1c2130';g.fillRect(-296,-124,6,66)}field('備考','',150,{h:260})},{z:1.05})},(u)=>{phone(2.7+u,()=>{field('お名前','佐伯 様',-390);field('退職理由','眠い',-190,{hot:1,h:240,sz:150});field('備考','',150,{h:260})},{z:1.05})}],
// 16
[(u)=>{she('oa',u,{h:1200});call(u)}],
// 17
[(u)=>{phone(u,()=>{const s='引き止めないで\nください',n=Math.floor(u*11);field('退職理由','眠い',-440,{h:130,sz:64});field('備考',s.slice(0,n),-190,{hot:1,h:620,sz:86,});},{z:1.05})},(u)=>{if(u<1.75)phone(1.6+u,()=>{field('退職理由','眠い',-440,{h:130,sz:64});field('備考','引き止めないで\nください\n'+'たぶん\n断れないので'.slice(0,Math.floor(u*9)),-190,{hot:1,h:620,sz:86})},{z:1.05});else pan(u-1.75,1.18,1.24,2,460,1250,()=>doze(3+u))}],
// 18
[(u)=>{day(u,{tint:'#a8a6b8'});me('sc',u,{h:1200,talk:T9()});vig(.4)},(u)=>{day(1+u,{tint:'#a8a6b8'});me('sp',u,{h:1200,talk:T9()});vig(.45)},(u)=>{day(2+u,{tint:'#a8a6b8'});me('sp',u,{h:1300,y:1985,talk:T9()});vig(.5)}],
// 19
[(u)=>{she('oa',u,{h:1180});call(u)},(u)=>{she('oa',u,{h:1260,y:1985});call(u)}],
// 20
[(u)=>{day(u,{tint:'#b9b6c4'});me('sh',u,{h:1220,talk:T9()});vig(.4)}],
// 21
[(u)=>{she('oa',u,{h:1220,v:.45});call(u)},(u)=>{pan(u,1.0,1.1,2.4,540,1150,()=>she('oa',u,{h:1300,y:2010,v:.65}));call(u)}],
// 22
[(u)=>{wave(u,(i,u)=>.05+.03*Math.sin(TT*7+i))},(u)=>{wave(u,(i,q)=>.05+.75*Math.exp(-Math.pow((q-.55)*3.2,2))*(.6+.4*Math.sin(i*1.7+TT*30)))}],
// 23
[(u)=>{pan(u,1.0,1.05,2,540,1150,()=>she('oc',u,{h:1240,y:1975,warm:1,v:.5}))},(u)=>{leave(u,'11日','2年前の春',{at:.12});},(u)=>{pan(u,1.0,1.08,2.7,540,1150,()=>she('oc',u,{h:1360,y:2030,warm:1,v:.6}))},(u)=>{pan(u,1.08,1.11,1.4,540,1150,()=>she('oc',2.7+u,{h:1360,y:2030,warm:1,v:.6}))}],
// 24
[(u)=>{day(u,{tint:'#9c98ac'});me('ss',u,{h:1240,m:'x',talk:T9()});vig(.45)}],
// 25
[(u)=>{she('o0',u,{h:1200,warm:1,v:.45});call(u)},(u)=>{day(u);me('s0',u,{h:1180});memo()},(u)=>{day(1+u);me('s0',u,{h:1320,y:1990});motes(u);memo()}],
// 26
[(u)=>{room('office',u,{x:.62,blur:0});memo()},(u)=>{pan(u,1.0,1.1,1.8,560,1400,()=>empty(u,1.15));memo()},(u)=>{day(u,{tint:'#8f8ca6'});me('sc',u,{h:1240});vig(.5)}],
// 27
[(u)=>{pan(u,1.0,1.06,2,560,1200,()=>{day(u,{tint:'#8f8ca6'});me('sc',u,{h:1320,y:1985,talk:T9()})});vig(.5)}],
// 28
[(u)=>{she('oc',u,{h:1240,y:1975,warm:1,v:.5});call(u)},(u)=>{pan(u,1.0,1.12,3,540,1150,()=>she('oc',u,{h:1380,y:2040,warm:1,v:.6}));motes(u)}],
// 29
[(u)=>{day(u,{tint:'#b9b6c4'});spr('st',9+u,{h:1180,m:'breath'});vig(.4)},(u)=>{roster(u,{z:1.15,dy:2560+80*io(u/1.4)})},(u)=>{roster(u,{z:1.1+.02*u,dy:2720,w:pr(u,.1,1.0)})}],
// 30
[(u)=>{day(u,{tint:'#efe3cc'});me('s0',u,{h:1200,talk:T9()});vig(.3)},(u)=>{day(1+u,{tint:'#f3e4c6'});me('s0',u,{h:1280,y:1975,talk:T9()});vig(.3)}],
// 31
[(u)=>{leave(u,'38日','今日',{at:1.6})},(u)=>{pan(u,1.0,1.06,2.4,560,1200,()=>{day(2+u,{tint:'#f3e4c6'});me('s0',u,{h:1320,y:1985,talk:T9()})});vig(.35)}],
// 32
[(u)=>{she('oc',u,{h:1220,warm:1,v:.4});call(u)},(u)=>{pan(u,1.0,1.06,2,540,1150,()=>she('o0',u,{h:1320,y:2010,warm:1,v:.45}));motes(u)}],
// 33
[(u)=>{pan(u,1.0,1.1,3,560,1150,()=>{day(u,{tint:'#ffe2b0'});me('s0',u,{h:1280,y:1975,talk:T9()})});motes(u);vig(.35,'70,35,5')}],
// 34
[(u)=>{clock(u,0)},(u)=>{pan(u,1.18,1.0,3,540,1050,()=>futon(u))}],
// 35 眠ったまま、登録のお願い
[(u)=>{futon(3+u);motes(u,'255,250,225')},(u)=>{futon(4.2+u);motes(1.2+u,'255,250,225');g.save();g.translate(0,820);subscribe(u);g.restore()}]];
const CUTS=[];V.forEach((v,i)=>{const T=[v.s,...v.b.map(b=>v.t+b)],E=i+1<V.length?V[i+1].s:END;if(T.length!==C[i].length)console.error('cut mismatch',i,T.length,C[i].length);T.forEach((a,j)=>CUTS.push({i,j,a,b:j+1<T.length?T[j+1]:E}))});
const HARD=new Set(['5.0']);
const SLIDE=new Map([['9.0',1],['34.0',1]]);
function draw(t){t=clamp(t,0,END-.001);TT=t;const c=CUTS.find(c=>t<c.b)||CUTS[CUTS.length-1],u=t-c.a,v=V[c.i];CI=c.i;g.setTransform(1,0,0,1,0,0);g.fillStyle='#000';g.fillRect(0,0,W,H);
 g.save();const id=c.i+'.'+c.j;let s=1+.05*(1-out(pr(u,0,.22)))+.016*Math.min(u,2.5),dx=0,dy=0;if(HARD.has(id)){const e=Math.exp(-u*7);dx=Math.sin(u*70)*26*e;dy=Math.cos(u*61)*18*e;s+=.05*e}g.translate(540+dx,1110+dy);g.scale(s,s);g.translate(-540,-1110);const sw=SLIDE.has(id)?out(pr(u,0,.24)):1;if(sw<1){const q=CUTS[CUTS.indexOf(c)-1],d=SLIDE.get(id);g.save();g.translate(-d*W*sw,0);C[q.i][q.j](q.b-q.a);g.restore();g.translate(d*W*(1-sw),0);g.beginPath();g.rect(0,300,W,1620);g.clip()}C[c.i][c.j](u);g.restore();
 if(HARD.has(id)&&u<.09){g.fillStyle=`rgba(255,255,255,${.8*(1-u/.09)})`;g.fillRect(0,300,W,1620)}
 // 帯
 const G=g.createLinearGradient(0,0,0,300);G.addColorStop(0,'#0b0d22');G.addColorStop(1,'#1c2350');g.fillStyle=G;g.fillRect(0,0,W,300);g.fillStyle='#ffd34d';g.fillRect(0,294,W,6);
 st('ちょこっと沁みる話',540,116,108,{c:'#fff',o:'#1a1430',w:.2,glow:'#c9a24a'});st('〜 俺の退職が、電話で来た 〜',540,232,70,{c:'#ffe58a',o:'#1a1430',w:.22});
 // 字幕
 const ls=v.cap.split('/')[c.j].split('\n'),mx=Math.max(...ls.map(l=>l.length)),sz=Math.min(122,Math.floor(1010/mx)),k=bk(pr(u,0,.15),2.6),z=lerp(.78,1,k);if(1){g.save();g.translate(540,ls.length>1?480:430);g.scale(z,z);ls.forEach((l,q)=>st(l,0,(q-(ls.length-1)/2)*sz*1.2,sz,v.i>=23&&v.i<35?{c:'#fff',o:'#2a2f55',w:.2}:{c:'#fff',o:v.c,w:.24,o2:'#fff'}));g.restore()}}
