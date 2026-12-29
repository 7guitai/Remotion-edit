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
 if(name=='beach'||name=='snow'){tufts.visible=false;peb.visible=false;const snow=name=='snow';PLZ.visible=false;L.forEach(m=>m.visible=false);
  const t=tex('Ground054');rp(t,18,18);const n=tex('Ground037','NormalGL');rp(n,12,12);const g=new THREE.PlaneGeometry(260,snow?230:120,90,60).rotateX(-Math.PI/2);const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i)-(snow?60:20),d=Math.hypot(x,z);p.setY(i,ss(12,40,d)*(1.6*noise(x*.05,z*.05)+(snow?1.8*noise(x*.02+9,z*.02):.0))-(snow?0:ss(-9,-34,z)*3.2))}g.computeVertexNormals();
  const f=add(g,M_(snow?{color:0xf2f7ff,roughness:.75,normalMap:n,normalScale:new THREE.Vector2(.5,.5)}:{map:t,color:0xfff0cf,roughness:.9,normalMap:n,normalScale:new THREE.Vector2(.5,.5)},snow?'s':'b',snow?'.16':'.18'),0,Y,snow?-60:-20);f.castShadow=false;
  if(!snow){const w=add(new THREE.PlaneGeometry(420,170,1,1).rotateX(-Math.PI/2),patch(new THREE.MeshPhysicalMaterial({color:0x189fd0,roughness:.12,clearcoat:1}),{key:'sea2',map:'{float a=sin(vWP.x*.5+vWP.z*.9)+sin(vWP.x*.23-vWP.z*1.7)+sin(vWP.x*1.1+vWP.z*.4);float d=clamp((-vWP.z-14.)/60.,0.,1.);diffuseColor.rgb=mix(vec3(.10,.62,.66),vec3(.02,.22,.45),d)+.05*max(0.,a-1.2);float s=smoothstep(1.2,0.,abs(vWP.z+13.4+.7*sin(vWP.x*.45)+.35*sin(vWP.x*1.3)));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(1.),s*.9);}'}),0,Y-.32,-98);w.castShadow=false;
   const tr=M_({color:0xa9794c,roughness:.8},'t'),lf=M_({color:0x3f9a3a,roughness:.6},'l');for(const[x,z,h]of[[-9,-7,9],[9.5,-9,11],[-13,-12,12]]){const c=new THREE.CatmullRomCurve3([V(0,0,0),V(.4,h*.4,0),V(1.4,h,0)]);add(new THREE.TubeGeometry(c,16,.32,10),tr,x,Y,z);for(let i=0;i<9;i++){const a=i/9*6.283;const q=new THREE.PlaneGeometry(1.0,4.6,2,8);const pp=q.attributes.position;for(let j=0;j<pp.count;j++){const u=(pp.getY(j)+2.3)/4.6,X=pp.getX(j)*(1-Math.pow(Math.abs(u-.4)*1.5,2)*.8);pp.setXYZ(j,X,1.0*Math.sin(u*2.6)-2.0*u*u-Math.abs(X)*.3,u*4.4)}q.rotateY(a);q.computeVertexNormals();add(q,lf,x+1.4,Y+h,z)}}}
  else{const tk=M_({color:0x6b4a30,roughness:.9},'t'),gr=M_({color:0x2f6b52,roughness:.8},'l'),sn=M_({color:0xf6faff,roughness:.7},'s','.16');const r=rng(6);for(let i=0;i<26;i++){const s=i%2?1:-1,x=s*(8.5+r()*17),z=-6-r()*34,k=1.4+r()*1.4;add(cyl(.22*k,.3*k,1.6*k,10),tk,x,Y+.8*k,z);for(let j=0;j<3;j++){add(new THREE.ConeGeometry((1.7-.42*j)*k,1.9*k,18),gr,x,Y+(2.1+1.15*j)*k,z);add(new THREE.ConeGeometry((1.25-.36*j)*k,1.25*k,18),sn,x,Y+(2.46+1.15*j)*k,z)}}}
 }
 if(name=='lawn'){PLZ.visible=false;const t=tex('Ground037');rp(t,12,12);const f=add(new THREE.CircleGeometry(12.6,64).rotateX(-Math.PI/2),M_({map:t,color:0xc9f08a,roughness:.95},'g','.12'),0,Y-.002,0);f.castShadow=false}
}
function buildMac(scene){place(scene,'lawn');
 const {PI:p,cos,sin}=Math,D=2*p,root=k=>G[k]=grp(scene),
 part=(g,m,a,x=0,y=0,z=0)=>{let o=mm(a,m,g);o.position.set(x,y,z);return o},
 box=(g,m,x,y,z,w,h,d,r=0)=>part(g,m,r?new THREE.ExtrudeGeometry(rr(w,h,r),{curveSegments:3,depth:d,bevelThickness:.012,bevelSize:.012,bevelSegments:2}).translate(0,0,-d/2):bx(w,h,d),x,y,z),
 disc=(g,m,x,y,z,r,l,n=48)=>part(g,m,cyl(r,r,l,n).rotateX(p/2),x,y,z),
 tor=(g,m,x,y,z,r,b)=>part(g,m,new THREE.TorusGeometry(r,b,8,64),x,y,z),
 tube=(g,m,P,r)=>part(g,m,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P.map(v=>V(...v))),28,r,10)),
 batch=(g,m,a,n)=>{let o=new THREE.InstancedMesh(a,m,n);o.castShadow=o.receiveShadow=true;o.frustumCulled=false;g.add(o);return o},
 many=(g,m,a,n,f)=>{let q=batch(g,m,a,n);for(let i=0;i<n;i++){let o=new THREE.Object3D(),c=f(o,i);o.updateMatrix();q.setMatrixAt(i,o.matrix);if(c)q.setColorAt(i,new THREE.Color(c))}return q},
 coat=c=>phy(c,.32,'paint'),red=coat(0xee3015),gold=coat(0xffae00),ink=coat(0x102039),blue=coat(0x0072bf),white=coat(0xf7fafb),rub=coat(0x19212b),
 steel=metal(0xc1d3de,.24,'SS',cap(.42,.5,.6)),dark=metal(0x536785,.36,'br',cap(.13,.16,.21)),ice=glow(1.1,3.4,5),lit=glow(5,3.7,1.8),
 cement=patch(new THREE.MeshStandardMaterial({color:0xd2ccc0,normalMap:tex('Rock030','NormalGL'),normalScale:new THREE.Vector2(.17,.17),roughness:.84}),{key:'formed',head:'uniform sampler2D grit;',uniforms:{grit:{value:tex('Rock030')}},map:`
 vec2 q=vec2(vWP.x+.55*vWP.z,vWP.y+.43*vWP.z);
 float gr=texture2D(grit,q*.35).r;
 diffuseColor.rgb*=(.46+gr*.88+.35*texture2D(grit,q*4.).g)*(.58+.42*smoothstep(.25,1.1,vWP.y));`}),
 label=(g,x,y,z,w,h,f)=>part(g,new THREE.MeshBasicMaterial({map:paint(1024,256,f)}),new THREE.PlaneGeometry(w,h),x,y,z),
 bolts=(g,x,y,z,R,n,r=.044)=>many(g,steel,cyl(r,r,.064,6).rotateX(p/2),n,(o,i)=>{o.position.set(x+R*cos(i*D/n),y+R*sin(i*D/n),z);o.rotation.z=i});
 const turf=phy(0xffffff,.91,'grass',{clearcoat:0});
 turf.map=paint(1024,1024,g=>{
 for(let i=0;i<20;i++){g.fillStyle=i%2?'#42ad47':'#57bf52';g.fillRect(i*52,0,52,1024)}
 const circle=(x,y,r,c)=>{g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,D);g.fill()};
 g.fillStyle='#d57c40';g.beginPath();g.moveTo(512,785);g.arc(512,785,518,-p*.75,-p*.25);g.fill();
 g.save();g.translate(512,544);g.rotate(p/4);g.fillStyle='#53ad46';g.fillRect(-146,-146,292,292);g.strokeStyle='white';g.lineWidth=6;g.strokeRect(-170,-170,340,340);
 for(let x of [-170,170])for(let y of [-170,170]){circle(x,y,37,'#d57c40');g.fillStyle='white';g.fillRect(x-12,y-12,24,24)}
 g.restore();circle(512,534,55,'#d57c40');g.fillStyle='white';g.fillRect(490,528,44,12);
 for(let s of [-1,1]){g.beginPath();g.moveTo(512,785);g.lineTo(512+s*480,305);g.stroke()}
 for(let i=0;i<80000;i++){g.fillStyle=i%2?'#ffffff22':'#14160920';g.fillRect(i*713%1024,((i*i*1.79)%1024),2,2)}
 });
 const field=root('field');part(field,cement,cyl(3.66,3.69,.36,80),0,.18);
 part(field,turf,new THREE.CircleGeometry(3.56,96).rotateX(-p/2),0,.37);
 for(let j=0;j<2;j++){
 const g=root('stand'+j),arc=(m,r,y,h,d=.12)=>part(g,m,lathe([[r-d,y],[r,y],[r,y+h],[r-d,y+h],[r-d,y]],60,p*(j-.5),p),0,0);
 arc(cement,3.59,.34,3.64);arc(blue,2.61,.37,.48);arc(gold,2.64,.83,.06);
 for(let k=0;k<7;k++){
 let r=2.76+k*.106,y=.86+k*.39;
 arc(k===3?red:ink,r+.06,y,.33,.22);arc(steel,r+.07,y+.33,.06,.22);
 many(g,white,new THREE.IcosahedronGeometry(.063,0),54,(o,i)=>{
 let a=(i+.5)*p/54+j*p-p/2;o.position.set((r-.241)*sin(a),y+.299,(r-.241)*cos(a));if(i%9===0)o.scale.y=0.001;return [0xffc99c,0xe3edfa,0xc48a66][(i+k)%3]});
 many(g,white,bx(.127,.158,.12),54,(o,i)=>{let a=(i+.5)*p/54+j*p-p/2;o.position.set((r-.212)*sin(a),y+.153,(r-.212)*cos(a));o.rotation.y=a;if(i%9===0)o.scale.y=.31;return [0x109bea,0xff4622,0xfaf5cc,0xffb319,0x0066be][(i*i+3*k+i)%5]});
 }
 arc(ink,3.62,3.73,.42,.37);arc(ice,3.64,3.9,.047,.4);arc(steel,3.68,4.15,.18,.5);arc(gold,3.69,4.32,.08,.55);
 for(let k=0;k<4;k++){arc(k===1?blue:dark,3.62,.48+k*.79,.56);arc(white,3.67,1.04+k*.79,.14)}
 many(g,cement,bx(.12,3.4,.21),26,(o,i)=>{let a=(i+.5)*p/26+j*p-p/2;o.position.set(3.62*sin(a),2.04,3.62*cos(a));o.rotation.y=a});
 }
 const lights=root('lights');
 for(let s of [-1,1]){
 let g=grp(lights);g.position.set(s*2.23,0,-3.31);g.rotation.y=-s*.42;
 for(let x of [-.32,.32])part(g,steel,cyl(.047,.087,5.68,10),x,2.84);
 for(let i=0;i<6;i++)box(g,dark,0,3.56+i*.35,0,.73,.057,.06).rotation.z=i%2?.5:-.5;
 box(g,ink,0,5.94,0,1.55,.87,.18,.09);
 many(g,lit,cyl(.107,.1,.09,10).rotateX(p/2),15,(o,i)=>{o.position.set((i%5-2)*.29,5.94+(.0+Math.floor(i/5)-1)*.26,.13)});
 }
 const ribs=root('ribs');
 for(let i=0;i<2;i++)part(ribs,i?gold:dark,lathe([[2.72,-.32+i*.2],[2.82,-.32+i*.2],[2.82,-.01],[2.72,-.01]],48,p/2,p));
 G.beam=batch(scene,steel,bx(1,.31,.16),24);
 G.stud=batch(scene,gold,cyl(.053,.053,.041,6).rotateX(p/2),24);
 const col=root('post');part(col,cement,cyl(.31,.42,3.7),0,1.85);
 for(let y of [.12,.42,3.4,3.62])part(col,y===.42?gold:dark,cyl(.5,.51,.18),0,y);
 for(let s of [-1,1])G['cord'+s]=part(scene,gold,cyl(1,1,1,8));
 const ball=root('ball');part(ball,white,new THREE.SphereGeometry(.26,32,24));for(let s of [-1,1])tor(ball,red,s*.15,0,0,.213,.013).rotation.y=p/2;
 // Parametric canopy. The stitches and the cable grid share material coordinates.
 const grid=G.grid={value:0};
 const fabric=patch(new THREE.MeshStandardMaterial({side:THREE.DoubleSide,color:0xfffcf0,roughness:.62}),{key:'woven',uniforms:{grid},vHead:'varying vec2 uv0;\n',vMain:'uv0=uv;',head:'varying vec2 uv0;uniform float grid;',map:`
 vec2 uv=uv0*4.5;vec2 d=abs(fract(uv+.5)-.5);
 float w=max(.008,fwidth(uv.x)*.55);
 float a=min(d.x,d.y);
 float cable=1.-smoothstep(.013,.013+w,a);
 float on=smoothstep(length(uv)*.14,length(uv)*.14+.09,grid);
 diffuseColor.rgb*=1.-.13*(1.-smoothstep(0.,.06,a))-.04*sin(uv.x*170.)*sin(uv.y*170.);
 diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.029,.09,.16),cable*(.22+.78*on));
 `,end:'outgoingLight+=diffuseColor.rgb*.21;'});
 for(let i=0;i<2;i++){G['roof'+i]=part(scene,fabric,new THREE.PlaneGeometry(1,1,96,46));G['iron'+i]=part(scene,steel,new THREE.PlaneGeometry(1,1,96,46))}
 const water=patch(new THREE.MeshPhysicalMaterial({color:0x039ee9,clearcoat:1,roughness:.095,normalMap:tex('Rock035','NormalGL'),normalScale:new THREE.Vector2(.36,.36),side:THREE.DoubleSide}),{key:'surge',end:'outgoingLight+=vec3(.01,.17,.29)*(.65+.42*sin(30.*vWP.y+uT*16.));'});
 G.pool=part(scene,water,new THREE.PlaneGeometry(1,1,96,46));
 G.spill=part(scene,water,new THREE.PlaneGeometry(1,1,32,40));
 G.drops=batch(scene,ice,cyl(.008,.014,.36,4),245);
 G.foam=batch(scene,white,new THREE.IcosahedronGeometry(1,0),180);
 G.wind=batch(scene,ice,mergeGeometries([cyl(.047,.047,.72,8).translate(0,-.09,0),cyl(.002,.147,.29,8).translate(0,.4,0)]),96);
 G.flash=new THREE.PointLight(0x50edff,35,10);scene.add(G.flash);
 const blower=root('blower');
 box(blower,ink,0,-1.97,-.22,4.9,.44,1.83,.14);box(blower,red,0,0,-.44,4.32,4.16,.86,.36);
 disc(blower,dark,0,0,.02,2.06,.24);tor(blower,steel,0,0,.22,1.84,.14);
 tor(blower,gold,0,0,.34,1.74,.046);disc(blower,rub,0,0,.16,1.72,.06);
 bolts(blower,0,0,.17,2,24,.067);
 let rotor=G.rotor=grp(blower);
 for(let i=0;i<9;i++){let a=grp(rotor);a.rotation.z=i*D/9;box(a,steel,.18,.97,.34,.51,1.35,.078,.22).rotation.set(.12,.36,-.25)}
 disc(rotor,red,0,0,.46,.49,.29);disc(rotor,steel,0,0,.64,.34,.12);bolts(rotor,0,0,.72,.24,6);
 for(let r of [.64,1,1.36,1.69])tor(blower,dark,0,0,.73,r,.022);
 for(let i=0;i<4;i++)box(blower,dark,0,0,.75,.042,3.51,.06).rotation.z=i*p/4;
 const weave=root('weave');
 for(let k=0;k<2;k++)for(let i=-10;i<=10;i++){
 let a=Array.from({length:85},(_,j)=>{let x=(j-42)*.072,y=i*.288;return k?[x,y,.067*cos(x*p/.288+i*p)]:[y,x,-.067*cos(x*p/.288+i*p)]});
 part(weave,k?white:steel,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(a.map(v=>V(...v))),128,.125,8))
 }
 G.film=box(scene,glassMat('film',0x64d8ff,.26),0,0,0,5.98,6,.12,.06);
 // Entrance with steel lintel, glazing, precast joints, apron and drains
 const wet=patch(new THREE.MeshPhysicalMaterial({color:0x838587,clearcoat:.91,roughness:.19,normalMap:tex('Rock035','NormalGL'),normalScale:new THREE.Vector2(.13,.13)}),{key:'wetfloor',uniforms:{grit:{value:tex('Rock030')}},head:'uniform sampler2D grit;',rough:`
 vec2 st=vWP.xz;float r=texture2D(grit,st*.245).r+.23*texture2D(grit,st*1.1).g;
 float puddle=smoothstep(.48,.56,r);
 diffuseColor.rgb*=mix(vec3(.41,.53,.62),vec3(1.7,1.61,1.41),puddle)*(.56+.71*r);
 roughnessFactor=.084+.79*puddle;`,end:`
 vec2 uvp=vWP.xz;
 float ref=exp(-abs(abs(uvp.x)-1.46+.14*sin(uvp.y*41.))*8.);
 outgoingLight+=vec3(1.4,.68,.25)*ref*(1.-puddle)*exp(-abs(uvp.y)*.34);
 outgoingLight+=vec3(.03,.46,.9)*exp(-abs(uvp.x)*1.3-abs(uvp.y)*.42)*(1.-puddle);`});
 const hall=root('hall'),pane=glassMat('pane',0x56c9fa,.32);
 box(hall,wet,0,-.22,0,22,.44,30);
 for(let s of [-1,1]){
 box(hall,ink,s*2.65,2.83,.065,.71,1.44,.138,.09);
 box(hall,steel,s*2.65,2.83,.16,.57,1.29,.081,.06);
 for(let j=0;j<6;j++)box(hall,j===0?lit:dark,s*2.65,3.26-j*.176,.227,.43,.079,.088,.021).rotation.x=.32;
 }
 box(hall,ink,0,3,-5.5,16,6,.4);
 for(let s of [-1,1]){
 for(let i=0;i<5;i++){box(hall,cement,5.44*s,.46+i*.94,-.45,7.9,.919,.94,.026);
 for(let a of [1.73,2.77,3.33])disc(hall,dark,s*a,.46+i*.94,.046,.043,.03,8)}
 box(hall,red,s*1.48,2.21,.07,.21,4.44,.25,.055);
 box(hall,steel,s*1.64,2.21,.05,.076,4.44,.16);
 box(hall,lit,s*1.48,2.2,.212,.054,3.96,.032);
 box(hall,gold,s*1.26,.009,3,.07,.014,6);
 for(let z of [-1.4,-3.7])box(hall,ice,s*.95,2,z,.067,4,.09)
 }
 box(hall,ink,0,5.04,-.12,18,1.37,1.12,.08);
 box(hall,steel,0,5.84,.14,18,.23,2.77,.08);
 box(hall,red,0,5.99,.11,18,.14,2.87);
 for(let i=-12;i<=12;i++)box(hall,dark,i*.45,6.53,0,.065,1,.09);
 box(hall,steel,0,7,0,15,.09,.09);
 box(hall,lit,0,5.7,1.39,11,.035,.09);
 label(hall,0,5.02,.47,4.43,1.11,g=>{g.fillStyle='#ffae11';g.fillRect(0,27,194,195);g.fillStyle='#111e34';g.font='bold 145px sans-serif';g.fillText('03',3,177);g.fillStyle='white';g.font='900 142px sans-serif';g.fillText('DOME',244,177);g.fillStyle='#59ecff';g.fillText('››',811,167)});
 box(hall,dark,0,.01,1.97,12,.02,.23);
 many(hall,steel,bx(.037,.024,.21),116,(o,i)=>{o.position.set((i-58)*.077,.018,1.97)});
 for(let i=0;i<5;i++)box(hall,steel,0,.003,2.55+i*1.1,16,.005,.018);
 const leaf=(g,w,x,m)=>{box(g,m,x,2.15,0,w,4.17,.06,.04);
 for(let y of [.12,1.48,4.21])box(g,y===1.48?gold:steel,x,y,0,w,.135,.147,.03);
 for(let s of [-1,1])box(g,dark,x+s*w*.48,2.16,0,.087,4.24,.104)};
 let door=root('door');leaf(door,2.68,1.34,blue);box(door,ink,1.34,2.93,.041,1.99,1.7,.05,.17);box(door,steel,1.34,2.93,.078,1.81,1.51,.045,.13);
 box(door,red,1.34,1.57,.18,2.28,.24,.21,.072);
 G.loop=batch(scene,gold,mergeGeometries([cyl(.037,.037,.5,8),cyl(0,.116,.24,8).translate(0,.33,0)]),9);
 const drum=root('drum');
 for(let y of [.088,4.32]){
 part(drum,dark,cyl(1.67,1.67,.16,72),0,y);
 part(drum,gold,cyl(1.68,1.68,.051,72),0,y+.03)}
 for(let s of [0,p]){part(drum,pane,new THREE.CylinderGeometry(1.59,1.59,4.05,40,1,true,s+.78,1.58),0,2.2);
 for(let a of [.78,2.36])part(drum,steel,cyl(.059,.059,4.15),1.59*sin(s+a),2.18,1.59*cos(s+a))}
 let wings=G.wings=grp(drum);part(wings,red,cyl(.128,.142,4.25),0,2.2);
 for(let i=0;i<4;i++){let g=grp(wings);leaf(g,1.49,.78,pane);g.rotation.y=i*p/2}
 const hat=root('hat');part(hat,red,new THREE.SphereGeometry(.415,24,12,0,D,0,p/2));part(hat,red,cyl(.4,.43,.058),0,0,.21).scale.z=1.33;part(hat,white,cyl(.062,.07,.062),0,.42);disc(hat,white,0,.19,.36,.098,.04);
 const paper=G.paper=batch(scene,white,bx(.109,.009,.218),98);
 for(let i=0;i<98;i++)paper.setColorAt(i,new THREE.Color([0xffffff,0xffbd3d,0x13cfff,0xff5e24][i%4]));
 // Paired pressure transducers
 const rack=root('rack');
 box(rack,ink,0,.38,0,5.9,.65,1.4,.15);box(rack,steel,0,.72,0,5.7,.125,1.26,.05);
 for(let j=0;j<2;j++){
 const s=j*2-1,x=s*1.37,m=j?red:blue;
 tube(rack,m,[[x,2.4,0],[x,1.5,0],[s*.58,1.12,.19],[s*.55,.68,.16]],.186);
 tube(rack,steel,[[x,1.82,0],[s*2.27,1.43,0],[s*2.42,.73,0]],.091);
 for(let y of [1.64,1.91,2.09])part(rack,steel,cyl(.278,.278,.15,8),x,y);
 disc(rack,dark,x,1.71,.23,.148,.51);tor(rack,m,x,1.71,.57,.31,.061);
 for(let a of [0,1,2])box(rack,m,x,1.71,.56,.069,.62,.078).rotation.z=a*p/3;
 const g=grp(rack);g.position.set(x,3.48,0);
 disc(g,steel,0,0,0,1.34,.67,80);tor(g,dark,0,0,.34,1.21,.111);tor(g,m,0,0,.437,1.16,.054);bolts(g,0,0,.437,1.267,12,.048);
 let dial=paint(768,768,c=>{c.fillStyle='#f8f4df';c.fillRect(0,0,768,768);c.translate(384,384);
 for(let i=-40;i<=40;i++){c.save();c.rotate(i*.0404);c.fillStyle=i>=25?'#fc4121':'#182338';c.fillRect(-3,-364,i%5?5:10,i%5?21:50);c.restore()}
 c.textAlign='center';c.fillStyle='#112646';c.font='bold 59px sans-serif';c.fillText('100',0,-242);c.fillText('99',-177,-151);c.fillText('101',177,-151);c.font='bold 54px sans-serif';c.fillText('%',0,104);
 c.fillStyle=j?'#d72308':'#0070c3';c.font='900 72px sans-serif';c.fillText(j?'IN':'OUT',0,209)});
 part(g,new THREE.MeshBasicMaterial({map:dial}),new THREE.CircleGeometry(1.13,72),0,0,.424);
 let needle=G['pin'+j]=grp(g);box(needle,red,0,.34,.471,.072,1.28,.04,.031);disc(g,steel,0,0,.53,.169,.14);disc(g,ink,0,0,.61,.1,.05);
 label(g,0,-.858,.45,.91,.228,c=>{c.fillStyle='#101c28';c.fillRect(0,0,1024,256);c.fillStyle='#4bffe3';c.textAlign='center';c.font='bold 242px monospace';c.fillText(j?'100.3%':'100.0%',512,211)});
 }
}
