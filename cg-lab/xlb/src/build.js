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
// ---------------- 小籠包. TT = top of the round chopping block
export const TT=1.57;
const cur=(P,n=40)=>{const c=new THREE.CatmullRomCurve3(P.map(p=>V(p[0],p[1],0)),false,'centripetal');return c.getSpacedPoints(n).map(p=>[Math.max(0,p.x),p.y])};
const NU=44,NP=108;
export const P_BUN=cur([[0,0],[.9,0],[1.6,.1],[2.05,.6],[2.02,1.2],[1.62,1.8],[.95,2.25],[.46,2.5],[.3,2.72],[.42,2.98],[.2,3.08],[0,3.0]],NU);
const P_CUP=cur([[0,0],[.8,0],[1.4,.1],[1.85,.6],[2.0,1.2],[2.05,1.8],[2.15,2.35],[2.35,2.8]],NU),P_FLAT=[...Array(NU+1)].map((_,i)=>[i/NU*3.0,.05]);
const IN=cur([[0,.2],[1.0,.2],[1.5,.28],[1.84,.7],[1.8,1.2],[1.42,1.68],[.8,2.05],[.3,2.25],[0,2.28]],30),ME=cur([[0,.32],[.8,.32],[1.25,.6],[1.3,1.0],[1.0,1.4],[.5,1.6],[0,1.66]],24);
function revol(nu_,np_,mat,p){const g=new THREE.BufferGeometry(),n=(nu_+1)*(np_+1),pos=new Float32Array(n*3),ix=[];for(let i=0;i<nu_;i++)for(let j=0;j<np_;j++){const a=i*(np_+1)+j;ix.push(a,a+np_+1,a+1,a+1,a+np_+1,a+np_+2)}g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setIndex(ix);const m=mm(g,mat,p);
 // f(u,phi01)->[r,y,phi]
 m.userData.up=f=>{for(let i=0;i<=nu_;i++)for(let j=0;j<=np_;j++){const[r,y,a]=f(i/nu_,j/np_,i),k=(i*(np_+1)+j)*3;pos[k]=Math.cos(a)*r;pos[k+1]=y;pos[k+2]=Math.sin(a)*r}g.attributes.position.needsUpdate=true;g.computeVertexNormals();
  const N=g.attributes.normal.array;for(let i=0;i<=nu_;i++){const a=i*(np_+1)*3,b=a+np_*3;if(Math.hypot(pos[a]-pos[b],pos[a+1]-pos[b+1],pos[a+2]-pos[b+2])<1e-3)for(let q=0;q<3;q++){const s=(N[a+q]+N[b+q])/2;N[a+q]=N[b+q]=s}}return m};return m}
const face=P=>{const s=new THREE.Shape();P.forEach((p,i)=>i?s.lineTo(p[0],p[1]):s.moveTo(p[0],p[1]));for(let i=P.length-1;i>=0;i--)s.lineTo(-P[i][0],P[i][1]);return new THREE.ShapeGeometry(s)};
const amber=(k,op=.9)=>phy(0xf0a02c,.06,k,{clearcoat:1,transparent:op<1,opacity:op,emissive:0x6a3200,emissiveIntensity:.55});
// c: 0 flat 1 cup 2 bun. o.half back half only, o.tear 0..1 split at the front, o.pl 0..1 pleats made so far
export function bao(m,c,o={}){const pl=o.pl??clamp(c-1),tear=o.tear||0,sag=o.sag||0;return m.userData.up((u,v,i)=>{const a=c<1?P_FLAT[i]:P_CUP[i],b=c<1?P_CUP[i]:P_BUN[i],k=c<1?c:c-1;let r=lerp(a[0],b[0],k),y=lerp(a[1],b[1],k);let ph=o.half?Math.PI+v*Math.PI:Math.PI/2+v*Math.PI*2;
  const w=ss(.3,.72,u)*(1-.35*ss(.86,1,u)),on=pl>=1?1:ss(0,.06,pl-v+.0);r*=1+w*on*(.10*Math.cos(18*ph+u*3.2)+.02);if(c>=1&&pl<1)r*=1+.10*ss(.6,1,u)*(1-on);if(c<1.2)y+=.10*Math.sin(5*ph)*ss(.6,1,u)*(.4+c);
  if(tear){const g=tear*.62*Math.sin(clamp((u-.12)/.8)*Math.PI);ph=Math.PI/2+g+v*(Math.PI*2-2*g);r*=1+.12*tear*Math.sin(clamp((u-.12)/.8)*Math.PI)*Math.exp(-Math.min(v,1-v)*18)}
  if(sag)y-=sag*Math.exp(-r*r*.55);if(o.f)[r,y]=o.f(r,y,ph,u);return[r,y,ph]})}
// flowing soup sheet: down the block, over the ground
const FL=[[0,.05],[1,.05],[2.2,.05],[3.05,.05],[3.3,-.02],[3.42,-.3],[3.44,-.8],[3.5,-1.18],[3.8,-1.27],[4.4,-1.275],[5.2,-1.28]];const FC=new THREE.CatmullRomCurve3(FL.map(p=>V(p[0],p[1],0)),false,'centripetal');const FP=FC.getSpacedPoints(200);
export function flow(m,k,t=0){return m.userData.up((u,v)=>{const ph=v*Math.PI*2,kk=clamp(k*(1+.16*Math.sin(ph*5+1)+.10*Math.sin(ph*11+2)*(k>.5)));const p=FP[Math.round(clamp(u*kk)*200)];const th=.05*(1-ss(.85,1,u))+.012*Math.sin(ph*9+t*9+u*20)*ss(.1,.5,u);const v2=p.y<-.1&&p.y>-1.2;return[Math.max(.001,p.x+(v2?th:0)),p.y+(v2?0:th)-(u>.985?.05:0),ph]})}
// dough round, cut in front: hc centre, he edge, R radius
export function dough(G0,R,hc,he){const P=[...Array(31)].map((_,i)=>{const u=i/30,h=lerp(he,hc,1-ss(.12,.86,u));return[R*Math.min(1,u*1.02),i==30?0:h*Math.sqrt(1-Math.pow(clamp((u-.9)/.1),2)*.9)]});G0.userData.a.userData.up((u,v)=>{const q=P[Math.round(u*30)];return[q[0],q[1],Math.PI+v*Math.PI]});const f=G0.userData.f;f.geometry.dispose();f.geometry=face([[0,0],...P.slice().reverse().map(p=>p)].slice(0,1).concat([[R,0]],P.slice().reverse()));return G0}
function buildMac(scene){place(scene,'kitchen');
 const stp=metal(0xe6e2da,.3,'stp','');const gdp=phy(0xf0b13c,.3,'gdp',{metalness:.7});G.am=amber('fl',.86);G.wa=phy(0x4db8ee,.06,'wa',{clearcoat:1,transparent:true,opacity:.8});
 const skin=phy(0xfff1dc,.42,'skin',{clearcoat:.35}),skinE=phy(0xf6dfbd,.6,'skin',{clearcoat:.1});
 G.block=grp(scene);{const w=std('Wood049',{color:0xffdfb4}),pr=[[0,0],[3.2,0],[3.35,.12],[3.35,1.15],[3.2,1.3],[0,1.3]];mm(lathe(pr,72),w,G.block);for(const y of[.32,.95])mm(new THREE.TorusGeometry(3.36,.06,10,72).rotateX(Math.PI/2).translate(0,y,0),G.br,G.block)}
 G.bao=grp(scene);G.bao.userData.m=revol(NU,NP,skin,G.bao);
 G.cut=grp(scene);{const g=G.cut;g.userData.m=revol(NU,NP/2,skin,g);bao(g.userData.m,2,{half:true});
  g.userData.sk=mm(face(P_BUN),skinE,g);const fi=g.userData.fill=mm(face(IN),amber('am',1),g);fi.position.z=.02;
  const mt=paint(512,512,(c,w,h)=>{c.fillStyle='#e58f7f';c.fillRect(0,0,w,h);const r=rng(5);for(let i=0;i<900;i++){c.fillStyle=['#f3b3a2','#d5705f','#f7cdbd','#c95f52'][i%4];c.beginPath();c.ellipse(r()*w,r()*h,6+r()*13,4+r()*8,r()*3,0,Math.PI*2);c.fill()}for(let i=0;i<70;i++){c.fillStyle=i%2?'#5fae3e':'#a8dc6a';c.beginPath();c.ellipse(r()*w,r()*h,7,4,r()*3,0,Math.PI*2);c.fill()}});mt.wrapS=mt.wrapT=THREE.RepeatWrapping;mt.repeat.set(.4,.4);G.meatM=patch(new THREE.MeshPhysicalMaterial({map:mt,roughness:.45,clearcoat:.5,side:THREE.DoubleSide}),{key:'meat',end:'outgoingLight+=diffuseColor.rgb*.12;'});
  g.userData.meat=mm(face(ME),G.meatM,g);g.userData.meat.position.z=.05;
  const oc=new THREE.Vector2();const pt=[];const r=rng(12);while(pt.length<34){const x=(r()*2-1)*1.7,y=.35+r()*1.7;const lim=x=>{let b=0;for(const p of IN)if(Math.abs(p[1]-y)<.06)b=Math.max(b,p[0]);return b};if(Math.abs(x)<lim()-.2&&!pt.some(q=>Math.hypot(q[0]-x,q[1]-y)<.3))pt.push([x,y,r()*3]);if(r()<.0005)break}g.userData.pt=pt;
  g.userData.jel=new THREE.InstancedMesh(new THREE.BoxGeometry(.27,.27,.2,2,2,2),amber('am',1),pt.length);g.userData.jel.castShadow=true;g.userData.jel.frustumCulled=false;g.add(g.userData.jel)}
 G.flow=grp(scene);G.flow.userData.m=revol(60,120,G.am,G.flow);
 G.pool=mm(new THREE.CylinderGeometry(1,1,.06,60),amber('fl',.86),scene);
 {const g=G.ladle=grp(scene);mm(lathe([[0,0],[.5,.05],[.85,.3],[.98,.75],[1.03,.78],[.93,.3],[.55,-.05],[0,-.1]],48),stp,g);const s=mm(new THREE.CircleGeometry(.93,40).rotateX(-Math.PI/2),amber('am',1),g);s.position.y=.62;g.userData.s=s;mm(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(.98,.7,0),V(1.6,1.6,0),V(2.4,2.9,0),V(2.7,3.0,0)]),30,.1,10),stp,g)}
 {const g=G.funnel=grp(scene);mm(lathe([[.24,0],[.28,.75],[1.25,1.9],[1.32,1.9],[.36,.72],[.3,0]],48),gdp,g);g.userData.s=mm(new THREE.CircleGeometry(1.05,40).rotateX(-Math.PI/2),amber('am',1),g);g.userData.s.position.y=1.7}
 {const g=G.syr=grp(scene);const b=g.userData={};mm(cyl(.62,.62,2.6,40).translate(0,2.3,0),glassMat('sy'),g);b.l=mm(cyl(.55,.55,1,40).translate(0,.5,0),amber('am',1),g);b.p=grp(g);mm(cyl(.56,.56,.22,40),phy(0x39434d,.5,'blk'),b.p);mm(cyl(.12,.12,2.6,16).translate(0,1.3,0),phy(0xf4f6f8,.4,'pl'),b.p);mm(cyl(.62,.62,.14,40).translate(0,2.6,0),phy(0xf4f6f8,.4,'pl'),b.p);mm(cyl(.95,.95,.13,40).translate(0,3.62,0),phy(0xf4f6f8,.4,'pl'),g);mm(cyl(.6,.16,.35,40).translate(0,.85,0),phy(0xf4f6f8,.4,'pl'),g);mm(cyl(.07,.045,1.1,14).translate(0,.25,0),stp,g)}
 {const q=paint(256,256,(c,w,h)=>{c.fillStyle='#cfeeff';c.fillRect(0,0,w,h);c.strokeStyle='rgba(255,255,255,.95)';c.lineWidth=5;const r=rng(3);for(let i=0;i<9;i++){c.beginPath();let x=r()*w,y=r()*h;c.moveTo(x,y);for(let j=0;j<4;j++)c.lineTo(x+=(r()-.5)*150,y+=(r()-.5)*150);c.stroke()}});G.ice=mm(ext(rr(1.7,1.5,.22),1.6,.12).translate(0,.75,-.8),patch(new THREE.MeshPhysicalMaterial({map:q,roughness:.08,clearcoat:1,transparent:true,opacity:.86}),{key:'ice',end:'outgoingLight+=vec3(.05,.12,.18);'}),scene)}
 {const g=G.pot=grp(scene);mm(lathe([[0,0],[2.3,0],[2.55,.2],[2.6,2.7],[2.75,2.78],[2.75,2.86],[2.48,2.86],[2.42,.3],[0,.2]],72),stp,g);for(const s of[1,-1])mm(new THREE.TorusGeometry(.42,.1,12,24,Math.PI).rotateZ(-s*Math.PI/2).translate(s*2.6,2.1,0),phy(0x39434d,.5,'blk'),g);g.userData.s=mm(new THREE.CircleGeometry(2.46,60).rotateX(-Math.PI/2),amber('fl',.86),g);g.userData.s.position.y=2.45;
  const bone=mergeGeometries([cyl(.13,.13,1.1,14),new THREE.SphereGeometry(.2,14,10).translate(.12,.58,0),new THREE.SphereGeometry(.2,14,10).translate(-.12,.58,0),new THREE.SphereGeometry(.2,14,10).translate(.12,-.58,0),new THREE.SphereGeometry(.2,14,10).translate(-.12,-.58,0)].map(nu));bone.computeVertexNormals();G.bones=new THREE.InstancedMesh(bone,phy(0xfff6e2,.5,'bone'),9);G.skinP=new THREE.InstancedMesh(ext(rr(.95,.7,.15),.2,.06),phy(0xf7c3a8,.35,'pskin'),10);for(const m of[G.bones,G.skinP]){m.castShadow=true;m.frustumCulled=false;scene.add(m)}}
 G.flame=grp(scene);
 {const g=G.tray=grp(scene);mm(ext(rr(6.0,4.4,.5),.16,.05).rotateX(-Math.PI/2),stp,g);const w=new THREE.Shape(rr(6.0,4.4,.5).getPoints(8));w.holes.push(new THREE.Path(rr(5.7,4.1,.42).getPoints(8)));mm(ext(w,.75,.04).rotateX(-Math.PI/2),stp,g)}
 G.jelly=mm(new THREE.BoxGeometry(1,1,1,30,8,20).translate(0,.5,0),amber('jl',.93),scene);{const p=G.jelly.geometry.attributes.position;G.jelly.userData.b=p.array.slice();G.jelly.userData.up=(W0,H0,D0,wob,t)=>{const b=G.jelly.userData.b;for(let i=0;i<p.count;i++){let x=b[i*3],y=b[i*3+1],z=b[i*3+2];const e=Math.pow(Math.max(Math.abs(x),Math.abs(z))*2,8)*.05;p.array[i*3]=x*W0*(1-.03*y)+wob*.35*y*Math.sin(t*15);p.array[i*3+1]=y*H0*(1-e*y)+wob*y*.14*Math.sin(x*7+t*17)*Math.cos(z*5);p.array[i*3+2]=z*D0+wob*.2*y*Math.cos(t*13)}p.needsUpdate=true;G.jelly.geometry.computeVertexNormals()}}
 G.cubes=new THREE.InstancedMesh(new THREE.BoxGeometry(.3,.3,.3,1,1,1),amber('am',1),240);G.cubes.castShadow=G.cubes.receiveShadow=true;G.cubes.frustumCulled=false;scene.add(G.cubes);
 {const g=G.knife=grp(scene);const s=new THREE.Shape();s.moveTo(0,0);s.lineTo(3.4,0);s.quadraticCurveTo(3.55,0,3.55,.2);s.lineTo(3.5,1.55);s.lineTo(0,1.45);s.lineTo(0,0);mm(ext(s,.09,.03).translate(0,0,-.045),stp,g);mm(cyl(.17,.2,1.7,18).rotateZ(Math.PI/2).translate(-.85,1.05,0),std('Wood049',{color:0x9a5a35}),g)}
 {const g=new THREE.SphereGeometry(1,60,36);const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),k=1+.12*noise(x*3+5,y*3+z*3)+.05*noise(x*9,z*9+y*7);p.setXYZ(i,x*k,Math.max(-.25,y*k),z*k)}g.computeVertexNormals();G.mound=mm(g,(()=>{const m=G.meatM.clone();m.map=G.meatM.map.clone();m.map.repeat.set(3,2);m.map.needsUpdate=true;m.onBeforeCompile=G.meatM.onBeforeCompile;m.customProgramCacheKey=G.meatM.customProgramCacheKey;return m})(),scene)}
 {const g=G.pin=grp(scene);const w=std('Wood049',{color:0xffcf95});mm(cyl(.34,.34,2.6,28).rotateX(Math.PI/2),w,g);for(const s of[1,-1])mm(new THREE.CapsuleGeometry(.15,.6,6,14).rotateX(Math.PI/2).translate(0,0,s*1.7),phy(0xc84a2e,.4,'hd'),g)}
 {const g=G.dough=grp(scene);g.userData.a=revol(30,60,skin,g);g.userData.f=mm(new THREE.BufferGeometry(),skinE,g)}
 {const g=G.steamer=grp(scene);const w=std('Wood049',{color:0xf0c27c}),w2=std('Wood049',{color:0xc98d4a});mm(new THREE.LatheGeometry([[3.0,0],[3.25,0],[3.25,1.5],[3.0,1.5],[3.0,0]].map(p=>new THREE.Vector2(...p)),60,Math.PI/2,Math.PI),w,g);for(const y of[.18,1.3])mm(new THREE.TorusGeometry(3.27,.08,8,60,Math.PI).rotateX(-Math.PI/2).translate(0,y,0),w2,g);for(let i=0;i<13;i++){const x=-2.7+i*.45,l=Math.sqrt(9-x*x);mm(bx(.3,.12,l,x,.22,-l/2),w2,g)}
  const lid=G.lid=grp(scene);mm(lathe([[0,.95],[1.2,.88],[2.4,.6],[3.2,.12],[3.3,0],[3.2,0],[0,.8]],60),w,lid);mm(new THREE.TorusGeometry(3.27,.1,8,60).rotateX(Math.PI/2).translate(0,.06,0),w2,lid);mm(new THREE.TorusGeometry(.3,.08,8,20,Math.PI).translate(0,.92,0),w2,lid)}
 {const g=G.renge=grp(scene);const m=phy(0xc9281e,.15,'pl',{clearcoat:1}),q=new THREE.SphereGeometry(1,40,20,0,Math.PI*2,Math.PI/2,Math.PI/2);mm(q.clone().scale(2.5,1.1,2.2),m,g);mm(new THREE.TorusGeometry(1,.035,10,60).rotateX(Math.PI/2).scale(2.5,1.6,2.2),phy(0xf0b13c,.3,'gdp',{metalness:.7}),g);const h=mm(bx(3.2,.22,.8,0,0,0),m,g);h.position.set(3.6,.75,0);h.rotation.z=.5;g.userData.s=mm(new THREE.CircleGeometry(1,48).rotateX(-Math.PI/2).scale(2.2,1,1.95),amber('am',1),g);g.userData.s.position.y=-.35}
}
// cut bun state: melt 0 (jelly in meat) .. 1 (soup)
export function cutBun(t,melt,sc=1){const u=G.cut.userData;const s=lerp(1.36,1.0,melt);u.meat.scale.set(s*lerp(1.0,1,melt),lerp(1.32,1,melt),1);u.meat.position.set(0,lerp(-.22,0,melt)+.03*Math.sin(t*3)*melt,.05);const m=u.jel;m.visible=melt<.999;for(let i=0;i<m.count;i++){const p=u.pt[i];if(!p)break;const k=clamp(1.25-melt*1.6-(i%7)*.06);O.position.set(p[0],p[1]-melt*.25,.1);O.rotation.set(0,0,p[2]);O.scale.set(k,k*(1-.3*melt),k);O.updateMatrix();m.setMatrixAt(i,O.matrix)}m.instanceMatrix.needsUpdate=true}
