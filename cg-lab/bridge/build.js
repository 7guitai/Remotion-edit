import {THREE,V,rng,clamp,lerp,ss,noise,fbm,boxUV,rockGeo,blockGeo,prismGeo,logGeo,mergeGeometries,eOut,eIn} from './lib.js';
import {patch,std,tex,bed,U} from './world.js';
import {W} from './water.js';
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
// ---------- dims
export const PX=1.6,PZ=2.6,R=5.5,TH=.95,SY=.9,CXA=PX+R,DY=7.75,RO=7,RI=5.75;
function limestone(n='Rock051'){return patch(new THREE.MeshStandardMaterial({map:tex('Rock030'),normalMap:tex('Rock030','NormalGL'),normalScale:new THREE.Vector2(.9,.9),roughness:.9,color:0xffffff}),{key:'lime',map:`{float g=dot(diffuseColor.rgb,vec3(.4,.4,.2));diffuseColor.rgb=mix(vec3(.36,.315,.24),vec3(.92,.84,.69),smoothstep(.02,.34,g))*1.0;}`})}
export function buildProps(scene){
 const st=limestone(),wood=std('Wood049',{color:0xf0d2a4}),bark=std('Bark012',{color:0xf0d2ac}),dark=std('Rock030',{color:0xffffff},{key:'dk',map:'{float g=dot(diffuseColor.rgb,vec3(.4,.4,.2));diffuseColor.rgb=mix(vec3(.10,.105,.115),vec3(.62,.63,.64),smoothstep(.01,.32,g));}'}),clay=std('Ground048',{color:0xffffff,rep:1.4,roughness:.75},{key:'clay',map:'{float g=dot(diffuseColor.rgb,vec3(.4,.4,.2));diffuseColor.rgb=mix(vec3(.30,.13,.055),vec3(.86,.47,.24),smoothstep(.01,.16,g));}'});G._st=st;G._wood=wood;
 const r=rng(77);
 // ---- pier courses
 const boxes=[],CH=.74,nose=[];let y=-3.25;const NC=6;for(let c=0;c<NC;c++){const cy=y+CH/2;const zs=c%2?[-1.95,-.65,.65,1.95]:[-2.35,-1.3,0,1.3,2.35];for(const z of zs){const dz=c%2?1.3:(Math.abs(z)>2?.5:(Math.abs(z)>1?1.6:1.0));const zz=c%2?z:(Math.abs(z)>2?z:z);const xs=(c%2)?[-.8,.8]:[-1.07,0,1.07];for(const x of xs){boxes.push({p:V(x,cy,c%2?z:zz),s:V(c%2?1.58:1.05,CH*.985,(c%2?1.28:[.5,1.55,1.05,1.55,.5][zs.indexOf(z)])*.985),o:(c+r()*.8)/NC,c:.82+r()*.34})}}
  for(const s of[-1,1])for(const h of[-1,1])nose.push({p:V(0,cy,0),s:V(h,CH/.74,s),o:(c+.4+r()*.5)/NC,c:.85+r()*.3,h,sg:s});y+=CH}
 // fix even rows z sizes: rows: .5@±2.35,1.05..; recompute contiguous
 G.pier=new Inst(scene,blockGeo(1),st,boxes);
 // nose halves: right-handed via 4 geometries avoided by rotation: half triangle (0,z0)-(1.6,z0)-(0,z0+2)
 const tri=(h,s)=>{const pts=[[0,0],[PX*h,0],[PX*.52*h,1.15],[0,2.05]];const p2=(h>0)?pts:[pts[0],pts[3],pts[2],pts[1]];const g=prismGeo(p2.map(([a,b])=>[a,b]),.74,.035);/* shape xy -> xz */ g.rotateX(s>0?Math.PI/2:-Math.PI/2);return g};
 G.noses=[];for(const s of[-1,1])for(const h of[-1,1]){const it=nose.filter(n=>n.h==h&&n.sg==s).map(n=>({p:V(0,n.p.y,s*PZ),s:V(1,1,1),o:n.o,c:n.c}));const g=tri(h,s);G.noses.push(new Inst(scene,g,st,it))}
 // cap over noses (sloped): simple pyramid stones
 // ---- voussoirs
 const NV=15;const vg=[];const t0=.008;const mkV=()=>{const a=Math.PI/NV/2-t0;const pts=[[Math.sin(-a)*R,Math.cos(a)*R-R],[Math.sin(a)*R,Math.cos(a)*R-R],[Math.sin(a)*(R+TH),Math.cos(a)*(R+TH)-R],[Math.sin(-a)*(R+TH),Math.cos(a)*(R+TH)-R]];return prismGeo(pts,1,.045)};
 const vi=[];for(const s of[-1,1])for(let i=0;i<NV;i++){const a=(i+.5)/NV*Math.PI-Math.PI/2;const odd=i%2;const cuts=odd?[[-2.6,-.9],[-.9,.9],[.9,2.6]]:[[-2.6,0],[0,2.6]];for(const[z0,z1]of cuts)vi.push({p:V(s*CXA+Math.sin(a)*R,SY+Math.cos(a)*R,(z0+z1)/2),e:[0,0,-a],s:V(1,1,(z1-z0)*.99),o:(1-Math.abs(a)/(Math.PI/2))*.9+r()*.08,c:.86+r()*.3,i,side:s,key:i==7,a})}
 const vgeo=mkV();G.vous=new Inst(scene,vgeo,st,vi.filter(v=>!v.key));
 const keyMat=patch(new THREE.MeshStandardMaterial({map:tex('Rock030'),normalMap:tex('Rock030','NormalGL'),roughness:.8,emissive:0x000000}),{key:'keym',map:`{float g=dot(diffuseColor.rgb,vec3(.4,.4,.2));diffuseColor.rgb=mix(vec3(.50,.36,.16),vec3(1.,.86,.55),smoothstep(.02,.34,g));}`});G._key=keyMat;G.key=new Inst(scene,vgeo,keyMat,vi.filter(v=>v.key));G.keyPlain=new Inst(scene,vgeo,st,vi.filter(v=>v.key));
 // ---- spandrels + abutments
 const sp=[];const H=.62;const rows=Math.round((DY-SY)/H);for(let k=0;k<rows;k++){const y0=SY+k*H,ym=y0+H/2;const e=R+TH-.06;const dyy=y0+H-SY;const hw=dyy<e?Math.sqrt(e*e-dyy*dyy):0;const spans=[];/* x ranges for x>0 */const a0=CXA-hw,a1=CXA+hw;if(hw>0){spans.push([-a0,a0]);spans.push([a1,21.5]);spans.push([-21.5,-a1])}else spans.push([-21.5,21.5]);
  for(const[x0,x1]of spans){if(x1-x0<.12)continue;const n=Math.max(1,Math.round((x1-x0)/1.25));const off=(k%2&&n>2)?.5:0;const w=(x1-x0)/n;for(let j=0;j<n+(off?1:0);j++){let l=x0+(j-off)*w,q=l+w;l=Math.max(l,x0);q=Math.min(q,x1);for(const z of[-1,1])sp.push({p:V((l+q)/2,ym,z*1.95),s:V((q-l)*.99,H*.985,1.1),o:clamp((k+r()*1.5)/(rows+1)),c:.78+r()*.36})}}}
 G.span=new Inst(scene,blockGeo(2),st,sp);
 const fill=[];for(const s of[-1,1])for(let k=0;k<7;k++)for(let j=0;j<4;j++)for(let z=-1;z<=1;z++){fill.push({p:V(s*(13.6+j*1.75+(k%2)*.4),-2.6+k*.58+.0,z*1.73),s:V(1.8,.57,1.7),o:(k+r())/8,c:.82+r()*.3})}
 G.abut=new Inst(scene,blockGeo(3),st,fill);
 const core=new THREE.Mesh(new THREE.BoxGeometry(1,1,1),st);
 const deck=[];for(let i=-24;i<=24;i++)for(let z=-2;z<=2;z++)deck.push({p:V(i*.9+(z%2)*.2,DY+.12+((i*7+z*13)%5)*.006,z*1.06),s:V(.885,.3,1.045),o:clamp(Math.abs(i)/26+r()*.06),c:.72+r()*.3});G.deck=new Inst(scene,blockGeo(4),st,deck);
 const par=[];for(let i=-18;i<=18;i++)for(const z of[-1,1]){par.push({p:V(i*1.2,DY+.62,z*2.5),s:V(1.185,.75,.42),o:clamp(Math.abs(i)/19+r()*.05),c:.85+r()*.3});}G.par=new Inst(scene,blockGeo(5),st,par);
 // ---- centering
 const ce=[];for(const s of[-1,1]){for(const z of[-2.1,0,2.1]){for(let i=0;i<12;i++){const a=(i+.5)/12*Math.PI-Math.PI/2;ce.push({p:V(s*CXA+Math.sin(a)*(R-.42),SY+Math.cos(a)*(R-.42),z),e:[0,0,-a],s:V(1.42,.46,.2),o:.1+.4*r(),side:s,c:.8+r()*.3})}
   for(const x of[-3.6,-1.2,1.2,3.6]){const top=SY+Math.sqrt((R-.6)**2-x*x);ce.push({p:V(s*CXA+x,(top-3.4)/2,z),s:V(.26,top+3.4,.26),o:.3*r(),side:s,c:.8+r()*.3})}
   ce.push({p:V(s*CXA,SY+.25,z),s:V(10.2,.3,.24),o:.2+.2*r(),side:s});ce.push({p:V(s*CXA,SY+2.7,z),s:V(8.2,.26,.22),o:.2+.2*r(),side:s});for(const k of[-1,1])ce.push({p:V(s*CXA+k*2.4,SY+1.5,z),e:[0,0,k*.82],s:V(3.4,.2,.16),o:.25+.2*r(),side:s})}
  for(let i=0;i<30;i++){const a=(i+.5)/30*Math.PI-Math.PI/2;ce.push({p:V(s*CXA+Math.sin(a)*(R-.09),SY+Math.cos(a)*(R-.09),0),e:[0,0,-a],s:V(.5,.13,5.3),o:.55+.45*(i/30),side:s,c:.75+r()*.45})}}
 G.cent=new Inst(scene,blockGeo(6,1,1,1,.04,.008),wood,ce);
 // ---- cofferdam logs
 const mkRing=(rad,n)=>{const a=[];for(let i=0;i<n;i++){const t=i/n*Math.PI*2+Math.PI/2;a.push({p:V(Math.cos(t)*rad,-1.55+r()*.35,Math.sin(t)*rad),e:[(r()-.5)*.03,r()*6,(r()-.5)*.03],s:V(1+r()*.12,1,1+r()*.12),o:i/n,c:.72+r()*.5,a:t})}return a};
 const lg=logGeo(.27,6.4);G.ringI=new Inst(scene,lg,bark,mkRing(RI,66));G.ringO=new Inst(scene,lg,bark,mkRing(RO,80));
 const band=(rad)=>{const it=[];const n=26;for(let i=0;i<n;i++){const t=(i+.5)/n*Math.PI*2;it.push({p:V(Math.cos(t)*rad,.95,Math.sin(t)*rad),e:[0,-t+Math.PI/2,Math.PI/2],s:V(.62,rad*6.2832/n/6.4*1.12,.62),o:i/n,c:1.1})}return it};
 G.bandI=new Inst(scene,logGeo(.27,6.4,false,4),bark,band(RI-.36));G.bandO=new Inst(scene,logGeo(.27,6.4,false,4),bark,band(RO+.36));
 {const g=new THREE.CylinderGeometry(1,1,1,120,1,true);const sh=new THREE.RingGeometry(RI+.1,RO-.1,140,6);sh.rotateX(-Math.PI/2);const p=sh.attributes.position;for(let i=0;i<p.count;i++)p.setY(i,.14*fbm(p.getX(i)*1.6,p.getZ(i)*1.6)+.07*noise(p.getX(i)*5,p.getZ(i)*5));sh.computeVertexNormals();const m=new THREE.Mesh(boxUV(sh,.4),clay);m.receiveShadow=true;scene.add(m);G.clayTop=m;
  // cut faces for section
  const f=new THREE.Mesh(new THREE.BoxGeometry(RO-RI-.3,5.2,.1),clay);}
 const cl=[];for(let i=0;i<620;i++){const t=r()*6.283,q=lerp(RI+.3,RO-.3,r());cl.push({p:V(Math.cos(t)*q,0,Math.sin(t)*q),e:[r()*6,r()*6,r()*6],s:V(1,1,1).multiplyScalar(.13+r()*.2),o:i/620,c:.8+r()*.4,a:t})}G.clay=new Inst(scene,rockGeo(61,.85,2),clay,cl);
 // ---- loose stones (hook/sweep)
 const loose=[];for(let k=0;k<5;k++){const n=5-k;for(let i=0;i<n*4;i++){const a=r()*6.28,q=Math.sqrt(r())*(2.6-k*.42);loose.push({p:V(Math.cos(a)*q*1.1,-2.75+k*1.08,Math.sin(a)*q),e:[r()*.7,r()*6,r()*.7],s:V(.75+r()*.35,.6+r()*.2,.7+r()*.3),o:(k+r()*.9)/5,k,c:.8+r()*.4})}}G.loose=new Inst(scene,rockGeo(62,.8),dark,loose);
 // ---- foundation piles
 const pl=[];for(let i=0;i<9;i++)for(let j=0;j<4;j++)pl.push({p:V((i-4)*.62+(r()-.5)*.1,-5.05,.32-j*1.05),s:V(.8,.578,.8),o:clamp((i*.9+r()*2+j*.4)/11),c:.85+r()*.35,j});G.piles=new Inst(scene,logGeo(.27,6.4),std('Bark012',{color:0xe8c090},{noclip:true}),pl);
 {const rg=blockGeo(9,.62,.7,.62,.08);const rm=pl.filter(p=>p.j==0).map(p=>({p:p.p.clone(),o:p.o,c:1.}));G.rams=new Inst(scene,rg,std('Rock030',{color:0xcfcac2},{noclip:true}),rm)}
 // pile caps in dry pit
 {const it=[];for(let x=-3;x<=3;x++)for(let z=-5;z<=5;z++)if(Math.abs(z)*.8<3.9-Math.abs(x)*.55)it.push({p:V(x*.56,-3.55+.0,z*.8),s:V(.8,.14,.8),e:[0,r()*6,0],o:r(),c:.95+r()*.3});G.caps=new Inst(scene,logGeo(.27,6.4,false,2),std('Wood049',{color:0xf4d6a0}),it)}
 // ---- section face
 {const s=new THREE.Shape();s.moveTo(-26,-19);for(let i=0;i<=200;i++){const x=-26+52*i/200;s.lineTo(x,bed(x,0,false))}s.lineTo(26,-19);const g=new THREE.ShapeGeometry(s);const m=patch(new THREE.MeshStandardMaterial({map:tex('Ground048'),normalMap:tex('Rocks011','NormalGL'),normalScale:new THREE.Vector2(.8,.8),roughness:.95}),{noclip:true,key:'sect',uniforms:{tR:{value:tex('Rock035')},tP:{value:tex('Rocks011')},tS:{value:tex('Rock030')}},head:'uniform sampler2D tR,tP,tS;',map:`{vec2 u=vWP.xy;float w=sin(u.x*.7)*.16+sin(u.x*1.9+1.)*.07;float y=u.y+w;vec3 mud=texture2D(map,u*.3).rgb*vec3(1.9,1.75,1.45)+vec3(.05,.035,.02);mud*=.85+.18*sin(y*13.+sin(u.x*1.3)*1.2);vec3 gr=texture2D(tP,u*.75).rgb*vec3(2.3,2.05,1.7);vec2 h=u*.62;h.x+=floor(h.y)*.5;float cr=web(h*1.5,2.);vec3 rk=texture2D(tS,u*.35).rgb*1.9+vec3(.03,.035,.05);rk*=mix(.18,1.,smoothstep(.02,.11,cr));float a=smoothstep(-5.15,-5.22,y),b=smoothstep(-6.35,-6.42,y);vec3 c=mix(mud,gr,a);c=mix(c,rk,b);c*=1.-.55*exp(-pow((y+5.2)/.06,2.))-.6*exp(-pow((y+6.4)/.07,2.));diffuseColor.rgb=c;}`});const me=new THREE.Mesh(boxUV(g,.3),m);me.position.z=.0;me.receiveShadow=true;scene.add(me);G.sect=me;
  const wq=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:W.com,vertexShader:'varying vec4 C;varying vec3 P;void main(){P=(modelMatrix*vec4(position,1.)).xyz;C=projectionMatrix*viewMatrix*vec4(P,1.);gl_Position=C;}',fragmentShader:`varying vec4 C;varying vec3 P;uniform sampler2D tD,tN;uniform vec2 nf;uniform float uRing,uT;void main(){vec2 uv=C.xy/C.w*.5+.5;float d=texture2D(tD,uv).r;float z=nf.x*nf.y/(nf.y-d*(nf.y-nf.x));if(z<C.w-.02||abs(P.x)<uRing+.55)discard;float n=texture2D(tN,P.xy*.12+vec2(uT*.03,0.)).z;gl_FragColor=vec4(mix(vec3(.03,.33,.38),vec3(.18,.62,.66),smoothstep(-3.5,0.,P.y)+n*.15),.72);if(P.y>-.09)gl_FragColor=vec4(.85,.97,1.,.9);}`}));wq.scale.set(52,3.6,1);wq.position.set(0,-1.8,.0);wq.renderOrder=5;W.S2.add(wq);G.wface=wq}
 // ---- Archimedes screws
 {const mk=()=>{const g=new THREE.Group();const L=6.6;const sh=new THREE.Mesh(logGeo(.13,L+1,false,8),bark);g.add(sh);const N=220,tu=9,pos=[],idx=[];for(let i=0;i<=N;i++){const a=i/N*tu*6.2832,y=-L/2+L*i/N;pos.push(Math.cos(a)*.12,y,Math.sin(a)*.12,Math.cos(a)*.52,y,Math.sin(a)*.52);if(i<N){const k=i*2;idx.push(k,k+1,k+2,k+1,k+3,k+2)}}const hg=new THREE.BufferGeometry();hg.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));hg.setIndex(idx);hg.computeVertexNormals();const hm=std('Wood049',{side:THREE.DoubleSide,color:0xffd9a0});const h=new THREE.Mesh(boxUV(hg,.8),hm);h.castShadow=true;g.add(h);const o=new THREE.Group();o.add(g);
   const tr=[];for(let i=0;i<9;i++){const a=Math.PI*(i/8)+0;const b=new THREE.BoxGeometry(.24,L,.06);b.translate(0,0,.6);b.rotateY(a+Math.PI/2);tr.push(b)}const t=new THREE.Mesh(boxUV(mergeGeometries(tr),.6),wood);t.castShadow=t.receiveShadow=true;o.add(t);o.userData={spin:g,L};scene.add(o);return o};
  G.screw1=mk();G.screw2=mk();G.screw3=mk()}
 // ---- cart
 {const g=new THREE.Group();const bx=(w,h,d,x,y,z,m=wood)=>{const e=new THREE.Mesh(blockGeo(20+x*3|0,w,h,d,.05,.01),m);e.position.set(x,y,z);e.castShadow=e.receiveShadow=true;g.add(e);return e};bx(3,.16,1.7,0,1,0);bx(3,.5,.1,0,1.3,.85);bx(3,.5,.1,0,1.3,-.85);bx(.1,.5,1.7,-1.5,1.3,0);bx(2.6,.1,.12,2.6,.95,.5);bx(2.6,.1,.12,2.6,.95,-.5);bx(.12,.12,1.6,3.8,1,0);
  const wh=[];for(const x of[-.85,.85])for(const z of[-1.05,1.05]){const w=new THREE.Group();const t=new THREE.Mesh(new THREE.TorusGeometry(.62,.085,10,30),wood);t.castShadow=true;w.add(t);for(let k=0;k<5;k++){const s=new THREE.Mesh(new THREE.BoxGeometry(1.2,.09,.08),wood);s.rotation.z=k*Math.PI/5;s.castShadow=true;w.add(s)}w.position.set(x,.68,z);g.add(w);wh.push(w)}
  const rg=[rockGeo(71,.8),rockGeo(72,.9)];const R2=rng(4);for(let i=0;i<13;i++){const m=new THREE.Mesh(rg[i%2],dark);const k=i<7?0:i<11?1:2;m.position.set((R2()-.5)*(2.2-k*.6),1.45+k*.58,(R2()-.5)*(1.1-k*.3));m.scale.setScalar(.5+R2()*.16);m.rotation.set(R2()*6,R2()*6,0);m.castShadow=m.receiveShadow=true;g.add(m)}g.userData.wh=wh;scene.add(g);G.cart=g}
 // ---- leak jets
 {const R3=rng(8);G.jets=[];const mat=W.streamMat(.95);for(let i=0;i<13;i++){const a=i/13*6.283+R3()*.3;const pts=[];const v=2.2+R3()*1.6,y0=-.45-R3()*.55;for(let k=0;k<=12;k++){const t=k/12*.8;pts.push(V(Math.cos(a)*(RI-.2-v*t),y0-4.9*t*t,Math.sin(a)*(RI-.2-v*t)))}const m=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),16,.10+R3()*.1,7),mat);m.renderOrder=6;m.userData={end:pts[8],a,on:R3()};m.visible=false;W.S2.add(m);G.jets.push(m)}
  G.pours=[];for(let i=0;i<3;i++){const m=new THREE.Mesh(new THREE.BufferGeometry(),mat);m.visible=false;m.renderOrder=6;W.S2.add(m);G.pours.push(m)}}
 // ---- sky sign + strata sign
 const sign=(w,h,draw,o={})=>{const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'));const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return new THREE.Mesh(new THREE.PlaneGeometry(w/100,h/100),new THREE.MeshBasicMaterial({map:t,transparent:true,...o}))};
 G.sign=sign(1100,420,g=>{g.textAlign='center';g.font='900 190px NS';const gr=g.createLinearGradient(0,30,0,230);gr.addColorStop(0,'#dfe7ee');gr.addColorStop(.45,'#7f91a2');gr.addColorStop(.52,'#3f5266');gr.addColorStop(1,'#b4c3d0');for(let i=9;i>0;i--){g.fillStyle=`rgb(${50+i*4},${64+i*4},${80+i*4})`;g.fillText('今から',550+i*.8,190+i)}g.fillStyle=gr;g.fillText('今から',550,190);for(let i=9;i>0;i--){g.fillStyle='rgb(62,78,95)';g.fillText('雑 学',550+i*.8,385+i)}g.save();g.translate(0,195);g.fillStyle=gr;g.fillText('雑 学',550,190);g.restore()});scene.add(G.sign);G.sign.material.opacity=.97;
 G.mark=sign(700,140,g=>{g.textAlign='center';g.font='900 100px NS';g.fillStyle='rgba(235,240,245,.95)';g.fillText('今から雑学',350,105)});scene.add(G.mark);
}
export function wood_(){return G._wood}
