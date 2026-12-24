import {THREE,V,rng,clamp,lerp,ss,noise,eOut,eIn} from './lib.js';
import {buildWorld,U,bed,M} from './world.js';
import {pipeline,W} from './water.js';
import {buildProps,G,hideAll,PX,PZ,R,SY,CXA,DY,RO,RI} from './build.js';
import {loadChars,C,put,hideChars} from './chars.js';
const qs=new URLSearchParams(location.search);const w=+(qs.get('w')||540),h=Math.round(w*16/9);const ow=+(qs.get('ow')||w),oh=Math.round(ow*16/9);
const T=await(await fetch('/audio/timing.json')).json();const Ls=T.lines;const FPS=30;
const ff=new FontFace('NS','url(/assets/font/NotoSansJP.ttf)');await ff.load();document.fonts.add(ff);
const cv=document.createElement('canvas');const ren=new THREE.WebGLRenderer({canvas:cv,preserveDrawingBuffer:true,antialias:false});ren.setSize(w,h,false);ren.shadowMap.enabled=true;ren.shadowMap.type=qs.get('sh')=='1'?THREE.PCFShadowMap:THREE.PCFSoftShadowMap;ren.outputColorSpace=THREE.LinearSRGBColorSpace;
const out=document.createElement('canvas');out.width=ow;out.height=oh;document.body.append(out);const g2=out.getContext('2d');g2.imageSmoothingQuality='high';
const scene=new THREE.Scene();const cam=new THREE.PerspectiveCamera(45,w/h,.15,600);
await buildWorld(scene,ren);const draw=pipeline(ren,scene,w,h,scene.userData);buildProps(scene);await loadChars(scene,6);
const bark=G.ringI.m.material;
const RND=rng(99),RV=[...Array(4000)].map(()=>RND());const rv=i=>RV[((i%4000)+4000)%4000];
// ballistic burst
function burst(t,t0,x,y,z,n,seed,o={}){n=Math.round(n*2.1);const u=t-t0;const life=o.life||.9;if(u<0||u>life*1.3)return;const sp=o.sp||4,up=o.up||5,r0=o.r||.3,sz=(o.sz||.12)*.62,c=o.c||[.95,.99,1];for(let i=0;i<n;i++){const k=seed*31+i*5;const a=rv(k)*6.283,q=rv(k+1),v=sp*(.3+.7*rv(k+2)),vy=up*(.35+.65*rv(k+3));const L=life*(.6+.7*rv(k+4));if(u>L)continue;const f=u/L;const yy=y+vy*u-4.9*u*u*(o.g??1);if(o.floor!==undefined&&yy<o.floor)continue;W.p.add(x+Math.cos(a)*(r0*q+v*u*.55),yy,z+Math.sin(a)*(r0*q+v*u*.55),sz*(.6+rv(k+2)*.9)*(1+f*(o.grow||.6)),c[0],c[1],c[2],(o.al||.9)*(1-f*f))}}
const pour=(m,A,B,rad)=>{const pts=[];for(let k=0;k<=10;k++){const t=k/10;pts.push(V(lerp(A.x,B.x,t),lerp(A.y,B.y,t*t),lerp(A.z,B.z,t)))}const key=A.toArray().join();if(m.userData.k!=key){m.userData.k=key;m.geometry.dispose();m.geometry=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),14,rad,8)}m.visible=true};
function screw(o,ang,t,run){const A=V(Math.cos(ang)*3.5,-2.75,Math.sin(ang)*3.5),B=V(Math.cos(ang)*8.3,2.55,Math.sin(ang)*8.3);o.visible=true;o.position.copy(A).add(B).multiplyScalar(.5);const y=B.clone().sub(A).normalize();const x=V(-Math.sin(ang),0,Math.cos(ang));const z=x.clone().cross(y);o.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x,y,z));if(o.userData.flip)0;o.userData.spin.rotation.y=-run*8;return{A,B}}
function camera(u,K){ // K: [[u,pos,look,fov]...]
 let i=0;while(i<K.length-2&&u>K[i+1][0])i++;const a=K[i],b=K[i+1]||a;let k=clamp((u-a[0])/((b[0]-a[0])||1));k=k*k*(3-2*k)*.55+k*.45;const P=V(...a[1]).lerp(V(...b[1]),k),L=V(...a[2]).lerp(V(...b[2]),k);cam.position.copy(P);cam.fov=lerp(a[3]||45,b[3]||45,k);cam.updateProjectionMatrix();cam.lookAt(L);return L}
const shake=(t,t0,a,d=.45)=>{const u=t-t0;if(u<0||u>d)return;const k=a*(1-u/d)**2;cam.position.x+=k*Math.sin(u*71);cam.position.y+=k*Math.sin(u*83+1)};
const barY=(x,z)=>bed(x,z)-.02;
const onBar=(i,x,z,pose,t,o)=>put(i,V(x,barY(x,z),z),o?.yaw??0,pose,t,o);
const ring=(two=true,inner=0,foam=1)=>{G.ringI.set();G.bandI.set();if(two){G.ringO.set();G.bandO.set();G.clayTop.visible=true;G.clayTop.position.y=1.02}U.uRing.value=two?6.37:RI;W.mat.uniforms.uRW.value=two?.6:.12;U.uInner.value=inner};
const abut=()=>{G.abut.set()};
const pier=()=>{G.pier.set();G.noses.forEach(n=>n.set())};
const sign=(x,y,z,s,ry=0)=>{G.sign.visible=true;G.sign.position.set(x,y,z);G.sign.scale.setScalar(s*1.25);G.sign.rotation.set(0,ry,0)};
const SH={
 hook(t,S,E,c){const u=(t-S)/(E-S);
  const f=(g,a,b,d,...r)=>g.fly(t,a,b,d,...r);
  f(G.abut,S-1.2,S-.1,.3);f(G.pier,S-.35,c[1]+.5,.55,[0,11,6],7);G.noses.forEach((n,i)=>f(n,S,c[1]+.7,.5,[i<2?-4:4,8,0],3));
  if(t>c[1])f(G.vous,c[1]+.55,c[3]-.35,.5,[0,9,3],6);if(t>c[2])f(G.key,c[3]-.5,c[3]-.3,.4,[0,8,0],0);if(t>c[2]+.2)f(G.span,c[3]-.45,c[3]+.55,.45,[0,8,4],7);if(t>c[3])f(G.deck,c[3]+.2,c[3]+.8,.4,[0,6,0],4);if(t>c[3])f(G.par,c[3]+.4,c[3]+.95,.4,[0,6,0],4);
  W.mat.uniforms.uPier.value=ss(S+.4,c[1]+.5,t);for(let i=0;i<9;i++)burst(t,S+.05+i*.2,(rv(i)-.5)*3,0,(rv(i+50)-.5)*6,34,i,{sp:4,up:5.5,sz:.15,floor:-.1});
  camera(u,[[0,[9,15,43],[0,.8,2],46],[.55,[6,15.5,45],[0,2,1],48],[1,[2,14,47],[0,3.2,0],49]]);
  onBar(0,2.6,21.5,t>c[3]?'cheer':'direct',t,{yaw:t>c[3]?0:2.8,side:1});onBar(1,-2.6,21,t>c[3]?'cheer':'point',t,{yaw:t>c[3]?0:3.4,side:-1})},
 sweep(t,S,E,c){const u=(t-S)/(E-S);const t0=c[2]+.05;U.uSurge.value=ss(c[2]-.5,c[2]+.3,t);W.mat.uniforms.uFoam.value=ss(c[2]-.5,c[2]+.3,t)*.9;
  abut();if(t<t0-.4)G.loose.fly(t,S-.45,c[1]+.75,.5,[0,9,4],6);else G.loose.set((it,i,o)=>{const d=(4-it.k)*.17+it.r[0]*.22;const q=Math.max(0,t-t0-d);if(q<=0)return;const vz=5+it.r[1]*5;const z=it.p.z+vz*q*Math.min(1,.35+q*1.2);const x=it.p.x+(it.r[2]-.5)*5.5*q;const y=Math.max(bed(x,z)+.35,it.p.y+(it.r[3]*2.2)*q-4.2*q*q);o.position.set(x,y,z);o.rotation.set(it.r[0]*7*q+1,q*3,it.r[1]*6*q);});
  for(let i=0;i<8;i++)burst(t,S+.05+i*.15,(rv(i+9)-.5)*4,0,(rv(i+70)-.5)*4,26,i+20,{sp:4,up:5,sz:.14,floor:-.1});
  for(let i=0;i<16;i++)burst(t,c[2]-.1+i*.1,(rv(i+19)-.5)*7,.2,-2.5+i*.55+rv(i)*2,60,i+40,{sp:6,up:6.5,sz:.2,floor:-.1,al:.8});
  camera(u,[[0,[4.5,5.6,31],[0,.6,0],42],[.5,[2.6,4.8,30],[0,1.2,0],42],[1,[-.6,4.1,29.5],[0,1.6,0],44]]);sign(4,21,-62,1.5);
  onBar(0,1.9,20.5,t>c[2]?'panic':'akimbo',t,{yaw:t>c[3]?.1:2.9});onBar(1,-1.7,20,t>c[2]?'panic':'direct',t,{yaw:t>c[3]?-.2:3.3})},
 logs(t,S,E,c){if(t<c[2]-.05){const u=(t-S)/(c[2]-S);U.uUnder.value=1;
   const T0=c[1]-.62,ord=[0,79,1,78,2,77,3,76,4,75];
   const drive=(it,o,idx)=>{const q=(t-(T0+idx*.15))/.42;if(q<=0)return false;o.position.y+=q<1?(1-q*q)*7:.0;if(q<1)o.rotation.z+=(1-q)*.1;else o.position.y-=0;if(q>=1){const s=t-(T0+idx*.15+.42);o.position.y+=.25*Math.exp(-s*7)*Math.abs(Math.cos(s*18));}};
   G.ringI.set((it,i,o)=>{const n=66;const k=Math.min(i,n-i);const idx=k*2-(i<n/2?1:0);return drive(it,o,Math.max(0,idx))});
   for(let k=0;k<12;k++){const i=k%2?(k+1)/2:-(k/2);const a=i/66*6.283+Math.PI/2;const x=Math.cos(a)*RI,z=Math.sin(a)*RI;const tt=T0+k*.15;burst(t,tt+.1,x,-.4,z,40,k+60,{sp:1.3,up:-3.5,g:-.45,sz:.075,life:1.1,al:.85});burst(t,tt+.36,x,bed(x,z)+.05,z,26,k+90,{sp:2.4,up:1.3,g:.12,sz:.22,life:1.2,c:[.72,.66,.5],al:.5,grow:2})}
   camera(u,[[0,[3.4,-2.35,13.8],[0,-1.2,5],52],[1,[1.2,-2.0,12.4],[0,-1.45,5],52]])}
  else{const s=c[2]-.05,u=(t-s)/(E-s);G.ringI.fly(t,s-.45,E-.95,.45,[0,9,0],1.2,.5);if(t>E-.9)G.bandI.fly(t,E-.9,E-.55,.3,[0,3,0],1,0);for(let i=0;i<22;i++){const a=i/22*6.283+Math.PI/2;burst(t,s-.05+i*.062,Math.cos(a)*RI,0,Math.sin(a)*RI,26,i+110,{sp:2.6,up:5,sz:.14,floor:-.1})}
   abut();if(t>E-.55){U.uRing.value=RI;W.mat.uniforms.uRW.value=.12}camera(u,[[0,[3,13,27],[0,-.4,1],46],[1,[7,14.5,23],[0,-.4,0],46]]);onBar(0,2.2,18.6,'direct',t,{yaw:2.9});onBar(1,-2.4,18.2,'point',t,{yaw:3.5,side:-1})}},
 leak(t,S,E,c){const u=(t-S)/(E-S);abut();ring(false,lerp(-.25,-2.3,ss(S-.3,c[1]-.1,t))+1.45*ss(c[1]+.3,E+.3,t));W.mat.uniforms.uLeak.value=ss(c[1]+.1,c[2],t);
  G.jets.forEach((j,i)=>{const on=c[1]-.05+j.userData.on*.8;j.visible=t>on;if(j.visible){const e=j.userData.end,k=clamp((t-on)*4);j.scale.setScalar(1);j.geometry.setDrawRange(0,Math.floor(j.geometry.index.count*k/6)*6);const lv=U.uInner.value;for(let q=0;q<14;q++){const ph=(t*2.2+rv(q+i*20))%1;const a=rv(q*3+i)*6.28;W.p.add(e.x+Math.cos(a)*ph*.7,lv+.1+1.5*ph-2.4*ph*ph+.1,e.z+Math.sin(a)*ph*.7,.09+.1*ph,.95,1,1,.85*(1-ph)*k)}}});
  camera(u,[[0,[4.2,11.5,17],[0,-1.2,0],44],[.45,[2.5,9.6,13],[0,-1.4,-.4],45],[1,[-.8,7.6,10.6],[0,-1.5,-1],46]]);
  put(0,V(-1.5,1.78,-RI),.1,t>c[1]?'panic':'akimbo',t);put(1,V(1.5,1.78,-RI),-.1,t>c[1]?'panic':'cheer',t)},
 clay(t,S,E,c){const u=(t-S)/(E-S);abut();ring(false,-1.2);if(t>c[1]-.35){U.uRing.value=6.37;W.mat.uniforms.uRW.value=.6}
  G.ringO.fly(t,S-.45,c[1]-.55,.45,[0,9,0],1.5,.6);if(t>c[1]-.6)G.bandO.fly(t,c[1]-.6,c[1]-.2,.3,[0,3,0],1,0);for(let i=0;i<20;i++){const a=i/20*6.283+Math.PI/2;burst(t,S+i*.05,Math.cos(a)*RO,0,Math.sin(a)*RO,22,i+140,{sp:2.6,up:4.6,sz:.14,floor:-.1})}
  const f=clamp((t-(c[1]+.1))/(E-.35-c[1]-.1));const lv=lerp(-1.6,1.4,f);if(t>c[1]){G.clayTop.visible=true;G.clayTop.position.y=lv;G.clay.set((it,i,o)=>{const land=c[1]+.1+(E-.5-c[1]-.1)*it.o;const d=.5,q=(t-land+d)/d;if(q<=0)return false;const y=lerp(-1.6,1.4,it.o)+.05;if(q<1){o.position.y=y+(1-q*q)*8;o.position.x+=(1-q)*(it.r[0]-.5)*3;o.position.z+=(1-q)*(it.r[1]-.5)*3;o.rotation.x+=q*4}else{o.position.y=y;if(lv>y+.35)return false}})}
  camera(u,[[0,[-7,12,20],[0,-.3,0],46],[.42,[-3,12.5,16],[0,.2,2],44],[1,[2.4,13.6,11.6],[.5,.6,4.3],40]]);
  put(0,V(-2,1.78,-RI),.1,'direct',t);put(1,V(1.6,1.78,-RI),-.2,'direct',t,{side:-1})},
 name(t,S,E,c){const u=(t-S)/(E-S);abut();ring(true,-1);const k=ss(c[1]-.15,c[1]+.15,t)*(1-ss(c[2]+.35,c[2]+.8,t))*(.75+.25*Math.sin((t-c[1])*9));bark.emissive.setRGB(.42*k,.21*k,.02*k);
  camera(u,[[0,[5,3.6,23],[0,3.6,0],46],[.45,[1.5,3.9,22],[0,3.9,0],46],[1,[-4,5,21],[0,3.4,0],46]]);sign(3,25,-62,1.4);put(0,V(-1.7,1.35,6.35),.05,t>c[1]?'cheer':'akimbo',t);put(1,V(1.7,1.35,6.35),-.05,t>c[1]?'cheer':'akimbo',t)},
 pump(t,S,E,c){const cut=c[1]-.02;const lvl=lerp(-.9,-4.6,ss(S+.1,cut-.02,t));abut();ring(true,lvl);
  const sc=[[G.screw1,1.26],[G.screw2,1.98],[G.screw3,-Math.PI/2+.5]];sc.forEach(([o,a],i)=>{const q=eOut((t-S+.35-i*.08)/.45);const{B}=screw(o,a,t,t-S);o.position.y+=(1-q)*8;if(q>=1&&t<c[2]+.5){const d=V(Math.cos(a),0,Math.sin(a));const s=B.clone().addScaledVector(d,-.1);s.y-=.35;const e=s.clone().addScaledVector(d,1.5);e.y=0;pour(G.pours[i],s,e,.3);for(let k=0;k<26;k++){const ph=(t*1.9+rv(k+i*40))%1,an=rv(k*3+i)*6.28;W.p.add(e.x+Math.cos(an)*(.2+ph*1.1),.05+2*ph-2.3*ph*ph,e.z+Math.sin(an)*(.2+ph*1.1),.12+.16*ph,.95,1,1,.85*(1-ph))}}});
  if(t<cut){const u=(t-S)/(cut-S);camera(u,[[0,[3,11.5,21],[0,-.2,1],48],[1,[.6,11.6,18.5],[0,-.6,1.4],48]]);put(0,V(4.1,1.35,4.85),-1.2,'crank',t);put(1,V(-4.3,1.35,4.7),1.2,'crank',t+.4)}
  else{const u=(t-cut)/(E-cut);camera(u,[[0,[3.2,4.6,4.4],[-.2,-3,-1],58],[.45,[1.8,1.2,4.5],[0,-2.6,-1.6],58],[1,[.2,-1.0,4.5],[0,-1.7,-2.5],60]]);if(t>cut+.05){const y=eOut((t-cut-.05)/.4);for(const[i,x]of[[0,-1.2],[1,1.3]])put(i,V(x,bed(x,-1.6)+(1-y)*4,-1.6),i?-.15:.15,'cheer',t)}else hideChars()}},
 sink(t,S,E,c){const u=(t-S)/(E-S);abut();ring(true,-6);const k=.13*ss(c[1]+.15,c[2]-.1,t)+.87*ss(c[2]-.1,E-.35,t),wob=.02*Math.sin(t*22)*ss(c[1]+.2,c[2],t)*(1-k);const an=-(.33*k+wob),sk=1.5*k;const piv=V(1.2,-3.2,0),q=new THREE.Quaternion().setFromEuler(new THREE.Euler(.06*k,0,an));const tilt=(it,o)=>{o.position.sub(piv).applyQuaternion(q).add(piv);o.position.y-=sk;o.quaternion.premultiply(q)};
  const bld=(g,a,b)=>t<c[1]+.05?g.fly(t,a,b,.45,[0,9,2],4):g.set((it,i,o)=>tilt(it,o));bld(G.pier,S-.45,c[1]-.5);G.noses.forEach(n=>bld(n,S-.35,c[1]-.45));
  for(let i=0;i<22;i++){const a=rv(i+7)*6.28;burst(t,c[2]+i*.075,1.2+Math.cos(a)*2,-3,Math.sin(a)*3.2,16,i+200,{sp:1.8,up:2.8,sz:.14,c:[.42,.31,.2],al:.95,life:.8,floor:-3.4})}
  camera(u,[[0,[4,10.5,15.5],[0,-1.4,0],44],[.4,[2,8.6,13.6],[0,-1.2,0],44],[1,[-3.4,6.9,13.2],[.5,-.6,0],44]]);if(t>c[2])cam.position.x+=.03*Math.sin(t*50);
  put(0,V(-2.4,1.35,-6),.3,t>c[2]?'panic':'akimbo',t);put(1,V(3.9,1.35,-5),-.4,t>c[2]?'panic':'point',t,{side:-1})},
 piles(t,S,E,c){const u=(t-S)/(E-S);ring(true,-6);U.uClipZ.value=0;G.sect.visible=true;G.wface.visible=true;G.mark.visible=true;G.mark.position.set(-.3,-9.4,.06);G.mark.scale.setScalar(.72);G.mark.rotation.z=.04;
  const hits=5;const cutz=(it)=>it.p.z<.02?undefined:false;[G.ringI,G.ringO,G.bandI,G.bandO].forEach(g=>g.set(cutz));const prog=(o)=>{const a=S+.15+o*(c[2]-S-.1),b=lerp(c[2]+.4,E-.55,o*.8+.1);const drop=.35;const x=t-a;if(x<0)return{y:null};if(x<drop)return{y:4.2+(1-x/drop)*5,r:3};const q=clamp((t-a-drop)/(b-a-drop))*hits;const n=Math.floor(q),f=q-n;const s=clamp(n+(f>.55?eOut((f-.55)/.18):0),0,hits)/hits;return{y:4.2*(1-s),r:n>=hits?99:(f<.55?Math.sin(f/.55*Math.PI*.5+0)*1.3:1.3*(1-Math.min(1,(f-.55)/.09)))}};
  G.piles.set((it,i,o)=>{const p=prog(it.o);if(p.y===null)return false;o.position.y+=p.y});G.rams.set((it,i,o)=>{const p=prog(it.o);if(p.y===null||p.y>4.3)return false;o.position.y=-3.2+p.y+.42+(p.r==99?ss(0,1,(t-E+.55)*2)*9+.0:p.r)});
  for(let i=0;i<9;i++)burst(t,S+.5+i*.3,(rv(i+3)-.5)*5,-3.1,.35,16,i+240,{sp:1.6,up:2.5,sz:.1,c:[.42,.31,.2],life:.7});
  camera(u,[[0,[5.6,4.2,27],[0,-1.4,0],45],[.5,[2,1.0,25],[0,-3.0,0],45],[1,[-2,-1.4,22],[0,-4.4,0],45]]);put(0,V(-6.4,1.35,-.9),1.2,'direct',t);put(1,V(6.4,1.35,-.9),-1.2,'direct',t,{side:-1})},
 pier(t,S,E,c){const cut=c[1]+.02;abut();if(t<cut){const u=(t-S)/(cut-S);ring(true,-6);G.caps.set();G.pier.fly(t,S-.4,cut-.55,.42,[0,9,2],5);G.noses.forEach(n=>{});camera(u,[[0,[-3,9.5,15],[0,-1.6,0],44],[1,[-5,7.6,12.5],[0,-1,0],44]]);put(0,V(-2.4,1.35,-6),.3,'direct',t);put(1,V(3.4,1.35,-5.4),-.4,'direct',t,{side:-1})}
  else{const u=(t-cut)/(E-cut);const wt=c[3]-.55;G.pier.set();G.noses.forEach((n,i)=>n.fly(t,cut-.1+(i>1?.3:0),c[2]+.45+(i>1?.2:0),.4,[0,7,i<2?-3:3],2,1));if(t<wt+.55){const k=eIn((t-wt+.25)/.75);if(t<wt+.1){U.uRing.value=6.37;W.mat.uniforms.uRW.value=.6;U.uInner.value=lerp(-3.4,0,ss(c[2],wt+.1,t))}for(const g of[G.ringI,G.ringO])g.set((it,i,o)=>{o.position.y+=k*(16+it.r[0]*6);o.rotation.z+=k*(it.r[1]-.5)*.8});if(k<=0){G.clayTop.visible=true;G.clayTop.position.y=1.02;G.bandI.set();G.bandO.set()}}
   const f=ss(wt,wt+.6,t);W.mat.uniforms.uPier.value=f*1.3;W.mat.uniforms.uFoam.value=.35*f;for(let i=0;i<26;i++)burst(t,wt+.25+i*.085,(rv(i)-.5)*.6,.1,-4.9,16,i+260,{sp:2.6,up:3.2,sz:.12,life:.6,floor:-.1});
   camera(u,[[0,[-5,7,-14],[0,-.4,-1.5],46],[.5,[-3.4,8,-14.5],[0,-.2,-1.5],46],[1,[.3,9.6,-15.5],[0,-.4,-.5],46]])}},
 arch(t,S,E,c){const u=(t-S)/(E-S);abut();pier();W.mat.uniforms.uPier.value=1;G.cent.fly(t,c[1]-.55,c[2]-.35,.45,[0,8,6],6);if(t>c[2]-.5)G.vous.fly(t,c[2]-.35,E-.4,.45,[0,9,2],5,3);
  camera(u,[[0,[17,8,33],[1,2.4,0],46],[.5,[12,8.4,34],[.5,3,0],46],[1,[6,9.5,33],[1.5,3.6,0],46]]);sign(-4,29,-66,1.3);put(0,V(-.75,1.24,.9),.2,'direct',t);put(1,V(.8,1.24,.7),-.2,'direct',t,{side:-1})},
 fall(t,S,E,c){const u=(t-S)/(E-S);abut();pier();W.mat.uniforms.uPier.value=1;const k=eIn((t-c[0]-.75)/.75);if(k<1)G.cent.set((it,i,o)=>{o.position.y-=k*(7+it.r[0]*3);o.position.z+=k*(5+it.r[1]*5);o.rotation.x+=k*1.2});const t0=c[1]-.12;
  G.vous.set((it,i,o)=>{const d=Math.pow(Math.abs(it.a)/1.57,1.2)*.75+it.r[0]*.08;const q=t-t0-d;if(q<=0){o.position.y+=-.05*Math.max(0,q+.3)*2;return}const x=it.p.x-Math.sign(it.a)*q*.7*it.r[1],z=it.p.z+(it.r[2]-.5)*2.2*q;let y=it.p.y-4.9*q*q*1.3;const ti=Math.sqrt(Math.max(0,it.p.y)/6.4);if(q>ti)y=-(q-ti)*3.2;y=Math.max(y,bed(x,z)+.4);o.position.set(x,y,z);const e=Math.min(q,ti+.4);o.rotateX((it.r[3]-.5)*5*e);o.rotateZ((it.r[1]-.5)*5*e)});
  G.vous.items.forEach((it,i)=>{if(i%2)return;const d=Math.pow(Math.abs(it.a)/1.57,1.2)*.75+it.r[0]*.08;const ti=Math.sqrt(Math.max(.1,it.p.y)/6.4);burst(t,t0+d+ti,it.p.x,0,it.p.z,34,i+300,{sp:4.2,up:7.5,sz:.17,floor:-.1,life:1})});
  camera(u,[[0,[8.5,6.4,28],[4.9,2.6,0],46],[.45,[7,5.4,27],[4.9,2.2,0],46],[1,[5,4.4,25.5],[4.8,1.6,0],46]]);if(t>t0+.6)shake(t,t0+.7,.12,1);
  put(0,V(-.75,1.24,1.2),t>t0-.1?.3:1.2,t>t0-.1?'panic':'akimbo',t);put(1,V(.65,1.24,1.5),t>t0-.1?.15:1.2,t>t0-.1?'panic':'point',t)},
 key(t,S,E,c){const u=(t-S)/(E-S);abut();pier();W.mat.uniforms.uPier.value=1;G.cent.set();G.vous.set();const a=c[2]-.05;const h=[a+.45,a+.85,a+1.25];const base=1.0;let y=t<a?6-2.2*ss(S+.3,a,t)+.12*Math.sin(t*3):lerp(3.8,base,eIn((t-a)/.32));if(t>=a+.32){y=base;h.forEach((x,i)=>{y-=base/3*eOut((t-x)/.09)})}
  if(t>S+.25)G.key.set((it,i,o)=>{o.position.y+=y;if(t<a)o.rotation.y=(t-a)*1.2*0});G._key.emissive.setRGB(.10,.05,.0);h.forEach((x,i)=>{for(const z of[-1.3,1.3])burst(t,x,CXA,SY+R+.9,z,30,i+400+z,{sp:3.4,up:2.6,sz:.13,c:[.85,.78,.64],life:.7,al:.8,g:.6,grow:1.6})});
  camera(u,[[0,[11.5,9.6,15],[CXA,6.4,0],42],[.5,[9.4,9.9,11.4],[CXA,7.2,0],42],[1,[7.7,9.3,9.6],[CXA,6.6,0],42]]);h.forEach((x,i)=>shake(t,x,.1+.07*i,.35));
  const Y=x=>SY+Math.sqrt((R+.95)**2-(x-CXA)**2);const hit=h.some(x=>t>x-.22&&t<x+.1);put(0,V(CXA-1.75,Y(CXA-1.75)-.02,.9),1.35,t<a?'direct':'crank',t*1.2);put(1,V(CXA+1.75,Y(CXA+1.75)-.02,.9),-1.35,t<a?'direct':'crank',t*1.2+.3)},
 load(t,S,E,c){const u=(t-S)/(E-S);abut();pier();W.mat.uniforms.uPier.value=1;G.key.set();G.vous.set();const pulse=t<c[1]+.2;const col=new THREE.Color();G.vous.items.forEach((it,i)=>{const d=Math.abs(it.a)/1.57;const k=pulse?Math.max(0,1-Math.abs(((t-S)*1.15)%1.15-d)/.22):0;col.setRGB(it.c+k*.9,it.c+k*.35,it.c-k*.35);G.vous.m.setColorAt(i,col)});G.vous.m.instanceColor.needsUpdate=true;G._key.emissive.setRGB(.10,.05,0);
  const k=eIn((t-c[1]+.05)/.7);if(k<1)G.cent.set((it,i,o)=>{o.position.y-=k*(7+it.r[0]*3);o.position.z+=k*(5+it.r[1]*5);o.rotation.x+=k*1.2});for(let i=0;i<8;i++)burst(t,c[1]+.35+i*.05,(i%2?1:-1)*(3+rv(i)*8),0,1+rv(i+4)*3,40,i+450,{sp:4,up:5,sz:.16,floor:-.1});
  const a=c[1]+.45;if(t>a){G.span.fly(t,a,c[2]-.2,.4,[0,8,3],6);G.deck.fly(t,a+.35,c[2]-.05,.35,[0,6,0],4);G.par.fly(t,a+.5,c[2]+.1,.35,[0,6,0],4)}
  if(t>c[2]-.3){const x=lerp(17,.9,(t-c[2]+.3)/(E-c[2]+.3));const y=DY+.28;G.cart.visible=true;G.cart.position.set(x,y+.02*Math.abs(Math.sin(t*14)),0);G.cart.rotation.set(0,Math.PI,.008*Math.sin(t*13));G.cart.userData.wh.forEach(w=>w.rotation.z=(17-x)/.62*1);put(0,V(x-3.3,y,.95),-Math.PI/2,'pull',t,{rate:1.6});put(1,V(x-3.3,y,-.95),-Math.PI/2,'pull',t+.3,{rate:1.6});put(2,V(x+2.6,y,.6),-Math.PI/2,'carry',t,{rate:1.6});put(3,V(x+2.6,y,-.6),-Math.PI/2,'carry',t+.2,{rate:1.6})}
  camera(u,[[0,[8.6,7.8,20],[CXA-.5,4.6,0],45],[.32,[9.5,7,25],[CXA-1.5,4,0],46],[.6,[10,11.5,25],[5.5,6.2,0],44],[1,[4.5,12,21],[1.8,6.8,0],44]])},
 end(t,S,E,c){const u=(t-S)/(E-S);abut();pier();W.mat.uniforms.uPier.value=1;G.vous.set();G.keyPlain.set();G.span.set();G.deck.set();G.par.set();const y=DY+.28;[[0,-1.25,1.1],[1,1.25,1.1],[2,-5.2,.3],[3,5.2,.3],[4,9,.4],[5,-9,.4]].forEach(([i,x,z])=>put(i,V(x,y,z),0,i%2?(u<.3?'cheer':'dance'):(u<.3?'cheer':'dance'),t));
  camera(u,[[0,[2.6,11,13.5],[0,8.6,0],40],[.3,[1.5,11.4,15.5],[0,8.3,0],41],[1,[-6,14.6,33],[0,4.6,0],46]])}
};
const ids=Ls.map(l=>l.id);const starts=Ls.map((l,i)=>i?l.t-.06:0);starts.push(T.end);window.starts=starts;window.N=Math.round(T.end*FPS);
function captions(t){const w=ow,h=oh;let cur='';cur=Ls[0].caps[0][1];for(const l of Ls)for(const[ct,tx]of l.caps)if(t>=ct-.05)cur=tx;if(t>T.end-.12&&0)cur='';const f=w*.0605;g2.font=`900 ${f}px NS`;g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';const y=h*.72;g2.save();g2.shadowColor='rgba(0,0,0,.45)';g2.shadowBlur=w*.008;g2.shadowOffsetY=w*.003;g2.strokeStyle='#000';g2.lineWidth=w*.0145;g2.strokeText(cur,w/2,y);g2.restore();g2.fillStyle='#fff';g2.fillText(cur,w/2,y)}
window.frame=(t,q=.92,cap=true)=>{let i=ids.length-1;while(i>0&&t<starts[i])i--;hideAll();hideChars();M.rocks.forEach(r=>r.castShadow=ids[i]!='piles');W.p.n=0;U.uT.value=t;U.uClipZ.value=1e3;U.uRing.value=0;U.uInner.value=0;U.uUnder.value=0;U.uSurge.value=0;const mu=W.mat.uniforms;mu.uPier.value=0;mu.uFoam.value=.12;mu.uLeak.value=0;mu.uRW.value=.6;bark.emissive.setRGB(0,0,0);G.jets.forEach(j=>j.visible=false);G.pours.forEach(j=>j.visible=false);if(window.wasPulse){G.vous.items.forEach((it,i)=>G.vous.m.setColorAt(i,new THREE.Color(it.c,it.c,it.c)));G.vous.m.instanceColor.needsUpdate=true}window.wasPulse=ids[i]=='load';
 const c=Ls[i].caps.map(x=>x[0]);SH[ids[i]](t,starts[i],starts[i+1],c);cam.updateMatrixWorld();
 const Lt=scene.userData.L,sd=scene.userData.sun;const dir=new THREE.Vector3();cam.getWorldDirection(dir);const foc=cam.position.clone().addScaledVector(dir,Math.min(cam.position.length()*.95,30));foc.y=0;const ext=clamp(cam.position.length()*.9,16,46);Lt.target.position.copy(foc);Lt.position.copy(foc).addScaledVector(sd,90);const s=Lt.shadow.camera;s.left=s.bottom=-ext;s.right=s.top=ext;s.near=5;s.far=190;s.updateProjectionMatrix();Lt.target.updateMatrixWorld();
 draw(cam);g2.drawImage(cv,0,0,ow,oh);if(cap)captions(t);return q?out.toDataURL('image/jpeg',q):0};
window.dbg={scene,ren};window.ready=1;
