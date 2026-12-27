import {THREE,V,rng,clamp,lerp,ss,noise,fbm,boxUV,rockGeo,blockGeo,prismGeo,logGeo,mergeGeometries,eOut,eIn} from './lib.js';
import {patch,std,tex,bed,U,M} from './world.js';

const O=new THREE.Object3D(),Q=new THREE.Quaternion(),E=new THREE.Euler();
export const G={};const all=[];
export class Inst{constructor(scene,geo,mat,items){this.items=items;const m=this.m=new THREE.InstancedMesh(geo,mat,items.length);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;scene.add(m);all.push(this);const r=rng(items.length+7);
  items.forEach(it=>{it.q=it.q||new THREE.Quaternion().setFromEuler(new THREE.Euler(...(it.e||[0,0,0])));it.s=it.s||V(1,1,1);it.r=[r(),r(),r(),r()];it.o=it.o??r();const c=it.c||1;m.setColorAt(items.indexOf(it),new THREE.Color(c,c,c))});this.hide()}
 hide(){this.m.visible=false}
 // f(it,i)-> false | undefined with O preset
 set(f){this.m.visible=true;this.items.forEach((it,i)=>{O.position.copy(it.p);O.quaternion.copy(it.q);O.scale.copy(it.s);if(f&&f(it,i,O)===false)O.scale.setScalar(0);O.updateMatrix();this.m.setMatrixAt(i,O.matrix)});this.m.instanceMatrix.needsUpdate=true}
 // staggered fly-in: order it.o in 0..1 over [t0,t1], each flight d sec
 fly(t,t0,t1,d=.55,from=[0,9,0],spread=6,spin=4,on){this.set((it,i,o)=>{const land=t0+(t1-t0)*it.o+d;const u=(t-(land-d))/d;if(u<=0)return false;if(u<1){const k=1-eOut(u)*.35-.65*u*u;const kk=Math.max(0,k);const[a,b,c]=it.r;o.position.x+=(from[0]+(a-.5)*spread*2)*kk;o.position.y+=(from[1]+b*spread)*kk;o.position.z+=(from[2]+(c-.5)*spread*2)*kk;E.set((a-.5)*spin*kk,(b-.5)*spin*kk,(c-.5)*spin*kk);o.quaternion.premultiply(Q.setFromEuler(E));o.scale.multiplyScalar(Math.min(1,.5+u*2))}else if(on)on(it,t-land)})}
}
export function hideAll(){all.forEach(a=>a.hide());for(const k in G)if(G[k]?.isObject3D&&G[k].parent?.isScene)G[k].visible=false}

export const ST={gap:z=>0,ctr:z=>0};
export const TY=.30,EDGE=2.75,ZA=-62,ZB=44;
export const kz=z=>0;
const N2=130;
export const landX=(s,a,z)=>{const dc=1-ss(0,27,a);return s*(a+kz(z)*(EDGE+ST.gap(z))*dc)+ST.ctr(z)*dc};
const cap=(r,g,b)=>`if(!gl_FrontFacing)outgoingLight=vec3(${r},${g},${b})*(.75+.25*step(.5,fract((vWP.y+vWP.z)*3.)));`;
const metal=(c,r,k,capc)=>patch(new THREE.MeshStandardMaterial({color:c,metalness:k=='br'?.86:1,roughness:r,envMapIntensity:k=='br'?2.7:2.0,side:THREE.DoubleSide,roughnessMap:null}),{key:'mt'+k,end:capc});
function rr(w,h,r){const s=new THREE.Shape();const x=-w/2,y=-h/2;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.quadraticCurveTo(x+w,y,x+w,y+r);s.lineTo(x+w,y+h-r);s.quadraticCurveTo(x+w,y+h,x+w-r,y+h);s.lineTo(x+r,y+h);s.quadraticCurveTo(x,y+h,x,y+h-r);s.lineTo(x,y+r);s.quadraticCurveTo(x,y,x+r,y);return s}
const ext=(s,d,bv=.03)=>{const g=new THREE.ExtrudeGeometry(s,{depth:d-2*bv,bevelEnabled:bv>0,bevelThickness:bv,bevelSize:bv,bevelOffset:-bv,bevelSegments:2,curveSegments:10});g.translate(0,0,bv);return g};
const nu=q=>{q=q.index?q.toNonIndexed():q;q.deleteAttribute('uv');return q};
function dyn(nz,nx,mat,scene,f,uvf){ // grid rebuilt each frame, f(i(z 0..1), j(0..1), out)
 const g=new THREE.BufferGeometry(),n=(nz+1)*(nx+1),p=new Float32Array(n*3),uv=new Float32Array(n*2),ix=[];for(let i=0;i<=nz;i++)for(let j=0;j<=nx;j++){const k=i*(nx+1)+j;const q=uvf(i/nz,j/nx);uv[k*2]=q[0];uv[k*2+1]=q[1];if(i<nz&&j<nx)ix.push(k,k+1,k+nx+1,k+1,k+nx+2,k+nx+1)}
 g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('uv',new THREE.BufferAttribute(uv,2));g.setIndex(ix);const m=new THREE.Mesh(g,mat);m.frustumCulled=false;m.receiveShadow=true;m.castShadow=true;scene.add(m);const o=[0,0,0];
 m.userData.up=(nrm=true)=>{for(let i=0;i<=nz;i++)for(let j=0;j<=nx;j++){f(i/nz,j/nx,o);const k=(i*(nx+1)+j)*3;p[k]=o[0];p[k+1]=o[1];p[k+2]=o[2]}g.attributes.position.needsUpdate=true;if(nrm)g.computeVertexNormals()};return m}
const L=[],TP=[];let tufts,tuftI=[],peb,pebI=[];
export function buildProps(scene){
 const sand=tex('Ground054'),grass=tex('Ground037'),gr2=tex('Grass004'),pebt=tex('Rocks011');
 const gm=patch(new THREE.MeshStandardMaterial({map:sand,normalMap:tex('Ground037','NormalGL'),normalScale:new THREE.Vector2(.7,.7),roughness:.95,side:THREE.DoubleSide}),{key:'terrain',uniforms:{tG:{value:grass},tG2:{value:gr2},tP:{value:pebt}},head:'uniform sampler2D tG,tG2,tP;',
  map:`{vec2 u=vMapUv;vec3 g=mix(texture2D(tG,u*.9).rgb,texture2D(tG2,u*1.7).rgb*1.35,.6)*vec3(1.05,1.1,.75);float n=texture2D(tG,u*.13).g+texture2D(tP,u*.31).g*.5;vec3 s=texture2D(tP,u*1.9).rgb*vec3(1.5,1.35,1.1);diffuseColor.rgb=mix(g*(.7+.6*texture2D(tG,u*.05).g*1.6),s,smoothstep(.62,.86,n)*.45);}`,end:cap(.30,.20,.12)});
 const az=v=>{const t=v*2-1;return -10+Math.sign(t)*(Math.abs(t)*.42+.58*Math.pow(Math.abs(t),2.6))*130},ax=v=>v*v*(.35+.65*v)*130;
 for(const s of[1,-1]){const f=(v,w,o)=>{const z=az(s>0?1-v:v),a=ax(w);o[0]=landX(s,a,z);o[2]=z;o[1]=bed(s*(a+EDGE),z)-.16*(1-ss(0,.5,a))};
  L.push(dyn(230,52,gm,scene,f,(v,w)=>[s*ax(w)*.16,az(s>0?1-v:v)*.16]))}
 // tufts + pebbles (follow the land)
 {const pos=[],nor=[],col=[];const r=rng(7);for(let i=0;i<16;i++){const a=r()*6.28,q=r()*.22,h=.22+r()*.34,x=Math.cos(a)*q,z=Math.sin(a)*q,b=r()*6.28,w=.022,lx=Math.cos(b)*w,lz=Math.sin(b)*w,tx=x+(r()-.5)*.3,tz=z+(r()-.5)*.3;pos.push(x-lx,0,z-lz,x+lx,0,z+lz,tx,h,tz);for(let k=0;k<3;k++)nor.push(0,1,0);col.push(.35,.4,.3,.35,.4,.3,1.1,1.1,.9)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));
 const m=patch(new THREE.MeshStandardMaterial({color:0x7d9a3c,vertexColors:true,side:THREE.DoubleSide,roughness:.9}),{key:'tuft'});const N=6500;tufts=new THREE.InstancedMesh(g,m,N);const o=new THREE.Object3D();for(let i=0;i<N;i++){const s=r()<.5?-1:1,a=Math.pow(r(),1.2)*34,z=40-r()*100;if(Math.hypot(a+EDGE,z)<12.4||(a+EDGE<4&&z>0)){i--;continue}o.position.set(0,bed(s*(a+EDGE),z)-.03,z);o.rotation.y=r()*6;o.scale.setScalar(.7+r()*1.2);o.updateMatrix();tufts.setMatrixAt(i,o.matrix);tuftI.push([s,a,z])}tufts.receiveShadow=true;tufts.frustumCulled=false;scene.add(tufts);
 peb=new THREE.InstancedMesh(rockGeo(41,.75,3),std('Rock030',{color:0xd8d2c8}),420);for(let i=0;i<420;i++){const s=r()<.5?-1:1,b=r()<.6,a=b?r()*6:3+r()*24,z=b?(r()<.5?-14-r()*30:14+r()*20):-14-r()*40,k=b?.07+r()*.2:.1+Math.pow(r(),4)*1.1;o.position.set(0,bed(s*(a+EDGE),z)+k*.2,z);o.rotation.set(r(),r()*6,r());o.scale.setScalar(k);o.updateMatrix();peb.setMatrixAt(i,o.matrix);pebI.push([s,a,z])}peb.castShadow=peb.receiveShadow=true;peb.frustumCulled=false;scene.add(peb)}
 const sign=(w,h,draw,o={})=>{const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'));const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return new THREE.Mesh(new THREE.PlaneGeometry(w/100,h/100),new THREE.MeshBasicMaterial({map:t,transparent:true,...o}))};
 G.sign=sign(1100,420,g=>{g.textAlign='center';g.font='900 190px NS';const gr=g.createLinearGradient(0,30,0,230);gr.addColorStop(0,'#dfe7ee');gr.addColorStop(.45,'#7f91a2');gr.addColorStop(.52,'#3f5266');gr.addColorStop(1,'#b4c3d0');for(let i=9;i>0;i--){g.fillStyle=`rgb(${50+i*4},${64+i*4},${80+i*4})`;g.fillText('今から',550+i*.8,190+i)}g.fillStyle=gr;g.fillText('今から',550,190);for(let i=9;i>0;i--){g.fillStyle='rgb(62,78,95)';g.fillText('雑 学',550+i*.8,385+i)}g.save();g.translate(0,195);g.fillStyle=gr;g.fillText('雑 学',550,190);g.restore()});scene.add(G.sign);G.sign.material.opacity=.97;
 G.br=metal(0xffb845,.33,'br',cap(.95,.45,.10));G.st=metal(0xe6e2da,.3,'st',cap(.8,.8,.8));
 {const m=new THREE.Mesh(new THREE.CylinderGeometry(11.6,11.9,.5,72),std('PavingStones070',{rep:5,color:0xe8dccb}));m.position.y=.02;m.receiveShadow=true;scene.add(m)}
 buildAlu(scene);
}
export function refresh(){L.forEach(m=>m.userData.up(true));for(const[m,I]of[[tufts,tuftI],[peb,pebI]]){const a=m.instanceMatrix.array;for(let i=0;i<I.length;i++){const[s,q,z]=I[i];a[i*16+12]=landX(s,q+EDGE,z)}m.instanceMatrix.needsUpdate=true}}

// ---------------- ramune bottle (glass + liquid live in the second pass, see main.js)
const mm=(g,m,p)=>{const q=new THREE.Mesh(g,m);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;p.add(q);return q};
const lathe=(P,seg=72,a=0,l=Math.PI*2)=>new THREE.LatheGeometry(P.map(p=>new THREE.Vector2(...p)),seg,a,l);
const paint=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');f(g,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t};
export const phy=(c,r,k,o={})=>patch(new THREE.MeshPhysicalMaterial({color:c,roughness:r,clearcoat:.5,clearcoatRoughness:.25,side:THREE.DoubleSide,...o}),{key:'ph'+k,end:'outgoingLight+=diffuseColor.rgb*.07;'});
const grp=scene=>{const g=new THREE.Group();scene.add(g);return g};
// ---------------- PET bottle. o: s stretch, f inflate, fl flat base, bu bulged base, pe five feet, wo wobble (ws seed)
export const BR=1.95,NT=10,NL=1.2,BL=8.8,PL=3.0,PR=.68,NR=.75;
const rad=y=>{const u=clamp((y-6.2)/2.6);const w=u*u*(3-2*u);let r=lerp(BR,NR,w);r-=.07*Math.exp(-((y-1.9)**2)/.02)+.07*Math.exp(-((y-5.6)**2)/.02);return r};
const D0={s:1,f:1,fl:0,bu:0,pe:0,wo:0,ws:0};
export const footA=[0,1,2,3,4].map(i=>i*Math.PI*2/5+Math.PI/2);
const baseY=(q,a,o,R)=>{const h=.92*R*(1-Math.sqrt(Math.max(0,1-q*q)));let y=h*(1-o.fl)-o.bu*1.05*(1-q*q);if(o.pe>0){const c=Math.max(0,.5+.5*Math.cos(5*(a-Math.PI/2)));const ft=Math.pow(c,1.1)*ss(.22,.55,q)*(1-ss(.72,1.02,q)*.55);const hp=h+.55;y=lerp(y,hp-ft*hp*1.0,o.pe)}return y};
export function radAt(y,p={}){const o={...D0,...p};const L=lerp(PL,BL,o.s),y0=BL-L;const v=y-y0;if(v<0)return .01;if(v>L)return NR;const t=v/L*BL;let r=lerp(PR,rad(t),o.f);const R=lerp(PR,BR,o.f);const hb=.92*R*(1-o.fl);if(v<hb&&o.pe<.5){const k=1-v/hb;r=Math.min(r,R*Math.sqrt(Math.max(0,1-k*k)))}return r}
const QN=26,WN=84,NA=90;
export function shell(g,k,p){const o={...D0,...p};const n=QN+WN+1;if(!g.attributes.position){const ix=[];for(let i=0;i<n-1;i++)for(let j=0;j<NA;j++){const a=i*(NA+1)+j;ix.push(a,a+NA+1,a+1,a+1,a+NA+1,a+NA+2)}g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*(NA+1)*3),3));g.setIndex(ix)}
 const P=g.attributes.position.array;let c=0;const L=lerp(PL,BL,o.s),y0=BL-L,R=lerp(PR,BR,o.f);const in_=k<1;for(let i=0;i<n;i++)for(let j=0;j<=NA;j++){const a=j/NA*6.283185;let r,y;if(i<=QN){const q=i/QN;r=q*R;y=baseY(q,a,o,R)}else{const u=(i-QN)/WN;const b=baseY(1,a,o,R);y=lerp(b,L+NL,u);r=y>L?NR:lerp(PR,rad(y/L*BL),o.f)}
  if(o.wo>0){const w=o.wo*Math.sin(Math.PI*clamp(y/L));const z=o.ws;r*=1+w*(.75*Math.sin(y*1.1+z*2.1)+.55*Math.sin(2*a+z*1.7+y*.5)+.3*Math.sin(3*a-z*2.6))}
  P[c++]=Math.cos(a)*r*k;P[c++]=y+y0+(in_?.05*(i<=QN?1:1-(i-QN)/WN):0);P[c++]=Math.sin(a)*r*k}
 g.attributes.position.needsUpdate=true;g.computeVertexNormals();return g}
// ---------------- aluminium can as one closed profile (outside up, inside down)
// o: H height, R radius, t wall thickness (number or f(y)), tb base thickness, d dome (+ in, - out), k neck 0..1, fx flange width
export const NKH=1.25,NKR=.20;
export function prof(o){const{H,R,t=.1,tb=.16,d=0,k=0,fx=0}=o;const T=typeof t=='function'?t:()=>t,R0=R*.80,ch=Math.min(.55,H*.5),A=[],B=[];
 const cr=(r)=>d*(1-(r/R0)*(r/R0)),nk=y=>1-NKR*k*ss(H-NKH,H-.15,y);
 for(let i=0;i<=14;i++){const r=R0*i/14;A.push([r,cr(r)]);B.push([Math.max(0,r-(d>0?.0:0)),cr(r)+tb])}
 for(let i=1;i<=7;i++){const a=i/7*Math.PI/2;A.push([R0+(R-R0)*Math.sin(a),ch*(1-Math.cos(a))]);const tt=lerp(tb,T(ch),i/7);B.push([Math.max(R0,R0+(R-tt-R0)*Math.sin(a)),tb+(ch-tb*.4)*(1-Math.cos(a))])}
 const n=40;for(let i=1;i<=n;i++){const y=lerp(ch,H,i/n),q=nk(y);A.push([R*q,y]);B.push([R*q-T(y),Math.max(y,tb+ch-tb*.4)])}
 if(fx>0){const e=R*nk(H),th=T(H);A.push([e+fx*.5,H],[e+fx,H]);B[B.length-1][1]=H+th;B.push([e+fx*.5,H+th],[e+fx,H+th])}
 return A.concat(B.reverse())}
const redo=(m,g)=>{m.geometry.dispose();m.geometry=g;m.visible=true};
export function cutCan(o,half=true){const g=G.cc;g.visible=true;const P=prof(o);redo(G.ccb,new THREE.LatheGeometry(P.map(p=>new THREE.Vector2(...p)),half?52:84,half?Math.PI/2:0,half?Math.PI:Math.PI*2));G.ccf.visible=half;if(half){const s=new THREE.Shape();P.forEach((p,i)=>i?s.lineTo(p[0],p[1]):s.moveTo(p[0],p[1]));const a=new THREE.ShapeGeometry(s),b=a.clone();b.scale(-1,1,1);redo(G.ccf,mergeGeometries([a,b]))}return P}
// ribbon with thickness along a 2D centre line, extruded in z (macro of the seam)
export function strip(m,C,th,D=3.2,z0=0){const pts=new THREE.CatmullRomCurve3(C.map(p=>V(p[0],p[1],0)),false,'centripetal').getPoints(90),n=pts.length,pos=[],ix=[];const L=[],R=[];for(let i=0;i<n;i++){const a=pts[Math.max(0,i-1)],b=pts[Math.min(n-1,i+1)],dx=b.x-a.x,dy=b.y-a.y,l=Math.hypot(dx,dy)||1;const nx=-dy/l*th/2,ny=dx/l*th/2;L.push([pts[i].x+nx,pts[i].y+ny]);R.push([pts[i].x-nx,pts[i].y-ny])}
 const quad=(A,B,za,zb,f)=>{const s=pos.length/3;for(let i=0;i<n;i++)pos.push(A[i][0],A[i][1],za,B[i][0],B[i][1],zb);for(let i=0;i<n-1;i++){const a=s+i*2;f?ix.push(a,a+1,a+2,a+1,a+3,a+2):ix.push(a,a+2,a+1,a+1,a+2,a+3)}};quad(L,R,z0,z0,1);quad(L,L,z0,z0-D,0);quad(R,R,z0,z0-D,1);const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(ix);g.computeVertexNormals();redo(m,g);return pts}
export const FH=8.0,FR=2.3;
const finGeo=()=>{const P=prof({H:FH,R:FR,t:.05,tb:.08,d:.8,k:1}).slice(0,62);P.push([FR*.8+.16,FH],[FR*.8+.17,FH+.22],[FR*.8-.05,FH+.24],[FR*.8-.12,FH-.12],[FR*.8-.3,FH-.14],[FR*.8-.4,FH+.02],[0,FH+.02]);const g=new THREE.LatheGeometry(P.map(p=>new THREE.Vector2(...p)),96,Math.PI,Math.PI*2);const p=g.attributes.position,u=g.attributes.uv;for(let i=0;i<p.count;i++)u.setY(i,clamp(p.getY(i)/FH,.0,1));const n=P.length;for(let i=0;i<p.count;i++)if(i%n<21||i%n>=62)u.setY(i,.002);return g};
export function crush(c,t=0){const g=G.finb.geometry,b=g.userData.b,p=g.attributes.position;for(let i=0;i<p.count;i++){const x=b[i*3],y=b[i*3+1],z=b[i*3+2],r=Math.hypot(x,z),a=Math.atan2(z,x);const v=y/FH,e=Math.sin(Math.PI*clamp(v));const f=1+c*e*(.20*Math.sin(v*17+Math.sin(a*2)*1.4)+.13*Math.sin(a*5+v*9));const ny=y*(1-.70*c)+c*e*.25*Math.sin(a*3+v*12);p.setXYZ(i,x*f+c*e*.4,ny,z*f)}p.needsUpdate=true;g.computeVertexNormals();G.tab.position.y=FH*(1-.70*c)}
function buildAlu(scene){
 const AL=k=>new THREE.MeshStandardMaterial({color:0xe8eef3,roughness:.24,metalness:.82,envMapIntensity:2.1,side:THREE.DoubleSide,...k});
 const tin=G.tin=patch(AL(),{key:'tin',end:'outgoingLight+=vec3(.05);'});const face=patch(new THREE.MeshStandardMaterial({color:0xff5a1e,roughness:.5,side:THREE.DoubleSide}),{key:'cf',end:'outgoingLight+=diffuseColor.rgb*.30;'});
 const blue=phy(0x2f7de0,.35,'bl'),yel=phy(0xffb61e,.35,'ye'),red=phy(0xe5301f,.35,'re');
 {const g=G.cc=grp(scene);G.ccb=mm(new THREE.BufferGeometry(),tin,g);G.ccf=mm(new THREE.BufferGeometry(),face,g);G.ccf.position.z=.004}
 // finished can
 {const t=paint(2048,1024,(g,w,h)=>{const q=g.createLinearGradient(0,0,0,h);q.addColorStop(0,'#c9d1d8');q.addColorStop(.15,'#c9d1d8');q.addColorStop(.151,'#e5301f');q.addColorStop(.93,'#d11f1f');q.addColorStop(.931,'#c9d1d8');q.addColorStop(1,'#c9d1d8');g.fillStyle=q;g.fillRect(0,0,w,h);g.fillStyle='#ffd23a';g.fillRect(0,h*.19,w,14);g.fillRect(0,h*.89,w,14);g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';for(const x of[w/4,w*3/4]){g.save();g.translate(x,h*.5);g.rotate(-.10);g.font='900 170px NS';g.strokeStyle='#7d0f0f';g.lineWidth=36;g.strokeText('サイダー',0,0,700);g.fillStyle='#fff';g.fillText('サイダー',0,0,700);g.restore();g.font='900 84px NS';g.fillStyle='#ffe9a0';g.fillText('今から雑学',x,h*.74)}const r=rng(4);for(let i=0;i<120;i++){g.strokeStyle='rgba(255,255,255,.35)';g.lineWidth=5;g.beginPath();g.arc(r()*w,h*(.2+r()*.68),6+r()*20,0,7);g.stroke()}});t.wrapS=THREE.RepeatWrapping;t.offset.x=.25;const g=G.fin=grp(scene);const f=finGeo();f.userData.b=f.attributes.position.array.slice();G.finb=mm(f,patch(new THREE.MeshPhysicalMaterial({map:t,color:0xffffff,roughness:.3,clearcoat:.8,metalness:.1,side:THREE.DoubleSide}),{key:'fin',end:'outgoingLight+=diffuseColor.rgb*.07;'}),g);
  const tb=G.tab=grp(g);const a=new THREE.TorusGeometry(.42,.12,10,40);a.scale(1,1.35,.6);a.rotateX(Math.PI/2);a.translate(0,.14,.35);const b=new THREE.CylinderGeometry(.22,.22,.18,20);b.translate(0,.12,-.05);const c=new THREE.TorusGeometry(.62,.035,8,40);c.scale(1,.8,1);c.rotateX(Math.PI/2);c.translate(0,.05,-.75);mm(mergeGeometries([a,b,c].map(nu)),tin,tb);tb.position.y=FH;
  const sm2=f.clone();G.cni=new THREE.InstancedMesh(sm2,G.finb.material,70);G.cni.frustumCulled=false;G.cni.castShadow=true;scene.add(G.cni)}
 // plain parts of the naive can: sheet, two discs
 {const g=new THREE.PlaneGeometry(1,1,60,6);G.sht=mm(g,tin,scene);g.userData.b=g.attributes.position.array.slice()}
 for(const i of[0,1])G['dsk'+i]=mm(lathe([[0,0],[2.3,0],[2.3,.16],[0,.16]],64),tin,scene);
 // draw die (cut half) and punch; ironing rings
 const hl=(P,mat,g)=>{mm(new THREE.LatheGeometry(P.concat([P[0]]).map(p=>new THREE.Vector2(...p)),52,Math.PI/2,Math.PI),mat,g);const s=new THREE.Shape();P.forEach((p,i)=>i?s.lineTo(...p):s.moveTo(...p));const a=new THREE.ShapeGeometry(s),b=a.clone();b.scale(-1,1,1);const f=mm(mergeGeometries([a,b]),mat,g);f.position.z=.002};
 G.die=grp(scene);hl([[2.96,-2.9],[4.4,-2.9],[4.4,0],[3.25,0],[3.05,-.08],[2.96,-.3]],blue,G.die);
 for(const i of[0,1,2]){const g=G['rg'+i]=grp(scene);hl([[1,-.05],[1.12,-.38],[1.75,-.38],[1.75,.38],[1.22,.38],[1,.05]].map(([x,y])=>[x<1.7?x*1:x*1.02,y]),[blue,blue,blue][i],g)}
 {const g=G.pun=grp(scene);mm(lathe([[0,0],[.8,0],[.94,.1],[.98,.28],[.98,9],[0,9]],56),yel,g)}
 {const g=G.dpn=grp(scene);const P=[[0,.8]];for(let i=1;i<=12;i++){const r=1.8*i/12;P.push([r,.8*(1-(r/1.84)**2)])}P.push([1.8,-1.2],[0,-1.2]);mm(lathe(P,56),yel,g)}
 {const g=G.nkr=grp(scene);hl([[2.42,-.9],[2.42,-.55],[1.95,.35],[1.95,.7],[3.2,.7],[3.2,-.9]],blue,g)}
 // lid (thick, for show) and cut lid
 const LP=[[0,.1],[1.45,.1],[1.55,-.18],[1.75,-.18],[1.85,.1],[1.95,.42],[2.25,.42],[2.3,.28],[2.45,.28],[2.45,.62],[1.8,.68],[1.68,.12],[1.5,.4],[0,.4]];
 {const g=G.lid=grp(scene);mm(lathe(LP,72),tin,g);const t=mm(G.tab.children[0].geometry,tin,g);t.position.y=.38}
 {const g=G.lidh=grp(scene);hl(LP,face,g);g.children[0].material=tin}
 // coins, ghost, paper, signs
 {const t=paint(256,256,(g)=>{g.fillStyle='#e0a81c';g.fillRect(0,0,256,256);g.strokeStyle='#8a5c00';g.lineWidth=12;g.beginPath();g.arc(128,128,104,0,7);g.stroke();g.fillStyle='#8a5c00';g.textAlign='center';g.textBaseline='middle';g.font='900 150px NS';g.fillText('¥',128,134)});const c=new THREE.CylinderGeometry(.5,.5,.11,30);const e=phy(0xe9b22a,.3,'ce',{clearcoat:1}),f=phy(0xffffff,.3,'cf2',{map:t,clearcoat:1});G.cin=new THREE.InstancedMesh(c,[e,f,f],150);G.cin.castShadow=true;G.cin.frustumCulled=false;scene.add(G.cin)}
 {const t=paint(700,1000,(g)=>{g.fillStyle='#fdfdfb';g.fillRect(0,0,700,1000);g.fillStyle='#333';g.textAlign='center';g.textBaseline='middle';g.font='900 120px NS';g.fillText('コピー',350,400);g.fillText('用紙',350,540)});const g=new THREE.PlaneGeometry(3.4,4.9,30,1);G.pap=mm(g,phy(0xffffff,.7,'pp',{map:t,clearcoat:0}),scene);g.userData.b=g.attributes.position.array.slice();const g3=g.clone();g3.userData.b=g.userData.b;G.wal=mm(g3,tin,scene)}
 const plate=(w,h,s,c)=>{const t=paint(w,h,(g)=>{g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.font=`900 ${h*.72}px NS`;g.strokeStyle='#5a1200';g.lineWidth=h*.16;g.strokeText(s,w/2,h/2);g.fillStyle=c;g.fillText(s,w/2,h/2)});const m=new THREE.Mesh(new THREE.PlaneGeometry(w/100,h/100),new THREE.MeshBasicMaterial({map:t,transparent:true,side:THREE.DoubleSide}));scene.add(m);return m};G.tx=plate(900,260,'0.1mm','#ffe14a');
 // drink
 {G.drk=mm(new THREE.BufferGeometry(),patch(new THREE.MeshPhysicalMaterial({color:0xffb52e,roughness:.1,transparent:true,opacity:.58,side:THREE.DoubleSide,depthWrite:false}),{key:'drk',end:'outgoingLight+=diffuseColor.rgb*.15;'}),scene);G.drk.castShadow=false}
 // seam macro
 G.sb=mm(new THREE.BufferGeometry(),phy(0xff8a1e,.35,'sb'),scene);G.sl=mm(new THREE.BufferGeometry(),patch(AL({color:0xbfd4ea}),{key:'sl',end:'outgoingLight+=vec3(.05,.08,.12);'}),scene);
 {const g=G.rlr=grp(scene);mm(lathe([[0,-1.7],[1.6,-1.7],[1.6,-1.15],[1.05,-.7],[1.0,0],[1.05,.95],[1.6,1.4],[1.6,1.9],[0,1.9]],60),blue,g);const s=mm(new THREE.CylinderGeometry(.35,.35,9,24),G.st,g)}
 // open palm
 {const g=G.plm=grp(scene);const m=phy(0xfdfdfb,.38,'fg',{clearcoat:.6});const p=new THREE.SphereGeometry(1,48,30);p.scale(2.7,.62,2.1);mm(p,m,g);const f=(x,z,l,ry,r=.42)=>{const c=new THREE.CapsuleGeometry(r,l,10,26);c.rotateZ(Math.PI/2);c.translate(l/2,0,0);const q=mm(c,m,g);q.position.set(x,.05,z);q.rotation.y=ry;q.rotation.z=.16};f(1.9,1.2,2.2,-.12);f(2.2,.4,2.6,-.02);f(2.2,-.42,2.5,.08);f(1.9,-1.2,2.0,.2);f(-.4,1.6,1.8,-.95,.46);const w=new THREE.CapsuleGeometry(.95,5,12,30);w.rotateZ(Math.PI/2);w.translate(-4.6,-.25,0);mm(w,m,g)}
}
