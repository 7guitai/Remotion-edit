import {THREE,V,rng,clamp,lerp,ss,noise,eOut,eIn} from './lib.js';
import {buildWorld,U,bed,M} from './world.js';
import {pipeline,W} from './water.js';
import {buildProps,G,hideAll,EDGE,refresh,lock,LK,CY,R,px,W1,W5,BITS,HI,keyLen,prof,BT,HH} from './build.js';
import {loadChars,C,put,hideChars} from './chars.js';
const qs=new URLSearchParams(location.search);const w=+(qs.get('w')||540),h=Math.round(w*16/9);const ow=+(qs.get('ow')||w),oh=Math.round(ow*16/9);
const T=await(await fetch('/audio/timing.json')).json();const Ls=T.lines;const FPS=30;
const ff=new FontFace('NS','url(/assets/font/NotoSansJP.ttf)');await ff.load();document.fonts.add(ff);
const cv=document.createElement('canvas');const ren=new THREE.WebGLRenderer({canvas:cv,preserveDrawingBuffer:true,antialias:false});ren.setSize(w,h,false);ren.shadowMap.enabled=true;ren.shadowMap.type=qs.get('sh')=='1'?THREE.PCFShadowMap:THREE.PCFSoftShadowMap;ren.outputColorSpace=THREE.LinearSRGBColorSpace;
const out=document.createElement('canvas');out.width=ow;out.height=oh;document.body.append(out);const g2=out.getContext('2d');g2.imageSmoothingQuality='high';
const scene=new THREE.Scene();const cam=new THREE.PerspectiveCamera(45,w/h,.15,600);
await buildWorld(scene,ren);const draw=pipeline(ren,scene,w,h,scene.userData);buildProps(scene);await loadChars(scene,8);refresh();
const RND=rng(99),RV=[...Array(4000)].map(()=>RND());const rv=i=>RV[((i%4000)+4000)%4000];
// ballistic burst
function burst(t,t0,x,y,z,n,seed,o={}){n=Math.round(n*2.1);const u=t-t0;const life=o.life||.9;if(u<0||u>life*1.3)return;const sp=o.sp||4,up=o.up||5,r0=o.r||.3,sz=(o.sz||.12)*.62,c=o.c||[.95,.99,1];for(let i=0;i<n;i++){const k=seed*31+i*5;const a=rv(k)*6.283,q=rv(k+1),v=sp*(.3+.7*rv(k+2)),vy=up*(.35+.65*rv(k+3));const L=life*(.6+.7*rv(k+4));if(u>L)continue;const f=u/L;const yy=y+vy*u-4.9*u*u*(o.g??1);if(o.floor!==undefined&&yy<o.floor)continue;W.p.add(x+Math.cos(a)*(r0*q+v*u*.55),yy,z+Math.sin(a)*(r0*q+v*u*.55),sz*(.6+rv(k+2)*.9)*(1+f*(o.grow||.6)),c[0],c[1],c[2],(o.al||.9)*(1-f*f))}}
function camera(u,K){ // K: [[u,pos,look,fov]...]
 let i=0;while(i<K.length-2&&u>K[i+1][0])i++;const a=K[i],b=K[i+1]||a;if(CK.k){const f=q=>{const L=q[2].slice(),P=q[1].map((v,i)=>L[i]+(v-L[i])*CK.k);P[1]=q[1][1];L[1]-=CK.dy;return[q[0],P,L,q[3]]};return cam0(u,f(a),f(b))}return cam0(u,a,b)}
const CK={k:0,dy:0};function cam0(u,a,b){let k=clamp((u-a[0])/((b[0]-a[0])||1));k=k*k*(3-2*k)*.55+k*.45;const P=V(...a[1]).lerp(V(...b[1]),k),L=V(...a[2]).lerp(V(...b[2]),k);cam.position.copy(P);cam.fov=lerp(a[3]||45,b[3]||45,k);cam.updateProjectionMatrix();cam.lookAt(L);return L}
const shake=(t,t0,a,d=.45)=>{const u=t-t0;if(u<0||u>d)return;const k=a*(1-u/d)**2;cam.position.x+=k*Math.sin(u*71);cam.position.y+=k*Math.sin(u*83+1)};

const sign=(x,y,z,s,ry=0)=>{G.sign.visible=true;G.sign.position.set(x,y,z);G.sign.scale.setScalar(s*1.25);G.sign.rotation.set(0,ry,0)};

const FY=.27;const at=(i,x,z,yaw,pose,t,o={})=>put(i,V(x,(o.y??FY),z),yaw,pose,t,o);
const pud=(x,y,z,s=1,ped=true)=>{G.pud.visible=true;G.pud.position.set(x,y+(ped?1.72*s:0),z);G.pud.scale.setScalar(s);G.ped.visible=ped};
const spark=(t,t0,x,y,z,n=50,sd=700,o={})=>burst(t,t0,x,y,z,n,sd,{sp:5,up:4,sz:.11,c:[4,2.5,.7],life:.6,...o});
const vault=(open,o={})=>{if(o.fly)G.wall.fly(o.t,o.fly[0],o.fly[1],.45,[0,12,5],4);else G.wall.set();G.back.visible=!o.fly||o.t>o.fly[1]+.45;G.PL.l.intensity=34;G.door.visible=true;G.door.rotation.y=-open;G.barset.visible=!!o.bar;G.bar.position.x=o.slide||0;G.hold.visible=!!o.bar;G.lset.visible=!!o.lock;G.face.rotation.z=o.turn||0;G.dbolt.position.x=.9-(o.bolt||0)*1.6;G.fkey.visible=o.key!=null;if(o.key!=null)G.fkey.position.z=.55+o.key;pud(0,.3,-5,1.05)};
const showKey=(m,x,y=CY,z=0,rx=0)=>{m.visible=true;m.position.set(x,y,z);m.rotation.set(rx,0,0)};
const keyTip=(n,q)=>lerp(-LK[n].W+.5,LK[n].W+1.6,q); // q 0 = fully in
const glow=(p,k,c=[.2,.9,1])=>p.material.emissive.setRGB(c[0]*k,c[1]*k,c[2]*k);
const drama=(x,y,z,t,r,n=26,c=[.4,3.2,4])=>{for(let k=0;k<n;k++){const a=k/n*6.283+t*2;W.p.add(x+Math.cos(a)*r,y+Math.sin(a)*r,z,.085,c[0],c[1],c[2],.95)}};
const SH={
 hook(t,S,E,c){const u=(t-S)/(E-S);
  if(t<c[2]-.05){const v=(t-S)/(c[2]-S);const z=lerp(3.2,1.7,v);pud(0,FY,0,1.15);const g=c[1]-.1;at(1,lerp(3.3,2.35,ss(S,g,t)),.5,-1.5,t>g?'pull':'carry',t);at(3,lerp(-4.2,-2.9,ss(S,g,t)),-.6,1.5,t>g?'pull':'carry',t+.5);at(0,-1.25,2.3,.45,t>g?'panic':'akimbo',t);at(5,1.2,-3.0,0,'carry',t);
   camera(v,[[0,[1.4,3.6,8.6],[0,2.7,0],44],[1,[-1.5,4.3,10.6],[0,2.6,0],46]]);sign(-2,27,-62,1.6)}
  else{const v=(t-c[2]+.05)/(E-c[2]+.05);vault(0,{t,fly:[S+1.0,c[3]-.25],lock:t>c[3]-.05,bolt:0});const q=clamp((t-c[3]+.35)/.35);G.door.position.y=t<c[3]?9*(1-ss(c[2]+.1,c[3]-.25,t)):0;spark(t,c[3]-.02,.75,4.1,1.2,70,710,{sp:7});
   camera(v,[[0,[7,6.5,20],[0,3.6,0],46],[1,[2.6,4.6,14.5],[.3,3.6,0],46]]);at(0,-1.9,3.4,.2,t>c[3]?'cheer':'direct',t);at(1,3.6,3.2,-.5,t>c[3]?'panic':'shrug',t)}},
 bar(t,S,E,c){const cut=c[3]-.05;const sl=ss(c[2]-.05,c[3]-.15,t),op=1.75*ss(c[3]-.05,c[3]+.7,t);const drop=1-ss(S-.1,c[1]+.35,t);vault(op,{bar:1,slide:sl*4.6});G.bar.position.y=drop*5;G.bar.visible=true;if(t<c[1]-.0)G.bar.position.x=0;
  camera((t-S)/(E-S),[[0,[-4.5,4.6,15],[0,3.6,0],46],[.5,[2.5,4.2,14.5],[1.0,3.5,0],48],[1,[1.6,4.6,14.5],[0,3.2,-1],46]]);
  spark(t,c[1]+.3,-.2,4.1,1.6,30,720);if(t<c[2]-.1)at(0,-1.3,3.2,.3,t>c[1]+.4?'cheer':'direct',t);else at(0,-3.4,4.2,.6,t>c[3]?'panic':'akimbo',t);
  if(t>c[2]-.6){const x=lerp(4.6,8.3,sl);if(op<.05)at(1,Math.min(x,6.6),1.7,-1.57+sl*3.1,'pull',t);else at(1,lerp(4.4,1.6,ss(c[3],E-.2,t)),lerp(3.4,1.8,ss(c[3],E-.2,t)),3.4,'cheer',t)}},
 drum(t,S,E,c){const l=LK[1];const a=c[1]-.35;const fl=1-eOut((t-S+.35)/.5);const land=c[2]+.55;const dr=t<land?9*(1-Math.pow(clamp((t-land+.5)/.5),2)):.25*Math.exp(-(t-land)*7)*Math.abs(Math.sin((t-land)*22));
  lock(1,{drop:[dr],nospring:true,pins:[t>land-.5],rot:t<c[2]-.1&&t>c[1]?.55*Math.sin((t-c[1])*5.2):0,bolt:0});l.g.position.y=fl*10;l.drv[0].material.color.set(0xff4a36);
  const q=t<c[2]-.1&&t>c[1]?.55*Math.sin((t-c[1])*5.2):0;spark(t,land,0,CY+.6,.8,60,730);shake(t,land,.15,.35);shake(t,S+.15,.2,.4);
  camera((t-S)/(E-S),[[0,[-6,8.5,22],[-.8,5.4,0],46],[.5,[2,8,20.5],[-.8,5.6,0],45],[1,[4.5,8.5,18],[0,6,0],44]]);at(0,5.6,2.6,-.5,'direct',t);at(2,-3.8,3.6,.5,t>land?'cheer':'point',t)},
 stuck(t,S,E,c){const l=LK[1];l.drv[0].material.color.set(0xff4a36);const k=t<c[1]?1:.5;const w=.07*Math.sin((t-S)*17)*k;lock(1,{nospring:true,rot:Math.abs(w)});const f=.5+.5*Math.sin(t*12);glow(l.pins[0],.35*f,[1,.1,.05]);glow(l.drv[0],.35*f,[1,.1,.05]);
  if(t<c[2]-.05){camera((t-S)/(c[2]-S),[[0,[5.6,6.8,14.5],[1.6,4.6,0],46],[1,[7.6,6.0,13],[2.4,3.9,0],46]]);at(0,W1+3.0,.6,-1.57,'crank',t*1.5);at(1,-2.4,5.4,.3,'dance',t);at(3,1.9,5.6,.1,'cheer',t)}
  else{hideAll();CK.k=1.2;CK.dy=.9;vault(0,{lock:1,bolt:0});camera((t-c[2])/(E-c[2]),[[0,[1.8,3.6,12],[.2,3.3,0],44],[1,[.8,3.2,10.4],[.2,3.0,0],44]]);at(0,.2,2.6,.1,'shrug',t);at(1,2.6,3.0,-.4,'dance',t)}},
 split(t,S,E,c){const l=LK[1];const cu=c[1]+.15;const sep=1.3*ss(cu,cu+.35,t)*(1-ss(c[2]-.35,c[2]-.05,t));const jo=t>cu;l.drv[0].material.color.set(jo?0xe9edf2:0xff4a36);const sp=ss(c[2]-.1,c[2]+.35,t);lock(1,{sep,nospring:t<c[2]-.1});if(t>=c[2]-.1){const s=l.spr[0];s.position.y+=(1-sp)*7;const b=.2*Math.exp(-(t-c[2]-.35)*6)*Math.sin((t-c[2])*30)*(sp>=1?1:0);l.drv[0].position.y+=b*.3}
  const y=CY-1.15+2.4;spark(t,cu,0,y,.7,70,740,{sp:7});if(t>cu-.35&&t<cu+.05)for(let i=0;i<24;i++)W.p.add(lerp(-4,4,clamp((t-cu+.35)/.38))-i*.09,y,.75,.12*(1-i/24)+.02,.6,3.4,4,1);
  camera((t-S)/(E-S),[[0,[3.6,8,14.5],[.2,6.0,0],44],[.5,[1.2,7.4,12],[0,6.0,0],43],[1,[-3.4,9,14.5],[0,6.6,0],45]]);at(0,3.7,3.0,-.6,'point',t);at(2,-3.4,3.4,.5,t>c[2]?'cheer':'direct',t)},
 shear(t,S,E,c){const l=LK[1];const nd=R-2.4+1.15;const up=ss(S+.1,c[1]+.55,t)*nd;const al=c[1]+.55;const ro=1.25*ss(c[2]-.05,c[2]+.55,t);lock(1,{lift:[up],rot:ro,line:t>c[1]-.3&&t<c[2]+.1});l.line.material.color.setRGB(...(t>al?[.3,3,1]:[.2,1.6,2.2]).map(v=>v*(.7+.3*Math.sin(t*14))));spark(t,al,0,CY+R,.8,40,750,{c:[.6,4,1.4]});
  camera((t-S)/(E-S),[[0,[-2,7.6,13.5],[0,5.9,0],42],[.5,[.6,7.0,11.8],[0,5.6,0],42],[1,[-1.5,7.6,17.5],[-1.6,4.8,0],46]]);at(0,3.8,3.0,-.6,t>c[2]?'cheer':'direct',t);at(2,-3.0,3.6,.5,t>c[2]?'cheer':'point',t)},
 name(t,S,E,c){G.pyr.visible=true;const u=(t-S)/(E-S);lock(1,{lift:[(R-2.4+1.15)],rot:.62-.62*Math.cos((t-S)*3.2)});LK[1].g.position.y=0;U.uDusk.value=.38;const k=ss(c[1],c[1]+.3,t)*.0;
  camera(u,[[0,[8,5.4,26],[0,7.4,0],50],[1,[-6,6.4,25],[0,7.8,0],50]]);sign(1,40,-62,1.7);at(0,4.6,4.0,-.2,t>c[1]?'dance':'akimbo',t);at(1,-4.4,4.2,.2,'dance',t);at(2,2.6,5.6,0,'cheer',t);at(3,-2.4,5.6,0,'cheer',t)},
 wire(t,S,E,c){const l=LK[1];const in_=ss(c[1]-.2,c[1]+.6,t),li=ss(c[2],c[2]+.65,t),nd=R-2.4+1.15;const ro=1.25*ss(c[3]-.05,c[3]+.4,t);lock(1,{lift:[li*nd],rot:ro,wheel:false,line:t>c[2]&&t<c[3]});l.line.material.color.setRGB(2.6,.5,.2);
  const w=G.wire;w.visible=ro<.05;w.position.set(lerp(9,.1,in_),CY-1.15-.33+li*nd,.35);w.rotation.z=.03*Math.sin(t*20)*(1-li);
  if(ro>0){spark(t,c[3]+.3,-W1-3,CY,1.4,50,760)}
  camera((t-S)/(E-S),[[0,[7.5,6.6,17.5],[1.6,4.6,0],46],[.5,[5.0,5.4,13.5],[1.0,4.6,0],45],[1,[-2.0,6.6,17],[-.8,4.8,0],46]]);at(1,lerp(9,6.2,in_),1.2,-1.45,t>c[3]?'cheer':'pull',t);at(0,-2.6,3.6,.3,t>c[2]?'panic':'akimbo',t);at(3,3.4,3.8,-.2,t>c[3]?'dance':'shrug',t)},
 five(t,S,E,c){const T0=c[1]-.1;const dr=[],pins=[];for(let i=0;i<5;i++){const land=T0+.35+i*.27;const q=clamp((t-land+.4)/.4);pins.push(q>0);dr.push(q<1?9*(1-q*q):.22*Math.exp(-(t-land)*8)*Math.abs(Math.sin((t-land)*24)));spark(t,land,px(5,i),CY+1,.8,24,770+i*9)}const fl=1-eOut((t-S+.3)/.5);lock(5,{drop:dr,pins,nospring:true});LK[5].g.position.y=fl*10;
  if(t>c[2]+.1)for(let i=0;i<5;i++){const s=LK[5].spr[i];s.visible=true;s.position.y+=9*(1-ss(c[2]+.1+i*.06,c[2]+.4+i*.06,t))}
  camera((t-S)/(E-S),[[0,[-6,9,22],[0,5.8,0],46],[.5,[0,8,19.5],[0,5.9,0],46],[1,[4,8.4,18.6],[0,6,0],46]]);at(0,-4.2,3.6,.4,'direct',t);at(2,4.2,3.6,-.4,'direct',t,{side:-1})},
 one(t,S,E,c){const lf=BITS.map((b,i)=>i==2?0:b+1.15);const w=Math.abs(.06*Math.sin((t-c[1])*19))*(t>c[1]-.1?1:0);const top=lock(5,{lift:lf,rot:w>.019?.019:w,line:true});LK[5].plug.rotation.x=w;LK[5].line.material.color.setRGB(.2,1.6,2.2);const f=.5+.5*Math.sin(t*13);glow(LK[5].pins[2],.35*f,[.9,.1,.05]);glow(LK[5].drv[2],.35*f,[1,.05,.02]);drama(0,CY+R+.2,1.0,t,1.15,26,[4,.5,.2]);
  camera((t-S)/(E-S),[[0,[2.2,7.4,15],[0,6.0,0],43],[1,[-2.0,7.2,13.4],[0,5.9,0],43]]);if(t>c[1])cam.position.x+=.025*Math.sin(t*50);at(1,3.2,3.4,-.5,'crank',t*1.4);at(3,-3.2,3.4,.5,t>c[2]?'panic':'shrug',t)},
 key(t,S,E,c){const a=c[1]-.1,b=E-.45,q=(t-a)/(b-a)*5;const k=clamp(Math.floor(q+.35),0,5);const m=G.keys[k];const kx=-7.2,ky=6.4;const e=1-eOut((t-S+.25)/.5);showKey(m,kx+e*16,ky,0);const i=clamp(4-Math.floor(clamp(q,0,4.99)),0,4),f=clamp(q,0,4.99)%1;const gx=kx+px(5,i)+W5-.5;const dn=Math.sin(f*Math.PI);G.grind.visible=q>-.6&&t<b+.25;G.grind.position.set(gx+(q<0?-q*2:0),ky+BITS[i]+1.5+2.0*(1-dn),0);G.grind.rotation.z=-t*30;
  if(q>0&&q<5&&dn>.35)for(let j=0;j<46;j++){const p=(t*3.1+rv(j))%1,sp=2+rv(j+5)*5;W.p.add(gx+sp*p*(.6+rv(j+9)*.6),ky+BITS[i]+.1+(rv(j+3)*4)*p-5*p*p,(rv(j+7)-.5)*2*p,.075*(1-p)+.02,4,2.4,.6,1-p)}
  camera((t-S)/(E-S),[[0,[-2,7.6,17.5],[1.0,5.8,0],46],[.55,[1,7.6,15],[-.6,5.7,0],46],[1,[2,8,18.5],[.9,5.8,0],46]]);at(0,-3.4,3.0,.4,t>b?'cheer':'direct',t);at(2,3.4,3.0,-.4,t>b?'cheer':'crank',t);at(4,0,3.4,0,'akimbo',t)},
 insert(t,S,E,c){const q=1-ss(c[0]+.05,c[2]+.35,t)*1;const al=c[2]+.35;const tip=keyTip(5,q);const tops=lock(5,{tip,line:t>c[2]-.1});showKey(G.key,tip,CY,.0);const ok=t>al;LK[5].line.material.color.setRGB(...(ok?[.4,3.4,1.2]:[.2,1.6,2.2]).map(v=>v*(.75+.25*Math.sin(t*14))));for(let i=0;i<5;i++){if(ok)glow(LK[5].pins[i],.03)}spark(t,al,0,CY+R,.8,90,800,{c:[.6,4,1.4],r:4,sp:6});
  camera((t-S)/(E-S),[[0,[9,7,20],[2.6,5,0],46],[.5,[4.6,6.6,16],[.8,5.0,0],46],[1,[-.6,6.8,16.6],[0,5.3,0],45]]);at(0,lerp(12,6.6,1-q),2.2,-1.57,'pull',t,{rate:1.4});at(2,-3.8,3.6,.4,ok?'cheer':'point',t)},
 turn(t,S,E,c){const cut=c[1]+.5;
  if(t<cut){const ro=1.25*ss(S+.25,c[1]+.25,t);const tip=keyTip(5,0);lock(5,{tip,rot:ro});G.key.visible=true;const p=V(tip,0,0);G.key.position.set(tip,CY,0);G.key.rotation.set(ro,0,0);camera((t-S)/(cut-S),[[0,[1.5,7.4,18],[0,5,0],48],[1,[-5.6,6.4,18],[-3.0,4.6,0],48]]);at(0,6.4,3.2,-1.2,'crank',t);spark(t,c[1]+.25,-W5-3.2,CY,1.2,50,820)}
  else{CK.k=1.25;CK.dy=.9;const op=1.9*ss(c[2]-.1,E-.15,t);vault(op,{lock:1,key:0,turn:-1.4*ss(cut-.1,cut+.2,t),bolt:ss(cut,cut+.3,t)});const v=(t-cut)/(E-cut);camera(v,[[0,[2.4,4.4,11.5],[.6,3.7,0],46],[1,[1.2,3.9,10.5],[0,3.0,-2],46]]);at(0,2.9,2.6,op>.2?2.8:-2.4,op>.2?'cheer':'crank',t);if(op>.4)for(let i=0;i<30;i++){const p=(t*.7+rv(i))%1,a=rv(i+3)*6.28;W.p.add(Math.cos(a)*(1+2*rv(i+8)),1+p*5,-4.6+Math.sin(a)*2,.05+.05*rv(i),4,3,1,.8*Math.sin(p*3.14)*ss(.4,1.2,op))}}},
 wrong(t,S,E,c){const q=1-ss(S-.1,c[1]+.1,t);const tip=keyTip(5,q);const hit=c[1]+.15;const w=t>c[2]-.15?Math.abs(.06*Math.sin((t-c[2])*21)):0;lock(5,{tip,bits:LK.bad,line:t>hit,rot:Math.min(w,.019)});LK[5].plug.rotation.x=w;showKey(G.bad,tip,CY,0,0);G.bad.rotation.x=w;LK[5].line.material.color.setRGB(2.8,.35,.15);if(t>hit){const f=.5+.5*Math.sin(t*13);glow(LK[5].pins[2],.35*f,[.9,.1,.05]);drama(0,CY+R+.1,1.0,t,1.15,26,[4,.5,.2])}
  camera((t-S)/(E-S),[[0,[7,6.6,18.5],[1.4,5,0],46],[.5,[2.4,6.8,14.6],[.2,5.2,0],46],[1,[-.8,6.2,16],[.3,4.9,0],46]]);if(t>c[2]-.1)cam.position.x+=.03*Math.sin(t*50);at(1,3.2,4.4,-.7,t>c[2]?'crank':'pull',t*1.3);at(3,1.2,5.4,-.2,t>c[2]?'panic':'cheer',t);at(0,-2.8,4.6,.3,t>c[2]?'dance':'akimbo',t)},
 end(t,S,E,c){const u=(t-S)/(E-S);const cl=1.9*(1-ss(c[1]+.15,c[2]-.1,t));const lk=ss(c[2],c[2]+.35,t);vault(cl,{lock:1,key:0,turn:-1.4*(1-lk),bolt:1-lk});spark(t,c[2]+.35,.9,4.1,1.6,90,860,{sp:7,c:[4,3,1]});
  const cr=t>c[2]+.2;at(0,-1.3,3.4,.15,'cheer',t);at(2,1.4,3.6,-.1,'dance',t);at(4,-3.4,3.0,.3,'dance',t);at(1,3.8,3.3,-.3,cr?'panic':'shrug',t);at(3,5.6,2.6,-.5,cr?'panic':'shrug',t);sign(2,25,-62,1.7);
  camera(u,[[0,[.6,4.0,11.5],[0,3.0,-2],46],[.5,[-1.8,4.6,15],[0,3.7,0],46],[1,[-4.0,6.6,21],[0,4.4,0],47]])}
};
const ids=Ls.map(l=>l.id);const starts=Ls.map((l,i)=>i?l.t-.06:0);starts.push(T.end);window.starts=starts;window.N=Math.round(T.end*FPS);
function captions(t){const w=ow,h=oh;let cur='';cur=Ls[0].caps[0][1];for(const l of Ls)for(const[ct,tx]of l.caps)if(t>=ct-.05)cur=tx;if(t>T.end-.12&&0)cur='';const f=w*.0605;g2.font=`900 ${f}px NS`;g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';const y=h*.72;g2.save();g2.shadowColor='rgba(0,0,0,.45)';g2.shadowBlur=w*.008;g2.shadowOffsetY=w*.003;g2.strokeStyle='#000';g2.lineWidth=w*.0145;g2.strokeText(cur,w/2,y);g2.restore();g2.fillStyle='#fff';g2.fillText(cur,w/2,y)}
window.frame=(t,q=.92,cap=true)=>{let i=ids.length-1;while(i>0&&t<starts[i])i--;hideAll();G.keys.forEach(k=>k.visible=false);G.door.position.y=0;for(const n of[1,5]){LK[n].g.position.y=0;[...LK[n].pins,...LK[n].drv].forEach(p=>p.material.emissive.setRGB(0,0,0))}LK[1].drv[0].material.color.set(0xe9edf2);hideChars();CK.k=['drum','stuck','split','shear','wire','five','one','insert','wrong','turn'].includes(ids[i])?1.2:0;CK.dy=1.35;G.PL.l.intensity=0;if(['bar','end'].includes(ids[i])){CK.k=1.28;CK.dy=1.1}if(ids[i]=='key'){CK.k=1.62;CK.dy=.9}if(ids[i]=='hook'){CK.k=t<Ls[0].caps[2][0]-.05?1.1:1.25;CK.dy=t<Ls[0].caps[2][0]-.05?.1:1.1}W.p.n=0;U.uT.value=t;U.uClipX.value=1e3;U.uDusk.value=0;U.uRing.value=0;
 const c=Ls[i].caps.map(x=>x[0]);SH[ids[i]](t,starts[i],starts[i+1],c);cam.updateMatrixWorld();
 const Lt=scene.userData.L,sd=scene.userData.sun;const dir=new THREE.Vector3();cam.getWorldDirection(dir);const foc=cam.position.clone().addScaledVector(dir,Math.min(cam.position.length()*.95,26));foc.y=0;const ext=clamp(cam.position.length()*.9,16,46);Lt.target.position.copy(foc);Lt.position.copy(foc).addScaledVector(sd,90);const s=Lt.shadow.camera;s.left=s.bottom=-ext;s.right=s.top=ext;s.near=5;s.far=190;s.updateProjectionMatrix();Lt.target.updateMatrixWorld();
 draw(cam);g2.drawImage(cv,0,0,ow,oh);if(cap)captions(t);return q?out.toDataURL('image/jpeg',q):0};
window.dbg={scene,ren};window.ready=1;
