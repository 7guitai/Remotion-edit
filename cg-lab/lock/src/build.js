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
// tooth for the +x side: origin = tape edge, head points to -x, bump on +z, hollow on -z
export const TH_=.44,HX=-1.02;
function toothGeo(mir){const y0=.33;const o=()=>{const s=new THREE.Shape();s.moveTo(.42,-y0);s.lineTo(-.45,-y0);s.quadraticCurveTo(-.62,-y0,-.70,-y0*.92);s.lineTo(-1.30,-y0*.92);s.quadraticCurveTo(-1.45,-y0*.9,-1.45,-y0*.5);s.lineTo(-1.45,y0*.5);s.quadraticCurveTo(-1.45,y0*.9,-1.30,y0*.92);s.lineTo(-.70,y0*.92);s.quadraticCurveTo(-.62,y0,-.45,y0);s.lineTo(.42,y0);s.lineTo(.42,.12);s.lineTo(.02,.12);s.lineTo(.02,-.12);s.lineTo(.42,-.12);s.closePath();return s};
 const A=o();const h=new THREE.Path();h.absellipse(HX,0,.27,.2,0,Math.PI*2);A.holes.push(h);const a=ext(A,.2,.025);a.translate(0,0,-TH_/2);const b=ext(o(),TH_-.18,.025);b.translate(0,0,-TH_/2+.18);
 const c=new THREE.SphereGeometry(1,22,12,0,Math.PI*2,0,Math.PI/2);c.rotateX(Math.PI/2);c.scale(.24,.175,.17);c.translate(HX,0,TH_/2-.01);
 let g=mergeGeometries([a,b,c].map(q=>{q=q.index?q.toNonIndexed():q;q.deleteAttribute('uv');return q}));if(mir){g.scale(-1,1,1);const p=g.attributes.position,n=g.attributes.normal;for(let i=0;i<p.count;i+=3)for(const A of[p,n])for(let k=0;k<3;k++){const t=A.array[(i+1)*3+k];A.array[(i+1)*3+k]=A.array[(i+2)*3+k];A.array[(i+2)*3+k]=t}}
 return g}
export const SL=[[-2.5,1.72],[-.4,1.80],[1.2,1.95],[2.8,2.45],[4.4,3.02],[5.3,3.10]]; // u, half width of slider outline
export const sw=u=>{let i=0;while(i<SL.length-2&&u>SL[i+1][0])i++;const a=SL[i],b=SL[i+1];return lerp(a[1],b[1],clamp((u-a[0])/(b[0]-a[0])))};
const FL=u=>5.3+.55*(1-u*u)*1.0; 
function plateShape(ins=0){const s=new THREE.Shape();const P=[];for(let k=0;k<=24;k++){const u=lerp(-2.5+ins,5.3-ins,k/24);P.push([sw(u)-ins,u])}for(let k=1;k<12;k++){const q=1-k/12*2;P.push([q*(3.1-ins),5.3-ins+.42*(1-q*q)])}for(let k=24;k>=0;k--){const u=lerp(-2.5+ins,5.3-ins,k/24);P.push([-(sw(u)-ins),u])}P.forEach((p,i)=>i?s.lineTo(...p):s.moveTo(...p));s.closePath();return s}
const flat=(g,y)=>{g.rotateX(Math.PI/2);g.translate(0,y,0);return g}; // shape (x,u)->(x,z), extrude goes down from y
function lip(side,y1,h){const s=new THREE.Shape();const P=[];for(let k=0;k<=24;k++){const u=lerp(-2.5,5.3,k/24);P.push([side*sw(u),u])}for(let k=24;k>=0;k--){const u=lerp(-2.5,5.3,k/24);P.push([side*(sw(u)-.26),u])}P.forEach((p,i)=>i?s.lineTo(...p):s.moveTo(...p));s.closePath();return flat(ext(s,h,.03),y1)}
const nu=q=>{q=q.index?q.toNonIndexed():q;q.deleteAttribute('uv');return q};
export function wedgeW(u){return clamp((u-2.55)/2.6)*.78}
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
 buildLock(scene);buildVault(scene);
 {const s=new THREE.ConeGeometry(1,1,4);s.rotateY(Math.PI/4);const pm=std('Bricks076A',{rep:9,color:0xffd58a});const g=new THREE.Group();for(const[x,z,r,h]of[[-17,-66,26,40],[17,-84,34,54],[-1,-56,9,12]]){const m=new THREE.Mesh(s,pm);m.scale.set(r,h,r);m.position.set(x,h/2+2,z);m.castShadow=true;g.add(m)}scene.add(g);G.pyr=g}
}
export function refresh(){L.forEach(m=>m.userData.up(true));for(const[m,I]of[[tufts,tuftI],[peb,pebI]]){const a=m.instanceMatrix.array;for(let i=0;i<I.length;i++){const[s,q,z]=I[i];a[i*16+12]=landX(s,q+EDGE,z)}m.instanceMatrix.needsUpdate=true}}
// ---------------- cutaway pin lock (section plane z=0, plug axis = x)
export const CY=4.2,R=2.2,SP=1.75,D=.62,BT=CY+R+4.3,HH=BT+.75,REST=-1.15,DL=1.75;
export const BITS=[-.2,.28,-.72,.12,-.45];const PC=[0xff4a36,0x2f8bff,0x35c65a,0xb35cff,0xffb01f];
export const W1=3.3,W5=5.3;
const wOf=n=>n==1?W1:W5;export const px=(n,i)=>(i-(n-1)/2)*SP;
export const HI=.5;
export function prof(n,u,cuts=9,bits=BITS){if(u<0)return -9;let h=Math.min(HI,-1.25+u*1.25);for(let i=0;i<n;i++){const k=n-1-i;if(k>=cuts)continue;const d=Math.abs(u-(px(n,i)+wOf(n)-.5));h=Math.min(h,bits[i]+Math.max(0,d-.24)*1.25)}return h}
export const keyLen=n=>2*wOf(n)+.35;
function keyGeo(n,cuts,bits){const s=new THREE.Shape();const Lk=keyLen(n);s.moveTo(0,-1.7);s.lineTo(0,-1.25);for(let u=.03;u<Lk;u+=.03)s.lineTo(u,prof(n,u,cuts,bits));s.lineTo(Lk,HI);s.lineTo(Lk,1.0);s.lineTo(Lk+.5,1.0);s.lineTo(Lk+.5,.45);const c=Lk+2.7,cy=-.6,r=2.35;const a0=Math.asin((.45-cy)/r);for(let k=0;k<=40;k++){const a=Math.PI-a0-(2*Math.PI-2*a0)*k/40;s.lineTo(c+Math.cos(a)*r,cy+Math.sin(a)*r)}s.lineTo(Lk+.5,-1.65);s.lineTo(Lk+.5,-2.2);s.lineTo(Lk,-2.2);s.lineTo(Lk,-1.7);s.closePath();const h=new THREE.Path();h.absellipse(c+.7,cy,.75,.75,0,6.2832);s.holes.push(h);const g=ext(s,.42,.05);g.translate(0,0,-.21);return nu(g)}
function pinGeo(L){const p=[[0,0],[.17,.02],[.5,.42],[.5,L-.05],[.45,L],[0,L]].map(a=>new THREE.Vector2(...a));const g=new THREE.LatheGeometry(p,28);return nu(g)}
const box=(x0,x1,y0,y1,z0,z1,bv=.05)=>{const g=ext(rr(x1-x0,y1-y0,.04),z1-z0,bv);g.translate((x0+x1)/2,(y0+y1)/2,z0);return nu(g)};
export const LK={};
function buildLock(scene){const mm=(g,m,p)=>{const q=new THREE.Mesh(g,m);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;p.add(q);return q};
 const hm=metal(0x5f7fae,.42,'hs',''),cut=patch(new THREE.MeshStandardMaterial({color:0xd9dde2,metalness:.55,roughness:.5,side:THREE.DoubleSide}),{key:'cutf'}),pm=metal(0xffb845,.36,'pg',''),pc=patch(new THREE.MeshStandardMaterial({color:0xffcf73,metalness:.5,roughness:.45,side:THREE.DoubleSide}),{key:'cutp'});
 for(const n of[1,5]){const W=wOf(n);const g=new THREE.Group();scene.add(g);G['lock'+n]=g;const o=LK[n]={g,n,W};
  // front section layer
  const up=new THREE.Shape();up.moveTo(-W,CY+R);for(let i=0;i<n;i++){const x=px(n,i);up.lineTo(x-.56,CY+R);up.lineTo(x-.56,BT);up.lineTo(x+.56,BT);up.lineTo(x+.56,CY+R)}up.lineTo(W,CY+R);up.lineTo(W,HH);up.lineTo(-W,HH);up.closePath();const a=ext(up,D,.02);a.translate(0,0,-D);mm(mergeGeometries([nu(a),box(-W,W,.3,CY-R,-D,0,.02)]),cut,g);
  const bk=new THREE.Shape();bk.moveTo(D,.3);bk.lineTo(D,CY-R*.96);for(let k=0;k<=24;k++){const q=-1.285+2.57*k/24;bk.lineTo(Math.cos(q)*(R+.02),CY+Math.sin(q)*(R+.02))}bk.lineTo(D,HH);bk.lineTo(3.3,HH);bk.lineTo(3.3,.3);bk.closePath();const b=ext(bk,2*W,.0);b.rotateY(Math.PI/2);b.translate(-W,0,0); // shape x -> -z
  mm(nu(b),hm,g);
  // plug
  const P=o.plug=new THREE.Group();P.position.y=CY;g.add(P);const Y=R*.955,xl=-W+.35;const s=new THREE.Shape();s.moveTo(-W,-Y);s.lineTo(W,-Y);s.lineTo(W,-1.8);s.lineTo(xl,-1.8);s.lineTo(xl,.64);for(let i=0;i<n;i++){const x=px(n,i);s.lineTo(x-.56,.64);s.lineTo(x-.56,Y);if(i==0){}s.lineTo(x-.56,Y);s.lineTo(x-.56,Y);s.lineTo(x+.56,Y);s.lineTo(x+.56,.64)}s.closePath();
  // body = solid strips between slots
  const parts=[box(-W,W,-Y,-1.8,-D,0,.015),box(-W,xl,-1.8,.64,-D,0,.0)];let x0=-W;for(let i=0;i<=n;i++){const x1=i<n?px(n,i)-.56:W;parts.push(box(x0,x1,.64,Y,-D,0,.015));if(i<n)x0=px(n,i)+.56}mm(mergeGeometries(parts),pc,P);
  const cs=new THREE.Shape();for(let k=0;k<=40;k++){const q=-1.285+2.57*k/40;k?cs.lineTo(Math.cos(q)*R*.995,Math.sin(q)*R*.995):cs.moveTo(Math.cos(q)*R*.995,Math.sin(q)*R*.995)}cs.closePath();const c=ext(cs,2*W+.02,0);c.rotateY(Math.PI/2);c.translate(-W-.01,0,0);mm(nu(c),pm,P);
  // left cam + bolt
  const cam=new THREE.CylinderGeometry(R*1.0,R*1.0,.5,40);cam.rotateZ(Math.PI/2);cam.translate(-W-.3,0,0);const lug=new THREE.CylinderGeometry(.36,.36,.9,20);lug.rotateZ(Math.PI/2);lug.translate(-W-.8,1.35,.3);mm(mergeGeometries([cam,lug].map(nu)),pm,P);
  o.bolt=mm(nu(ext(rr(5.2,1.5,.2),1.5,.12)),G.st,g);o.frame=mm(mergeGeometries([box(-W-7.2,-W-3.4,.3,CY-.85,-1.6,1.6),box(-W-7.2,-W-3.4,CY+.85,HH-2,-1.6,1.6),box(-W-7.2,-W-6.6,CY-.85,CY+.85,-1.6,1.6)].map(q=>boxUV(q,.3))),std('Rock051',{color:0xe6d6bd}),g);
  // knob on the right for the single one
  if(n==1){const w=new THREE.CylinderGeometry(.35,.35,1.5,20);w.rotateZ(Math.PI/2);w.translate(W+.7,0,0);const t=new THREE.TorusGeometry(2.0,.26,12,40);t.rotateY(Math.PI/2);t.translate(W+1.4,0,0);const sp=[0,1,2].map(k=>{const q=new THREE.CylinderGeometry(.16,.16,4,10);q.rotateX(k*Math.PI/3);q.translate(W+1.4,0,0);return q});o.wheel=mm(mergeGeometries([w,t,...sp].map(nu)),metal(0xff5a3a,.35,'wh',''),P);o.wheel.material.metalness=.5}
  o.pins=[];o.drv=[];o.spr=[];const hx=[];for(let k=0;k<=150;k++){const q=k/150;hx.push(V(Math.cos(q*6.2832*7)*.36,q,Math.sin(q*6.2832*7)*.36))}
  for(let i=0;i<n;i++){const col=n==1?0xff4a36:PC[i];const len=n==1?2.4:R-BITS[i];const m=patch(new THREE.MeshStandardMaterial({color:col,metalness:.35,roughness:.3,envMapIntensity:1.3}),{key:'pin'});const p=mm(pinGeo(len),m,P);p.userData.L=len;o.pins.push(p);
   const dm=patch(new THREE.MeshStandardMaterial({color:0xe9edf2,metalness:.75,roughness:.28,envMapIntensity:1.8}),{key:'drv'});const dg=new THREE.CylinderGeometry(.5,.5,DL,28);dg.translate(0,DL/2,0);o.drv.push(mm(nu(dg),dm,g));
   const sg=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(hx),220,.05,7);o.spr.push(mm(sg,G.st,g))}
  o.line=mm(new THREE.BoxGeometry(2*W+.5,.09,.05),new THREE.MeshBasicMaterial({color:0x31e0ff}),g);o.line.position.set(0,CY+R,.62);o.line.castShadow=false}
 const KM=metal(0xffc53d,.33,'km','');KM.metalness=.55;G.keys=[0,1,2,3,4,5].map(c=>mm(keyGeo(5,c,BITS),KM,scene));G.key=G.keys[5];
 LK.bad=BITS.map((v,i)=>i==2?.30:v);G.bad=mm(keyGeo(5,9,LK.bad),metal(0xff5040,.34,'bk',''),scene);G.keyIdx=0;
 {const c=new THREE.CatmullRomCurve3([V(-.15,.35,0),V(0,-.1,0),V(.3,-.35,0),V(1.4,-.45,0),V(5,-.5,0),V(9,-.45,0),V(10.6,-.2,0)]);G.wire=mm(new THREE.TubeGeometry(c,60,.12,8),G.st,scene)}
 G.grind=mm((()=>{const g=new THREE.CylinderGeometry(1.5,1.5,.34,48);g.rotateX(Math.PI/2);const h=new THREE.CylinderGeometry(.42,.42,.6,24);h.rotateX(Math.PI/2);const rg=new THREE.TorusGeometry(1.0,.07,8,40);rg.translate(0,0,.17);const br_=[0,1,2,3].map(k=>{const q=new THREE.BoxGeometry(.12,2.6,.40);q.rotateZ(k*Math.PI/4);return q});return mergeGeometries([g,h,rg,...br_].map(nu))})(),metal(0xa9b2bb,.62,'gr',''),scene);
}
// n lock, tipX = key tip x or null, o:{rot,lift[],bits,cuts,solid,drop}
export function lock(n,o={}){const l=LK[n];l.g.visible=true;const rot=o.rot||0;l.plug.rotation.x=rot;l.bolt.position.set(-l.W-3.3+(rot/1.25)*2.3+(o.bolt||0),CY,-.75);const bad=o.bits||BITS;const res=[];
 for(let i=0;i<n;i++){const p=l.pins[i],d=l.drv[i],s=l.spr[i];const x=px(n,i);let b=REST;if(o.tip!=null){const u=x-o.tip;if(u>0&&u<keyLen(n))b=Math.max(b,prof(n,u,9,bad))}b+=(o.lift?.[i]||0);const top=b+p.userData.L;const dy=o.drop?.[i]||0;p.visible=o.pins?.[i]!==false;d.visible=p.visible;s.visible=p.visible&&!o.nospring;p.position.set(x,b+dy,0);
  const ty=Math.abs(rot)>.12?R:top;d.position.set(x,CY+ty+dy+(o.sep||0),0);const y0=CY+ty+DL+(o.sep||0);s.position.set(x,y0,0);s.scale.set(1,Math.max(.1,BT-y0),1);res.push(top)}
 l.line.visible=!!o.line;if(l.wheel)l.wheel.visible=o.wheel!==false;return res}
export const BK={};
// ---------------- vault + pudding
function buildVault(scene){const mm=(g,m,p)=>{const q=new THREE.Mesh(g,m);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;p.add(q);return q};
 const items=[];const r=rng(5);const add=(x,y,z,sx,sy,sz)=>items.push({p:V(x,y,z),s:V(sx-.05,sy-.04,sz-.05),c:.82+r()*.3,o:clamp(y/9.5+(r()-.5)*.1)});
 for(let k=0;k<9;k++){const y=.75+k*1;const off=(k%2)*.6;
  for(let x=-5.4+off*.5;x<5.6;x+=1.8){const front=Math.abs(x)<3.7&&y<7.6;if(!front)add(clamp(x,-4.95,4.95),y,0,1.8,1,1.2);add(x,y,-8.4,1.8,1,1.0)}
  for(let z=-1.4-off;z>-8.2;z-=1.8){add(-5.2,y,z,1.1,1,1.8);add(5.2,y,z,1.1,1,1.8)}}
 for(let z=.1;z>-9;z-=1.3)for(let x=-5;x<=5;x+=2)add(x,9.6,z,2,.7,1.3);
 G.wall=new Inst(scene,blockGeo(3,1,1,1,.06,.012),std('Rock051',{color:0xffffff}),items);
 {const q=mm(mergeGeometries([box(-5.6,5.6,.3,9.3,-9.3,-8.75),box(-5.95,-5.6,.3,9.3,-8.8,-.6),box(5.6,5.95,.3,9.3,-8.8,-.6)]),std('Rock051',{color:0x8a7a66}),scene);G.back=q}
 const PL=new THREE.PointLight(0xffd9a0,0,16,1.2);PL.position.set(0,7.2,-2.6);scene.add(PL);G.PL={l:PL};
 const wood=std('Planks012',{color:0xffe0b0,rep:.8}),iron=metal(0x7c8794,.4,'ir','');G.wood=wood;
 const d=new THREE.Group();scene.add(d);d.position.set(-3.55,0,.35);G.door=d;const pl=[];for(let i=0;i<6;i++)pl.push(boxUV(box(.03+i*1.18,1.16+i*1.18,.45,7.55,-.25,.25,.05),.35));mm(mergeGeometries(pl),wood,d);mm(boxUV(box(.03,7.06,.5,7.5,-.31,-.24),.35),wood,d);
 const st=[];for(const y of[1.4,6.6])st.push(box(-.1,6.6,y-.3,y+.3,-.32,.36,.04));for(const y of[1.4,6.6])for(let i=0;i<6;i++){const s=new THREE.SphereGeometry(.13,12,8);s.translate(.6+i*1.18,y,.38);st.push(nu(s))}mm(mergeGeometries(st),iron,d);
 // simple bar set
 const bg=G.barset=new THREE.Group();d.add(bg);const bb=[];for(const x of[1.1,5.6])bb.push(box(x-.25,x+.25,3.3,4.9,.25,1.15,.05));mm(mergeGeometries(bb),iron,bg);G.bar=mm(boxUV(box(-1.0,8.6,3.75,4.45,.42,1.0,.06),.35),std('Wood049',{color:0xf0c890}),bg);
 G.hold=mm(mergeGeometries([box(4.0,4.6,3.3,4.9,.25,1.15,.05)]),iron,scene);G.hold.position.set(0,0,.35);
 // lock set on door face
 const ls=G.lset=new THREE.Group();d.add(ls);ls.position.set(4.3,4.1,.3);const cyl=(r1,h,z)=>{const g=new THREE.CylinderGeometry(r1,r1,h,48);g.rotateX(Math.PI/2);g.translate(0,0,z);return nu(g)};mm(cyl(1.75,.5,.2),iron,ls);const pg=new THREE.Group();ls.add(pg);G.face=pg;mm(cyl(1.15,.62,.25),G.br,pg);const sl=box(-.16,.16,-.75,.75,.5,.58,.0);const bm=new THREE.MeshBasicMaterial({color:0x140d06});mm(sl,bm,pg);
 G.dbolt=mm(box(0,2.6,-.42,.42,.0,.34,.06),G.st,ls);
 // key along -z: tip toward the door
 const kg=keyGeo(5,5,BITS);kg.rotateY(-Math.PI/2);kg.scale(.34,.34,.34);kg.translate(0,.2,0);G.fkey=mm(kg,G.key.material,pg);
 // pudding
 const pu=new THREE.Group();scene.add(pu);G.pud=pu;const La=(p,m)=>mm(nu(new THREE.LatheGeometry(p.map(a=>new THREE.Vector2(...a)),64)),m,pu);const ph=(c,r_,k)=>patch(new THREE.MeshPhysicalMaterial({color:c,roughness:r_,clearcoat:.8,clearcoatRoughness:.15}),{key:'pd'+k,end:'outgoingLight+=diffuseColor.rgb*.10;'});
 La([[0,0],[1.55,0],[1.62,.08],[1.60,.25],[1.24,1.65],[1.12,1.8],[0,1.82]],ph(0xffc23e,.35,'y'));La([[1.2,1.44],[1.33,1.43],[1.33,1.52],[1.27,1.72],[1.15,1.86],[1.0,1.90],[0,1.90]],ph(0x5a1f08,.12,'c'));La([[0,-.02],[1.5,-.02],[2.1,.10],[2.25,.22],[2.27,.17],[2.1,-.02],[1.4,-.12],[0,-.12]],ph(0xf4f6fa,.2,'w'));
 for(let i=0;i<7;i++){const a=i/7*6.283+.3,l=.2+.35*((i*37%10)/10);const s=new THREE.SphereGeometry(.13,14,10);s.scale(1.15,1+l*3.2,.75);s.translate(0,0,0);const q=mm(s,pu.children[1].material,pu);const h=1.52-.13*(1+l*3.2)+.06;const rad=1.60-(h-.25)*.257;q.position.set(Math.sin(a)*(rad+.0),h,Math.cos(a)*(rad+.0));q.rotation.y=a}
 {const c=new THREE.SphereGeometry(.27,24,16);const q=mm(c,ph(0xe0142c,.12,'r'),pu);q.position.y=2.05;const w=mm(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(0,2.28,0),V(.06,2.6,0),V(.25,2.85,0)]),10,.03,6),iron,pu)}
 {const g=new THREE.CylinderGeometry(1.25,1.45,1.6,40);g.translate(0,.8,0);const q=mm(g,std('Rock051',{color:0xfff0d8,rep:2}),pu);q.position.y=-1.72;G.ped=q}
}
