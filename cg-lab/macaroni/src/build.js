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
export const rc=y=>y>6.9?2.15:y>5.5?lerp(1.0,2.15,(y-5.5)/1.4):1.0; // inside of the die
export const EX=4.7,TOP=9.7,PR=.55,PB=5.0,PT=6.7;
export const pr=y=>y<PB?PR:y>PT?0:PR*Math.sqrt(Math.max(0,1-Math.pow(clamp((y-6.0)/.7),2)));
// macaroni piece, bend in total angle b, length l
export const macGeo=(b=1.5,l=3.4,ro=.95,ri=.55)=>sweep(new THREE.BufferGeometry(),[FULL],u=>{const R=l/b,a=(u-.5)*b;return{x:R*(1-Math.cos(a))-R*.18,y:R*Math.sin(a),th:-a*1,ri,ro}},24);
function buildMac(scene){
 const dm=G.dm=phy(0xffffff,.55,'dg',{clearcoat:.2}),dry=G.dry=phy(0xf7cf63,.3,'dr',{clearcoat:.8});
 dm.color.setRGB(1.12,.86,.46);const steel=G.stl=patch(new THREE.MeshStandardMaterial({color:0xaebccb,roughness:.42,metalness:.35,envMapIntensity:1.3,side:THREE.DoubleSide}),{key:'mst'});
 const red=phy(0xe5301f,.35,'rl');
 // die: cut half and whole
 const df=u=>{const y=lerp(EX,TOP,u);return{x:0,y,ri:rc(y),ro:2.9}};
 {const g=G.die=grp(scene);mm(sweep(new THREE.BufferGeometry(),[HALF],df),steel,g);for(const s of[1,-1]){const l=mm(new THREE.CylinderGeometry(.2,.2,8.6,16),red,g);l.position.set(s*3.05,4.6,-.9)}}
 {const g=G.dieF=grp(scene);mm(sweep(new THREE.BufferGeometry(),[FULL],df),steel,g);for(const s of[1,-1]){const l=mm(new THREE.CylinderGeometry(.2,.2,8.6,16),red,g);l.position.set(s*3.05,4.6,-.4)}}
 G.dgh=mm(new THREE.BufferGeometry(),dm,scene);G.ndl=mm(new THREE.BufferGeometry(),dm,scene);G.sp3=mm(new THREE.BufferGeometry(),dm,scene);
 // pin (tip up) and spider
 {const P=[[0,0]];for(let i=0;i<=20;i++){const y=lerp(PB,PT,i/20);P.push([Math.max(pr(y+1e-4),i==20?0:.02),y-PB])}G.pin=grp(scene);mm(lathe(P,48),phy(0x2f7de0,.25,'pi',{clearcoat:1}),G.pin)}
 {const g=G.spd=grp(scene);mm(sweep(new THREE.BufferGeometry(),[FULL],u=>({x:0,y:lerp(-.5,.5,u),ri:2.15,ro:2.9}),4),steel,g);G.lg=[0,1,2].map(i=>{const q=grp(g);q.rotation.y=-(i*2*Math.PI/3+Math.PI/2);const b=new THREE.BoxGeometry(1.7,.62,.26);b.translate(-.85,0,0);const m=mm(b,phy(0xffb61e,.3,'lg'),q);m.position.x=2.2;return m})}
 // piston
 G.pis=mm(lathe([[0,0],[2.1,0],[2.1,.5],[.4,.6],[.4,2.4],[1.0,2.4],[1.0,2.6],[0,2.6]],44),phy(0xffb61e,.35,'cl'),scene);
 // dough ball, sticks
 {const g=new THREE.SphereGeometry(1,60,44);const p=g.attributes.position;for(let i=0;i<p.count;i++){const v=V(p.getX(i),p.getY(i),p.getZ(i));v.multiplyScalar(1+.09*fbm(v.x*1.6,v.y*1.6,v.z*1.6,3));p.setXYZ(i,v.x,v.y,v.z)}g.computeVertexNormals();G.bal=mm(g,dm,scene)}
 {const c=new THREE.CylinderGeometry(.16,.16,4.4,20);c.translate(0,2.2,0);for(let i=0;i<4;i++)G['stk'+i]=mm(c,phy(0xb9783c,.6,'sk2'),scene)}
 for(let i=0;i<9;i++){const g=G['sh'+i]=grp(scene);const o=mm(sweep(new THREE.BufferGeometry(),[FULL],u=>({x:0,y:lerp(0,1.1,u),ri:.24,ro:.5}),3),dm,g);const c=mm(new THREE.CylinderGeometry(.5,.5,1.1,30),dm,g);c.position.y=.55;g.userData={o,c}}
 {const b=mm(boxUV(new THREE.BoxGeometry(7.6,.4,3.4),.25),std('Planks012',{color:0xffe9cf}),scene);b.material.color.setRGB(1.9,1.5,1.15);G.tbl=b}
 // pieces
 const mg=macGeo();G.mc=mm(mg,dm,scene);G.mcd=mm(mg,dry,scene);
 const inst=(n,m)=>{const q=new THREE.InstancedMesh(mg,m,n);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;scene.add(q);return q};G.pcs=inst(90,dm);G.pcd=inst(130,dry);
 // solid noodle and tube seen from the end (front face z=0)
 {const g=G.sol=grp(scene);const c=mm(new THREE.CylinderGeometry(1,1,3.4,64),dm,g);c.rotation.x=Math.PI/2;c.position.z=-1.7}
 {const g=G.tub=grp(scene);const c=mm(sweep(new THREE.BufferGeometry(),[FULL],u=>({x:0,y:lerp(-2.6,0,u),ri:.56,ro:1}),8),G.dry,g);c.rotation.x=Math.PI/2}
 // cutter
 {const g=G.cut=grp(scene);const sh=new THREE.Shape();sh.moveTo(0,-.35);sh.lineTo(3.2,-.35);sh.lineTo(3.4,.1);sh.lineTo(0,.45);sh.closePath();const e=new THREE.ExtrudeGeometry(sh,{depth:.08,bevelEnabled:true,bevelSize:.03,bevelThickness:.03,bevelSegments:1});e.rotateX(-Math.PI/2);mm(e,G.st,g);const h=mm(new THREE.CylinderGeometry(.3,.3,1.0,24),red,g);h.position.y=-.35}
 // fan
 {const g=G.fan=grp(scene);const t=new THREE.TorusGeometry(1.5,.14,14,50);mm(t,red,g);const r=G.fanr=grp(g);for(let i=0;i<4;i++){const b=new THREE.BoxGeometry(1.25,.6,.06);b.translate(.75,0,0);b.rotateX(.5);b.rotateZ(i*Math.PI/2);mm(b,phy(0xf4f6f8,.3,'fb'),r)}mm(new THREE.SphereGeometry(.26,20,14),red,g);const l=mm(new THREE.CylinderGeometry(.16,.16,3,14),G.st,g);l.position.y=-2.9}
 // fork, tines up
 {const g=G.frk=grp(scene);const a=[];for(let i=0;i<4;i++){const c=new THREE.CapsuleGeometry(.17,4.4,8,20);c.translate((i-1.5)*1.45,6.2,0);a.push(c)}const b=new THREE.CapsuleGeometry(.42,4.4,10,24);b.rotateZ(Math.PI/2);b.scale(1,1,.55);b.translate(0,3.8,0);a.push(b);const h=new THREE.CapsuleGeometry(.36,4,10,24);h.scale(1,1,.55);h.translate(0,1.4,0);a.push(h);mm(mergeGeometries(a.map(nu)),G.st,g)}
}
