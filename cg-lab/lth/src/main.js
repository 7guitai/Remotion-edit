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
const {sin,cos,PI,abs,max,min,exp}=Math,B=2.12,sides=[-1,1],uni=G.sea.material.uniforms;
scene.userData.L.shadow.mapSize.setScalar(w<400?640:w<800?1280:2304);
function view(u,...keys){
 CK.k=0;camera(u,keys.map(([f,x,y,z,h,a=0,d=0,v=45])=>[f,[abs(x)<1.75?x*2:x,y,z],[a,h,d],v]))
}
function actor(i,x,y,z,r,p,t,s=1,f='smile'){return put(i,V(x,y,z),r,p,t,{s,face:f})}
function flare(x,y,z,p,c=0xff8b22){show(G.flash,x,y,z);G.flash.intensity=p;G.flash.color.setHex(c)}
function sea(t,y=1,d=0,n=0,x=0,r=1){
 show(G.sea,0,y);U.uDusk.value=d;uni.night.value=n;uni.front.value=-30;uni.size.value=0;uni.wake.value.set(0,0,0);
 uni.reef.value.set(x,0,r?3.46*r:-12);
 if(r)show(G.isle,x,B,0,r);
 scene.userData.L.intensity=(3.8-d*1.7)*(1-.89*n);scene.environmentIntensity=.65-.32*n;
 show(G.rim,4,4,-5);G.rim.intensity=.51+3*d+1.4*n;G.rim.color.setHex(n>.55?0x73bfff:0xffae56);
}
function wave(t,b,h=4,x=-2.6){
 let v=t-b;uni.front.value=x+7*min(v,.32);uni.size.value=h*ss(-1.38,-.55,v)*(1-ss(-.09,.41,v));
 foam(t,b,x,1,0,h);if(v<.23&&v>-.83)for(let i=0;i<95;i++){let z=(rv(i)-.5)*11,p=(t*3+rv(i+128))%1;gl(uni.front.value-.21*z-.041*z*z+h*.37+.94*p,1+uni.size.value*(.84+.13*sin(3*z+t*5))+.96*sin(PI*p),z,.048+rv(i+4)*.125,.88*(1-p),[1.38,1.81,2.22])}
}
function foam(t,b,x,y,z,h){
 inst(G.spray,288,(o,i)=>{
 let k=i*4,f=t-b-rv(k)*.29,a=rv(k+1)*6.28,p=rv(k+2),v=(.46+.68*p)*Math.sqrt(h*32),dy=f*(v-9*f);
 if(f<0||dy<0)return false;
 let dx=cos(a)*(.26+f*4.4)+f*2.2,dz=sin(a)*(1.77+f*3.3);
 o.position.set(x+dx,y+dy,z+dz);
 let s=(.034+.103*rv(k+3))*(1-.66*p);
 o.scale.set(s,s*(1+abs(v-18*f)*.27),s);o.rotation.z=-Math.atan2(4*cos(a)+2,v-18*f);
 if(i%3===0)gl(x+dx,y+dy,z+dz,.14+f*.23,.36*(1-p*.85),[1,1.42,1.72])
 })
}
function dust(t,b,x,y,z,r=1,n=53){
 for(let i=0;i<n;i++){
 let f=t-b-.084*rv(10+i);if(f<0||f>.84)continue;
 let a=i*2.4,R=r*(.28+f*(1+rv(i)*3.72));
 gl(x+R*cos(a),y+f*(.4+rv(i+40)*1.83),z+R*sin(a),r*(.23+f*1.18),.24*(1-f/.84),[.84,.65,.41])}
}
// Chips ejected from the bedding seam and caught on the next ledge.
function spall(t,b,period,x){
 inst(G.grit,110,(o,i)=>{
 const j=Math.floor(i/11),f=t-b-period*j-.046*rv(i+85);
 if(f<0||f>.65)return false;
 const a=rv(i+17)*4.9-2.45,r=1.01+1.09*(1-j/10)**2.35+f*(.81+2.22*rv(i+38));
 o.position.set(x+sin(a)*r,B+.04+j*.62+f*(1.62+rv(i)*2.38-10.5*f),cos(a)*r);
 o.rotation.set(i+9*f,14*f,i*.8);o.scale.setScalar((.027+.063*rv(i+22))*(1-f/.65))
 })
}
function hit(t,b,x,y,z,a=.17){shake(t,b,a);dust(t,b,x,y,z);spark(t,b,x,y,z,31,182,{life:.41})}
function sail(t,x,y,z,s=1,angle=0){
 const g=show(G.boat,x,y+.103*sin(t*4),z,s);g.rotation.set(.055*sin(3*t),angle,.092*cos(t*4),'YXZ');
 g.updateMatrixWorld(true);uni.wake.value.set(x,z,s);return g
}
function stonework(fn,second=false){
 const labels=Array.from({length:10},()=>[]),centers=[];
 inst(G.blocks,second?160:80,(o,i)=>{
 const j=Math.floor((i%80)/8),k=i%8,a=k*PI/4+(j%2)*PI/8,r=1.01+1.09*(1-j/10)**2.35;
 const q=fn(j,k,a,r,i>=80);if(!q)return false;
 const {x=0,y=B+j*.62+.31,z=0,R=r,s=1,angle=a,roll=0,tilt=0,num=0}=q;
 o.position.set(x,y,z);o.rotation.set(tilt,angle,roll,'ZXY');o.scale.set(R*s,s,R*s);
 if(k===0&&q.core!==false)centers.push([q.cx??x,q.cy??y,q.cz??z,R*s,s*(q.fill??1),q.cy===undefined?roll:0,q.cy===undefined?tilt:0]);
 if(num>0)labels[j].push([o.position.clone(),o.quaternion.clone(),R*s,s,num])
 });
 inst(G.core,centers.length,(o,i)=>{let [x,y,z,r,s,a,b]=centers[i];o.position.set(x,y,z);o.scale.set(r,s,r);o.rotation.set(b,0,a,'ZXY')});
 labels.forEach((list,j)=>{if(list.length)inst(G['mark'+j],32,(o,i)=>{
 const q=list[i>>1];if(!q)return false;
 let [p,a,r,s,n]=q,top=i%2;
 o.position.set(0,top?.316*s:0,top?.69*r:1.006*r).applyQuaternion(a).add(p);
 o.quaternion.copy(a);if(top)o.rotateX(-PI/2);o.scale.setScalar(min(.49*s,.42*r)*n)
 })})
}
function work(t,s,x,y,z,run=0){
 let a=actor(s+2,x,y,z,-s*1.17,run?'run':'crank',t*1.56,.96,run?'shock':'smile');
 let p=handPos(s+2,-s);
 show(G['tool'+s],p.x,p.y,p.z).rotation.z=s*(run?.3:1.01+.84*sin(t*12));
 return a
}
function chips(t,y){
 inst(G.grit,115,(o,i)=>{let f=(rv(i)+t*1.81)%1,s=i%2?1:-1;
 o.position.set(s*(.85+f*rv(i+5)*1.65),y+f*(3*rv(i+70)-4*f),.4+f*rv(i+6));
 o.rotation.set(i,f*8,t*5);o.scale.setScalar((1-f)*(.032+rv(i+9)*.097))})
}
function beacon(t,x,y,z,on=1){
 show(G.top,x,y,z);if(!on)return;
 show(G.bulb,x,y+1.27,z,on);let a=t*3.72;
 show(G.ray,x,y+1.28,z,on).rotation.set(.127,a,0,'YXZ');
 flare(x+sin(a),y+1.27,z+cos(a),24*on);
 for(let j=0;j<12;j++)gl(x,y+1.27,z+.55,.23+.045*j,.046*on,GOLD)
}
const SH={
 hook(t,S,E,c){
 const u=t/E;sea(t);foam(t,S+.1,-2.56,1,0,2.9);
 view(u,[0,4.4,7.6,13.4,3.41],[1,-1.47,4.14,11.68,3.35]);
 for(let j=0;j<3;j++){
 const b=.23+j*.59,h=land(t,b,j?9:1.52,.51);if(t<b-.51)continue;
 show(G['pile'+j],h*.14*(j%2?1:-1),B+.52+1.04*j+h,0).rotation.set(0,j*.19,h*.08);
 hit(t,b,0,B+j*1.04,.78,.12)}
 for(let s of sides)actor(s+2,1.71*s,B,.64,-s*.72,t<c[2]?'direct':'akimbo',t,1.21,'joy');
 if(t>c[3]){ringH(t,0,5.35,0,1.16,GOLD,52);spark(t,c[3],0,5.3,0)}
 },
 wave(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3]-.42;
 sea(t,1,.12);wave(t,b,4.8);
 for(let i=0;i<3;i++){let f=max(0,t-b-.19*(2-i));
 show(G['pile'+i],f*(i===2?-3.3:i===1?3.61:.86),B+.52+1.04*i+f*(10-9*f),f*(i-1)).rotation.set(f*4,i*.19+f*3,f*(i-1.4)*3)}
 for(let s of sides)actor(s+2,s*1.62,B,1.78,-s*.93,t>b-.43?'tug':'panic',t,1,'shock').o.rotation.x=.46*ss(b-.4,b,t);
 view(u,[0,-5.3,4.22,14.5,3.26],[.53,-1.31,3.51,14.9,3.54,-.16],[1,3.7,6.81,14.5,4.29]);shake(t,b,.34)
 },
 wood(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3],v=max(0,t-b),d=ss(c[1],c[2],t),l=exp(-abs(t-c[2]-.32)*10);
 sea(t,1,.27*d,d*.98-l*.7);wave(t,b,5.8);
 show(G.wooden,5*v+4*v*v,B+land(t,c[1],.34,.32)*ss(c[1]-.54,c[1]-.26,t)+v*(5-7*v),-v).rotation.z=.056*sin(t*16)*d-v*1.77;
 if(l>.06){show(G.bolt,-3.6,0,0);flare(-2,7,0,205*l,0x99ccff)}
 inst(G.rain,230,(o,i)=>{o.position.set(rv(i)*14-7,(rv(i+55)*15+150-t*14)%15,rv(i+92)*9-4);o.rotation.z=.41;o.scale.y=d*(.22+rv(i)*.56)});
 view(u,[0,4.51,6,16,4.93],[.63,-1.5,3.31,14.6,4.78],[1,-4.2,4.77,14,3.49,.86]);shake(t,b,.33);dust(t,c[1],0,B,1)
 },
 fire(t,S,E,c){
 const b=c[3],u=(t-S)/(E-S),f=ss(c[2]-.25,b,t),k=ss(b-.17,E,t);
 sea(t,1,.39,.64);show(G.wooden,0,B);
 show(G.oil,.38*f,B+5.13+.36*f,0).rotation.z=1.57*f;
 flare(.35,B+5.75-1.8*k,1.17,8+k*(108+34*sin(t*41)));
 inst(G.fire,82,(o,i)=>{let p=(t*2+rv(i))%1,a=i*2.4,r=k*(.4+rv(i+37)),h=rv(i+73);
 o.position.set(.31+r*sin(a)+.39*p,B+5.23+p*2-k*h*3.85,cos(a)*r+.59);o.scale.set(.18*(1-p),.64*(1-p),.16*(1-p)).multiplyScalar(k*1.8);o.rotation.z=-.44*sin(i+t*12)});
 if(k){for(let i=0;i<68;i++){let f=(t*1.6+rv(i))%1;gl(1.08*sin(i)+f*.38,7.46+f*3.5-k*rv(i+43)*4,1.09*cos(i),(.08+rv(i+67)*.29)*k,1-f,[5,1.49,.085])}smoke(t,.21,8,0,87,1,4,[.16,.14,.15],.66*k);spark(t,b,.2,7.61,1,70,52,{c:HOT})}
 let x=1.48*sin(6*t),r=cos(t*6);actor(1,x,B,2.03,r,'run',t*1.55,1.08,'shock');
 let p=handPos(1,1);show(G.bucket,p.x,p.y,p.z).rotation.z=r*.53;
 view(u,[0,-4.8,6.28,14,4.79],[.56,1.4,6.59,14.05,4.54],[1,3.8,5.73,14.93,4.96]);shake(t,b,.17)
 },
 slide(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3],v=max(0,t-b),f=ss(b-.09,b+.5,t),roll=-.38*ss(b+.16,b+.86,t)-.07*sin(v*14)*exp(-v*2);
 sea(t);wave(t,b,4.21);
 stonework((j,k,a)=>{if(j>7)return;let h=land(t,j?c[2]+.061*j:c[1],j?12:3,j?1.12:.69),d=(j-3.5)*.62;
 if(j<4)return {R:1.54,y:B+(j+.5)*.62+h};
 return {R:1.54,y:B+2.48+d*cos(roll)+h+.29*abs(sin(roll)),x:f*1.24-d*sin(roll),roll}});
 actor(0,-1.38,B,1.91,.45,v?'panic':'direct',t,1.04,v?'shock':'joy');
 view(u,[0,4,6.13,13.32,3.68],[.6,-1.4,4,15,4.1],[1,1.54,5,16.1,4.26,.56]);hit(t,c[2],0,B,1);hit(t,b,.49,4.55,1.5,.27)
 },
 key(t,S,E,c){
 const b=c[2],u=(t-S)/(E-S),f=1-ss(c[1]-.34,b-.34,t),h=clamp((b-t)/.53),v=max(0,t-c[3]);
 sea(t);for(let s of sides){
 show(G['lock'+s],s*(.007+.4*f),4.45,s>0?h*1.18:0,1.44).rotation.set(-.22*f,0,-s*f*.084);
 actor(s+2,s*1.83,B,2.03,-s*.81,v?'crank':'point',t,1.09,v?'sad':'smile')}
 view(u,[0,-1.55,7.4,14.54,4.13],[.41,1.49,5.73,15.25,4.42],[1,.09,4.41,14.23,4.03]);hit(t,b,.36,4.76,.58);
 if(v>0)for(let s of sides)for(let i=0;i<23;i++)gl(s*(2.7-(v*2+i/23)%1*.76),4.71,.78,.093,.88,GOLD)
 },
 tide(t,S,E,c){
 const u=(t-S)/(E-S),p=ss(c[1]-.57,c[2],t)-ss(c[3]-.18,E,t),y=2.94-2.61*p;
 sea(t,y,.17);foam(t,c[3]+.11,-2.94,y,0,2.49);
 show(G.timer,1.18,5.31,1);
 for(let s of sides){const f=s>0?1-u:u;show(G['sand'+s],1.18,5.31+s*(.68-.32*f),1).scale.set(Math.sqrt(f),f,Math.sqrt(f))}
 view(u,[0,4.9,7.68,13.8,3.43],[.55,0,10.71,13.51,2.79],[1,-4,6.89,13.43,3.26])
 },
 rush(t,S,E,c){
 const u=(t-S)/(E-S),f=ss(c[2]-.62,c[3]+.05,t),y=1+1.67*f,b=c[3],v=ss(b+.4,E,t);
 sea(t,y);show(G.pile0,0,B+.52,0);if(t<b-.29)chips(t,B+1);
 const g=sail(t,0,y,3.89+v,.68);
 for(let s of sides){let k=ss(b-.52+.12*s,b+.36+.12*s,t),p=g.localToWorld(V(.11+s*.88,.73,0));
 work(t,s,lerp(s*1.72,p.x,k),lerp(B,p.y,k)+1.14*sin(k*PI),lerp(.36,p.z,k),k>0)}
 view(u,[0,4.8,6.12,11.77,3.11],[.55,-1.45,9.01,13.66,3.25,0,1.65],[1,-4.6,6,14.21,3.69,0,3.22]);shake(t,b,.16)
 },
 land(t,S,E,c){
 let u=(t-S)/(E-S),b=c[3],k=ss(c[2],b,t);show(G.scaffold,0,B).scale.y=1-.98*ss(b-.49,b+.58,t);
 sea(t,1,.14,0,0,0);show(G.yard,0,B);
 stonework((j,i,a,r)=>{
 let f=clamp((b+(j-5)*.119+i*.009-t)/.76),d=(1-cos(f*PI))*.5,l=a+.49*d;
 return {cx:0,cz:0,x:sin(l)*d*.66,z:cos(l)*d*.66-.62*d,y:B+.31+.62*j+sin(f*PI)*.43,angle:l}});
 for(let s of sides)if(t<b)work(t,s,s*1.57,B,2.53);else actor(s+2,s*1.57,B,2.53,-s*.47,"cheer",t,.96,"joy");
 if(k<.77)chips(t,B+1.1);
 view(u,[0,4.1,8.97,14.3,4.46],[.52,-1.49,4.63,14.15,4.2],[1,-3.62,2.99,15.35,3.98]);
 for(let j=0;j<10;j++){let a=b+(j-5)*.119;dust(t,a,0,B+j*.62,1.24,.68,18);shake(t,a,.083,.18)}
 },
 num(t,S,E,c){
 const u=(t-S)/(E-S),v=ss(c[2]+.19,E+.29,t),x=v*9.5,z=5.07+v*1.92;
 sea(t,1,.3,0,0,0);show(G.yard,0,B,-.26).rotation.y=-PI/2;
 const ship=sail(t,x,1,z,1.22,-.12);
 stonework((j,i,a,r)=>{
 const b=c[2]+.078*(9-j)+i*.009,f=ss(b-.55,b,t),d=sin(f*PI),s=1-.54*f;
 const p=ship.localToWorld(V(.74,.71+(9.5-j)*.286,0));
 const q=V(.0,B+.31+.62*j,0).lerp(p,f);
 return {cx:q.x,cz:q.z,R:lerp(r,1.56,f),x:q.x+d*sin(a+f*2)*1.53,y:q.y+d*(1.86+.36*cos(a)),z:q.z+d*cos(a+f*2)*1.45,s,angle:a+d*.82-.12*f,roll:f*ship.rotation.z,tilt:f*ship.rotation.x,num:ss(c[1]-.58+j*.066,c[1]-.34+j*.066,t)}
 });
 for(let j=0;j<10;j++){let b=c[2]+j*.078;dust(t,b,x+.8,1.85+j*.34,z,.52,12)}
 let p=ship.localToWorld(V(-1.72,2.11,.22));actor(1,p.x,p.y,p.z,.48,v?'cheer':'direct',t,.65,'joy').o.rotation.z=ship.rotation.z;
 view(u,[0,-4.6,7.03,15.09,4.15],[.37,1.18,9.48,18.12,4.15,-.46,1.98],[.7,4.5,6.73,21.19,2.92,.02,5.24],[1,6.1,4.56,22.96,2.43,0,6.82]);cam.position.x+=x;
 if(v)foam(t,c[3]-.07,x+2.83,1,z,1.81);
 if(v)for(let i=0;i<118;i++){
 let f=(rv(i)+t*1.29)%1,a=i%2?1:-1;
 gl(x+2.39-f*6.16,1.24+.24*sin(t*7+i)*sin(PI*f),z+a*(1.09+1.59*f+.36*rv(i+6)),(.13+.34*rv(i+31))*sin(PI*f),.72,[1.08,1.56,1.81])}
 shake(t,c[2],.19)
 },
 place(t,S,E,c){
 const u=(t-S)/(E-S),b=c[2]-.67;
 sea(t,.81,.19);foam(t,S+.09,-2.8,.9,0,2.57);
 let lift=clamp((t-b+.18)/2.31),R=1.12+1.12*(1-lift)**2.35;
 let cage=show(G.jig,0,B+.19+5.76*lift,0);cage.scale.set(R,1,R);cage.rotation.y=t*2;cage.position.y+=ss(E-.48,E+.04,t)*6.5;
 if(t<b+.66)sail(t,-3.63-4.5*(t-S),.81,-1.49,.86,-1.27);
 stonework((j,i,a,r)=>{
 let at=b+j*.219+.023*i,v=t-at;if(v<-.89)return;
 let f=clamp(-v/.69),l=a+f*.84,d=f*f*6.41+max(0,-v-.69)*23,up=2.03*(1-(1-f)**2);
 return {cx:0,cz:0,cy:B+j*.62+.31*ss(-.22,0,v),fill:ss(-.22,0,v),core:v>-.22,x:d*sin(l),z:d*cos(l),y:B+.31+j*.62+up+.062*abs(sin(v*24))*exp(-max(0,v)*11),angle:l,tilt:.36*f*cos(l),roll:-.4*f*sin(l),num:1-ss(c[3]+.56,E,t)}
 });
 for(let j=0;j<10;j++){let a=b+j*.219+.09;
 dust(t,a,0,B+j*.62,1.13,.58,18);
 if(abs(t-a)<.21)spark(t,a,0,B+j*.62+.24,1.12,13,91+j,{life:.23,up:2})}
 view(u,[0,-3.82,16.47,6,2.11],[.33,.13,16.54,.71,2.94],[.66,5.6,17.6,7.96,4.76],[1,-1.31,8.31,13.4,4.25]);
 spall(t,b+.09,.219,0);for(let j=0;j<10;j++)shake(t,b+j*.219+.09,.098,.21)
 },
 base(t,S,E,c){
 const u=(t-S)/(E-S),b=c[1],k=ss(c[2]-.41,c[3]+.15,t),g=ss(c[3]-.87,c[3]-.21,t)*(1-ss(E-.53,E,t));
 sea(t,1,.34);wave(t,c[3]+.12,3.7);
 stonework((j,i,a,r)=>{
 let f=ss(b-.45+j*.088,b+.21+j*.088,t);
 return {R:lerp(1.42,r,f)+.19*sin(f*PI),angle:a+.28*sin(f*PI)}});
 if(g>.001)show(G.tree,0,B,0,1.07*g).rotation.z=.037*sin(t*5);
 let y=B+.14+k*5.72,R=1.23+1.04*(1-k)**3;
 for(let j=0;j<2;j++)ringH(t,0,y+j*.135,0,R+.13*j,GOLD,69,1-g);
 view(u,[0,5.91,4.9,12.69,4.35],[.36,.46,2.52,13.53,4.54],[.73,-4.81,5.53,15.12,5.18],[1,1.45,6.21,14.41,4.49]);hit(t,b,0,B,1.91,.21);shake(t,c[3]+.12,.19)
 },
 reveal(t,S,E,c){
 const b=c[2],v=t-b,u=(t-S)/(E-S),k=ss(-.54,.19,v),light=ss(-.27,.39,v);
 sea(t,1.16,.73-.54*light,.39*(1-light),2.37,.87);
 show(G.yard,-3.14,B);foam(t,b,3.93,1,-1.56,6.25);
 stonework((j,i,a,r,left)=>{
 let x=left?-2.37:2.37,f=left?clamp((.048*j+.013*i-v)/.43):0;
 if(f>=1)return;
 let l=a-1.59*f,d=f*f*2.88;
 return {cx:x,cz:0,cy:B+j*.62+.31*ss(.34,0,f),fill:ss(.34,0,f),core:f<.34,x:x+d*sin(l)-d*1.06,y:B+.31+j*.62+3.91*(1-(1-f)**2)+14*f**6,z:d*cos(l),angle:l,roll:f*.36*sin(l),num:.96*ss(-.24,.17,v)*(i===0?1:0)}},true);
 for(let i=0;i<10;i++){let a=b+.048*i;
 dust(t,a,-2.37,B+.62*i,1.09,.64,8)}
 spall(t,b,.048,-2.37);let h=clamp(v/.56)*6.05;
 if(v>0&&v<.61)for(let s of sides)ringH(t,2.37*s,B+h,0,1.22+(1-h/6.05)**3,GOLD,41);
 flare(-.03,B+h,1,66*exp(-abs(v-.25)*4));
 for(let s of sides)actor(s+2,2.37*s-.8,B,2.28,-s*.32,k>.8?'cheer':'point',t,.81,'joy');
 if(v>.53)show(G.equal,0,5.83,1,.96*ss(.53,.72,v)*swing(t,b+.72,.26));
 view(u,[0,6,5.85,12.83,4.45,2.37],[.46,1.54,3.29,11.61,4.72,2.37],[.65,-1.08,6.5,20.69,4.43],[1,1.36,5.03,20.97,3.86]);shake(t,b,.23)
 },
 light(t,S,E,c){
 const u=(t-S)/(E-S),b=c[2],v=t-b,k=ss(c[1],b+.61,t),h=land(t,b,2.01,1.71),x=.12*h*sin(t*3);
 sea(t,1,.58*(1-k),k);stonework(()=>({}));show(G.trim,0,B);
 beacon(t,x,B+6.2+h,0,ss(b,b+.23,t));
 show(G.crane,x,B+6.46+h+7*ss(b+.045,b+.78,t));
 view(u,[0,-5.3,10.31,15.15,7.57],[.42,.27,8.6,12.71,7.23],[1,5.17,3.9,15.66,5.45]);hit(t,b,0,B+6.2,.81)
 },
 end(t,S,E,c){
 const u=(t-S)/(E-S);sea(t,1,.17);stonework(()=>({}));show(G.trim,0,B);beacon(t,0,B+6.2,0);
 wave(t,c[1],4.14,-3.16);conf(t,S-.1);
 for(let i=0;i<6;i++){
 const a=(i-2.5)*.443;
 actor(i,2.56*sin(a),B,2.56*cos(a),-.37*a,i%2?'cheer':'dance',t,.79,'joy')}
 view(u,[0,3.62,4.91,17.8,4.68],[1,-4.21,5.96,18.57,4.53]);shake(t,c[1],.24)
 },
 gag(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3],f=ss(c[2]-.38,b+.14,t),x=5.97*f,h=4.13*sin(f*PI)+(t<b+.14?0:land(t,b+.14,.42,.18));
 sea(t,1,.17);show(G.hill,5.97,B);
 stonework(j=>j<5?{}:{x,y:B+.31+.62*j-3.1*f+h});
 beacon(t,x,B+6.2-3.1*f+h,0);
 for(let i=0;i<4;i++)actor(i,4.51+i*.976,B,1.89,.45-i*.27,t<b?'point':i===1?'faint':'shrug',t,.94,t<b?'smile':'shock');
 view(u,[0,4.28,6.41,17.7,5.01],[.26,-1.29,5.23,17.53,5.37],[.47,5.89,7.44,24.32,5.23,4.14],[.63,7.16,5.37,14.84,4.56,5.82],[1,4.32,3.58,14.08,3.54,5.97]);hit(t,b+.14,5.97,B,1.09,.27)
 }
};
const ids=Ls.map(l=>l.id);const starts=Ls.map((l,i)=>i?l.t-.06:0);starts.push(T.end);window.starts=starts;window.N=Math.round(T.end*FPS);
function captions(t){const w=ow,h=oh;let cur='';cur=Ls[0].caps[0][1];for(const l of Ls)for(const[ct,tx]of l.caps)if(t>=ct-.05)cur=tx;if(t>T.end-.12&&0)cur='';const f=w*.0605;g2.font=`900 ${f}px NS`;g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';const y=h*.72;g2.save();g2.shadowColor='rgba(0,0,0,.45)';g2.shadowBlur=w*.008;g2.shadowOffsetY=w*.003;g2.strokeStyle='#000';g2.lineWidth=w*.0145;g2.strokeText(cur,w/2,y);g2.restore();g2.fillStyle='#fff';g2.fillText(cur,w/2,y)}
window.frame=(t,q=.92,cap=true)=>{let i=ids.length-1;while(i>0&&t<starts[i])i--;hideAll();hideChars();wMesh.forEach(m=>m.visible=false);CK.k=0;TIER=1;CK.k=1.2;CK.dy=1.0;W.p.n=0;U.uT.value=t;U.uClipX.value=1e3;U.uDusk.value=0;U.uRing.value=0;BB.DRY.value.set(9,9,9,9);
 const c=Ls[i].caps.map(x=>x[0]);SH[ids[i]](t,starts[i],starts[i+1],c);cam.updateMatrixWorld();
 const Lt=scene.userData.L,sd=scene.userData.sun;const dir=new THREE.Vector3();cam.getWorldDirection(dir);const foc=cam.position.clone().addScaledVector(dir,Math.min(cam.position.length()*.95,26));foc.y=0;const ext=clamp(cam.position.length()*.9,16,46);Lt.target.position.copy(foc);Lt.position.copy(foc).addScaledVector(sd,90);const s=Lt.shadow.camera;s.left=s.bottom=-ext;s.right=s.top=ext;s.near=5;s.far=190;s.updateProjectionMatrix();Lt.target.updateMatrixWorld();
 draw(cam);g2.drawImage(cv,0,0,ow,oh);if(cap)captions(t);return q?out.toDataURL('image/jpeg',q):0};
window.dbg={scene,ren};window.ready=1;
