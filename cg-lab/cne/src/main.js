import {THREE,V,rng,clamp,lerp,ss,noise,eOut,eIn} from './lib.js';
import {buildWorld,U,bed,M} from './world.js';
import {pipeline,W} from './water.js';
import * as BB from './build.js';const {buildProps,G,hideAll,refresh,sweep}=BB;
import {loadChars,C,put,hideChars,handPos,headPos} from './chars.js';
const qs=new URLSearchParams(location.search);const w=+(qs.get('w')||540),h=Math.round(w*16/9);const ow=+(qs.get('ow')||w),oh=Math.round(ow*16/9);
const T=await(await fetch('/audio/timing.json')).json();const Ls=T.lines;const FPS=30;
const ff=new FontFace('NS','url(/assets/font/NotoSansJP.ttf)');await ff.load();document.fonts.add(ff);
const cv=document.createElement('canvas');const ren=new THREE.WebGLRenderer({canvas:cv,preserveDrawingBuffer:true,antialias:false});ren.setSize(w,h,false);ren.shadowMap.enabled=true;ren.shadowMap.type=qs.get('sh')=='1'?THREE.PCFShadowMap:THREE.PCFSoftShadowMap;ren.outputColorSpace=THREE.LinearSRGBColorSpace;
const out=document.createElement('canvas');out.width=ow;out.height=oh;document.body.append(out);const g2=out.getContext('2d');g2.imageSmoothingQuality='high';
const scene=new THREE.Scene();const cam=new THREE.PerspectiveCamera(45,w/h,.15,600);
await buildWorld(scene,ren);const draw=pipeline(ren,scene,w,h,scene.userData);buildProps(scene);await loadChars(scene,10);refresh();
const RND=rng(99),RV=[...Array(4000)].map(()=>RND());const rv=i=>RV[((i%4000)+4000)%4000];
// ballistic burst
function burst(t,t0,x,y,z,n,seed,o={}){n=Math.round(n*2.1);const u=t-t0;const life=o.life||.9;if(u<0||u>life*1.3)return;const sp=o.sp||4,up=o.up||5,r0=o.r||.3,sz=(o.sz||.12)*.62,c=o.c||[.95,.99,1];for(let i=0;i<n;i++){const k=seed*31+i*5;const a=rv(k)*6.283,q=rv(k+1),v=sp*(.3+.7*rv(k+2)),vy=up*(.35+.65*rv(k+3));const L=life*(.6+.7*rv(k+4));if(u>L)continue;const f=u/L;const yy=y+vy*u-4.9*u*u*(o.g??1);if(o.floor!==undefined&&yy<o.floor)continue;W.p.add(x+Math.cos(a)*(r0*q+v*u*.55),yy,z+Math.sin(a)*(r0*q+v*u*.55),sz*(.6+rv(k+2)*.9)*(1+f*(o.grow||.6)),c[0],c[1],c[2],(o.al||.9)*(1-f*f))}}
function camera(u,K){K=K.map(q=>Math.abs(q[1][0])<3.5?[q[0],[q[1][0]*.5,q[1][1],q[1][2]],q[2],q[3]]:q); // K: [[u,pos,look,fov]...]
 let i=0;while(i<K.length-2&&u>K[i+1][0])i++;const a=K[i],b=K[i+1]||a;if(CK.k){const f=q=>{const L=q[2].slice(),P=q[1].map((v,i)=>L[i]+(v-L[i])*CK.k);P[1]=q[1][1];L[1]-=CK.dy;return[q[0],P,L,q[3]]};return cam0(u,f(a),f(b))}return cam0(u,a,b)}
const CK={k:0,dy:0};function cam0(u,a,b){let k=clamp((u-a[0])/((b[0]-a[0])||1));k=k*k*(3-2*k)*.55+k*.45;const P=V(...a[1]).lerp(V(...b[1]),k),L=V(...a[2]).lerp(V(...b[2]),k);cam.position.copy(P);cam.fov=lerp(a[3]||45,b[3]||45,k);cam.updateProjectionMatrix();cam.lookAt(L);return L}
const shake=(t,t0,a,d=.45)=>{const u=t-t0;if(u<0||u>d)return;const k=a*(1-u/d)**2;cam.position.x+=k*Math.sin(u*71);cam.position.y+=k*Math.sin(u*83+1)};

const sign=(x,y,z,s,ry=0)=>{G.sign.visible=true;G.sign.position.set(x,y,z);G.sign.scale.setScalar(s*1.25);G.sign.rotation.set(0,ry,0)};

const FY=.27;// crowd positions are remapped so everybody stays inside the narrow portrait frame
let TIER=0;const at=(i,x,z,yaw,pose,t,o={})=>{const a=Math.abs(x),s=Math.sign(x);if(TIER==1&&a>3.3){if(a<5.3){x=s*2.3;z=4.3}else{x=s*3.6;z=1.8}o={s:1.45,...o}}if(TIER==2&&a>3.3){x=s*3.35;z=2.4;o={s:1.45,...o}}return put(i,V(x,(o.y??FY),z),yaw,pose,t,o)};
const spark=(t,t0,x,y,z,n=50,sd=700,o={})=>burst(t,t0,x,y,z,n,sd,{sp:5,up:4,sz:.11,c:[4,2.5,.7],life:.6,...o});
const show=(g,x=0,y=FY,z=0,s=1)=>{g.visible=true;g.position.set(x,y,z);g.rotation.set(0,0,0);g.scale.setScalar(s);return g};
const jet=(()=>{const m=new THREE.Mesh(new THREE.BufferGeometry(),W.streamMat(.95));m.renderOrder=12;m.frustumCulled=false;m.visible=false;W.S2.add(m);return(P,r=.2)=>{m.visible=true;m.geometry.dispose();m.geometry=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P),24,r,12)}})();const wMesh=[W.S2.children[W.S2.children.length-1]];
const fall=(t,t0,y0,y1)=>{const u=Math.max(0,t-t0);const y=y0-.5*26*u*u;if(y>y1)return y;const T1=Math.sqrt(2*(y0-y1)/26);const v=u-T1;return y1+.35*Math.exp(-v*6)*Math.abs(Math.sin(v*14))};
const steam=(t,x,y,z,n=60,r=2.2,h=5,al=.16,sd=0)=>{for(let i=0;i<n;i++){const p=(t*(.22+.12*rv(i+sd))+rv(i+sd+300))%1,a=rv(i+sd+600)*6.283,q=Math.sqrt(rv(i+sd+900))*r;W.p.add(x+Math.cos(a)*q*(1+p*.5)+Math.sin(t*1.3+i)*.25*p,y+p*h,z+Math.sin(a)*q,.35+1.0*p,.95,.97,1,al*Math.sin(p*3.14159))}};
const conf=(t,t0)=>{const pal=[[1.4,.2,.1],[1.5,1,.1],[.2,.6,1.5],[.3,1.2,.3],[1.4,.4,.9]];for(let i=0;i<240;i++){const u=t-t0-rv(i)*.7;if(u<0)continue;const x=(rv(i+1000)*2-1)*10,z=(rv(i+1300)*2-1)*6+1;const y=15-u*(2.6+2*rv(i+1600))+Math.sin(u*5+i)*.2;if(y<.4)continue;const c=pal[i%5];W.p.add(x+Math.sin(u*2.4+i)*.7,y,z,.10+.06*Math.abs(Math.sin(u*9+i)),c[0],c[1],c[2],.95)}};
const drop=(t,land,h=9,d=.45)=>t<land?h*(1-Math.pow(clamp((t-land+d)/d),2)):.22*Math.exp(-(t-land)*7)*Math.abs(Math.sin((t-land)*22));
const gl=(x,y,z,s=.08,a=.9,c=[.5,3.2,4])=>W.p.add(x,y,z,s,c[0],c[1],c[2],a);const HOT=[4,.5,.2],GOLD=[4,2.4,.5],CY=[1,3,4];
const two=(t,a,b,o={})=>{at(0,-3.9,2.6,.55,a,t,o.a);at(2,3.9,2.4,-.5,b,t,o.b)};
const CY0=FY+4.3;const O3=new THREE.Object3D();
const swing=(t,t0,a=.12)=>1+a*Math.exp(-(t-t0)*7)*Math.sin((t-t0)*24)*(t>t0);
const ringL=(t,x,y,z,r,c=GOLD,n=60,a=.95)=>{for(let i=0;i<n;i++){const q=i/n*6.283+t*2;gl(x+Math.cos(q)*r,y+Math.sin(q)*r,z,.085,a,c)}};
const ringH=(t,x,y,z,r,c=GOLD,n=60,a=.95)=>{for(let i=0;i<n;i++){const q=i/n*6.283+t*2;gl(x+Math.cos(q)*r,y,z+Math.sin(q)*r,.085,a,c)}};
const cross=(x,y,z,s=1.8,a=.95)=>{for(const k of[1,-1])for(let i=0;i<44;i++){const u=(i/43-.5)*2*s;gl(x+u,y+u*k*.9,z,.13,a,HOT)}};
const Y_=V(0,1,0);const rod=(m,a,b,r=.05)=>{const d=b.clone().sub(a),l=d.length()||.001;m.visible=true;m.position.copy(a).addScaledVector(d,.5);m.quaternion.setFromUnitVectors(Y_,d.normalize());m.scale.set(r,l,r);return m};
const inst=(m,n,f)=>{m.visible=true;for(let i=0;i<m.count;i++){O3.position.set(0,0,0);O3.rotation.set(0,0,0);O3.scale.setScalar(1);if(i>=n||f(O3,i)===false)O3.scale.setScalar(0);O3.updateMatrix();m.setMatrixAt(i,O3.matrix)}m.instanceMatrix.needsUpdate=true};
const land=(t,t0,h=9,d=.35)=>t<t0?h*(1-Math.pow(clamp((t-t0+d)/d),2)):.2*Math.exp(-(t-t0)*7)*Math.abs(Math.sin((t-t0)*22));
const bub=(t,x,y0,y1,z,n,w=.5,sd=0)=>{for(let i=0;i<n;i++){const p=(t*(.7+.5*rv(i+sd))+rv(i+sd+4))%1;gl(x+(rv(i+sd+7)*2-1)*w+.08*Math.sin(t*6+i),lerp(y0,y1,p),z+(rv(i+sd+8)-.5)*.5,.05+.07*rv(i+sd+2),.85*Math.sin(p*3.1),[1.5,1.9,2.1])}};
const smoke=(t,x,y,z,n=40,r=.6,h=2,c=[.75,.75,.78],al=.35,sd=0)=>{for(let i=0;i<n;i++){const p=(t*(.5+.3*rv(i+sd))+rv(i+sd+30))%1,a=rv(i+sd+60)*6.283;W.p.add(x+Math.cos(a)*r*(.4+p),y+p*h,z+Math.sin(a)*r*(.4+p),.18+.5*p,c[0],c[1],c[2],al*Math.sin(p*3.14))}};
const {coneP,FULL,HALF}=BB;const SA=.36,CA=Math.sqrt(1-SA*SA);
const sh=(n,x,y,z,sa,o={})=>{const s=G[n+'S'];s.sa=sa;s.f=o.f||null;const m=show(G[n],x,y,z,o.s||1);m.userData.up();m.rotation.set(o.rx||0,o.ry||0,o.rz||0);return m};
// flat disc centred at the origin (disc centre), front view tilt
const flat=(bend=0)=>(x,z,o)=>[x,o+bend*(x*x+0*z)*-.25,z-2.1];
const scoop=(n,x,y,z,s,sy=1)=>{const g=show(G[n],x,y,z,1);g.scale.set(s,s*sy,s);return g};
const cone=(x,y,z,s=1,o={})=>sh(o.n||'A',x,y,z,SA,{s,ry:o.ry??2.6,rz:o.rz||0,rx:o.rx||0});
const TOPY=4.2*.62*CA;// height where the rim is lowest-ish
const lined=(m,y,s,ri,ro,u0,u1,sec=HALF,x=0,z=0)=>{show(m,0,0,0);sweep(m.geometry,[sec],u=>{const q=lerp(u0,u1,u);return{x,y:y+q*CA*4.2*s,z,th:0,ri:Math.max(.001,q*4.2*SA*s*ri),ro:Math.max(.01,q*4.2*SA*s*ro+.03)}},30);return m};
const shards=(t,t0,x,y,z,n=60,sp=1)=>inst(G.sh,n,(o,i)=>{const u=t-t0;if(u<0)return false;const a=rv(i)*6.283,r=rv(i+90)*1.7,v=(1.5+3*rv(i+200))*sp;const px=x+Math.cos(a)*(r+v*u*.55),pz=z+Math.sin(a)*(r*.7+v*u*.5),py=Math.max(FY+.06,y+(2+4*rv(i+300))*sp*u-9*u*u);const g=py<=FY+.07;o.position.set(px,py,pz);const q=g?0:u;o.rotation.set(g?-1.57:q*7*rv(i+4)-1.2,rv(i+5)*6+q*3,rv(i+6)*6);o.scale.setScalar(.7+.5*rv(i+7))});
const SH={
hook(t,S,E,c){const k=ss(c[1]-.25,c[2]+.05,t);show(G.iron,0,FY+1.65,-.6,.92);G.lid.rotation.x=-1.25*ss(S,c[1]-.2,t);const y=lerp(FY+2.2,FY+2.6,k);if(t<c[2]+.05)sh('H',0,y+1.1*Math.sin(k*3.14)*.5,lerp(-2.5,-.4,k),lerp(1,SA,k),{ry:lerp(0,2.6,k)});else{const s=swing(t,c[2]+.05,.14);cone(0,y+.12*Math.sin(t*4),.4,1*s,{ry:2.6+.5*Math.sin(t*2)})}
  if(t>c[3]-.05){scoop('i0',0,y+4.05+land(t,c[3],5),.4,1.42);spark(t,c[3],0,y+4,.8,100,60,{c:GOLD,sp:7});ringL(t,0,y+2.8,-.2,3.4,GOLD,70)}steam(t,0,FY+2.2,-.6,30,1.8,3,.13);
  camera((t-S)/(E-S),[[0,[-2.8,6.8,13.5],[0,3.6,0],46],[1,[2.2,6.0,14.6],[0,4.6,0],47]]);const j=t>c[3];two(t,j?'cheer':'point',j?'dance':'direct')},
mold(t,S,E,c){const y=FY+1.6;show(G.mold,0,y,0,1.12);const p=ss(S+.1,c[2],t),f=ss(c[2]-.15,c[3]+.3,t);const top=lerp(.0,.5,ss(S+.1,c[3],t));
  if(p>.05){show(G.ms,0,0,0);const u1=.92;sweep(G.ms.geometry,[HALF],u=>{const q=lerp(.05,u1,u),r=q*4.2*.38*1.05*1.12,w=.34*(1-f*.86*q)*p*(1+.25*Math.sin(u*14-t*6)*(1-f));return{x:0,y:y+q*3.95*1.12,z:0,th:0,ro:r,ri:Math.max(.001,r-w)}},30)}
  show(G.mb,0,0,0);sweep(G.mb.geometry,[HALF],u=>{const q=top*u;return{x:0,y:y+.06+q*3.95*1.12,z:0,th:0,ro:Math.max(.02,q*4.2*.38*1.07*1.12),ri:.001}},14);
  for(let i=0;i<70*f;i++){const q=(t*.7+rv(i))%1,h=lerp(.9,top,q),a=Math.PI*(1+.1+.8*rv(i+9)),r=h*4.2*.38*.9*1.12;gl(Math.cos(a)*r,y+h*3.95*1.12,-Math.abs(Math.sin(a)*r)+.1,.13,.9*Math.sin(q*3.1),[2.4,1.7,.5])}
  if(t<c[1]+.3){const g=show(G.jug,1.6,y+5.6,.2,1.1);g.rotation.z=1.7;jet([V(.4,y+6.2,.1),V(.1,y+5.4,.1),V(0,y+3,.1),V(0,y+.8,.1)],.13)}
  if(t>c[3]){cross(0,y+3.1,1.4,1.1,ss(c[3],c[3]+.15,t));ringL(t,0,y+1.0,1.2,.95,HOT,40)}
  camera((t-S)/(E-S),[[0,[2.6,6.8,14],[0,4.2,0],46],[1,[-1.2,4.8,12.6],[0,3.9,0],45]]);const j=t>c[3];two(t,j?'shrug':'direct',j?'panic':'point',{a:{face:j?'sad':'smile'},b:{face:j?'shock':'smile'}})},
flat(t,S,E,c){const b=c[3]-.03,k=ss(c[2]-.25,b,t),y=CY0-.2;if(t<b)sh('A',0,y+.05*Math.sin(t*60)*k,0,1,{f:flat(k*.75),rx:.95});else{shards(t,b,0,y,0,80,1.25);spark(t,b,0,y,.6,110,62,{c:GOLD,sp:8})}
  put(1,V(-2.2,FY,.9),1.1,t<b?'pull':'faint',t,{s:1.9,face:t<b?'smile':'shock'});put(3,V(2.2,FY,.9),-1.1,t<b?'pull':'faint',t,{s:1.9,face:t<b?'smile':'shock'});
  camera((t-S)/(E-S),[[0,[-1.8,6.2,14],[0,3.8,0],46],[1,[2.6,5.0,12.8],[0,3.6,0],46]]);shake(t,b,.3)},
soft(t,S,E,c){const b=c[2]-.05,k=ss(b,c[3]+.25,t),wob=Math.sin(t*16)*.12*(t>b?1:0)*(1-k*.4),x0=0,y0=FY+1.0;
  const f=(x,z,o)=>{const rho=Math.hypot(x,z),ph=Math.atan2(x,z);const p=coneP(rho,ph,SA,-o);const h=p[1]/3.9,a=k*2.1*ss(.25,1,h)+wob*h;const X=p[0]*(1+.25*k*h),yy=p[1];const cy=yy-1.2;return h<.3?[X,yy,p[2]]:[X*Math.cos(a)+cy*Math.sin(a),1.2+cy*Math.cos(a)-X*Math.sin(a),p[2]]};
  sh('S',x0,y0,0,SA,{f,ry:0});const fall=t>c[3]-.05,uf=Math.max(0,t-c[3]+.05);const ang=k*2.1;let ix=(2.9)*Math.sin(ang),iy=y0+1.2+2.9*Math.cos(ang);if(t<b)iy+=land(t,b,6);if(fall){iy=Math.max(FY+.75,iy-9*uf*uf);ix+=.5*uf}scoop('i0',ix,iy,.1,1.4*(fall&&iy<FY+.8?1.1:1),fall&&iy<FY+.8?.7:1);if(fall&&iy<FY+.8){show(G.puddle,ix,FY+.04,.2).scale.set(2.2*ss(0,.7,uf),1,1.8*ss(0,.7,uf));spark(t,c[3]+.3,ix,FY+.6,.8,60,63,{c:[2.4,1,1.5]})}
  camera((t-S)/(E-S),[[0,[-2.4,5.6,13.6],[.2,3.6,0],46],[1,[1.8,5.0,14.4],[.7,3.2,0],46]]);const j=t>c[2];two(t,j?'panic':'direct',j?'shrug':'akimbo',{a:{face:j?'shock':'smile'},b:{face:j?'sad':'smile'}});shake(t,c[3]+.3,.15)},
hot(t,S,E,c){const lift=ss(S+.1,c[1]+.1,t),d=ss(c[1]-.1,c[2]+.2,t),y=lerp(FY+2.2,CY0+1.2,lift);show(G.iron,0,FY+1.65,-1.6,.95);G.lid.rotation.x=-1.35;const sw=Math.sin(t*5)*.12;
  sh('H',0,y,lerp(-1.6,.4,lift),1,{f:(x,z,o)=>{const X=x,a=Math.abs(X),L=.75;const q=Math.max(0,a-L);const b=d*1.45,bend=q>0?b*ss(0,.5,q):0;return[Math.sign(X)*(Math.min(a,L)+q*Math.cos(bend))+sw*q*d,o-q*Math.sin(bend)-.25*d*Math.sin(z*1.6)*q*.3,(z-2.1)*(1-.05*d)]},rx:.35});
  steam(t,0,y-.3,.4,50,1.9,3,.17,20);for(let i=0;i<30;i++)gl((rv(i)-.5)*3.6,y-.4+((t*.8+rv(i+9))%1)*1.4,1.4*rv(i+7),.07,.7,[4,1.4,.3]);show(G.core,0,0,0).visible=false;
  put(1,V(-1.0,FY,1.4),.3,'carry',t,{s:1.6,face:t>c[3]?'shock':'joy'});put(3,V(1.0,FY,1.4),-.3,'carry',t,{s:1.6,face:'joy'});if(t>c[3])ringL(t,0,y-.8,1.8,2.7,GOLD,60);
  camera((t-S)/(E-S),[[0,[2.4,7.0,12.0],[0,4.2,0],46],[1,[-1.6,6.0,11],[0,4.8,0],46]])},
burn(t,S,E,c){const b=c[2]-.05,u=Math.max(0,t-b),k=ss(S+.1,b,t)*.5;const y=FY+3.0+(t>b?3.2*Math.sin(Math.min(1,u*1.1)*3.14):0);sh('H',0,Math.max(FY+.3,y),.2,lerp(1,.62,k),{ry:3.14+u*3,rx:.4+u*2});steam(t,0,y,.4,40,1.6,3,.18,30);
  const jump=t>b?Math.abs(Math.sin(u*6.5))*1.5*Math.exp(-u*.5):0;put(1,V(-1.7-.3*u,FY+jump,1.6),.9+u*4,t>b?'panic':'crank',t,{s:1.7,face:t>b?'shock':'smile'});put(3,V(1.7+.3*u,FY+(t>b?Math.abs(Math.sin(u*6.5+1.3))*1.4:0),1.6),-.9-u*4,t>b?'panic':'crank',t,{s:1.7,face:t>b?'shock':'smile'});
  if(t>b)for(const s of[-1,1])for(let i=0;i<24;i++){const q=(t*1.3+rv(i))%1;gl(s*(1.7+.3*u)+(rv(i+3)-.5)*1.2,FY+2.2+jump+q*1.6,2,.14*(1-q),.9,[4,1.3,.3])}spark(t,b,0,FY+3,1.2,110,64,{c:[4,1.4,.3],sp:7});
  camera((t-S)/(E-S),[[0,[-2.6,5.4,13.4],[0,3.4,0],46],[1,[1.6,4.4,13],[0,3.4,0],46]]);shake(t,b,.2)},
slow(t,S,E,c){const cr=c[2]+.1,b=c[2]+.12,k=ss(c[1]+.1,b,t);if(t<b)sh('A',0,FY+3.1,0,1,{f:flat(k*.6),rx:.7});else{shards(t,b,0,FY+3.1,.2,80,1);spark(t,b,0,FY+3.1,.8,80,65,{c:CY,sp:6})}if(t<b)for(let i=0;i<46;i++){const q=(t*.6+rv(i))%1;gl((rv(i+3)-.5)*4.6,FY+6-q*3.2,1.2*rv(i+7),.09,.9*Math.sin(q*3.1),[1.4,2.6,4])}
  const g=show(G.clk,1.75,FY+6.6,0,1.05);G.h1.rotation.z=-(t-S)*7;put(1,V(-1.9,FY,1.5),.7,t>b?'faint':'shrug',t,{s:1.6,face:t>b?'shock':'smile'});put(3,V(1.9,FY,1.5),-.7,t>b?'panic':'akimbo',t,{s:1.6,face:t>b?'shock':'smile'});
  camera((t-S)/(E-S),[[0,[2.4,5.8,14],[0,4.4,0],46],[1,[-1.8,5.4,13.6],[0,4.0,0],46]]);shake(t,b,.22)},
wrap(t,S,E,c){const w0=c[2]-.2,w1=c[3]+.25,k=ss(w0,w1,t),cm=ss(c[1]-.2,c[1]+.35,t);const y=lerp(FY+2.3,FY+1.7,cm);show(G.iron,0,FY+1.65,-2.4,.95);G.lid.rotation.x=-1.35;
  const spin=(t-w0)*9*(t>w0?1:0)*(1-ss(w1-.2,w1+.3,t)*.0);const sp=t<w1?Math.max(0,t-w0)*10:(w1-w0)*10;const co=show(G.core,0,y+.05+lerp(6,0,cm),.6);co.rotation.y=sp;sh('H',0,y,.6,lerp(1,SA,k),{ry:3.14+sp});
  if(k>0&&k<1)for(let i=0;i<60;i++){const a=t*14+i*.12,h=rv(i)*3.6;gl(Math.cos(a)*(h*.45+.6),y+h,.6+Math.sin(a)*(h*.45+.6),.1,.9*(1-i/60),GOLD)}spark(t,w1,0,y+2.4,1.4,120,66,{c:GOLD,sp:7});steam(t,0,y+1,.4,24,1.5,3,.12,40);
  camera((t-S)/(E-S),[[0,[-3.0,8.4,13],[0,3.6,0],46],[1,[2.2,5.8,13.2],[0,4.0,0],46]]);const j=t>w1;two(t,j?'cheer':'crank',j?'dance':'crank')},
cool(t,S,E,c){const o=ss(c[3]-.1,c[3]+.4,t),y=FY+1.8;cone(0,y,.4,swing(t,c[3]+.1,.1),{n:t<c[2]+.3?'H':'A',ry:2.6+(t-S)*.7});if(o<1)show(G.core,0,y+.05+7*o*o,.4).rotation.y=t;const w=1-ss(c[2]+.3,c[3],t);for(let i=0;i<90*w;i++){const q=(t*1.1+rv(i))%1;gl(lerp(-4,4,q),y+.4+rv(i+4)*4,.4+(rv(i+8)-.5)*3,.09,.8*Math.sin(q*3.1),[1.2,2.8,4])}
  for(let i=0;i<30;i++)if(t>c[3])gl((rv(i)-.5)*3,y+rv(i+3)*4,1.8,.09,Math.abs(Math.sin(t*5+i)),GOLD);spark(t,c[3]+.1,0,y+2.4,1.5,120,67,{c:GOLD,sp:7});
  camera((t-S)/(E-S),[[0,[2.6,4.4,12.6],[0,4.0,0],46],[1,[-2.0,5.2,13.4],[0,4.1,0],46]]);const j=t>c[3];two(t,j?'cheer':'point',j?'dance':'akimbo')},
reveal(t,S,E,c){const a=c[2]-.06;if(t<a){sh('A',0,CY0-.6,0,1,{f:flat(.35*ss(c[1]-.1,c[1]+.4,t)*(1+.1*Math.sin(t*30))),rx:1.05});if(t>c[1]+.35)cross(0,CY0-.3,2.4,1.9,ss(c[1]+.35,c[1]+.5,t));camera((t-S)/(a-S),[[0,[-2.2,5.8,13.6],[0,4,0],45],[1,[-.4,5.4,12.6],[0,4,0],45]]);two(t,'shrug','shrug',{a:{face:'sad'},b:{face:'sad'}})}
  else{const k=ss(a,a+.45,t),cl=ss(a+.75,a+1.2,t),y=FY+1.7;sh(cl>.5?'A':'H',0,y,.6,lerp(1,SA,k),{ry:3.14+k*4,s:swing(t,a+1.0,.12)});if(cl<1)show(G.core,0,y+.05+7*ss(a+.9,a+1.4,t),.6).rotation.y=t*4;spark(t,a+.05,0,y+2,1.4,150,68,{c:GOLD,sp:8});for(let i=0;i<80;i++){const q=(t*1.2+rv(i))%1;gl(lerp(-4,4,q),y+rv(i+4)*4.4,2-rv(i+8)*2,.10,.85*Math.sin(q*3.1)*ss(a+.5,a+.8,t),[1.2,2.8,4])}ringL(t,0,y+2.3,0,3.3,GOLD,80);
   camera((t-a)/(E-a),[[0,[2.6,7.6,12.4],[0,3.6,0],46],[1,[-1.2,5.4,13.6],[0,4,0],46]]);shake(t,a+.05,.18);two(t,'cheer','dance')}},
drip(t,S,E,c){const y=FY+3.2;cone(0,y,.4,.92,{ry:2.6});scoop('i0',0,y+3.75,.4,1.35);const d=t>c[1]-.05;if(t>c[1]-.1)ringL(t,0,y+.1,.9,.5,HOT,34,.9);if(d)for(let i=0;i<7;i++){const T=.42,p=((t-c[2]+3)/T+i*.14)%1;const yy=y-.05-p*p*(y-FY);gl(.0+.04*Math.sin(i),yy,.45,.2,.95,[2.2,.85,1.35]);if(p>.9)burst(t,t-.02,0,FY+.2,.6,5,70+i,{c:[2.2,.9,1.4],life:.3,sp:2,up:2})}
  const g=ss(c[2],E+.2,t);if(g>0)show(G.puddle,0,FY+.04,.6).scale.set(1.7*g,1,1.4*g);
  camera((t-S)/(E-S),[[0,[2.4,6.2,14.6],[0,4.6,0],46],[1,[-1.6,3.8,12.6],[0,3.9,0],46]]);const j=t>c[2];two(t,j?'panic':'cheer',j?'shrug':'point',{a:{face:j?'shock':'joy'},b:{face:j?'sad':'smile'}})},
choco(t,S,E,c){const y=FY+1.5,s=1.15;lined(G.half,y,s,.93,1.0,.0,.93,HALF);const f=ss(c[2]-.35,c[3]+.1,t),pl=ss(c[3]-.2,c[3]+.4,t);if(f>.01)lined(G.chL,y,s,.84,.93,lerp(.92,.02,f),.92,HALF);if(f>.3)lined(G.tipC,y,s,0,.9,.0,.06+.12*pl,HALF);
  if(t<c[3]+.2&&t>S+.1)for(const x of[-.8,.8])for(let i=0;i<14;i++)gl(x+(rv(i)-.5)*.2,lerp(y+8,y+4.4,((t*2+i/14)%1)),.0,.17,.95,[.34,.13,.05]);
  if(t>c[3]){ringL(t,0,y+.35,1.2,.8,GOLD,44);spark(t,c[3]+.1,0,y+.4,1.2,80,71,{c:GOLD})}
  camera((t-S)/(E-S),[[0,[-2.6,7.0,14],[0,4.2,0],46],[1,[1.6,4.6,12.6],[0,3.7,0],45]]);const j=t>c[3];two(t,j?'cheer':'direct',j?'dance':'point')},
damp(t,S,E,c){const y=FY+1.5,s=1.15;lined(G.half,y,s,.93,1.0,0,.93,HALF);lined(G.chL,y,s,.84,.93,.02,.92,HALF);lined(G.halfI,y,s,0,.83,.14,.9,HALF);scoop('i0',0,y+4.65,-.1,1.55);for(let i=0;i<70;i++){const q=(t*.9+rv(i))%1,sd=i%2?1:-1,h=.25+.62*rv(i+3);const r=h*4.2*SA*s*.86;const hit=q<.5?q*2:1-(q-.5)*2*.7;gl(sd*r*hit,y+h*3.9*s+(q>.5?(q-.5)*.9:0),.12,.14,.95*Math.sin(q*3.14),[.8,2.4,4]);if(Math.abs(q-.5)<.07)gl(sd*r,y+h*3.9*s,.15,.26,.9,GOLD)}
  camera((t-S)/(E-S),[[0,[1.8,4.6,12.4],[0,3.9,0],45],[1,[-2.2,5.4,13],[0,4.0,0],46]]);two(t,t>c[2]?'cheer':'point',t>c[2]?'dance':'akimbo')},
scoop(t,S,E,c){const y=FY+1.1,T=[c[1]-.1,c[2]-.15,c[2]+.15];cone(0,y,.3,.86,{ry:2.6+.2*Math.sin(t*3)});['i0','i1','i2'].forEach((n,i)=>{if(t>T[i]-.35){const sq=t>T[i]?1-.14*Math.exp(-(t-T[i])*7)*Math.cos((t-T[i])*24):1;scoop(n,0,y+3.45+i*1.3+land(t,T[i],5),.3,1.32-.12*i,sq);spark(t,T[i],0,y+3.6+i*1.3,1.3,60,72+i,{c:[[2.6,1.2,1.8],[3,2.6,1.6],[1,2.6,1.6]][i],sp:6})}});
  camera((t-S)/(E-S),[[0,[-2.4,5.4,14],[0,4.4,0],46],[1,[2.0,5.6,15.4],[0,5.0,0],47]]);shake(t,T[2],.1);two(t,'cheer','dance')},
end(t,S,E,c){conf(t,S-.1);const y=FY+2.55+.1*Math.sin(t*4);cone(0,y,.2,.74,{ry:2.6+t});['i0','i1','i2'].forEach((n,i)=>scoop(n,0,y+2.95+i*1.12,.2,1.15-.1*i));ringL(t,0,y+3,-.6,3.3,GOLD,70,.7);put(0,V(-1.35,FY,1.3),.5,'carry',t,{s:1.4,face:'joy'});put(1,V(1.35,FY,1.3),-.5,'carry',t,{s:1.4,face:'joy'});put(2,V(-2.6,FY,2.8),.5,'cheer',t,{s:1.3});put(3,V(2.6,FY,2.8),-.5,'dance',t,{s:1.3});put(4,V(-.8,FY,3.6),.1,'dance',t,{s:1.25});put(5,V(.8,FY,3.6),-.1,'cheer',t,{s:1.25});
  camera((t-S)/(E-S),[[0,[-2.8,5.0,14.5],[0,4.0,0],47],[1,[2.6,6.2,15.6],[0,4.4,0],47]])},
gag(t,S,E,c){show(G.stall,0,FY,-1.2,.95);const n=Math.round(10*(1-ss(S+.1,c[2]-.2,t))),b=c[3]-.1;inst(G.pl,10,(o,i)=>{if(i>=n){const u=t-(S+.1+(10-i)*.08);if(u>.8)return false;o.position.set(1.6+u*7,FY+2.1+i*.13+u*3,-.8);o.scale.setScalar(.6);return}o.position.set(1.6,FY+2.0+i*.13,-.8);o.scale.setScalar(.6)});
  if(t>c[1]-.1&&t<b)scoop('i0',-.3,FY+2.7+.08*Math.sin(t*9),-.6,.75);if(t>=b){const y=FY+2.1;cone(-.3,y,-.2,.52*swing(t,b,.2),{ry:2.6});scoop('i0',-.3,y+2.15,-.2,.76);spark(t,b,-.3,y+1.6,.6,90,75,{c:GOLD});ringL(t,-.3,y+1.4,.4,1.7,GOLD,50)}
  const j=t>b;put(1,V(-1.9,FY,1.5),.5,j?'cheer':t>c[2]?'panic':'direct',t,{s:1.5,face:j?'joy':t>c[2]?'shock':'smile'});put(2,V(2.0,FY,1.7),-.5,j?'dance':'shrug',t,{s:1.45,face:j?'joy':'sad'});
  camera((t-S)/(E-S),[[0,[2.4,5.4,14.6],[0,3.9,0],46],[1,[-1.4,4.8,13],[0,3.7,0],46]])},
};
for(const k in SH){const f=SH[k];SH[k]=(t,S,E,c)=>{if(k=='gag')U.uDusk.value=.5;return f(t,S,E,c)}}
const ids=Ls.map(l=>l.id);const starts=Ls.map((l,i)=>i?l.t-.06:0);starts.push(T.end);window.starts=starts;window.N=Math.round(T.end*FPS);
function captions(t){const w=ow,h=oh;let cur='';cur=Ls[0].caps[0][1];for(const l of Ls)for(const[ct,tx]of l.caps)if(t>=ct-.05)cur=tx;if(t>T.end-.12&&0)cur='';const f=w*.0605;g2.font=`900 ${f}px NS`;g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';const y=h*.72;g2.save();g2.shadowColor='rgba(0,0,0,.45)';g2.shadowBlur=w*.008;g2.shadowOffsetY=w*.003;g2.strokeStyle='#000';g2.lineWidth=w*.0145;g2.strokeText(cur,w/2,y);g2.restore();g2.fillStyle='#fff';g2.fillText(cur,w/2,y)}
window.frame=(t,q=.92,cap=true)=>{let i=ids.length-1;while(i>0&&t<starts[i])i--;hideAll();hideChars();wMesh.forEach(m=>m.visible=false);CK.k=0;TIER=1;CK.k=1.2;CK.dy=1.0;W.p.n=0;U.uT.value=t;U.uClipX.value=1e3;U.uDusk.value=0;U.uRing.value=0;BB.DRY.value.set(9,9,9,9);
 const c=Ls[i].caps.map(x=>x[0]);SH[ids[i]](t,starts[i],starts[i+1],c);cam.updateMatrixWorld();
 const Lt=scene.userData.L,sd=scene.userData.sun;const dir=new THREE.Vector3();cam.getWorldDirection(dir);const foc=cam.position.clone().addScaledVector(dir,Math.min(cam.position.length()*.95,26));foc.y=0;const ext=clamp(cam.position.length()*.9,16,46);Lt.target.position.copy(foc);Lt.position.copy(foc).addScaledVector(sd,90);const s=Lt.shadow.camera;s.left=s.bottom=-ext;s.right=s.top=ext;s.near=5;s.far=190;s.updateProjectionMatrix();Lt.target.updateMatrixWorld();
 draw(cam);g2.drawImage(cv,0,0,ow,oh);if(cap)captions(t);return q?out.toDataURL('image/jpeg',q):0};
window.dbg={scene,ren};window.ready=1;
