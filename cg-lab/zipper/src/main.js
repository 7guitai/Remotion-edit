import {THREE,V,rng,clamp,lerp,ss,noise,eOut,eIn} from './lib.js';
import {buildWorld,U,bed,M} from './world.js';
import {pipeline,W} from './water.js';
import {buildProps,G,hideAll,ST,TY,EDGE,teeth,toothPose,refresh,slider,landX,kz,VS,ZA,ZB} from './build.js';
import {loadChars,C,put,hideChars} from './chars.js';
const qs=new URLSearchParams(location.search);const w=+(qs.get('w')||540),h=Math.round(w*16/9);const ow=+(qs.get('ow')||w),oh=Math.round(ow*16/9);
const T=await(await fetch('/audio/timing.json')).json();const Ls=T.lines;const FPS=30;
const ff=new FontFace('NS','url(/assets/font/NotoSansJP.ttf)');await ff.load();document.fonts.add(ff);
const cv=document.createElement('canvas');const ren=new THREE.WebGLRenderer({canvas:cv,preserveDrawingBuffer:true,antialias:false});ren.setSize(w,h,false);ren.shadowMap.enabled=true;ren.shadowMap.type=qs.get('sh')=='1'?THREE.PCFShadowMap:THREE.PCFSoftShadowMap;ren.outputColorSpace=THREE.LinearSRGBColorSpace;
const out=document.createElement('canvas');out.width=ow;out.height=oh;document.body.append(out);const g2=out.getContext('2d');g2.imageSmoothingQuality='high';
const scene=new THREE.Scene();const cam=new THREE.PerspectiveCamera(45,w/h,.15,600);
await buildWorld(scene,ren);const draw=pipeline(ren,scene,w,h,scene.userData);buildProps(scene);await loadChars(scene,12);
const RND=rng(99),RV=[...Array(4000)].map(()=>RND());const rv=i=>RV[((i%4000)+4000)%4000];
// ballistic burst
function burst(t,t0,x,y,z,n,seed,o={}){n=Math.round(n*2.1);const u=t-t0;const life=o.life||.9;if(u<0||u>life*1.3)return;const sp=o.sp||4,up=o.up||5,r0=o.r||.3,sz=(o.sz||.12)*.62,c=o.c||[.95,.99,1];for(let i=0;i<n;i++){const k=seed*31+i*5;const a=rv(k)*6.283,q=rv(k+1),v=sp*(.3+.7*rv(k+2)),vy=up*(.35+.65*rv(k+3));const L=life*(.6+.7*rv(k+4));if(u>L)continue;const f=u/L;const yy=y+vy*u-4.9*u*u*(o.g??1);if(o.floor!==undefined&&yy<o.floor)continue;W.p.add(x+Math.cos(a)*(r0*q+v*u*.55),yy,z+Math.sin(a)*(r0*q+v*u*.55),sz*(.6+rv(k+2)*.9)*(1+f*(o.grow||.6)),c[0],c[1],c[2],(o.al||.9)*(1-f*f))}}
function camera(u,K){ // K: [[u,pos,look,fov]...]
 let i=0;while(i<K.length-2&&u>K[i+1][0])i++;const a=K[i],b=K[i+1]||a;let k=clamp((u-a[0])/((b[0]-a[0])||1));k=k*k*(3-2*k)*.55+k*.45;const P=V(...a[1]).lerp(V(...b[1]),k),L=V(...a[2]).lerp(V(...b[2]),k);cam.position.copy(P);cam.fov=lerp(a[3]||45,b[3]||45,k);cam.updateProjectionMatrix();cam.lookAt(L);return L}
const shake=(t,t0,a,d=.45)=>{const u=t-t0;if(u<0||u>d)return;const k=a*(1-u/d)**2;cam.position.x+=k*Math.sin(u*71);cam.position.y+=k*Math.sin(u*83+1)};

const sign=(x,y,z,s,ry=0)=>{G.sign.visible=true;G.sign.position.set(x,y,z);G.sign.scale.setScalar(s*1.25);G.sign.rotation.set(0,ry,0)};
const GY=.02;const bank=(i,s,a,z,pose,t,o={})=>put(i,V(landX(s,a,z),(a<.5?TY:bed(s*(a+EDGE),z))+GY,z),o.yaw??(s>0?-1.2:1.2),pose,t,o);
const open=(zs,Wd=4.6,L=14)=>z=>Wd*ss(0,L,z-zs+.3);const flatGap=d=>()=>d;
const embers=(t,n=70,z0=-30,z1=36)=>{for(let i=0;i<n;i++){const z=lerp(z0,z1,rv(i*3)),g=ST.gap(z);if(g<.8)continue;const p=(t*(.16+.14*rv(i+9))+rv(i+40))%1;W.p.add(ST.ctr(z)+(rv(i*7)-.5)*2*(g+.6)+Math.sin(t*2+i)*.35,-11+p*15.5,z+Math.sin(t*1.3+i*2)*.4,.045+.05*rv(i+5),4,1.5,.3,.95*Math.sin(p*3.14))}};
const zipSparks=(t,zs,n=16)=>{for(let i=0;i<n;i++){const p=(t*2.6+rv(i))%1,a=rv(i*3)*6.28,v=1+rv(i+8)*2.4;W.p.add(ST.ctr(zs)+Math.cos(a)*v*p,TY+.5+2.4*p-2.6*p*p,zs-2.6-Math.abs(Math.sin(a))*v*p*1.2,.05*(1-p)+.02,4,2.6,.8,1-p)}};
const rope=(m,A,B,sag,r=.10,n=18)=>{const P=[];for(let k=0;k<=n;k++){const q=k/n;P.push(V(lerp(A.x,B.x,q),lerp(A.y,B.y,q)-sag*4*q*(1-q),lerp(A.z,B.z,q)))}m.geometry.dispose();m.geometry=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P),n*2,r,8);const u=m.geometry.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*8,u.getY(i));m.visible=true};
const rider=(t,zs,pose='surf',i=0)=>put(i,V(ST.ctr(zs),TY+.94,zs+3.3),0,pose,t);
const giant=(t,S,ys,X,Z,yaw=0,cheer=false)=>{const c=put(0,V(X,0,Z),yaw,'zip',0,{s:S,f:[-.95,lerp(-.35,.85,(ys-1)/.45),.62]});G.vest.visible=true;G.vest.position.copy(V(X,0,Z));G.vest.scale.setScalar(S);G.vest.rotation.y=yaw;VS.up(ys);return c};
const demo=(P,rot,D)=>{ // three stacked giant teeth: R0, L, R1 ; D = separation along z
 const q0=new THREE.Quaternion().setFromEuler(new THREE.Euler(...rot));const pl=(it,o,x,z,ex=0)=>{const v=V(x,ex,z).multiplyScalar(1.8).applyQuaternion(q0).add(P);o.position.copy(v);o.quaternion.copy(q0);o.scale.setScalar(1.8)};
 G.dR.set((it,i,o)=>pl(it,o,1+D.rx,(i?1:-1)*(.5+D.z)));G.dL.set((it,i,o)=>pl(it,o,-1-D.lx,0,D.ly||0))};
const SH={
 hook(t,S,E,c){const u=(t-S)/(E-S);const zs=lerp(-19,13.5,Math.pow(u,1.1));ST.gap=open(zs,5.2);refresh();teeth();slider(zs,{tab:-.02});embers(t,110);zipSparks(t,zs,26);
  camera(u,[[0,[3.6,6.6,3.5],[0,-.6,-12],52],[.45,[7,7,14],[0,-.2,-4],50],[1,[6.5,6.4,25.5],[0,.6,11],46]]);rider(t,zs);sign(-3,27,-62,1.7);
  bank(1,-1,1.5,-3,t>S+1.6?'cheer':'panic',t);bank(3,1,1.6,2,t>S+2?'cheer':'panic',t);bank(5,-1,1.8,8,'cheer',t)},
 rope(t,S,E,c){const u=(t-S)/(E-S);const ZS=[8,5,2,-1,-4,-7,-10,-13];ST.gap=flatGap(1.5);refresh(false);embers(t,80);U.uDusk.value=ss(c[1],c[2]+.6,t);const n=ZS.length;const T0=S-.35,dt=(c[2]+.7-T0)/n;
  G.stakes.set((it,i,o)=>{const k=i>>1;if(k>=n)return false;const s=i%2?1:-1,z=ZS[k];const q=clamp((t-T0-k*dt)/.18);if(q<=0)return false;const x=landX(s,.9,z);o.position.set(x,.42+(1-q)*4,z);o.rotation.z=-s*.18});
  let act=0;ZS.forEach((z,k)=>{const q=clamp((t-T0-k*dt-.12)/.35);if(q<=0)return;act=k;const A=V(landX(-1,.85,z),.95,z),B=V(landX(1,.85,z),.95,z);const Bq=A.clone().lerp(B,eOut(q));rope(G.ropes[k],A,Bq,(q<1?.9:.35+.05*Math.sin(t*3+k)),.10);});
  G.knots.set((it,i,o)=>{if(i>=n)return false;const z=ZS[i],q=clamp((t-T0-i*dt-.42)/.15);if(q<=0)return false;o.position.set(landX(1,.85,z),.98,z);o.scale.setScalar(q*1.1)});
  camera(u,[[0,[6,9,24],[0,-.6,5],50],[.5,[3,8.6,20],[0,-.4,0],50],[1,[-2.6,7.4,15],[0,.6,-8],50]]);
  const z=lerp(ZS[0],ZS[n-1],clamp((t-T0)/(n*dt)));bank(0,1,1.5,z+.9,t>c[2]+.4?'shrug':'crank',t,{yaw:-1.57});bank(1,-1,1.5,z+.9,t>c[2]+.4?'shrug':'crank',t+.4,{yaw:1.57})},
 hooks(t,S,E,c){const u=(t-S)/(E-S);const cl=ss(c[2]-.1,E-.5,t);const zf=lerp(-30,22,cl);ST.gap=z=>lerp(1.7,.02,ss(-1,9,zf-z)*(t>c[2]-.1?1:0));refresh();embers(t,60);
  const hp=(it,o,s)=>{o.position.set(ST.ctr(it.z)+s*(ST.gap(it.z)+(s>0?.35:-.05)),TY+.2,it.z)};
  const fl=(g,s)=>{g.fly(t,S-.25,c[2]-.65,.4,[s*2,8,2],3);const old=g;g.set((it,i,o)=>{const land=S-.25+(c[2]-.4-S)*it.o+.4,q=clamp((t-land+.4)/.4);if(q<=0)return false;hp(it,o,s);const k=1-q*q;o.position.y+=k*8;o.position.x+=s*k*2;o.rotation.z+=k*2*s})};fl(G.hk,1);fl(G.ey,-1);
  camera(u,[[0,[4.2,7.5,20],[0,0,5],46],[.5,[2.6,6.6,17],[0,.2,3],44],[1,[-1.6,5.6,13],[0,.2,0],44]]);
  bank(0,1,-.1,lerp(6,-2,u),t>c[2]?'cheer':'direct',t);bank(1,-1,-.1,lerp(5,-3,u),t>c[2]?'cheer':'direct',t,{side:-1})},
 pop(t,S,E,c){const u=(t-S)/(E-S);const b=ss(c[1]-.1,c[1]+.9,t),t0=c[1]+.62;const wob=.05*Math.sin(t*26)*b;ST.ctr=z=>(1.9*b+wob)*Math.sin((z-1)*.16);const fr=(t-t0)*13;const d=z=>Math.abs(z-3);ST.gap=z=>.02+3.6*(t>t0?ss(0,6,fr-d(z)):0);refresh();embers(t,80);
  const fx=(g,s)=>g.set((it,i,o)=>{const e=(d(it.z))/13+t0;o.position.set(ST.ctr(it.z)+s*(ST.gap(it.z)*.0+(s>0?.35:-.05)),TY+.2,it.z);const q=t-e;if(q>0){const r=it.r;o.position.x+=s*(1.2+r[0]*5)*q;o.position.y+=(5+r[1]*6)*q-9*q*q;o.position.z+=(r[2]-.5)*6*q;o.rotation.set(r[0]*9*q,r[1]*7*q,r[2]*9*q);if(q<.35)for(let k=0;k<5;k++)W.p.add(ST.ctr(it.z)+(rv(k+i)-.5)*3*q*3,TY+.4+rv(k+i*3)*4*q,it.z+(rv(k*2+i)-.5)*2,.07,4,2.4,.6,1-q/.35)}});fx(G.hk,1);fx(G.ey,-1);
  camera(u,[[0,[-3,6.4,14.5],[0,.2,1],44],[.5,[-.6,7,16],[0,.2,2],46],[1,[2.6,8.6,19],[0,0,2.5],48]]);if(t>t0)shake(t,t0,.12,.8);
  bank(0,1,.9,0,t>t0?'panic':'akimbo',t);bank(1,-1,.9,1.5,t>t0?'panic':'cheer',t)},
 teeth(t,S,E,c){const u=(t-S)/(E-S);ST.gap=flatGap(1.05);refresh();embers(t,50);
  G.hk.set((it,i,o)=>{const q=(t-S)*1.6+.1;if(q>1.2)return false;o.position.set(1.4+q*(2+it.r[0]*7),TY+6*q-7*q*q+.2,it.z);o.rotation.set(it.r[1]*8*q,q*4,it.r[2]*8*q)});
  const a=S+.35;const inn=(g,s,t0)=>g.set((it,i,o)=>{toothPose(it,o);const z=it.z;if(z<-34||z>26)return z<-34?undefined:false;const land=t0+(24-z)*.026,q=clamp((t-land)/.32);if(q<=0)return false;const k=1-q*q;o.position.y+=k*7;o.position.x+=s*k*3;o.rotation.z=s*k*2.5});
  inn(G.tR,1,a);inn(G.tL,-1,a+.55);
  camera(u,[[0,[4.6,5.2,24],[0,0,14],44],[.5,[2.8,5.2,19],[0,.1,9],42],[1,[-1.2,6.6,15.5],[0,.1,5],40]]);
  bank(0,1,-1.1,lerp(7,1,u),'direct',t);bank(1,-1,-1.1,lerp(6,0,u),'direct',t+.4,{side:-1})},
 bump(t,S,E,c){const u=(t-S)/(E-S);ST.gap=flatGap(2.4);refresh();teeth();embers(t,40);
  const j=ss(c[2]+.1,c[2]+.85,t);const f=ss(c[1]-.25,c[1]+.25,t);const y=6.6;const P=V(0,y,0);
  const view=lerp(.55,-.55,0);const ry=lerp(.62,Math.PI*1.0-.62,f)*(1-j)+j*(Math.PI*.5+.5);const D={z:lerp(1.0,.0,j),rx:lerp(.9,0,j),lx:lerp(.9,0,j),ly:0};
  if(t<c[2]-.02){ // single hero tooth rotating: bump then hollow
   const q0=new THREE.Quaternion().setFromEuler(new THREE.Euler(.12,lerp(-.75,-Math.PI+.75,f)+.18*Math.sin(t*1.2),0));const a=eOut((t-S+.3)/.5);G.dL.set((it,i,o)=>{const v=V(.95,0,0).multiplyScalar(3.9).applyQuaternion(q0);o.position.set(0,5.4+(1-a)*8,0).sub(v.multiplyScalar(-1).negate().multiplyScalar(1));o.quaternion.copy(q0);o.scale.setScalar(3.9)});
   const gl=.5+.5*Math.sin(t*10);const s=f<.5?1:-1;const n=V(.98+.04,0,s*.42).multiplyScalar(3.9).applyQuaternion(q0);const v=V(.95,0,0).multiplyScalar(3.9).applyQuaternion(q0);const p=V(0,5.4,0).sub(v).add(n);if(f<.1||f>.9)for(let k=0;k<22;k++){const an=k/22*6.283+t*2,R_=s>0?1.35:1.25;const w=V(1.02+Math.cos(an)*R_/3.9,Math.sin(an)*R_/3.9,s*.27).multiplyScalar(3.9).applyQuaternion(q0).sub(v).add(V(0,5.4,0));W.p.add(w.x,w.y,w.z,.10+.03*gl,.3,3.2,4,.95)}}
  else demo(V(0,5.6,0),[.35,lerp(1.0,.62,j),0],{z:lerp(.85,0,j),rx:lerp(.7,.0,j),lx:lerp(.7,.0,j)});
  if(j>.97)burst(t,c[2]+.85,0,5.6,0,50,700,{sp:5,up:4,sz:.13,c:[4,2.6,.8],life:.6,g:.5});
  camera(u,[[0,[1.8,5.6,15.5],[0,4.9,0],44],[.6,[-.6,5.8,14.6],[0,4.9,0],44],[1,[2.2,6.6,14.2],[0,5.1,0],44]]);
  put(0,V(-4.6,TY+.03,-3),.5,t>c[2]+.8?'cheer':'point',t,{side:-1});put(1,V(4.6,TY+.03,-3),-.5,t>c[2]+.8?'cheer':'point',t)},
 name(t,S,E,c){const u=(t-S)/(E-S);const zs=lerp(-6,10,u);ST.gap=open(zs,4.2);refresh();teeth();embers(t,60);slider(zs);zipSparks(t,zs);const k=ss(c[1]-.1,c[1]+.2,t)*(1-ss(c[2]+.6,c[2]+1.2,t))*(.7+.3*Math.sin((t-c[1])*9));G._br.emissive.setRGB(.5*k,.24*k,.02*k);
  camera(u,[[0,[-6.5,3.4,16],[0,2.6,-4],48],[.5,[-3.5,4.2,20],[0,3.6,0],48],[1,[3.5,5.4,25],[0,3.4,4],48]]);sign(3,25,-62,1.9);rider(t,zs,'cheer');bank(1,-1,.9,2,'cheer',t);bank(2,1,.9,3,'dance',t);bank(3,-1,1.1,7,'dance',t)},
 jam(t,S,E,c){const u=(t-S)/(E-S);const h=[c[1]+.55,c[2]+.25,c[3]+.12];const stop=.27;let g=1.7;const pr=x=>{const q=t-x;return q<-.35?1:q<0?1-Math.pow((q+.35)/.35,2):Math.min(1,.55*Math.sin(Math.min(q*5,1.57)))};g=stop+(1.7-stop)*Math.min(...h.map(pr))*(t<h[0]?1:.75);if(t>h[2])g=stop+.12*Math.exp(-(t-h[2])*8)*Math.abs(Math.sin((t-h[2])*26));
  ST.gap=flatGap(g);refresh();teeth((it,i,o)=>{let k=0;h.forEach(x=>{const q=t-x;if(q>0)k+=Math.exp(-q*9)*Math.sin(q*60+i*2)});o.position.z+=.06*k;o.position.y+=.05*Math.abs(k)});const red=Math.max(...h.map(x=>t>x?Math.exp(-(t-x)*3.2):0));G._br.emissive.setRGB(.75*red,.05*red,.0);
  h.forEach((x,k)=>{for(let i=-5;i<6;i++)burst(t,x,0,TY+.35,i*1.0,10,720+k*20+i,{sp:3.4,up:4,sz:.09,c:[4,2.2,.5],life:.5})});embers(t,40);
  camera(u,[[0,[1.8,8.8,8.0],[0,0,-1],46],[.5,[.6,8.0,6.4],[0,0,-1],45],[1,[-1.1,6.6,5.8],[0,.1,-1.2],45]]);h.forEach(x=>shake(t,x,.16,.4));
  const push=(i,s,z)=>put(i,V(s*(1.95+g),TY+.02,z),-s*1.57,t>h[2]+.3?'shrug':'pull',t);push(0,1,-1.2);push(1,-1,-1.8);push(2,1,-3.6);push(3,-1,-4.2)},
 tilt(t,S,E,c){const u=(t-S)/(E-S);const zs=lerp(-6.5,9,ss(c[0]+.2,E-.1,t)*.75+.25*u);ST.gap=z=>2.7*Math.pow(clamp((z-zs+.6)/9),1.55);refresh();const k=ss(c[1]-.1,c[1]+.2,t)*(1-ss(c[2],c[2]+.4,t));teeth();G._br.emissive.setRGB(.0,.07*k,.10*k);embers(t,40);
  for(let i=0;i<12;i++){const p=(t*2+rv(i))%1;W.p.add((rv(i*3)-.5)*1.6,TY+.4+p,zs-.4+(rv(i*5)-.5)*1.4,.06*(1-p),3,4,1,.9*(1-p))}
  camera(u,[[0,[1.4,8.2,3.5],[0,0,-1.6],44],[.5,[0,8.6,7.0],[0,0,2.2],44],[1,[-1.5,7.4,12.2],[0,0,6.4],44]]);put(0,V(2.1+ST.gap(zs+1),TY,zs+1),-1.57,'pull',t);put(1,V(-2.1-ST.gap(zs+1),TY,zs+1),1.57,'pull',t+.4)},
 slider(t,S,E,c){const u=(t-S)/(E-S);const zs=0;ST.gap=open(zs,4.6);refresh();embers(t,50);const f=(a,d)=>1-Math.pow(clamp((t-a)/d),2);
  const B=f(S-.1,.45),Wd=f(c[1]-.35,.35),Tp=f(c[2]+.25,.45),Tb=f(c[2]+.62,.35);const hide=[];if(t<c[1]-.35)hide.push('wedge');if(t<c[2]+.25)hide.push('top');if(t<c[2]+.62)hide.push('tab','bail','claw');if(t<c[1]-.05||t>c[2]+.7)hide.push('glow');
  teeth((it,i,o)=>{const z=it.z;if(t<c[2]-.1&&z>-3.4&&z<7){const q=clamp((t-c[1]-.55-(z+3)*.03)/.3);if(q<=0)return false;o.position.y+=(1-q*q)*6}});slider(zs,{hide});const s=G.S;s.bot.position.y=B*9;s.wedge.position.y=Wd*8;s.top.position.y=Tp*9;s.bail.position.y=Tb*7;s.tab.position.y+=Tb*8;s.claw.visible=false;s.glow.material.color.setHSL(.52,1,.5+.18*Math.sin(t*12)).multiplyScalar(1.6);
  burst(t,S+.35,0,TY,2,60,760,{sp:7,up:3,sz:.12,c:[4,2.6,.8],life:.5});burst(t,c[2]+.7,0,TY+.6,1.5,80,790,{sp:8,up:3,sz:.13,c:[4,2.6,.8],life:.6});shake(t,S+.35,.12,.3);shake(t,c[2]+.7,.2,.4);
  camera(u,[[0,[5.5,8.5,12.5],[0,0,1.6],46],[.5,[1.6,11,9.4],[0,0,1.7],44],[1,[-4.6,7.4,13.4],[0,.4,1.4],46]]);bank(0,1,.9,4,'direct',t);bank(1,-1,.9,3,'direct',t,{side:-1})},
 run(t,S,E,c){const cut1=c[1]-.04,cut2=c[2]-.04;const zs=lerp(-22,16,(t-S)/(E-S));ST.gap=open(zs,4.8);refresh();teeth();embers(t,70);
  if(t<cut1){const u=(t-S)/(cut1-S);slider(zs);rider(t,zs);zipSparks(t,zs,26);camera(u,[[0,[3.4,4.2,zs+15],[0,.8,zs+2],50],[1,[2.6,3.4,zs+12.5],[0,.9,zs+2],50]]);bank(1,-1,1.2,-9,'cheer',t);bank(3,1,1.2,-6,'cheer',t)}
  else if(t<cut2){const u=(t-cut1)/(cut2-cut1);slider(zs,{hide:['top','tab','bail','claw','glow']});camera(u,[[0,[1.2,12.2,zs+4.4],[0,0,zs+1.7],42],[1,[-.8,11.2,zs+3.4],[0,0,zs+1.4],42]])}
  else{const u=(t-cut2)/(E-cut2);slider(zs);rider(t,zs);zipSparks(t,zs,30);camera(u,[[0,[-4.6,7.4,zs-12.5],[0,-.4,zs+2.4],48],[1,[-6.4,11.6,zs-13],[0,-.6,zs+3],48]]);bank(1,-1,1.4,16,'cheer',t);bank(3,1,1.4,18,'cheer',t)}},
 tug(t,S,E,c){const u=(t-S)/(E-S);const k=ss(c[1]-.1,c[1]+.4,t);ST.gap=z=>.035*k*(1+Math.sin(t*31+z))*Math.exp(-z*z*.02);refresh();teeth();const q=k*(.55+.45*Math.sin(t*13));G._br.emissive.setRGB(.34*q,.16*q,.02*q);
  const ZS=[1.5,-2.5,-6.5];let ch=0;ZS.forEach((z,j)=>[1,-1].forEach((s,m)=>{const id=j*2+m;const x=s*(4.35+.5*j+.12*Math.sin(t*9+j)*k);const y=bed(x,z)+.02;put(id,V(x,y,z),-s*1.57,k>.1?'tug':'idle',t+j*.3);rope(G.ropes[id],V(s*1.25,TY+.42,z),V(x-s*lerp(.25,.0,k),y+lerp(1.12,1.22,k),z),.35*(1-k)+.03*Math.sin(t*40+j)*k,.075)}));
  G.knots.set((it,i,o)=>{if(i>5)return false;o.position.set((i%2?-1:1)*1.25,TY+.42,ZS[i>>1]);o.scale.setScalar(.9)});if(k>.5)for(let i=0;i<10;i++){const p=(t*1.8+rv(i))%1,s=i%2?1:-1;W.p.add(s*(4.6+rv(i+3)+p),.1+p*.7,ZS[i%3]+(rv(i+6)-.5),.16+.2*p,.75,.68,.5,.5*(1-p))}
  camera(u,[[0,[10,6.4,10.5],[.7,.1,-2],55],[.5,[8.8,5.4,11],[.9,.2,-2],55],[1,[7.2,4.4,12.2],[.9,.3,-2],55]]);if(k>.2)cam.position.x+=.03*Math.sin(t*47)*k},
 slip(t,S,E,c){const u=(t-S)/(E-S);const t0=c[1]-.1;const d=Math.max(0,t-t0);const zs=8-Math.min(34,.9*d+3.6*d*d);ST.gap=open(zs,5);refresh();teeth();slider(zs,{tab:-.9-.12*Math.sin(t*14)});embers(t,110);zipSparks(t,zs+6,d>0?22:0);
  camera(u,[[0,[4.6,5.6,22],[0,1,7],46],[.4,[4.4,6.4,23],[0,.6,6],48],[1,[2,8.6,22],[0,-.6,-4],54]]);rider(t,zs,t>t0?'panic':'akimbo');bank(1,-1,1.4,3,t>t0+.6?'panic':'cheer',t);bank(3,1,1.4,-1,t>t0+.8?'panic':'cheer',t)},
 lock(t,S,E,c){const cut=c[2]+.55;const dn=c[1]+.55;const zs=0;ST.gap=open(zs,4.6);
  if(t<cut){U.uClipX.value=.02;const u=(t-S)/(cut-S);refresh();teeth();const a=t<dn-.5?1.45-.12*Math.sin((t-S)*3):lerp(1.45,-.0,Math.pow(clamp((t-dn+.5)/.5),2.2));slider(zs,{tab:a,claw:1});const g=ss(S,S+.4,t)*(.6+.4*Math.sin(t*10))*(t<dn?1:.4);G.S.claw.material.emissive.setRGB(.9*g,.12*g,0);
   burst(t,dn,-.1,TY+.7,-1.3,44,820,{sp:4,up:3.6,sz:.09,c:[4,2.4,.6],life:.6});camera(u,[[0,[10,4.2,1.2],[0,1.6,-.6],42],[.5,[8.6,3.0,-.4],[0,1.1,-1],38],[1,[7.4,2.1,-1.3],[0,.55,-1.3],36]]);shake(t,dn,.2,.4);put(0,V(-.75,TY+.95,3.2),1.2,t>dn?'cheer':'direct',t)}
  else{const u=(t-cut)/(E-cut);const wob=.12*Math.exp(-(t-cut)*5)*Math.sin((t-cut)*40);ST.gap=open(zs+wob,4.8);refresh();teeth();slider(zs+wob);embers(t,80);camera(u,[[0,[4,5,16],[0,1,1],46],[1,[5.6,6.4,18.5],[0,1,0],46]]);rider(t,zs+wob,'akimbo');bank(1,-1,1.0,2,'cheer',t);bank(3,1,1.0,-2,'cheer',t)}},
 end(t,S,E,c){const u=(t-S)/(E-S);const S_=8.2;const Z=-19;ST.gap=flatGap(0);refresh();teeth();const zp=ss(c[1]-.2,c[2]+.15,t);const ys=lerp(.98,1.44,zp);giant(t,S_,ys,0,Z);
  const cr=['cheer','dance'];[[1,-1,-1.2,6.5],[2,1,-1.2,6.5],[3,-1,.3,4],[4,1,.3,4],[5,-1,1.9,1],[6,1,1.9,1],[7,-1,3.8,-2.5],[8,1,3.8,-2.5]].forEach(([i,s,a,z])=>bank(i,s,a,z,cr[i%2],t,{yaw:0}));slider(30);
  const cy=1.22*S_;camera(u,[[0,[1.5,4.2,18],[0,3.2,0],46],[.26,[2.2,7.4,12],[0,6.6,-10],46],[.42,[2.0,cy+1.0,-6.5],[0,cy,Z],44],[.66,[-1.2,cy+1.6,-5.0],[0,cy+.8,Z],44],[1,[-1.8,6.2,20.5],[.2,5.9,-10],50]])}
};
const ids=Ls.map(l=>l.id);const starts=Ls.map((l,i)=>i?l.t-.06:0);starts.push(T.end);window.starts=starts;window.N=Math.round(T.end*FPS);
function captions(t){const w=ow,h=oh;let cur='';cur=Ls[0].caps[0][1];for(const l of Ls)for(const[ct,tx]of l.caps)if(t>=ct-.05)cur=tx;if(t>T.end-.12&&0)cur='';const f=w*.0605;g2.font=`900 ${f}px NS`;g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';const y=h*.72;g2.save();g2.shadowColor='rgba(0,0,0,.45)';g2.shadowBlur=w*.008;g2.shadowOffsetY=w*.003;g2.strokeStyle='#000';g2.lineWidth=w*.0145;g2.strokeText(cur,w/2,y);g2.restore();g2.fillStyle='#fff';g2.fillText(cur,w/2,y)}
window.frame=(t,q=.92,cap=true)=>{let i=ids.length-1;while(i>0&&t<starts[i])i--;hideAll();hideChars();G.ropes.forEach(r=>r.visible=false);W.p.n=0;U.uT.value=t;U.uClipX.value=1e3;U.uDusk.value=0;U.uRing.value=0;ST.gap=()=>0;ST.ctr=()=>0;G._br.emissive.setRGB(0,0,0);G.S.claw.material.emissive.setRGB(0,0,0);
 const c=Ls[i].caps.map(x=>x[0]);SH[ids[i]](t,starts[i],starts[i+1],c);cam.updateMatrixWorld();
 const Lt=scene.userData.L,sd=scene.userData.sun;const dir=new THREE.Vector3();cam.getWorldDirection(dir);const foc=cam.position.clone().addScaledVector(dir,Math.min(cam.position.length()*.95,26));foc.y=0;const ext=clamp(cam.position.length()*.9,16,46);Lt.target.position.copy(foc);Lt.position.copy(foc).addScaledVector(sd,90);const s=Lt.shadow.camera;s.left=s.bottom=-ext;s.right=s.top=ext;s.near=5;s.far=190;s.updateProjectionMatrix();Lt.target.updateMatrixWorld();
 draw(cam);g2.drawImage(cv,0,0,ow,oh);if(cap)captions(t);return q?out.toDataURL('image/jpeg',q):0};
window.dbg={scene,ren};window.ready=1;
