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
const Y=3.65,pi=Math.PI,sin=Math.sin,cos=Math.cos;
// Compact distant scenery batches into the portrait frustum each frame.
scene.userData.L.shadow.mapSize.setScalar(w<500?768:3072);
const distant=scene.children.filter(o=>o.isInstancedMesh&&o!==G.chips&&o!==G.drops).map(o=>{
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
function lens(u,...keys){
 CK.k=0;
 camera(u,keys.map(([f,x,y,z,a=0,b=3.05,d=0,v=44])=>[f,[Math.abs(x)<1.75?x*2:x,y,z],[a,b,d],v]));
}
function actor(i,x,y,z,r,p,t,s=1,face='smile'){put(i,V(x,y,z),r,p,t,{s,face})}
function team(t,p='point',q='direct',face='smile',x=1.84,z=1.83,s=1.18){
 actor(1,-x,FY,z,.48,p,t,s,face);actor(2,x,FY,z,-.55,q,t,s,face)
}
const slab=(i,...args)=>G['earth'+i].userData.box(...args);
function city(t,roof=true,end=7){
 slab(0,-7,7,FY,1.71,-4,1.52);slab(1,-7,7,1.71,5.58,-4,-2.04);slab(2,end,7,1.71,5.58,-2.04,.58);
 if(roof){slab(3,-7,7,5.58,6.44,-4,.58);show(G.street,0,6.44,0);
 for(let i=0;i<5;i++)show(G['car'+i],(t*1.38+i*2.65)%13.25-6.62,6.604,-.32,.72)}
}
function shield(x,y,a,closed=0,ram=0,cut=true){
 show(G.skin,x,y,0);
 if(closed>0)show(G.lid,x,y,0).rotation.x=pi*closed;
 if(!cut)return;
 show(G.drive,x,y,0);show(G.wheel,x+1.99,y,0).rotation.x=a;
 show(G.jacks,x,y,0);for(const [d,f] of G.rams){d.position.x=-1.68-ram/2;d.scale.x=.21+ram;f.position.x=-1.74-ram}
}
function lining(x,n,whole=false,finish=0){
 for(let j=0;j<n;j++)for(let k=0;k<=(+whole);k++){
 const i=j*2+k,key=(j<finish?'final':'lining')+(i||'');
 show(G[key],x-.6-j*1.2,Y,0).rotation.x=k*pi
 }
}
function glowAt(x,y,z,p,c=0xff8822){show(G.beam,x,y,z);G.beam.intensity=p;G.beam.color.setHex(c)}
function grit(t,x,y,z,r=.12,n=94){
 inst(G.chips,n,(o,i)=>{const u=(t*1.68+rv(i))%1,b=rv(i+90);
 o.position.set(x-u*(.3+rv(i+10)*2.1),y+b*2.66+u*1.45-4*u*u,z+u*rv(i+51)*1.64);
 o.scale.setScalar(r*(.28+rv(i+12))*(1-u*u));o.rotation.set(u*12,i,u*6)})
 smoke(t,x,y+.35,z,24,.37,1.81,[.63,.39,.21],.22)
}
function dust(t,b,x,y,z,n=42){
 const u=t-b;if(u<0||u>1.15)return;
 for(let i=0;i<n;i++){const a=rv(i)*6.28,l=rv(i+44)*3.2*u;
 gl(x+l*cos(a),y+u*(.4+rv(i+9)*2.48),z+l*sin(a),.24+u*.77,.24*(1-ss(.08,.76,u)),[.6,.39,.23])}
}
function runoff(t,x,b,strength=1){
 show(G.channel,0,0);const u=Math.max(t-b,0),p=show(G.pool,0,1.775,1.12),a=p.geometry.attributes.position;
 p.material.normalMap.offset.set(t*.27,t*.14);p.material.normalMap.repeat.set(6,1.3);
 for(let i=0;i<a.count;i++){const X=a.getX(i),z=a.getZ(i),r=Math.hypot(X-x,z);
 a.setY(i,.026*sin(7*X+t*5+z*4)+.02*cos(z*14+X*4-t*6)+strength*.34*sin(10*r-31*u)*Math.exp(-((r-u*3)**2)*2-u*1.6))}
 a.needsUpdate=true;p.geometry.computeVertexNormals();
 inst(G.drops,128,(o,i)=>{let v=u-rv(i+41)*.14;if(v<=0)return false;
 const h=1.785+(3+rv(i+90)*5)*strength*v-11*v*v;if(h<1.77)return false;
 o.position.set(x+(rv(i)-.5)*v*8,h,1.06+(rv(i+21)-.5)*v*3.3);
 o.scale.set(.024,.04+Math.abs(v-.26)*.25,.024).multiplyScalar(.54+rv(i+7));o.rotation.z=(.5-rv(i))*1.45})
}
function impact(t,b,x,y,z,p=.19){
 spark(t,b,x,y,z,48,8,{life:.52,sp:6,up:5});dust(t,b,x,y,z);shake(t,b,p)
}
function subway(x,extent=8,y=2.02){
 show(G.track,extent-8,y,0);show(G.train,x,y,0)
}
const SH={
 hook(t,S,E,c){
 const u=(t-S)/(E-S),h=ss(c[1]-.44,c[2]+.24,t),x=-2.32+9.32*h;
 city(t,true,x);if(h<1)grit(t,x,2.16,.54,.16);
 if(h>.48)subway(-6+ss(c[2],E+.31,t)*12,Math.min(8,x));
 team(t,h<.8?'crank':'cheer',h<.8?'point':'dance',h<.8?'smile':'joy');
 lens(u,[0,-4.8,6.5,15,0,3.63],[1,2.88,4.2,14.4,0,3.43]);spark(t,c[3],0,3,.94,38)
 },
 fall(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3],h=ss(c[1]-.5,c[2],t),x=-.2+h*1.94;
 city(t,true,x);actor(1,x-1.33,1.71,.06,1.05-h*.78,t<c[2]?'crank':'panic',t,1.34,t<c[2]?'smile':'shock');
 if(t<c[2])grit(t,x,1.84,.36);else inst(G.chips,144,(o,i)=>{
 const v=t-b+.46-rv(i+22)*.41,r=.18+rv(i)*.37,f=rv(i+53)*3.8-1.94;
 const stop=1.72+r*.6+rv(i+17)*(1.9-Math.abs(f)*.59);
 o.position.set(.19+f,Math.max(stop,5.56-17*Math.max(0,v)**2),.46+rv(i+46)*.72);o.scale.setScalar(r);o.rotation.set(i,Math.min(.5,Math.max(v,0))*8,i*2)});
 actor(0,-1.45,FY,2.5,.62,t<c[2]?'point':'panic',t,1.13,'shock');
 lens(u,[0,-2.9,4.6,10.8],[1,.7,3,10.53,0,3.47]);impact(t,b,0,1.94,1.35,.31);dust(t,b+.11,.54,1.96,1.22,16)
 },
 road(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[1]-.26,c[2],t),r=1.23*k;
 for(const s of [-1,1]){slab(s+1,s<0?-7:r,s<0?-r:7,FY,3.35,-2,2);show(s<0?G.road:G.other,s*(3+r),3.5,0);
 if(k>.56)show(G['barr'+(s+1)/2],s*(r+.18),3.5+land(t,c[2],3,.35),0).rotation.y=pi/2;
 for(let i=0;i<4;i++){const q=ss(S,c[3]+i*.19,t);show(G['car'+((s+1)*2+i)],s*(2.49+i*1.53+(1-q)*.9),3.5+.053*Math.max(0,sin(t*13+i))*q,-s*.87,.94).rotation.y=s>0?pi:0}}
 slab(1,-1.25,1.25,FY,3.34-k*3,-2,2);if(k>0&&k<1)grit(t,.61,3.34-k*3,1.49);
 actor(3,-1.82,3.5,1.56,.67,k>.56?'panic':'direct',t,.89,k>.56?'shock':'sad');
 lens(u,[0,4.8,11.7,13,0,3.3],[1,10.5,14.3,7.8,0,3.53]);impact(t,c[2],0,3.54,1)
 },
 pit(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[1]-.43,c[2]-.14,t),h=6.43-4.72*k;
 slab(0,-7,-2.62,FY,6.43,-3,.61);slab(1,2.62,7,FY,6.43,-3,.61);slab(2,-2.62,2.62,FY,h,-3,.61);slab(3,-2.62,2.62,h,6.43,-3,-2.15);
 if(k<1)grit(t,1.21,h,.23,.205);
 const b=c[3]+.34,y=Y+11.3*(1-ss(c[2]-.87,b,t))+.13*Math.abs(sin(21*(t-b)))*ss(b-.04,b,t)*Math.exp(-8*Math.max(0,t-b));
 const x=-.16+.21*sin(4*t)*clamp((y-Y)/4);
 shield(x,y,.35,1);show(G.lift,x,y,0);
 team(t,'direct','point');lens(u,[0,-3.8,10,16,0,3.8],[.53,2.8,6.6,16,0,5.15],[1,4.1,4.2,13.8]);impact(t,b,0,1.71,.57)
 },
 shell(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3],k=ss(c[1]-.33,c[2]-.26,t);
 city(t,false);shield(0,Y,.28,1-k);
 actor(1,-.92,2.02,.36,.41,k>.89?'akimbo':'direct',t,1.03,'joy');
 inst(G.chips,109,(o,i)=>{const a=b-.46+rv(i)*.83,v=t-a,r=.13+rv(i+21)*.21,x=rv(i+39)*3.56-1.78;
 o.position.set(x+Math.sign(x)*Math.max(0,v)*1.62,5.54+r*.58+(v<0?Math.min(7,-v*9):Math.max(0,v*(2+rv(i+44)*3)-6*v*v)),rv(i+22)*.59-.48);o.rotation.set(i,t*4,x);o.scale.setScalar(r)});
 lens(u,[0,6,6.2,11.8],[1,-2.32,3.72,12.33]);impact(t,b,0,5.6,.04,.1)
 },
 face(t,S,E,c){
 const u=(t-S)/(E-S),v=Math.max(0,t-c[2]+.32),x=-1.26+.8*ss(c[2],E,t);
 shield(x,Y,.25+v*v*4.35,.99);slab(0,-7,7,FY,1.71,-3,1.51);
 if(t>c[3]-.44){grit(t,x+2.28,2.08,.84,.175);spark(t,c[3],x+2.25,3.81,1.63,40)}
 lens(u,[0,7.7,5.95,8.8,.36,3.17],[.64,10.2,3.45,1,.83,3.55],[1,9.9,2.72,4.1,1.21,3.32]);shake(t,c[3],.12)
 },
 stuck(t,S,E,c){
 const u=(t-S)/(E-S),v=ss(c[1]-.27,c[1]+.33,t),x=-.04+v*.174*sin(t*13);
 city(t,true,2.73);shield(x,Y,t*5);
 for(let i=0;i<2;i++){actor(1+i,-1.35+i*1.69,1.71,1.09,1.23-.89*ss(c[2],c[3],t),t<c[3]?'run':'shrug',t*1.68,1.09,'sad');smoke(t,-1.72+i*1.69,1.74,1.13,14,.26,.4,[.8,.63,.4],.19)}
 lens(u,[0,-4.35,4.39,11.6],[1,2.52,3.46,10.51]);if(t>=c[3])cross(0,4.36,1.78,.88)
 },
 ring(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3],x=-.79;
 show(G.pad,.6,0,0);shield(1.63,Y,.18,1);
 for(let i=0;i<6;i++){const a=b-(5-i)*.214,d=clamp((a-t)/.62),v=pi*(i-1)/3;
 if(t<a-.64)continue;
 show(G['seg'+i],x-3.17*d,Y+sin(v)*d*3.6,-cos(v)*d*3.6).rotation.x=-.59*d;
 spark(t,a,x-.56,Y+sin(v)*1.43,-cos(v)*1.43,16,60+i,{life:.35})}
 lens(u,[0,-7.9,5.23,8.9,-.26,3.17],[1,-9.02,3.3,1.26,-.74,3.59]);shake(t,b,.115)
 },
 push(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[2]-.15,c[3]+.38,t),x=-.22+1.28*k;
 city(t,true,2.06+1.28*k);lining(-2.02,4);shield(x,Y,k*7,0,k*1.28);if(k>0)grit(t,x+2.27,2.07,.49);
 actor(1,-1.28,FY,1.95,.32,k>.71?'cheer':'point',t,1.13,'joy');
 lens(u,[0,-4.24,4.05,11.71,-.89,2.98],[1,2.71,5.32,13.4,.12,2.87]);impact(t,c[2],-1.96,2.41,.03,.09)
 },
 rep(t,S,E,c){
 const u=(t-S)/(E-S),q=u*4,i=Math.floor(q),v=q-i,k=ss(0,.64,v),x=-2.43+1.2*(i+k),b=S+(i+.91)*(E-S)/4;
 city(t,true,x+2.34);lining(-4.23+i*1.2,3+i);shield(x,Y,t*7,0,1.2*(k-ss(.65,.94,v)));grit(t,x+2.34,2.07,.56);
 show(G.lining18,x-2.4,Y+land(t,b,6,.32),0);
 actor(3,x-1.02,FY,1.76,1.27,'run',t,1.04,'joy');
 lens(u,[0,-5.91,6.35,13,-2.69,2.88],[1,5.95,4,13.74,2.19,2.83]);impact(t,b,x-2.38,2.46,.11,.084)
 },
 goal(t,S,E,c){
 const u=(t-S)/(E-S),b=c[1]+.24,v=Math.max(0,t-b),k=ss(S-.12,b,t),x=-2.24+2.24*k-.31*Math.exp(-5*v)*Math.abs(sin(v*13));
 U.uDusk.value=.44;city(t,false);show(G.deck,0,0);lining(-4.04,3);shield(x,Y,8*Math.min(t,b)+1.1*(1-Math.exp(-v*5)),0,x+2.24);
 G.wall.userData.box(2.53,4.52,1.71,6.27,-2.4,.69);G.stop.userData.box(2.53,4.52,5.76,6.09,.7,.73);
 const f=ss(b,b+.49,t);
 for(const s of [-1,1]){
 const i=(s+1)/2;actor(i,s*1.82,1.71,2.51,-s*.32,t<c[2]?'direct':'panic',t,1.06,t<c[2]?'joy':'shock');
 const g=show(G['flag'+i],s*1.82,3.37,2.87);g.rotation.z=(s>0?pi:0)-s*f*(1.28+.21*sin(12*t));g.scale.x=.82-.42*f
 }
 if(t>b-.24&&t<b+.53)grit(t,2.48,2.1,.63,.158);
 runoff(t,2.01,b,1.24);glowAt(1.78,3.34,1.19,3+39*Math.exp(-v*8)*k);
 lens(u,[0,4.38,5.71,15.78,-.32,3.38],[.31,2.85,3.4,14.43,-.27,3.3],[1,-2.68,4.61,14.11,.27,3.26]);impact(t,b,2.32,3.45,1.02,.32)
 },
 back(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3],v=Math.max(0,t-b),r=ss(c[1]-.22,c[2]+.13,t),d=ss(b-.61,b,t),x=.21+1.45*(r-d)+.49*Math.exp(-4*v)*Math.abs(sin(v*12));
 city(t,false);lining(-1.59,4,true);shield(x,Y,-d*4.41,1-.998*ss(S,c[1]+.77,t));
 U.uDusk.value=.59;runoff(t,-1.54,b,1.24);glowAt(-1.31,3.62,1.53,6+38*Math.exp(-8*v)*d,v>0?0xff4e12:0x38c8ff);
 if(t>c[1]&&t<b)show(G.arrow,.04-.43*sin(t*9),4.24,1.84,.91);
 if(t>=b)cross(-1.58,Y,1.91,.69);
 actor(3,-.43,FY,2.99,.16,v?'panic':'tug',t,1.11,v?'shock':'sad');
 lens(u,[0,-5.33,5.9,12.93,-.37,3.32],[.54,4.61,4.17,12.23,-.95,3.22],[1,1.72,2.89,12.42,-.74,3.04]);impact(t,b,-1.62,Y,1.34,.35);dust(t,b+.06,-1.52,2,1.44)
 },
 strip(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[1]-.28,c[2]+.28,t),b=c[3],d=ss(b-.22,E+.12,t),v=Math.max(0,t-b),x=.21;
 U.uDusk.value=.31;city(t,false);lining(-1.59,4);shield(x,Y,0,0,0,false);
 const cx=-7.25*d,cz=2.77;
 show(G.cart,cx,FY,cz);
 const a=ss(c[2]-.24,b,t),h=1.67+.143*Math.abs(sin(v*21))*Math.exp(-v*6);
 show(G.drive,x-.82*k+cx,Y+sin(pi*k)*.64-(Y-h)*a,cz*k,1-.32*k).rotation.x=-k*2;
 show(G.wheel,x+1.99-1.27*k+cx,Y+sin(pi*k)*1.48-(Y-h)*a,cz*k,1-.54*k).rotation.set(t*2,.93*k,0,'YXZ');
 show(G.jacks,x-.36*k+cx,Y-(Y-1.51)*a,cz*k,1-.52*k);
 glowAt(.32,3.57,1.53,7+sin(19*t)*4,0x55ceff);runoff(t,.38,c[2],.78);
 for(const s of [-1,1])actor(s+2,s*1.97+cx,FY,cz+.09,-s*1.15,d?'run':'crank',t,1.08,'joy');
 spark(t,c[1],1.87,Y,.84,58,91,{c:CY});spark(t,c[2],-.85,3,.7,32);
 lens(u,[0,4.88,5.47,15.85,-.65,2.71],[.52,2.16,5.08,15.78,-.19,2.55],[1,-4.3,3.68,14.48,-.13,2.61]);impact(t,b,0,.74,3,.17)
 },
 reveal(t,S,E,c){
 const u=(t-S)/(E-S),b=c[2],a=ss(b-.12,b+.79,t),p=ss(b-.21,b+.46,t),fly=ss(b+.01,E+.18,t);
 U.uDusk.value=.86*(1-a);
 city(t,false);
 const x=.21;lining(-1.59,9,true);
 shield(x,Y,0,p,0,false);
 for(let j=0;j<3;j++){
 const k=ss(b-.07+j*.142,b+.38+j*.142,t);
 for(let i=0;i<2;i++){
 const g=show(G['final'+(2*j+i||'')],-.99+1.2*j,Y,0);
 g.rotation.x=pi*i+(1-k)*.81;g.scale.set(1,k,k);g.visible=k>.01
 }}
 if(a===1){G.skin.visible=G.lid.visible=false}
 for(let j=0;j<3;j++){
 const g=G['final'+(2*j||'')];
 if(g.visible)g.scale.x=1.01;
 }
 if(fly>.4)glowAt(1.12-6*fly,Y+.08,0,10,0x66dfff);
 runoff(t,.28,b,1.18);
 const q=clamp((t-b+.025)*1.48),l=-1.59+3.6*q;
 if(fly<=.4)glowAt(l,Y+.14,.13,2+44*sin(pi*q)+9*a,0xffbc58);
 if(q>0&&q<1)for(let i=0;i<112;i++){const v=i*pi/56;gl(l+rv(i)*.29,Y+1.72*sin(v),1.72*cos(v),.13,.95,GOLD)}
 for(let i=0;i<3;i++)spark(t,b+.142*i,-1.12+1.2*i,3.79,.47,32,80+i,{sp:6,life:.55});
 lens(u,[0,-4.22,4.21,10.21,0,3.37],[.47,3.84,3.01,8.83,.23,3.63],[.68,8.99,4.22,4.11,.14,3.54],[.85,7.19,3.87,.32,-1,3.61],[1,2.86,3.61,0,-3,3.64,0,61]);shake(t,b,.224)
 },
 rail(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[1]-.39,c[2],t),x=-4.85+12*ss(c[2]-.36,E+.19,t);
 city(t);lining(6,10);subway(x,-5+13*k,2.59);
 glowAt(x+1.97,3.39,.63,7);
 spark(t,c[1]+.35,0,2.59,.51,36);
 lens(u,[0,-4.28,5.44,10.93,0,3.12],[1,6.74,3.13,9.44,.74,3.53])
 },
 end(t,S,E,c){
 const u=(t-S)/(E-S);city(t);lining(6,10);subway(-1.44+u*5.91,8,2.59);
 conf(t,S-.1);spark(t,c[2],0,4.41,1.31,63);
 for(let i=0;i<6;i++){const s=i%2?1:-1,j=i>>1;actor(i,s*(.61+1.22*j),FY,3.63-j*.88,-s*.26,(i+j)%2?'dance':'cheer',t,1.18,'joy')}
 lens(u,[0,-2.33,4.66,17.8,0,3.01,0,48],[1,3.35,7.12,19.2,0,3.04,0,47])
 },
 gag(t,S,E,c){
 const u=(t-S)/(E-S),b=c[2],k=ss(b-.12,b+.38,t),a=c[1]-.03;
 show(G.ticket,0,5.21+land(t,a,5,.69),0,1+.06*k).rotation.set(-.08,.19*sin(t*3),-.1+.055*sin(t*5));
 actor(1,-1.31,FY,.86,.44,k?'faint':'point',t,1.7,k?'shock':'smile');
 actor(2,1.21,FY,.87,-.32,k?'shrug':'akimbo',t,1.66,k?'sad':'joy');
 show(G.purse,.64,1.69+.42*k,2.11,.76+.48*k).rotation.set(.32+k*.54,.09,-.3+.17*sin(11*t));
 lens(u,[0,3.31,5.34,14.43],[.54,.62,4.17,12.49],[1,-2.33,5.77,12.8,0,2.88]);impact(t,b,0,3.87,.62,.18)
 }
};
const ids=Ls.map(l=>l.id);const starts=Ls.map((l,i)=>i?l.t-.06:0);starts.push(T.end);window.starts=starts;window.N=Math.round(T.end*FPS);
function captions(t){const w=ow,h=oh;let cur='';cur=Ls[0].caps[0][1];for(const l of Ls)for(const[ct,tx]of l.caps)if(t>=ct-.05)cur=tx;if(t>T.end-.12&&0)cur='';const f=w*.0605;g2.font=`900 ${f}px NS`;g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';const y=h*.72;g2.save();g2.shadowColor='rgba(0,0,0,.45)';g2.shadowBlur=w*.008;g2.shadowOffsetY=w*.003;g2.strokeStyle='#000';g2.lineWidth=w*.0145;g2.strokeText(cur,w/2,y);g2.restore();g2.fillStyle='#fff';g2.fillText(cur,w/2,y)}
window.frame=(t,q=.92,cap=true)=>{let i=ids.length-1;while(i>0&&t<starts[i])i--;hideAll();hideChars();wMesh.forEach(m=>m.visible=false);CK.k=0;TIER=1;CK.k=1.2;CK.dy=1.0;W.p.n=0;U.uT.value=t;U.uClipX.value=1e3;U.uDusk.value=0;U.uRing.value=0;BB.DRY.value.set(9,9,9,9);
 const c=Ls[i].caps.map(x=>x[0]);SH[ids[i]](t,starts[i],starts[i+1],c);cam.updateMatrixWorld();
 const Lt=scene.userData.L,sd=scene.userData.sun;const dir=new THREE.Vector3();cam.getWorldDirection(dir);const foc=cam.position.clone().addScaledVector(dir,Math.min(cam.position.length()*.95,26));foc.y=0;const ext=clamp(cam.position.length()*.9,16,46);Lt.target.position.copy(foc);Lt.position.copy(foc).addScaledVector(sd,90);const s=Lt.shadow.camera;s.left=s.bottom=-ext;s.right=s.top=ext;s.near=5;s.far=190;s.updateProjectionMatrix();Lt.target.updateMatrixWorld();
 draw(cam);g2.drawImage(cv,0,0,ow,oh);if(cap)captions(t);return q?out.toDataURL('image/jpeg',q):0};
window.dbg={scene,ren};window.ready=1;
