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
 buildPen(scene);
}
export function refresh(){L.forEach(m=>m.userData.up(true));for(const[m,I]of[[tufts,tuftI],[peb,pebI]]){const a=m.instanceMatrix.array;for(let i=0;i<I.length;i++){const[s,q,z]=I[i];a[i*16+12]=landX(s,q+EDGE,z)}m.instanceMatrix.needsUpdate=true}}

// ---------------- pencil parts
const mm=(g,m,p)=>{const q=new THREE.Mesh(g,m);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;p.add(q);return q};
const lathe=(P,seg=72,a=0,l=Math.PI*2)=>new THREE.LatheGeometry(P.map(p=>new THREE.Vector2(...p)),seg,a,l);
const paint=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');f(g,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;t.userData={c,g};return t};
export const phy=(c,r,k,o={})=>patch(new THREE.MeshPhysicalMaterial({color:c,roughness:r,clearcoat:.5,clearcoatRoughness:.25,side:THREE.DoubleSide,...o}),{key:'ph'+k,end:'outgoingLight+=diffuseColor.rgb*.07;'});
const grp=(scene)=>{const g=new THREE.Group();scene.add(g);return g};
export const LR=.24,PI=1.05,NB=6,SL=6.6,TH=.68; // lead radius, pitch, bars per slat, slat length, slat thickness
export const BW=8.4,BHH=7;
const poly=(n,a)=>{const s=Math.PI*2/n;let q=((a%s)+s)%s-s/2;return Math.cos(Math.PI/n)/Math.cos(q)};
// cross-section radius: 0 square, 1 round, 2 hexagon (R = corner radius of the hexagon, area kept similar)
export const sec=(k,a)=>k<=1?lerp(poly(4,a)*1.18,.94,k):lerp(.94,poly(6,a),k-1);
// strokes on the paper, unit coordinates
const cir=(x,y,r,a0,a1,n=40)=>[...Array(n+1)].map((_,i)=>{const a=lerp(a0,a1,i/n);return[x+Math.cos(a)*r,y+Math.sin(a)*r]});
export const PATH={face:[cir(0,.02,.66,1.57,7.95,70),cir(-.24,.2,.05,0,6.4,12),cir(.24,.2,.05,0,6.4,12),cir(0,-.02,.36,3.5,5.93,30)],
 wave:[[...Array(90)].map((_,i)=>[-.82+1.64*i/89,.12+.34*Math.sin(i/89*18.8)])],
 zig:[[...Array(120)].map((_,i)=>{const u=i/119,r=Math.floor(u*8),f=u*8-r;return[(r%2?1-f:f)*1.7-.85,.72-u*1.45]})],
 pen:[[...Array(150)].map((_,i)=>{const u=i/149;return[-.86+1.72*u+.13*Math.sin(u*44),.02+.42*Math.sin(u*44+1.6)]})]};
export function pathAt(k,u){const S=PATH[k];let L=[],tot=0;S.forEach((s,j)=>{for(let i=1;i<s.length;i++){const d=Math.hypot(s[i][0]-s[i-1][0],s[i][1]-s[i-1][1]);L.push([j,i,d]);tot+=d}});let r=clamp(u)*tot;for(const[j,i,d]of L){if(r<=d||d==0&&r<=0){const f=d?r/d:0,a=S[j][i-1],b=S[j][i];return{x:lerp(a[0],b[0],f),y:lerp(a[1],b[1],f),j,i,f}}r-=d}const s=S[S.length-1],e=s[s.length-1];return{x:e[0],y:e[1],j:S.length-1,i:s.length-1,f:1}}
export function drawBoard(k,u,st,seed=1){const t=G.pap.userData.t,{c,g}=t.userData,w=c.width,h=c.height;g.fillStyle='#fbf8ef';g.fillRect(0,0,w,h);g.strokeStyle='#c9dbe8';g.lineWidth=3;for(let y=90;y<h;y+=90){g.beginPath();g.moveTo(0,y);g.lineTo(w,y);g.stroke()}
 if(k&&u>0){const e=pathAt(k,u),S=PATH[k],r=rng(seed);const X=x=>w/2+x*w/2*.98,Y=y=>h/2-y*h/2*.98;g.lineCap=g.lineJoin='round';for(let j=0;j<=e.j;j++){const s=S[j],n=j<e.j?s.length-1:e.i;const P=[];for(let i=0;i<=n;i++)P.push(s[i]);if(j==e.j)P[P.length-1]=[e.x,e.y];
  if(st=='smooth'){g.strokeStyle='#23262b';g.lineWidth=26;g.beginPath();P.forEach((p,i)=>i?g.lineTo(X(p[0]),Y(p[1])):g.moveTo(X(p[0]),Y(p[1])));g.stroke()}
  else for(let i=1;i<P.length;i++){const a=P[i-1],b=P[i];const d=Math.hypot(X(b[0])-X(a[0]),Y(b[1])-Y(a[1])),m=Math.max(1,Math.ceil(d/(st=='rough'?4:7)));for(let q=0;q<m;q++){const f=(q+r()*.8)/m,x=X(lerp(a[0],b[0],f)),y=Y(lerp(a[1],b[1],f));if(st=='rough'){g.fillStyle=`rgba(30,32,38,${.35+.5*r()})`;for(let z=0;z<3;z++){g.beginPath();g.arc(x+(r()-.5)*40,y+(r()-.5)*40,5+r()*13,0,7);g.fill()}}else{if(r()<.22)continue;g.strokeStyle=`rgba(60,64,72,${.45+.5*r()})`;g.lineWidth=4+r()*9;g.beginPath();const o=(r()-.5)*16;g.moveTo(x+o,y+o);g.lineTo(x+o+(r()-.5)*22,y+o+(r()-.5)*22);g.stroke()}}}}}
 t.needsUpdate=true}
export function smear(n,seed=5){const t=G.pap.userData.t,{c,g}=t.userData;const r=rng(seed);for(let i=0;i<n;i++){const x=120+r()*(c.width-240),y=120+r()*(c.height-240),a=r()*6;g.save();g.translate(x,y);g.rotate(a);g.fillStyle='rgba(38,40,46,.62)';g.beginPath();g.ellipse(0,0,44,52,0,0,7);g.fill();for(let k=0;k<4;k++){g.save();g.rotate((k-1.5)*.32);g.beginPath();g.ellipse(0,-92,14,38,0,0,7);g.fill();g.restore()}g.restore()}t.needsUpdate=true}
function buildPen(scene){
 const wood=std('Wood049',{color:0xffe2b8,roughness:.75}),wood2=std('Planks012',{color:0xffe9cf});G.wood=wood;
 wood.color.setRGB(3.4,2.5,1.75);wood2.color.setRGB(2.1,1.7,1.3);
 const lead=G.lm=patch(new THREE.MeshPhysicalMaterial({color:0x2b2e35,roughness:.34,metalness:.55,clearcoat:.4,envMapIntensity:1.6}),{key:'lead'});
 const hot=G.hm=patch(new THREE.MeshStandardMaterial({color:0x33363d,roughness:.5,metalness:.2,emissive:0xff4a08,emissiveIntensity:0}),{key:'leadh'});
 const capM=phy(0xf0c78e,.8,'cap',{clearcoat:0});
 // graphite stone
 G.rock=mm(rockGeo(23,.8,4),std('Rock030',{color:0x4a4e58,metalness:.55,roughness:.42}),scene);
 {const gg=rockGeo(9,.8,2);G.bits=[...Array(16)].map(()=>mm(gg,G.rock.material,scene));G.bits.forEach((b,i)=>G['bit'+i]=b)}
 // paper on an easel
 {const g=G.pap=grp(scene);const t=paint(1200,1000,()=>{});g.userData.t=t;const p=mm(new THREE.PlaneGeometry(BW,BHH),phy(0xffffff,.85,'pp',{map:t,clearcoat:0}),g);p.position.z=.14;const b=mm(boxUV(new THREE.BoxGeometry(BW+.6,BHH+.6,.22),.3),wood2,g);for(const s of[1,-1]){const l=mm(boxUV(new THREE.BoxGeometry(.32,9.6,.32),.3),wood2,g);l.position.set(s*2.6,-1.6,-.4);l.rotation.z=s*.08}}
 // leads: one tall rod and a row of six
 const rod=(l,m,r=LR)=>{const g=new THREE.CylinderGeometry(r,r,l,28);g.translate(0,l/2,0);return new THREE.Mesh(g,m)};
 for(let i=0;i<8;i++){const g=G['rod'+i]=grp(scene);const q=rod(1,i<6?lead:lead);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;g.add(q)}
 for(let i=0;i<5;i++){const g=G['hot'+i]=grp(scene);const q=rod(1,hot);q.castShadow=true;q.frustumCulled=false;g.add(q)}
 // writing lead with a pointed end (tip at the origin)
 {const g=G.wl=grp(scene);mm(lathe([[.02,0],[.2,.45],[.36,.9],[.36,6.4],[0,6.4]],36),lead,g)}
 // slats
 {const s=new THREE.Shape(),W2=PI*NB/2;s.moveTo(-W2,0);s.lineTo(W2,0);s.lineTo(W2,TH);for(let i=NB-1;i>=0;i--){const x=(i-(NB-1)/2)*PI;s.lineTo(x+LR,TH);s.absarc(x,TH,LR,0,Math.PI,true)}s.lineTo(-W2,TH);s.closePath();const mk=()=>{const g=new THREE.ExtrudeGeometry(s,{depth:1,bevelEnabled:false,curveSegments:12});g.translate(0,0,-1);return boxUV(g,.22)};G.sg=mm(mk(),wood,scene);G.st2=mm(mk(),wood,scene);
  const b=new THREE.BoxGeometry(PI*NB,TH,1);b.translate(0,TH/2,-.5);G.sp=mm(boxUV(b,.22),wood,scene)}
 // planer roller
 {const g=G.rol=grp(scene);const a=[];for(let i=0;i<NB;i++){const c=new THREE.CylinderGeometry(.95,.95,.34,30);c.rotateZ(Math.PI/2);c.translate((i-(NB-1)/2)*PI,0,0);a.push(c)}const ax=new THREE.CylinderGeometry(.42,.42,PI*NB+1.2,24);ax.rotateZ(Math.PI/2);a.push(ax);const q=mm(mergeGeometries(a.map(nu)),G.st,g);g.userData.q=q;for(const s of[1,-1]){const b=mm(boxUV(new THREE.BoxGeometry(.4,2.8,.8),.3),phy(0xe5301f,.35,'rl'),g);b.position.set(s*(PI*NB/2+.55),.5,0)}const b=mm(new THREE.BoxGeometry(PI*NB+1.5,.6,1.2),phy(0xe5301f,.35,'rl'),g);b.position.y=1.9}
 // bench
 {const g=G.bench=grp(scene);const b=mm(boxUV(new THREE.BoxGeometry(PI*NB+1.4,.5,SL+.6),.25),wood2,g);b.position.y=1.75;for(const x of[1,-1])for(const z of[1,-1]){const l=mm(boxUV(new THREE.BoxGeometry(.5,1.6,.5),.25),wood2,g);l.position.set(x*2.9,.75,z*2.7)}}
 // free-form bar along z (front face at z=0) : section k
 const bar=n=>{const g=grp(scene);const N=96;const pos=new Float32Array(N*18),uv=new Float32Array(N*12);const G0=new THREE.BufferGeometry();G0.setAttribute('position',new THREE.BufferAttribute(pos,3));G0.setAttribute('uv',new THREE.BufferAttribute(uv,2));const wm=std('Wood049',{color:0xffe2b8,roughness:.75,flatShading:true});wm.color.copy(wood.color);mm(G0,wm,g);const G1=new THREE.BufferGeometry();const p1=new Float32Array(N*9);G1.setAttribute('position',new THREE.BufferAttribute(p1,3));const nn=new Float32Array(N*9);for(let i=2;i<nn.length;i+=3)nn[i]=1;G1.setAttribute('normal',new THREE.BufferAttribute(nn,3));mm(G1,capM,g);
  const c=new THREE.CylinderGeometry(.30,.30,.06,30);c.rotateX(Math.PI/2);const ld=mm(c,lead,g);const sm=mm(new THREE.BoxGeometry(1,.022,.02),phy(0xb98748,.9,'sm',{clearcoat:0}),g);let last='';
  g.userData.set=(k,R,L)=>{const id=[k.toFixed(3),R,L].join();ld.scale.set(R,R,1);if(id==last)return;last=id;for(let i=0;i<N;i++){const a=i/N*6.28319,b=(i+1)/N*6.28319,ra=sec(k,a)*R,rb=sec(k,b)*R;const A=[Math.cos(a)*ra,Math.sin(a)*ra],B=[Math.cos(b)*rb,Math.sin(b)*rb];pos.set([...A,0,...A,-L,...B,0,...B,0,...A,-L,...B,-L],i*18);const u=a*R*.3,v=b*R*.3;uv.set([u,0,u,L*.3,v,0,v,0,u,L*.3,v,L*.3],i*12);p1.set([0,0,0,...A,0,...B,0],i*9)}G0.attributes.position.needsUpdate=G0.attributes.uv.needsUpdate=G1.attributes.position.needsUpdate=true;G0.computeVertexNormals();sm.scale.x=2*sec(k,k<1.0?Math.PI/4:0)*R*.98;sm.rotation.z=k<=1?-Math.PI/4:-Math.PI/4*Math.max(0,2-k);sm.position.z=.005};return g};
 for(let i=0;i<NB;i++)G['bar'+i]=bar(i);
 // fingers of a huge stick-figure hand
 for(let i=0;i<3;i++){const g=G['fin'+i]=grp(scene);const c=new THREE.CapsuleGeometry(.78,4.4,12,36);c.translate(0,-2.98,0);mm(c,phy(0xfdfdfb,.38,'fg',{clearcoat:.6}),g)} // tip at the origin, body towards -y
 // drill beam (cut open at z=0) + bit
 {const b=new THREE.BoxGeometry(2.3,8,1.3,1,1,1);b.translate(0,4,-.65);G.beam=mm(boxUV(b,.28),wood,scene)}
 G.hole=new THREE.Mesh(new THREE.BufferGeometry(),phy(0x7a4a22,.95,'hl',{clearcoat:0}));scene.add(G.hole);G.hole.frustumCulled=false;
 {const t=paint(64,256,(g,w,h)=>{g.fillStyle='#e4e8ec';g.fillRect(0,0,w,h);g.strokeStyle='#59636e';g.lineWidth=26;for(let k=-1;k<5;k++){g.beginPath();g.moveTo(-10,k*64);g.lineTo(w+10,k*64+64);g.stroke()}});t.wrapS=t.wrapT=THREE.RepeatWrapping;t.rotation=Math.PI/2;G.bit=new THREE.Mesh(new THREE.BufferGeometry(),phy(0xffffff,.25,'bt',{map:t,metalness:.6}));G.bit.userData.t=t;G.bit.castShadow=true;G.bit.frustumCulled=false;scene.add(G.bit)}
 {const g=G.mot=grp(scene);mm(lathe([[0,0],[.35,0],[.35,.5],[1.05,.7],[1.05,2.0],[.8,2.2],[0,2.2]],40),phy(0x2f7de0,.35,'mo'),g);const h=mm(new THREE.CylinderGeometry(.16,.16,4.2,16),G.st,g);h.rotation.z=Math.PI/2;h.position.y=1.4}
 // finished pencil, tip at the origin
 {const g=G.pc=grp(scene);const R=1,b=new THREE.CylinderGeometry(R,R,8,6,1);b.rotateY(Math.PI/6);b.translate(0,2.5+4,0);const pt=phy(0xffb61e,.28,'pb',{clearcoat:1,clearcoatRoughness:.1,flatShading:true});mm(b.toNonIndexed(),pt,g);mm(lathe([[.27,.72],[.97,2.52],[0,2.52]],6*8),phy(0xf0c78e,.7,'pw',{clearcoat:0}),g);mm(lathe([[.03,0],[.28,.75],[0,.75]],36),lead,g);const e=new THREE.CylinderGeometry(R*1.004,R*1.004,1.1,6,1);e.rotateY(Math.PI/6);e.translate(0,10.0,0);mm(e.toNonIndexed(),phy(0xe5301f,.3,'pe',{flatShading:true}),g);const r2=new THREE.CylinderGeometry(R*1.006,R*1.006,.16,6,1);r2.rotateY(Math.PI/6);r2.translate(0,9.3,0);mm(r2.toNonIndexed(),G.br,g);
  const cp=new THREE.CylinderGeometry(.3,.3,.04,28);cp.translate(0,10.56,0);mm(cp,lead,g);
  const t=paint(1100,190,(g,w,h)=>{g.clearRect(0,0,w,h);g.textAlign='center';g.textBaseline='middle';g.font='900 128px NS';g.fillStyle='#7a2a08';g.fillText('今から雑学　HB',w/2,h/2)});const pl=new THREE.PlaneGeometry(5.4,.9);const m=mm(pl,phy(0xffffff,.4,'pt',{map:t,transparent:false,alphaTest:.5}),g);m.rotation.set(0,0,Math.PI/2);m.position.set(0,6.2,Math.cos(Math.PI/6)+.012);m.castShadow=false}
 // mortar + press + kiln + rice bowl + tank
 {const g=G.mor=grp(scene);mm(lathe([[0,0],[1.5,0],[1.7,.25],[2.5,1.6],[2.95,3.1],[2.75,3.15],[2.3,1.8],[1.4,.5],[0,.45]],56),phy(0xe9e2d6,.5,'mr'),g)}
 G.mud=mm((()=>{const c=new THREE.CircleGeometry(1,48);c.rotateX(-Math.PI/2);return c})(),phy(0xffffff,.9,'md',{clearcoat:0,map:paint(512,512,(g,w)=>{g.fillStyle='#4a4b50';g.fillRect(0,0,w,w);for(let i=0;i<9;i++){g.strokeStyle=i%2?'#a89478':'#2a2c31';g.lineWidth=16;g.beginPath();for(let a=0;a<20;a+=.1)g.lineTo(256+Math.cos(a+i*.7)*a*12,256+Math.sin(a+i*.7)*a*12);g.stroke()}})}),scene);
 {const g=G.prs=grp(scene);mm(lathe([[0,0],[1.9,0],[2.1,.2],[2.1,2.6],[1.95,2.6],[1.95,.3],[0,.3]],48),G.st,g);for(const s of[1,-1]){const l=mm(new THREE.CylinderGeometry(.2,.2,9.6,16),phy(0xe5301f,.35,'rl'),g);l.position.set(s*2.35,-2.6,-.6)}}
 G.pis=mm(lathe([[0,0],[1.85,0],[1.85,.4],[.35,.5],[.35,2.6],[0,2.6]],40),phy(0xffb61e,.35,'cl'),scene);
 {const g=G.kiln=grp(scene);const br=std('Bricks076A',{color:0xffd9c4});const a=(w,h,d,x,y,z)=>{const q=mm(boxUV(new THREE.BoxGeometry(w,h,d),.28),br,g);q.position.set(x,y,z)};a(1.1,6.4,3.6,-2.75,3.2,0);a(1.1,6.4,3.6,2.75,3.2,0);a(6.6,1.3,3.6,0,6.9,0);a(4.6,6.3,.5,0,3.2,-1.6);a(6.8,.5,3.9,0,.2,.1);a(1.5,2.4,1.5,1.6,8.5,-.6);G.kb=mm(new THREE.PlaneGeometry(4.5,6),new THREE.MeshBasicMaterial({color:0x000000}),g);G.kb.position.set(0,3.4,-1.33)}
 {const t=paint(1024,256,(g,w,h)=>{g.fillStyle='#fffdf6';g.fillRect(0,0,w,h);g.fillStyle='#1c55b8';g.fillRect(0,0,w,16);g.fillRect(0,h-40,w,12);for(let i=0;i<16;i++){const x=i*64+32;g.beginPath();for(let a=0;a<6.3;a+=.1){const r=30+12*Math.cos(a*5);g.lineTo(x+Math.cos(a)*r,125+Math.sin(a)*r)}g.fill()}});G.bowl=grp(scene);mm(lathe([[0,.3],[.75,.3],[.75,0],[.9,0],[.95,.4],[1.6,.9],[2.0,1.7],[2.1,2.4],[2.0,2.42],[1.85,1.7],[1.4,1.0],[0,.6]],64),phy(0xffffff,.12,'bw',{map:t,clearcoat:1}),G.bowl)}
 G.tmp=(()=>{const t=paint(900,300,(g,w,h)=>{g.clearRect(0,0,w,h);g.fillStyle='#1b1d22';g.beginPath();g.roundRect(8,8,w-16,h-16,60);g.fill();g.strokeStyle='#ff6a1f';g.lineWidth=14;g.stroke();g.textAlign='center';g.textBaseline='middle';g.font='900 190px NS';g.fillStyle='#ff8a2a';g.fillText('1000℃',w/2,h/2+6)});const m=mm(new THREE.PlaneGeometry(4.8,1.6),phy(0xffffff,.5,'tp',{map:t,alphaTest:.5}),scene);return m})();
 G.km=(()=>{const t=paint(760,300,()=>{});const m=mm(new THREE.PlaneGeometry(4.4,1.74),phy(0xffffff,.5,'km',{map:t,alphaTest:.5}),scene);m.userData.set=v=>{const{c,g}=t.userData,w=c.width,h=c.height;g.clearRect(0,0,w,h);g.fillStyle='#1378d6';g.beginPath();g.roundRect(8,8,w-16,h-16,60);g.fill();g.strokeStyle='#fff';g.lineWidth=12;g.stroke();g.textAlign='center';g.textBaseline='middle';g.font='900 180px NS';g.fillStyle='#fff';g.fillText(v+'km',w/2,h/2+6);t.needsUpdate=true};return m})();
 {const g=G.tank=grp(scene);const m=G.st;const a=(w,h,d,x,y,z)=>{const q=mm(new THREE.BoxGeometry(w,h,d),m,g);q.position.set(x,y,z)};a(6.6,.3,3.2,0,.15,0);a(6.6,6.2,.2,0,3.2,-1.5);for(const s of[1,-1]){a(.25,6.2,3.2,s*3.2,3.2,0)}a(6.6,.25,.2,0,.4,1.55);a(6.6,.2,.2,0,6.25,1.55)}
 // desk
 {const g=G.desk=grp(scene);const b=mm(boxUV(new THREE.BoxGeometry(6,.45,4.6),.25),wood2,g);b.position.set(0,-.22,0);for(const x of[1,-1])for(const z of[1,-1]){const l=mm(boxUV(new THREE.BoxGeometry(.4,6,.4),.25),wood2,g);l.position.set(x*2.7,-3.4,z*2)}}
}
