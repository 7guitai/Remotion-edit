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
 buildShp(scene);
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
// ---------------- lying bottle: y = axis, 0 = bottom, BLN = mouth
export const BLN=10.6,BRD=2.35,NKD=.86;
export const brad=y=>{const u=clamp((y-6.6)/1.9);const w=u*u*(3-2*u);let r=lerp(BRD,NKD,w);if(y<.5){const q=1-y/.5;r=BRD-.5*(1-Math.sqrt(1-q*q))}if(y>9.9)r+=.16*ss(9.9,10.0,y)*(1-ss(10.5,10.6,y)*.5);return r};
export function shell(g,k,p){const y0=p.cut||0,N=90,NA=90;const P=[];if(!p.cut){for(let i=0;i<8;i++)P.push([(BRD-.5)*i/8,.45*(1-(i/8)**2)])}for(let i=0;i<=N;i++){const y=lerp(y0,BLN,i/N);P.push([brad(y),y])}const L=new THREE.LatheGeometry(P.map(q=>new THREE.Vector2(q[0]*k,q[1])),NA);g.setAttribute('position',L.attributes.position);g.setAttribute('normal',L.attributes.normal);g.setIndex(L.index);return g}
function buildShp(scene){
 const wood=std('Planks012',{color:0xffe2c0});wood.color.setRGB(1.5,1.05,.7);const dk=phy(0x6b3b1c,.5,'dk'),wh=phy(0xfffaf0,.75,'sl',{clearcoat:0}),red=phy(0xe5301f,.35,'rl'),gold=phy(0xffc02e,.3,'go',{clearcoat:1});
 const rig=G.rig=grp(scene);
 // ship: x forward (bow), y up, deck at y=0, group origin = deck level amidships
 {const g=G.shp=grp(rig);const pos=[],ix=[],uv=[];const NX=40,NA=16,W=.5,H=.62;for(let i=0;i<=NX;i++){const u=i/NX,x=lerp(-2.1,2.2,u);const w=W*Math.pow(Math.sin(Math.PI*clamp(.16+.84*u)),.55)*(u>.985?.3:1);const sh=.26*Math.pow(Math.abs(u-.45)*2,2.2);const h=H*(1-.35*Math.pow(clamp((u-.75)/.25),2));for(let j=0;j<=NA;j++){const a=Math.PI*j/NA;pos.push(x+ (j/NA-.5)*0,sh-h*Math.pow(Math.sin(a),.75)+(0),-w*Math.cos(a));uv.push(x*.35,j/NA*.8);if(i<NX&&j<NA){const q=i*(NA+1)+j;ix.push(q,q+NA+1,q+1,q+1,q+NA+1,q+NA+2)}}}
  const hg=new THREE.BufferGeometry();hg.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));hg.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));hg.setIndex(ix);hg.computeVertexNormals();const hm=patch(new THREE.MeshPhysicalMaterial({color:0x9a4a20,roughness:.45,clearcoat:.5,side:THREE.DoubleSide}),{key:'hul',end:'outgoingLight+=diffuseColor.rgb*.10;'});mm(hg,hm,g);
  // deck
  const dp=[],di=[];for(let i=0;i<=NX;i++){const p0=i*(NA+1)*3,p1=(i*(NA+1)+NA)*3;dp.push(pos[p0],pos[p0+1]-.10,pos[p0+2]*.96,pos[p1],pos[p1+1]-.10,pos[p1+2]*.96);if(i<NX){const q=i*2;di.push(q,q+1,q+2,q+1,q+3,q+2)}}const dg=new THREE.BufferGeometry();dg.setAttribute('position',new THREE.Float32BufferAttribute(dp,3));dg.setIndex(di);dg.computeVertexNormals();mm(dg,phy(0xe0b070,.6,'dc'),g);
  // gold rails
  for(const s of[0,NA]){const P=[];for(let i=0;i<=NX;i++){const p=(i*(NA+1)+s)*3;P.push(V(pos[p],pos[p+1]+.02,pos[p+2]))}mm(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P),60,.035,8),gold,g)}
  const cb=mm(new THREE.BoxGeometry(.6,.3,.6),dk,g);cb.position.set(-1.65,.22,0);
  const bs=mm(new THREE.CylinderGeometry(.03,.055,1.3,12),dk,g);bs.position.set(2.65,.38,0);bs.rotation.z=-Math.PI/2+.30;
  // masts: hinge at the foot, fold aft
  G.mst=[-1.1,.05,1.2].map((x,i)=>{const q=grp(g);const h=[2.0,2.45,2.05][i];q.position.set(x,.06,0);q.userData.h=h;const c=new THREE.CylinderGeometry(.035,.06,h,12);c.translate(0,h/2,0);mm(c,dk,q);const sl=grp(q);q.userData.s=sl;[[.42,.62,.86],[1.12,.6,.74],[1.72,.42,.58]].forEach(([y,hh,w])=>{const k=h/2.45;y*=k;hh*=k;const yd=new THREE.CylinderGeometry(.025,.025,w*2,8);yd.rotateX(Math.PI/2);yd.translate(.05,y+hh,0);mm(yd,dk,sl);const g0=new THREE.PlaneGeometry(w*1.9,hh,14,8);const p=g0.attributes.position;for(let j=0;j<p.count;j++){const a=p.getX(j)/(w*.95),b=p.getY(j)/hh;p.setXYZ(j,.06+.22*(1-a*a)*(1-Math.pow(b*2,2)*.7),y+hh/2+p.getY(j),p.getX(j)*(1-.10*(.5-b)))}g0.computeVertexNormals();mm(g0,wh,sl)});const f=new THREE.PlaneGeometry(.42,.2);f.translate(-.22,h+.05,0);mm(f,red,sl);const hn=mm(new THREE.SphereGeometry(.10,16,12),gold,q);return q})}
 // threads
 const tm=G.thm=patch(new THREE.MeshPhysicalMaterial({color:0xff2f2f,roughness:.5}),{key:'thm',end:'outgoingLight+=vec3(.75,.08,.08);'});G.rod=[...Array(14)].map((_,i)=>{const c=new THREE.CylinderGeometry(1,1,1,8);const m=mm(c,tm,scene);G['rd'+i]=m;return m});
 // clay sea, x along the axis
 {const g=new THREE.PlaneGeometry(1,1,70,24);G.sea=mm(g,phy(0x1f86d6,.38,'sea',{clearcoat:.7}),rig);G.seb=mm(new THREE.PlaneGeometry(1,1,70,24),phy(0x1668b4,.5,'seb'),rig)}
 // bottom piece cut off, cork, ring gauge, tools
 {const P=[];for(let i=0;i<8;i++)P.push([(BRD-.5)*i/8,.45*(1-(i/8)**2)]);for(let i=0;i<=16;i++){const y=1.5*i/16;P.push([brad(y),y])}const g=G.bot=grp(rig);const q=mm(lathe(P,72),phy(0x9fd6ea,.06,'bt',{transparent:true,opacity:.38,clearcoat:1,depthWrite:false}),g);q.rotation.z=-Math.PI/2;q.castShadow=false}
 {const g=G.crk=grp(rig);const c=mm(new THREE.CylinderGeometry(.92,.76,1.5,40),phy(0xd19a5e,.8,'crk',{clearcoat:0}),g);c.rotation.z=-Math.PI/2}
 {const g=G.ring=grp(scene);const t=new THREE.TorusGeometry(1,.09,18,80);t.rotateY(Math.PI/2);mm(t,phy(0x8fd4f0,.1,'rg',{clearcoat:1}),g)}
 {const g=G.tool=grp(scene);const c=new THREE.CylinderGeometry(.07,.07,9,14);c.rotateZ(Math.PI/2);c.translate(4.5,0,0);mm(c,G.st,g);const s=new THREE.SphereGeometry(.26,20,14);s.scale(1,.55,1);mm(s,G.st,g)}
 // scissors
 {const g=G.sci=grp(scene);G.scb=[1,-1].map(s=>{const q=grp(g);const sh=new THREE.Shape();sh.moveTo(0,-.12*s);sh.lineTo(2.2,.02*s);sh.lineTo(2.2,.05*s);sh.lineTo(0,.16*s);sh.closePath();const e=new THREE.ExtrudeGeometry(sh,{depth:.06,bevelEnabled:false});e.translate(0,0,s*.04);mm(e,G.st,q);const a=new THREE.CylinderGeometry(.09,.09,1.2,12);a.rotateZ(Math.PI/2);a.translate(-.6,0,0);mm(a,red,q);const r=new THREE.TorusGeometry(.42,.11,12,36);r.translate(-1.5,-s*.18,0);mm(r,red,q);return q})}
 G.glu=mm(new THREE.SphereGeometry(1,24,18),phy(0xfff3b8,.05,'gl',{clearcoat:1,transparent:true,opacity:.92}),scene);
 // planks for the inside builder
 G.plk=[...Array(16)].map((_,i)=>{const m=mm(new THREE.BoxGeometry(.9,.07,.2),dk,rig);G['pk'+i]=m;return m});
}
