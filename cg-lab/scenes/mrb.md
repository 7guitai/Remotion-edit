=====BUILD=====
export const MR=2.4;
export const RIBC=[0xff3b30,0x2f7bff,0xffc21e];
// twisted vane ribbon around the y axis: o.h half height, o.w width, o.tw twist, o.a0 start angle, o.s0 inner offset, o.bend sideways sway, o.round 1=fits inside unit sphere
export function ribGeo(geo,o){const n=o.n||40,m=6,h=o.h??.86,pos=[],ix=[];for(let i=0;i<=n;i++){const y=-h+2*h*i/n,q=y/(h||1),a=(o.a0||0)+(o.tw||0)*q+(o.ph||0);const lim=o.round?Math.sqrt(Math.max(.02,1-y*y))*.9:1;const w=(o.w??.5)*lim,s0=(o.s0??.05)*lim,bx=(o.bend||0)*Math.sin(q*2.2+(o.ph||0)),bz=(o.bend||0)*Math.cos(q*1.7+(o.ph||0));for(let j=0;j<=m;j++){const s=s0+(w-s0)*j/m;pos.push(Math.cos(a)*s+bx,y,Math.sin(a)*s+bz)}}
 for(let i=0;i<n;i++)for(let j=0;j<m;j++){const a=i*(m+1)+j;ix.push(a,a+1,a+m+1,a+1,a+m+2,a+m+1)}
 if(!geo.attributes.position||geo.attributes.position.count!=pos.length/3){geo.setAttribute('position',new THREE.BufferAttribute(new Float32Array(pos),3));geo.setIndex(ix)}else{geo.attributes.position.array.set(pos);geo.attributes.position.needsUpdate=true}geo.computeVertexNormals();return geo}
// lumpy sphere: amp roughness, flat = cut the bottom at this y (-1 none), sq squash
export function blobSet(m,t,amp=.2,flat=-2,sq=1){const g=m.geometry,b=m.userData.b,p=g.attributes.position;for(let i=0;i<p.count;i++){const x=b[i*3],y=b[i*3+1],z=b[i*3+2];const r=1+amp*(Math.sin(3.1*x+t*1.3)*Math.sin(2.7*y-t*.9)+.6*Math.sin(4.3*z+2.1*y+t*1.7)+.4*Math.sin(5.9*x-3.3*z));let Y=y*r*sq;if(Y<flat)Y=flat+(Y-flat)*.04;p.setXYZ(i,x*r/Math.sqrt(sq),Y,z*r/Math.sqrt(sq))}p.needsUpdate=true;g.computeVertexNormals()}
export const blobGeo=(seg=56)=>{const g=new THREE.SphereGeometry(1,seg,Math.round(seg*.7));return g};
export function crossTex(g,w){g.fillStyle='#d9f3ff';g.fillRect(0,0,w,w);g.save();g.translate(w/2,w/2);const R=w/2;g.beginPath();g.arc(0,0,R*.98,0,7);g.fillStyle='#bfe9ff';g.fill();const C=['#ff3b30','#2f7bff','#ffc21e'];for(let k=0;k<3;k++){g.save();g.rotate(k*2.094+.3);g.beginPath();g.moveTo(0,0);g.bezierCurveTo(R*.25,R*.12,R*.6,R*.18,R*.86,0);g.bezierCurveTo(R*.6,-R*.16,R*.25,-R*.1,0,0);g.fillStyle=C[k];g.fill();g.restore()}g.beginPath();g.arc(0,0,R*.98,0,7);g.lineWidth=R*.05;g.strokeStyle='#ffffff';g.stroke();g.restore()}
function buildMac(scene){place(scene,'factory');
 const gm=glassMat('mb',0xdff6ff,.13);gm.side=THREE.FrontSide;const rib=RIBC.map((c,i)=>phy(c,.25,'rb'+i,{clearcoat:1,emissive:c,emissiveIntensity:.45}));G.ribM=rib;
 const sph=new THREE.SphereGeometry(1,64,44);
 // big marble: clear glass + 3 cat's-eye ribbons
 {const g=G.mb=grp(scene);G.mbG=mm(sph,gm,g);G.mbG.renderOrder=5;G.mbR=rib.map((m,i)=>{const q=mm(ribGeo(new THREE.BufferGeometry(),{a0:i*2.094,tw:1.6,w:.72,round:1}),m,g);q.castShadow=false;return q});const hl=mm(new THREE.SphereGeometry(.16,16,12),glow(2.2,2.2,2.2),g);hl.position.set(-.45,.5,.78);G.mbHL=hl}
 // painted marble (opaque stripes) and worn shell
 const st=paint(512,256,(g,w,h)=>{const C=['#ff4f8b','#ffd23f','#3ec1ff','#7be36b','#b46bff'];for(let i=0;i<10;i++){g.fillStyle=C[i%5];g.fillRect(i*w/10,0,w/10+1,h)}g.fillStyle='#ffffff';for(let i=0;i<14;i++){g.beginPath();g.arc((i*97)%w,(i*53)%h,14,0,7);g.fill()}});
 const wo=paint(512,256,(g,w,h)=>{g.drawImage(st.userData.c,0,0);g.globalCompositeOperation='destination-out';for(let i=0;i<60;i++){const x=(i*137.5)%w,y=(i*71.3)%h;g.beginPath();g.ellipse(x,y,18+(i*13)%30,10+(i*7)%20,i,0,7);g.fill()}});
 const pmM=phy(0xffffff,.3,'pm',{clearcoat:1});pmM.map=st;G.pm=mm(sph,pmM,scene);G.pm2=mm(sph,pmM,scene);
 const pwM=phy(0xffffff,.3,'pw',{clearcoat:1,alphaTest:.5,transparent:false});pwM.map=wo;G.pw=mm(sph,pwM,scene);
 // halves for the drilled marble (left x<0 / right x>0) with flat caps
 {const hm=phy(0x8fdcff,.08,'hh',{clearcoat:1}),cm=phy(0xe8f8ff,.2,'hc');for(const[k,a,s]of[['hA',-Math.PI/2,-1],['hB',Math.PI/2,1]]){const g=G[k]=grp(scene);mm(new THREE.SphereGeometry(1,48,32,a,Math.PI),hm,g);const d=mm(new THREE.CircleGeometry(1,48),cm,g);d.rotation.y=-s*Math.PI/2;const r=mm(ribGeo(new THREE.BufferGeometry(),{a0:s>0?0:Math.PI,tw:1.2,w:.6,round:1}),rib[s>0?1:0],g);r.scale.set(.98,.98,.98)}}
 // drill: bit tip at origin pointing -x
 {const g=G.dr=grp(scene);const y=phy(0xffc21e,.35,'dy'),k=phy(0x2a2d33,.4,'dk');const b=mm(new THREE.CapsuleGeometry(.55,1.9,8,24),y,g);b.rotation.z=Math.PI/2;b.position.x=2.7;const h=mm(new THREE.CapsuleGeometry(.28,1.0,6,16),k,g);h.position.set(3.0,-.9,0);const c=mm(new THREE.CylinderGeometry(.34,.4,.6,24),k,g);c.rotation.z=Math.PI/2;c.position.x=1.5;
  const bit=new THREE.CylinderGeometry(.2,.03,1.3,20,8);const p=bit.attributes.position;for(let i=0;i<p.count;i++){const yy=p.getY(i),a=yy*9;const r=1+.25*Math.sin(Math.atan2(p.getZ(i),p.getX(i))*2+a);p.setX(i,p.getX(i)*r);p.setZ(i,p.getZ(i)*r)}bit.computeVertexNormals();bit.rotateZ(-Math.PI/2);bit.translate(.65,0,0);G.bit=mm(bit,metal(0xe6e2da,.3,'st',cap(.8,.8,.8)),g)}
 // furnace: bricks, open front, glowing inside, crucible
 {const g=G.fu=grp(scene);const br=std('Bricks076A');const w=(a,b,c,x,y,z)=>{const q=mm(boxUV(new THREE.BoxGeometry(a,b,c),.4),br,g);q.position.set(x,y,z)};w(6.4,.6,4,0,.3,0);w(6.4,5.6,.6,0,2.8,-2);w(.6,5.6,4,-3.1,2.8,0);w(.6,5.6,4,3.1,2.8,0);w(6.4,.7,4,0,5.95,0);
  const ins=mm(new THREE.PlaneGeometry(5.6,5),glow(2.4,.8,.2),g);ins.position.set(0,3,-1.68);G.fuIn=ins}
 G.cru=mm(lathe([[0,0],[1.7,0],[2.0,.3],[2.15,1.6],[2.0,1.62],[1.82,.35],[0,.32]],48),phy(0x3a3f48,.5,'cr'),scene);
 // hot blob and cool lump
 G.blob=mm(blobGeo(),glow(3,1.15,.28),scene);G.blob.userData.b=Float32Array.from(G.blob.geometry.attributes.position.array);
 G.bl2=mm(blobGeo(),phy(0x63cfff,.12,'b2',{clearcoat:1}),scene);G.bl2.userData.b=Float32Array.from(G.bl2.geometry.attributes.position.array);
 // coloured streams (unit cylinder for rod())
 const uc=new THREE.CylinderGeometry(1,1,1,20,1);G.sR=mm(uc,glow(2.2,.25,.2),scene);G.sB=mm(uc,glow(.3,.8,2.6),scene);G.sY=mm(uc,glow(2.6,2,.3),scene);
 // flow pipe cutaway (back half) + swirling ribbons
 G.flow=mm(new THREE.CylinderGeometry(1,1,1,48,1,true,Math.PI/2,Math.PI),glassMat('fl',0xffd9a0,.35),scene);G.flow.renderOrder=4;
 G.sw=rib.map(m=>mm(ribGeo(new THREE.BufferGeometry(),{h:1}),m,scene));
 // glowing glass rod and scissors (pivot at origin, blades toward -x, open around y)
 G.gr=mm(new THREE.CylinderGeometry(1,1,1,40),glow(3,1.2,.3),scene);
 {const g=G.sc=grp(scene);const bm=metal(0xe6e2da,.3,'st',cap(.8,.8,.8)),hm=phy(0xff3b5c,.3,'sh');for(const k of['scA','scB']){const q=G[k]=grp(g);q.position.y=k=='scA'?.08:-.08;const sh=new THREE.Shape();sh.moveTo(0,-.22);sh.lineTo(-3.0,-.04);sh.quadraticCurveTo(-3.2,.05,-3.0,.12);sh.lineTo(0,.26);sh.closePath();const e=new THREE.ExtrudeGeometry(sh,{depth:.12,bevelEnabled:true,bevelSize:.03,bevelThickness:.03});e.rotateX(Math.PI/2);mm(e,bm,q);const r=mm(new THREE.TorusGeometry(.55,.16,12,30),hm,q);r.rotation.x=Math.PI/2;r.position.x=1.0}const pv=mm(new THREE.CylinderGeometry(.14,.14,.5,16),hm,g)}
 // instanced lumps / marbles (white material, per-instance colour)
 {const lg=blobGeo(20);const p=lg.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i);const r=1+.16*Math.sin(3*x+1)*Math.sin(3.4*y)+.1*Math.sin(5*z);p.setXYZ(i,x*r*1.15,y*r*.85,z*r)}lg.computeVertexNormals();
  G.lp=new THREE.InstancedMesh(lg,phy(0xffffff,.2,'lp',{clearcoat:1}),80);G.mi=new THREE.InstancedMesh(new THREE.SphereGeometry(1,28,20),phy(0xffffff,.08,'mi',{clearcoat:1}),160);
  for(const m of[G.lp,G.mi]){m.castShadow=m.receiveShadow=true;m.frustumCulled=false;for(let i=0;i<m.count;i++)m.setColorAt(i,new THREE.Color(1,1,1));scene.add(m)}}
 // mold halves (metal blocks with a dark cavity) and the seam ring
 {const mt=metal(0xb8c2cc,.35,'mo',cap(.7,.75,.8)),dk=phy(0x30343c,.6,'md');for(const[k,s]of[['moA',-1],['moB',1]]){const g=G[k]=grp(scene);const b=mm(new THREE.BoxGeometry(2.2,5.6,5.2),mt,g);b.position.x=s*1.1;const c=mm(new THREE.SphereGeometry(2.45,40,28,s>0?Math.PI:0,Math.PI),dk,g);c.rotation.y=Math.PI/2*(s>0?-1:1);c.scale.x=.4;const h=mm(new THREE.CylinderGeometry(.35,.35,2.4,16),dk,g);h.rotation.z=Math.PI/2;h.position.set(s*2.6,0,0)}}
 G.seam=mm(new THREE.TorusGeometry(1.0,.045,10,80),phy(0x1f3550,.4,'se'),scene);
 // table
 {const b=mm(boxUV(new THREE.BoxGeometry(7.4,.4,4.6),.25),std('Planks012',{color:0xffe9cf}),scene);b.material.color.setRGB(1.9,1.5,1.15);G.tb=b}
 // grooved rollers along x (radius 1, length 7)
 {const rg=new THREE.CylinderGeometry(1,1,7,72,200);const p=rg.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i);const a=Math.atan2(z,x),r=Math.hypot(x,z);if(r<.01)continue;const gq=Math.pow(Math.max(0,Math.cos(a-y/1.1*6.283)),6);const s=1-.2*gq;p.setX(i,x*s);p.setZ(i,z*s)}rg.computeVertexNormals();rg.rotateZ(Math.PI/2);const rm=metal(0xd7dde4,.25,'rl',cap(.8,.82,.85));G.rA=mm(rg,rm,scene);G.rB=mm(rg,rm,scene)}
 // cut-section marble: back half + painted face
 {const g=G.cs=grp(scene);const b=mm(new THREE.SphereGeometry(1,64,44,Math.PI,Math.PI),phy(0xa8e2ff,.1,'cb',{clearcoat:1}),g);const t=paint(768,768,(q,w)=>crossTex(q,w));const fm=phy(0xffffff,.2,'cf',{clearcoat:1});fm.map=t;mm(new THREE.CircleGeometry(1,64),fm,g)}
 // sofa
 {const g=G.sofa=grp(scene);const f=phy(0x2fae8f,.6,'so'),l=phy(0x5a3a22,.5,'sl');const bx3=(a,b,c,x,y,z,m)=>{const q=mm(new THREE.BoxGeometry(a,b,c),m,g);q.position.set(x,y,z);return q};bx3(6.4,.9,2.6,0,1.15,0,f);bx3(6.4,2.2,.7,0,2.1,-1.0,f);bx3(.7,1.6,2.6,-3.0,1.6,0,f);bx3(.7,1.6,2.6,3.0,1.6,0,f);for(const x of[-2.9,2.9])for(const z of[-1.1,1.1])bx3(.22,.7,.22,x,.35,z,l);for(const x of[-1.5,1.5])bx3(2.9,.45,2.2,x,1.8,.2,phy(0x41c4a3,.6,'sc'))}
}
=====MAIN=====
const TC=new THREE.Color();
const ic=(m,n,f,cf)=>{inst(m,n,f);for(let i=0;i<m.count;i++){const q=i<n?cf(i):[1,1,1];TC.setRGB(q[0],q[1],q[2]);m.setColorAt(i,TC)}m.instanceColor.needsUpdate=true};
const mar=(x,y,z,s,ry=0,rx=.2,rz=.12)=>{const g=show(G.mb,x,y,z,s);g.rotation.set(rx,ry,rz);return g};
const HOTC=[3,1.15,.3],COOL=[.55,.9,1.15];const mixc=(a,b,k)=>[lerp(a[0],b[0],k),lerp(a[1],b[1],k),lerp(a[2],b[2],k)];
const blob=(m,x,y,z,s,t,amp,flat=-2,sq=1)=>{show(m,x,y,z,s);BB.blobSet(m,t,amp,flat,sq);return m};
const swRib=(t,x,y,z,s,tw,w,ph)=>{G.sw.forEach((m,i)=>{BB.ribGeo(m.geometry,{h:1,a0:i*2.094,tw,w,s0:.04,bend:.08,ph,n:48});show(m,x,y,z,s).scale.set(s,s*3.4,s)})};
const pipe=(x,y,z,r,h)=>{show(G.flow,x,y,z,1).scale.set(r,h,r)};
const SH={
 hook(t,S,E,c){const k=c[3]-.05,y=CY0;
  if(t<k){const r=lerp(1.7,2.4,ss(S,k,t));const a=lerp(.38,.03,ss(c[1]-.15,k,t));blob(G.blob,0,y+.3*Math.sin(t*3),0,r*(1+.04*Math.sin(t*11)),t*2.2,a).rotation.y=t*1.4;steam(t,0,y+1.2,0,40,1.4,3.5,.12,10);if(t>c[1])ringL(t*2,0,y,1.2,r+.3,GOLD,50,.7*ss(c[1],c[1]+.2,t))}
  else{mar(0,y,0,2.4*swing(t,k,.16),t*1.7,.25);ringL(t,0,y,1,2.8,GOLD,64,.9*Math.exp(-(t-k)*1.5))}
  spark(t,k,0,y,1.6,130,900,{sp:7,c:GOLD});spark(t,c[1]+.05,0,y+1.8,1,40,901,{c:HOT});
  camera((t-S)/(E-S),[[0,[-3.2,5.6,14.6],[0,4.3,0],46],[.55,[0,5.0,13.4],[0,4.3,0],45],[1,[2.8,5.8,14.2],[0,4.4,0],46]]);shake(t,k,.14);const j=t>k;two(t,j?'cheer':'point',j?'dance':'direct',{a:{face:j?'joy':'smile'},b:{face:'joy'}})},
 paint(t,S,E,c){const y=CY0,h1=c[2]+.3,h2=c[3]+.1,R2=1.35;const pd=t>c[1]-.05;
  let x0=-.6;if(t>h1)x0-=.45*Math.exp(-(t-h1)*4)*Math.sin((t-h1)*9+1.5)+.0;
  let x2;if(t<h1)x2=lerp(7.5,x0+MR2(),ss(c[2]-.25,h1,t));else if(t<h2)x2=x0+MR2()+1.8*Math.sin(Math.PI*(t-h1)/(h2-h1));else x2=x0+MR2()+1.4*eOut(clamp((t-h2)/.5));
  function MR2(){return BB.MR+R2-.05}
  if(!pd){mar(x0,y,0,BB.MR,t*.8);ringL(t,x0,y,.1,2.6,CY,60,ss(c[1]-.4,c[1]-.1,t))}
  else if(t<h1){const g=show(G.pm,x0,y,0,BB.MR*swing(t,c[1]-.05,.08));g.rotation.set(.3,t*1.1,.1)}
  else{mar(x0,y,0,BB.MR*.985,t*1.1,.3,.1);const g=show(G.pw,x0,y,0,BB.MR);g.rotation.set(.3,t*1.1,.1)}
  if(t>c[2]-.3){const g=show(G.pm2,x2,y+.3*Math.sin(t*4),.3,R2);g.rotation.set(t*3,t*2,0)}
  for(const[h,sd]of[[h1,910],[h2,911]]){burst(t,h,x0+BB.MR-.1,y,.8,40,sd,{sp:3,up:3,sz:.16,c:[1.6,.5,1.1],life:1,g:.6});burst(t,h,x0+BB.MR-.1,y,.8,30,sd+5,{sp:3,up:2,sz:.13,c:[1.6,1.4,.3],life:1,g:.6});spark(t,h,x0+BB.MR,y,1.2,40,sd+9)}
  if(t>h1)for(let i=0;i<50;i++){const u=((t-h1)*.6+rv(i+920))%1;gl(x0+(rv(i+921)-.3)*3,y-u*4,.9+rv(i+922),.09,.7*(1-u),i%2?[1.6,.5,1.1]:[.5,1.2,1.6])}
  camera((t-S)/(E-S),[[0,[2.6,6.0,14],[0,4.3,0],46],[.5,[.6,4.8,12.8],[0,4.2,0],45],[1,[-2.4,5.4,13.6],[0,4.3,0],46]]);shake(t,h1,.2);shake(t,h2,.15);const j=t>h1;two(t,j?'panic':'point',j?'shock':'akimbo',{a:{face:j?'shock':'smile'},b:{face:j?'sad':'joy'}})},
 hole(t,S,E,c){const y=CY0,sp=c[3]+.2;const din=ss(c[1]-.25,c[1]+.5,t)-ss(c[2]-.1,c[2]+.2,t);const tip=lerp(5.2,BB.MR-.55,din);
  if(t<sp){mar(0,y,0,BB.MR,.4+.05*Math.sin(t*3),.2,.08);if(din>.05){const g=show(G.dr,tip,y+.4,.4,1);g.rotation.z=.15;G.bit.rotation.x=t*40;for(let i=0;i<20;i++){const u=(t*3+rv(i+930))%1;gl(tip+u*1.2,y+.4+(rv(i+931)-.5)*u*1.5,.6+u,.07,.8*(1-u),[1.5,1.6,1.8])}}
   if(t>c[2]&&t<c[3]+.1)for(let i=0;i<60;i++){const u=(t*1.6+i/60)%1;gl(BB.MR-.4+.15*Math.sin(i),y+.4+3*(1-u),.6,.1,.9,[2.2,.3,.25])}
   const cr=ss(c[3]-.25,sp,t);if(cr>0)for(let b=0;b<4;b++)for(let i=0;i<22;i++){const q=i/21*cr;const px=BB.MR-.5-q*3.2,py=y+.4+(b-1.5)*q*1.1+.18*Math.sin(i*2.3+b)*q;gl(px,py,BB.MR*.75+.3,.06,.95,[2.5,2.8,3])}}
  else{const u=eOut(clamp((t-sp)/.5));for(const[k,s]of[['hA',-1],['hB',1]]){const g=show(G[k],s*u*1.3,y-u*.6+land(t,sp+.45,0,.3),0,BB.MR);g.rotation.set(0,s*u*.6,-s*u*.5)}spark(t,sp,0,y,1.6,100,935,{sp:7,c:[2.5,2.8,3]});burst(t,sp,0,y,1.4,40,936,{sp:4,up:4,sz:.14,c:[1.5,1.9,2.2],life:1})}
  camera((t-S)/(E-S),[[0,[-2.6,5.4,13.8],[0,4.3,0],46],[.6,[1.6,5.0,12.8],[.4,4.2,0],45],[1,[0,6.0,14.4],[0,4.1,0],46]]);shake(t,sp,.25);const j=t>sp;two(t,j?'panic':'crank',j?'faint':'point',{a:{face:j?'shock':'smile'},b:{face:j?'sad':'smile'}})},
 melt(t,S,E,c){U.uDusk.value=.25;show(G.fu,0,FY,-1.2,1);show(G.cru,0,FY+.6,0,1.25);const k=ss(c[2]-.15,c[3]+.4,t);
  ic(G.mi,14,(o,i)=>{const t0=c[1]-.1+i*.07,u=t-t0;if(u<0)return false;const yy=Math.max(FY+1.6+k*.8,FY+8-.5*20*u*u);o.position.set((rv(i+940)-.5)*2.6,yy,(rv(i+941)-.5)*1.6);o.scale.setScalar(.5*(1-k));o.rotation.set(u*3,i,0);if(k>.98)return false},i=>mixc([.7,.95,1.2],HOTC,k));
  if(k>.01){const g=blob(G.blob,0,FY+2.0+k*.5,0,lerp(.6,2.2,k),t*3,lerp(.1,.22,k),-.3,.62);g.rotation.y=t*.7;bub(t,0,FY+2.4,FY+3.6,0,30,1.5,940)}
  for(let i=0;i<14;i++)spark(t,c[1]-.1+i*.07+.35,(rv(i+940)-.5)*2.6,FY+1.8,0,8,945+i,{life:.3});steam(t,0,FY+3,0,50,1.8,3,.1*k+.03,30);
  for(let i=0;i<40;i++){const u=(t*.8+rv(i+950))%1;gl((rv(i+951)-.5)*5,FY+.9+u*4.5,-1.3+rv(i+952),.08,.8*Math.sin(u*3.1),HOT)}
  camera((t-S)/(E-S),[[0,[3.0,6.6,14],[0,3.4,0],46],[.5,[.6,5.6,13],[0,3.3,0],45],[1,[-2.6,5.2,12.6],[0,3.2,0],45]]);const j=t>c[3];two(t,j?'cheer':'point',j?'dance':'crank',{a:{face:'joy'},b:{face:j?'joy':'smile'}})},
 inject(t,S,E,c){const yb=FY+1.9;show(G.cru,0,FY,0,1.6);const f=ss(c[3]-.1,E,t);blob(G.blob,0,FY+1.5+f*.5,0,2.6,t*2.5,.06,-.2,.35).rotation.y=t;
  const top=11,jm=6.6;jet([V(0,top,0),V(.1*Math.sin(t*3),(top+yb)/2,.0),V(0,yb,0)],.5+.04*Math.sin(t*7));
  const g1=ss(c[1]-.15,c[1]+.45,t);if(g1>0){const P=[[G.sR,-3,9.5,-.35],[G.sB,3,9.8,.35],[G.sY,0,11,.0]];P.forEach(([m,x,y,dx],i)=>{const a=V(x,y,.5),e=V(dx,jm+.3*i,.55);rod(m,a,a.clone().lerp(e,g1),.13)})}
  const g2=ss(c[2]-.1,c[2]+.5,t);if(g2>0)for(let k=0;k<3;k++)for(let i=0;i<45;i++){const u=((t*1.3+i/45)%1);if(u>g2)continue;const yy=lerp(jm,yb,u),a=k*2.09+yy*1.3+t*2;gl(Math.cos(a)*.3,yy,.55+Math.sin(a)*.3,.1,.95,[[2.6,.3,.25],[.4,.9,3],[2.8,2.2,.3]][k])}
  spark(t,c[1]+.45,0,jm,.8,40,960,{c:GOLD});spark(t,c[3]+.05,0,yb+.2,1,80,961,{sp:6});ringH(t,0,yb+.1,0,1.4+f,HOT,50,.8*f);steam(t,0,yb,0,30,1.5,2.5,.1,40);
  camera((t-S)/(E-S),[[0,[-2.2,6.6,14.6],[0,4.8,0],46],[.5,[.8,6.0,13.6],[0,4.6,0],46],[1,[2.6,5.4,14],[0,4.2,0],46]]);shake(t,c[3]+.05,.08);const j=t>c[3];two(t,j?'cheer':'direct',j?'dance':'point')},
 swirl(t,S,E,c){const y=CY0,k=ss(c[1]-.2,c[3]+.3,t);pipe(0,y,-.1,2.5,9.5);const w=lerp(.5,1.9,ss(S,c[1]+.3,t));swRib(t,0,y,0,1,lerp(.4,7.5,k),w,-t*2.4);
  bub(t,0,y-4,y+4,.6,40,2,970);for(let i=0;i<40;i++){const u=(t*.9+rv(i+971))%1;gl((rv(i+972)-.5)*4.6,y+4-u*8,.8,.07,.6,[2.4,1.6,.6])}
  if(t>c[3])ringL(t*1.5,0,y,1.4,2.6,GOLD,64,.9*ss(c[3],c[3]+.2,t));spark(t,c[3],0,y,1.5,110,975,{sp:7,c:GOLD});
  camera((t-S)/(E-S),[[0,[0,4.6,11.6],[0,4.3,0],45],[.5,[2.4,5.6,12.6],[0,4.4,0],45],[1,[-1.2,5.0,12.0],[0,4.3,0],44]]);const j=t>c[3];two(t,j?'cheer':'point',j?'dance':'akimbo',{a:{face:j?'joy':'smile'},b:{face:'joy'}})},
 cut(t,S,E,c){const ysc=CY0-.3,s0=c[1]+.05,T=.34;const n=Math.floor((t-s0)/T),ph=t<s0?0:((t-s0)/T)%1;const hang=t<s0?.5+.4*ss(S,s0,t):.15+ph*.9;
  const bot=ysc-hang;show(G.gr,0,(bot+12)/2,0,1).scale.set(.75,12-bot,.75);for(let i=0;i<20;i++){const u=(t*.7+rv(i+980))%1;gl((rv(i+981)-.5)*1.4,bot+u*7,.8,.09,.6,HOT)}
  const cl=t<s0?0:ph<.18?ph/.18:1-ss(.18,.7,ph);const ang=lerp(.55,.02,cl);const g=show(G.sc,1.25,ysc,.1,1);g.rotation.set(.35,0,0);G.scA.rotation.y=ang;G.scB.rotation.y=-ang;
  ic(G.lp,12,(o,i)=>{if(i>n||t<s0)return false;const u=t-(s0+i*T+.06);if(u<0)return false;const fl=FY+.55+(i%3)*.4;const yy=Math.max(fl,ysc-.6-.5*22*u*u);o.position.set(.2*(rv(i+983)-.5)+(yy<=fl?(rv(i+984)-.5)*2.2:0),yy,(rv(i+985)-.5)*1.4+.4);o.scale.setScalar(.7);o.rotation.set(rv(i)*3,rv(i+1)*3,u*2*(yy>fl))},i=>HOTC);
  for(let i=0;i<8;i++){spark(t,s0+i*T+.06,0,ysc,.9,24,986+i,{life:.35});spark(t,s0+i*T+.06+Math.sqrt(2*(ysc-FY-1)/22),0,FY+.7,.5,16,995+i,{life:.3})}
  camera((t-S)/(E-S),[[0,[3.0,7.4,13.2],[0,3.6,0],46],[.5,[1.0,6.6,12.4],[0,3.5,0],45],[1,[-2.6,7.0,13.4],[0,3.5,0],46]]);const j=t>s0;two(t,j?'cheer':'direct',j?'crank':'point')},
 lump(t,S,E,c){show(G.tb,0,FY+1.4,0,1);const l=c[1]-.05,s=2.0,cy=FY+1.6+.62*s;G.bl2.material.color.setRGB(.42,.78,1);const rz=t>c[2]-.1?.28*Math.sin((t-c[2]+.1)*5.5)*Math.exp(-(t-c[2]+.1)*1.2):0;
  const g=blob(G.bl2,0,cy+drop(t,l,8,.4),.2,s,1.3,.24,-.62,.9);g.rotation.set(.2,.5,rz);spark(t,l,0,FY+1.7,1.2,90,1000,{sp:7});burst(t,l,0,FY+1.7,1,30,1001,{sp:4,up:2,sz:.16,c:[.9,.85,.8],life:.8});
  if(t>c[3])cross(0,cy,2.6,1.6,ss(c[3],c[3]+.15,t));if(t>c[2]-.1&&t<c[3])for(let i=0;i<30;i++){const a=rv(i+1002)*6.283;gl(Math.cos(a)*2.6,cy+Math.sin(a)*2.2,1.5,.08,.6,CY)}
  camera((t-S)/(E-S),[[0,[-2.8,6.4,14],[0,3.8,0],46],[.6,[.4,5.4,13],[0,3.6,0],45],[1,[3.0,5.8,13.8],[0,3.7,0],46]]);shake(t,l,.3);const j=t>c[2]-.1;put(1,V(-2.6,FY,1.2),1.2,j?'pull':'point',t,{s:1.4,face:t>c[3]?'sad':'smile'});at(2,3.9,2.4,-.5,t>c[3]?'shrug':'akimbo',t,{face:t>c[3]?'sad':'shock'})},
 mold(t,S,E,c){const y=CY0,cl=ss(S+.05,S+.5,t)-ss(c[1]-.1,c[1]+.35,t);const d=lerp(3.2,0,cl);
  for(const[k,s]of[['moA',-1],['moB',1]])show(G[k],s*d,y,0,1);
  if(t<c[1]-.1){G.bl2.material.color.setRGB(.42,.78,1);blob(G.bl2,0,y,0,BB.MR*.95,t,lerp(.22,.05,cl),-2,1).rotation.y=t}
  else{mar(0,y,0,BB.MR*swing(t,c[1]+.2,.06),.3*Math.sin(t*1.5)+.6,.1,0);const g=show(G.seam,0,y,0,BB.MR*1.01);g.rotation.set(0,Math.PI/2+.3*Math.sin(t*1.5)+.6,0);
   if(t>c[2]-.05){const a=ss(c[2]-.05,c[2]+.15,t),ry=.3*Math.sin(t*1.5)+.6;for(let i=0;i<70;i++){const q=i/70*6.283+t*3;const zz=Math.cos(q)*BB.MR*1.03;gl(-Math.sin(ry)*zz*0+Math.sin(ry)*zz,y+Math.sin(q)*BB.MR*1.03,Math.cos(ry)*zz,.1,.95*a,HOT)}}}
  spark(t,S+.5,0,y+2.6,1,60,1010,{c:[2.5,2.6,2.8]});spark(t,S+.5,0,y-2.6,1,40,1011);spark(t,c[1]+.35,0,y,2.6,60,1012,{c:GOLD});if(t>c[3])cross(0,y,3,1.4,ss(c[3],c[3]+.15,t)*.8);
  camera((t-S)/(E-S),[[0,[-4.6,6.4,13.4],[0,4.3,0],46],[.5,[-2.2,5.6,12.8],[0,4.3,0],45],[1,[-3.8,6.2,13],[0,4.2,0],46]]);shake(t,S+.5,.2);const j=t>c[2];two(t,j?'shrug':'crank',j?'point':'crank',{a:{face:j?'sad':'smile'},b:{face:j?'shock':'smile'}})},
 table(t,S,E,c){const rz=.09*Math.sin((t-S)*6)*ss(c[1],c[1]+.3,t);const g=show(G.tb,0,FY+1.4,0,1);g.rotation.z=rz;const s=2.2,fl=-.55;const h=(.55)*s;
  G.bl2.material.color.setRGB(.5,.85,1.1);const sq=t>c[3]?1-.12*Math.exp(-(t-c[3])*5)*Math.abs(Math.cos((t-c[3])*18)):1;
  const b=blob(G.bl2,Math.sin(rz)*-(.2+h),FY+1.6+h*Math.cos(rz)+drop(t,S+.3,3,.3),.1,s,0,.02,fl,sq);b.rotation.set(0,.4,rz);
  if(t>c[2]-.05)for(let i=0;i<30;i++){const x=(i/29-.5)*2*s*.8;gl(x,FY+1.65,1.5,.1,.95*ss(c[2]-.05,c[2]+.15,t),GOLD)}spark(t,c[3],0,FY+1.7,1.6,70,1020,{sp:6});spark(t,S+.3,0,FY+1.7,1.6,40,1021);
  camera((t-S)/(E-S),[[0,[2.6,6.0,13.6],[0,3.6,0],46],[.55,[-.6,3.0,12.4],[0,2.6,0],45],[1,[-2.6,4.2,13],[0,3.0,0],45]]);shake(t,c[3],.12);
  put(1,V(-3.0,FY,.8),1.3,t>c[1]?'tug':'point',t,{s:1.4,face:t>c[3]?'sad':'smile'});at(2,3.9,2.4,-.5,t>c[3]?'shrug':'akimbo',t,{face:t>c[3]?'sad':'smile'})},
 roll(t,S,E,c){const y0=FY+1.6,R=1.25;for(const[m,z]of[[G.rA,-1.15],[G.rB,1.15]]){const g=show(m,0,y0,z*R,R);g.rotation.x=-t*3.2}
  if(t>c[1]-.05&&t<c[2]+.2)for(let i=0;i<60;i++){const x=-4+i/59*8,a=x/1.1*6.283-t*3.2;gl(x,y0+Math.sin(a)*R*1.02,Math.cos(a)*R+1.2*R-.0,.07,.9*ss(c[1]-.05,c[1]+.2,t),GOLD)}
  const sp=lerp(.9,1.6,ss(c[3]-.1,c[3]+.4,t));const pos=(t-S)*sp;ic(G.lp,9,(o,i)=>{const x=-4.5+((pos+i*1.0)%9);const k=clamp((x+4)/8);o.position.set(x,y0+R*.9+.5,0);const s=.62;o.scale.set(s*(1+.3*(1-k)),s*(1-.22*(1-k)),s*(1+.1*(1-k)));o.rotation.set(-x*4,0,0)},i=>{const x=-4.5+((pos+i*1.0)%9);return mixc(HOTC,COOL,clamp((x+4)/8))});
  for(let i=0;i<9;i++){const x=-4.5+((pos+i)%9);if(x<0)gl(x,y0+R+1.3,.3,.14,.4,HOT)}steam(t,-1.5,y0+1.2,0,30,1.5,2.5,.08,60);spark(t,c[3]-.05,0,y0+1.5,.6,50,1030,{c:GOLD});
  camera((t-S)/(E-S),[[0,[-3.4,8.6,12.4],[0,2.6,0],46],[.5,[0,9.2,11.4],[0,2.4,0],45],[1,[3.2,8.2,12.6],[.4,2.6,0],46]]);const j=t>c[3];two(t,j?'cheer':'crank',j?'dance':'crank',{a:{face:'joy'},b:{face:'smile'}})},
 round(t,S,E,c){const y=CY0+.2,k=ss(c[1]-.3,c[3]+.1,t),R=2.4;for(const[m,z]of[[G.rA,-1],[G.rB,1]]){const g=show(m,0,y-BB.MR-R*.45,z*(R*1.05)-1.0,R);g.rotation.x=-t*2.2}
  if(t<c[3]+.1){G.bl2.material.color.setRGB(...mixc([2.4,1.0,.35],COOL,k));const g=blob(G.bl2,0,y,0,BB.MR*.95,t*.5,lerp(.3,.0,k),-2,lerp(.82,1,k));g.rotation.set(-t*3,0,.15*Math.sin(t*2))}
  else{mar(0,y,0,BB.MR*swing(t,c[3]+.1,.1),0,-t*3,.1);ringL(t,0,y,1.6,2.7,GOLD,64,.9)}
  spark(t,c[3]+.1,0,y,1.8,120,1040,{sp:7,c:GOLD});if(t>c[2])for(let i=0;i<24;i++){const a=rv(i+1041)*6.283+t;gl(Math.cos(a)*2.7,y+Math.sin(a)*2.7,1.2,.08,.7,CY)}
  camera((t-S)/(E-S),[[0,[1.6,5.6,12.4],[0,4.3,0],45],[.5,[-.6,5.0,11.8],[0,4.4,0],44],[1,[-2.0,5.6,12.6],[0,4.4,0],45]]);shake(t,c[3]+.1,.1);const j=t>c[3];two(t,j?'cheer':'point',j?'dance':'akimbo',{a:{face:j?'joy':'smile'},b:{face:'joy'}})},
 reveal(t,S,E,c){const y=CY0,x=t>c[2]-.05,k=x?eOut(clamp((t-c[2]+.05)/.5)):0;
  if(!x){const g=show(G.cs,0,y,.4,BB.MR*(1+.02*Math.sin(t*2)));g.rotation.set(0,.25*Math.sin((t-S)*1.2),.1*(t-S));if(t>c[1])cross(0,y,2.8,1.7,ss(c[1],c[1]+.2,t))}
  else{pipe(0,y,-.1,lerp(.5,2.6,k),9.5*k+.1);swRib(t,0,y,0,lerp(.3,1,k),lerp(2,6.5,k),1.8,-t*3);ringL(t,0,y,1.5,lerp(.5,3.2,k),GOLD,70,.9*(1-.4*k));bub(t,0,y-4,y+4,.8,30,2,1050)}
  spark(t,c[2]-.03,0,y,1.6,160,1051,{sp:9,c:GOLD});
  camera((t-S)/(E-S),[[0,[-1.2,5.0,13.2],[0,4.3,0],46],[.62,[.4,4.8,12.4],[0,4.3,0],45],[1,[3.8,6.6,13.4],[0,4.2,0],46]]);shake(t,c[2]-.03,.18,.45);two(t,x?'cheer':t>c[1]?'shrug':'point',x?'dance':'akimbo',{a:{face:x?'joy':'smile'},b:{face:x?'joy':'shock'}})},
 slow(t,S,E,c){U.uDusk.value=.15;show(G.tb,0,FY+1.4,0,1);const k0=ss(c[1]-.2,E,t);
  ic(G.mi,24,(o,i)=>{const cx=(i%6-2.5)*1.1,cz=1.4-Math.floor(i/6)*1.0;o.position.set(cx,FY+1.6+.42,cz);o.scale.setScalar(.42);o.rotation.set(0,t+i,0)},i=>{const kk=clamp(k0*1.4-rv(i+1060)*.4);return mixc(HOTC,[1.6-(i%3)*.6,.6+(i%3)*.5,.3+(i%2)*1.3],kk)});
  steam(t,0,FY+2.2,0,60,2.6,3.5,.12*(1-k0*.6),70);const g=mar(0,CY0+1.2+.25*Math.sin(t*2),.4,1.6,t*.7);
  for(let i=0;i<30;i++){const q=i/29;gl(2.9,FY+2+q*4*(1-k0*.75),.6,.12,.9,mixc(HOT,CY,q))}
  if(t>c[2])ringL(t,0,CY0+1.2,.6,1.9,GOLD,60,ss(c[2],c[2]+.2,t));spark(t,c[2],0,CY0+1.2,1.4,90,1065,{c:GOLD,sp:6});
  camera((t-S)/(E-S),[[0,[-2.2,7.4,13.4],[0,3.6,0],46],[.5,[.4,6.6,13],[0,3.7,0],45],[1,[2.4,6.0,13.6],[0,3.9,0],46]]);const j=t>c[2];two(t,j?'cheer':'crank',j?'dance':'point',{a:{face:'joy'},b:{face:j?'joy':'smile'}})},
 end(t,S,E,c){mar(0,FY+4.9,.3,2.3*swing(t,S+.1,.12),t*1.2,.25);ringL(t,0,FY+4.9,.8,2.7,GOLD,60,.7);
  ic(G.mi,120,(o,i)=>{const u=t-S-rv(i+1070)*1.4;if(u<0)return false;o.position.set((rv(i+1071)-.5)*9,Math.max(FY+.3,13-2*u-6*u*u),(rv(i+1072)-.5)*5);o.scale.setScalar(.3);o.rotation.set(u*4,i,0)},i=>[[2.4,.4,.3],[.4,.9,2.6],[2.6,2,.3],[.5,2,.6]][i%4]);
  conf(t,S-.1);spark(t,S+.05,0,FY+5,2,100,1080,{sp:7,c:GOLD});[[0,-1.7,4.6,.1,'cheer'],[1,1.8,4.7,-.1,'dance'],[2,-3.3,3.4,.35,'dance'],[3,3.4,3.4,-.35,'cheer'],[4,-4.3,1.2,.4,'cheer'],[5,4.4,1.2,-.4,'dance']].forEach(([i,x,z,y,p])=>at(i,x,z,y,p,t,{face:'joy'}));
  camera((t-S)/(E-S),[[0,[-2.6,4.8,15],[0,5.0,0],48],[1,[2.6,7.2,17.6],[0,5.2,0],48]])},
 gag(t,S,E,c){show(G.sofa,0,FY+.62,-.8,1);const l=c[1]+.15,r=.45;let x,y,z;
  if(t<c[1]){x=-1.6;y=FY+2.7+.05*Math.sin(t*6);z=2.4}else if(t<l){const u=(t-c[1])/(l-c[1]);x=-1.6+u*.3;y=lerp(FY+2.7,FY+r,u*u);z=2.4}else{const u=t-l;const q=1-Math.exp(-u*2.2);x=-1.3+q*2.0;z=2.4-q*3.6;y=FY+r+.5*Math.exp(-u*4)*Math.abs(Math.sin(u*12))}
  mar(x,y,z,r,0,-(t-l)*8*(t>l),0);spark(t,l,x,FY+.2,z,30,1090,{life:.4});
  const lie=t>c[2]-.1;put(1,V(lie?-1.3:-2.2,FY,lie?1.9:2.8),lie?2.2:.9,lie?'crank':'carry',t,{s:1.5,face:lie?'sad':'smile'});at(2,3.9,2.4,-.5,lie?'shrug':'panic',t,{face:lie?'smile':'shock'});
  if(lie)ringL(t,x,y,z+.3,.62+.05*Math.sin(t*8),GOLD,40);if(lie)for(let i=0;i<10;i++)gl(-1.3+(rv(i+1091)-.5)*.6,FY+2.8+((t*.8+rv(i+1092))%1)*.6,2.6,.08,.7,[1.6,1.6,1.8]);
  camera((t-S)/(E-S),[[0,[-2.2,4.4,13.6],[0,3.2,0],46],[.5,[0,2.6,12.0],[0,2.6,0],43],[1,[1.0,1.9,10.6],[0,2.3,0],41]]);shake(t,l,.12)}
};
for(const k in SH){const f=SH[k];SH[k]=(t,S,E,c)=>{U.uDusk.value=0;return f(t,S,E,c)}}
=====MIX=====
c=C['hook'];k=c[3]-.05
hiss(S['hook']+.05,k,-16);squish(c[1]-.1,-9,.5);tone(c[1],300,700,.6,-15)
put(sfx,shimmer(),k,db(-5));pop(k,-4);boom(k,-8)
c=C['paint'];h1=c[2]+.3;h2=c[3]+.1
brushs(c[1]-.05,-9,.3);put(sfx,shimmer(),c[1],db(-13));wh(c[2]-.2,-9)
for t0 in(h1,h2):put(sfx,clank(900,.25,.4),t0,db(-5));glass(t0,-9);crunch(t0+.05,-11)
fizz(h1+.05,h2+.5,30,-16);sprg(c[3]+.4,-13,220)
c=C['hole'];sp=c[3]+.2
motor(c[1]-.2,c[2],-9,180,420);crunch(c[1]+.3,-12)
water(c[2],c[3]+.1,-15)
for i in range(5):tick(c[3]-.25+i*.07,2400-150*i,-11)
glass(sp,-3);boom(sp,-8);put(sfx,thud(70,.4,.7),sp+.45,db(-8));sad(sp+.3)
c=C['melt']
for i in range(14):tick(c[1]-.1+i*.07+.35,900+40*i,-13);glass(c[1]-.1+i*.07+.35,-20)
hiss(S['melt'],E['melt'],-15);press(c[2]-.15,c[3]+.4,-11);bubs(c[2],E['melt'],-13,8)
c=C['inject']
water(S['inject']+.05,E['inject'],-12);wh(c[1]-.1,-11);tone(c[1]-.1,500,900,.5,-15)
squish(c[2]-.1,-9,.7);tone(c[2],900,400,.7,-16);splash(c[3]+.05,-7,1);boom(c[3]+.05,-12)
c=C['swirl']
water(S['swirl'],E['swirl'],-15);bubs(S['swirl'],E['swirl'],-14,10)
for i in range(4):wh(c[1]-.2+i*.35,-12)
put(sfx,shimmer(),c[3],db(-6));bell(c[3]+.05,1320,-10)
c=C['cut'];s0=c[1]+.05;T=.34
for i in range(int((E['cut']-s0)/T)):t=s0+i*T+.06;put(sfx,clank(1400,.12,.3),t,db(-6));tick(t,1800,-9);put(sfx,thud(90,.25,.6),t+.28,db(-9))
hiss(S['cut'],E['cut'],-17)
c=C['lump'];l=c[1]-.05
wh(l-.35,-8);put(sfx,thud(55,.5,.8),l,db(-2));boom(l,-6);rattle(l+.05,l+.5,-16,.08)
put(sfx,wood(120),c[2]-.05,db(-8));put(sfx,wood(110),c[2]+.5,db(-11));sad(c[3]+.05)
c=C['mold']
wh(S['mold']+.2,-9);put(sfx,clank(320,.5,.7),S['mold']+.5,db(-3));boom(S['mold']+.5,-9)
put(sfx,clank(260,.3,.5),c[1]+.1,db(-9));wh(c[1]+.15,-11);tone(c[2]-.05,700,1000,.3,-13);sprg(c[3]+.1,-11,190)
c=C['table']
put(sfx,thud(80,.3,.6),S['table']+.3,db(-7));rattle(c[1],c[2]+.3,-12,.11)
for i in range(3):put(sfx,wood(160+20*i),c[1]+i*.33,db(-12))
squish(c[3],-6,.35);sad(c[3]+.3)
c=C['roll']
motor(S['roll']+.05,E['roll'],-12,90,140);roll(S['roll']+.1,E['roll'],-9)
ratch(c[1]-.05,c[2]+.2,10,-15);put(sfx,shimmer(),c[3]-.05,db(-12))
c=C['round']
roll(S['round'],E['round'],-11);motor(S['round'],E['round'],-16,80,100)
tone(c[2],400,1200,.9,-15);put(sfx,shimmer(),c[3]+.1,db(-5));pop(c[3]+.1,-6);bell(c[3]+.15,1560,-11)
c=C['reveal']
for i in range(3):brushs(S['reveal']+.2+i*.4,-15,.2)
tick(c[1]+.05,500,-10);sprg(c[1]+.2,-13,200)
t=c[2]-.03;wh(t-.05,-3);boom(t,-2);put(sfx,shimmer(),t,db(-4));water(t,E['reveal'],-12)
for i in range(8):pop(t+i*.05,-11);tick(t+i*.05,500+80*i,-11)
c=C['slow']
hiss(S['slow'],E['slow'],-15)
for i in range(10):tick(S['slow']+.2+i*.2,1500-60*i,-17)
put(sfx,shimmer(),c[2],db(-7));bell(c[2]+.05,1760,-9)
c=C['end'];put(sfx,shimmer(),S['end']+.05,db(-11));put(sfx,thud(48,.6,.6),S['end']+.08,db(-6));cheer()
for i in range(30):glass(S['end']+.3+i*.06,-22);tick(S['end']+.3+i*.06,rng.uniform(1200,2200),-19)
c=C['gag'];l=c[1]+.15
wh(c[1],-11);glass(l,-8);bounce(l+.05,-9)
for i in range(4):tick(l+.15+i*.12,2000-200*i,-14-i)
roll(l+.1,c[2]-.1,-15);sad(c[2])
SEG=(('paint','melt'),('lump','roll'))
CUT=((C['reveal'][1]+.05,C['reveal'][2]-.06),(C['gag'][2]-.08,END))
=====END=====
