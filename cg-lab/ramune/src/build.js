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
 buildBottle(scene);
}
export function refresh(){L.forEach(m=>m.userData.up(true));for(const[m,I]of[[tufts,tuftI],[peb,pebI]]){const a=m.instanceMatrix.array;for(let i=0;i<I.length;i++){const[s,q,z]=I[i];a[i*16+12]=landX(s,q+EDGE,z)}m.instanceMatrix.needsUpdate=true}}

// ---------------- ramune bottle (glass + liquid live in the second pass, see main.js)
const mm=(g,m,p)=>{const q=new THREE.Mesh(g,m);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;p.add(q);return q};
const lathe=(P,seg=72,a=0,l=Math.PI*2)=>new THREE.LatheGeometry(P.map(p=>new THREE.Vector2(...p)),seg,a,l);
const paint=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');f(g,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t};
export const phy=(c,r,k,o={})=>patch(new THREE.MeshPhysicalMaterial({color:c,roughness:r,clearcoat:.5,clearcoatRoughness:.25,side:THREE.DoubleSide,...o}),{key:'ph'+k,end:'outgoingLight+=diffuseColor.rgb*.07;'});
const label=()=>paint(2048,1024,(g,w,h)=>{g.fillStyle='#fbf7ee';g.fillRect(0,0,w,h);g.fillStyle='#e2341d';g.fillRect(0,40,w,120);g.fillRect(0,h-190,w,150);g.fillStyle='#ffb61e';g.fillRect(0,172,w,26);g.fillRect(0,h-228,w,26);
 for(let k=0;k<2;k++){const x=w*(k+.0);for(const q of[x,x+w])one(q)}one(w/2);function one(x){g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.strokeStyle='#5a1208';g.lineWidth=30;g.fillStyle='#ffcf2e';for(const[tx,f,y]of[['カップ',178,310],['麺',400,585]]){g.font=`900 ${f}px NS`;g.strokeText(tx,x,y);g.fillText(tx,x,y)}g.font='900 92px NS';g.fillStyle='#fff';g.fillText('今から雑学',x,h-114);g.font='900 74px NS';g.fillText('お湯で3分',x,102)}});

export const BH=9,MR=1.0;const PT=(w,m)=>[[0,1.75],[.35,2.1],[3.9,2.1],[4.9,lerp(1.75,.74,w)],[5.9,1.55],[6.7,1.55],[7.9,m],[9,m]];
export function prof(y,w,m){const P=PT(w,m);let i=0;while(i<P.length-2&&y>P[i+1][0])i++;let u=clamp((y-P[i][0])/(P[i+1][0]-P[i][0]));u=u*u*(3-2*u);return lerp(P[i][1],P[i+1][1],u)}
const NY=96,NA=72,ys=[...Array(NY+1)].map((_,i)=>i/NY*BH);
// k: scale of the radius (liquid uses the inner wall), d: depth of the two dents on the +x side
export function shell(g,k,w,m,d){if(!g.attributes.position){const ix=[];for(let i=0;i<=NY+1;i++)for(let j=0;j<NA;j++){const a=i*(NA+1)+j;ix.push(a,a+NA+1,a+1,a+1,a+NA+1,a+NA+2)}g.setAttribute('position',new THREE.BufferAttribute(new Float32Array((NY+3)*(NA+1)*3),3));g.setIndex(ix)}
 const p=g.attributes.position.array;let q=0;for(let i=-1;i<=NY+1;i++)for(let j=0;j<=NA;j++){const y=i<0?0:ys[Math.min(i,NY)],a=j/NA*Math.PI*2;let r=i<0?.001:prof(y,w,m)*k;if(d>0&&i>=0){for(const s of[.62,-.62]){let da=a-s;da=Math.atan2(Math.sin(da),Math.cos(da));r*=1-.46*d*Math.exp(-da*da/.075-(y-6.95)**2/.13)}}if(k<1&&y>BH-.01)r*=i>NY?.0:1;p[q++]=Math.cos(a)*r;p[q++]=i<0?0:Math.max(k<1?.14:0,y);p[q++]=Math.sin(a)*r}
 g.attributes.position.needsUpdate=true;g.computeVertexNormals();return g}
function buildBottle(scene){
 const mt=paint(512,256,(g,w,h)=>{g.fillStyle='#19b7c9';g.fillRect(0,0,w,h);for(let k=0;k<5;k++){g.strokeStyle=['#ffffff','#0a5fae','#ffe14a','#ffffff','#ff6a4a'][k];g.lineWidth=[16,30,12,10,12][k];g.beginPath();for(let x=0;x<=w;x+=8)g.lineTo(x,30+k*48+26*Math.sin(x/w*12.566+k));g.stroke()}});
 G.ball=mm(new THREE.SphereGeometry(MR,48,32),phy(0xffffff,.06,'mb',{map:mt,clearcoat:1,clearcoatRoughness:.03}),scene);
 G.cork=mm(lathe([[0,-.95],[.62,-.95],[.70,-.85],[.98,.75],[.9,.85],[0,.85]],36),phy(0xd9a066,.85,'ck',{clearcoat:0}),scene);
 // orange packing ring + plunger that pushes the ball in
 {const t=new THREE.TorusGeometry(.86,.15,14,50);t.rotateX(Math.PI/2);G.ring=mm(t,phy(0xff7a1a,.45,'rg'),scene)}
 {const g=G.plg=new THREE.Group();scene.add(g);const m=phy(0xff4f8b,.3,'pl');mm(mergeGeometries([lathe([[0,.0],[.42,0],[.42,2.2],[1.5,2.2],[1.5,2.9],[1.35,3.05],[0,3.05]],44)].map(nu)),m,g)}
 // sticker
 {const t=paint(1024,640,(g,w,h)=>{g.clearRect(0,0,w,h);g.fillStyle='#ffffff';g.beginPath();g.roundRect(14,14,w-28,h-28,90);g.fill();g.fillStyle='#1378d6';g.beginPath();g.roundRect(44,44,w-88,h-88,70);g.fill();g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.font='900 250px NS';g.strokeStyle='#0a3f86';g.lineWidth=36;g.strokeText('ラムネ',w/2,270);g.fillStyle='#fff';g.fillText('ラムネ',w/2,270);g.font='900 92px NS';g.fillStyle='#ffe14a';g.fillText('今から雑学',w/2,480)});const m=phy(0xffffff,.35,'st',{map:t,transparent:false,alphaTest:.5});const g=new THREE.CylinderGeometry(2.17,2.17,2.5,40,1,true,-.88,1.76);G.stk=mm(g,m,scene)}
 // supply pipe
 {const g=G.pipe=new THREE.Group();scene.add(g);mm(lathe([[.42,0],[.62,0],[.62,.5],[.5,.6],[.5,9],[.42,9]],36),G.st,g)}
 // two gas burners on stands
 G.brn=[1,-1].map(s=>{const g=new THREE.Group();scene.add(g);const a=new THREE.CylinderGeometry(.34,.44,2.0,28);a.rotateZ(Math.PI/2);const b=new THREE.CylinderGeometry(.55,.55,.5,28);b.rotateZ(Math.PI/2);b.translate(s*.6,0,0);const c=new THREE.CylinderGeometry(.13,.13,9,12);c.translate(s*.6,-4.6,0);mm(mergeGeometries([a,b,c].map(nu)),metal(0x9aa6b2,.35,'bn',''),g);return g});G.b0=G.brn[0];G.b1=G.brn[1];
 // squeeze clamps for the waist
 G.cl=[1,-1].map(s=>{const g=new THREE.Group();scene.add(g);const a=new THREE.TorusGeometry(1.12,.42,16,40,Math.PI*.8);a.rotateX(Math.PI/2);a.rotateY(s>0?-Math.PI*.4+Math.PI*0:Math.PI*.6);const b=new THREE.CylinderGeometry(.3,.3,5,20);b.rotateZ(Math.PI/2);b.translate(s*4.0,0,0);mm(mergeGeometries([a,b].map(nu)),phy(0xffb61e,.35,'cl'),g);return g});G.c0=G.cl[0];G.c1=G.cl[1];
}
