=====BUILD=====
export const TPT=[[0,0],[.36,0],[.36,.5],[.46,.56],[1,1.1],[1.03,1.4],[1.03,5.4],[1,5.6]],TPC=[...TPT,[.62,5.78],[.12,5.84]];
export const BT=.53,TOP=5.6;
const mkT=(par,mat,band,a=0,l=Math.PI*2,top=true,ox=0)=>{const g=new THREE.Group();par.add(g);const b=new THREE.Group();g.add(b);b.position.x=ox;
 mm(lathe(top?TPC:TPT,64,a,l),mat,b);if(band){mm(lathe([[1.05,2.9],[1.08,3.0],[1.08,4.0],[1.05,4.1]],64,a,l),band,b);mm(lathe([[1.05,4.3],[1.07,4.35],[1.07,4.6],[1.05,4.65]],64,a,l),band,b)}
 if(top&&l>6){const c=mm(new THREE.BoxGeometry(2.1,.5,.24),mat,b);c.position.y=5.9}return g};
function buildMac(scene){place(scene,'kitchen');
 const W_=phy(0xfbfbf6,.3,'pw',{clearcoat:.8}),R_=phy(0xe8202a,.3,'pr',{clearcoat:.8}),P_=phy(0xff8fb0,.3,'pp',{clearcoat:.8}),B_=phy(0x2f7df0,.3,'bb'),Y_=phy(0xffc21e,.4,'ty'),C_=phy(0xbff0ff,.5,'bc'),M_=phy(0xb8c2cc,.25,'mt',{clearcoat:1}),K_=phy(0x3a4656,.4,'kk'),T_=phy(0xdff1f7,.35,'tl'),Wd=phy(0xd9a35a,.5,'wd');
 const Gm=glassMat('tb',0xd8f2ff,.2);G.mat={W:W_,R:R_,P:P_};
 // tubes: closed, open top, back half, front half (hinge at +x), glass
 G.tA=mkT(scene,W_,R_);G.tB=mkT(scene,W_,R_);G.tO=mkT(scene,W_,R_,0,Math.PI*2,false);
 G.tH=mkT(scene,W_,R_,Math.PI/2,Math.PI,false);G.tF=mkT(scene,W_,R_,-Math.PI/2,Math.PI,false,-1.03);G.tX=mkT(scene,Gm,R_,0,Math.PI*2,false);
 // flattened, foldable tail for seal (pivot at bottom)
 {const g=G.fl=grp(scene);const b=mm(new THREE.BoxGeometry(2.12,.8,1),W_,g);b.position.y=.4;const s=mm(new THREE.BoxGeometry(2.14,.12,1.02),R_,g);s.position.y=.66}
 {const g=G.jaw=grp(scene);for(const s of[-1,1]){const j=mm(new THREE.BoxGeometry(2.8,.7,.6),M_,g);j.position.z=s*.3;j.name='j'+(s>0?'B':'A');const r=mm(new THREE.CylinderGeometry(.14,.14,3,14),K_,g);r.rotation.x=Math.PI/2;r.position.set(s*1.2,0,0)}G.jA=g.getObjectByName('jA');G.jB=g.getObjectByName('jB');
  const f=mm(new THREE.BoxGeometry(3.4,.4,3.4),K_,g);f.position.y=1.6;f.name='fr';const p=mm(new THREE.CylinderGeometry(.18,.18,1.3,14),M_,g);p.position.y=1.0}
 // toothbrush: head at origin, bristle top y=BT, handle towards -x
 {const g=G.tb=grp(scene);const h=mm(new THREE.CapsuleGeometry(.24,3.4,8,20),B_,g);h.rotation.z=Math.PI/2;h.position.set(-2.75,-.08,0);
  const nk=mm(new THREE.CylinderGeometry(.15,.2,1.0,16),B_,g);nk.rotation.z=Math.PI/2;nk.position.set(-.9,-.03,0);
  const hd=mm(new THREE.CapsuleGeometry(.3,1.2,8,20),B_,g);hd.rotation.z=Math.PI/2;hd.scale.set(.6,1,1);
  const bi=new THREE.InstancedMesh(new THREE.CylinderGeometry(.075,.075,.42,8),C_,24);const o=new THREE.Object3D();for(let i=0;i<24;i++){o.position.set((i%8-3.5)*.19,.32,(Math.floor(i/8)-1)*.17);o.updateMatrix();bi.setMatrixAt(i,o.matrix)}bi.castShadow=true;bi.frustumCulled=false;g.add(bi)}
 // paint brush: tip at origin, handle up
 {const g=G.pb=grp(scene);mm(lathe([[0,0],[.1,.1],[.2,.4],[.22,.7],[.16,.9]],24),R_,g);mm(lathe([[.17,.85],[.2,.9],[.2,1.4],[.15,1.45]],24),M_,g);const h=mm(new THREE.CylinderGeometry(.12,.17,3.2,18),Wd,g);h.position.y=3.0}
 // scissors: pivot at origin, blades along +x, G.sA/G.sB open with rotation.z
 {const g=G.sci=grp(scene);for(const k of['sA','sB']){const q=new THREE.Group();g.add(q);G[k]=q;const b=mm(new THREE.BoxGeometry(3.0,.12,.16),M_,q);b.position.x=1.5;const r=mm(new THREE.TorusGeometry(.42,.12,12,28),R_,q);r.position.x=-.75;r.position.y=k=='sA'?.35:-.35}mm(new THREE.CylinderGeometry(.12,.12,.4,12),K_,g).rotation.x=Math.PI/2}
 // blobs
 {const s=new THREE.SphereGeometry(1,40,28);const p=s.attributes.position;for(let i=0;i<p.count;i++){const v=V(p.getX(i),p.getY(i),p.getZ(i));v.multiplyScalar(1+.1*fbm(v.x*1.4,v.y*1.4,v.z*1.4,3));p.setXYZ(i,v.x,v.y,v.z)}s.computeVertexNormals();G.blW=mm(s,W_,scene);G.blR=mm(s,R_,scene)}
 // peaks (thick paste)
 {const P=[[0,0],[1,0],[1.02,.12],[.86,.35],[.62,.62],[.36,.95],[.16,1.25],[.04,1.45],[0,1.5]];G.pkW=mm(lathe(P,48),W_,scene);G.pkR=mm(lathe(P,48),R_,scene);G.plate=mm(lathe([[0,0],[2.9,0],[3.1,.2],[3.15,.3],[2.8,.18],[0,.18]],60),phy(0x6fd0ff,.3,'pl'),scene)}
 // instanced: spheres and cylinders in both colours, splats, nozzles
 const IM=(g,m,n)=>{const q=new THREE.InstancedMesh(g,m,n);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;scene.add(q);return q};
 const sp=new THREE.SphereGeometry(1,24,18),cy=new THREE.CylinderGeometry(1,1,1,40);
 G.bal=IM(sp,W_,30);G.balR=IM(sp,R_,40);G.cyW=IM(cy,W_,40);G.cyR=IM(cy,R_,40);G.spl=IM(sp,R_,90);G.nz=IM(new THREE.CylinderGeometry(.13,.2,1,16),M_,6);
 // sliced paste inside a cut tube, and extruded paste ribbons
 G.bW=sbox(W_,scene);G.bR1=sbox(R_,scene);G.bR2=sbox(R_,scene);G.bP=sbox(P_,scene);
 for(const k of['pW','pW2'])G[k]=mm(new THREE.BufferGeometry(),W_,scene);for(const k of['pR','pR2'])G[k]=mm(new THREE.BufferGeometry(),R_,scene);G.pP=mm(new THREE.BufferGeometry(),P_,scene);
 // tape bands
 for(const k of['tp1','tp2']){G[k]=mm(new THREE.CylinderGeometry(1,1,1,56,1,true),Y_,scene)}
 // sink, counter and mirror
 {const g=G.sink=grp(scene);const c=mm(new THREE.BoxGeometry(6.4,.4,3.2),T_,g);c.position.set(0,1.6,0);const fr=mm(new THREE.BoxGeometry(6.2,3.4,1.4),T_,g);fr.position.set(0,.7,0);
  const bw=mm(lathe([[0,0],[.9,.03],[1.35,.45],[1.5,.7],[1.42,.72],[1.25,.5],[.85,.15],[0,.12]],48),phy(0xffffff,.2,'bw',{clearcoat:1}),g);bw.position.set(0,1.8,.2);
  const fa=mm(new THREE.CylinderGeometry(.12,.14,1.2,16),M_,g);fa.position.set(0,2.4,-1.0);const sp2=mm(new THREE.BoxGeometry(.2,.2,.8),M_,g);sp2.position.set(0,2.95,-.65);
  const mf=mm(new THREE.BoxGeometry(4.6,3.6,.2),Y_,g);mf.position.set(0,5.3,-1.5);const mi=mm(new THREE.PlaneGeometry(4.2,3.2),new THREE.MeshBasicMaterial({color:new THREE.Color(.78,.9,1)}),g);mi.position.set(0,5.3,-1.38)}
}
=====MAIN=====
const {BT,TOP,TPT,FULL}=BB;
const D=v=>{U.uDusk.value=v};
const tube=(g,x,y,z,s=1,sq=0,ry=0,rz=0)=>{show(g,x,y,z,s);g.scale.set(s*(1+sq),s*(1-sq*.6),s*(1+sq));g.rotation.set(0,ry,rz);return g};
// centre line of extruded paste: down from the nozzle (h), quarter bend (R), then flat along d*x
const pth=(s,o)=>{const{x,y,h,R,d}=o;if(s<h)return{x,y:y-s,th:0};const A=R*Math.PI/2;if(s<h+A){const f=(s-h)/R;return{x:x+d*R*(1-Math.cos(f)),y:y-h-R*Math.sin(f),th:f*d}}return{x:x+d*(R+s-h-A),y:y-h-R,th:Math.PI/2*d}};
const rib=(m,o,s0,s1,r,sec=[FULL],wob=0)=>{m.visible=s1-s0>.02;if(!m.visible)return;sweep(m.geometry,sec,u=>{const s=lerp(s0,s1,u),p=pth(s,o);const tp=Math.sqrt(clamp((s1-s)/(r*.9)))*(o.c0?Math.sqrt(clamp((s-s0)/(r*.9))):1);const ro=r*(1+wob*Math.sin(s*7+(o.ph||0)))*Math.max(.05,tp);p.ro=ro;p.ri=o.ri?ro*o.ri:0;p.z=o.z||0;return p},44)};
const STR=[[-.28,.28],[1.29,1.85],[2.86,3.42],[4.43,4.99]];
const sRib=(o,s0,s1,r=.3)=>{rib(G.pW,o,s0,s1,r);rib(G.pR,{...o,ri:.6},s0,s1,r*1.05,STR)};
const B0={bx:.6,yb:FY+1.7,sb:1.5,nx:1.7,ny:FY+3.6,ts:.85,r:.3,R:.35};B0.h=B0.ny-(B0.yb+BT*B0.sb)-B0.r-B0.R;
const O0={x:B0.nx,y:B0.ny,h:B0.h,R:B0.R,d:-1};const EM=B0.h+B0.R*Math.PI/2+2.85;
const setup=(sq=0,bxo=0,g=G.tA)=>{tube(g,B0.nx,B0.ny,0,B0.ts,sq);show(G.tb,B0.bx+bxo,B0.yb,0,B0.sb)};
const arc=(t,t0,T,a,b,hh)=>{const u=clamp((t-t0)/T);const p=a.clone().lerp(b,u);p.y+=hh*4*u*(1-u);return[p,u]};
const strp=(x,y0,y1,z0,z1,s=1)=>{if(y1-y0<.01)return;const a=.36*s,b=.93*s;G.bW.userData.box(x-a,x+a,y0,y1,z0,z1);G.bR1.userData.box(x-b,x-a,y0,y1,z0,z1);G.bR2.userData.box(x+a,x+b,y0,y1,z0,z1)};
const SH={
 hook(t,S,E,c){D(0);const x0=.3,y0=FY+1.0,top=y0+TOP*1;tube(G.tO,x0,y0,0,1,t>c[3]?.06*Math.sin((t-c[3])*14)*Math.exp(-(t-c[3])*3):.02*Math.sin(t*5));
  [[G.blW,c[1]-.45,-2.6,900],[G.blR,c[2]-.45,2.8,901]].forEach(([m,t0,sx,sd])=>{if(t<t0-.6)return;const[p,u]=arc(t,t0,.45,V(sx,FY+3.4+.15*Math.sin(t*8),1.4),V(x0,top-.3,0),2.2);if(u<1)show(m,p.x,p.y,p.z,.55*(1+.08*Math.sin(t*12))).rotation.set(t*5,t*3,0);spark(t,t0+.45,x0,top,0,40,sd,{c:sd==900?[3,3,3]:HOT})});
  if(t>c[1]-.45&&t<c[2]-.45)ringH(t,x0,top+.1,0,1.1,[3,3,3],40,.6);if(t>c[2]-.45&&t<c[3])ringH(t,x0,top+.1,0,1.1,HOT,40,.6);
  const e=3.4*eOut(clamp((t-c[3]+.05)/.6));sRib({x:x0+.05,y:y0,h:.2,R:.45,d:1},0,e,.32);spark(t,c[3],x0+1.5,FY+.6,.4,90,902,{c:GOLD,sp:6});shake(t,c[3],.08);
  camera((t-S)/(E-S),[[0,[-2.2,5.2,12.6],[0,4.0,0],45],[.6,[.4,4.8,12],[.2,3.8,0],45],[1,[2.0,4.4,12.4],[.4,3.4,0],45]]);
  const j=t>c[3];put(1,V(-2.5,FY,1.8),.9,j?'cheer':(t<c[1]?'carry':'point'),t,{s:1.4,face:j?'joy':'smile'});put(3,V(2.6,FY,1.7),-.9,j?'dance':(t<c[2]-.4?'carry':'point'),t,{s:1.4,face:'joy'})},
 stack(t,S,E,c){D(0);const r3=t>c[3]-.05;setup(r3?.1*Math.exp(-(t-c[3])*4):.04*Math.sin(t*9)*(t>c[1]));const e=EM*ss(c[1]-.1,c[3]-.1,t);rib(G.pW,O0,0,e,.3,[FULL],.04);
  if(r3){const e2=1.7*eOut(clamp((t-c[3]+.05)/.35));rib(G.pR2,O0,0,e2,.48,[FULL],.12);spark(t,c[3],B0.nx-.3,B0.yb+1.1,.6,90,910,{c:HOT,sp:6});shake(t,c[3],.15)}
  if(t>c[2]-.1&&t<c[3])ringL(t,B0.nx-1.6,B0.yb+1.1,.4,.5,[3,3,3],30,.7);
  camera((t-S)/(E-S),[[0,[6.0,3.6,12.4],[.4,3.0,0],44],[.5,[4.4,3.8,12.8],[.4,3.0,0],44],[1,[3.6,4.2,12.2],[.4,3.2,0],44]]);
  const j=t>c[3];two(t,j?'panic':'crank',j?'shock':'point',{a:{face:j?'shock':'smile'},b:{face:j?'shock':'joy'}})},
 alt(t,S,E,c){D(0);const x0=0,y0=FY+.9,top=y0+TOP;tube(G.tX,x0,y0,0,1,0,.15*Math.sin(t*.9));const N=8,dt=(E-.35-c[2])/N;const tk=k=>c[2]-.1+k*dt;
  const sl=(o,k)=>{const t0=tk(k);if(t<t0-.3)return false;o.position.set(x0,y0+1.4+k*.5+.24+land(t,t0,3.2,.3),0);o.scale.set(.93,.46,.93);o.rotation.y=t};
  inst(G.cyW,20,(o,i)=>{if(i==0&&t<c[2]-.4){o.position.set(x0-1.3,top+1.4+.2*Math.sin(t*4),0);o.scale.set(.6,.3,.6);o.rotation.set(.4*Math.sin(t*3),0,.3);return}return i<N/2?sl(o,i*2):false});
  inst(G.cyR,20,(o,i)=>{if(i==0&&t<c[2]-.4){o.position.set(x0+1.3,top+1.4+.2*Math.cos(t*4),0);o.scale.set(.6,.3,.6);o.rotation.set(.4*Math.cos(t*3),0,-.3);return}return i<N/2?sl(o,i*2+1):false});
  for(let k=0;k<N;k++){spark(t,tk(k),x0,y0+1.4+k*.5+.5,1,22,920+k,{life:.35,c:k%2?HOT:[3,3,3]});shake(t,tk(k),.03,.15)}
  if(t>c[1]&&t<c[2]-.4){ringL(t,x0-1.3,top+1.4,0,.75,[3,3,3],30,.8);ringL(t,x0+1.3,top+1.4,0,.75,HOT,30,.8)}
  camera((t-S)/(E-S),[[0,[-2.6,5.2,12.2],[0,4.2,0],45],[.5,[0,5.8,12],[0,4.4,0],45],[1,[2.4,6.2,12.4],[0,4.6,0],45]]);
  const j=t>c[3];two(t,j?'cheer':'crank',j?'dance':'direct')},
 blink(t,S,E,c){D(0);const N=6,t1=c[1]-.15,dt=(E-.5-t1)/N,sp=.47;const off=u=>-sp*clamp((u-t1)/dt,0,N);const tk=k=>t1+k*dt;
  let sq=0;for(let k=0;k<N;k++)if(t>tk(k))sq=Math.max(sq,.12*Math.exp(-(t-tk(k))*8));setup(sq,off(t)+sp*1.5);
  const yr=B0.yb+BT*B0.sb+.32;const bl=(o,k)=>{const t0=tk(k);if(t<t0||k>=N)return false;o.position.set(B0.nx-.25+off(t)-off(t0),fall(t,t0,B0.ny-.2,yr),0);const s=.33*swing(t,t0+.05,.2);o.scale.set(s,s*.85,s)};
  inst(G.bal,3,(o,i)=>bl(o,i*2));inst(G.balR,3,(o,i)=>bl(o,i*2+1));
  for(let k=0;k<N;k++){spark(t,tk(k)+.05,B0.nx-.25,yr,.4,20,930+k,{life:.3,c:k%2?HOT:[3,3,3]});const u=t-tk(k);if(u>0&&u<.5)ringL(t,B0.nx-.25+off(t)-off(tk(k)),yr,.4,.5,k%2?HOT:[3,3,3],24,.9*(1-u*2))}
  camera((t-S)/(E-S),[[0,[-1.0,4.4,12.6],[.3,3.2,0],45],[.5,[.6,4.8,12.8],[.3,3.3,0],45],[1,[2.2,5.0,12.4],[.3,3.4,0],45]]);
  const j=t>c[3]-.1;two(t,j?'shrug':'crank',j?'shrug':'point',{a:{face:j?'sad':'smile'},b:{face:j?'sad':'shock'}})},
 brush(t,S,E,c){D(0);setup(.06*Math.exp(-(t-S-.2)*3)*(t>S+.2));const e=EM*eOut(clamp((t-S-.15)/(c[1]+.3-S)));rib(G.pW,O0,0,e,.3,[FULL],.04);
  const sa=B0.h+B0.R*Math.PI/2,P=Math.PI;const st=[[c[2]-.1,c[3]-.1,[[P-1.0,P-.45]],.12],[c[3],E-.15,[[P+.45,P+1.0]],-.12]];
  st.forEach(([a,b,sec,dz],i)=>{if(t<a-.3)return;const k=ss(a,b,t),sc=lerp(EM-.05,sa+.1,k);rib(i?G.pR2:G.pR,{...O0,ri:.82,c0:1},sc,EM-.05,.315,sec);if(t<b+.1){const p=pth(Math.max(sc,sa),O0);show(G.pb,p.x,p.y+.27+.4*(1-ss(a-.3,a,t)),dz+.05*Math.sin(t*30),.5).rotation.set(dz*2,0,-.5);gl(p.x,p.y+.3,dz,.12,.9,HOT)}spark(t,b,pth(sa+.1,O0).x,B0.yb+1.1,0,30,940+i,{c:HOT,life:.4})});
  camera((t-S)/(E-S),[[0,[1.4,13,8.5],[.4,2.4,0],45],[1,[-1.0,12.4,7.6],[.2,2.4,0],45]]);
  two(t,t>c[2]-.1?'crank':'point','point',{a:{face:'smile'},b:{face:t>c[3]?'smile':'joy'}})},
 mess(t,S,E,c){D(.12+.25*ss(c[2],c[3],t));show(G.sink,0,FY,0,1);const a=c[1]-.2,b=c[3]+.1;
  inst(G.spl,80,(o,i)=>{const t0=a+(b-a)*rv(i+3)*(i<20?.45:1);if(t<t0)return false;const s=swing(t,t0,.3)*(.18+.22*rv(i+7));
   if(i<30){o.position.set((rv(i+11)-.5)*4,FY+3.9+rv(i+12)*2.8,-1.33);o.scale.set(s*1.4,s,.03)}else if(i<55){o.position.set((rv(i+11)-.5)*5.6,FY+1.81,(rv(i+12)-.5)*2.6);o.scale.set(s*1.3,.03,s)}
   else if(i<70){o.position.set((rv(i+11)-.5)*1.3,FY+1.95+rv(i+12)*.35,.2+(rv(i+13)-.5)*.9);o.scale.set(s,.05,s)}else{o.position.set((rv(i+11)-.5)*4.4,FY+.02,1.6+rv(i+12)*2.2);o.scale.set(s*1.5,.02,s*1.5)}});
  for(let i=0;i<8;i++)spark(t,a+(b-a)*i/8,(rv(i+50)-.5)*4,FY+2+rv(i+51)*4,0,16,950+i,{c:HOT,life:.35});spark(t,c[3],0,FY+4.4,1,90,958,{c:HOT,sp:7});
  camera((t-S)/(E-S),[[0,[-3.6,6.4,15.2],[0,3.8,0],46],[1,[-1.4,5.8,16],[0,3.7,0],46]]);shake(t,c[3],.12);
  put(1,V(-.2,FY,2.6),.15*Math.sin(t*1.5),t>c[3]-.1?'faint':'shrug',t,{s:1.55,face:t>c[1]?'sad':'shock'});put(3,V(2.7,FY,2.8),-.7,t>c[2]?'panic':'point',t,{s:1.4,face:'shock'})},
 twin(t,S,E,c){D(0);const y0=FY+1.3,s=.95,q=ss(c[2]+.35,c[2]+.6,t)*(1-ss(E-.3,E,t));const sq=.1*q;tube(G.tA,-1.06,y0,0,s,sq,.1);tube(G.tB,1.06,y0,0,s,sq,-.1);
  [[G.tp1,c[1]-.1,y0+2.5],[G.tp2,c[1]+.3,y0+4.0]].forEach(([m,a,y],i)=>{const w=ss(a,a+.7,t);if(w<=0)return;show(m,0,y,0,1);m.scale.set(2.28*(1+.25*(1-w)),.5*w+.02,1.18*(1+.25*(1-w)));m.rotation.y=(1-w)*9;
   if(w<1)for(let k=0;k<14;k++){const an=t*9+k*.4;gl(Math.cos(an)*2.5,y+(rv(k+i*20)-.5)*.5,Math.sin(an)*1.3,.09,.8,GOLD)}spark(t,a+.7,0,y,1.3,40,960+i,{c:GOLD,life:.45})});
  const e=1.0*eOut(clamp((t-c[2]-.4)/.3));rib(G.pW,{x:-1.06,y:y0,h:3,R:.3,d:1},0,e,.28,[FULL],.05);rib(G.pR2,{x:1.06,y:y0,h:3,R:.3,d:1},0,e,.28,[FULL],.05);shake(t,c[2]+.4,.06);
  camera((t-S)/(E-S),[[0,[0,5.0,13.6],[0,4.0,0],45],[1,[.6,5.4,12.6],[0,4.1,0],45]]);
  const j=t>c[2]+.4;two(t,j?'pull':'crank',j?'pull':'crank',{a:{face:'smile'},b:{face:'joy'}})},
 lump(t,S,E,c){D(.1);const y0=FY+4.1,s=.8,yb=FY+1.4,xb=.4,bt=yb+BT*1.5;const g1=ss(c[1]-.15,c[2]+.4,t);
  tube(G.tA,-.95,y0,0,s,.03*Math.sin(t*4),.12);tube(G.tB,.95,y0,0,s,.22*g1*(1+.2*Math.sin(t*20))*(1-ss(c[3],E,t)*.6),-.12);G.tp1.visible=true;show(G.tp1,0,y0+2.1,0,1).scale.set(2.1,.4,1.05);show(G.tb,xb,yb,0,1.5);
  rib(G.pW,{x:-.95,y:y0,h:3,R:.3,d:1},0,.45,.24,[FULL],.05);
  const m=g1*swing(t,c[2],.08);if(m>0){show(G.pkR,.95,bt-.05,0,1).scale.set(1.25*m,1.9*m,.7*m);G.pkR.rotation.z=.08*Math.sin(t*3)}
  const top=bt+1.9*1.5*m*.9;if(t>c[1]-.15&&t<E-.4)rib(G.pR2,{x:.95,y:y0,h:6,R:.3,d:1},0,Math.max(.1,y0-top),.26+.06*g1,[FULL],.15);
  spark(t,c[1]-.05,.95,bt+.4,.5,60,970,{c:HOT,sp:6});shake(t,c[1]-.05,.1);
  inst(G.balR,30,(o,i)=>{const sd=i%2?1:-1,per=.7,u=((t-c[3]+.3)+rv(i)*per)%per;if(t<c[3]-.3)return false;const x=.95+sd*(1.2*m+.1),y=bt+.3-6*u*u;if(y<FY)return false;o.position.set(x+sd*.6*u,y,(rv(i+3)-.5)*.6);const r=.12+.08*rv(i+5);o.scale.set(r,r*1.4,r)});
  camera((t-S)/(E-S),[[0,[2.6,4.6,13.4],[.4,3.4,0],46],[1,[1.6,4.2,12.8],[.4,3.2,0],46]]);
  const j=t>c[2]-.05;two(t,j?'panic':'pull',j?'shock':'pull',{a:{face:j?'shock':'smile'},b:{face:j?'shock':'smile'}})},
 side(t,S,E,c){D(0);const x0=0,y0=FY+.9,s=1;tube(G.tH,x0,y0,0,s,0);const lv=ss(c[2]-.05,c[3]+.7,t),yA=y0+1.25,yB=yA+lv*(5.3-1.25);strp(x0,yA,yB,-.86,-.01);
  if(t>c[1]-.1&&t<c[2])ringL(t,x0,y0+3.2,.2,1.15,CY,50,.9*ss(c[1]-.1,c[1]+.1,t));
  if(lv>0&&lv<1)for(let i=0;i<30;i++){const lx=[-.65,0,.65][i%3];gl(x0+lx+(rv(i)-.5)*.3,yB+.15+rv(i+4)*.3,.1,.1,.9,i%3==1?[3,3,3]:HOT)}
  spark(t,c[3]+.7,x0,yB,.2,90,980,{c:GOLD,sp:6});
  camera((t-S)/(E-S),[[0,[-6.4,6.0,12],[0,4.1,0],45],[.5,[0,5.6,12.8],[0,4.1,0],45],[1,[5.6,6.4,12.2],[0,4.2,0],45]]);
  const j=t>c[3]+.6;two(t,j?'cheer':'point',j?'dance':'akimbo')},
 fill(t,S,E,c){D(0);const y0=FY+.6,top=y0+TOP,rz=(1-eOut(ss(S,c[1]+.1,t)))*1.3;tube(G.tO,0,y0,0,1,0,0,rz);
  const nd=ss(c[2]-.35,c[2]+.15,t),ny=top+3.2-2.4*nd,X=[-.65,0,.65];inst(G.nz,3,(o,i)=>{o.position.set(X[i],ny,0);o.scale.set(1,1.1,1)});
  const lv=ss(c[3]-.1,E-.1,t),yT=y0+1.25+lv*3.9;if(rz<.02)strp(0,y0+1.25,yT,-.86,.86);
  const fl=t>c[3]-.1;inst(G.cyW,2,(o,i)=>{if(i==0){o.position.set(0,ny+4,0);o.scale.set(.09,7,.09);return}if(!fl)return false;const h=ny-.55-yT;o.position.set(0,yT+h/2,0);o.scale.set(.1+.01*Math.sin(t*30),h,.1)});
  inst(G.cyR,4,(o,i)=>{const x=X[i%2?2:0];if(i<2){o.position.set(x,ny+4,0);o.scale.set(.09,7,.09);return}if(!fl)return false;const h=ny-.55-yT;o.position.set(x,yT+h/2,0);o.scale.set(.1+.01*Math.cos(t*30),h,.1)});
  spark(t,c[2]+.15,0,ny-.5,0,50,990,{c:CY});if(fl)for(let i=0;i<24;i++){const a=rv(i)*6.28,q=(t*2+rv(i+3))%1;gl(X[i%3]+Math.cos(a)*.3*q,yT+.05,Math.sin(a)*.3*q,.07,.8*(1-q),i%3==1?[3,3,3]:HOT)}
  camera((t-S)/(E-S),[[0,[1.0,14.5,6.0],[0,4.6,0],45],[.5,[0,14.2,5.2],[0,5.0,0],45],[1,[-.8,13.8,4.6],[0,5.2,0],45]]);
  two(t,t<c[1]?'carry':'crank',t>c[3]?'direct':'point')},
 watery(t,S,E,c){D(.15);const k=ss(c[2]-.2,c[2]+.4,t);setup(.12*k*(1+.3*Math.sin(t*14)),0,G.tX);const x0=B0.nx,ya=B0.ny+1.25*B0.ts,yb=B0.ny+5.3*B0.ts,mx=ss(c[2]-.1,c[3]+.3,t);
  if(mx<.6){G.bW.userData.box(x0-.82,x0-.02,ya,yb-.3*mx,-.5,.5);G.bR1.userData.box(x0+.02,x0+.82,ya,yb-.3*mx,-.5,.5)}else G.bP.userData.box(x0-.82,x0+.82,ya,yb-.6*mx,-.5,.5);
  const w=.8+6*mx;for(let i=0;i<220;i++){const h=rv(i),a=rv(i+300)*6.283+t*w*(1.2-h*.4),r=.2+.6*rv(i+600);const wh=i%2==0;const cl=wh?[lerp(2.4,2.6,mx),lerp(2.4,.9,mx),lerp(2.4,1.3,mx)]:[2.6,lerp(.3,.9,mx),lerp(.3,1.3,mx)];
   const xx=lerp(wh?-.42:.42,0,mx)+(mx>0?Math.cos(a)*r*mx:(rv(i+900)-.5)*.7),yy=lerp(ya,yb-.4,h)+.15*Math.sin(t*4+i);gl(x0+xx,yy,.62+Math.sin(a)*.2*mx,.09,.85,cl)}
  const e=EM*1.1*ss(c[2],c[3]+.4,t);rib(G.pP,{...O0,ph:t*6},0,e,.22,[FULL],.22);
  inst(G.balR,16,(o,i)=>{if(t<c[3])return false;const u=((t-c[3])*1.1+rv(i))%1,x=-.8-rv(i+2)*.6,y=B0.yb+.9-5*u*u;if(y<FY)return false;o.position.set(x,y,(rv(i+4)-.5)*.6);o.scale.setScalar(.1);return true});
  spark(t,c[2],x0,B0.ny,0,50,1000,{c:[3,1.2,1.6]});shake(t,c[2],.08);
  camera((t-S)/(E-S),[[0,[-2.4,5.2,12.6],[.6,4.0,0],45],[.5,[.2,4.8,12.4],[.6,3.8,0],45],[1,[2.6,4.6,12.8],[.4,3.4,0],45]]);
  const j=t>c[3]-.1;two(t,j?'panic':'crank',j?'shock':'point',{a:{face:j?'shock':'smile'},b:{face:j?'sad':'smile'}})},
 thick(t,S,E,c){D(0);const py=FY+1.6;show(G.plate,0,py,0,.95);const bt=py+.17;const h=ss(c[1]-.2,c[3],t),hs=lerp(.35,2.4,h)*swing(t,c[3],.1),bend=.18*Math.sin(t*2.2)*(t<c[3]?1:Math.exp(-(t-c[3])*2));
  for(const[m,x,ph]of[[G.pkW,-1.15,0],[G.pkR,1.15,1]]){show(m,x,bt,0,1).scale.set(1.15,hs*(1+.03*Math.sin(t*5+ph)),1.15);m.rotation.z=bend*(ph?-1:1)}
  const tipY=bt+1.5*hs,ly=tipY+(t<c[3]?.05:.05+2.6*eOut(clamp((t-c[3])/.5)));show(G.pb,-1.15-bend*1.5,ly,0,.55);
  if(t>c[1]-.2&&t<c[3]+.15){const g=t<c[3]?1:1-(t-c[3])/.15;inst(G.cyW,1,o=>{o.position.set(-1.15,(tipY+ly)/2,0);o.scale.set(.06*g+.01,Math.max(.01,ly-tipY),.06*g+.01)})}
  spark(t,c[3],-1.15,tipY,.3,50,1010,{c:GOLD});spark(t,c[3],1.15,tipY,.3,50,1011,{c:GOLD});
  camera((t-S)/(E-S),[[0,[-1.6,4.4,12.2],[0,3.4,0],45],[1,[1.2,4.8,12.0],[0,3.8,0],45]]);
  const j=t>c[3];two(t,j?'cheer':'pull',j?'dance':'pull',{a:{face:'joy'},b:{face:'joy'}})},
 flow(t,S,E,c){D(0);const k=ss(c[1]-.1,c[3]+.5,t);setup(.06*k*(1+.4*Math.sin(t*9)),0,G.tH);const s=B0.ts,x0=B0.nx,ya=B0.ny+1.25*s,yb=B0.ny+(5.3-1.2*k)*s;strp(x0,ya,yb,-.86*s,-.01,s);
  for(let i=0;i<36;i++){const lx=[-.65,0,.65][i%3]*s,q=(t*.9+rv(i))%1;gl(x0+lx,lerp(yb,ya,q),.08,.09,.9*Math.sin(q*3.14)*(k>0),i%3==1?[3,3,3]:HOT)}
  sRib(O0,0,EM*k,.3);if(t>c[2]&&t<c[3]+.6)for(let i=0;i<20;i++){const p=pth(EM*k*rv(i),O0);gl(p.x,p.y+.36,.2,.08,.7,GOLD)}spark(t,c[3]+.5,-1.2,B0.yb+1.1,.3,80,1020,{c:GOLD});
  camera((t-S)/(E-S),[[0,[-1.8,4.8,13],[.8,3.6,0],45],[1,[2.6,5.2,12.6],[.6,3.8,0],45]]);
  const j=t>c[3];two(t,j?'cheer':'crank',j?'dance':'point',{a:{face:'joy'},b:{face:'joy'}})},
 seal(t,S,E,c){D(0);const y0=FY+.6,top=y0+TOP;tube(G.tO,0,y0,0,1);const sq=ss(c[1]-.15,c[1]+.2,t),fo=eOut(ss(c[2]-.1,c[2]+.35,t)),p2=ss(c[3]-.15,c[3]+.05,t);
  const f=show(G.fl,0,top-.35,0,1);f.scale.set(1,1,lerp(2.06,.22,sq));f.rotation.x=-fo*2.6;
  const g=Math.max(sq*(1-ss(c[2]-.3,c[2]-.1,t)),p2);show(G.jaw,0,top+.05-fo*.25,-fo*.25,1);const zj=.12+.25+1.3*(1-g);G.jA.position.z=-zj;G.jB.position.z=zj;
  spark(t,c[1]+.2,0,top,0,60,1030,{c:GOLD});spark(t,c[3]+.05,0,top-.2,-.3,80,1031,{c:GOLD});
  camera((t-S)/(E-S),[[0,[7.4,6.2,11.2],[0,5.0,0],45],[1,[5.2,6.6,12.4],[0,5.2,0],45]]);shake(t,c[1]+.2,.08);shake(t,c[3]+.05,.12);
  put(1,V(-2.4,FY,1.6),.6,t>c[3]?'cheer':'crank',t,{s:1.4,face:'joy'});put(3,V(2.6,FY,1.0),-.4,t>c[2]?'point':'direct',t,{s:1.4})},
 reveal(t,S,E,c){D(.2*(1-ss(c[2]-.1,c[2]+.2,t)));const x0=0,y0=FY+1.2,ya=y0+1.25,yb=y0+5.3,a=c[2]-.05,x=t>a,k=x?eOut(clamp((t-a)/.5)):0;
  if(!x){tube(G.tA,x0,y0,0,1,.015*Math.sin(t*3),.25*Math.sin(t*.8));if(t>c[1])for(let i=0;i<30;i++){const q=(t*.6+i/30)%1;gl(x0+(rv(i)-.5)*2,lerp(ya,yb,q),1.2,.06,.5*Math.sin(q*3.14),CY)}}
  else{tube(G.tX,x0,y0,0,swing(t,a,.14),0,.25*Math.sin(t*.8)*(1-k));strp(x0,ya,yb,-.8,.8);ringL(t,x0,y0+3.3,1.3,1.2+k*2.6,GOLD,70,.9*(1-k*.7));for(let i=0;i<40;i++){const q=(t*1.2+rv(i))%1;gl(x0+[-.65,0,.65][i%3],lerp(yb,ya,q),1.0,.1,.9,i%3==1?[3,3,3]:HOT)}
   sRib({x:x0+.05,y:y0,h:.2,R:.45,d:1},0,2.6*k,.3)}
  spark(t,a,x0,y0+3.3,1.4,150,1040,{sp:8,c:GOLD});shake(t,a,.15,.4);
  camera((t-S)/(E-S),[[0,[-1.6,5.2,13.6],[0,4.2,0],46],[.62,[.2,5.0,12.8],[0,4.2,0],46],[1,[4.2,6.4,13.6],[0,4.2,0],46]]);
  two(t,x?'cheer':'point',x?'dance':'akimbo',{a:{face:x?'joy':'smile'},b:{face:x?'joy':'shock'}})},
 end(t,S,E,c){D(0);const xb=.3*Math.sin(t*2.4),yb=FY+4.0+.25*Math.sin(t*4.8),sb=1.5;const g=show(G.tb,xb+.6,yb,.6,sb*swing(t,S+.1,.1));g.rotation.z=.08*Math.sin(t*2.4);
  const by=yb+BT*sb+.3;sRib({x:xb+1.95,y:by+.001,h:0,R:.001,d:-1,z:.6},0,2.9,.3);conf(t,S-.1);spark(t,S+.05,xb,by,1,90,1050);
  [[0,-1.0,3.2,.2,'cheer'],[1,1.2,3.0,-.2,'dance'],[2,-2.6,2.2,.4,'dance'],[3,2.7,2.2,-.4,'cheer'],[4,-3.6,.8,.5,'cheer'],[5,3.7,.8,-.5,'dance']].forEach(([i,x,z,y,p])=>at(i,x,z,y,p,t,{face:'joy'}));
  camera((t-S)/(E-S),[[0,[-1.4,1.6,13.2],[0,4.6,0],48],[1,[1.6,2.4,14.4],[0,4.8,0],48]])},
 gag(t,S,E,c){D(0);const x0=-.3,y0=FY+.9,ya=y0+1.25,yb=y0+5.4,op=eOut(ss(c[2]-.05,c[2]+.35,t));tube(G.tH,x0,y0,0,1);strp(x0,ya,yb,-.86,-.01);
  const f=show(G.tF,x0+1.03,y0,0,1);f.rotation.y=1.9*op;
  if(t<c[2]+.1){const k=ss(c[1]-.2,c[2]-.1,t),sy=lerp(y0+6.4,y0+1.4,k);const s=show(G.sci,x0-1.03,sy,.3,.62);s.rotation.z=-Math.PI/2;const sn=.32*Math.abs(Math.sin(t*16))*(k>0&&k<1);G.sA.rotation.z=sn;G.sB.rotation.z=-sn;if(k>0&&k<1)gl(x0-1.03,sy-.2,.4,.12,.9,GOLD)}
  spark(t,c[2],x0,y0+3.3,.8,90,1060,{c:GOLD,sp:6});shake(t,c[2],.1);
  camera((t-S)/(E-S),[[0,[-2.4,5.4,13],[0,4.2,0],45],[1,[-.6,5.0,12.4],[-.2,4.0,0],45]]);
  const j=t>c[2];put(1,V(-2.5,FY,1.5),j?.7:1.0,j?'point':'direct',t,{s:1.45,face:j?'shock':'smile'});put(3,V(2.4,FY,2.2),-.7,j?'shrug':'akimbo',t,{s:1.4,face:j?'smile':'joy'})}
};
=====MIX=====
c=C['hook'];wh(c[1]-.45,-9);squish(c[1],-5,.3);put(sfx,thud(70,.3,.6),c[1],db(-8));wh(c[2]-.45,-9);squish(c[2],-5,.3);put(sfx,thud(64,.3,.6),c[2],db(-8))
squish(c[3],-4,.5);put(sfx,shimmer(),c[3],db(-7));pop(c[3]+.05,-6)
c=C['stack'];press(c[1]-.1,c[3]-.1,-12);squish(c[1],-9,c[3]-c[1]-.1);squish(c[3],-2,.4);boom(c[3],-6);sprg(c[3]+.2,-11,200)
c=C['alt'];Nb=8;dt=(E['alt']-.35-c[2])/Nb
for k in range(Nb):t=c[2]-.1+k*dt;wh(t-.25,-15);put(sfx,thud(90+10*k,.2,.5),t,db(-8));tick(t,500+60*k,-9)
put(sfx,shimmer(),c[1],db(-12))
c=C['blink'];t1=c[1]-.15;dt=(E['blink']-.5-t1)/6
for k in range(6):squish(t1+k*dt,-7,.2);pop(t1+k*dt+.05,-6);bell(t1+k*dt+.06,[880,660][k%2],-12)
sad(c[3]+.1)
c=C['brush'];squish(S['brush']+.2,-7,c[1]+.1-S['brush']);rub(c[2]-.1,c[3]-.1,-9);rub(c[3],E['brush']-.15,-9);tick(c[3]-.1,900,-10);tick(E['brush']-.15,1000,-10)
c=C['mess'];a=c[1]-.2;b=c[3]+.1
for i in range(8):squish(a+(b-a)*i/8,-8,.15);splash(a+(b-a)*i/8+.03,-14,False)
boom(c[3],-6);sad(c[3]+.2)
c=C['twin'];rattle(c[1]-.1,c[1]+.6,-12,.05);rattle(c[1]+.3,c[1]+1.0,-12,.05);tick(c[1]+.6,1200,-9);tick(c[1]+1.0,1300,-9);squish(c[2]+.4,-6,.4);pop(c[2]+.7,-8)
c=C['lump'];squish(c[1]-.15,-2,.8);boom(c[1]-.05,-4);press(c[1],c[2]+.4,-10);squish(c[2],-5,.5);bubs(c[3]-.3,E['lump'],-14,6);sprg(c[3]+.1,-11,160)
c=C['side'];put(sfx,shimmer(),c[1]-.1,db(-12));press(c[2]-.05,c[3]+.7,-11);squish(c[2],-9,c[3]+.6-c[2]);pop(c[3]+.7,-5);put(sfx,shimmer(),c[3]+.7,db(-9))
c=C['fill'];wh(S['fill']+.1,-9);put(sfx,thud(70,.3,.6),c[1]+.1,db(-7));motor(c[2]-.35,c[2]+.15,-12,180,320);put(sfx,clank(700,.3,.5),c[2]+.15,db(-8));squish(c[3]-.1,-8,E['fill']-c[3]);press(c[3]-.1,E['fill']-.1,-13)
c=C['watery'];water(S['watery'],c[2],-14);splash(c[2],-6,True);water(c[2],E['watery'],-9);squish(c[2],-5,.6);sad(c[3]+.2)
c=C['thick'];squish(c[1]-.2,-7,c[3]-c[1]+.2);sprg(c[2],-14,140);pop(c[3],-4);put(sfx,shimmer(),c[3],db(-9))
c=C['flow'];press(c[1]-.1,c[3]+.5,-11);squish(c[1],-8,c[3]+.4-c[1]);put(sfx,shimmer(),c[3]+.5,db(-7));bell(c[3]+.5,1046,-12)
c=C['seal'];motor(c[1]-.4,c[1]+.2,-13,120,220);put(sfx,clank(420,.4,.6),c[1]+.2,db(-5));wh(c[2]-.1,-9);put(sfx,thud(80,.3,.6),c[2]+.35,db(-8));put(sfx,clank(380,.4,.6),c[3]+.05,db(-4));pop(c[3]+.1,-8)
c=C['reveal'];hiss(S['reveal']+.1,c[1]+.5,-20);tone(c[1],300,600,.8,-16);t=c[2]-.05;wh(t-.05,-3);boom(t,-2);put(sfx,shimmer(),t,db(-4))
for i in range(6):pop(t+.1+i*.06,-11);tick(t+.1+i*.06,600+90*i,-12)
c=C['end'];put(sfx,shimmer(),S['end']+.05,db(-10));put(sfx,thud(50,.5,.6),S['end']+.08,db(-6));cheer()
for i in range(20):tick(S['end']+.3+i*.09,rng.uniform(900,1700),-19)
c=C['gag']
for i in range(10):tick(c[1]-.2+i*(c[2]-c[1]+.1)/10,1500,-9);crunch(c[1]-.2+i*(c[2]-c[1]+.1)/10,-15)
wh(c[2],-6);sprg(c[2]+.1,-7,190);bounce(c[2]+.4,-10)
SEG=(('stack','alt'),('mess','side'),('watery','thick'))
CUT=((C['reveal'][2]-.35,C['reveal'][2]-.06),(C['gag'][2]-.08,END))
=====END=====
