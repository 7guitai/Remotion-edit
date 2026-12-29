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
const BP=BB.BP,AM=BB.AMB,WH=[2.2,2.2,2.1],BR=[.35,.16,.06];
// bonbon cut-away. o.k choc layer, o.c crust 0..1, o.l liquid size, o.ly liquid fill, o.lo liquid offset, o.w wobble, o.lv liquid visible
const bon=(x,y,z,s,o={})=>{const g=show(G.bon,x,y,z,s);g.rotation.set(0,o.ry||0,o.rz||0);const L=o.l??.72,c=o.c??1;G.bK.visible=(o.k??1)>0;G.bK.scale.setScalar(1);
 G.bC.visible=c>.01;G.bC.scale.setScalar(lerp(L,.86,clamp(c)));G.bL.visible=(o.lv??1)>0&&(o.ly??1)>.01;const w=o.w||0,ly=o.ly??1;G.bL.scale.set(L*(1+.05*w),L*ly*(1-.05*w),L);G.bL.position.set(0,o.lo??-.7*L*(1-ly),0);return g};
const OUT=(()=>{const L=[...BP,...BP.slice(0,-1).reverse().map(p=>[-p[0],p[1]])],R=[],N=L.length-1;for(let i=0;i<200;i++){const f=i/200*N,k=Math.floor(f),q=f-k,a=L[k],b=L[k+1];const tx=b[0]-a[0],ty=b[1]-a[1],l=Math.hypot(tx,ty)||1;R.push([lerp(a[0],b[0],q),lerp(a[1],b[1],q),ty/l,-tx/l])}return R})();
// white crystals sprouting outward from the liquid outline, g 0..1
const crys=(x,y,z,s,L,g,sd=0,n=200)=>inst(G.crys,n,(o,i)=>{const p=OUT[(i*7+sd)%200],d=rv(i+sd+50),k=clamp(g*1.7-d*.7);if(k<=0)return false;const R=s*L;o.position.set(x+p[0]*R,y+p[1]*R,z+.07+rv(i+sd+90)*.1);o.rotation.z=Math.atan2(-p[2],p[3])+(rv(i+sd+20)-.5)*.9;const h=s*(.86-L)*.5*(.6+.7*rv(i+sd+30))*k;o.scale.set(h*1.1,h,h*1.1)});
const snow=(t,n=260,sd=0)=>{for(let i=0;i<n;i++){const p=(t*(.18+.1*rv(i+sd))+rv(i+sd+3))%1;gl((rv(i+sd+5)*2-1)*3.4+.3*Math.sin(t*2+i),FY+9-p*9,(rv(i+sd+7)-.3)*4,.07+.05*rv(i+sd+9),.9,WH)}};
const drips=(t,x,y,z,n,sp,sd=0,c=AM)=>{for(let i=0;i<n;i++){const p=(t*(1.1+.6*rv(i+sd))+rv(i+sd+2))%1;const yy=y-p*p*(y-FY);gl(x+(rv(i+sd+4)-.5)*sp+.3*p*(rv(i+sd+6)-.5),yy,z+(rv(i+sd+8)-.5)*.4,.09+.05*rv(i+sd),.9,c)}};
const puddle=(x,z,r)=>inst(G.fil,1,o=>{if(r<.02)return false;o.position.set(x,FY+.03,z);o.rotation.x=Math.PI;o.scale.set(r,.08,r*.7)});
const cut=(x0,x1,y0,y1)=>{G.slab.userData.box(x0,x1,y0,y1,-3.2,-.02);G.fr0.userData.box(x0-.35,x0,y0-.35,y1+.25,-3.3,.25);G.fr1.userData.box(x1,x1+.35,y0-.35,y1+.25,-3.3,.25);G.fr2.userData.box(x0,x1,y0-.35,y0,-3.3,.25)};
const SH={
 hook(t,S,E,c){const a=c[1]-.05,b=c[1]+.55,k=ss(a,b,t),y=FY+4.2;const s=2.7*(t>c[3]?swing(t,c[3],.14):1)*(t>c[2]?swing(t,c[2],.06):1);const h=land(t,S+.4,7);
  bon(0,y+h,0,s,{c:ss(c[2]-.2,c[2]+.4,t),lv:k>.97?1:0,w:Math.sin(t*7),ry:.2*Math.sin(t*1.6)});spark(t,S+.4,0,FY+1.8,1.5,60,900);
  if(k<.97&&t>a-.3){const yy=lerp(FY+9,y-.3,(k*k));show(G.ball,.2*Math.sin(t*4),yy,.3,1.25).scale.y=1.25*(1+.1*Math.sin(t*11))}
  if(t>b-.1)for(let i=0;i<40;i++){const q=i/40*6.283+t;gl(Math.cos(q)*2.1,y+Math.sin(q)*1.6,.6,.08,.8*ss(b-.1,b+.2,t),AM)}
  spark(t,b-.05,0,y,1,70,901,{c:AM});spark(t,c[3],0,y,1.2,140,902,{sp:7,c:GOLD});shake(t,c[3],.12,.4);if(t>c[3])ringL(t,0,y,1,3.0,GOLD,70,.9);
  camera((t-S)/(E-S),[[0,[-2.8,5.4,14.6],[0,4.2,0],46],[.5,[0,5.0,13.4],[0,4.2,0],46],[1,[2.6,5.8,14.4],[0,4.3,0],46]]);shake(t,S+.4,.15,.35);const j=t>c[3];two(t,j?'cheer':t>c[1]?'point':'carry',j?'dance':'akimbo',{a:{face:'joy'},b:{face:j?'joy':'smile'}})},
 wrap(t,S,E,c){const yb=FY+2.5,a=lerp(.12,1.15,eOut(ss(c[1]-.1,c[2]+.35,t)));show(G.plA,0,yb,0).rotation.z=Math.PI-a;show(G.plB,0,yb,0).rotation.z=a;
  const lk=ss(c[2]+.3,E,t),g=ss(c[3]-.15,c[3]+.3,t);const r=1.15*(1-.75*lk);const h=land(t,S+.45,6);show(G.ball,0,yb+.25+r*.85+h,.1,r).scale.x=r*(1+.12*Math.sin(t*9)+.3*g);spark(t,S+.45,0,yb+1,.6,40,910,{c:AM});
  if(t>c[2]+.3){jet([V(0,yb,.5),V(.12,yb-.9,.8),V(.3,FY+.1,1.1)],.08+.16*g);drips(t,0,yb-.1,.8,40+60*g,.6+1.4*g,911);for(const s of[-1,1])drips(t,s*1.9*Math.cos(a),yb+1.9*Math.sin(a),1.2,20*g,.2,912+s)}
  puddle(.3,1.1,2.2*lk);spark(t,c[3],0,FY+.3,1.1,70,913,{c:AM,up:3});shake(t,c[3],.1,.35);
  camera((t-S)/(E-S),[[0,[2.6,6.2,14],[0,3.6,0],46],[.5,[.8,5.0,13],[0,3.5,0],45],[1,[-2.4,4.6,13.6],[0,3.4,0],46]]);const j=t>c[3];two(t,j?'panic':'carry',j?'panic':'point',{a:{face:j?'shock':'smile'},b:{face:j?'shock':'joy'}})},
 freeze(t,S,E,c){U.uDusk.value=.3;const f=ss(c[1]-.2,c[3],t);show(G.thm,-1.7,FY+.4,.2,.95);G.thC.scale.y=Math.max(.15,lerp(4.4,.5,f)+.08*Math.sin(t*5));if(t>c[1])for(let i=0;i<30;i++){const q=(t*1.5+rv(i))%1;gl(-1.7+(rv(i+1)-.5)*1.4,FY+5.5-q*4,.6,.06,.8*Math.sin(q*3.14),CY)}
  const w=Math.sin(t*9)*(t>c[3]?1.4:.6);const b=show(G.ball,1.3,FY+3.3,.3,1.3);b.scale.set(1.3*(1+.08*w),1.3*(1-.1*w),1.3);for(const k of[c[2],c[3],c[3]+.5])burst(t,k,1.3,FY+4.5,.5,24,920+Math.round(k*10),{c:AM,sp:2,up:4,life:.6});
  ringL(t,1.3,FY+3.3,.9,1.6,CY,40,.5*ss(c[2]-.2,c[2],t)*(1-ss(c[3],c[3]+.3,t)));snow(t);spark(t,c[3],1.3,FY+3.3,1.4,60,925,{c:CY});
  camera((t-S)/(E-S),[[0,[-2.4,5.6,14],[0,4.0,0],46],[1,[1.8,4.8,13],[0,3.8,0],45]]);const j=.06*Math.sin(t*70);at(0,-3.9+j,2.6,.55,t>c[1]?'shrug':'akimbo',t,{face:'sad'});at(2,3.9-j,2.4,-.5,'panic',t,{face:t>c[3]?'shock':'sad'})},
 inject(t,S,E,c){const y=FY+3.5,s=2.6,top=y+.75*s*.86;const dn=ss(S+.1,c[1],t),up=ss(c[2]-.15,c[2]+.25,t),fl=ss(c[1]+.05,c[2]-.2,t),lk=ss(c[3]-.1,E,t);
  bon(0,y,0,s,{c:0,l:.82,ly:Math.max(.02,fl*(1-.45*lk)),w:Math.sin(t*8)*fl});const sy=show(G.syr,.0,lerp(top+4,top-.6,eOut(dn))+3.5*(up*up),.3,.95);G.plg.position.y=lerp(3.6,1.9,fl)-.0;G.syL.scale.y=lerp(1.7,.05,fl);sy.rotation.z=.05*Math.sin(t*3);
  if(t>c[1]+.05&&t<c[2])bub(t,0,y-1.3,y+.6,.4,20,.8,930);spark(t,c[1],0,top,.4,40,931);
  if(t>c[2]+.2){const g=ss(c[2]+.2,c[3]+.1,t),f=1.6+.4*Math.sin(t*20);jet([V(.05,top-.05,.35),V(.6*f,top+1.4*g,.5),V(1.7*f*g,top-.6,.7)],.06+.1*g);drips(t,1.9*g,top-.4,.8,50*g,.8,932);puddle(2.1,1,1.5*lk)}
  spark(t,c[3],0,top,.5,90,933,{c:AM,sp:6});shake(t,c[3],.12,.4);
  camera((t-S)/(E-S),[[0,[1.8,6.6,14],[0,4.6,0],46],[.6,[-1.2,5.4,13.2],[0,4.3,0],45],[1,[-2.6,5.0,14],[0,4.2,0],46]]);const j=t>c[3];two(t,j?'panic':'direct',j?'faint':'point',{a:{face:j?'shock':'smile'},b:{face:j?'shock':'joy'}})},
 idea(t,S,E,c){const y=FY+4.4+.3*Math.sin(t*2.2),r=1.55*swing(t,c[2],.1);const b=show(G.ball,0,y,.3,r);b.scale.y=r*(1+.05*Math.sin(t*5));
  for(let i=0;i<90;i++){const q=rv(i)*6.283+t*(.6+rv(i+1)),R=r+.4+rv(i+2)*1.2;gl(Math.cos(q)*R,y+Math.sin(q)*R*.9,.3+Math.sin(q)*.8,.06+.05*Math.abs(Math.sin(t*6+i)),.9,GOLD)}
  if(t>c[1]-.1)ringL(t,0,y,.4,r+.3,AM,60,.8*ss(c[1]-.1,c[1]+.2,t));spark(t,c[2],0,y,1,90,940,{c:GOLD,sp:6});
  inst(G.crys,140,(o,i)=>{const a=i/140*6.283,k=clamp((t-c[3]+.05)*2.4-rv(i+5)*.7);if(k<=0)return false;const R=r*.97;o.position.set(Math.cos(a)*R,y+Math.sin(a)*R,.4+rv(i+6)*.5);o.rotation.z=a-Math.PI/2+(rv(i+7)-.5)*.6;const h=.22*k*(.7+.6*rv(i+8));o.scale.setScalar(h)});spark(t,c[3]+.3,0,y,1.2,110,941,{c:WH,sp:7});
  camera((t-S)/(E-S),[[0,[0,4.6,13],[0,4.3,0],45],[.5,[2.4,5.8,13.6],[0,4.4,0],46],[1,[-1.4,6.4,14.4],[0,4.5,0],46]]);const j=t>c[2];two(t,j?'cheer':'point',j?'dance':'shrug',{a:{face:'joy'},b:{face:j?'joy':'shock'}})},
 powder(t,S,E,c){const TY=FY+.9+1.6*.9,k=ss(S,c[1]+.35,t);show(G.box,0,FY+.9,0,.9);G.pwd.scale.y=Math.max(.02,k);G.pwd.position.y=.3+.65*k;
  if(t<c[1]+.4)for(let i=0;i<200;i++){const p=(t*(.9+.4*rv(i))+rv(i+1))%1;gl((rv(i+2)-.5)*1.4+.6*Math.sin(t*3),lerp(FY+8,FY+.9+(.3+1.3*k)*.9,p),(rv(i+3)-.5)*1.2,.08,.9,WH)}
  const T=[c[2]-.05,c[3]+.05],Z=[-.6,.7];const d=Math.min(Math.abs(t-T[0]),Math.abs(t-T[1]))/.38;const row=t<(T[0]+T[1])/2?0:1;show(G.mold,.1*Math.sin(t*3),TY+.05+2.6*clamp(d)**2*(t>c[1]?1:2),Z[row],.9);
  inst(G.dent,6,(o,i)=>{const r=Math.floor(i/3);if(t<T[r])return false;o.position.set((i%3-1)*1.44,TY+.01,Z[r]);o.scale.set(.5,.36,.5)});
  for(let r=0;r<2;r++){spark(t,T[r],0,TY+.1,Z[r],60,950+r,{c:WH,sp:5,up:3});shake(t,T[r],.1,.3)}
  camera((t-S)/(E-S),[[0,[-1.6,10.6,9.6],[0,FY+2.2,0],46],[.5,[0,10.2,9],[0,FY+2.2,0],46],[1,[1.6,9.4,9.8],[0,FY+2.3,0],46]]);const j=t>T[1];two(t,t<c[1]?'carry':'crank',j?'cheer':'direct',{a:{face:'smile'},b:{face:j?'joy':'smile'}})},
 syrup(t,S,E,c){const px=-1.1,py=FY+1.25,s=.85,sy=py+1.7*s;show(G.pot,px,py,0,s);for(let i=0;i<60;i++){const q=(t*2+rv(i))%1;gl(px+(rv(i+1)-.5)*2.6,FY+.2+q*.9,(rv(i+2)-.5)*1.4,.13*(1-q)+.04,.9,HOT)}
  for(let i=0;i<34;i++){const q=(t*(1.4+rv(i))+rv(i+5))%1,a=rv(i+6)*6.283,r=Math.sqrt(rv(i+7))*1.5;gl(px+Math.cos(a)*r,sy+.05+q*.25,Math.sin(a)*r*.8,.1+.12*Math.sin(q*3.14),.85,[2.4,1.9,1])}steam(t,px,sy,0,40,1.2,3,.14,960);
  if(t<c[1]+.5&&t>c[1]-.4)for(let i=0;i<90;i++){const q=(t*1.6+rv(i+20))%1;gl(px+(rv(i+21)-.5)*.6,lerp(FY+7.5,sy,q),(rv(i+22)-.5)*.6,.07,.95,WH)}spark(t,c[1]+.3,px,sy,.2,40,961,{c:WH,up:3});
  const th=lerp(.35,2.05,eOut(ss(c[2]-.5,c[2],t)))+.06*Math.sin(t*6),bs=.55,bx=2.0,by=FY+4.4;const b=show(G.bot,bx,by,0,bs);b.rotation.z=th;const nx=bx-4*bs*Math.sin(th),ny=by+4*bs*Math.cos(th);
  if(t>c[2]-.05){jet([V(nx,ny,0),V(nx-.35,ny-.4,0),V(px+.6,sy,0)],.12);for(let i=0;i<14;i++)gl(lerp(nx,px+.6,i/13),lerp(ny,sy,i/13),.15,.12,.7,AM)}
  if(t>c[3]-.1)for(let k=0;k<3;k++)ringH(t*(2+k),px,sy+.08,0,.5+k*.45,k%2?AM:GOLD,40,.9*ss(c[3]-.1,c[3]+.2,t));spark(t,c[3],px,sy+.2,0,70,962,{c:GOLD});
  camera((t-S)/(E-S),[[0,[3.4,6.6,13.6],[0,3.7,0],46],[.55,[1.2,5.8,13],[0,3.6,0],45],[1,[-1.8,6.2,13.8],[0,3.7,0],46]]);const j=t>c[3];two(t,j?'crank':'carry',j?'cheer':'point',{a:{face:'smile'},b:{face:'joy'}})},
 pour(t,S,E,c){const TY=FY+.9+1.6*.9,Z=[-.6,.7];show(G.box,0,FY+.9,0,.9);const P=i=>[(i%3-1)*1.44,Z[Math.floor(i/3)]];const a0=c[2]-.35,d=(E-.15-a0)/6;
  inst(G.dent,6,(o,i)=>{const p=P(i);o.position.set(p[0],TY+.01,p[1]);o.scale.set(.5,.36,.5)});const F=i=>ss(a0+i*d+.05,a0+(i+1)*d,t);
  inst(G.fil,6,(o,i)=>{const k=F(i);if(k<.02)return false;const p=P(i);o.position.set(p[0],TY+.02,p[1]);o.scale.set(.47*Math.sqrt(k),.33*k,.47*Math.sqrt(k))});
  const j=clamp(Math.floor((t-a0)/d),0,5),p=P(j),q=clamp((t-a0)/d-j);const tgt=t<a0?P(0):p;const th=lerp(.4,1.95,ss(c[1]-.3,a0,t))+.05*Math.sin(t*5),bs=.5,hx=tgt[0]+.1,hy=TY+1.3;const bx=hx+4*bs*Math.sin(th),by=hy-4*bs*Math.cos(th);
  const b=show(G.bot,bx,by,tgt[1],bs);b.rotation.z=th;if(t>a0&&q<.92){jet([V(hx,hy,tgt[1]),V(tgt[0],TY+.6,tgt[1]),V(tgt[0],TY,tgt[1])],t<c[3]?.05:.09)}
  for(let i=0;i<6;i++)if(t>a0+(i+1)*d-.05)ringH(t,P(i)[0],TY+.05,P(i)[1],.5,GOLD,18,.6);spark(t,c[3],tgt[0],TY+.1,tgt[1],40,970,{c:AM});
  camera((t-S)/(E-S),[[0,[1.8,10.4,9.4],[0,FY+2.3,0],46],[1,[-1.6,9.6,9.8],[0,FY+2.2,.2],46]]);two(t,'direct','carry',{a:{face:'smile'},b:{face:t>c[3]?'joy':'smile'}})},
 cover(t,S,E,c){const TY=FY+.9+1.6*.9,Z=[-.6,.7];show(G.box,0,FY+.9,0,.9);const h=.5*ss(c[2]-.1,c[3]+.4,t);
  inst(G.dent,6,(o,i)=>{o.position.set((i%3-1)*1.44,TY+.01,Z[Math.floor(i/3)]);o.scale.set(.5,.36,.5)});inst(G.fil,6,(o,i)=>{if(h>.08)return false;o.position.set((i%3-1)*1.44,TY+.02,Z[Math.floor(i/3)]);o.scale.set(.47,.33,.47)});
  G.lid.userData.box(-2.43,2.43,TY,TY+Math.max(.006,h)+.04*Math.sin(t*8)*(h>0&&h<.5),-1.44,1.44);const sx=.25*Math.sin(t*22)*(t>c[1]-.2),yS=TY+2.7+.2*Math.sin(t*3);show(G.siv,sx,yS,0,1).rotation.z=.06*Math.sin(t*11);
  if(t>c[1]-.2)for(let i=0;i<300;i++){const q=(t*(1.2+.5*rv(i))+rv(i+1))%1,a=rv(i+2)*6.283,r=Math.sqrt(rv(i+3))*1.9;gl(sx+Math.cos(a)*r,lerp(yS,TY+h,q),Math.sin(a)*r*.75,.06,.9,WH)}
  spark(t,c[3],0,TY+.5,0,90,980,{c:WH,sp:6,up:3});shake(t,c[3],.1,.35);
  camera((t-S)/(E-S),[[0,[-2.2,9.0,10.6],[0,FY+2.6,0],46],[1,[1.4,9.8,9.6],[0,FY+2.4,0],46]]);const j=t>c[3];two(t,'crank',j?'cheer':'direct',{a:{face:'smile'},b:{face:j?'joy':'smile'}})},
 crystal(t,S,E,c){const y=FY+4.1,s=3.0,L=.72,g=ss(c[2]-.15,E-.1,t);cut(-3.6,3.6,FY+.3,FY+8.2);bon(0,y,0,s*swing(t,c[3],.03),{k:0,c:g,l:L,w:.3*Math.sin(t*4)});crys(0,y,0,s,L,g,0,220);
  if(t>c[1]-.1)for(let i=0;i<70;i++){const p=OUT[(i*3)%200],q=(t*.7+rv(i+40))%1,R=s*L*lerp(.15,.95,q);gl(p[0]*R,y+p[1]*R,.25,.07,.9*Math.sin(q*3.1)*ss(c[1]-.1,c[1]+.3,t),[3,3,2.6])}
  if(t>c[2]-.1&&t<c[3]+.3)for(let i=0;i<200;i+=4){const p=OUT[i];gl(p[0]*s*.9,y+p[1]*s*.9,.3,.1,.8*Math.abs(Math.sin(t*6-i*.1)),GOLD)}
  for(let i=0;i<6;i++)spark(t,c[2]+i*.35,(rv(i+70)-.5)*4,y+(rv(i+71)-.5)*3,.4,20,990+i,{c:[3,3,3],life:.4});
  camera((t-S)/(E-S),[[0,[-1.8,5.4,15],[0,4.3,0],46],[.6,[0,4.8,13.2],[0,4.2,0],45],[1,[1.6,4.6,12.4],[0,4.1,0],45]]);const j=t>c[3];two(t,j?'cheer':'point',j?'dance':'akimbo',{a:{face:'joy'},b:{face:j?'joy':'smile'}})},
 thin(t,S,E,c){const y=FY+4.0,s=3.0,L=.72,top=y+.66*s;cut(-3.6,3.6,FY+.3,FY+8.2);const k=t>c[3]-.05,lk=ss(c[3],E,t);bon(0,y,0,s*(k?swing(t,c[3]-.05,.05):1),{k:0,c:1,l:L,lo:.08-.25*lk,ly:1-.3*lk,w:Math.sin(t*6)*(.3+lk)});
  if(t>c[1]-.1&&t<c[3])ringL(t,0,top-.1,.5,.7,HOT,40,ss(c[1]-.1,c[1]+.2,t));if(t>c[2]-.1&&t<c[3])for(let i=0;i<20;i++)gl(-.9+i*.09,top+.1+.05*Math.sin(t*12+i),.5,.08,.9,HOT);
  const cr=ss(c[3]-.08,c[3]+.12,t);for(let i=0;i<8;i++){const x0=(i/8-.5)*2.4,x1=((i+1)/8-.5)*2.4;const z=(i%2?.12:-.12),z2=(i%2?-.12:.12);if(cr*8<=i){G['ck'+i].visible=false;continue}rod(G['ck'+i],V(x0,top+z,.45),V(x1,top+z2,.45),.035)}
  if(k){burst(t,c[3]-.05,0,top,.5,70,1000,{c:AM,sp:4,up:6,life:1});drips(t,1.9,top-.4,.8,60*lk+20,1.2,1001);drips(t,-1.9,top-.4,.8,40*lk+10,1.2,1002);puddle(0,1.2,2.4*lk)}spark(t,c[3]-.05,0,top,.6,80,1003,{c:HOT,sp:6});shake(t,c[3]-.05,.18,.45);
  camera((t-S)/(E-S),[[0,[1.6,6.4,13.4],[0,4.5,0],45],[.6,[0,6.0,12.6],[0,4.6,0],45],[1,[-2.2,5.2,14.2],[0,4.3,0],46]]);two(t,k?'panic':'point',k?'faint':'direct',{a:{face:k?'shock':'smile'},b:{face:k?'shock':'smile'}})},
 flip(t,S,E,c){const y=FY+4.0,s=2.8,L=.72,ly=.82,q=eOut(ss(c[2]-.1,c[3]+.45,t));cut(-3.6,3.6,FY+.3,FY+8.2);const lo=lerp(-.7*L*(1-ly),.75*L*(1-ly),ss(.35,.8,q));
  bon(0,y+.6*Math.sin(q*Math.PI),.2,s,{k:0,c:1,l:L,ly,lo,rz:Math.PI*q,w:Math.sin(t*7)*(q>0&&q<1?1:.3)});if(q>.1&&q<.95)bub(t,0,y-1.2,y+1.2,.6,24,1,1010);
  const ck=show(G.clk,1.8,FY+6.7,.6,.42*(t>c[1]-.1?swing(t,c[1]-.1,.2):0.001));G.hM.rotation.z=-t*9;G.hH.rotation.z=-t*.75;spark(t,c[1]-.1,1.8,FY+6.7,1,40,1011,{c:GOLD});ck.rotation.z=.08*Math.sin(t*4);
  for(let i=0;i<30;i++){const a=q*Math.PI+i/30*1.4;if(q>0&&q<1)gl(Math.cos(a+1)*3.3,y+Math.sin(a+1)*3.3,.6,.1,.9,GOLD)}spark(t,c[3]+.45,0,y,1,80,1012,{c:WH,sp:6});shake(t,c[3]+.45,.1,.35);
  camera((t-S)/(E-S),[[0,[-2.6,5.6,14.2],[0,4.3,0],46],[.5,[0,5.0,13.4],[0,4.2,0],45],[1,[2.4,5.8,14],[0,4.3,0],46]]);const j=t>c[3]+.4;two(t,t>c[2]-.1?'pull':'point',j?'cheer':'crank',{a:{face:'smile'},b:{face:j?'joy':'smile'}})},
 day(t,S,E,c){U.uDusk.value=.45-.45*Math.cos((t-S)*3.4);const r=.85*swing(t,S+.1,.1);show(G.clk,0,FY+5.9+.1*Math.sin(t*2),.3,r).rotation.z=.05*Math.sin(t*3);G.hM.rotation.z=-(t-S)*26;G.hH.rotation.z=-(t-S)*2.2;
  for(let i=0;i<50;i++){const a=-(t-S)*26+i*.02;gl(Math.sin(-a)*1.5*r,FY+5.9+Math.cos(a)*1.5*r,.9,.05,.5*(1-i/50),GOLD)}
  const y=FY+2.65,s=1.6,g=lerp(.6,1,ss(c[1]-.2,c[3]+.3,t));cut(-2.4,2.4,FY+1.2,FY+4.2);bon(0,y,.2,s*(t>c[3]?swing(t,c[3],.1):1),{k:0,c:g,l:.72,w:.4*Math.sin(t*5)});crys(0,y,.2,s,.72,g,40,160);
  if(t>c[1]-.1)ringL(t,0,y,.6,1.6,CY,50,.8*ss(c[1]-.1,c[1]+.2,t)*(1-ss(c[3],c[3]+.2,t)));spark(t,c[2],0,y,.8,40,1020,{c:AM});spark(t,c[3],0,y,.8,100,1021,{c:GOLD,sp:6});shake(t,c[3],.1,.35);if(t>c[3])ringL(t,0,y,.7,1.9,GOLD,60,.9);
  camera((t-S)/(E-S),[[0,[-2.2,5.8,14.6],[0,4.4,0],46],[.5,[.4,5.2,13.6],[0,4.3,0],46],[1,[2.4,5.6,14.4],[0,4.3,0],46]]);const j=t>c[3];two(t,j?'cheer':'shrug',j?'dance':'akimbo',{a:{face:j?'joy':'sad'},b:{face:j?'joy':'smile'}})},
 reveal(t,S,E,c){const x=t>c[2]-.05,y=FY+4.0;cut(-3.6,3.6,FY+.3,FY+8.2);
  if(!x){const sy=show(G.syr,.4*Math.sin(t*1.3),FY+2.2+.25*Math.sin(t*2),.5,.85);sy.rotation.z=.5+.1*Math.sin(t*1.7);G.plg.position.y=2.6;G.syL.scale.y=.8;if(t>c[1])cross(0,FY+4.2,1.4,1.9*ss(c[1],c[1]+.25,t));spark(t,c[1]+.05,0,FY+4.2,1.4,40,1030,{c:HOT})}
  else{const k=eOut(clamp((t-c[2]+.05)/.6)),s=3.0;bon(0,y,0,s*swing(t,c[2]-.05,.08),{k:0,c:k,l:.72,w:Math.sin(t*6)});crys(0,y,0,s,.72,k,80,220);ringL(t,0,y,.6,s*.95,GOLD,70,.9*(1-k*.5));for(let i=0;i<60;i++){const p=OUT[(i*3)%200],q=(t*2+rv(i+3))%1,R=s*lerp(.2,.72,q);gl(p[0]*R,y+p[1]*R,.3,.08,.9*(1-q),[3,3,2.6])}}
  spark(t,c[2]-.05,0,y,1.2,160,1031,{sp:8,c:GOLD});shake(t,c[2]-.05,.2,.45);
  camera((t-S)/(E-S),[[0,[-1.4,5.0,13.8],[0,4.2,0],46],[.62,[.2,4.8,13],[0,4.2,0],45],[1,[2.6,5.8,14.2],[0,4.3,0],46]]);two(t,x?'cheer':'shrug',x?'dance':'point',{a:{face:x?'joy':'sad'},b:{face:x?'joy':'shock'}})},
 choco(t,S,E,c){const y=FY+3.3,s=1.7,px=lerp(-2.3,2.3,eOut(ss(c[1]+.2,c[3]+.2,t)));G.cur.userData.box(-.35+.05*Math.sin(t*9),.35,FY+.3,FY+8.5,-1.6,1.6);
  bon(px,y+.15*Math.sin(t*4),0,s*(px>0?swing(t,(c[2]+c[3])/2,.1):.86),{k:px>0?1:0,c:1,l:.72,ry:.2*Math.sin(t*2)});
  if(t<c[1]+.4)smoke(t,px,y-.5,.4,40,1,1.6,[1,1,1],.4*ss(c[1]-.3,c[1],t),1040);
  for(let i=0;i<70;i++){const q=(t*1.6+rv(i))%1;gl((rv(i+1)-.5)*.8,FY+8.5-q*8.2,(rv(i+2)-.5)*3.2+.5,.12,.9,BR)}burst(t,(c[2]+c[3])/2-.1,0,y,.5,70,1041,{c:BR,sp:5,up:3,life:.7});
  if(px>.6)drips(t,px,y-1.1,0,20,1.4,1042,BR);spark(t,c[3]+.2,px,y+1,.5,80,1043,{c:GOLD});
  camera((t-S)/(E-S),[[0,[-3.0,5.4,14],[0,4.0,0],46],[.5,[0,5.0,13.4],[0,3.9,0],45],[1,[3.0,5.6,14.2],[.4,4.0,0],46]]);const j=t>c[3];two(t,t<c[1]+.3?'crank':'point',j?'cheer':'direct',{a:{face:'smile'},b:{face:j?'joy':'smile'}})},
 end(t,S,E,c){bon(0,FY+5,.4,2.5*swing(t,S+.1,.12),{k:1,c:1,ry:.45*Math.sin(t*2),w:Math.sin(t*6)*.5});conf(t,S-.1);spark(t,S+.05,0,FY+5,2,100,1050);ringL(t,0,FY+5,.6,2.9,GOLD,70,.85);
  [[0,-1.7,4.6,.1,'cheer'],[1,1.8,4.7,-.1,'dance'],[2,-3.3,3.4,.35,'dance'],[3,3.4,3.4,-.35,'cheer'],[4,-4.3,1.2,.4,'cheer'],[5,4.4,1.2,-.4,'dance']].forEach(([i,x,z,yw,p])=>at(i,x,z,yw,p,t,{face:'joy'}));
  camera((t-S)/(E-S),[[0,[-2.6,4.8,15],[0,5.0,0],48],[1,[2.6,7.2,17.5],[0,5.2,0],48]])},
 gag(t,S,E,c){const k=c[2]-.02,j=t>k;show(G.car,0,FY,-1.4,.9).rotation.y=.12*Math.sin(t*1.5)+.3;
  if(t<c[1]+.35){bon(-2.1,FY+2.9+.1*Math.sin(t*6),2.9,.32,{k:1})}spark(t,c[1]+.35,-2.1,FY+2.9,2.9,30,1060,{c:BR,life:.4});
  const u=eOut(clamp((t-k)/.3));const kx=lerp(-2.2,2.3,u),ky=FY+2.0+1.4*Math.sin(u*Math.PI)+.4*u;const ke=show(G.key,kx,ky+.05*Math.sin(t*8),3.2,.6);ke.rotation.z=t*(j?8:1)*(u<1?1:.1)+.3*Math.sin(t*5);
  if(j){cross(0,FY+2.6,.8,2.2*ss(k,k+.2,t));spark(t,k,0,FY+2.6,1,90,1061,{c:HOT,sp:6});shake(t,k,.15,.35)}
  camera((t-S)/(E-S),[[0,[-1.6,5.0,14],[0,3.6,0],46],[1,[1.2,4.6,13],[0,3.5,0],46]]);two(t,j?'shrug':t>c[1]?'bite':'walk',j?'tug':'point',{a:{face:j?'sad':'joy'},b:{face:j?'smile':'shock'}})}
};
for(const k in SH){const f=SH[k];SH[k]=(t,S,E,c)=>{U.uDusk.value=0;for(let i=0;i<8;i++)G['ck'+i].visible=false;return f(t,S,E,c)}}
const ids=Ls.map(l=>l.id);const starts=Ls.map((l,i)=>i?l.t-.06:0);starts.push(T.end);window.starts=starts;window.N=Math.round(T.end*FPS);
function captions(t){const w=ow,h=oh;let cur='';cur=Ls[0].caps[0][1];for(const l of Ls)for(const[ct,tx]of l.caps)if(t>=ct-.05)cur=tx;if(t>T.end-.12&&0)cur='';const f=w*.0605;g2.font=`900 ${f}px NS`;g2.textAlign='center';g2.textBaseline='middle';g2.lineJoin='round';const y=h*.72;g2.save();g2.shadowColor='rgba(0,0,0,.45)';g2.shadowBlur=w*.008;g2.shadowOffsetY=w*.003;g2.strokeStyle='#000';g2.lineWidth=w*.0145;g2.strokeText(cur,w/2,y);g2.restore();g2.fillStyle='#fff';g2.fillText(cur,w/2,y)}
window.frame=(t,q=.92,cap=true)=>{let i=ids.length-1;while(i>0&&t<starts[i])i--;hideAll();hideChars();wMesh.forEach(m=>m.visible=false);CK.k=0;TIER=1;CK.k=1.2;CK.dy=1.0;W.p.n=0;U.uT.value=t;U.uClipX.value=1e3;U.uDusk.value=0;U.uRing.value=0;BB.DRY.value.set(9,9,9,9);
 const c=Ls[i].caps.map(x=>x[0]);SH[ids[i]](t,starts[i],starts[i+1],c);cam.updateMatrixWorld();
 const Lt=scene.userData.L,sd=scene.userData.sun;const dir=new THREE.Vector3();cam.getWorldDirection(dir);const foc=cam.position.clone().addScaledVector(dir,Math.min(cam.position.length()*.95,26));foc.y=0;const ext=clamp(cam.position.length()*.9,16,46);Lt.target.position.copy(foc);Lt.position.copy(foc).addScaledVector(sd,90);const s=Lt.shadow.camera;s.left=s.bottom=-ext;s.right=s.top=ext;s.near=5;s.far=190;s.updateProjectionMatrix();Lt.target.updateMatrixWorld();
 draw(cam);g2.drawImage(cv,0,0,ow,oh);if(cap)captions(t);return q?out.toDataURL('image/jpeg',q):0};
window.dbg={scene,ren};window.ready=1;
