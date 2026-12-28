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
 buildCrn(scene);
}
export function refresh(){L.forEach(m=>m.userData.up(true));for(const[m,I]of[[tufts,tuftI],[peb,pebI]]){const a=m.instanceMatrix.array;for(let i=0;i<I.length;i++){const[s,q,z]=I[i];a[i*16+12]=landX(s,q+EDGE,z)}m.instanceMatrix.needsUpdate=true}}

// ---------------- ramune bottle (glass + liquid live in the second pass, see main.js)
const mm=(g,m,p)=>{const q=new THREE.Mesh(g,m);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;p.add(q);return q};
const lathe=(P,seg=72,a=0,l=Math.PI*2)=>new THREE.LatheGeometry(P.map(p=>new THREE.Vector2(...p)),seg,a,l);
const paint=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');f(g,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t};
export const phy=(c,r,k,o={})=>patch(new THREE.MeshPhysicalMaterial({color:c,roughness:r,clearcoat:.5,clearcoatRoughness:.25,side:THREE.DoubleSide,...o}),{key:'ph'+k,end:'outgoingLight+=diffuseColor.rgb*.07;'});
const grp=scene=>{const g=new THREE.Group();scene.add(g);return g};
// ---------------- PET bottle. o: s stretch, f inflate, fl flat base, bu bulged base, pe five feet, wo wobble (ws seed)
export const BR=1.95,NT=10,NL=1.2,BL=8.8,PL=3.0,PR=.68,NR=.75;
const rad=y=>{const u=clamp((y-6.2)/2.6);const w=u*u*(3-2*u);let r=lerp(BR,NR,w);r-=.07*Math.exp(-((y-1.9)**2)/.02)+.07*Math.exp(-((y-5.6)**2)/.02);return r};
const D0={s:1,f:1,fl:0,bu:0,pe:0,wo:0,ws:0};
export const footA=[0,1,2,3,4].map(i=>i*Math.PI*2/5+Math.PI/2);
const baseY=(q,a,o,R)=>{const h=.92*R*(1-Math.sqrt(Math.max(0,1-q*q)));let y=h*(1-o.fl)-o.bu*1.05*(1-q*q);if(o.pe>0){const c=Math.max(0,.5+.5*Math.cos(5*(a-Math.PI/2)));const ft=Math.pow(c,1.1)*ss(.22,.55,q)*(1-ss(.72,1.02,q)*.55);const hp=h+.55;y=lerp(y,hp-ft*hp*1.0,o.pe)}return y};
export function radAt(y,p={}){const o={...D0,...p};const L=lerp(PL,BL,o.s),y0=BL-L;const v=y-y0;if(v<0)return .01;if(v>L)return NR;const t=v/L*BL;let r=lerp(PR,rad(t),o.f);const R=lerp(PR,BR,o.f);const hb=.92*R*(1-o.fl);if(v<hb&&o.pe<.5){const k=1-v/hb;r=Math.min(r,R*Math.sqrt(Math.max(0,1-k*k)))}return r}
const QN=26,WN=84,NA=90;
export function shell(g,k,p){const o={...D0,...p};const n=QN+WN+1;if(!g.attributes.position){const ix=[];for(let i=0;i<n-1;i++)for(let j=0;j<NA;j++){const a=i*(NA+1)+j;ix.push(a,a+NA+1,a+1,a+1,a+NA+1,a+NA+2)}g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*(NA+1)*3),3));g.setIndex(ix)}
 const P=g.attributes.position.array;let c=0;const L=lerp(PL,BL,o.s),y0=BL-L,R=lerp(PR,BR,o.f);const in_=k<1;for(let i=0;i<n;i++)for(let j=0;j<=NA;j++){const a=j/NA*6.283185;let r,y;if(i<=QN){const q=i/QN;r=q*R;y=baseY(q,a,o,R)}else{const u=(i-QN)/WN;const b=baseY(1,a,o,R);y=lerp(b,L+NL,u);r=y>L?NR:lerp(PR,rad(y/L*BL),o.f)}
  if(o.wo>0){const w=o.wo*Math.sin(Math.PI*clamp(y/L));const z=o.ws;r*=1+w*(.75*Math.sin(y*1.1+z*2.1)+.55*Math.sin(2*a+z*1.7+y*.5)+.3*Math.sin(3*a-z*2.6))}
  P[c++]=Math.cos(a)*r*k;P[c++]=y+y0+(in_?.05*(i<=QN?1:1-(i-QN)/WN):0);P[c++]=Math.sin(a)*r*k}
 g.attributes.position.needsUpdate=true;g.computeVertexNormals();return g}
// ---------------- tower: floors of steel frame, facade glass, and tower cranes
export const FLH=1.25,BW=4.8,HOLE=.8;
const bx=(w,h,d,x,y,z)=>{const g=new THREE.BoxGeometry(w,h,d);g.translate(x,y,z);return g};
const bar=(a,b,r)=>{const d=b.clone().sub(a),l=d.length();const g=new THREE.BoxGeometry(r,l,r);g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0,1,0),d.normalize()));const c=a.clone().add(b).multiplyScalar(.5);g.translate(c.x,c.y,c.z);return g};
const merge=a=>mergeGeometries(a.map(nu));
const inst=(geo,mat,n,scene)=>{const m=new THREE.InstancedMesh(geo,mat,n);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;scene.add(m);return m};
export const cranes=[];
function mkCrane(scene,name,col){
 const main=phy(col,.35,'c'+name),wh=phy(0xf4f6f8,.35,'cw'),dk=phy(0x2b3138,.5,'cd'),gl=phy(0x8fd4f0,.08,'cg',{clearcoat:1}),blue=phy(0x2f7de0,.35,'cb');
 const g=G[name]=grp(scene);const o={g,sec:[],main};const w=.46;
 const sg=(()=>{const a=[];for(const x of[w,-w])for(const z of[w,-w])a.push(bx(.13,1,.13,x,.5,z));for(const[x0,z0,x1,z1]of[[w,w,-w,w],[-w,w,-w,-w],[-w,-w,w,-w],[w,-w,w,w]]){a.push(bar(V(x0,0,z0),V(x1,1,z1),.07));a.push(bar(V(x0,.98,z0),V(x1,.98,z1),.07))}return merge(a)})();
 for(let i=0;i<14;i++){const m=mm(sg,i%2?wh:main,g);m.position.y=i;o.sec.push(m)}
 // feet at the bottom of the mast (arms that slide out)
 o.foot=grp(g);mm(bx(1.25,.28,1.25,0,.14,0),dk,o.foot);o.arm=[0,1,2,3].map(i=>{const q=grp(o.foot);q.rotation.y=i*Math.PI/2;const m=mm(bx(1.5,.2,.26,.75,.14,0),blue,q);return m});
 // body
 const b=o.body=grp(g);o.cage=grp(b);{const a=[];for(const x of[.68,-.68])for(const z of[.68,-.68])a.push(bx(.13,1.9,.13,x,-1.0,z));for(const y of[-1.9,-1.0,-.08])for(const s of[.68,-.68]){a.push(bx(1.49,.14,.13,0,y,s));a.push(bx(.13,.14,1.49,s,y,0))}mm(merge(a),blue,o.cage)}
 o.claw=[0,1,2,3].map(i=>{const q=grp(o.cage);q.rotation.y=i*Math.PI/2;const m=mm(merge([bx(1.5,.2,.28,.75,-1.0,0),bx(.2,.5,.6,1.5,-1.0,0)]),phy(0xffb61e,.35,'cy'),q);return m});
 const t=o.top=grp(b);mm(new THREE.CylinderGeometry(.82,.82,.28,36),dk,t).position.y=.14;mm(bx(1.9,.24,1.3,-.25,.4,0),main,t);
 o.cab=grp(t);mm(bx(.8,.9,.7,.75,.95,.85),wh,o.cab);mm(bx(.5,.5,.74,.98,1.05,.86),gl,o.cab);
 o.wt=grp(t);mm(bx(1.9,.2,.9,-1.7,.55,0),main,o.wt);mm(bx(.85,.95,1.25,-2.35,.65,0),dk,o.wt);
 o.af=grp(t);mm(merge([bar(V(-1.2,.5,.4),V(-.6,2.7,0),.12),bar(V(-1.2,.5,-.4),V(-.6,2.7,0),.12),bar(V(.2,.5,.4),V(-.6,2.7,0),.12),bar(V(.2,.5,-.4),V(-.6,2.7,0),.12)]),main,o.af);
 o.jib=grp(t);o.jib.position.set(.55,.55,0);{const L=6.4,a=[];const r=u=>.30*Math.min(1,.25+u*5)*(1-.75*Math.max(0,u-.25)/.75);const n=10;const P=(i,k)=>{const u=i/n;const q=r(u);return V(u*L,[q,q,-q,-q][k],[q,-q,-q,q][k])};for(let i=0;i<n;i++)for(let k=0;k<4;k++){a.push(bar(P(i,k),P(i+1,k),.075));a.push(bar(P(i,k),P(i+1,(k+1)%4),.045))}mm(merge(a),main,o.jib);o.L=L}
 const rm=phy(0x2b3138,.5,'rp');o.stay=mm(new THREE.CylinderGeometry(1,1,1,6),rm,g);o.rope=mm(new THREE.CylinderGeometry(1,1,1,6),rm,scene);G[name+'r']=o.rope;o.hook=grp(scene);G[name+'h']=o.hook;mm(new THREE.BoxGeometry(.26,.34,.2),phy(0xffb61e,.35,'cy'),o.hook);const h=mm(new THREE.TorusGeometry(.15,.05,8,20,4.4),dk,o.hook);h.position.y=-.3;
 cranes.push(o);return o}
function buildCrn(scene){
 const steel=phy(0xb5452c,.5,'stl',{clearcoat:.2}),conc=patch(new THREE.MeshStandardMaterial({color:0xcfd3d6,roughness:.85}),{key:'cnc'});
 const h=BW/2,q=HOLE,c=[];const st=(BW/2+q)/2,wd=h-q;
 G.slb=inst(merge([bx(BW+.2,.16,wd,0,0,st),bx(BW+.2,.16,wd,0,0,-st),bx(wd,.16,q*2,st,0,0),bx(wd,.16,q*2,-st,0,0)]),conc,34,scene);
 for(const x of[-h,-h/3,h/3,h])for(const z of[-h,-h/3,h/3,h])if(Math.abs(x)>h*.9||Math.abs(z)>h*.9)c.push(bx(.17,FLH,.17,x*.97,FLH/2,z*.97));for(const s of[h*.97,-h*.97]){c.push(bx(BW,.2,.14,0,FLH-.18,s));c.push(bx(.14,.2,BW,s,FLH-.18,0))}
 G.clm=inst(merge(c),steel,34,scene);
 const gt=paint(512,140,(g,w,hh)=>{g.fillStyle='#2d6fa8';g.fillRect(0,0,w,hh);for(let i=0;i<8;i++){const l=g.createLinearGradient(0,0,0,hh);l.addColorStop(0,'#8fd0f2');l.addColorStop(1,'#4a97cf');g.fillStyle=l;g.fillRect(i*64+5,12,54,hh-30)}g.fillStyle='#e9eef2';g.fillRect(0,hh-16,w,16)});
 {const a=[];const pl=(ry,x,z)=>{const p=new THREE.PlaneGeometry(BW+.24,FLH);p.rotateY(ry);p.translate(x,FLH/2,z);a.push(p)};const k=h+.12;pl(0,0,k);pl(Math.PI,0,-k);pl(Math.PI/2,k,0);pl(-Math.PI/2,-k,0);G.gls=inst(mergeGeometries(a),phy(0xffffff,.12,'gls',{map:gt,clearcoat:1}),34,scene)}
 G.rof=grp(scene);mm(bx(BW+.3,.2,BW+.3,0,0,0),conc,G.rof);for(const s of[1,-1]){mm(bx(BW+.3,.35,.12,0,.25,s*(BW/2+.1)),conc,G.rof);mm(bx(.12,.35,BW+.3,s*(BW/2+.1),.25,0),conc,G.rof)}
 mkCrane(scene,'ca',0xe5301f);mkCrane(scene,'cb',0xffb61e);mkCrane(scene,'cc',0x2f9de0);
 // steel beam loads
 for(let i=0;i<6;i++)G['bm'+i]=mm(merge([bx(2.4,.07,.34,0,.17,0),bx(2.4,.07,.34,0,-.17,0),bx(2.4,.34,.08,0,0,0)]),steel,scene);
 // mobile crane on the ground
 {const g=G.mob=grp(scene);const y=phy(0xffb61e,.35,'cy'),d=phy(0x22262c,.6,'tw',{clearcoat:0});mm(bx(4.4,.7,1.7,0,1.0,0),y,g);mm(bx(1.1,1.1,1.6,1.9,1.8,0),y,g);mm(bx(.6,.6,1.64,2.2,2.0,0),phy(0x9fd3ee,.1,'tg'),g);for(const x of[-1.6,-.6,1.5])for(const z of[.85,-.85]){const w=new THREE.CylinderGeometry(.55,.55,.4,28);w.rotateX(Math.PI/2);w.translate(x,.55,z);mm(w,d,g)}const b=G.mbm=grp(g);b.position.set(-1.2,1.6,0);mm(bx(3.6,.55,.55,1.6,0,0),phy(0xe5301f,.35,'re'),b);G.mb2=mm(bx(3.4,.4,.4,1.7,0,0),y,b);G.mb3=mm(bx(3.2,.28,.28,1.6,0,0),phy(0xf4f6f8,.35,'cw'),b)}
 G.mrp=mm(new THREE.CylinderGeometry(1,1,1,6),phy(0x2b3138,.5,'rp'),scene);
 // elevator on the roof
 {const g=G.elv=grp(scene);const w=phy(0xf0f2f4,.5,'ew');mm(bx(2.2,.25,1.5,0,2.55,0),w,g);mm(bx(.25,2.5,1.5,-1.0,1.25,0),w,g);mm(bx(.25,2.5,1.5,1.0,1.25,0),w,g);mm(bx(2.2,2.5,.12,0,1.25,-.7),phy(0xffe7a8,.6,'el'),g);G.dl=mm(bx(.9,2.3,.08,0,1.2,.72),G.st,g);G.dr=mm(bx(.9,2.3,.08,0,1.2,.72),G.st,g);const t=paint(400,120,(c,w,h)=>{c.fillStyle='#1b232b';c.fillRect(0,0,w,h);c.fillStyle='#ffd23a';c.font='900 74px NS';c.textAlign='center';c.textBaseline='middle';c.fillText('▼ 1F',w/2,h/2+4)});const p=mm(new THREE.PlaneGeometry(1.2,.36),new THREE.MeshBasicMaterial({map:t}),g);p.position.set(0,2.55,.77)}
 // ladder for the driver, clouds
 {const a=[bx(.06,14,.06,-.26,7,0),bx(.06,14,.06,.26,7,0)];for(let i=0;i<46;i++)a.push(bx(.52,.05,.05,0,.2+i*.3,0));G.lad=mm(merge(a),phy(0xf4f6f8,.35,'cw'),scene)}
}
