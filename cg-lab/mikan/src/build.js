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
 buildMik(scene);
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
// ---------------- mikan. a segment: x = outwards, y = pole axis, z = width, radius 1
const SN=40,SM=30;
export const segGeo=(k=1)=>{const p=[],uv=[],ix=[];for(let i=0;i<=SN;i++)for(let j=0;j<=SM;j++){const f=.03+i/SN*(Math.PI-.06),a=j/SM*Math.PI*2,sf=Math.pow(Math.sin(f),.62),bd=.30*Math.pow(1-Math.sin(f),1.2);const x0=.53+.47*Math.cos(a),w=.315*Math.sin(a)*(.42+.6*x0);const cx=.5;p.push((cx+(x0-cx)*k)*sf*(1-bd*.6)+bd,.86*Math.cos(f)*(1+(k-1)*.8),w*k*(1+(k-1)*1.2)*sf);uv.push(j/SM,i/SN);if(i<SN&&j<SM){const q=i*(SM+1)+j;ix.push(q,q+1,q+SM+1,q+1,q+SM+2,q+SM+1)}}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();return g};
export const uMem={value:0},uPeel={value:0},uGl={value:0};
const fleshT=()=>paint(1024,1024,(g,w,h)=>{g.fillStyle='#ff8a12';g.fillRect(0,0,w,h);const r=rng(5);for(let i=0;i<520;i++){const x=r()*w,y=r()*h,l=60+r()*70,b=13+r()*9,a=(r()-.5)*.5;for(const d of[0,-w,w]){g.save();g.translate(x+d,y);g.rotate(a);const q=g.createLinearGradient(-l,0,l,0);q.addColorStop(0,'#ff9a20');q.addColorStop(.5,'#ffab33');q.addColorStop(1,'#f97a08');g.fillStyle=q;g.strokeStyle='rgba(214,84,0,.55)';g.lineWidth=3;g.beginPath();g.ellipse(0,0,l,b,0,0,7);g.fill();g.stroke();g.fillStyle='rgba(255,230,170,.5)';g.beginPath();g.ellipse(-l*.2,-b*.35,l*.4,b*.18,0,0,7);g.fill();g.restore()}}});
const memT=()=>paint(1024,1024,(g,w,h)=>{g.fillStyle='#ffe3bd';g.fillRect(0,0,w,h);const r=rng(8);g.lineCap='round';for(let i=0;i<46;i++){let x=r()*w,y=r()*h;g.strokeStyle=`rgba(255,252,240,${.55+.4*r()})`;g.lineWidth=5+r()*11;g.beginPath();g.moveTo(x,y);for(let k=0;k<7;k++){x+=(r()-.5)*150;y+=50+r()*50;g.lineTo(x,y)}g.stroke()}});
function inst(geo,mat,n,scene){const m=new THREE.InstancedMesh(geo,mat,n);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;scene.add(m);return m}
function buildMik(scene){
 const FT=fleshT(),MT=memT();FT.wrapS=FT.wrapT=MT.wrapS=MT.wrapT=THREE.RepeatWrapping;
 const flesh=G.flm=patch(new THREE.MeshPhysicalMaterial({color:0xffffff,roughness:.2,map:FT,clearcoat:.9,clearcoatRoughness:.12,side:THREE.DoubleSide}),{key:'fl',end:'outgoingLight+=diffuseColor.rgb*vec3(.42,.34,.2);'});
 const NZ='float mn=.5+.24*(sin(vMapUv.x*25.1327+sin(vMapUv.y*19.)*2.)+sin(vMapUv.y*41.+3.*sin(vMapUv.x*12.5664)));';
 const mem=patch(new THREE.MeshPhysicalMaterial({map:MT,color:0xffffff,roughness:.6,side:THREE.DoubleSide,transparent:true,opacity:.64}),{key:'mem',uniforms:{uMem},head:'uniform float uMem;',map:NZ+'if(mn<uMem)discard;',end:'outgoingLight+=diffuseColor.rgb*.16;if(uMem>0.)outgoingLight+=vec3(.6,1.6,1.9)*smoothstep(.10,0.,mn-uMem);'});
 const sg=segGeo(1),mg=segGeo(1.07);
 {const g=G.seg=grp(scene);G.segf=mm(sg,flesh,g);G.segm=mm(mg,mem,g)}
 G.sgi=inst(sg,flesh,170,scene);G.sgm=inst(mg,mem,60,scene);
 // whole peeled fruit, orange peel (sector sweep in object angle), ribbon + rollers
 {const g=G.ball=grp(scene);for(let i=0;i<10;i++){const q=grp(g);q.rotation.y=i/10*Math.PI*2;mm(sg,flesh,q);mm(mg,mem,q)}}
 const PM=patch(new THREE.MeshPhysicalMaterial({color:0xff7d0a,roughness:.42,clearcoat:.5,side:THREE.DoubleSide,map:paint(1024,512,(g,w,h)=>{g.fillStyle='#ffffff';g.fillRect(0,0,w,h);const r=rng(3);for(let i=0;i<5200;i++){g.fillStyle=r()<.5?'rgba(190,90,0,.28)':'rgba(255,235,190,.4)';g.beginPath();g.arc(r()*w,r()*h,1.5+r()*2.4,0,7);g.fill()}})}),{key:'pee',uniforms:{uPeel},head:'uniform float uPeel;',map:'if(vMapUv.x<uPeel)discard;if(!gl_FrontFacing)diffuseColor.rgb=vec3(1.,.86,.62);',end:'outgoingLight+=diffuseColor.rgb*.07;'});
 {const g=new THREE.SphereGeometry(1.13,72,44);const p=g.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i)/1.13;p.setY(i,p.getY(i)*(.95-.05*Math.exp(-((1-Math.abs(y))/.05))))}g.computeVertexNormals();const q=G.peel=grp(scene);mm(g,PM,q);const st=mm(new THREE.CylinderGeometry(.07,.10,.09,7),phy(0x4e7d25,.6,'ste'),q);st.position.y=1.06;G.stem=st;const st2=G.stem2=mm(new THREE.CylinderGeometry(.17,.17,.03,5),phy(0x5f9430,.6,'ste'),q);st2.position.y=1.04}
 G.rib=mm(new THREE.BufferGeometry(),patch(new THREE.MeshPhysicalMaterial({color:0xff7d0a,roughness:.45,side:THREE.DoubleSide}),{key:'rib',map:'if(!gl_FrontFacing)diffuseColor.rgb=vec3(1.,.86,.62);',end:'outgoingLight+=diffuseColor.rgb*.07;'}),scene);
 for(const i of[0,1]){const g=G['rol'+i]=grp(scene);const a=[new THREE.CylinderGeometry(1,1,3.6,44)];for(let k=0;k<14;k++){const b=new THREE.BoxGeometry(.16,3.6,.14);b.translate(0,0,1.0);b.rotateY(k/14*6.2832);a.push(b)}const q=mergeGeometries(a.map(nu));q.rotateX(Math.PI/2);mm(q,phy(0x2f7de0,.35,'rlb'),g)}
 // glass tank and water
 {const g=G.tank=grp(scene);const fm=phy(0xf4f6f8,.35,'tf');const a=(w,h,d,x,y,z)=>{const q=mm(new THREE.BoxGeometry(w,h,d),fm,g);q.position.set(x,y,z)};const X=3.35,Z=1.9,H=5.4;a(6.9,.3,4.0,0,.15,0);for(const x of[X,-X])for(const z of[Z,-Z])a(.2,H,.2,x,H/2,z);for(const z of[Z,-Z])a(6.9,.2,.2,0,H,z);for(const x of[X,-X])a(.2,.2,4,x,H,0);const w=mm(new THREE.BoxGeometry(6.6,1,3.7),G.wat=patch(new THREE.MeshPhysicalMaterial({color:0x5cc4ee,roughness:.08,transparent:true,opacity:.34,depthWrite:false,clearcoat:1}),{key:'wat'}),g);w.geometry.translate(0,.5,0);w.position.y=.3;w.castShadow=false;w.renderOrder=3;G.watm=w}
 // macro of the skin: flesh, glue strands, membrane
 {const n=64,mk=(y0,y1,amp,sd)=>{const g=new THREE.BoxGeometry(8.6,y1-y0,3.6,60,1,20);const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),up=(p.getY(i)>0)==(sd>0);p.setY(i,(p.getY(i)>0?y1:y0)+(up?amp*(Math.sin(x*1.7+sd)*Math.cos(z*1.9)):0))}g.computeVertexNormals();return boxUV(g,.16)};
  G.mfl=mm(mk(0,2.2,.16,1),flesh,scene);const mm2=patch(new THREE.MeshPhysicalMaterial({map:MT,color:0xfff3dc,roughness:.6,side:THREE.DoubleSide}),{key:'mm2',end:'outgoingLight+=diffuseColor.rgb*.07;'});G.mme=mm(mk(0,.55,.12,1),mm2,scene);
  const c=new THREE.CylinderGeometry(1,1,1,12,8);const p=c.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i),k=1+1.6*Math.pow(Math.abs(y)*2,3);p.setX(i,p.getX(i)*k);p.setZ(i,p.getZ(i)*k)}c.computeVertexNormals();G.glu=inst(c,patch(new THREE.MeshPhysicalMaterial({color:0xffd21a,roughness:.15,clearcoat:1}),{key:'glu',end:'outgoingLight+=diffuseColor.rgb*.25;'}),48,scene)}
 // juice sacs
 {const c=new THREE.SphereGeometry(1,14,10);c.scale(.5,1.3,.5);G.sac=inst(c,phy(0xff9418,.12,'sac',{clearcoat:1}),260,scene)}
 // can
 const lb=paint(2048,800,(g,w,h)=>{g.fillStyle='#ff7a12';g.fillRect(0,0,w,h);g.fillStyle='#ffd23a';g.fillRect(0,40,w,26);g.fillRect(0,h-66,w,26);g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';for(const x of[w/4,w*3/4]){g.fillStyle='#fff';g.beginPath();g.ellipse(x,h/2,390,235,0,0,7);g.fill();g.font='900 210px NS';g.strokeStyle='#ffffff';g.fillStyle='#e85a00';g.fillText('みかん',x,h/2-34);g.font='900 74px NS';g.fillStyle='#2c8a2c';g.fillText('今から雑学',x,h/2+130)}});
 const tin=G.tin=patch(new THREE.MeshStandardMaterial({color:0xd3dae0,roughness:.3,metalness:.5,envMapIntensity:1.6,side:THREE.DoubleSide}),{key:'tin'});
 const body=[];{const P=[[0,.02],[2.3,.02],[2.4,0],[2.5,.1],[2.4,.2]];for(let i=0;i<=60;i++){const y=.2+i/60*5.1;P.push([2.38+.035*Math.sin(y*9)*(y>.6&&y<4.9?1:0),y])}P.push([2.5,5.35],[2.5,5.5],[2.36,5.5],[2.34,.12],[0,.12]);body.push(lathe(P,80))}
 const lbg=new THREE.CylinderGeometry(2.44,2.44,4.5,80,1,true,Math.PI/2);lbg.translate(0,2.75,0);
 const lidg=lathe([[0,5.36],[1.9,5.36],[2.0,5.28],[2.2,5.28],[2.3,5.36],[2.34,5.58],[2.53,5.58],[2.53,5.34]],80);
 const lm=phy(0xffffff,.35,'lab',{map:lb});
 {const g=G.can=grp(scene);mm(body[0],tin,g);mm(lbg,lm,g)}{const g=G.lid=grp(scene);mm(lidg,tin,g)}
 {const c=new THREE.CircleGeometry(2.33,60);c.rotateX(-Math.PI/2);G.syr=mm(c,phy(0xffc95c,.05,'syr',{transparent:true,opacity:.42,clearcoat:1}),scene)}
 {const s2=new THREE.CylinderGeometry(2.4,2.4,5.5,26);s2.translate(0,2.75,0);G.cni=inst(s2,[lm,tin,tin],620,scene)}
 // drum of acid
 {const t=paint(2048,900,(g,w,h)=>{g.fillStyle='#3d4a5a';g.fillRect(0,0,w,h);for(const x of[w/4,w*3/4]){g.fillStyle='#ffd400';g.fillRect(x-420,130,840,640);g.strokeStyle='#111';g.lineWidth=22;g.strokeRect(x-395,155,790,590);g.fillStyle='#111';g.textAlign='center';g.textBaseline='middle';g.font='900 330px NS';g.fillText('塩酸',x,h/2-10)}});const g=G.drm=grp(scene);const c=new THREE.CylinderGeometry(2.3,2.3,4.9,70,1,false,Math.PI/2);c.translate(0,2.45,0);mm(c,[phy(0xffffff,.4,'dr1',{map:t}),phy(0x55636f,.4,'dr2'),phy(0x55636f,.4,'dr2')],g);for(const y of[.1,1.0,3.95,4.85]){const q=new THREE.TorusGeometry(2.32,.10,10,70);q.rotateX(Math.PI/2);q.translate(0,y,0);mm(q,phy(0x55636f,.4,'dr2'),g)}}
 // clock
 {const t=paint(700,700,(g)=>{g.fillStyle='#fff';g.beginPath();g.arc(350,350,345,0,7);g.fill();g.strokeStyle='#e5301f';g.lineWidth=44;g.beginPath();g.arc(350,350,322,0,7);g.stroke();g.fillStyle='#222';for(let i=0;i<12;i++){g.save();g.translate(350,350);g.rotate(i*Math.PI/6);g.fillRect(-9,-280,18,i%3?36:64);g.restore()}});const g=G.clk=grp(scene);const c=mm(new THREE.CircleGeometry(1,60),new THREE.MeshBasicMaterial({map:t,transparent:true,side:THREE.DoubleSide}),g);c.castShadow=false;const hd=(w,l)=>{const b=new THREE.PlaneGeometry(w,l);b.translate(0,l/2-.06,0);const q=mm(b,new THREE.MeshBasicMaterial({color:0x222222,side:THREE.DoubleSide}),g);q.position.z=.03;return q};G.hh=hd(.085,.45);G.hm2=hd(.055,.74)}
}
