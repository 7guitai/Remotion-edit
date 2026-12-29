=====BUILD=====
// ---------------- ネジ. One dynamic shaft: path p(v)->{x,y,z,th}, radius r(v,a). Axis = local +y before th
const NV=170,NA=40;
export const PIT=.36;export const tri=q=>{q=q-Math.floor(q);const a=Math.abs(q-.5)*2;return ss(.12,.88,a)};
function shaft(scene,mat,name){const s=G[name+'S']={p:null,r:null};const m=dyn(NV,NA,mat,scene,(i,j,o)=>{const a=j*Math.PI*2,q=s.p(clamp((i-.004)/.992)),r=(i<.002||i>.998)?.001:s.r(clamp((i-.004)/.992),a),c=Math.cos(q.th||0),n=Math.sin(q.th||0),x=Math.cos(a)*r;o[0]=q.x+x*c;o[1]=q.y+x*n;o[2]=(q.z||0)+Math.sin(a)*r},(i,j)=>[j,i*4]);G[name]=m;m.visible=false;return m}
const headG=()=>lathe([[.5,0],[1.12,0],[1.18,.1],[1.12,.32],[.9,.52],[.55,.64],[0,.68]],56);
function buildMac(scene){place(scene,'factory');
 const st=G.steel=phy(0xdfe6ee,.18,'stl',{metalness:.55,clearcoat:1,clearcoatRoughness:.08}),gd=phy(0xf0c060,.2,'gdz',{metalness:.55,clearcoat:1}),blk=phy(0x2b3038,.35,'ir',{clearcoat:.7}),red=phy(0xe8402f,.3,'rd',{clearcoat:1}),yel=phy(0xffc21e,.35,'yl',{clearcoat:.8}),blu=phy(0x2f86d8,.3,'bu',{clearcoat:1}),wd=std('Wood049',{color:0xffd59a}),dieM=phy(0x6f7f92,.3,'die',{metalness:.35,clearcoat:.7}),dk=new THREE.MeshBasicMaterial({color:0x14171c});
 shaft(scene,st,'A');shaft(scene,st,'B');shaft(scene,gd,'Z');
 const head=(n,m)=>{const g=G[n]=grp(scene);mm(headG(),m,g);const c=G[n+'x']=new THREE.Group();g.add(c);for(const r of[0,Math.PI/2]){const b=new THREE.Mesh(bx(.95,.3,.2,0,.55,0),dk);b.rotation.y=r;c.add(b)}};head('hA',st);head('hB',st);head('hZ',gd);
 // file, hammer, driver, tweezers of tools
 {const g=G.file=grp(scene);const t=paint(256,64,(c,w,h)=>{c.fillStyle='#8a97a6';c.fillRect(0,0,w,h);c.strokeStyle='#39424d';c.lineWidth=3;for(let i=-8;i<40;i++){c.beginPath();c.moveTo(i*8,0);c.lineTo(i*8+30,h);c.stroke();c.beginPath();c.moveTo(i*8+30,0);c.lineTo(i*8,h);c.stroke()}});mm(ext(rr(4.2,.62,.1),.26,.04).translate(2.1,0,-.13),phy(0xffffff,.4,'fl',{map:t}),g);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(.6,1.6);mm(lathe([[0,0],[.18,0],[.3,.5],[.34,1.1],[.26,1.7],[0,1.8]],28).rotateZ(-Math.PI/2),red,g).position.x=4.2}
 {const g=G.ham=grp(scene);mm(cyl(.5,.5,1.5).rotateX(0),blk,g);mm(cyl(.56,.5,.25),st,g).position.y=-.8;mm(cyl(.17,.22,4.4).rotateZ(Math.PI/2),wd,g).position.x=2.3}
 {const g=G.drv=grp(scene);mm(cyl(.17,.17,2.6),st,g).position.y=1.4;for(const r of[0,Math.PI/2]){const b=mm(bx(.62,.5,.14,0,.12,0),st,g);b.rotation.y=r}mm(lathe([[0,2.6],[.3,2.6],[.55,2.9],[.6,3.6],[.55,4.6],[.35,4.95],[0,5]],10),yel,g)}
 // chips
 {const c=new THREE.TorusGeometry(.17,.045,6,14,4.4);G.cp=new THREE.InstancedMesh(c,phy(0xb7c2ce,.22,'chp',{metalness:.5}),300);G.cp.castShadow=G.cp.receiveShadow=true;G.cp.frustumCulled=false;scene.add(G.cp)}
 // wire drum + wire
 {const g=G.drum=grp(scene);for(const z of[-.75,.75])mm(cyl(1.9,1.9,.18,48).rotateX(Math.PI/2),blu,g).position.z=z;for(let i=0;i<5;i++)for(let r=0;r<2;r++)mm(new THREE.TorusGeometry(1.25+r*.26,.15,8,44),st,g).position.z=-.52+i*.26;for(let i=0;i<6;i++){const b=mm(bx(.22,1.5,.1,0,1.0,.86),yel,g);b.rotation.z=i/6*Math.PI*2}}
 G.cutA=mm(ext((()=>{const s=new THREE.Shape();s.moveTo(0,0);s.lineTo(1.1,.5);s.lineTo(1.1,2.8);s.lineTo(-.55,2.8);s.lineTo(-.55,.5);return s})(),1.4,.05).translate(0,0,-.7),yel,scene);G.cutB=mm(ext((()=>{const s=new THREE.Shape();s.moveTo(0,0);s.lineTo(.55,-.5);s.lineTo(.55,-2);s.lineTo(-1.1,-2);s.lineTo(-1.1,-.5);return s})(),1.4,.05).translate(0,0,-.7),blk,scene);
 // sectioned die block, punch
 G.dieH=mm(new THREE.BufferGeometry(),dieM,scene);sweep(G.dieH.geometry,[HALF],u=>({x:0,y:u*3.9,z:0,th:0,ri:.6,ro:2.3}),10);
 {const g=G.pun=grp(scene);mm(lathe([[0,0],[1.05,0],[1.2,.12],[1.2,1.2],[.85,1.5],[.85,5],[0,5]],48),yel,g);G.punx=new THREE.Group();g.add(G.punx);for(const r of[0,Math.PI/2]){const b=mm(bx(.9,.5,.2,0,-.18,0),red,G.punx);b.rotation.y=r}}
 // grooved plates (relief grid), face towards +z
 const plateG=(w,h,d)=>{const g=new THREE.PlaneGeometry(w,h,Math.round(w*22),Math.round(h*22)),p=g.attributes.position;const sl=PIT/(Math.PI*2*.55);for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i);p.setZ(i,-.17*(1-tri((y+x*sl)/PIT)))}g.computeVertexNormals();return g};
 {const g=G.plB=grp(scene);mm(plateG(7.2,2.5),dieM,g);mm(ext(rr(7.4,2.9,.1),.7,.05).translate(0,0,-.95),blu,g)}
 {const g=G.plF=grp(scene);const gm=glassMat('pf',0x8fd0ff,.24);const q=mm(plateG(4.6,2.5),gm,g);q.rotation.y=Math.PI;const b=mm(ext(rr(4.6,2.9,.1),.5,.05).translate(0,0,.2),gm,g);b.castShadow=q.castShadow=false;for(const y of[-1.45,1.45]){mm(bx(4.7,.14,.6,0,y,.45),yel,g)}}
 // top mould for press
 {const g=G.pm=grp(scene);const n=16;const s=new THREE.Shape();s.moveTo(-2.3,1.6);for(let i=0;i<=n*2;i++)s.lineTo(-2.3+4.6*i/(n*2),i%2?0:.22);s.lineTo(2.3,1.6);mm(ext(s,1.9,.03).translate(0,0,-.95),yel,g);mm(cyl(.5,.5,5),blk,g).position.y=4.0}
 // grain sections
 const gt=paint(128,512,(c,w,h)=>{c.fillStyle='#dbe4ee';c.fillRect(0,0,w,h);for(let i=0;i<18;i++){c.fillStyle=i%2?'#7f97b4':'#f4f8fc';c.fillRect(0,i*h/18,w,h/18*.5)}c.fillStyle='#e8402f';c.fillRect(0,h*.045,w,h*.03)});
 const gm=new THREE.MeshPhysicalMaterial({map:gt,roughness:.4,side:THREE.DoubleSide,clearcoat:.5});const mk=(n,cut)=>{const s=G[n+'S']={k:0,w:4.8};const f=(u,x)=>{const top=1.0+s.k*(cut?-.55*(1-tri(x*6)):.34*Math.cos(x*6*Math.PI*2)*1);return top};G[n]=dyn(90,40,gm,scene,(i,j,o)=>{const x=i,ty=f(0,x),y=cut?Math.min(ty,j*1.0):j<.0?0:j*lerp(1,ty,Math.pow(j,2.2));o[0]=(x-.5)*s.w;o[1]=y*2.0;o[2]=0},(i,j)=>[i,j]);G[n].visible=false};mk('fl',0);mk('ct',1);
 {const s=new THREE.Shape(),n=96;s.moveTo(-2.4,2.2);for(let i=0;i<=n;i++){const x=i/n;s.lineTo((x-.5)*4.8,.68*Math.cos(x*6*Math.PI*2))}s.lineTo(2.4,2.2);G.tooth=mm(ext(s,.9,.03).translate(0,0,-.45),blu,scene)}
 // board, ruler, boxes
 G.brd=mm(boxUV(bx(5.6,1.5,2.6,0,.75,0),.3),std('Planks012',{color:0xffd9a8}),scene);G.brd.material.color.setRGB(2.2,1.7,1.1);
 {const g=G.cal=grp(scene);const m=red;mm(bx(3.6,.34,.2,0,1.9,0),m,g);G.cl=mm(bx(.3,2.4,.2,0,.75,0),m,g);G.cr=mm(bx(.3,2.4,.2,0,.75,0),m,g)}
 G.glu=mm(new THREE.SphereGeometry(1,24,16),phy(0xfff3a0,.15,'gl',{clearcoat:1}),scene);
 {const g=G.fr=grp(scene);const b=(w,h,x,y)=>mm(bx(w,h,.3,x,y,0),blk,g);b(3.2,.2,0,0);b(.2,5,-1.5,2.5);b(.2,5,1.5,2.5)}
}
=====MAIN=====
const {PIT,tri,HALF}=BB;const CTR=FY+3.7,TAU=Math.PI*2,HP=Math.PI/2;
// shaft: a = axis angle (0 up, HP = along -x..), len, r, thread amount fn(v,ang)
const SHF=(n,o)=>{const s=G[n+'S'],L=o.len??4,r0=o.r??.5,A=o.A??.2;s.p=o.p||(v=>({x:0,y:(v-.5)*L,z:0,th:0}));s.r=(v,a)=>{const am=typeof o.am=='function'?o.am(v,a):(o.am||0);const y=(v-.5)*L;let r=r0;if(am>0){const w=tri(y/PIT-a/TAU);r=r0+am*(lerp(-.13,A,w))}if(o.tip)r*=lerp(1,.12,ss(.16,0,v));return r};const m=show(G[n],o.x||0,o.y??CTR,o.z||0,o.s||1);m.userData.up();m.rotation.set(o.rx||0,o.ry||0,o.rz||0);return m};
// complete screw standing/lying, head at the +y end
const SCRW=(n,h,o)=>{const m=SHF(n,o);const L=o.len??4;if(o.hd!==0){const g=G[h];g.visible=true;const s=(o.s||1);const k=o.hk??1;const v=V(0,L/2-.03+(o.hdy||0),0).applyEuler(m.rotation).multiplyScalar(s).add(m.position);if(o.hp)v.add(o.hp);g.position.copy(v);g.rotation.copy(m.rotation);if(o.hr){g.rotation.x+=o.hr;g.rotation.z+=o.hr*.7}g.scale.set(s*k,s*k,s*k);G[h+'x'].visible=o.x4!==0}return m};
const chips=(n,f)=>inst(G.cp,n,f);
const pile=(o,i,R,H,cz=0,cx=0)=>{const a=rv(i+40)*TAU,r=Math.sqrt(rv(i+70))*R;o.position.set(cx+Math.cos(a)*r,FY+.08+rv(i+12)*H*(1-r/R*.9),cz+Math.sin(a)*r*.7);o.rotation.set(rv(i)*6,rv(i+3)*6,rv(i+6)*6);o.scale.setScalar(.9+.9*rv(i+8))};
const SH={
hook(t,S,E,c){const k=ss(c[1]-.2,c[2]+.1,t),d=c[3]-.05,rz=-.35+.1*Math.sin(t*3)+(t>d?(t-d)*0:0);const front=1-k*1.05;SCRW('Z','hZ',{len:4.4,s:1.05*(t>d?swing(t,d,.12):1),y:CTR+.5,rz,ry:t*2.2,am:v=>v>front?1:0,x4:1,tip:1});if(k>0&&k<1){const y=(front-.5)*4.6;const X=-Math.sin(rz)*y,Yy=CTR+.5+Math.cos(rz)*y;for(let i=0;i<40;i++){const a=i/40*TAU+t*9;gl(X+Math.cos(a)*.85,Yy+Math.sin(a)*.2,Math.sin(a)*.85,.11,.95,GOLD)}}spark(t,d,0,CTR+.6,1.2,130,200,{c:GOLD,sp:8});if(t>d)ringL(t,0,CTR+.4,-.6,3.1,GOLD,70);
  camera((t-S)/(E-S),[[0,[-3,5.2,13.8],[0,4.1,0],46],[1,[2.6,6.4,13.4],[0,4.2,0],46]]);const j=t>d;two(t,j?'cheer':'point',j?'dance':'direct')},
carve(t,S,E,c){U.uDusk.value=ss(c[3]-.2,c[4]+.2,t)*.75;const T=.42,ph=((t-c[1])/T)%1,k=ss(c[1],E,t);const fr=1-k*.55;SHF('A',{len:5,s:1,y:CTR+.9,rz:HP,am:v=>v>fr?1:0});const fx=-(fr-.5)*5;const g=show(G.file,fx-.1+.0,CTR+1.62,.0,.8);g.rotation.y=-1.05;g.rotation.z=.08;const sl=.9*Math.sin(ph*TAU);g.position.x-=sl*.55;g.position.z-=sl*.9-1.0;g.position.x-=1.0*.55;
  for(let i=0;i<4;i++)burst(t,c[1]+Math.floor((t-c[1])/T-i)*T,fx,CTR+1.2,.6,14,210+i,{c:[1.6,1.7,2],sp:4,up:4,sz:.12,life:.6});const n=Math.round(300*ss(c[2]-.2,c[4],t));chips(n,(o,i)=>{const t1=c[2]-.2+(c[4]-c[2])*i/300;pile(o,i,3.3,2.6,.6);const u=clamp((t-t1)/.4);o.position.y=lerp(CTR+1,o.position.y,u*u)});
  put(1,V(-2.0,FY+.2,3.0),.6,t>c[4]?'faint':'crank',t,{s:1.45,face:t>c[3]?'shock':'smile'});put(2,V(2.1,FY+.2,3.2),-.5,t>c[3]?'shrug':'akimbo',t,{s:1.4,face:t>c[3]?'sad':'smile'});
  camera((t-S)/(E-S),[[0,[2.6,6.8,12.8],[0,3.9,0],46],[1,[-2.2,5.6,14.2],[0,3.4,0],46]])},
waste(t,S,E,c){const k=ss(c[1]-.1,c[3]-.1,t),y=FY+3.5;const L=4.4;SHF('B',{len:L,r:1.12,x:-1.35,y,s:1,am:0,A:0,p:null});G.BS.r=(v)=>v>.84?1.15:lerp(1.15,.44,ss(0,.12,k*1.0-(.84-v)*0-(1-v)*.0-(.84-v)*.9+.0));G.B.userData.up();const fy=y+(lerp(.84,-.1,k)-.5)*L;if(k<1&&k>0){const g=show(G.cutA,-.35,fy,.5,.45);g.rotation.z=-HP;for(let i=0;i<4;i++)burst(t,Math.floor(t*9-i)/9,-.4,fy,.8,14,Math.floor(t*9-i)+220,{c:[1.6,1.7,2],sp:5,up:4,sz:.13,life:.6})}G.B.rotation.y=t*8*(k<1?1:0);
  chips(Math.round(260*k),(o,i)=>{pile(o,i,2.0,4.4,.2,1.6)});if(t>c[3]-.05){ringL(t,1.6,FY+1.6,1.8,1.9,HOT,60)}
  camera((t-S)/(E-S),[[0,[-2.8,5.6,13.4],[-.3,3.6,0],46],[1,[2.2,5.0,14.2],[.1,3.4,0],46]]);const j=t>c[3];put(1,V(-2.5,FY,2.9),.5,j?'shrug':'point',t,{s:1.35,face:j?'sad':'smile'});put(3,V(2.5,FY,3.6),-.5,j?'panic':'direct',t,{s:1.35,face:j?'shock':'smile'})},
glue(t,S,E,c){const b=c[3]-.05,on=c[2]+.25,br=t>b,u=t-b;const y=FY+2.6;SHF('A',{len:4.0,r:.45,y:y+(t<c[1]?land(t,c[1],6):0),am:v=>v<.72?1:0,tip:1,ry:br?0:t>on+.4?-(t-on-.4)*3:0});show(G.brd,0,FY-.2,0,1);
  if(t>c[1]+.1)show(G.glu,0,y+2.05,0,1).scale.set(.62*ss(c[1]+.1,on,t),.2+.05*Math.sin(t*9),.62*ss(c[1]+.1,on,t));
  const hy=y+2.05+land(t,on,5);const g=G.hA;g.visible=true;G.hAx.visible=true;g.scale.setScalar(1.05);if(!br){g.position.set(0,hy,0);g.rotation.set(0,t>on+.4?-(t-on-.4)*4.5:0,0)}else{g.position.set(1.9*u,Math.max(FY+1.5,hy+6.5*u-10*u*u),.9*u);g.rotation.set(u*7,u*3,u*9)}
  const d=show(G.drv,br?.5*u:0,hy+.72+(t<on+.4?5*(1-ss(on,on+.4,t)):0)+(br?1.6*Math.sin(Math.min(1,u*2)*3.1):0),0,.95);d.rotation.y=-t*4.5;d.rotation.z=br?-.5*Math.min(1,u*4):0;spark(t,b,0,y+2.1,.6,110,230,{c:GOLD,sp:7});
  camera((t-S)/(E-S),[[0,[2.6,6.6,14],[0,4.0,0],46],[1,[-1.8,6.2,12.4],[0,4.4,0],45]]);shake(t,b,.2);const j=br;two(t,j?'panic':'crank',j?'shrug':'point',{a:{face:j?'shock':'smile'},b:{face:j?'sad':'smile'}})},
cut(t,S,E,c){const y=CTR+.2,T=.42,t0=c[1]+.0;const cx=1.0;show(G.drum,-2.4,y-1.2,-1.4,1.05).rotation.z=-t*3;const ph=Math.max(0,(t-t0)/T),f=ph%1,adv=t<t0?ss(S,t0,t):1;const x1=t<t0?lerp(-1.6,cx,adv):cx+1.5*0;const ext_=t<t0?0:2.4*ss(0,.62,f);
  SHF('A',{len:1,r:.24,x:0,y:0,p:v=>({x:lerp(-2.4,x1+ext_,v),y:y+.42*ss(.45,0,v),z:-1.4+1.4*ss(0,.5,v),th:HP})});const ch=t<t0?1.2:f>.62?1.2*Math.abs((f-.81)/.19):1.2;show(G.cutA,cx,y+.0+ch*.9,0,.75);show(G.cutB,cx,y-.05-ch*.2,0,.75);
  for(let i=0;i<4;i++){const kk=Math.floor(ph)-i,tt=t0+(kk+.81)*T;if(kk>=0&&t>tt)burst(t,tt,cx+.1,y,.3,24,240+kk,{c:GOLD,sp:4,up:3,life:.4,sz:.11})}
  inst(G.wp||(G.wp=(()=>{const m=new THREE.InstancedMesh(new THREE.CylinderGeometry(.24,.24,2.3,20).rotateZ(HP),G.steel,16);m.castShadow=m.receiveShadow=true;m.frustumCulled=false;scene.add(m);return m})()),16,(o,i)=>{const tt=t0+(i+.81)*T,u=t-tt;if(u<0)return false;const rw=i%5,ly=Math.floor(i/5);const ty=FY+.24+ly*.44,yy=Math.max(ty,y-14*u*u);o.position.set(cx+1.25-.6*ss(0,.5,u),yy,(yy>ty+.01?0:1)*0+lerp(0,.2+rw*.5-1.0*0,ss(.1,.5,u)));o.rotation.y=.12*(rv(i)-.5)});
  camera((t-S)/(E-S),[[0,[-2.8,5.8,14],[-.2,3.6,0],46],[1,[2.6,6.2,13.6],[.4,3.4,0],46]]);two(t,t>c[3]?'cheer':'point','direct')},
bend(t,S,E,c){const b=c[2]-.05,h1=c[1]+.35;const k=.25*ss(h1-.05,h1+.1,t)*(t<b?1:0)+(t>=b?lerp(.25,1.7,eOut(clamp((t-b)/.3))):0);const wob=t>b?.18*Math.sin((t-b)*20)*Math.exp(-(t-b)*4):0;const K=k+wob,L=4.6,y0=FY+1.3;
  SHF('A',{len:L,r:.36,y:0,p:v=>{let x=0,y=y0,a=0;const n=16,q=v*n;for(let i=0;i<q;i++){const w=Math.min(1,q-i),u=i/n;a=-K*ss(.35,.8,u)*1.05;x+=-Math.sin(a)*L/n*w;y+=Math.cos(a)*L/n*w}return{x,y,z:0,th:a}}});show(G.brd,0,FY-.2,0,1);const hx=2.6*ss(.2,1.7,K)*.85,top=y0+L-.9*K*K*.75;const q=(t<h1)?1-ss(h1-.3,h1,t):t<b?1-Math.max(ss(b-.22,b,t),1-ss(h1+.02,h1+.25,t)):0;const g=show(G.ham,.1+hx*.75,top+1.0+q*2.2,.1,.95);g.rotation.z=.35*q-.2*(t>b);
  spark(t,h1,.1,y0+L,.5,50,250);spark(t,b,.2,y0+L,.6,100,251,{sp:7});camera((t-S)/(E-S),[[0,[-2.4,5.2,14.2],[.2,4.0,0],46],[1,[2.0,4.6,13.2],[.4,3.7,0],46]]);shake(t,b,.24);const j=t>b;put(1,V(-2.2,FY,2.0),.6,j?'panic':'crank',t,{s:1.5,face:j?'shock':'smile'});put(3,V(2.5,FY,2.6),-.5,j?'shrug':'direct',t,{s:1.4,face:j?'sad':'smile'})},
die(t,S,E,c){const y=FY+.7,dn=c[1]+.15,ins=c[2]+.1,hit=c[3]+.35;show(G.dieH,0,y+land(t,dn-.2,6),0,1);SHF('A',{len:4.9,r:.56,y:y+2.5+land(t,ins,5),am:0});const py=y+4.95+(t<c[3]?3.0+.15*Math.sin(t*5):3.0*(1-Math.pow(clamp((t-c[3])/(hit-c[3])),3)));G.punx.visible=false;show(G.pun,0,py,0,1);spark(t,ins,0,y+4,.9,60,260);spark(t,hit,0,y+4.95,1.0,130,261,{sp:8,c:GOLD});for(let i=0;i<26*(t>c[1]);i++)gl(Math.cos(i/26*TAU)*.75,y+3.95,Math.sin(i/26*TAU)*.75,.08,.8*(t<ins),CY);
  camera((t-S)/(E-S),[[0,[-2.6,7.4,14],[0,4.0,0],46],[.6,[1.6,5.8,14],[0,4.4,0],46],[1,[2.2,5.0,12.6],[0,4.5,0],45]]);shake(t,hit,.34);two(t,t>hit?'cheer':'direct',t>hit?'panic':'crank')},
head(t,S,E,c){const y=FY+.7,k=ss(c[1]-.05,c[3]-.05,t),y1=y+3.9,h=lerp(1.35,.62,k);show(G.dieH,0,y,0,1);SHF('A',{len:3.9,r:.56,y:y+1.97,am:0});SHF('B',{len:h,r:.56,y:y1+h/2});G.BS.r=v=>{const dome=Math.sqrt(Math.max(0,1-Math.pow(Math.max(0,v*1.02-.35)/.67,2.4)));const bul=.56+k*.68*Math.sin(Math.min(1,v*1.0+.35)*2.0)*1.05;return lerp(.56,Math.max(.56*(1-k),bul*lerp(1,dome,k*.7)),1)};G.B.userData.up();G.punx.visible=false;const up=ss(c[3]+.1,c[3]+.5,t);show(G.pun,0,y1+h+3.0*up,0,1);
  if(k>0&&k<1)for(let i=0;i<60;i++){const a=i/60*TAU,q=(t*2+rv(i))%1;gl(Math.cos(a)*(.6+q*1.3),y1+.25,Math.sin(a)*(.6+q*1.3),.11,.9*(1-q),HOT)}if(t>c[3]){ringL(t,0,y1+.35,1.1,1.75,GOLD,50);spark(t,c[3],0,y1+.5,1.2,110,270,{c:GOLD,sp:7})}
  camera((t-S)/(E-S),[[0,[2.4,6.4,10.6],[0,4.9,0],44],[1,[-2.0,6.8,11.4],[0,4.9,0],45]]);const j=t>c[3];two(t,j?'cheer':'point',j?'dance':'akimbo')},
cross(t,S,E,c){const y=FY+.6,y1=y+3.9,hit=c[3]-.1;show(G.dieH,0,y,0,1);SHF('A',{len:3.9,r:.56,y:y+1.97});const g=G.hA;show(g,0,y1-.02,0,1.05);G.hAx.visible=t>hit;const up=t<c[1]?2.4:t<hit-.25?2.4+.6*ss(c[1],c[1]+.3,t):t<hit?3.0*(1-Math.pow((t-hit+.25)/.25,2)):3.6*ss(hit+.12,hit+.5,t);G.punx.visible=t>c[2]-.15;const p=show(G.pun,0,y1+.72+up,0,1);p.rotation.x=t<hit-.3?.55*ss(c[1]-.1,c[1]+.3,t)*(1-ss(hit-.55,hit-.3,t)):0;if(t>c[2]-.15&&t<c[2]+.5)spark(t,c[2]-.1,0,y1+3.6,.8,70,280,{c:[4,.8,.4]});spark(t,hit,0,y1+.7,.6,130,281,{c:GOLD,sp:8});if(t>hit)ringH(t,0,y1+.75,0,1.7,GOLD,60);
  camera((t-S)/(E-S),[[0,[-2.4,5.2,13],[0,4.9,0],46],[.7,[-.6,7.0,12],[0,5.0,0],46],[1,[1.6,11.6,8.6],[0,5.2,0],44]]);shake(t,hit,.25);const j=t>hit;two(t,j?'cheer':'point',j?'dance':'direct')},
twist(t,S,E,c){const k=ss(c[2]-.1,c[3]+.4,t)*1.0,y=CTR-.4;SHF('A',{len:1,r:.4,y:0,p:v=>{const e=Math.sin(v*Math.PI),a=v*TAU*3.2*k*1.2+t*0,am=.62*ss(.25,1,k)*Math.pow(e,.6);return{x:lerp(-2.05,2.05,v),y:y+am*Math.sin(a),z:am*Math.cos(a),th:HP+.0+am*Math.cos(a)*1.5*k}}});G.AS.r=(v,a)=>.4*(1+.22*k*Math.cos(2*(a+v*TAU*2.4*k)));G.A.userData.up();
  const yw=Math.sin(t*9)*.1;put(1,V(-2.6,FY+0,.2),1.3,t>c[3]+.1?'shrug':'crank',t,{s:2.0,face:t>c[3]?'sad':'smile'});put(3,V(2.6,FY,.2),-1.3,t>c[3]+.1?'panic':'crank',t,{s:2.0,face:t>c[3]?'shock':'smile'});if(t>c[3]){cross(0,y+.2,1.6,1.3,ss(c[3]+.15,c[3]+.3,t))}for(let i=0;i<40*(k>0&&k<1);i++){const s=i%2?1:-1,a=t*8*s+i;gl(s*1.9,y+Math.cos(a)*.8,Math.sin(a)*.8,.09,.9,CY)}
  camera((t-S)/(E-S),[[0,[2.6,5.4,13.6],[0,3.7,0],46],[1,[-1.8,4.8,12.4],[0,3.5,0],45]])},
press(t,S,E,c){const hit=c[2]+.1,y=FY+3.2,up=ss(hit+.2,hit+.6,t),rot=ss(c[3]+.15,c[3]+.75,t)*Math.PI;show(G.brd,0,FY+.75,0,1);SHF('A',{len:4.6,r:.62,y,rz:HP,rx:0,am:(v,a)=>t>hit?ss(-.1,.35,Math.cos(a-rot-Math.PI*0)*-1*-1):0});const py=y+.55+(t<hit?land(t,hit,4.5,.4):0)+4*up;show(G.pm,0,py,0,1);spark(t,hit,0,y+.6,1.0,130,290,{sp:7});
  if(t>c[3]+.5){ringL(t,0,y+.1,1.0,1.1,HOT,44);cross(0,y+.1,1.2,.9,ss(c[3]+.6,c[3]+.75,t))}camera((t-S)/(E-S),[[0,[-2.6,6.0,13.8],[0,4.0,0],46],[1,[1.8,6.6,11.8],[0,3.7,0],45]]);shake(t,hit,.28);const j=t>c[3]+.4;two(t,j?'shrug':'direct',j?'panic':'point',{a:{face:j?'sad':'smile'},b:{face:j?'shock':'smile'}})},
roll(t,S,E,c){const y=CTR+.1,a=c[1]-.15,b=c[2]-.05,d=c[3]-.1;show(G.plB,lerp(-9,0,eOut(ss(S-.1,a+.35,t))),y,-.62,.95);show(G.plF,lerp(8,1.0,eOut(ss(b-.2,b+.3,t))),y,lerp(2.6,.62,ss(d-.1,d+.35,t)),.95);SCRW('A','hA',{len:3.6,r:.5,x:-1.2,y:y-.05+land(t,d-.2,5),z:0,am:0});if(t>a+.3&&t<b)for(let i=0;i<60;i++){const q=(i/60+t*.4)%1;gl(lerp(-3,3,q),y-q*1.0+.5,-.45,.09,.9,CY)}spark(t,d+.35,-1.2,y,.9,60,300,{c:GOLD});
  camera((t-S)/(E-S),[[0,[2.8,6.6,13.6],[0,3.9,0],46],[1,[-2.0,6.8,12],[0,4.0,0],45]]);two(t,t>d?'crank':'point',t>d?'crank':'direct')},
spin(t,S,E,c){const y=CTR+.1,k=ss(c[1]-.05,E-.35,t),dx=3.2*k,x=-1.5+dx;show(G.plB,0,y,-.62,.95);show(G.plF,-.7+2*dx*.55,y,.62,.95);SCRW('A','hA',{len:3.6,r:.5,x,y:y-.05,z:0,ry:-dx/.5,am:v=>k*ss(.93,.86,v)});for(let i=0;i<50*(k>0&&k<1);i++){const s=i%2?1:-1;gl(x+(rv(i+Math.floor(t*20))-.5)*.6,y+(rv(i+3)-.5)*2.4,s*.5,.09,.95,GOLD)}for(let i=0;i<50*(k>.02);i++)gl(lerp(-1.5,x,i/50),y-1.6,.1,.07,.7,CY);spark(t,E-.35,x,y,1.2,110,301,{c:GOLD,sp:7});if(t>c[3])ringL(t,x,y-.1,.9,1.9,GOLD,60);
  camera((t-S)/(E-S),[[0,[-2.2,6.4,11],[-.6,4.0,0],44],[1,[2.2,5.4,10.8],[.8,4.0,0],44]]);const j=t>c[3]+.2;two(t,j?'cheer':'crank',j?'dance':'point')},
reveal(t,S,E,c){const a=c[2]-.06,y=FY+2.3;if(t<a){SHF('A',{len:4.6,r:.7,y:CTR,rz:HP-.15,am:v=>v>.45?1:0,ry:0});const g=show(G.file,.2+.5*Math.sin(t*9),CTR+.95,.2,.75);g.rotation.y=-.9;if(t>c[1]+.35)cross(0,CTR,1.9,1.9,ss(c[1]+.35,c[1]+.5,t));for(let i=0;i<40;i++){const q=(t*1.4+rv(i))%1;gl((rv(i+3)-.5)*3,CTR-q*3,.8,.08,.8*(1-q),[1.5,1.6,1.9])}camera((t-S)/(a-S),[[0,[-2.0,5.4,13.6],[0,3.9,0],45],[1,[-.4,5.0,12.4],[0,3.9,0],45]]);two(t,'shrug','point',{a:{face:'sad'}})}
  else{const k=ss(a+.1,a+.75,t);G.flS.k=k;const m=show(G.fl,0,y-.4,0,1);m.userData.up();const ty=y+1.6+.0+lerp(1.6,.0,ss(a,a+.12,t))*0+lerp(1.05,.02,k);show(G.tooth,0,ty+.0,-.1,1).rotation.y=0;G.tooth.position.y=y+1.6+lerp(1.4,.03,k)+2.4*ss(a+1.05,a+1.4,t);for(let i=0;i<60;i++){const q=(t*1.6+rv(i))%1,n=i%6,x=((n+.5)/6-.5)*4.8,s=i%2?1:-1;gl(x+s*.4*q,y+1.0+q*q*.9*k,.3,.12,.95*Math.sin(q*3.1)*(t<a+1.2),HOT)}spark(t,a+.75,0,y+1.8,.8,150,310,{c:GOLD,sp:8});if(t>a+1.1)for(let i=0;i<7;i++)gl((i/6-.5)*4.8,y+2.35,.3,.24+.08*Math.sin(t*9+i),.95,GOLD);
   camera((t-a)/(E-a),[[0,[2.2,5.0,12.4],[0,4.0,0],45],[1,[-1.4,4.8,11.4],[0,3.9,0],45]]);shake(t,a+.75,.2);const j=t>a+.7;two(t,j?'cheer':'point',j?'dance':'direct')}},
strong(t,S,E,c){const y1=FY+4.7,y2=FY+1.9;G.ctS.k=1;G.ctS.w=4.4;let m=show(G.ct,0,y1,0,.9);m.userData.up();G.flS.k=1;G.flS.w=4.4;m=show(G.fl,0,y2,.3,.9);m.userData.up();if(t>c[2]-.1){for(let i=0;i<6;i++){const x=((i+.5)/6-.5)*4.0;gl(x,y1+.95,.3,.2,.6+.4*Math.sin(t*12+i),HOT)}cross(1.8,y1+.9,.8,.6)}for(let i=0;i<70;i++){const q=(i/70+t*.35)%1;const w=.34*Math.cos(q*6*TAU);gl((q-.5)*4.0,y2+1.62*.9*(1+w*.62)+.0,.5,.11,.95,GOLD)}if(t>c[3]){ringL(t,0,y2+.9,.6,2.5,GOLD,70);spark(t,c[3],0,y2+1,1,110,320,{c:GOLD,sp:7})}
  chips(60,(o,i)=>{const u=(t*.8+rv(i))%1;o.position.set((rv(i+3)-.5)*4,y1+1.9+1.2*u-2.4*u*u*0+.4,.3+u);o.position.y=y1+1.6+2*u-3.4*u*u;o.rotation.set(u*9,i,u*5);if(t>c[2]-.2)return false});camera((t-S)/(E-S),[[0,[-2.2,5.6,13.4],[0,4.5,0],46],[1,[1.8,4.8,12.8],[0,4.3,0],46]]);two(t,t>c[3]?'cheer':'point',t>c[3]?'dance':'direct')},
end(t,S,E,c){conf(t,S-.1);const k=ss(S-.1,c[2]+.1,t);show(G.brd,0,FY,-.2,1.05);const y=FY+1.5+lerp(2.2,.25,k);SCRW('Z','hZ',{len:3.6,r:.5,y,z:-.2,ry:-k*24,am:1,tip:1});const d=show(G.drv,0,y+2.4+2.6*ss(c[2]+.2,c[2]+.6,t),-.2,.85);d.rotation.y=-k*24;spark(t,c[2]+.1,0,y+2.2,.6,120,330,{c:GOLD,sp:8});[[0,-2.5,2.9],[1,-1.1,3.5],[2,2.5,2.9],[3,1.1,3.5],[4,-2.9,.9],[5,2.9,.9]].forEach(([i,x,z])=>put(i,V(x,FY,z),-x*.15,i%2?'dance':'cheer',t,{s:1.3,face:'joy'}));
  camera((t-S)/(E-S),[[0,[-2.8,7.0,14.4],[0,4.2,0],47],[1,[2.6,6.0,15],[0,4.0,0],47]])},
gag(t,S,E,c){const y=FY+3.4;SCRW('Z','hZ',{len:4.6,r:.7,A:.34,y,rz:HP+.0,ry:0,am:v=>v<.55?1:0,s:1});const x=lerp(-1.35*-1,1.2,0),k=ss(c[2]-.1,c[2]+.35,t),w=ss(c[3]-.15,c[3]+.25,t);const cx=lerp(-1.0,1.25,w);const g=show(G.cal,cx,y-1.0,1.25,1);g.rotation.z=0;const hh=lerp(.71,1.05,w);G.cl.rotation.z=HP;G.cl.position.set(1.0,0,0);G.cal.children[0].visible=false;G.cl.scale.set(1,.8,1);G.cr.scale.set(1,.8,1);G.cr.rotation.z=HP;G.cl.position.set(.6,1.0+hh+.16,0);G.cr.position.set(.6,1.0-hh-.16,0);for(let i=0;i<20;i++){const q=(i/19-.5)*2;gl(cx+.95,y+q*hh,1.3,.09,.95,w>.5?HOT:CY)}if(t>c[3])ringL(t,cx,y,1.4,1.5,GOLD,50);
  camera((t-S)/(E-S),[[0,[-2.4,5.2,13],[0,3.7,0],45],[1,[1.6,4.6,11.6],[0,3.6,0],45]]);const j=t>c[3];put(1,V(-2.2,FY,3.2),.4,j?'shrug':'point',t,{s:1.45,face:j?'shock':'smile'});put(2,V(2.2,FY,3.2),-.4,j?'panic':'akimbo',t,{s:1.45,face:j?'shock':'smile'})},
};
=====MIX=====
c=C['hook'];ratch(c[1]-.2,c[2]+.1,16,-9);wh(c[1],-8);put(sfx,shimmer(),c[3]-.05,db(-4));put(sfx,clank(900,.3,.5),c[3]-.05,db(-6))
c=C['carve']
for i in range(8):rub(c[1]+i*.42,c[1]+i*.42+.3,-7)
for i in range(14):put(sfx,clank(1800+80*i,.07,.2),c[2]+i*.13,db(-15))
crunch(c[3],-7);sad(c[4])
c=C['waste'];motor(c[1]-.1,c[3]-.1,-10,180,240);rub(c[1],c[3]-.1,-9);crunch(c[3],-6);sad(c[3]+.1)
c=C['glue'];put(sfx,thud(80,.3,.5),c[1],db(-5));squish(c[1]+.2,-6,.4);put(sfx,clank(500,.2,.4),c[2]+.25,db(-5));ratch(c[2]+.65,c[3]-.05,8,-9);crunch(c[3]-.05,-2);put(sfx,clank(1300,.3,.5),c[3]-.05,db(-3));sprg(c[3],-6,260)
c=C['cut'];roll(S['cut'],c[1],-13)
for i in range(6):
    t=c[1]+(i+.81)*.42
    if t<E['cut']:put(sfx,clank(700,.2,.4),t,db(-3));put(sfx,clank(1500,.12,.3),t+.28,db(-9))
c=C['bend'];h=c[1]+.35;put(sfx,clank(420,.3,.6),h,db(-3));put(sfx,clank(300,.4,.7),c[2]-.05,db(-1));sprg(c[2],-3,140)
c=C['die'];boom(c[1]-.05,-5);wh(c[2],-8);put(sfx,clank(800,.3,.5),c[2]+.1,db(-4));wh(c[3]+.1,-6);boom(c[3]+.35,0);put(sfx,clank(260,.5,.8),c[3]+.35,db(-1))
c=C['head'];press(c[1]-.05,c[3]-.05,-7);squish(c[2],-6,.6);put(sfx,shimmer(),c[3],db(-4));pop(c[3],-6)
c=C['cross'];wh(c[1],-9);put(sfx,clank(1000,.2,.4),c[2]-.1,db(-5));boom(c[3]-.1,-1);put(sfx,clank(300,.4,.7),c[3]-.1,db(-3));put(sfx,shimmer(),c[3]+.3,db(-6))
c=C['twist'];rub(c[2]-.1,c[3]+.3,-7);sprg(c[2]+.3,-7,120);sprg(c[3],-4,170);sad(c[3]+.35)
c=C['press'];wh(c[2]-.15,-7);boom(c[2]+.1,-1);put(sfx,clank(280,.4,.7),c[2]+.1,db(-4));wh(c[3]+.2,-9);horn(c[3]+.6,-10)
c=C['roll'];roll(S['roll'],c[1]+.2,-9);put(sfx,clank(400,.3,.5),c[1]+.2,db(-6));wh(c[2]-.1,-8);put(sfx,clank(420,.3,.5),c[2]+.25,db(-6));put(sfx,clank(900,.2,.4),c[3]-.3,db(-6));press(c[3]-.1,c[3]+.3,-10)
c=C['spin'];roll(c[1]-.05,E['spin']-.35,-6);ratch(c[1],E['spin']-.35,18,-9);put(sfx,shimmer(),E['spin']-.35,db(-4))
c=C['reveal'];rub(S['reveal']+.1,c[1]+.3,-10);crunch(c[1]+.35,-5);bell(c[1]+.4,220,-10);t=c[2]-.06;press(t+.1,t+.75,-5);boom(t+.75,-1);put(sfx,shimmer(),t+.75,db(-3))
c=C['strong'];tick(c[1],900,-9);crunch(c[2],-9);pop(c[3],-5);put(sfx,shimmer(),c[3],db(-5))
ratch(S['end'],C['end'][2]+.1,16,-9);cheer()
c=C['gag'];wh(c[1],-10);tick(c[2],900,-7);wh(c[3]-.1,-8);tick(c[3]+.25,1300,-6);sprg(c[3]+.3,-7,220)
SEG=(('carve','glue'),('bend','bend'),('twist','press'))
CUT=((C['reveal'][2]-.30,C['reveal'][2]-.08),(C['gag'][3]+.75,END))
=====END=====
