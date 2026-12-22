// 縮む線 — いらすとや素材を、時刻 t だけから動かす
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
function burst(k,u,o={}){const [a,b]=P[k],cx=o.x||540,cy=o.y||1150;g.fillStyle=a;g.fillRect(0,300,W,1620);g.save();g.beginPath();g.rect(0,300,W,1620);g.clip();g.translate(cx,cy);g.rotate(u*.35);g.fillStyle=b;const n=22;for(let i=0;i<n;i++){g.beginPath();g.moveTo(0,0);g.arc(0,0,1700,i/n*6.283,(i+.5)/n*6.283);g.fill()}g.restore();const G=g.createRadialGradient(cx,cy,60,cx,cy,1000);G.addColorStop(0,'rgba(255,255,255,.75)');G.addColorStop(.5,'rgba(255,255,255,0)');G.addColorStop(1,'rgba(0,0,0,.25)');g.fillStyle=G;g.fillRect(0,300,W,1620)}
function swirl(u,a='#2a0f52',b='#6d35b0'){g.fillStyle=a;g.fillRect(0,300,W,1620);g.save();g.beginPath();g.rect(0,300,W,1620);g.clip();g.translate(540,1150);g.rotate(-u*1.4);g.strokeStyle=b;g.lineWidth=70;for(let k=0;k<3;k++){g.beginPath();for(let q=0;q<90;q++){const r=q*15,an=q*.17+k*2.094;q?g.lineTo(r*Math.cos(an),r*Math.sin(an)):g.moveTo(0,0)}g.stroke()}g.restore();vig(.6)}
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
 const w=h*i.width/i.height;g.save();g.globalAlpha=a*(o.a===undefined?1:o.a);g.translate(x,y);g.rotate(rot);g.scale(sx*(o.flip?-1:1),sy);g.filter=o.f||'none';g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=22;g.shadowOffsetY=10;let mo=tl&&MO[n];if(mo&&IM[n+'_f']){const v=V[CI],q=v.e[Math.max(0,Math.floor((TT-v.t)*30))]||0,f=n.slice(1),shut=!/a1|a4|b1|b2|b3|c1|c2/.test(f),k=clamp((q-.12)*1.5);if(shut&&k<.12)g.drawImage(i,-w/2,-h,w,h);else{const sc=h/i.height,m=shut?n[0]+(/a3|c4/.test(f)?'a1':'a4'):n,M2=MO[m];g.drawImage(IM[n+'_f'],-w/2,-h,w,h);const mw=M2[2]*sc*(1-.12*k),mh2=M2[3]*sc*(.32+.85*k);g.drawImage(IM[m+'_m'],-w/2+(mo[0]+mo[2]/2)*sc-mw/2,-h+(shut?mo[1]:mo[1])*sc,mw,mh2)}}else g.drawImage(i,-w/2,-h,w,h);g.restore()}
// はだしのかかと：つま先を軸に足だけ持ち上げ、足首で曲げて脚はまっすぐ保つ
function tip(x,y,h,f){const i=IM.pencil,w=h*i.width/i.height;g.save();g.filter=f||'none';g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=18;g.drawImage(i,x-w*.965,y-h*.035,w,h);g.restore()}
function heels(x,y,h,lift,tr=0,pants=0){const i=IM.heel,iw=i.width,ih=i.height,k=h/ih,w=iw*k,F=ih*.58,AN=ih*.30,ca=iw*.43,N=16;for(const b of[1,0]){const a=(lift*.42+tr*Math.sin(TT*46+b*2)*.025)*(b?.92:1);g.save();g.translate(x+w*.42+b*w*.34,y-b*h*.035);if(b)g.filter='brightness(.93)';
 // 足（つま先が軸）
 let px=-iw*.93+iw*.93,py=0;g.save();g.rotate(a);g.scale(k,k);g.drawImage(i,0,F,iw,ih-F,-iw*.93,F-ih,iw,ih-F);g.restore();
 const lx=(ca-iw*.93)*k,ly=(F-ih)*k;px=lx*Math.cos(a)-ly*Math.sin(a);py=lx*Math.sin(a)+ly*Math.cos(a);
 // 足首（少しずつ角度を戻す）
 const sh=(F-AN)/N;for(let q=0;q<N;q++){const an=a*(1-io((q+.5)/N)),sy=F-(q+1)*sh;g.save();g.translate(px,py);g.rotate(an);g.scale(k,k);g.drawImage(i,0,sy,iw,sh+7,-ca,-sh,iw,sh+7);g.restore();px+=Math.sin(an)*sh*k;py-=Math.cos(an)*sh*k}
 // 脚
 g.translate(px,py);g.scale(k,k);g.drawImage(i,0,44,iw,AN-44+7,-ca,44-AN,iw,AN-44+7);g.drawImage(i,0,44,iw,12,-ca,44-AN-ih*1.2,iw,ih*1.2+6);if(pants){const l=iw*.085-ca,r=iw*.755-ca,t=-AN-ih*1.3,q=-AN*.38;g.fillStyle='#fff';g.fillRect(l-14,t,r-l+28,q-t+14);g.fillStyle='#8a6f9e';g.fillRect(l,t,r-l,q-t);g.fillStyle='#745a88';g.fillRect(l,q-70,r-l,12);g.fillStyle='rgba(60,40,80,.18)';g.fillRect(l+(r-l)*.72,t,(r-l)*.28,q-t)}g.restore()}}
function sepia(u){g.globalCompositeOperation='multiply';g.fillStyle='#f0cf9a';g.fillRect(0,300,W,1620);g.globalCompositeOperation='color';g.globalAlpha=.45;g.fillStyle='#b98a50';g.fillRect(0,300,W,1620);g.globalAlpha=1;g.globalCompositeOperation='source-over';vig(.45,'70,35,5')}
function past(u,a='ma3',b='na3'){room('japanese_corridor_1',u,{x:.2,blur:2});pillar(118,11,{bg:0,cx:300,w:300,kids:0});spr(a,u+9,{x:690,h:1130,m:'sway'});spr(b,u+9,{x:220,h:560,y:1960,m:'breath'});sepia(u)}
function now(u,a,b){room('japanese_corridor_1',u,{x:.2,tint:'#ffcf96',blur:2});pillar(159.9,14,{bg:0,cx:860,w:300,mom:1});motes(u);spr(b,u+9,{x:810,h:700,m:'breath'});spr(a,u+9,{x:300,h:1080,m:'sway',talk:talk()})}
function motes(u,c='255,250,220'){const r=rng(21);for(let i=0;i<26;i++){const x=(r()*W+u*(50+r()*110))%W,y=1850-((r()*1450+u*(30+r()*90))%1450),q=5+r()*11;g.globalAlpha=.35+.35*Math.sin(TT*3+i);g.fillStyle=`rgb(${c})`;g.beginPath();g.arc(x+Math.sin(TT*2+i)*18,y,q,0,7);g.fill()}g.globalAlpha=1}
function tears(u,x,y,s=1){for(let i=0;i<6;i++){const q=(u*1.5+i/6)%1,sd=i%2?1:-1;g.save();g.globalAlpha=1-q;g.fillStyle='#8fd3ff';g.strokeStyle='#fff';g.lineWidth=5;g.beginPath();const X=x+sd*(120+q*70)*s,Y=y+q*420*s;g.ellipse(X,Y,17*s,27*s,sd*.2,0,7);g.stroke();g.fill();g.restore()}}
function ang(x,y,s,u){g.save();g.translate(x,y);g.scale(s*(1+.14*Math.sin(u*14)),s*(1+.14*Math.sin(u*14)));g.strokeStyle='#e01717';g.lineWidth=17;g.lineCap='round';for(let i=0;i<4;i++){g.rotate(1.5708);g.beginPath();g.moveTo(16,58);g.quadraticCurveTo(18,18,58,16);g.stroke()}g.restore()}
function zap(x,y,u,c='#ffe14d'){g.save();g.translate(x,y);g.lineCap='round';for(const w of[26,15]){g.strokeStyle=w>20?'#7a2a00':c;g.lineWidth=w;for(let i=-1;i<2;i++){const a=-1.57+i*.45,l=70+20*Math.sin(u*18+i);g.beginPath();g.moveTo(50*Math.cos(a),50*Math.sin(a));g.lineTo((50+l)*Math.cos(a),(50+l)*Math.sin(a));g.stroke()}}g.restore()}
function gloom(u,x,y,w){g.save();g.globalAlpha=.8*clamp(u*4);g.strokeStyle='#27306e';g.lineWidth=9;for(let i=0;i<9;i++){g.beginPath();g.moveTo(x-w/2+i*w/8,y);g.lineTo(x-w/2+i*w/8,y+150+(i*53%90));g.stroke()}g.restore()}
function kira(u,c='#fff7b0'){const r=rng(4);for(let i=0;i<14;i++){let x=60+r()*960,y=620+r()*1150;if(Math.abs(x-540)<440&&y>820&&y<1560)x=x<540?50+r()*50:1030-r()*50;const s=(18+r()*34)*Math.abs(Math.sin(u*4+i*1.3));g.fillStyle=c;g.beginPath();for(let k=0;k<8;k++){const a=k*.7854,q=k%2?s*.28:s;g.lineTo(x+q*Math.cos(a),y+q*Math.sin(a))}g.fill()}}
function st(s,x,y,sz,o={}){g.save();g.font=`900 ${sz}px ${o.f||'Noto'}`;g.textAlign=o.al||'center';g.textBaseline='middle';g.lineJoin='round';if(o.rot){g.translate(x,y);g.rotate(o.rot);x=y=0}if(o.o2){g.strokeStyle=o.o2;g.lineWidth=sz*.42;g.strokeText(s,x,y)}if(o.glow){g.shadowColor=o.glow;g.shadowBlur=34}g.strokeStyle=o.o||'#000';g.lineWidth=sz*(o.w||.26);g.strokeText(s,x,y);if(o.glow)g.strokeText(s,x,y);g.shadowBlur=0;g.fillStyle=o.c||'#fff';g.fillText(s,x,y);g.restore()}
function slam(s,u,y,sz,c='#fff200',oc='#d01010',rot=-.06){const k=out(pr(u,0,.16)),z=lerp(2.6,1,k)*(1+.025*Math.sin(u*22));g.save();g.globalAlpha=clamp(k*3);g.translate(540+Math.sin(u*70)*7*Math.exp(-u*5),y);g.scale(z,z);st(s,0,0,sz,{c,o:oc,o2:'#fff',f:'Dela',rot});g.restore()}
function chip(s,u){const k=bk(pr(u,0,.24));g.save();g.translate(50,700);g.rotate(-.04);g.scale(Math.max(.01,k),1);g.font='900 74px Noto';const w=g.measureText(s).width+70;g.fillStyle='#ffe14d';g.strokeStyle='#222';g.lineWidth=9;g.beginPath();g.roundRect(0,-60,w,120,18);g.fill();g.stroke();g.fillStyle='#222';g.textBaseline='middle';g.fillText(s,35,4);g.restore()}
// ---------- 柱 ----------
const mh=i=>[158,158,157.9,157.7,157.5,157.3,157.1,156.8,156.5,156.2,155.9,155.6,155.2,154.8,154.4,154,153.6,153.2,152.6,152][i];
function pencilLine(x0,x1,y,c,w,k=1,s=3){const r=rng(s*31+5);g.strokeStyle=c;g.lineCap='round';for(let p=0;p<2;p++){g.lineWidth=w*(p?.55:1);g.beginPath();for(let i=0;i<=14;i++){if(i/14>k+.001)break;const X=lerp(x0,x1,i/14),Y=y+(r()-.5)*w*.6;i?g.lineTo(X,Y):g.moveTo(X,Y)}g.stroke()}}
// cx,cy: 画面の中心に来る柱上の位置(cm) z: 1cmあたりの px
function pillar(cy,z,o={}){const cx=o.cx===undefined?540:o.cx,w=o.w||17*z,X0=cx-w/2,Y=c=>1130-(c-cy)*z;if(o.bg!==0){const G=g.createLinearGradient(0,300,0,1920);G.addColorStop(0,'#e9dbb8');G.addColorStop(1,'#cdb98d');g.fillStyle=G;g.fillRect(0,300,W,1620);const r=rng(6);for(let i=0;i<240;i++){g.fillStyle=i%2?'rgba(120,90,50,.13)':'rgba(255,255,255,.25)';g.beginPath();g.ellipse(r()*W,300+r()*1620,3+r()*7,2+r()*3,r()*3,0,7);g.fill()}}
 g.fillStyle='rgba(50,28,8,.33)';g.fillRect(X0+w,300,26+z*.4,1620);const G=g.createLinearGradient(X0,0,X0+w,0);G.addColorStop(0,'#dca566');G.addColorStop(.5,'#cf9650');G.addColorStop(1,'#a86e38');g.fillStyle=G;g.fillRect(X0,300,w,1620);g.save();g.beginPath();g.rect(X0,300,w,1620);g.clip();
 const r=rng(11);for(let i=0;i<20;i++){const x=X0+w*(i+.5)/20,a=r()*9,q=w*(.004+r()*.014);g.strokeStyle=`rgba(${i%3?'92,52,20':'255,220,160'},${.16+r()*.2})`;g.lineWidth=w*(.003+r()*.007);g.beginPath();for(let c=cy-1000/z;c<cy+1000/z;c+=30/z){const X=x+Math.sin(c/9+a)*q+Math.sin(c/3.7+a)*q*.4;g.lineTo(X,Y(c))}g.stroke()}g.restore();
 const S=z/50;const T=(s,x,c,sz,col,al='left')=>{g.font=`${sz}px Klee`;g.fillStyle=col;g.textAlign=al;g.textBaseline='alphabetic';g.fillText(s,x,c)};const ink='#2c2119',red='#d0200f';
 for(const [a,h] of [[5,108],[8,126],[11,143],[15,160],[18,172]]){if(o.kids===0)break;const y=Y(h);if(y<250||y>2000||(o.lo&&h<o.lo)||(o.hi&&h>o.hi))continue;const kk=o.kid&&a>o.kid?0:a===o.kid?(o.kk===undefined?1:o.kk):1;if(!kk)continue;pencilLine(X0+w*.03,X0+w*.62,y,ink,Math.max(4,9*S),kk,a);if(kk>.9)T(`${a}さい ${h}`,X0+w*.05,y-14*S-4,Math.max(26,78*S*(w/(17*z))),ink)}
 if(o.mom){const n=20;for(let i=0;i<n;i++){if(i>=(o.n===undefined?n:o.n))break;const h=mh(i),x=X0+w*(.05+.045*i),y=Y(h);const hot=o.hot!==undefined?clamp(1-Math.abs(o.hot-i)/1.8):0;if(hot>0){g.fillStyle=`rgba(255,240,60,${.75*hot})`;g.beginPath();g.arc(x+w*.03,y,16+34*hot,0,7);g.fill()}pencilLine(x,x+w*.07,y,red,Math.max(4,9*S)*(1+hot*.7),1,i+40)}
  if(o.dates)for(let i=0;i<3;i++){const j=i*8,k=bk(pr(o.dates,i*.2,i*.2+.22));if(k<=0.02)continue;const up=i===1,x=i?X0+w*(.05+.045*j)+(up?w*.03:0):X0+w*.06,y=Y(mh(j))+(up?-26:0)*S*2+(up?0:i?60*S:125*S);g.save();g.translate(x,y);g.scale(k,k);g.lineJoin='round';g.font=`${64*S*(w/(17*z))+8}px Klee`;g.textAlign=i<2?'left':'right';g.strokeStyle='rgba(255,238,205,.9)';g.lineWidth=12;const s=`${2006+j}.11.3`;g.strokeText(s,0,0);g.fillStyle=red;g.fillText(s,0,0);g.restore()}}
 if(o.last){const y=Y(155);pencilLine(X0+w*.06,X0+w*.94,y,'#1c4fb0',Math.max(6,13*S),o.last,71);if(o.last>.95)T('母ちゃん 155!?',X0+w*.04,y+100*S*(w/(17*z)),58*S*(w/(17*z)),'#1c4fb0','left')}
 return {X0,w,Y}}
// ---------- カットごとの画 ----------
let CI=0;const talk=()=>{const v=V[CI];return TT>v.t&&TT<v.t+v.d-.05};
const C=[
// 0
[(u)=>{pillar(152.6,lerp(56,59,u),{cx:560,w:1010,mom:1,lo:150,hi:165,hot:pr(u,0,.9)*19});u<.3?spr('sa3',9,{x:260,h:760,rot:.05*Math.sin(u*9)}):spr('sb1',u-.3,{x:260,h:760,m:'hop'})},
 (u)=>{pillar(158.5,lerp(44,57,out(u/1.4)),{cx:540,w:1010,mom:1,hot:null,lo:150,hi:165});g.save();g.strokeStyle='#ff1a1a';g.lineWidth=20;g.lineCap='round';g.beginPath();const k=out(pr(u,.1,.5));g.ellipse(540,1290,440,250,.32,-1.9,-1.9+6.4*k);g.stroke();g.restore();if(u>.55)slam('何これ！？',u-.55,1660,190)}],
// 1
[(u)=>{pillar(156,57,{w:1010,mom:1,hot:pr(u,0,1.3)*19})},
 (u)=>{pillar(155,60,{w:1010,mom:1});const k=out(pr(u,0,.35));g.save();g.strokeStyle='#fff';g.lineCap='round';g.lineJoin='round';for(const [c,w] of[['#fff',64],['#e01717',38]]){g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(130,1080);const X=lerp(130,800,k),Y=lerp(1080,1600,k);g.lineTo(X,Y);if(k>.8){g.moveTo(X-150,Y+10);g.lineTo(X,Y);g.lineTo(X-30,Y-140)}g.stroke()}g.restore()}],
// 2
[(u)=>{swirl(u);spr('sb2',u,{h:1290,m:'trem',in:'zoom',talk:talk()});gloom(u,540,640,760);for(let i=0;i<4;i++)st('ゴ',[95,150,985,930][i]+Math.sin(TT*40+i)*5,[900,1120,900,1120][i],150,{c:'#b26bff',o:'#1a0635',f:'Dela',rot:i<2?-.1:.1})}],
// 3
[(u)=>{room('retro_living_1',u,{x:.55,tint:'#ffe2b0',blur:2});spr('ma3',u,{y:2090,h:1270,in:'up',m:'sway'});chip('33年前',u)},
 (u)=>{burst('red',u);spr('ma2',u,{x:640,h:1230,in:'zoom',m:'shake'});spr('pencil',u,{x:200,y:2010,h:420,in:'L',rot:Math.sin(u*10)*.1});ang(930,760,1.5,u)}],
// 4
[(u)=>{burst('red',u);speed(u);spr('ma2',u,{h:1480,y:2060,in:'zoom',m:'shake',talk:talk()});ang(900,760,1.7,u)},
 (u)=>{room('japanese_corridor_1',u,{x:.2,blur:3});pillar(118,11,{bg:0,cx:300,w:330,kids:0});spr('ma2',u,{x:690,h:1130,in:'R',m:'shake',talk:talk()});spr('nb3',u,{x:220,h:580,y:2020,m:'trem'});ang(1000,800,1.1,u)}],
// 5
[(u)=>{room('japanese_corridor_1',u,{x:.2,blur:3});pillar(108,12,{bg:0,cx:540,w:420,kid:5,kk:0});chip('5歳',u);spr('na3',u,{h:1050,in:'up',m:'breath'})},
 (u)=>{room('japanese_corridor_1',.3,{x:.2,blur:3});pillar(108,12,{bg:0,cx:300,w:420,kid:5,kk:0});spr('nc4',u,{x:350,h:820,m:'stretch trem'});const k=bk(pr(u,.3,.55));if(k>0){g.save();g.translate(815,870);g.scale(k*.92,k*.92);g.beginPath();g.arc(0,0,250,0,7);g.fillStyle='#fff6d6';g.fill();g.lineWidth=18;g.strokeStyle='#ff8a1a';g.stroke();g.clip();heels(-20,190,300,io(pr(u,.6,.8)),u>.8?1:0);g.restore();if(u>.65)st('ぐいっ',850,1190,120,{c:'#ffe14d',o:'#a03000',f:'Dela',rot:-.08})}}],
// 6
[(u)=>{burst('yel',u);spr('mb1',u,{h:1330,y:1990,in:'zoom',m:'hop',talk:talk()});zap(220,760,u)},
 (u)=>{burst('red',u);speed(u);spr('ma2',u,{x:470,h:1130,y:2000,m:'shake'});spr('card',u,{x:850,y:1945,h:560,in:'up',rot:Math.sin(u*16)*.05});spr('na4',u,{x:190,y:2000,h:500,in:'L',m:'sob'});slam('失格！',u,540,300)}],
// 7
[(u)=>{room('house_hallway_1',u,{x:.6,blur:2,tint:'#cfd6ff'});chip('13歳 反抗期',u);spr('mb4',u,{x:300,h:880,y:1960,in:'L',m:'sway'});spr('sb4',u,{x:810,h:790,y:1960,in:'R'})}],
// 8
[(u)=>{burst('green',u);const k=out(pr(u,.15,.55));spr('mb3',u,{x:790,h:740,y:1960,m:'trem'});spr('sa1',u,{x:290,h:lerp(700,1010,k),y:1960,m:'breath'});if(k>.9)slam('抜いた！',u-.5,745,180,'#fff200','#0c7a3e')},
 (u)=>{room('local_station_1',u,{x:.4,pan:.03});spr('ma4',u,{x:230,h:800,m:'sway'});spr('sa1',u,{x:760,h:1120-90*pr(u,0,1.5),y:1960,m:'walk',in:'R'})}],
// 9
[(u)=>{room('jp_entrance_hall_1',.8+u,{x:.5,blur:2});chip('22歳',u);spr('ma1',u,{h:1180,m:'hop',talk:talk()})},
 (u)=>{burst('pink',u);kira(u);spr('mc1',u,{x:790,h:760,y:1960,m:'laugh',in:'zoom',talk:talk()});spr('sa3',u,{x:270,h:980,y:1980,in:'L'})}],
// 10
[(u)=>{room('jp_entrance_hall_1',u,{x:.5,blur:2});chip('30歳',u);spr('sc4',u,{x:270,h:980,in:'L',m:'sway',talk:talk()});spr('ma1',u,{x:900,h:740,m:'laugh'})},
 (u)=>{burst('green',u);spr('sa1',u,{h:1380,y:2030,in:'pop',m:'laugh',talk:talk()})}],
// 11
[(u)=>{room('jp_entrance_hall_1',u,{x:.5,blur:2});spr('ha2',u,{h:1250,y:1990,in:'up',m:'breath',talk:talk()});chip('35歳',u)},
 (u)=>{burst('pink',u);kira(u);spr('ha1',u,{h:1430,y:2020,in:'zoom',m:'laugh',talk:talk()})}],
// 12
[(u)=>{const n=Math.min(2,Math.floor(u/.42)),q=u-n*.42;burst(['yel','green','pink'][n],TT);spr(['ma1','ha1','hc4'][n],q,{h:1330,y:1990,in:'pop',et:.14,m:'laugh'});kira(u,'#fff')},
 (u)=>{soft(u);spr('sa1',u,{x:270,h:980,in:'L',m:'laugh'});spr('ha1',u,{x:800,h:780,in:'R',m:'laugh'})}],
// 13
[(u)=>{room('japanese_corridor_1',u,{x:.75,blur:3,tint:'#d9d0ff'});pillar(162.2,26,{bg:0,cx:880,w:330,mom:1});chip('38歳',u);spr('sb1',u,{x:290,h:1060,in:'L',m:'hop',talk:talk()})},
 (u)=>{pillar(lerp(158,155,io(u)),lerp(50,56,io(u)),{w:1010,mom:1,hi:165});vig(.3)}],
// 14
[(u)=>{pillar(155,60,{w:1010,mom:1,dates:u+.01});vig(.25)},
 (u)=>{soft(u,'#26315f','#6b7bb5');spr('sb1',u,{h:1130,y:1960,in:'pop',m:'breath',talk:talk()});if(u>.2)slam('11月3日',u-.2,650,190,'#fff','#c2187a',0)}],
// 15
[(u)=>{room('japanese_corridor_1',u,{x:.5,blur:3});spr('sb4',u,{h:1300,y:1960,m:'breath',talk:talk()})},
 (u)=>{room('japanese_corridor_1',.7+u,{x:.5,blur:3});pillar(154.7,24,{bg:0,cx:700,w:260,mom:1});spr('sc2',u,{x:270,h:980,talk:talk()});spr('ga3',u,{x:830,h:740,in:'R',m:'breath'})}],
// 16
[(u)=>{room('retro_living_1',u,{x:.5,blur:3,tint:'#ffe9c8'});motes(u);spr('ga3',u,{h:1220,m:'sway',talk:talk()})},
 (u)=>{room('retro_living_1',1+u,{x:.5,blur:3,tint:'#ffe9c8'});pillar(138.5,24,{bg:0,cx:800,w:300,mom:1,lo:150,hi:165,hot:19*pr(u,0,.9)});spr('ga1',u,{x:320,h:1130,m:'sway',talk:talk()})}],
// 17
[(u)=>{room('japanese_corridor_1',u,{x:.2,tint:'#ffcf96'});motes(u);spr('ga4',u,{h:1080,m:'sway breath',talk:talk(),in:'zoom'});vig(.35,'60,20,0')},
 (u)=>{const f=Math.min(19.99,u/1.75*20),j=Math.floor(f),q=f-j,z=57,cy=152.6;pillar(cy,z,{cx:560,w:1010,mom:1,n:j+1,lo:150,hi:165});const x=55+1010*(.05+.045*j),y=1130-(mh(j)-cy)*z;spr(j<8?'ma3':j<14?'ha3':'ga3',9,{x:290,h:lerp(800,700,j/19),y:1975-Math.abs(Math.sin(f*1.57))*26});tip(x+lerp(0,70,q),y+4,400,'hue-rotate(262deg) saturate(1.8)');st(`${2006+j}年`,850,600,92,{c:'#ffe14d',o:'#5a2a08'});st(`${mh(j).toFixed(1)}cm`,850,722,92,{c:'#fff',o:'#c2187a'})}],
// 18
[(u)=>{soft(u,'#ffe2c8','#ffb0a0');spr('ma1',u,{x:540,h:1130,m:'breath'});if(u>.1)slam('158cm',u-.1,660,180,'#fff','#c2187a',0)},
 (u)=>{soft(u+1.4,'#ffe2c8','#ffb0a0');const k=io(pr(u,.05,.95)),h=lerp(1130,900,k);const by=1935-h+14;g.save();g.fillStyle='#c98a4b';g.fillRect(985,760,34,1160);g.strokeStyle='#7a4a1c';g.lineWidth=5;for(let i=0;i<24;i++){g.beginPath();g.moveTo(985,790+i*48);g.lineTo(i%5?1000:1012,790+i*48);g.stroke()}g.fillStyle='#8a5526';g.fillRect(560,by-26,440,26);g.fillRect(960,by-60,80,80);g.setLineDash([26,18]);g.strokeStyle='#fff';g.lineWidth=9;g.beginPath();g.moveTo(60,800);g.lineTo(1020,800);g.stroke();g.restore();spr('ma1',9,{h});spr('ha1',9,{h,a:pr(u,.2,.4)});spr('ga1',9,{h,a:pr(u,.55,.8)});st(`${lerp(158,152,k).toFixed(0)}cm`,540,660,180,{c:'#fff',o:'#c2187a',f:'Dela',o2:'#fff'})}],
// 19
[(u)=>{const T=1.15;if(u<T)past(u);else{now(u-T,'sa4','ga3');if(u<T+.12){g.fillStyle=`rgba(255,255,255,${.8*(1-(u-T)/.12)})`;g.fillRect(0,300,W,1620)}}}],
// 20
[(u)=>{soft(u,'#ffe6c0','#ffc890');const q=io(pr(u,.1,.9));g.globalAlpha=.35;spr('ma1',9,{x:540,h:1200,a:.35});g.globalAlpha=1;spr('ga1',9,{x:540,h:lerp(1200,900,q),m:'sway'})},
 (u)=>{if(u<.75){pillar(lerp(158,155.6,io(u/.75)),lerp(66,76,u),{cx:575,w:1090,mom:1,lo:150,hi:165});vig(.4,'60,25,0');return}u-=.75;soft(u,'#33407a','#8c9ad0');const s=1+.04*u;spr('sa4',u,{h:1300*s,y:2000,in:'pop',m:'sob',talk:talk()});tears(u,520,1330,1.1)}],
// 21
[(u)=>{room('japanese_corridor_1',u,{x:.5,blur:3,tint:'#ffd9a8'});motes(u);spr('sa4',u,{h:1300,y:1960,m:'sob',talk:talk()});tears(u,520,1300,1)},
 (u)=>{now(u,'sa4','gb1');},
 (u)=>{const T=.5;if(u<T)past(u,'ma2','nb3');else{room('japanese_corridor_1',1.6+u,{x:.5,blur:3,tint:'#ffd9a8'});motes(u+2);spr('sa4',u-T,{h:1230,y:1960,in:'pop',et:.16,m:'sob',talk:talk()});tears(u,520,1330,1)}}],
// 22
[(u)=>{burst('pink',u);spr('gb1',u,{h:1330,y:1980,in:'pop',m:'hop',talk:talk()});zap(870,760,u)}],
// 23
[(u)=>{room('japanese_corridor_1',u,{x:.2,tint:'#ffd9a8'});pillar(155.2,14,{bg:0,cx:790,w:380,mom:1});spr('gc3',9,{x:640,h:960,a:0});spr('ga3',u,{x:800,h:760,m:'breath'});spr('sa3',u,{x:270,h:980,in:'L',m:'breath'})},
 (u)=>{pillar(155.5,56,{w:1010,mom:1,last:clamp((u-.1)/.45)});const k=clamp((u-.1)/.45),y=1130+.5*56;if(k<1||u<.8)tip(35+1010*(.06+.88*k),y+Math.sin(u*60)*3,520,'hue-rotate(118deg) saturate(1.5)')}],
// 24
[(u)=>{burst('yel',u);spr('sc2',u,{h:1200,y:1980,in:'pop',m:'sway',talk:talk()})},
 (u)=>{pillar(155,56,{w:1010,mom:1,last:1,lo:150});const Y=c=>1130-(c-155)*56,k=out(pr(u,.1,.45));g.save();g.strokeStyle='#fff';g.lineWidth=34;g.lineCap='round';for(const [c,w] of[['#fff',36],['#ff7a00',20]]){g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(950,Y(152));g.lineTo(950,lerp(Y(152),Y(155)+20,k));if(k>.9){g.moveTo(905,Y(155)+80);g.lineTo(950,Y(155)+20);g.lineTo(995,Y(155)+80)}g.stroke()}g.restore();if(u>.35)slam('+3cm!?',u-.35,1500,210,'#fff200','#d06a00')}],
// 25
[(u)=>{room('japanese_corridor_1',u,{x:.5,blur:3});spr('sb4',u,{h:1330,y:1980,m:'breath',talk:talk()})},
 (u)=>{burst('yel',u);g.fillStyle='#c98a4b';g.fillRect(0,1690,W,230);g.fillStyle='#e6b377';g.fillRect(0,1690,W,14);const l=bk(pr(u,.12,.4));heels(420,1720,780,l,u>.4?1:0,1);if(l>.6){g.strokeStyle='#e01717';g.lineWidth=20;g.lineCap='round';const q=1+.1*Math.sin(u*14);g.beginPath();g.moveTo(150,1670);g.lineTo(150,1670-190*q);g.moveTo(100,1540-10*q);g.lineTo(150,1670-190*q);g.lineTo(200,1540-10*q);g.stroke()}for(const x of[180,890])st('プル',x+Math.sin(u*44)*14,x<500?1330:1450,130,{c:'#fff',o:'#d06a00',f:'Dela',rot:x<500?-.1:.1})}],
// 26
[(u)=>{soft(u,'#ffeccb','#ffc7a0');const b=u<.42;spr(b?'gb3':'gc4',b?u:u-.42,{h:1430,y:2030,m:b?'trem':'hop',talk:talk()});if(!b)kira(u)}],
// 27
[(u)=>{burst('gold',u);kira(u,'#fff');const x=540;spr('ga1',u,{x:800,h:760,m:'laugh'});spr('sa1',u,{x:270,h:980,m:'laugh',talk:talk()});spr('card',u,{x:530,y:1960,h:360,in:'up',rot:Math.sin(u*14)*.06});tears(u*.6,255,1330,1.05);slam('失格！',u,600,310)}],
// 28
[(u)=>{burst('pink',u);kira(u);spr('ga1',u,{h:1130,y:1950,in:'up',et:.16,m:'laugh',talk:talk()})},
 (u)=>{burst('pink',u+.9);kira(u);spr('gc1',u,{h:1130,y:1950,m:'laugh',talk:talk()});const k=bk(pr(u,0,.25));g.save();g.translate(540,650);g.scale(k*(1+.03*Math.sin(u*14)),k*(1+.03*Math.sin(u*14)));g.fillStyle='#8f1218';g.beginPath();g.roundRect(-430,-62,860,150,34);g.fill();g.fillStyle='#e0262f';g.beginPath();g.roundRect(-430,-76,860,150,34);g.fill();st('チャンネル登録',0,0,88,{w:.01,o:'#e0262f'});g.restore()}]];
const CUTS=[];V.forEach((v,i)=>{const T=[v.s,...v.b.map(b=>v.t+b)],E=i+1<V.length?V[i+1].s:END;if(T.length!==C[i].length)console.error('cut mismatch',i,T.length,C[i].length);T.forEach((a,j)=>CUTS.push({i,j,a,b:j+1<T.length?T[j+1]:E}))});
const HARD=new Set(['4.0','6.0','6.1','11.1','20.1','27.0']);
const SLIDE=new Map([['3.0',1],['5.0',-1],['7.0',1],['8.1',1],['9.0',-1],['10.0',1],['13.0',-1],['15.0',1],['16.0',1],['18.0',1],['23.0',-1],['25.0',1]]);
function draw(t){t=clamp(t,0,END-.001);TT=t;const c=CUTS.find(c=>t<c.b)||CUTS[CUTS.length-1],u=t-c.a,v=V[c.i];CI=c.i;g.setTransform(1,0,0,1,0,0);g.fillStyle='#000';g.fillRect(0,0,W,H);
 g.save();const id=c.i+'.'+c.j;let s=1+.05*(1-out(pr(u,0,.22)))+.016*Math.min(u,2.5),dx=0,dy=0;if(HARD.has(id)){const e=Math.exp(-u*7);dx=Math.sin(u*70)*26*e;dy=Math.cos(u*61)*18*e;s+=.05*e}g.translate(540+dx,1110+dy);g.scale(s,s);g.translate(-540,-1110);const sw=SLIDE.has(id)?out(pr(u,0,.24)):1;if(sw<1){const q=CUTS[CUTS.indexOf(c)-1],d=SLIDE.get(id);g.save();g.translate(-d*W*sw,0);C[q.i][q.j](q.b-q.a);g.restore();g.translate(d*W*(1-sw),0);g.beginPath();g.rect(0,300,W,1620);g.clip()}C[c.i][c.j](u);g.restore();
 if(HARD.has(id)&&u<.09){g.fillStyle=`rgba(255,255,255,${.8*(1-u/.09)})`;g.fillRect(0,300,W,1620)}
 // 帯
 const G=g.createLinearGradient(0,0,0,300);G.addColorStop(0,'#1a0d08');G.addColorStop(1,'#3a1c0e');g.fillStyle=G;g.fillRect(0,0,W,300);g.fillStyle='#ffb648';g.fillRect(0,294,W,6);
 st('感動の迷言集',540,120,142,{c:'#fff',o:'#e8761a',w:.2,glow:'#ff9a3a'});st('〜 謎の20本線 〜',540,236,84,{c:'#ffd98a',o:'#8a3a08',w:.22});
 // 字幕
 const ls=v.cap.split('/')[c.j].split('\n'),mx=Math.max(...ls.map(l=>l.length)),sz=Math.min(122,Math.floor(1010/mx)),k=bk(pr(u,0,.15),2.6),z=lerp(.78,1,k);if(id!=='6.1'&&id!=='27.0'){g.save();g.translate(540,ls.length>1?480:430);g.scale(z,z);ls.forEach((l,q)=>st(l,0,(q-(ls.length-1)/2)*sz*1.2,sz,{c:'#fff',o:v.c,w:.24,o2:'#fff'}));g.restore()}}
