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
const {TT,bao,flow,dough,cutBun}=BB;const AM=[3.2,1.5,.25];
const block=()=>show(G.block,0,FY,0);const Bao=(c,o={},x=0,y=TT,z=0,s=1.25)=>{const g=show(G.bao,x,y,z,s);bao(g.userData.m,c,o);return g};
const Flow=(k,t,y=TT,wa=0)=>{if(k<=.01)return;show(G.flow,0,y,0);G.flow.userData.m.material=wa?G.wa:G.am;flow(G.flow.userData.m,k,t)};
const drops=(t,t0,x,y,z,n,sd,o={})=>burst(t,t0,x,y,z,n,sd,{c:AM,sp:4,up:5,sz:.16,life:.9,...o});
// amber string of beads along a ballistic arc
const arc=(t,a,v,T1,n=70,r=.12,g=14)=>{for(let i=0;i<n;i++){const u=((i/n+t*1.7)%1)*T1;gl(a.x+v.x*u+(rv(i)-.5)*.14*(u+.2),a.y+v.y*u-.5*g*u*u,a.z+v.z*u+(rv(i+50)-.5)*.14,r*(.7+.6*rv(i+90)),.95,AM)}};
const Cut=(t,melt,x=0,y=TT,z=.4,s=1.4)=>{const g=show(G.cut,x,y,z,s);cutBun(t,melt);return g};
const SH={
hook(t,S,E,c){block();const k=eOut(ss(c[1]-.05,c[2]-.05,t));const cc=2*k;const g=Bao(cc,{},0,TT,0,1.3*swing(t,c[2]-.05,.1));g.rotation.y=k*2.2+(t-c[2])*.35*(t>c[2]);
  if(t<c[1]+.25){const l=show(G.ladle,.1,TT+2.6-.6*ss(S,c[1],t),.3,1);l.rotation.z=.75*ss(S+.05,c[1]-.1,t);l.userData.s.visible=t<c[1];if(t<c[1]+.05)for(let i=0;i<60;i++){const p=(i/60+t*2)%1;gl(-.85+.1*(rv(i)-.5),TT+2.2-p*2.1,.3+.1*(rv(i+9)-.5),.15,.95,AM)}}
  if(t>c[2]-.1){ringL(t,0,TT+2,.2,2.9+.2*Math.sin(t*6),GOLD,70);spark(t,c[2]-.05,0,TT+2,2.4,60,31)}
  camera((t-S)/(E-S),[[0,[3.0,7.4,12.5],[0,3.1,0],45],[.5,[1.2,6.0,12.6],[0,3.5,0],45],[1,[-1.2,5.0,13],[0,3.7,0],45]]);const j=t>c[2]-.05;two(t,j?'cheer':'point',j?'akimbo':'direct')},
spill(t,S,E,c){block();const p=c[1]+.35;Bao(.06,{},0,TT+.05,0,1.12);const fl=ss(p,p+.35,t)*.35+ss(p+.3,c[3]+.75,t)*.65;Flow(fl,t,TT+.1);
  const l=show(G.ladle,.9,TT+2.7+.1*Math.sin(t*5),.2,1.15);l.rotation.z=1.0*ss(c[1]-.25,p,t);l.userData.s.visible=t<p+.2;if(t>c[1]-.1&&t<c[2]+.5)for(let i=0;i<90;i++){const q=(i/90+t*2.2)%1;gl(-.15+.22*(rv(i)-.5),TT+2.5-q*2.4,.2+.22*(rv(i+9)-.5),.19,.95,AM)}
  drops(t,p,0,TT+.2,0,50,41,{sp:7,up:4});for(let i=0;i<6;i++)drops(t,c[2]+i*.13,Math.cos(i*2.1)*3.4,TT-.1,Math.sin(i*2.1)*2+1.4,16,60+i,{sp:3,up:2.4});
  camera((t-S)/(E-S),[[0,[-3.0,7.6,12.5],[0,3.0,0],45],[.55,[0,6.4,12.6],[0,2.9,0],46],[1,[2.4,6.0,13.6],[0,2.8,0],47]]);shake(t,c[3],.12);const j=t>c[3]-.1;two(t,j?'panic':'direct',j?'panic':'cheer',{a:{face:j?'shock':'smile'},b:{face:j?'shock':'joy'}})},
pour(t,S,E,c){block();const k=eOut(ss(c[1]-.05,c[1]+.6,t));Bao(k,{},0,TT,0,1.35*swing(t,c[1]+.6,.06));const f=show(G.funnel,0,TT+3.1+2.6*(1-eOut(ss(c[1]+.45,c[2]-.05,t))),.1,1.0);f.visible=t>c[1]+.4;f.userData.s.visible=t>c[2];
  if(t>c[2]-.05){const l=show(G.ladle,1.35,TT+5.3,.1,.95);l.rotation.z=.9*ss(c[2]-.05,c[2]+.2,t);l.userData.s.visible=t<c[2]+.5;for(let i=0;i<50;i++){const q=(i/50+t*2.2)%1;gl(.35+.12*(rv(i)-.5),TT+5.4-q*.6,.1,.15,.95,AM);gl(.1*(rv(i)-.5),TT+3.1-q*2.6,.1,.13,.95,AM)}show(G.pool,0,TT+.2+1.5*ss(c[2]+.1,E,t),0,1).scale.set(lerp(1.7,2.55,ss(c[2]+.1,E,t)),1,lerp(1.7,2.55,ss(c[2]+.1,E,t)))}
  camera((t-S)/(E-S),[[0,[3.0,5.2,13.6],[0,3.6,0],46],[1,[-1.0,7.4,12.8],[0,3.8,0],46]]);two(t,t>c[2]?'cheer':'point','direct')},
soggy(t,S,E,c){const y0=TT+2.5,b=c[3]-.02,sag=1.0*ss(c[1],b,t)+.25*Math.sin(t*14)*.12*ss(c[2],b,t),br=t>b;const y=y0+(br?.25*Math.exp(-(t-b)*6)*Math.sin((t-b)*30):0);
  Bao(1,{sag:br?.35:sag,tear:br?eOut(ss(b,b+.14,t)):0},0,y,0,1.25);put(1,V(-3.05,FY,.6),1.1,'carry',t,{s:2.0,face:br?'shock':'sad'});put(3,V(3.05,FY,.6),-1.1,'carry',t,{s:2.0,face:br?'shock':'sad'});
  if(!br){show(G.pool,0,y+1.9,0,1).scale.set(2.35,1,2.35);for(let i=0;i<26*ss(c[1],b,t);i++){const q=(t*1.5+rv(i))%1;gl((rv(i+20)-.5)*1.6,y-sag-.1-q*q*(y-sag-FY),(rv(i+40)-.5)*1+.5,.12,.95,AM)}}
  else{for(let i=0;i<300;i++){const q=(t-b)-rv(i)*.35;if(q<0)continue;const yy=y+.6-13*q*q;if(yy<FY)continue;gl((rv(i+20)-.5)*(1.6+q),yy,(rv(i+40)-.5)*1.4+1.2,.2,.95,AM)}const q=ss(b+.28,b+.9,t);show(G.pool,0,FY+.05,1,1).scale.set(3.6*q+.01,1,3.0*q+.01);drops(t,b+.3,0,FY+.2,1,60,81,{sp:7,up:5})}
  camera((t-S)/(E-S),[[0,[-3.0,4.6,13.5],[0,3.9,0],47],[.7,[-.5,3.4,12.4],[0,3.9,0],46],[1,[1.5,4.0,13.6],[0,3.6,0],48]]);shake(t,b+.28,.25)},
inject(t,S,E,c){block();const k=1+eOut(ss(c[1]-.2,c[2]-.1,t));const n=c[3]+.12;const pr=ss(n,E,t);Bao(k,{},0,TT,0,1.25*(1+.10*pr)*swing(t,n,.05));
  if(t>c[2]-.35){const y=lerp(TT+8,TT+4.0,eOut(ss(c[2]-.35,c[2]+.15,t)))-1.25*eOut(ss(c[3]-.1,n,t));const s=show(G.syr,.0,y,.6,1.15);s.rotation.z=-.42;s.position.x=.95;const u=s.userData,lv=lerp(1.9,.25,pr);u.l.position.y=1.02;u.l.scale.y=lv;u.p.position.y=1.02+lv+.1;put(3,V(3.0,FY,2.6),-.9,'direct',t,{s:1.5,face:'joy'})}else put(3,V(3.0,FY,2.6),-.6,'akimbo',t,{s:1.5});put(1,V(-2.8,FY,2.8),.6,t>n?'cheer':'point',t,{s:1.5});
  camera((t-S)/(E-S),[[0,[-2.4,4.6,12.8],[0,3.7,0],45],[.55,[.4,5.0,13.6],[.2,4.4,0],46],[1,[2.6,5.6,12.6],[.2,4.1,0],45]])},
squirt(t,S,E,c){block();const o=c[1]-.1,p=c[2]-.05;const run=ss(p,E+.2,t);Bao(2,{},0,TT,0,1.37-.18*run+.02*Math.sin(t*40)*(t>o&&t<p));
  if(t<o+.5){const s=show(G.syr,.95+3*eIn(ss(o,o+.5,t)),TT+2.75+4*eIn(ss(o,o+.5,t)),.6,1.15);s.rotation.z=-.42;s.userData.l.scale.y=.2;s.userData.l.position.y=1.02;s.userData.p.position.y=1.35}
  const a=V(.62,TT+3.0,1.0);spark(t,o,a.x,a.y,a.z,24,90);if(t>p){const w=1+.1*Math.sin(t*30);arc(t,a,{x:-2.1*w,y:9.2,z:1.2},1.32,150,.17);arc(t+.3,a,{x:2.0,y:7.6,z:1.4},1.05,70,.12);for(let i=0;i<9;i++)drops(t,p+.45+i*.18,-2.55,FY+2.9,2.7,16,100+i,{sp:3.4,up:2.4,life:.6})}
  put(1,V(-2.6,FY,2.6),.5,t>p+.4?'panic':'shrug',t,{s:1.6,face:t>p?'shock':'sad'});put(3,V(2.7,FY,2.8),-.6,t>c[3]?'faint':'akimbo',t,{s:1.45,face:t>p?'shock':'smile'});
  camera((t-S)/(E-S),[[0,[2.4,5.8,12],[.2,4.2,0],44],[.45,[1.2,4.8,13],[0,4.4,0],46],[1,[-1.6,4.4,14.2],[0,4.7,0],47]]);shake(t,p,.14,.8)},
ice(t,S,E,c){block();const w=c[1]+.3,m=c[2]-.05,q=ss(m,c[3]+.5,t);const cl=eOut(ss(w,m-.05,t));const col=ss(c[3]-.05,c[3]+.35,t);
  const y=TT+.06+land(t,S+.42,6);const ic=show(G.ice,0,y,0,1.35*(1-.62*q));ic.scale.y*=(1-.25*q);ic.visible=cl<.9;if(cl>0||1)Bao(lerp(.05,1.92,cl),{f:(r,yy,ph,u)=>{const d=col*(.75+.15*Math.sin(ph*3+1));return[r*(1+.5*col*Math.exp(-Math.pow(yy-.5,2)))*(1+.10*col*Math.sin(ph*7+yy*3)),yy*(1-d)+.05]}},0,TT,0,1.3);spark(t,S+.42,0,TT+.3,1,30,120,{c:[2,3,4]});
  if(t>m){Flow(.62+.38*q,t,TT,1);const g=G.flow;g.visible=true;G.flow.scale.set(.6+.4*q,1,.6+.4*q);for(let i=0;i<60*q;i++){const p=(t*1.4+rv(i))%1,a=rv(i+33)*6.283;gl(Math.cos(a)*2.5,TT+1.6*(1-col)-p*1.5,Math.sin(a)*2.5,.1,.9,[1.2,2.6,3.6])}}
  if(t<c[1]+.4)for(let i=0;i<30;i++)gl((rv(i)-.5)*4,TT+rv(i+7)*3.4+.2*Math.sin(t*3+i),(rv(i+3)-.5)*3+1,.06,.8*Math.abs(Math.sin(t*4+i)),[2,3,4]);
  camera((t-S)/(E-S),[[0,[-2.8,5.4,13],[0,3.3,0],45],[.6,[1,6.6,12.4],[0,3.1,0],45],[1,[2.8,7.2,12.4],[0,2.7,0],45]]);const j=t>c[3]-.05;two(t,j?'faint':'point',j?'shrug':'akimbo',{a:{face:j?'sad':'smile'},b:{face:j?'sad':'smile'}})},
broth(t,S,E,c){const y=FY+1.0;show(G.pot,0,y,0,1.12);for(let i=0;i<110;i++){const a=rv(i)*6.283,p=(t*2.2+rv(i+9))%1;gl(Math.cos(a)*2.0*Math.sqrt(rv(i+5)),FY+.05+p*.95,Math.sin(a)*2.0*Math.sqrt(rv(i+5))+.5,.28*(1-p*.6),.8,p<.5?[.6,1.4,4]:[4,1.5,.4])}
  const ty=y+2.45*1.12;inst(G.bones,9,(o,i)=>{const t0=c[1]-.3+i*.09;if(t<t0-.4)return false;const a=i*2.4,r=.5+1.3*rv(i+3);const u=t-t0;o.position.set(Math.cos(a+t*.3)*r,u<0?ty+land(t,t0,5):ty+.08+.12*Math.sin(t*7+i*2),Math.sin(a+t*.3)*r);o.rotation.set(1.2+Math.sin(t*3+i)*.3,i*1.3+t*.4,.5);o.scale.setScalar(1.15)});
  inst(G.skinP,10,(o,i)=>{const t0=c[1]-.4+i*.09;if(t<t0-.4)return false;const a=i*2.4+1.2,r=.4+1.5*rv(i+13);o.position.set(Math.cos(a+t*.3)*r,t<t0?ty+land(t,t0,5):ty+.08+.1*Math.sin(t*8+i*3),Math.sin(a+t*.3)*r);o.rotation.set(-1.4+.25*Math.sin(t*5+i),i,.2);o.scale.setScalar(1.05)});
  for(let i=0;i<10;i++)drops(t,c[1]-.35+i*.09,Math.cos(i*2.4)*1.2,ty,Math.sin(i*2.4)*1.2,10,140+i,{sp:2,up:3.4,life:.5});bub(t,0,ty-.05,ty+.35,0,50,2.1,7);steam(t,0,ty+.2,0,50,2.0,4.2,.16*ss(c[2]-.3,c[3],t)+.05);
  const lq=t>c[2]-.1;if(lq){const a=t*2.6;const l=show(G.ladle,Math.cos(a)*.9,ty-.35,Math.sin(a)*.7,1.0);l.rotation.z=.12;l.userData.s.visible=false}
  camera((t-S)/(E-S),[[0,[-3.0,8.6,11.8],[0,3.6,0],45],[1,[3.0,7.4,12.6],[0,3.9,0],45]]);two(t,lq?'crank':'point',lq?'cheer':'direct')},
cool(t,S,E,c){block();const y=TT;show(G.tray,0,y,0,1);const fr=ss(c[1],c[2],t),wob=t>c[2]-.05?.42*Math.exp(-((t-c[2]+.05)%.72)*3.2)*(t<c[3]+1?1:.4):0;show(G.jelly,0,y+.14,0,1);G.jelly.userData.up(5.6,lerp(.25,1.25,eOut(ss(S-.2,c[0]+.4,t)))+(t<c[1]?.05*Math.sin(t*12):0)+.35*ss(c[2]-.1,c[2]+.1,t),4.0,wob,t-c[2]);
  if(t<c[1]-.05){const l=show(G.ladle,.9,y+3.0,.2,1.2);l.rotation.z=1.0;l.userData.s.visible=false;for(let i=0;i<90;i++){const q=(i/90+t*2.2)%1;gl(-.15+.26*(rv(i)-.5),y+2.7-q*1.9,.2+.2*(rv(i+9)-.5),.2,.95,AM)}}
  const cd=ss(c[1]-.1,c[1]+.3,t)*(1-ss(c[2]+.2,c[3],t));for(let i=0;i<150*cd;i++){const p=(t*.5+rv(i))%1;gl((rv(i+5)-.5)*7+.5*Math.sin(t*2+i),y+5.4-p*4.4,(rv(i+11)-.5)*5,.07+.05*rv(i+2),.9*Math.sin(p*3.14),[2,3,4])}
  if(t>c[2]-.1){const u=(t-c[2]+.05)%.72;put(1,V(-2.5,FY,3.6),.75,'direct',t,{s:1.5,face:'joy'});spark(t,c[2],-1.9,y+1.3,2.0,18,150,{c:AM})}else put(1,V(-2.7,FY,3.2),.6,'point',t,{s:1.45});put(3,V(2.8,FY,3.0),-.6,t>c[3]-.1?'dance':'akimbo',t,{s:1.45});if(t>c[3]-.05)spark(t,c[3]-.05,0,y+1.8,1.8,50,151);
  camera((t-S)/(E-S),[[0,[2.8,7.4,11.8],[0,2.9,0],45],[.5,[.2,5.6,12],[0,3.0,0],44],[1,[-2.6,5.0,12.2],[0,3.2,0],43]])},
mince(t,S,E,c){block();const m=c[2]-.1;const T=.2,q=(t-c[1]+.12)/T,n=Math.floor(q),f=q-n;const chop=t>c[1]-.12&&t<m;
  if(t<m+.05){const cut=clamp((t-c[1]+.12)/(m-c[1]+.1));const L=5.0*(1-cut);if(L>.1){show(G.jelly,-2.5+L/2,TT,0,1);G.jelly.userData.up(L,1.5,2.6,chop?.10*Math.exp(-f*4):0,t)}
   inst(G.cubes,240,(o,i)=>{const x=2.4-(i/240)*5.0,ct=c[1]-.12+(2.5-x)/5*(m-c[1]+.1);if(t<ct)return false;const u=Math.min(1,(t-ct)/.25);o.position.set(x+.35*u*rv(i+4)+.1,TT+.16+[0,.3,.6,.9][i%4]*(1-.55*u)+.25*Math.sin(u*3.14),-1.15+(i*7%9)/8*2.4+.2*(rv(i)-.5));o.rotation.set(rv(i)*2*u,rv(i+1)*3*u,rv(i+2)*2*u);o.scale.setScalar(.95)});
   const kx=2.5-5*cut,ky=chop?TT+.02+1.5*Math.pow(Math.abs(Math.sin(f*3.14)),.8):TT+2.4;const k=show(G.knife,kx,ky,-1.6,1.0);k.rotation.y=-Math.PI/2;k.rotation.order='YXZ';if(chop)spark(t,c[1]-.12+n*T,kx,TT+.8,1.4,8,160+n,{c:AM,life:.3})}
  else{const u=ss(m,c[3]+.2,t);const sq=1+.08*Math.sin(t*14)*ss(c[3]-.1,c[3],t);show(G.mound,0,TT+.35,0,1).scale.set(2.3*sq,1.75/sq*swing(t,m+.25,.12),2.1*sq);G.mound.rotation.y=2.4*ss(c[3]-.1,E,t);G.mound.position.y+=land(t,m+.22,5);
   inst(G.cubes,130,(o,i)=>{const t0=m+.25+rv(i)*(c[3]+.15-m-.25),a=i*2.4,h=Math.acos(1-.92*rv(i+60));const R=[Math.sin(h)*Math.cos(a+2.4*ss(c[3]-.1,E,t))*2.3,Math.cos(h)*1.8,Math.sin(h)*Math.sin(a+2.4*ss(c[3]-.1,E,t))*2.1];const y=t<t0?land(t,t0,6,.45):0;if(t<t0-.45)return false;o.position.set(R[0]*1.0*sq,TT+.35+R[1]/sq+y,R[2]*sq);o.rotation.set(rv(i)*3,rv(i+1)*3+y,rv(i+2)*3);o.scale.setScalar(.95)})}
  camera((t-S)/(E-S),[[0,[-3.0,6.6,12.2],[0,2.9,0],44],[.6,[1.6,6.2,11.8],[0,2.9,0],43],[1,[2.6,5.6,12.6],[0,3.2,0],44]]);two(t,t<m?'point':'crank',t<m?'direct':'crank')},
thin(t,S,E,c){block();const b=c[3]+.02;const k=eOut(ss(c[2]-.1,b,t))*1.0;const br=t>b;const ls=1+.22*ss(c[1]-.1,c[2]-.1,t);show(G.mound,0,TT+.42,0,1).scale.set(1.5,1.2,1.5);inst(G.cubes,46,(o,i)=>{const a=i*2.4,h=Math.acos(1-.9*rv(i+60));o.position.set(Math.sin(h)*Math.cos(a)*1.5,TT+.42+Math.cos(h)*1.24,Math.sin(h)*Math.sin(a)*1.5);o.rotation.set(rv(i)*3,rv(i+1)*3,0);o.scale.setScalar(.8)});if(br){inst(G.cubes,60,(o,i)=>{const u=t-b-rv(i)*.2;const a=(rv(i+5)-.5)*1.5;const y0=TT+1.2;if(u<0){o.position.set(0,TT+.9,0);o.scale.setScalar(.3);return}const y=Math.max(TT+.15,y0+3*u-12*u*u);o.position.set(Math.sin(a)*(1.2+3.2*Math.min(u,.55)),y,1.2+3.0*Math.min(u,.55)*(.5+rv(i)));o.rotation.set(u*9*(u<.5),i,u*7*(u<.5));o.scale.setScalar(.8)})}
  Bao(br?1.15:lerp(.03,1.35,k),{tear:br?eOut(ss(b,b+.16,t))*(1+.05*Math.sin(t*20)):0,pl:br?.4:k*.4},0,TT,0,1.3*(k<.05?ls:1.08));if(t>c[1]-.1&&t<c[2])for(let i=0;i<24;i++)gl(-3.4+i*.3,TT+.35,3.2*Math.sqrt(Math.max(0,1-Math.pow((-3.4+i*.3)/3.9,2))),.08,.9*Math.abs(Math.sin(t*9)),GOLD);spark(t,b,0,TT+2,2.4,50,170,{c:[3,2.8,2.2]});
  camera((t-S)/(E-S),[[0,[3.0,7.2,12.4],[0,2.9,0],45],[.6,[.4,5.4,12.4],[0,3.3,0],45],[1,[-1.4,5.0,11.8],[0,3.3,0],43]]);shake(t,b,.18);const j=br;two(t,j?'panic':'pull',j?'shrug':'pull',{a:{face:j?'shock':'smile'},b:{face:j?'sad':'smile'}})},
roll(t,S,E,c){block();const u=ss(c[1]-.1,c[2]-.1,t),v=ss(c[3]-.1,c[3]+.2,t);const g=show(G.dough,0,TT+.02,1.2,1.0);dough(g,lerp(2.1,3.05,u),lerp(.55,.72,v),lerp(.55,.15,u));
  const s=Math.sin((t-S)*8.5);const side=t<c[2]?1:0;if(t<c[2]+.1){const x=(2.35+.45*s)*(Math.floor((t-c[1])/.5)%2?-1:1);const p=show(G.pin,x,TT+lerp(1.06,.52,u),-.4,1.05);p.rotation.z=-x/.34}else{const p=show(G.pin,3.2,TT+2.4,-1.4,1);p.rotation.set(.5,.8,.3);p.visible=false}
  if(t>c[1]+.3&&t<c[2]+.1)for(const q of[-1,1])for(let i=0;i<16;i++)gl(q*(1.9+i*.07),TT+.36+.1*Math.sin(t*9),1.35,.09,.95,CY);if(t>c[2]-.05){const h=.72+.3+.12*Math.sin(t*9);for(let i=0;i<30;i++)gl(-1.0+i*.069,TT+h,1.35,.1,.95,GOLD);for(let i=0;i<12;i++)for(const q of[-1,1])gl(q*1.0,TT+h-i*.03,1.35,.09,.95,GOLD)}spark(t,c[3],0,TT+1,1.7,40,180);
  camera((t-S)/(E-S),[[0,[-3.0,5.6,12],[0,2.9,0],44],[.5,[0,4.4,11.8],[0,2.7,0],42],[1,[2.0,3.8,10.8],[0,2.7,0],41]]);two(t,t<c[2]?'crank':'point',t>c[3]?'cheer':'direct')},
pleat(t,S,E,c){block();const p=ss(c[1]-.15,c[2]-.02,t),k=eOut(ss(c[2]-.05,c[3]-.05,t));const g=Bao(lerp(1,1.45,p)+.55*k,{pl:lerp(p,1,k>0?1:0)},0,TT,0,1.35*swing(t,c[3]-.05,.12));g.rotation.y=p*1.2+k*1.9;if(k<.6)show(G.mound,0,TT+.55,0,1).scale.set(1.5,1.35,1.5);
  if(p>0&&p<1)for(let i=0;i<26;i++){const a=Math.PI/2+p*Math.PI*2-g.rotation.y-i*.02;gl(Math.cos(a)*2.6,TT+2.9+.3*rv(i),Math.sin(a)*2.6,.1,.9,GOLD)}if(t>c[3]-.08){spark(t,c[3]-.05,0,TT+4.1,.6,70,190);ringH(t,0,TT+4.0,0,1.0+1.6*ss(c[3],E,t),GOLD,60)}
  camera((t-S)/(E-S),[[0,[-2.6,10.2,9.0],[0,2.8,0],45],[.6,[1.4,8.6,10.6],[0,3.2,0],45],[1,[3.0,5.8,12.6],[0,3.6,0],45]]);two(t,t>c[3]-.05?'cheer':'crank',t>c[3]-.05?'dance':'point')},
steam(t,S,E,c){const y=FY+.9;show(G.steamer,0,y,0,1);const m=ss(c[2]-.1,c[3]+.25,t);const lid=1-eOut(ss(S+.05,c[1]+.1,t));const g=Cut(t,m,0,y+.3,.15,1.5*(1+.05*m));g.scale.y*=1+.03*Math.sin(t*8)*m;show(G.lid,0,y+4.9+lid*4+.12*Math.sin(t*11),-.9,1).rotation.z=.05*Math.sin(t*9);
  for(let i=0;i<70;i++){const a=(rv(i)-.5)*5.4,p=(t*1.8+rv(i+9))%1;gl(a,FY+p*.8,.9*(rv(i+5)-.5),.24*(1-p*.6),.8,p<.5?[.6,1.4,4]:[4,1.5,.4])}steam(t,-2.4,y+.6,.4,26,.6,5,.22);steam(t,2.4,y+.6,.4,26,.6,5,.22,40);if(m>0&&m<1)bub(t,0,y+1.0,y+3.0,.6,34,1.7,3);if(t>c[3]){spark(t,c[3]+.1,0,y+2.4,1.0,60,200,{c:AM});ringL(t,0,y+2.3,.5,3.0,AM,70)}
  camera((t-S)/(E-S),[[0,[2.6,4.6,13.6],[0,3.7,0],46],[.55,[.4,4.2,11.6],[0,3.3,0],43],[1,[-1.6,4.0,11.0],[0,3.3,0],42]]);two(t,t>c[3]?'cheer':'point',t>c[3]?'cheer':'akimbo')},
reveal(t,S,E,c){block();const a=c[2]-.08;if(t<a){Bao(.35+.1*Math.sin(t*4),{},0,TT,0,1.2);Flow(ss(S-.1,c[1]+.6,t),t,TT+.3);for(let i=0;i<60;i++){const q=(i/60+t*2)%1;gl(.2*(rv(i)-.5),TT+4.6-q*4.2,.2,.17,.95,AM)}if(t>c[1]+.55)cross(0,TT+1.9,3.4,2.1*Math.min(1,(t-c[1]-.55)/.12));
   camera((t-S)/(a-S),[[0,[-2.4,5.2,13.2],[0,3.4,0],46],[1,[-.6,5.0,12.4],[0,3.5,0],45]]);two(t,'shrug','shrug')}
  else{const k=eOut(ss(a,a+.38,t)),j=a+.36;if(k<.98)Bao(lerp(.3,2,k),{},0,TT,0,1.4);else Cut(t,0,0,TT,.4,1.45*swing(t,j,.12));inst(G.cubes,150,(o,i)=>{if(t>j)return false;const u=1-k,r=5.5*u*(.6+rv(i))+.6,q=i*2.4+t*5;o.position.set(Math.cos(q)*r,TT+1.5+Math.sin(i*1.7)*3.2*u+2*u,Math.sin(q)*r*.7+.8);o.rotation.set(t*6+i,t*5,i);o.scale.setScalar(1.1)});
   spark(t,j,0,TT+2.4,1.8,90,210);if(t>j){ringL(t,0,TT+2.0,.9,3.05+.15*Math.sin(t*7),GOLD,80);for(let i=0;i<40;i++)gl((rv(i)-.5)*4.4,TT+.7+rv(i+8)*2.4,.95,.05,.9*Math.abs(Math.sin(t*5+i)),AM)}
   camera((t-a)/(E-a),[[0,[.8,5.0,13.6],[0,3.6,0],46],[1,[0,4.4,11.2],[0,3.5,0],43]]);shake(t,j,.2);two(t,t>j?'cheer':'point',t>j?'dance':'direct')}},
end(t,S,E,c){const y=FY+2.6;const r=show(G.renge,0,y+.1+.12*Math.sin(t*3),0,1.3);r.rotation.y=.12*Math.sin(t*1.5);const g=Bao(2,{},0,y-.55+.12*Math.sin(t*3),0,1.05*swing(t,c[2],.08));g.rotation.y=t*.4;steam(t,0,y+3.0,.4,40,1.0,3,.2);ringL(t,0,y+1.5,-.5,3.2,GOLD,80,.8);conf(t,S-.1);
  camera((t-S)/(E-S),[[0,[-3.0,3.4,13.4],[0,4.0,0],47],[1,[2.6,4.6,14.2],[0,4.0,0],47]]);put(0,V(-2.9,FY,2.4),.4,'cheer',t,{s:1.35});put(1,V(2.9,FY,2.4),-.4,'dance',t,{s:1.35});put(2,V(-1.5,FY,3.3),.15,'dance',t,{s:1.25});put(3,V(1.5,FY,3.3),-.15,'cheer',t,{s:1.25});put(4,V(-3.3,FY,-.6),.4,'cheer',t,{s:1.5});put(5,V(3.3,FY,-.6),-.4,'cheer',t,{s:1.5})},
gag(t,S,E,c){const b=c[1]+.5,p=c[3]-.12;const ax=-1.75;put(2,V(ax,FY,1.2),1.25,t>b-.1?'bite':t>c[1]-.1?'direct':'akimbo',t,{s:2.1,face:t>p?'shock':'joy'});put(1,V(2.1,FY,1.0),-.9,t>p+.2?'panic':'akimbo',t,{s:2.0,face:t>p?'shock':'smile'});
  const k=eOut(ss(c[1]-.2,b,t));const sq=t>b?1-.14*Math.min(1,(t-b)/.1)+.03*Math.sin(t*30)*(t<p):1;const x=lerp(0,-.62,k),y=lerp(FY+1.3,FY+2.35,k);Bao(2,{},x,y,1.6,.46*sq);steam(t,x,y+1.2,1.5,20,.4,1.6,.2);
  if(t>p){arc(t,V(x+.7,y+.75,1.7),{x:5.2,y:3.0,z:-.6},.52,130,.13,13);for(let i=0;i<8;i++)drops(t,p+.25+i*.1,1.95,FY+3.0,1.5,22,230+i,{sp:3.6,up:3,life:.55})}
  camera((t-S)/(E-S),[[0,[-1.4,3.8,11.0],[0,3.6,0],45],[1,[1.2,3.9,10.0],[.1,3.7,0],44]]);shake(t,p+.1,.15)},
};
const ids=Ls.map(l=>l.id);const starts=Ls.map((l,i)=>i?l.t-.06:0);starts.push(T.end);window.starts=starts;window.N=Math.round(T.end*FPS);
function captions(t){const w=ow,h=oh;let cur='';cur=Ls[0].caps[0][1];for(const l of Ls)for(const[ct,tx]of l.caps)if(t>=ct-.05)cur=tx;if(t>T.end-.12&&0)cur='';const f=w*.0605;g2.font=`900 ${f}px NS`;g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';const y=h*.72;g2.save();g2.shadowColor='rgba(0,0,0,.45)';g2.shadowBlur=w*.008;g2.shadowOffsetY=w*.003;g2.strokeStyle='#000';g2.lineWidth=w*.0145;g2.strokeText(cur,w/2,y);g2.restore();g2.fillStyle='#fff';g2.fillText(cur,w/2,y)}
window.frame=(t,q=.92,cap=true)=>{let i=ids.length-1;while(i>0&&t<starts[i])i--;hideAll();hideChars();wMesh.forEach(m=>m.visible=false);CK.k=0;TIER=1;CK.k=1.2;CK.dy=1.0;W.p.n=0;U.uT.value=t;U.uClipX.value=1e3;U.uDusk.value=0;U.uRing.value=0;BB.DRY.value.set(9,9,9,9);
 const c=Ls[i].caps.map(x=>x[0]);SH[ids[i]](t,starts[i],starts[i+1],c);cam.updateMatrixWorld();
 const Lt=scene.userData.L,sd=scene.userData.sun;const dir=new THREE.Vector3();cam.getWorldDirection(dir);const foc=cam.position.clone().addScaledVector(dir,Math.min(cam.position.length()*.95,26));foc.y=0;const ext=clamp(cam.position.length()*.9,16,46);Lt.target.position.copy(foc);Lt.position.copy(foc).addScaledVector(sd,90);const s=Lt.shadow.camera;s.left=s.bottom=-ext;s.right=s.top=ext;s.near=5;s.far=190;s.updateProjectionMatrix();Lt.target.updateMatrixWorld();
 draw(cam);g2.drawImage(cv,0,0,ow,oh);if(cap)captions(t);return q?out.toDataURL('image/jpeg',q):0};
window.dbg={scene,ren};window.ready=1;
