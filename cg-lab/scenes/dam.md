=====BUILD=====
export const DAM={w:6.4,h:6,d:1.3,z:0};
const rbox=(w,h,d,r=.12)=>{const g=ext(rr(w,h,r),d,Math.min(r,.08));g.center();return g};
const blobRock=(r,sd)=>{const g=new THREE.IcosahedronGeometry(r,2);const p=g.attributes.position;for(let i=0;i<p.count;i++){const v=V(p.getX(i),p.getY(i),p.getZ(i));v.multiplyScalar(1+.18*fbm(v.x*1.3+sd,v.y*1.3,v.z*1.3,3));p.setXYZ(i,v.x,v.y,v.z)}g.computeVertexNormals();return g};
function buildMac(scene){place(scene,'lawn');
 const rock=std('Rock030',{color:0xd8c8b0}),rock2=std('Rock035',{color:0xbfb4a8});
 const conc=phy(0xb8bcc2,.6,'cn',{clearcoat:.1,emissive:new THREE.Color(1,.15,.02),emissiveIntensity:0});
 const conc2=phy(0xc9ccd2,.6,'cn2',{clearcoat:.1});
 const red=phy(0xe53b2a,.35,'rd'),yel=phy(0xffbf1e,.35,'yl'),blue=phy(0x2f7de0,.3,'bl'),dark=phy(0x1c1c22,.6,'dk'),green=phy(0x49b84a,.5,'gr'),steel=metal(0xe6e2da,.3,'st',cap(.8,.8,.8));
 const plank=std('Planks012',{color:0xffe2c0});plank.color.setRGB(1.8,1.45,1.1);
 // mountains: two rocky ridges made of stacked deformed rocks
 for(const s of[-1,1]){const g=G[s<0?'mtL':'mtR']=grp(scene);
  [[0,2.2,0,2.6],[.3,4.4,-2.5,2.3],[1.4,1.4,3,2.2],[.9,3.6,-6,2.8],[2.2,5.6,-1,2.4],[.2,1.2,-4.5,2.0]].forEach(([x,y,z,r],i)=>{const m=mm(blobRock(r,i*3+s),i%2?rock:rock2,g);m.position.set(s*(x+1.9),y-1.2,z);m.scale.set(1,1.25,1.1)})}
 // river water (stretchable) and river bed
 G.riv=sbox(wmat('r'),scene);G.riv2=sbox(wmat('r2',0x2a9ae0,.55),scene);G.wtr=sbox(wmat('w3',0x1f8fe0,.6),scene);
 G.bed=sbox(std('Ground054',{color:0xc9b79a}),scene);G.dry=sbox(soilMat(),scene);
 G.cofA=sbox(soilMat(),scene);G.cofB=sbox(soilMat(),scene);
 G.rbed=sbox(rock2,scene,.35);
 // board wall
 {const g=G.wall=grp(scene);const b=mm(rbox(2.8,1.8,.22,.08),plank,g);b.position.y=.9;for(const x of[-1,1]){const p=mm(cyl(.08,.08,2.2,12),yel,g);p.position.set(x*1.2,1.1,.15)}}
 G.wall2=grp(scene);{const b=mm(rbox(2.6,2.2,.6,.15),conc2,G.wall2);b.position.y=1.1}
 // finished dam
 {const g=G.dam=grp(scene);const D=DAM;const arc=new THREE.CylinderGeometry(14,14,D.h,64,1,true,Math.PI-.24,.48);
  const body=mm(bx(D.w,D.h,D.d,0,D.h/2,0),conc,g);G.damBody=body;
  for(let i=1;i<6;i++){const l=mm(bx(D.w+.02,.05,.04,0,i*1,D.d/2+.01),dark,g)}
  for(let i=-2;i<=2;i++){mm(bx(.05,D.h,.04,i*1.25+.62,D.h/2,D.d/2+.012),dark,g)}
  const road=mm(bx(D.w+.3,.25,D.d+.4,0,D.h+.12,0),conc2,g);
  for(const z of[-1,1]){mm(bx(D.w+.3,.06,.06,0,D.h+.75,z*(D.d/2+.15)),red,g);for(let i=0;i<9;i++)mm(bx(.06,.5,.06,-D.w/2+i*D.w/8,D.h+.5,z*(D.d/2+.15)),red,g)}
  const sp=mm(bx(1.0,.9,.3,0,3,D.d/2+.1),dark,g);G.damArc=arc}
 // concrete blocks (dam made of tofu blocks)
 G.blk=new THREE.InstancedMesh(rbox(1.2,.95,1.25,.1),conc,60);G.blk.castShadow=G.blk.receiveShadow=true;G.blk.frustumCulled=false;scene.add(G.blk);
 G.blkC=new THREE.InstancedMesh(rbox(1.2,.95,1.25,.1),conc2,60);G.blkC.castShadow=G.blkC.receiveShadow=true;G.blkC.frustumCulled=false;scene.add(G.blkC);
 // one big hot pour
 G.hot=mm(rbox(4.6,3.4,2.2,.25),conc,scene);
 G.sec=sbox(conc,scene,.3);
 // cracks: thin glowing boxes
 G.crk=new THREE.InstancedMesh(new THREE.BoxGeometry(1,.07,.06),glow(2.5,.6,.15),120);G.crk.frustumCulled=false;scene.add(G.crk);
 // pipes inside concrete, cold water glow
 G.pipe=new THREE.InstancedMesh((()=>{const g=cyl(.16,.16,1,18);g.rotateZ(Math.PI/2);return g})(),steel,12);G.pipe.frustumCulled=false;scene.add(G.pipe);
 G.pipeW=new THREE.InstancedMesh(new THREE.SphereGeometry(.12,10,8),glow(.3,1.6,3.2),200);G.pipeW.frustumCulled=false;scene.add(G.pipeW);
 // seal plate
 G.plate=mm(rbox(.12,2.4,1.0,.04),steel,scene);
 // tunnel mouth: arch ring + dark hole
 {const g=G.tun=grp(scene);const r=mm(new THREE.TorusGeometry(1.15,.28,16,40,Math.PI),conc2,g);r.position.y=0;const h=mm(new THREE.CircleGeometry(1.1,40,0,Math.PI),glow(.02,.02,.03),g);h.position.z=-.05;const f=mm(bx(2.9,.3,.6,0,-.1,0),conc2,g);G.tunPlug=mm(new THREE.CircleGeometry(1.12,40,0,Math.PI),conc2,g);G.tunPlug.position.z=.02}
 // bucket
 {const g=G.bkt=grp(scene);mm(lathe([[0,0],[.28,0],[.36,.5],[.34,.52],[.26,.04],[0,.04]],30),blue,g);const h=mm(new THREE.TorusGeometry(.33,.025,8,24,Math.PI),steel,g);h.position.y=.5}
 // excavator
 {const g=G.dig=grp(scene);const b=mm(rbox(2.0,1.1,1.6,.2),yel,g);b.position.y=.95;const cab=mm(rbox(.9,.9,1.2,.15),yel,g);cab.position.set(-.4,1.9,0);const w=mm(rbox(.7,.6,1.1,.08),glassMat('cab'),g);w.position.set(-.05,1.95,0);
  for(const z of[-.7,.7]){const t=mm(rbox(2.4,.55,.45,.25),dark,g);t.position.set(0,.3,z)}
  const arm=G.digArm=new THREE.Group();arm.position.set(.7,1.5,0);g.add(arm);const a1=mm(rbox(2.2,.3,.3,.12),yel,arm);a1.position.x=1.1;const fa=G.digFore=new THREE.Group();fa.position.x=2.2;arm.add(fa);const a2=mm(rbox(.3,1.6,.28,.12),yel,fa);a2.position.y=-.8;const bk=mm(rbox(.7,.55,.8,.12),dark,fa);bk.position.set(.15,-1.7,0)}
 // gravel
 G.grv=new THREE.InstancedMesh(blobRock(.16,7),rock2,260);G.grv.castShadow=true;G.grv.frustumCulled=false;scene.add(G.grv);
 // grass tufts
 G.grs=new THREE.InstancedMesh(new THREE.ConeGeometry(.12,.7,5),green,200);G.grs.frustumCulled=false;scene.add(G.grs);
 // helpers
 G.rodA=mm(cyl(1,1,1,12),yel,scene);G.rodB=mm(cyl(1,1,1,12),yel,scene);G.rope=mm(cyl(1,1,1,8),phy(0x8a5a2a,.7,'rp'),scene);
 G.thm=grp(scene);{const b=mm(cyl(.18,.18,2.4,20),glassMat('th'),G.thm);b.position.y=1.2;G.thmR=mm(cyl(.12,.12,1,16),glow(2.5,.3,.1),G.thm);const bb=mm(new THREE.SphereGeometry(.28,20,14),glow(2.5,.3,.1),G.thm);G.thmB=bb}
 G.split=mm(bx(.08,12,.1,0,6,0),glow(2.5,2.5,2.5),scene);
}
=====MAIN=====
const RW=1.35,WY=FY+.14;
const CM=()=>G.hot.material;const heatV=v=>{CM().emissiveIntensity=v};
const valley=(o={})=>{show(G.mtL,-2.2,FY-.3,0,1);show(G.mtR,2.2,FY-.3,0,1);G.bed.userData.box(-RW-.4,RW+.4,FY-.3,FY+.02,-16,9)};
const water=(m,z0,z1,y1=WY,y0=FY-.05,x0=-RW,x1=RW)=>m.userData.box(x0,x1,y0,y1,z0,z1);
const glints=(t,z0,z1,y=WY+.02,n=60,sp=3,sd=0,x0=-RW,x1=RW)=>{if(z1-z0<.1)return;for(let i=0;i<n;i++){const p=(t*sp/(z1-z0)+rv(i+sd))%1;gl(lerp(x0,x1,rv(i+sd+50)),y,lerp(z0,z1,p),.06,.6,[1.6,2.2,2.6])}};
const grass=(t,cx=0,cz=0,R=5,n=160)=>inst(G.grs,n,(o,i)=>{const a=rv(i+3100)*6.283,r=1+Math.sqrt(rv(i+3200))*R;o.position.set(cx+Math.cos(a)*r,FY+.3,cz+Math.sin(a)*r*.6);o.rotation.set(.25*Math.sin(t*2+i),0,.2*(rv(i+3300)-.5));o.scale.setScalar(.7+rv(i+3400)*.8)});
const gravel=(t,x0,x1,y0,y1,z0,z1,n,f)=>inst(G.grv,n,(o,i)=>{const x=lerp(x0,x1,rv(i+2000)),y=lerp(y0,y1,rv(i+2300)),z=lerp(z0,z1,rv(i+2600));o.position.set(x,y,z);o.rotation.set(rv(i)*6,rv(i+1)*6,0);o.scale.setScalar(.9+rv(i+2)*.9);return f?f(o,i,x,y,z):true});
const crack=(t,t0,x,y,z,n,L=2.2,sd=0)=>inst(G.crk,n,(o,i)=>{const b=Math.floor(i/8),k=i%8;const u=clamp((t-t0-b*.05)*5-k*.6);if(u<=0)return false;let px=x+(rv(b+sd)-.5)*3.4,py=y+(rv(b+sd+40)-.5)*2.4;let a=rv(b+sd+80)*6.283;for(let j=0;j<k;j++){a+=(rv(b*9+j+sd)-.5)*1.4;px+=Math.cos(a)*L/8;py+=Math.sin(a)*L/8}a+=(rv(b*9+k+sd)-.5)*1.4;o.position.set(px+Math.cos(a)*L/16*u,py+Math.sin(a)*L/16*u,z);o.rotation.set(0,0,a);o.scale.set(L/8*u,1,1)});
const blocks=(m,n,f)=>inst(m,n,f);
const BX=i=>({x:(i%5-2)*1.25,y:Math.floor(i/5)*.97,z:0});
const dam=(x=0,y=FY,z=0,s=1)=>show(G.dam,x,y,z,s);
const SH={
 hook(t,S,E,c){valley();water(G.riv,-16,9);glints(t,-16,9);const l=c[1]+.05;const h=land(t,l,7,.35);const w=show(G.wall,0,FY+h-.05,.5,1.45);w.scale.y=1.45*swing(t,l,.15);w.rotation.x=.05*Math.sin(t*3);
  spark(t,l,0,FY+.4,1,90,800,{c:[1.5,2,2.5]});if(t>c[3]-.05)ringL(t,0,FY+1.4,1.2,1.9,GOLD,60,ss(c[3]-.05,c[3]+.1,t));spark(t,c[3],0,FY+2.7,1,80,801,{c:GOLD,sp:6});
  camera((t-S)/(E-S),[[0,[0,11.5,10.5],[0,1.6,-1],46],[1,[1.2,8.6,9.6],[0,2,0],45]]);shake(t,l,.25);const j=t>l;two(t,j?'akimbo':'carry',j?'cheer':'carry',{a:{face:'joy'},b:{face:'joy'}})},
 flow(t,S,E,c){valley();const p=c[3]-.1;const u=Math.max(0,t-p);const z=.5+u*u*2.2+u*2.2;const fall=ss(p,p+.45,t)*1.35;
  const sw=t<p?.6+2.2*ss(c[1],c[3],t):Math.max(.3,2.8-u*1.8);water(G.riv,-16,Math.min(z-.1,9),WY+sw);water(G.riv2,z,14,WY+(t<p?0:Math.min(1,u)*.7));glints(t,-16,z-.2,WY+sw+.02,60,5);
  const w=show(G.wall,0,FY,z,1.45);w.rotation.x=fall+.03*Math.sin(t*40)*(t<p&&t>c[2]?1:0);
  for(let i=0;i<10;i++)if(t>c[2]&&t<p)gl((rv(i)-.5)*2.6,WY+sw+rv(i+8)*.5,z-.3,.12,.7,[1.6,2,2.4]);steam(t,0,WY+sw,z-.4,t>p?50:20,1.4,1.5,.2,40);spark(t,p+.4,0,FY+.3,z+1,80,802,{c:[1.5,2,2.5],sp:6});
  const pz=t<p?2.6:2.6+u*3.2;const f=t>p;put(1,V(-2.2,FY+(f?.35+.1*Math.sin(t*9):0),pz),f?.3*Math.sin(t*4):.6,f?'panic':'akimbo',t,{s:1.45,face:f?'shock':t>c[2]?'smile':'joy'});put(3,V(2.2,FY+(f?.35+.1*Math.sin(t*8):0),pz-.4),f?-.5:-.6,f?'panic':'point',t,{s:1.45,face:f?'shock':'joy'});
  camera((t-S)/(E-S),[[0,[9.5,5.4,7],[0,2.4,0],45],[.6,[9.8,5.2,8],[0,2.3,1],45],[1,[9.6,5.6,12],[0,2.2,4.5],46]]);shake(t,p+.4,.3)},
 tunnel(t,S,E,c){valley();show(G.mtL,-2.6,FY-.3,0,1);const o=c[1]+.1;const ts=ss(o-.2,o+.25,t)*swing(t,o+.25,.2);const T=show(G.tun,-2.3,FY+.35,-2.2,1.1*ts);T.rotation.y=Math.PI/2*.85;
  const k=ss(c[2]-.05,c[3]+.4,t);water(G.riv,-16,-2.4);water(G.riv2,-2.4,9,WY-.12*k,FY-.05);glints(t,-16,-2.4);if(k<.95)glints(t,-2.4,9,WY+.02,40,3,70);
  if(k>0){const e=lerp(-2,-2.6,k);jet([V(0,WY,-6),V(-.2,WY+.05,-3.6),V(-1.1*k,WY+.1,-2.6),V(e,FY+.5,-2.25)],.32+.15*k);bub(t,-1.4,WY,WY+.6,-2.4,24,.5,90)}
  spark(t,o,-2.3,FY+1,-1.8,90,803,{c:[2.5,1.8,1],sp:5});smoke(t,-2.2,FY+.6,-1.8,ts>0?40:0,.7,2,[.8,.75,.7],.35,100);
  camera((t-S)/(E-S),[[0,[2.5,9.5,9],[-.8,1.8,-2],45],[1,[4.2,13.5,13],[-.6,1.4,-2.5],47]]);shake(t,o,.25);const j=t>c[3];two(t,j?'cheer':'crank',j?'dance':'direct',{a:{face:'joy'},b:{face:j?'joy':'smile'}})},
 back(t,S,E,c){valley();G.dry.userData.box(-RW-.3,RW+.3,FY-.32,FY-.02,-4,3.5);water(G.riv,-16,-4.2);const k=ss(c[1],c[3]+.6,t);const z0=lerp(8,-1.2,k);const h=lerp(.0,.42,ss(c[2],E,t));water(G.riv2,z0,9,FY+.02+h,FY-.31);glints(t,z0,9,FY+.04+h,50,-2,120);
  for(let i=0;i<12;i++){const p=(t*.7+rv(i+130))%1;gl((rv(i+140)-.5)*2.4,FY+.05+h,z0+p*.6,.09,.7*(1-p),[1.6,2.2,2.6])}
  const sc=(t-S)%1.1/1.1;const by=FY+h*.5+Math.sin(sc*Math.PI)*1.6;const bx2=-.8+sc*2.2;const B=show(G.bkt,bx2,by,1.4,1.3);B.rotation.z=-sc*2.2;if(sc>.55)jet([V(bx2,by+.4,1.4),V(bx2+.7,by+.8,1.4),V(bx2+1.6,by-.1,1.2)],.12);
  put(1,V(-1.4+sc*1.4,FY+h*.3,2.1),.9,t>c[2]?'carry':'point',t,{s:1.5,face:t>c[2]?'shock':'smile'});put(3,V(1.9,FY+h*.3,2.4),-.6,t>c[3]?'panic':'shrug',t,{s:1.5,face:'sad'});
  camera((t-S)/(E-S),[[0,[-1.8,2.6,10],[0,1.2,2],46],[1,[-.6,2.2,9],[0,1.0,2.5],45]])},
 shime(t,S,E,c){valley();const a=ss(c[2]-.1,c[2]+.35,t),b=ss(c[2]+.25,c[2]+.7,t);const d=ss(c[3]-.2,E,t);
  G.cofA.userData.box(-RW-.3,RW+.3,FY-.3,FY-.3+1.2*a,-3.8,-2.8);G.cofB.userData.box(-RW-.3,RW+.3,FY-.3,FY-.3+1.0*b,3.0,4.0);water(G.riv,-16,-3.8,WY+.4*a);water(G.riv2,4,9);
  water(G.wtr,-2.8,3,lerp(WY,FY-.29,d),FY-.31);G.dry.userData.box(-RW-.3,RW+.3,FY-.32,FY-.27,-2.8,3);glints(t,-16,-3.8,WY+.4*a+.02,40,3);if(d<.8)glints(t,-2.8,3,lerp(WY,FY-.29,d)+.02,30,1,150);
  spark(t,c[2]+.3,0,FY+.8,-3.3,70,804,{c:[1.8,1.3,.8]});spark(t,c[2]+.7,0,FY+.6,3.5,70,805,{c:[1.8,1.3,.8]});if(d>.6)ringH(t,0,FY+.05,0,2.2,GOLD,50,ss(.6,1,d));
  camera((t-S)/(E-S),[[0,[0,15,6.5],[0,0,0],46],[1,[.8,14,5.5],[0,0,.2],45]]);shake(t,c[2]+.3,.15);const j=t>c[3];two(t,j?'cheer':'carry',j?'dance':'carry')},
 sand(t,S,E,c){U.uDusk.value=.15;G.bed.userData.box(-3.2,3.2,FY-2.4,FY-.05,-1.5,.6);gravel(t,-3,3,FY-2.2,FY-.1,-1.3,.55,240);
  const l=c[2]-.1,k=ss(c[3]-.15,E,t);const y=FY+land(t,l,6,.35)-1.5*k;const W2=show(G.wall2,0,y,-.3,1.2);W2.rotation.z=-.32*k;W2.rotation.x=.05*Math.sin(t*2);
  if(k>0)smoke(t,0,FY,-.2,30,1.2,.8,[.7,.6,.5],.4,160);spark(t,l,0,FY+.2,.3,70,806,{c:[1.8,1.4,1]});
  const hx=1.3,hy=y+2.4-.8*k;rod(G.rope,V(hx,hy,-.2),V(2.3,FY+1.6,1.6),.04);put(1,V(2.5,FY,1.8),-1.1,k>0?'pull':'point',t,{s:1.45,face:k>.2?'shock':'smile'});put(3,V(-2.5,FY,1.8),.8,k>0?'panic':'akimbo',t,{s:1.45,face:k>.2?'sad':'joy'});
  if(t>c[3])cross(0,FY+3.2,.6,1.0,ss(c[3]+.4,c[3]+.6,t));camera((t-S)/(E-S),[[0,[0,3.6,12.5],[0,1.2,0],46],[1,[.8,3.0,11.5],[0,.9,0],45]]);shake(t,l,.2)},
 rock(t,S,E,c){const g=ss(c[1]-.1,c[2]+.1,t);const by=FY-1.8;G.rbed.userData.box(-3.2,3.2,by-1.5,by,-1.5,.6);
  gravel(t,-3,3,by,FY-.1,-1.3,.55,240,(o,i,x,y)=>{const top=FY-.1-g*(FY-.1-by)*(1-.3*Math.abs(x)/3);return y<top});
  const sw=Math.sin((t-S)*6);const D=show(G.dig,3.2,FY,-.4,1);D.rotation.y=Math.PI;G.digArm.rotation.z=-.4+.35*sw;G.digFore.rotation.z=-.5+.6*sw;
  for(let i=0;i<4;i++)spark(t,S+.3+i*.52,(rv(i)-.5)*2,FY,0,20,820+i,{c:[1.6,1.3,1],life:.4});if(g>.9)ringH(t,0,by+.02,-.4,2.4,[2,2,2.4],50,.7);
  const l=c[3];const h=land(t,l,7,.35);if(t>l-.4){const W2=show(G.wall2,0,by+h,-.4,1.3);W2.scale.y=1.3*swing(t,l,.12)}spark(t,l,0,by+.2,.4,120,807,{sp:7});
  camera((t-S)/(E-S),[[0,[-1.5,.4,10.5],[0,2.4,-.5],47],[1,[1.2,.1,9.5],[0,2.8,-.5],47]]);shake(t,l,.4,.5);const j=t>l;put(1,V(-2.3,by,1.2),.6,j?'cheer':'direct',t,{s:1.4,face:j?'joy':'smile'});put(3,V(-1.2,by,1.8),.3,j?'dance':'point',t,{s:1.3})},
 heat(t,S,E,c){valley();U.uDusk.value=.35*ss(c[2],E,t);const p=c[1]-.05;const f=ss(p,p+.6,t);const cy=FY+1.7;const H=show(G.hot,0,cy,0,1);H.scale.set(1,lerp(.05,1,f),1);H.position.y=FY+1.7*lerp(.05,1,f);
  if(f<1)jet([V(-3.2,FY+6,.2),V(-1.6,FY+5.2,.3),V(-.4,FY+3.6*f+1,.3)],.35);heatV(2.2*ss(c[2]-.1,c[3],t)*(1+.08*Math.sin(t*20)));
  steam(t,0,FY+3.4,0,t>c[2]?70:0,1.8,3,.22,200);crack(t,c[3]-.05,0,cy,1.13,t>c[3]-.05?96:0,2.2,300);spark(t,c[3]-.05,0,cy+.5,1.4,80,808,{c:HOT});
  const th=show(G.thm,2.6,FY+3.4,1.4,1);const tv=ss(p,c[3],t);G.thmR.scale.set(1,.1+2*tv,1);G.thmR.position.y=.3+(.1+2*tv)/2;
  camera((t-S)/(E-S),[[0,[-1.6,4.6,11],[0,2.6,0],46],[.6,[-.4,3.8,8.8],[0,2.4,0],45],[1,[.6,3.6,8.2],[0,2.4,.4],44]]);shake(t,c[3]-.05,.3);const j=t>c[3];two(t,j?'panic':'direct',j?'faint':'point',{a:{face:j?'shock':'smile'},b:{face:j?'shock':'smile'}})},
 block(t,S,E,c){valley();const a=c[1]-.1,b=E-.25;const n=Math.floor(lerp(0,30,clamp((t-a)/(b-a))));
  blocks(G.blk,30,(o,i)=>{if(i>n)return false;const q=BX(i);const dy=i==n?land(t,a+(b-a)*(i+1)/30,2,.08):0;o.position.set(q.x,FY+.48+q.y+dy,0);return true});
  for(let i=0;i<n;i++){const q=BX(i);if(t-(a+(b-a)*(i+1)/30)<.3)spark(t,a+(b-a)*(i+1)/30,q.x,FY+q.y+.95,.6,12,830+i,{life:.3})}
  const k=(t-S)/(E-S);const A=-.9+k*1.8;camera(k,[[0,[Math.sin(A)*13,6,Math.cos(A)*13],[0,3,0],46],[.5,[Math.sin(0)*13.4,6.4,13.4],[0,3.1,0],46],[1,[Math.sin(.9)*13,6.6,Math.cos(.9)*13],[0,3.3,0],46]]);
  heatV(.0);const j=t>c[3];two(t,j?'cheer':'carry',j?'dance':'direct')},
 pipe(t,S,E,c){U.uDusk.value=.1;const x0=-2.6,x1=2.6,y0=FY,y1=FY+4.6;G.sec.userData.box(x0,x1,y0,y1,-1.4,.4);const cool=ss(c[2],c[3]+.6,t);heatV(1.8*(1-cool)*(1+.06*Math.sin(t*15)));
  const L=ss(c[1]-.1,c[1]+.4,t);inst(G.pipe,4,(o,i)=>{o.position.set(lerp(x1+2,0,L),FY+.8+i*1.05,.25);o.scale.set(5.6,1,1)});
  const w=ss(c[2]-.1,c[2]+.2,t);inst(G.pipeW,200,(o,i)=>{const r=i%4,p=((t*.6+rv(i+500))%1);if(w<=0||p>w*1.2)return false;o.position.set(lerp(x1+.4,x0-.4,p)*(r%2?-1:1),FY+.8+r*1.05+.03*Math.sin(t*9+i),.25);o.scale.setScalar(.7+.5*rv(i+600))});
  if(cool>.2)steam(t,0,y1,-.5,50,2.2,2.2,.18*(1-cool),400);if(cool<.95&&t>c[2])bub(t,x0-.3,FY+.6,FY+4.2,.4,20,.15,410);spark(t,c[3]+.3,0,y1,.5,70,809,{c:CY,sp:6});if(t>c[3]+.3)ringL(t,0,FY+2.4,.6,2.6,CY,60,.8);
  camera((t-S)/(E-S),[[0,[-2,4.4,12.5],[0,2.6,0],46],[1,[1.6,4.0,11.8],[0,2.5,0],46]]);const j=t>c[3];two(t,j?'cheer':'crank',j?'dance':'crank',{a:{face:j?'joy':'smile'}})},
 gap(t,S,E,c){valley();blocks(G.blkC,30,(o,i)=>{const q=BX(i);o.position.set(q.x,FY+.48+q.y,0);return true});const r=ss(S,c[2],t);water(G.riv,-16,-.65,FY+.2+3.8*r,FY-.05,-3.2,3.2);glints(t,-6,-.7,FY+.22+3.8*r,40,1,200,-3,3);
  const j0=c[2]-.05;if(t>j0){const u=ss(j0,j0+.15,t),pu=t>c[3]?.5+.5*Math.sin(t*30):1;const sx=.625,sy=FY+1.94;jet([V(sx,sy,.6),V(sx+.6*u,sy+.5*u,1.6*u+.6),V(sx+1.3*u,sy-.6*u,2.6*u+.6)],.1*pu);spark(t,j0,sx,sy,.7,50,810,{c:[1.5,2,2.6],sp:4,up:2});burst(t,t,sx+1.3,sy-.6,3.2,5,811,{c:[1.4,1.9,2.4]})}
  for(let i=0;i<6;i++)if(t>c[3]+i*.08){const q=(t-c[3]-i*.08)%.5;gl(-1.875+(i%3)*1.25+.62,FY+.97+.9*Math.floor(i/3),.7+q,.08,.8*(1-q*2),[1.5,2,2.6])}
  camera((t-S)/(E-S),[[0,[3.6,5.2,12],[0,2.6,0],45],[1,[2,3.8,9.5],[.4,2.2,.5],45]]);shake(t,j0,.2);
  const j=t>j0;put(1,V(j?1.2:-1.6,FY,1.4),j?-.4:.4,j?'point':'akimbo',t,{s:1.35,face:j?'shock':'smile'});put(3,V(-1.4,FY,2),.5,j?'panic':'cheer',t,{s:1.35,face:j?'shock':'joy'})},
 seal(t,S,E,c){U.uDusk.value=.1;blocks(G.blkC,10,(o,i)=>{const q=BX(i);o.position.set(q.x,FY+.48+q.y,0);return true});const sx=.625,sy=FY+1.0;
  const p=c[2]-.05;const k=ss(p,p+.45,t);G.plate.visible=true;show(G.plate,sx,FY+1.2+lerp(5,0,eOut(k)),0,1);spark(t,p+.45,sx,FY+.5,.7,60,812,{c:GOLD});
  const off=t>c[3];const u=1-ss(c[3]-.25,c[3],t);if(u>0)jet([V(sx,sy,.65),V(sx+.15,sy+.35,1.6),V(sx+.3,sy-.3,2.6)],.09*u+.01);if(off)ringL(t,sx,sy,.8,.6,GOLD,40,ss(c[3],c[3]+.2,t));
  camera((t-S)/(E-S),[[0,[2.2,2.8,6.5],[.6,1.3,0],44],[1,[1.0,2.6,5.6],[.6,1.2,0],44]]);shake(t,p+.45,.15);put(1,V(1.6,FY,1.4),-.6,off?'cheer':'point',t,{s:1.2,face:off?'joy':'shock'});put(3,V(-.8,FY,1.6),.4,off?'dance':'direct',t,{s:1.2,face:off?'joy':'smile'})},
 plug(t,S,E,c){valley();dam(0,FY,0,1);const p=c[2]-.05;const P=ss(p,p+.3,t);const T=show(G.tun,-2.3,FY+.35,-4.5,1.1);T.rotation.y=Math.PI/2*.85;G.tunPlug.scale.setScalar(Math.max(.001,P));spark(t,p+.3,-2.2,FY+.8,-4.2,70,813);
  const r=ss(c[3]-.2,E+.6,t);water(G.riv,-16,-.66,FY+.3+5*r,FY-.05,-4,4);glints(t,-10,-.7,FY+.32+5*r,50,1,220,-3.5,3.5);if(P<1)jet([V(0,WY,-8),V(-1,WY+.1,-5.6),V(-2.2,FY+.5,-4.6)],.3*(1-P)+.02);
  camera((t-S)/(E-S),[[0,[4.5,8.5,15],[0,3,-2],47],[1,[5.5,10,16],[0,3.2,-3],47]]);shake(t,p+.3,.2);const j=t>c[3];two(t,j?'cheer':'direct',j?'dance':'point')},
 reveal(t,S,E,c){U.uDusk.value=.2*(1-ss(c[2]-.1,c[2]+.2,t));show(G.split,0,FY-1,1.5,1);show(G.mtL,-4.6,FY-.3,-3,.8);show(G.mtR,4.6,FY-.3,-3,.8);
  const L=-1.6,R=1.6;water(G.riv,-10,4,WY,FY-.05,L-.8,L+.8);const fw=c[1]+.2;const W=show(G.wall,L,FY,lerp(.2,1.5,ss(fw,fw+.4,t)),.85);W.rotation.x=1.3*ss(fw,fw+.4,t);if(t>fw+.3)cross(L,FY+2.6,1,.9,.9);
  const k=c[2]-.04;const g=ss(k-.1,k+.2,t);water(G.riv2,-10,-2,WY,FY-.05,R-.8,R+.8);const T=show(G.tun,R+1.3,FY+.35,-1.6,.8*(1+.25*g*swing(t,k,.3)));T.rotation.y=-Math.PI/2*.8;
  jet([V(R,WY,-6),V(R+.2,WY+.1,-3),V(R+.9,FY+.4,-1.8)],.22+.12*g);if(g>0){ringL(t,R,FY+2.6,1,1.3*g,GOLD,60,g);spark(t,k,R,FY+2.4,1,140,814,{c:GOLD,sp:7})}
  dam(R,FY,.4,.45*g+.001);camera((t-S)/(E-S),[[0,[0,7,14.5],[0,3.2,0],46],[1,[0,6.6,13.6],[0,3.2,0],46]]);shake(t,k,.25);
  at(1,-2.6,3,.4,t>fw?'panic':'shrug',t,{s:1.3,face:'sad'});at(3,2.6,3,-.4,g>0?'cheer':'point',t,{s:1.3,face:g>0?'joy':'smile'})},
 end(t,S,E,c){valley();dam(0,FY,0,1);water(G.riv,-16,-.66,FY+5.3,FY-.05,-4,4);water(G.riv2,.66,9,WY);jet([V(0,FY+3,.8),V(0,FY+2.2,1.6),V(0,FY+.3,2.6)],.3);steam(t,0,FY+.3,2.8,40,.8,1.4,.2,600);
  conf(t,S-.1);for(let i=0;i<6;i++){const x=-2.5+i;put(i,V(x,FY+6.25+(i%2?.12*Math.abs(Math.sin(t*8+i)):0),.2),0,i%2?'dance':'cheer',t,{s:1.1,face:'joy',y:FY+6.25})}
  camera((t-S)/(E-S),[[0,[0,7.5,11],[0,6,0],45],[1,[0,10.5,14.5],[0,9,0],47]])},
 gag(t,S,E,c){U.uDusk.value=.3;grass(t,0,0,5,180);show(G.mtL,-3.2,FY-.3,-4,1);const T=show(G.tun,0,FY+.35,-1.2,1.5);
  const k=c[2]-.02;const pat=Math.sin((t-S)*5);put(1,V(1.1,FY,.2),-.9,'crank',t,{s:1.45,face:t>k?'joy':'smile'});
  for(let i=0;i<6;i++)if(t>c[1]+i*.3)gl(.6+.3*Math.sin(i),FY+1.9+((t-c[1]-i*.3)*.6)%1.2,.4,.12,.8,[3,1,1.6]);
  if(t>k){ringL(t,0,FY+1.4,-1,1.8*swing(t,k,.2),GOLD,50,.9);spark(t,k,0,FY+1.6,-.8,60,815,{c:GOLD})}
  camera((t-S)/(E-S),[[0,[-1.5,3.4,9],[0,1.6,-1],45],[1,[.8,3.0,8],[.2,1.5,-1],45]]);shake(t,k,.12+.02*pat)}
};
for(const k in SH){const f=SH[k];SH[k]=(t,S,E,c)=>{U.uDusk.value=0;heatV(0);if(G.tunPlug)G.tunPlug.scale.setScalar(.001);return f(t,S,E,c)}}
=====MIX=====
c=C['hook'];l=c[1]+.05;water(S['hook'],E['hook'],-16);wh(l-.3,-9);put(sfx,wood(140),l,db(-4));boom(l,-8);put(sfx,shimmer(),c[3],db(-8));pop(c[3],-6)
c=C['flow'];p=c[3]-.1;water(S['flow'],E['flow'],-12);rattle(c[2],p,-16,.08);put(sfx,wood(120),p+.4,db(-4));splash(p+.3,-3,True);water(p,E['flow'],-6);sprg(p+.6,-12,220)
c=C['tunnel'];o=c[1]+.1;crunch(o-.2,-6);boom(o,-6);rattle(o,o+.6,-15,.07);splash(c[2],-9,False);bubs(c[2],c[3]+.6,-10,12);put(sfx,shimmer(),c[3],db(-11))
c=C['back'];water(c[1],E['back'],-12)
for i in range(3):t0=S['back']+i*1.1;splash(t0+.6,-9,False);wh(t0+.4,-15)
sprg(c[3]+.2,-13,180)
c=C['shime'];press(c[2]-.1,c[2]+.4,-9);put(sfx,thud(70,.4,.7),c[2]+.3,db(-5));put(sfx,thud(64,.4,.7),c[2]+.7,db(-5));hiss(c[3]-.2,E['shime'],-15);put(sfx,shimmer(),c[3]+.5,db(-11))
c=C['sand'];l=c[2]-.1;put(sfx,thud(60,.4,.7),l,db(-5));squish(c[3]-.15,-6,1.0);rub(c[3],E['sand'],-14);sad(c[3]+.4)
c=C['rock'];motor(S['rock'],E['rock'],-14,60,90)
for i in range(4):crunch(S['rock']+.3+i*.52,-9)
boom(c[3],-2);put(sfx,thud(50,.6,.8),c[3],db(-4));put(sfx,shimmer(),c[3]+.1,db(-10))
c=C['heat'];p=c[1]-.05;press(p,p+.6,-8);hiss(c[2],E['heat'],-12);fizz(c[2],c[3],20,-15)
for i in range(6):crunch(c[3]-.05+i*.05,-7)
glass(c[3],-8)
c=C['block'];a=c[1]-.1;b=E['block']-.25
for i in range(30):t0=a+(b-a)*(i+1)/30;put(sfx,wood(160+6*i),t0,db(-9));tick(t0,500+25*i,-16)
put(sfx,shimmer(),c[3]+.3,db(-11))
c=C['pipe'];wh(c[1]-.1,-9);put(sfx,clank(520,.3,.5),c[1]+.35,db(-7));water(c[2],E['pipe'],-12);hiss(c[2],c[3]+.6,-14);put(sfx,shimmer(),c[3]+.3,db(-8))
c=C['gap'];water(S['gap'],E['gap'],-13);pop(c[2]-.05,-4);hiss(c[2]-.05,E['gap'],-8);sprg(c[3]+.1,-11,260)
c=C['seal'];hiss(S['seal'],c[3],-9);wh(c[2]-.05,-8);put(sfx,clank(700,.3,.5),c[2]+.4,db(-4));tick(c[3],1400,-9);put(sfx,shimmer(),c[3],db(-7))
c=C['plug'];put(sfx,thud(55,.5,.8),c[2]+.25,db(-3));boom(c[2]+.25,-6);water(c[3]-.2,E['plug'],-8);bubs(c[3],E['plug'],-12,10)
c=C['reveal'];k=c[2]-.04
for i in range(3):tick(S['reveal']+.2+i*.3,600,-17)
put(sfx,wood(110),c[1]+.4,db(-9));sad(c[1]+.5);wh(k-.05,-4);boom(k,-2);put(sfx,shimmer(),k,db(-4));splash(k+.1,-9,False)
for i in range(8):pop(k+i*.05,-11);tick(k+i*.05,500+80*i,-11)
c=C['end'];put(sfx,shimmer(),S['end']+.05,db(-9));put(sfx,thud(48,.6,.6),S['end']+.08,db(-6));water(S['end'],E['end'],-14);cheer()
for i in range(20):tick(S['end']+.3+i*.08,900+40*i,-19)
c=C['gag'];rub(c[1],c[2],-16);k=c[2]-.02;bell(k,880,-8);pop(k,-6);sprg(k+.05,-9,160)
SEG=(('flow','tunnel'),('heat','block'),('gap','seal'))
CUT=((C['reveal'][1]+.05,C['reveal'][2]-.06),(C['gag'][2]-.08,END))
=====END=====
