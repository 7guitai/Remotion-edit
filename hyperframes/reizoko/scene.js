// 実家の冷蔵庫が空の理由 — いらすとや素材を、時刻 t だけから動かす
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
 const w=h*i.width/i.height;g.save();g.globalAlpha=a*(o.a===undefined?1:o.a);g.translate(x,y);g.rotate(rot);g.scale(sx*(o.flip?-1:1),sy);g.filter=o.f||'none';g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=22;g.shadowOffsetY=10;let mo=tl&&MO[n];if(mo&&IM[n+'_f']){const v=V[CI],q=v.e[Math.max(0,Math.floor((TT-v.t)*30))]||0,k=clamp((q-.12)*1.5),sc=h/i.height;if(k<.06&&mo[4]!==.7)g.drawImage(i,-w/2,-h,w,h);else{const op={ys:1,ya:1,yt:1,ms:1,mt:1}[n],m=op?(n[0]==='m'?'ml':'yl'):n,M2=MO[m];g.drawImage(IM[n+'_f'],-w/2,-h,w,h);const mw=M2[2]*sc*(1-.12*k)*(op?.86:1),mh2=M2[3]*sc*(.32+.85*k);g.drawImage(IM[m+'_m'],-w/2+(mo[0]+mo[2]/2)*sc-mw/2,-h+mo[1]*sc,mw,mh2)}}else g.drawImage(i,-w/2,-h,w,h);g.restore()}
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
const kit=(u,o={})=>room('kitchen',u,{x:.62,blur:3,...o}),liv=(u,o={})=>room('living',u,{x:.8,blur:3,...o}),my=(u,o={})=>room('single_room3',u,{x:.45,blur:3,tint:'#ffeccb',...o});
// 絵を中心で置く
function pic(n,x,y,h,o={}){const i=IM[n],w=h*i.width/i.height;g.save();g.translate(x,y);g.rotate(o.rot||0);g.scale(o.s===undefined?1:Math.max(.001,o.s),o.s===undefined?1:Math.max(.001,o.s));g.shadowColor='rgba(0,0,0,.32)';g.shadowBlur=22;g.shadowOffsetY=8;g.drawImage(i,-w/2,-h/2,w,h);g.restore()}
// 冷蔵庫。k: 扉の開き 0〜1、it: 中身
function fridge(k,it,u){const L=110,R=800,T=640,B=2000,hx=R,wd=R-L;
 g.save();g.shadowColor='rgba(0,0,0,.45)';g.shadowBlur=40;RR(L-34,T-44,wd+68,B-T+90,44,'#f3f6fa','#b4bfcc',10);g.shadowBlur=0;
 const G=g.createLinearGradient(0,T,0,B);G.addColorStop(0,'#ffffff');G.addColorStop(.5,'#e3f1fb');G.addColorStop(1,'#bcd8ec');RR(L,T,wd,B-T,20,G,'#b7c9d8',8);
 g.save();g.beginPath();g.roundRect(L+4,T+4,wd-8,B-T,18);g.clip();
 const l=g.createRadialGradient(455,T,20,455,T,620);l.addColorStop(0,'rgba(255,250,215,.95)');l.addColorStop(1,'rgba(255,250,215,0)');g.fillStyle=l;g.fillRect(L,T,wd,B-T);RR(355,T+8,200,26,12,'#fffbe0','#e6dca0',4);
 for(const y of[1010,1370,1730]){g.fillStyle='rgba(120,165,200,.28)';g.fillRect(L,y+22,wd,34);g.fillStyle='#d9ecf8';g.fillRect(L,y,wd,24);g.fillStyle='#93b4cb';g.fillRect(L,y+22,wd,6)}
 for(const [n,x,y,h,rot,t] of it){const q=bounce(pr(u,t||0,(t||0)+.35));pic(n,x,y-h/2+lerp(-90,0,q),h,{rot})}
 for(let i=0;i<8;i++){const x=L+40+i*95+Math.sin(TT*1.6+i)*30,y=B-120-((u*130+i*83)%520),r=130+i%3*40,A=.55*clamp(1.5-u*.45)*clamp((y-1300)/200);if(A<=0)continue;const f=g.createRadialGradient(x,y,0,x,y,r);f.addColorStop(0,`rgba(255,255,255,${A})`);f.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=f;g.beginPath();g.arc(x,y,r,0,7);g.fill()}g.restore();
 const a=k*2.15,c=Math.cos(a),sn=Math.sin(a),ex=hx-wd*c,py=46*sn;g.beginPath();g.moveTo(hx,T-34);g.lineTo(ex,T-34-py);g.lineTo(ex,B+py);g.lineTo(hx,B);g.closePath();g.fillStyle=c>0?'#fbfcfe':'#eaf2f8';g.strokeStyle='#b4bfcc';g.lineWidth=10;g.fill();g.stroke();
 if(c>0){const h=ex+60*c;RR(h,T+430,34*c+4,330,14,'#c3ccd6','#98a5b3',5)}else{for(const y of[960,1300,1640]){g.fillStyle='#cfe2ef';g.strokeStyle='#a7c0d2';g.lineWidth=6;g.beginPath();g.moveTo(hx+24,y);g.lineTo(ex-26,y-8);g.lineTo(ex-26,y+124);g.lineTo(hx+24,y+116);g.closePath();g.fill();g.stroke()}}
 g.restore()}
const MAYO=['mayo',330,1012,250,.72],ICE1=['ice',600,1370,265,0,.12];
const open=(u,d=.42,s=.1)=>out(pr(u,s,s+d));
function ebag(x,y,h,o){pic('bag',x,y,h,o);g.save();g.translate(x,y);g.rotate(o.rot||0);const q=Math.max(.001,o.s);g.scale(q,q);tx('ECO',0,h*.16,h*.2,'#3c8a4a','Dela','center');g.restore()}
// エコバッグを差し出す
function thrust(u,t0,x=800,y=1610,h=560){const k=pr(u,t0,t0+.2);if(k<=0)return;const s=bk(k,2.6);if(k<1){g.save();g.globalAlpha=1-k;speed(u,.7);g.restore()}ebag(x+(1-k)*-120,y+(1-k)*60+Math.sin(u*5)*8,h,{s:lerp(.35,1,s),rot:.05+Math.sin(u*4)*.03})}
// レシート
function receipt(x,y,s,d,L,o={}){g.save();g.translate(x,y);g.rotate(o.rot||0);g.scale(s,s);g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=18;g.beginPath();g.moveTo(-170,-240);g.lineTo(170,-240);g.lineTo(170,240);for(let i=0;i<=10;i++)g.lineTo(170-i*34,i%2?240:222);g.closePath();g.fillStyle='#fff';g.fill();g.shadowBlur=0;tx('スーパー',0,-196,44,'#333','Noto','center');tx(d,0,-146,36,'#666','Noto','center');g.strokeStyle='#999';g.lineWidth=3;g.setLineDash([8,7]);g.beginPath();g.moveTo(-145,-116);g.lineTo(145,-116);g.moveTo(-145,130);g.lineTo(145,130);g.stroke();g.setLineDash([]);L.forEach((l,i)=>tx(l,-145,-68+i*62,38,'#222'));tx('合計',-145,170,38,'#333');g.fillStyle='#777';g.fillRect(40,156,105,26);if(o.tape){g.fillStyle='rgba(255,214,120,.75)';g.fillRect(-60,-268,120,46)}g.restore()}
const R5=['5月3日',['辛口カレー','ピーマン','たまご']],R8=['8月13日',['わさび','ブラック珈琲','そうめん']];
// ノートの見開き。cam=[中心x,中心y,倍率]、M=[文字,出た割合,強調]
const MEMO=[['去年の甘口カレー、','残ってた。'],['5月、辛口カレーと','ピーマン。'],['8月、わさびと','ブラック珈琲。'],['私の記憶、','8年前で止まってた。'],['今のケンタ、','覚え直す。']];
function page(cam,ks,o={}){g.fillStyle='#c79a63';g.fillRect(0,300,W,1620);for(let i=0;i<9;i++){g.fillStyle='rgba(110,65,20,.13)';g.fillRect(0,330+i*190,W,8)}g.save();g.beginPath();g.rect(0,300,W,1620);g.clip();g.translate(540,1230);g.scale(cam[2],cam[2]);g.rotate(-.018);g.translate(-cam[0],-cam[1]);
 g.shadowColor='rgba(0,0,0,.45)';g.shadowBlur=40;RR(0,0,1000,1960,16,'#fffdf2');g.shadowBlur=0;g.fillStyle='#e6dbb8';g.fillRect(0,0,44,1960);for(let i=0;i<18;i++){g.fillStyle='#8a7a55';g.beginPath();g.arc(22,60+i*108,10,0,7);g.fill()}g.strokeStyle='#c4d5e8';g.lineWidth=3;for(let i=0;i<11;i++){g.beginPath();g.moveTo(70,760+i*110);g.lineTo(960,760+i*110);g.stroke()}
 receipt(275,320,1.12,...R5,{rot:-.05,tape:1});receipt(725,330,1.12,...R8,{rot:.045,tape:1});
 g.textBaseline='alphabetic';g.textAlign='left';ks.forEach((k,m)=>{if(k<=0)return;const L=MEMO[m],n=L[0].length+L[1].length;let q=Math.ceil(k*n);L.forEach((l,i)=>{const y=742+(m*2+i)*110;g.font=`${m===4?96:80}px Klee`;const t=l.slice(0,Math.max(0,q));if(o.hot===m){g.fillStyle='rgba(255,226,80,.55)';g.fillRect(i?150:80,y-74,g.measureText(t).width+20,92)}g.fillStyle=m===4?'#c0281e':'#2a211b';g.fillText(t,i?160:90,y);q-=l.length})});g.restore();const F=g.createLinearGradient(0,300,0,760);F.addColorStop(0,'rgba(150,104,60,1)');F.addColorStop(.72,'rgba(150,104,60,.96)');F.addColorStop(1,'rgba(150,104,60,0)');g.fillStyle=F;g.fillRect(-60,280,1200,480)}
const camOf=(a,b,k)=>a.map((v,i)=>lerp(v,b[i],io(k)));
const C0=[500,520,.98],CM=m=>[490,640+m*215,1.1+.02*m];
const wr=(u)=>{const v=V[CI];return pr(TT,v.t,v.t+v.d*.92)};
// 虫眼鏡で見る母
function loupe(n,u,o){spr(n,u,o);g.fillStyle='#a8713f';g.fillRect(-60,1690,1200,300);g.fillStyle='#c98f58';g.fillRect(-60,1690,1200,20);const rx=430,ry=1690,rs=1.2;receipt(rx,ry,rs,...R8,{rot:-.05});const x=560+Math.sin(u*1.7)*120-60,y=1660+Math.sin(u*2.3)*60,r=190,z=1.55;g.save();g.lineCap='round';g.strokeStyle='#6b4120';g.lineWidth=46;g.beginPath();g.moveTo(x+r*.74,y+r*.74);g.lineTo(x+r*1.6,y+r*1.6);g.stroke();g.save();g.beginPath();g.arc(x,y,r,0,7);g.fillStyle='#f3ead8';g.fill();g.clip();g.translate(x,y);g.scale(z,z);g.translate(-x,-y);receipt(rx,ry,rs,...R8,{rot:-.05});g.restore();g.beginPath();g.arc(x,y,r,0,7);g.fillStyle='rgba(190,230,255,.18)';g.fill();g.strokeStyle='#d9a441';g.lineWidth=26;g.stroke();g.strokeStyle='rgba(255,255,255,.85)';g.lineWidth=12;g.beginPath();g.arc(x,y,r*.76,3.6,4.5);g.stroke();g.restore()}
// まな板と包丁
function cutting(u){g.save();g.fillStyle='#d8dee4';g.fillRect(0,1560,W,400);g.fillStyle='#f4f7fa';g.fillRect(0,1560,W,16);g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=26;RR(150,1620,780,230,34,'#e9c58c','#b98a4c',9);g.shadowBlur=0;g.strokeStyle='rgba(150,100,40,.35)';g.lineWidth=5;for(let i=0;i<4;i++){g.beginPath();g.moveTo(180,1660+i*48);g.quadraticCurveTo(540,1645+i*48,900,1664+i*48);g.stroke()}g.restore();
 pic('piman',400,1650,310,{rot:-1.25});const q=Math.abs(Math.sin(Math.max(0,u-.25)*11)),y=1450+q*-95;g.save();g.translate(590,y);g.shadowColor='rgba(0,0,0,.35)';g.shadowBlur=18;g.beginPath();g.moveTo(-60,60);g.lineTo(250,60);g.lineTo(250,190);g.lineTo(-10,190);g.quadraticCurveTo(-60,150,-60,60);g.closePath();g.fillStyle='#e8eef3';g.fill();g.strokeStyle='#8d9aa6';g.lineWidth=7;g.stroke();RR(250,62,210,66,22,'#4a2f1c','#2e1c10',6);for(const x of[300,360,420]){g.fillStyle='#d9dee3';g.beginPath();g.arc(x,95,8,0,7);g.fill()}g.restore()}
function book(u){const k=bk(pr(u,0,.32));g.save();g.translate(540,1330);g.rotate(-.12+.07*k);g.scale(Math.max(.01,k),Math.max(.01,k));g.shadowColor='rgba(0,0,0,.45)';g.shadowBlur=40;RR(-370,-480,740,960,18,'#d9654f');g.shadowBlur=0;g.fillStyle='#a8412f';g.fillRect(-370,-480,74,960);for(let i=0;i<12;i++)for(let j=0;j<8;j++){g.fillStyle='rgba(255,255,255,.13)';g.beginPath();g.arc(-250+j*84+(i%2)*42,-430+i*80,11,0,7);g.fill()}RR(-215,-330,500,300,14,'#fffdf2','#a8412f',6);g.fillStyle='#2a211b';g.textAlign='center';g.textBaseline='middle';g.font='118px Klee';g.fillText('レシピ',35,-180);pic('curry',45,220,250,{rot:-.05});g.restore()}
const C=[
// 0 帰省するたび冷蔵庫が空
[(u)=>{kit(u);fridge(open(u+.12,.5,0),[MAYO,ICE1],u+1);spr('yh',u+9,{x:830,h:900,y:1990,m:'trem'})},
 (u)=>{kit(1+u,{z:1.2});g.save();g.translate(540,1200);const z=1.12+.05*u;g.scale(z,z);g.translate(-470,-1200);fridge(1,[MAYO,ICE1],u+2);g.restore();slam('空っぽ',u-.05,1130,270,'#fff200','#1c3fa8',-.07)}],
// 1
[(u)=>{my(u);spr('ys',u,{h:1230,in:'up',m:'sway'})},
 (u)=>{burst('yel',u);const i=IM.full,k=bk(pr(u,0,.3)),w=1010*(1+.03*u);g.save();g.translate(540,1300);g.scale(Math.max(.01,k),Math.max(.01,k));g.drawImage(i,-w/2,-w*i.height/i.width/2-60,w,w*i.height/i.width);g.restore();kira(u,'#fff');spr('yl',u,{x:800,h:760,y:1980,in:'R',m:'hop'});sticker('ギッシリ',300,760,170,'#fff200','#d01010',-.08,u-.25)}],
// 2 甘口カレーを残した
[(u)=>{kit(u);spr('yt',u,{h:1180,x:640,in:'R',m:'sway',talk:say()});pic('curry',330,1690,430,{s:bk(pr(u,.1,.4)),rot:-.04});sticker('甘口',210,1440,130,'#fff','#c96a00',-.1,u-.4)}],
// 3
[(u)=>{kit(u);spr('ys',u,{h:1200,in:'up',m:'hop'});sticker('5月',250,860,230,'#fff200','#0c7a3e',-.1,u-.15)}],
// 4
[(u)=>{kit(u);fridge(open(u,.45,.55),[MAYO,ICE1],Math.max(0,u-.6))},
 (u)=>{kit(1+u);g.save();const z=1.06+.07*u;g.translate(540,1200);g.scale(z,z);g.translate(-480,-1200);fridge(1,[MAYO,ICE1],u+2);g.restore();if(u>.55)sticker('チーン…',540,1610,170,'#fff','#1b6a8f',-.05,u-.55)}],
// 5
[(u)=>{burst('red',u);speed(u);spr('yh',u,{h:1330,y:1990,in:'zoom',m:'shake',talk:say()});sticker('ビシッ',860,820,170,'#fff200','#d01010',.12,u-.3)}],
// 6
[(u)=>{kit(u,{x:.4});spr('ml',u,{x:430,h:1130,in:'L',m:'sway',talk:say()});thrust(u,.35)}],
// 7
[(u)=>{swirl(u,'#1b3a5c','#3d76a8');spr('yt',u,{x:360,h:1130,in:'L',m:'breath'});ebag(790,1500+Math.sin(u*4)*10,640,{s:bk(pr(u,.08,.35)),rot:.06});sticker('？',890,900,220,'#fff200','#1c3fa8',.12,u-.5)}],
// 8
[(u)=>{burst('blue',u);kira(u);slam('8月',u,1000,330,'#fff200','#d06a00',-.06);spr('ys',u,{h:760,y:1990,in:'up'})},
 (u)=>{kit(1+u,{tint:'#dff3ff'});fridge(open(u,.4,.02),[ICE1],Math.max(0,u-.1));if(u>.85)sticker('チーン…',420,1610,150,'#fff','#1b6a8f',-.05,u-.85)}],
// 9
[(u)=>{burst('pur',u);speed(u);spr('yh',u,{h:1230,in:'zoom',m:'trem',talk:say()});for(let i=0;i<1;i++){g.save();g.globalAlpha=clamp(1.3-u*1.1);pic('mayo',860,960-u*130,330,{rot:.7+u});g.restore()}},
 (u)=>{g.fillStyle='#cfeeff';g.fillRect(0,300,W,1620);const G=g.createLinearGradient(0,300,0,1920);G.addColorStop(0,'#5fb4e8');G.addColorStop(.6,'#d9f3ff');G.addColorStop(1,'#fff');g.fillStyle=G;g.fillRect(0,300,W,1620);for(const [x,h] of[[140,520],[880,640],[520,400]]){g.fillStyle='#eaf8ff';g.beginPath();g.moveTo(x-330,1560);g.lineTo(x-60,1560-h);g.lineTo(x+40,1560-h*.8);g.lineTo(x+330,1560);g.fill()}g.fillStyle='#fff';g.fillRect(0,1540,W,400);pic('ice',160,1660,340,{rot:-.05});pic('ice',930,1690,300,{rot:.06});spr('yh',u,{h:1080,y:1960,in:'pop',m:'trem',talk:say()});snow(u,90);slam('南極',u-.15,860,210,'#fff','#1b6a8f',-.06)}],
// 10
[(u)=>{kit(u,{x:.4});spr('ml',u,{x:430,h:1130,in:'L',m:'hop',talk:say()});thrust(u,.35);sticker('2回目',200,1000,130,'#fff','#c2187a',-.12,u-.6)}],
// 11
[(u)=>{kit(u,{tint:'#8d8fc0'});vig(.5);spr('yt',u,{h:1200,in:'zoom',m:'grow'});sticker('？',160,980,230,'#b26bff','#1a0635',-.15,u-.3)}],
// 12
[(u)=>{kit(u,{x:.4,z:1.1});receipt(540,1330,2.05*bk(pr(u,0,.28)),...R8,{rot:-.05+Math.sin(u*2)*.02})},
 (u)=>{swirl(u,'#3a2608','#7a5518');loupe('ms',u,{x:560,h:1080,y:1730,m:'breath'});sticker('ジーッ',250,860,170,'#fff200','#7a2a00',-.1,u-.25)}],
// 13
[(u)=>{swirl(u,'#3a2608','#7a5518');loupe('ms',u+2.4,{x:560,h:1100,y:1735,talk:say()})},
 (u)=>{burst('gold',u);spr('mi',u,{h:1180,in:'pop',talk:say()});kira(u,'#fff');sticker('キラーン',270,850,150,'#fff200','#d06a00',-.1,u-.1)}],
// 14
[(u)=>{burst('red',u);spr('yt',u,{h:1230,in:'zoom',m:'shake',talk:say()});sticker('ペシッ',850,860,170,'#fff200','#d01010',.12,u-.3)}],
// 15
[(u)=>{kit(u,{tint:'#4a5596'});shade(.1);snow(u,80);spr('ys',u,{h:1130,in:'up',m:'breath'});slam('年末',u-.1,850,240,'#fff','#d01010',-.06)}],
// 16
[(u)=>{kit(u,{tint:'#6a74ad'});fridge(open(u,.55,.35),[],Math.max(0,u-.5))},
 (u)=>{kit(1+u,{tint:'#4a5596'});g.save();const z=1.08+.1*u;g.translate(540,1200);g.scale(z,z);g.translate(-480,-1200);fridge(1,[],3);g.restore();vig(.55);if(u>.55)slam('無',u-.55,1230,620,'#fff','#1a1a2e',0)}],
// 17
[(u)=>{kit(u,{tint:'#5a64a0'});spr('ya',u,{h:1180,in:'up',m:'trem'});vig(.45)}],
// 18
[(u)=>{soft(u,'#3a2030','#8a4a4a');spr('ya',u,{h:1230,m:'grow',gd:1.4,talk:say()});vig(.45)},
 (u)=>{soft(1+u,'#26315f','#5a6ba8');spr('yt',u,{h:1290,m:'grow',gd:2,talk:say()});vig(.5)}],
// 19
[(u)=>{kit(u,{x:.4,tint:'#7f8ac0'});spr('mt',u,{h:1150,m:'breath',talk:say()});vig(.5)}],
// 20
[(u)=>{split(()=>{kit(u,{tint:'#8d98cc'});spr('yt',u+9,{x:270,h:900,free:1})},()=>{kit(u,{x:.9,tint:'#8d98cc'});spr('mt',u+9,{x:830,h:760,free:1})});if(u>.2)sticker('シーン…',540,800,140,'#cfd6ff','#1b2a6b',-.04,u-.2)},
 (u)=>{kit(u);spr('yt',u,{x:520,h:980,y:1600,in:'up',m:'sway'});cutting(u);sticker('トントン',850,1330,105,'#fff','#0c7a3e',.08,u-.45)}],
// 21
[(u)=>{kit(u,{blur:6});book(u)}],
// 22
[(u)=>{page(camOf(C0,[500,400,1.1],u/2.6),[])}],
// 23
[(u)=>{page(camOf([500,400,1.1],CM(0),u/1.3),[])}],
// 24-27
...[0,1,2,3].map(m=>[(u)=>{page(camOf(m?CM(m-1):CM(0),CM(m),pr(u,0,.4)),[0,1,2,3].map(i=>i<m?1:i===m?wr(u):0),{hot:m});const it=[['curry'],['curry','piman'],['wasabi','coffee'],[]][m];it.forEach((n,i)=>{const t=[.35,.6][i]+(m===1&&i?.7:0)+(m===2&&i?.6:0);pic(n,it.length>1?[290,790][i]:800,1690,n==='curry'?300:n==='wasabi'?380:320,{s:bk(pr(u,t,t+.28)),rot:i?.06:-.06})});if(m===3)vig(.28,'60,30,0')}]),
// 28 覚え直す
[(u)=>{const D=2.35;if(u<D){page(camOf(CM(3),[480,1530,1.3],pr(u,0,.5)),[1,1,1,1,wr(u)],{hot:4});vig(.3,'60,30,0')}else{soft(u,'#ffe2b8','#ffb98a');motes(u);spr('yc',u-D,{h:1230,in:'zoom',m:'sob'});tears(u,500,1330,.95)}}],
// 29
[(u)=>{burst('green',u);kira(u);slam('翌月',u,1100,330,'#fff200','#0c7a3e',-.06)},
 (u)=>{my(u);spr('ms',u,{h:1130,in:'R',m:'hop'});sticker('ピンポーン',300,850,150,'#fff200','#c2187a',-.08,u-.15)}],
// 30
[(u)=>{my(u,{blur:4});fridge(open(u,.45,.55),[MAYO,ICE1],Math.max(0,u-.6));},
 (u)=>{my(1+u,{blur:4});g.save();const z=1.06+.07*u;g.translate(540,1200);g.scale(z,z);g.translate(-480,-1200);fridge(1,[MAYO,ICE1],u+2);g.restore();if(u>.55)sticker('チーン…',540,1610,170,'#fff','#1b6a8f',-.05,u-.55)}],
// 31
[(u)=>{burst('pink',u);spr('mh',u,{h:1180,in:'zoom',m:'shake',talk:say()})}],
// 32
[(u)=>{my(u);spr('yl',u,{x:360,h:1180,in:'L',m:'sway',talk:say()});thrust(u,.35)}],
// 33
[(u)=>{const D=1.45;if(u<D){burst('red',u);if(u>.3)speed(u);spr(u<.33?'mh':'ml',u,{h:1230,y:1960,m:u<.33?'':'shake',talk:say()});sticker('ビシッ',860,830,180,'#fff200','#d01010',.12,u-.6)}else{const q=u-D;my(2+q,{tint:'#ffdca8'});motes(u);spr('yl',q,{x:290,h:1010,y:1960,m:'laugh',free:1,in:'L'});spr('ml',q,{x:790,h:900,y:1950,m:'laugh',free:1,in:'R'});}}]];
const CUTS=[];V.forEach((v,i)=>{const T=[v.s,...v.b.map(b=>v.t+b)],E=i+1<V.length?V[i+1].s:END;if(T.length!==C[i].length)console.error('cut mismatch',i,T.length,C[i].length);T.forEach((a,j)=>CUTS.push({i,j,a,b:j+1<T.length?T[j+1]:E}))});
const HARD=new Set(['5.0','9.1','14.0','16.1','31.0','33.0']);
const SLIDE=new Map([['3.0',1],['8.0',1],['11.0',-1],['15.0',1],['20.0',-1],['21.0',1],['29.0',1]]);
function draw(t){t=clamp(t,0,END-.001);TT=t;const c=CUTS.find(c=>t<c.b)||CUTS[CUTS.length-1],u=t-c.a,v=V[c.i];CI=c.i;g.setTransform(1,0,0,1,0,0);g.fillStyle='#000';g.fillRect(0,0,W,H);
 g.save();const id=c.i+'.'+c.j;let s=1+.05*(1-out(pr(u,0,.22)))+.016*Math.min(u,2.5),dx=0,dy=0;if(HARD.has(id)){const e=Math.exp(-u*7);dx=Math.sin(u*70)*26*e;dy=Math.cos(u*61)*18*e;s+=.05*e}g.translate(540+dx,1110+dy);g.scale(s,s);g.translate(-540,-1110);const sw=SLIDE.has(id)?out(pr(u,0,.24)):1;if(sw<1){const q=CUTS[CUTS.indexOf(c)-1],d=SLIDE.get(id);g.save();g.translate(-d*W*sw,0);C[q.i][q.j](q.b-q.a);g.restore();g.translate(d*W*(1-sw),0);g.beginPath();g.rect(0,300,W,1620);g.clip()}C[c.i][c.j](u);g.restore();
 if(HARD.has(id)&&u<.09){g.fillStyle=`rgba(255,255,255,${.8*(1-u/.09)})`;g.fillRect(0,300,W,1620)}
 // 帯
 const G=g.createLinearGradient(0,0,0,300);G.addColorStop(0,'#0b0d22');G.addColorStop(1,'#1c2350');g.fillStyle=G;g.fillRect(0,0,W,300);g.fillStyle='#ffd34d';g.fillRect(0,294,W,6);
 st('ちょこっと泣ける話',540,116,112,{c:'#fff',o:'#d8467f',w:.2,glow:'#ff6fa8'});st('〜 実家の冷蔵庫が空の理由 〜',540,232,70,{c:'#ffe58a',o:'#3a2a7a',w:.22});
 // 字幕
 const ls=v.cap.split('/')[c.j].split('\n'),mx=Math.max(...ls.map(l=>l.length)),sz=Math.min(122,Math.floor(1010/mx)),k=bk(pr(u,0,.15),2.6),z=lerp(.78,1,k);if(1){g.save();g.translate(540,ls.length>1?480:430);g.scale(z,z);ls.forEach((l,q)=>st(l,0,(q-(ls.length-1)/2)*sz*1.2,sz,{c:'#fff',o:v.c,w:.24,o2:'#fff'}));g.restore()}}
