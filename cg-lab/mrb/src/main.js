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
const TC=new THREE.Color();
const ic=(m,n,f,cf)=>{inst(m,n,f);for(let i=0;i<m.count;i++){const q=i<n?cf(i):[1,1,1];TC.setRGB(q[0],q[1],q[2]);m.setColorAt(i,TC)}m.instanceColor.needsUpdate=true};
const mar=(x,y,z,s,ry=0,rx=.2,rz=.12)=>{const g=show(G.mb,x,y,z,s);g.rotation.set(rx,ry,rz);return g};
const HOTC=[3,1.15,.3],COOL=[.55,.9,1.15];const mixc=(a,b,k)=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k)];
const blob=(m,x,y,z,s,t,amp,flat=-2,sq=1)=>{show(m,x,y,z,s);BB.blobSet(m,t,amp,flat,sq);return m};
const swRib=(t,x,y,z,s,tw,w,ph)=>{G.sw.forEach((m,i)=>{BB.ribGeo(m.geometry,{h:1,a0:i*2.094,tw,w,s0:.04,bend:.08,ph,n:48});show(m,x,y,z,s).scale.set(s,s*3.4,s)})};
const pipe=(x,y,z,r,h)=>{show(G.flow,x,y,z,1).scale.set(r,h,r)};
const SH={
 hook(t,S,E,c){const k=c[3]-.05,y=CY0;
  if(t<k){const r=lerp(1.7,2.4,ss(S,k,t));const a=lerp(.38,.03,ss(c[1]-.15,k,t));blob(G.blob,0,y+.3*Math.sin(t*3),0,r*(1+.04*Math.sin(t*11)),t*2.2,a).rotation.y=t*1.4;steam(t,0,y+1.2,0,40,1.4,3.5,.12,10);if(t>c[1])ringL(t*2,0,y,1.2,r+.3,GOLD,50,.7*ss(c[1],c[1]+.2,t))}
  else{mar(0,y,0,2.4*swing(t,k,.16),t*1.7,.25);ringL(t,0,y,1,2.8,GOLD,64,.9*Math.exp(-(t-k)*1.5))}
  spark(t,k,0,y,1.6,130,900,{sp:7,c:GOLD});spark(t,c[1]+.05,0,y+1.8,1,40,901,{c:HOT});
  camera((t-S)/(E-S),[[0,[-3.2,5.6,14.6],[0,4.3,0],46],[.55,[0,5.0,13.4],[0,4.3,0],45],[1,[2.8,5.8,14.2],[0,4.4,0],46]]);shake(t,k,.14);const j=t>k;two(t,j?'cheer':'point',j?'dance':'direct',{a:{face:j?'joy':'smile'},b:{face:'joy'}})},
 paint(t,S,E,c){const y=CY0,h1=c[2]+.3,h2=c[3]+.1,R2=1.35;const pd=t>c[1]-.05;
  let x0=-.6;if(t>h1)x0-=.45*Math.exp(-(t-h1)*4)*Math.sin((t-h1)*9+1.5)+.0;
  let x2;if(t<h1)x2=lerp(7.5,x0+MR2(),ss(c[2]-.25,h1,t));else if(t<h2)x2=x0+MR2()+1.8*Math.sin(Math.PI*(t-h1)/(h2-h1));else x2=x0+MR2()+1.4*eOut(clamp((t-h2)/.5));
  function MR2(){return BB.MR+R2-.05}
  if(!pd){mar(x0,y,0,BB.MR,t*.8);ringL(t,x0,y,.1,2.6,CY,60,ss(c[1]-.4,c[1]-.1,t))}
  else if(t<h1){const g=show(G.pm,x0,y,0,BB.MR*swing(t,c[1]-.05,.08));g.rotation.set(.3,t*1.1,.1)}
  else{mar(x0,y,0,BB.MR*.985,t*1.1,.3,.1);const g=show(G.pw,x0,y,0,BB.MR);g.rotation.set(.3,t*1.1,.1)}
  if(t>c[2]-.3){const g=show(G.pm2,x2,y+.3*Math.sin(t*4),.3,R2);g.rotation.set(t*3,t*2,0)}
  for(const[h,sd]of[[h1,910],[h2,911]]){burst(t,h,x0+BB.MR-.1,y,.8,40,sd,{sp:3,up:3,sz:.16,c:[1.6,.5,1.1],life:1,g:.6});burst(t,h,x0+BB.MR-.1,y,.8,30,sd+5,{sp:3,up:2,sz:.13,c:[1.6,1.4,.3],life:1,g:.6});spark(t,h,x0+BB.MR,y,1.2,40,sd+9)}
  if(t>h1)for(let i=0;i<50;i++){const u=((t-h1)*.6+rv(i+920))%1;gl(x0+(rv(i+921)-.3)*3,y-u*4,.9+rv(i+922),.09,.7*(1-u),i%2?[1.6,.5,1.1]:[.5,1.2,1.6])}
  camera((t-S)/(E-S),[[0,[2.6,6.0,14],[0,4.3,0],46],[.5,[.6,4.8,12.8],[0,4.2,0],45],[1,[-2.4,5.4,13.6],[0,4.3,0],46]]);shake(t,h1,.2);shake(t,h2,.15);const j=t>h1;two(t,j?'panic':'point',j?'shock':'akimbo',{a:{face:j?'shock':'smile'},b:{face:j?'sad':'joy'}})},
 hole(t,S,E,c){const y=CY0,sp=c[3]+.2;const din=ss(c[1]-.25,c[1]+.5,t)-ss(c[2]-.1,c[2]+.2,t);const tip=lerp(5.2,BB.MR-.55,din);
  if(t<sp){mar(0,y,0,BB.MR,.4+.05*Math.sin(t*3),.2,.08);if(din>.05){const g=show(G.dr,tip,y+.4,.4,1);g.rotation.z=.15;G.bit.rotation.x=t*40;for(let i=0;i<20;i++){const u=(t*3+rv(i+930))%1;gl(tip+u*1.2,y+.4+(rv(i+931)-.5)*u*1.5,.6+u,.07,.8*(1-u),[1.5,1.6,1.8])}}
   if(t>c[2]&&t<c[3]+.1)for(let i=0;i<60;i++){const u=(t*1.6+i/60)%1;gl(BB.MR-.4+.15*Math.sin(i),y+.4+3*(1-u),.6,.1,.9,[2.2,.3,.25])}
   const cr=ss(c[3]-.25,sp,t);if(cr>0)for(let b=0;b<4;b++)for(let i=0;i<22;i++){const q=i/21*cr;const px=BB.MR-.5-q*3.2,py=y+.4+(b-1.5)*q*1.1+.18*Math.sin(i*2.3+b)*q;gl(px,py,BB.MR*.75+.3,.06,.95,[2.5,2.8,3])}}
  else{const u=eOut(clamp((t-sp)/.5));for(const[k,s]of[['hA',-1],['hB',1]]){const g=show(G[k],s*u*1.3,y-u*.6+land(t,sp+.45,0,.3),0,BB.MR);g.rotation.set(0,s*u*.6,-s*u*.5)}spark(t,sp,0,y,1.6,100,935,{sp:7,c:[2.5,2.8,3]});burst(t,sp,0,y,1.4,40,936,{sp:4,up:4,sz:.14,c:[1.5,1.9,2.2],life:1})}
  camera((t-S)/(E-S),[[0,[-2.6,5.4,13.8],[0,4.3,0],46],[.6,[1.6,5.0,12.8],[.4,4.2,0],45],[1,[0,6.0,14.4],[0,4.1,0],46]]);shake(t,sp,.25);const j=t>sp;two(t,j?'panic':'crank',j?'faint':'point',{a:{face:j?'shock':'smile'},b:{face:j?'sad':'smile'}})},
 melt(t,S,E,c){U.uDusk.value=.25;show(G.fu,0,FY,-1.2,1);show(G.cru,0,FY+.6,0,1.25);const k=ss(c[2]-.15,c[3]+.4,t);
  ic(G.mi,14,(o,i)=>{const t0=c[1]-.1+i*.07,u=t-t0;if(u<0)return false;const yy=Math.max(FY+1.6+k*.8,FY+8-.5*20*u*u);o.position.set((rv(i+940)-.5)*2.6,yy,(rv(i+941)-.5)*1.6);o.scale.setScalar(.5*(1-k));o.rotation.set(u*3,i,0);if(k>.98)return false},i=>mixc([.7,.95,1.2],HOTC,k));
  if(k>.01){const g=blob(G.blob,0,FY+2.0+k*.5,0,lerp(.6,2.2,k),t*3,lerp(.1,.22,k),-.3,.62);g.rotation.y=t*.7;bub(t,0,FY+2.4,FY+3.6,0,30,1.5,940)}
  for(let i=0;i<14;i++)spark(t,c[1]-.1+i*.07+.35,(rv(i+940)-.5)*2.6,FY+1.8,0,8,945+i,{life:.3});steam(t,0,FY+3,0,50,1.8,3,.1*k+.03,30);
  for(let i=0;i<40;i++){const u=(t*.8+rv(i+950))%1;gl((rv(i+951)-.5)*5,FY+.9+u*4.5,-1.3+rv(i+952),.08,.8*Math.sin(u*3.1),HOT)}
  camera((t-S)/(E-S),[[0,[3.0,6.6,14],[0,3.4,0],46],[.5,[.6,5.6,13],[0,3.3,0],45],[1,[-2.6,5.2,12.6],[0,3.2,0],45]]);const j=t>c[3];two(t,j?'cheer':'point',j?'dance':'crank',{a:{face:'joy'},b:{face:j?'joy':'smile'}})},
 inject(t,S,E,c){const yb=FY+1.9;show(G.cru,0,FY,0,1.6);const f=ss(c[3]-.1,E,t);blob(G.blob,0,FY+1.5+f*.5,0,2.6,t*2.5,.06,-.2,.35).rotation.y=t;
  const top=11,jm=6.6;jet([V(0,top,0),V(.1*Math.sin(t*3),(top+yb)/2,.0),V(0,yb,0)],.5+.04*Math.sin(t*7));
  const g1=ss(c[1]-.15,c[1]+.45,t);if(g1>0){const P=[[G.sR,-3,9.5,-.35],[G.sB,3,9.8,.35],[G.sY,0,11,.0]];P.forEach(([m,x,y,dx],i)=>{const a=V(x,y,.5),e=V(dx,jm+.3*i,.55);rod(m,a,a.clone().lerp(e,g1),.13)})}
  const g2=ss(c[2]-.1,c[2]+.5,t);if(g2>0)for(let k=0;k<3;k++)for(let i=0;i<45;i++){const u=((t*1.3+i/45)%1);if(u>g2)continue;const yy=lerp(jm,yb,u),a=k*2.09+yy*1.3+t*2;gl(Math.cos(a)*.3,yy,.55+Math.sin(a)*.3,.1,.95,[[2.6,.3,.25],[.4,.9,3],[2.8,2.2,.3]][k])}
  spark(t,c[1]+.45,0,jm,.8,40,960,{c:GOLD});spark(t,c[3]+.05,0,yb+.2,1,80,961,{sp:6});ringH(t,0,yb+.1,0,1.4+f,HOT,50,.8*f);steam(t,0,yb,0,30,1.5,2.5,.1,40);
  camera((t-S)/(E-S),[[0,[-2.2,6.6,14.6],[0,4.8,0],46],[.5,[.8,6.0,13.6],[0,4.6,0],46],[1,[2.6,5.4,14],[0,4.2,0],46]]);shake(t,c[3]+.05,.08);const j=t>c[3];two(t,j?'cheer':'direct',j?'dance':'point')},
 swirl(t,S,E,c){const y=CY0,k=ss(c[1]-.2,c[3]+.3,t);pipe(0,y,-.1,2.5,9.5);const w=lerp(.5,1.9,ss(S,c[1]+.3,t));swRib(t,0,y,0,1,lerp(.4,7.5,k),w,-t*2.4);
  bub(t,0,y-4,y+4,.6,40,2,970);for(let i=0;i<40;i++){const u=(t*.9+rv(i+971))%1;gl((rv(i+972)-.5)*4.6,y+4-u*8,.8,.07,.6,[2.4,1.6,.6])}
  if(t>c[3])ringL(t*1.5,0,y,1.4,2.6,GOLD,64,.9*ss(c[3],c[3]+.2,t));spark(t,c[3],0,y,1.5,110,975,{sp:7,c:GOLD});
  camera((t-S)/(E-S),[[0,[0,4.6,11.6],[0,4.3,0],45],[.5,[2.4,5.6,12.6],[0,4.4,0],45],[1,[-1.2,5.0,12.0],[0,4.3,0],44]]);const j=t>c[3];two(t,j?'cheer':'point',j?'dance':'akimbo',{a:{face:j?'joy':'smile'},b:{face:'joy'}})},
 cut(t,S,E,c){const ysc=CY0-.3,s0=c[1]+.05,T=.34;const n=Math.floor((t-s0)/T),ph=t<s0?0:((t-s0)/T)%1;const hang=t<s0?.5+.4*ss(S,s0,t):.15+ph*.9;
  const bot=ysc-hang;show(G.gr,0,(bot+12)/2,0,1).scale.set(.75,12-bot,.75);for(let i=0;i<20;i++){const u=(t*.7+rv(i+980))%1;gl((rv(i+981)-.5)*1.4,bot+u*7,.8,.09,.6,HOT)}
  const cl=t<s0?0:ph<.18?ph/.18:1-ss(.18,.7,ph);const ang=lerp(.55,.02,cl);const g=show(G.sc,1.25,ysc,.1,1);g.rotation.set(.35,0,0);G.scA.rotation.y=ang;G.scB.rotation.y=-ang;
  ic(G.lp,12,(o,i)=>{if(i>n||t<s0)return false;const u=t-(s0+i*T+.06);if(u<0)return false;const fl=FY+.55+(i%3)*.4;const yy=Math.max(fl,ysc-.6-.5*22*u*u);o.position.set(.2*(rv(i+983)-.5)+(yy<=fl?(rv(i+984)-.5)*2.2:0),yy,(rv(i+985)-.5)*1.4+.4);o.scale.setScalar(.7);o.rotation.set(rv(i)*3,rv(i+1)*3,u*2*(yy>fl))},i=>HOTC);
  for(let i=0;i<8;i++){spark(t,s0+i*T+.06,0,ysc,.9,24,986+i,{life:.35});spark(t,s0+i*T+.06+Math.sqrt(2*(ysc-FY-1)/22),0,FY+.7,.5,16,995+i,{life:.3})}
  camera((t-S)/(E-S),[[0,[3.0,7.4,13.2],[0,3.6,0],46],[.5,[1.0,6.6,12.4],[0,3.5,0],45],[1,[-2.6,7.0,13.4],[0,3.5,0],46]]);const j=t>s0;two(t,j?'cheer':'direct',j?'crank':'point')},
 lump(t,S,E,c){show(G.tb,0,FY+1.4,0,1);const l=c[1]-.05,s=2.0,cy=FY+1.6+.62*s;G.bl2.material.color.setRGB(.42,.78,1);const rz=t>c[2]-.1?.28*Math.sin((t-c[2]+.1)*5.5)*Math.exp(-(t-c[2]+.1)*1.2):0;
  const g=blob(G.bl2,0,cy+drop(t,l,8,.4),.2,s,1.3,.24,-.62,.9);g.rotation.set(.2,.5,rz);spark(t,l,0,FY+1.7,1.2,90,1000,{sp:7});burst(t,l,0,FY+1.7,1,30,1001,{sp:4,up:2,sz:.16,c:[.9,.85,.8],life:.8});
  if(t>c[3])cross(0,cy,2.6,1.6,ss(c[3],c[3]+.15,t));if(t>c[2]-.1&&t<c[3])for(let i=0;i<30;i++){const a=rv(i+1002)*6.283;gl(Math.cos(a)*2.6,cy+Math.sin(a)*2.2,1.5,.08,.6,CY)}
  camera((t-S)/(E-S),[[0,[-2.8,6.4,14],[0,3.8,0],46],[.6,[.4,5.4,13],[0,3.6,0],45],[1,[3.0,5.8,13.8],[0,3.7,0],46]]);shake(t,l,.3);const j=t>c[2]-.1;put(1,V(-2.6,FY,1.2),1.2,j?'pull':'point',t,{s:1.4,face:t>c[3]?'sad':'smile'});at(2,3.9,2.4,-.5,t>c[3]?'shrug':'akimbo',t,{face:t>c[3]?'sad':'shock'})},
 mold(t,S,E,c){const y=CY0,cl=ss(S+.05,S+.5,t)-ss(c[1]-.1,c[1]+.35,t);const d=lerp(3.2,0,cl);
  for(const[k,s]of[['moA',-1],['moB',1]])show(G[k],s*d,y,0,1);
  if(t<c[1]-.1){G.bl2.material.color.setRGB(.42,.78,1);blob(G.bl2,0,y,0,BB.MR*.95,t,lerp(.22,.05,cl),-2,1).rotation.y=t}
  else{mar(0,y,0,BB.MR*swing(t,c[1]+.2,.06),.3*Math.sin(t*1.5)+.6,.1,0);const g=show(G.seam,0,y,0,BB.MR*1.01);g.rotation.set(0,Math.PI/2+.3*Math.sin(t*1.5)+.6,0);
   if(t>c[2]-.05){const a=ss(c[2]-.05,c[2]+.15,t),ry=.3*Math.sin(t*1.5)+.6;for(let i=0;i<70;i++){const q=i/70*6.283+t*3;const zz=Math.cos(q)*BB.MR*1.03;gl(-Math.sin(ry)*zz*0+Math.sin(ry)*zz,y+Math.sin(q)*BB.MR*1.03,Math.cos(ry)*zz,.1,.95*a,HOT)}}}
  spark(t,S+.5,0,y+2.6,1,60,1010,{c:[2.5,2.6,2.8]});spark(t,S+.5,0,y-2.6,1,40,1011);spark(t,c[1]+.35,0,y,2.6,60,1012,{c:GOLD});if(t>c[3])cross(0,y,3,1.4,ss(c[3],c[3]+.15,t)*.8);
  camera((t-S)/(E-S),[[0,[-4.6,6.4,13.4],[0,4.3,0],46],[.5,[-2.2,5.6,12.8],[0,4.3,0],45],[1,[-3.8,6.2,13],[0,4.2,0],46]]);shake(t,S+.5,.2);const j=t>c[2];two(t,j?'shrug':'crank',j?'point':'crank',{a:{face:j?'sad':'smile'},b:{face:j?'shock':'smile'}})},
 table(t,S,E,c){const rz=.09*Math.sin((t-S)*6)*ss(c[1],c[1]+.3,t);const g=show(G.tb,0,FY+1.4,0,1);g.rotation.z=rz;const s=2.2,fl=-.55;const h=(.55)*s;
  G.bl2.material.color.setRGB(.5,.85,1.1);const sq=t>c[3]?1-.12*Math.exp(-(t-c[3])*5)*Math.abs(Math.cos((t-c[3])*18)):1;
  const b=blob(G.bl2,Math.sin(rz)*-(.2+h),FY+1.6+h*Math.cos(rz)+drop(t,S+.3,3,.3),.1,s,0,.02,fl,sq);b.rotation.set(0,.4,rz);
  if(t>c[2]-.05)for(let i=0;i<30;i++){const x=(i/29-.5)*2*s*.8;gl(x,FY+1.65,1.5,.1,.95*ss(c[2]-.05,c[2]+.15,t),GOLD)}spark(t,c[3],0,FY+1.7,1.6,70,1020,{sp:6});spark(t,S+.3,0,FY+1.7,1.6,40,1021);
  camera((t-S)/(E-S),[[0,[2.6,6.0,13.6],[0,3.6,0],46],[.55,[-.6,3.0,12.4],[0,2.6,0],45],[1,[-2.6,4.2,13],[0,3.0,0],45]]);shake(t,c[3],.12);
  put(1,V(-3.0,FY,.8),1.3,t>c[1]?'tug':'point',t,{s:1.4,face:t>c[3]?'sad':'smile'});at(2,3.9,2.4,-.5,t>c[3]?'shrug':'akimbo',t,{face:t>c[3]?'sad':'smile'})},
 roll(t,S,E,c){const y0=FY+1.6,R=1.25;for(const[m,z]of[[G.rA,-1.15],[G.rB,1.15]]){const g=show(m,0,y0,z*R,R);g.rotation.x=-t*3.2}
  if(t>c[1]-.05&&t<c[2]+.2)for(let i=0;i<60;i++){const x=-4+i/59*8,a=x/1.1*6.283-t*3.2;gl(x,y0+Math.sin(a)*R*1.02,Math.cos(a)*R+1.2*R-.0,.07,.9*ss(c[1]-.05,c[1]+.2,t),GOLD)}
  const sp=lerp(.9,1.6,ss(c[3]-.1,c[3]+.4,t));const pos=(t-S)*sp;ic(G.lp,9,(o,i)=>{const x=-4.5+((pos+i*1.0)%9);const k=clamp((x+4)/8);o.position.set(x,y0+R*.9+.5,0);const s=.62;o.scale.set(s*(1+.3*(1-k)),s*(1-.22*(1-k)),s*(1+.1*(1-k)));o.rotation.set(-x*4,0,0)},i=>{const x=-4.5+((pos+i*1.0)%9);return mixc(HOTC,COOL,clamp((x+4)/8))});
  for(let i=0;i<9;i++){const x=-4.5+((pos+i)%9);if(x<0)gl(x,y0+R+1.3,.3,.14,.4,HOT)}steam(t,-1.5,y0+1.2,0,30,1.5,2.5,.08,60);spark(t,c[3]-.05,0,y0+1.5,.6,50,1030,{c:GOLD});
  camera((t-S)/(E-S),[[0,[-3.4,8.6,12.4],[0,2.6,0],46],[.5,[0,9.2,11.4],[0,2.4,0],45],[1,[3.2,8.2,12.6],[.4,2.6,0],46]]);const j=t>c[3];two(t,j?'cheer':'crank',j?'dance':'crank',{a:{face:'joy'},b:{face:'smile'}})},
 round(t,S,E,c){const y=CY0+.2,k=ss(c[1]-.3,c[3]+.1,t),R=2.4;for(const[m,z]of[[G.rA,-1],[G.rB,1]]){const g=show(m,0,y-BB.MR-R*.45,z*(R*1.05)-1.0,R);g.rotation.x=-t*2.2}
  if(t<c[3]+.1){G.bl2.material.color.setRGB(...mixc([2.4,1.0,.35],COOL,k));const g=blob(G.bl2,0,y,0,BB.MR*.95,t*.5,lerp(.3,.0,k),-2,lerp(.82,1,k));g.rotation.set(-t*3,0,.15*Math.sin(t*2))}
  else{mar(0,y,0,BB.MR*swing(t,c[3]+.1,.1),0,-t*3,.1);ringL(t,0,y,1.6,2.7,GOLD,64,.9)}
  spark(t,c[3]+.1,0,y,1.8,120,1040,{sp:7,c:GOLD});if(t>c[2])for(let i=0;i<24;i++){const a=rv(i+1041)*6.283+t;gl(Math.cos(a)*2.7,y+Math.sin(a)*2.7,1.2,.08,.7,CY)}
  camera((t-S)/(E-S),[[0,[1.6,5.6,12.4],[0,4.3,0],45],[.5,[-.6,5.0,11.8],[0,4.4,0],44],[1,[-2.0,5.6,12.6],[0,4.4,0],45]]);shake(t,c[3]+.1,.1);const j=t>c[3];two(t,j?'cheer':'point',j?'dance':'akimbo',{a:{face:j?'joy':'smile'},b:{face:'joy'}})},
 reveal(t,S,E,c){const y=CY0,x=t>c[2]-.05,k=x?eOut(clamp((t-c[2]+.05)/.5)):0;
  if(!x){const g=show(G.cs,0,y,.4,BB.MR*(1+.02*Math.sin(t*2)));g.rotation.set(0,.25*Math.sin((t-S)*1.2),.1*(t-S));if(t>c[1])cross(0,y,2.8,1.7,ss(c[1],c[1]+.2,t))}
  else{pipe(0,y,-.1,lerp(.5,2.6,k),9.5*k+.1);swRib(t,0,y,0,lerp(.3,1,k),lerp(2,6.5,k),1.8,-t*3);ringL(t,0,y,1.5,lerp(.5,3.2,k),GOLD,70,.9*(1-.4*k));bub(t,0,y-4,y+4,.8,30,2,1050)}
  spark(t,c[2]-.03,0,y,1.6,160,1051,{sp:9,c:GOLD});
  camera((t-S)/(E-S),[[0,[-1.2,5.0,13.2],[0,4.3,0],46],[.62,[.4,4.8,12.4],[0,4.3,0],45],[1,[3.8,6.6,13.4],[0,4.2,0],46]]);shake(t,c[2]-.03,.18,.45);two(t,x?'cheer':t>c[1]?'shrug':'point',x?'dance':'akimbo',{a:{face:x?'joy':'smile'},b:{face:x?'joy':'shock'}})},
 slow(t,S,E,c){U.uDusk.value=.15;show(G.tb,0,FY+1.4,0,1);const k0=ss(c[1]-.2,E,t);
  ic(G.mi,24,(o,i)=>{const cx=(i%6-2.5)*1.1,cz=1.4-Math.floor(i/6)*1.0;o.position.set(cx,FY+1.6+.42,cz);o.scale.setScalar(.42);o.rotation.set(0,t+i,0)},i=>{const kk=clamp(k0*1.4-rv(i+1060)*.4);return mixc(HOTC,[1.6-(i%3)*.6,.6+(i%3)*.5,.3+(i%2)*1.3],kk)});
  steam(t,0,FY+2.2,0,60,2.6,3.5,.12*(1-k0*.6),70);const g=mar(0,CY0+1.2+.25*Math.sin(t*2),.4,1.6,t*.7);
  for(let i=0;i<30;i++){const q=i/29;gl(2.9,FY+2+q*4*(1-k0*.75),.6,.12,.9,mixc(HOT,CY,q))}
  if(t>c[2])ringL(t,0,CY0+1.2,.6,1.9,GOLD,60,ss(c[2],c[2]+.2,t));spark(t,c[2],0,CY0+1.2,1.4,90,1065,{c:GOLD,sp:6});
  camera((t-S)/(E-S),[[0,[-2.2,7.4,13.4],[0,3.6,0],46],[.5,[.4,6.6,13],[0,3.7,0],45],[1,[2.4,6.0,13.6],[0,3.9,0],46]]);const j=t>c[2];two(t,j?'cheer':'crank',j?'dance':'point',{a:{face:'joy'},b:{face:j?'joy':'smile'}})},
 end(t,S,E,c){mar(0,FY+4.9,.3,2.3*swing(t,S+.1,.12),t*1.2,.25);ringL(t,0,FY+4.9,.8,2.7,GOLD,60,.7);
  ic(G.mi,120,(o,i)=>{const u=t-S-rv(i+1070)*1.4;if(u<0)return false;o.position.set((rv(i+1071)-.5)*9,Math.max(FY+.3,13-2*u-6*u*u),(rv(i+1072)-.5)*5);o.scale.setScalar(.3);o.rotation.set(u*4,i,0)},i=>[[2.4,.4,.3],[.4,.9,2.6],[2.6,2,.3],[.5,2,.6]][i%4]);
  conf(t,S-.1);spark(t,S+.05,0,FY+5,2,100,1080,{sp:7,c:GOLD});[[0,-1.7,4.6,.1,'cheer'],[1,1.8,4.7,-.1,'dance'],[2,-3.3,3.4,.35,'dance'],[3,3.4,3.4,-.35,'cheer'],[4,-4.3,1.2,.4,'cheer'],[5,4.4,1.2,-.4,'dance']].forEach(([i,x,z,y,p])=>at(i,x,z,y,p,t,{face:'joy'}));
  camera((t-S)/(E-S),[[0,[-2.6,4.8,15],[0,5.0,0],48],[1,[2.6,7.2,17.6],[0,5.2,0],48]])},
 gag(t,S,E,c){show(G.sofa,0,FY+.62,-.8,1);const l=c[1]+.15,r=.45;let x,y,z;
  if(t<c[1]){x=-1.6;y=FY+2.7+.05*Math.sin(t*6);z=2.4}else if(t<l){const u=(t-c[1])/(l-c[1]);x=-1.6+u*.3;y=lerp(FY+2.7,FY+r,u*u);z=2.4}else{const u=t-l;const q=1-Math.exp(-u*2.2);x=-1.3+q*2.0;z=2.4-q*3.6;y=FY+r+.5*Math.exp(-u*4)*Math.abs(Math.sin(u*12))}
  mar(x,y,z,r,0,-(t-l)*8*(t>l),0);spark(t,l,x,FY+.2,z,30,1090,{life:.4});
  const lie=t>c[2]-.1;put(1,V(lie?-1.3:-2.2,FY,lie?1.9:2.8),lie?2.2:.9,lie?'crank':'carry',t,{s:1.5,face:lie?'sad':'smile'});at(2,3.9,2.4,-.5,lie?'shrug':'panic',t,{face:lie?'smile':'shock'});
  if(lie)ringL(t,x,y,z+.3,.62+.05*Math.sin(t*8),GOLD,40);if(lie)for(let i=0;i<10;i++)gl(-1.3+(rv(i+1091)-.5)*.6,FY+2.8+((t*.8+rv(i+1092))%1)*.6,2.6,.08,.7,[1.6,1.6,1.8]);
  camera((t-S)/(E-S),[[0,[-2.2,4.4,13.6],[0,3.2,0],46],[.5,[0,2.6,12.0],[0,2.6,0],43],[1,[1.0,1.9,10.6],[0,2.3,0],41]]);shake(t,l,.12)}
};
for(const k in SH){const f=SH[k];SH[k]=(t,S,E,c)=>{U.uDusk.value=0;return f(t,S,E,c)}}
const ids=Ls.map(l=>l.id);const starts=Ls.map((l,i)=>i?l.t-.06:0);starts.push(T.end);window.starts=starts;window.N=Math.round(T.end*FPS);
function captions(t){const w=ow,h=oh;let cur='';cur=Ls[0].caps[0][1];for(const l of Ls)for(const[ct,tx]of l.caps)if(t>=ct-.05)cur=tx;if(t>T.end-.12&&0)cur='';const f=w*.0605;g2.font=`900 ${f}px NS`;g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';const y=h*.72;g2.save();g2.shadowColor='rgba(0,0,0,.45)';g2.shadowBlur=w*.008;g2.shadowOffsetY=w*.003;g2.strokeStyle='#000';g2.lineWidth=w*.0145;g2.strokeText(cur,w/2,y);g2.restore();g2.fillStyle='#fff';g2.fillText(cur,w/2,y)}
window.frame=(t,q=.92,cap=true)=>{let i=ids.length-1;while(i>0&&t<starts[i])i--;hideAll();hideChars();wMesh.forEach(m=>m.visible=false);CK.k=0;TIER=1;CK.k=1.2;CK.dy=1.0;W.p.n=0;U.uT.value=t;U.uClipX.value=1e3;U.uDusk.value=0;U.uRing.value=0;BB.DRY.value.set(9,9,9,9);
 const c=Ls[i].caps.map(x=>x[0]);SH[ids[i]](t,starts[i],starts[i+1],c);cam.updateMatrixWorld();
 const Lt=scene.userData.L,sd=scene.userData.sun;const dir=new THREE.Vector3();cam.getWorldDirection(dir);const foc=cam.position.clone().addScaledVector(dir,Math.min(cam.position.length()*.95,26));foc.y=0;const ext=clamp(cam.position.length()*.9,16,46);Lt.target.position.copy(foc);Lt.position.copy(foc).addScaledVector(sd,90);const s=Lt.shadow.camera;s.left=s.bottom=-ext;s.right=s.top=ext;s.near=5;s.far=190;s.updateProjectionMatrix();Lt.target.updateMatrixWorld();
 draw(cam);g2.drawImage(cv,0,0,ow,oh);if(cap)captions(t);return q?out.toDataURL('image/jpeg',q):0};
window.dbg={scene,ren};window.ready=1;
