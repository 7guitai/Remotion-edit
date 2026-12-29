=====BUILD=====
const fluteG=()=>{const g=new THREE.CylinderGeometry(1,1,1,20,24);g.translate(0,.5,0);const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),r=Math.hypot(x,z);if(r>.01){const a=Math.atan2(z,x),k=1-.32*Math.pow(.5+.5*Math.cos(2*(a-y*10)),2);p.setXYZ(i,x*k,y,z*k)}}g.computeVertexNormals();return g};
function buildMac(scene){place(scene,'factory');
 const st=phy(0xdfe6ee,.16,'stl',{metalness:.55,clearcoat:1,clearcoatRoughness:.08});
 const bitM=phy(0xe0a63c,.25,'bit',{metalness:.6});
 const yel=phy(0xffc21e,.35,'yl'),blk=phy(0x2a2f38,.4,'bk'),red=phy(0xe5301f,.3,'rd'),cyan=phy(0x2fc4e8,.25,'cy',{clearcoat:1});
 // sweep tubes (geometry rebuilt in main)
 for(let i=0;i<4;i++)G['tb'+i]=mm(new THREE.BufferGeometry(),st,scene);
 G.tbH=mm(new THREE.BufferGeometry(),phy(0xff7a30,.3,'hot',{emissive:new THREE.Color(1,.28,.05),emissiveIntensity:1.2}),scene);
 G.wIn=mm(new THREE.BufferGeometry(),wmat('cw',0x2f7dff,.75),scene);
 G.sheet=mm(new THREE.BufferGeometry(),st,scene);
 // solid rod, axis x, unit length/radius
 {const g=new THREE.CylinderGeometry(1,1,1,48);g.rotateZ(Math.PI/2);G.bar=mm(g,st,scene)}
 // power drill: tip at origin, bit along +y
 const fg=fluteG();
 {const g=G.dr=grp(scene);const b=G.bit=new THREE.Group();g.add(b);
  const tg=new THREE.ConeGeometry(1,.6,24);tg.rotateX(Math.PI);tg.translate(0,.3,0);mm(tg,bitM,b);
  G.flu=mm(fg,bitM,b);G.flu.position.y=.6;G.flu.scale.y=3.4;
  const ch=mm(new THREE.CylinderGeometry(.32,.42,.8,28),blk,g);ch.position.y=4.3;
  const bo=mm(new THREE.CapsuleGeometry(.6,1.5,8,24),yel,g);bo.position.y=5.6;
  const gr=new THREE.CapsuleGeometry(.32,1.3,8,20);gr.rotateZ(Math.PI/2);const gm=mm(gr,blk,g);gm.position.set(1.0,6.0,0);
  const bt=mm(new THREE.CylinderGeometry(.62,.62,.5,24),blk,g);bt.position.y=6.6}
 G.drK=mm(fg,bitM,scene);
 G.frag=new THREE.InstancedMesh(fg,bitM,150);G.frag.castShadow=G.frag.receiveShadow=true;G.frag.frustumCulled=false;scene.add(G.frag);
 // round die with a hole, axis x, hole radius .55
 {const g=G.die=grp(scene);const s=new THREE.Shape();s.absarc(0,0,1.7,0,Math.PI*2,false);const h=new THREE.Path();h.absarc(0,0,.55,0,Math.PI*2,true);s.holes.push(h);
  const e=new THREE.ExtrudeGeometry(s,{depth:.7,bevelEnabled:true,bevelSize:.1,bevelThickness:.1,bevelSegments:3,curveSegments:48});e.rotateY(Math.PI/2);e.translate(-.35,0,0);mm(e,red,g);
  const l=mm(new THREE.BoxGeometry(.9,1,1.6),blk,g);l.scale.y=1;l.position.set(0,-2.2,0);G.dieLeg=l}
 // furnace (tunnel along x, open front)
 {const g=G.furn=grp(scene);const br=std('Bricks076A');const B=(w,h,d,x,y,z,m=br)=>{const q=mm(boxUV(new THREE.BoxGeometry(w,h,d),.4),m,g);q.position.set(x,y,z);return q};
  B(6.2,2.5,3,0,1.25,-.2);B(6.2,1.3,3,0,5.55,-.2);B(6.2,2.5,.5,0,3.65,-1.45);B(1.2,1.6,1.2,2,7,-.6);
  const p=new THREE.Mesh(new THREE.PlaneGeometry(6,2.4),glow(3,1,.25));p.position.set(0,3.65,-1.18);g.add(p);G.furnGlow=p}
 // grinding wheel facing camera
 {const g=G.wh=grp(scene);const s=G.whS=new THREE.Group();g.add(s);const c=new THREE.CylinderGeometry(2.2,2.2,.8,64);c.rotateX(Math.PI/2);mm(c,std('Rock030',{color:0xffffff}),s);
  for(let i=0;i<4;i++){const q=mm(new THREE.BoxGeometry(.28,1.8,.1),i%2?red:yel,s);q.rotation.z=i*Math.PI/2;q.position.set(Math.sin(i*Math.PI/2)*-.9,Math.cos(i*Math.PI/2)*.9,.42)}
  const hb=new THREE.CylinderGeometry(.45,.45,1,32);hb.rotateX(Math.PI/2);mm(hb,blk,s);
  const st2=mm(new THREE.BoxGeometry(1.4,3,1.4),blk,g);st2.position.set(0,-2.6,-1)}
 // rubber skin pad, left face at local x=-.6
 {const g=new THREE.BoxGeometry(1.2,3.2,2.6,2,32,26);g.userData.o=g.attributes.position.array.slice();G.pad=mm(g,phy(0xffb59a,.6,'pad',{clearcoat:.2}),scene)}
 // needle body: open cylinder y 0..1 (bevel by vertex move in main)
 {const g=new THREE.CylinderGeometry(1,1,1,40,1,true);g.translate(0,.5,0);g.userData.o=g.attributes.position.array.slice();G.tip=mm(g,st,scene)}
 {const l=lathe([[.08,0],[.22,0],[.3,.4],[.45,.9],[.45,1.4],[.55,1.5],[.55,1.6],[.08,1.6]],40);l.rotateZ(Math.PI/2);G.hub=mm(l,cyan,scene)}
 // cup of juice
 {const g=G.cup=grp(scene);mm(new THREE.CylinderGeometry(.9,.72,2.3,40,1,true),glassMat('cup'),g).position.y=1.15;const j=new THREE.CylinderGeometry(.84,.7,1,40);j.translate(0,.5,0);G.juice=mm(j,phy(0xff9a1e,.2,'ju',{clearcoat:1}),g);G.juice.position.y=.05}
 G.pool=mm(new THREE.CylinderGeometry(1,1,.04,48),wmat('pl',0x2f7dff,.8),scene);
 for(const k of['rp0','rp1'])G[k]=mm(new THREE.CylinderGeometry(1,1,1,12),phy(0xc8913f,.8,'rope'),scene);
 // welding torch, flame tip at origin, handle up-back
 {const g=G.torch=grp(scene);const n=new THREE.CylinderGeometry(.12,.22,1.2,20);n.translate(0,.6,0);mm(n,phy(0xb87333,.3,'cu',{metalness:.6}),g);const h=mm(new THREE.CylinderGeometry(.3,.3,2.2,20),red,g);h.position.y=2.2}
 // ruler
 G.dim=grp(scene);{const m=new THREE.MeshBasicMaterial({color:0xff4a2a});const add=(a,b)=>{const c=new THREE.Mesh(new THREE.BoxGeometry(...a),m);c.position.set(...b);G.dim.add(c)};add([.04,2,.04],[0,0,0]);add([.3,.05,.05],[0,-1,0]);add([.3,.05,.05],[0,1,0])}
 // word sign
 {const t=paint(1024,400,(g,w,h)=>{g.fillStyle='#fff8e6';g.beginPath();g.roundRect(12,12,w-24,h-24,60);g.fill();g.lineWidth=16;g.strokeStyle='#2a2f38';g.stroke();g.fillStyle='#2a2f38';g.font='900 250px NS';g.textAlign='center';g.textBaseline='middle';g.fillText('穴あけ',w/2,h/2+10)});
  G.wd=mm(new THREE.PlaneGeometry(4.4,1.72),new THREE.MeshBasicMaterial({map:t,transparent:true}),scene)}
}
=====MAIN=====
const FULL=BB.FULL||[0,Math.PI*2];
const CT=FY+3.6,R2=Math.PI/2,TAU=Math.PI*2;
const num=(f,u)=>typeof f=='function'?f(u):f;
// tube along x: rf radius (number|fn u), y (number|fn u), o.w inner/outer, o.sec section (array|fn u)
const TB=(m,x0,x1,y,rf,o={})=>{show(m,0,0,0,1);const w=o.w??.82,z=o.z||0;sweep(m.geometry,[o.sec||FULL],u=>{const ro=Math.max(.012,num(rf,u));return{x:lerp(x0,x1,u),y:num(y,u),z,th:R2,ro,ri:ro*w}},o.ns||44);return m};
const bar=(x0,x1,y,r,z=0)=>{const g=show(G.bar,(x0+x1)/2,y,z,1);g.scale.set(Math.max(.01,x1-x0),r,r);return g};
const drl=(x,y,z,rz,r,s=.7,spin=0,fl=3.4)=>{const g=show(G.dr,x,y,z,s);g.rotation.z=rz;G.bit.scale.set(r,1,r);G.bit.rotation.y=spin;G.flu.scale.y=fl;return g};
const ringX=(t,x,y,z,r,c=GOLD,n=50,a=.95)=>{for(let i=0;i<n;i++){const q=i/n*TAU+t*2;gl(x,y+Math.cos(q)*r,z+Math.sin(q)*r,.085,a,c)}};
// sheet bending into a tube: k 0 flat .. 1 closed
const curl=(k,x0,x1,R,cy,z=0)=>{const m=G.sheet;show(m,0,0,0,1);const nu=24,nv=48,W=TAU*R*.985,A=Math.max(.001,k*TAU*.985),r=W/A,g=m.geometry,p=[];
 for(let j=0;j<=nv;j++){const s=(j/nv-.5)*W,ph=s/r,y=cy-R+r*(1-Math.cos(ph)),zz=z+r*Math.sin(ph);for(let i=0;i<=nu;i++)p.push(lerp(x0,x1,i/nu),y,zz)}
 if(!g.index){const ix=[];for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i;ix.push(a,a+1,a+nu+1,a+1,a+nu+2,a+nu+1)}g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(ix)}else{g.attributes.position.array.set(p);g.attributes.position.needsUpdate=true}g.computeVertexNormals();return m};
// needle body from x0 to x0+len, b 0 flat .. 1 sharp bevel
const ndl=(x0,len,y,r,b,z=0)=>{const m=show(G.tip,x0,y,z,1);m.rotation.z=-R2;m.scale.set(r,len,r);const g=m.geometry,o=g.userData.o,p=g.attributes.position,bb=Math.min(.9,b*4.5*r/len);for(let i=0;i<p.count;i++){const yy=o[i*3+1];p.setY(i,yy>.5?1-bb*(1-o[i*3])*.5:yy)}p.needsUpdate=true;g.computeVertexNormals();return m};
const pad=(x,y,z,d,dy=0)=>{const m=show(G.pad,x,y,z,1),g=m.geometry,o=g.userData.o,p=g.attributes.position;for(let i=0;i<p.count;i++){const ox=o[i*3],oy=o[i*3+1],oz=o[i*3+2];p.setX(i,ox<-.5?ox+d*Math.exp(-((oy-dy)**2+oz*oz)/.35):ox)}p.needsUpdate=true;g.computeVertexNormals();return m};
const die=(x,y,s=1)=>{const g=show(G.die,x,y,0,s);G.dieLeg.scale.y=Math.max(.2,(y-FY-1.7*s)/s);G.dieLeg.position.y=-1.7-G.dieLeg.scale.y/2;return g};
const rope=(m,a,b)=>rod(m,a,b,.06);
const SH={
 hook(t,S,E,c){const by=CT-.4+.12*Math.sin(t*3),x1=1.2;const sw=t>c[3]?swing(t,c[3],.1):1;bar(-2.6,x1,by,.42*sw);
  const a=ss(c[1]-.45,c[1]+.05,t),bk=ss(c[2],c[2]+.4,t),tx=lerp(3.4,x1+.05,a)+bk*1.4+(t>c[1]&&t<c[2]?.04*Math.sin(t*60):0);drl(tx,by+.05*Math.sin(t*5),.1,-R2+.08*Math.sin(t*2),.12,.6,t*30*(t>c[1]-.45),2.6);
  for(let j=0;j<6;j++)spark(t,c[1]+j*.12,x1,by,.4,14,800+j,{life:.35,c:GOLD});
  if(t>c[2])ringX(t,x1+.02,by,0,.5*sw,CY,40,ss(c[2],c[2]+.2,t));spark(t,c[3],x1,by,.5,110,806,{sp:7,c:GOLD});
  put(1,V(-1.3,FY,1.2),.35,'carry',t,{s:1.5,face:t>c[2]?'joy':'smile'});put(3,V(2.5,FY,2.3),-.6,t>c[3]?'cheer':'direct',t,{s:1.35,face:'smile'});
  camera((t-S)/(E-S),[[0,[-1.2,4.6,12],[0,3.6,0],45],[.6,[.4,4.9,11.4],[.2,3.7,0],45],[1,[1.6,5.1,12.6],[0,3.7,0],46]])},
 drill(t,S,E,c){const b=c[3]-.05;bar(-3,1,CT,.7);const br=t>b,u=t-b;
  const tx=lerp(3.2,1.02,ss(S+.1,c[1]+.15,t))-.28*ss(c[1]+.15,b,t)+(br?.7*eOut(clamp(u/.4)):0);const bend=ss(c[2],b,t);
  drl(tx,CT,0,-R2+(br?0:.05*Math.sin(t*47)*bend),.1,.8,t*(br?8:26),br?1.3:3.4);
  if(!br)for(let j=0;j<10;j++)spark(t,c[1]+.1+j*.12,1.02,CT,.3,10,810+j,{life:.3,c:GOLD,sp:3});
  else{const g=show(G.drK,1.4+1.6*u,CT+.5+4.2*u-4.9*u*u*1.2,.4+u,1);g.scale.set(.08,1.6,.08);g.rotation.set(u*8,0,R2+u*15)}
  spark(t,b,1.3,CT,.4,100,820,{c:GOLD,sp:6});
  camera((t-S)/(E-S),[[0,[2.8,4.7,10],[.8,CT,0],44],[1,[1.4,4.3,9],[1.1,CT,0],42]]);shake(t,b,.22);
  two(t,br?'panic':'point',br?'shrug':'crank',{a:br?{face:'shock'}:{},b:br?{face:'sad'}:{}})},
 straw(t,S,E,c){const p2=t>c[2]-.05;
  if(!p2){const y=CT-.6,a=ss(c[1]-.3,c[1]+.2,t),bk=ss(c[2]-.4,c[2]-.1,t);const x1=1.4;if(t<c[1]+.2)bar(-2.6,x1,y,.6);else TB(G.tb0,-2.6,x1,y,.6,{w:lerp(.2,.72,ss(c[1]+.2,c[2]-.4,t))});
   drl(lerp(3.6,x1-.2,a)+bk*1.6,y,.1,-R2,.45,.62,t*22,2.4);for(let j=0;j<8;j++)spark(t,c[1]+j*.1,x1,y,.6,16,830+j,{life:.35,c:GOLD});
   put(1,V(-1.6,FY,1.8),.6,'crank',t,{s:1.5})}
  else{const k=ss(c[2],E,t),mx=-1.3,my=FY+2.85,ex=2.3,ey=FY+1.1;show(G.cup,2.4,FY,0,1.2);G.juice.scale.y=lerp(2.1,.4,k);
   TB(G.tb0,mx,ex+.3,u=>lerp(my,ey-.15,u),.34,{w:.84});for(let i=0;i<34;i++){const q=(t*1.4+i/34)%1,x=lerp(ex,mx,q);gl(x,lerp(ey,my,(x-ex)/(mx-ex)),.05,.16,.9,[3,1.4,.2])}
   put(1,V(-1.75,FY,0),1.35,'bite',t,{s:1.8,face:t>c[3]?'shock':'joy'});spark(t,c[3],mx+.3,my,.3,60,838,{c:[3,1.4,.2]});if(t>c[3])cross(.5,CT,1.2,1.2,ss(c[3],c[3]+.2,t))}
  put(3,V(2.6,FY,2.6),-.5,t>c[3]?'shrug':'point',t,{s:1.35,face:t>c[3]?'sad':'smile'});
  camera((t-S)/(E-S),[[0,[-4.2,5,12.5],[0,3.2,0],46],[1,[-2.4,4.4,13],[0,3,0],45]])},
 roll(t,S,E,c){const k=ss(c[2]-.15,c[3]+.15,t),dy=land(t,c[1]-.05,6,.4);curl(k,-2.6,2.6,1.0,CT-.3+dy);
  spark(t,c[1]-.05,0,CT-1.3,0,60,840,{sp:6});
  if(k>0&&k<1)for(let i=0;i<24;i++){const a=k*Math.PI*.985;for(const s of[-1,1])gl(lerp(-2.6,2.6,rv(i)),CT-.3+Math.cos(Math.PI-a)*-1,s*Math.sin(a),.08,.8,GOLD)}
  if(t>c[3]+.15){ringX(t,2.62,CT-.3,0,1.05,GOLD,60,.9);ringX(t,-2.62,CT-.3,0,1.05,GOLD,60,.9)}spark(t,c[3]+.15,2.6,CT-.3,0,110,841,{c:GOLD,sp:7});
  camera((t-S)/(E-S),[[0,[1.2,6.6,13],[0,CT-.6,0],46],[.5,[5,5.6,10.5],[0,CT-.3,0],46],[1,[6.4,CT+1.0,8.6],[0,CT-.3,0],44]]);shake(t,c[3]+.15,.12);
  const j=k>.98;two(t,j?'cheer':'crank',j?'dance':'crank')},
 seam(t,S,E,c){const g=lerp(.03,.34,ss(c[1]-.1,c[1]+.25,t)),lk=ss(c[1],c[1]+.3,t),lv=1-.6*ss(c[2],E,t);
  TB(G.tb0,-2.6,2.6,CT,1,{w:.9,sec:[Math.PI+g,3*Math.PI-g]});TB(G.wIn,-2.5,2.5,CT-.86*(1-lv),.86*lv,{w:0,ns:8});
  if(t<c[2])jet([V(-3.8,CT+3.6,0),V(-3,CT+1.6,0),V(-2.3,CT+.3,0)],.16);
  for(let i=0;i<220;i++){const x=lerp(-2.4,2.4,rv(i)),p=(t*1.7+rv(i+50))%1;gl(x,lerp(CT-1,FY+.05,p),(rv(i+90)-.5)*.1,.09,.85*lk,[.6,1.4,3])}
  for(let i=0;i<50;i++)gl(lerp(-2.5,2.5,i/49),CT-1,0,.1,.6*ss(c[1]-.1,c[1]+.1,t),HOT);
  const rp=3.3*ss(c[1]+.1,E,t)+.01;show(G.pool,0,FY+.03,.3,1).scale.set(rp,1,rp*.5);spark(t,c[1],0,CT-1,.3,80,850,{c:[.8,1.6,3]});
  if(t>c[3])bub(t,0,FY+.1,FY+.8,.6,30,2.5,851);
  camera((t-S)/(E-S),[[0,[0,4.6,13.5],[0,3.2,0],46],[1,[-1.8,4.0,12.5],[0,2.8,0],45]]);
  const j=t>c[3];two(t,j?'panic':'point',j?'panic':'akimbo',{a:j?{face:'shock'}:{},b:j?{face:'shock'}:{}})},
 weld(t,S,E,c){const wp=ss(c[2]-.15,c[3]+.2,t),x=lerp(-2.6,2.6,wp),g=.2;
  TB(G.tb0,-2.6,2.6,CT,1,{w:.9,ns:60,sec:u=>{const q=u<wp?0:g;return[R2+q,R2+TAU-q]}});
  if(t>c[1]-.1&&t<c[2]-.15)for(let i=0;i<40;i++)gl(lerp(-2.6,2.6,(i/40+t*.6)%1),CT,1.02,.1,.8,CY);
  const tw=show(G.torch,x,CT+.1,1.15,.85);tw.rotation.x=R2*.62;tw.rotation.z=-.3;
  if(wp>0&&wp<1){gl(x,CT,1.1,.55,.9,[4,3.2,2]);for(let j=0;j<16;j++){const t0=c[2]-.15+j*.11;spark(t,t0,lerp(-2.6,2.6,ss(c[2]-.15,c[3]+.2,t0)),CT,1.1,12,860+j,{life:.45,sp:4})}}
  for(let i=0;i<50;i++){const xx=lerp(-2.6,x,i/49);gl(xx,CT,1.03,.13,.85*Math.exp(-(x-xx)*1.2)*(wp<1),HOT)}
  if(t>c[3]+.25){for(let i=0;i<20;i++)gl(lerp(-2.6,2.6,(t*.9+i*.05)%1),CT+.55,.85,.07,.9,[3,3,3])}spark(t,c[3]+.2,2.6,CT,1,90,880,{c:GOLD,sp:6});
  camera((t-S)/(E-S),[[0,[x*.6-1,5.6,11.5],[x*.7,CT,0],45],[1,[x*.6+.6,5.2,11],[x*.7,CT,0],44]]);
  const j=t>c[3]+.2;two(t,j?'cheer':'crank',j?'dance':'point')},
 fat(t,S,E,c){const h=land(t,c[1],6,.35),sw=t>c[3]?swing(t,c[3],.16):1,ty=FY+2.4+h;TB(G.tb0,-.2,2.8,ty,.95*sw,{w:.82});spark(t,c[1],1.3,FY+1.4,.5,70,890);
  const d=ss(c[2]-.1,c[2]+.2,t);if(d>0){show(G.dim,3.0,ty,.2,1).scale.set(1,.95*d,1);ringL(t,-1.55,FY+2.4,.6,.55,CY,40,d)}
  if(t>c[3])cross(1.3,ty,1.3,1.4,ss(c[3],c[3]+.15,t));
  put(1,V(-1.7,FY,.6),.5,t>c[2]?'shrug':'point',t,{s:1.8,face:t>c[3]?'sad':'smile'});at(3,3.9,2.6,-.5,t>c[3]?'shrug':'akimbo',t,{face:t>c[3]?'shock':'smile'});
  camera((t-S)/(E-S),[[0,[-2.6,4.8,13],[0,3,0],46],[1,[1.6,5.2,13.5],[.2,3.2,0],46]]);shake(t,c[1],.2)},
 draw(t,S,E,c){const a=2.2*(1-ss(S,c[1]+.3,t)),p=.5*ss(c[2]-.1,c[3]-.05,t)+1.1*eOut(ss(c[3]-.05,c[3]+.35,t));const xl=-3.2+p*.45-a,xr=.3+p*1.3-a*(t<c[1]+.3);
  die(0,CT,1);TB(G.tb0,xl,xr,CT,u=>{const x=lerp(xl,xr,u);return x<-.3?.8:x>.1?.45:lerp(.8,.45,(x+.3)/.4)},{w:.8,ns:64});
  const h1=V(xr+1.0,FY+1.5,.6),h2=V(xr+2.0,FY+1.5,1.0);rope(G.rp0,V(xr,CT,0),h1);rope(G.rp1,h1,h2);
  const lean=t>c[3]?.25:0;put(1,V(xr+1.2+lean,FY,.6),-1.3,'tug',t,{s:1.35,face:t>c[3]?'joy':'sad'});put(3,V(xr+2.2+lean,FY,1.0),-1.3,'tug',t,{s:1.35});
  if(t>c[1]-.1&&t<c[2])ringX(t,-.4,CT,0,.95,CY,50,.8);spark(t,c[3]-.05,.4,CT,.4,100,900,{sp:6});
  for(let j=0;j<8;j++)spark(t,c[2]+j*.12,.4,CT,.2,10,901+j,{life:.35,sp:3});
  camera((t-S)/(E-S),[[0,[-1.2,5.4,16],[1.0,3.2,0],46],[1,[2.6,5,15.5],[1.4,3.1,0],46]]);shake(t,c[3],.25)},
 thin(t,S,E,c){const st=eOut(ss(S+.1,c[3]+.3,t)),xr=1.9+9*st,ph=ss(c[1]-.1,c[1]+.3,t);die(0,CT,1);
  TB(G.tb0,-2.4,xr,u=>{const x=lerp(-2.4,xr,u);return x<0?CT:CT+.22*ph*Math.sin(x*1.4-t*9)*Math.min(1,x/2)*(1-ss(c[3],E,t)*.7)},u=>{const x=lerp(-2.4,xr,u);return x<-.3?.8:x<.1?lerp(.8,.45,(x+.3)/.4):lerp(.45,.2,clamp(x/(xr+.01)))*(1+.05*Math.sin(t*20))},{w:.78,ns:90});
  const h1=V(xr+1.0,FY+1.5,.6);rope(G.rp0,V(xr,CT,0),h1);put(1,V(xr+1.2,FY,.6),-1.3,t>c[3]?'cheer':'run',t,{s:1.35,face:'joy'});put(3,V(xr+2.3,FY,1.1),-1.3,t>c[2]?'run':'tug',t,{s:1.35});
  ringX(t,xr,CT,0,.4,GOLD,30,ph);spark(t,c[3],xr,CT,.3,90,910,{c:GOLD});
  camera((t-S)/(E-S),[[0,[.6,5,15],[1.2,CT-.5,0],46],[.5,[4.4,5.2,14.5],[4.6,CT-.5,0],46],[1,[9.6,5.4,14],[9.4,CT-.5,0],46]])},
 hard(t,S,E,c){const b=c[3]-.03,br=t>b,u=t-b;const jt=t<b?.04*Math.sin(t*70)*ss(c[1],c[2],t):0,xr=2.4+.5*ss(S,c[2],t)+jt,xc=1.0;die(-1,CT,.9);
  const rad=x=>x<-1.3?.7:x<-.9?lerp(.7,.4,(x+1.3)/.4):.4;
  if(!br)TB(G.tb0,-3,xr,CT,u=>rad(lerp(-3,xr,u)),{w:.78,ns:60});
  else{TB(G.tb0,-3,xc,CT,u=>rad(lerp(-3,xc,u)),{w:.78,ns:50});const dx=1.3*eOut(clamp(u/.5)),y=Math.max(FY+.45,CT-4.9*u*u*1.4);TB(G.tb1,xc+.15+dx,xr+dx,y,.4,{w:.78})}
  const cr=ss(c[2]-.1,c[2]+.3,t);if(cr>0&&!br)for(let i=0;i<28;i++){const q=i/27*Math.PI*2*cr;gl(xc+.08*Math.sin(i*2.3),CT+Math.cos(q)*.41,Math.sin(q)*.41,.08,.9,HOT)}
  spark(t,b,xc,CT,.3,120,920,{sp:7});
  const hx=br?xr+1.2+1.0*eOut(clamp(u/.4)):xr+1.0;if(!br)rope(G.rp0,V(xr,CT,0),V(hx,FY+1.5,.6));
  put(1,V(hx+.2,FY,.6),br?-1.0:-1.3,br?'faint':'tug',t,{s:1.35,face:br?'shock':'sad'});
  camera((t-S)/(E-S),[[0,[-2,5.6,14],[.4,3.2,0],46],[1,[1.8,4.8,13],[.8,3.0,0],45]]);shake(t,b,.3);
  const j=br;two(t,j?'panic':'point',j?'panic':'shrug',{a:j?{face:'shock'}:{},b:j?{face:'shock'}:{}})},
 anneal(t,S,E,c){show(G.furn,0,FY,-.4,1);const ty=FY+3.65,out=eOut(ss(c[2]-.1,c[2]+.35,t)),z=lerp(-.6,2.4,out),y=lerp(ty,ty-.8,out);
  const h=ss(c[1]-.2,c[2]-.1,t)*(1-ss(c[3],c[3]+.6,t));const sag=out*(.55+.25*Math.sin(t*7))*(1-.5*ss(c[3],E,t));
  const m=h>.08?G.tbH:G.tb0;if(h>.08)G.tbH.material.emissiveIntensity=.2+1.6*h;TB(m,-2.7,2.7,u=>y-sag*Math.sin(u*Math.PI),.42,{z,w:.8});
  G.furnGlow.material.color.setRGB(2+1.5*Math.sin(t*9)*.2,.8,.2);
  for(let i=0;i<90;i++){const p=(t*1.3+rv(i))%1;gl(lerp(-2.6,2.6,rv(i+40)),FY+2.6+p*1.6,-.9+rv(i+80)*1.6,.12+.2*(1-p),.8*(1-p),[4,1.2+p,.3])}
  if(h>.3)for(let i=0;i<30;i++)gl(lerp(-2.6,2.6,rv(i+200)),y-sag*Math.sin(rv(i+200)*Math.PI)+(rv(i+230)-.5)*.6,z+.45,.07,.7*h,HOT);
  spark(t,c[2]+.35,0,y-sag,z+.4,60,930,{c:HOT});steam(t,0,y,z,t>c[3]?40:0,1.6,2.5,.14,931);spark(t,c[3]+.5,2.7,y,z,70,932,{c:GOLD});
  camera((t-S)/(E-S),[[0,[-1.6,5.2,13],[0,3.6,0],45],[1,[1.2,4.6,13.5],[0,3.1,.8],46]]);
  const j=t>c[3];two(t,j?'cheer':'point',j?'dance':'crank')},
 repeat(t,S,E,c){const N=5,P=(c[3]-.1-S-.15)/N,f=(t-S-.15)/P,n=clamp(Math.floor(f),0,N-1),q=t>c[3]-.1?1:clamp(f-n);
  const r=k=>.7*Math.pow(.62,k);const fin=t>c[3]-.1,ra=fin?.06:r(n),rb=fin?.06:r(n+1),xd=lerp(2.6,-2.6,eOut(q));
  if(!fin)die(xd,CT,Math.max(.22,rb/.5));TB(G.tb0,-2.8,2.8,CT,u=>{const x=lerp(-2.8,2.8,u);return fin?.06:x>xd+.1?rb:x<xd-.25?ra:lerp(ra,rb,(x-xd+.25)/.35)},{w:.7,ns:70});
  for(let k=0;k<N;k++){spark(t,S+.15+k*P+.05,2.4,CT,.3,40,940+k,{life:.4})}
  if(!fin)for(let i=0;i<20;i++)gl(xd-.3-rv(i)*1.5,CT+(rv(i+20)-.5)*.8,.2,.06,.6,CY);
  if(fin){for(let i=0;i<60;i++)gl(lerp(-2.8,2.8,(i/60+t*.5)%1),CT,.1,.07,.9,GOLD);spark(t,c[3]-.1,0,CT,.3,120,950,{c:GOLD,sp:7})}
  put(1,V(2.9,FY,1.6),-1.2,fin?'cheer':'tug',t,{s:1.35,face:fin?'joy':'sad'});put(3,V(-2.9,FY,1.6),1.2,fin?'dance':'crank',t,{s:1.35});
  camera((t-S)/(E-S),[[0,[1.8,5.2,13.6],[0,3.4,0],46],[1,[-.8,4.6,12],[0,3.6,0],45]]);shake(t,S+.15+n*P+.05,.06,.2)},
 blunt(t,S,E,c){const len=4.2,ap=ss(S,c[2],t),d=t<c[3]?.5*ss(c[2]-.02,c[2]+.25,t):.5*Math.exp(-(t-c[3])*5)*Math.cos((t-c[3])*18),rec=1.1*eOut(ss(c[3],c[3]+.3,t));
  const tx=lerp(-.6,1.0,ap)+Math.max(0,d)-rec;pad(1.6,CT,0,Math.max(-.1,d),0);ndl(tx-len,len,CT,.36,0);show(G.hub,tx-len,CT,0,.8);
  spark(t,c[2],1.0,CT,.4,60,960,{c:[3,2,2]});spark(t,c[3],1.0,CT,.4,70,961,{sp:6});if(t>c[3]+.05)cross(1.2,CT,1.6,1.1,ss(c[3],c[3]+.2,t));
  camera((t-S)/(E-S),[[0,[-.6,4.8,10.5],[.6,CT,0],44],[1,[1.6,4.4,9.5],[.9,CT,0],42]]);shake(t,c[3],.18);
  const j=t>c[3];two(t,j?'shrug':'point',j?'panic':'direct',{a:{face:j?'sad':'smile'},b:{face:j?'shock':'smile'}})},
 bevel(t,S,E,c){const s=.9,wx=.7+2.2*s;show(G.wh,wx,CT,-.2,s);G.whS.rotation.z=-t*14;const b=ss(c[2]-.1,c[3],t),back=.8*eOut(ss(c[3]+.05,c[3]+.4,t)),len=4.2;
  const tx=lerp(-.4,.72,ss(S,c[1]+.1,t))-back+(b>0&&b<1?.015*Math.sin(t*80):0);ndl(tx-len,len,CT,.3,b);show(G.hub,tx-len,CT,0,.7);
  if(b>0&&b<1)for(let j=0;j<14;j++)spark(t,c[2]-.1+j*.08,.72,CT-.1,.1,14,970+j,{life:.4,sp:5,up:3});
  if(t>c[3]+.05){const k=ss(c[3]+.05,c[3]+.3,t);gl(tx-.05,CT-.2,.35,.5*k*(1+.3*Math.sin(t*12)),.9,[4,4,4]);ringL(t,tx,CT-.2,.35,.45,GOLD,36,k)}spark(t,c[3]+.1,tx,CT-.2,.3,90,990,{c:GOLD,sp:6});
  camera((t-S)/(E-S),[[0,[-1.2,5,12],[.3,CT,0],45],[.6,[-.2,4.6,9],[.3,CT,0],43],[1,[.4,CT+.5,6.8],[.2,CT-.1,0],40]]);
  const j=t>c[3];two(t,j?'cheer':'crank',j?'dance':'point')},
 reveal(t,S,E,c){const A=c[2]-.05,ap=i=>ss(S+.1+i*.4,S+.35+i*.4,t),pw=t>A?swing(t,A,.15):1;const Y=[FY+7.3,FY+5.7,FY+4.2,FY+2.8];
  if(ap(0)>0)curl(.22+.1*Math.sin(t*1.5),-1.5,1.5,.45,Y[0]);if(ap(1)>0)TB(G.tb0,-1.5,1.5,Y[1],.45*ap(1)*pw);if(ap(2)>0)TB(G.tb1,-1.8,1.8,Y[2],.17*ap(2)*pw,{w:.7});
  if(ap(3)>0){ndl(-1.4,3.4,Y[3],.12*ap(3)*pw,1);show(G.hub,-1.4,Y[3],0,.5*ap(3))}
  const lp=ss(S+.2,c[1]+.3,t),y0=Y[0],y1=Y[3];for(let i=0;i<80;i++){const k=i/79;if(k>lp)break;const y=lerp(y0,y1,k);gl(-2.3+.15*Math.sin(k*20+t*3),y,.3,.08,.9,t>A?GOLD:CY)}
  const w=ss(c[1]-.05,c[1]+.2,t);if(w>0){const g=show(G.wd,0,FY+8.9+.3*(1-w),.4,w*(t>A?swing(t,A,.2):1));g.rotation.z=t>A?.15*Math.exp(-(t-A)*3)*Math.sin((t-A)*14):0}
  if(t>A){cross(0,FY+8.9,.6,1.5,ss(A,A+.12,t));for(const y of Y)ringL(t,0,y,.5,1.0,GOLD,30,.6)}spark(t,A,0,FY+8.9,.6,160,995,{c:GOLD,sp:8});
  camera((t-S)/(E-S),[[0,[.6,5.6,15],[0,4.8,0],47],[1,[-.8,5.2,14.4],[0,4.9,0],47]]);shake(t,A,.3);
  const j=t>A;two(t,j?'cheer':'point',j?'dance':'shrug',{a:{face:j?'joy':'smile'},b:{face:j?'joy':'smile'}})},
 end(t,S,E,c){conf(t,S-.1);const ly=FY+3.1+.55*eOut(ss(S,S+1.3,t))+.05*Math.sin(t*3),x0=-2.2,len=4.4;ndl(x0,len,ly,.24,1);show(G.hub,x0,ly,0,.95);
  const tx=x0+len;gl(tx-.05,ly-.2,.3,.45+.15*Math.sin(t*10),.9,[4,4,4]);ringL(t,tx,ly-.2,.3,.4+.1*Math.sin(t*4),GOLD,30,.8);spark(t,S+.4,tx,ly,.3,80,1000,{c:GOLD});
  put(1,V(0,FY,1.3),0,'carry',t,{s:1.55,face:'joy'});at(0,-3.9,2.6,.55,'cheer',t,{face:'joy'});at(2,3.9,2.4,-.5,'dance',t,{face:'joy'});
  put(3,V(-2.2,FY,-1.6),.4,'dance',t,{s:1.3});put(4,V(2.2,FY,-1.6),-.4,'cheer',t,{s:1.3,face:'joy'});put(5,V(0,FY,-3.2),0,'cheer',t,{s:1.3});
  camera((t-S)/(E-S),[[0,[-.8,5.6,14],[0,4,0],46],[1,[1.6,4.8,11.5],[1.4,3.7,0],44]])},
 gag(t,S,E,c){inst(G.frag,140,(o,i)=>{const a=rv(i)*TAU,r=Math.sqrt(rv(i+200))*2.6;o.position.set(Math.cos(a)*r-.6,FY+.1+rv(i+400)*1.9*(1-r/2.6*.85),-1.4+Math.sin(a)*r*.6);o.rotation.set(rv(i+600)*6,rv(i+700)*6,rv(i+800)*6);o.scale.set(.09,1.3,.09)});
  const k=c[1]+.05,dh=land(t,k,7,.4);const g=show(G.drK,-.4,FY+2.1+dh,-1,1);g.scale.set(.09,1.3,.09);g.rotation.set(.4,0,1.1+(t>k?0:t*6));spark(t,k,-.4,FY+2.1,-1,50,1010,{c:GOLD});
  const sn=c[2]-.02,brk=t>sn;drl(1.7,FY+1.05,2.0,.25+.05*Math.sin(t*2),.1,.36,0,brk?.9:3.4);
  if(brk){const u=t-sn;const p=V(1.7+.25*u,Math.max(FY+.05,FY+.75-4.9*u*u),2.0);gl(p.x,p.y,p.z,.1,.9,[3,2,.6])}spark(t,sn,1.6,FY+.8,2,30,1011,{life:.4,sp:3});
  put(1,V(1.3,FY,1.8),-.35,brk?'shrug':'akimbo',t,{s:1.5,face:'sad'});
  camera((t-S)/(E-S),[[0,[-1,5.2,14],[0,3,0],46],[1,[.6,4.4,12],[.6,2.7,0],45]])}
};
for(const k in SH){const f=SH[k];SH[k]=(t,S,E,c)=>{U.uDusk.value=k=='gag'?.55:k=='hard'?.25:k=='anneal'?.15:0;return f(t,S,E,c)}}
=====MIX=====
c=C['hook'];motor(c[1]-.45,c[2],-11,180,260)
for j in range(6):crunch(c[1]+j*.12,-15)
wh(c[2],-10);put(sfx,shimmer(),c[3],db(-6));pop(c[3],-6)
c=C['drill'];b=c[3]-.05;motor(S['drill']+.1,b,-10,320,380);rattle(c[2],b,-16,.05);put(sfx,clank(1800,.15,.4),b,db(-3));glass(b,-9);wh(b+.05,-10)
for i in range(4):tick(b+.2+i*.15,1500-150*i,-14)
c=C['straw'];motor(c[1]-.3,c[2]-.1,-9,120,150)
for j in range(8):crunch(c[1]+j*.1,-14)
for i in range(4):squish(c[2]+.1+i*.35,-9,.25);bubs(c[2],E['straw']-.1,-14,12)
horn(c[3],-10)
c=C['roll'];put(sfx,thud(70,.4,.6),c[1]-.05,db(-6));press(c[2]-.15,c[3]+.15,-10)
for i in range(4):put(sfx,clank(500+90*i,.2,.5),c[2]+i*.18,db(-13))
put(sfx,clank(900,.3,.5),c[3]+.15,db(-6));put(sfx,shimmer(),c[3]+.15,db(-9))
c=C['seam'];water(S['seam']+.05,c[2],-10);put(sfx,clank(300,.3,.5),c[1],db(-8));splash(c[1]+.05,-8,False);water(c[1],E['seam']-.05,-8);sad(c[3])
c=C['weld'];hiss(c[2]-.15,c[3]+.2,-7);fizz(c[2]-.15,c[3]+.2,30,-12);tick(c[1],900,-12);put(sfx,shimmer(),c[3]+.2,db(-6));bell(c[3]+.25,1320,-10)
c=C['fat'];put(sfx,thud(55,.5,.7),c[1],db(-4));tick(c[2],700,-10);tick(c[2]+.1,900,-10);put(sfx,clank(200,.4,.5),c[3],db(-8));sad(c[3]+.1)
c=C['draw'];roll(S['draw']+.05,c[1]+.3,-14);rub(c[2]-.1,c[3]-.05,-9);ratch(c[2],c[3],10,-13);sprg(c[3]-.05,-6,160);boom(c[3],-6)
c=C['thin'];sprg(c[1]-.05,-5,220);sprg(c[2],-9,300);rub(S['thin']+.1,c[3]+.3,-12)
for i in range(6):wh(S['thin']+.2+i*.45,-13)
pop(c[3],-6)
c=C['hard'];b=c[3]-.03;rub(S['hard']+.05,b,-11);crunch(c[2],-10);put(sfx,clank(1400,.25,.4),b,db(-3));glass(b,-6);put(sfx,thud(60,.4,.7),b+.35,db(-5));bounce(b+.4,-9)
c=C['anneal'];hiss(S['anneal']+.05,c[2],-14);motor(c[1]-.2,c[2],-14,60,90);wh(c[2]-.1,-9);sprg(c[2]+.35,-9,120);hiss(c[3],c[3]+.8,-9);put(sfx,shimmer(),c[3]+.5,db(-8))
c=C['repeat'];P=(c[3]-.1-S['repeat']-.15)/5
for k in range(5):t=S['repeat']+.15+k*P;wh(t,-12);rub(t,t+P*.8,-14);tick(t+.05,600+150*k,-7);pop(t+.05,-10)
put(sfx,shimmer(),c[3]-.1,db(-5));bell(c[3],1760,-9)
c=C['blunt'];wh(S['blunt']+.1,-12);squish(c[2]-.02,-4,.4);put(sfx,thud(90,.25,.5),c[2],db(-8));sprg(c[3],-5,260);bounce(c[3]+.05,-8);sad(c[3]+.2)
c=C['bevel'];motor(S['bevel']+.05,E['bevel']-.05,-14,200,210);rub(c[2]-.1,c[3],-6);fizz(c[2]-.1,c[3],40,-10);put(sfx,shimmer(),c[3]+.1,db(-5));bell(c[3]+.12,2093,-9)
c=C['reveal']
for i in range(4):pop(S['reveal']+.25+i*.4,-12);tick(S['reveal']+.25+i*.4,500+120*i,-14)
tone(S['reveal']+.2,300,500,c[1]+.3-S['reveal']-.2,-18);wh(c[1]-.05,-11);t=c[2]-.05;boom(t,-2);put(sfx,shimmer(),t,db(-4));put(sfx,clank(250,.3,.5),t,db(-6))
for i in range(8):pop(t+i*.05,-11);tick(t+i*.05,500+80*i,-11)
c=C['end'];put(sfx,shimmer(),S['end']+.05,db(-9));cheer();bell(S['end']+.4,1568,-9)
for i in range(20):tick(S['end']+.3+i*.08,rng.uniform(900,1700),-19)
c=C['gag'];put(sfx,clank(1700,.12,.3),c[1]+.05,db(-9));put(sfx,clank(1500,.12,.3),c[1]+.1,db(-12));k=c[2]-.02;put(sfx,clank(2000,.1,.3),k,db(-6));sprg(k+.05,-9,140)
n=int(1.0*SR);q=np.arange(n)/SR
for f in(233,247,349):y=np.sin(2*np.pi*f*q+3*np.sin(2*np.pi*6*q))*np.exp(-q/.5);put(sfx,np.stack([y,y],1),k,db(-15))
SEG=(('drill','roll'),('seam','weld'),('hard','anneal'))
CUT=((C['reveal'][2]-.35,C['reveal'][2]-.06),(C['gag'][2]-.08,END))
=====END=====
