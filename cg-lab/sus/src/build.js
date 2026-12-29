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
export const cells=[];
for(let j=-6;j<=6;j++)for(let i=-6;i<=6;i++){
 const x=i+.5*j,y=j*.866025;if(Math.hypot(x,y)<5.35)cells.push([x,y])
}
cells.sort((a,b)=>Math.hypot(...a)-Math.hypot(...b));
function buildMac(scene){place(scene,'lawn');
 const red=phy(0xe53118,.32,'verm'),wine=phy(0x831d14,.45,'ox'),ink=phy(0x152337,.46,'navy'),yellow=phy(0xffb507,.29,'safety'),white=phy(0xfff6db,.34,'ivory'),windowM=metal(0x407798,.13,'glassS',''),steel=metal(0xebf4ff,.24,'brightS','outgoingLight+=vec3(.075,.10,.14);'),dark=metal(0x697689,.38,'deepS',''),wood=std('Planks012'),concrete=std('Rock030',{ns:.56,color:0xffffff}),lamp=glow(5,2.1,.3);
 const part=(p,m,g,x=0,y=0,z=0)=>{const a=mm(g,m,p);a.position.set(x,y,z);return a};
 const box=(p,m,w,h,d,x,y,z,r=0)=>part(p,m,r?ext(rr(w,h,r),d,Math.min(r*.35,d*.22)).translate(0,0,-d/2):bx(w,h,d),x,y,z);
 const wheel=(p,m,r,d,x,y,z,n=32)=>part(p,m,cyl(r,r,d,n).rotateX(Math.PI/2),x,y,z);
 const ball=(p,m,x,y,z,a,b,c)=>part(p,m,new THREE.SphereGeometry(1,32,20).scale(a,b,c),x,y,z);
 const line=(p,m,a,b,r)=>{const v=V(...a),w=V(...b),o=part(p,m,cyl(r,r,v.distanceTo(w),10));o.position.lerpVectors(v,w,.5);o.quaternion.setFromUnitVectors(V(0,1,0),w.sub(v).normalize());return o};
 const batch=(name,g,m,n)=>{const a=G[name]=new THREE.InstancedMesh(g,m,n);a.frustumCulled=false;a.receiveShadow=a.castShadow=true;scene.add(a);return a};
 concrete.color.setRGB(2.3,2.35,2.45);const both=[-1,1];
 // Wind chop, sky reflection and broken trails of sunlight
 const ocean=new THREE.ShaderMaterial({uniforms:{...U,norm:{value:tex('Rock030','NormalGL')},pier:{value:0}},vertexShader:`
 varying vec3 P;uniform float uT;
 void main(){P=(modelMatrix*vec4(position,1.)).xyz;
 P.y+=.055*sin(2.5*P.z+uT*2.7+sin(1.4*P.x))+.026*sin(4.*P.x+5.*P.z-uT*4.);
 gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`,
 fragmentShader:`varying vec3 P;uniform sampler2D norm;uniform float uT,uDusk,pier;
 void main(){
 vec2 p=P.xz,t=uT*vec2(.038,-.061);
 vec2 q=texture2D(norm,p*vec2(.14,.3)+t).xy+texture2D(norm,p.yx*.57-t).yx*.48-.74;
 vec3 n=normalize(vec3(q.x*.86,1.,q.y*.93+.085*cos(P.z*2.5+uT*2.7+sin(1.4*P.x))));
 vec3 v=normalize(cameraPosition-P),r=reflect(-v,n);
 float f=pow(1.-max(dot(n,v),0.),3.);
 vec3 col=mix(vec3(.006,.13,.27),vec3(.01,.55,.64),.44+q.x+.22*sin(p.x+p.y));
 col=mix(col,vec3(.47,.78,1.),f*.62);
 float a=length(vec2(abs(p.x)-2.52,max(abs(p.y)-1.2,0.)))+q.x*.4;
 col*=1.-pier*.6*(1.-smoothstep(.35,1.5,a));
 col+=pier*(1.-smoothstep(.43,.78,a))*smoothstep(-.13,.22,q.y);
 col*=mix(vec3(1.),vec3(.42,.43,.64),uDusk);
 float l=max(dot(r,normalize(vec3(.24,.64,-1.))),0.);
 col+=mix(vec3(1.),vec3(1.7,.58,.15),uDusk)*(pow(l,35.)*.42+pow(l,420.)*4.+smoothstep(.51,.66,q.y));
 gl_FragColor=vec4(col,1.);}`});
 G.ocean=mm(new THREE.PlaneGeometry(42,42,160,160).rotateX(-Math.PI/2),ocean,scene);G.ocean.castShadow=false;
 const tank=patch(new THREE.MeshStandardMaterial({color:0x18afd0,roughness:.2,transparent:true,opacity:.66,depthWrite:false}),{key:'deepSea',end:`
 float h=smoothstep(.67,4.,vWP.y);
 float ribbon=sin(4.*vWP.x+uT+sin(3.*vWP.y+uT*1.6));
 outgoingLight=mix(vec3(.002,.032,.105),vec3(.01,.46,.58),h)*(.88+.12*ribbon);
 outgoingLight+=vec3(.17,.63,.74)*causticWeb(vWP.xy*1.7,uT)*.27*h*h;
 diffuseColor.a=1.-h*.5;`});
 G.depth=mm(new THREE.PlaneGeometry(17,3.2),tank,scene);G.depth.castShadow=false;
 G.bottom=mm(boxUV(bx(17,.6,14),.32),soilMat(),scene);
 for(const s of both){
 const g=G['pier'+s]=grp(scene);
 for(const z of both){
 part(g,concrete,blockGeo(45,1.24,1.55,1.18,.09,.014),0,.775,z);
 box(g,dark,1.02,.16,1,0,1.58,z,.04);
 box(g,red,.48,5.68,.46,0,4.47,z,.045);
 for(const k of both)box(g,wine,.074,5.57,.49,k*.17,4.47,z);
 for(let i=0;i<5;i++){
 const y=1.78+1.31*i;box(g,red,.58,.17,.57,0,y,z,.026);
 for(const x of both)wheel(g,steel,.036,.04,.18*x,y,z+.295,6)}
 box(g,white,.52,.32,.5,0,6.74,z,.025);
 box(g,wine,.61,.16,.6,0,7.32,z,.025);
 wheel(g,dark,.225,.45,0,7.43,z);wheel(g,steel,.105,.49,0,7.43,z);
 ball(g,lamp,0,7.69,z,.076,.105,.076);
 }
 for(const y of [1.8,3.09,5.71,7.02]){box(g,red,.41,.24,2,0,y,0,.03);
 for(const k of both)line(g,wine,[0,y-.58,k],[0,y,k*.4],.088)}
 const cliff=G['cliff'+s]=grp(scene);
 for(let i=0;i<5;i++)part(cliff,std('Rock030'),blockGeo(i+18,3,4.6,1,.24,.12),.12*Math.sin(i*7),2,i-2);
 box(cliff,std('Ground054'),3,.18,5,0,4.33,0,.07);
 for(const z of both)box(cliff,wood,.21,1.36,.23,-s*1.35,4.93,z*.82,.04)
 }
 // Short spans and lifting tackle
 for(const [k,m,n] of [['rope',yellow,220],['stay',steel,200],['tie',ink,260],['hot',lamp,120],['bar',red,90]])batch(k,cyl(1,1,1,10),m,n);
 batch('board',boxUV(bx(.29,.15,1.83),.6),wood,20);
 batch('mesh',bx(1,1,1),steel,290);
 batch('mist',new THREE.IcosahedronGeometry(1,0),white,90);
 for(let i=-10;i<=10;i++){
 const d=G['road'+i]=grp(scene);
 box(d,ink,.494,.23,1.72,0,-.115,0,.022);
 box(d,white,.28,.012,.055,0,.006,0);
 for(const s of both){
 box(d,red,.495,.17,.1,0,-.14,s*.866);
 box(d,white,.49,.07,.08,0,.04,s*.81);
 box(d,dark,.04,.28,.04,0,.17,s*.81);
 box(d,steel,.502,.047,.045,0,.32,s*.81);
 wheel(d,yellow,.04,.06,0,-.14,s*.914,6)}
 }
 {const g=G.car=grp(scene);
 box(g,yellow,1.74,.46,.94,0,.48,0,.13);box(g,windowM,1.08,.56,.86,-.1,.83,0,.18);
 box(g,yellow,.88,.08,.88,-.1,1.105,0,.036);box(g,yellow,.072,.5,.885,-.19,.83,0);
 for(const s of both){for(const z of both){wheel(g,ink,.247,.18,s*.55,.25,z*.46);wheel(g,steel,.136,.192,s*.55,.25,z*.47)}
 box(g,lamp,.06,.14,.2,.87,.54,s*.3,.03)}}
 {const g=G.heli=grp(scene);
 ball(g,yellow,0,0,0,1,.66,.61);ball(g,windowM,.32,.11,0,.78,.553,.59);
 box(g,red,0.9,.22,.57,-.17,.64,0,.09);
 line(g,yellow,[-.68,.06,0],[-2.22,.44,0],.127);
 box(g,red,.27,.84,.11,-2.15,.54,0,.065).rotation.z=.28;
 for(const s of both){line(g,ink,[-.78,-.88,s*.45],[.94,-.88,s*.45],.046);
 for(const x of both)line(g,dark,[x*.43,-.36,s*.31],[x*.43,-.88,s*.45],.042);
 ball(g,lamp,-.5,.03,s*.53,.072,.075,.075)}
 line(g,steel,[0,.65,0],[0,1,0],.066);
 G.rotor=grp(g);G.rotor.position.y=1;G.tail=grp(g);G.tail.position.set(-2.16,.54,.125);
 for(const a of [0,1.571]){box(G.rotor,ink,4.2,.05,.135,0,0,0).rotation.y=a;box(G.tail,white,.87,.085,.043,0,0,0).rotation.z=a}}
 {const g=G.winch=grp(scene);
 wheel(g,dark,1.1,1,0,0,0);
 const rack=G.frameW=grp(scene);
 box(rack,concrete,2.85,.36,2.1,0,.18,0,.064);
 box(rack,ink,2.34,.18,1.8,0,.42,0,.055);
 for(const s of both){
 box(rack,red,.29,2.52,.4,.64*s,1.6,-.79,.033).rotation.z=s*.36;
 wheel(rack,steel,.084,.071,.91*s,.44,.9,6)}
 wheel(rack,dark,.41,.73,0,2.83,-.74);
 for(const z of both)wheel(g,yellow,1.34,.15,0,0,z*.55);
 wheel(g,ink,.96,.06,0,0,.65);wheel(g,steel,.43,.16,0,0,.7);
 for(let i=0;i<8;i++){const a=i*.7854;box(g,yellow,.14,.65,.07,.7*Math.sin(a),.7*Math.cos(a),.7,.023).rotation.z=-a;wheel(g,dark,.066,.07,.31*Math.sin(a),.31*Math.cos(a),.8,6)}
 G.knot=grp(scene);for(let i=-2;i<=2;i++)part(G.knot,i<0?red:yellow,new THREE.TorusGeometry(.225,.091,10,28).rotateY(1.57).rotateZ(.24),i*.135,0,0)}

 // Cold drawn wire with chamfered cut ends
 const wire=lathe([[.51,-1],[.51,-.002],[.46,0],[0,0]],16).rotateX(Math.PI/2);
 const zipped=G.zipped=mm(new THREE.BufferGeometry(),steel,scene);
 const ix=[],N=cells.length*25*9;
 for(let i=0;i<cells.length;i++)for(let j=0;j<24;j++)for(let k=0;k<8;k++){
 const a=(i*25+j)*9+k;ix.push(a,a+1,a+9,a+1,a+10,a+9)}
 zipped.geometry.setIndex(ix);for(const attr of ['position','normal'])zipped.geometry.setAttribute(attr,new THREE.BufferAttribute(new Float32Array(N*3),3));
 const wires=batch('wires',wire,steel,cells.length);
 cells.forEach(([x,y],i)=>{const f=.66+.34*(.5+.5*Math.sin(i*27));wires.setColorAt(i,new THREE.Color(f,f,f))});
 for(let i=0;i<10;i++){
 const g=G['jaw'+i]=grp(scene);
 const sec=(m,a,b,z,d)=>{const sh=new THREE.Shape();sh.absarc(0,0,b,1.268,1.874,false);sh.absarc(0,0,a,1.874,1.268,true);sh.closePath();part(g,m,ext(sh,d,.016),0,0,z)};
 sec(dark,1.86,2.34,-1.5,1.32);sec(yellow,2.34,2.95,-1.4,1.16);
 sec(steel,1.845,1.97,-1.52,1.36);
 box(g,ink,.5,1.36,.53,0,3.57,-.87,.08);
 for(const s of both){wheel(g,ink,.125,.07,s*.44,2.57,-.2);wheel(g,steel,.088,.11,s*.44,2.57,-.17,6)}
 box(g,lamp,.32,.065,.06,0,2.63,-.19)
 }
 G.cuff=grp(scene);
 part(G.cuff,steel,lathe([[1.78,-2],[1.91,-2],[1.91,0],[1.88,.03],[1.78,.03]],80).rotateX(Math.PI/2));
 for(const z of [-.3,-1.76])part(G.cuff,yellow,new THREE.TorusGeometry(1.92,.062,10,64),0,0,z);
 const cable=G.cable=grp(scene);
 for(const [x,y] of cells)part(cable,steel,wire,x*.316,y*.316,0).scale.set(.316,.316,10);
 for(const z of [-.27,-4.6,-8.9]){wheel(cable,dark,1.858,.47,0,0,z,64);wheel(cable,yellow,1.87,.12,0,0,z,64)}
 const scale=G.measure=grp(scene);
 box(scale,yellow,.08,3.65,.09,0,0,0);
 for(const s of both)box(scale,yellow,.76,.087,.09,-.24,s*1.82,0);
 const label=new THREE.MeshBasicMaterial({map:paint(384,160,(g,w,h)=>{g.fillStyle='#ffbc00';g.fillRect(0,0,w,h);g.fillStyle='#111827';g.font='bold 128px Arial';g.textAlign='center';g.fillText('1 m',w/2,125)})});
 part(scale,label,new THREE.PlaneGeometry(1.74,.725),0,0,.1);
 const hook=G.hoist=grp(scene);box(hook,yellow,1.2,.98,.61,0,0,0,.14);
 wheel(hook,dark,.38,.68,0,0,0);wheel(hook,steel,.22,.77,0,0,0,6);
 for(const s of both)line(hook,ink,[s*.31,.34,0],[s*.31,9,0],.046);
 const bob=G.reel=grp(scene);wheel(bob,dark,.33,1.97,0,0,0);
 for(const s of both){wheel(bob,yellow,.41,.1,0,0,s);wheel(bob,steel,.17,.16,0,0,s,6)}
 G.flash=new THREE.PointLight(0xff9d35,60,8);scene.add(G.flash);
 G.rim=new THREE.DirectionalLight(0xffb467,3);scene.add(G.rim);
 // Batch rigid shapes that move together.
 for(const g of [G.cable,G['pier-1'],G.pier1,...Array.from({length:10},(_,i)=>G['jaw'+i])]){
 const bins=new Map();
 for(const m of [...g.children]){
 if(!bins.has(m.material))bins.set(m.material,[]);
 m.updateMatrix();const geometry=m.geometry.index?m.geometry.toNonIndexed():m.geometry.clone();
 bins.get(m.material).push(geometry.applyMatrix4(m.matrix));g.remove(m)
 }
 bins.forEach((list,m)=>mm(mergeGeometries(list),m,g))
 }
}
