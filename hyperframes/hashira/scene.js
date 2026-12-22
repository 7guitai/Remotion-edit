// 柱の線 — 1つの時刻 t だけから1フレームを描く。1cm = 10px（世界座標）、床が y=0。
const W=1080,H=1920;
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)), lerp=(a,b,k)=>a+(b-a)*k;
const io=k=>{k=clamp(k);return k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2}, out=k=>1-Math.pow(1-clamp(k),3);
const back=k=>{k=clamp(k);const c=1.7;return 1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2)};
const pr=(t,a,b)=>clamp((t-a)/(b-a)), win=(t,a,b,f=.25)=>Math.min(pr(t,a,a+f),1-pr(t,b-f,b));
const mix=(a,b,k)=>{const p=s=>[1,3,5].map(i=>parseInt(s.substr(i,2),16)),A=p(a),B=p(b);return `rgb(${A.map((v,i)=>Math.round(lerp(v,B[i],k))).join(',')})`};
function rng(s){return()=>{s=(s*16807)%2147483647;return s/2147483647}}
let cv,g,off,og,grain,beam,CAM={x:0,y:900,z:1};
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};

// ---------- 台詞 ----------
const N='#ffffff',M='#ffd9a0',B='#bfe6ff';
const L=[null,
[.15,N,'実家の柱に、/おかしな線を\n見つけた。'],[2.85,N,'背くらべの線なのに、/一年ごとに、/下がっている。'],
[6.6,N,'ぼくの誕生日になると、/母は鉛筆を\n持ってくる。'],[9.6,M,'動かない。/かかと、つけて。'],[12.1,N,'五歳。/108センチ。'],
[14.0,N,'八歳。/こっそり、\n背伸びをした。'],[16.5,M,'はい、かかと。'],[18.6,N,'十三歳。'],[19.55,B,'もう、いいって。'],[21.4,N,'この年だけ、/線がない。'],
[23.4,N,'十五歳。/母を、抜いた。'],[25.6,M,'あら。/見おろされちゃった。'],[27.6,N,'十八歳。/172センチ。/これが、最後の線。'],[31.7,N,'春、/ぼくは家を出た。'],
[34.0,N,'それから、帰るたびに、/母は言う。'],[36.3,M,'また、\n大きくなったねえ。'],[38.25,B,'もう伸びてないよ。'],[39.5,N,'毎年、笑って、/そう答えていた。'],
[42.9,N,'知らない線の横には、/母の字で、/日付があった。'],[46.4,N,'ぜんぶ、/ぼくの誕生日だった。'],[49.2,N,'ぼくが、\n大きくなったんじゃない。'],[51.1,N,'母が、/小さくなって\nいたんだ。'],
[54.0,B,'母さん、これ。'],[55.3,M,'だって、/柱がさみしそう\nだったから。'],[58.6,N,'鉛筆を、借りた。'],[60.4,B,'動かない。/かかと、つけて。'],
[62.5,N,'七十五歳。/……あれ。/去年より、高い。'],[65.9,B,'母さん。/背伸び、してるでしょ。'],[68.1,M,'……ばれた？']];
const END=71.2;

// ---------- カメラ ----------
const K=[ // t開始, t到着, x,y,z
[0,0,-2,1640,5.4],[.1,2.6,0,1622,5.8],[2.8,5.4,6,1562,6.5],[5.7,6.55,60,690,1.12],[6.6,9.3,120,720,1.12],[10.5,11.0,30,110,3.3],[11.55,12.0,50,960,2.3],
[13.55,14.05,60,790,1.15],[14.9,15.35,20,120,3.4],[16.3,16.7,170,1160,1.5],[18.0,18.5,70,1010,.92],[21.0,21.6,0,1440,3.0],[23.0,23.5,140,1340,1.3],[25.4,25.9,190,1400,1.6],
[27.2,27.7,90,1150,.82],[29.1,29.6,50,1590,2.1],[31.3,31.9,60,1150,.82],[33.5,34.1,110,1150,.82],[36.0,36.5,120,1425,1.4],[39.3,39.8,110,1190,.92],
[42.0,42.7,0,1590,5.4],[43.0,46.0,12,1545,7.0],[46.05,46.5,30,1230,1.02],[46.6,48.6,20,1290,1.22],[48.75,49.3,90,1130,.86],[51.0,53.3,110,1190,.94],[53.6,54.2,60,1390,1.35],[58.2,58.8,60,1290,1.05],
[60.3,60.8,-110,1235,.88],[61.9,62.4,-10,1440,2.1],[63.3,65.2,6,1462,3.2],[66.1,67.0,20,120,3.3],[67.95,68.3,-190,1400,1.48],[68.4,71.2,-195,1385,1.38]];
function cam(t){let c={x:K[0][2],y:K[0][3],z:K[0][4]};for(const k of K){if(t<k[0])break;const e=io(pr(t,k[0],Math.max(k[1],k[0]+.001)));c={x:lerp(c.x,k[2],e),y:lerp(c.y,k[3],e),z:Math.exp(lerp(Math.log(c.z),Math.log(k[4]),e))}}
 c.x+=Math.sin(t*.9)*4/c.z;c.y+=Math.sin(t*.63+1)*5/c.z;return c}
const X=x=>540+(x-CAM.x)*CAM.z, Y=y=>860-(y-CAM.y)*CAM.z;
function wt(c){c.setTransform(CAM.z,0,0,-CAM.z,540-CAM.x*CAM.z,860+CAM.y*CAM.z)}

// ---------- 年 ----------
const YR=[[0,2026],[5.7,2026],[6.6,1986],[13.5,1986],[14.0,1989],[18.0,1989],[18.5,1994],[22.9,1994],[23.4,1996],[27.1,1996],[27.6,1999],[33.4,1999],[34,2004],[39.74,2004],[39.76,2013],[40.54,2013],[40.56,2020],[41.29,2020],[41.31,2025],[42.2,2026],[46.1,2026],[46.35,2000],[46.75,2000],[48.2,2025],[49,2026],[49.6,1999],[50.9,1999],[53.2,2026],[99,2026]];
function year(t){for(let i=1;i<YR.length;i++)if(t<YR[i][0]){const a=YR[i-1],b=YR[i];return lerp(a[1],b[1],(t-a[0])/(b[0]-a[0]))}return 2026}
const momH=y=>{const P=[[1980,158],[1999,158],[2006,156.9],[2013,155.6],[2020,153.7],[2025,151.8],[2027,151.4]];for(let i=1;i<P.length;i++)if(y<=P[i][0])return lerp(P[i-1][1],P[i][1],clamp((y-P[i-1][0])/(P[i][0]-P[i-1][0])));return 151.4};

// ---------- 背景 ----------
function setup(){cv=document.getElementById('c');g=cv.getContext('2d');off=mk(W,H);og=off.getContext('2d');
 grain=mk(256,256);const x=grain.getContext('2d'),d=x.createImageData(256,256),r=rng(7);for(let i=0;i<d.data.length;i+=4){const v=110+r()*70;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}x.putImageData(d,0,0);
 beam=mk(300,420);const b=beam.getContext('2d');b.filter='blur(5px)';b.fillStyle='#fff';for(let i=0;i<2;i++)for(let j=0;j<3;j++){b.beginPath();const a=30+i*105,c=30+j*118;b.moveTo(a,c+30);b.lineTo(a+94,c);b.lineTo(a+94,c+106);b.lineTo(a,c+136);b.fill()}
 b.globalCompositeOperation='destination-out';const q=rng(33);b.filter='blur(4px)';for(let i=0;i<34;i++){b.globalAlpha=.55;b.beginPath();b.ellipse(150+q()*140,q()*190,12+q()*12,5+q()*4,q()*3,0,7);b.fill()}}
const era=y=>clamp((y-1986)/40);
function room(t,y){const e=era(y);g.setTransform(1,0,0,1,0,0);
 g.fillStyle=mix('#d9c39a','#cdc3b0',e);g.fillRect(0,0,W,H);wt(g);
 // 砂壁のむら
 const r=rng(5);for(let i=0;i<260;i++){const x=-800+r()*1600,yy=r()*2700,s=2+r()*5;g.fillStyle=i%2?'rgba(120,90,50,.13)':'rgba(255,250,230,.2)';g.beginPath();g.ellipse(x,yy,s,s*.5,r()*3,0,7);g.fill()}
 // 鴨居・床・巾木
 g.fillStyle='#6d4a2e';g.fillRect(-900,2060,1800,120);g.fillStyle='#5a3b24';g.fillRect(-900,2050,1800,14);
 g.fillStyle='#86592f';g.fillRect(-900,-900,1800,900);for(let i=0;i<14;i++){g.fillStyle=i%2?'rgba(60,34,14,.14)':'rgba(255,220,160,.07)';g.fillRect(-900+i*130,-900,128,900);g.fillStyle='rgba(50,28,12,.5)';g.fillRect(-900+i*130,-900,3,900)}
 g.fillStyle='#6b4528';g.fillRect(-900,0,1800,46);g.fillStyle='rgba(255,230,180,.25)';g.fillRect(-900,43,1800,4);
 // 左: 障子
 g.fillStyle='#5e3f27';g.fillRect(-800,46,470,2010);g.fillStyle=mix('#fff3d2','#f4efe2',e);g.fillRect(-780,330,425,1700);g.fillStyle='#7a5434';for(let i=0;i<5;i++)g.fillRect(-780+i*106-4,330,9,1700);for(let i=0;i<8;i++)g.fillRect(-780,330+i*243-4,425,9);g.fillStyle='#74502f';g.fillRect(-780,60,425,262);
 // 右: 電話台と物
 const fade=(a,f)=>{if(a>0){g.save();g.globalAlpha*=a;f();g.restore()}};
 g.fillStyle='rgba(60,35,10,.25)';g.fillRect(452,40,34,650);
 g.fillStyle='#7b5030';g.fillRect(420,650,330,34);g.fillStyle='#64401f';g.fillRect(440,46,290,604);g.fillStyle='#805532';g.fillRect(456,400,258,230);g.fillRect(456,150,258,230);g.fillStyle='#d8b06a';g.beginPath();g.arc(585,515,13,0,7);g.arc(585,265,13,0,7);g.fill();
 const p1=1-clamp((y-1994)/1.5),p3=clamp((y-2012)/2),p2=(1-p1)*(1-p3);
 fade(p1,()=>{g.fillStyle='#23211f';rr(g,470,684,220,70,24);g.beginPath();g.moveTo(500,740);g.lineTo(660,740);g.lineTo(640,810);g.lineTo(520,810);g.fill();rr(g,455,800,250,44,22);g.fillStyle='#efe6d2';g.beginPath();g.arc(580,755,38,0,7);g.fill();g.fillStyle='#23211f';for(let i=0;i<9;i++){g.beginPath();g.arc(580+26*Math.cos(i*.62),755+26*Math.sin(i*.62),5.5,0,7);g.fill()}});
 fade(p2,()=>{g.fillStyle='#e7e4dc';rr(g,480,684,200,60,14);g.fillStyle='#cfcac0';rr(g,500,700,60,190,18);g.fillStyle='#7ea2a0';rr(g,508,820,44,34,5)});
 fade(p3,()=>{g.fillStyle='#8a623c';g.fillRect(480,684,170,150);g.fillStyle='#f3ead8';g.fillRect(496,700,138,118);g.fillStyle='#c98d5c';g.beginPath();g.arc(545,765,20,0,7);g.arc(588,752,17,0,7);g.fill();g.fillStyle='#6c86a0';g.fillRect(526,700,40,46);g.fillStyle='#d9a441';g.fillRect(572,700,32,36)});
 // カレンダーと子どもの絵 → 手すり
 g.fillStyle='rgba(60,35,10,.22)';g.fillRect(306,1270,210,300);g.fillStyle='#fbf6ea';g.fillRect(296,1280,210,300);g.fillStyle=mix('#4c8a6b','#7a6ea0',e);g.fillRect(296,1440,210,140);g.fillStyle='#fff6d8';g.beginPath();g.moveTo(310,1450);g.lineTo(380,1545);g.lineTo(430,1480);g.lineTo(460,1520);g.lineTo(496,1450);g.fill();
 g.fillStyle='#b9a98d';for(let i=0;i<4;i++)for(let j=0;j<7;j++)g.fillRect(312+j*27,1410-i*32,15,12);g.fillStyle='#d2492f';g.beginPath();g.arc(373,1384,14,0,7);g.fill();
 fade(1-clamp((y-1992)/2),()=>{g.save();g.translate(-210,1330);g.rotate(.05);g.fillStyle='#fff';g.fillRect(-85,-70,170,140);g.lineWidth=7;g.lineCap='round';g.strokeStyle='#e2563b';g.beginPath();g.arc(-35,20,24,0,7);g.stroke();g.strokeStyle='#3d7ac2';g.beginPath();g.arc(38,8,18,0,7);g.stroke();g.strokeStyle='#e2563b';g.beginPath();g.moveTo(-35,-4);g.lineTo(-35,-52);g.stroke();g.strokeStyle='#3d7ac2';g.beginPath();g.moveTo(38,-10);g.lineTo(38,-48);g.stroke();g.restore()});
 fade(p3,()=>{g.fillStyle='rgba(60,35,10,.25)';g.fillRect(130,760,300,16);g.fillStyle='#c79a62';rr(g,120,772,300,30,15);g.fillStyle='#d9d4c8';g.fillRect(150,740,18,40);g.fillRect(370,740,18,40)});
 pillar(e)}
function rr(c,x,y,w,h,r){c.beginPath();c.roundRect(x,y,w,h,r);c.fill()}
function pillar(e){g.fillStyle='rgba(50,28,8,.3)';g.fillRect(75,0,26,2060);const G=g.createLinearGradient(-75,0,75,0);G.addColorStop(0,mix('#d8a669','#b98650',e));G.addColorStop(.5,mix('#cc965a','#a97443',e));G.addColorStop(1,mix('#a8733f','#86572e',e));g.fillStyle=G;g.fillRect(-75,0,150,2060);
 const r=rng(11);for(let i=0;i<22;i++){const x=-72+i*6.7,a=r()*9,p=r()*9,q=1+r()*4;g.strokeStyle=`rgba(${i%3?'92,52,20':'255,214,150'},${.12+r()*.18})`;g.lineWidth=.5+r()*1.5;g.beginPath();for(let y=0;y<=2060;y+=30){const xx=clamp(x+Math.sin(y/ (170+a*20)+p)*q+Math.sin(y/61+a)*.8,-74,74);y?g.lineTo(xx,y):g.moveTo(xx,y)}g.stroke()}
 for(const [x,y,s] of [[-38,1330,9],[40,820,12],[-30,420,10],[48,1880,11]]){for(let i=4;i>0;i--){g.strokeStyle=`rgba(80,42,14,${.18+.08*(4-i)})`;g.lineWidth=1.3;g.beginPath();g.ellipse(x,y,s*i*.33,s*i*.62,0,0,7);g.stroke()}}
 g.fillStyle='rgba(255,235,190,.35)';g.fillRect(-75,0,3,2060)}
// ---------- 線 ----------
const MK=[[5,108,1986,11.95],[8,126,1989,17.75],[15,162,1996,24.2],[18,172,1999,29.6]];
function wobble(c,x0,x1,y,k,col,w,s){const r=rng(s*97+3);c.strokeStyle=col;c.lineCap='round';const n=16;for(let p=0;p<2;p++){c.lineWidth=w*(p?.6:1);c.globalAlpha=p?.45:.9;c.beginPath();for(let i=0;i<=n;i++){if(i/n>k+1e-6)break;const xx=lerp(x0,x1,i/n),yy=y+(r()-.5)*w*.55;i?c.lineTo(xx,yy):c.moveTo(xx,yy)}c.stroke()}c.globalAlpha=1}
function txt(c,s,x,y,sz,col,font='Klee',al='left',rot=0){c.save();c.translate(x,y);c.scale(1,-1);c.rotate(rot);c.fillStyle=col;c.font=`${sz}px ${font}`;c.textAlign=al;c.textBaseline='middle';c.fillText(s,0,0);c.restore()}
const RED='#c22f1f',INK='#2c2119';
function marks(t,y){ // yは表示年。物語内で引く瞬間だけ進捗つき
 const past=t<5.9||t>30.5;
 for(const [a,h,yy,td] of MK){let k=(t<5.9)?1:clamp((t-td)/.42);if(k<=0)continue;wobble(g,-72,a>=15?30:58,h*10,k,INK,3.2,a);if(k>.7||t<5.9){g.globalAlpha=t<5.9?1:pr(t,td+.35,td+.6);txt(g,`${a}さい`,-68,h*10+17,a>=15?19:26,INK);if(a<15)txt(g,`${h}`,14,h*10+17,24,INK);else txt(g,`${h}`,-4,h*10+17,17,INK);g.globalAlpha=1}}
 // 13歳のすき間
 const m=win(t,21.5,23.1);if(m>0){g.globalAlpha=m*(.6+.4*Math.sin(t*7));g.setLineDash([9,8]);g.strokeStyle='#fff';g.lineWidth=3;g.beginPath();g.moveTo(-70,1440);g.lineTo(70,1440);g.stroke();g.setLineDash([]);g.globalAlpha=1}
 // 母の赤い線
 const vis=t<5.9?1:t>41.6?1:0;if(vis){const n=27;for(let i=0;i<n;i++){const yy=1999+i,h=momH(yy)*10,x=-66+i*5.0;let k=1;if(t<5.9)k=1;wobble(g,x,x+7.5,h,k,RED,1.5,i+40);
   if(t>2.95&&t<5.7){const u=1999+27*io(pr(t,3.0,5.2)),q=clamp(1-Math.abs(u-yy)/2.2);if(q>0){g.fillStyle=`rgba(255,70,30,${.45*q})`;g.beginPath();g.arc(x+4,h,4+5*q,0,7);g.fill()}}
   if(t>50.9&&t<53.6){const u=year(t);if(Math.abs(u-yy)<.7){g.fillStyle='rgba(255,90,50,.55)';g.beginPath();g.arc(x+4,h,9,0,7);g.fill()}}
   if(i%5==0){const up=i%2==0,s=yy<2019?`H${yy-1988}.11.3`:`R${yy-2018}.11.3`;const lit=t>43&&t<48.7?win(t,43.2+i*.13,99,.3):1;g.globalAlpha=(t>43&&t<48.7)?.35+.65*lit:.9;i<18?txt(g,s,x+9,h+4.2,8.4,'#a01e10'):txt(g,s,x-1,h-4.6,8.4,'#a01e10','Klee','right');g.globalAlpha=1}}}
 // 最後の線
 const k=clamp((t-63.0)/.5);if(k>0){wobble(g,-60,60,1560,k,'#1d4e89',2.6,77);g.globalAlpha=pr(t,63.4,63.7);txt(g,'母 75さい',-60,1578,24,'#1d4e89');g.globalAlpha=1}}

// ---------- 人 ----------
const SK={kid:'#f6c9a0',teen:'#efbd93',man:'#e5b189',mom:'#f7d0ae'};
const LOOK={
 k5:{hh:300,skin:SK.kid,top:'#f2c230',top2:'#e6a91f',bot:'#3f6fa8',shorts:1,hair:'#2b1d16',hs:'boy',sock:'#fff'},
 k8:{hh:300,skin:SK.kid,top:'#4d9bd0',stripe:'#fff',bot:'#8a6b45',shorts:1,hair:'#2b1d16',hs:'boy',sock:'#fff'},
 k13:{hh:300,skin:SK.teen,top:'#23262f',bot:'#23262f',gaku:1,hair:'#211713',hs:'teen',sock:'#f1f1f1',long:1},
 k15:{hh:300,skin:SK.teen,top:'#23262f',bot:'#23262f',gaku:1,hair:'#211713',hs:'teen',sock:'#f1f1f1',long:1},
 k18:{hh:296,skin:SK.teen,top:'#f4f1ea',bot:'#3a4256',shirt:1,hair:'#211713',hs:'teen',sock:'#ddd',long:1},
 a24:{hh:292,skin:SK.man,top:'#7d9a6a',bot:'#4a4b57',hair:'#231915',hs:'man',sock:'#444',long:1},
 a34:{hh:292,skin:SK.man,top:'#a5583f',bot:'#3e4552',hair:'#2a201b',hs:'man',sock:'#444',long:1},
 a45:{hh:292,skin:SK.man,top:'#2f4d6b',bot:'#4b4640',hair:'#352b27',hs:'man',sock:'#444',long:1,collar:1,old:1}};
function momLook(y){const e=clamp((y-1999)/25);return{hh:290,skin:SK.mom,top:mix(y<1998?'#d9695a':'#c2706a','#9a86ad',e),bot:mix('#53617f','#6a6470',e),skirt:1,apron:e<.62?1:0,hair:mix('#3a251b','#c9c4c0',clamp((y-2003)/20)),hs:'mom',sock:'#f6f1e8',wr:e}}
function limb(c,pts,w0,w1,col){c.strokeStyle=c.fillStyle=col;c.lineCap=c.lineJoin='round';const n=14;let P=[];for(let i=0;i<=n;i++){const u=i/n;const a=pts[0],b=pts[1],d=pts[2];P.push([(1-u)*(1-u)*a[0]+2*u*(1-u)*b[0]+u*u*d[0],(1-u)*(1-u)*a[1]+2*u*(1-u)*b[1]+u*u*d[1]])}for(let i=0;i<n;i++){c.lineWidth=lerp(w0,w1,i/n);c.beginPath();c.moveTo(...P[i]);c.lineTo(...P[i+1]);c.stroke()}}
function person(t,o){ // o: x,h(cm),lk,dir,tip,hl,hr(手の世界座標),eye,mouth,brow,look,a,walk,lean,pencil,bag
 if(o.a!==undefined&&o.a<=.01)return;const k=o.lk,c=og,h=o.h*10,hh=k.hh,d=o.dir||1,tip=(o.tip||0),lift=tip*46;
 c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,W,H);wt(c);c.translate(o.x,0);
 const br=Math.sin(t*2.1+o.x)*3,wk=o.walk||0,bob=o.walk!==undefined?Math.abs(Math.sin(wk))*16:0;
 const top=h+lift+bob*.6,neck=top-hh*.93,sh=neck-hh*.06+br*.4,hip=lerp(h*.45,h*.47,k.long||0)+lift+bob*.6,sw=(k.skirt?.108:.122)*h*(k.long?.9:1.06),lean=(o.lean||0)*d;
 const hx=lean*70;
 // 脚
 const lw=h*(k.long?.088:.082);
 for(const s of [-1,1]){const fx=s*h*.052+(o.walk!==undefined?Math.sin(wk+(s>0?Math.PI:0))*h*.11*d:0),fl=o.walk!==undefined?Math.max(0,Math.cos(wk+(s>0?Math.PI:0)))*46:0;const th=tip*.62,ax=d*(48-66*Math.cos(th)+72*Math.sin(th)),ay=66*Math.sin(th)+72*Math.cos(th)-4+fl;
  const hipx=s*h*.045,kx=(hipx+fx)/2+d*(fl*.7+6);
  if(!k.skirt){if(k.shorts){limb(c,[[hipx,hip],[kx,(hip+ay)/2],[fx+ax,ay]],lw*.72,lw*.56,k.skin);limb(c,[[hipx,hip+10],[lerp(hipx,kx,.5),hip-(hip-ay)*.22],[lerp(hipx,fx,.45),hip-(hip-ay)*.44]],lw*1.16,lw*1.12,k.bot)}else limb(c,[[hipx,hip],[kx,(hip+ay)/2],[fx+ax,ay-6]],lw*1.15,lw*.86,k.bot)}
  else limb(c,[[hipx,hip*.6],[kx,(hip*.6+ay)/2],[fx+ax,ay]],lw*.62,lw*.5,k.skin);
  // 足（横向き・つま先支点で回る）
  c.save();c.translate(fx+d*48,fl);c.scale(d,1);c.rotate(-th-(fl?.35*fl/46:0));c.fillStyle=k.sock;c.beginPath();c.moveTo(8,0);c.quadraticCurveTo(22,20,2,34);c.quadraticCurveTo(-34,46,-44,76);c.lineTo(-84,76);c.quadraticCurveTo(-96,30,-90,8);c.quadraticCurveTo(-88,0,-76,0);c.closePath();c.fill();c.fillStyle='rgba(90,70,60,.16)';c.fillRect(-88,60,46,7);c.restore()}
 if(k.skirt){const q=o.walk!==undefined?Math.sin(wk)*14:0;c.fillStyle=k.bot;c.beginPath();c.moveTo(-sw*.8,hip+40);c.lineTo(sw*.8,hip+40);c.quadraticCurveTo(sw*1.15,hip*.6,sw*1.1+q,h*.2+lift);c.quadraticCurveTo(0,h*.185+lift,-sw*1.1+q,h*.2+lift);c.quadraticCurveTo(-sw*1.15,hip*.6,-sw*.8,hip+40);c.fill()}
 // 後ろ髪
 const Cx=hx+(o.nod||0)*d*10,cy=top-hh*.5;
 if(k.hs==='mom'){c.fillStyle=k.hair;c.beginPath();c.ellipse(Cx-d*8,cy+hh*.03,hh*.455,hh*.47,0,0,7);c.fill();rr(c,Cx-d*8-hh*.44,cy-hh*.4,hh*.88,hh*.42,hh*.2)}
 // 手の位置と腕
 const uB=h*.205;const arm=(s,T)=>{let ua=uB;if(T&&!T.length)T=undefined;const S=[hx*.7+s*sw*.92,sh-34];let tx=T?T[0]-o.x:S[0]+s*h*.016+(o.walk!==undefined?Math.sin(wk+(s>0?0:Math.PI))*60*d:0),ty=T?T[1]:sh-ua*1.93;let dx=tx-S[0],dy=ty-S[1],D=Math.hypot(dx,dy);if(T)ua=clamp(D/1.72,uB*.42,uB);let mx=ua*1.96;if(D>mx){dx*=mx/D;dy*=mx/D;D=mx;tx=S[0]+dx;ty=S[1]+dy}
   const ph=Math.acos(clamp(D/(2*ua),-1,1)),an=Math.atan2(dy,dx),e1=[S[0]+ua*Math.cos(an+ph),S[1]+ua*Math.sin(an+ph)],e2=[S[0]+ua*Math.cos(an-ph),S[1]+ua*Math.sin(an-ph)],E=(T?(e1[1]<e2[1]?e1:e2):(e1[0]*s>e2[0]*s?e1:e2));
   const w=h*.052;c.lineCap=c.lineJoin='round';c.strokeStyle=k.skin;c.lineWidth=w*.8;c.beginPath();c.moveTo(...E);c.lineTo(tx,ty);c.stroke();
   c.fillStyle=k.skin;c.beginPath();c.ellipse(tx,ty,w*.5,w*.46,0,0,7);c.fill();
   if(o.pencil===s){c.save();c.translate(tx,ty);c.rotate(o.pa!==undefined?o.pa:Math.PI);c.fillStyle=o.pc||RED;c.fillRect(-30,-6,130,12);c.fillStyle='#f0d3a2';c.beginPath();c.moveTo(100,-6);c.lineTo(122,0);c.lineTo(100,6);c.fill();c.fillStyle=k.skin;c.beginPath();c.ellipse(8,3,20,13,0,0,7);c.fill();c.restore()}
   const col=k.shorts?k.top:k.top;c.strokeStyle=c.fillStyle=col;const f=k.shorts?.62:1;if(k.shorts){c.strokeStyle=k.skin;c.lineWidth=w*.84;c.beginPath();c.moveTo(...S);c.lineTo(...E);c.stroke();c.strokeStyle=col;c.lineWidth=w*1.35;c.beginPath();c.moveTo(...S);c.lineTo(lerp(S[0],E[0],f),lerp(S[1],E[1],f));c.stroke()}
   else{c.lineWidth=w*1.12;c.beginPath();c.moveTo(...S);c.lineTo(...E);c.lineTo(lerp(E[0],tx,.78),lerp(E[1],ty,.78));c.stroke()}};
 const front=o.front;if(!front){arm(-1,o.hl);arm(1,o.hr)}
 // 首と胴
 c.fillStyle=k.skin;c.fillRect(hx*.85-hh*.12,sh-20,hh*.24,hh*.28);c.fillStyle='rgba(120,60,30,.18)';c.fillRect(hx*.85-hh*.12,neck-4,hh*.24,hh*.1);
 c.fillStyle=k.top;c.beginPath();c.moveTo(hx*.8-hh*.14,sh+14);c.quadraticCurveTo(hx*.7-sw*.95,sh+4,hx*.7-sw*1.02,sh-50);c.quadraticCurveTo(-sw*.9,hip+80,-sw*.92,hip-6);c.quadraticCurveTo(0,hip-24,sw*.92,hip-6);c.quadraticCurveTo(sw*.9,hip+80,hx*.7+sw*1.02,sh-50);c.quadraticCurveTo(hx*.7+sw*.95,sh+4,hx*.8+hh*.14,sh+14);c.quadraticCurveTo(hx*.8,sh-16,hx*.8-hh*.14,sh+14);c.fill();
 if(k.stripe){c.save();c.clip();c.fillStyle=k.stripe;for(let y=hip-20;y<sh+20;y+=58)c.fillRect(-300,y,600,20);c.restore()}
 if(k.gaku){c.fillStyle='#d8b04c';for(let i=0;i<5;i++){c.beginPath();c.arc(lerp(hx*.7,0,i/5)+d*8,sh-50-i*(sh-hip-70)/5,8,0,7);c.fill()}c.fillStyle='#fff';c.fillRect(hx*.8-hh*.12,sh+4,hh*.24,7)}
 if(k.shirt){c.fillStyle='rgba(60,60,80,.25)';c.fillRect(d*6,hip,3,sh-hip-10);c.fillStyle='#fff';c.beginPath();c.moveTo(hx*.8-40,sh+22);c.lineTo(hx*.8,sh-22);c.lineTo(hx*.8+40,sh+22);c.lineTo(hx*.8+30,sh-46);c.lineTo(hx*.8,sh-18);c.lineTo(hx*.8-30,sh-46);c.fill()}
 if(k.collar){c.fillStyle='#e9e4d8';c.beginPath();c.moveTo(hx*.8-44,sh+20);c.lineTo(hx*.8,sh-34);c.lineTo(hx*.8+44,sh+20);c.lineTo(hx*.8,sh-6);c.fill()}
 if(k.apron>.02){c.save();c.globalAlpha=clamp(k.apron*1.6);c.fillStyle='#fbf3e0';c.beginPath();c.moveTo(-sw*.5,sh-90);c.lineTo(sw*.5,sh-90);c.lineTo(sw*.62,hip+50);c.lineTo(sw*.86,h*.27+lift);c.quadraticCurveTo(0,h*.25+lift,-sw*.86,h*.27+lift);c.lineTo(-sw*.62,hip+50);c.fill();c.strokeStyle='#fbf3e0';c.lineWidth=13;c.beginPath();c.moveTo(-sw*.46,sh-92);c.lineTo(-hh*.17,sh+8);c.moveTo(sw*.46,sh-92);c.lineTo(hh*.17,sh+8);c.stroke();c.fillStyle='#e9a15f';rr(c,-54,hip-96,108,76,12);c.restore()}
 else if(k.skirt){c.fillStyle='rgba(255,255,255,.25)';c.fillRect(d*4-2,hip,4,sh-hip-30)}
 if(front){arm(-1,o.hl);arm(1,o.hr)}
 // 顔
 const lk=(o.look===undefined?d*.8:o.look),fx=Cx+lk*hh*.085,rx=hh*.385,ry=hh*.44,ty=cy-hh*.02;
 c.fillStyle=k.skin;c.beginPath();c.ellipse(Cx,ty,rx,ry,0,0,7);c.fill();for(const s of[-1,1]){c.beginPath();c.ellipse(Cx+s*rx*.98-lk*8,ty-hh*.03,hh*.065,hh*.085,0,0,7);c.fill()}
 c.fillStyle='rgba(235,110,90,.28)';for(const s of[-1,1]){c.beginPath();c.ellipse(fx+s*hh*.215,ty-hh*.13,hh*.075,hh*.05,0,0,7);c.fill()}
 // 髪
 c.save();c.fillStyle=k.hair;const HR=Cx,ht=top;
 if(k.hs==='boy'){c.beginPath();c.moveTo(HR-rx*1.06,ty-hh*.02);c.bezierCurveTo(HR-rx*1.25,ht+4,HR-rx*.5,ht,HR,ht);c.bezierCurveTo(HR+rx*.5,ht,HR+rx*1.25,ht+4,HR+rx*1.06,ty-hh*.02);c.lineTo(HR+rx*.86,ty+hh*.13);const n=6;for(let i=0;i<=n;i++){const u=lerp(rx*.86,-rx*.86,i/n);c.lineTo(HR+u+lk*6,ty+hh*(i%2?.2:.11))}c.closePath();c.fill()}
 else if(k.hs==='teen'){c.beginPath();c.moveTo(HR-rx*1.08,ty+hh*.0);c.bezierCurveTo(HR-rx*1.3,ht-4,HR-rx*.7,ht-6,HR-rx*.4,ht-4);c.lineTo(HR-rx*.1,ht);c.lineTo(HR+rx*.2,ht-7);c.bezierCurveTo(HR+rx*.9,ht-6,HR+rx*1.3,ht-20,HR+rx*1.08,ty);c.lineTo(HR+rx*.88,ty+hh*.17);const n=5;for(let i=0;i<=n;i++){const u=lerp(rx*.8,-rx*.84,i/n);c.lineTo(HR+u+lk*8+(i%2?14*d:0),ty+hh*(i%2?.06:.24))}c.closePath();c.fill()}
 else if(k.hs==='man'){c.beginPath();c.moveTo(HR-rx*1.05,ty+hh*.02);c.bezierCurveTo(HR-rx*1.22,ht,HR-rx*.4,ht,HR,ht);c.bezierCurveTo(HR+rx*.6,ht,HR+rx*1.22,ht-6,HR+rx*1.05,ty+hh*.02);c.lineTo(HR+rx*.9,ty+hh*.2);c.quadraticCurveTo(HR+rx*.5,ty+hh*.31,HR+d*rx*.25,ty+hh*.29);c.quadraticCurveTo(HR-rx*.5,ty+hh*.22,HR-rx*.9,ty+hh*.17);c.closePath();c.fill();if(k.old){c.fillStyle='#8d8580';for(const s of[-1,1])rr(c,HR+s*rx*.98-9,ty+hh*.0,18,hh*.13,8)}}
 else{c.beginPath();c.moveTo(HR-rx*1.16,ty-hh*.16);c.bezierCurveTo(HR-rx*1.4,ht,HR-rx*.5,ht,HR,ht);c.bezierCurveTo(HR+rx*.5,ht,HR+rx*1.4,ht,HR+rx*1.16,ty-hh*.16);c.quadraticCurveTo(HR+rx*.98,ty+hh*.1,HR+rx*.7+lk*6,ty+hh*.2);c.quadraticCurveTo(HR+d*rx*.1,ty+hh*.2,HR-d*rx*.18,ty+hh*.33);c.quadraticCurveTo(HR-d*rx*.4,ty+hh*.14,HR-rx*.74+lk*6,ty+hh*.13);c.quadraticCurveTo(HR-rx*.98,ty+hh*.05,HR-rx*1.16,ty-hh*.16);c.fill();c.strokeStyle='rgba(255,255,255,.16)';c.lineWidth=9;c.beginPath();c.arc(HR,ty+hh*.06,rx*.92,1.9,2.6);c.stroke()}
 c.restore();
 // 目鼻口
 const ey=ty-hh*.005+(o.ey||0),ex=hh*.155,eye=o.eye||'open',bl=((t*.37+Math.abs(o.x)*.013)%1)>.965&&eye==='open';c.strokeStyle=c.fillStyle='#33211a';c.lineCap='round';c.lineWidth=hh*.024;
 for(const s of[-1,1]){const px=fx+s*ex*(s*lk<0?1:.9);c.beginPath();if(eye==='happy'){c.arc(px,ey-hh*.022,hh*.05,.35,Math.PI-.35);c.stroke()}else if(eye==='closed'||bl){c.moveTo(px-hh*.045,ey);c.quadraticCurveTo(px,ey-hh*.03,px+hh*.045,ey);c.stroke()}else{const q=eye==='wide'?1.25:1;const uy=(o.up||0)*7;c.ellipse(px+lk*3,ey+uy,hh*.03*q,hh*.042*q,0,0,7);c.fill();c.fillStyle='#fff';c.beginPath();c.arc(px+lk*3+hh*.01,ey+uy+hh*.016,hh*.011,0,7);c.fill();c.fillStyle='#33211a'}
  const by=ey+hh*(k.hs==='mom'?.095:.105)+(eye==='wide'?10:0),bt=(o.brow||0)*hh*.03;c.lineWidth=hh*.02;c.globalAlpha=.8;c.strokeStyle=k.wr>.6?'#8b7f7a':'#33211a';c.beginPath();c.moveTo(px-s*hh*.045,by+bt);c.quadraticCurveTo(px,by+hh*.018,px+s*hh*.055,by-bt*.6);c.stroke();c.globalAlpha=1;c.strokeStyle='#33211a';c.lineWidth=hh*.024}
 c.strokeStyle='rgba(150,80,50,.55)';c.lineWidth=hh*.017;c.beginPath();c.moveTo(fx+lk*8,ey-hh*.075);c.lineTo(fx+lk*14,ey-hh*.092);c.stroke();
 const my=ey-hh*.18,tk=o.talk?Math.abs(Math.sin(t*15))*.9+.1:0;c.strokeStyle='#7a2f24';c.fillStyle='#8a2f28';c.lineWidth=hh*.02;c.beginPath();const mo=o.mouth||'smile';
 if(tk){c.ellipse(fx+lk*6,my,hh*.05,hh*.012+hh*.036*tk,0,0,7);c.fill()}else if(mo==='grin'){c.moveTo(fx-hh*.085,my+hh*.02);c.quadraticCurveTo(fx,my-hh*.09,fx+hh*.085,my+hh*.02);c.closePath();c.fill()}else if(mo==='o'){c.ellipse(fx+lk*6,my,hh*.026,hh*.034,0,0,7);c.fill()}else if(mo==='flat'){c.moveTo(fx-hh*.04+lk*6,my);c.lineTo(fx+hh*.045+lk*6,my);c.stroke()}else if(mo==='sad'){c.moveTo(fx-hh*.05+lk*5,my-hh*.012);c.quadraticCurveTo(fx+lk*5,my+hh*.022,fx+hh*.05+lk*5,my-hh*.012);c.stroke()}else{c.moveTo(fx-hh*.06+lk*4,my+hh*.012);c.quadraticCurveTo(fx+lk*4,my-hh*.032,fx+hh*.06+lk*4,my+hh*.012);c.stroke()}
 if(k.wr>.35){c.globalAlpha=(k.wr-.35)*.95;c.strokeStyle='rgba(150,85,60,.8)';c.lineWidth=hh*.011;for(const s of[-1,1]){c.beginPath();c.moveTo(fx+s*hh*.12,my+hh*.075);c.quadraticCurveTo(fx+s*hh*.155,my+hh*.02,fx+s*hh*.13,my-hh*.03);c.stroke();for(const q of[-1,1]){c.beginPath();c.moveTo(fx+s*hh*.225,ey+q*3);c.lineTo(fx+s*hh*.265,ey+q*11);c.stroke()}}c.globalAlpha=1}
 if(o.tear){const q=o.tear;c.fillStyle='rgba(150,205,240,.95)';c.beginPath();c.ellipse(fx-lk*ex,ey-hh*.06-q*hh*.16,hh*.017,hh*.026,0,0,7);c.fill()}
 if(o.bag){c.fillStyle='#3a5a52';rr(c,d*sw*1.1-90,hip-250,180,230,26);c.strokeStyle='#2c443e';c.lineWidth=16;c.beginPath();c.moveTo(d*sw*1.1-50,hip-30);c.quadraticCurveTo(d*sw*1.1,hip+50,d*sw*1.1+50,hip-30);c.stroke()}
 // 光の当たり
 c.setTransform(1,0,0,1,0,0);c.globalCompositeOperation='source-atop';const sx=X(o.x),wz=h*.2*CAM.z,G=c.createLinearGradient(sx-wz,0,sx+wz,0);G.addColorStop(0,'rgba(255,226,160,.34)');G.addColorStop(.42,'rgba(255,226,160,0)');G.addColorStop(.55,'rgba(60,30,50,0)');G.addColorStop(1,'rgba(60,30,50,.3)');c.fillStyle=G;c.fillRect(0,0,W,H);c.globalCompositeOperation='source-over';
 // 壁の影 → 本体
 g.setTransform(1,0,0,1,0,0);const a=o.a===undefined?1:o.a;g.save();g.globalAlpha=a;g.shadowColor='rgba(50,24,10,.36)';g.shadowBlur=20*Math.min(CAM.z,2);g.shadowOffsetX=34*CAM.z;g.shadowOffsetY=10*CAM.z;g.drawImage(off,0,0);g.restore();wt(g)}
function ruler(x,y,a,w=230){g.globalAlpha=a;g.fillStyle='#e8cf8e';g.fillRect(x-w/2,y,w,16);g.fillStyle='rgba(90,60,20,.7)';for(let i=0;i<w/10;i++)g.fillRect(x-w/2+i*10,y,1.6,i%5?5:9);g.globalAlpha=1}

// ---------- 芝居 ----------
const talk=(t,i)=>t>L[i][0]&&t<L[i][0]+DUR[i]-.1;
const step=(t,a,b,x0,x1)=>{const k=io(pr(t,a,b));return{x:lerp(x0,x1,k),walk:(k>0&&k<1)?Math.abs(x1-x0)*k/62:undefined}};
function act(t){const y=year(t);let P=[];
 const mom=(o,yy=y)=>person(t,Object.assign({h:momH(yy),lk:momLook(yy),dir:-1,x:330},o));
 if(t>5.9&&t<13.8){const a=win(t,6.2,13.8,.3),s=step(t,6.4,8.0,-420,0),m=step(t,7.0,8.6,700,400),dr=t>8.8&&t<13.2;
  mom({a,...m,lean:.5*io(pr(t,8.6,9.3)),look:-1,up:-.7,talk:talk(t,4),eye:t>12.6?'happy':'open',pencil:-1,pa:Math.PI,hl:[lerp(m.x-160,lerp(195,165,out(pr(t,11.95,12.37))),io(pr(t,8.8,9.5))),lerp(760,1108,io(pr(t,8.8,9.5)))]});
  if(dr)ruler(20,1080,win(t,9.4,13.2));
  person(t,{a,...s,h:108,lk:LOOK.k5,dir:1,look:t<8?1:.1,eye:t>10.6&&t<12?'closed':t>12.6?'happy':'open',mouth:t>12.4?'grin':'smile',nod:0})}
 if(t>13.6&&t<18.3){const a=win(t,13.8,18.3,.3),tip=io(pr(t,14.95,15.5))*(1-out(pr(t,17.15,17.4))),j=tip>.9?Math.sin(t*31)*.035:0;
  mom({a,x:400,lean:.35,look:-1,up:-.5,talk:talk(t,7),eye:t>17.5?'happy':t>16.3?'open':'happy',brow:t>16.3&&t<17.4?-.2:0,pencil:-1,hl:[lerp(195,165,out(pr(t,17.75,18.1))),1290+tip*50]});ruler(20,1260+tip*46,win(t,14.2,18.2));
  person(t,{a,x:0,h:126,lk:LOOK.k8,look:.15+(t>16.4?.5:0),up:t>16.4?.8:0,tip:tip+j,eye:t>16.5&&t<17.5?'wide':'open',mouth:t>16.5&&t<17.4?'o':t>17.4?'grin':'flat'})}
 if(t>18&&t<23.2){const a=win(t,18.25,23.2,.3),w=step(t,20.0,21.2,-20,-760);
  mom({a:a*(1-pr(t,20.95,21.3)),x:340,look:-1,eye:t>20.9?'closed':'open',mouth:t>20?'sad':'smile',brow:t>20?1:0,pencil:-1,hl:[lerp(150,215,io(pr(t,19.7,20.6))),lerp(1240,860,io(pr(t,19.7,20.6)))]});
  person(t,{a,...w,h:148,lk:LOOK.k13,dir:-1,look:-1,talk:talk(t,9),eye:'open',mouth:'flat',brow:-1})}
 if(t>23&&t<27.4){const a=win(t,23.15,27.4,.3);const gr=out(pr(t,23.5,24.2));ruler(20,lerp(1540,1620,gr),win(t,23.4,25.2));
  mom({a,x:385,look:-1,up:lerp(-.2,1,gr),talk:talk(t,12),eye:t>25.4&&t<26.1?'wide':t>26.4?'happy':'open',pencil:-1,hl:[lerp(185,130,out(pr(t,24.2,24.6))),lerp(1640,1300,io(pr(t,25.0,25.5)))]});
  person(t,{a,x:0,h:lerp(154,162,gr),lk:LOOK.k15,look:t>24.6?.9:.2,up:t>24.6?-.9:0,mouth:t>24.5?'grin':'flat',eye:t>26?'happy':'open'})}
 if(t>27.2&&t<31.5){const a=win(t,27.35,31.5,.3),tp=io(pr(t,28.0,28.5))*(1-io(pr(t,30.6,31)));ruler(20,1720,win(t,28.2,30.8));
  mom({a,x:290,tip:tp*.95,look:-1,up:1,mouth:'smile',eye:t>30.6?'happy':'open',pencil:-1,hl:[lerp(185,130,out(pr(t,29.6,30.0))),lerp(1300,1744,tp)]});
  person(t,{a,x:0,h:172,lk:LOOK.k18,look:.2,mouth:'smile',eye:t>30.4?'happy':'open'})}
 if(t>31.3&&t<33.9){const a=win(t,31.45,33.9,.3),w=step(t,31.9,33.7,40,-820);mom({a,x:330,look:-1,eye:t>32.6?'happy':'open',brow:.8,hl:[lerp(300,190,io(pr(t,32,32.4))),lerp(800,1330+Math.sin(t*11)*20,io(pr(t,32,32.4)))]});
  person(t,{a,...w,h:172,lk:LOOK.k18,dir:-1,look:-1,bag:1,eye:'open'})}
 if(t>33.7&&t<42.2){const seg=t<39.75?0:t<40.55?1:t<41.3?2:3,yy=[2004,2013,2020,2025][seg],lk=[LOOK.a24,LOOK.a34,LOOK.a45,LOOK.a45][seg],a=(seg==0?pr(t,33.9,34.2):1)*(1-pr(t,41.9,42.2));
  const w=seg==0?step(t,34.0,35.6,-760,-90):{x:-90},tt=seg==0?talk(t,16):t>39.8+(seg-1)*.78&&t<40.2+(seg-1)*.78,rt=seg==0?talk(t,17):!tt;const pop=seg?1+.03*(1-out(pr(t,[0,39.75,40.55,41.3][seg],[0,40,40.8,41.55][seg]))):1;
  mom({a,x:330,look:-1,up:1,talk:tt,eye:'happy',lean:.25*era(yy),h:momH(yy)*pop,hl:t>36&&t<38?[lerp(200,60,io(pr(t,36.1,36.5))),1560+Math.sin(t*9)*18]:undefined},yy);
  person(t,{a,...w,h:172*pop,lk,dir:1,look:.9,up:-.8,talk:rt,eye:t>38&&!(rt&&seg==0)?'happy':'open',mouth:'smile',bag:seg==0&&t<36?1:0})}
 if(t>46.1&&t<49.1){const a=win(t,46.25,49.05,.25),yy=Math.floor(y),tk=t>46.75&&t<48.2?((t-46.75)*25/1.45)%1:1,H1=momH(yy)*10;
  mom({a,x:0,dir:1,look:.25,up:.9,eye:'open',mouth:'smile',lean:.1,pencil:1,pa:Math.PI,hr:[175-28*Math.sin(tk*3.14),H1+24]},yy);ruler(0,H1,a)}
 if(t>48.9&&t<53.75){const a=win(t,49.05,53.75,.3),yy=y;mom({a,x:300,look:-1,up:.7,eye:'happy',lean:.3*clamp((yy-1999)/27)},yy);const lk=yy<2006?LOOK.k18:yy<2014?LOOK.a24:yy<2020?LOOK.a34:LOOK.a45;person(t,{a,x:-120,h:172,lk,dir:1,look:.9,up:-.6,mouth:'smile'});
  g.globalAlpha=a*pr(t,49.3,49.7);g.setLineDash([16,12]);g.lineWidth=4;g.strokeStyle='#fff';g.beginPath();g.moveTo(-520,1722);g.lineTo(620,1722);g.stroke();g.strokeStyle='#ff6a4a';g.beginPath();g.moveTo(120,1580);g.lineTo(620,1580);g.stroke();g.setLineDash([]);
  if(yy>2003){const hh=momH(yy)*10;g.strokeStyle='#ff6a4a';g.lineWidth=6;g.beginPath();g.moveTo(500,1580);g.lineTo(500,hh+6);g.stroke();g.fillStyle='#ff6a4a';g.beginPath();g.moveTo(482,hh+20);g.lineTo(518,hh+20);g.lineTo(500,hh-6);g.fill()}g.globalAlpha=1}
 if(t>53.5&&t<58.4){const a=win(t,53.65,58.4,.3);mom({a,x:350,look:t<55.2?-1:-.4,up:t<55.2?.8:-.3,talk:talk(t,24),eye:t>57.3?'happy':'open',brow:.7,lean:.3});
  person(t,{a,x:-250,h:172,lk:LOOK.a45,look:t<55?.2:.9,up:-.7,talk:talk(t,23),mouth:t>56.8?'sad':'flat',brow:t>55?1:.4,eye:'open',tear:t>57.2?.02+pr(t,57.2,58.4):0,hr:t<56.6?[-14,1535]:undefined})}
 if(t>58.2&&t<72){const a=pr(t,58.35,58.65);const w=step(t,59.4,60.5,350,0),w2=step(t,59.3,60.4,-150,-440),tip=io(pr(t,61.5,62.3))*(1-out(pr(t,69.2,69.36))),j=tip>.9?Math.sin(t*29)*.04:0,H0=151.4;
  const giv=win(t,58.5,59.4,.3);
  person(t,{a,...w2,h:172,lk:LOOK.a45,dir:1,look:.9,up:t>65.9&&t<67.4?-1:-.5,talk:talk(t,26)||talk(t,28),eye:t>63.8&&t<65.6?'wide':t>67.5?'happy':'open',mouth:t>63.8&&t<65.7?'o':'smile',brow:.6,pencil:1,pa:0,pc:'#1d4e89',lean:.15,hr:[t<59.4?110:lerp(-230,lerp(-205,-155,out(pr(t,63.0,63.5))),io(pr(t,60.6,61.3))),t<59.4?1130:lerp(1100,1580,io(pr(t,60.6,61.3)))].slice(0,t>67.9?0:2)});
  if(t>61)ruler(0,H0*10+(t>62.4?46:tip*46),win(t,61.2,69.1));
  person(t,{a,...w,h:H0-tip*1.6,lk:momLook(2026),dir:t<59.4?-1:1,look:t<59.4?-1:t>69.1?-.8:t>67.9?0:t>64.6?1.3:-.1,up:t>69.1?.8:t>64.6?.5:0,tip:tip+j,talk:talk(t,29),eye:t>69.9?'happy':t>67.9&&t<69?'wide':t>62.4&&t<64.4?'closed':'open',mouth:t>69.2?'grin':t>62?'flat':'smile',hl:giv>0?[lerp(230,140,giv),1130]:undefined})}}

// ---------- 光・仕上げ・文字 ----------
const SW=[46.05,5.75,13.6,18.05,22.95,27.15,31.3,33.6,39.75,40.55,41.3,48.95,53.5,58.2];
function light(t,y){g.setTransform(1,0,0,1,0,0);let s=0;for(const a of SW)s+=a>39&&a<42?.7*win(t,a-.07,a+.13,.09):win(t,a-.1,a+.6,.3);const wx=-330+((t*6)%1)*0+Math.sin(t*.25)*30+(s?((t*3)%1)*500*s:0);
 g.save();g.globalCompositeOperation='soft-light';g.globalAlpha=.62;wt(g);g.scale(1,-1);g.drawImage(beam,wx+Math.sin(t*.8)*5,-1900,900,1350);g.restore();
 if(s>0){g.setTransform(1,0,0,1,0,0);g.fillStyle=`rgba(255,240,205,${.32*s})`;g.fillRect(0,0,W,H)}
 // 季節の色
 g.setTransform(1,0,0,1,0,0);const tone=t<5.8?['#ffb56b',.16]:t<31.4?['#ffc27a',.14]:t<33.8?['#ffc7d6',.2]:t<39.7?['#f0ecc4',.14]:t<42.3?['#cfd8ea',.16]:['#ffb56b',.18];g.globalCompositeOperation='multiply';g.globalAlpha=tone[1]*1.6;g.fillStyle=tone[0];g.fillRect(0,0,W,H);
 const V=g.createRadialGradient(540,820,500,540,900,1250);V.addColorStop(0,'rgba(60,30,20,0)');V.addColorStop(1,'rgba(60,30,20,.6)');g.globalAlpha=1;g.fillStyle=V;g.fillRect(0,0,W,H);
 g.globalCompositeOperation='overlay';g.globalAlpha=.16;const f=Math.floor(t*12);g.fillStyle=g.createPattern(grain,'repeat');g.setTransform(1,0,0,1,(f*71)%256-256,(f*37)%256-256);g.fillRect(0,0,W+256,H+256);
 g.globalCompositeOperation='screen';g.setTransform(1,0,0,1,0,0);const r=rng(21);for(let i=0;i<26;i++){const x=(r()*W+t*(8+r()*16))%W,yy=(r()*H-t*(10+r()*18)+H*9)%H;g.globalAlpha=.25+.25*Math.sin(t*1.3+i);g.fillStyle='#ffe9b8';g.beginPath();g.arc(x,yy,1.5+r()*3,0,7);g.fill()}
 g.globalCompositeOperation='source-over';g.globalAlpha=1}
function st(s,x,y,sz,col,font,al='center',w=.2,sc='rgba(38,20,12,.92)'){g.font=`${sz}px ${font}`;g.textAlign=al;g.textBaseline='middle';g.lineJoin='round';g.strokeStyle=sc;g.lineWidth=sz*w;g.strokeText(s,x,y);g.fillStyle=col;g.fillText(s,x,y)}
let DUR=[];
function hud(t){g.setTransform(1,0,0,1,0,0);const y=year(t);let a=t<5.7?0:win(t,5.8,42.3,.3);a=Math.max(a,win(t,46.2,48.8,.25),win(t,49.0,53.8,.3),win(t,58.6,67.4,.3));
 if(a>0){g.globalAlpha=a;const Yv=Math.round(y);st(String(Yv),70,215,132,'#fff','Mincho','left',.12);
  const kid=Yv-1981,mo=Yv-1951;st(`ぼく ${kid}歳`,76,322,48,B,'Maru','left',.2);st(`母 ${mo}歳`,330,322,48,M,'Maru','left',.2);g.globalAlpha=1}
 const q=win(t,50.6,53.75,.3);if(q>0){g.globalAlpha=q;st('172.0',345,1010,112,B,'Mincho','center',.14);st('ぼく',345,920,50,B,'Maru');st(momH(y).toFixed(1),760,1010,136,'#ffa68a','Mincho','center',.14);st('母',760,908,50,'#ffa68a','Maru');g.globalAlpha=1}}
function cap(t){for(let i=1;i<L.length;i++){const [s,c,tx]=L[i],d=DUR[i],nx=i<29?L[i+1][0]:END;if(t<s-.02||t>=Math.min(nx-.02,s+d+.55))continue;const ps=tx.split('/'),n=ps.map(p=>p.replace(/[\n、。…]/g,'').length+1.6),T=n.reduce((a,b)=>a+b);let u=s,j=0;for(;j<ps.length-1;j++){const e=u+d*n[j]/T;if(t<e)break;u=e}
  const ls=ps[j].replace(/。$/,'').split('\n'),k=pr(t,u,u+.16),z=lerp(.9,1,back(k)),big=t<5.7;g.setTransform(z,0,0,z,540,big?1400:1420);g.globalAlpha=clamp(k*2.5);const sz=ls.some(l=>l.length>10)?84:big?108:98;ls.forEach((l,q)=>st(l.replace(/、$/,''),0,(q-(ls.length-1)/2)*sz*1.26,sz,c,'Maru'));g.globalAlpha=1;g.setTransform(1,0,0,1,0,0)}}
function draw(t){t=clamp(t,0,END-.001);CAM=cam(t);const y=year(t);room(t,y);marks(t,y);act(t);light(t,y);hud(t);cap(t)}
