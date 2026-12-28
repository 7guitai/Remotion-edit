import {THREE,V,clamp,lerp,ss,eOut,eIn,C,put,A,P,Z,TM,ICE,INK,RED,BLU,WH,F,fonts,S,g,label,reg,mesh,rbox,mat,glass,floor,boom,look,mix3,kick,pop,O,tx,eq,button,run,rv,ren} from '/core.js';
await fonts('球の体積どこから来た？円すい半球円柱残り同じ高さ半径名前なんでぴったり満杯出どころ切る輪円広さどこでも量だから役に立つ中の約次は貯金箱で見せる結局なにπr²³×−＋＝≒…・cmL0123456789.e/');
ren.localClippingEnabled=true;
const R=1.2,B0=.1,DS=THREE.DoubleSide;
const wmat=new THREE.MeshPhysicalMaterial({color:BLU,roughness:.12,clearcoat:1,transparent:true,opacity:.84,envMapIntensity:1.3});
// ---- 2D: a row of words and fractions, centred. item = [text or [num,den], colour, size, pop time]
const wd=(s,sz)=>{g.save();g.font=F(sz);const w=g.measureText(s).width;g.restore();return w};
const frac=([a,b],x,y,sz,c,k)=>{g.save();g.translate(x,y-sz*.32);g.scale(k,k);const n=sz*.64,w=Math.max(wd(a,n),wd(b,n))+sz*.14;g.fillStyle=ICE;g.fillRect(-w/2-sz*.05,-sz*.08,w+sz*.1,sz*.16);g.fillStyle=c;g.fillRect(-w/2,-sz*.035,w,sz*.07);tx(a,0,-sz*.1,n,c);tx(b,0,sz*.1+n*.73,n,c);g.restore()};
const fw=([a,b],sz)=>Math.max(wd(a,sz*.64),wd(b,sz*.64))+sz*.2;
const row=(items,y,o={})=>{const ws=items.map(([s,,sz])=>Array.isArray(s)?fw(s,sz):wd(s,sz)),gp=items.map((q,i)=>i?q[2]*(o.gap??.08):0);const W=ws.reduce((a,b)=>a+b,0)+gp.reduce((a,b)=>a+b,0),f=Math.min(1,(o.max||980)/W);let x=540-W*f/2;
 items.forEach(([s,c,sz,t0],i)=>{x+=gp[i]*f;const w=ws[i]*f,k=t0==null?1:pop(O.t,t0);if(k>0){if(Array.isArray(s))frac(s,x+w/2,y,sz*f,c,k);else tx(s,x+w/2,y,sz*f,c,{k,max:3000})}x+=w})};
// ---- the tank (cylinder, radius R, inside height R)
const TK=reg(new THREE.Group());{const w=mesh(new THREE.CylinderGeometry(R+.03,R+.03,R,72,1,true),glass({opacity:.24}),TK);w.position.y=B0+R/2;w.castShadow=false;const b=mesh(new THREE.CylinderGeometry(R+.1,R+.14,B0,72),mat(INK),TK);b.position.y=B0/2}
TK.rim=mesh(new THREE.TorusGeometry(R+.03,.05,14,80),mat(INK),TK);TK.rim.rotation.x=Math.PI/2;TK.rim.position.y=B0+R;
TK.w=mesh(new THREE.CylinderGeometry(R-.005,R-.005,1,72),wmat,TK);TK.w.castShadow=false;
TK.m=[1,2].map(i=>{const m=mesh(new THREE.TorusGeometry(R+.04,.022,8,80),mat(INK),TK);m.rotation.x=Math.PI/2;m.position.y=B0+R*i/3;return m});
const tank=(lv,x=0,o={})=>{TK.visible=true;TK.position.set(x,o.y||0,o.z||0);TK.w.visible=lv>.004;TK.w.scale.y=Math.max(.001,lv*R);TK.w.position.y=B0+lv*R/2;TK.rim.material.color.set(o.red?RED:INK);TK.rim.scale.setScalar(1+(o.red?.0:0));TK.m.forEach((m,i)=>m.visible=(o.marks??0)>i)};
// ---- the two cups. pivot = the lip; side +1 pours toward +x
const cupG=(kind,col)=>{const P0=reg(new THREE.Group()),I=new THREE.Group();P0.add(I);let sh,wt;
 if(kind=='cone'){sh=new THREE.ConeGeometry(R,R,72,1,true).rotateX(Math.PI).translate(0,-R/2,0);wt=new THREE.ConeGeometry(R*.96,R*.96,64).rotateX(Math.PI).translate(0,R*.48,0)}
 else{sh=new THREE.SphereGeometry(R,72,36,0,Math.PI*2,Math.PI/2,Math.PI/2);wt=new THREE.SphereGeometry(R*.96,64,32,0,Math.PI*2,Math.PI/2,Math.PI/2)}
 mesh(sh,mat(col,{side:DS}),I);const r=mesh(new THREE.TorusGeometry(R,.05,14,80),mat(col),I);r.rotation.x=Math.PI/2;
 const w=mesh(wt,wmat,I);w.castShadow=false;if(kind=='cone')w.position.y=-R*.98;else{const c=mesh(new THREE.CircleGeometry(R*.96,64).rotateX(-Math.PI/2),wmat,w);c.castShadow=false;w.position.y=-.04}
 return{P:P0,I,w,kind}};
const CN=cupG('cone',INK),HB=cupG('hemi',RED);
const cup=(c,x,y,tilt,side,fill=0,o={})=>{c.P.visible=true;c.P.position.set(x,y,o.z||0);c.P.rotation.set(0,0,-side*tilt);c.I.position.x=-side*R;c.w.visible=fill>.01&&tilt<.3;c.w.scale.setScalar(c.kind=='cone'?Math.cbrt(fill):1)};
const jets=[0,1].map(()=>{const m=mesh(new THREE.BufferGeometry(),wmat);m.castShadow=false;return reg(m)}),drops=[...Array(24)].map((_,i)=>reg(mesh(new THREE.SphereGeometry(.05+.04*rv(i),10,8),wmat)));
const jet=(i,x0,y0,x1,y1,t,side)=>{if(y0-y1<.08)return;const j=jets[i];j.visible=true;const cu=new THREE.CatmullRomCurve3([V(x0,y0,0),V(x0+side*.16,y0-.1,0),V(x1,lerp(y0,y1,.55),0),V(x1+.02*Math.sin(t*31+i),y1-.04,0)]);j.geometry.dispose();j.geometry=new THREE.TubeGeometry(cu,18,.08,10);
 for(let k=0;k<12;k++){const d=drops[i*12+k],u=(t*2.4+rv(k+i*12))%1;d.visible=true;d.position.set(x1+(rv(k+40)-.5)*1.2*u,y1+.03+(.9*u-1.1*u*u)*1.1*rv(k+9),(rv(k+70)-.5)*.5)}};
const surf=lv=>B0+lv*R;
// ---- solids for cutting: half ball (dome up) and cylinder with a cone taken out (B)
const pL=new THREE.Plane(V(0,-1,0),100),pU=new THREE.Plane(V(0,1,0),100);
const cm=(c,pl,o={})=>mat(c,{side:DS,clippingPlanes:[pl],clipShadows:true,...o});
const domeG=new THREE.SphereGeometry(R,72,36,0,Math.PI*2,0,Math.PI/2),capG=new THREE.CircleGeometry(R,72).rotateX(Math.PI/2);
const wallG=new THREE.CylinderGeometry(R,R,R,72,1,true).translate(0,R/2,0),holeG=new THREE.ConeGeometry(R,R,72,1,true).rotateX(Math.PI).translate(0,R/2,0);
const solid=(kind,m)=>{const G=reg(new THREE.Group());if(kind=='h'){mesh(domeG,m,G);mesh(capG,m,G)}else{mesh(wallG,m,G);mesh(capG,m,G);mesh(holeG,m,G)}return G};
const HL=solid('h',cm(RED,pL)),HU=solid('h',cm(RED,pU)),BL=solid('b',cm(BLU,pL)),BU=solid('b',cm(BLU,pU));
const HG=reg(new THREE.Group());{const m=cm(RED,pL,{transparent:true,opacity:.3,depthWrite:false,roughness:.1});const a=mesh(domeG,m,HG),b=mesh(capG,m,HG);a.castShadow=b.castShadow=false}
const plug=reg(mesh(new THREE.ConeGeometry(R*.99,R,72).rotateX(Math.PI).translate(0,R/2,0),mat(INK)));
const capD=reg(new THREE.Mesh(new THREE.CircleGeometry(1,72).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:RED,side:DS,toneMapped:false})));
const capR=reg(new THREE.Mesh(new THREE.BufferGeometry(),new THREE.MeshBasicMaterial({color:BLU,side:DS,toneMapped:false})));let capRk='';
const knife=reg(new THREE.Group());{const p=mesh(new THREE.BoxGeometry(6.6,.025,3.2),glass({opacity:.3,color:0xffffff}),knife);p.castShadow=false;const e=mesh(rbox(6.6,.07,.07,.3),mat(INK),knife);e.position.z=1.6}
const XS=1.6;
// cut at height h (local), top pieces lifted by lift; o.glass shows the half ball see-through
const cut=(h,lift,o={})=>{const top=h>=R-.001;pL.constant=top?100:h;pU.constant=-(h+lift);
 [[HL,-XS],[BL,XS]].forEach(([G,x])=>{G.visible=true;G.position.set(x,0,0)});if(o.glass){HL.visible=false;HG.visible=true;HG.position.set(-XS,0,0)}
 if(!top){[[HU,-XS],[BU,XS]].forEach(([G,x])=>{G.visible=true;G.position.set(x,lift,0)});const rd=Math.sqrt(Math.max(0,R*R-h*h));capD.visible=rd>.01&&!o.glass;capD.scale.set(rd,1,rd);capD.position.set(-XS,h+.003,0);
  const key=h.toFixed(3);if(key!=capRk){capRk=key;capR.geometry.dispose();capR.geometry=new THREE.RingGeometry(Math.max(.001,h),R,72).rotateX(-Math.PI/2)}capR.visible=true;capR.position.set(XS,h+.003,0)}};
// the lifted slices that turn to face us
const plD=reg(mesh(new THREE.CylinderGeometry(.8*R,.8*R,.08,72).rotateX(Math.PI/2),mat(RED))),plR=reg(mesh(new THREE.ExtrudeGeometry((()=>{const s=new THREE.Shape();s.absarc(0,0,R,0,Math.PI*2);const hh=new THREE.Path();hh.absarc(0,0,.6*R,0,Math.PI*2,true);s.holes.push(hh);return s})(),{depth:.08,bevelEnabled:false,curveSegments:72}).translate(0,0,-.04),mat(BLU)));
const plate=(m,x,y,u)=>{m.visible=true;m.position.set(x,y,lerp(0,.6,u));m.rotation.set(-Math.PI/2*(1-u),0,0)};
// numbers on the cut
const rod=(a,b,c=INK,r=.04)=>{const m=reg(mesh(new THREE.CylinderGeometry(r,r,1,12),mat(c)));m.a=a;m.b=b;return m};
const setRod=(m,a,b,u=1)=>{m.visible=u>0;const e=a.clone().lerp(b,clamp(u));const d=e.clone().sub(a),L=Math.max(.001,d.length());m.scale.set(1,L,1);m.position.copy(a).add(d.multiplyScalar(.5));m.quaternion.setFromUnitVectors(V(0,1,0),e.clone().sub(a).normalize())};
const tr=[rod(),rod(),rod()];tr[0].material.color.set(RED);
const lab=(s,z=.62,c=INK)=>reg(label(s,z,c,300,460));
const L10=lab('10'),L6=lab('6'),L8=lab('8',.62,RED),Lr10=lab('10',.75,WH),Lr6=lab('6',.7,WH),Ld8=lab('8',.8,WH),Lr=lab('r',.62),Lr2=lab('r',.62);
const showL=(l,p,s)=>{l.visible=s>0;l.scale.setScalar(Math.max(.01,s));l.position.copy(p);l.rotation.set(0,0,0)};
// stacked slices
const NS=6,TH=R/NS,stD=[],stR=[];for(let i=0;i<NS;i++){const y=(i+.5)*TH,rd=Math.sqrt(R*R-y*y);const d=reg(mesh(new THREE.CylinderGeometry(rd,rd,TH*.9,72),mat(RED)));stD.push(d);const s=new THREE.Shape();s.absarc(0,0,R,0,Math.PI*2);const hh=new THREE.Path();hh.absarc(0,0,y,0,Math.PI*2,true);s.holes.push(hh);stR.push(reg(mesh(new THREE.ExtrudeGeometry(s,{depth:TH*.9,bevelEnabled:false,curveSegments:72}).rotateX(-Math.PI/2).translate(0,-TH*.45,0),mat(BLU))))}
const stacks=(t0,t)=>{for(let i=0;i<NS;i++){const u=eOut((t-t0-i*.16)/.3);if(u<=0)continue;const y=(i+.5)*TH+(1-u)*3;stD[i].visible=stR[i].visible=true;stD[i].position.set(-XS,y,0);stR[i].position.set(XS,y,0)}};
// two half balls that make a ball
const HA=reg(new THREE.Group()),HBn=reg(new THREE.Group());[HA,HBn].forEach(G=>{mesh(domeG,mat(RED),G);mesh(capG,mat(RED,{side:DS}),G)});
// ---- soccer ball, glass so we see the inside
const RB=1.3,BALL=reg(new THREE.Group());{const s=mesh(new THREE.SphereGeometry(RB,72,48),glass({opacity:.2}),BALL);s.castShadow=false;const ph=(1+Math.sqrt(5))/2;[[0,1,ph],[0,-1,ph],[0,1,-ph],[0,-1,-ph],[1,ph,0],[-1,ph,0],[1,-ph,0],[-1,-ph,0],[ph,0,1],[-ph,0,1],[ph,0,-1],[-ph,0,-1]].forEach(d=>{const n=V(...d).normalize(),p=mesh(new THREE.CircleGeometry(.4,5),mat(INK,{side:DS}),BALL);p.position.copy(n.clone().multiplyScalar(RB*1.003));p.lookAt(n.clone().multiplyScalar(5));p.castShadow=false})}
const pB=new THREE.Plane(V(0,-1,0),100);const BW=mesh(new THREE.SphereGeometry(RB*.95,64,40),new THREE.MeshPhysicalMaterial({color:BLU,roughness:.12,clearcoat:1,transparent:true,opacity:.8,clippingPlanes:[pB]}),BALL);BW.castShadow=false;
const brod=mesh(new THREE.CylinderGeometry(.05,.05,RB*.95,12).rotateZ(Math.PI/2).translate(RB*.475,0,0),mat(RED),BALL);const bdot=mesh(new THREE.SphereGeometry(.1,16,12),mat(RED),BALL);
const L11=lab('11cm',.9,RED);
const capV=hh=>hh*hh*(3-hh)/4;const lvB=f=>{let a=0,b=2;for(let i=0;i<24;i++){const m=(a+b)/2;capV(m)<f?a=m:b=m}return(a+b)/2};
const ball=(x,y,rot,fill,o={})=>{BALL.visible=true;BALL.position.set(x,y,0);BALL.rotation.set(0,rot,0);BW.visible=fill>.003;pB.constant=y-RB*.95+RB*.95*lvB(fill);brod.visible=bdot.visible=(o.rod??0)>0;brod.scale.set(1,1,1)};
// 1 L boxes
const BX=[...Array(6)].map(()=>{const G=reg(new THREE.Group());const c=mesh(new THREE.BoxGeometry(.8,2.36,.8),glass({opacity:.22}),G);c.position.y=1.18+.08;c.castShadow=false;const b=mesh(rbox(.9,.08,.9,.3),mat(INK),G);b.position.y=.04;G.w=mesh(new THREE.BoxGeometry(.76,1,.76),wmat,G);G.w.castShadow=false;return G});
const boxes=(v,x0,s=1)=>BX.forEach((G,i)=>{G.visible=s>0;G.scale.setScalar(Math.max(.01,s));G.position.set(x0+(i%3)*1.0,0,i<3?.6:-.7);const f=clamp(v-i);G.w.visible=f>.003;G.w.scale.y=f*2.32;G.w.position.y=.08+f*1.16});
// ---- next: towers of coins under a ceiling
const VAL=[2,2.25,2.61,2.71],COIN=new THREE.CylinderGeometry(.42,.42,.1,40),coins=VAL.map(v=>[...Array(Math.round(v*9))].map(()=>reg(mesh(COIN,mat(RED,{roughness:.3,metalness:.2}))))),ceil=reg(mesh(rbox(5.2,.06,.06,.3),mat(INK))),LE=lab('2.718…',2.2,INK);
// ---- the person
const SHOTS=[
['q',0,t=>{const tf=P('q',1)+1.05,v=lerp(.3,1,ss(-.4,tf,t)),pour=t<tf-.05;tank(v,0,{red:t>tf});const lift=ss(tf+.1,tf+.7,t);[[CN,-1,1],[HB,1,-1]].forEach(([c,s,sd],i)=>{const tl=pour?1.5:lerp(1.5,0,ss(tf,tf+.6,t));const x=-s*(1.0+lift*1.0),y=surf(1)+.75+lift*.6;cup(c,x,y,tl,sd);if(pour)jet(i,x,y,x+sd*.22,surf(v),t,sd)});
 if(t>tf)boom(t-tf,0,surf(1),0,{n:26,c:[BLU,'#fff'],s:.6,v:.5});const q=ss(0,3,t);look([.3-.6*q,3.3-.3*q,18.2-1.4*q],[0,2.1,0],30)},t=>{row([['球',INK,130],['＝',INK,130],[['4','3'],RED,150],['πr³',INK,170]],285);tx('どこから来た？',540,500,120,INK)}],
['ans',A('ans')-.05,t=>{const u=t-A('ans');tank(1,0,{red:1});put(0,V(2.15,0,1.1),-.6,'cheer',t,{s:.95,face:'joy'});const a=-.15+.5*ss(0,2.3,u);look([Math.sin(a)*13.5,3.3+.6*ss(0,2.3,u),Math.cos(a)*13.5],[.5,1.3,0],30)},t=>{row([['円すい',INK,110,A('ans')],['＋',INK,110,A('ans')+.15],['半球',RED,110,A('ans')+.3],['＝',INK,110,A('ans')+.45],['満杯',BLU,110,A('ans')+.6]],285);row([[['4','3'],RED,170,P('ans',1)],['の出どころ',INK,130,P('ans',1)+.12]],525)}],
['r',A('r')-.05,t=>{const u=t-A('r'),c2=P('r',1),wide=ss(c2-.45,c2+.35,t);const X=2.65;tank(0,0);cup(CN,-X+R,R,0,1,0);cup(HB,X-R,R,0,-1,0);
 const s1=pop(t,P('r',0)+.35),s2=pop(t,P('r',0)+.9);setRod(tr[0],V(0,B0+R+.08,0),V(R,B0+R+.08,0),s1>0?eOut((t-P('r',0)-.3)/.4)*(1-wide):0);setRod(tr[1],V(-R-.28,B0,0),V(-R-.28,B0+R,0),s2>0?eOut((t-P('r',0)-.85)/.4)*(1-wide):0);tr[1].material.color.set(RED);
 showL(Lr,V(R/2,B0+R+.45,.2),s1*(1-wide)*1.4);showL(Lr2,V(-R-.75,B0+R/2,.2),s2*(1-wide)*1.4);[0,1,2].forEach(i=>{const k=pop(t,c2+[0,.55,1.15][i]);});
 const jb=i=>kick(t,c2+[.55,0,1.15][i],.25);CN.P.position.y+=jb(0);TK.position.y=jb(1);HB.P.position.y+=jb(2);
 look([lerp(.9,0,wide)+.3*Math.sin(u*.8),lerp(3.3,3.6,wide),lerp(12.5,18.4-.6*ss(c2,Z('r'),t),wide)],[lerp(-.25,0,wide),lerp(.95,.75,wide),0],30)},t=>{const c2=P('r',1);row([['高さ',INK,130,P('r',0)],['＝',INK,130,P('r',0)+.3],['半径',INK,130,P('r',0)+.5],['＝',INK,130,P('r',0)+.8],['r',RED,170,P('r',0)+.95]],285);if(t>c2-.1)row([['円すい',INK,110,c2+.55],['円柱',BLU,110,c2],['半球',RED,110,c2+1.15]],490,{gap:.4})}],
['cone',A('cone')-.05,t=>{const u=t-A('cone'),t0=A('cone')+.55,tf=P('cone',1)+.9,v=ss(t0+.25,tf,t)/3,tl=1.5*ss(t0-.4,t0+.2,t)*(1-ss(tf+.05,tf+.4,t));tank(v,0,{marks:t>P('cone',1)-.1?1:0});const x=-1.0,y=surf(1)+.75;cup(CN,lerp(-2.4,x,eOut(u/.5)),lerp(.8,y,eOut(u/.5)),tl,1,1-3*v);if(tl>1.2&&v<.333)jet(0,x,y,x+.22,surf(v),t,1);
 look([-1.0+.6*ss(0,2.6,u),3.4,18.2-1*ss(0,2.6,u)],[-.5,2.3,0],30)},t=>{row([['円柱',INK,120,A('cone')],['＝',INK,120,A('cone')+.12],['πr²×r',INK,120,A('cone')+.25]],285);row([['円すい',INK,140,P('cone',1)-.1],['＝',INK,140,P('cone',1)],[['1','3'],BLU,170,P('cone',1)+.1]],515)}],
['semi',A('semi')-.05,t=>{const u=t-A('semi'),t0=A('semi')+.5,tf=P('semi',1)+1.45,v=1/3+ss(t0+.3,tf,t)*2/3,tl=1.5*ss(t0-.4,t0+.25,t)*(1-ss(tf+.05,tf+.4,t));tank(v,0,{marks:1,red:t>tf});const x=1.0,y=surf(1)+.75;cup(HB,lerp(2.6,x,eOut(u/.5)),lerp(.8,y,eOut(u/.5)),tl,-1,v<.34?1:0);if(tl>1.2&&v<.999)jet(1,x,y,x-.22,surf(v),t,-1);if(t>tf)boom(t-tf,0,surf(1),0,{n:26,c:[RED,'#fff'],s:.6,v:.5});
 look([1.0-.8*ss(0,3.5,u),3.4,18.2-.8*ss(0,3.5,u)],[.5,2.3,0],30)},t=>{row([['残り',INK,130,A('semi')+.05],[['2','3'],BLU,170,A('semi')+.3]],285);row([['＝',INK,140,P('semi',1)],['半球',RED,140,P('semi',1)+.15]],515)}],
['calc',A('calc')-.05,t=>{const u=t-A('calc'),c2=P('calc',1),d=eOut((t-c2-.1)/.7);HA.visible=true;HA.rotation.set(Math.PI,0,0);HA.position.set(0,R,0);HA.scale.setScalar(1);HBn.visible=d>0;HBn.position.set(0,R+2.2*(1-d),0);HBn.rotation.set(0,0,(1-d)*2);const sp=t>c2+.8?(t-c2-.8)*.8:0;
 const rise=eOut(u/.5);HA.position.y=R+(1-rise)*-1.2;const jx=kick(t,c2+.8,.2);look([Math.sin(sp)*.8+jx,2.6+.3*rise,lerp(14,11.2,ss(0,4,u))],[0,1.15+.35*ss(c2,c2+.8,t),0],30)},t=>{const c2=P('calc',1);row([['半球',RED,130,A('calc')+.1],['＝',INK,130,A('calc')+.25],[['2','3'],RED,150,A('calc')+.4],['πr³',INK,150,A('calc')+.55]],285);row([['球',RED,150,c2+.1],['＝',INK,150,c2+.6],[['4','3'],RED,170,P('calc',1)+.9],['πr³',INK,170,c2+1.05]],520)}],
['how',A('how')-.05,t=>{const u=t-A('how');HA.visible=HBn.visible=true;HA.rotation.set(Math.PI,0,0);HA.position.set(-1.3,R*.8,-1.5);HA.scale.setScalar(.8);HBn.rotation.set(0,0,0);HBn.position.set(-1.3,R*.8,-1.5);HBn.scale.setScalar(.8);tank(1,1.5,{z:-1.6});put(0,V(0,0,.6),.1*Math.sin(t*2),'shrug',t,{s:1.45,face:'sad'});look([-.4+.5*ss(0,2.3,u),2.3,10.8],[0,2.15,0],30)},t=>{tx('でも、なんで',540,320,120,INK,{k:pop(t,A('how')+.05)});tx('ぴったり？',540,500,190,RED,{k:pop(t,P('how',1)+.05)})}],
['cmp',A('cmp')-.05,t=>{const u=t-A('cmp'),up=ss(A('cmp')+.4,A('cmp')+1.3,t),gone=ss(P('cmp',1)-.3,P('cmp',1)+.2,t);cut(R,0);HL.visible=false;const hs=pop(t,P('cmp',1)+.05);if(hs>0){HL.visible=true;HL.scale.setScalar(Math.max(.01,hs))}else HL.visible=false;
 plug.visible=gone<1;plug.position.set(XS+gone*3.5,up*1.9+gone*1.5,0);plug.rotation.z=-gone*1.2;const q=ss(0,3.4,u);look([lerp(3.2,.3,q),lerp(6.2,7.2,q),lerp(13,17,q)],[lerp(1.4,0,q),.55,0],30)},t=>{row([['円柱',BLU,130,A('cmp')+.05],['−',INK,130,A('cmp')+.25],['円すい',INK,130,A('cmp')+.45]],285);row([['＝',INK,150,P('cmp',1)],['半球',RED,150,P('cmp',1)+.1],['？',INK,150,P('cmp',1)+.25]],520)}],
['cut',A('cut')-.05,t=>{const u=t-A('cut'),h=.6*R,c2=P('cut',1),kx=lerp(-9,0,eOut((t-c2)/.75)),lift=.55*ss(c2+.75,c2+1.3,t);const done=kx>-.01;cut(done?h:R,done?lift:0);if(t>c2-.3){knife.visible=true;knife.position.set(kx,h,0)}
 look([lerp(-.6,.4,ss(0,2.6,u)),5.4,15.6],[0,.75,0],30)},t=>{tx('同じ高さで',540,330,140,INK,{k:pop(t,A('cut')+.05)});tx('横に切る',540,495,160,INK,{k:pop(t,P('cut',1)+.05)})}],
['num',A('num')-.05,t=>{const u=t-A('num'),h=.6*R,c1=P('num',0),c2=P('num',1);cut(h,.55+4*ss(A('num'),A('num')+.7,t),{glass:1});const o=V(-XS,0,0);const a=pop(t,c1+.25),b=pop(t,c2+.15),c=pop(t,c2+.75);
 setRod(tr[0],o,o.clone().add(V(.8*R,h,0)),eOut((t-c1-.2)/.5));setRod(tr[1],o,o.clone().add(V(0,h,0)),eOut((t-c2-.1)/.4));setRod(tr[2],o.clone().add(V(0,h,0)),o.clone().add(V(.8*R,h,0)),eOut((t-c2-.7)/.4));tr[1].material.color.set(INK);tr[2].material.color.set(RED);
 showL(L10,o.clone().add(V(.22,.52,.25)),a);showL(L6,o.clone().add(V(-.32,h/2,.25)),b);showL(L8,o.clone().add(V(.48,h+.38,.25)),c);capR.visible=true;
 const q=ss(0,2.6,u);look([lerp(-3.1,-2.6,q),lerp(2.2,2.7,q),lerp(8.4,7.8,q)],[-XS+.3,.75,0],30)},t=>{row([['r',INK,130,A('num')+.05],['＝',INK,130,A('num')+.15],['10',RED,150,A('num')+.3]],285);row([['高さ',INK,130,P('num',1)],['6',RED,150,P('num',1)+.15]],520)}],
['same',A('same')-.05,t=>{const u=t-A('same'),h=.6*R,up=eOut(u/.7);cut(h,.55);HU.visible=BU.visible=false;capD.visible=capR.visible=false;const yy=h+up*1.35,XP=1.6;plate(plD,-XP,yy,up);plate(plR,XP,yy,up);
 const f=up>.9;showL(Ld8,V(-XP+.4*R,yy+.14,.68),f?pop(t,A('same')+.7):0);showL(Lr10,V(XP,yy+.8*R,.68),f?pop(t,A('same')+.8):0);showL(Lr6,V(XP+.5,yy-.25,.68),f?pop(t,A('same')+.9):0);
 setRod(tr[0],V(-XP,yy,.66),V(-XP+.8*R,yy,.66),f?1:0);tr[0].material.color.set(WH);setRod(tr[1],V(XP,yy,.66),V(XP+.6*R*.7,yy-.6*R*.7,.66),f?1:0);tr[1].material.color.set(WH);
 look([.2*Math.sin(u),lerp(5,2.6,up),lerp(17,20.5,up)-.8*ss(.7,2.7,u)],[0,lerp(.75,1.45,up),0],30)},t=>{row([['8×8',RED,120,A('same')+.1],['＝',INK,120,A('same')+.3],['10×10−6×6',BLU,120,A('same')+.5]],320,{max:1000});row([['64π',RED,170,P('same',1)],['＝',INK,170,P('same',1)+.15],['64π',BLU,170,P('same',1)+.3]],520)}],
['every',A('every')-.05,t=>{const u=t-A('every'),c2=P('every',1),k=ss(A('every')+.1,c2-.15,t),hh=R*(.08+.86*(.5-.5*Math.cos(k*Math.PI*2.5))),st=t>c2-.05;
 if(!st){cut(hh,.35);knife.visible=true;knife.position.set(0,hh,0)}else stacks(c2-.05,t);
 look([lerp(-1,1,ss(0,3.6,u)),5.2,16.2],[0,.85,0],30)},t=>{const c2=P('every',1),k=ss(A('every')+.1,c2-.15,t),u=.08+.86*(.5-.5*Math.cos(k*Math.PI*2.5)),a=Math.round(100-(10*u)**2);
 if(t<c2-.05){tx('どこで切っても',540,320,120,INK,{k:pop(t,A('every')+.05)});row([[a+'π',RED,170],['＝',INK,170],[a+'π',BLU,170]],520)}else{tx('だから',540,320,120,INK,{k:pop(t,c2)});row([['半球',RED,130,c2+.3],['＝',INK,130,c2+.5],['円柱−円すい',BLU,130,c2+.7]],520)}}],
['use',A('use')-.05,t=>{const u=t-A('use');put(0,V(0,0,0),-.15,'akimbo',t,{s:1.45,face:'sad'});ball(1.35-u*.2,.55,-u*.6,0);BALL.scale.setScalar(.42);look([.6,2.3,10.4],[0,2.1,0],30)},t=>{tx('で、何の',540,320,130,INK,{k:pop(t,A('use')+.2)});tx('役に立つ？',540,500,190,INK,{k:pop(t,P('use',1)+.1)})}],
['u1',A('u1')-.05,t=>{const u=t-A('u1'),c2=P('u1',1);BALL.scale.setScalar(1);ball(0,RB,.3+u*.35,ss(c2+.1,c2+1.2,t),{rod:1});brod.scale.x=Math.max(.001,eOut((t-A('u1')-.25)/.5));bdot.visible=true;showL(L11,V(RB*.5,RB+.45,1.05),pop(t,A('u1')+.6));
 put(0,V(2.0,0,1.2),-.7,'point',t,{s:.85,side:-1});look([.4*Math.sin(u*.7),2.1,lerp(10.6,9.6,ss(0,2.6,u))],[.3,1.35,0],30)},t=>{row([['半径',INK,130,A('u1')+.1],['11cm',RED,150,A('u1')+.6]],285);row([[['4','3'],INK,150,P('u1',1)],['×π×11³',INK,130,P('u1',1)+.15]],520)}],
['u2',A('u2')-.05,t=>{const u=t-A('u2'),mv=eOut(u/.6),v=5.6*ss(A('u2')+.5,P('u2',1)+.9,t);BALL.scale.setScalar(1);ball(lerp(0,-2.0,mv),RB,.65+u*.3,1-v/5.6);boxes(v,.4,eOut((u-.1)/.4));
 look([lerp(0,-.2,mv),lerp(2.1,4.2,mv),lerp(9.6,20.5+.6*u,mv)],[lerp(.3,-.3,mv),lerp(1.35,.55,mv),0],30)},t=>{const v=5.6*ss(A('u2')+.5,P('u2',1)+.9,t);row([['1L',BLU,130,A('u2')+.3],['×',INK,130,A('u2')+.4],[v.toFixed(1),BLU,150,A('u2')+.5]],285);row([['約5.6L',RED,190,P('u2',1)+.1]],520)}],
['next',A('next')-.05,t=>{const u=t-A('next');VAL.forEach((v,j)=>{const n=coins[j].length,g0=A('next')+.2+j*.55;coins[j].forEach((c,i)=>{const s=clamp((t-g0)*n/0.55-i);if(s<=0)return;c.visible=true;c.position.set(-2.1+j*1.4,.05+i*.105+(1-eOut(s))*1.2,0);c.rotation.y=i*.7})});ceil.visible=t>A('next')+2.4;ceil.position.set(0,.05+2.718*9*.105,0);showL(LE,V(0,2.718*9*.105+.6,0),pop(t,A('next')+2.5));
 look([.3*Math.sin(u*.6),3.0,19.5-ss(0,5,u)],[0,1.75,0],30)},t=>{row([['次は',INK,130,A('next')+.1],['e',RED,200,A('next')+.3]],285);if(t<P('next',2)-.1)tx('貯金箱で見せる',540,495,130,INK,{k:pop(t,P('next',1))});else button(t,P('next',2),470)}]
];
run(SHOTS,()=>{S.fog.near=45;S.fog.far=120;pL.constant=100;pU.constant=100;pB.constant=100;BALL.scale.setScalar(1);CN.P.position.set(0,0,0);[HA,HBn].forEach(G=>G.scale.setScalar(1))});
