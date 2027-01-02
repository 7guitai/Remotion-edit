export const FAST=[];
export default function(X){const {K,S1,S1base,S2,S2set,S3,S4,S5,S5base,S6,S6set,S7,SH,OV,L,C,END,lie,PR,LIE,CURL,Hh,PO,mixP,hookCam,lockerGuy,wallGuy,sideGuy,wallP,sideP,stars,puff,boom,text,g2,V,pal,MT}=X;const {THREE,cl,lerp,ss,out,back,spr,fall,shot,kick,W,H,cam}=K;const PI=Math.PI,sin=Math.sin,cos=Math.cos,abs=Math.abs;
const fast=(a,b)=>FAST.push([a,b]);
// 1 ---- hook
const tS=C('hook',3)-.02;
SH.hook=(t,S,E)=>{S1base();const g=S1.g;const q=ss(t,1.3,1.6);lockerGuy(g,t,{lh:[-.3-.05*q,.35+.35*q,.45+.1*q],rh:[.3+.08*q,.35+.45*q,.45+.1*q],head:[.18*sin(t*3),0,.14*sin(t*2.2)]}).face(t<.9?'grit':t<tS?'smile':'happy');
 S1.sg.visible=t>tS-.3;const y=lerp(4.2,2.42,fall(t,tS-.28,.28));S1.sg.position.set(0,y,.12);S1.sg.rotation.z=t>tS?.09*Math.exp(-(t-tS)*5)*cos((t-tS)*22)-.03:-.03;if(t>tS)puff(S1,t,tS,0,2.35,.25,12,1.2);
 S1.a.visible=S1.a2.visible=true;const x=lerp(3.4,1.35,ss(t,.9,2.0));S1.a.at(x,0,1.0,t<2?-1.5:-2.3,Hh).pose(t<2?PO.walk(t*9):PO.stand(t,{lh:[-.1,1.2,.3]})).face(t<2?'n':'shock');S1.a2.at(-1.45,0,1.1,2.5,Hh).pose(PO.point(t,.35,1.5,.5)).face('shock');shot(t,S,E,hookCam,.01,kick(t,tS,.05));return S1};
fast(tS-.28,tS+.05);
OV.hook=t=>{boom('ペタッ!',800,690,120,t,tS,.6,{rot:.12})};
// 2 ---- dark
const d1=C('dark',1)+.55,d2=C('dark',3);
SH.dark=(t,S,E)=>{if(t<d1+.12){S1base();lockerGuy(S1.g,t,{lh:[-.3,.6,.45],rh:[.3,.6,.45]}).face(t>C('dark',1)?'shock':'happy');const k=fall(t,d1-.32,.3);S1.door.rotation.y=lerp(-1.95,0,k);S1.sg.visible=true;S1.sg.position.set(0,2.42,.12);S1.sg.rotation.z=-.03;S1.a.visible=true;S1.a.at(-1.15,0,.75,2.6,Hh).pose({...PO.stand(t),rh:[.55,1.5,.45]}).face('n');shot(t,S,d1+.12,[[0,[.9,1.7,3.0],[0,1.5,0],42],[1,[.25,1.58,1.9],[0,1.52,0],42]],.01,kick(t,d1,.07));return S1}
 S2set('dark');S2.bx.set(.95,.96,.96);const k=ss(t,d2-.1,d2+.1);S2.ph.intensity=k*1.3;S2.ph.position.set(.35,.95,.15);const ki=abs(sin(t*13))*k;S2.g.at(0,.28,-.55,.75,.8).pose({...CURL,lf:[-.13,.08,.42+.13*ki],rf:[.13,.2+.1*ki,.42+.13*abs(sin(t*13+1.5))*k],head:[.1*sin(t*9)*k,0,0]}).face(k>.5?'grit':'n');const P=S2.bx.pl.dr;P.position.z=.0+.03*ki;shot(t,d1+.12,E,[[0,[2.5,.9,.1],[0,.72,-.42],38],[1,[2.1,.85,-.1],[0,.7,-.42],38]],.008,k*.006);return S2};
fast(d1-.3,d1+.05);
OV.dark=t=>{if(t>d1+.1&&t<d2){const k=1-ss(t,d2-.1,d2+.05);g2.save();g2.globalAlpha=k;g2.fillStyle='#04050a';g2.fillRect(0,0,W,H);const b=(t*1.1%1)<.08?.1:1;for(const x of[430,650]){g2.fillStyle='#fff';g2.beginPath();g2.ellipse(x+10*sin(t*6),800,62,78*b,0,0,7);g2.fill();g2.fillStyle='#111';g2.beginPath();g2.ellipse(x+34*sin(t*6),800,22,28*b,0,0,7);g2.fill()}g2.restore()}boom('バタン!',540,500,190,t,d1,.5);for(let i=0;i<4;i++)boom('ガン',[260,800,300,780][i],[520,620,1080,980][i],110,t,d2+.15+i*.3,.28,{rot:i%2?.15:-.15})};
// 3 ---- long
const l1=C('long',1)+.1,l2=C('long',2)+.05;
SH.long=(t,S,E)=>{S2set('box');const k=spr(t,l1,13,5),u=cl(k,0,1);const l=lerp(.95,2.12,k);S2.bx.set(l,.98,lerp(.96,1.0,u));const q=ss(t,l1,l1+.3);const g=S2.g;const b=t>l2+.35?.05*Math.exp(-(t-l2-.35)*6)*sin((t-l2)*26):0;
 const A=new THREE.Quaternion(),B=lie(g,0,0,0,[0,0,-1],[0,1,0]).quaternion.clone();g.scale.setScalar(lerp(.8,Hh,q));const up=t>l2?sin(cl((t-l2)/.4)*PI)*.22:0;g.position.set(0,lerp(.28,.36,q)+up+b+(t>l2+.3?.1:0),lerp(-.55,-.28,q));g.quaternion.copy(A.slerp(B,q));g.pose(mixP(CURL,{...LIE,lh:[-.5,1.5,.1],rh:[.5,1.5,.1]},q)).face(t<l1?'sad':t<l2?'happy':'smile');
 const f=out(t,l2+.05,.3);S2.fu.visible=S2.pi.visible=t>l2;S2.fu.scale.set(1,1,Math.max(.05,f));S2.fu.position.set(0,.33,-.05-1.0*f);S2.pi.position.set(0,lerp(1.1,.45,f),-1.8);puff(S2,t,l2+.3,0,.4,-1,8,.9);
 S2.w.visible=true;S2.w.at(lerp(-.1,-.95,q),0,lerp(.75,.6,q),PI-2.6*q,Hh).pose(t<l1?PO.push(t):PO.cheer(t)).face(t<l1?'grit':'happy');shot(t,S,E,[[0,[2.9,1.5,1.9],[0,.8,-.3],40],[.35,[3.1,1.9,2.4],[.05,.75,-.7],42],[1,[2.5,2.5,2.9],[.0,.62,-.95],42]],.012,kick(t,l1+.08,.05));return S2};
fast(l1,l1+.16);
OV.long=t=>{boom('ビヨーン!',560,480,150,t,l1,.75);const a=l1+.25;if(t>a){const k=out(t,a,.25);g2.save();g2.globalAlpha=cl((L.long.E-t)/.1);const p=q=>{const v=V(...q).project(cam);return[(v.x*.5+.5)*W,(-v.y*.5+.5)*H]};const A=p([.5,.05,0]),B=p([.5,.05,-2.12*k]);g2.lineCap='round';for(const[w,c]of[[22,'#0b0b10'],[10,'#ffe12e']]){g2.lineWidth=w;g2.strokeStyle=c;g2.beginPath();g2.moveTo(...A);g2.lineTo(...B);for(const q of[A,B]){g2.moveTo(q[0],q[1]-28);g2.lineTo(q[0],q[1]+28)}g2.stroke()}g2.restore()}};
// 4 ---- bump
const bp=[C('bump',1)-.25,C('bump',1)+.35,C('bump',2)+.1,C('bump',2)+.75];
SH.bump=(t,S,E)=>{S2set('box');S2.bx.set(2.12,.98,1.0);S2.w.visible=false;let n=-1;bp.forEach((a,i)=>{if(t>=a-.28)n=i});const a=bp[n]??S,sd=n%2?-1:1,k=n<0?0:fall(t,a-.28,.28);const r=n<0?0:lerp(-sd*.9*(n>0),sd*.9,k);const g=S2.g;const hitk=t>a&&n>=0?Math.exp(-(t-a)*7):0;
 lie(g,.0+.14*r,.50+.12*sin(k*PI)+.10*abs(r),-.26-.1*k,[0,0,-1],[sin(r),cos(r),0]).pose({...LIE,side:-.35*r,hip:[0,.8,0],lf:[-.12,.05+.2*k*(1-k)*4,.15*k],lh:[-.35-.2*hitk,1.0+.4*hitk,.2],rh:[.35+.2*hitk,1.0+.4*hitk,.2],bob:.0-.05*hitk}).face(n<0?'sleep':t<a?'sleep':n<2?'shock':'dead');
 if(n>=0)stars(S2,t,a,.32*sd,.85,-1.85,10,.45);shot(t,S,E,[[0,[2.3,1.9,.3],[0,.6,-1.25],42],[.5,[2.0,1.75,-.5],[.0,.62,-1.5],42],[1,[1.7,1.7,-.7],[.0,.66,-1.6],42]],.01,n>=0?kick(t,a,.06,.25):0);return S2};
bp.forEach(a=>fast(a-.2,a+.03));
OV.bump=t=>bp.forEach((a,i)=>boom(['ゴン!','ガン!','ゴン!','ゴンッ!'][i],[300,790,280,620][i],[560,480,620,470][i],[130,150,150,210][i],t,a,.5,{rot:i%2?.14:-.14}));
// 5 ---- round + fire test
const r1=C('round',1)-.5,r2=C('round',1)+.05;
SH.round=(t,S,E)=>{const on=t>r1;S2set(on?'shell':'box');S2.bx.set(2.12,.98,1.0);const g=S2.g;const d=on?0:1;if(on){const k=spr(t,r1,20,7);S2.sh.scale.set(1,lerp(.5,1,k),1);S2.in.intensity=1.5}lie(g,0,.5,-.22,[0,0,-1],[.3,1,0]).pose({...LIE,rh:t>r2?[.35,1.55,.1]:LIE.rh,lh:t>r2?[-.35,1.55,.1]:LIE.lh}).face(!on?'cry':t<r2+.1?'shock':'happy');
 if(t>r1-.25&&t<r1)S2.bx.scale.set(1,1-.3*fall(t,r1-.25,.25),1);else S2.bx.scale.set(1,1,1);puff(S2,t,r1,0,.5,-1,16,1.5,0xffffff,.6);
 const f=t>r2-.1;S2.w.visible=f;S2.bn.visible=f;if(f){const k=out(t,r2-.1,.25);S2.w.at(lerp(2.4,1.35,k),0,-2.45,-.85,Hh).pose({...PO.stand(t),rh:[.15,1.2,.55],lh:[-.1,1.1,.5]}).face('grit');const h=S2.w.localToWorld(S2.w.hR.clone());S2.bn.position.copy(h);S2.bn.rotation.y=-.85;const a=t>r2+.12?1:0;S2.fl.intensity=a*(1.6+.5*sin(t*50));S2.fl.position.set(.6,1.1,-1.7);if(a)for(let i=0;i<26;i++){const p=(t*3.2+i/26)%1;const q=V(h.x,h.y+.05,h.z+.1).lerp(V(.25,1.25+.3*sin(i*2.3),-1.45+.45*sin(i*4.1)),p);S2.P.put(q.x+.06*sin(i*9+t*30),q.y+.12*p*p,q.z,.14+.36*p,p<.35?0xffc830:p<.7?0xff7a10:0xe83a10,.85*(1-p*p),false)}}
 if(!f)shot(t,S,r2-.1,[[0,[2.2,1.8,.4],[0,.7,-1.2],42],[1,[2.9,2.0,1.6],[0,.75,-.95],42]],.012,kick(t,r1,.06));else shot(t,r2-.1,E,[[0,[3.4,2.0,2.2],[.3,.9,-1.2],42],[1,[2.8,1.8,1.5],[.25,.9,-1.3],42]],.012,.004);return S2};
fast(r1-.2,r1+.08);
OV.round=t=>{boom('ボンッ!',540,480,170,t,r1,.5);boom('燃えない!',560,430,140,t,C('round',2)+.1,1,{c:'#fff',ol2:'#ff5a1f'})};
// 6 ---- ten on the floor
const f1=C('full',1)-.05;
SH.full=(t,S,E)=>{S3.c.forEach((g,i)=>{const a=S+.08+i*.105;g.visible=t>a-.12;const k=fall(t,a-.14,.14),s=t>a?1+.18*Math.exp(-(t-a)*9)*sin((t-a)*30):1;g.position.y=lerp(3,0,k);g.scale.set(1/Math.sqrt(s),s,1/Math.sqrt(s));const[st,l]=S3.g[i];lie(st,l*(1.38*Hh),.3,0,[-l,0,0],[0,1,0]).pose({...LIE,head:[0,-.0,0]});if(t>f1)st.face(['smile','happy','sleep','sleep'][i%4]);puff(S3,t,a,g.position.x+l*1.1,.1,g.position.z,5,1.0,0xffffff,.4)});
 const q=t>f1;S3.h.visible=S3.sg.visible=q;S3.q.forEach((s,i)=>{s.visible=true;const x=[-.45,.5,0,-1.0,1.05,-.6,.65][i],z=[3.0,3.05,3.5,3.55,3.6,4.1,4.15][i];s.at(x+.03*sin(t*7+i),0,z,PI+.0,Hh*(1+.04*(i%3))).pose(i%2?PO.cheer(t*.8+i):{...PO.stand(t),rh:[.3,1.5,.4],lh:[-.3,1.4,.4]}).face(['cry','angry','shock','sad','cry','angry','shock'][i]);});S3.b.forEach((b,i)=>{b.position.set([-1.3,1.45,0][i],0,[3.1,3.2,2.9][i])});
 S3.q.forEach((s,i)=>{if(q)s.rotation.y=.25*sin(i*2)});
 if(!q){shot(t,S,f1,[[0,[.6,6.8,3.4],[0,0,-1.5],48],[1,[-.5,8.6,2.2],[0,0,-2.4],50]],.01);S3.q.forEach(s=>s.visible=false);S3.b.forEach(s=>s.visible=false)}else{const k=back(t,f1+.05,.25);S3.h.at(0,0,2.25,0,Hh).pose({...PO.lift(t,1.55)}).face('sad');S3.sg.position.set(0,1.62+.35*k,2.35);S3.sg.scale.setScalar(.3+.7*k);S3.q.forEach((s,i)=>s.rotation.y=PI+.2*sin(t*3+i));shot(t,f1,E,[[0,[1.2,3.1,6.9],[0,1.2,2.6],44],[1,[-.9,2.7,6.1],[0,1.25,2.6],44]],.012,kick(t,f1+.05,.04));S3.q.forEach((s,i)=>s.rotation.y=(i<3?PI*.0:PI*.0)+.35*sin(i*2.1+t*2))}return S3};
OV.full=t=>{const n=Math.min(10,Math.floor((t-L.full.S-.08)/.105)+1);if(n>0&&t<f1)text(`${n}人`,860,330,150,{c:'#ffe12e',f:'DG',sc:1+.1*(1-cl(((t-L.full.S-.08)%.105)/.1))})};
// 7 ---- stack
SH.stack=(t,S,E)=>{const n=13,ti=i=>S+.05+i*.108;let top=0;S4.c.forEach((g,i)=>{const a=ti(i),k=fall(t,a-.12,.12);g.visible=t>a-.12;g.scale.set(1,1,1);g.rotation.set(0,(i%2?.06:-.06),0);g.position.set(.05*sin(i*2.4),i*CHh+lerp(2.5,0,k),0);if(t>a)top=i+1});const y=lerp(1,13,cl((t-S)/(ti(12)-S)))*CHh;S4.mat.visible=false;S4.o.forEach((o,i)=>o.at([-1.5,1.4,-2.2,2.1][i],0,[1.6,1.9,.6,.8][i],[.6,-.6,1,-1][i],Hh).pose(PO.cheer(t+i*.3)).face('happy'));S4.g.visible=true;S4.g.at(0,top*CHh+.0+.18*abs(sin((t-S)*14)),-.6,0,Hh*1.1).pose(PO.cheer(t)).face('happy');const u=cl((t-S)/(E-S));shot(t,S,E,[[0,[3.0,1.3,6.5],[0,1.6,0],46],[.55,[2.8,y+.2,8.2],[0,y-.4,0],48],[1,[1.2,13*CHh+3.2,7.6],[0,12.2*CHh,0],50]],.02);return S4};
const CHh=1.15;fast(L.stack.S,L.stack.E);
OV.stack=t=>{const n=Math.max(1,Math.min(13,Math.floor((t-L.stack.S-.05)/.108)+1));text(`${n}段`,830,360,180,{c:'#ffe12e',f:'DG',sc:1+.12*(1-cl(((t-L.stack.S-.05)%.108)/.1))})};
// 8 ---- fall, then only two
const g1=C('fall',1)+.05,g2s=C('fall',2)-.05;
SH.fall=(t,S,E)=>{const Y=12*CHh;S4.o.forEach((o,i)=>o.at([-1.3,1.3,-2.3,2.3][i],0,[3.4,3.5,2.2,2.2][i],0,Hh).pose(PO.cheer(t+i)).face('shock'));const g=S4.g;g.visible=true;
 if(t<g2s){S4.mat.visible=false;S4.c.forEach((c,i)=>{c.visible=true;c.scale.set(1,1,1);c.rotation.set(0,i%2?.06:-.06,0);c.position.set(.05*sin(i*2.4)+.02*i*sin(t*2.4),i*CHh,0)});const r=ss(t,S+.35,g1);const u=Math.max(0,t-g1);const y=Y+.5-4.9*1.9*u*u;const z=lerp(-1.2,.5,r)+1.6*u;lie(g,S4.c[12].position.x+.0,y,z-.1,[0,0+.6*u*2,1],[sin(r*2.6+u*7),cos(r*2.6+u*7),0]).pose(t<g1?LIE:{...LIE,lh:[-.55,1.35,.3*sin(t*30)],rh:[.55,1.35,-.3*sin(t*30)],lf:[-.3,.1,.25*sin(t*26)],rf:[.3,.1,-.25*sin(t*26)]}).face(t<g1?'sleep':'shock');
  if(t<g1)shot(t,S,g1,[[0,[1.9,Y+1.5,3.6],[0,Y+.5,0],44],[1,[1.6,Y+1.9,4.3],[-.2,Y+.1,.5],46]],.02);else shot(t,g1,g2s,[[0,[.5,Y+3.4,2.3],[0,Y-1.5,1.2],56],[1,[.1,Y+4.0,1.7],[0,0,1.9],56]],.02);return S4}
 const k=t-g2s;S4.mat.visible=false;S4.c.forEach((c,i)=>{c.visible=true;if(i<2){const b=.06*Math.exp(-k*7)*sin(k*30);c.scale.set(1+b,1-b,1+b);c.rotation.set(0,0,0);c.position.set(0,i*CHh,0)}else{const a=Math.max(0,k-.02);c.position.set((i%2?1:-1)*a*16,i*CHh+a*9-a*a*14,-a*3);c.rotation.set(a*4,a*3,a*7*(i%2?-1:1));c.visible=a<.9}});
 g.at(.95,0,1.2,-.35,Hh).pose({...PO.stand(t),rh:[.3,1.3,.4],lh:[-.45,1.72,.1]}).face('dead');S4.o.forEach((o,i)=>o.visible=false);stars(S4,t%1.2,.0,.95,1.85,1.3,4,.35);shot(t,g2s,E,[[0,[1.6,2.2,8.4],[0,2.2,0],46],[.3,[1.2,1.7,6.8],[.2,1.3,0],44],[1,[-1.0,1.6,6.4],[.25,1.3,0],44]],.012,kick(t,g2s,.1));return S4};
fast(g1-.1,g2s+.45);
OV.fall=t=>{boom('ゴロン',330,560,120,t,g1-.35,.45,{c:'#fff'});boom('うわあああ',540,420,130,t,g1+.1,.8,{rot:.05});if(t>g2s+.3){const k=back(t,g2s+.35,.2);text('2段まで',300,420,128,{f:'DG',c:'#ffe12e',ol2:'#fff',sc:k,rot:-.07})}};
// 9 ---- step on the face
const s3=C('step',2),st=[C('step',1)+.35,s3+.15,s3+.62];
SH.step=(t,S,E)=>{S5base();S5.c['1,0'].g.bl.visible=S5.c['0,0'].g.bl.visible=false;const lo=S5.lo;wallGuy(lo,0,0,.40,[0,1,0],{head:[0,-.75-.25*0,0],lh:[-.3,.8,.1],rh:[.3,.8,.1]});lo.hats.night.visible=false;let sq=0;st.forEach(a=>{if(t>a)sq=Math.max(sq,Math.exp(-(t-a)*5))});lo.H.scale.set(1+.35*sq,1-.45*sq,1+.3*sq);lo.H.position.y-=0;lo.face(t<st[0]?'sleep':t<st[1]?'grit':'dead');S5.lad.visible=true;S5.lad.position.set(0,0,.42);S5.lad.rotation.x=-.06;
 const u=S5.up;const ph=cl((t-S-.25)/(st[0]-S-.25));const y=lerp(1.55,.98,ph);let ft=0;st.forEach(a=>{ft+=t>a-.2&&t<a?sin((t-a+.2)/.2*PI):0});u.at(0,y-.0,.62,PI,Hh).pose({hip:[0,.72,-.02],lean:.12,lh:[-.2,1.35,.16],rh:[.2,1.35+.1*sin(t*8),.16],lf:[-.1,-.02+.25*ft,.0],rf:[.1,.3,.14],el:[0,-1,-.4]}).face('n');u.H.rotation.y=.9+.3*sin(t*3);
 st.forEach(a=>stars(S5,t,a,0,.85,.75,8,.5));shot(t,S,E,[[0,[1.5,1.9,4.7],[0,1.25,0],48],[.5,[1.3,1.5,4.2],[0,1.0,.2],48],[1,[.8,1.3,3.1],[0,.72,.3],46]],.01,st.reduce((q,a)=>q+kick(t,a,.05),0));return S5};
OV.step=t=>st.forEach((a,i)=>boom(['ムギュ','ムギュッ!','グリグリ'][i],[280,720,300][i],[980,800,760][i],[110,150,140][i],t,a,.55,{rot:i%2?.14:-.14}));
// 10 --- ladder to the side
const k1=C('ladder',1);
SH.ladder=(t,S,E)=>{S5base();S5.c['1,0'].g.bl.visible=S5.c['0,0'].g.bl.visible=false;const k=spr(t,k1-.05,16,7);S5.lad.visible=true;S5.lad.position.set(lerp(0,.84,k),0,.3);S5.lad.rotation.set(-.05,0,t<k1?0:.1*Math.exp(-(t-k1)*6)*sin((t-k1)*22));wallP(S5.lo,0,0,.32,{head:[0,-1.45,.15*sin(t*4)]}).face(t<k1?'dead':'smile');S5.lo.hats.night.visible=false;const p=ss(t,k1+.25,E-.1);if(t<k1+.1){S5.up.at(-.62,0,1.0,.9,Hh).pose({...PO.push(t)}).face('grit')}else S5.up.at(.84,lerp(1.3,.1,p),.55,PI,Hh).pose({hip:[0,.74,0],lh:[-.2,1.3+.1*sin(t*16),.18],rh:[.2,1.3-.1*sin(t*16),.18],lf:[-.1,.1+.12*sin(t*16),.05],rf:[.1,.1-.12*sin(t*16),.05]}).face('happy');shot(t,S,E,[[0,[-1.3,1.5,4.6],[.05,.85,0],44],[1,[1.3,1.6,4.6],[.35,.85,0],44]],.012,kick(t,k1+.1,.05));return S5};
fast(k1-.05,k1+.12);
OV.ladder=t=>boom('カチャン!',560,420,140,t,k1+.05,.6);
// 11 --- alarm
const a2=C('alarm',1)-.25,a3=C('alarm',2)-.05;
SH.alarm=(t,S,E)=>{const on=t>a2;S6set(q=>on?.9:.25);S6.p1.intensity=S6.p2.intensity=on?5:2;S6.ck.visible=true;const j=on?.05*sin(t*70):0;S6.ck.position.set(-.52+j,1.95+abs(j),.35);S6.ck.rotation.z=j*4;S6.ck.scale.setScalar(on?1.2:1);S6.g.forEach((q,i)=>{const me=q.l<0&&q.r==1&&q.i==0;const a=me?9e9:a3+.05*i*.6+.02;const k=back(t,a,.2);const f=t>a;(f?sideP(q,.1+.5*k,{head:[.25*sin(t*9+i),-1.45,0],lh:[-.34,1.5+.05*sin(t*20+i),.1],rh:[.34,1.5,.1]}):sideGuy(q,.05,[0,1,0])).face(f?['angry','shock','angry','cry'][i%4]:'sleep')});if(on)for(let k=0;k<3;k++){const u=((t-a2)*2.2+k/3)%1;for(let i=0;i<20;i++){const r=.25+u*1.1,q=i/20*6.28;S6.P.put(S6.ck.position.x+cos(q)*r,1.95+sin(q)*r,.45,.09,0xff5a3a,.8*(1-u))}}
 shot(t,S,E,[[0,[.25,1.9,1.55],[-.5,1.75,.1],46],[.42,[.1,1.7,2.1],[-.2,1.6,-.6],50],[1,[0,1.45,3.1],[0,1.38,-2.5],52]],.01,on?.006+kick(t,a3,.05):0);return S6};
fast(a3-.02,a3+.1);
OV.alarm=t=>{boom('ジリリリリ!!',560,430,150,t,a2,a3-a2,{rot:-.06});boom('うるさい!',560,400,170,t,a3+.1,.75,{c:'#fff',ol2:'#ff3b2a',rot:.05})};
// 12 --- light
const m1=C('light',1),m2=C('light',2);
SH.light=(t,S,E)=>{S2set('shell');S2.sh.scale.set(1,1,1);S2.env.visible=true;const k=ss(t,m1-.1,m2+.8),w=ss(t,m2+.1,m2+.5);S2.D.intensity=.12+1.5*k;S2.H.intensity=.16+.75*k;S2.background.setRGB(.02+.85*k,.03+.5*k,.1+.05*k);S2.in.intensity=3.6*k;S2.in.color.setHSL(.09,.9-.5*k,.55+.2*k);S2.sh.lm.material.color.setRGB(.08+2.2*k,.07+1.8*k,.1+1.2*k);S2.ph.intensity=.7*(1-k);S2.ph.position.set(1.2,1.6,-.4);S2.sh.bl.rotation.z=t;
 lie(S2.g,0,.5,-.24,[0,0,-1],[.55,1,0]).pose({...LIE,lh:lerpA([-.25,.82,.1],[-.5,1.6,.15],w),rh:lerpA([.25,.82,.1],[.5,1.6,.15],w)}).face(w>.3?'happy':t>m1+.45?'n':'sleep');for(let i=0;i<26;i++)S2.P.put(-.3+.8*((i*.37)%1),.5+.65*((i*.61+t*.07)%1),-.3-1.6*((i*.27)%1),.04,0xffe0a0,.9*k);shot(t,S,E,[[0,[1.9,1.55,-.1],[0,.75,-1.5],42],[1,[2.5,1.9,.9],[0,.75,-1.25],42]],.008);return S2};
const lerpA=(a,b,k)=>a.map((v,i)=>lerp(v,b[i],k));
OV.light=t=>{if(t<m1)boom('シーン…',540,430,110,t,L.light.S+.1,1.0,{c:'#cfe0ff',ol2:'transparent',rot:0})};
// 13 --- air
const q1=C('air',1),q2=C('air',2);
SH.air=(t,S,E)=>{S2set('shell');S2.sh.scale.set(1,1,1);S2.in.intensity=1.2;const b=ss(t,S+.1,q1-.2)*(1-ss(t,q1+.1,q1+.7));const g=S2.g;const c=new THREE.Color(0xffffff).lerp(new THREE.Color(0x6a6cf0),b);g.wm.color.copy(c);g.wm.emissive.copy(c);const fan=t>q1;S2.sh.bl.rotation.z=-Math.max(0,t-q1)*26;lie(g,0,.5,-.22,[0,0,-1],[.45,1,0]).pose({...LIE,lh:t<q1?[-.12,1.22,.22]:[-.4,1.5,.1],rh:t<q1?[.12,1.22,.22]:[.4,1.5,.1],lf:[-.12,.05+.1*b*abs(sin(t*18)),.1*b],rf:[.12,.05+.1*b*abs(cos(t*18)),.1*b]}).face(t<q1-.5?'grit':t<q1+.35?'dead':'happy');
 if(fan)for(let i=0;i<60;i++){const u=((t-q1)*1.1+i/60)%1,ro=i%5;const z=lerp(-2.05,.5,u);S2.P.put(-.2+.35*sin(ro*2.1)+.05*sin(u*9+i),1.02+.12*sin(u*7+ro*1.7)-.25*(ro/5),z,.2,0x1fa8ff,.95*sin(u*PI)*cl((t-q1)*3),false)}else for(let i=0;i<14;i++){const u=(t*.5+i/14)%1;S2.P.put(.1+.3*sin(i*3),.75+.25*sin(i*5+t),-2+1.9*((i*.618)%1),.5,0x8a70b0,.35*b,false)}
 if(t<q1)shot(t,S,q1,[[0,[2.1,1.6,.1],[0,.75,-1.45],42],[1,[1.6,1.4,-.4],[0,.75,-1.6],42]],.01,.005*b);else shot(t,q1,E,[[0,[2.4,1.7,.8],[0,.85,-1.3],42],[1,[2.9,2.1,2.3],[0,.8,-.95],42]],.012);return S2};
OV.air=t=>{boom('ハァハァ',300,560,120,t,L.air.S+.35,.9,{c:'#dcd6ff',ol2:'transparent'});if(t>q2-.05){const n=Math.min(5,Math.floor((t-q2)/.14)+1);text(`1時間に ${Math.max(1,n)}回`,540,400,110,{f:'DG',c:'#8fe9ff',sc:1+.1*(1-cl(((t-q2)%.14)/.12))*(n<5)})}};
// 14 --- lock
const o1=C('lock',1)-.05;
SH.lock=(t,S,E)=>{S5base();S5.c['0,0'].g.bl.visible=true;S5.dr.visible=true;S5.dr.scale.set(1,1,1);S5.pl.visible=true;const k=fall(t,o1-.3,.3);S5.pl.position.set(lerp(0,.3,k),lerp(.9,.62,k),lerp(2.3,.2,k));S5.pl.scale.setScalar(lerp(1.5,.8,k)*(t>o1?1+.2*Math.exp(-(t-o1)*8)*sin((t-o1)*30):1));S5.pl.rotation.y=(1-k)*2.5;S5.up.at(-.6,0,.95,.9-.7*ss(t,o1+.1,o1+.3),Hh).pose(t<o1+.1?{...PO.push(t)}:PO.cheer(t)).face(t<o1?'grit':'happy');stars(S5,t,o1,.3,.65,.4,12,.6);shot(t,S,E,[[0,[1.1,1.5,4.9],[0,1.15,0],44],[.6,[.4,1.2,3.9],[-.1,1.05,0],44],[1,[-.1,1.3,4.5],[-.2,1.1,0],44]],.012,kick(t,o1,.06));return S5};
fast(o1-.3,o1);
OV.lock=t=>boom('ガチャッ!',600,420,170,t,o1,.7);
// 15 --- banned / fire
const b1=C('ban',1)+.2,b2=C('ban',2)-.05,b3=C('ban',3);
SH.ban=(t,S,E)=>{S5base();S5.dr.visible=S5.pl.visible=true;S5.pl.rotation.set(0,0,0);S5.pl.position.set(.3,.62,.2);S5.pl.scale.setScalar(.8);if(t<b2){const k=fall(t,b1-.22,.22);S5.x.visible=t>b1-.22;S5.x.position.set(.0,.95,.48);S5.x.scale.setScalar(lerp(4,1,k));S5.ins.at(lerp(2.4,.72,out(t,S,.35)),0,1.0,-.5,Hh*1.08).pose({...PO.stand(t),lh:[-.62,t<b1?1.7:1.25,.35],rh:[.2,1.28,.25]}).face('angry');S5.up.at(-.72,0,.95,.6,Hh).pose(t<b1?PO.cheer(t):PO.shrug(t)).face(t<S+.35?'happy':'shock');shot(t,S,b2,[[0,[-.7,1.5,4.9],[.1,1.15,0],44],[1,[.3,1.3,4.5],[.0,1.1,0],44]],.012,kick(t,b1,.1));stars(S5,t,b1,0,.95,.6,12,1.0,0xff6a4a);return S5}
 const fl=.7+.3*sin(t*23)*sin(t*17);S5.D.intensity=.35;S5.H.intensity=.3;S5.wl.intensity=.3;S5.al.intensity=7*fl;S5.al.position.set(.9,.7,1.5);const g=S5.lo;const hit=abs(sin(t*11));S5.c['0,0'].g.bl.visible=false;g.visible=true;g.hats.night.visible=false;wallP(g,0,0,-.18+.04*hit,{lh:[-.33,1.42+.16*hit,-.3],rh:[.33,1.42+.16*(1-hit),-.3]}).face(t>b3+.5?'cry':'shock');S5.pl.position.z=.2+.05*hit;S5.pl.rotation.z=.2*sin(t*22);S5.dr.position.z=.07+.015*hit;
 for(let i=0;i<46;i++){const u=(t*1.1+i*.137)%1,sd=i%2?1:-1;S5.P.put(sd*(.28+.45*((i*.37)%1))+.06*sin(t*9+i),.05+u*1.15*(.6+.4*((i*.71)%1)),.55+.3*((i*.53)%1),.34*(1-u)+.08,u<.35?0xffa010:0xff3a08,.9*(1-u),false)}for(let i=0;i<40;i++){const u=(t*.35+i*.0731)%1;S5.P.put(-1.6+3.2*((i*.618)%1)+.2*sin(t+i),.9+u*2.2,.25+.5*((i*.33)%1),.6+.9*u,0x3a3540,.5*sin(u*PI),false)}
 shot(t,b2,E,[[0,[.9,1.1,3.7],[0,.95,0],44],[.5,[.35,1.05,2.9],[0,.88,0],44],[1,[-.15,.95,2.2],[0,.85,0],44]],.02,.006);return S5};
fast(b1-.2,b1+.02);
OV.ban=t=>{boom('ピピーッ!',330,420,140,t,L.ban.S+.08,.6,{c:'#fff',ol2:'#e8322b'});for(let i=0;i<5;i++)boom('ドンッ',[250,820,230,850,300][i],[620,560,900,820,520][i],110,t,b2+.35+i*.36,.3,{rot:i%2?.15:-.15})};
// 16 --- curtain
const w1=C('why',1);
SH.why=(t,S,E)=>{S5base();const cu=(r,c,a)=>S5.c[r+','+c].u.k(t<a?1:lerp(1,.12,out(t,a,.22)));for(const r of[0,1])for(const c of[-1,0,1])cu(r,c,w1-.1+.06*(c+1)+.05*r);S5.c['0,0'].g.bl.visible=false;const a=w1+.0;const u=out(t,a,.35);if(t>a-.1){const g=S5.up;const k=ss(t,a+.1,a+.5);const A=lie(g,0,0,0,[0,.15,1],[0,1,0]).quaternion.clone();g.quaternion.slerp(new THREE.Quaternion(),k);g.position.set(0,lerp(.55,.0,k),lerp(-1.3,.9,ss(t,a,a+.5)));g.pose(mixP(LIE,PO.cheer(t),k)).face('happy');[[-1,0],[1,0],[-1,1],[1,1]].forEach(([c,r],i)=>wallP(S5.pp[i],r,c,lerp(-.1,.32,back(t,a+.12+i*.05,.25)),{rh:[.45,1.62,-.35+.15*sin(t*14+i)]}).face(i%2?'happy':'smile'))}shot(t,S,E,[[0,[-.5,1.0,2.2],[0,.9,0],44],[.5,[.0,1.3,4.3],[0,.9,0],46],[1,[.4,1.5,5.6],[0,1.05,0],46]],.012);return S5};
fast(w1-.1,w1+.2);
OV.why=t=>boom('シャッ!',560,420,170,t,w1-.05,.6,{rot:.06});
// 17 --- thief
const n1=C('bag',1);
SH.bag=(t,S,E)=>{S5base();S5.D.intensity=1.1;S5.H.intensity=.6;for(const r of[0,1])for(const c of[-1,1])S5.c[r+','+c].u.k(1);S5.c['1,0'].u.k(1);S5.c['0,0'].g.bl.visible=true;wallP(S5.up,0,0,.22,{head:[0,-1.45,t>n1+.85?0:.5],lh:[-.2,1.3,.2],rh:[.2,1.3,.2]}).face(t>n1+.85?'shock':'sleep');const a=S+.55,dr=ss(t,n1+.25,E);const x=lerp(0,1.3,dr);const g=S5.th;const cr=ss(t,S+.1,a+.3);g.at(lerp(2.2,.98,cr)+x*.8,0,.75,lerp(-1.5,-1.25,cr)+1.0*0,Hh).pose({...PO.stand(t),hip:[0,.62,-.05],lean:.45,lh:[-.05,.75,.62],rh:[.12,.8,.6],lf:[-.12,.05+.1*abs(sin(t*9)),.2*sin(t*9)],rf:[.12,.05+.1*abs(cos(t*9)),-.2*sin(t*9)]}).face(t>n1?'yen':'smile');S5.b.visible=true;S5.b.position.set(.36+x,0,.5);S5.b.rotation.set(0,.3,-.16*ss(t,n1,n1+.25)+.05*sin(t*18)*dr);shot(t,S,E,[[0,[-.9,1.3,4.2],[.2,.65,.2],44],[1,[.3,1.3,4.6],[.45,.65,.2],44]],.012);return S5};
OV.bag=t=>{boom('そ〜っ',820,520,110,t,L.bag.S+.2,.7,{c:'#fff',ol2:'transparent'});boom('!?',380,620,170,t,n1+.85,.6)};
// 18 --- back to the coin locker
const c1=C('coin',1)+.1,c2=C('coin',2)+.12;
SH.coin=(t,S,E)=>{S1base();S1.g.visible=S1.b.visible=true;const k=ss(t,S+.15,c1),z=lerp(1.0,-.42,ss(t,c1-.35,c1+.1));S1.b.position.set(0,lerp(.5,1.14,k),z);S1.b.rotation.set(0,lerp(.6,0,k),0);const sh=t>c2-.28;S1.door.rotation.y=sh?lerp(-1.95,0,fall(t,c2-.25,.25)):-1.95;S1.g.at(lerp(0,.72,ss(t,c1+.05,c1+.3)),0,lerp(1.45,.95,ss(t,c1-.35,c1)),PI-.5*ss(t,c1+.05,c1+.3)+(t>c2+.05?-1.9*ss(t,c2+.05,c2+.3):0),Hh).pose(t<c1+.1?{...PO.lift(t,1.1+.5*k),lh:[-.28,.9+.6*k,.45],rh:[.28,.9+.6*k,.45]}:t<c2?{...PO.stand(t),lh:[-.5,1.4,.5]}:PO.cheer(t)).face(t<c1?'grit':'happy');stars(S1,t,c2,.35,1.6,.2,10,.5);shot(t,S,E,[[0,[1.6,1.6,5.2],[0,1.25,.3],42],[1,[-.5,1.6,5.0],[.5,1.3,0],44]],.012,kick(t,c2,.06));return S1};
fast(c2-.22,c2+.03);
OV.coin=t=>boom('ガチャン!',560,430,160,t,c2,.6);
// 19 --- hotel complete
const e3=C('end',2);
SH.end=(t,S,E)=>{S6set(q=>.15+.95*ss(t,S+.05+q.i*.13,S+.25+q.i*.13));S6.p1.color.set(0xffc890);S6.sg.visible=true;const d=spr(t,S+.5,12,5);S6.sg.position.set(0,lerp(3.6,2.52,d),-1.4);S6.g.forEach((q,i)=>{const a=S+.25+q.i*.13,k=back(t,a,.3);sideP(q,.15+.42*k,{rh:[.45,1.62,-.35+.15*sin(t*12+i)]}).face(i%3?'happy':'smile')});S6.h.at(0,0,lerp(-.9,-.5,ss(t,S,E)),0,Hh).pose(t>e3?PO.cheer(t):PO.walk(t*7)).face('happy');if(t>e3-.05)for(let i=0;i<70;i++){const u=t-e3+.05-(i%7)*.03;if(u<0)continue;S6.P.put(-1+2*((i*.618)%1),2.9-u*(.9+1.3*((i*.37)%1)),1.2-3.5*((i*.27)%1),.07,pal[i%6],.95)}shot(t,S,E,[[0,[.5,1.1,.9],[0,1.35,-2.6],56],[1,[-.15,1.5,3.5],[0,1.45,-1.5],52]],.01,kick(t,e3,.03));return S6};
// 20 --- snore → loop
const y1=C('snore',1)-.08;
SH.snore=(t,S,E)=>{if(t<y1){const sh=abs(sin(t*9));S6set(q=>.3);S6.p1.intensity=S6.p2.intensity=2.6;S6.g.forEach((q,i)=>{const sn=q.l<0&&q.r==0&&q.i==0;const me=q.l>0&&q.r==0&&q.i==0;if(sn){sideP(q,.62,{head:[0,-1.45-.2*sh,.45],lh:[-.2,1.3,.3],rh:[.2,1.3,.3]}).face('sleep');q.g.position.x=-1.05+.03*sin(t*60)*sh;for(let k=0;k<10;k++){const u=(t*1.4+k/10)%1;S6.P.put(-.45+u*.7,.55+.35*u+.1*sin(k*3),.35,.2+.3*u,0xffffff,.55*(1-u),false)}}else if(me){sideP(q,.62,{lh:[-.27,1.38,-.12],rh:[.27,1.38,-.12]}).face('cry')}else sideP(q,.5).face('flat')});shot(t,S,y1,[[0,[.05,1.15,2.0],[-.25,.6,.1],50],[1,[0,1.0,1.75],[.2,.65,.1],50]],.01,.012*sh);return S6}
 S1base();const g=S1.g,T=END-.02,k=ss(t,y1+.05,T-.25),j=sin(k*PI)*.35;const P=mixP(PO.run(t*16),{...CURL,lh:[-.3,.35,.45],rh:[.3,.35,.45]},k);const rt=lerp(PI*.9,PI*2,ss(t,y1+.1,T-.2));g.at(lerp(.9,0,k),lerp(0,1.10,k)+j,lerp(1.35,-.5,k),rt,lerp(Hh,.8,k)).pose(P).face(k>.9?'grit':'cry');const c0=hookCam[0];shot(t,y1,T,[[0,[1.0,1.6,3.4],[.2,1.4,0],44],[1,c0[1],c0[2],c0[3]]],.01*(1-k));return S1};
OV.snore=t=>{if(t<y1){boom('グォォォ',380,470,170,t,L.snore.S+.05,1.0,{c:'#fff',ol2:'#5a4cff',rot:-.08})}};
}
