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
function buildMac(scene){place(scene,'lawn');
 const pi=Math.PI, root=k=>G[k]=grp(scene), plc=(p,g,m,x=0,y=0,z=0)=>{const b=mm(g,m,p);b.position.set(x,y,z);return b},
 box=(p,m,w,h,d,x,y,z,r=0)=>plc(p,r?new THREE.ExtrudeGeometry(rr(w,h,r),{curveSegments:3,depth:d-.024,bevelSize:.012,bevelThickness:.012,bevelOffset:-.012,bevelSegments:1}).translate(0,0,.012-d/2):bx(w,h,d),m,x,y,z),
 drum=(p,m,r,l,x,y,z,n=32)=>plc(p,cyl(r,r,l,n).rotateZ(pi/2),m,x,y,z),
 arc=(ri,ro,l,a=-pi/2,b=pi/2,bv=.012)=>{const s=new THREE.Shape();s.absarc(0,0,ro,a,b);s.absarc(0,0,ri,b,a,true);s.closePath();return boxUV(ext(s,l,bv).translate(0,0,-l/2).rotateY(pi/2),.58)},
 band=(p,m,x,r,R,l,a,b)=>plc(p,arc(r,R,l,a,b),m,x),
 batch=(p,g,m,n)=>{const b=new THREE.InstancedMesh(g,m,n);b.frustumCulled=false;b.castShadow=b.receiveShadow=true;p.add(b);return b},
 coat=c=>phy(c,.32,'enamel'),yellow=coat(0xffaf06),red=coat(0xf22e0d),blue=coat(0x008bbf),white=coat(0xe8f3fc),black=coat(0x122334),tyre=coat(0x16181a),
 silver=metal(0xe1ebfb,.23,'chromium',cap(.55,.6,.65)),gun=metal(0x536278,.38,'gun',cap(.18,.21,.25)),light=glow(5,3,.95),ice=glow(1.2,3,5),soil=soilMat();
 const cement=patch(new THREE.MeshStandardMaterial({color:0xc7c4b9,roughness:.88,normalMap:tex('Rock030','NormalGL'),normalScale:new THREE.Vector2(.18,.18)}),{key:'cast',uniforms:{grain:{value:tex('Rock030')}},head:'uniform sampler2D grain;',map:`vec3 q=vWP;vec2 uv=vec2(q.x+.51*q.z,q.y+.73*q.z);float f=texture2D(grain,uv*.44).g;diffuseColor.rgb*=.61+f*.85+.22*texture2D(grain,uv*3.).r;diffuseColor.rgb*=1.-.35*smoothstep(1.,1.65,3.65-q.y);`});
 const plate=patch(new THREE.MeshStandardMaterial({color:0x98bbd1,roughness:.31,metalness:.83,envMapIntensity:1.65}),{key:'scuff',uniforms:{wear:{value:tex('Rock035')}},head:'uniform sampler2D wear;',rough:`vec2 uv=vec2(vWP.x+vWP.z*.54,vWP.y+vWP.z*.4);float a=texture2D(wear,uv*vec2(.6,4.)).r;roughnessFactor+=a*.36-.07;diffuseColor.rgb*=.76+a*.78;`});
 const stripe=coat(0xffffff);stripe.map=paint(512,64,g=>{g.fillStyle='#ffba00';g.fillRect(0,0,512,64);g.fillStyle='#151922';for(let x=-64;x<550;x+=64){g.beginPath();g.moveTo(x,0);g.lineTo(x+32,0);g.lineTo(x,64);g.lineTo(x-32,64);g.fill()}});
 const label=(p,w,h,x,y,z,draw)=>plc(p,new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map:paint(1024,512,draw),side:THREE.DoubleSide}),x,y,z);
 // The TBM axis runs left to right. Both halves have the same split flanges.
 const shell=root('skin'),lid=root('lid');
 for(const p of [shell,lid]){
 band(p,plate,0,1.69,1.88,3.6);
 for(const x of [-1.69,-.59,.59,1.69]){
 band(p,gun,x,1.615,1.92,.135);band(p,x*x>1?yellow:silver,x,1.607,1.934,.083);
 for(let i=-6;i<=6;i++){const a=i*.242;drum(p,silver,.048,.165,x,1.779*Math.sin(a),-1.779*Math.cos(a),6)}
 }
 for(const s of [-1,1]){
 box(p,yellow,3.59,.207,.07,0,s*1.787,.013,.035);
 box(p,black,2.94,.055,.02,0,s*1.787,.057);
 for(let i=-6;i<=6;i++)plc(p,cyl(.048,.048,.04,6).rotateX(pi/2),silver,i*.267,s*1.787,.08);
 box(p,ice,2.75,.045,.07,0,s*1.49,-.54);
 }
 }
 const wheel=root('wheel');
 for(const [m,r,R,l,x] of [[red,1.46,1.86,.29,0],[silver,1.72,1.82,.32,.025],[yellow,1.48,1.59,.36,0],[gun,.78,.87,.26,0]])band(wheel,m,x,r,R,l,0,pi*2-.002);
 for(let i=0;i<8;i++){
 const g=grp(wheel);g.rotation.x=pi*i/4;box(g,red,.34,1.35,.32,0,.96,0,.055);
 for(let j=0;j<4;j++){box(g,silver,.18,.17,.26,.201,.57+j*.27,.016,.035).rotation.z=-.29;drum(g,gun,.054,.05,.294,.58+j*.27,.016,6)}
 for(let j=0;j<3;j++){const a=(j-1)*.256;const h=grp(g);h.rotation.x=a;box(h,gun,.24,.26,.21,.185,1.756,0,.04);box(h,yellow,.13,.19,.22,.313,1.78,0,.025).rotation.x=.26}
 }
 drum(wheel,gun,.54,.54,0,0,0);drum(wheel,yellow,.43,.23,.29,0,0,8);drum(wheel,silver,.23,.19,.46,0,0,6);
 const motor=root('drive');
 for(const [m,r,l,x] of [[silver,.32,2.45,.18],[gun,1,.37,1.31],[red,.87,.17,1.09],[blue,.65,1.14,.43],[gun,.73,.14,-.18],[yellow,.53,.48,-.49],[silver,.38,.14,-.78]])drum(motor,m,r,l,x,0,0);
 for(let j=0;j<16;j++){const g=grp(motor);g.rotation.x=pi*j/8;box(g,blue,1.08,.105,.063,.43,.672,0);drum(g,silver,.062,.08,.975,.777,0,6)}
 for(let i=0;i<4;i++){const s=i%2?-1:1;
 const path=new THREE.CatmullRomCurve3([V(-.6,s*.32,.32),V(-.48,s*.64,.57),V(.18,s*(.88+i*.055),.65),V(1,s*.75,.55)]);
 plc(motor,new THREE.TubeGeometry(path,18,.042,7),i<2?black:red)}
 const jacks=root('jacks');G.rams=[];
 for(const a of [-1.31,-.85,0,.85,1.31]){
 const g=grp(jacks);g.rotation.x=a;
 for(const [m,r,l,x] of [[yellow,.157,1.34,-.93],[black,.167,.1,-1.51],[gun,.17,.12,-.32],[silver,.14,.085,-1.61]])drum(g,m,r,l,x,0,-1.337,16);
 const d=drum(g,silver,.102,1,-1.72,0,-1.337,16),foot=drum(g,yellow,.212,.12,-1.78,0,-1.337,12);G.rams.push([d,foot])
 }
 // Precast segments with beveled joints, recessed fasteners and dark gaskets
 const segment=(p,a,b,len,R=1.59)=>{
 band(p,cement,0,1.27,R,len,a+.009,b-.009);
 for(const x of [-1,1])for(const v of [a+.14,b-.14]){
 const g=grp(p);g.rotation.x=v;drum(g,gun,.072,.032,x*len/2,0,-1.428,12);drum(g,silver,.044,.049,x*len/2,0,-1.428,6);
 plc(g,cyl(.045,.045,.025,8).rotateX(pi/2),gun,x*len*.32,0,-1.267)}
 };
 for(let i=0;i<6;i++){const a=-pi/2+i*pi/3;segment(root('seg'+i),a,a+pi/3,1.2)}
 for(const [key,r] of [['lining',1.59],['final',1.88]]){
 const p=root(key);for(let i=0;i<3;i++)segment(p,-pi/2+i*pi/3,-pi/2+(i+1)*pi/3,1.17,r);
 box(p,black,1.19,.093,.097,0,.76,-.97);box(p,ice,.77,.049,.108,0,.76,-.95);
 box(p,yellow,1.19,.091,.073,0,-.63,-1.059);
 // group static pieces by material
 const groups=new Map();p.updateMatrixWorld(true);p.traverse(q=>{if(q.isMesh){if(!groups.has(q.material))groups.set(q.material,[]);let g=q.geometry.clone().applyMatrix4(q.matrixWorld);groups.get(q.material).push(g.index?g.toNonIndexed():g)}});
 p.clear();for(const [m,gs] of groups)mm(mergeGeometries(gs),m,p);
 for(let i=1;i<20;i++){G[key+i]=p.clone();scene.add(G[key+i])}
 }
 G.chips=batch(scene,rockGeo(77,.9,0),soil,144);
 G.drops=batch(scene,new THREE.IcosahedronGeometry(1,0),phy(0x84e1fc,.08,'drop',{clearcoat:1}),128);
 const wet=patch(new THREE.MeshStandardMaterial({color:0x087e9d,roughness:.1,metalness:.48,envMapIntensity:2,normalMap:tex('Rock035','NormalGL'),normalScale:new THREE.Vector2(.38,.38)}),{key:'runoff',end:`float f=causticWeb(vWP.xz*3.,uT*2.);outgoingLight+=vec3(.11,.39,.52)*f*(.35+smoothstep(1.1,1.8,vWP.z));`});
 G.pool=mm(new THREE.PlaneGeometry(12,2.2,100,22).rotateX(-pi/2),wet,scene);
 for(let i=0;i<9;i++)G['earth'+i]=sbox(soil,scene,.39);
 const street=root('street');
 box(street,black,13,.16,3.8,0,.08,-1.46);
 for(let i=-7;i<=7;i++)box(street,white,.52,.018,.069,i*.85,.167,-1.16);
 for(let i=-4;i<=4;i++){
 const h=1.05+1.63*(.5+.5*Math.sin(i*7.72+2));
 const x=i*1.36;box(street,[white,yellow,blue][(i+6)%3],1.16,h,1.13,x,.16+h/2,-2.7,.046);box(street,white,1.22,.1,1.19,x,h+.18,-2.7);
 for(let j=0;j<h-.38;j+=.43)for(const s of [-1,0,1])box(street,black,.234,.26,.03,x+s*.325,.46+j,-2.125)
 }
 const car=(i)=>{const g=root('car'+i),m=[red,yellow,blue,white][i%4];box(g,m,1.4,.4,.74,0,.37,0,.11);box(g,black,.86,.37,.668,-.06,.653,0,.115);box(g,m,.82,.064,.695,-.06,.825,0,.03);
 for(const s of [-1,1]){box(g,light,.055,.13,.165,.699,.386,s*.21);for(const k of [-1,1]){plc(g,cyl(.197,.197,.124,18).rotateX(pi/2),tyre,.44*k,.2,s*.337);plc(g,cyl(.1,.1,.135,10).rotateX(pi/2),silver,.44*k,.2,s*.344)}}};
 for(let i=0;i<8;i++)car(i);
 for(let i=0;i<2;i++){const g=root('barr'+i);box(g,stripe,2.32,.37,.11,0,.61,0);for(const s of [-1,1]){box(g,red,.098,.77,.1,s*.96,.4,0);box(g,black,.32,.09,.48,s*.96,.045,0);plc(g,cyl(.105,.12,.16),light,s*.96,.877,0)}}
 const road=root('road');box(road,black,6,.15,4,0,-.075,0);for(let i=-3;i<=3;i++)box(road,white,.47,.01,.085,.87*i,.008,0);
 G.other=road.clone();scene.add(G.other);
 const lift=root('lift');box(lift,yellow,3.58,.31,.35,0,2.45,0,.07);box(lift,stripe,3.22,.185,.02,0,2.45,.182);
 for(const s of [-1,1]){plc(lift,cyl(.045,.045,13),gun,s*1.29,8.9,0);for(const k of [-1,1])plc(lift,cyl(.064,.064,1.23),silver,s*1.29,1.9,k*.42).rotation.x=-k*.65}
 const wagon=root('cart');box(wagon,yellow,3.22,.22,1.61,0,.4,0,.08);box(wagon,stripe,3.05,.16,.02,0,.4,.82);
 for(const s of [-1,1])for(const k of [-1,1]){plc(wagon,cyl(.205,.205,.22,16).rotateX(pi/2),gun,s*1.12,.207,k*.67);plc(wagon,cyl(.1,.1,.24,8).rotateX(pi/2),red,s*1.12,.207,k*.67)}
 const checks=coat(0xffffff);checks.map=paint(800,100,g=>{for(let i=0;i<32;i++)for(let j=0;j<4;j++){g.fillStyle=(i+j)%2?'#111625':'#fff';g.fillRect(i*25,j*25,25,25)}});
 for(let i=0;i<2;i++){const g=root('flag'+i);box(g,checks,2.23,.37,.035,1.115,0,0);box(g,red,2.23,.06,.048,1.115,.198,0)}
 const base=root('channel');box(base,cement,12,.31,1.83,0,1.545,1.38);box(base,gun,12,.16,.15,0,1.717,2.22);
 for(let i=-5;i<=5;i++){box(base,gun,.074,1.18,1.7,i, .85,1.34);box(base,yellow,.21,.081,.18,i,1.73,2.25)}
 const deck=root('deck');box(deck,gun,5.72,.16,1.16,0,1.63,2.65);box(deck,stripe,5.72,.11,.03,0,1.63,3.24);
 for(const s of [-1,1])box(deck,gun,.148,1.35,.148,s*1.81,.94,2.68);
 const pad=root('pad');box(pad,cement,5.42,.28,3.4,0,1.57,.5);for(const s of [-1,1])box(pad,gun,4.8,.36,.56,0,1.81,s*.98);
 G.wall=sbox(cement,scene);G.stop=sbox(stripe,scene);
 const arrow=root('arrow');box(arrow,red,1.39,.24,.12,.04,0,0,.08);for(const s of [-1,1])box(arrow,red,.83,.25,.13,-.45,.214*s,0,.08).rotation.z=s*.75;
 const train=root('train');
 for(let i=0;i<4;i++){
 const x=-3.66*i;box(train,white,3.51,1.63,1.53,x,1.015,0,.225);box(train,black,3.54,.652,1.56,x,1.29,0,.145);
 for(const s of [-1,1]){box(train,blue,3.52,.223,1.565,x,.792,0);box(train,red,3.46,.044,1.58,x,.626,0);
 for(let j=-2;j<=2;j++)box(train,white,.085,.67,.056,x+j*.58,1.286,s*.777);
 for(const k of [-1,1])plc(train,cyl(.192,.192,.15,16).rotateX(pi/2),gun,x+k*1.08,.195,s*.505)}
 box(train,gun,2.13,.134,1.02,x,1.88,0,.042);
 }
 for(const s of [-1,1]){box(train,light,.064,.155,.329,1.768,.76,.481*s,.026);box(train,black,.078,.187,.36,1.755,.445,s*.48)}
 box(train,ice,.062,.115,.58,1.775,1.73,0);
 const track=root('track');for(const s of [-1,1])box(track,silver,16,.144,.135,0,-.072,s*.506);for(let i=0;i<40;i++)box(track,gun,.19,.104,1.7,-7.8+i*.4,-.19,0);
 const ticket=root('ticket');box(ticket,yellow,5.4,2.67,.18,0,0,0,.185);
 label(ticket,5.23,2.49,0,0,.096,(g,w,h)=>{
 g.fillStyle='#ffe1a0';g.fillRect(0,0,w,h);g.fillStyle='#10314b';g.fillRect(0,0,w,105);g.fillStyle='#fff';g.font='900 65px NS';g.fillText('地下鉄　　片道きっぷ',43,77);g.fillStyle='#10314b';g.font='900 91px NS';g.fillText('出発駅 → 到着駅',56,245);g.fillStyle='#c5240f';g.font='900 118px NS';g.fillText('￥ ?,???,???,???',34,407);for(let i=0;i<163;i++)g.fillRect(42+i*5,441,1+i%4,48);g.strokeStyle='#10314b';g.setLineDash([12,9]);g.lineWidth=4;g.strokeRect(883,-12,151,550)});
 const purse=root('purse');for(const s of [-1,1]){const g=grp(purse);g.rotation.x=s*.54;box(g,red,1.38,.926,.184,0,.42,0,.19);box(g,black,1.26,.855,.096,0,.45,-s*.111,.14);box(g,yellow,1.45,.109,.16,0,.92,0,.05);plc(g,new THREE.SphereGeometry(.121,14,10),yellow,s*.108,1.046,0)}
 // Combine stationary details into material batches, preserving all moving pivots.
 for(const name of ['wheel','skin','lid','drive','street','cart','train','track',...Array.from({length:8},(_,i)=>'car'+i)]){
 const p=G[name],sets=new Map();p.updateMatrixWorld(true);
 p.traverse(o=>{if(!o.isMesh)return;let g=o.geometry.clone().applyMatrix4(o.matrixWorld);if(!sets.has(o.material))sets.set(o.material,[]);sets.get(o.material).push(g.index?g.toNonIndexed():g)});
 p.clear();for(const [m,gs] of sets)mm(mergeGeometries(gs),m,p)
 }
 G.beam=new THREE.PointLight(0xff8925,0,6);scene.add(G.beam);
}
