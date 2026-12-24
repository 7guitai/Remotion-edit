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
export function hideAll(){all.forEach(a=>a.hide());for(const k in G)if(G[k].isObject3D)G[k].visible=false}

export const ST={gap:z=>0,ctr:z=>0};
export const TY=.30,EDGE=2.75,ZA=-62,ZB=44;
export const kz=z=>ss(-80,-65,z)*(1-ss(47,64,z));
const N2=130;
export const landX=(s,a,z)=>{const dc=1-ss(0,27,a);return s*(a+kz(z)*(EDGE+ST.gap(z))*dc)+ST.ctr(z)*dc};
const cap=(r,g,b)=>`if(!gl_FrontFacing)outgoingLight=vec3(${r},${g},${b})*(.75+.25*step(.5,fract((vWP.y+vWP.z)*3.)));`;
const metal=(c,r,k,capc)=>patch(new THREE.MeshStandardMaterial({color:c,metalness:k=='br'?.86:1,roughness:r,envMapIntensity:k=='br'?2.7:2.0,side:THREE.DoubleSide,roughnessMap:null}),{key:'mt'+k,end:capc});
function rr(w,h,r){const s=new THREE.Shape();const x=-w/2,y=-h/2;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.quadraticCurveTo(x+w,y,x+w,y+r);s.lineTo(x+w,y+h-r);s.quadraticCurveTo(x+w,y+h,x+w-r,y+h);s.lineTo(x+r,y+h);s.quadraticCurveTo(x,y+h,x,y+h-r);s.lineTo(x,y+r);s.quadraticCurveTo(x,y,x+r,y);return s}
const ext=(s,d,bv=.03)=>{const g=new THREE.ExtrudeGeometry(s,{depth:d-2*bv,bevelEnabled:bv>0,bevelThickness:bv,bevelSize:bv,bevelOffset:-bv,bevelSegments:2,curveSegments:10});g.translate(0,0,bv);return g};
// tooth for the +x side: origin = tape edge, head points to -x, bump on +z, hollow on -z
export const TH_=.44,HX=-1.02;
function toothGeo(mir){const y0=.33;const o=()=>{const s=new THREE.Shape();s.moveTo(.42,-y0);s.lineTo(-.45,-y0);s.quadraticCurveTo(-.62,-y0,-.70,-y0*.92);s.lineTo(-1.30,-y0*.92);s.quadraticCurveTo(-1.45,-y0*.9,-1.45,-y0*.5);s.lineTo(-1.45,y0*.5);s.quadraticCurveTo(-1.45,y0*.9,-1.30,y0*.92);s.lineTo(-.70,y0*.92);s.quadraticCurveTo(-.62,y0,-.45,y0);s.lineTo(.42,y0);s.lineTo(.42,.12);s.lineTo(.02,.12);s.lineTo(.02,-.12);s.lineTo(.42,-.12);s.closePath();return s};
 const A=o();const h=new THREE.Path();h.absellipse(HX,0,.27,.2,0,Math.PI*2);A.holes.push(h);const a=ext(A,.2,.025);a.translate(0,0,-TH_/2);const b=ext(o(),TH_-.18,.025);b.translate(0,0,-TH_/2+.18);
 const c=new THREE.SphereGeometry(1,22,12,0,Math.PI*2,0,Math.PI/2);c.rotateX(Math.PI/2);c.scale(.24,.175,.17);c.translate(HX,0,TH_/2-.01);
 let g=mergeGeometries([a,b,c].map(q=>{q=q.index?q.toNonIndexed():q;q.deleteAttribute('uv');return q}));if(mir){g.scale(-1,1,1);const p=g.attributes.position,n=g.attributes.normal;for(let i=0;i<p.count;i+=3)for(const A of[p,n])for(let k=0;k<3;k++){const t=A.array[(i+1)*3+k];A.array[(i+1)*3+k]=A.array[(i+2)*3+k];A.array[(i+2)*3+k]=t}}
 return g}
export const SL=[[-2.5,1.72],[-.4,1.80],[1.2,1.95],[2.8,2.45],[4.4,3.02],[5.3,3.10]]; // u, half width of slider outline
export const sw=u=>{let i=0;while(i<SL.length-2&&u>SL[i+1][0])i++;const a=SL[i],b=SL[i+1];return lerp(a[1],b[1],clamp((u-a[0])/(b[0]-a[0])))};
const FL=u=>5.3+.55*(1-u*u)*1.0; 
function plateShape(ins=0){const s=new THREE.Shape();const P=[];for(let k=0;k<=24;k++){const u=lerp(-2.5+ins,5.3-ins,k/24);P.push([sw(u)-ins,u])}for(let k=1;k<12;k++){const q=1-k/12*2;P.push([q*(3.1-ins),5.3-ins+.42*(1-q*q)])}for(let k=24;k>=0;k--){const u=lerp(-2.5+ins,5.3-ins,k/24);P.push([-(sw(u)-ins),u])}P.forEach((p,i)=>i?s.lineTo(...p):s.moveTo(...p));s.closePath();return s}
const flat=(g,y)=>{g.rotateX(Math.PI/2);g.translate(0,y,0);return g}; // shape (x,u)->(x,z), extrude goes down from y
function lip(side,y1,h){const s=new THREE.Shape();const P=[];for(let k=0;k<=24;k++){const u=lerp(-2.5,5.3,k/24);P.push([side*sw(u),u])}for(let k=24;k>=0;k--){const u=lerp(-2.5,5.3,k/24);P.push([side*(sw(u)-.26),u])}P.forEach((p,i)=>i?s.lineTo(...p):s.moveTo(...p));s.closePath();return flat(ext(s,h,.03),y1)}
const nu=q=>{q=q.index?q.toNonIndexed():q;q.deleteAttribute('uv');return q};
export function wedgeW(u){return clamp((u-2.55)/2.6)*.78}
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
 const rk=std('Rock030',{color:0xffffff,side:THREE.DoubleSide},{key:'cliff',map:`{float g=dot(diffuseColor.rgb,vec3(.4,.4,.2));float b=sin(vWP.y*2.3+sin(vWP.z*.35)*1.2+g*4.);diffuseColor.rgb=mix(vec3(.17,.10,.065),vec3(.74,.53,.36),smoothstep(.02,.34,g))*(.82+.18*b);}`,
  end:`{float q=clamp((-vWP.y-2.)/11.,0.,1.);outgoingLight+=vec3(1.5,.36,.05)*q*q*(1.1+.25*sin(uT*3.+vWP.z*.7));}`});
 for(const s of[1,-1]){const zz=v=>lerp(-82,66,s>0?1-v:v);L.push(dyn(260,16,rk,scene,(v,w,o)=>{const z=zz(v),d=w*w*.4+w*.6;const y=-14.5*d;const e=landX(s,0,z);const k=kz(z);const r=k*(.55*noise(z*.45,y*.5,s*3)+.9*noise(z*.16,y*.22+9,s)*d+.35*Math.abs(noise(z*1.3,y*1.4,s*7)))*ss(0,.05,w);o[0]=e+s*Math.max(-ST.gap(z)*.5,-r*.8+ (w>0?.12:0)-d*.5);o[1]=y+(w==0?-.05:0);o[2]=z},(v,w)=>[zz(v)*.14,w*14.5*.14]))}
 const lava=new THREE.Mesh(new THREE.PlaneGeometry(60,170),new THREE.ShaderMaterial({uniforms:U,vertexShader:'varying vec3 P;void main(){vec4 w=modelMatrix*vec4(position,1.);P=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',fragmentShader:`varying vec3 P;uniform float uT,uClipX;
 vec2 hh(vec2 p){p=vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3)));return fract(sin(p)*43758.5453);}float web(vec2 p,float t){vec2 g=floor(p),f=fract(p);float a=8.,b=8.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 o=vec2(x,y);vec2 h=hh(g+o);h=.5+.4*sin(t+6.283*h);float d=length(o+h-f);if(d<a){b=a;a=d;}else if(d<b)b=d;}return b-a;}
 void main(){if(P.x>uClipX)discard;vec2 q=P.xz*.42+vec2(sin(P.z*.4+uT*.3),cos(P.x*.5))*.35;float w=web(q+vec2(0.,uT*.12),uT*.5);float h=1.-smoothstep(0.,.26,w);h=h*h*.9+.22*(1.-smoothstep(0.,.5,web(q*2.3,uT*.7)));gl_FragColor=vec4(mix(vec3(.26,.022,.004),vec3(3.6,1.05,.10),clamp(h,0.,1.)),1.);}`}));lava.rotation.x=-Math.PI/2;lava.position.set(0,-13.6,-8);scene.add(lava);M.lava=lava;
 // tape
 const ct=document.createElement('canvas');ct.width=256;ct.height=256;{const g=ct.getContext('2d');g.fillStyle='#c22a1c';g.fillRect(0,0,256,256);for(let y=0;y<256;y+=8)for(let x=0;x<256;x+=8){const k=((x/8+y/8)&1);g.fillStyle=k?'rgba(255,170,140,.08)':'rgba(40,0,0,.12)';g.fillRect(x,y,8,8);g.fillStyle='rgba(0,0,0,.16)';g.fillRect(x+(k?0:7),y,1,8);g.fillRect(x,y+(k?7:0),8,1)}for(const x of[196,226]){g.fillStyle='rgba(60,0,0,.5)';g.fillRect(x-1,0,8,256);for(let y=0;y<256;y+=64){g.fillStyle='#ffd9a8';g.fillRect(x,y+8,6,44)}}}
 const tt=new THREE.CanvasTexture(ct);tt.wrapS=tt.wrapT=THREE.RepeatWrapping;tt.colorSpace=THREE.SRGBColorSpace;tt.anisotropy=4;
 const tm=patch(new THREE.MeshStandardMaterial({map:tt,roughness:.82,side:THREE.DoubleSide}),{key:'tape',end:cap(.35,.06,.04)});G._tm=tm;
 const pr=[[0,-.10],[-.14,-.07],[-.18,.02],[-.12,.11],[.02,.13],[.16,.08],[.32,.03],[1,.02],[2.2,.0],[3.2,-.10],[3.25,-.24]];
 for(const s of[1,-1]){const zz=v=>lerp(ZA,ZB,s>0?1-v:v);TP.push(dyn(300,10,tm,scene,(v,w,o)=>{const z=zz(v),q=pr[Math.round(w*10)];const e=1+ST.gap(z)*kz(z);const y=TY+q[1]-(q[0]>.5?.0:0);o[0]=ST.ctr(z)+s*(e+q[0]);o[1]=y;o[2]=z},(v,w)=>[(pr[Math.round(w*10)][0]+.2)/3.45,zz(v)/3.45]))}
 // teeth
 const br=metal(0xffb845,.33,'br',cap(.95,.45,.10));G._br=br;const it=s=>{const a=[];for(let i=ZA+1;i<ZB-1;i++)a.push({p:V(0,TY,i+(s<0?.5:0)),z:i+(s<0?.5:0),s_:s,o:(i-ZA)/(ZB-ZA)});return a};
 G.tR=new Inst(scene,toothGeo(false),br,it(1));G.tL=new Inst(scene,toothGeo(true),br,it(-1));
 // demo teeth (free)
 G.dR=new Inst(scene,toothGeo(false),br,[0,1].map(i=>({p:V(0,0,0),k:i})));G.dL=new Inst(scene,toothGeo(true),br,[0].map(i=>({p:V(0,0,0),k:i})));
 // slider
 const st=metal(0xe6e2da,.3,'st',cap(.85,.12,.06));G._st=st;const gr=new THREE.Group();scene.add(gr);G.slider=gr;const mk=(gs,m=st)=>{const q=new THREE.Mesh(mergeGeometries(gs.map(nu)),m);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;gr.add(q);return q};
 const tyT=.62,tyB=-.62; // relative to TY: plate inner faces
 const topS=plateShape();const hole=new THREE.Path();hole.moveTo(-.32,-1.55);hole.lineTo(.32,-1.55);hole.lineTo(.32,-1.05);hole.lineTo(-.32,-1.05);hole.closePath();topS.holes.push(hole);
 const S={};S.top=mk([flat(ext(topS,.30,.07),tyT+.30),lip(1,tyT+.05,.42),lip(-1,tyT+.05,.42),(()=>{const g=ext(rr(1.5,3.0,.2),.12,.04);return flat(g,tyT+.40).translate(0,0,2.6)})()]);
 S.bot=mk([flat(ext(plateShape(),.28,.07),tyB),lip(1,tyB+.42,.47),lip(-1,tyB+.42,.47)]);
 {const s=new THREE.Shape();s.moveTo(0,2.55);for(let k=1;k<=8;k++){const u=2.55+2.6*k/8;s.lineTo(wedgeW(u),u)}s.quadraticCurveTo(0,5.75,-wedgeW(5.15),5.15);for(let k=7;k>=1;k--){const u=2.55+2.6*k/8;s.lineTo(-wedgeW(u),u)}s.closePath();S.wedge=mk([flat(ext(s,tyT-tyB+.1,.04),tyT+.05)],metal(0xff7a2a,.32,'wd',cap(.85,.12,.06)));S.wedge.material.metalness=.5}
 // bail + tab
 {const c=new THREE.CatmullRomCurve3([V(0,tyT+.25,-.5),V(0,tyT+.95,-.35),V(0,tyT+1.15,.6),V(0,tyT+.95,1.5),V(0,tyT+.25,1.65)]);S.bail=mk([new THREE.TubeGeometry(c,24,.17,10)])}
 const tab=new THREE.Group();gr.add(tab);S.tab=tab;{const s=rr(1.7,4.2,.55);const h=new THREE.Path();h.absellipse(0,1.55,.42,.3,0,6.2832);s.holes.push(h);const h2=new THREE.Path();h2.absellipse(0,-1.15,.5,.5,0,6.2832);s.holes.push(h2);const g=ext(s,.22,.05);g.rotateX(Math.PI/2);g.translate(0,.11,-1.55);const m=new THREE.Mesh(nu(g),st);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;tab.add(m);
  const cl=new THREE.BoxGeometry(.42,1.25,.24);const p=cl.attributes.position;for(let i=0;i<p.count;i++)if(p.getY(i)<0){p.setZ(i,p.getZ(i)*.55)}cl.translate(0,-.55,-1.85);cl.computeVertexNormals();const cm=metal(0xff4a2a,.35,'cl',cap(1.,.35,.1));cm.metalness=.4;const k=new THREE.Mesh(nu(cl),cm);k.castShadow=true;k.frustumCulled=false;tab.add(k);S.claw=k}
 tab.position.set(0,tyT+.55,.55);
 // glowing Y channel
 {const g=[];for(const s of[1,-1]){const P=[],Q=[];for(let k=0;k<=30;k++){const u=lerp(-2.4,5.4,k/30);const c=s*(u<1?.0:Math.pow((u-1)/4.4,1.35)*1.75);P.push([c+.42,u]);Q.push([c-.42,u])}const h=new THREE.Shape();[...P,...Q.reverse()].forEach((p,i)=>i?h.lineTo(...p):h.moveTo(...p));h.closePath();const f=new THREE.ShapeGeometry(h);f.rotateX(Math.PI/2);g.push(f.toNonIndexed())}g.forEach(q=>q.deleteAttribute('uv'));const m=new THREE.Mesh(mergeGeometries(g),new THREE.MeshBasicMaterial({color:0x31e0ff,side:THREE.DoubleSide,transparent:true,opacity:1}));m.position.y=tyB+.03;gr.add(m);S.glow=m}
 G.S=S;
 // ropes, hooks
 const rope=std('Bark012',{color:0xffe0b0,rep:1});G.ropes=[];for(let i=0;i<14;i++){const m=new THREE.Mesh(new THREE.BufferGeometry(),rope);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;m.visible=false;scene.add(m);G.ropes.push(m)}
 const knot=new THREE.TorusKnotGeometry(.24,.10,60,8,2,3);G.knots=new Inst(scene,nu(knot).clone(),std('Bark012',{color:0xffe0b0}),[...Array(14)].map((_,i)=>({p:V(0,0,0),e:[1.57,0,i]})));
 const stake=logGeo(.16,1.6,true,3);G.stakes=new Inst(scene,stake,std('Wood049',{color:0xf0d2a4}),[...Array(28)].map((_,i)=>({p:V(0,.4,0),k:i})));
 const hk=[new THREE.TorusGeometry(.42,.12,10,24,4.3)];hk[0].rotateX(Math.PI/2);hk[0].rotateY(2.2);const bar=new THREE.CylinderGeometry(.12,.12,1.5,10);bar.rotateZ(Math.PI/2);bar.translate(1.0,0,.42);const pl=new THREE.BoxGeometry(.8,.16,1.0);pl.translate(1.9,-.05,.2);hk[0].translate(0,.0,0);G.hk=new Inst(scene,mergeGeometries([hk[0],bar,pl].map(nu)),st,[...Array(26)].map((_,i)=>({p:V(0,TY+.18,-26+i*1.8),z:-26+i*1.8,o:1-i/26})));
 const ey=new THREE.TorusGeometry(.46,.12,10,26);ey.rotateX(0);const b2=new THREE.CylinderGeometry(.12,.12,.9,10);b2.rotateZ(Math.PI/2);b2.translate(-.9,0,0);const p2=pl.clone();p2.translate(-3.3,0,-.2);G.ey=new Inst(scene,mergeGeometries([ey,b2,p2].map(nu)),br,[...Array(26)].map((_,i)=>({p:V(0,TY+.18,-26+i*1.8),z:-26+i*1.8,o:1-i/26})));
 // tufts + pebbles (follow the land)
 {const pos=[],nor=[],col=[];const r=rng(7);for(let i=0;i<16;i++){const a=r()*6.28,q=r()*.22,h=.22+r()*.34,x=Math.cos(a)*q,z=Math.sin(a)*q,b=r()*6.28,w=.022,lx=Math.cos(b)*w,lz=Math.sin(b)*w,tx=x+(r()-.5)*.3,tz=z+(r()-.5)*.3;pos.push(x-lx,0,z-lz,x+lx,0,z+lz,tx,h,tz);for(let k=0;k<3;k++)nor.push(0,1,0);col.push(.35,.4,.3,.35,.4,.3,1.1,1.1,.9)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));
 const m=patch(new THREE.MeshStandardMaterial({color:0x7d9a3c,vertexColors:true,side:THREE.DoubleSide,roughness:.9}),{key:'tuft'});const N=6500;tufts=new THREE.InstancedMesh(g,m,N);const o=new THREE.Object3D();for(let i=0;i<N;i++){const s=r()<.5?-1:1,a=1.6+Math.pow(r(),1.5)*32,z=40-r()*100;o.position.set(0,bed(s*(a+EDGE),z)-.03,z);o.rotation.y=r()*6;o.scale.setScalar(.7+r()*1.2);o.updateMatrix();tufts.setMatrixAt(i,o.matrix);tuftI.push([s,a,z])}tufts.receiveShadow=true;tufts.frustumCulled=false;scene.add(tufts);
 peb=new THREE.InstancedMesh(rockGeo(41,.75,3),std('Rock030',{color:0xd8d2c8}),420);for(let i=0;i<420;i++){const s=r()<.5?-1:1,b=r()<.6,a=b?r()*1.0+1.2:3+r()*24,z=44-r()*106,k=b?.07+r()*.2:.1+Math.pow(r(),4)*1.1;o.position.set(0,bed(s*(a+EDGE),z)+k*.2,z);o.rotation.set(r(),r()*6,r());o.scale.setScalar(k);o.updateMatrix();peb.setMatrixAt(i,o.matrix);pebI.push([s,a,z])}peb.castShadow=peb.receiveShadow=true;peb.frustumCulled=false;scene.add(peb)}
 const sign=(w,h,draw,o={})=>{const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'));const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return new THREE.Mesh(new THREE.PlaneGeometry(w/100,h/100),new THREE.MeshBasicMaterial({map:t,transparent:true,...o}))};
 G.sign=sign(1100,420,g=>{g.textAlign='center';g.font='900 190px NS';const gr=g.createLinearGradient(0,30,0,230);gr.addColorStop(0,'#dfe7ee');gr.addColorStop(.45,'#7f91a2');gr.addColorStop(.52,'#3f5266');gr.addColorStop(1,'#b4c3d0');for(let i=9;i>0;i--){g.fillStyle=`rgb(${50+i*4},${64+i*4},${80+i*4})`;g.fillText('今から',550+i*.8,190+i)}g.fillStyle=gr;g.fillText('今から',550,190);for(let i=9;i>0;i--){g.fillStyle='rgb(62,78,95)';g.fillText('雑 学',550+i*.8,385+i)}g.save();g.translate(0,195);g.fillStyle=gr;g.fillText('雑 学',550,190);g.restore()});scene.add(G.sign);G.sign.material.opacity=.97;
 buildVest(scene);
}
export const slope=z=>[(ST.gap(z+.25)*kz(z+.25)-ST.gap(z-.25)*kz(z-.25))/.5,(ST.ctr(z+.25)-ST.ctr(z-.25))/.5];
export function toothPose(it,o){const z=it.z,s=it.s_,[d,c]=slope(z);o.position.set(ST.ctr(z)+s*(1+ST.gap(z)*kz(z)),TY,z);o.rotation.set(0,Math.atan(s*d+c),0)}
export function teeth(f){for(const g of[G.tR,G.tL])g.set((it,i,o)=>{toothPose(it,o);return f?f(it,i,o):undefined})}
export function refresh(tape=true){L.forEach((m,i)=>m.userData.up(true));TP.forEach(m=>{m.visible=tape;if(tape)m.userData.up(true)});
 for(const[m,I]of[[tufts,tuftI],[peb,pebI]]){const a=m.instanceMatrix.array;for(let i=0;i<I.length;i++){const[s,q,z]=I[i];a[i*16+12]=landX(s,q,z)}m.instanceMatrix.needsUpdate=true}}
export function slider(zs,o={}){const g=G.slider;g.visible=true;g.position.set(ST.ctr(zs),TY,zs);g.rotation.set(0,0,0);for(const k in G.S){const m=G.S[k];m.visible=!(o.hide||['glow']).includes(k)}G.S.claw.visible=!!o.claw;G.S.tab.rotation.set(o.tab||0,0,0);for(const k of['top','bot','wedge','bail'])G.S[k].position.set(0,0,0);G.S.tab.position.set(0,1.17,.55)}
// ---------- giant down vest
export const VS={y0:.90,y1:1.60};
function buildVest(scene){const grp=new THREE.Group();scene.add(grp);G.vest=grp;
 const cloth=patch(new THREE.MeshPhysicalMaterial({color:0x1d5fd0,roughness:.42,sheen:.4,side:THREE.DoubleSide,normalMap:tex('Ground054','NormalGL',3),normalScale:new THREE.Vector2(.15,.15)}),{key:'vest'});
 const K=[[.90,.205,.150],[1.0,.205,.152],[1.12,.205,.155],[1.26,.212,.162],[1.38,.205,.158],[1.45,.165,.135],[1.50,.115,.112],[1.60,.108,.110]];
 const rad=y=>{let i=0;while(i<K.length-2&&y>K[i+1][0])i++;const a=K[i],b=K[i+1],q=clamp((y-a[0])/(b[0]-a[0]));return[lerp(a[1],b[1],q),lerp(a[2],b[2],q)]};
 const NA=90,NY=120,NB=9;const surf=(a,y,g,o)=>{const[rx,rz]=rad(y);const v=(y-VS.y0)/(VS.y1-VS.y0)*NB;const pf=.026*Math.pow(Math.abs(Math.sin(Math.PI*v)),.55)*(1-.0*a)+.004*noise(a*6,y*18);const fr=ss(0,.35,Math.min(a,6.2832-a));const t=a;o[0]=Math.sin(t)*(rx+pf);o[2]=Math.cos(t)*(rz+pf*(.35+.65*fr))+.012;o[1]=y;const w=Math.exp(-Math.pow(Math.min(a,6.2832-a)/.75,2));o[0]+=(a<Math.PI?1:-1)*g*w;o[2]-=g*w*.35};
 const m=dyn(NY,NA,cloth,grp,(v,w,o)=>{const y=lerp(VS.y0,VS.y1,v);const a=.055+w*(6.2832-.11);surf(a,y,VS.gap(y),o)},(v,w)=>[w*4,v*2]);
 const tpm=G._tm;const tp=[1,-1].map(s=>dyn(NY,2,tpm,grp,(v,w,o)=>{const y=lerp(VS.y0,VS.y1,v);surf(s>0?.055:6.2832-.055,y,VS.gap(y),o);o[0]+=s*lerp(-.006,.012,w);o[2]+=.006-.012*w},(v,w)=>[.2*w,v*20]));
 const n=46;const sg=new THREE.BoxGeometry(.017,.0075,.012);const tg=new Inst(grp,nu(sg),G._br,[...Array(n*2)].map((_,i)=>({p:V(0,0,0),k:i})));
 const sl=new THREE.Group();grp.add(sl);const S=.0125;const st=G._st;for(const k of['top','bot'])sl.add(new THREE.Mesh(G.S[k].geometry,st));const tb=new THREE.Mesh(G.S.tab.children[0].geometry,st);tb.position.set(0,1.2,.4);tb.rotation.x=.12;sl.add(tb);const bl=new THREE.Mesh(G.S.bail.geometry,st);sl.add(bl);sl.children.forEach(c=>{c.castShadow=true;c.frustumCulled=false});sl.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(V(-1,0,0),V(0,0,1),V(0,1,0)));sl.scale.set(S,S,S);
 const o=[0,0,0];VS.gap=y=>0;VS.up=(ys)=>{const top=.045;VS.gap=y=>top*ss(0,.22,y-ys)+0;m.userData.up();tp.forEach(q=>q.userData.up());tg.set((it,i,O)=>{const s=i%2?1:-1,y=VS.y0+.008+(it.k>>1)*(VS.y1-VS.y0-.02)/n+(s>0?.0:.0075);surf(s>0?.055:6.2832-.055,y,VS.gap(y),o);O.position.set(o[0]-s*.008,y,o[2]+.004);O.rotation.set(0,0,-s*Math.atan((VS.gap(y+.01)-VS.gap(y-.01))/.02))});surf(.055,ys,0,o);sl.position.set(0,ys,o[2]+.004);VS.zf=o[2]}
 grp.visible=false}
