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
// Cull off-camera background instances without changing the layout.
const landscape=scene.children.filter(m=>m.isInstancedMesh&&!Object.values(G).includes(m)).map(m=>{
 const a=m.instanceMatrix.array.slice(),c=m.instanceColor?.array.slice();
 m.geometry.computeBoundingSphere();
 const spheres=seqStatic(m.count,i=>m.geometry.boundingSphere.clone().applyMatrix4(new THREE.Matrix4().fromArray(a,i*16)));
 return {m,a,c,spheres}
});
function seqStatic(n,fn){return Array.from({length:n},(_,i)=>fn(i))}
const shadowSize=w<400?768:w<800?1536:3072;
scene.userData.L.shadow.mapSize.set(shadowSize,shadowSize);
function trim(){
 cam.updateMatrixWorld();
 const fr=new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));
 for(const {m,a,c,spheres} of landscape){
 let j=0;spheres.forEach((s,i)=>{
 if(!fr.intersectsSphere(s))return;
 m.instanceMatrix.array.set(a.subarray(i*16,i*16+16),j*16);
 if(c)m.instanceColor.array.set(c.subarray(i*3,i*3+3),j*3);j++});
 m.count=j;m.instanceMatrix.needsUpdate=true;if(c)m.instanceColor.needsUpdate=true
 }}
const sides=[-1,1],{sin,cos,PI,abs,sqrt}=Math;
const view=(u,...keys)=>{CK.k=0;camera(u,keys.map(([a,x,y,z,h,w=0,d=0,f=45])=>[a,[abs(x)<1.75?2*x:x,y,z],[w,h,d],f]));trim()};
const lines=(k,L)=>inst(G[k],L.length,(o,i)=>{const [a,b,r]=L[i];rod(o,a,b,r)});
const seq=(n,f)=>Array.from({length:n},(_,i)=>f(i));
function surf(y=1,piers=0,z=0){show(G.ocean,0,y,z);G.ocean.material.uniforms.pier.value=piers}
function dusk(d){U.uDusk.value=d;show(G.rim,4,3,-5);G.rim.intensity=3.4*d}
function flare(x,y,z,p){show(G.flash,x,y,z);G.flash.intensity=p}
function dust(t,b,x,y,z,n=48){
 for(let i=0;i<n;i++){const u=t-b-rv(i)*.12;if(u<0||u>.84)continue;
 const a=i*2.4,r=.28+u*(1+rv(i+30)*3);
 gl(x+r*cos(a),y+u*(.3+rv(i+100)*2),z+r*sin(a),.23+u*.95,.32*(1-u/.84),[.76,.59,.43])}}
function spray(t,b,x,y,z){
 const u=t-b;if(u<0||u>1.25)return;
 inst(G.mist,90,(o,i)=>{const f=u-rv(i)*.14,a=i*2.4,r=.35+f*(.6+rv(i+50)*2.4),v=2+rv(i+80)*6,h=f*(v-7*f);if(f<0||h<0)return false;
 o.position.set(x+r*cos(a),y+h,z+r*sin(a));const w=(.05+.14*rv(i+17))*(1-f*.78);o.scale.set(w,w*(1+abs(v-14*f)*.42),w);o.rotation.z=-.4*cos(a)});
 burst(t,b,x,y,z,80,100,{sp:6,up:6,life:1,c:[.74,1.6,2],floor:y})
}
const arc=x=>abs(x)<2.52?5.98+.25*x*x:7.565-(abs(x)-2.52)*1.23;
function towers(y=0){surf(1+y,1);for(const s of sides)show(G['pier'+s],s*2.52,y,0)}
function bridge(t,p=1,count=11,wind=0,when=-10){
 const steel=[],hangers=[];
 for(const s of sides){
 const P=x=>V(x,arc(x),s);for(let i=-24;i<24;i++)if((i+24)/48<p)steel.push([P(i*.21),P((i+1)*.21),.096])
 }
 for(let i=-10;i<=10;i++){const x=i*.5,j=abs(i),w=wind*cos(x*.61),b=when+j*.124,f=ss(b-.44,b,t),h=3.92+.55*w-3.7*(1-f)+.13*sin(21*(t-b))*Math.exp(-7*Math.max(0,t-b))*f;
 if(j>count||f<=0)continue;
 const d=show(G['road'+i],x,h,w*.72);d.rotation.set(.41*w,0,-wind*.33*sin(.61*x));
 for(const s of sides){const top=V(x,arc(x),s),base=V(0,-.11,s*.89).applyQuaternion(d.quaternion).add(d.position);
 hangers.push([top,base,.032]);if(t>b&&t<b+.3)spark(t,b,x,h,s,6,33+j,{life:.28,sp:2,up:2})}
 }
 lines('stay',steel);lines('tie',hangers)
}
function valley(t,S,E,c,sag){
 const u=(t-S)/(E-S),b=c[3]-.21,q=sag?ss(c[2]-.29,b,t):0,breakT=sag?Math.max(0,t-b):0,
 p=sag?1:ss(c[1]-.26,c[2],t),r=sag?1:ss(c[2]-.32,c[3]+.03,t);
 surf(1.05);
 for(const s of sides){show(G['cliff'+s],s*4.15,0,0);
 put(s<0?1:3,V(s*2.93,4.44,1.27),-s*.96,q>.15?'panic':r==1?'cheer':'pull',t,{s:.87,face:q>.15?'shock':'joy'})}
 const pos=(x,z,h=0)=>{const k=1-abs(x)/2.8,a=Math.min(1.46,breakT*4.7),l=2.8*k;
 return V(x+Math.sign(x||.01)*l*(1-cos(a)),4.51+h-.7*(1-(x/2.8)**2)-1.17*q*k-l*sin(a),z)};
 const L=[];
 inst(G.board,20,(o,i)=>{if((i+.5)/20>r)return false;const x=(i-9.5)*.28;
 o.position.copy(pos(x,0));o.rotation.z=Math.atan(.178*x+.42*q*Math.sign(x))+Math.sign(x)*Math.min(1.46,breakT*4.7);
 if(!sag)o.rotation.x=(1-ss(i/20,i/20+.19,r))*1.45});
 for(const z of [-.81,.81])for(let i=-10;i<10;i++){if((i+10)/20>=p)continue;
 const x=i*.28+.00001*Math.sign(i+.5);
 for(const h of [0,.93])L.push([pos(x,z,h),pos(x+.28,z,h),.048]);
 if(i%2==0)L.push([pos(x,z),pos(x,z,.93),.034])}
 lines('rope',L);
 if(sag){const x=-3.9*(1-ss(S-.16,c[2],t)),y=(breakT>0?2.64:pos(Math.max(-2.8,x),0).y)+.092-16*breakT**2;
 show(G.car,x,y,0,1.13).rotation.z=-.2*ss(-2.7,-1.6,x)*(1-q)-breakT*2.45;
 spray(t,b+.31,0,1.05,0);spark(t,b,0,2.8,.8,40);
 view(u,[0,3.6,7,17,4],[.52,0,5.7,16.3,3.8],[1,-.8,4.1,16.85,2.2]);shake(t,b+.31,.19)}
 else{spark(t,c[3],0,4.4,.8,70);view(u,[0,-3.5,8,17,3.8],[1,1.4,5,16.9,3.88])}
}
const SH={
 hook(...a){valley(...a,false)},sag(...a){valley(...a,true)},
 tower(t,S,E,c){
 const u=(t-S)/(E-S);surf(1,1);
 for(const s of sides){const b=c[2]-.25+s*.23,y=land(t,b,4.6,1.23)*.76;
 show(G['pier'+s],s*2.52,y,0).rotation.z=s*.034*y;dust(t,b,s*2.52,1.37,1);spark(t,b,s*2.52,1.55,1,38)}
 spray(t,c[2]-.02,2.52,1,0);
 bridge(t,ss(c[2],c[3]+.21,t),10,0,c[3]-.12);
 view(u,[0,4.7,9,16,6.4],[.6,1.2,4,15.65,4.35],[1,-4,5.8,15,4.1]);shake(t,c[2]-.02,.24)},
 thick(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[1]-.14,c[2]+.23,t),r=.23+.81*k;
 show(G.cable,-.55,3.85,1,r*swing(t,c[2]+.23)).rotation.set(.055,.25-.76*u,.25*sin(t*2));
 if(k>.4)show(G.measure,1.78,3.88,1.48,k*swing(t,c[2]));
 put(1,V(-1.7,FY,2),.6,'point',t,{s:1.27});put(2,V(1.68,FY,2),-.5,k>.7?'panic':'direct',t,{s:1.15,face:'shock'});
 spark(t,c[2]+.2,0,4,1.2,70);view(u,[0,1.6,6,13.5,2.9],[1,-1.45,4.1,14.5,2.84])},
 heavy(t,S,E,c){
 const u=(t-S)/(E-S),b=c[1],h=.046*ss(S,b,t)*(1-ss(b-.08,b,t)),L=[];
 show(G.cable,0,1.62+h,2,.73).rotation.z=.025*sin(t*25);
 for(let i=0;i<6;i++){const s=i%2?1:-1,z=1.37-Math.floor(i/2)*2.31;
 const effort=ss(S,b,t)+.23*sin(t*14+i*.61),slip=ss(c[3]-.18,c[3]+.17,t);
 const a=put(i,V(s*(2.01+.26*effort+.15*slip),FY,z),-s*1.25,slip>.7?'faint':t<b-.3?'crank':'tug',t,{s:1.16,face:slip>.5?'shock':'sad'});
 a.o.rotation.z=-s*(.06*effort+.25*slip);
 for(const k of sides){
 const grip=handPos(i,k).lerp(V(s*2.06,.32,z+.2*k),slip);
 L.push([V(s*1.19,1.37+h,z+.13*k),grip,.047])}
 if(t>b)for(let j=0;j<4;j++){const f=(t*2+rv(i*7+j))%1;
 gl(s*(2.44+.36*f),2.13+.5*sin(f*PI),z+.25*j,.067,1-f,CY)}}
 lines('rope',L);dust(t,b,0,FY,1.7,95);spark(t,b,0,.45,2,42);
 view(u,[0,-.65,6.5,15.3,1.18],[1,1.55,9.3,15.5,.91,0,-.9]);shake(t,b,.28)},
 sea(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(S,c[1]+.5,t),b=c[3],f=ss(c[2]-.35,b,t),d=Math.max(0,t-b),L=[];
 towers(3);show(G.ocean,0,4,-18.8);show(G.depth,0,2.38,2.2);show(G.bottom,0,.55,-4.8);
 for(const s of sides){for(let i=0;i<5;i++){const y=5.18-i*.72*f-d*d*6;
 L.push([V(.76*s,y,0),V(.76*s,y-.72*f,0),.077],[V(.76*s,y,0),V(-.76*s,y-.72*f,0),.043])}
 bub(t,s*.94,1,4,1,13,.35,s+5)}
 for(const s of sides)L.push([V(.76*s,5.18-d*d*6,0),V(.76*s,3.97,0),.085]);lines('bar',L);show(G.road0,0,5.27-d*d*6,0).scale.x=4.4;
 if(d>0)cross(0,3.65,2.45,1.13*ss(0,.16,d));spray(t,b+.45,0,4,0);
 view(u,[0,1.5,10,15.8,5.2],[.58,0,4,13,3.75],[1,-1.3,3.2,12,3.25])},
 heli(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[1]-.36,c[3]+.63,t),x=-2.4+5.3*k,y=8.72+1.1*sin(k*PI)+.12*sin(t*8),L=[];
 towers();show(G.heli,x,y,1,.79).rotation.z=-.21*sin(2*PI*k);
 G.rotor.rotation.y=t*49;G.tail.rotation.z=t*53;
 const P=a=>V(lerp(-2.52,x,a),lerp(7.54,y-.68,a)-sin(a*PI)*(1.7-.81*k),1);
 for(let i=0;i<36;i++)L.push([P(i/36),P((i+1)/36),.038]);lines('rope',L);
 spark(t,c[3]+.54,2.52,7.51,1,50);
 view(u,[0,-3.5,9,12.8,7.5,-2.28],[.5,0,8,16,6.65],[1,3.55,9.3,15.2,7.13,.56])},

 swap(t,S,E,c){
 const u=(t-S)/(E-S),b=c[1]+.32,k=ss(c[2]-.31,E,t),x=-.67+3.03*k,y=4.21,f=ss(c[1]-.44,b,t);
 show(G.frameW,2.27,FY,0);show(G.winch,2.27,3.1,0).rotation.z=-k*6;
 show(G.knot,x,y,0,.03+f).rotation.x=5*k;
 const L=[],R=[];
 for(let i=0;i<115;i++){
 const a=i*.08+3.25*k-9.53;
 if(a>x)continue;
 const P=a=>V(a,y+.024*sin(a*10-32.5*k)+.63*(1-f),.024*cos(a*10-32.5*k));
 R.push([P(a),P(a+.1),.157])}
 if(x<2.27)L.push([V(x,y,0),V(2.27,y,0),.052]);
 lines('rope',L);lines('bar',R);spark(t,b,x,y,0,40);
 put(1,V(1.27,FY,1.5),-.4,'crank',t,{s:1.4});put(3,V(-1.74,FY,1),.55,k?'pull':'point',t,{s:1.52});
 view(u,[0,-.7,5,13.7,2.9,.47],[1,1.3,6,14.5,2.88,.6])},
 grow(t,S,E,c){
 const u=(t-S)/(E-S),L=[],B=[S+.47,c[1],c[2],c[3]+.18];let r=.076;
 for(const b of B){r*=1+ss(b-.24,b,t)*.89;spark(t,b,0,3.6,r,30,80,{life:.34})}
 for(let j=0;j<6;j++){const P=i=>{const a=i*.31+j*PI/3-t*6,x=(i-17)*.34;return V(x,3.65+.048*x*x+r*.67*sin(a),r*.67*cos(a))};
 for(let i=0;i<34;i++)L.push([P(i-.075),P(i+1.075),r*.38])}
 lines('rope',L);put(1,V(-1.68,FY,1.4),.68,'crank',t,{s:1.43});put(3,V(1.67,FY,1.4),-.59,t>c[3]?'panic':'pull',t,{s:1.43,face:'shock'});
 view(u,[0,3.6,6,13,2.82],[1,-1.55,4,13.5,2.7])},
 walk(t,S,E,c){
 const u=(t-S)/(E-S),f=ss(S-.22,c[2]+.39,t),z=-6+12*f,h=-6.36+8.9*ss(S+.12,E+.35,t),A=[],R=[],M=[];
 surf(1);dusk(.42);
 const Y=a=>5+.046*a*a+.09*sin(t*5+a)*cos(a*.22)-.36*Math.exp(-((a-h)**2)*.56);
 for(const s of sides){
 show(G['pier'+s],0,0,s*7.2).rotation.y=PI/2;
 for(let i=-24;i<24;i++){const a=i*.3;for(const y of [0,1.12])A.push([V(s,Y(a)+y,a),V(s,Y(a+.3)+y,a+.3),.049])}
 for(let i=-10;i<=10;i++){const a=i*.66;R.push([V(s,Y(a),a),V(s,Y(a)+1.12,a),.026])}}
 for(let i=-36;i<36;i++){const a=i*.2;if(a>z)break;M.push([V(-1,Y(a),a),V(1,Y(a),a),.037])}
 for(let i=-5;i<=5;i++)for(let j=-9;j<9;j++){const a=j*.8;if(a>=z)break;const b=Math.min(z,a+.8);M.push([V(i*.18,Y(a),a),V(i*.18,Y(b),b),.022])}
 lines('rope',A);lines('tie',R);lines('mesh',M);
 show(G.reel,0,Y(z)+.33,z).rotation.set(0,PI/2,-z*3,'YXZ');
 put(1,V(0,Y(h)+.035,h),.1,'walk',t,{s:1.14,rate:1.44});
 spark(t,c[2]+.39,0,6.9,6,40);
 view(u,[0,6.4,10.5,4,5.97,0,-4.6],[.55,4.3,8.4,7,5.44,0,-.8],[1,1.59,7.52,6.14,6.23,0,1.47])},
 wire(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[1]-.19,c[3]+.51,t);
 surf();dusk(.68);show(G['pier-1'],0,0,-9,1.16).rotation.y=PI/2;
 inst(G.wires,BB.cells.length,(o,i)=>{
 const [x,y]=BB.cells[i],a=clamp((k*1.64-.95*rv(i+70))/.67+(i==0?1:0)),z=-9+17*a;
 if(a<=0)return false;
 const r=.18+.12*(1-a),v=sin(PI*a);
 o.position.set(x*r+v*1.4*sin(i*9),5.66+y*r+v*2*cos(i*7),z);
 o.rotation.x=.31*(a-.88)-.26*v*sin(i);o.scale.set(.146,.146,18);
 if(a<1)gl(o.position.x,o.position.y,z+.02,.075,.9,GOLD)
 });
 const L=[];for(let i=0;i<42;i++){const a=i*.4-9;L.push([V(-1,8.55-.17*(a+9),a),V(-1,8.55-.17*(a+9.4),a+.4),.05])}lines('rope',L);
 const z=-8+16*k;show(G.reel,-.99,8.24-.17*(z+9),z,.57).rotation.set(0,PI/2,k*35,'YXZ');
 flare(1,7,z,34);view(u,[0,-3.6,8.5,6,6.69,0,-5.25],[.64,1.1,6.3,12,5.93,0,1],[1,3.6,7,13.8,5.6,0,6])},
 squeeze(t,S,E,c){
 const u=(t-S)/(E-S),b=c[2],k=ss(c[1]-.09,b,t),q=ss(b,c[3],t);
 surf();dusk(.91);
 inst(G.wires,BB.cells.length,(o,i)=>{
 const [x,y]=BB.cells[i],r=.316+.196*(1-k),v=(1-k)*.16;
 o.position.set(x*r+v*sin(i+t*5),4.6+y*r+v*cos(i+t*5),1+v*4*sin(i*5+t));o.scale.set(.316,.316,16)});
 for(let i=0;i<10;i++){const a=i*PI/5+.21*(1-k),r=1.47*(1-k)+1.8*q;
 show(G['jaw'+i],-sin(a)*r,4.6+cos(a)*r,1).rotation.z=a}
 show(G.cuff,0,4.6,-4+4.98*q);
 flare(-2,6,2,28+115*Math.exp(-abs(t-b)*12));
 for(let i=0;i<8;i++)spark(t,b,1.86*sin(i*.785),4.6+1.86*cos(i*.785),1,16,120+i,{life:.46,sp:5,up:2});
 view(u,[0,4.1,6.3,14,4.43],[.51,.15,4.63,13.65,4.58],[1,-4,5.5,11.1,4.5]);shake(t,b,.22)},
 reveal(t,S,E,c){
 const b=c[2],v=t-b;
 if(v<-.35){
 const u=(t-S)/(b-.35-S),y=2.115+.043*sin(u*PI);
 show(G.cable,0,y,2);show(G.hoist,0,6.25+.5*u,0);
 lines('rope',sides.map(s=>[V(s*.32,6+.5*u,0),V(s*1.74,y+.34,0),.091]));
 if(t>c[1]-.18)cross(0,3.61,2.47,2.08*ss(c[1]-.18,c[1]+.06,t));dust(t,c[1],0,.5,1);
 view(u,[0,5.2,5.7,14.8,2.96],[1,1,3.6,15,2.82]);return}
 const u=(v+.35)/(E-b+.35),k=ss(-.35,.08,v),q=ss(.04,1.19,v);
 dusk(.98-.68*q);surf();for(const s of sides)show(G['pier'+s],0,0,s*8,1.09).rotation.y=PI/2;
 // A compression wave runs from the middle to both saddles.
 const {position:P,normal:N}=show(G.zipped,0,0,0).geometry.attributes;
 const Y=z=>5.13+.049*z*z;
 for(let j=0;j<=24;j++){
 const z=(j-12)*2/3,lag=abs(z)*.056,loose=1-ss(-.34+lag,.018+lag,v),slope=.098*z;
 const radius=.034+loose*.49*(1-(z/8)**2),angle=loose*1.27+z*.075;
 BB.cells.forEach(([x,y],i)=>{
 const X=1.09+radius*(cos(angle)*x-sin(angle)*y),H=Y(z)+radius*(sin(angle)*x+cos(angle)*y)+.17*sin(22*v-j*.8)*Math.exp(-4*Math.max(0,v))*sin(j*PI/24);
 for(let l=0;l<=8;l++){const a=l*PI/4,id=(i*25+j)*9+l,dx=cos(a),dy=sin(a);
 P.setXYZ(id,X+.0175*dx,H+.0175*dy,z);N.setXYZ(id,dx,dy,-dy*slope)}
 })
 }
 P.needsUpdate=N.needsUpdate=true;
 const L=[];
 for(let i=-20;i<20;i++){
 const F=j=>V(-1.09,Y(j*.4),j*.4);
 L.push([F(i),F(i+1),.19])}
 lines('stay',L);
 for(const s of sides){
 const z=s*clamp(v/.5)*7.88;
 if(v>0&&v<.5)for(let i=0;i<55;i++)gl(1.09+.34*cos(i),Y(z)+.34*sin(i),z-s*rv(i),.09,.95,GOLD)
 }
 show(G.cuff,1.09,Y(0),.12,.117);
 flare(1,6,2,100*(1-q));spark(t,b,1,5.27,.35,80,900,{sp:9,up:5,life:.65});
 view(u,[0,3.7,5.7,5.3,5.4,1.09],[.22,3.6,5.46,2.4,5.18,1.09],[.49,6.4,4.25,-1,5.1,.4],[1,13.8,10.3,-16,4.32,0,1.3,48]);shake(t,b,.14)},
 deck(t,S,E,c){
 const u=(t-S)/(E-S);towers();bridge(t,1,10,0,c[2]);
 view(u,[0,-5.2,4.6,15,4.76],[.56,-1.2,3.5,14.65,4.19],[1,5,8.5,14,4.16]);shake(t,c[2],.12)},
 end(t,S,E,c){
 const u=(t-S)/(E-S);towers();bridge(t);conf(t,S-.1);
 for(let i=0;i<6;i++)put(i,V((i-2.5)*.76,3.93,.26+.12*(i%2)),.2*sin(t+i),i%2?'cheer':'dance',t,{s:.77,face:'joy'});
 for(const s of sides)spark(t,c[2],s*2.5,7.5,1,35,133+s);
 view(u,[0,1.1,4.4,14.1,5.1],[1,-3.55,6,16,4.62])},
 gag(t,S,E,c){
 const u=(t-S)/(E-S),w=ss(c[1]-.12,c[2],t)*sin((t-c[2])*8+1.52);
 towers();bridge(t,1,10,w);
 for(const s of sides){const a=w*cos(.61),x=s,y=3.92+.55*a;
 put(s<0?1:2,V(x,y,a*.72),-.24*s,t<c[1]?'akimbo':'panic',t,{s:.94,face:t<c[1]?'smile':'shock'}).o.rotation.z=-a*.38}
 for(let i=0;i<10;i++)for(let j=0;j<10;j++){
 const x=(t*11+rv(i)*10)%10-5-j*.089;
 gl(x,3+rv(i+50)*4+.12*sin(2*x+t*8),1.65,.045,.09+j*.035,[1.7,2,2.3])}
 view(u,[0,-1.5,4.9,12,4.81],[1,1.15,3.76,11,4.68]);shake(t,c[2],.16)}
};
const ids=Ls.map(l=>l.id);const starts=Ls.map((l,i)=>i?l.t-.06:0);starts.push(T.end);window.starts=starts;window.N=Math.round(T.end*FPS);
function captions(t){const w=ow,h=oh;let cur='';cur=Ls[0].caps[0][1];for(const l of Ls)for(const[ct,tx]of l.caps)if(t>=ct-.05)cur=tx;if(t>T.end-.12&&0)cur='';const f=w*.0605;g2.font=`900 ${f}px NS`;g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';const y=h*.72;g2.save();g2.shadowColor='rgba(0,0,0,.45)';g2.shadowBlur=w*.008;g2.shadowOffsetY=w*.003;g2.strokeStyle='#000';g2.lineWidth=w*.0145;g2.strokeText(cur,w/2,y);g2.restore();g2.fillStyle='#fff';g2.fillText(cur,w/2,y)}
window.frame=(t,q=.92,cap=true)=>{let i=ids.length-1;while(i>0&&t<starts[i])i--;hideAll();hideChars();wMesh.forEach(m=>m.visible=false);CK.k=0;TIER=1;CK.k=1.2;CK.dy=1.0;W.p.n=0;U.uT.value=t;U.uClipX.value=1e3;U.uDusk.value=0;U.uRing.value=0;BB.DRY.value.set(9,9,9,9);
 const c=Ls[i].caps.map(x=>x[0]);SH[ids[i]](t,starts[i],starts[i+1],c);cam.updateMatrixWorld();
 const Lt=scene.userData.L,sd=scene.userData.sun;const dir=new THREE.Vector3();cam.getWorldDirection(dir);const foc=cam.position.clone().addScaledVector(dir,Math.min(cam.position.length()*.95,26));foc.y=0;const ext=clamp(cam.position.length()*.9,16,46);Lt.target.position.copy(foc);Lt.position.copy(foc).addScaledVector(sd,90);const s=Lt.shadow.camera;s.left=s.bottom=-ext;s.right=s.top=ext;s.near=5;s.far=190;s.updateProjectionMatrix();Lt.target.updateMatrixWorld();
 draw(cam);g2.drawImage(cv,0,0,ow,oh);if(cap)captions(t);return q?out.toDataURL('image/jpeg',q):0};
window.dbg={scene,ren};window.ready=1;
