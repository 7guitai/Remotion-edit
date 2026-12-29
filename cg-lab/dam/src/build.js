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
// ---------------- ダム. River runs along z: upstream = back, downstream = towards the camera
export const F0=.35,TPT=[[-1.0,.75,-6.6],[-3.4,.85,-5.4],[-4.9,.95,-2.6],[-5.0,.95,.6],[-3.9,.85,3.4],[-1.2,.65,5.0]].map(p=>V(...p));
export const H=(x,z)=>{const c=.35*Math.sin(z*.42)*ss(.5,3,Math.abs(z+.6)),a=Math.abs(x-c),n=noise(x*.7+20,z*.7+20),m=noise(x*2.1+7,z*2.1);const w=ss(1.55,4.6,a);return F0+w*(5.3+1.0*n)+ss(4.6,8,a)*1.4*n+(w>0?.34*m*ss(1.6,2.6,a):.05*m)};
const tint=(m,r,g,b)=>{m.color.setRGB(r,g,b);return m};
function buildMac(scene){place(scene,'lawn');PLZ.visible=false;
 // valley block
 {const nx=120,nz=130,x0=-7.6,x1=7.6,z0=-15,z1=7.2,g=new THREE.PlaneGeometry(1,1,nx,nz),p=g.attributes.position,col=new Float32Array(p.count*3),uv=g.attributes.uv;for(let j=0;j<=nz;j++)for(let i=0;i<=nx;i++){const k=j*(nx+1)+i,x=lerp(x0,x1,i/nx),z=lerp(z0,z1,j/nz);p.setXYZ(k,x,H(x,z),z);uv.setXY(k,x*.22,z*.22)}
  g.computeVertexNormals();const N=g.attributes.normal;for(let k=0;k<p.count;k++){if(N.getY(k)<0)N.setXYZ(k,-N.getX(k),-N.getY(k),-N.getZ(k));const x=p.getX(k),y=p.getY(k),z=p.getZ(k),s=Math.abs(N.getY(k)),f=y<F0+.35,q=ss(.62,.80,s+.08*noise(x*3,z*3))*(f?0:1);const a=f?[1.35,1.12,.8]:[1.25,1.15,1.02],b=[.62,1.25,.34];for(let c=0;c<3;c++)col[k*3+c]=lerp(a[c],b[c],q)}
  const ix=g.index.array;for(let i=0;i<ix.length;i+=3){const t=ix[i];ix[i]=ix[i+1];ix[i+1]=t}
  g.setAttribute('color',new THREE.BufferAttribute(col,3));const m=std('Rock030');m.color.setRGB(5.2,5.2,5.2);m.vertexColors=true;m.side=THREE.DoubleSide;G.val=grp(scene);mm(g,m,G.val);
  // cut faces of the diorama
  const sk=(f,n)=>{const P=[],I=[];for(let i=0;i<=n;i++){const[x,y,z]=f(i/n);P.push(x,y,z,x,-.6,z);if(i<n)I.push(i*2,i*2+1,i*2+2,i*2+1,i*2+3,i*2+2)}const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(P,3));q.setAttribute('uv',new THREE.Float32BufferAttribute(P.filter((_,i)=>i%3<2).map(v=>v*.2),2));q.setIndex(I);q.computeVertexNormals();mm(q,SM,G.val)};const SM=soilMat();SM.side=THREE.DoubleSide;sk(u=>{const x=lerp(x0,x1,u);return[x,H(x,z1),z1]},120);sk(u=>{const z=lerp(z1,z0,u);return[x1,H(x1,z),z]},60);sk(u=>{const z=lerp(z0,z1,u);return[x0,H(x0,z),z]},60);
  const tr=mergeGeometries([cyl(.06,.09,.5,8).translate(0,.25,0),new THREE.ConeGeometry(.42,.8,10).translate(0,.8,0),new THREE.ConeGeometry(.32,.7,10).translate(0,1.2,0)].map(nu));tr.computeVertexNormals();const r=rng(11),I=[];while(I.length<150){const x=(r()*2-1)*7.3,z=z0+r()*22;if(Math.abs(x)>4.3&&!(z>3.5&&x<-1&&x>-4.5))I.push([x,H(x,z)-.05,z,.6+r()*.7])}const T=new THREE.InstancedMesh(tr,phy(0x3f8f35,.7,'tr'),150);T.castShadow=T.receiveShadow=true;const o=new THREE.Object3D();I.forEach((q,i)=>{o.position.set(q[0],q[1],q[2]);o.scale.setScalar(q[3]);o.updateMatrix();T.setMatrixAt(i,o.matrix)});G.val.add(T)}
 // water sheets with running streaks
 {const t=paint(256,512,(c,w,h)=>{c.fillStyle='#2f9fe0';c.fillRect(0,0,w,h);const r=rng(4);for(let i=0;i<170;i++){c.fillStyle=['rgba(255,255,255,.5)','rgba(150,220,255,.5)','rgba(20,100,180,.35)'][i%3];c.beginPath();c.ellipse(r()*w,r()*h,2+r()*5,14+r()*42,0,0,Math.PI*2);c.fill()}});t.wrapS=t.wrapT=THREE.RepeatWrapping;const mk=(k,rx)=>{const q=t.clone();q.needsUpdate=true;q.repeat.set(rx,k);const m=phy(0xffffff,.1,'wtr',{map:q,clearcoat:1,transparent:true,opacity:.92});return m};
  const W3=[['wU',-15,-4.3,14.6],['wM',-4.3,3.0,14.6],['wD',3.0,7.2,14.6]];for(const[n,a,b,w]of W3){const q=mm(new THREE.PlaneGeometry(w,b-a,1,1).rotateX(-Math.PI/2).translate(0,0,(a+b)/2),mk((b-a)/5,3.6),scene);q.castShadow=false;G[n]=q}
  // vertical face of the river at the front cut
  G.wF=mm(new THREE.PlaneGeometry(1,1).translate(0,.5,0),phy(0x2f9fe0,.1,'wtf',{transparent:true,opacity:.9}),scene)}
 // tunnel: seen through the mountain
 {const c=new THREE.CatmullRomCurve3(TPT);const see=(col,op,r,ord,em)=>{const m=new THREE.MeshPhysicalMaterial({color:col,roughness:.3,transparent:true,opacity:op,depthTest:false,depthWrite:false,emissive:col,emissiveIntensity:em});const q=mm(new THREE.TubeGeometry(c,80,r,14),m,scene);q.renderOrder=ord;q.castShadow=false;return q};G.tA=see(0x3a2a22,.62,.52,20,.05);G.tW=see(0x39b7ff,.95,.36,21,.55);G.tC=c;
  for(const[n,i]of[['pA',0],['pB',5]]){const g=G[n]=grp(scene);const w=phy(0xcfd3d6,.6,'con');mm(new THREE.TorusGeometry(.62,.16,12,30,Math.PI),w,g);for(const s of[-1,1])mm(bx(.32,.75,.32,s*.62,-.36,0),w,g);mm(new THREE.CircleGeometry(.6,30),new THREE.MeshBasicMaterial({color:0x0b0a0c}),g).position.z=-.02;mm(bx(1.1,.7,.02,0,-.36,-.02),new THREE.MeshBasicMaterial({color:0x0b0a0c}),g)}}
 // dam blocks
 const con=std('Ground054',{color:0xffffff});con.color.setRGB(1.35,1.62,2.15);G.con=con;G.blk=new THREE.InstancedMesh(ext(rr(1,1,.05),1,.04).translate(0,.5,-.5),con,90);G.blk.castShadow=G.blk.receiveShadow=true;G.blk.frustumCulled=false;scene.add(G.blk);
 {const g=G.top=grp(scene);const w=phy(0xe4e6e6,.6,'con');mm(bx(10.4,.22,1.25,0,.11,0),w,g);mm(bx(10.4,.02,.8,0,.24,0),phy(0x565c63,.8,'rd'),g);for(let i=0;i<14;i++)for(const z of[-.56,.56])mm(cyl(.035,.035,.42,8),phy(0xf04a34,.4,'rl'),g).position.set(-5+i*.77,.42,z);for(const z of[-.56,.56])mm(bx(10.4,.06,.06,0,.63,z),phy(0xf04a34,.4,'rl'),g);for(const x of[-1.1,0,1.1]){mm(bx(.62,.62,.2,x,-1.5,.72),phy(0x39434d,.5,'gt'),g)}}
 // coffer dams
 const so=soilMat();for(const n of['cA','cB']){const s=new THREE.Shape();s.moveTo(-1.0,-.2);s.lineTo(-.3,1.15);s.lineTo(.3,1.15);s.lineTo(1.0,-.2);const q=new THREE.ExtrudeGeometry(s,{depth:6.4,bevelEnabled:true,bevelSize:.05,bevelThickness:.05,bevelSegments:2,steps:1});q.translate(0,0,-3.2);q.rotateY(Math.PI/2);G[n]=mm(boxUV?boxUV(q,.25):q,so,scene)}
 // plank wall
 {const w=std('Planks012',{color:0xffd9a8});G.pl=new THREE.InstancedMesh(ext(rr(.62,2.6,.05),.16,.03).translate(0,1.3,0),w,7);G.pl.castShadow=true;G.pl.frustumCulled=false;scene.add(G.pl)}
 // cross-section set
 G.bed=sbox(tint(std('Rock030'),2.8,3.2,4),scene,.3);G.wt=sbox(wmat('sx',0x2a9fe8,.72),scene);G.wt2=sbox(wmat('sx',0x2a9fe8,.72),scene);G.peb=new THREE.InstancedMesh(rockGeo(3,.8,2),tint(std('Rock030'),5,4.4,3.4),300);G.peb.castShadow=G.peb.receiveShadow=true;G.peb.frustumCulled=false;scene.add(G.peb);G.gr=sbox(soilMat(),scene);
 G.wal=mm(ext(rr(1.5,4.6,.08),3.0,.06).translate(0,2.3,-1.5),con,scene);
 {const g=G.exc=grp(scene);const y=phy(0xffb81c,.35,'ex',{clearcoat:.8}),k=phy(0x2a2f36,.5,'exk');mm(ext(rr(2.6,.62,.3),1.8,.05).translate(0,.35,-.9),k,g);mm(ext(rr(2.1,1.15,.2),1.5,.08).translate(.1,1.3,-.75),y,g);mm(ext(rr(.95,1.0,.12),1.2,.05).translate(-.4,2.2,-.6),phy(0x9fd8ff,.1,'gl2',{clearcoat:1}),g);G.ex1=mm(ext(rr(3.2,.36,.12),.34,.05).translate(1.6,0,-.17),y,g);G.ex1.position.set(-.5,1.7,.45);G.ex2=mm(ext(rr(2.4,.28,.1),.28,.04).translate(1.2,0,-.14),y,g);const bs=new THREE.Shape();bs.moveTo(0,.1);bs.lineTo(.75,.1);bs.quadraticCurveTo(.95,-.7,.2,-.75);bs.lineTo(-.05,-.35);bs.lineTo(0,.1);G.ex3=mm(ext(bs,.95,.05).translate(0,0,-.47),k,g)}
 // hot block with cooling pipes, cracks
 G.hotM=patch(new THREE.MeshStandardMaterial({map:tex('Ground054'),color:0xffffff,roughness:.8,emissive:0xff3a10,emissiveIntensity:0}),{key:'hot'});G.hotM.color.setRGB(1.35,1.62,2.15);G.hot=mm(ext(rr(5.2,5.0,.12),3.2,.1).translate(0,2.5,-1.6),G.hotM,scene);{const p=G.hot.geometry.attributes.uv;for(let i=0;i<p.count;i++)p.setXY(i,p.getX(i)*.3,p.getY(i)*.3)}
 {const pts=[];for(let i=0;i<5;i++){const y=.7+i*.9,s=i%2?-1:1;pts.push(V(-2.0*s,y,0),V(2.0*s,y,0))}const path=new THREE.CurvePath();const cs=[];pts.forEach((p,i)=>{if(i)cs.push(new THREE.LineCurve3(pts[i-1],p))});const g=G.pip=grp(scene);const poly=new THREE.CatmullRomCurve3(pts.flatMap((p,i)=>i%2?[p]:[p]),false,'catmullrom',.0);G.pipC=poly;mm(new THREE.TubeGeometry(poly,260,.17,12),metal(0xe6e2da,.3,'ppm',''),g);G.pipW=mm(new THREE.TubeGeometry(poly,260,.19,12),phy(0x24a8ff,.1,'ppw',{emissive:0x0a6ad0,emissiveIntensity:.8,clearcoat:1}),g)}
 G.crk=new THREE.InstancedMesh(bx(1,1,1),new THREE.MeshBasicMaterial({color:0x2a0c06}),70);G.crk.frustumCulled=false;scene.add(G.crk);
 // joint close-up
 G.jA=mm(ext(rr(2.6,4.8,.1),2.6,.08).translate(0,2.4,-1.3),con,scene);G.jB=mm(ext(rr(2.6,4.8,.1),2.6,.08).translate(0,2.4,-1.3),con,scene);G.str=mm(ext(rr(1.5,4.5,.08),.2,.05).translate(0,2.25,-.1),phy(0x20262e,.35,'rub',{clearcoat:1}),scene);
 {const g=G.port=grp(scene);const w=phy(0xcfd3d6,.55,'con');mm(new THREE.TorusGeometry(2.1,.42,16,50,Math.PI).translate(0,1.6,0),w,g);for(const s of[-1,1])mm(bx(.84,1.7,.84,s*2.1,.8,0),w,g);const s=new THREE.Shape();s.moveTo(-2,0);s.lineTo(2,0);s.lineTo(2,1.6);s.absarc(0,1.6,2,0,Math.PI);s.lineTo(-2,0);G.plugM=mm(ext(s,.5,.03).translate(0,0,-.5),con,g);const hl=rockGeo(8,1,3);for(const[x,y,z,k]of[[-3.6,1.6,-2.6,3.0],[3.6,1.4,-2.8,3.1],[0,4.6,-3.2,3.6],[-1.9,3.8,-2.4,2.2],[2.1,4.0,-2.5,2.3]]){const q=mm(hl,tint(std('Rock030'),4,4.4,2.6),g);q.position.set(x,y,z);q.scale.setScalar(k)}}
}
