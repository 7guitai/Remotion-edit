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
 buildMac(scene);
}
export function refresh(){L.forEach(m=>m.userData.up(true));for(const[m,I]of[[tufts,tuftI],[peb,pebI]]){const a=m.instanceMatrix.array;for(let i=0;i<I.length;i++){const[s,q,z]=I[i];a[i*16+12]=landX(s,q+EDGE,z)}m.instanceMatrix.needsUpdate=true}}

// ---------------- pencil parts
const mm=(g,m,p)=>{const q=new THREE.Mesh(g,m);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;p.add(q);return q};
const lathe=(P,seg=72,a=0,l=Math.PI*2)=>new THREE.LatheGeometry(P.map(p=>new THREE.Vector2(...p)),seg,a,l);
const paint=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');f(g,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;t.userData={c,g};return t};
export const phy=(c,r,k,o={})=>patch(new THREE.MeshPhysicalMaterial({color:c,roughness:r,clearcoat:.5,clearcoatRoughness:.25,side:THREE.DoubleSide,...o}),{key:'ph'+k,end:'outgoingLight+=diffuseColor.rgb*.07;'});
const grp=(scene)=>{const g=new THREE.Group();scene.add(g);return g};
// ---------------- macaroni: everything soft or turned is a "sweep": annular sectors carried along a centre line
// o.sec [[a0,a1]..], o.f(u)->{x,y,z,th,ri,ro} (th = tilt of the section in the xy plane)
const NS=44,NC=30;
export function sweep(geo,sec,f,ns=NS){const pos=[],ix=[];const P=[...Array(ns+1)].map((_,i)=>{const p=f(i/ns);p.z=p.z||0;p.c=Math.cos(p.th||0);p.s=Math.sin(p.th||0);return p});const V3=(p,r,a)=>{const x=Math.cos(a)*r,z=Math.sin(a)*r;pos.push(p.x+x*p.c,p.y+x*p.s,p.z+z)};let b=0;const grid=(n,m,flip)=>{for(let i=0;i<n;i++)for(let j=0;j<m;j++){const a=b+i*(m+1)+j;flip?ix.push(a,a+m+1,a+1,a+1,a+m+1,a+m+2):ix.push(a,a+1,a+m+1,a+1,a+m+2,a+m+1)}b+=(n+1)*(m+1)};
 for(const S0 of sec){const S=typeof S0=='function'?S0:()=>S0;for(const k of['ro','ri']){P.forEach((p,i)=>{const[a0,a1]=S(i/ns);for(let j=0;j<=NC;j++)V3(p,Math.max(p[k],.001),lerp(a0,a1,j/NC))});grid(ns,NC,k=='ro')}
  for(const e of[0,1]){P.forEach((p,i)=>{const a=S(i/ns)[e];V3(p,Math.max(p.ri,.001),a);V3(p,p.ro,a)});grid(ns,1,e==1)}
  for(const e of[0,1]){const p=P[e?ns:0],[a0,a1]=S(e);for(let j=0;j<=NC;j++){V3(p,Math.max(p.ri,.001),lerp(a0,a1,j/NC));V3(p,p.ro,lerp(a0,a1,j/NC))}grid(NC,1,e==0)}}
 if(!geo.attributes.position||geo.attributes.position.count!=pos.length/3){geo.setAttribute('position',new THREE.BufferAttribute(new Float32Array(pos),3));geo.setIndex(ix)}else{geo.attributes.position.array.set(pos);geo.attributes.position.needsUpdate=true}geo.computeVertexNormals();return geo}
export const HALF=[Math.PI,Math.PI*2],FULL=[0,Math.PI*2];
// ---------------- 金太郎飴. Everything lives in a unit disc (front face z=0, body towards -z, length 1)
export const DRY={value:new THREE.Vector4(9,9,9,9)};
export const XW=13,ZB_=-3,ZF=1.6,TB=1.17,SB=3.17,WL=7.27,TH=1.8; // diorama: half width, back, front, trench floor, sea bed, water level, tube height
const bx=(w,h,d,x=0,y=0,z=0)=>{const g=new THREE.BoxGeometry(w,h,d);g.translate(x,y,z);return g};
function buildMac(scene){
 const red=phy(0xe5301f,.35,'rl'),yel=phy(0xffb61e,.35,'cl'),wht=phy(0xf4f6f8,.35,'cw'),blk=phy(0x17191d,.55,'bk',{clearcoat:.2}),blu=phy(0x2f7de0,.3,'bu');
 const con=patch(new THREE.MeshStandardMaterial({color:0xd5d8da,roughness:.8,envMapIntensity:1.1}),{key:'con',end:'outgoingLight+=diffuseColor.rgb*.10;'}),road=patch(new THREE.MeshStandardMaterial({color:0x3c4148,roughness:.8}),{key:'rd'}),lit=new THREE.MeshBasicMaterial({color:new THREE.Color(3,2.6,1.6)}),dash=new THREE.MeshBasicMaterial({color:0xffffff});
 // sea bed: unit boxes (x 0..1, y 0..1, z 0..1) stretched by main.js
 const sm=std('Ground048',{color:0xffe2b8});sm.color.setRGB(1.75,1.4,1.0);const ub=()=>bx(1,1,1,.5,.5,.5);
 const soil=()=>{const m=mm(ub(),sm.clone(),scene);m.material.onBeforeCompile=sm.onBeforeCompile;m.material.customProgramCacheKey=sm.customProgramCacheKey;m.userData.box=(x0,x1,y0,y1,z0,z1)=>{m.visible=x1-x0>.01&&y1-y0>.01;m.position.set(x0,y0,z0);m.scale.set(x1-x0,y1-y0,z1-z0);const p=m.geometry.attributes.position,n=m.geometry.attributes.normal,u=m.geometry.attributes.uv,k=.22;for(let i=0;i<p.count;i++){const X=lerp(x0,x1,p.getX(i)),Y=lerp(y0,y1,p.getY(i)),Z=lerp(z0,z1,p.getZ(i));Math.abs(n.getX(i))>.5?u.setXY(i,Z*k,Y*k):Math.abs(n.getY(i))>.5?u.setXY(i,X*k,Z*k):u.setXY(i,X*k,Y*k)}u.needsUpdate=true};return m};
 for(const k of['s0','s1','s2','s3','s4','s5'])G[k]=soil();
 const wm=k=>patch(new THREE.MeshPhysicalMaterial({color:0x46bdec,roughness:.08,transparent:true,opacity:.34,depthWrite:false,clearcoat:1}),{key:'wt'+k,uniforms:{uDry:DRY},head:'uniform vec4 uDry;',map:k?'':'if(vWP.z>1.55&&vWP.x>uDry.x&&vWP.x<uDry.y&&vWP.y>uDry.z&&vWP.y<uDry.w)discard;'});
 for(const[k,q]of[['sea',0],['wb',1],['wc',2]]){const m=G[k]=mm(ub(),wm(q),scene);m.castShadow=false;m.renderOrder=3+q;m.userData.box=(x0,x1,y0,y1,z0,z1,c=0x46bdec,o=.34)=>{m.visible=y1-y0>.01;m.position.set(x0,y0,z0);m.scale.set(x1-x0,y1-y0,z1-z0);m.material.color.set(c);m.material.opacity=o}}
 // tube elements, front wall removed; origin = middle of the underside, length 4
 for(let i=0;i<7;i++){const g=G['sg'+i]=grp(scene);const P={};const pt=(k,geo,m)=>{const q=P[k]=P[k]||grp(g);mm(geo,m,q);return q};
  pt('bot',bx(4,.25,2.4,0,.125,0),con);pt('back',bx(4,1.32,.22,0,.9,-1.09),con);pt('top',bx(4,.25,2.4,0,1.675,0),con);pt('road',bx(3.99,.03,1.9,0,.265,.12),road);for(let k=0;k<4;k++)pt('road',bx(.5,.012,.07,-1.5+k,.287,.2),dash);for(let k=0;k<3;k++)pt('lamp',bx(.7,.05,.22,-1.33+k*1.33,1.53,-.2),lit);
  for(const[k,x]of[['cl',-1.92],['cr',1.92]]){pt(k,bx(.14,1.30,2.2,x,.9,.08),red);for(const y of[.55,1.25])pt(k,bx(.2,.1,2.2,x,y,.08),yel)}
  const F=(k,x)=>{for(const[y,h,z,d]of[[.08,.3,0,2.6],[1.74,.3,0,2.6],[.9,1.9,-1.16,.3]])pt(k,bx(.34,h,d,x+.04,y,z),blk)};F('rb',2.12);g.userData=P}
 // cars
 const car=(m,open)=>{const g=grp(scene);const gl=phy(0x9fd3ee,.1,'tg');const s=new THREE.Shape();const P=open?[[-.75,.14],[.75,.14],[.75,.40],[.3,.47],[-.75,.47]]:[[-.75,.14],[.75,.14],[.75,.42],[.42,.5],[.22,.84],[-.5,.84],[-.68,.5],[-.75,.48]];P.forEach((p,i)=>i?s.lineTo(...p):s.moveTo(...p));s.closePath();const e=ext(s,.72,.04);e.translate(0,0,-.36);mm(e,m,g);if(open){mm(bx(1.44,.16,.74,0,.09,0),m,g);const w=mm(bx(.05,.32,.66,.32,.6,0),gl,g);w.rotation.z=.0}else{mm(bx(.62,.24,.74,-.14,.66,0),gl,g)}for(const x of[-.45,.45])for(const z of[.34,-.34]){const w=new THREE.CylinderGeometry(.16,.16,.12,22);w.rotateX(Math.PI/2);w.translate(x,.16,z);mm(w,blk,g)}return g};
 [red,blu,yel,wht].forEach((m,i)=>G['car'+i]=car(m));G.cvt=car(yel,true);
 // tug boat, bow +x, origin at the water line
 {const g=G.tug=grp(scene);const s=new THREE.Shape();s.moveTo(-1.3,.45);s.lineTo(-1.2,-.5);s.lineTo(.9,-.5);s.quadraticCurveTo(1.4,-.2,1.6,.75);s.lineTo(.6,.5);s.closePath();const e=ext(s,1.2,.08);e.translate(0,0,-.6);mm(e,red,g);mm(bx(1.1,.75,.85,.05,.85,0),wht,g);mm(bx(.8,.4,.75,.15,1.4,0),wht,g);mm(bx(.84,.18,.77,.17,1.42,0),phy(0x24303c,.1,'dk'),g);const f=new THREE.CylinderGeometry(.2,.22,.8,24);f.translate(-.55,1.5,0);mm(f,yel,g);mm(bx(2.6,.14,1.34,.0,.42,0),wht,g)}
 // barge and clamshell bucket (hinge at the origin)
 {const g=G.brg=grp(scene);mm(bx(3.4,.6,1.8,0,.05,-.2),yel,g);mm(bx(.9,.9,.9,-1.1,.8,-.3),wht,g);const a=mm(bx(2.6,.16,.16,1.3,0,0),red,g);a.position.set(-.7,.6,-.2);a.rotation.z=.8}
 {const g=G.bkt=grp(scene);for(const k of[1,-1]){const q=grp(g);const s=new THREE.Shape();s.moveTo(0,0);s.lineTo(k*.85,-.35);s.quadraticCurveTo(k*.8,-1.05,0,-1.15);s.closePath();const e=ext(s,1.1,.04);e.translate(0,0,-.55);mm(e,yel,q);g.userData[k]=q}mm(bx(.5,.3,.5,0,.12,0),red,g);mm(bx(.05,8,.05,0,4.2,0),blk,g)}
 // arrows pointing -x
 for(let i=0;i<4;i++){const s=new THREE.Shape();[[-1,0],[-.3,.55],[-.3,.22],[.9,.22],[.9,-.22],[-.3,-.22],[-.3,-.55]].forEach((p,j)=>j?s.lineTo(...p):s.moveTo(...p));s.closePath();const e=ext(s,.3,.05);e.translate(0,0,-.15);G['ar'+i]=mm(e,new THREE.MeshBasicMaterial({color:new THREE.Color(.15,1.5,2.3)}),scene)}
 for(let i=0;i<5;i++){const g=G['fi'+i]=grp(scene);const m=[phy(0xff8a1e,.35,'f0'),phy(0xffd028,.35,'f1'),phy(0xff6fa0,.35,'f2')][i%3];const b=new THREE.SphereGeometry(.42,24,18);b.scale(1,.62,.34);mm(b,m,g);const tl=G['ft'+i]=new THREE.Group();g.add(tl);tl.position.x=-.36;const s=new THREE.Shape();s.moveTo(0,0);s.lineTo(-.34,.27);s.lineTo(-.25,0);s.lineTo(-.34,-.27);s.closePath();const e=ext(s,.06,.01);e.translate(0,0,-.03);mm(e,m,tl);for(const z of[.115,-.115]){const w=new THREE.SphereGeometry(.075,12,10);w.translate(.22,.07,z);mm(w,wht,g);const p=new THREE.SphereGeometry(.04,10,8);p.translate(.25,.07,z*1.45);mm(p,blk,g)}}
 // dry dock
 {const g=G.dock=grp(scene);const con=patch(new THREE.MeshStandardMaterial({color:0x7f8d9c,roughness:.85}),{key:'dkc'});mm(bx(7.4,.3,5.2,0,.15,-.4),con,g);mm(bx(7.4,4.6,.35,0,2.3,-2.85),con,g);for(const x of[-3.55,3.55])mm(bx(.35,4.6,4.8,x,2.3,-.45),con,g);for(let i=0;i<9;i++)mm(bx(.45,.12,.37,-3.2+i*.8,4.66,-2.85),i%2?yel:blk,g)}
 for(let i=0;i<5;i++)G['rp'+i]=mm(new THREE.CylinderGeometry(1,1,1,10),blk,scene);
 {const c=new THREE.CylinderGeometry(.16,.16,7,24);c.translate(0,3.5,0);G.pip=mm(c,yel,scene)}
 G.lmp=new THREE.InstancedMesh(rockGeo(47,.75,2),sm,170);G.lmp.castShadow=G.lmp.receiveShadow=true;G.lmp.frustumCulled=false;scene.add(G.lmp);
 {const g=G.drl=grp(scene);const c=new THREE.ConeGeometry(.55,1.5,30);c.rotateZ(-Math.PI/2);c.translate(1.3,0,0);mm(c,G.st,g);const b=new THREE.CylinderGeometry(.62,.62,1.6,30);b.rotateZ(Math.PI/2);b.translate(-.2,0,0);mm(b,red,g)}
}
