import {THREE,V,clamp,lerp,ss,eOut,eIn,C,put,A,P,Z,TM,ICE,INK,RED,BLU,WH,F,fonts,S,g,label,reg,mesh,rbox,mat,glass,floor,boom,smoke,look,mix3,kick,pop,O,tx,eq,button,run,rv,cam} from '/core.js';
await fonts('e＝2.718…結局、なに？天井ネイピア数1年で2倍半年ごとに今ある分の半分を足す増えた毎月日なんで止まる中身順に色分け元次薄く全部どこ使うコーヒー部屋との差縮み方式入れると出てくる機械f(x)回∞º→＋−×÷');
const U=1.1,CT=U/20,E=Math.E,EH=E*U,B0=.12,TX=1.45;
// ---- 2D helpers: projected points, fractions, a centred row of words and fractions
const sp=(x,y,z)=>{const p=V(x,y,z).project(cam);return[(p.x+1)*540,(1-p.y)*960]};
const wd=(s,sz)=>{g.save();g.font=F(sz);const w=g.measureText(s).width;g.restore();return w};
const frac=(a,b,x,y,sz,c,k=1)=>{if(k<=0)return;g.save();g.translate(x,y-sz*.34);g.scale(k,k);const n=sz*.62,w=Math.max(wd(a,n),wd(b,n))+sz*.12;g.fillStyle=O.dark||ICE;g.fillRect(-w/2-sz*.06,-sz*.09,w+sz*.12,sz*.18);g.fillStyle=c;g.fillRect(-w/2,-sz*.035,w,sz*.07);tx(a,0,-sz*.1,n,c);tx(b,0,sz*.1+n*.74,n,c);g.restore()};
const iw=([s,,sz])=>Array.isArray(s)?Math.max(wd(s[0],sz*.62),wd(s[1],sz*.62))+sz*.2:wd(s,sz);
const row=(items,y,o={})=>{const ws=items.map(iw),gp=items.map((q,i)=>i?q[2]*(o.gap??.1):0),W=ws.reduce((a,b)=>a+b,0)+gp.reduce((a,b)=>a+b,0),f=Math.min(1,(o.max||980)/W);let x=540-W*f/2;
 items.forEach(([s,c,sz,t0,dy=0],i)=>{x+=gp[i]*f;const w=ws[i]*f,k=t0==null?1:pop(O.t,t0);if(k>0){if(Array.isArray(s))frac(s[0],s[1],x+w/2,y+dy,sz*f,c,k);else tx(s,x+w/2,y+dy,sz*f,c,{k,max:3000})}x+=w})};
// ---- money: layers by how many times the growth has grown. L[k] after m of n steps = C(m,k)/n^k ; the limit is 1/k!
const KC=k=>k==0?'#eef3f6':k%2?RED:INK;
const lay=(n,m)=>{const L=[1];for(let k=1;k<=8;k++)L.push(n?L[k-1]*Math.max(0,m-k+1)/(k*n):L[k-1]/k);return L};
const LIM=lay(0,0),sum=L=>L.reduce((a,b)=>a+b,0),mixL=(a,b,q)=>a.map((v,i)=>lerp(v,b[i],q));
// smooth growth inside a step: the next step's coins slide in as f passes
const layF=(n,f)=>{const x=clamp(f)*n,m=Math.floor(x);if(m>=n)return lay(n,n);return mixL(lay(n,m),lay(n,m+1),x-m)};
// ---- coins
const CG=new THREE.CylinderGeometry(.42,.42,CT*.9,40);const coin=[...Array(200)].map(()=>reg(mesh(CG,mat(WH,{metalness:.25,roughness:.28,clearcoat:.6}))));let ci=0;
const pile=(x,y,z,a,c,o={})=>{const s=o.s||1,u=o.u||U,h=a*u,ct=CT*(u/U);let n=Math.floor(h/ct+1e-6);let r=h-n*ct;if(n==0)r=Math.max(r,ct*.07);const N=n+(r>ct*.04?1:0);
 for(let i=0;i<N;i++){const q=coin[ci++];if(!q)break;const th=i<n?1:r/ct;q.visible=true;q.scale.set(s,th*(u/U),s);q.position.set(x+(rv(i*3+ci)-.5)*.03*s,y+i*ct+th*ct/2,z+(rv(i*5+ci)-.5)*.03*s);q.rotation.y=i*.7;q.material.color.set(c)}return h};
const towerL=(x,L,y0=B0,o={})=>{let y=y0;L.forEach((a,k)=>{if(a>1e-5)y+=pile(x,y,o.z||0,a,KC(k),o)});return y};
// base plate, glass tube with 1 and 2 marks, the ceiling at e
const BASE=reg(mesh(rbox(1.25,B0,1.25,.2),mat(INK)));const TUBE=reg(mesh(new THREE.CylinderGeometry(.52,.52,EH,48,1,true),glass({opacity:.2})));TUBE.castShadow=false;
const RING=[1,2].map(()=>reg(mesh(new THREE.TorusGeometry(.53,.02,8,48).rotateX(Math.PI/2),mat(INK))));
const CEIL=reg(mesh(rbox(1.6,.12,1.6,.2),mat(INK,{roughness:.3})));
const stand=(x,o={})=>{BASE.visible=true;BASE.position.set(x,B0/2,0);if(o.tube!==0){TUBE.visible=true;TUBE.position.set(x,B0+EH/2,0);RING.forEach((r,i)=>{r.visible=true;r.position.set(x,B0+(i+1)*U,0)})}
 if(o.ceil!==0){CEIL.visible=true;CEIL.position.set(x,B0+EH+.06+(o.cy||0),0)}};
const marks=(x,a=1)=>{if(a<=0)return;[1,2].forEach(i=>{const[p,q]=sp(x-.62,B0+i*U,.5);tx(String(i),p-28,q+22,62,INK,{a})})};
// ---- the piggy bank with a one-year dial on its side
const PIG=reg(new THREE.Group());const pw=mat('#f4f9fb',{roughness:.28,clearcoat:.9}),pr=mat(RED,{roughness:.35}),pk=mat(INK);
{const b=mesh(new THREE.SphereGeometry(1,48,32),pw,PIG);b.scale.set(1.3,.92,.86);b.position.y=1.12;
 const sn=mesh(new THREE.CylinderGeometry(.34,.36,.3,40).rotateZ(Math.PI/2),pr,PIG);sn.position.set(-1.33,1.05,0);[-1,1].forEach(s=>{const n=mesh(new THREE.SphereGeometry(.06,12,10),pk,PIG);n.scale.set(.5,1.3,1);n.position.set(-1.48,1.05,s*.12)});
 [-1,1].forEach(s=>{const e=mesh(new THREE.SphereGeometry(.075,16,12),pk,PIG);e.position.set(-1.0,1.46,s*.46);const r=mesh(new THREE.ConeGeometry(.22,.42,24),pr,PIG);r.position.set(-.72,1.98,s*.36);r.rotation.set(s*.35,0,.35)});
 [[-.7,-1],[-.7,1],[.7,-1],[.7,1]].forEach(([x,s])=>{const l=mesh(new THREE.CylinderGeometry(.19,.21,.42,24),pw,PIG);l.position.set(x,.21,s*.42)});
 const tl=mesh(new THREE.TorusGeometry(.12,.035,8,24,Math.PI*1.5),pr,PIG);tl.position.set(1.33,1.3,0);tl.rotation.y=Math.PI/2;
 const sl=mesh(rbox(.62,.06,.14,.3),pk,PIG);sl.position.set(.1,2.04,0);
 const bd=mesh(new THREE.CylinderGeometry(.66,.66,.14,64).rotateX(Math.PI/2),pk,PIG);bd.position.set(.1,1.05,.82)}
const dc=document.createElement('canvas');dc.width=dc.height=512;const dx=dc.getContext('2d'),dtx=new THREE.CanvasTexture(dc);dtx.colorSpace=THREE.SRGBColorSpace;dtx.anisotropy=8;
const DIAL=new THREE.Mesh(new THREE.CircleGeometry(.6,64),new THREE.MeshBasicMaterial({map:dtx,toneMapped:false}));DIAL.position.set(.1,1.05,.895);PIG.add(DIAL);
let dk='';const dial=(n,f)=>{const key=n+'|'+Math.round(clamp(f)*500);if(key==dk)return;dk=key;const c=256;dx.clearRect(0,0,512,512);dx.fillStyle='#ffffff';dx.beginPath();dx.arc(c,c,250,0,7);dx.fill();
 if(f>0){dx.fillStyle=RED;dx.beginPath();dx.moveTo(c,c);dx.arc(c,c,238,-Math.PI/2,-Math.PI/2+Math.PI*2*clamp(f));dx.closePath();dx.fill()}
 if(n){dx.strokeStyle=INK;dx.lineWidth=n<=4?9:n<=12?6:1.3;for(let i=0;i<n;i++){const a=-Math.PI/2+i/n*Math.PI*2;dx.beginPath();dx.moveTo(c+Math.cos(a)*100,c+Math.sin(a)*100);dx.lineTo(c+Math.cos(a)*240,c+Math.sin(a)*240);dx.stroke()}}
 dx.strokeStyle=INK;dx.lineWidth=16;dx.beginPath();dx.arc(c,c,244,0,7);dx.stroke();dx.fillStyle='#ffffff';dx.beginPath();dx.arc(c,c,100,0,7);dx.fill();dx.lineWidth=8;dx.stroke();
 const s=n?n+'回':'∞';dx.fillStyle=INK;dx.textAlign='center';dx.textBaseline='middle';dx.font=F(n>=100?62:n?80:120);dx.fillText(s,c,c+6);dtx.needsUpdate=true};
const pig=(x,o={})=>{PIG.visible=true;PIG.position.set(x,o.y||0,o.z||0);PIG.rotation.set(0,o.r||0,o.rz||0)};
// ---- coffee, thermometer
const CUP=reg(new THREE.Group());{const w=mat('#f4f9fb',{roughness:.25,clearcoat:.9,side:THREE.DoubleSide});const c=mesh(new THREE.CylinderGeometry(.72,.56,1.15,56,1,true),w,CUP);c.position.y=.68;const b=mesh(new THREE.CylinderGeometry(.56,.56,.06,56),w,CUP);b.position.y=.12;
 const cf=mesh(new THREE.CircleGeometry(.69,56).rotateX(-Math.PI/2),mat(INK,{roughness:.15,clearcoat:1}),CUP);cf.position.y=1.12;const h=mesh(new THREE.TorusGeometry(.32,.075,14,32,Math.PI*1.1),w,CUP);h.position.set(.68,.72,0);h.rotation.z=-Math.PI*.55;
 const s=mesh(new THREE.CylinderGeometry(1.05,.9,.08,56),w,CUP);s.position.y=.04;const rim=mesh(new THREE.TorusGeometry(.72,.03,10,56).rotateX(Math.PI/2),w,CUP);rim.position.y=1.255}
const TH=reg(new THREE.Group());const yT=T=>.45+T*.026;{const t=mesh(new THREE.CylinderGeometry(.17,.17,2.9,32),glass({opacity:.25}),TH);t.position.y=1.75;t.castShadow=false;const bb=mesh(new THREE.SphereGeometry(.27,24,18),mat(BLU),TH);bb.position.y=.3;
 [0,20,40,60,80,100].forEach(T=>{const m=mesh(new THREE.BoxGeometry(.14,.025,.03),mat(INK),TH);m.position.set(-.24,yT(T),0)})}
TH.cold=mesh(new THREE.CylinderGeometry(.1,.1,1,20),mat(BLU),TH);TH.hot=mesh(new THREE.CylinderGeometry(.1,.1,1,20),mat(RED),TH);
const ROOM=reg(mesh(rbox(3.6,.05,.05,.4),mat(BLU)));
const thermo=(x,T)=>{TH.visible=true;TH.position.set(x,0,0);const y0=.3,y1=yT(20),y2=yT(T);TH.cold.scale.y=y1-y0;TH.cold.position.y=(y0+y1)/2;TH.hot.visible=y2>y1+.005;TH.hot.scale.y=Math.max(.001,y2-y1);TH.hot.position.y=(y1+y2)/2};
// a decay curve over the stacks
const CURVE=reg(mesh(new THREE.BufferGeometry(),mat(INK)));let ck=-1;
const curve=(x0,dx,h0,n,u)=>{const q=Math.round(u*60);if(q<2)return;CURVE.visible=true;if(q!=ck){ck=q;const pts=[];for(let i=0;i<=q;i++){const s=i/60*n;pts.push(V(x0+s*dx,B0+h0*Math.pow(.5,s)+.08,0))}CURVE.geometry.dispose();CURVE.geometry=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),q*3,.035,8)}};
// ---- next: the f machine
const MC=reg(new THREE.Group());{const b=mesh(rbox(2.3,1.7,1.4,.1),mat(INK,{roughness:.3,clearcoat:.8}),MC);b.position.y=.95;const l=label('f',1.25,WH,360);l.position.set(0,1.0,.71);MC.add(l);
 const fn=mesh(new THREE.CylinderGeometry(.55,.14,.6,40,1,true),mat(RED,{side:THREE.DoubleSide}),MC);fn.position.set(-.6,2.05,0);const ch=mesh(rbox(.9,.12,.6,.3),mat(RED),MC);ch.position.set(1.45,.55,0);ch.rotation.z=-.45;const ft=mesh(rbox(2.5,.12,1.6,.3),mat(RED),MC);ft.position.y=.06}
const mcw=(v,r)=>v.applyAxisAngle(V(0,1,0),r).add(V(-.3,0,0));const MB=[0,1].map(i=>reg(mesh(new THREE.SphereGeometry(.26,32,24),mat(i?RED:'#f4f9fb',{roughness:.25,clearcoat:.8}))));
// ---- people
const who=(i,p,yaw,pose,t,o={})=>put(i,p,yaw,pose,t,{s:.9,...o});
// ---- scenes
const STG=[1,2,4,12,52,365,0],ST0=.15,STD=.27;const stageL=t=>{const x=clamp((t-ST0)/STD,0,STG.length-1),i=Math.floor(x),j=Math.min(i+1,STG.length-1);const L=mixL(lay(STG[i],STG[i]),lay(STG[j],STG[j]),eOut(clamp((x-i)/.6)));return[L,STG[x-i>.3?j:i]]};
const HIT=ST0+STD*(STG.length-1)+.15;
const W0=[-.15,3.0,16.0],WL=[-.15,1.98,0];
const val=(x,top,s,c=RED,sz=96,side=0)=>{const[p,q]=sp(x+side*.62,top,0);tx(s,side?p+side*(wd(s,sz)/2+12):p,side?q+sz*.35:q-sz*.35,sz,c)};
const T1=A('box')+.15,T1e=P('box',1)+.35,H1=A('half')+.2,H1e=P('half',1)+.25,H2=A('half2')+.05,H2e=A('half2')+1.05;
const drop=(t,t0)=>{const u=clamp((t-t0)/.42);return(1-eOut(u))*2.2};
const XK=k=>(k-1)*1.08,XS=k=>XK(k);
const spread=(t,t0,back=null)=>{let y=B0;LIM.forEach((a,k)=>{if(k>6)return;const h=a*U;const u=back==null?eOut((t-t0-k*.12)/.55):1-eOut((t-back-(6-k)*.08)/.5);const lift=Math.sin(clamp(u)*Math.PI)*.9;pile(lerp(0,XK(k),u),lerp(y,B0,u)+lift,0,a,KC(k));y+=h})};
const SHOTS=[
['q',0,t=>{const[L,n]=stageL(t);pig(-1.05);dial(n,1);stand(TX,{cy:kick(t,HIT,.08)});towerL(TX,L);const f=t>HIT;who(0,V(.5,0,2.1),-.25,f?'cheer':'direct',t,{s:.82,side:-1,face:f?'shock':'smile'});
 const q=ss(0,2.9,t);look(mix3([.5,3.4,17.0],W0,q),WL,30)},t=>{const[L]=stageL(t);row([['e',RED,210],['＝',INK,170],['2.718…',INK,170]],330);tx('結局、なに？',540,500,130,INK);const v=sum(L);val(TX,B0+EH+.2,t>HIT?'2.718…':v.toFixed(2),RED,100)}],
['ans',A('ans')-.05,t=>{const u=t-A('ans');pig(-1.05);dial(0,1);stand(TX);towerL(TX,LIM);const q=eOut(u/1.6);look(mix3(W0,[2.6,4.2,9.2],q),mix3(WL,[1.3,2.75,0],q),30)},t=>{row([['天井',INK,140,A('ans')+.1],['＝',INK,140,A('ans')+.3],['e',RED,210,P('ans',0)+.9]],330);row([['ネイピア数',RED,150,P('ans',1)+.05]],500);const[p,q]=sp(TX,B0+EH+.12,.8);tx('2.718…',p,q-30,96,RED,{k:pop(t,A('ans')+.5)})}],
['box',A('box')-.05,t=>{const u=t-A('box'),f=ss(T1,T1e,t);pig(-1.05);dial(1,f);stand(TX,{ceil:0});const top=towerL(TX,[1]);if(t>T1e)pile(TX,top+drop(t,T1e),0,1,RED);who(0,V(.5,0,2.1),-.25,t>T1e+.4?'cheer':'point',t,{s:.82,side:-1});
 look([lerp(-.6,.2,ss(0,3,u)),2.3,lerp(15.6,16.4,ss(0,3,u))],[-.05,1.45,0],30)},t=>{tx('1年で',540,320,130,INK,{k:pop(t,A('box')+.05)});row([['中身',INK,150,P('box',1)],['×2',RED,210,P('box',1)+.2]],500);marks(TX);val(TX,B0+(t>T1e+.4?2:1)*U,t>T1e+.4?'2':'1',t>T1e+.4?RED:INK,110)}],
['half',A('half')-.05,t=>{const u=t-A('half'),f=.5*ss(H1,H1e,t);pig(-1.05);dial(2,f);stand(TX,{ceil:0});const top=towerL(TX,[1]);if(t>H1e)pile(TX,top+drop(t,H1e),0,.5,RED);
 look([lerp(1.2,.4,ss(0,2.8,u)),2.6,lerp(14.6,15.4,ss(0,2.8,u))],[0,1.4,0],30)},t=>{tx('半年ごとに',540,320,130,INK,{k:pop(t,A('half')+.05)});row([['1',INK,170,P('half',1)],['＋',INK,150,P('half',1)+.15],['0.5',RED,170,P('half',1)+.3],['＝',INK,150,H1e+.3],['1.5',INK,170,H1e+.45]],495);marks(TX);if(t>H1e+.3)val(TX,B0+1.5*U,'1.5',INK,100)}],
['half2',A('half2')-.05,t=>{const u=t-A('half2'),f=.5+.5*ss(H2,H2e,t);pig(-1.05);dial(2,f);stand(TX,{ceil:0});const top=towerL(TX,[1,.5]);if(t>H2e){const y=top+drop(t,H2e);const h=pile(TX,y,0,.5,RED);pile(TX,y+h,0,.25,INK)}
 const j=t>H2e+.45;const q=ss(H2e,Z('half2'),t);if(q<.25)who(0,V(.45,0,2.1),-.25,j?'cheer':'idle',t,{s:.82,face:j?'joy':'smile'});look(mix3([.6,2.6,15.2],[1.7,3.0,9.4],q),mix3([0,1.4,0],[1.1,2.05,0],q),30)},t=>{row([['1.5',INK,140,A('half2')+.05],['＋',INK,120,H2e],['0.5',RED,140,H2e+.1],['＋',INK,120,H2e+.2],['0.25',INK,140,H2e+.3]],300,{max:1000});row([['＝',INK,160,P('half2',1)],['2.25',RED,190,P('half2',1)+.12]],505);if(t>H2e+.5){const[p,q]=sp(TX-.55,B0+2.12*U,.3);tx('増えた分の',p-150,q-10,60,INK,{k:pop(t,H2e+.55)});tx('増えた分',p-150,q+58,60,INK,{k:pop(t,H2e+.6)})}}],
['more',A('more')-.05,t=>{const u=t-A('more'),M1=A('more')+.15,M1e=A('more')+1.15,M2=P('more',1)+.05,M2e=P('more',1)+.95;const two=t>M2-.05;const n=two?365:12,f=two?ss(M2,M2e,t):ss(M1,M1e,t);pig(-1.05);dial(n,f);stand(TX);towerL(TX,layF(n,f));
 const q=ss(0,3.6,u);look(mix3([-2.4,3.6,13.4],[2.6,3.5,10.8],q),mix3([-.2,1.9,0],[1.1,2.55,0],q),30)},t=>{row([['毎月',INK,130,A('more')+.05],['2.61',RED,180,P('more',0)+.85]],320);row([['毎日',INK,130,P('more',1)],['2.71',RED,180,P('more',1)+.85]],495);const two=t>P('more',1);const L=two?layF(365,ss(P('more',1)+.05,P('more',1)+.95,t)):layF(12,ss(A('more')+.15,A('more')+1.15,t));const v=sum(L);val(TX,B0+v*U,v.toFixed(2),RED,90,-1)}],
['how',A('how')-.05,t=>{const u=t-A('how');stand(TX-.4,{});towerL(TX-.4,lay(365,365));who(0,V(-.75,0,1.3),.25+.1*Math.sin(t*2),'shrug',t,{s:1.25,face:'sad'});look([lerp(-1.6,-.9,ss(0,3,u)),2.3,11.4],[.05,2.05,0],30)},t=>{tx('なんで',540,320,130,INK,{k:pop(t,A('how')+.05)});tx('天井で止まる？',540,500,150,RED,{k:pop(t,P('how',1)+.05)})}],
['p1',A('p1')-.05,t=>{const u=t-A('p1'),t0=P('p1',1)-.05;BASE.visible=false;if(t<t0)towerL(0,LIM);else spread(t,t0);const q=ss(0,2.7,u);look(mix3([0,2.4,13.2],[.75,3.2,15.2],q),mix3([0,1.45,0],[.75,.8,0],q),30)},t=>{tx('中身を',540,320,120,INK,{k:pop(t,A('p1')+.05)});row([['増えた順に',INK,130,P('p1',0)+.6],['色分け',RED,150,P('p1',1)]],495)}],
['p2',A('p2')-.05,t=>{const u=t-A('p2');spread(t,-99);look([lerp(-.5,.5,ss(0,3.4,u)),2.0,lerp(12.2,11.6,ss(0,3.4,u))],[0,.75,0],30)},t=>{const c1=P('p2',1);row([['1',INK,170,A('p2')+.05],['＋',INK,140,A('p2')+.7],['1',RED,170,A('p2')+.9],['＋',INK,140,c1+.4],[['1','2'],INK,180,c1+.9]],330);
 [[0,'1',A('p2')+.05,INK],[1,'1',A('p2')+.9,RED],[2,null,c1+.9,INK]].forEach(([k,s,t0,c])=>{const[p,q]=sp(XK(k),0,.75);if(s)tx(s,p,q+70,100,c,{k:pop(t,t0)});else frac('1','2',p,q+80,110,c,pop(t,t0))});
 if(t>A('p2')+1.2&&t<c1+.9){const[p,q]=sp(XK(1),B0+U,0);}}],
['p3',A('p3')-.05,t=>{const u=t-A('p3');spread(t,-99);const q=ss(0,3.4,u);look(mix3([1.5,2.0,11.6],[2.6,1.4,11],q),mix3([2.0,.55,0],[2.3,.35,0],q),30)},t=>{const c1=P('p3',1);row([['…',INK,140],['＋',INK,140],[['1','6'],RED,180,A('p3')+.2],['＋',INK,140,c1+.2],[['1','24'],INK,180,c1+.5]],330);
 [[2,'1','2',-9,INK],[3,'1','6',A('p3')+.2,RED],[4,'1','24',c1+.5,INK]].forEach(([k,a,b,t0,c])=>{const[p,q]=sp(XK(k),0,.75);frac(a,b,p,q+80,100,c,t0<0?1:pop(t,t0))})}],
['p4',A('p4')-.05,t=>{const u=t-A('p4');spread(t,-99);const q=ss(0,2.6,u);look(mix3([4.6,1.9,12.4],[5.3,1.6,11.4],q),mix3([4.32,.35,0],[4.32,.3,0],q),30)},t=>{tx('どんどん',540,320,130,INK,{k:pop(t,A('p4')+.05)});tx('薄くなる',540,500,170,RED,{k:pop(t,P('p4',0)+.6)});
 [[4,'1','24',-9,INK],[5,'1','120',A('p4')+.6,RED],[6,'1','720',P('p4',1),INK]].forEach(([k,a,b,t0,c])=>{const[p,q]=sp(XK(k),0,.6);frac(a,b,p,q+90,100,c,t0<0?1:pop(t,t0))})}],
['p5',A('p5')-.05,t=>{const u=t-A('p5'),bk=A('p5')+.1,land=bk+.08*6+.5;if(t<land)spread(t,0,bk);else towerL(0,LIM);stand(0,{tube:0,ceil:0});BASE.visible=t>bk+.3;if(t>P('p5',1)-.25){CEIL.visible=true;CEIL.position.set(0,B0+EH+.06+Math.max(0,1.6*(1-eOut((t-P('p5',1)+.25)/.35)))+kick(t,P('p5',1)+.1,.06),0)}
 if(t>P('p5',1)+.1)boom(t-P('p5',1)-.1,0,B0+EH+.1,0,{n:24,c:[RED,'#fff'],s:.5,v:.45});const q=ss(0,3.2,u);look(mix3([2.6,2.4,14.6],[0,2.3,14.2],q),mix3([1.2,1.1,0],[0,1.85,0],q),30)},t=>{row([['1',INK,130],['＋',INK,110],['1',RED,130],['＋',INK,110],[['1','2'],INK,140],['＋',INK,110],[['1','6'],RED,140],['＋',INK,110],['…',INK,130]],300,{gap:.06});row([['＝',INK,160,P('p5',1)],['2.718…',RED,170,P('p5',1)+.15]],515)}],
['use',A('use')-.05,t=>{const u=t-A('use');who(0,V(-.35,0,.6),.1,'akimbo',t,{s:1.3,face:'sad'});CUP.visible=true;CUP.position.set(1.05,0,.3);CUP.scale.setScalar(.6);smoke(t,1.05,.8,.3,{n:16,w:.4,h:1.6,s:.35,a:.6,life:1.6});look([lerp(.7,.3,ss(0,2.5,u)),2.1,10.4],[.3,1.9,0],30)},t=>{tx('で、eって',540,320,130,INK,{k:pop(t,A('use')+.1)});tx('どこで使う？',540,500,170,INK,{k:pop(t,P('use',1)+.05)})}],
['u1',A('u1')-.05,t=>{const u=t-A('u1'),c1=P('u1',1),T=20+60*Math.pow(.5,Math.max(0,t-c1-.1)/.6);CUP.visible=true;CUP.position.set(-.55,0,0);CUP.scale.setScalar(1.25);smoke(t,-.55,1.45,0,{n:22,w:.8,h:2.2,s:.6,a:.6*clamp((T-24)/40),life:1.7});thermo(1.55,T);ROOM.visible=true;ROOM.position.set(.3,yT(20),-.5);
 const q=ss(0,2.8,u);look(mix3([-.3,2.4,13.6],[.8,2.2,12.4],q),[.75,1.6,0],30)},t=>{const c1=P('u1',1),T=20+60*Math.pow(.5,Math.max(0,t-c1-.1)/.6),d=Math.round(T-20);row([['部屋との',INK,120,A('u1')+.1],['差',RED,160,c1]],320);if(t>c1)row([[d+'º',RED,190]],525);const[p,q]=sp(1.95,yT(T),0);if(t>c1)tx('差',p+60,q+10,76,RED);const[a,b]=sp(1.95,yT(20),0);tx('部屋',a+95,b+80,64,BLU,{k:pop(t,A('u1')+.5)})}],
['u2',A('u2')-.05,t=>{const u=t-A('u2'),c1=P('u2',1);const X0=-.45,DX=.95,h0=1.9;for(let i=0;i<4;i++){const s=clamp((t-A('u2')+.45-i*.22)/.25);if(s<=0)continue;pile(X0+i*DX,B0,0,h0/U*Math.pow(.5,i)*eOut(s),RED)}curve(X0,DX,h0,3,clamp((t-c1+.2)/.8));
 const q=ss(0,2.5,u);look(mix3([.4,2.5,13.6],[1.4,2.2,13.0],q),[.93,1.15,0],30)},t=>{const c1=P('u2',1);tx('縮み方の式',540,320,130,INK,{k:pop(t,A('u2')+.05)});if(t>c1-.1)row([['差',INK,150,c1-.1],['＝',INK,130,c1],['60',INK,150,c1+.05],['×',INK,130,c1+.1],['e',RED,200,c1+.15],['−t',RED,84,c1+.25,-100]],500,{gap:.06,max:900});
 ['60º','30º','15º','7.5º'].forEach((s,i)=>{const[p,q]=sp(-.45+i*.95,B0+1.9*Math.pow(.5,i)+.12,0);tx(s,p,q-26,64,INK,{k:pop(t,A('u2')-.25+i*.22)})})}],
['next',A('next')-.05,t=>{const u=t-A('next');MC.visible=true;MC.position.set(-.3,0,0);MC.rotation.y=-.25+.12*Math.sin(u*.9);const k=(u*.75)%1;const b0=MB[0],b1=MB[1];b0.visible=k<.5;b0.position.copy(mcw(V(-.6,2.9-2.2*eIn(k*2),0),MC.rotation.y));b1.visible=k>.45;const s=clamp((k-.45)/.55);b1.position.copy(mcw(V(1.3+.9*s,.75-.4*s,.1),MC.rotation.y));
 look([lerp(.2,-.4,ss(0,4.3,u)),2.4,lerp(11.9,11.2,ss(0,4.3,u))],[-.15,1.25,0],30)},t=>{row([['次は',INK,130,A('next')+.05],['f(x)',RED,210,A('next')+.2]],330);if(t<P('next',2)-.1)tx('入れると出てくる機械',540,495,110,INK,{k:pop(t,P('next',1))});else button(t,P('next',2),490);
 const u=t-A('next'),k=(u*.75)%1;if(k<.45&&MB[0].position.y>2.25){const p=sp(MB[0].position.x,MB[0].position.y,.3);tx('3',p[0],p[1]+22,64,INK,{halo:0})}else if(k>=.45){const p=sp(MB[1].position.x,MB[1].position.y,.3);tx('7',p[0],p[1]+22,64,WH,{halo:0})}}]
];
run(SHOTS,()=>{ci=0;S.fog.near=40;S.fog.far=110;CURVE.visible=false});
