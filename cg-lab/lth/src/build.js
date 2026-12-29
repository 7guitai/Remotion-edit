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
function buildMac(scene){place(scene,'beach');
 // The point is offshore. Keep the sky and distant headlands.
 for(const m of scene.children)if(m.isMesh&&m.renderOrder!==-10&&m.material.customProgramCacheKey()!=='pmnt')m.visible=false;
 const ridge=scene.children.find(m=>m.isMesh&&m.material.customProgramCacheKey()==='pmnt');
 const sky=scene.children.find(m=>m.renderOrder===-10),night={value:0};
 sky.material.uniforms.night=night;
 if(ridge){
 const compile=ridge.material.onBeforeCompile;
 ridge.material.onBeforeCompile=s=>{compile(s);s.uniforms.night=night;
 s.fragmentShader='uniform float night;'+s.fragmentShader.replace('#include <opaque_fragment>','outgoingLight*=mix(vec3(1.),vec3(.023,.076,.155),night);\n#include <opaque_fragment>')}
 }
 sky.material.fragmentShader='uniform float night;'+sky.material.fragmentShader.replace('vec4(q3,1.)','vec4(mix(q3,q3*vec3(.015,.061,.19),night),1.)');
 const pi=Math.PI,root=k=>G[k]=grp(scene),add=(p,m,g,x=0,y=0,z=0)=>{const a=mm(g,m,p);a.position.set(x,y,z);return a},
 box=(p,m,w,h,d,x,y,z,r=0)=>add(p,m,r?new THREE.ExtrudeGeometry(rr(w,h,r),{depth:d-.024,curveSegments:3,bevelThickness:.012,bevelSize:.012,bevelOffset:-.012,bevelSegments:1}).translate(0,0,.012-d/2):bx(w,h,d),x,y,z),
 disc=(p,m,r,h,y,x=0,z=0,n=36)=>add(p,m,cyl(r,r,h,n),x,y,z),
 line=(p,m,a,b,r)=>{let v=V(...a),u=V(...b),q=add(p,m,cyl(r,r,v.distanceTo(u),10));q.position.lerpVectors(v,u,.5);q.quaternion.setFromUnitVectors(V(0,1,0),u.sub(v).normalize());return q},
 hoop=(p,m,r,d,y)=>add(p,m,new THREE.TorusGeometry(r,d,7,48).rotateX(pi/2),0,y),
 batch=(k,g,m,n)=>{let a=G[k]=new THREE.InstancedMesh(g,m,n);a.frustumCulled=false;a.castShadow=a.receiveShadow=true;scene.add(a);return a},
 enamel=c=>phy(c,.32,'boat'),red=enamel(0xec2715),gold=enamel(0xffab04),white=enamel(0xf8f1d7),blue=enamel(0x00649d),ink=enamel(0x102234),
 iron=metal(0x526376,.32,'wrought',''),steel=metal(0xc2d7e5,.23,'galv','outgoingLight+=vec3(.055,.07,.09);'),lamp=glow(6,3,.49),wood=std('Planks012'),bark=std('Wood049'),
 rock=std('Rock035',{color:0x515a66,ns:.9,roughness:.42}),stone=std('Rock030',{ns:.43},{key:'salt',map:`diffuseColor.rgb*=.76+texture2D(map,vMapUv*5.).g*.91;`});
 stone.color.setRGB(4.62,4.55,4.31);
 const ocean=new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{...U,night,rough:{value:tex('Rock035','NormalGL')},foam:{value:tex('Rock030')},front:{value:0},size:{value:0},reef:{value:new THREE.Vector3()},wake:{value:new THREE.Vector3()}},
 vertexShader:`uniform float uT,front,size; varying vec3 P;varying float crest;
 void main(){
 P=(modelMatrix*vec4(position,1.)).xyz;
 vec2 p=P.xz;
 float d=p.x-front+.21*p.y+.041*p.y*p.y+.17*sin(p.y*2.+uT*4.)+.14*cos(4.*p.y-uT*3.);
 float lip=exp(-d*d*.54)*size*(1.-smoothstep(4.,10.,abs(p.y)))*(.94+.08*sin(p.y*3.+uT*5.));
 crest=lip;
 P.y+=.17*sin(p.x*1.72-p.y*.82-uT*3.)+.072*cos(2.7*p.y+uT*3.+sin(p.x*2.))+.039*sin(dot(p,vec2(4.,5.))+uT*5.)+lip;
 P.x+=lip*.46+.073*cos(p.x*1.72-p.y*.82-uT*3.);
 gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`,
 fragmentShader:`uniform float uT,uDusk,night;uniform sampler2D rough,foam;uniform vec3 reef,wake;varying vec3 P;varying float crest;
 void main(){
 vec2 p=P.xz+vec2(.84,.19)*crest,t=vec2(-.071,.046)*uT;
 vec2 a=texture2D(rough,p*vec2(.19,.33)+t).xy-.5;
 vec2 b=texture2D(rough,p.yx*.67-t).yx-.5;
 float m=texture2D(foam,p*.24+t+a*.13).g;
 float h=texture2D(foam,p*1.05-t+b*.18).r;
 vec3 faceN=normalize(cross(dFdx(P),dFdy(P)));
 float swell=cos(p.x*1.72-p.y*.82-uT*3.), chop=sin(2.7*p.y+uT*3.+sin(p.x*2.)),ripple=cos(dot(p,vec2(4.,5.))+uT*5.);
 vec3 n=normalize(mix(vec3(-.292*swell+.144*chop*cos(2.*p.x)-.156*ripple,1.,.139*swell+.194*chop-.195*ripple),faceN,smoothstep(.01,.68,crest)));
 n=normalize(n+vec3(a.x+b.x*.46,0.,a.y+b.y*.5)*.86);
 vec3 v=normalize(cameraPosition-P),r=reflect(-v,n);
 float f=pow(1.-clamp(dot(v,n),0.,1.),3.);
 float shore=length(P.xz-reef.xy)-reef.z+.3*sin(3.*p.x+uT*3.)+.18*sin(p.y*6.-uT*5.)+a.x*.64;
 vec2 k=p-wake.xy;
 float bow=abs(length(k*vec2(.68,1.))-1.64)-.23*wake.z;
 float surf=max((1.-smoothstep(-.32,1.06,shore))*(1.-smoothstep(2.2,2.98,P.y-crest)),wake.z*(1.-smoothstep(-.12,.82,bow)));
 float spray=smoothstep(.84,3.21,crest);
 vec3 c=mix(vec3(.003,.066,.178),vec3(.008,.53,.57),clamp(.34+.18*sin(p.x*.93+p.y)+.32*a.y+.46*surf+.29*crest,0.,1.));
 c=mix(c,vec3(.43,.72,.94),f*.73);
 c*=1.-.53*(1.-smoothstep(-.4,.56,shore));
 float froth=smoothstep(.69,1.11,m*1.6+h*.83+max(surf,spray)*.85+.21*a.y);
 if(crest>.28){vec2 uv=P.zy*vec2(.41,.48)+t*2.;float rim=texture2D(foam,uv+a*.17).r+texture2D(foam,uv*3.-b*.22).g;froth=max(froth,smoothstep(.42,.78,rim+.12*crest)*smoothstep(.28,1.3,crest));}
 c=mix(c,vec3(.82,1.12,1.21),froth);
 c*=mix(vec3(1.),vec3(.042,.18,.35),night);
 float ray=dot(normalize(P.xz+.001),vec2(sin(3.72*uT),cos(3.72*uT)));c+=vec3(1.,.52,.09)*night*smoothstep(46.9,47.87,uT)*smoothstep(.92,1.,ray)*(.04+abs(a.y)*.31+pow(max(0.,r.y),8.));float s=max(0.,dot(r,normalize(vec3(.31,.53,-1.))));
 c+=mix(vec3(1.),vec3(2.,.73,.19),uDusk)*(pow(s,34.)*.51+pow(s,460.)*6.)*(1.-night*.8);
 gl_FragColor=vec4(mix(c,vec3(.46,.66,.84)*(1.-night*.87),smoothstep(22.,115.,length(p))),1.);}`});
 const grid=new THREE.PlaneGeometry(24,24,114,108).rotateX(-pi/2),p=grid.attributes.position;
 const edge=x=>x+Math.sign(x)*Math.max(0,Math.abs(x)-9)**4*2;
 for(let i=0;i<p.count;i++)p.setXYZ(i,edge(p.getX(i)),0,edge(p.getZ(i)));
 G.sea=add(scene,ocean,grid);G.sea.castShadow=false;
 batch('spray',new THREE.IcosahedronGeometry(1,0),new THREE.MeshBasicMaterial({color:0xe3faff}),288).castShadow=false;
 batch('grit',rockGeo(71,.9,0),stone,115);
 const isle=root('isle');
 add(isle,rock,boxUV(cyl(2.98,3.5,3,13),.4),0,-1.505);
 for(let i=0;i<31;i++){
 const a=i*2.4,r=2.86+.33*Math.sin(i*8),q=add(isle,rock,rockGeo(i+31,.77,2),r*Math.sin(a),-1.03-.37*Math.sin(i*3),r*Math.cos(a));
 q.rotation.set(.22,i,.28);q.scale.set(.82,1.07,.87)}
 // Eight interlocking voussoirs. Each radial edge has the same dovetail in its local frame.
 const sh=new THREE.Shape(),A=pi/8;
 const side=(a,d,u)=>[Math.sin(a)*d+Math.cos(a)*u,Math.cos(a)*d-Math.sin(a)*u];
 const profile=[[.26,0],[.53,0],[.48,.145],[.78,.145],[.73,0],[1,0]];
 sh.moveTo(...side(-A,.26,0));for(const [d,u] of profile.slice(1))sh.lineTo(...side(-A,d,u));
 for(let i=1;i<=9;i++)sh.lineTo(...side(-A+i*2*A/9,1,0));
 for(const [d,u] of profile.slice(0,-1).reverse())sh.lineTo(...side(A,d,u));sh.closePath();
 const wedge=boxUV(ext(sh,.62,.019).translate(0,0,-.31).rotateX(pi/2),1.12);
 const blocks=batch('blocks',wedge,stone,160);
 for(let i=0;i<160;i++){
 let f=.85+.15*Math.sin(i*81),band=[3,4,8].includes(Math.floor(i%80/8));
 blocks.setColorAt(i,band?new THREE.Color(1.94,.046,.017):new THREE.Color(f,f,f))}
 batch('core',cyl(.265,.265,.615,16),rock,20);
 for(let j=0;j<10;j++){
 const mat=new THREE.MeshBasicMaterial({map:paint(192,192,(g,w)=>{g.fillStyle='#082441';g.beginPath();g.arc(96,96,92,0,7);g.fill();g.strokeStyle='#ffc541';g.lineWidth=8;g.stroke();g.fillStyle='white';g.textAlign='center';g.font='bold 133px Arial';g.fillText(j+1,96,142)}),transparent:true,alphaTest:.45});
 batch('mark'+j,new THREE.PlaneGeometry(1,1),mat,32).castShadow=false
 }
 for(let i=0;i<3;i++)G['pile'+i]=add(scene,stone,blockGeo(71+i,2.27-i*.34,1.04,1.82-i*.22,.17,.059));
 const beam=root('wooden');
 for(let s of [-1,1])for(let z of [-1,1])line(beam,bark,[s*1.35,0,z*1.35],[s*.68,5,z*.68],.17);
 for(let i=0;i<3;i++){
 let r=1.35-.22*i,y=i*1.64;
 for(let a=0;a<4;a++){
 const g=grp(beam);g.rotation.y=a*pi/2;
 box(g,wood,r*2+.28,.27,.22,0,y+.17,r);
 for(let s of [-1,1]){line(g,wood,[s*r,y+.22,r],[-s*(r-.22),y+1.74,r-.22],.084);
 add(g,iron,cyl(.087,.087,.08,6).rotateX(pi/2),s*r,y+.17,r+.12)}
 }}
 box(beam,wood,2.35,.26,2.35,0,5,0);
 for(let s of [-1,1])for(let z of [-1,1])box(beam,bark,.14,1.51,.14,s*.84,5.85,z*.84);
 add(beam,red,cyl(.1,1.7,.75,4).rotateY(pi/4),0,6.91);
 const oil=root('oil');disc(oil,iron,.42,.18,.09);disc(oil,lamp,.28,.87,.6);disc(oil,iron,.39,.15,1.06);
 const bucket=root('bucket');add(bucket,steel,cyl(.31,.23,.49),0,-.53);hoop(bucket,red,.302,.04,-.29);add(bucket,iron,new THREE.TorusGeometry(.3,.026,6,20,pi),0,-.3);
 batch('fire',new THREE.IcosahedronGeometry(1,1),new THREE.MeshBasicMaterial({color:new THREE.Color(3,.17,.009),transparent:true,opacity:.71,depthWrite:false,blending:THREE.AdditiveBlending}),82);
 batch('rain',cyl(.009,.009,1,4),glow(.41,.66,1),230).castShadow=false;
 const bolt=root('bolt');
 for(let i=0;i<14;i++){let a=j=>[.39*Math.cos(j*3)+.2*j,13-j*.89,-3];line(bolt,glow(5,8,12),a(i),a(i+1),.067)}
 for(let s of [-1,1]){
 const shape=new THREE.Shape(),points=[[-1.16,-1],[-1.16,1],[0,1],[0,.28],[.6,.51],[.6,-.51],[0,-.28],[0,-1]];
 if(s>0)points[0][0]=points[1][0]=1.16;
 points.forEach(([x,y],i)=>i?shape.lineTo(x,y):shape.moveTo(x,y));shape.closePath();
 G['lock'+s]=add(scene,s<0?stone:enamel(0xff9321),boxUV(ext(shape,.77,.047).translate(0,0,-.385),.59));
 const tool=root('tool'+s);disc(tool,bark,.048,1.03,.15);box(tool,steel,.64,.21,.23,0,.58,0,.042);box(tool,gold,.18,.227,.246,0,.58,0)
 }
 const timer=root('timer');for(let s of [-1,1]){
 disc(timer,gold,.52,.13,s*.77);
 disc(timer,iron,.04,1.51,0,.43*s);
 add(timer,glassMat('clock'),cyl(s>0?.41:.04,s>0?.04:.41,.7),0,s*.35);
 G['sand'+s]=add(scene,gold,cyl(s>0?.37:.035,s>0?.035:.37,.64))}

 // Riveted coaster, curved sheer, rubbing strakes and tyre fenders.
 const boat=root('boat');
 for(let [y,r,d,m] of [[-.13,.81,.72,red],[.26,1,.21,blue],[.39,1,.07,white],[.51,1,.19,blue],[.62,1.03,.069,steel],[.67,.99,.055,wood]]){
 const g=cyl(r,y<0?.53:r,d,36).scale(3,1,1.61),a=g.attributes.position;
 for(let i=0;i<a.count;i++)a.setY(i,a.getY(i)+.34*(a.getX(i)/3)**4);
 g.computeVertexNormals();add(boat,m,g,0,y)}
 for(let s of [-1,1]){
 for(let i=-2;i<=2;i++){
 const z=s*1.59*Math.sqrt(1-(i*.31)**2);
 add(boat,ink,new THREE.TorusGeometry(.229,.092,8,22),i*.93,.34,z).rotation.y=s*i*.18;
 line(boat,steel,[i*.93,.51,z],[i*.91,.77,z*.92],.027)}
 box(boat,gold,.1,.83,.1,-1.95,1.1,.57*s)}
 box(boat,white,1.04,1.21,1.5,-1.82,1.37,0,.09);box(boat,ink,1.06,.48,1.51,-1.82,1.63,0,.07);
 box(boat,red,1.22,.15,1.72,-1.82,2.04,0,.05);
 disc(boat,iron,.11,.84,2.51,-2.16,-.52);disc(boat,lamp,.13,.14,2.98,-2.16,-.52);
 for(let s of [-1,1]){
 for(let i=0;i<4;i++)box(boat,steel,.038,.5,.056,-2.28+i*.31,1.63,.762*s);
 for(let i=-3;i<=3;i++)add(boat,steel,cyl(.035,.035,.048,6).rotateX(pi/2),i*.55,.51,s*1.61*Math.sqrt(1-(i*.55/3)**2));
 line(boat,steel,[-1.16,.81,s*1.36],[1.66,.81,s*1.26],.031);
 for(let j=0;j<4;j++)disc(boat,iron,.043,.21,.742,-1.16+.94*j,s*(1.36-.033*j),8)
 }
 const yard=root('yard'),grass=std('Ground037',{color:0xb3d258});
 box(yard,stone,14,3,14,-4,-1.61,-1);
 box(yard,wood,14,.22,14,-4,-.11,-1);
 for(let i=-4;i<=3;i++){box(yard,iron,.15,.31,1.49,3,-.15,i*1.6);
 disc(yard,gold,.12,.43,.17,2.88,i*1.6);disc(yard,iron,.15,.11,.39,2.88,i*1.6)}
 for(let j=0;j<3;j++){
 const x=-3+j*2.55;
 box(yard,wood,2.41,2.04,2.6,x,1,-5);box(yard,blue,1.4,1.8,.1,x,.9,-3.65);
 for(let s of [-1,1])box(yard,red,1.61,.18,3,x+s*.63,2.33,-5).rotation.z=-s*.52}
 const hill=root('hill');add(hill,grass,boxUV(cyl(3.22,5,2.98,25),.41),0,-1.49);
 for(let i=0;i<8;i++){
 let x=2.83*Math.sin(2*i),z=-2+.7*Math.cos(i);
 disc(hill,bark,.109,1.07,.52,x,z);
 for(let j=0;j<3;j++)add(hill,enamel(0x348540),cyl(.03,.7-.12*j,1.54,9),x,1.42+.45*j,z)}
 // Circumferential steel setting jig with flanged rollers, hex nuts and lifting eyes.
 const jig=root('jig');
 hoop(jig,iron,1.07,.057,0);hoop(jig,steel,1.07,.033,.101);
 for(let j=0;j<12;j++){
 const g=grp(jig);g.rotation.y=j*pi/6;
 box(g,gold,.23,.21,.146,0,.024,1.073,.028);
 for(let s of [-1,1])add(g,steel,cyl(.035,.035,.069,6).rotateX(pi/2),.059*s,.043,1.147);
 if(j%3===0){disc(g,iron,.057,.28,.17,0,1.07,10);add(g,steel,new THREE.TorusGeometry(.104,.033,7,16),0,.38,1.07)}
 }
 const scaffold=root('scaffold');
 for(let s of [-1,1]){
 for(let z of [-1,1]){
 disc(scaffold,iron,.082,7,3.5,s*2.59,z*1.93,12);
 for(let j=0;j<6;j++)disc(scaffold,gold,.114,.145,j*1.29,s*2.59,z*1.93,12)}
 for(let j=0;j<=5;j++){
 let y=.13+j*1.29;
 box(scaffold,steel,.26,.14,4.08,s*2.59,y,0);
 box(scaffold,iron,5.33,.12,.15,0,y,-1.93);
 if(j<5)line(scaffold,steel,[s*2.59,y,-1.93],[s*2.59,y+1.29,1.93],.052)}
 }
 const equal=root('equal');
 for(let s of [-1,1])box(equal,lamp,1.07,.168,.19,0,s*.203,0,.065);
 const crane=root('crane');
 for(let s of [-1,1]){
 line(crane,iron,[s*.16,1.46,0],[s*.16,12,0],.038);
 line(crane,steel,[s*1.36,0,0],[s*.17,1.51,0],.049)}
 box(crane,gold,.8,.88,.43,0,1.91,0,.12);
 for(let i=-1;i<=1;i++)box(crane,ink,.13,.38,.04,i*.22,1.8,.22).rotation.z=-.45;
 add(crane,steel,cyl(.18,.18,.47,12).rotateX(pi/2),0,2.1,0);
 const top=root('top');
 for(let [m,r,y,h] of [[iron,1.27,.07,.14],[red,1.51,.18,.13],[white,1.49,.27,.08],[iron,1,.36,.17],[red,.93,.53,.23],[steel,.94,.68,.08],[glassMat('lens'),.85,1.28,1.19],[red,1.07,1.92,.17],[iron,1.1,2.03,.066],[gold,.09,2.88,.72]])disc(top,m,r,h,y);
 add(top,red,lathe([[1.14,2.06],[.84,2.42],[.45,2.62],[.13,2.67],[0,2.68]],48));
 for(let j=0;j<16;j++){
 let a=j*pi/8,x=Math.sin(a),z=Math.cos(a);
 disc(top,iron,.031,.72,.67,1.42*x,1.42*z,8);
 if(j%2===0)disc(top,iron,.052,1.27,1.27,.865*x,.865*z,8);
 disc(top,steel,.052,.074,.334,1.28*x,1.28*z,6)}
 for(let y of [.67,1.03])hoop(top,iron,1.42,.036,y);
 for(let i=0;i<9;i++)disc(top,steel,.51,.078,.83+i*.113);
 G.bulb=disc(scene,lamp,.536,.98,0);
 const shaft=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,
 vertexShader:'varying float d;varying float angle;void main(){d=uv.y;vec4 v=modelViewMatrix*vec4(position,1.);angle=abs(dot(normalize(normalMatrix*normal),normalize(v.xyz)));gl_Position=projectionMatrix*v;}',
 fragmentShader:'varying float d;varying float angle;void main(){gl_FragColor=vec4(1.,.71,.27,.82*d*d*smoothstep(.015,.9,angle));}'});
 G.ray=add(scene,shaft,new THREE.CylinderGeometry(.31,2.65,24,36,1,true).translate(0,-12,0).rotateX(-pi/2));G.ray.castShadow=false;
 const trim=root('trim');
 for(let y of [1.55,3.65,5.39]){
 const z=y<2?1.565:y<4?1.147:1.018;
 box(trim,white,.63,.89,.24,0,y,z,.14);box(trim,ink,.45,.71,.27,0,y,z,.11);
 box(trim,gold,.046,.66,.29,0,y,z);box(trim,gold,.45,.053,.29,0,y,z)}
 const tree=root('tree');
 const leaf=std('Ground037',{color:0x8cd431,transparent:true,opacity:.91,depthWrite:false,ns:.24});
 const amber=std('Bark007',{color:0xffca72,transparent:true,opacity:.72,depthWrite:false,ns:.5});
 amber.color.setRGB(3.2,1.73,.65);leaf.color.setRGB(.79,1.6,.28);
 add(tree,amber,lathe([[2.26,0],[1.88,.86],[1.57,1.82],[1.28,3.05],[1.09,4.51],[1.01,6.32]],42));
 for(let j=0;j<11;j++){
 const g=grp(tree);g.rotation.y=j*2.4;
 const path=new THREE.CatmullRomCurve3([V(0,.046,2.53),V(.05,.46,1.93),V(.11,1.46,1.61),V(.02,3.17,1.17)]);
 add(g,amber,new THREE.TubeGeometry(path,15,.134,8))}
 for(let i=0;i<7;i++){let a=i*2.4;
 add(tree,leaf,new THREE.SphereGeometry(1,14,10),1.14*Math.sin(a),6.24+.45*Math.sin(i*7),.75*Math.cos(a)).scale.set(1.31,1.16,1.22);
 line(tree,amber,[0,4.54,0],[2*Math.sin(a),6.64,.9*Math.cos(a)],.19)}
 G.flash=new THREE.PointLight(0xff9219,1,9);G.rim=new THREE.DirectionalLight(0xffb455,2);scene.add(G.flash,G.rim);
 for(const g of [top,beam,boat,jig,scaffold,crane,yard,trim,isle]){
 let bins=new Map();g.updateMatrixWorld(true);
 g.traverse(q=>{if(!q.isMesh)return;let m=q.material;if(!bins.has(m))bins.set(m,[]);
 let a=q.geometry.clone().applyMatrix4(q.matrixWorld);bins.get(m).push(a.index?a.toNonIndexed():a)});
 g.clear();for(let [m,v] of bins)mm(mergeGeometries(v),m,g)}
}
