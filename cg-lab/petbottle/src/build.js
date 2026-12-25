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
 buildPet(scene);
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
function buildPet(scene){
 const wh=phy(0xe9f4fb,.25,'th',{clearcoat:1});
 // neck: threads (0 = full rings, 1 = cut by five vertical slits) + support ring
 for(const v of[0,1]){const g=G['thr'+v]=grp(scene);const a=[];for(let i=0;i<3;i++){if(!v){const t=new THREE.TorusGeometry(.80,.075,10,80);t.rotateX(Math.PI/2);t.translate(0,9.2+i*.29,0);a.push(t)}else for(let j=0;j<5;j++){const t=new THREE.TorusGeometry(.80,.075,10,22,Math.PI*2/5-.42);t.rotateX(Math.PI/2);t.rotateY(-(footA[j]+.21));t.translate(0,9.2+i*.29,0);a.push(t)}}const r=new THREE.CylinderGeometry(1.0,1.0,.14,60);r.translate(0,8.86,0);a.push(r);mm(mergeGeometries(a.map(nu)),wh,g)}
 {const g=G.cap=grp(scene);const m=phy(0x1d6fe0,.35,'cp');const a=[lathe([[0,1.18],[.98,1.18],[1.04,1.1],[1.04,0],[.94,0],[.94,1.05],[0,1.05]],60)];for(let i=0;i<44;i++){const b=new THREE.BoxGeometry(.055,.95,.05);b.translate(0,.55,1.055);b.rotateY(i/44*6.2832);a.push(b)}mm(mergeGeometries(a.map(nu)),m,g)}
 // sticker
 {const t=paint(1100,620,(g,w,h)=>{g.fillStyle='#ff7a12';g.fillRect(0,0,w,h);g.fillStyle='#ffc93a';g.fillRect(0,34,w,20);g.fillRect(0,h-54,w,20);g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.font='900 210px NS';g.strokeStyle='#a83200';g.lineWidth=34;g.strokeText('オレンジ',w/2,250);g.fillStyle='#fff';g.fillText('オレンジ',w/2,250);g.font='900 96px NS';g.fillStyle='#fff3b0';g.fillText('今から雑学',w/2,470)});const m=phy(0xffffff,.35,'st',{map:t});const a=new THREE.CylinderGeometry(2.0,2.0,2.5,60,1,true,-1.05,2.1);const b=new THREE.CylinderGeometry(1.995,1.995,2.5,60,1,true,1.05,Math.PI*2-2.1);const g=G.stk=grp(scene);mm(a,m,g);mm(b,phy(0xff7a12,.35,'sb'),g)}
 // plastic sheet
 {const g=new THREE.PlaneGeometry(6.2,5.2,40,30);G.sht=mm(g,phy(0xbfe6f5,.08,'sh',{transparent:true,opacity:.62,clearcoat:1}),scene);g.userData.b=g.attributes.position.array.slice()}
 // truck, front side open, driving to +x
 {const g=G.trk=grp(scene);const wm=phy(0xf4f6f8,.4,'tk'),rm=phy(0xe5301f,.35,'tr'),bm=phy(0x22262c,.6,'tw',{clearcoat:0}),gm=phy(0x9fd3ee,.1,'tg');const a=(w,h,d,x,y,z,m)=>{const q=mm(new THREE.BoxGeometry(w,h,d),m,g);q.position.set(x,y,z);return q};
  a(5.7,.25,2.9,-1.1,1.35,0,wm);a(5.7,.2,2.9,-1.1,6.35,0,wm);a(5.7,5,.14,-1.1,3.85,-1.4,phy(0xb9c7d3,.6,'tb'));a(.16,5,2.9,-3.9,3.85,0,wm);a(.16,5,2.9,1.72,3.85,0,wm);a(5.7,.5,.12,-1.1,1.4,1.46,rm);a(5.7,.3,.12,-1.1,6.35,1.46,rm);
  a(1.7,2.0,2.7,2.85,2.0,0,rm);a(1.35,1.5,2.5,2.7,3.6,0,rm);a(1.0,1.0,2.56,2.85,3.6,0,gm);a(7.6,.35,1.8,-.2,1.05,0,bm);a(.2,.35,.5,3.72,1.7,.85,phy(0xfff1b0,.2,'tl'));
  G.trk.userData.w=[];for(const x of[-2.7,-1.4,2.6])for(const z of[1.2,-1.2]){const c=new THREE.CylinderGeometry(.72,.72,.45,30);c.rotateX(Math.PI/2);const h=new THREE.CylinderGeometry(.32,.32,.5,6);h.rotateX(Math.PI/2);const w=grp(g);w.position.set(x,.72,z);mm(c,bm,w);mm(h,wm,w);g.userData.w.push(w)}
  const inst=(geo,mat,P)=>{const m=new THREE.InstancedMesh(geo,mat,P.length);const o=new THREE.Object3D();P.forEach((p,i)=>{o.position.set(p[0],p[1],p[2]);o.updateMatrix();m.setMatrixAt(i,o.matrix)});m.castShadow=m.receiveShadow=true;m.frustumCulled=false;g.add(m);return m};
  const pm=phy(0xbfe9f7,.08,'tm',{transparent:true,opacity:.55,clearcoat:1});const q=.42;const pf=[];for(let i=0;i<=40;i++){const y=i/40*(NT-.01);pf.push([(y>BL?NR:rad(y))*q,y*q])}pf.unshift([0,0]);
  const A=[];for(let i=0;i<3;i++)for(let k=0;k<1;k++)A.push([-2.85+i*1.75,1.5,.1-k*1.3]);G.trk.userData.b=inst(lathe(pf,40),pm,A);
  const pr=[[0,0]];for(let i=1;i<=8;i++){const a=i/8*Math.PI/2;pr.push([.135*Math.sin(a),.135*(1-Math.cos(a))])}pr.push([.135,.62],[.21,.64],[.21,.68],[.15,.7],[.15,.92]);const B=[];for(let y=0;y<5;y++)for(let z=0;z<4;z++)for(let x=0;x<12;x++)B.push([-3.6+x*.455,1.5+y*.96,1.1-z*.6]);g.userData.p=inst(lathe(pr,14),phy(0xa9e0f5,.1,'tq',{clearcoat:1}),B)}
 // open palm
 {const g=G.plm=grp(scene);const m=phy(0xfdfdfb,.38,'fg',{clearcoat:.6});const p=new THREE.SphereGeometry(1,48,30);p.scale(2.7,.62,2.1);mm(p,m,g);const f=(x,z,l,ry,r=.42)=>{const c=new THREE.CapsuleGeometry(r,l,10,26);c.rotateZ(Math.PI/2);c.translate(l/2,0,0);const q=mm(c,m,g);q.position.set(x,.05,z);q.rotation.y=ry;q.rotation.z=.16};f(1.9,1.2,2.2,-.12);f(2.2,.4,2.6,-.02);f(2.2,-.42,2.5,.08);f(1.9,-1.2,2.0,.2);f(-.4,1.6,1.8,-.95,.46);const w=new THREE.CapsuleGeometry(.95,5,12,30);w.rotateZ(Math.PI/2);w.translate(-4.6,-.25,0);mm(w,m,g)}
 // heaters
 for(const s of[1,-1]){const g=G[s>0?'h1':'h0']=grp(scene);const b=mm(new THREE.BoxGeometry(.5,5.4,2.4),G.st,g);b.position.set(s*.55,0,0);const hm=G.hm=G.hm||patch(new THREE.MeshStandardMaterial({color:0x33211c,emissive:0xff4a08,emissiveIntensity:0,roughness:.6}),{key:'ht'});for(let i=0;i<5;i++){const c=new THREE.CapsuleGeometry(.17,1.9,6,18);c.rotateX(Math.PI/2);const q=mm(c,hm,g);q.position.set(0,-2+i,0)}const l=mm(new THREE.CylinderGeometry(.18,.18,4,14),G.st,g);l.position.set(s*.6,-4.4,0)}
 // stretch rod
 {const g=G.rod=grp(scene);const c=new THREE.CylinderGeometry(.17,.17,12,24);c.translate(0,6,0);mm(c,G.st,g);const e=mm(new THREE.SphereGeometry(.2,20,14),G.st,g);const h=mm(lathe([[.2,10.3],[1.15,10.3],[1.15,11.2],[.5,11.6],[.5,13],[.2,13]],40),phy(0xe5301f,.35,'rl'),g);G.rodh=h}
 // steel mould, cut open at z=0
 for(const s of[1,-1]){const sh=new THREE.Shape();const X=2.75;sh.moveTo(s*X,-.25);sh.lineTo(s*X,NT-1.25);const N=60;for(let i=N;i>=0;i--){const y=i/N*BL;sh.lineTo(s*(rad(y)+.03),y)}sh.lineTo(0,0);sh.lineTo(0,-.25);sh.closePath();let g=new THREE.ExtrudeGeometry(sh,{depth:2.3,bevelEnabled:false});g.translate(0,0,-2.3);g.deleteAttribute('uv');g.computeVertexNormals();const q=G[s>0?'m1':'m0']=grp(scene);mm(boxUV(g,.3),patch(new THREE.MeshStandardMaterial({color:0xc3ced8,roughness:.45,metalness:.25,envMapIntensity:1.2,side:THREE.DoubleSide}),{key:'mld'}),q);const p=mm(new THREE.CylinderGeometry(.4,.4,5,24),G.st,q);p.rotation.z=Math.PI/2;p.position.set(s*(X+2.5),4.4,-1.1)}
}
