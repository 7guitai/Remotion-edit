// 父の通帳と、知らない女 — いらすとや素材を、時刻 t だけから動かす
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
 const w=h*i.width/i.height;g.save();g.globalAlpha=a*(o.a===undefined?1:o.a);g.translate(x,y);g.rotate(rot);g.scale(sx*(o.flip?-1:1),sy);g.filter=o.f||'none';g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=22;g.shadowOffsetY=10;let mo=tl&&MO[n];if(mo&&IM[n+'_f']){const v=V[CI],q=v.e[Math.max(0,Math.floor((TT-v.t)*30))]||0,k=clamp((q-.12)*1.5),sc=h/i.height;if(k<.06&&mo[4]!==.7)g.drawImage(i,-w/2,-h,w,h);else{const op={ma:1,ms:1,mt:1,Ma:1,Mt:1,sn:1,st:1}[n],m=op?{m:'mp',M:'Mp',s:'sc'}[n[0]]:n,M2=MO[m];g.drawImage(IM[n+'_f'],-w/2,-h,w,h);const mw=M2[2]*sc*(1-.12*k)*(op?.86:1),mh2=M2[3]*sc*(.32+.85*k);g.drawImage(IM[m+'_m'],-w/2+(mo[0]+mo[2]/2)*sc-mw/2,-h+mo[1]*sc,mw,mh2)}}else g.drawImage(i,-w/2,-h,w,h);g.restore()}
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
const home=(u,o={})=>room('tatami',u,{x:.5,blur:3,tint:'#ffdcae',...o}),night=(u,o={})=>room('tatami',u,{x:.5,blur:4,tint:'#8f86b8',...o}),carin=(u,o={})=>room('in_car',u,{x:.1,blur:2,tint:'#d99a6c',...o});
const pan=(u,z0,z1,d,cx,cy,f)=>{const z=lerp(z0,z1,io(u/d));g.save();g.beginPath();g.rect(-80,296,1240,1640);g.clip();g.translate(cx,cy);g.scale(z,z);g.translate(-cx,-cy);f();g.restore()};
function pic(n,x,y,h,o={}){const i=IM[n],w=h*i.width/i.height,s=o.s===undefined?1:Math.max(.001,o.s);g.save();g.translate(x,y);g.rotate(o.rot||0);g.scale(s,s);if(!o.ns){g.shadowColor='rgba(0,0,0,.4)';g.shadowBlur=26;g.shadowOffsetY=8}g.filter=o.f||'none';g.drawImage(i,-w/2,-h/2,w,h);g.restore()}
// 通帳。v: 流れる速さ、hot: 名前に印
const DM=[];{let y=2026,m=10;for(let i=0;i<118;i++){DM.push([y,m]);if(--m<1){m=12;y--}}}
function book(u,o={}){g.fillStyle='#4a3526';g.fillRect(0,300,W,1620);g.save();g.beginPath();g.rect(-60,296,1200,1640);g.clip();g.translate(540,1160);g.rotate(o.rot===undefined?-.03:o.rot);const z=o.z||1;g.scale(z,z);g.translate(-540-(o.dx||0),-1160-(o.dy||0));g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=50;RR(40,380,1000,2000,18,'#f3f7ea');g.shadowBlur=0;g.fillStyle='#7fa06a';g.fillRect(40,560,1000,92);tx('年月日',80,608,44,'#fff');tx('お取引内容',360,608,44,'#fff');tx('お支払金額',1010,608,44,'#fff','Noto','right');g.save();g.beginPath();g.rect(40,652,1000,1700);g.clip();
 const H=128,sc=o.sc||0;for(let i=Math.max(0,Math.floor(sc/H)-1);i<Math.min(118,sc/H+14);i++){const y=716+i*H-sc,[yy,m]=DM[i];g.fillStyle=i%2?'#e6efd9':'#f8fbf1';g.fillRect(40,y-H/2,1000,H);const k=o.hot?clamp((o.hot-i*.1)*4):0;if(k>0){g.fillStyle='rgba(255,214,70,.6)';g.fillRect(345,y-46,390*k,92)}tx(`${yy%100}-${String(m).padStart(2,'0')}-25`,66,y,46,'#39422f');tx('ヤマシタ メグミ',356,y,50,k>0?'#b01212':'#1f261a');tx('30,000',1010,y,58,'#1f261a','Noto','right')}g.restore();g.fillStyle='#7fa06a';for(const x of[330,745]){g.fillRect(x,560,4,1800)}tx('普通預金',80,470,64,'#4c6a3a');g.restore();vig(.45,'20,10,0')}
// スナックの店構え。夕方。crash: 突っ込んだ跡、lit: 看板の明かり、door: 扉の開き
function front(u,o={}){const G=g.createLinearGradient(0,300,0,1300);G.addColorStop(0,'#2b2a56');G.addColorStop(.6,'#a8566a');G.addColorStop(1,'#e59a62');g.fillStyle=G;g.fillRect(-80,296,1240,1640);
 g.fillStyle='#1d1a33';g.fillRect(-80,760,150,900);g.fillRect(1010,700,160,960);for(const [x,y] of[[-10,830],[1040,790],[1040,930]]){g.fillStyle='#ffd98a';g.fillRect(x,y,42,58)}
 g.fillStyle='#6b4a3c';g.fillRect(60,640,960,1040);g.strokeStyle='rgba(0,0,0,.16)';g.lineWidth=4;for(let r=0;r<16;r++){const y=700+r*64;g.beginPath();g.moveTo(60,y);g.lineTo(1020,y);g.stroke();for(let c=0;c<9;c++){const x=60+c*116+(r%2)*58;g.beginPath();g.moveTo(x,y);g.lineTo(x,y+64);g.stroke()}}
 // 直した壁だけ色が新しい
 if(!o.crash){g.fillStyle='#8f6552';g.fillRect(118,1200,400,480);g.strokeStyle='rgba(60,30,20,.3)';g.lineWidth=4;for(let r=0;r<8;r++){g.beginPath();g.moveTo(118,1200+r*60);g.lineTo(518,1200+r*60);g.stroke()}}
 g.fillStyle='#3a2620';g.beginPath();g.moveTo(20,650);g.lineTo(1060,650);g.lineTo(1000,570);g.lineTo(80,570);g.fill();
 const L=o.lit===undefined?1:o.lit;g.save();if(L){g.shadowColor='#ff7fb0';g.shadowBlur=60}RR(110,700,600,220,26,L?'#fff0f5':'#c9b6bd','#b0345f',12);g.shadowBlur=0;tx('スナック',410,762,70,'#b0345f','Noto','center');tx('めぐみ',410,860,104,'#b0345f','Klee','center');g.restore();
 // 窓と扉
 RR(140,980,340,170,14,'#ffcf7d','#3a2620',12);g.fillStyle='#3a2620';g.fillRect(305,980,10,170);
 const k=o.door||0;RR(620,960,330,720,10,'#1a100c','#2a1a14',14);if(k>0){g.save();g.beginPath();g.rect(627,967,316,713);g.clip();g.fillStyle='#ffd99a';g.fillRect(620,960,330,720);const i=IM.mama,h=1010;g.drawImage(i,785-h*.53,1000-h*.13,h,h);g.restore()}
 const w=316*(1-.8*k);RR(627,967,w,713,6,'#7a3f28','#4b2414',8);if(k<.5){RR(690,1040,190*(1-k),260,95,'#ffc46b','#4b2414',8);g.fillStyle='#e5c36a';g.beginPath();g.arc(665+(1-k)*8,1370,17,0,7);g.fill()}
 g.fillStyle='#4a4654';g.fillRect(-80,1680,1240,300);g.fillStyle='#5d5868';g.fillRect(-80,1680,1240,18);g.fillStyle='rgba(255,200,120,.16)';g.beginPath();g.moveTo(620,1690);g.lineTo(950,1690);g.lineTo(1050,1930);g.lineTo(520,1930);g.fill();
 if(o.crash){g.fillStyle='#120b0a';g.beginPath();const r=rng(3);for(let i=0;i<22;i++){const a=i/22*6.283,q=(i%2?250:310)+r()*40;g.lineTo(320+q*Math.cos(a)*1.0,1430+q*Math.sin(a)*.92)}g.fill();g.strokeStyle='#120b0a';g.lineWidth=8;for(const [x,y] of[[90,1080],[560,1090],[600,1300],[70,1250]]){g.beginPath();g.moveTo(320,1430);g.lineTo((x+320)/2+20,(y+1430)/2-20);g.lineTo(x,y);g.stroke()}
  const c=IM.car,w2=760,h2=w2*c.height/c.width,dx=lerp(900,0,out(pr(u,0,.28)));g.save();g.translate(560+dx,1700);g.rotate(.03);g.drawImage(c,-w2/2,-h2,w2,h2);g.restore();const q=rng(8);for(let i=0;i<14;i++){const f=pr(u,.22,.8);g.fillStyle=i%2?'#8a5e4b':'#6b4a3c';g.save();g.translate(260+(q()-.5)*560*f,1420+(q()*300)*f*f-160*f*(1-f)*4*q());g.rotate(q()*6+u);g.fillRect(-24,-15,48,30);g.restore()}for(let i=0;i<9;i++){const a=(u*.35+i/9)%1;g.fillStyle=`rgba(230,225,220,${.38*(1-a)})`;g.beginPath();g.arc(230+(i*67%260),1330-a*420,50+a*110,0,7);g.fill()}}}
// 回想の色
const memo=(u)=>{sepia(u)};
function yen(u,s,y=1100,sz=250){const k=out(pr(u,0,.2));g.save();g.globalAlpha=k;g.translate(540,y);g.scale(lerp(1.25,1,k),lerp(1.25,1,k));st(s,0,0,sz,{c:'#fff',o:'#6d0f18',w:.16,f:'Dela'});g.restore()}
// 動かない背景は一度だけ描いて使い回す（ぼかしが重いため）
const LAY={};function layer(k,f){if(!LAY[k]){const c=document.createElement('canvas');c.width=1240;c.height=1760;const G0=g;g=c.getContext('2d');g.translate(80,-250);f();g=G0;LAY[k]=c}g.drawImage(LAY[k],-80,250)}
// スナックの店内。ボトル棚とカウンターの灯り
function bar(u,o={}){g.save();g.beginPath();g.rect(-80,296,1240,1640);g.clip();g.translate(540,1100);const z=1.06+.03*u;g.scale(z,z);g.translate(-540,-1100);layer('bar',()=>{g.filter='blur(5px)';g.fillStyle='#3b2218';g.fillRect(-80,250,1240,1750);const r=rng(17),B=['#a8582a','#7d3f63','#5f6b34','#8a6a2c','#4d5f74','#93402c'];
 for(let k=0;k<4;k++){const y=690+k*300;g.fillStyle='#24140e';g.fillRect(-40,y-250,1160,250);for(let x=0;x<1100;x+=98+r()*26){const w=58+r()*16,h=130+r()*50;g.fillStyle=B[Math.floor(r()*6)];g.beginPath();g.roundRect(x,y-h,w,h,16);g.fill();g.fillRect(x+w/2-11,y-h-46,22,54);g.fillStyle='rgba(245,232,200,.75)';g.fillRect(x+7,y-h*.62,w-14,h*.34)}g.fillStyle='#7a4a2c';g.fillRect(-40,y,1160,26)}
 g.filter='none';for(const x of[230,850]){const G=g.createRadialGradient(x,420,10,x,420,620);G.addColorStop(0,'rgba(255,214,140,.7)');G.addColorStop(1,'rgba(255,190,110,0)');g.fillStyle=G;g.fillRect(-80,250,1240,1750)}});g.restore();if(o.tint){g.globalCompositeOperation='multiply';g.globalAlpha=.45;g.fillStyle=o.tint;g.fillRect(0,300,W,1620);g.globalAlpha=1;g.globalCompositeOperation='source-over'}vig(.35,'20,8,0')}
// 店の戸口（ママの寄りを店先の場面に見せる枠）
function jamb(){g.fillStyle='#6b4a3c';g.fillRect(-80,296,150,1640);g.fillRect(1010,296,150,1640);g.strokeStyle='rgba(0,0,0,.2)';g.lineWidth=4;for(let y=330;y<1930;y+=64){g.beginPath();g.moveTo(-80,y);g.lineTo(70,y);g.moveTo(1010,y);g.lineTo(1160,y);g.stroke()}g.fillStyle='#2a1a14';g.fillRect(70,296,44,1640);g.fillRect(966,296,44,1640);g.fillStyle='rgba(0,0,0,.25)';g.fillRect(114,296,16,1640);g.fillRect(950,296,16,1640)}
// 父の庭
function garden(u){layer('garden',()=>{const G=g.createLinearGradient(0,300,0,1200);G.addColorStop(0,'#cfe3e6');G.addColorStop(1,'#f6ecd0');g.fillStyle=G;g.fillRect(0,300,W,1620);g.save();g.beginPath();g.rect(0,300,W,1620);g.clip();g.filter='blur(3px)';g.fillStyle='#b9a88c';g.fillRect(-20,860,1120,420);g.strokeStyle='#9c8b70';g.lineWidth=6;for(let x=-20;x<1100;x+=70){g.beginPath();g.moveTo(x,860);g.lineTo(x,1280);g.stroke()}g.fillStyle='#8a7558';g.fillRect(-20,850,1120,26);
 g.fillStyle='#8fae63';g.fillRect(-20,1270,1120,700);const r=rng(12);const bush=(x,y,s,c,d)=>{for(let i=0;i<26;i++){const a=r()*6.283,q=Math.sqrt(r())*s;g.fillStyle=i%3?c:d;g.beginPath();g.arc(x+q*Math.cos(a),y+q*.7*Math.sin(a),s*.3,0,7);g.fill()}};g.fillStyle='#6b4b30';g.fillRect(118,900,34,420);bush(135,820,190,'#4f7d3e','#6a9a50');bush(930,1200,190,'#5b8a45','#79a85c');bush(620,1240,120,'#4f7d3e','#6a9a50');for(let i=0;i<16;i++){g.fillStyle=i%2?'#e07a94':'#f3b9c6';g.beginPath();g.arc(790+r()*280,1090+r()*200,15,0,7);g.fill()}for(const x of[70,230,880,1010]){g.fillStyle='#b5633c';g.beginPath();g.moveTo(x-55,1560);g.lineTo(x+55,1560);g.lineTo(x+40,1670);g.lineTo(x-40,1670);g.fill();bush(x,1510,60,'#5b8a45','#86b566')}g.restore()})}
// ダッシュボードとハンドル（運転席の人物の手前に置く）
function wheel(x,y,R){g.fillStyle='#2c2a30';g.beginPath();g.moveTo(-80,y+30);g.quadraticCurveTo(540,y-20,1160,y+30);g.lineTo(1160,2000);g.lineTo(-80,2000);g.fill();g.strokeStyle='#4a4750';g.lineWidth=8;g.beginPath();g.moveTo(-80,y+34);g.quadraticCurveTo(540,y-16,1160,y+34);g.stroke();const cy=y+R*.62;g.save();g.translate(x,cy);g.rotate(Math.sin(TT*1.7)*.05);g.strokeStyle='#121116';g.lineWidth=R*.17;g.beginPath();g.arc(0,0,R,0,7);g.stroke();g.lineWidth=R*.13;g.beginPath();g.moveTo(-R,0);g.lineTo(R,0);g.moveTo(0,0);g.lineTo(0,R);g.stroke();g.fillStyle='#1d1b22';g.beginPath();g.arc(0,0,R*.3,0,7);g.fill();for(const d of[-1,1]){g.save();g.translate(d*R*.93,-R*.32);g.rotate(d*.35);g.fillStyle='#5f86b5';g.beginPath();g.roundRect(-R*.17,R*.1,R*.34,R*.75,R*.12);g.fill();g.fillStyle='#fbd0ab';g.strokeStyle='#c98f6a';g.lineWidth=4;g.beginPath();g.ellipse(0,0,R*.2,R*.23,0,0,7);g.fill();g.stroke();g.restore()}g.restore()}
function mamaBig(u,z=1,dy=0){g.fillStyle='#2b1a12';g.fillRect(-80,296,1240,1640);const i=IM.mama,h=1900*z;g.save();g.beginPath();g.rect(0,300,W,1620);g.clip();g.drawImage(i,540-h*.527,1000-h*.36+dy,h,h);g.restore();vig(.5,'30,10,0')}
// 仏壇の前
function altar(u,z=1){g.fillStyle='#2a2135';g.fillRect(-80,296,1240,1640);room('tatami',u,{x:.2,blur:7,tint:'#544a78'});const G=g.createRadialGradient(540,1050,60,540,1050,820);G.addColorStop(0,'rgba(255,205,110,.55)');G.addColorStop(1,'rgba(255,205,110,0)');g.fillStyle=G;g.fillRect(0,300,W,1620);pic('butu',540,1150,1080*z)}
// 登録ボタン。押されると「登録済み」に変わる
function subscribe(u){const k=bk(pr(u,.02,.3)),on=u>1.15,p=1-.07*Math.exp(-Math.pow((u-1.15)*12,2));g.save();g.translate(540,800);g.scale(Math.max(.01,k)*p,Math.max(.01,k)*p);g.shadowColor='rgba(0,0,0,.45)';g.shadowBlur=30;g.shadowOffsetY=10;RR(-400,-85,800,170,85,on?'#e9e9ec':'#d61f1f');g.shadowBlur=0;g.shadowOffsetY=0;tx(on?'登録済み':'チャンネル登録',0,4,88,on?'#3a3a40':'#fff','Noto','center');g.restore()}
const C=[
// 0
[(u)=>{book(u,{sc:0,z:1.12+.05*u,hot:u*3+.6,dx:-10,dy:-190});pic('iei',760,1590,680,{rot:.05,s:lerp(.92,1,out(pr(u,0,.3)))});vig(.35)},
 (u)=>{home(u);spr('mp',u,{h:1230,in:'zoom',m:'breath'});vig(.35)}],
// 1
[(u)=>{book(u,{sc:0,z:1.02+.03*u,hot:0})},
 (u)=>{book(u,{sc:0,z:1.25+.05*u,dx:-40,dy:-330,hot:u*3+.2})},
 (u)=>{book(u,{sc:80+u*u*1700+u*900,z:1.1,hot:9999})}],
// 2
[(u)=>{home(u);spr('mt',u,{h:1230,m:'breath',talk:say()})},
 (u)=>{home(1+u,{tint:'#d9a58e'});spr('ma',u,{h:1300,m:'grow',gd:2,talk:say()});vig(.45)}],
// 3
[(u)=>{soft(u,'#d8dcc8','#a9b594');pic('iei',540,1240,1080);vig(.25)},
 (u)=>{garden(u);spr('chichi',u,{h:900,y:1935,in:'up'});vig(.25)},
 (u)=>{soft(u,'#2a2540','#5a4a72');pan(u,1.12,1.24,1.4,540,1200,()=>pic('iei',540,1240,1080));vig(.6)}],
// 4
[(u)=>{book(u,{sc:9000+u*2600,z:1.05,hot:9999});shade(.35,'10,5,0');yen(u,'118回',1130,270)},
 (u)=>{book(u,{sc:13900,z:1.05,hot:9999});shade(.5,'10,5,0');yen(u,'354万円',1130,192)}],
// 5
[(u)=>{home(u,{tint:'#c79a8c'});spr('mt',u,{h:1200,m:'breath',talk:say()});vig(.35)},
 (u)=>{home(1+u,{tint:'#8c5c66'});spr('ma',u,{h:1370,y:1990,talk:say()});vig(.6)}],
// 6
[(u)=>{room('street',u,{x:.4,blur:2,tint:'#f0a878'});vig(.4,'60,20,20')},
 (u)=>{home(u,{tint:'#b98a7c'});spr('Ma',u,{h:1240,in:'up',et:.4});spr('st',u+9,{a:0});vig(.45)}],
// 7
[(u)=>{g.fillStyle='#5a4030';g.fillRect(0,300,W,1620);g.save();g.translate(540,1230);g.rotate(-.04);const z=1+.04*u;g.scale(z,z);g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=40;RR(-450,-480,900,1100,14,'#fbf6e6');g.shadowBlur=0;RR(-450,-480,900,120,[14,14,0,0],'#6a7f94');tx('住所録　や行',-400,-420,62,'#fff');const R=[['安田 建材','中央2-4'],['山崎 造園','本町6-1'],['ヤマシタ メグミ','栄町3-12'],['山本 歯科','中央1-9'],['横井 正','東町5-3']];R.forEach((r,i)=>{const y=-270+i*165;if(i===2){g.fillStyle='rgba(255,214,70,.55)';g.fillRect(-425,y-62,850*out(pr(u,.35,.75)),124)}g.textAlign='left';g.textBaseline='middle';g.font='72px Klee';g.fillStyle='#26303c';g.fillText(r[0],-405,y);g.font='58px Klee';g.fillText(r[1],165,y);g.strokeStyle='#cbbf9f';g.lineWidth=3;g.beginPath();g.moveTo(-425,y+80);g.lineTo(425,y+80);g.stroke()});g.restore();vig(.4)},
 (u)=>{room('street',u,{x:.5,z:1.1,tint:'#e8966a'});const a=IM.car,w=720,x=lerp(1150,180,io(pr(u,0,1.1)));g.drawImage(a,x,1430+Math.sin(u*34)*3,w,w*a.height/a.width);vig(.45,'50,20,20')}],
// 8
[(u)=>{carin(u);spr('st',9+u,{x:270,h:900,y:1960,free:1});spr('Ma',9+u,{x:770,h:1080,y:1960,talk:say()});wheel(270,1700,170);vig(.35)}],
// 9
[(u)=>{room('street',.3+u*.5,{x:.2,z:1.15,tint:'#c7785e'});const a=IM.car,w=560;g.drawImage(a,560-u*330,1500+Math.sin(u*34)*3,w,w*a.height/a.width);vig(.5,'40,15,20')},
 (u)=>{carin(u,{tint:'#a9705e'});spr('Mt',u+9,{h:1200,m:'breath'});vig(.5)}],
// 10
[(u)=>{carin(u,{tint:'#8c5a58'});spr('st',9+u,{x:290,h:900,y:1960,free:1});spr('Mt',9+u,{x:790,h:980,y:1960});wheel(290,1700,170);vig(.45)},
 (u)=>{carin(u,{tint:'#7a4c56'});spr('Mp',u+9,{h:1290,y:1990,m:'grow',gd:3});vig(.6)}],
// 11
[(u)=>{carin(1+u,{tint:'#7a4c56'});spr('Mp',u+9,{h:1230,m:'trem',talk:say()});vig(.55)},
 (u)=>{carin(1+u,{tint:'#8c5a58'});spr('st',9+u,{x:270,h:900,y:1960,free:1});spr('Mp',9+u,{x:770,h:1060,y:1960,talk:say()});wheel(270,1700,170);vig(.45)}],
// 12
[(u)=>{carin(2+u,{tint:'#a9705e'});spr('st',u,{h:1230,in:'zoom',m:'breath',talk:say()});wheel(540,1610,250);vig(.4)}],
// 13
[(u)=>{pan(u,1.0,1.08,2,540,1100,()=>front(u))},
 (u)=>{carin(u,{tint:'#6a4452'});spr('Mp',u+9,{h:1180,m:'trem'});vig(.6)}],
// 14
[(u)=>{pan(u,1.08,1.5,2.2,770,1250,()=>front(u,{door:io(pr(u,.15,.8))}))},
 (u)=>{pan(u,1.0,1.05,1.5,540,1000,()=>{mamaBig(u,.86);jamb()})}],
// 15
[(u)=>{pan(u,1.1,1.14,1.5,540,1200,()=>front(9));shade(.15);spr('Mp',u,{h:1080,m:'trem',in:'L'});vig(.4)},
 (u)=>{pan(u,1.0,1.08,1.6,540,1000,()=>{mamaBig(u,1.1);jamb()})}],
// 16 ドアから入るのね
[(u)=>{pan(u,1.0,1.05,1.3,540,1000,()=>{mamaBig(u,1.25);jamb()})},
 (u)=>{const T=2.05;if(u<T)pan(u,1.05,1.16,2,540,1000,()=>{mamaBig(u,1.35);jamb()});else{const q=u-T;split(()=>{front(9);shade(.3);spr('si',9+q,{x:280,h:900,free:1})},()=>{front(9);shade(.3);spr('Mh',9+q,{x:800,h:800,free:1})})}}],
// 17
[(u)=>{pan(u,1.15,1.2,1.3,540,1200,()=>front(9));shade(.35);spr('si',u+9,{h:1230,m:'breath',talk:say()});vig(.4)}],
// 18
[(u)=>{front(9);memo(u);yen(u,'10年前',1080,250)},
 (u)=>{carin(u,{tint:'#d8c8b0'});spr('mh',u,{h:1250,m:'shake',in:'zoom'});memo(u)},
 (u)=>{pan(u,1.12,1.18,2,420,1300,()=>front(u,{crash:1}));memo(u)}],
// 19
[(u)=>{pan(u,1.18,1.2,2,420,1300,()=>front(3+u,{crash:1}));memo(u);spr('mp',u,{x:760,h:760,y:1950,in:'R',m:'trem'})},
 (u)=>{g.fillStyle='#4a3a2c';g.fillRect(0,300,W,1620);g.save();g.translate(540,1240);g.rotate(.035);g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=40;RR(-430,-440,860,980,12,'#fffdf5');g.shadowBlur=0;tx('自動車保険証券',0,-340,76,'#28405c','Noto','center');g.fillStyle='#28405c';g.fillRect(-370,-280,740,6);[['種類','任意保険'],['始期','平成27年 9月1日'],['満期','平成28年 9月1日']].forEach((r,i)=>{tx(r[0],-360,-180+i*130,52,'#556');tx(r[1],370,-180+i*130,58,'#222','Noto','right')});const k=out(pr(u,.25,.42));if(k>0){g.globalAlpha=k;g.translate(0,330);g.rotate(-.12);const z=lerp(1.8,1,k);g.scale(z,z);RR(-290,-95,580,190,18,null,'#c01818',16);tx('期限切れ',0,4,120,'#c01818','Noto','center')}g.restore();sepia(u)}],
// 20
[(u)=>{pan(u,1.1,1.12,2,540,1200,()=>front(9));shade(.4);spr('Mt',u,{h:1200,m:'breath',talk:say(),in:'zoom'});vig(.4)},
 (u)=>{pan(u,1.1,1.12,2,540,1200,()=>front(9));shade(.4);spr('Mp',9+u,{x:540,h:1300,y:1985,m:'trem',talk:say()});vig(.4)}],
// 21
[(u)=>{pan(u,1.1,1.14,2,540,1200,()=>front(9));shade(.35);spr('sn',u+9,{h:1230,m:'breath',talk:say()});vig(.35)},
 (u)=>{pan(u,1.25,1.0,2,410,900,()=>front(9));spr('sn',u,{x:850,h:640,y:1960,in:'R',talk:say(),free:1})}],
// 22
[(u)=>{pan(u,1.2,1.24,2,420,1300,()=>front(3,{crash:1}));memo(u);shade(.35,'20,10,0');yen(u-.1,'360万',1130,240)},
 (u)=>{bar(u);spr('mt',u,{h:1200,m:'sob'});memo(u)},
 (u)=>{split(()=>{pan(1,1,1,1,540,1000,()=>{g.save();g.translate(-260,0);mamaBig(u,.95);g.restore()})},()=>{home(u);spr('mh',9+u,{x:800,h:800,free:1})},pr(u,0,.2));memo(u)}],
// 23
[(u)=>{home(u);spr('ms',u,{h:1180,m:'sway',in:'zoom'});pic('iei',0,0,1,{s:.001});memo(u)}],
// 24
[(u)=>{pan(u,1.0,1.06,2,540,1200,()=>front(9,{lit:1}));shade(.45,'6,6,40');vig(.55)},
 (u)=>{pan(u,1.12,1.2,3,780,1300,()=>front(9,{door:1}));shade(.38,'6,6,40');const b=io(pr(u,.5,1.2));spr('chichi2',9,{x:340,h:760,y:1950+60*b,rot:.2*b,free:1});vig(.5)}],
// 25
[(u)=>{g.fillStyle='#0c0d12';g.fillRect(0,300,W,1620);g.save();RR(50,640,980,1000,40,'#1b1d26','#3a3d4a',12);g.beginPath();g.roundRect(80,670,920,940,20);g.clip();g.translate(540,1140);g.scale(.96,.96);g.translate(-430,-1290);const z=lerp(.75,1.35,Math.pow(pr(u,0,1.1),2));g.translate(430,1290);g.scale(z,z);g.translate(-430,-1290);front(9);g.restore();g.fillStyle='rgba(180,210,255,.10)';g.fillRect(80,670,920,940);if(u>1.12){const r=rng(Math.floor(u*20));for(let i=0;i<46;i++){g.fillStyle=`rgba(220,230,240,${r()*.7})`;g.fillRect(80,670+r()*940,920,3+r()*20)}}g.fillStyle='#e02020';if(Math.sin(u*9)>-.2){g.beginPath();g.arc(140,730,18,0,7);g.fill()}tx('REC',172,732,46,'#fff');tx(`17:42:${String(8+Math.floor(u)).padStart(2,'0')}`,960,732,46,'#fff','Noto','right');tx(u<1.12?`${Math.round(9+u*11)} km/h`:'衝撃を検知',540,1550,64,u<1.12?'#fff':'#ff5a5a','Noto','center')}],
// 26
[(u)=>{bar(u,{tint:'#a8704a'});spr('chichi2',u,{h:1050,y:1945,in:'zoom',m:'breath'});memo(u)},
 (u)=>{bar(1+u,{tint:'#8a5a40'});spr('chichi2',9+u,{h:1180,y:1990+40*io(pr(u,0,.6)),rot:.09*io(pr(u,0,.6)),m:'x'});memo(u)}],
// 27
[(u)=>{pan(u,1.0,1.06,2,540,1000,()=>mamaBig(u,1.0));memo(u)}],
// 28
[(u)=>{bar(u,{tint:'#8a5a40'});spr('chichi',u+9,{h:1150,y:1960,m:'breath'});memo(u)},
 (u)=>{split(()=>{home(u);spr('ms',9+u,{x:270,h:860,free:1})},()=>{bar(u,{tint:'#8a5a40'});spr('chichi',9+u,{x:810,h:700,y:1950,free:1})},pr(u,0,.25));memo(u)},
 (u)=>{pan(u,1.0,1.1,3.4,540,1100,()=>{bar(1+u,{tint:'#a8704a'});spr('chichi',9+u,{h:1240,y:1990,m:'breath'})});motes(u);memo(u)}],
// 29
[(u)=>{pan(u,1.1,1.12,2,540,1200,()=>front(9));shade(.5);spr('Mt',u+9,{h:1230,m:'breath',talk:say()});vig(.5)},
 (u)=>{pan(u,1.1,1.12,2,540,1200,()=>front(9));shade(.55);spr('Mc',u+9,{h:1300,y:1980,m:'grow',gd:3,talk:say()});vig(.55)}],
// 30
[(u)=>{book(u,{sc:0,z:1.1,hot:0,dy:-300});shade(.45,'10,5,0');yen(u,'6万円',1130,270)},
 (u)=>{bar(u);g.fillStyle='#5b3722';g.fillRect(0,1500,W,420);g.fillStyle='#7d4e31';g.fillRect(0,1500,W,24);spr('Mt',u+9,{x:540,h:980,y:1590,m:'breath'});g.fillStyle='#5b3722';g.fillRect(0,1512,W,420);{const k=out(pr(u,.3,.9));g.save();g.translate(540,lerp(1990,1735,k));g.rotate(-.05);g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=24;RR(-215,-105,430,210,26,'#7b2a35','#54161f',7);g.shadowBlur=0;g.strokeStyle='rgba(255,220,200,.35)';g.lineWidth=4;g.setLineDash([14,10]);g.strokeRect(-190,-80,380,160);g.setLineDash([]);g.fillStyle='#d9b45a';for(const x of[-13,13]){g.beginPath();g.arc(x,-108,15,0,7);g.fill()}g.restore()}vig(.35)}],
// 31
[(u)=>{room('rouka',u,{x:.5,blur:2,tint:'#3b3a68'});vig(.6)},
 (u)=>{room('rouka',1+u,{x:.5,blur:3,tint:'#33325c'});spr('st',u+9,{h:1150,m:'breath'});shade(.12);vig(.55)}],
// 32
[(u)=>{pan(u,1.0,1.05,2,540,1200,()=>altar(u,.8));spr('Mt',9+u,{x:270,h:760,y:1960,talk:say(),free:1})},
 (u)=>{pan(u,1.08,1.12,2,540,1200,()=>altar(1+u,.95));shade(.25);spr('Mc',9+u,{x:540,h:1130,y:1960,talk:say(),m:'breath'});vig(.35)}],
// 33
[(u)=>{room('rouka',2+u,{x:.5,blur:3,tint:'#4a4878'});spr('sc',u+9,{h:1200,m:'breath'});vig(.5)},
 (u)=>{soft(u,'#3a3050','#c08a5a');pan(u,1.0,1.14,4,540,1150,()=>pic('iei',540,1240,1100));motes(u);vig(.35,'30,10,20')}],
// 34 登録のお願い
[(u)=>{pan(u,1.0,1.04,2,540,1200,()=>front(9));shade(.3);spr('sn',u+9,{h:1130,m:'breath',talk:say()});vig(.4)},
 (u)=>{pan(u+1.5,1.0,1.04,2,540,1200,()=>front(9));shade(.45);spr('sn',u+9,{h:1000,y:1960,m:'breath',talk:say()});subscribe(u);vig(.3)}]];
const CUTS=[];V.forEach((v,i)=>{const T=[v.s,...v.b.map(b=>v.t+b)],E=i+1<V.length?V[i+1].s:END;if(T.length!==C[i].length)console.error('cut mismatch',i,T.length,C[i].length);T.forEach((a,j)=>CUTS.push({i,j,a,b:j+1<T.length?T[j+1]:E}))});
const HARD=new Set(['18.2']);
const SLIDE=new Map([['6.0',1],['13.0',1],['24.0',1],['31.0',1]]);
function draw(t){t=clamp(t,0,END-.001);TT=t;const c=CUTS.find(c=>t<c.b)||CUTS[CUTS.length-1],u=t-c.a,v=V[c.i];CI=c.i;g.setTransform(1,0,0,1,0,0);g.fillStyle='#000';g.fillRect(0,0,W,H);
 g.save();const id=c.i+'.'+c.j;let s=1+.05*(1-out(pr(u,0,.22)))+.016*Math.min(u,2.5),dx=0,dy=0;if(HARD.has(id)){const e=Math.exp(-u*7);dx=Math.sin(u*70)*26*e;dy=Math.cos(u*61)*18*e;s+=.05*e}g.translate(540+dx,1110+dy);g.scale(s,s);g.translate(-540,-1110);const sw=SLIDE.has(id)?out(pr(u,0,.24)):1;if(sw<1){const q=CUTS[CUTS.indexOf(c)-1],d=SLIDE.get(id);g.save();g.translate(-d*W*sw,0);C[q.i][q.j](q.b-q.a);g.restore();g.translate(d*W*(1-sw),0);g.beginPath();g.rect(0,300,W,1620);g.clip()}C[c.i][c.j](u);g.restore();
 if(HARD.has(id)&&u<.09){g.fillStyle=`rgba(255,255,255,${.8*(1-u/.09)})`;g.fillRect(0,300,W,1620)}
 // 帯
 const G=g.createLinearGradient(0,0,0,300);G.addColorStop(0,'#0b0d22');G.addColorStop(1,'#1c2350');g.fillStyle=G;g.fillRect(0,0,W,300);g.fillStyle='#ffd34d';g.fillRect(0,294,W,6);
 st('ちょこっと沁みる話',540,116,108,{c:'#fff',o:'#1a1430',w:.2,glow:'#c9a24a'});st('〜 父の通帳と、知らない女 〜',540,232,70,{c:'#ffe58a',o:'#1a1430',w:.22});
 // 字幕
 const ls=v.cap.split('/')[c.j].split('\n'),mx=Math.max(...ls.map(l=>l.length)),sz=Math.min(122,Math.floor(1010/mx)),k=bk(pr(u,0,.15),2.6),z=lerp(.78,1,k);if(1){g.save();g.translate(540,ls.length>1?480:430);g.scale(z,z);ls.forEach((l,q)=>st(l,0,(q-(ls.length-1)/2)*sz*1.2,sz,{c:'#fff',o:v.c,w:.24,o2:'#fff'}));g.restore()}}
