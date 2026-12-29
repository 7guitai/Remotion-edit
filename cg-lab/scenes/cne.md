=====BUILD=====
// ---------------- ワッフルコーン. The sheet is a flat disc whose EDGE point is the cone tip: bending is isometric (sin(a) 1 = flat, .36 = cone)
const DR=2.1;
export const TH=.10;
export function coneP(rho,ph,sa,off=0){const ca=Math.sqrt(Math.max(0,1-sa*sa)),th=ph/sa,r=rho*sa+off*ca+.035*(th+4.4)*(1-sa)*Math.min(1,rho*2),y=rho*ca-off*sa;return[Math.sin(th)*r,y,Math.cos(th)*r]}
function sheet(scene,mat,name){const s=G[name+'S']={sa:1,f:null};const m=dyn(30,72,mat,scene,(i,j,o)=>{const back=i>.5,u=back?(1-i)*2:i*2,ph=(j-.5)*Math.PI*.985,rho=u*2*DR*Math.cos(ph),off=back?-TH/2:TH/2;const p=s.f?s.f(rho*Math.sin(ph),rho*Math.cos(ph),off):coneP(rho,ph,s.sa,-off);o[0]=p[0];o[1]=p[1];o[2]=p[2]},(i,j)=>{const back=i>.5,u=back?(1-i)*2:i*2,ph=(j-.5)*Math.PI*.985,rho=u*2*DR*Math.cos(ph);return[rho*Math.sin(ph)*.24+.5,rho*Math.cos(ph)*.24]});G[name]=m;m.visible=false;return m}
function buildMac(scene){place(scene,'beach');
 const wt=paint(512,512,(c,w,h)=>{c.fillStyle='#e9a94e';c.fillRect(0,0,w,h);const r=rng(5);for(let i=0;i<500;i++){c.fillStyle=`rgba(${r()<.5?'255,220,150':'150,80,20'},${.05+r()*.1})`;c.beginPath();c.arc(r()*w,r()*h,4+r()*26,0,Math.PI*2);c.fill()}for(let k=-1;k<=1;k+=2)for(let i=-10;i<20;i++){for(const[d,cl,lw]of[[0,'#a8621c',15],[-6,'#ffe2a0',6]]){c.strokeStyle=cl;c.lineWidth=lw;c.beginPath();const x=i*64+d;c.moveTo(x,0);c.lineTo(x+k*512,512);c.stroke()}}});wt.wrapS=wt.wrapT=THREE.RepeatWrapping;
 const waf=G.waf=phy(0xffffff,.45,'waf',{map:wt,clearcoat:.35}),soft=G.soft=phy(0xffe9b8,.6,'waf',{map:wt,clearcoat:.2}),hot=G.hot=phy(0xffd890,.4,'wafh',{map:wt,emissive:0xff5a10,emissiveIntensity:.25});
 sheet(scene,waf,'A');sheet(scene,hot,'H');sheet(scene,soft,'S');
 const blk=phy(0x2b3038,.35,'ir',{clearcoat:.8}),red=phy(0xe8402f,.3,'rd',{clearcoat:1}),wd=std('Wood049',{color:0xffd59a}),stl=metal(0xe6e2da,.25,'pl',''),choc=phy(0x5a2c14,.18,'ch',{clearcoat:1}),bat=phy(0xffdf96,.2,'bt',{clearcoat:1});G.choc=choc;
 // hot iron: bottom plate with batter, lid hinged at the back
 const plate=(g,y,f)=>{const q=mm(new THREE.CylinderGeometry(2.5,2.6,.45,56),blk,g);q.position.y=y;const r=mm(new THREE.TorusGeometry(2.42,.1,10,56).rotateX(Math.PI/2),stl,g);r.position.y=y+f*.22};
 {const g=G.iron=grp(scene);plate(g,0,1);const s=mm(bx(1.4,1.0,1.4,0,-.75,0),red,g);mm(ext(rr(5.6,.5,.2),4.4,.08).translate(0,-1.4,-2.2),red,g);mm(cyl(.16,.16,1.8).rotateX(Math.PI/2).translate(0,0,3.3),wd,g);const l=G.lid=new THREE.Group();l.position.set(0,.25,-2.6);g.add(l);const i=new THREE.Group();i.position.z=2.6;l.add(i);plate(i,.28,-1);mm(cyl(.16,.16,1.8).rotateX(Math.PI/2).translate(0,.28,3.3),wd,i)}
 G.bat=mm(new THREE.SphereGeometry(1,40,24,0,Math.PI*2,0,Math.PI/2),bat,scene);
 // wooden core
 {const g=G.core=grp(scene);const a=Math.asin(.36),L=4.35;mm(lathe([[0,0],[L*.36*.95,L*Math.cos(a)],[.5,L*Math.cos(a)+.12],[.28,L*Math.cos(a)+.2],[.28,L*Math.cos(a)+1.5],[.36,L*Math.cos(a)+1.7],[0,L*Math.cos(a)+1.8]],56),wd,g)}
 // mould, front half cut away
 {const g=G.mold=grp(scene);mm(lathe([[0,-.45],[.45,-.4],[2.15,3.9],[2.15,4.1],[1.55,4.1],[1.55,3.95],[.02,.05]],56,Math.PI/2,Math.PI),stl,g);for(const s of[-1,1]){const q=new THREE.Shape();q.moveTo(0,.05);q.lineTo(s*1.55,3.95);q.lineTo(s*1.55,4.1);q.lineTo(s*2.15,4.1);q.lineTo(s*2.15,3.9);q.lineTo(s*.45,-.4);q.lineTo(0,-.45);mm(new THREE.ShapeGeometry(q),phy(0xaab4bd,.4,'cf'),g)}mm(cyl(1.1,1.4,.6),blk,g).position.y=-.7}
 G.mb=mm(new THREE.BufferGeometry(),bat,scene);G.ms=mm(new THREE.BufferGeometry(),bat,scene);
 // shards, scoops, sprinkles
 {const s=new THREE.Shape();s.moveTo(-.4,-.3);s.lineTo(.45,-.2);s.lineTo(.2,.42);s.lineTo(-.25,.3);const e=ext(s,.1,.02);G.sh=new THREE.InstancedMesh(e,waf,90);G.sh.castShadow=G.sh.receiveShadow=true;G.sh.frustumCulled=false;scene.add(G.sh)}
 const sg=()=>{const g=new THREE.SphereGeometry(1,56,40),p=g.attributes.position;for(let i=0;i<p.count;i++){const v=V(p.getX(i),p.getY(i),p.getZ(i)),a=Math.atan2(v.z,v.x),lo=ss(-.15,-.45,v.y);v.multiplyScalar(1+.035*fbm(v.x*5,v.y*5,v.z*5,3)+lo*(.10+.07*Math.sin(a*7)));if(v.y<-.5)v.y=-.5-(-v.y-.5)*.35;p.setXYZ(i,v.x,v.y,v.z)}g.computeVertexNormals();return g};const S=sg();
 [['i0',0xff9fc0],['i1',0xfff3d6],['i2',0x8fe0b4]].forEach(([n,c])=>G[n]=mm(S,phy(c,.45,n,{clearcoat:.3}),scene));G.puddle=mm(new THREE.CylinderGeometry(1,1,.05,48),phy(0xff9fc0,.15,'pd',{clearcoat:1}),scene);
 G.chL=mm(new THREE.BufferGeometry(),choc,scene);G.tipC=mm(new THREE.BufferGeometry(),choc,scene);
 G.half=mm(new THREE.BufferGeometry(),waf,scene);G.halfI=mm(new THREE.BufferGeometry(),phy(0xff9fc0,.4,'i0b',{clearcoat:.4}),scene);
 // jug
 {const g=G.jug=grp(scene);mm(lathe([[0,0],[.75,0],[.8,1.3],[.62,1.5],[.56,1.5],[.7,1.25],[.66,.1],[0,.1]],36),phy(0x5fb4e6,.2,'jg',{clearcoat:1}),g);mm(new THREE.TorusGeometry(.42,.1,10,24),phy(0x5fb4e6,.2,'jg',{clearcoat:1}),g).position.set(.95,.75,0)}
 // paper plates + stand sign
 G.pl=new THREE.InstancedMesh(lathe([[0,0],[1,0],[1.3,.16],[1.28,.2],[.98,.06],[0,.06]],40),phy(0xffffff,.4,'pp'),14);G.pl.castShadow=true;G.pl.frustumCulled=false;scene.add(G.pl);
 {const g=G.stall=grp(scene);mm(ext(rr(5.6,2.0,.1),1.3,.05).translate(0,1.0,-.65),wd,g);for(const x of[-2.6,2.6])mm(cyl(.1,.1,6).translate(x,3,0),wd,g);for(let i=0;i<8;i++)mm(bx(.74,.12,2.6,-2.59+i*.74,0,0),i%2?phy(0xffffff,.5,'st0'):red,g).position.set(0,6.1,.3);const t=paint(1024,300,(c,w,h)=>{c.fillStyle='#fff6df';c.fillRect(0,0,w,h);c.strokeStyle='#e8402f';c.lineWidth=22;c.strokeRect(11,11,w-22,h-22);c.fillStyle='#5a2c14';c.font='900 170px NS';c.textAlign='center';c.textBaseline='middle';c.fillText('アイス',w/2,h/2+8)});const q=mm(new THREE.PlaneGeometry(4.6,1.35),new THREE.MeshBasicMaterial({map:t}),g);q.position.set(0,1.0,.68)}
 // clock
 {const g=G.clk=grp(scene);mm(cyl(1.1,1.1,.25,48).rotateX(Math.PI/2),phy(0xffffff,.3,'ck'),g);mm(new THREE.TorusGeometry(1.1,.13,12,48),red,g).position.z=.1;for(let i=0;i<12;i++){const q=mm(bx(.07,.2,.05,0,.85,.15),blk,g);q.rotation.z=i/12*Math.PI*2}G.h1=mm(bx(.09,.8,.05,0,.38,.2),blk,g)}
}
=====MAIN=====
const {coneP,FULL,HALF}=BB;const SA=.36,CA=Math.sqrt(1-SA*SA);
const sh=(n,x,y,z,sa,o={})=>{const s=G[n+'S'];s.sa=sa;s.f=o.f||null;const m=show(G[n],x,y,z,o.s||1);m.userData.up();m.rotation.set(o.rx||0,o.ry||0,o.rz||0);return m};
// flat disc centred at the origin (disc centre), front view tilt
const flat=(bend=0)=>(x,z,o)=>[x,o+bend*(x*x+0*z)*-.25,z-2.1];
const scoop=(n,x,y,z,s,sy=1)=>{const g=show(G[n],x,y,z,1);g.scale.set(s,s*sy,s);return g};
const cone=(x,y,z,s=1,o={})=>sh(o.n||'A',x,y,z,SA,{s,ry:o.ry??2.6,rz:o.rz||0,rx:o.rx||0});
const TOPY=4.2*.62*CA;// height where the rim is lowest-ish
const lined=(m,y,s,ri,ro,u0,u1,sec=HALF,x=0,z=0)=>{show(m,0,0,0);sweep(m.geometry,[sec],u=>{const q=lerp(u0,u1,u);return{x,y:y+q*CA*4.2*s,z,th:0,ri:Math.max(.001,q*4.2*SA*s*ri),ro:Math.max(.01,q*4.2*SA*s*ro+.03)}},30);return m};
const shards=(t,t0,x,y,z,n=60,sp=1)=>inst(G.sh,n,(o,i)=>{const u=t-t0;if(u<0)return false;const a=rv(i)*6.283,r=rv(i+90)*1.7,v=(1.5+3*rv(i+200))*sp;const px=x+Math.cos(a)*(r+v*u*.55),pz=z+Math.sin(a)*(r*.7+v*u*.5),py=Math.max(FY+.06,y+(2+4*rv(i+300))*sp*u-9*u*u);const g=py<=FY+.07;o.position.set(px,py,pz);const q=g?0:u;o.rotation.set(g?-1.57:q*7*rv(i+4)-1.2,rv(i+5)*6+q*3,rv(i+6)*6);o.scale.setScalar(.7+.5*rv(i+7))});
const SH={
hook(t,S,E,c){const k=ss(c[1]-.25,c[2]+.05,t);show(G.iron,0,FY+1.65,-.6,.92);G.lid.rotation.x=-1.25*ss(S,c[1]-.2,t);const y=lerp(FY+2.2,FY+2.6,k);if(t<c[2]+.05)sh('H',0,y+1.1*Math.sin(k*3.14)*.5,lerp(-2.5,-.4,k),lerp(1,SA,k),{ry:lerp(0,2.6,k)});else{const s=swing(t,c[2]+.05,.14);cone(0,y+.12*Math.sin(t*4),.4,1*s,{ry:2.6+.5*Math.sin(t*2)})}
  if(t>c[3]-.05){scoop('i0',0,y+4.05+land(t,c[3],5),.4,1.42);spark(t,c[3],0,y+4,.8,100,60,{c:GOLD,sp:7});ringL(t,0,y+2.8,-.2,3.4,GOLD,70)}steam(t,0,FY+2.2,-.6,30,1.8,3,.13);
  camera((t-S)/(E-S),[[0,[-2.8,6.8,13.5],[0,3.6,0],46],[1,[2.2,6.0,14.6],[0,4.6,0],47]]);const j=t>c[3];two(t,j?'cheer':'point',j?'dance':'direct')},
mold(t,S,E,c){const y=FY+1.6;show(G.mold,0,y,0,1.12);const p=ss(S+.1,c[2],t),f=ss(c[2]-.15,c[3]+.3,t);const top=lerp(.0,.5,ss(S+.1,c[3],t));
  if(p>.05){show(G.ms,0,0,0);const u1=.92;sweep(G.ms.geometry,[HALF],u=>{const q=lerp(.05,u1,u),r=q*4.2*.38*1.05*1.12,w=.34*(1-f*.86*q)*p*(1+.25*Math.sin(u*14-t*6)*(1-f));return{x:0,y:y+q*3.95*1.12,z:0,th:0,ro:r,ri:Math.max(.001,r-w)}},30)}
  show(G.mb,0,0,0);sweep(G.mb.geometry,[HALF],u=>{const q=top*u;return{x:0,y:y+.06+q*3.95*1.12,z:0,th:0,ro:Math.max(.02,q*4.2*.38*1.07*1.12),ri:.001}},14);
  for(let i=0;i<70*f;i++){const q=(t*.7+rv(i))%1,h=lerp(.9,top,q),a=Math.PI*(1+.1+.8*rv(i+9)),r=h*4.2*.38*.9*1.12;gl(Math.cos(a)*r,y+h*3.95*1.12,-Math.abs(Math.sin(a)*r)+.1,.13,.9*Math.sin(q*3.1),[2.4,1.7,.5])}
  if(t<c[1]+.3){const g=show(G.jug,1.6,y+5.6,.2,1.1);g.rotation.z=1.7;jet([V(.4,y+6.2,.1),V(.1,y+5.4,.1),V(0,y+3,.1),V(0,y+.8,.1)],.13)}
  if(t>c[3]){cross(0,y+3.1,1.4,1.1,ss(c[3],c[3]+.15,t));ringL(t,0,y+1.0,1.2,.95,HOT,40)}
  camera((t-S)/(E-S),[[0,[2.6,6.8,14],[0,4.2,0],46],[1,[-1.2,4.8,12.6],[0,3.9,0],45]]);const j=t>c[3];two(t,j?'shrug':'direct',j?'panic':'point',{a:{face:j?'sad':'smile'},b:{face:j?'shock':'smile'}})},
flat(t,S,E,c){const b=c[3]-.03,k=ss(c[2]-.25,b,t),y=CY0-.2;if(t<b)sh('A',0,y+.05*Math.sin(t*60)*k,0,1,{f:flat(k*.75),rx:.95});else{shards(t,b,0,y,0,80,1.25);spark(t,b,0,y,.6,110,62,{c:GOLD,sp:8})}
  put(1,V(-2.2,FY,.9),1.1,t<b?'pull':'faint',t,{s:1.9,face:t<b?'smile':'shock'});put(3,V(2.2,FY,.9),-1.1,t<b?'pull':'faint',t,{s:1.9,face:t<b?'smile':'shock'});
  camera((t-S)/(E-S),[[0,[-1.8,6.2,14],[0,3.8,0],46],[1,[2.6,5.0,12.8],[0,3.6,0],46]]);shake(t,b,.3)},
soft(t,S,E,c){const b=c[2]-.05,k=ss(b,c[3]+.25,t),wob=Math.sin(t*16)*.12*(t>b?1:0)*(1-k*.4),x0=0,y0=FY+1.0;
  const f=(x,z,o)=>{const rho=Math.hypot(x,z),ph=Math.atan2(x,z);const p=coneP(rho,ph,SA,-o);const h=p[1]/3.9,a=k*2.1*ss(.25,1,h)+wob*h;const X=p[0]*(1+.25*k*h),yy=p[1];const cy=yy-1.2;return h<.3?[X,yy,p[2]]:[X*Math.cos(a)+cy*Math.sin(a),1.2+cy*Math.cos(a)-X*Math.sin(a),p[2]]};
  sh('S',x0,y0,0,SA,{f,ry:0});const fall=t>c[3]-.05,uf=Math.max(0,t-c[3]+.05);const ang=k*2.1;let ix=(2.9)*Math.sin(ang),iy=y0+1.2+2.9*Math.cos(ang);if(t<b)iy+=land(t,b,6);if(fall){iy=Math.max(FY+.75,iy-9*uf*uf);ix+=.5*uf}scoop('i0',ix,iy,.1,1.4*(fall&&iy<FY+.8?1.1:1),fall&&iy<FY+.8?.7:1);if(fall&&iy<FY+.8){show(G.puddle,ix,FY+.04,.2).scale.set(2.2*ss(0,.7,uf),1,1.8*ss(0,.7,uf));spark(t,c[3]+.3,ix,FY+.6,.8,60,63,{c:[2.4,1,1.5]})}
  camera((t-S)/(E-S),[[0,[-2.4,5.6,13.6],[.2,3.6,0],46],[1,[1.8,5.0,14.4],[.7,3.2,0],46]]);const j=t>c[2];two(t,j?'panic':'direct',j?'shrug':'akimbo',{a:{face:j?'shock':'smile'},b:{face:j?'sad':'smile'}});shake(t,c[3]+.3,.15)},
hot(t,S,E,c){const lift=ss(S+.1,c[1]+.1,t),d=ss(c[1]-.1,c[2]+.2,t),y=lerp(FY+2.2,CY0+1.2,lift);show(G.iron,0,FY+1.65,-1.6,.95);G.lid.rotation.x=-1.35;const sw=Math.sin(t*5)*.12;
  sh('H',0,y,lerp(-1.6,.4,lift),1,{f:(x,z,o)=>{const X=x,a=Math.abs(X),L=.75;const q=Math.max(0,a-L);const b=d*1.45,bend=q>0?b*ss(0,.5,q):0;return[Math.sign(X)*(Math.min(a,L)+q*Math.cos(bend))+sw*q*d,o-q*Math.sin(bend)-.25*d*Math.sin(z*1.6)*q*.3,(z-2.1)*(1-.05*d)]},rx:.35});
  steam(t,0,y-.3,.4,50,1.9,3,.17,20);for(let i=0;i<30;i++)gl((rv(i)-.5)*3.6,y-.4+((t*.8+rv(i+9))%1)*1.4,1.4*rv(i+7),.07,.7,[4,1.4,.3]);show(G.core,0,0,0).visible=false;
  put(1,V(-1.0,FY,1.4),.3,'carry',t,{s:1.6,face:t>c[3]?'shock':'joy'});put(3,V(1.0,FY,1.4),-.3,'carry',t,{s:1.6,face:'joy'});if(t>c[3])ringL(t,0,y-.8,1.8,2.7,GOLD,60);
  camera((t-S)/(E-S),[[0,[2.4,7.0,12.0],[0,4.2,0],46],[1,[-1.6,6.0,11],[0,4.8,0],46]])},
burn(t,S,E,c){const b=c[2]-.05,u=Math.max(0,t-b),k=ss(S+.1,b,t)*.5;const y=FY+3.0+(t>b?3.2*Math.sin(Math.min(1,u*1.1)*3.14):0);sh('H',0,Math.max(FY+.3,y),.2,lerp(1,.62,k),{ry:3.14+u*3,rx:.4+u*2});steam(t,0,y,.4,40,1.6,3,.18,30);
  const jump=t>b?Math.abs(Math.sin(u*6.5))*1.5*Math.exp(-u*.5):0;put(1,V(-1.7-.3*u,FY+jump,1.6),.9+u*4,t>b?'panic':'crank',t,{s:1.7,face:t>b?'shock':'smile'});put(3,V(1.7+.3*u,FY+(t>b?Math.abs(Math.sin(u*6.5+1.3))*1.4:0),1.6),-.9-u*4,t>b?'panic':'crank',t,{s:1.7,face:t>b?'shock':'smile'});
  if(t>b)for(const s of[-1,1])for(let i=0;i<24;i++){const q=(t*1.3+rv(i))%1;gl(s*(1.7+.3*u)+(rv(i+3)-.5)*1.2,FY+2.2+jump+q*1.6,2,.14*(1-q),.9,[4,1.3,.3])}spark(t,b,0,FY+3,1.2,110,64,{c:[4,1.4,.3],sp:7});
  camera((t-S)/(E-S),[[0,[-2.6,5.4,13.4],[0,3.4,0],46],[1,[1.6,4.4,13],[0,3.4,0],46]]);shake(t,b,.2)},
slow(t,S,E,c){const cr=c[2]+.1,b=c[2]+.12,k=ss(c[1]+.1,b,t);if(t<b)sh('A',0,FY+3.1,0,1,{f:flat(k*.6),rx:.7});else{shards(t,b,0,FY+3.1,.2,80,1);spark(t,b,0,FY+3.1,.8,80,65,{c:CY,sp:6})}if(t<b)for(let i=0;i<46;i++){const q=(t*.6+rv(i))%1;gl((rv(i+3)-.5)*4.6,FY+6-q*3.2,1.2*rv(i+7),.09,.9*Math.sin(q*3.1),[1.4,2.6,4])}
  const g=show(G.clk,1.75,FY+6.6,0,1.05);G.h1.rotation.z=-(t-S)*7;put(1,V(-1.9,FY,1.5),.7,t>b?'faint':'shrug',t,{s:1.6,face:t>b?'shock':'smile'});put(3,V(1.9,FY,1.5),-.7,t>b?'panic':'akimbo',t,{s:1.6,face:t>b?'shock':'smile'});
  camera((t-S)/(E-S),[[0,[2.4,5.8,14],[0,4.4,0],46],[1,[-1.8,5.4,13.6],[0,4.0,0],46]]);shake(t,b,.22)},
wrap(t,S,E,c){const w0=c[2]-.2,w1=c[3]+.25,k=ss(w0,w1,t),cm=ss(c[1]-.2,c[1]+.35,t);const y=lerp(FY+2.3,FY+1.7,cm);show(G.iron,0,FY+1.65,-2.4,.95);G.lid.rotation.x=-1.35;
  const spin=(t-w0)*9*(t>w0?1:0)*(1-ss(w1-.2,w1+.3,t)*.0);const sp=t<w1?Math.max(0,t-w0)*10:(w1-w0)*10;const co=show(G.core,0,y+.05+lerp(6,0,cm),.6);co.rotation.y=sp;sh('H',0,y,.6,lerp(1,SA,k),{ry:3.14+sp});
  if(k>0&&k<1)for(let i=0;i<60;i++){const a=t*14+i*.12,h=rv(i)*3.6;gl(Math.cos(a)*(h*.45+.6),y+h,.6+Math.sin(a)*(h*.45+.6),.1,.9*(1-i/60),GOLD)}spark(t,w1,0,y+2.4,1.4,120,66,{c:GOLD,sp:7});steam(t,0,y+1,.4,24,1.5,3,.12,40);
  camera((t-S)/(E-S),[[0,[-3.0,8.4,13],[0,3.6,0],46],[1,[2.2,5.8,13.2],[0,4.0,0],46]]);const j=t>w1;two(t,j?'cheer':'crank',j?'dance':'crank')},
cool(t,S,E,c){const o=ss(c[3]-.1,c[3]+.4,t),y=FY+1.8;cone(0,y,.4,swing(t,c[3]+.1,.1),{n:t<c[2]+.3?'H':'A',ry:2.6+(t-S)*.7});if(o<1)show(G.core,0,y+.05+7*o*o,.4).rotation.y=t;const w=1-ss(c[2]+.3,c[3],t);for(let i=0;i<90*w;i++){const q=(t*1.1+rv(i))%1;gl(lerp(-4,4,q),y+.4+rv(i+4)*4,.4+(rv(i+8)-.5)*3,.09,.8*Math.sin(q*3.1),[1.2,2.8,4])}
  for(let i=0;i<30;i++)if(t>c[3])gl((rv(i)-.5)*3,y+rv(i+3)*4,1.8,.09,Math.abs(Math.sin(t*5+i)),GOLD);spark(t,c[3]+.1,0,y+2.4,1.5,120,67,{c:GOLD,sp:7});
  camera((t-S)/(E-S),[[0,[2.6,4.4,12.6],[0,4.0,0],46],[1,[-2.0,5.2,13.4],[0,4.1,0],46]]);const j=t>c[3];two(t,j?'cheer':'point',j?'dance':'akimbo')},
reveal(t,S,E,c){const a=c[2]-.06;if(t<a){sh('A',0,CY0-.6,0,1,{f:flat(.35*ss(c[1]-.1,c[1]+.4,t)*(1+.1*Math.sin(t*30))),rx:1.05});if(t>c[1]+.35)cross(0,CY0-.3,2.4,1.9,ss(c[1]+.35,c[1]+.5,t));camera((t-S)/(a-S),[[0,[-2.2,5.8,13.6],[0,4,0],45],[1,[-.4,5.4,12.6],[0,4,0],45]]);two(t,'shrug','shrug',{a:{face:'sad'},b:{face:'sad'}})}
  else{const k=ss(a,a+.45,t),cl=ss(a+.75,a+1.2,t),y=FY+1.7;sh(cl>.5?'A':'H',0,y,.6,lerp(1,SA,k),{ry:3.14+k*4,s:swing(t,a+1.0,.12)});if(cl<1)show(G.core,0,y+.05+7*ss(a+.9,a+1.4,t),.6).rotation.y=t*4;spark(t,a+.05,0,y+2,1.4,150,68,{c:GOLD,sp:8});for(let i=0;i<80;i++){const q=(t*1.2+rv(i))%1;gl(lerp(-4,4,q),y+rv(i+4)*4.4,2-rv(i+8)*2,.10,.85*Math.sin(q*3.1)*ss(a+.5,a+.8,t),[1.2,2.8,4])}ringL(t,0,y+2.3,0,3.3,GOLD,80);
   camera((t-a)/(E-a),[[0,[2.6,7.6,12.4],[0,3.6,0],46],[1,[-1.2,5.4,13.6],[0,4,0],46]]);shake(t,a+.05,.18);two(t,'cheer','dance')}},
drip(t,S,E,c){const y=FY+3.2;cone(0,y,.4,.92,{ry:2.6});scoop('i0',0,y+3.75,.4,1.35);const d=t>c[1]-.05;if(t>c[1]-.1)ringL(t,0,y+.1,.9,.5,HOT,34,.9);if(d)for(let i=0;i<7;i++){const T=.42,p=((t-c[2]+3)/T+i*.14)%1;const yy=y-.05-p*p*(y-FY);gl(.0+.04*Math.sin(i),yy,.45,.2,.95,[2.2,.85,1.35]);if(p>.9)burst(t,t-.02,0,FY+.2,.6,5,70+i,{c:[2.2,.9,1.4],life:.3,sp:2,up:2})}
  const g=ss(c[2],E+.2,t);if(g>0)show(G.puddle,0,FY+.04,.6).scale.set(1.7*g,1,1.4*g);
  camera((t-S)/(E-S),[[0,[2.4,6.2,14.6],[0,4.6,0],46],[1,[-1.6,3.8,12.6],[0,3.9,0],46]]);const j=t>c[2];two(t,j?'panic':'cheer',j?'shrug':'point',{a:{face:j?'shock':'joy'},b:{face:j?'sad':'smile'}})},
choco(t,S,E,c){const y=FY+1.5,s=1.15;lined(G.half,y,s,.93,1.0,.0,.93,HALF);const f=ss(c[2]-.35,c[3]+.1,t),pl=ss(c[3]-.2,c[3]+.4,t);if(f>.01)lined(G.chL,y,s,.84,.93,lerp(.92,.02,f),.92,HALF);if(f>.3)lined(G.tipC,y,s,0,.9,.0,.06+.12*pl,HALF);
  if(t<c[3]+.2&&t>S+.1)for(const x of[-.8,.8])for(let i=0;i<14;i++)gl(x+(rv(i)-.5)*.2,lerp(y+8,y+4.4,((t*2+i/14)%1)),.0,.17,.95,[.34,.13,.05]);
  if(t>c[3]){ringL(t,0,y+.35,1.2,.8,GOLD,44);spark(t,c[3]+.1,0,y+.4,1.2,80,71,{c:GOLD})}
  camera((t-S)/(E-S),[[0,[-2.6,7.0,14],[0,4.2,0],46],[1,[1.6,4.6,12.6],[0,3.7,0],45]]);const j=t>c[3];two(t,j?'cheer':'direct',j?'dance':'point')},
damp(t,S,E,c){const y=FY+1.5,s=1.15;lined(G.half,y,s,.93,1.0,0,.93,HALF);lined(G.chL,y,s,.84,.93,.02,.92,HALF);lined(G.halfI,y,s,0,.83,.14,.9,HALF);scoop('i0',0,y+4.65,-.1,1.55);for(let i=0;i<70;i++){const q=(t*.9+rv(i))%1,sd=i%2?1:-1,h=.25+.62*rv(i+3);const r=h*4.2*SA*s*.86;const hit=q<.5?q*2:1-(q-.5)*2*.7;gl(sd*r*hit,y+h*3.9*s+(q>.5?(q-.5)*.9:0),.12,.14,.95*Math.sin(q*3.14),[.8,2.4,4]);if(Math.abs(q-.5)<.07)gl(sd*r,y+h*3.9*s,.15,.26,.9,GOLD)}
  camera((t-S)/(E-S),[[0,[1.8,4.6,12.4],[0,3.9,0],45],[1,[-2.2,5.4,13],[0,4.0,0],46]]);two(t,t>c[2]?'cheer':'point',t>c[2]?'dance':'akimbo')},
scoop(t,S,E,c){const y=FY+1.1,T=[c[1]-.1,c[2]-.15,c[2]+.15];cone(0,y,.3,.86,{ry:2.6+.2*Math.sin(t*3)});['i0','i1','i2'].forEach((n,i)=>{if(t>T[i]-.35){const sq=t>T[i]?1-.14*Math.exp(-(t-T[i])*7)*Math.cos((t-T[i])*24):1;scoop(n,0,y+3.45+i*1.3+land(t,T[i],5),.3,1.32-.12*i,sq);spark(t,T[i],0,y+3.6+i*1.3,1.3,60,72+i,{c:[[2.6,1.2,1.8],[3,2.6,1.6],[1,2.6,1.6]][i],sp:6})}});
  camera((t-S)/(E-S),[[0,[-2.4,5.4,14],[0,4.4,0],46],[1,[2.0,5.6,15.4],[0,5.0,0],47]]);shake(t,T[2],.1);two(t,'cheer','dance')},
end(t,S,E,c){conf(t,S-.1);const y=FY+2.55+.1*Math.sin(t*4);cone(0,y,.2,.74,{ry:2.6+t});['i0','i1','i2'].forEach((n,i)=>scoop(n,0,y+2.95+i*1.12,.2,1.15-.1*i));ringL(t,0,y+3,-.6,3.3,GOLD,70,.7);put(0,V(-1.35,FY,1.3),.5,'carry',t,{s:1.4,face:'joy'});put(1,V(1.35,FY,1.3),-.5,'carry',t,{s:1.4,face:'joy'});put(2,V(-2.6,FY,2.8),.5,'cheer',t,{s:1.3});put(3,V(2.6,FY,2.8),-.5,'dance',t,{s:1.3});put(4,V(-.8,FY,3.6),.1,'dance',t,{s:1.25});put(5,V(.8,FY,3.6),-.1,'cheer',t,{s:1.25});
  camera((t-S)/(E-S),[[0,[-2.8,5.0,14.5],[0,4.0,0],47],[1,[2.6,6.2,15.6],[0,4.4,0],47]])},
gag(t,S,E,c){show(G.stall,0,FY,-1.2,.95);const n=Math.round(10*(1-ss(S+.1,c[2]-.2,t))),b=c[3]-.1;inst(G.pl,10,(o,i)=>{if(i>=n){const u=t-(S+.1+(10-i)*.08);if(u>.8)return false;o.position.set(1.6+u*7,FY+2.1+i*.13+u*3,-.8);o.scale.setScalar(.6);return}o.position.set(1.6,FY+2.0+i*.13,-.8);o.scale.setScalar(.6)});
  if(t>c[1]-.1&&t<b)scoop('i0',-.3,FY+2.7+.08*Math.sin(t*9),-.6,.75);if(t>=b){const y=FY+2.1;cone(-.3,y,-.2,.52*swing(t,b,.2),{ry:2.6});scoop('i0',-.3,y+2.15,-.2,.76);spark(t,b,-.3,y+1.6,.6,90,75,{c:GOLD});ringL(t,-.3,y+1.4,.4,1.7,GOLD,50)}
  const j=t>b;put(1,V(-1.9,FY,1.5),.5,j?'cheer':t>c[2]?'panic':'direct',t,{s:1.5,face:j?'joy':t>c[2]?'shock':'smile'});put(2,V(2.0,FY,1.7),-.5,j?'dance':'shrug',t,{s:1.45,face:j?'joy':'sad'});
  camera((t-S)/(E-S),[[0,[2.4,5.4,14.6],[0,3.9,0],46],[1,[-1.4,4.8,13],[0,3.7,0],46]])},
};
for(const k in SH){const f=SH[k];SH[k]=(t,S,E,c)=>{if(k=='gag')U.uDusk.value=.5;return f(t,S,E,c)}}
=====MIX=====
c=C['hook'];put(sfx,clank(320,.3,.5),S['hook']+.25,db(-7));hiss(S['hook']+.05,c[1]+.3,-11);wh(c[1]-.1,-7);pop(c[2]+.05,-6);squish(c[3],-3,.35);put(sfx,shimmer(),c[3]+.05,db(-6))
c=C['mold'];water(S['mold']+.05,c[1]+.4,-13);squish(c[2]-.1,-5,.5);bubs(c[2],E['mold'],-12,14);squish(c[3],-4,.5);sad(c[3]+.1)
c=C['flat'];b=c[3]-.03;rub(c[2]-.2,b,-9);crunch(b,0);glass(b,-9);crunch(b+.12,-4)
c=C['soft'];squish(c[2]-.05,-5,.5);sprg(c[2]+.1,-7,150);squish(c[3]+.28,-1,.5);sad(c[3]+.4)
c=C['hot'];hiss(S['hot']+.05,E['hot'],-10);wh(c[1]-.1,-9);sprg(c[2],-6,170);sprg(c[3],-9,210)
c=C['burn'];b=c[2]-.05;hiss(S['burn']+.05,E['burn'],-9);pop(b,-3)
for i in range(4):sprg(b+.05+i*.42,-5,240+30*i)
c=C['slow'];
for i in range(8):tick(S['slow']+.15+i*.22,900+(i%2)*200,-8)
b=c[2]+.12;crunch(b,-1);glass(b,-10);sad(b+.25)
c=C['wrap'];wh(c[1]-.1,-7);put(sfx,wood(150),c[1]+.3,db(-3));motor(c[2]-.2,c[3]+.25,-12,110,240);wh(c[2],-6);wh(c[2]+.3,-6);put(sfx,shimmer(),c[3]+.25,db(-4));pop(c[3]+.25,-6)
c=C['cool'];hiss(S['cool']+.05,c[2]+.4,-13);crunch(c[2]+.3,-9);crunch(c[3]-.05,-6);wh(c[3],-7);put(sfx,shimmer(),c[3]+.1,db(-5))
c=C['reveal'];crunch(c[1]+.35,-3);bell(c[1]+.4,220,-10);t=c[2]-.06;wh(t,-3);boom(t+.05,-4);put(sfx,shimmer(),t+.1,db(-3));hiss(t+.5,t+1.1,-11);crunch(t+.9,-7);pop(t+1.0,-5)
c=C['drip'];squish(S['drip']+.1,-8,.3)
for i in range(6):pop(c[1]+.1+i*.3,-8);splash(c[1]+.2+i*.3,-15,.2)
sad(c[2]+.4)
c=C['choco'];water(c[1]-.3,c[3],-11);squish(c[2],-6,.5);pop(c[3]+.1,-4);put(sfx,shimmer(),c[3]+.1,db(-6))
c=C['damp'];
for i in range(9):pop(S['damp']+.2+i*.27,-10);tick(S['damp']+.2+i*.27,1100+60*i,-12)
c=C['scoop']
for i,x in enumerate((c[1]-.1,c[2]-.15,c[2]+.15)):squish(x,-3,.35);pop(x,-6)
put(sfx,shimmer(),c[2]+.2,db(-6))
cheer();put(sfx,shimmer(),S['end']+.1,db(-9))
c=C['gag']
for i in range(10):put(sfx,clank(900+30*i,.1,.3),S['gag']+.15+i*.08,db(-13))
sprg(c[2],-9,170);wh(c[3]-.15,-7);pop(c[3]-.1,-3);put(sfx,shimmer(),c[3]-.05,db(-6))
SEG=(('mold','soft'),('burn','slow'),('drip','drip'))
CUT=((C['reveal'][2]-.30,C['reveal'][2]-.08),(C['gag'][3]-.35,C['gag'][3]-.12))
=====END=====
