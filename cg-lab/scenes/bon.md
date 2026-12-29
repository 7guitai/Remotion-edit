=====BUILD=====
export const BP=(()=>{const c=new THREE.CatmullRomCurve3([[.0,-.7],[.45,-.7],[.88,-.7],[.97,-.66],[1.0,-.56],[1.02,-.2],[.95,.2],[.76,.52],[.42,.71],[.2,.76],[0,.775]].map(p=>V(p[0],p[1],0)),false,'centripetal');return c.getSpacedPoints(46).map((p,i,a)=>[i==a.length-1?0:Math.max(0,p.x),p.y])})();
const domeS=()=>{const s=new THREE.Shape();s.moveTo(0,BP[0][1]);for(const p of BP)s.lineTo(p[0],p[1]);for(let i=BP.length-2;i>=0;i--)s.lineTo(-BP[i][0],BP[i][1]);s.closePath();return s};
export const AMB=[3.2,1.6,.35];
function buildMac(scene){place(scene,'kitchen');
 const choc=phy(0x5a2c14,.3,'ch',{clearcoat:1,clearcoatRoughness:.15}),chocF=phy(0x7a3e1e,.45,'cf');
 const crust=phy(0xfff4dc,.25,'cr',{clearcoat:1,clearcoatRoughness:.1}),crustF=phy(0xfffaf0,.35,'crf');
 const liq=phy(0xffa020,.08,'lq',{clearcoat:1,emissive:new THREE.Color(0xc06000),emissiveIntensity:.9});
 const lt=paint(512,512,(c,w,h)=>{const g=c.createLinearGradient(0,60,0,440);g.addColorStop(0,'#ffd257');g.addColorStop(.45,'#f79a1c');g.addColorStop(1,'#b24a06');c.fillStyle=g;c.fillRect(0,0,w,h);const r=rng(5);c.globalCompositeOperation='lighter';for(let i=0;i<16;i++){c.strokeStyle=`rgba(255,220,120,${.05+r()*.10})`;c.lineWidth=5+r()*16;c.beginPath();const y=150+r()*230;c.moveTo(40,y);c.bezierCurveTo(170,y-60+r()*120,330,y-60+r()*120,480,y);c.stroke()}const q=c.createRadialGradient(170,160,5,170,160,120);q.addColorStop(0,'rgba(255,255,230,.75)');q.addColorStop(1,'rgba(255,240,180,0)');c.fillStyle=q;c.fillRect(0,0,w,h)});lt.repeat.set(.5,.5);lt.offset.set(.5,.5);const liqF=phy(0xffffff,.08,'lqf',{clearcoat:1,map:lt,emissiveMap:lt,emissive:new THREE.Color(1,1,1),emissiveIntensity:.35});
 const pt=paint(512,512,(c,w,h)=>{c.fillStyle='#efe6d3';c.fillRect(0,0,w,h);const r=rng(9);for(let i=0;i<9000;i++){c.fillStyle=['#fffdf5','#d9ccb2','#f8f0de','#cbbd9f'][i%4];c.globalAlpha=.55;c.beginPath();c.arc(r()*w,r()*h,1+r()*2.6,0,6.28);c.fill()}});pt.wrapS=pt.wrapT=THREE.RepeatWrapping;const powder=phy(0xffffff,.9,'pwm',{clearcoat:0,map:pt}),red=phy(0xe53424,.3,'rd'),yel=phy(0xffc22e,.3,'yl'),blu=phy(0x2f7de0,.3,'bl'),dark=phy(0x23262e,.4,'dk'),wht=phy(0xffffff,.3,'wh');
 const gold=metal(0xffc94a,.25,'au',cap(1,.85,.4)),steel=metal(0xe6e2da,.3,'st',cap(.8,.8,.8));
 // bonbon cut-away: back half shell + flat cut face, three nested layers
 const half=lathe(BP,56,Math.PI/2,Math.PI),face=new THREE.ShapeGeometry(domeS(),24);
 {const g=G.bon=grp(scene);const L=(m,f,z)=>{const q=new THREE.Group();g.add(q);mm(half,m,q);const c=mm(face,f,q);c.position.z=z;return q};
  G.bK=L(choc,chocF,0);G.bC=L(crust,crustF,.03);G.bL=L(liq,liqF,.06)}
 G.ball=mm(new THREE.SphereGeometry(1,48,32),liq,scene);
 G.drp=new THREE.InstancedMesh(new THREE.SphereGeometry(1,12,8),liq,220);G.drp.frustumCulled=false;scene.add(G.drp);
 {const o=new THREE.OctahedronGeometry(1,0);o.scale(.5,1,.5);o.translate(0,1,0);G.crys=new THREE.InstancedMesh(o,phy(0xffffff,.15,'crs',{clearcoat:1,emissive:0xbfd8e8,emissiveIntensity:.45}),260);G.crys.castShadow=false;G.crys.frustumCulled=false;scene.add(G.crys)}
 // chocolate plates (wrap)
 for(const k of['plA','plB']){const g=G[k]=grp(scene);const p=mm(new THREE.BoxGeometry(2.6,.22,2.4),choc,g);p.position.x=1.3;for(let i=0;i<3;i++){const r=mm(new THREE.BoxGeometry(.08,.06,2.4),chocF,g);r.position.set(.45+i*.85,.13,0)}}
 // thermometer, base at origin
 {const g=G.thm=grp(scene);mm(new THREE.CylinderGeometry(.42,.42,5.4,32),glassMat('th'),g).position.y=3.2;mm(new THREE.SphereGeometry(.72,32,20),red,g).position.y=.6;
  const c=new THREE.CylinderGeometry(.22,.22,1,20);c.translate(0,.5,0);G.thC=mm(c,red,g);G.thC.position.y=.8;
  for(let i=0;i<9;i++){const b=mm(new THREE.BoxGeometry(i%2?.3:.55,.07,.07),dark,g);b.position.set(.55,1.3+i*.55,.2)}const p=mm(new THREE.BoxGeometry(1.6,5.8,.2),blu,g);p.position.set(0,3.1,-.5)}
 // syringe, needle tip at origin, pointing down
 {const g=G.syr=grp(scene);mm(new THREE.CylinderGeometry(.04,.06,1.4,10),steel,g).position.y=.7;mm(new THREE.CylinderGeometry(.18,.5,.4,24),glassMat('sy2'),g).position.y=1.5;
  mm(new THREE.CylinderGeometry(.58,.58,3.2,32,1,true),glassMat('sy'),g).position.y=3.3;const f=mm(new THREE.BoxGeometry(2,.16,.5),wht,g);f.position.y=4.9;
  const c=new THREE.CylinderGeometry(.5,.5,1,28);c.translate(0,.5,0);G.syL=mm(c,liq,g);G.syL.position.y=1.7;
  const p=G.plg=new THREE.Group();g.add(p);mm(new THREE.CylinderGeometry(.52,.52,.25,28),dark,p);const r=mm(new THREE.CylinderGeometry(.12,.12,3.2,12),wht,p);r.position.y=1.6;mm(new THREE.CylinderGeometry(.6,.6,.15,28),wht,p).position.y=3.2}
 // powder box: top surface at local y=1.6
 {const g=G.box=grp(scene);const w=std('Planks012',{color:0xffe0c0});const W=(a,b,c,x,y,z)=>{mm(boxUV(new THREE.BoxGeometry(a,b,c),.3),w,g).position.set(x,y,z)};W(6,.3,3.8,0,.15,0);W(6,1.7,.3,0,.85,-1.75);W(6,1.7,.3,0,.85,1.75);W(.3,1.7,3.8,-2.85,.85,0);W(.3,1.7,3.8,2.85,.85,0);
  G.pwd=mm(new THREE.BoxGeometry(5.4,1.3,3.2),powder,g);G.pwd.position.y=.95}
 {const h=new THREE.SphereGeometry(1,28,14,0,Math.PI*2,Math.PI/2,Math.PI/2);G.dent=new THREE.InstancedMesh(h,phy(0xd9d2c6,.9,'dn',{clearcoat:0}),12);G.dent.frustumCulled=false;scene.add(G.dent);
  const f=new THREE.SphereGeometry(1,28,14,0,Math.PI*2,Math.PI/2,Math.PI/2);G.fil=new THREE.InstancedMesh(f,liq,12);G.fil.frustumCulled=false;scene.add(G.fil)}
 G.lid=sbox(powder,scene);G.cur=sbox(choc,scene);G.slab=sbox(powder,scene);for(let i=0;i<3;i++)G['fr'+i]=sbox(std('Planks012',{color:0xffd9b0}),scene);
 // stamp: board bottom at origin, domes below
 {const g=G.mold=grp(scene);mm(new THREE.BoxGeometry(5,.35,1.2),yel,g).position.y=.18;const h=mm(new THREE.CylinderGeometry(.18,.18,1.6,16),red,g);h.position.set(0,1.1,0);mm(new THREE.SphereGeometry(.4,20,14),red,g).position.y=2;
  for(const x of[-1.6,0,1.6]){const d=mm(new THREE.SphereGeometry(.6,28,14,0,Math.PI*2,Math.PI/2,Math.PI/2),yel,g);d.position.set(x,0,0);d.scale.y=.8}}
 // pot with syrup + bottle
 {const g=G.pot=grp(scene);mm(lathe([[0,0],[1.9,0],[2.05,.2],[2.1,2.2],[2.25,2.3]],48),steel,g);G.potS=mm(new THREE.CylinderGeometry(2,2,.12,48),phy(0xffe08a,.1,'sy',{clearcoat:1,emissive:new THREE.Color(0x553300)}),g);G.potS.position.y=1.7;
  for(const s of[-1,1]){const h=mm(new THREE.BoxGeometry(1,.2,.3),dark,g);h.position.set(s*2.5,2,0)}}
 {const g=G.bot=grp(scene);mm(lathe([[0,0],[.75,0],[.8,.1],[.8,2.2],[.6,2.7],[.25,3],[.25,3.9],[.3,4]],40),phy(0x9a4a10,.1,'bt',{clearcoat:1,transparent:true,opacity:.85}),g);const l=mm(new THREE.CylinderGeometry(.82,.82,1,40,1,true),phy(0xf3e3b0,.6,'lb'),g);l.position.y=1.2;mm(new THREE.CylinderGeometry(.3,.3,.4,20),red,g).position.y=4.1}
 // sieve
 {const g=G.siv=grp(scene);mm(new THREE.TorusGeometry(2,.14,12,48),red,g).rotation.x=Math.PI/2;const m=mm(new THREE.CircleGeometry(2,48),phy(0xcfd6de,.5,'sv',{transparent:true,opacity:.6}),g);m.rotation.x=-Math.PI/2;const h=mm(new THREE.BoxGeometry(2,.18,.3),red,g);h.position.x=3}
 // clock face toward +z, centre at origin
 {const g=G.clk=grp(scene);const b=mm(new THREE.CylinderGeometry(2.4,2.4,.5,60),red,g);b.rotation.x=Math.PI/2;const f=mm(new THREE.CircleGeometry(2.1,60),wht,g);f.position.z=.26;
  for(let i=0;i<12;i++){const a=i/12*6.283,k=mm(new THREE.BoxGeometry(.14,i%3?.25:.45,.05),dark,g);k.position.set(Math.sin(a)*1.8,Math.cos(a)*1.8,.3);k.rotation.z=-a}
  const H=(l,w)=>{const q=new THREE.BoxGeometry(w,l,.06);q.translate(0,l/2-.15,0);const m=mm(q,dark,g);m.position.z=.34;return m};G.hH=H(1.1,.2);G.hM=H(1.7,.12);G.hM.position.z=.4;mm(new THREE.SphereGeometry(.18,16,12),red,g).position.z=.42}
 // car, wheels on the ground at origin
 {const g=G.car=grp(scene);const b=mm(new THREE.CapsuleGeometry(.8,3.6,8,24),blu,g);b.rotation.z=Math.PI/2;b.scale.set(1,1,1.45);b.position.y=1.25;const c=mm(new THREE.CapsuleGeometry(.75,1.4,8,20),glassMat('cw',0x9fd8ff,.6),g);c.rotation.z=Math.PI/2;c.scale.set(1,1,1.2);c.position.set(-.2,2.05,0);
  for(const x of[-1.6,1.6])for(const z of[-1.05,1.05]){const w=mm(new THREE.CylinderGeometry(.55,.55,.4,24),dark,g);w.rotation.x=Math.PI/2;w.position.set(x,.55,z)}for(const z of[-.7,.7]){const l=mm(new THREE.SphereGeometry(.2,14,10),glow(3,2.6,1.2),g);l.position.set(2.75,1.3,z)}}
 {const g=G.key=grp(scene);mm(new THREE.TorusGeometry(.4,.13,12,28),gold,g);const s=mm(new THREE.BoxGeometry(1.4,.22,.12),gold,g);s.position.x=1.1;for(const x of[1.4,1.7]){const t=mm(new THREE.BoxGeometry(.14,.3,.12),gold,g);t.position.set(x,-.22,0)}}
 const cy=new THREE.CylinderGeometry(1,1,1,10);const ckm=glow(.18,.1,.05);for(let i=0;i<8;i++)G['ck'+i]=mm(cy,ckm,scene);
}
=====MAIN=====
const BP=BB.BP,AM=BB.AMB,WH=[2.2,2.2,2.1],BR=[.35,.16,.06];
// bonbon cut-away. o.k choc layer, o.c crust 0..1, o.l liquid size, o.ly liquid fill, o.lo liquid offset, o.w wobble, o.lv liquid visible
const bon=(x,y,z,s,o={})=>{const g=show(G.bon,x,y,z,s);g.rotation.set(0,o.ry||0,o.rz||0);const L=o.l??.72,c=o.c??1;G.bK.visible=(o.k??1)>0;G.bK.scale.setScalar(1);
 G.bC.visible=c>.01;G.bC.scale.setScalar(lerp(L,.86,clamp(c)));G.bL.visible=(o.lv??1)>0&&(o.ly??1)>.01;const w=o.w||0,ly=o.ly??1;G.bL.scale.set(L*(1+.05*w),L*ly*(1-.05*w),L);G.bL.position.set(0,o.lo??-.7*L*(1-ly),0);return g};
const OUT=(()=>{const L=[...BP,...BP.slice(0,-1).reverse().map(p=>[-p[0],p[1]])],R=[],N=L.length-1;for(let i=0;i<200;i++){const f=i/200*N,k=Math.floor(f),q=f-k,a=L[k],b=L[k+1];const tx=b[0]-a[0],ty=b[1]-a[1],l=Math.hypot(tx,ty)||1;R.push([lerp(a[0],b[0],q),lerp(a[1],b[1],q),ty/l,-tx/l])}return R})();
// white crystals sprouting outward from the liquid outline, g 0..1
const crys=(x,y,z,s,L,g,sd=0,n=200)=>inst(G.crys,n,(o,i)=>{const p=OUT[(i*7+sd)%200],d=rv(i+sd+50),k=clamp(g*1.7-d*.7);if(k<=0)return false;const R=s*L;o.position.set(x+p[0]*R,y+p[1]*R,z+.07+rv(i+sd+90)*.1);o.rotation.z=Math.atan2(-p[2],p[3])+(rv(i+sd+20)-.5)*.9;const h=s*(.86-L)*.5*(.6+.7*rv(i+sd+30))*k;o.scale.set(h*1.1,h,h*1.1)});
const snow=(t,n=260,sd=0)=>{for(let i=0;i<n;i++){const p=(t*(.18+.1*rv(i+sd))+rv(i+sd+3))%1;gl((rv(i+sd+5)*2-1)*3.4+.3*Math.sin(t*2+i),FY+9-p*9,(rv(i+sd+7)-.3)*4,.07+.05*rv(i+sd+9),.9,WH)}};
const drips=(t,x,y,z,n,sp,sd=0,c=AM)=>{for(let i=0;i<n;i++){const p=(t*(1.1+.6*rv(i+sd))+rv(i+sd+2))%1;const yy=y-p*p*(y-FY);gl(x+(rv(i+sd+4)-.5)*sp+.3*p*(rv(i+sd+6)-.5),yy,z+(rv(i+sd+8)-.5)*.4,.09+.05*rv(i+sd),.9,c)}};
const puddle=(x,z,r)=>inst(G.fil,1,o=>{if(r<.02)return false;o.position.set(x,FY+.03,z);o.rotation.x=Math.PI;o.scale.set(r,.08,r*.7)});
const cut=(x0,x1,y0,y1)=>{G.slab.userData.box(x0,x1,y0,y1,-3.2,-.02);G.fr0.userData.box(x0-.35,x0,y0-.35,y1+.25,-3.3,.25);G.fr1.userData.box(x1,x1+.35,y0-.35,y1+.25,-3.3,.25);G.fr2.userData.box(x0,x1,y0-.35,y0,-3.3,.25)};
const SH={
 hook(t,S,E,c){const a=c[1]-.05,b=c[1]+.55,k=ss(a,b,t),y=FY+4.2;const s=2.7*(t>c[3]?swing(t,c[3],.14):1)*(t>c[2]?swing(t,c[2],.06):1);const h=land(t,S+.4,7);
  bon(0,y+h,0,s,{c:ss(c[2]-.2,c[2]+.4,t),lv:k>.97?1:0,w:Math.sin(t*7),ry:.2*Math.sin(t*1.6)});spark(t,S+.4,0,FY+1.8,1.5,60,900);
  if(k<.97&&t>a-.3){const yy=lerp(FY+9,y-.3,(k*k));show(G.ball,.2*Math.sin(t*4),yy,.3,1.25).scale.y=1.25*(1+.1*Math.sin(t*11))}
  if(t>b-.1)for(let i=0;i<40;i++){const q=i/40*6.283+t;gl(Math.cos(q)*2.1,y+Math.sin(q)*1.6,.6,.08,.8*ss(b-.1,b+.2,t),AM)}
  spark(t,b-.05,0,y,1,70,901,{c:AM});spark(t,c[3],0,y,1.2,140,902,{sp:7,c:GOLD});shake(t,c[3],.12,.4);if(t>c[3])ringL(t,0,y,1,3.0,GOLD,70,.9);
  camera((t-S)/(E-S),[[0,[-2.8,5.4,14.6],[0,4.2,0],46],[.5,[0,5.0,13.4],[0,4.2,0],46],[1,[2.6,5.8,14.4],[0,4.3,0],46]]);shake(t,S+.4,.15,.35);const j=t>c[3];two(t,j?'cheer':t>c[1]?'point':'carry',j?'dance':'akimbo',{a:{face:'joy'},b:{face:j?'joy':'smile'}})},
 wrap(t,S,E,c){const yb=FY+2.5,a=lerp(.12,1.15,eOut(ss(c[1]-.1,c[2]+.35,t)));show(G.plA,0,yb,0).rotation.z=Math.PI-a;show(G.plB,0,yb,0).rotation.z=a;
  const lk=ss(c[2]+.3,E,t),g=ss(c[3]-.15,c[3]+.3,t);const r=1.15*(1-.75*lk);const h=land(t,S+.45,6);show(G.ball,0,yb+.25+r*.85+h,.1,r).scale.x=r*(1+.12*Math.sin(t*9)+.3*g);spark(t,S+.45,0,yb+1,.6,40,910,{c:AM});
  if(t>c[2]+.3){jet([V(0,yb,.5),V(.12,yb-.9,.8),V(.3,FY+.1,1.1)],.08+.16*g);drips(t,0,yb-.1,.8,40+60*g,.6+1.4*g,911);for(const s of[-1,1])drips(t,s*1.9*Math.cos(a),yb+1.9*Math.sin(a),1.2,20*g,.2,912+s)}
  puddle(.3,1.1,2.2*lk);spark(t,c[3],0,FY+.3,1.1,70,913,{c:AM,up:3});shake(t,c[3],.1,.35);
  camera((t-S)/(E-S),[[0,[2.6,6.2,14],[0,3.6,0],46],[.5,[.8,5.0,13],[0,3.5,0],45],[1,[-2.4,4.6,13.6],[0,3.4,0],46]]);const j=t>c[3];two(t,j?'panic':'carry',j?'panic':'point',{a:{face:j?'shock':'smile'},b:{face:j?'shock':'joy'}})},
 freeze(t,S,E,c){U.uDusk.value=.3;const f=ss(c[1]-.2,c[3],t);show(G.thm,-1.7,FY+.4,.2,.95);G.thC.scale.y=Math.max(.15,lerp(4.4,.5,f)+.08*Math.sin(t*5));if(t>c[1])for(let i=0;i<30;i++){const q=(t*1.5+rv(i))%1;gl(-1.7+(rv(i+1)-.5)*1.4,FY+5.5-q*4,.6,.06,.8*Math.sin(q*3.14),CY)}
  const w=Math.sin(t*9)*(t>c[3]?1.4:.6);const b=show(G.ball,1.3,FY+3.3,.3,1.3);b.scale.set(1.3*(1+.08*w),1.3*(1-.1*w),1.3);for(const k of[c[2],c[3],c[3]+.5])burst(t,k,1.3,FY+4.5,.5,24,920+Math.round(k*10),{c:AM,sp:2,up:4,life:.6});
  ringL(t,1.3,FY+3.3,.9,1.6,CY,40,.5*ss(c[2]-.2,c[2],t)*(1-ss(c[3],c[3]+.3,t)));snow(t);spark(t,c[3],1.3,FY+3.3,1.4,60,925,{c:CY});
  camera((t-S)/(E-S),[[0,[-2.4,5.6,14],[0,4.0,0],46],[1,[1.8,4.8,13],[0,3.8,0],45]]);const j=.06*Math.sin(t*70);at(0,-3.9+j,2.6,.55,t>c[1]?'shrug':'akimbo',t,{face:'sad'});at(2,3.9-j,2.4,-.5,'panic',t,{face:t>c[3]?'shock':'sad'})},
 inject(t,S,E,c){const y=FY+3.5,s=2.6,top=y+.75*s*.86;const dn=ss(S+.1,c[1],t),up=ss(c[2]-.15,c[2]+.25,t),fl=ss(c[1]+.05,c[2]-.2,t),lk=ss(c[3]-.1,E,t);
  bon(0,y,0,s,{c:0,l:.82,ly:Math.max(.02,fl*(1-.45*lk)),w:Math.sin(t*8)*fl});const sy=show(G.syr,.0,lerp(top+4,top-.6,eOut(dn))+3.5*(up*up),.3,.95);G.plg.position.y=lerp(3.6,1.9,fl)-.0;G.syL.scale.y=lerp(1.7,.05,fl);sy.rotation.z=.05*Math.sin(t*3);
  if(t>c[1]+.05&&t<c[2])bub(t,0,y-1.3,y+.6,.4,20,.8,930);spark(t,c[1],0,top,.4,40,931);
  if(t>c[2]+.2){const g=ss(c[2]+.2,c[3]+.1,t),f=1.6+.4*Math.sin(t*20);jet([V(.05,top-.05,.35),V(.6*f,top+1.4*g,.5),V(1.7*f*g,top-.6,.7)],.06+.1*g);drips(t,1.9*g,top-.4,.8,50*g,.8,932);puddle(2.1,1,1.5*lk)}
  spark(t,c[3],0,top,.5,90,933,{c:AM,sp:6});shake(t,c[3],.12,.4);
  camera((t-S)/(E-S),[[0,[1.8,6.6,14],[0,4.6,0],46],[.6,[-1.2,5.4,13.2],[0,4.3,0],45],[1,[-2.6,5.0,14],[0,4.2,0],46]]);const j=t>c[3];two(t,j?'panic':'direct',j?'faint':'point',{a:{face:j?'shock':'smile'},b:{face:j?'shock':'joy'}})},
 idea(t,S,E,c){const y=FY+4.4+.3*Math.sin(t*2.2),r=1.55*swing(t,c[2],.1);const b=show(G.ball,0,y,.3,r);b.scale.y=r*(1+.05*Math.sin(t*5));
  for(let i=0;i<90;i++){const q=rv(i)*6.283+t*(.6+rv(i+1)),R=r+.4+rv(i+2)*1.2;gl(Math.cos(q)*R,y+Math.sin(q)*R*.9,.3+Math.sin(q)*.8,.06+.05*Math.abs(Math.sin(t*6+i)),.9,GOLD)}
  if(t>c[1]-.1)ringL(t,0,y,.4,r+.3,AM,60,.8*ss(c[1]-.1,c[1]+.2,t));spark(t,c[2],0,y,1,90,940,{c:GOLD,sp:6});
  inst(G.crys,140,(o,i)=>{const a=i/140*6.283,k=clamp((t-c[3]+.05)*2.4-rv(i+5)*.7);if(k<=0)return false;const R=r*.97;o.position.set(Math.cos(a)*R,y+Math.sin(a)*R,.4+rv(i+6)*.5);o.rotation.z=a-Math.PI/2+(rv(i+7)-.5)*.6;const h=.22*k*(.7+.6*rv(i+8));o.scale.setScalar(h)});spark(t,c[3]+.3,0,y,1.2,110,941,{c:WH,sp:7});
  camera((t-S)/(E-S),[[0,[0,4.6,13],[0,4.3,0],45],[.5,[2.4,5.8,13.6],[0,4.4,0],46],[1,[-1.4,6.4,14.4],[0,4.5,0],46]]);const j=t>c[2];two(t,j?'cheer':'point',j?'dance':'shrug',{a:{face:'joy'},b:{face:j?'joy':'shock'}})},
 powder(t,S,E,c){const TY=FY+.9+1.6*.9,k=ss(S,c[1]+.35,t);show(G.box,0,FY+.9,0,.9);G.pwd.scale.y=Math.max(.02,k);G.pwd.position.y=.3+.65*k;
  if(t<c[1]+.4)for(let i=0;i<200;i++){const p=(t*(.9+.4*rv(i))+rv(i+1))%1;gl((rv(i+2)-.5)*1.4+.6*Math.sin(t*3),lerp(FY+8,FY+.9+(.3+1.3*k)*.9,p),(rv(i+3)-.5)*1.2,.08,.9,WH)}
  const T=[c[2]-.05,c[3]+.05],Z=[-.6,.7];const d=Math.min(Math.abs(t-T[0]),Math.abs(t-T[1]))/.38;const row=t<(T[0]+T[1])/2?0:1;show(G.mold,.1*Math.sin(t*3),TY+.05+2.6*clamp(d)**2*(t>c[1]?1:2),Z[row],.9);
  inst(G.dent,6,(o,i)=>{const r=Math.floor(i/3);if(t<T[r])return false;o.position.set((i%3-1)*1.44,TY+.01,Z[r]);o.scale.set(.5,.36,.5)});
  for(let r=0;r<2;r++){spark(t,T[r],0,TY+.1,Z[r],60,950+r,{c:WH,sp:5,up:3});shake(t,T[r],.1,.3)}
  camera((t-S)/(E-S),[[0,[-1.6,10.6,9.6],[0,FY+2.2,0],46],[.5,[0,10.2,9],[0,FY+2.2,0],46],[1,[1.6,9.4,9.8],[0,FY+2.3,0],46]]);const j=t>T[1];two(t,t<c[1]?'carry':'crank',j?'cheer':'direct',{a:{face:'smile'},b:{face:j?'joy':'smile'}})},
 syrup(t,S,E,c){const px=-1.1,py=FY+1.25,s=.85,sy=py+1.7*s;show(G.pot,px,py,0,s);for(let i=0;i<60;i++){const q=(t*2+rv(i))%1;gl(px+(rv(i+1)-.5)*2.6,FY+.2+q*.9,(rv(i+2)-.5)*1.4,.13*(1-q)+.04,.9,HOT)}
  for(let i=0;i<34;i++){const q=(t*(1.4+rv(i))+rv(i+5))%1,a=rv(i+6)*6.283,r=Math.sqrt(rv(i+7))*1.5;gl(px+Math.cos(a)*r,sy+.05+q*.25,Math.sin(a)*r*.8,.1+.12*Math.sin(q*3.14),.85,[2.4,1.9,1])}steam(t,px,sy,0,40,1.2,3,.14,960);
  if(t<c[1]+.5&&t>c[1]-.4)for(let i=0;i<90;i++){const q=(t*1.6+rv(i+20))%1;gl(px+(rv(i+21)-.5)*.6,lerp(FY+7.5,sy,q),(rv(i+22)-.5)*.6,.07,.95,WH)}spark(t,c[1]+.3,px,sy,.2,40,961,{c:WH,up:3});
  const th=lerp(.35,2.05,eOut(ss(c[2]-.5,c[2],t)))+.06*Math.sin(t*6),bs=.55,bx=2.0,by=FY+4.4;const b=show(G.bot,bx,by,0,bs);b.rotation.z=th;const nx=bx-4*bs*Math.sin(th),ny=by+4*bs*Math.cos(th);
  if(t>c[2]-.05){jet([V(nx,ny,0),V(nx-.35,ny-.4,0),V(px+.6,sy,0)],.12);for(let i=0;i<14;i++)gl(lerp(nx,px+.6,i/13),lerp(ny,sy,i/13),.15,.12,.7,AM)}
  if(t>c[3]-.1)for(let k=0;k<3;k++)ringH(t*(2+k),px,sy+.08,0,.5+k*.45,k%2?AM:GOLD,40,.9*ss(c[3]-.1,c[3]+.2,t));spark(t,c[3],px,sy+.2,0,70,962,{c:GOLD});
  camera((t-S)/(E-S),[[0,[3.4,6.6,13.6],[0,3.7,0],46],[.55,[1.2,5.8,13],[0,3.6,0],45],[1,[-1.8,6.2,13.8],[0,3.7,0],46]]);const j=t>c[3];two(t,j?'crank':'carry',j?'cheer':'point',{a:{face:'smile'},b:{face:'joy'}})},
 pour(t,S,E,c){const TY=FY+.9+1.6*.9,Z=[-.6,.7];show(G.box,0,FY+.9,0,.9);const P=i=>[(i%3-1)*1.44,Z[Math.floor(i/3)]];const a0=c[2]-.35,d=(E-.15-a0)/6;
  inst(G.dent,6,(o,i)=>{const p=P(i);o.position.set(p[0],TY+.01,p[1]);o.scale.set(.5,.36,.5)});const F=i=>ss(a0+i*d+.05,a0+(i+1)*d,t);
  inst(G.fil,6,(o,i)=>{const k=F(i);if(k<.02)return false;const p=P(i);o.position.set(p[0],TY+.02,p[1]);o.scale.set(.47*Math.sqrt(k),.33*k,.47*Math.sqrt(k))});
  const j=clamp(Math.floor((t-a0)/d),0,5),p=P(j),q=clamp((t-a0)/d-j);const tgt=t<a0?P(0):p;const th=lerp(.4,1.95,ss(c[1]-.3,a0,t))+.05*Math.sin(t*5),bs=.5,hx=tgt[0]+.1,hy=TY+1.3;const bx=hx+4*bs*Math.sin(th),by=hy-4*bs*Math.cos(th);
  const b=show(G.bot,bx,by,tgt[1],bs);b.rotation.z=th;if(t>a0&&q<.92){jet([V(hx,hy,tgt[1]),V(tgt[0],TY+.6,tgt[1]),V(tgt[0],TY,tgt[1])],t<c[3]?.05:.09)}
  for(let i=0;i<6;i++)if(t>a0+(i+1)*d-.05)ringH(t,P(i)[0],TY+.05,P(i)[1],.5,GOLD,18,.6);spark(t,c[3],tgt[0],TY+.1,tgt[1],40,970,{c:AM});
  camera((t-S)/(E-S),[[0,[1.8,10.4,9.4],[0,FY+2.3,0],46],[1,[-1.6,9.6,9.8],[0,FY+2.2,.2],46]]);two(t,'direct','carry',{a:{face:'smile'},b:{face:t>c[3]?'joy':'smile'}})},
 cover(t,S,E,c){const TY=FY+.9+1.6*.9,Z=[-.6,.7];show(G.box,0,FY+.9,0,.9);const h=.5*ss(c[2]-.1,c[3]+.4,t);
  inst(G.dent,6,(o,i)=>{o.position.set((i%3-1)*1.44,TY+.01,Z[Math.floor(i/3)]);o.scale.set(.5,.36,.5)});inst(G.fil,6,(o,i)=>{if(h>.08)return false;o.position.set((i%3-1)*1.44,TY+.02,Z[Math.floor(i/3)]);o.scale.set(.47,.33,.47)});
  G.lid.userData.box(-2.43,2.43,TY,TY+Math.max(.006,h)+.04*Math.sin(t*8)*(h>0&&h<.5),-1.44,1.44);const sx=.25*Math.sin(t*22)*(t>c[1]-.2),yS=TY+2.7+.2*Math.sin(t*3);show(G.siv,sx,yS,0,1).rotation.z=.06*Math.sin(t*11);
  if(t>c[1]-.2)for(let i=0;i<300;i++){const q=(t*(1.2+.5*rv(i))+rv(i+1))%1,a=rv(i+2)*6.283,r=Math.sqrt(rv(i+3))*1.9;gl(sx+Math.cos(a)*r,lerp(yS,TY+h,q),Math.sin(a)*r*.75,.06,.9,WH)}
  spark(t,c[3],0,TY+.5,0,90,980,{c:WH,sp:6,up:3});shake(t,c[3],.1,.35);
  camera((t-S)/(E-S),[[0,[-2.2,9.0,10.6],[0,FY+2.6,0],46],[1,[1.4,9.8,9.6],[0,FY+2.4,0],46]]);const j=t>c[3];two(t,'crank',j?'cheer':'direct',{a:{face:'smile'},b:{face:j?'joy':'smile'}})},
 crystal(t,S,E,c){const y=FY+4.1,s=3.0,L=.72,g=ss(c[2]-.15,E-.1,t);cut(-3.6,3.6,FY+.3,FY+8.2);bon(0,y,0,s*swing(t,c[3],.03),{k:0,c:g,l:L,w:.3*Math.sin(t*4)});crys(0,y,0,s,L,g,0,220);
  if(t>c[1]-.1)for(let i=0;i<70;i++){const p=OUT[(i*3)%200],q=(t*.7+rv(i+40))%1,R=s*L*lerp(.15,.95,q);gl(p[0]*R,y+p[1]*R,.25,.07,.9*Math.sin(q*3.1)*ss(c[1]-.1,c[1]+.3,t),[3,3,2.6])}
  if(t>c[2]-.1&&t<c[3]+.3)for(let i=0;i<200;i+=4){const p=OUT[i];gl(p[0]*s*.9,y+p[1]*s*.9,.3,.1,.8*Math.abs(Math.sin(t*6-i*.1)),GOLD)}
  for(let i=0;i<6;i++)spark(t,c[2]+i*.35,(rv(i+70)-.5)*4,y+(rv(i+71)-.5)*3,.4,20,990+i,{c:[3,3,3],life:.4});
  camera((t-S)/(E-S),[[0,[-1.8,5.4,15],[0,4.3,0],46],[.6,[0,4.8,13.2],[0,4.2,0],45],[1,[1.6,4.6,12.4],[0,4.1,0],45]]);const j=t>c[3];two(t,j?'cheer':'point',j?'dance':'akimbo',{a:{face:'joy'},b:{face:j?'joy':'smile'}})},
 thin(t,S,E,c){const y=FY+4.0,s=3.0,L=.72,top=y+.66*s;cut(-3.6,3.6,FY+.3,FY+8.2);const k=t>c[3]-.05,lk=ss(c[3],E,t);bon(0,y,0,s*(k?swing(t,c[3]-.05,.05):1),{k:0,c:1,l:L,lo:.08-.25*lk,ly:1-.3*lk,w:Math.sin(t*6)*(.3+lk)});
  if(t>c[1]-.1&&t<c[3])ringL(t,0,top-.1,.5,.7,HOT,40,ss(c[1]-.1,c[1]+.2,t));if(t>c[2]-.1&&t<c[3])for(let i=0;i<20;i++)gl(-.9+i*.09,top+.1+.05*Math.sin(t*12+i),.5,.08,.9,HOT);
  const cr=ss(c[3]-.08,c[3]+.12,t);for(let i=0;i<8;i++){const x0=(i/8-.5)*2.4,x1=((i+1)/8-.5)*2.4;const z=(i%2?.12:-.12),z2=(i%2?-.12:.12);if(cr*8<=i){G['ck'+i].visible=false;continue}rod(G['ck'+i],V(x0,top+z,.45),V(x1,top+z2,.45),.035)}
  if(k){burst(t,c[3]-.05,0,top,.5,70,1000,{c:AM,sp:4,up:6,life:1});drips(t,1.9,top-.4,.8,60*lk+20,1.2,1001);drips(t,-1.9,top-.4,.8,40*lk+10,1.2,1002);puddle(0,1.2,2.4*lk)}spark(t,c[3]-.05,0,top,.6,80,1003,{c:HOT,sp:6});shake(t,c[3]-.05,.18,.45);
  camera((t-S)/(E-S),[[0,[1.6,6.4,13.4],[0,4.5,0],45],[.6,[0,6.0,12.6],[0,4.6,0],45],[1,[-2.2,5.2,14.2],[0,4.3,0],46]]);two(t,k?'panic':'point',k?'faint':'direct',{a:{face:k?'shock':'smile'},b:{face:k?'shock':'smile'}})},
 flip(t,S,E,c){const y=FY+4.0,s=2.8,L=.72,ly=.82,q=eOut(ss(c[2]-.1,c[3]+.45,t));cut(-3.6,3.6,FY+.3,FY+8.2);const lo=lerp(-.7*L*(1-ly),.75*L*(1-ly),ss(.35,.8,q));
  bon(0,y+.6*Math.sin(q*Math.PI),.2,s,{k:0,c:1,l:L,ly,lo,rz:Math.PI*q,w:Math.sin(t*7)*(q>0&&q<1?1:.3)});if(q>.1&&q<.95)bub(t,0,y-1.2,y+1.2,.6,24,1,1010);
  const ck=show(G.clk,1.8,FY+6.7,.6,.42*(t>c[1]-.1?swing(t,c[1]-.1,.2):0.001));G.hM.rotation.z=-t*9;G.hH.rotation.z=-t*.75;spark(t,c[1]-.1,1.8,FY+6.7,1,40,1011,{c:GOLD});ck.rotation.z=.08*Math.sin(t*4);
  for(let i=0;i<30;i++){const a=q*Math.PI+i/30*1.4;if(q>0&&q<1)gl(Math.cos(a+1)*3.3,y+Math.sin(a+1)*3.3,.6,.1,.9,GOLD)}spark(t,c[3]+.45,0,y,1,80,1012,{c:WH,sp:6});shake(t,c[3]+.45,.1,.35);
  camera((t-S)/(E-S),[[0,[-2.6,5.6,14.2],[0,4.3,0],46],[.5,[0,5.0,13.4],[0,4.2,0],45],[1,[2.4,5.8,14],[0,4.3,0],46]]);const j=t>c[3]+.4;two(t,t>c[2]-.1?'pull':'point',j?'cheer':'crank',{a:{face:'smile'},b:{face:j?'joy':'smile'}})},
 day(t,S,E,c){U.uDusk.value=.45-.45*Math.cos((t-S)*3.4);const r=.85*swing(t,S+.1,.1);show(G.clk,0,FY+5.9+.1*Math.sin(t*2),.3,r).rotation.z=.05*Math.sin(t*3);G.hM.rotation.z=-(t-S)*26;G.hH.rotation.z=-(t-S)*2.2;
  for(let i=0;i<50;i++){const a=-(t-S)*26+i*.02;gl(Math.sin(-a)*1.5*r,FY+5.9+Math.cos(a)*1.5*r,.9,.05,.5*(1-i/50),GOLD)}
  const y=FY+2.65,s=1.6,g=lerp(.6,1,ss(c[1]-.2,c[3]+.3,t));cut(-2.4,2.4,FY+1.2,FY+4.2);bon(0,y,.2,s*(t>c[3]?swing(t,c[3],.1):1),{k:0,c:g,l:.72,w:.4*Math.sin(t*5)});crys(0,y,.2,s,.72,g,40,160);
  if(t>c[1]-.1)ringL(t,0,y,.6,1.6,CY,50,.8*ss(c[1]-.1,c[1]+.2,t)*(1-ss(c[3],c[3]+.2,t)));spark(t,c[2],0,y,.8,40,1020,{c:AM});spark(t,c[3],0,y,.8,100,1021,{c:GOLD,sp:6});shake(t,c[3],.1,.35);if(t>c[3])ringL(t,0,y,.7,1.9,GOLD,60,.9);
  camera((t-S)/(E-S),[[0,[-2.2,5.8,14.6],[0,4.4,0],46],[.5,[.4,5.2,13.6],[0,4.3,0],46],[1,[2.4,5.6,14.4],[0,4.3,0],46]]);const j=t>c[3];two(t,j?'cheer':'shrug',j?'dance':'akimbo',{a:{face:j?'joy':'sad'},b:{face:j?'joy':'smile'}})},
 reveal(t,S,E,c){const x=t>c[2]-.05,y=FY+4.0;cut(-3.6,3.6,FY+.3,FY+8.2);
  if(!x){const sy=show(G.syr,.4*Math.sin(t*1.3),FY+2.2+.25*Math.sin(t*2),.5,.85);sy.rotation.z=.5+.1*Math.sin(t*1.7);G.plg.position.y=2.6;G.syL.scale.y=.8;if(t>c[1])cross(0,FY+4.2,1.4,1.9*ss(c[1],c[1]+.25,t));spark(t,c[1]+.05,0,FY+4.2,1.4,40,1030,{c:HOT})}
  else{const k=eOut(clamp((t-c[2]+.05)/.6)),s=3.0;bon(0,y,0,s*swing(t,c[2]-.05,.08),{k:0,c:k,l:.72,w:Math.sin(t*6)});crys(0,y,0,s,.72,k,80,220);ringL(t,0,y,.6,s*.95,GOLD,70,.9*(1-k*.5));for(let i=0;i<60;i++){const p=OUT[(i*3)%200],q=(t*2+rv(i+3))%1,R=s*lerp(.2,.72,q);gl(p[0]*R,y+p[1]*R,.3,.08,.9*(1-q),[3,3,2.6])}}
  spark(t,c[2]-.05,0,y,1.2,160,1031,{sp:8,c:GOLD});shake(t,c[2]-.05,.2,.45);
  camera((t-S)/(E-S),[[0,[-1.4,5.0,13.8],[0,4.2,0],46],[.62,[.2,4.8,13],[0,4.2,0],45],[1,[2.6,5.8,14.2],[0,4.3,0],46]]);two(t,x?'cheer':'shrug',x?'dance':'point',{a:{face:x?'joy':'sad'},b:{face:x?'joy':'shock'}})},
 choco(t,S,E,c){const y=FY+3.3,s=1.7,px=lerp(-2.3,2.3,eOut(ss(c[1]+.2,c[3]+.2,t)));G.cur.userData.box(-.35+.05*Math.sin(t*9),.35,FY+.3,FY+8.5,-1.6,1.6);
  bon(px,y+.15*Math.sin(t*4),0,s*(px>0?swing(t,(c[2]+c[3])/2,.1):.86),{k:px>0?1:0,c:1,l:.72,ry:.2*Math.sin(t*2)});
  if(t<c[1]+.4)smoke(t,px,y-.5,.4,40,1,1.6,[1,1,1],.4*ss(c[1]-.3,c[1],t),1040);
  for(let i=0;i<70;i++){const q=(t*1.6+rv(i))%1;gl((rv(i+1)-.5)*.8,FY+8.5-q*8.2,(rv(i+2)-.5)*3.2+.5,.12,.9,BR)}burst(t,(c[2]+c[3])/2-.1,0,y,.5,70,1041,{c:BR,sp:5,up:3,life:.7});
  if(px>.6)drips(t,px,y-1.1,0,20,1.4,1042,BR);spark(t,c[3]+.2,px,y+1,.5,80,1043,{c:GOLD});
  camera((t-S)/(E-S),[[0,[-3.0,5.4,14],[0,4.0,0],46],[.5,[0,5.0,13.4],[0,3.9,0],45],[1,[3.0,5.6,14.2],[.4,4.0,0],46]]);const j=t>c[3];two(t,t<c[1]+.3?'crank':'point',j?'cheer':'direct',{a:{face:'smile'},b:{face:j?'joy':'smile'}})},
 end(t,S,E,c){bon(0,FY+5,.4,2.5*swing(t,S+.1,.12),{k:1,c:1,ry:.45*Math.sin(t*2),w:Math.sin(t*6)*.5});conf(t,S-.1);spark(t,S+.05,0,FY+5,2,100,1050);ringL(t,0,FY+5,.6,2.9,GOLD,70,.85);
  [[0,-1.7,4.6,.1,'cheer'],[1,1.8,4.7,-.1,'dance'],[2,-3.3,3.4,.35,'dance'],[3,3.4,3.4,-.35,'cheer'],[4,-4.3,1.2,.4,'cheer'],[5,4.4,1.2,-.4,'dance']].forEach(([i,x,z,yw,p])=>at(i,x,z,yw,p,t,{face:'joy'}));
  camera((t-S)/(E-S),[[0,[-2.6,4.8,15],[0,5.0,0],48],[1,[2.6,7.2,17.5],[0,5.2,0],48]])},
 gag(t,S,E,c){const k=c[2]-.02,j=t>k;show(G.car,0,FY,-1.4,.9).rotation.y=.12*Math.sin(t*1.5)+.3;
  if(t<c[1]+.35){bon(-2.1,FY+2.9+.1*Math.sin(t*6),2.9,.32,{k:1})}spark(t,c[1]+.35,-2.1,FY+2.9,2.9,30,1060,{c:BR,life:.4});
  const u=eOut(clamp((t-k)/.3));const kx=lerp(-2.2,2.3,u),ky=FY+2.0+1.4*Math.sin(u*Math.PI)+.4*u;const ke=show(G.key,kx,ky+.05*Math.sin(t*8),3.2,.6);ke.rotation.z=t*(j?8:1)*(u<1?1:.1)+.3*Math.sin(t*5);
  if(j){cross(0,FY+2.6,.8,2.2*ss(k,k+.2,t));spark(t,k,0,FY+2.6,1,90,1061,{c:HOT,sp:6});shake(t,k,.15,.35)}
  camera((t-S)/(E-S),[[0,[-1.6,5.0,14],[0,3.6,0],46],[1,[1.2,4.6,13],[0,3.5,0],46]]);two(t,j?'shrug':t>c[1]?'bite':'walk',j?'tug':'point',{a:{face:j?'sad':'joy'},b:{face:j?'smile':'shock'}})}
};
for(const k in SH){const f=SH[k];SH[k]=(t,S,E,c)=>{U.uDusk.value=0;for(let i=0;i<8;i++)G['ck'+i].visible=false;return f(t,S,E,c)}}
=====MIX=====
c=C['hook'];S0=S['hook'];put(sfx,thud(60,.4,.7),S0+.4,db(-6));pop(S0+.45,-9);wh(c[1]-.3,-9);splash(c[1]+.5,-8,False);squish(c[1]+.5,-10,.3)
put(sfx,shimmer(),c[2],db(-9));boom(c[3],-6);pop(c[3],-5);put(sfx,shimmer(),c[3]+.05,db(-7))
c=C['wrap'];put(sfx,thud(70,.3,.6),S['wrap']+.45,db(-8));squish(S['wrap']+.5,-9,.3);rub(c[1]-.1,c[2]+.35,-13);put(sfx,wood(160),c[2]+.35,db(-8))
water(c[2]+.3,E['wrap'],-9);splash(c[3],-6,True);sprg(c[3]+.2,-12,220)
c=C['freeze'];hiss(S['freeze']+.1,E['freeze'],-17);tone(c[1]-.2,900,300,c[3]-c[1]+.2,-14)
for i in range(6):tick(c[1]+i*.3,1400-120*i,-16)
for k in(c[2],c[3],c[3]+.5):splash(k,-10,False)
glass(c[3],-11);rattle(c[1],E['freeze']-.1,-18,.05)
c=C['inject'];wh(S['inject']+.2,-10);put(sfx,clank(900,.2,.4),c[1],db(-8));press(c[1]+.05,c[2]-.2,-12);bubs(c[1]+.05,c[2]-.1,-15,10)
wh(c[2]-.1,-9);pop(c[2]+.2,-7);hiss(c[2]+.2,E['inject'],-10);splash(c[3],-6,False);water(c[3],E['inject'],-12)
c=C['idea'];put(sfx,shimmer(),S['idea']+.1,db(-12));bell(c[1],1320,-12);bell(c[2],1760,-9);pop(c[2],-8)
for i in range(8):tick(c[3]+i*.06,1500+90*i,-12)
put(sfx,shimmer(),c[3]+.3,db(-7))
c=C['powder'];rub(S['powder']+.05,c[1]+.4,-11);hiss(S['powder']+.05,c[1]+.4,-16)
for k in(c[2]-.05,c[3]+.05):wh(k-.3,-12);put(sfx,thud(55,.35,.6),k,db(-4));crunch(k,-9)
c=C['syrup'];motor(S['syrup'],E['syrup'],-20,60,70);bubs(S['syrup'],E['syrup'],-11,14);fizz(c[1]-.3,c[1]+.5,30,-14)
water(c[2]-.05,E['syrup'],-10);rub(c[3]-.1,E['syrup'],-14);bell(c[3],990,-14)
c=C['pour'];a0=c[2]-.35;d=(E['pour']-.15-a0)/6;water(a0,E['pour']-.1,-11)
for i in range(6):tick(a0+(i+1)*d-.05,700+80*i,-11);pop(a0+(i+1)*d-.05,-14)
c=C['cover'];rattle(c[1]-.2,E['cover'],-12,.04);hiss(c[1]-.2,E['cover'],-15);put(sfx,thud(65,.3,.5),c[3],db(-7));pop(c[3],-9)
c=C['crystal'];put(sfx,shimmer(),c[1],db(-14))
for i in range(14):t0=c[2]-.15+i*(E['crystal']-c[2])/14;tick(t0,900+60*i,-10);glass(t0+.03,-20)
for i in range(6):pop(c[2]+i*.35,-13)
bell(c[3],1180,-10);put(sfx,shimmer(),c[3]+.1,db(-9))
c=C['thin'];tone(c[1]-.1,500,520,.4,-16);tick(c[2],1200,-12);tick(c[2]+.15,1200,-12)
glass(c[3]-.05,-3);crunch(c[3]-.03,-5);splash(c[3]+.05,-6,True);water(c[3]+.1,E['thin'],-11);sad(c[3]+.4)
c=C['flip'];bell(c[1]-.1,1500,-12);ratch(c[1]-.1,c[1]+.4,8,-14);wh(c[2],-8);roll(c[2]-.1,c[3]+.45,-14);squish(c[2]+.3,-11,.5);put(sfx,thud(70,.3,.5),c[3]+.45,db(-7));pop(c[3]+.45,-9)
c=C['day'];ratch(S['day']+.05,E['day']-.1,40,-13);wh(S['day']+.3,-14);wh(S['day']+1.3,-14)
put(sfx,shimmer(),c[1],db(-12));pop(c[2],-12);boom(c[3],-8);bell(c[3],1320,-8)
c=C['reveal'];brushs(S['reveal']+.2,-16,.3);sprg(c[1]+.1,-14,180);tone(c[1]+.1,300,200,.4,-16)
t=c[2]-.05;wh(t-.05,-3);boom(t,-2);put(sfx,shimmer(),t,db(-4))
for i in range(10):tick(t+i*.05,600+90*i,-11);glass(t+i*.05,-22)
c=C['choco'];brushs(c[1],-9,.5);hiss(c[1],c[1]+.4,-17);water(S['choco']+.05,E['choco'],-12);splash((c[2]+c[3])/2-.1,-6,True);squish((c[2]+c[3])/2,-8,.4);bell(c[3]+.2,1180,-11)
c=C['end'];put(sfx,shimmer(),S['end']+.05,db(-9));put(sfx,thud(48,.6,.6),S['end']+.08,db(-6));cheer()
for i in range(24):tick(S['end']+.3+i*.08,900+30*i,-19)
c=C['gag'];boom(S['gag']+.1,-12);crunch(c[1]+.3,-7);crunch(c[1]+.5,-9);k=c[2]-.02;wh(k-.05,-6);put(sfx,clank(1800,.2,.4),k+.3,db(-6));horn(k,-4);sprg(k+.1,-8,150)
SEG=(('wrap','idea'),('thin','flip'))
CUT=((C['reveal'][1]+.05,C['reveal'][2]-.06),(C['gag'][2]-.08,END))
=====END=====
