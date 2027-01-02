// 棒人間。関節は手足の先の位置から自動で決まる（2本の骨のIK）。全長 約1.8、正面は +z
import * as K from './kit.js';
const {THREE,mesh,cl,lerp,cvt}=K;const V=(x,y,z)=>new THREE.Vector3(x,y,z),PI=Math.PI;
const white=new THREE.MeshStandardMaterial({color:0xffffff,emissive:0xffffff,emissiveIntensity:.20,roughness:.75});
const ink=new THREE.MeshBasicMaterial({color:0x0c0c10,side:THREE.BackSide});
const FACE={};
function draw(n){return cvt(256,256,g=>{g.lineCap=g.lineJoin='round';g.strokeStyle=g.fillStyle='#111';g.lineWidth=11;
 const eye=(f)=>{for(const x of[84,172])f(x,112)},dot=(r=13)=>eye((x,y)=>{g.beginPath();g.ellipse(x,y,r,r*1.35,0,0,7);g.fill()}),ln=(...a)=>{g.beginPath();g.moveTo(a[0],a[1]);for(let i=2;i<a.length;i+=2)g.lineTo(a[i],a[i+1]);g.stroke()},arc=(x,y,r,a,b)=>{g.beginPath();g.arc(x,y,r,a,b);g.stroke()};
 const F={n(){dot();ln(112,172,146,172)},blink(){eye((x,y)=>ln(x-16,y+4,x+16,y+4));ln(112,172,146,172)},
 smile(){dot();arc(128,146,38,.35,PI-.35)},happy(){eye((x,y)=>arc(x,y+10,17,PI+.2,-.2));g.beginPath();g.arc(128,150,36,0,PI);g.closePath();g.fill()},
 talk(){dot();g.beginPath();g.ellipse(128,176,24,20,0,0,7);g.fill()},
 shock(){eye((x,y)=>{g.fillStyle='#fff';g.beginPath();g.arc(x,y,26,0,7);g.fill();g.stroke();g.fillStyle='#111';g.beginPath();g.arc(x,y,7,0,7);g.fill()});g.beginPath();g.ellipse(128,188,20,30,0,0,7);g.fill()},
 flat(){eye((x,y)=>{ln(x-22,y-8,x+22,y-8);g.beginPath();g.arc(x,y,11,0,PI);g.fill()});ln(106,176,150,176)},
 sad(){dot();ln(62,82,98,70);ln(194,82,158,70);arc(128,200,30,PI+.5,-.5)},
 cry(){eye((x,y)=>{ln(x-18,y,x+18,y);g.save();g.strokeStyle='#38a8f0';g.lineWidth=14;ln(x,y+12,x,y+92);g.restore()});arc(128,204,30,PI+.4,-.4)},
 angry(){dot();ln(60,76,104,94);ln(196,76,152,94);ln(100,180,156,180)},
 dead(){eye((x,y)=>{ln(x-17,y-17,x+17,y+17);ln(x+17,y-17,x-17,y+17)});g.beginPath();g.ellipse(128,184,16,12,0,0,7);g.fill()},
 sleep(){eye((x,y)=>arc(x,y-4,17,.2,PI-.2));g.beginPath();g.arc(128,176,9,0,7);g.fill()},
 yen(){g.font='900 78px "Noto Sans JP"';g.textAlign='center';g.fillStyle='#d99800';g.fillText('¥',80,140);g.fillText('¥',176,140);g.fillStyle='#111';g.beginPath();g.arc(128,164,32,0,PI);g.closePath();g.fill()},
 grit(){eye((x,y)=>{const s=x<128?1:-1;ln(x-16*s,y-15,x+14*s,y,x-16*s,y+15)});g.strokeRect(98,166,60,24);ln(118,166,118,190);ln(138,166,138,190)}};
 F[n]()})}
const capG=new THREE.CylinderGeometry(1,1,1,14,1,true),sphG=new THREE.SphereGeometry(1,18,14);
const UP=V(0,1,0),D=V(),Q=V();
export const R=.05,OL=.021,HR=.27;
export function stick(p,o={}){const G=new THREE.Group();p.add(G);const wm=(o.col?new THREE.MeshStandardMaterial({color:o.col,emissive:o.col,emissiveIntensity:.25,roughness:.7}):white.clone());G.wm=wm;
 const seg=()=>{const a=mesh(capG,wm,0,0,0,G),b=mesh(capG,ink,0,0,0,G);b.castShadow=b.receiveShadow=false;return(A,B)=>{D.subVectors(B,A);const L=D.length()||1e-4;D.divideScalar(L);for(const[m,r]of[[a,R],[b,R+OL]]){m.position.addVectors(A,B).multiplyScalar(.5);m.quaternion.setFromUnitVectors(UP,D);m.scale.set(r,L,r)}}};
 const ball=(r=R)=>{const a=mesh(sphG,wm,0,0,0,G),b=mesh(sphG,ink,0,0,0,G);b.castShadow=b.receiveShadow=false;a.scale.setScalar(r);b.scale.setScalar(r+OL);return P=>{a.position.copy(P);b.position.copy(P)}};
 const S={sp:seg(),nk:seg(),cl:seg()},J={};for(const k of['la','ra','ll','rl'])S[k]=[seg(),seg()],J[k]=[ball(),ball(k[1]=='a'?.066:.06)];const jh=ball(),js=ball(),shL=ball(),shR=ball();
 const H=new THREE.Group();G.add(H);const hb=mesh(sphG,wm,0,0,0,H);hb.scale.setScalar(HR);const ho=mesh(sphG,ink,0,0,0,H);ho.scale.setScalar(HR+OL*1.15);ho.castShadow=ho.receiveShadow=false;
 const fm=new THREE.MeshBasicMaterial({transparent:true,toneMapped:false,depthWrite:false});const fc=new THREE.Mesh(new THREE.SphereGeometry(HR*1.012,24,18,PI/2-.95,1.9,PI/2-.85,1.7),fm);fc.renderOrder=3;H.add(fc);
 const tm=c=>new THREE.MeshStandardMaterial({color:c,roughness:.7,emissive:c,emissiveIntensity:.15});
 const T=new THREE.Group();G.add(T);T.visible=!!o.tie;if(o.tie){const s=new THREE.Shape();s.moveTo(-.035,0);s.lineTo(.035,0);s.lineTo(.065,-.27);s.lineTo(0,-.34);s.lineTo(-.065,-.27);mesh(new THREE.ExtrudeGeometry(s,{depth:.025,bevelEnabled:false}),tm(o.tie),0,0,0,T);mesh(new THREE.SphereGeometry(.045,12,10),tm(o.tie),0,.02,.012,T)}
 // かぶり物
 const hat=n=>{const g=new THREE.Group(),m=(ge,c,y,x=0,z=0)=>mesh(ge,tm(c),x,y,z,g);
  if(n=='band'){const q=m(new THREE.TorusGeometry(HR*.98,.032,8,36),o.hc??0x2f8f5a,.1);q.rotation.x=PI/2}
  if(n=='straw'){m(new THREE.CylinderGeometry(.46,.48,.025,32),0xe8c878,.14);m(new THREE.SphereGeometry(.24,24,12,0,7,0,1.6),0xe8c878,.14);m(new THREE.CylinderGeometry(.243,.243,.05,32),0xb0442a,.18)}
  if(n=='cap'){m(new THREE.SphereGeometry(HR*1.07,28,14,0,7,0,1.45),o.hc??0x2a5cc8,.03);const q=m(new THREE.CylinderGeometry(.2,.2,.025,28,1,false,-PI/2,PI),o.hc??0x2a5cc8,.07,0,.22);q.scale.z=1.1}
  if(n=='peak'){m(new THREE.CylinderGeometry(.33,.27,.12,32),o.hc??0x39424e,.24);m(new THREE.CylinderGeometry(.275,.275,.07,32),0x15181e,.16);m(new THREE.CylinderGeometry(.24,.24,.02,28,1,false,-PI/2,PI),0x15181e,.13,0,.12);m(new THREE.SphereGeometry(.03,10,8),0xf0c040,.24,0,.31)}
  if(n=='helmet'){m(new THREE.SphereGeometry(HR*1.1,28,14,0,7,0,1.5),o.hc??0xf5b820,.05);m(new THREE.CylinderGeometry(.36,.37,.025,32),o.hc??0xf5b820,.07)}
  if(n=='night'){const q=m(new THREE.ConeGeometry(.27,.5,24),o.hc??0x4a6cd0,.34);q.rotation.z=-.25;q.position.x=.05;m(new THREE.SphereGeometry(.06,12,10),0xffffff,.58,.13);const r=m(new THREE.TorusGeometry(.25,.045,8,32),0xffffff,.13);r.rotation.x=PI/2}
  if(n=='must'){for(const s of[-1,1]){const q=m(new THREE.CapsuleGeometry(.028,.09,4,8),0x2a1a10,-.085,s*.055,HR*.96);q.rotation.z=s*1.25}}
  H.add(g);return g};
 if(o.scarf){const q=mesh(new THREE.TorusGeometry(.1,.05,10,28),tm(o.scarf),0,-HR*1.02,0,H);q.rotation.x=PI/2;const r=mesh(new THREE.BoxGeometry(.1,.26,.04),tm(o.scarf),.09,-HR*1.02-.13,.1,H);r.rotation.z=.2;r.rotation.x=-.15}
 G.hats={};for(const n of[].concat(o.hat||[]))G.hats[n]=hat(n);
 const ik=(A,B,l,bx,by,bz,k)=>{const d0=D.subVectors(B,A).length();const d=Math.min(d0,l*2*.998);D.normalize();const E=A.clone().addScaledVector(D,d),M=A.clone().addScaledVector(D,d/2);Q.set(bx,by,bz);Q.addScaledVector(D,-Q.dot(D)).normalize();M.addScaledVector(Q,Math.sqrt(Math.max(0,l*l-d*d/4)));S[k][0](A,M);S[k][1](M,E);J[k][0](M);J[k][1](E);return E};
 G.face=n=>{fm.map=FACE[n]??=draw(n);return G};G.face('n');
 G.at=(x,y,z,ry=0,h=1)=>{G.visible=true;G.position.set(x,y,z);G.rotation.set(0,ry,0);G.scale.setScalar(h);return G};
 G.pose=q=>{const h=V(...(q.hip||[0,.8,0])),lx=q.lean||0,lz=q.side||0,tw=q.twist||0;const up=V(-Math.sin(lz),Math.cos(lz)*Math.cos(lx),Math.sin(lx)).normalize();const sh=h.clone().addScaledVector(up,.47),nk=h.clone().addScaledVector(up,.56);
  S.sp(h,sh);S.nk(sh,nk);const rx=V(Math.cos(tw),Math.sin(lz)*.6,-Math.sin(tw)).normalize(),sl=sh.clone().addScaledVector(rx,-.12),sr=sh.clone().addScaledVector(rx,.12);S.cl(sl,sr);jh(h);js(sh);shL(sl);shR(sr);
  const hd=q.head||[0,0,0],bo=q.bob||0;H.position.copy(h).addScaledVector(up,.56+HR*.97+bo);H.rotation.set(lx*.55+hd[1],hd[0],lz*.6+hd[2],'YXZ');
  const e=q.el||[0,-1,-.5];G.hL=ik(sl,V(...(q.lh||[-.24,.78,.05])),.31,e[0]-.5,e[1],e[2],'la');G.hR=ik(sr,V(...(q.rh||[.24,.78,.05])),.31,e[0]+.5,e[1],e[2],'ra');
  const kn=q.kn||[0,0,1];ik(h.clone().add(V(-.04,0,0)),V(...(q.lf||[-.13,.05,0])),.4,kn[0]-.15,kn[1],kn[2],'ll');ik(h.clone().add(V(.04,0,0)),V(...(q.rf||[.13,.05,0])),.4,kn[0]+.15,kn[1],kn[2],'rl');
  if(o.tie){T.position.copy(sh).addScaledVector(up,.03);T.position.z+=.06;T.rotation.set(-lx*.4+(q.tie||0),0,lz)}G.up=up;G.H=H;return G};
 G.pose({});return G}
// ---- 姿勢。t や歩みの位相から作る
const s_=Math.sin,c_=Math.cos;
export const PO={
 stand:(t=0,o={})=>({hip:[0,.8+s_(t*2.6)*.008,0],bob:s_(t*2.6)*.006,...o}),
 walk:(ph,o={})=>({hip:[0,.8+Math.abs(s_(ph))*.03,0],lean:.06,lf:[-.09,.05+Math.max(0,c_(ph))*.13,s_(ph)*.27],rf:[.09,.05+Math.max(0,-c_(ph))*.13,-s_(ph)*.27],lh:[-.2,.82,-s_(ph)*.24+.04],rh:[.2,.82,s_(ph)*.24+.04],twist:s_(ph)*.15,...o}),
 run:(ph,o={})=>({hip:[0,.8+Math.abs(s_(ph))*.07,0],lean:.28,lf:[-.08,.08+Math.max(0,c_(ph))*.34,s_(ph)*.44-.05],rf:[.08,.08+Math.max(0,-c_(ph))*.34,-s_(ph)*.44-.05],lh:[-.2,1.04-s_(ph)*.12,-s_(ph)*.34+.18],rh:[.2,1.04+s_(ph)*.12,s_(ph)*.34+.18],twist:s_(ph)*.25,el:[0,-1,-1],...o}),
 cheer:(t,o={})=>{const j=Math.abs(s_(t*7));return{hip:[0,.76+j*.16,0],lf:[-.15,.05+j*.1,0],rf:[.15,.05+j*.1,0],lh:[-.38,1.72+j*.16,.04],rh:[.38,1.72+j*.16,.04],el:[0,-1,.3],...o}},
 point:(t,x=.6,y=1.35,z=.35,o={})=>({hip:[0,.8+s_(t*2.6)*.008,0],rh:[x,y,z],lh:[-.2,.86,.1],...o}),
 push:(t,o={})=>({hip:[0,.7,-.18],lean:.62,lh:[-.14,1.05,.55],rh:[.14,1.05,.55],lf:[-.1,.05,-.55+s_(t*5)*.09],rf:[.1,.05,-.02-s_(t*5)*.09],...o}),
 sit:(t,o={})=>({hip:[0,.42,0],lf:[-.13,.05,.42],rf:[.13,.05,.42],lh:[-.2,.62,.3],rh:[.2,.62,.3],bob:s_(t*2)*.006,...o}),
 lift:(t,y=1.75,o={})=>({hip:[0,.72+s_(t*22)*.006,0],lf:[-.22,.05,0],rf:[.22,.05,0],lh:[-.42,y,.05],rh:[.42,y,.05],el:[0,-.15,.1],...o}),
 down:(t,o={})=>({hip:[0,.34,-.12],lean:1.1,lf:[-.13,.05,-.42],rf:[.13,.05,-.42],lh:[-.22,.06,.42],rh:[.22,.06,.42],kn:[0,-.4,1],head:[0,.35,0],...o}),
 shrug:(t,o={})=>({hip:[0,.8,0],lh:[-.46,1.14,.16],rh:[.46,1.14,.16],el:[0,-1,0],head:[0,0,.14],...o}),
 bow:(t,k=1,o={})=>({hip:[0,.8,-.08*k],lean:.95*k,lh:[-.16,.62+.05*k,.2*k],rh:[.16,.62+.05*k,.2*k],...o})};
export const mixP=(a,b,k)=>{const o={};for(const q of new Set([...Object.keys(a),...Object.keys(b)])){const D0={hip:[0,.8,0],lh:[-.24,.78,.05],rh:[.24,.78,.05],lf:[-.13,.05,0],rf:[.13,.05,0],head:[0,0,0],el:[0,-1,-.5],kn:[0,0,1]};const x=a[q]??D0[q]??0,y=b[q]??D0[q]??0;o[q]=Array.isArray(x)?x.map((v,i)=>lerp(v,y[i],k)):lerp(x,y,k)}return o};
