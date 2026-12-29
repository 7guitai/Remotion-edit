=====BUILD=====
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
=====MAIN=====
const {TT,bao,flow,dough,cutBun}=BB;const AM=[3.2,1.5,.25];
const block=()=>show(G.block,0,FY,0);const Bao=(c,o={},x=0,y=TT,z=0,s=1.25)=>{const g=show(G.bao,x,y,z,s);bao(g.userData.m,c,o);return g};
const Flow=(k,t,y=TT,wa=0)=>{if(k<=.01)return;show(G.flow,0,y,0);G.flow.userData.m.material=wa?G.wa:G.am;flow(G.flow.userData.m,k,t)};
const drops=(t,t0,x,y,z,n,sd,o={})=>burst(t,t0,x,y,z,n,sd,{c:AM,sp:4,up:5,sz:.16,life:.9,...o});
// amber string of beads along a ballistic arc
const arc=(t,a,v,T1,n=70,r=.12,g=14)=>{for(let i=0;i<n;i++){const u=((i/n+t*1.7)%1)*T1;gl(a.x+v.x*u+(rv(i)-.5)*.14*(u+.2),a.y+v.y*u-.5*g*u*u,a.z+v.z*u+(rv(i+50)-.5)*.14,r*(.7+.6*rv(i+90)),.95,AM)}};
const Cut=(t,melt,x=0,y=TT,z=.4,s=1.4)=>{const g=show(G.cut,x,y,z,s);cutBun(t,melt);return g};
const SH={
hook(t,S,E,c){block();const k=eOut(ss(c[1]-.05,c[2]-.05,t));const cc=2*k;const g=Bao(cc,{},0,TT,0,1.3*swing(t,c[2]-.05,.1));g.rotation.y=k*2.2+(t-c[2])*.35*(t>c[2]);
  if(t<c[1]+.25){const l=show(G.ladle,.1,TT+2.6-.6*ss(S,c[1],t),.3,1);l.rotation.z=.75*ss(S+.05,c[1]-.1,t);l.userData.s.visible=t<c[1];if(t<c[1]+.05)for(let i=0;i<60;i++){const p=(i/60+t*2)%1;gl(-.85+.1*(rv(i)-.5),TT+2.2-p*2.1,.3+.1*(rv(i+9)-.5),.15,.95,AM)}}
  if(t>c[2]-.1){ringL(t,0,TT+2,.2,2.9+.2*Math.sin(t*6),GOLD,70);spark(t,c[2]-.05,0,TT+2,2.4,60,31)}
  camera((t-S)/(E-S),[[0,[3.0,7.4,12.5],[0,3.1,0],45],[.5,[1.2,6.0,12.6],[0,3.5,0],45],[1,[-1.2,5.0,13],[0,3.7,0],45]]);const j=t>c[2]-.05;two(t,j?'cheer':'point',j?'akimbo':'direct')},
spill(t,S,E,c){block();const p=c[1]+.35;Bao(.06,{},0,TT+.05,0,1.12);const fl=ss(p,p+.35,t)*.35+ss(p+.3,c[3]+.75,t)*.65;Flow(fl,t,TT+.1);
  const l=show(G.ladle,.9,TT+2.7+.1*Math.sin(t*5),.2,1.15);l.rotation.z=1.0*ss(c[1]-.25,p,t);l.userData.s.visible=t<p+.2;if(t>c[1]-.1&&t<c[2]+.5)for(let i=0;i<90;i++){const q=(i/90+t*2.2)%1;gl(-.15+.22*(rv(i)-.5),TT+2.5-q*2.4,.2+.22*(rv(i+9)-.5),.19,.95,AM)}
  drops(t,p,0,TT+.2,0,50,41,{sp:7,up:4});for(let i=0;i<6;i++)drops(t,c[2]+i*.13,Math.cos(i*2.1)*3.4,TT-.1,Math.sin(i*2.1)*2+1.4,16,60+i,{sp:3,up:2.4});
  camera((t-S)/(E-S),[[0,[-3.0,7.6,12.5],[0,3.0,0],45],[.55,[0,6.4,12.6],[0,2.9,0],46],[1,[2.4,6.0,13.6],[0,2.8,0],47]]);shake(t,c[3],.12);const j=t>c[3]-.1;two(t,j?'panic':'direct',j?'panic':'cheer',{a:{face:j?'shock':'smile'},b:{face:j?'shock':'joy'}})},
pour(t,S,E,c){block();const k=eOut(ss(c[1]-.05,c[1]+.6,t));Bao(k,{},0,TT,0,1.35*swing(t,c[1]+.6,.06));const f=show(G.funnel,0,TT+3.1+2.6*(1-eOut(ss(c[1]+.45,c[2]-.05,t))),.1,1.0);f.visible=t>c[1]+.4;f.userData.s.visible=t>c[2];
  if(t>c[2]-.05){const l=show(G.ladle,1.35,TT+5.3,.1,.95);l.rotation.z=.9*ss(c[2]-.05,c[2]+.2,t);l.userData.s.visible=t<c[2]+.5;for(let i=0;i<50;i++){const q=(i/50+t*2.2)%1;gl(.35+.12*(rv(i)-.5),TT+5.4-q*.6,.1,.15,.95,AM);gl(.1*(rv(i)-.5),TT+3.1-q*2.6,.1,.13,.95,AM)}show(G.pool,0,TT+.2+1.5*ss(c[2]+.1,E,t),0,1).scale.set(lerp(1.7,2.55,ss(c[2]+.1,E,t)),1,lerp(1.7,2.55,ss(c[2]+.1,E,t)))}
  camera((t-S)/(E-S),[[0,[3.0,5.2,13.6],[0,3.6,0],46],[1,[-1.0,7.4,12.8],[0,3.8,0],46]]);two(t,t>c[2]?'cheer':'point','direct')},
soggy(t,S,E,c){const y0=TT+2.5,b=c[3]-.02,sag=1.0*ss(c[1],b,t)+.25*Math.sin(t*14)*.12*ss(c[2],b,t),br=t>b;const y=y0+(br?.25*Math.exp(-(t-b)*6)*Math.sin((t-b)*30):0);
  Bao(1,{sag:br?.35:sag,tear:br?eOut(ss(b,b+.14,t)):0},0,y,0,1.25);put(1,V(-3.05,FY,.6),1.1,'carry',t,{s:2.0,face:br?'shock':'sad'});put(3,V(3.05,FY,.6),-1.1,'carry',t,{s:2.0,face:br?'shock':'sad'});
  if(!br){show(G.pool,0,y+1.9,0,1).scale.set(2.35,1,2.35);for(let i=0;i<26*ss(c[1],b,t);i++){const q=(t*1.5+rv(i))%1;gl((rv(i+20)-.5)*1.6,y-sag-.1-q*q*(y-sag-FY),(rv(i+40)-.5)*1+.5,.12,.95,AM)}}
  else{for(let i=0;i<300;i++){const q=(t-b)-rv(i)*.35;if(q<0)continue;const yy=y+.6-13*q*q;if(yy<FY)continue;gl((rv(i+20)-.5)*(1.6+q),yy,(rv(i+40)-.5)*1.4+1.2,.2,.95,AM)}const q=ss(b+.28,b+.9,t);show(G.pool,0,FY+.05,1,1).scale.set(3.6*q+.01,1,3.0*q+.01);drops(t,b+.3,0,FY+.2,1,60,81,{sp:7,up:5})}
  camera((t-S)/(E-S),[[0,[-3.0,4.6,13.5],[0,3.9,0],47],[.7,[-.5,3.4,12.4],[0,3.9,0],46],[1,[1.5,4.0,13.6],[0,3.6,0],48]]);shake(t,b+.28,.25)},
inject(t,S,E,c){block();const k=1+eOut(ss(c[1]-.2,c[2]-.1,t));const n=c[3]+.12;const pr=ss(n,E,t);Bao(k,{},0,TT,0,1.25*(1+.10*pr)*swing(t,n,.05));
  if(t>c[2]-.35){const y=lerp(TT+8,TT+4.0,eOut(ss(c[2]-.35,c[2]+.15,t)))-1.25*eOut(ss(c[3]-.1,n,t));const s=show(G.syr,.0,y,.6,1.15);s.rotation.z=-.42;s.position.x=.95;const u=s.userData,lv=lerp(1.9,.25,pr);u.l.position.y=1.02;u.l.scale.y=lv;u.p.position.y=1.02+lv+.1;put(3,V(3.0,FY,2.6),-.9,'direct',t,{s:1.5,face:'joy'})}else put(3,V(3.0,FY,2.6),-.6,'akimbo',t,{s:1.5});put(1,V(-2.8,FY,2.8),.6,t>n?'cheer':'point',t,{s:1.5});
  camera((t-S)/(E-S),[[0,[-2.4,4.6,12.8],[0,3.7,0],45],[.55,[.4,5.0,13.6],[.2,4.4,0],46],[1,[2.6,5.6,12.6],[.2,4.1,0],45]])},
squirt(t,S,E,c){block();const o=c[1]-.1,p=c[2]-.05;const run=ss(p,E+.2,t);Bao(2,{},0,TT,0,1.37-.18*run+.02*Math.sin(t*40)*(t>o&&t<p));
  if(t<o+.5){const s=show(G.syr,.95+3*eIn(ss(o,o+.5,t)),TT+2.75+4*eIn(ss(o,o+.5,t)),.6,1.15);s.rotation.z=-.42;s.userData.l.scale.y=.2;s.userData.l.position.y=1.02;s.userData.p.position.y=1.35}
  const a=V(.62,TT+3.0,1.0);spark(t,o,a.x,a.y,a.z,24,90);if(t>p){const w=1+.1*Math.sin(t*30);arc(t,a,{x:-2.1*w,y:9.2,z:1.2},1.32,150,.17);arc(t+.3,a,{x:2.0,y:7.6,z:1.4},1.05,70,.12);for(let i=0;i<9;i++)drops(t,p+.45+i*.18,-2.55,FY+2.9,2.7,16,100+i,{sp:3.4,up:2.4,life:.6})}
  put(1,V(-2.6,FY,2.6),.5,t>p+.4?'panic':'shrug',t,{s:1.6,face:t>p?'shock':'sad'});put(3,V(2.7,FY,2.8),-.6,t>c[3]?'faint':'akimbo',t,{s:1.45,face:t>p?'shock':'smile'});
  camera((t-S)/(E-S),[[0,[2.4,5.8,12],[.2,4.2,0],44],[.45,[1.2,4.8,13],[0,4.4,0],46],[1,[-1.6,4.4,14.2],[0,4.7,0],47]]);shake(t,p,.14,.8)},
ice(t,S,E,c){block();const w=c[1]+.3,m=c[2]-.05,q=ss(m,c[3]+.5,t);const cl=eOut(ss(w,m-.05,t));const col=ss(c[3]-.05,c[3]+.35,t);
  const y=TT+.06+land(t,S+.42,6);const ic=show(G.ice,0,y,0,1.35*(1-.62*q));ic.scale.y*=(1-.25*q);ic.visible=cl<.9;if(cl>0||1)Bao(lerp(.05,1.92,cl),{f:(r,yy,ph,u)=>{const d=col*(.75+.15*Math.sin(ph*3+1));return[r*(1+.5*col*Math.exp(-Math.pow(yy-.5,2)))*(1+.10*col*Math.sin(ph*7+yy*3)),yy*(1-d)+.05]}},0,TT,0,1.3);spark(t,S+.42,0,TT+.3,1,30,120,{c:[2,3,4]});
  if(t>m){Flow(.62+.38*q,t,TT,1);const g=G.flow;g.visible=true;G.flow.scale.set(.6+.4*q,1,.6+.4*q);for(let i=0;i<60*q;i++){const p=(t*1.4+rv(i))%1,a=rv(i+33)*6.283;gl(Math.cos(a)*2.5,TT+1.6*(1-col)-p*1.5,Math.sin(a)*2.5,.1,.9,[1.2,2.6,3.6])}}
  if(t<c[1]+.4)for(let i=0;i<30;i++)gl((rv(i)-.5)*4,TT+rv(i+7)*3.4+.2*Math.sin(t*3+i),(rv(i+3)-.5)*3+1,.06,.8*Math.abs(Math.sin(t*4+i)),[2,3,4]);
  camera((t-S)/(E-S),[[0,[-2.8,5.4,13],[0,3.3,0],45],[.6,[1,6.6,12.4],[0,3.1,0],45],[1,[2.8,7.2,12.4],[0,2.7,0],45]]);const j=t>c[3]-.05;two(t,j?'faint':'point',j?'shrug':'akimbo',{a:{face:j?'sad':'smile'},b:{face:j?'sad':'smile'}})},
broth(t,S,E,c){const y=FY+1.0;show(G.pot,0,y,0,1.12);for(let i=0;i<110;i++){const a=rv(i)*6.283,p=(t*2.2+rv(i+9))%1;gl(Math.cos(a)*2.0*Math.sqrt(rv(i+5)),FY+.05+p*.95,Math.sin(a)*2.0*Math.sqrt(rv(i+5))+.5,.28*(1-p*.6),.8,p<.5?[.6,1.4,4]:[4,1.5,.4])}
  const ty=y+2.45*1.12;inst(G.bones,9,(o,i)=>{const t0=c[1]-.3+i*.09;if(t<t0-.4)return false;const a=i*2.4,r=.5+1.3*rv(i+3);const u=t-t0;o.position.set(Math.cos(a+t*.3)*r,u<0?ty+land(t,t0,5):ty+.08+.12*Math.sin(t*7+i*2),Math.sin(a+t*.3)*r);o.rotation.set(1.2+Math.sin(t*3+i)*.3,i*1.3+t*.4,.5);o.scale.setScalar(1.15)});
  inst(G.skinP,10,(o,i)=>{const t0=c[1]-.4+i*.09;if(t<t0-.4)return false;const a=i*2.4+1.2,r=.4+1.5*rv(i+13);o.position.set(Math.cos(a+t*.3)*r,t<t0?ty+land(t,t0,5):ty+.08+.1*Math.sin(t*8+i*3),Math.sin(a+t*.3)*r);o.rotation.set(-1.4+.25*Math.sin(t*5+i),i,.2);o.scale.setScalar(1.05)});
  for(let i=0;i<10;i++)drops(t,c[1]-.35+i*.09,Math.cos(i*2.4)*1.2,ty,Math.sin(i*2.4)*1.2,10,140+i,{sp:2,up:3.4,life:.5});bub(t,0,ty-.05,ty+.35,0,50,2.1,7);steam(t,0,ty+.2,0,50,2.0,4.2,.16*ss(c[2]-.3,c[3],t)+.05);
  const lq=t>c[2]-.1;if(lq){const a=t*2.6;const l=show(G.ladle,Math.cos(a)*.9,ty-.35,Math.sin(a)*.7,1.0);l.rotation.z=.12;l.userData.s.visible=false}
  camera((t-S)/(E-S),[[0,[-3.0,8.6,11.8],[0,3.6,0],45],[1,[3.0,7.4,12.6],[0,3.9,0],45]]);two(t,lq?'crank':'point',lq?'cheer':'direct')},
cool(t,S,E,c){block();const y=TT;show(G.tray,0,y,0,1);const fr=ss(c[1],c[2],t),wob=t>c[2]-.05?.42*Math.exp(-((t-c[2]+.05)%.72)*3.2)*(t<c[3]+1?1:.4):0;show(G.jelly,0,y+.14,0,1);G.jelly.userData.up(5.6,lerp(.25,1.25,eOut(ss(S-.2,c[0]+.4,t)))+(t<c[1]?.05*Math.sin(t*12):0)+.35*ss(c[2]-.1,c[2]+.1,t),4.0,wob,t-c[2]);
  if(t<c[1]-.05){const l=show(G.ladle,.9,y+3.0,.2,1.2);l.rotation.z=1.0;l.userData.s.visible=false;for(let i=0;i<90;i++){const q=(i/90+t*2.2)%1;gl(-.15+.26*(rv(i)-.5),y+2.7-q*1.9,.2+.2*(rv(i+9)-.5),.2,.95,AM)}}
  const cd=ss(c[1]-.1,c[1]+.3,t)*(1-ss(c[2]+.2,c[3],t));for(let i=0;i<150*cd;i++){const p=(t*.5+rv(i))%1;gl((rv(i+5)-.5)*7+.5*Math.sin(t*2+i),y+5.4-p*4.4,(rv(i+11)-.5)*5,.07+.05*rv(i+2),.9*Math.sin(p*3.14),[2,3,4])}
  if(t>c[2]-.1){const u=(t-c[2]+.05)%.72;put(1,V(-2.5,FY,3.6),.75,'direct',t,{s:1.5,face:'joy'});spark(t,c[2],-1.9,y+1.3,2.0,18,150,{c:AM})}else put(1,V(-2.7,FY,3.2),.6,'point',t,{s:1.45});put(3,V(2.8,FY,3.0),-.6,t>c[3]-.1?'dance':'akimbo',t,{s:1.45});if(t>c[3]-.05)spark(t,c[3]-.05,0,y+1.8,1.8,50,151);
  camera((t-S)/(E-S),[[0,[2.8,7.4,11.8],[0,2.9,0],45],[.5,[.2,5.6,12],[0,3.0,0],44],[1,[-2.6,5.0,12.2],[0,3.2,0],43]])},
mince(t,S,E,c){block();const m=c[2]-.1;const T=.2,q=(t-c[1]+.12)/T,n=Math.floor(q),f=q-n;const chop=t>c[1]-.12&&t<m;
  if(t<m+.05){const cut=clamp((t-c[1]+.12)/(m-c[1]+.1));const L=5.0*(1-cut);if(L>.1){show(G.jelly,-2.5+L/2,TT,0,1);G.jelly.userData.up(L,1.5,2.6,chop?.10*Math.exp(-f*4):0,t)}
   inst(G.cubes,240,(o,i)=>{const x=2.4-(i/240)*5.0,ct=c[1]-.12+(2.5-x)/5*(m-c[1]+.1);if(t<ct)return false;const u=Math.min(1,(t-ct)/.25);o.position.set(x+.35*u*rv(i+4)+.1,TT+.16+[0,.3,.6,.9][i%4]*(1-.55*u)+.25*Math.sin(u*3.14),-1.15+(i*7%9)/8*2.4+.2*(rv(i)-.5));o.rotation.set(rv(i)*2*u,rv(i+1)*3*u,rv(i+2)*2*u);o.scale.setScalar(.95)});
   const kx=2.5-5*cut,ky=chop?TT+.02+1.5*Math.pow(Math.abs(Math.sin(f*3.14)),.8):TT+2.4;const k=show(G.knife,kx,ky,-1.6,1.0);k.rotation.y=-Math.PI/2;k.rotation.order='YXZ';if(chop)spark(t,c[1]-.12+n*T,kx,TT+.8,1.4,8,160+n,{c:AM,life:.3})}
  else{const u=ss(m,c[3]+.2,t);const sq=1+.08*Math.sin(t*14)*ss(c[3]-.1,c[3],t);show(G.mound,0,TT+.35,0,1).scale.set(2.3*sq,1.75/sq*swing(t,m+.25,.12),2.1*sq);G.mound.rotation.y=2.4*ss(c[3]-.1,E,t);G.mound.position.y+=land(t,m+.22,5);
   inst(G.cubes,130,(o,i)=>{const t0=m+.25+rv(i)*(c[3]+.15-m-.25),a=i*2.4,h=Math.acos(1-.92*rv(i+60));const R=[Math.sin(h)*Math.cos(a+2.4*ss(c[3]-.1,E,t))*2.3,Math.cos(h)*1.8,Math.sin(h)*Math.sin(a+2.4*ss(c[3]-.1,E,t))*2.1];const y=t<t0?land(t,t0,6,.45):0;if(t<t0-.45)return false;o.position.set(R[0]*1.0*sq,TT+.35+R[1]/sq+y,R[2]*sq);o.rotation.set(rv(i)*3,rv(i+1)*3+y,rv(i+2)*3);o.scale.setScalar(.95)})}
  camera((t-S)/(E-S),[[0,[-3.0,6.6,12.2],[0,2.9,0],44],[.6,[1.6,6.2,11.8],[0,2.9,0],43],[1,[2.6,5.6,12.6],[0,3.2,0],44]]);two(t,t<m?'point':'crank',t<m?'direct':'crank')},
thin(t,S,E,c){block();const b=c[3]+.02;const k=eOut(ss(c[2]-.1,b,t))*1.0;const br=t>b;const ls=1+.22*ss(c[1]-.1,c[2]-.1,t);show(G.mound,0,TT+.42,0,1).scale.set(1.5,1.2,1.5);inst(G.cubes,46,(o,i)=>{const a=i*2.4,h=Math.acos(1-.9*rv(i+60));o.position.set(Math.sin(h)*Math.cos(a)*1.5,TT+.42+Math.cos(h)*1.24,Math.sin(h)*Math.sin(a)*1.5);o.rotation.set(rv(i)*3,rv(i+1)*3,0);o.scale.setScalar(.8)});if(br){inst(G.cubes,60,(o,i)=>{const u=t-b-rv(i)*.2;const a=(rv(i+5)-.5)*1.5;const y0=TT+1.2;if(u<0){o.position.set(0,TT+.9,0);o.scale.setScalar(.3);return}const y=Math.max(TT+.15,y0+3*u-12*u*u);o.position.set(Math.sin(a)*(1.2+3.2*Math.min(u,.55)),y,1.2+3.0*Math.min(u,.55)*(.5+rv(i)));o.rotation.set(u*9*(u<.5),i,u*7*(u<.5));o.scale.setScalar(.8)})}
  Bao(br?1.15:lerp(.03,1.35,k),{tear:br?eOut(ss(b,b+.16,t))*(1+.05*Math.sin(t*20)):0,pl:br?.4:k*.4},0,TT,0,1.3*(k<.05?ls:1.08));if(t>c[1]-.1&&t<c[2])for(let i=0;i<24;i++)gl(-3.4+i*.3,TT+.35,3.2*Math.sqrt(Math.max(0,1-Math.pow((-3.4+i*.3)/3.9,2))),.08,.9*Math.abs(Math.sin(t*9)),GOLD);spark(t,b,0,TT+2,2.4,50,170,{c:[3,2.8,2.2]});
  camera((t-S)/(E-S),[[0,[3.0,7.2,12.4],[0,2.9,0],45],[.6,[.4,5.4,12.4],[0,3.3,0],45],[1,[-1.4,5.0,11.8],[0,3.3,0],43]]);shake(t,b,.18);const j=br;two(t,j?'panic':'pull',j?'shrug':'pull',{a:{face:j?'shock':'smile'},b:{face:j?'sad':'smile'}})},
roll(t,S,E,c){block();const u=ss(c[1]-.1,c[2]-.1,t),v=ss(c[3]-.1,c[3]+.2,t);const g=show(G.dough,0,TT+.02,1.2,1.0);dough(g,lerp(2.1,3.05,u),lerp(.55,.72,v),lerp(.55,.15,u));
  const s=Math.sin((t-S)*8.5);const side=t<c[2]?1:0;if(t<c[2]+.1){const x=(2.35+.45*s)*(Math.floor((t-c[1])/.5)%2?-1:1);const p=show(G.pin,x,TT+lerp(1.06,.52,u),-.4,1.05);p.rotation.z=-x/.34}else{const p=show(G.pin,3.2,TT+2.4,-1.4,1);p.rotation.set(.5,.8,.3);p.visible=false}
  if(t>c[1]+.3&&t<c[2]+.1)for(const q of[-1,1])for(let i=0;i<16;i++)gl(q*(1.9+i*.07),TT+.36+.1*Math.sin(t*9),1.35,.09,.95,CY);if(t>c[2]-.05){const h=.72+.3+.12*Math.sin(t*9);for(let i=0;i<30;i++)gl(-1.0+i*.069,TT+h,1.35,.1,.95,GOLD);for(let i=0;i<12;i++)for(const q of[-1,1])gl(q*1.0,TT+h-i*.03,1.35,.09,.95,GOLD)}spark(t,c[3],0,TT+1,1.7,40,180);
  camera((t-S)/(E-S),[[0,[-3.0,5.6,12],[0,2.9,0],44],[.5,[0,4.4,11.8],[0,2.7,0],42],[1,[2.0,3.8,10.8],[0,2.7,0],41]]);two(t,t<c[2]?'crank':'point',t>c[3]?'cheer':'direct')},
pleat(t,S,E,c){block();const p=ss(c[1]-.15,c[2]-.02,t),k=eOut(ss(c[2]-.05,c[3]-.05,t));const g=Bao(lerp(1,1.45,p)+.55*k,{pl:lerp(p,1,k>0?1:0)},0,TT,0,1.35*swing(t,c[3]-.05,.12));g.rotation.y=p*1.2+k*1.9;if(k<.6)show(G.mound,0,TT+.55,0,1).scale.set(1.5,1.35,1.5);
  if(p>0&&p<1)for(let i=0;i<26;i++){const a=Math.PI/2+p*Math.PI*2-g.rotation.y-i*.02;gl(Math.cos(a)*2.6,TT+2.9+.3*rv(i),Math.sin(a)*2.6,.1,.9,GOLD)}if(t>c[3]-.08){spark(t,c[3]-.05,0,TT+4.1,.6,70,190);ringH(t,0,TT+4.0,0,1.0+1.6*ss(c[3],E,t),GOLD,60)}
  camera((t-S)/(E-S),[[0,[-2.6,10.2,9.0],[0,2.8,0],45],[.6,[1.4,8.6,10.6],[0,3.2,0],45],[1,[3.0,5.8,12.6],[0,3.6,0],45]]);two(t,t>c[3]-.05?'cheer':'crank',t>c[3]-.05?'dance':'point')},
steam(t,S,E,c){const y=FY+.9;show(G.steamer,0,y,0,1);const m=ss(c[2]-.1,c[3]+.25,t);const lid=1-eOut(ss(S+.05,c[1]+.1,t));const g=Cut(t,m,0,y+.3,.15,1.5*(1+.05*m));g.scale.y*=1+.03*Math.sin(t*8)*m;show(G.lid,0,y+4.9+lid*4+.12*Math.sin(t*11),-.9,1).rotation.z=.05*Math.sin(t*9);
  for(let i=0;i<70;i++){const a=(rv(i)-.5)*5.4,p=(t*1.8+rv(i+9))%1;gl(a,FY+p*.8,.9*(rv(i+5)-.5),.24*(1-p*.6),.8,p<.5?[.6,1.4,4]:[4,1.5,.4])}steam(t,-2.4,y+.6,.4,26,.6,5,.22);steam(t,2.4,y+.6,.4,26,.6,5,.22,40);if(m>0&&m<1)bub(t,0,y+1.0,y+3.0,.6,34,1.7,3);if(t>c[3]){spark(t,c[3]+.1,0,y+2.4,1.0,60,200,{c:AM});ringL(t,0,y+2.3,.5,3.0,AM,70)}
  camera((t-S)/(E-S),[[0,[2.6,4.6,13.6],[0,3.7,0],46],[.55,[.4,4.2,11.6],[0,3.3,0],43],[1,[-1.6,4.0,11.0],[0,3.3,0],42]]);two(t,t>c[3]?'cheer':'point',t>c[3]?'cheer':'akimbo')},
reveal(t,S,E,c){block();const a=c[2]-.08;if(t<a){Bao(.35+.1*Math.sin(t*4),{},0,TT,0,1.2);Flow(ss(S-.1,c[1]+.6,t),t,TT+.3);for(let i=0;i<60;i++){const q=(i/60+t*2)%1;gl(.2*(rv(i)-.5),TT+4.6-q*4.2,.2,.17,.95,AM)}if(t>c[1]+.55)cross(0,TT+1.9,3.4,2.1*Math.min(1,(t-c[1]-.55)/.12));
   camera((t-S)/(a-S),[[0,[-2.4,5.2,13.2],[0,3.4,0],46],[1,[-.6,5.0,12.4],[0,3.5,0],45]]);two(t,'shrug','shrug')}
  else{const k=eOut(ss(a,a+.38,t)),j=a+.36;if(k<.98)Bao(lerp(.3,2,k),{},0,TT,0,1.4);else Cut(t,0,0,TT,.4,1.45*swing(t,j,.12));inst(G.cubes,150,(o,i)=>{if(t>j)return false;const u=1-k,r=5.5*u*(.6+rv(i))+.6,q=i*2.4+t*5;o.position.set(Math.cos(q)*r,TT+1.5+Math.sin(i*1.7)*3.2*u+2*u,Math.sin(q)*r*.7+.8);o.rotation.set(t*6+i,t*5,i);o.scale.setScalar(1.1)});
   spark(t,j,0,TT+2.4,1.8,90,210);if(t>j){ringL(t,0,TT+2.0,.9,3.05+.15*Math.sin(t*7),GOLD,80);for(let i=0;i<40;i++)gl((rv(i)-.5)*4.4,TT+.7+rv(i+8)*2.4,.95,.05,.9*Math.abs(Math.sin(t*5+i)),AM)}
   camera((t-a)/(E-a),[[0,[.8,5.0,13.6],[0,3.6,0],46],[1,[0,4.4,11.2],[0,3.5,0],43]]);shake(t,j,.2);two(t,t>j?'cheer':'point',t>j?'dance':'direct')}},
end(t,S,E,c){const y=FY+2.6;const r=show(G.renge,0,y+.1+.12*Math.sin(t*3),0,1.3);r.rotation.y=.12*Math.sin(t*1.5);const g=Bao(2,{},0,y-.55+.12*Math.sin(t*3),0,1.05*swing(t,c[2],.08));g.rotation.y=t*.4;steam(t,0,y+3.0,.4,40,1.0,3,.2);ringL(t,0,y+1.5,-.5,3.2,GOLD,80,.8);conf(t,S-.1);
  camera((t-S)/(E-S),[[0,[-3.0,3.4,13.4],[0,4.0,0],47],[1,[2.6,4.6,14.2],[0,4.0,0],47]]);put(0,V(-2.9,FY,2.4),.4,'cheer',t,{s:1.35});put(1,V(2.9,FY,2.4),-.4,'dance',t,{s:1.35});put(2,V(-1.5,FY,3.3),.15,'dance',t,{s:1.25});put(3,V(1.5,FY,3.3),-.15,'cheer',t,{s:1.25});put(4,V(-3.3,FY,-.6),.4,'cheer',t,{s:1.5});put(5,V(3.3,FY,-.6),-.4,'cheer',t,{s:1.5})},
gag(t,S,E,c){const b=c[1]+.5,p=c[3]-.12;const ax=-1.75;put(2,V(ax,FY,1.2),1.25,t>b-.1?'bite':t>c[1]-.1?'direct':'akimbo',t,{s:2.1,face:t>p?'shock':'joy'});put(1,V(2.1,FY,1.0),-.9,t>p+.2?'panic':'akimbo',t,{s:2.0,face:t>p?'shock':'smile'});
  const k=eOut(ss(c[1]-.2,b,t));const sq=t>b?1-.14*Math.min(1,(t-b)/.1)+.03*Math.sin(t*30)*(t<p):1;const x=lerp(0,-.62,k),y=lerp(FY+1.3,FY+2.35,k);Bao(2,{},x,y,1.6,.46*sq);steam(t,x,y+1.2,1.5,20,.4,1.6,.2);
  if(t>p){arc(t,V(x+.7,y+.75,1.7),{x:5.2,y:3.0,z:-.6},.52,130,.13,13);for(let i=0;i<8;i++)drops(t,p+.25+i*.1,1.95,FY+3.0,1.5,22,230+i,{sp:3.6,up:3,life:.55})}
  camera((t-S)/(E-S),[[0,[-1.4,3.8,11.0],[0,3.6,0],45],[1,[1.2,3.9,10.0],[.1,3.7,0],44]]);shake(t,p+.1,.15)},
};
=====MIX=====
c=C['hook'];water(S['hook']+.1,c[1],-9);squish(c[1]-.05,-6,.5);wh(c[1],-9);put(sfx,shimmer(),c[2]-.05,db(-6));pop(c[2]-.05,-5);boom(c[2],-7);wh(c[3],-10)
c=C['spill'];p=c[1]+.35;water(c[1]-.1,c[2]+.5,-7);splash(p,-6,.6);wh(c[2],-9);splash(c[3]-.05,-3,1);water(c[3],c[3]+.9,-8)
for i in range(6):pop(c[2]+i*.13,-13)
c=C['pour'];wh(c[1]-.05,-8);squish(c[1],-7,.5);pop(c[1]+.6,-7);put(sfx,clank(500,.3,.5),c[2]-.05,db(-8));water(c[2],E['pour'],-7)
c=C['soggy'];squish(c[1],-8,.8);tone(c[1],260,150,c[3]-c[1],-18);rattle(c[2],c[3]-.05,-16,.09);b=c[3]-.02;crunch(b,-5);splash(b+.28,-2,1);boom(b+.28,-6);water(b+.3,b+.9,-8)
c=C['inject'];squish(c[1]-.2,-7,.6);pop(c[2]-.1,-7);wh(c[2]-.3,-7);squish(c[3]+.05,-5,.3);press(c[3]+.12,E['inject'],-9);bubs(c[3]+.12,E['inject'],-12,14)
c=C['squirt'];pop(c[1]-.1,-3);wh(c[1]-.05,-6);p=c[2]-.05;hiss(p,E['squirt'],-9);water(p,E['squirt'],-6);sprg(p,-10,300)
for i in range(4):splash(p+.45+i*.25,-10,.4)
c=C['ice'];put(sfx,clank(1400,.3,.4),S['ice']+.42,db(-5));boom(S['ice']+.42,-7);squish(c[1]+.3,-7,.5);water(c[2]-.05,c[3]+.4,-10);squish(c[3]-.05,-2,.9);splash(c[3]+.05,-6,.7);sprg(c[3]+.3,-12,170)
c=C['broth']
for i in range(10):splash(c[1]-.35+i*.09,-10,.3)
bubs(c[1],E['broth'],-7,18);hiss(c[2]-.2,E['broth'],-17);ratch(c[2],E['broth'],6,-15);put(sfx,shimmer(),c[3],db(-11))
c=C['cool'];water(S['cool'],c[1],-8);put(sfx,shimmer(),c[1]-.05,db(-8));tick(c[1]+.2,1900,-12);tick(c[1]+.35,2300,-12);sprg(c[2]-.05,-5,210);sprg(c[2]+.67,-8,240);pop(c[3]-.05,-6);put(sfx,shimmer(),c[3],db(-9))
c=C['mince'];t=c[1]-.12
while t<c[2]-.15:put(sfx,wood(210),t+.02,db(-3));tick(t+.02,900,-7);t+=.2
wh(c[2]-.1,-8);boom(c[2]+.12,-4);squish(c[2]+.12,-6,.4)
for i in range(12):pop(c[2]+.2+i*.05,-13)
squish(c[3]-.05,-5,.6)
c=C['thin'];wh(c[1]-.1,-10);tone(c[1],300,520,.6,-19);squish(c[2]-.1,-7,.6);crunch(c[3]+.02,-1);wh(c[3]+.02,-6);sprg(c[3]+.2,-9,170)
for i in range(8):pop(c[3]+.2+i*.05,-12)
c=C['roll'];roll(c[1]-.1,c[2],-7)
for i in range(3):wh(c[1]+i*.4,-13,i%4)
pop(c[2],-7);tick(c[2],900,-9);boom(c[3],-6);put(sfx,shimmer(),c[3],db(-8))
c=C['pleat'];a=c[1]-.15;b=c[2]-.02
for i in range(12):tick(a+(b-a)*i/12,520+55*i,-7);squish(a+(b-a)*i/12,-14,.08)
squish(c[2]-.05,-4,.6);wh(c[2],-8);pop(c[3]-.05,-3);put(sfx,shimmer(),c[3]-.05,db(-5));boom(c[3]-.03,-7)
c=C['steam'];wh(S['steam']+.1,-8);put(sfx,wood(160),c[1]+.1,db(-5));hiss(c[1],E['steam'],-13);bubs(c[2]-.1,c[3]+.3,-7,20);put(sfx,shimmer(),c[3]+.1,db(-5));pop(c[3]+.1,-6)
c=C['reveal'];water(S['reveal'],c[2]-.3,-10);splash(c[1]+.3,-8,.6);bell(c[1]+.55,220,-9);t=c[2]-.08;wh(t,-3);squish(t+.05,-5,.4);boom(t+.36,-1);put(sfx,shimmer(),t+.36,db(-3))
for i in range(8):pop(t+i*.045,-9);tick(t+i*.045,520+90*i,-10)
cheer()
c=C['gag'];squish(c[1]+.45,-5,.3);crunch(c[1]+.5,-10);p=c[3]-.12;splash(p,-3,.6);hiss(p,p+.6,-12);sprg(p+.25,-6,190);splash(p+.3,-6,.4)
SEG=(('spill','broth'),('thin','roll'))
CUT=((C['reveal'][2]-.32,C['reveal'][2]-.1),(C['gag'][3]-.14,END))
=====END=====
