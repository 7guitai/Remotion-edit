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
export function hideAll(){all.forEach(a=>a.hide());for(const k in G)for(const q of Array.isArray(G[k])?G[k]:[G[k]])if(q?.isObject3D&&q.parent?.isScene)q.visible=false}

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
 {const m=new THREE.Mesh(new THREE.CylinderGeometry(11.6,11.9,.5,72),std('PavingStones070',{rep:5,color:0xe8dccb}));m.position.y=.02;m.receiveShadow=true;scene.add(m);PLZ=m}
 buildMac(scene);
}
let PLZ=null;export function refresh(){L.forEach(m=>m.userData.up(true));for(const[m,I]of[[tufts,tuftI],[peb,pebI]]){const a=m.instanceMatrix.array;for(let i=0;i<I.length;i++){const[s,q,z]=I[i];a[i*16+12]=landX(s,q+EDGE,z)}m.instanceMatrix.needsUpdate=true}}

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
const bx=(w,h,d,x=0,y=0,z=0)=>{const g=new THREE.BoxGeometry(w,h,d);g.translate(x,y,z);return g};const cyl=(r0,r1,h,s=32)=>new THREE.CylinderGeometry(r0,r1,h,s);
// see-through water: uDry (x0,x1,y0,y1) cuts a dry window out of faces with z > 1.55
export const DRY={value:new THREE.Vector4(9,9,9,9)};
const wmat=(key,c=0x25a5e6,op=.46)=>patch(new THREE.MeshPhysicalMaterial({color:c,roughness:.08,transparent:true,opacity:op,depthWrite:false,clearcoat:1}),{key:'wt'+key,uniforms:{uDry:DRY},head:'uniform vec4 uDry;',map:'if(vWP.z>1.55&&vWP.x>uDry.x&&vWP.x<uDry.y&&vWP.y>uDry.z&&vWP.y<uDry.w)discard;'});
// box that is stretched every frame: m.userData.box(x0,x1,y0,y1,z0,z1); texture scale stays constant
const sbox=(mat,scene,k=.22)=>{const m=mm(bx(1,1,1,.5,.5,.5),mat,scene);m.userData.box=(x0,x1,y0,y1,z0,z1)=>{m.visible=x1-x0>.005&&y1-y0>.005&&z1-z0>.005;m.position.set(x0,y0,z0);m.scale.set(x1-x0,y1-y0,z1-z0);const p=m.geometry.attributes.position,n=m.geometry.attributes.normal,u=m.geometry.attributes.uv;for(let i=0;i<p.count;i++){const X=lerp(x0,x1,p.getX(i)),Y=lerp(y0,y1,p.getY(i)),Z=lerp(z0,z1,p.getZ(i));Math.abs(n.getX(i))>.5?u.setXY(i,Z*k,Y*k):Math.abs(n.getY(i))>.5?u.setXY(i,X*k,Z*k):u.setXY(i,X*k,Y*k)}u.needsUpdate=true;return m};return m};
const soilMat=()=>{const m=std('Ground048',{color:0xffe2b8});m.color.setRGB(1.75,1.4,1.0);return m};
const glow=(r,g,b)=>new THREE.MeshBasicMaterial({color:new THREE.Color(r,g,b)});
const glassMat=(key,c=0xbfe6ff,op=.28)=>{const m=patch(new THREE.MeshPhysicalMaterial({color:c,roughness:.05,transparent:true,opacity:op,depthWrite:false,clearcoat:1,side:THREE.DoubleSide}),{key:'gl'+key});return m};

// ---------------- place(scene,name): swaps the stone plaza for another location. Call once at the start of buildMac.
function place(scene,name){
 const rp=(t,x,y)=>{t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(x,y);return t};const out=()=>{L.forEach(m=>m.visible=false);tufts.visible=false;peb.visible=false;PLZ.visible=false};const add=(g,m,x=0,y=0,z=0)=>{const q=mm(g,m,scene);q.position.set(x,y,z);return q};
 const M_=(o,k,e='')=>patch(new THREE.MeshPhysicalMaterial({side:THREE.DoubleSide,...o}),{key:'pl'+k,end:'outgoingLight+=diffuseColor.rgb*'+(e||'.10')+';'});
 const Y=.27;
 if(name=='kitchen'){out();
  const fl=rp(paint(512,512,(c,w,h)=>{for(let i=0;i<2;i++)for(let j=0;j<2;j++){c.fillStyle=(i+j)%2?'#f3efe4':'#8fc3bd';c.fillRect(i*256,j*256,256,256);c.strokeStyle='rgba(90,90,80,.35)';c.lineWidth=4;c.strokeRect(i*256,j*256,256,256)}}),14,14);
  const f=add(new THREE.PlaneGeometry(56,56).rotateX(-Math.PI/2),M_({map:fl,roughness:.28,clearcoat:.6},'f'),0,Y,4);f.castShadow=false;
  const tl=rp(paint(512,256,(c,w,h)=>{c.fillStyle='#d9d2c4';c.fillRect(0,0,w,h);for(let j=0;j<2;j++)for(let i=-1;i<2;i++){c.fillStyle=['#fffaf0','#fdf3e2','#fff7e8'][(i+j+3)%3];c.beginPath();c.roundRect(i*256+(j?128:0)+5,j*128+5,246,118,8);c.fill()}}),13,13);
  add(new THREE.PlaneGeometry(56,24),M_({map:tl,roughness:.18,clearcoat:.9},'w'),0,Y+12,-10);
  const wd=std('Wood049',{color:0xe0a566}),wh=M_({color:0x5fae9f,roughness:.35,clearcoat:.5},'c');
  // counter with doors, shelves, window, pans
  add(bx(56,3.1,2.6),wh,0,Y+1.55,-8.6);add(bx(56,.35,3.0),wd,0,Y+3.25,-8.5);for(let i=-7;i<=7;i++){add(ext(rr(2.9,2.3,.12),.12,.04),M_({color:0x6dbcab,roughness:.35,clearcoat:.5},'c'),i*3.3,Y+1.5,-7.3);add(new THREE.SphereGeometry(.12,14,10),phy(0xf0b13c,.3,'gdk',{metalness:.7}),i*3.3+1.1,Y+1.9,-7.05)}
  for(const[x,y]of[[-7.6,9.2],[7.6,9.2],[-7.6,12.6],[7.6,12.6]])add(bx(7.6,.28,1.7),wd,x,Y+y,-9.1);
  const gl=paint(256,256,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#6db7f2');g.addColorStop(.62,'#d8effc');g.addColorStop(.63,'#8cc56a');g.addColorStop(1,'#5a9a48');c.fillStyle=g;c.fillRect(0,0,w,h);c.fillStyle='rgba(255,255,255,.9)';for(const[a,b,r]of[[70,70,22],[95,62,28],[125,72,20],[190,110,16],[205,104,20]]){c.beginPath();c.arc(a,b,r,0,Math.PI*2);c.fill()}});
  add(new THREE.PlaneGeometry(5.6,5.6),new THREE.MeshBasicMaterial({map:gl,color:new THREE.Color(1.25,1.25,1.25)}),0,Y+10.6,-9.95);const fr=M_({color:0xffffff,roughness:.3},'fr');for(const x of[-2.9,0,2.9])add(bx(.28,6.0,.3),fr,x,Y+10.6,-9.8);for(const y of[7.8,10.6,13.4])add(bx(6.0,.28,.3),fr,0,Y+y,-9.8);
  const jr=rng(8),jc=[0xe2574c,0xf2b632,0x4d8fd1,0xf6efe0,0x7a4a2c,0x64a85a];for(const x0 of[-7.6,7.6])for(const y of[9.35,12.75])for(let i=0;i<6;i++){const h=.9+jr()*1.2,r=.32+jr()*.22;add(lathe([[0,0],[r,0],[r*1.05,h*.7],[r*.7,h*.85],[r*.7,h],[0,h]],24),M_({color:jc[(i+(x0>0?2:0)+(y>10?3:0))%6],roughness:.25,clearcoat:.8},'jar'),x0-3+i*1.2,Y+y,-9.1)}
  for(let i=0;i<4;i++){const x=(i-1.5)*1.55+(i>1?3.0:-3.0)*1.0;const m=metal([0xe6e2da,0xffb070][i%2],.3,'pan','');add(new THREE.CylinderGeometry(.85,.7,.3,36).rotateX(Math.PI/2),m,x,Y+5.6,-9.6);add(bx(.18,1.5,.1),M_({color:0x2c3238,roughness:.4},'hdl'),x,Y+7.1,-9.6)}
 }
 if(name=='factory'){out();
  const fl=rp(paint(512,512,(c,w,h)=>{c.fillStyle='#8fa2a6';c.fillRect(0,0,w,h);const r=rng(2);for(let i=0;i<2600;i++){c.fillStyle=`rgba(${r()<.5?'255,255,255':'40,60,66'},${r()*.09})`;c.fillRect(r()*w,r()*h,2+r()*12,2+r()*8)}c.strokeStyle='rgba(50,66,70,.6)';c.lineWidth=5;c.strokeRect(0,0,w,h)}),6,6);
  const f=add(new THREE.PlaneGeometry(60,60).rotateX(-Math.PI/2),M_({map:fl,roughness:.3,clearcoat:.5},'f'),0,Y,4);f.castShadow=false;for(const s of[-1,1]){const q=add(new THREE.PlaneGeometry(.35,60).rotateX(-Math.PI/2),M_({color:0xf7c21e,roughness:.4},'y'),s*4.9,Y+.012,4);q.castShadow=false}
  const wt=rp(paint(256,512,(c,w,h)=>{const g=c.createLinearGradient(0,0,w,0);for(let i=0;i<=8;i++)g.addColorStop(i/8,i%2?'#b9cdd6':'#dfeaee');c.fillStyle=g;c.fillRect(0,0,w,h)}),10,1);add(new THREE.PlaneGeometry(60,26),M_({map:wt,roughness:.5},'w'),0,Y+13,-12);
  add(bx(60,3.4,.3),M_({color:0x2f7fb8,roughness:.45},'b'),0,Y+1.7,-11.8);
  const win=paint(256,128,(c,w,h)=>{const g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#8fd0fb');g.addColorStop(1,'#eefaff');c.fillStyle=g;c.fillRect(0,0,w,h);c.fillStyle='rgba(255,255,255,.8)';for(const[a,b,r]of[[60,70,18],[80,62,22],[104,72,16]]){c.beginPath();c.arc(a,b,r,0,Math.PI*2);c.fill()}});for(let i=-3;i<=3;i++){add(new THREE.PlaneGeometry(5.2,3.4),new THREE.MeshBasicMaterial({map:win,color:new THREE.Color(1.3,1.3,1.3)}),i*6.6,Y+13.2,-11.9);for(const x of[-2.7,0,2.7])add(bx(.2,3.8,.25),M_({color:0x47616e},'b'),i*6.6+x,Y+13.2,-11.8);for(const y of[-1.8,1.8])add(bx(5.6,.2,.25),M_({color:0x47616e},'b'),i*6.6,Y+13.2+y,-11.8)}
  for(const x of[-13,-6.6,6.6,13])add(bx(.7,26,.7),M_({color:0xf0a62a,roughness:.4},'b'),x,Y+13,-11.3);
  for(const[y,c]of[[8.6,0xe2574c],[9.5,0xe9edf0],[17.6,0x3fa66b]]){add(cyl(.3,.3,60,20).rotateZ(Math.PI/2),M_({color:c,roughness:.3,clearcoat:.6},'b'),0,Y+y,-11.0);for(let i=-4;i<=4;i++)add(cyl(.4,.4,.3,20).rotateZ(Math.PI/2),M_({color:0x59666e},'b'),i*4.7+1,Y+y,-11.0)}
  for(const x of[-9,9]){add(cyl(2.1,2.1,8.2,40),metal(0xe6e2da,.35,'tnk',''),x,Y+4.6,-8.8);add(new THREE.SphereGeometry(2.1,40,16,0,Math.PI*2,0,Math.PI/2).scale(1,.4,1),metal(0xe6e2da,.35,'tnk',''),x,Y+8.7,-8.8);for(const y of[1.6,7.2])add(new THREE.TorusGeometry(2.13,.09,8,40).rotateX(Math.PI/2),M_({color:0xf0a62a},'b'),x,Y+y,-8.8)}
 }
 if(name=='beach'||name=='snow'){tufts.visible=false;peb.visible=name=='beach';const snow=name=='snow';PLZ.visible=false;L.forEach(m=>m.visible=false);
  const t=tex('Ground054');rp(t,18,18);const n=tex('Ground037','NormalGL');rp(n,12,12);const g=new THREE.PlaneGeometry(260,snow?230:120,90,60).rotateX(-Math.PI/2);const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i)-(snow?60:20),d=Math.hypot(x,z);p.setY(i,ss(12,40,d)*(1.6*noise(x*.05,z*.05)+(snow?1.8*noise(x*.02+9,z*.02):.0))-(snow?0:ss(-9,-34,z)*3.2))}g.computeVertexNormals();
  const f=add(g,M_(snow?{color:0xf2f7ff,roughness:.75,normalMap:n,normalScale:new THREE.Vector2(.5,.5)}:{map:t,color:0xfff0cf,roughness:.9,normalMap:n,normalScale:new THREE.Vector2(.5,.5)},snow?'s':'b',snow?'.16':'.18'),0,Y,snow?-60:-20);f.castShadow=false;
  if(!snow){const w=add(new THREE.PlaneGeometry(420,170,1,1).rotateX(-Math.PI/2),patch(new THREE.MeshPhysicalMaterial({color:0x189fd0,roughness:.12,clearcoat:1}),{key:'sea2',map:'{float a=sin(vWP.x*.5+vWP.z*.9)+sin(vWP.x*.23-vWP.z*1.7)+sin(vWP.x*1.1+vWP.z*.4);float d=clamp((-vWP.z-14.)/60.,0.,1.);diffuseColor.rgb=mix(vec3(.10,.62,.66),vec3(.02,.22,.45),d)+.05*max(0.,a-1.2);float s=smoothstep(1.2,0.,abs(vWP.z+13.4+.7*sin(vWP.x*.45)+.35*sin(vWP.x*1.3)));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(1.),s*.9);}'}),0,Y-.32,-98);w.castShadow=false;
   const tr=M_({color:0xa9794c,roughness:.8},'t'),lf=M_({color:0x3f9a3a,roughness:.6},'l');for(const[x,z,h]of[[-9,-7,9],[9.5,-9,11],[-13,-12,12]]){const c=new THREE.CatmullRomCurve3([V(0,0,0),V(.4,h*.4,0),V(1.4,h,0)]);add(new THREE.TubeGeometry(c,16,.32,10),tr,x,Y,z);for(let i=0;i<9;i++){const a=i/9*6.283;const q=new THREE.PlaneGeometry(1.0,4.6,2,8);const pp=q.attributes.position;for(let j=0;j<pp.count;j++){const u=(pp.getY(j)+2.3)/4.6,X=pp.getX(j)*(1-Math.pow(Math.abs(u-.4)*1.5,2)*.8);pp.setXYZ(j,X,1.0*Math.sin(u*2.6)-2.0*u*u-Math.abs(X)*.3,u*4.4)}q.rotateY(a);q.computeVertexNormals();add(q,lf,x+1.4,Y+h,z)}}}
  else{const tk=M_({color:0x6b4a30,roughness:.9},'t'),gr=M_({color:0x2f6b52,roughness:.8},'l'),sn=M_({color:0xf6faff,roughness:.7},'s','.16');const r=rng(6);for(let i=0;i<26;i++){const s=i%2?1:-1,x=s*(8.5+r()*17),z=-6-r()*34,k=1.4+r()*1.4;add(cyl(.22*k,.3*k,1.6*k,10),tk,x,Y+.8*k,z);for(let j=0;j<3;j++){add(new THREE.ConeGeometry((1.7-.42*j)*k,1.9*k,18),gr,x,Y+(2.1+1.15*j)*k,z);add(new THREE.ConeGeometry((1.25-.36*j)*k,1.25*k,18),sn,x,Y+(2.46+1.15*j)*k,z)}}}
 }
 if(name=='lawn'){PLZ.visible=false;const t=tex('Ground037');rp(t,12,12);const f=add(new THREE.CircleGeometry(12.6,64).rotateX(-Math.PI/2),M_({map:t,color:0xc9f08a,roughness:.95},'g','.12'),0,Y-.002,0);f.castShadow=false}
}
// ---------------- ゴム風船. All skins: u 0 = tip (bottom) .. 1 = mouth (top)
const cur=(P,n=40)=>{const c=new THREE.CatmullRomCurve3(P.map(p=>V(p[0],p[1],0)),false,'centripetal');return c.getSpacedPoints(n).map(p=>[Math.max(0,p.x),p.y])};
const NU=48,NP=84;
export const P_S=cur([[0,0],[.5,.07],[.9,.5],[1.02,1.15],[.88,1.85],[.55,2.4],[.38,2.85],[.36,3.6]],NU),P_I=cur([[0,0],[1.1,.16],[1.95,.95],[2.18,2.1],[1.85,3.3],[1.05,4.2],[.36,4.75],[.32,5.15]],NU),P_F=cur([[0,0],[.75,.1],[1.35,.6],[1.5,1.4],[1.2,2.2],[.7,2.7],[.42,3.0],[.4,3.7]],NU);
export const HOLE={value:0};
function revol(nu_,np_,mat,p){const g=new THREE.BufferGeometry(),n=(nu_+1)*(np_+1),pos=new Float32Array(n*3),ix=[];for(let i=0;i<nu_;i++)for(let j=0;j<np_;j++){const a=i*(np_+1)+j;ix.push(a,a+np_+1,a+1,a+1,a+np_+1,a+np_+2)}g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setIndex(ix);const m=mm(g,mat,p);
 m.userData.up=f=>{for(let i=0;i<=nu_;i++)for(let j=0;j<=np_;j++){const[r,y,a]=f(i/nu_,j/np_,i),k=(i*(np_+1)+j)*3;pos[k]=Math.cos(a)*r;pos[k+1]=y;pos[k+2]=Math.sin(a)*r}g.attributes.position.needsUpdate=true;g.computeVertexNormals();const N=g.attributes.normal.array;for(let i=0;i<=nu_;i++){const a=i*(np_+1)*3,b=a+np_*3;if(Math.hypot(pos[a]-pos[b],pos[a+1]-pos[b+1],pos[a+2]-pos[b+2])<1e-3)for(let q=0;q<3;q++)N[a+q]=N[b+q]=(N[a+q]+N[b+q])/2}return m};return m}
// skin: k 0 on the form .. 1 blown up; o.top covered part 0..1; o.tear 0..1; o.wob limp wobble; ring = bead at the mouth
export function skin(G0,k,o={}){const u0=G0.userData,top=o.top??1,off=o.off??.05,tear=o.tear||0,t=o.t||0,wob=o.wob||0;const P=i=>{const a=P_S[i],b=P_I[i];return[lerp(a[0],b[0],k),lerp(a[1],b[1],k)]};const pt=u=>{const f=clamp(u)*NU,i=Math.min(NU-1,Math.floor(f)),q=f-i,a=P(i),b=P(i+1);return[lerp(a[0],b[0],q),lerp(a[1],b[1],q)]};
 u0.m.userData.up((u,v)=>{const p=pt(u*top);let r=p[0]+off*(u>.002?1:0),y=p[1]-off*(1-ss(0,.2,u));let ph=Math.PI/2+v*Math.PI*2;if(tear){const g=tear*.9*ss(.55,1,u);ph=Math.PI/2+g+v*(Math.PI*2-2*g);r*=1+.5*tear*ss(.6,1,u)}if(wob){r*=1+wob*(.22*Math.sin(ph*2+t*3+u*4)+.10*Math.sin(ph*5+u*9-t*4));y+=wob*.2*Math.sin(t*4+u*5)}return[r,y,ph]});
 const e=pt(top),R=u0.ring,rr_=o.ring??1;R.visible=rr_>.02&&!tear;R.position.y=e[1];R.scale.set((e[0]+off+.02)/.4,1.0*rr_+.0001,(e[0]+off+.02)/.4);R.scale.y=rr_;G0.userData.top=e;return G0}
function buildMac(scene){place(scene,'factory');
 const cer=phy(0xf3ece0,.22,'cer',{clearcoat:1}),chrome=metal(0xe6e2da,.25,'chr',''),dark=phy(0x3a4450,.45,'dk'),red=()=>phy(0xe8261c,.2,'red',{clearcoat:1});
 const mk=(mat)=>{const g=grp(scene);g.userData.m=revol(NU,NP,mat,g);g.userData.ring=mm(new THREE.TorusGeometry(.4,.11,14,48).rotateX(Math.PI/2),mat,g);return g};
 const cols=[0xe8261c,0x1f7fe0,0xffc21a,0x25b35a,0xff6fb0];G.sk=mk(red());G.sks=cols.map(c=>mk(phy(c,.2,'red',{clearcoat:1})));
 const hm=patch(new THREE.MeshPhysicalMaterial({color:0xe8261c,roughness:.12,clearcoat:1,side:THREE.DoubleSide}),{key:'hole',uniforms:{uHole:HOLE},head:'uniform float uHole;',map:'{float n=sin(vWP.x*4.1+1.)*sin(vWP.y*3.3+uHole)*sin(vWP.z*3.7+2.)+.6*sin(vWP.x*7.+vWP.y*5.)*sin(vWP.z*8.-vWP.y*6.);if(n>1.35-uHole*1.5)discard;}',end:'outgoingLight+=diffuseColor.rgb*.07;'});G.skh=mk(hm);
 // the form on its rod
 const form=()=>{const g=grp(scene);mm(lathe(P_S.concat([[.36,3.9],[.2,4.0],[0,4.0]]),72),cer,g);mm(cyl(.16,.16,3.2,20).translate(0,5.4,0),chrome,g);mm(cyl(.55,.55,.16,40).translate(0,4.05,0),chrome,g);return g};
 G.form=form();G.forms=new THREE.InstancedMesh(lathe(P_S.concat([[.36,3.9],[0,3.9]]),36),cer,9);G.formR=new THREE.InstancedMesh(lathe(P_S.map(p=>[p[0]+.06,p[1]-.03]),36),red(),9);G.rods=new THREE.InstancedMesh(cyl(.14,.14,2.6,14).translate(0,5.1,0),chrome,9);for(const m of[G.forms,G.formR,G.rods]){m.castShadow=m.receiveShadow=true;m.frustumCulled=false;scene.add(m)}
 {const g=G.eyes=grp(scene);const k=phy(0x1a1a1e,.3,'dk');for(const s of[1,-1])mm(new THREE.SphereGeometry(.12,20,14).scale(1,1.35,.5).translate(s*.36,1.55,.92),k,g);mm(new THREE.TorusGeometry(.26,.05,10,24,Math.PI).rotateZ(Math.PI).translate(0,1.2,1.0),k,g)}
 // tanks
 const tank=(c,key,op)=>{const g=grp(scene);const w=5.0,h=3.1,d=3.4;mm(bx(w,.18,d,0,.09,0),dark,g);for(const x of[-1,1]){mm(bx(.16,h,d,x*(w/2-.08),h/2,0),chrome,g);}mm(bx(w,h,.16,0,h/2,-d/2+.08),chrome,g);mm(bx(w,.22,.2,0,h-.02,d/2),chrome,g);mm(bx(w,h,.06,0,h/2,d/2-.03),glassMat('tk',0xdff4ff,.16),g);const l=mm(bx(w-.36,2.5,d-.3,0,1.43,0),phy(c,.08,'lq'+key,{clearcoat:1,transparent:true,opacity:op}),g);l.castShadow=false;g.userData.l=l;return g};
 G.tR=tank(0xe8261c,'r',.82);G.tB=tank(0x36b6e8,'b',.55);
 // hollow mould cut in front
 {const g=G.hol=grp(scene);const out=[[2.3,0],[2.3,4.4]];const P=P_F.map(p=>[p[0],p[1]+.5]);mm(new THREE.LatheGeometry([...P,[2.2,4.2],[2.2,0],[0,0]].map(p=>new THREE.Vector2(p[0],p[1])),48,Math.PI/2,Math.PI),phy(0x7f8b98,.4,'st2',{metalness:.5}),g);const s=new THREE.Shape();s.moveTo(-2.2,0);s.lineTo(2.2,0);s.lineTo(2.2,4.2);s.lineTo(.4,4.2);for(let i=P.length-1;i>=0;i--)s.lineTo(P[i][0],P[i][1]);for(const p of P)s.lineTo(-p[0],p[1]);s.lineTo(-.4,4.2);s.lineTo(-2.2,4.2);mm(new THREE.ShapeGeometry(s),phy(0xaab6c2,.5,'st2',{metalness:.3}),g);const f=g.userData.f=mm(lathe(P_F.map(p=>[p[0]*.98,p[1]]),48),red(),g);f.position.y=.5}
 // flat rubber pieces
 {const s=new THREE.Shape();P_F.forEach((p,i)=>i?s.lineTo(p[0],p[1]):s.moveTo(0,p[1]));for(let i=NU;i>=0;i--)s.lineTo(-P_F[i][0],P_F[i][1]);const q=ext(s,.12,.05);G.fA=mm(q,red(),scene);G.fB=mm(q,phy(0xf0564a,.25,'red',{clearcoat:1}),scene);
  G.bits=new THREE.InstancedMesh(ext(rr(.75,.5,.18),.06,.02),red(),46);G.bits.frustumCulled=false;G.bits.castShadow=true;scene.add(G.bits)}
 // brushes, oven
 const br=()=>{const g=grp(scene);const a=[];const r=rng(4);for(let i=0;i<420;i++){const c=bx(.05,.62,.05,0,.5,0).toNonIndexed();c.deleteAttribute('uv');c.applyMatrix4(new THREE.Matrix4().makeRotationZ(r()*6.283));c.translate(0,0,(r()-.5)*1.9);a.push(c)}const bg=mergeGeometries(a);bg.computeVertexNormals();mm(bg,phy(0xffd23c,.5,'br'),g);mm(cyl(.24,.24,2.5,20).rotateX(Math.PI/2),chrome,g);return g};G.b1=br();G.b2=br();
 {const g=G.oven=grp(scene);const o=phy(0xd9532c,.4,'ov'),s=new THREE.Shape(rr(6.6,6.2,.5).getPoints(8).map(p=>new THREE.Vector2(p.x,p.y+3.1)));const h=new THREE.Path(rr(5.0,4.7,.4).getPoints(8).map(p=>new THREE.Vector2(p.x,p.y+3.0)));s.holes.push(h);mm(ext(s,3.2,.08).translate(0,0,-3.0),o,g);mm(bx(5.2,5,.1,0,3,-2.9),glow(1.5,.42,.08),g);G.coil=grp(g);for(let i=0;i<5;i++)mm(new THREE.TorusGeometry(.12,.06,8,20),glow(5,1.2,.2),g).visible=false;for(const y of[.75,5.25])for(let i=0;i<2;i++)mm(cyl(.09,.09,4.8,12).rotateZ(Math.PI/2).translate(0,y,-.6-i*1.2),glow(5,1.3,.25),g);for(let i=0;i<3;i++)mm(cyl(.2,.2,.2,24).rotateX(Math.PI/2).translate(2.0+i*.45,5.86,.25),phy(0xfff3d8,.3,'kn'),g).visible=i<3}
 // glove
 {const g=G.glove=grp(scene);const parts=[new THREE.CapsuleGeometry(.95,.9,8,24).scale(1,1,.55).translate(0,1.7,0)];const F=[[-.72,.3,1.15,.16],[-.25,.0,1.45,.05],[.24,.05,1.38,-.05],[.7,.3,1.05,-.18]];for(const[x,d,l,a]of F){const c=new THREE.CapsuleGeometry(.235,l,8,18);c.translate(0,-l/2,0);c.rotateZ(-a);c.translate(x,1.05-d*.0,0);parts.push(c)}{const c=new THREE.CapsuleGeometry(.26,.95,8,18);c.translate(0,-.5,0);c.rotateZ(-.95);c.translate(-.85,1.9,0);parts.push(c)}parts.push(cyl(.72,.66,1.5,30).scale(1,1,.8).translate(0,3.2,0));const q=mergeGeometries(parts.map(nu));q.computeVertexNormals();mm(q,cer,g);const l=g.userData.l=mm(q.clone(),phy(0x2f9be6,.2,'red',{clearcoat:1}),g);l.scale.set(1.05,1.0,1.12);const bead=g.userData.b=mm(new THREE.TorusGeometry(.74,.1,12,40).rotateX(Math.PI/2).scale(1,1,.82).translate(0,3.6,0),phy(0x2f9be6,.2,'red',{clearcoat:1}),g);mm(cyl(.16,.16,3,18).translate(0,5.2,0),chrome,g);mm(cyl(.8,.8,.14,40).translate(0,3.98,0),chrome,g)}
 // tub + bag
 {const g=G.tub=grp(scene);mm(lathe([[0,0],[2.6,0],[2.95,2.3],[3.05,2.36],[3.05,2.46],[2.85,2.46],[2.5,.2],[0,.2]],64),phy(0xdfe9f2,.3,'tub'),g);g.userData.w=mm(cyl(2.75,2.75,.06,60).translate(0,2.0,0),wmat('tb'),g)}
 {const g=G.bag=grp(scene);const s=rr(4.4,5.0,.35);mm(ext(s,1.7,.3).translate(0,2.6,-.85),glassMat('bg',0xe8f6ff,.26),g);mm(ext(rr(4.5,1.15,.12),1.9,.08).translate(0,5.2,-.95),phy(0xffc21a,.35,'red'),g)}
 G.lil=cols.map(c=>{const m=new THREE.InstancedMesh(lathe(P_S.map(p=>[p[0]+.02,p[1]]),18),phy(c,.25,'red',{clearcoat:1}),16);m.frustumCulled=false;m.castShadow=true;scene.add(m);return m});
 G.str=new THREE.InstancedMesh(cyl(1,1,1,8),phy(0xf4f1e8,.6,'st'),12);G.str.frustumCulled=false;scene.add(G.str)}
