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
 const w=h*i.width/i.height;g.save();g.globalAlpha=a*(o.a===undefined?1:o.a);g.translate(x,y);g.rotate(rot);g.scale(sx*(o.flip?-1:1),sy);g.filter=o.f||'none';g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=22;g.shadowOffsetY=10;let mo=tl&&MO[n];if(mo&&IM[n+'_f']){const v=V[CI],q=v.e[Math.max(0,Math.floor((TT-v.t)*30))]||0,k=clamp((q-.12)*1.5),sc=h/i.height;if(k<.06&&mo[4]!==.7)g.drawImage(i,-w/2,-h,w,h);else{const op={b1:1,b2:1,b4:1,t3:1}[n],m=op?(n[0]==='b'?'b5':'h1'):n,M2=MO[m];g.drawImage(IM[n+'_f'],-w/2,-h,w,h);const mw=M2[2]*sc*(1-.12*k)*(op?.86:1),mh2=M2[3]*sc*(.32+.85*k);g.drawImage(IM[m+'_m'],-w/2+(mo[0]+mo[2]/2)*sc-mw/2,-h+mo[1]*sc,mw,mh2)}}else g.drawImage(i,-w/2,-h,w,h);g.restore()}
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
const NT='#7f8cc9';// 夜の色
function shade(a,c='6,8,40'){g.fillStyle=`rgba(${c},${a})`;g.fillRect(0,300,W,1620)}
// 着信履歴の画面
function log(u,o={}){room('single_room3',.3+u*.2,{x:.35,blur:7,tint:NT});g.save();g.translate(540,1920);g.rotate(o.rot||0);g.scale(o.s||1,o.s||1);RR(-440,-1330,880,1500,70,'#16181f','#fff',10);RR(-405,-1290,810,1500,46,'#f6f7fb');RR(-405,-1290,810,120,[46,46,0,0],'#3b4a7a');tx('着信履歴',0,-1228,66,'#fff','Noto','center');g.beginPath();g.rect(-405,-1170,810,1400);g.clip();
 const sc=(o.v||0)*u;for(let i=0;i<60;i++){const y=-1085+i*168-sc;if(y<-1300||y>200)continue;const d=17-i,mo=d>0?12:d>-30?11:10,dd=((d+90-1)%30)+1;RR(-385,y-74,770,148,20,i%2?'#fff':'#eef1fa');tx('ばあちゃん',-350,y-26,58,'#d01818');tx(`${mo}/${dd}`,-350,y+38,42,'#667');tx('21:00',360,y-20,74,'#111','Noto','right');tx('通話 3秒',360,y+42,38,'#667','Noto','right')}g.restore()}
// 大学ノート
const NB=[['12/3','声、元気。'],['12/9','声、鼻声。','みかん送る。'],['12/12','声、うれしそう。','赤飯たく。']];
function note(u,E,o={}){const z=(o.z||1)*(1+.02*u);g.save();g.translate(540,1230);g.rotate(-.03+(o.r||0));g.scale(z,z);g.shadowColor='rgba(0,0,0,.45)';g.shadowBlur=40;RR(-480,-560,960,1300,18,'#fffdf2');g.shadowBlur=0;g.fillStyle='#d9cfae';g.fillRect(-480,-560,40,1300);for(let i=0;i<12;i++){g.fillStyle='#7a6b4a';g.beginPath();g.arc(-458,-500+i*105,11,0,7);g.fill()}g.strokeStyle='#b9cde6';g.lineWidth=4;for(let i=0;i<9;i++){g.beginPath();g.moveTo(-430,-400+i*136);g.lineTo(470,-400+i*136);g.stroke()}
 let r=0;for(const e of E){const [d,a,b,t0=-9,hot]=e;const k=pr(u,t0,t0+(o.w||.7));if(k<=0&&t0>=0){r+=b?2:1;continue}const L=[a,b].filter(Boolean),n=Math.ceil(k*(a.length+(b||'').length));if(hot){g.fillStyle='rgba(255,226,80,.6)';g.fillRect(-250,-505+r*136,(o.hw||700)*k,L.length*136-12)}g.textBaseline='alphabetic';g.textAlign='left';g.fillStyle='#a03a2a';g.font='62px Klee';g.fillText(d,-425,-425+r*136);g.fillStyle='#231c18';g.font=`${o.fs||86}px Klee`;let q=n;L.forEach((l,i)=>{g.fillText(l.slice(0,Math.max(0,q)),-240,-425+(r+i)*136);q-=l.length});r+=L.length}g.restore()}
// 柱時計
function clock(h,m,x,y,R){g.save();g.translate(x,y);g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=30;g.fillStyle='#8a5526';g.beginPath();g.arc(0,0,R,0,7);g.fill();g.shadowBlur=0;g.fillStyle='#fffaf0';g.beginPath();g.arc(0,0,R*.86,0,7);g.fill();for(let i=1;i<=12;i++){const a=i*.5236-1.5708;tx(String(i),R*.68*Math.cos(a),R*.68*Math.sin(a),R*.19,'#333','Noto','center')}g.lineCap='round';const hd=(a,l,w,c)=>{g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(0,0);g.lineTo(l*Math.sin(a),-l*Math.cos(a));g.stroke()};hd((h+m/60)*.5236,R*.42,R*.075,'#222');hd(m*.10472,R*.62,R*.05,'#222');hd(TT*.10472*4,R*.66,R*.018,'#d01818');g.fillStyle='#222';g.beginPath();g.arc(0,0,R*.06,0,7);g.fill();g.restore()}
// 電話の二分割
function split(L,R,k=1){const d=(1-out(k))*700;if(d>1){const q=CUTS[CUTS.findIndex(c=>TT<c.b)-1];if(q){const ci=CI;CI=q.i;C[q.i][q.j](q.b-q.a);CI=ci}}const P=(p)=>{g.beginPath();p.forEach((q,i)=>i?g.lineTo(...q):g.moveTo(...q));g.closePath()};g.save();g.translate(-d,0);P([[0,300],[620,300],[460,1920],[0,1920]]);g.clip();L();g.restore();g.save();g.translate(d,0);P([[620,300],[W,300],[W,1920],[460,1920]]);g.clip();R();g.restore();if(d>1)return;g.strokeStyle='#fff';g.lineWidth=20;g.beginPath();g.moveTo(622,290);g.lineTo(458,1930);g.stroke()}
const mine=(u,x=.35)=>room('single_room3',u,{x,blur:3,tint:'#a9b4e6'}),hers=(u,x=.55,o={})=>room('retro_living_1',u,{x,blur:3,tint:'#ffdca8',...o});
function phone(x,y,h,o={}){const i=IM.phone,w=h*i.width/i.height;g.save();g.translate(x,y);g.rotate(o.rot||0);g.shadowColor='rgba(0,0,0,.4)';g.shadowBlur=30;g.drawImage(i,-w/2,-h/2,w,h);g.shadowBlur=0;if(o.t)o.t.forEach((s,q)=>{g.save();g.translate(w*(.665-.5)+w*.006,h*(.165-.5)+(q-(o.t.length-1)/2)*h*.105);g.rotate(.025);tx(s,0,0,h*(o.fs||.085),'#17351a','Noto','center');g.restore()});g.restore();return w}
function sticker(s,x,y,sz,c,o,rot,u){const k=bk(pr(u,0,.2),2.6);if(k<=0.01)return;{g.save();g.font=`900 ${sz}px Dela`;const hw=g.measureText(s).width/2+sz*.42;g.restore();x=clamp(x,hw,W-hw)}g.save();g.translate(x+Math.sin(TT*38)*3,y);g.scale(k,k);st(s,0,0,sz,{c,o,o2:'#fff',f:'Dela',rot});g.restore()}
function snow(u,n=60){const r=rng(5);g.fillStyle='#fff';for(let i=0;i<n;i++){const x=(r()*W+Math.sin(TT+i)*30+W)%W,y=300+(r()*1620+u*(120+r()*160))%1620;g.globalAlpha=.35+r()*.5;g.beginPath();g.arc(x,y,4+r()*8,0,7);g.fill()}g.globalAlpha=1}
// こたつから顔だけ出したばあちゃん
// 畳の床。奥の壁との境に影を落とす
function tatami(y){const G=g.createLinearGradient(0,y,0,1920);G.addColorStop(0,'#b9a45c');G.addColorStop(1,'#dcc983');g.fillStyle=G;g.fillRect(0,y,W,1920-y);g.save();g.beginPath();g.rect(0,y,W,1920-y);g.clip();g.strokeStyle='rgba(90,70,20,.13)';g.lineWidth=3;for(let i=0;i<46;i++){const q=y+Math.pow(i/45,1.5)*(1920-y);g.beginPath();g.moveTo(0,q);g.lineTo(W,q);g.stroke()}g.strokeStyle='#4d6b3c';g.lineWidth=26;for(const x of[-260,430,1240]){g.beginPath();g.moveTo(540+(x-540)*.72,y);g.lineTo(540+(x-540)*1.5,1920);g.stroke()}g.restore();const S=g.createLinearGradient(0,y,0,y+90);S.addColorStop(0,'rgba(40,20,0,.45)');S.addColorStop(1,'rgba(40,20,0,0)');g.fillStyle=S;g.fillRect(0,y,W,90);g.fillStyle='#6b4120';g.fillRect(0,y-26,W,26)}
function pillow(x,y){g.save();g.translate(x,y);g.rotate(-.06);g.shadowColor='rgba(0,0,0,.4)';g.shadowBlur=30;g.shadowOffsetY=16;RR(-300,-95,600,230,95,'#f4f1ff');g.shadowColor='transparent';RR(-300,-95,600,230,95,null,'#9aa3d8',8);RR(-150,-95,300,230,10,'#c5cdf3');g.restore()}
function kota(u,n,o={}){g.save();g.translate(0,-260);hers(u,.62,{blur:2});g.restore();tatami(1290);shade(.1);pillow(330,1690);const h=900,i=IM[n],w=h*i.width/i.height,sc=h/i.height;g.save();g.translate(o.x||475,1500+Math.sin(u*3)*4+(o.dy||0));g.rotate(-1.18+Math.sin(u*2.2)*.012);g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=22;const mo=MO[n],v=V[CI],q=talk()?clamp(((v.e[Math.max(0,Math.floor((TT-v.t)*30))]||0)-.12)*1.5):0;g.drawImage(IM[n+'_f'],-w/2,-h*.52,w,h);g.shadowBlur=0;const M=MO[n==='b4'?(talk()?'b5':'b4'):n],mk=n==='b4'?(talk()?'b5':'b4'):n;const mh=M[3]*sc*(talk()?.55+.6*q:1),mw=M[2]*sc*(n==='b4'&&talk()?.85:1);g.drawImage(IM[mk+'_m'],-w/2+(mo[0]+mo[2]/2)*sc-mw/2,-h*.52+mo[1]*sc,mw,mh);g.restore();
 const K=IM.kotatsu,kw=1130,kh=kw*K.height/K.width;g.save();g.shadowColor='rgba(0,0,0,.4)';g.shadowBlur=26;g.drawImage(K,650,1270,kw,kh);g.restore()}
// ノートの横に、その日の俺を思い出す丸枠
function memo(n,u,s){const k=bk(pr(u,0,.28));if(k<=.01)return;g.save();g.translate(250,1650);g.scale(k,k);g.beginPath();g.arc(0,0,210,0,7);g.fillStyle='#e8d3a6';g.fill();g.lineWidth=16;g.strokeStyle='#fff';g.stroke();g.clip();const i=IM[n],h=520;g.filter='sepia(.55)';g.drawImage(i,-h*i.width/i.height/2,-190+Math.sin(TT*5)*6,h*i.width/i.height,h);g.filter='none';g.restore();sticker(s,250,1850,84,'#fff','#5a2a08',-.05,u-.12)}
const inbox=(u)=>{g.save();const r=rng(8);for(let i=0;i<9;i++){const k=bounce(pr(u,.12+i*.05,.55+i*.05)),x=210+(i%5)*165+(i>4?80:0),y=lerp(200,i>4?1270:1400,k);g.save();g.translate(x,y);g.rotate(r()*3);const m=IM.mikan;g.drawImage(m,-150,-110,300,300*m.height/m.width);g.restore()}g.restore();const b=IM.box,w=900,h=w*b.height/b.width;g.drawImage(b,90,1390,w,h);g.save();g.translate(385,1770);g.rotate(.035);tx('みかん 10kg',0,0,88,'#7a3b0a','Noto','center');g.restore()};
let CI=0;const talk=()=>{const v=V[CI];return TT>v.t&&TT<v.t+v.d-.05};const say=()=>talk();
const C=[
// 0 毎晩9時に / 間違い電話がくる
[(u)=>{log(u,{v:900,rot:-.02});spr('h1',u+9,{x:810,h:800,y:1990,m:'trem'});g.save();g.strokeStyle='#ff1a1a';g.lineWidth=16;g.beginPath();g.ellipse(790,905+60*0,190,70,-.03,-1.6,-1.6+6.6*out(pr(u,.35,.8)));if(u>.35)g.stroke();g.restore()},
 (u)=>{split(()=>{mine(u);spr('h3',u,{x:285,h:820,in:'L',free:1})},()=>{hers(u);spr('b1',u,{x:800,h:760,in:'R',free:1});phone(960,1800,250)},pr(u,0,.22));sticker('プルルル',540,740,140,'#fff200','#1c3fa8',-.08,u-.1)}],
// 1
[(u)=>{mine(u);shade(.1);spr('t1',u,{h:1230,in:'up',talk:say()})}],
// 2
[(u)=>{hers(u);chip('ばあちゃん 78歳',u);spr('b1',u,{h:1110,x:480,in:'zoom',talk:say(),m:'sway'});phone(880,1760,370,{rot:.05})},
 (u)=>{hers(1+u);spr('b2',u,{h:1200,x:500,m:'hop',talk:say()});phone(880,1760+18*Math.sin(u*40)*Math.exp(-Math.max(0,u-.72)*6)*(u>.72?1:0),370,{rot:.05});if(u>.72)sticker('ガチャッ',610,840,200,'#fff200','#d01010',-.1,u-.72)}],
// 3
[(u)=>{burst('blue',u);log(u,{v:4200,s:.9});slam('3年間',u-.15,1560,260)}],
// 4
[(u)=>{burst('green',u);spr('t1',u,{x:560,h:1230,in:'L',m:'hop'})},
 (u)=>{burst('red',u);speed(u);spr('t2',u,{h:1330,y:1990,in:'zoom',m:'shake',talk:say()})}],
// 5
[(u)=>{hers(u,.5);spr('b6',u,{h:1240,in:'pop',m:'trem',talk:say()});sticker('ギクッ',190,860,150,'#fff','#5a2aa0',-.15,u)}],
// 6
[(u)=>{burst('yel',u);for(let i=0;i<3;i++){const k=bounce(pr(u,i*.16,.42+i*.16)),q=IM.sushi,w=560;g.drawImage(q,[40,480,260][i],lerp(-300,[1290,1330,1010][i],k),w,w*q.height/q.width)}spr('h3',u,{x:300,h:640,y:1935,in:'L',a:0});sticker('×365日',560,820,190,'#fff','#d01010',-.06,u-.45)}],
// 7
[(u)=>{mine(u);shade(.25,'30,50,120');spr('h2',u,{h:1200,m:'trem',in:'up'});gloom(u,540,690,640);sticker('ゲホッ',200,900,150,'#d8f0ff','#1b2a6b',-.12,u-.2);sticker('ゴホッ',880,1060,150,'#d8f0ff','#1b2a6b',.1,u-.45)},
 (u)=>{burst('yel',u);inbox(u);sticker('ドサッ',800,760,170,'#fff200','#d06a00',.08,u-.35)}],
// 8
[(u)=>{hers(u,.7);spr('b2',u,{h:1200,in:'R',m:'sway',talk:say()});ang(880,860,1.2,u)}],
// 9
[(u)=>{burst('green',u);kira(u);spr('t1',u,{h:1200,m:'laugh',in:'pop'});slam('祝 昇進',u-.1,1670,210,'#fff200','#d01010',-.05)},
 (u)=>{burst('pink',u);const q=IM.sekihan,k=bk(pr(u,0,.3)),h=1050*(1+.05*u);g.save();g.translate(540,1890);g.scale(1,k);g.drawImage(q,-h*q.width/q.height/2,-h,h*q.width/q.height,h);g.restore();sticker('ドーン',250,800,190,'#fff','#c2187a',-.12,u-.12)}],
// 10
[(u)=>{hers(u,.3);spr('b4',u,{h:1230,in:'L',m:'sway',talk:say()});sticker('テヘ',850,860,150,'#fff','#c2187a',.12,u-.3)}],
// 11
[(u)=>{mine(u,.5);spr('h3',u,{h:1230,m:'breath',talk:say(),in:'zoom'})},
 (u)=>{swirl(u);spr('h2',u,{h:1290,m:'grow',gd:1.6,talk:say()});for(let i=0;i<2;i++)sticker('？',[130,960][i],[1000,900][i],230,'#b26bff','#1a0635',i?.15:-.15,u-i*.15)}],
// 12
[(u)=>{const k=pr(u,0,.9);shade(1,'8,10,34');room('single_room3',u,{x:.5,blur:6,tint:'#4a558f'});clock(20,55+5*k,540,1220,430);vig(.55)},
 (u)=>{room('single_room3',1+u,{x:.5,blur:5,tint:'#4a558f'});const m=10*io(pr(u,.1,1.7));clock(21,m,330,1010,270);spr('h3',u,{x:730,h:900,y:1935,m:'breath'});st(`21:${String(Math.floor(m)).padStart(2,'0')}`,330,1390,150,{c:'#fff',o:'#1b2a6b',f:'Dela'});vig(.5);if(u>.9)sticker('シーン…',330,1600,120,'#cfd6ff','#1b2a6b',-.04,u-.9)}],
// 13
[(u)=>{room('single_room3',u,{x:.5,blur:5,tint:'#4a558f'});spr('t3',u,{h:1230,in:'zoom',m:'trem'});for(let i=0;i<3;i++)if(u>i*.38)st('プルル…',[250,820,250][i],[1010,840,1330][i],104,{c:'#cfd6ff',o:'#1b2a6b',f:'Dela',rot:i%2?.08:-.08})}],
// 14
[(u)=>{room('in_car',u,{x:.1,tint:'#39427a'});shade(.12);spr('h2',u,{x:520,h:1180,m:'trem',in:'L'});vig(.45)},
 (u)=>{room('country_road2',.2+u*.6,{x:.5,z:1.05+u*.12,tint:'#27305f'});shade(.18);const a=IM.car,w=620+140*pr(u,0,1.4),x=lerp(1250,330,out(pr(u,0,.9)))-u*60,y=1560+Math.sin(u*40)*4;g.save();const G=g.createLinearGradient(x,0,x-520,0);G.addColorStop(0,'rgba(255,240,170,.75)');G.addColorStop(1,'rgba(255,240,170,0)');g.fillStyle=G;g.beginPath();g.moveTo(x+30,y+230);g.lineTo(x-560,y+120);g.lineTo(x-560,y+460);g.fill();g.drawImage(a,x,y-60,w,w*a.height/a.width);g.restore();snow(u,70);sticker('2時間',300,1010,170,'#fff','#1b2a6b',-.06,u-.25);vig(.5)}],
// 15
[(u)=>{room('jp_entrance_hall_1',u*2,{x:.5,z:1+.25*out(u/.8)});speed(u,.45);spr('h1',u,{h:1300,y:1990,in:'zoom',m:'shake',talk:say()});sticker('ガラッ',200,860,160,'#fff200','#d01010',-.12,u)}],
// 16
[(u)=>{kota(u,'b5');sticker('……',250,820,130,'#fff','#5a2aa0',0,u-.15)},
 (u)=>{kota(1+u,'b5');sticker('ピキッ',760,1110,150,'#fff200','#d01010',.12,u)}],
// 17
[(u)=>{kota(u,'b5')},
 (u)=>{kota(1+u,'b4');sticker('テヘ',300,850,150,'#fff','#c2187a',-.1,u-.5)}],
// 18
[(u)=>{hers(u,.8);spr('t3',9,{a:0,x:540});spr('h3',u,{h:1000,y:1990,a:0});spr('h1',u,{h:1100,y:lerp(1935,2040,io(pr(u,.1,.7))),rot:.03});sticker('へなへな',760,820,120,'#fff','#1b6a8f',.08,u-.2)},
 (u)=>{hers(u,.85);g.fillStyle='#8a5526';g.fillRect(0,1650,W,270);g.fillStyle='#b27a3e';g.fillRect(0,1650,W,22);phone(560,1380,lerp(560,720,io(u/1)),{rot:-.02});vig(.35,'60,30,0')},
 (u)=>{swirl(u,'#101a48','#2f4aa0');spr('h2',u,{h:1290,in:'zoom',m:'trem'});gloom(u,540,660,700)}],
// 19
[(u)=>{g.fillStyle='#caa069';g.fillRect(0,300,W,1620);hers(2,.85,{blur:9});phone(420,1500,lerp(1000,1500,io(pr(u,0,1.7))),{rot:-.02,t:['登録 1件'],fs:.09})},
 (u)=>{hers(2,.85,{blur:9});phone(420,1500,1500+60*u,{rot:-.02,t:['登録 1件','①まご'],fs:.09});}],
// 20
[(u)=>{soft(u,'#26315f','#6b7bb5');spr('h1',u,{h:1230,m:'breath',in:'zoom'});vig(.4)}],
// 21
[(u)=>{hers(u,.85,{blur:5});const k=bk(pr(u,0,.35));g.save();g.translate(540,1330);g.rotate(-.1+.06*k);g.scale(k,k);g.shadowColor='rgba(0,0,0,.45)';g.shadowBlur=40;RR(-330,-440,660,900,16,'#5b7fb5');g.shadowBlur=0;g.fillStyle='#2f4a73';g.fillRect(-330,-440,70,900);RR(-190,-300,440,250,8,'#fffdf2');g.fillStyle='#231c18';g.textAlign='center';g.textBaseline='middle';g.font='84px Klee';g.fillText('9時の',30,-220);g.fillText('でんわ',30,-125);g.fillStyle='rgba(0,0,0,.09)';g.beginPath();g.arc(120,240,90,0,7);g.fill();g.restore()}],
// 22
[(u)=>{hers(u,.85,{blur:8});note(u,[[...NB[0],undefined,.05,1]].map(e=>[e[0],e[1],e[2],.05,1]),{hw:480})},
 (u)=>{hers(1+u,.85,{blur:8});if(u<9)note(u+1,[[NB[0][0],NB[0][1],0,-9],[NB[1][0],NB[1][1],NB[1][2],1.1,1]],{w:1.7,hw:620});if(u>.35)memo('h2',u-.35,'ゲホッ');if(u>1.3){const q=bk(pr(u,1.3,1.55)),m=IM.mikan;g.save();g.translate(860,1690);g.scale(q,q);g.drawImage(m,-170,-120,340,340*m.height/m.width);g.restore()}},
 (u)=>{hers(3+u,.85,{blur:8});note(u+2,[[NB[0][0],NB[0][1],0,-9],[NB[1][0],NB[1][1],NB[1][2],-9],[NB[2][0],NB[2][1],NB[2][2],2.1,1]],{w:2,hw:720});if(u>.4)memo('t1',u-.4,'昇進！');if(u>1.5){const q=bk(pr(u,1.5,1.75)),m=IM.sekihan;g.save();g.translate(860,1745);g.scale(q,q);g.drawImage(m,-140,-150,280,280*m.height/m.width);g.restore()}}],
// 23
[(u)=>{hers(u,.3);spr('h3',9,{a:0});spr('h1',u,{x:330,h:930,m:'breath',talk:say()});spr('b1',9,{x:810,h:760})},
 (u)=>{soft(u,'#33407a','#8c9ad0');spr('h1',u,{h:1230,m:'grow',gd:2,talk:say()})}],
// 24
[(u)=>{hers(u,.3,{tint:'#ffcf96'});motes(u);spr('b1',u,{h:1200,m:'sway',talk:say(),in:'zoom'});vig(.35,'60,20,0')}],
// 25
[(u)=>{mine(u,.5);spr('t2',u,{h:1230,in:'zoom',m:'shake'});sepia(u);sticker('3年前',210,740,110,'#fff','#5a2a08',-.08,u)},
 (u)=>{split(()=>{mine(1+u,.5);spr('t2',u,{x:270,h:900,y:1935,m:'shake',talk:say(),free:1})},()=>{hers(u);spr('b3',u,{x:805,h:760,free:1})},pr(u,0,.18));sepia(u)}],
// 26
[(u)=>{soft(u,'#1c2450','#4a5a98');spr('h2',u,{h:1200,m:'sob'});gloom(u,540,690,640);vig(.5)}],
// 27
[(u)=>{room('single_room3',u,{x:.5,blur:6,tint:'#5d69a8'});clock(21,0,540,1220,430);const q=.5+.5*Math.sin(u*12);g.strokeStyle=`rgba(255,225,77,${.8*q})`;g.lineWidth=18;g.beginPath();g.arc(540,1220,470+16*q,0,7);g.stroke()},
 (u)=>{mine(u,.35);spr('t1',u,{h:1230,m:'breath',in:'up'});sticker('プルルル',250,830,130,'#fff200','#1c3fa8',-.08,u-.1)}],
// 28
[(u)=>{hers(u);spr('b6',u,{x:480,h:1130,in:'pop',talk:say(),m:'hop'});phone(880,1760,370,{rot:.05})}],
// 29
[(u)=>{split(()=>{mine(u);spr('t3',9+u,{x:270,h:900,free:1,talk:say()})},()=>{hers(u);spr('b1',9+u,{x:805,h:760,free:1})},pr(u,0,.2))},
 (u)=>{mine(1+u);shade(.1);spr('t3',u,{h:1270,m:'sob',talk:say()});tears(u,560,1230,1.05)}],
// 30
[(u)=>{hers(u,.85,{blur:8});note(u+1,[['12/18','（ぎっくり腰）',0,-9]],{z:.95})},
 (u)=>{hers(1+u,.85,{blur:8});note(u+2,[['12/18','（ぎっくり腰）',0,-9],['12/19','まごから、','まちがい電話。',2,1]],{w:1.1,hw:640})}],
// 31
[(u)=>{const T=1.75;if(u<T){hers(2+u,.85,{blur:8});note(u+3,[['12/18','（ぎっくり腰）',0,-9],['12/19','まごから、','まちがい電話。',-9],['','声、泣いてる。',0,3.05,1]],{w:1,hw:680,z:1.03})}else{hers(u,.3,{tint:'#ffcf96'});motes(u);spr('b3',u-T,{h:1230,in:'zoom',m:'sway'});vig(.35,'60,20,0')}}],
// 32
[(u)=>{burst('gold',u);clock(21,0,540,1200,400);kira(u,'#fff')},
 (u)=>{split(()=>{mine(u);spr('t1',u,{x:270,h:880,in:'L',m:'hop',free:1})},()=>{hers(u);spr('b1',u,{x:805,h:760,in:'R',m:'hop',free:1})},pr(u,0,.2));if(u>.35){const k=.5+.5*Math.sin(TT*30);sticker('ピッ',300,900,140,'#fff200','#0c7a3e',-.1,u-.35);sticker('ピッ',850,960,140,'#fff200','#c2187a',.1,u-.35)}}],
// 33
[(u)=>{split(()=>{burst('red',u);spr('h1',u+9,{x:270,h:860,m:'trem',free:1})},()=>{burst('pink',u);spr('b2',u+9,{x:805,h:760,m:'trem',free:1})});slam('プー プー',u-.55,800,190,'#fff200','#d01010',-.05)}],
// 34
[(u)=>{burst('pink',u);kira(u);spr('b2',u,{h:1130,y:1950,in:'up',et:.16,m:'sway',talk:say()})},
 (u)=>{burst('pink',u+.9);kira(u);spr('b4',u,{h:1080,y:1950,m:'laugh',talk:say()});const k=bk(pr(u,0,.25));g.save();g.translate(540,760);g.scale(k*(1+.03*Math.sin(u*14)),k*(1+.03*Math.sin(u*14)));RR(-430,-62,860,150,34,'#8f1218');RR(-430,-76,860,150,34,'#e0262f');st('チャンネル登録',0,0,88,{w:.01,o:'#e0262f'});g.restore()}]];
const CUTS=[];V.forEach((v,i)=>{const T=[v.s,...v.b.map(b=>v.t+b)],E=i+1<V.length?V[i+1].s:END;if(T.length!==C[i].length)console.error('cut mismatch',i,T.length,C[i].length);T.forEach((a,j)=>CUTS.push({i,j,a,b:j+1<T.length?T[j+1]:E}))});
const HARD=new Set(['2.1','4.1','7.1','9.1','15.0','18.2','25.0','33.0']);
const SLIDE=new Map([['1.0',1],['5.0',-1],['8.0',1],['10.0',-1],['14.0',1],['16.0',-1],['21.0',1],['24.0',-1],['27.0',1],['30.0',1],['32.0',1]]);
function draw(t){t=clamp(t,0,END-.001);TT=t;const c=CUTS.find(c=>t<c.b)||CUTS[CUTS.length-1],u=t-c.a,v=V[c.i];CI=c.i;g.setTransform(1,0,0,1,0,0);g.fillStyle='#000';g.fillRect(0,0,W,H);
 g.save();const id=c.i+'.'+c.j;let s=1+.05*(1-out(pr(u,0,.22)))+.016*Math.min(u,2.5),dx=0,dy=0;if(HARD.has(id)){const e=Math.exp(-u*7);dx=Math.sin(u*70)*26*e;dy=Math.cos(u*61)*18*e;s+=.05*e}g.translate(540+dx,1110+dy);g.scale(s,s);g.translate(-540,-1110);const sw=SLIDE.has(id)?out(pr(u,0,.24)):1;if(sw<1){const q=CUTS[CUTS.indexOf(c)-1],d=SLIDE.get(id);g.save();g.translate(-d*W*sw,0);C[q.i][q.j](q.b-q.a);g.restore();g.translate(d*W*(1-sw),0);g.beginPath();g.rect(0,300,W,1620);g.clip()}C[c.i][c.j](u);g.restore();
 if(HARD.has(id)&&u<.09){g.fillStyle=`rgba(255,255,255,${.8*(1-u/.09)})`;g.fillRect(0,300,W,1620)}
 // 帯
 const G=g.createLinearGradient(0,0,0,300);G.addColorStop(0,'#0b0d22');G.addColorStop(1,'#1c2350');g.fillStyle=G;g.fillRect(0,0,W,300);g.fillStyle='#ffd34d';g.fillRect(0,294,W,6);
 st('ちょこっと泣ける話',540,116,112,{c:'#fff',o:'#d8467f',w:.2,glow:'#ff6fa8'});st('〜 ばあちゃんの間違い電話 〜',540,232,70,{c:'#ffe58a',o:'#3a2a7a',w:.22});
 // 字幕
 const ls=v.cap.split('/')[c.j].split('\n'),mx=Math.max(...ls.map(l=>l.length)),sz=Math.min(122,Math.floor(1010/mx)),k=bk(pr(u,0,.15),2.6),z=lerp(.78,1,k);if(1){g.save();g.translate(540,ls.length>1?480:430);g.scale(z,z);ls.forEach((l,q)=>st(l,0,(q-(ls.length-1)/2)*sz*1.2,sz,{c:'#fff',o:v.c,w:.24,o2:'#fff'}));g.restore()}}
