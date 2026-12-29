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
scene.userData.L.shadow.mapSize.setScalar(w<500?512:2048);
const distant=scene.children.filter(o=>o.isInstancedMesh&&!Object.values(G).includes(o)).map(o=>{
 const all=[],m=new THREE.Matrix4();o.geometry.computeBoundingSphere();
 for(let j=0;j<o.count;j++){o.getMatrixAt(j,m);all.push(o.geometry.boundingSphere.clone().applyMatrix4(m))}
 return [o,all,o.instanceMatrix.array.slice(),o.instanceColor?.array.slice()]
});
const frustum=new THREE.Frustum();
scene.onBeforeRender=(renderer,sc,view)=>{
 frustum.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(view.projectionMatrix,view.matrixWorldInverse));
 for(const [o,all,data,tint] of distant){
 let count=0;
 for(let i=0;i<all.length&&count<300;i++){
 if(!frustum.intersectsSphere(all[i]))continue;
 o.instanceMatrix.array.set(data.subarray(16*i,16*i+16),16*count);
 if(tint)o.instanceColor.array.set(tint.subarray(3*i,3*i+3),3*count);
 count++
 }
 o.count=count;o.instanceMatrix.needsUpdate=true;if(tint)o.instanceColor.needsUpdate=true;
 }
};
const {sin,cos,PI,abs,sqrt,exp}=Math,side=[-1,1],floorY=.64;
function lens(u,...keys){
 CK.k=0;camera(u,keys.map(([a,x,y,z,h,d=0,b=0,f=45])=>[a,[x,y,z],[b,h,d],f]))
}
function man(i,t,x,y,z,s,pose,face,yaw=0){return put(i,V(x,y,z),yaw,pose,t,{s,face,side:x>0?-1:1}).o}
function park(full=false){show(G.field);show(G.stand1);if(full)show(G.stand0);show(G.lights)}
function light(x,y,z,k,c=0x55dfff){let l=show(G.flash,x,y,z);l.color.setHex(c);l.intensity=k}
function surface(m,n,h,f){
 let a=m.geometry.attributes;for(let i=0;i<=h;i++)for(let j=0;j<=n;j++){
 let k=i*(n+1)+j,[x,y,z,u,v]=f(j/n,i/h);a.position.setXYZ(k,x,y,z);a.uv.setXY(k,u??x/3.6,v??z/3.6)}
 a.position.needsUpdate=a.uv.needsUpdate=true;m.geometry.computeVertexNormals()
}
function roof(t,H,full=0,net=0,sway=0,loose=0,Y=4.67,R=3.57,iron=false){
 G.grid.value=net;
 for(let b=1;b>=1-full;b--){
 const m=show(G[(iron?'iron':'roof')+b],0,Y,0);
 surface(m,96,46,(v,r)=>{
 let a=PI*(b+v),x=cos(a)*r,z=sin(a)*r,q=1-r*r,
 y=H*q**(H>2?.68:.88)+loose*(.11*sin(18*a+t*5)*r+.18*sin(31*r-7*t))*sqrt(q)*r,
 k=ss(.62*r,.62*r+.1,net);
 y+=k*.113*abs(sin(x*PI*4.5)*sin(z*PI*4.5))*ss(1,.91,r);
 return [R*x+sway*q,y+sway*x*q,R*z,x,z]
 })
 }}
function dust(t,b,y,z,r){
 let u=t-b;if(u<0||u>1.32)return;
 for(let i=0;i<136;i++){
 let a=i*2.4,q=r*(rv(i)*.54+.31+u*.54);
 gl(q*cos(a),y+(.2+rv(i+221)*2)*sqrt(u),z+sin(a)*q,.093+u*(.38+.57*rv(i+72)),.155*(1-u/1.32),[.73,.46,.25])}
 spark(t,b,0,y,z,56,72,{sp:7,r,life:.48,sz:.067})
}
function arrows(t,k=1,H=2){
 inst(G.wind,44,(o,i)=>{
 let x=(i%11-5)*.51,z=.61-Math.floor(i/11)*.68,a=(t*.94+.62*rv(i)+.18*abs(x))%1,q=1-(x*x+z*z)/12.9;
 o.position.set(x,1.03+a*(3.05+H*q),z);o.rotation.z=-x*.104;o.scale.setScalar(k*(.55+.51*sin(a*PI))*ss(0,.13,a)*ss(1,.85,a))});
 for(let i=0;i<91;i++){let a=(t*1.12+rv(i))%1,x=(rv(i+55)-.5)*5;gl(x,1+a*(3.38+H*(1-x*x/13)),rv(i+115)*2-1.5,.039,k*sin(a*PI),CY)}
}
const apron=FY+.22;
function entry(t){show(G.hall,0,apron);U.uDusk.value=.36;light(-.7,2.3,-1.2,24)}
function gust(t,b){
 let k=ss(b,b+.32,t);if(!k)return;
 inst(G.paper,52,(o,i)=>{let a=(rv(i)+t*1.38)%1;if(a>(t-b)*1.38)return false;
 o.position.set((rv(i+60)-.5)*(2+a*4),.12+rv(i+280)*(1.6+3*a),a*7);o.rotation.set(t*9+i,t*8+i,a*9)});
 inst(G.wind,13,(o,i)=>{let a=(rv(i)+t*1.62)%1;if(a>(t-b)*1.62)return false;
 o.position.set((rv(i+12)-.5)*(2+a*3),.52+rv(i+151)*3.17,a*6.4);o.rotation.set(1.57,(rv(i+12)-.5)*.73,0);o.scale.set(.74,1.73,.74)});
 for(let i=0;i<60;i++){let a=(rv(i)+t*1.31)%1;gl((rv(i+42)-.5)*(2+4*a),.19+rv(i+161)*3,a*k*6,.035,k*sin(a*PI),CY)}
}
const SH={
 hook(t,S,E,c){
 let u=(t-S)/(E-S),k=ss(c[1]-.34,c[2],t);
 park(true);if(k)roof(t,1.82*k,1,k,0,1-k,4.67+1.24*(1-k),3.56*k);
 for(let s of side){
 man(s+2,t,s*1.27,FY,4.11,1.15,k<1?'direct':'akimbo','joy',-s*.46);
 if(k>0&&k<1)rod(G['cord'+s],handPos(s+2,-s),V(s*1.56*k,4.67+1.24*(1-k),3.2*k),.029*sin(k*PI)**.3)
 }
 spark(t,c[3],0,5.19,2,62,24,{sp:7});lens(u,[0,1,18,12,1.03],[.56,-1,11.9,16,1.32],[1,-3.6,6,18,1.59])},
 pillar(t,S,E,c){
 let b=c[3],v=t-4.94,k=ss(S,c[1]+.22,t),j=clamp((t-c[2]+.5)/(b-c[2]+.5));
 park();show(G.post,.56,floorY,0).scale.y=k*1.2;
 let x=v<0?.004+5*v:.004-3.1*v;
 show(G.ball,x,3.51-1.1*v-5.3*v*v,.21+abs(v)*2).rotation.x=12*t;
 let r=Math.max(0,t-b);
 man(1,t,-1.46+j*1.52-.95*ss(0,.47,r),floorY,.42,.99,r?'panic':j?'run':'point',r?'shock':'smile',1.18-1.4*ss(0,.42,r)).rotation.z=.53*sin(r*6)*exp(-r*1.4);
 lens((t-S)/(E-S),[0,-3.7,3.4,10,1.88],[.63,-.4,2.6,9,2.03],[1,1,2,8.9,1.88]);shake(t,b,.154);spark(t,4.94,.18,3.55,.33,30,71,{sz:.069,life:.36});spark(t,b,.13,2.1,.7,18,72,{sz:.062,life:.29})},
 heavy(t,S,E,c){
 let b=c[3],u=(t-S)/(E-S),f=ss(c[1]-.3,c[1]+.13,t),a=ss(c[1],c[2],t),k=ss(c[2],b-.14,t),v=t-b;
 park();if(f<1)show(G.post,0,floorY,0).scale.y=1.1*(1-f);
 const y=1.65+land(t,b,3.02,.36)+1.37*(1-a),bend=.48-1.15*k;
 roof(t,bend,0,0,0,0,y,2.79,true);show(G.ribs,0,y,0);
 for(let m of [G.beam,G.stud])inst(m,24,(o,i)=>{
 const x=(i-11.5)*.233,q=1-(x/2.8)**2;
 o.position.set(x,y+bend*q**.88-.16,m===G.stud?.092:0);
 o.rotation.z=Math.atan(-bend*1.76*x*q**(-.12)/7.84);
 if(m===G.beam)o.scale.x=.24/cos(o.rotation.z)
 });
 for(let s of side)man(s+2,t,s*1.61,floorY,2.53,.93,k>.33?'panic':'direct',k>.3?'shock':'smile',-s*.46);
 lens(u,[0,1.6,5.8,13.4,2.3],[.58,1,2.02,13.5,2.13],[1,-1,5.2,13.3,1.29]);shake(t,b,.33);dust(t,b,.8,.7,3.1)},
 cloth(t,S,E,c){
 let k=ss(c[2]-.6,c[3],t),y=ss(S,c[1],t);
 park();roof(t,.31-2.39*k+.085*sin(t*8),0,0,0,1,4.67+1-y);
 man(0,t,0,floorY,.21,1.01,k>.52?'panic':'akimbo',k>.52?'shock':'joy');
 lens((t-S)/(E-S),[0,-3.7,4,11,2.52],[.52,.5,1.55,9.3,2.39],[1,1.4,1.05,6.61,1.94])},
 rain(t,S,E,c){
 let u=(t-S)/(E-S),a=ss(c[1]-.47,c[2],t),v=t-c[2],k=ss(0,.56,v),r=3.61*sqrt(1-Math.max(0,1-(.13+2.22*a)/2.19)**(1/.88));
 U.uDusk.value=.66;park(true);roof(t,-2.19,1,0,0,.46);
 surface(show(G.pool,0,0,0),96,46,(b,q)=>{let x=q*r*cos(b*6.283),z=q*r*sin(b*6.283);return[x,2.61+2.22*a+.047*sin(9*z+6*t)*cos(x*7-t*5)+.11*k*sin(4*z-t*9),z,x+t*.24,z]});
 inst(G.drops,245,(o,i)=>{o.position.set(rv(i)*9-4.5,4.45+((rv(i+61)-t*1.68+32)%1)*7,rv(i+132)*8-4);o.rotation.z=.16});
 if(k){surface(show(G.spill,0,0,0),32,40,(b,q)=>{let s=(b-.5)*2,d=q*k;return[s*(1.29+d)*sqrt(k),4.84-4.53*d*d+.095*sin(s*17-d*12+t*8),3.42+1.77*d-.16*s*s+.067*sin(23*s+t*6),b,d-t*2]});
 inst(G.foam,180,(o,i)=>{let a=(rv(i)+t*1.56)%1,d=a*k;o.position.set((rv(i+30)-.5)*(2.5+d*2)*sqrt(k),4.87-4.54*d*d+rv(i+153)*.29,3.42+1.84*d+rv(i+66)*.31);o.scale.setScalar(.016+.053*rv(i+94))});steam(t,0,.5,5,37,1.39,.97,k*.088)}
 lens(u,[0,-4,13,12.6,4.5],[.49,1,10.4,13.1,4.55,1.3],[1,4,4.1,13,3.39,3]);shake(t,c[3],.13)},
 air(t,S,E,c){
 let k=ss(c[1]-.3,c[2],t),a=ss(c[2]-.28,c[3],t);show(G.blower,0,2.46,0);G.rotor.rotation.z=-k*(t-c[1])*17;
 inst(G.wind,28,(o,i)=>{let b=i*2.4,q=(rv(i)+t)%1;o.position.set(cos(b)*(1+q*.5),2.46+sin(b)*(1+q*.5),1+4*q);o.rotation.x=PI/2;o.scale.setScalar(a*sin(q*PI))});light(1,3,2,9*k);
 lens((t-S)/(E-S),[0,-4.3,4.2,11.2,2.26],[.48,0,2.1,10.8,2.14],[1,6.4,4.9,10.3,2.03,1.26])},
 rise(t,S,E,c){
 let k=ss(c[1]-.45,c[2]+.26,t),h=-2.16+4.19*k+.15*sin(k*PI*3);
 park();roof(t,h,0,0,0,1-k);arrows(t,ss(S,c[1],t),h);light(0,2,1,18*k);
 man(1,t,-1,floorY,1.6,.91,k<.54?'direct':'cheer','joy');
 lens((t-S)/(E-S),[0,1.4,1.6,9.4,2.04],[1,-1,.91,11.8,3.11])},
 balloon(t,S,E,c){
 let k=ss(c[1]-.32,c[2]+.28,t),v=Math.max(0,t-c[3]+.28);
 park(true);roof(t,1.76+k*2.56+.51*sin(v*11),1,0,1.43*sin(v*8.6)*exp(-v*.43),.46);
 for(let s of side)man(s+2,t,s*1.28,FY,4.03,1.14,'panic','shock',-s*.52);
 lens((t-S)/(E-S),[0,-3.6,8.2,17,2.38],[.55,0,6,18,3.06],[1,4.6,4.3,19.4,2.66])},
 cable(t,S,E,c){
 let k=ss(c[2]-.39,c[3]+.58,t);
 park(true);roof(t,3.93-2.15*k,1,k,.73*(1-k)*sin(t*6),.22*(1-k));
 if(k<.72&&k>0){let r=5.1*k;ringH(t,0,4.81+(3.93-2.15*k)*Math.max(0,1-r*r/13)**.68,0,r,CY,85)}
 lens((t-S)/(E-S),[0,6.3,10,15,4.12],[.61,-3.7,16.9,10.2,4.63],[1,-6,18.5,3.7,4.6])},
 membr(t,S,E,c){
 let u=(t-S)/(E-S),k=ss(c[1]-.08,c[2]+.52,t);
 show(G.weave,0,3.6,0).rotation.z=.22;let m=show(G.film,-2.91*(1-k),3.6-.65*(1-k),.82-.56*k);m.rotation.z=.22;m.scale.x=Math.max(.001,k);
 lens(u,[0,4,6.6,10,3.78],[.51,1.1,4.5,4,3.64],[1,-4.8,4.9,3.2,3.54])},
 door(t,S,E,c){
 let b=c[1],v=t-b,k=ss(-.06,.41,v),a=ss(c[2],c[3]+.1,t),f=Math.max(0,t-c[3]+.23);
 entry(t);show(G.door,-1.34,apron,.2).rotation.y=-k*(1.81+.17*exp(-5*Math.max(0,v-.41))*sin(18*(v-.41)));
 let x=.71+.29*a,z=1.04+2.31*a;
 man(0,t,x,apron,z,1.36,v<0?'crank':a?'panic':'shrug',v<0?'smile':'shock',-.61+.48*k);
 let h=headPos(0,0,.092);show(G.hat,h.x-f*1.68,h.y+f*(6.66-5.41*f),h.z+f*1.47,.99).rotation.set(f*8,-.54+f*5,3*f);
 gust(t,b+.22);dust(t,c[2],.5,1,1.2);
 lens((t-S)/(E-S),[0,4.2,3.3,10,2.57,.7],[.54,1,1.65,11.8,2.52,1.17],[1,1.4,4.1,14,2.77,1.6]);shake(t,b+.4,.131)},
 revolv(t,S,E,c){
 let u=(t-S)/(E-S),a=ss(c[1]-.52,c[1]+.52,t),q=Math.max(0,t-c[2]+.38),v=q*3.72*ss(0,.57,q);
 entry(t);let raise=ss(S-.16,c[1]+.48,t);
 show(G.drum,0,apron,0).scale.y=raise;G.wings.rotation.y=v+.78;
 inst(G.loop,9,(o,i)=>{let theta=v*.69+i*PI*2/9;
 o.position.set(sin(theta)*1.91,1.6*raise+.53,cos(theta)*1.91);
 o.rotation.set(0,theta,-PI/2,'YXZ');o.scale.setScalar(ss(.02,.43,q))});
 for(let i=0;i<68;i++){
 let a=t*3+i*2.4,r=1.23*sqrt(rv(i+45));
 gl(r*sin(a),.55+3.68*rv(i+101)*raise,r*cos(a),.044,a>0?raise*.79:0,CY)
 }
 inst(G.wind,18,(o,i)=>{let w=(t*1.1+rv(i))%1;o.position.set((i%3-1)*.69,1+(i%6)*.54,-3.35+w*1.83);o.rotation.x=PI/2;o.scale.setScalar(a*sin(w*PI))});
 man(1,t,-1.33,apron,2.23,1.19,q>1?'cheer':'point','joy',.64);
 spark(t,c[1]+.48,0,.58,.95,36);spark(t,c[3],0,4.42,1,44,43,{c:CY});
 lens(u,[0,-4.9,4.3,13.6,3.36],[.46,0,2.08,11.6,2.4],[1,3.6,9.6,11.76,2.12]);shake(t,c[1]+.48,.18)},
 press(t,S,E,c){
 let u=(t-S)/(E-S),a=ss(S-.14,c[1],t),v=Math.max(0,t-c[2]+.11),k=ss(0,.34,v);
 entry(t);show(G.door,-1.34,apron,.2);show(G.rack,0,apron,2.13);
 for(let j=0;j<2;j++){
 G['pin'+j].rotation.z=1.96*(1-a)-.17*sin(14*a)*sin(a*PI)-j*k*(.242+.126*exp(-4*v)*sin(21*v))+.008*sin(22*t+j);
 man(j+1,t,(j*2-1)*1.98,apron,3.25,.89,k?'direct':'crank',k?'shock':'smile',j?-.68:.66)}
 light(-1.6,4.31,3.22,6);spark(t,c[2]+.17,1.62,4.88,2.65,15);
 lens(u,[0,5,5.89,16.1,2.4,2],[.43,0,3.79,14.8,3,2],[.74,-1.3,3.53,14.57,2.84,2],[1,.6,4.18,14.5,2.77,2])},
 reveal(t,S,E,c){
 let u=(t-S)/(E-S),b=c[2],v=t-b,j=ss(c[1]-.12,c[1]+.76,t),k=ss(-.22,.51,v),l=ss(-.53,.06,v),
 h=-1.66*j+3.58*k+.29*k*exp(-4*Math.max(0,v-.42))*sin((v-.34)*11);
 U.uDusk.value=.93-.77*k;
 park();roof(t,h,0,k,0,.81*(1-k)*j);
 if(j<1)show(G.post,0,floorY,0).scale.y=1.09*(1-j);
 dust(t,c[1]+.48,.67,0,1.26);arrows(t,l,h);
 light(0,1.9+k*2.3,0,5+18*l+78*sin(k*PI));
 for(let s of side)man(s+2,t,1.51*s,floorY,1.65,.8,k>.6?'cheer':'direct',k>.6?'joy':'shock',-s*.82);
 if(v>-.22&&v<.8)ringH(t,0,1.2+4.8*k,0,2.62-.96*k,GOLD,65,sin(k*PI));
 spark(t,b+.31,0,4.53,.2,55,812,{sp:8,life:.6,sz:.068});
 lens(u,[0,-6.8,5.7,13.98,2.09],[.46,1,2.63,12.84,2.04],[.606,0,1.04,11.75,1.97],[.79,-1.6,2.98,15.2,2.96],[1,4.7,5.9,16.33,2.37]);shake(t,b,.205)},
 fan(t,S,E,c){
 let u=(t-S)/(E-S);park();roof(t,1.86,0,1);show(G.blower,0,2.35,3.01,.78);G.rotor.rotation.z=-t*11;
 for(let j=0;j<4;j++)man(j,t,(j-1.5)*1.14,floorY,-.64,.73,j%2?'cheer':'dance','joy');
 show(G.ball,sin(t*4)*1.7,1.8+abs(cos(t*4)),0,.53);light(-1,3.1,5,7);
 lens(u,[0,4.8,10.72,13.31,1.48,1.45],[.45,1,6.1,13.41,1.95,2.1],[1,-3.6,2.86,11.87,1.83,3])},
 end(t,S,E,c){
 let u=(t-S)/(E-S);park(true);roof(t,1.84+.12*sin(u*6.28),1,1);conf(t,S-.1);spark(t,c[2],0,5.32,2.11,63);
 for(let i=0;i<6;i++)man(i,t,(i-2.5)*1.05,FY,4.73-.147*(i-2.5)**2,1.03,i%2?'cheer':'dance','joy',.13*(2.5-i));
 lens(u,[0,-1.6,5.86,19.29,1.39],[1,1.7,7.32,19.72,1.25])},
 gag(t,S,E,c){
 let u=(t-S)/(E-S),b=c[3],a=ss(S,c[1]+.33,t);
 entry(t);show(G.door,-1.34,apron,.2).rotation.y=-2.57*a;gust(t,c[2]);
 for(let j=0;j<3;j++){
 let v=Math.max(0,t-b-.16*j),z=-1.18+(t-S)*1.28-j*1.19+v*2.15;
 man(j,t,(1-j)*(.51+.128*Math.max(0,z)),apron,z,1.15,v?'run':'walk',t>c[2]?'shock':'joy',(1-j)*.25).rotation.x=.38*ss(0,.18,v)}
 lens(u,[0,4,3.51,10.66,2.1],[.6,1,2.51,12.8,2.21,1.3],[1,1,2.12,17.6,1.77,4.3]);shake(t,b,.12)}
};
const ids=Ls.map(l=>l.id);const starts=Ls.map((l,i)=>i?l.t-.06:0);starts.push(T.end);window.starts=starts;window.N=Math.round(T.end*FPS);
function captions(t){const w=ow,h=oh;let cur='';cur=Ls[0].caps[0][1];for(const l of Ls)for(const[ct,tx]of l.caps)if(t>=ct-.05)cur=tx;if(t>T.end-.12&&0)cur='';const f=w*.0605;g2.font=`900 ${f}px NS`;g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';const y=h*.72;g2.save();g2.shadowColor='rgba(0,0,0,.45)';g2.shadowBlur=w*.008;g2.shadowOffsetY=w*.003;g2.strokeStyle='#000';g2.lineWidth=w*.0145;g2.strokeText(cur,w/2,y);g2.restore();g2.fillStyle='#fff';g2.fillText(cur,w/2,y)}
window.frame=(t,q=.92,cap=true)=>{let i=ids.length-1;while(i>0&&t<starts[i])i--;hideAll();hideChars();wMesh.forEach(m=>m.visible=false);CK.k=0;TIER=1;CK.k=1.2;CK.dy=1.0;W.p.n=0;U.uT.value=t;U.uClipX.value=1e3;U.uDusk.value=0;U.uRing.value=0;BB.DRY.value.set(9,9,9,9);
 const c=Ls[i].caps.map(x=>x[0]);SH[ids[i]](t,starts[i],starts[i+1],c);cam.updateMatrixWorld();
 const Lt=scene.userData.L,sd=scene.userData.sun;const dir=new THREE.Vector3();cam.getWorldDirection(dir);const foc=cam.position.clone().addScaledVector(dir,Math.min(cam.position.length()*.95,26));foc.y=0;const ext=clamp(cam.position.length()*.9,16,46);Lt.target.position.copy(foc);Lt.position.copy(foc).addScaledVector(sd,90);const s=Lt.shadow.camera;s.left=s.bottom=-ext;s.right=s.top=ext;s.near=5;s.far=190;s.updateProjectionMatrix();Lt.target.updateMatrixWorld();
 draw(cam);g2.drawImage(cv,0,0,ow,oh);if(cap)captions(t);return q?out.toDataURL('image/jpeg',q):0};
window.dbg={scene,ren};window.ready=1;
