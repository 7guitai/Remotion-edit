import {THREE,V,clamp,lerp} from './lib.js';
import {patch} from './world.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import * as SK from 'three/addons/utils/SkeletonUtils.js';
export const C=[];
// 3D stick figure: the Mixamo rig only drives the joints, the body is capsules + a ball head with a face
const UP=V(0,1,0),t1=V(),t2=V(),tq=new THREE.Quaternion();
const RB=.062,HR=.265;
export async function loadChars(scene,n=6){const g=await new GLTFLoader().loadAsync('/assets/dl/Xbot.glb');
 const mk=(c,r,k,o={})=>patch(new THREE.MeshPhysicalMaterial({color:c,roughness:r,clearcoat:.6,clearcoatRoughness:.2,...o}),{noclip:true,key:'sk'+k,end:'outgoingLight+=diffuseColor.rgb*.10;'});
 const body=mk(0xfdfdfb,.38,'w'),ink=mk(0x14161a,.3,'k'),mou=mk(0x8c1f1a,.6,'m'),tee=mk(0xffffff,.4,'t');const cols=[0xe5301f,0xffb400,0x2f7de0,0x33b05a,0xff7ab0,0x8c5be0].map((c,i)=>mk(c,.4,'c'+i));
 const cy=new THREE.CylinderGeometry(1,1,1,16,1),sp=new THREE.SphereGeometry(1,24,18),hs=new THREE.SphereGeometry(HR,36,26);
 const smile=new THREE.TorusGeometry(.082,.017,8,20,Math.PI*.84);smile.rotateZ(Math.PI+Math.PI*.08);const frown=new THREE.TorusGeometry(.07,.017,8,20,Math.PI*.84);frown.rotateZ(Math.PI*.08);
 const open=new THREE.CircleGeometry(.088,28,Math.PI,Math.PI);
 for(let i=0;i<n;i++){const o=SK.clone(g.scene);o.traverse(m=>{if(m.isMesh)m.visible=false});const b={};o.traverse(q=>{if(q.isBone)b[q.name.replace('mixamorig','')]=q});
  const w=new THREE.Group();w.add(o);w.visible=false;scene.add(w);const mix=new THREE.AnimationMixer(o);const act={};g.animations.forEach(a=>act[a.name]=mix.clipAction(a));
  const add=(geo,m,p=w)=>{const q=new THREE.Mesh(geo,m);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;p.add(q);return q};
  const L=[...Array(9)].map(()=>add(cy,body)),J=[...Array(12)].map(()=>add(sp,body));
  const hd=new THREE.Group();w.add(hd);add(hs,body,hd);const col=cols[i%cols.length];
  const f=new THREE.Group();hd.add(f);const eye=[1,-1].map(s=>{const e=add(sp,ink,f);e.position.set(s*.088,.035,HR*.93);e.scale.set(.030,.050,.02);e.castShadow=false;return e});const brow=[1,-1].map(s=>{const e=add(cy,ink,f);e.scale.set(.012,.085,.012);e.position.set(s*.092,.128,HR*.87);e.castShadow=false;return e});
  const M={smile:add(smile,ink,f),frown:add(frown,ink,f),open:add(open,mou,f),o:add(sp,mou,f)};M.smile.position.set(0,-.052,HR*.955);M.frown.position.set(0,-.145,HR*.86);M.open.position.set(0,-.052,HR*1.0);M.o.position.set(0,-.105,HR*.905);M.o.scale.set(.05,.068,.022);for(const k in M)M[k].castShadow=false;
  // colour marks: scarf for everybody, helmet for odd ones
  const sc=add(new THREE.TorusGeometry(.085,.045,12,28),col);const tail=add(new THREE.BoxGeometry(.09,.26,.035),col);
  if(i%2){const h=new THREE.Group();const d=add(new THREE.SphereGeometry(HR*1.07,32,16,0,6.3,0,1.5),col,h);const e=add(new THREE.CylinderGeometry(HR*1.32,HR*1.34,.022,32),col,h);e.scale.z=1.12;e.position.set(0,.02,.03);h.position.y=.06;h.rotation.x=-.12;hd.add(h)}
  C.push({o:w,in:o,b,mix,act,kind:i%2,L,J,hd,eye,brow,M,sc,tail,i})}}
const wp=(c,n,out)=>{out.setFromMatrixPosition(c.b[n].matrixWorld);return c.o.worldToLocal(out)};
export function handPos(i,s=1){const c=C[i];return c.o.localToWorld(c.hand[s>0?0:1].clone())}
export function headPos(i,z=.35,y=-.08){const c=C[i];return c.hd.localToWorld(V(0,y,z))}
function skin(c,face,t){c.o.updateWorldMatrix(true,true);const P=n=>wp(c,n,V());const seg=(m,a,b,r=RB)=>{t1.copy(b).sub(a);const l=t1.length();m.position.copy(a).addScaledVector(t1,.5);m.quaternion.setFromUnitVectors(UP,t1.normalize());m.scale.set(r,l,r)};
 const hip=P('Hips'),neck=P('Neck'),head=P('Head'),sh=neck.clone().lerp(hip,.10);const up=head.clone().sub(neck).normalize();const hc=head.clone().addScaledVector(up,.17);let k=0,j=0;const L=c.L,J=c.J;const ball=(p,r=RB)=>{J[j].position.copy(p);J[j++].scale.setScalar(r)};
 seg(L[k++],hip,hc);ball(hip);c.hand=[];for(const S of['Left','Right']){const el=P(S+'ForeArm'),ha=P(S+'Hand');const s0=P(S+'Arm');el.lerp(sh.clone().add(el.clone().sub(s0)),.55);ha.lerp(sh.clone().add(ha.clone().sub(s0)),.35);seg(L[k++],sh,el);seg(L[k++],el,ha);ball(el);ball(ha,RB*1.45);c.hand.push(ha);
  const kn=P(S+'Leg'),fo=P(S+'Foot');fo.y-=.03;seg(L[k++],hip,kn);seg(L[k++],kn,fo);ball(kn);const ft=fo.clone();J[j].position.copy(ft).add(V(0,-.005,.05));J[j++].scale.set(RB*1.15,RB*1.05,RB*2.1)}ball(sh);
 while(j<J.length)J[j++].scale.setScalar(.0001);
 c.hd.position.copy(hc);c.b.Head.getWorldQuaternion(c.hd.quaternion);tq.copy(c.o.getWorldQuaternion(q3)).invert();c.hd.quaternion.premultiply(tq);
 c.sc.position.copy(neck).addScaledVector(up,-.0);c.sc.quaternion.setFromUnitVectors(V(0,0,1),up);c.tail.position.copy(neck).add(V(.07,-.13,.09));c.tail.rotation.set(-.12,.1,.18+.12*Math.sin(t*7+c.i));
 for(const m in c.M)c.M[m].visible=m==({joy:'open',shock:'o',sad:'frown',smile:'smile'}[face]);const bl=((t*1.0+c.i*.77)%2.9)<.10?.12:1;c.eye.forEach((e,i)=>{e.scale.y=(face=='shock'?.066:.050)*bl;e.scale.x=face=='shock'?.036:.030});c.brow.forEach((e,i)=>{const s=i?-1:1;e.visible=face!='smile';e.rotation.z=Math.PI/2+(face=='joy'?-s*.25:s*-.45*(face=='sad'||face=='shock'?1:0));e.position.y=face=='shock'?.150:.128})}
const q1=new THREE.Quaternion(),q2=new THREE.Quaternion(),q3=new THREE.Quaternion(),a=V(),b=V();
function aim(c,bone,child,dir){const B=c.b[bone],K=c.b[child];B.updateWorldMatrix(true,true);a.setFromMatrixPosition(B.matrixWorld);b.setFromMatrixPosition(K.matrixWorld).sub(a).normalize();const d=dir.clone().normalize().applyQuaternion(c.o.getWorldQuaternion(q3));q1.setFromUnitVectors(b,d);B.getWorldQuaternion(q2);q1.multiply(q2);B.parent.getWorldQuaternion(q2).invert();B.quaternion.copy(q2.multiply(q1));B.updateWorldMatrix(false,true)}
function leg(c,s,foot,bend=.0){ // foot target in char local meters
 const S=s>0?'Left':'Right';const H=c.b[S+'UpLeg'],K=c.b[S+'Leg'],F=c.b[S+'Foot'];c.o.updateWorldMatrix(true,true);const inv=c.o.matrixWorld.clone().invert();const h=a.setFromMatrixPosition(H.matrixWorld).applyMatrix4(inv).clone(),k=V().setFromMatrixPosition(K.matrixWorld).applyMatrix4(inv),f=V().setFromMatrixPosition(F.matrixWorld).applyMatrix4(inv);const l1=h.distanceTo(k),l2=k.distanceTo(f);const d=foot.clone().sub(h);const L=Math.min(d.length(),(l1+l2)*.999);d.normalize();const ca=clamp((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1),an=Math.acos(ca);const pole=V(s*.35,0,1);const ax=pole.sub(d.clone().multiplyScalar(pole.dot(d))).normalize();const kn=h.clone().addScaledVector(d,Math.cos(an)*l1).addScaledVector(ax,Math.sin(an)*l1);aim(c,S+'UpLeg',S+'Leg',kn.clone().sub(h));aim(c,S+'Leg',S+'Foot',h.clone().addScaledVector(d,L).sub(kn));aim(c,S+'Foot',S+'ToeBase',V(s*.25,-.45,1))}
// place char i: pos, yaw, pose name, phase time
export function put(i,p,yaw,pose='idle',t=0,o={}){const c=C[i];c.o.visible=true;c.o.position.copy(p);c.o.rotation.set(0,yaw,0);c.o.scale.setScalar(o.s||1.3);const clip=pose=='walk'||pose=='carry'||pose=='pull'?'walk':pose=='run'?'run':'idle';for(const k in c.act){c.act[k].stop()}const A=c.act[clip];A.play();A.setEffectiveWeight(1);c.mix.setTime((t*(o.rate||1)+i*.37)%100);c.in.position.set(0,0,0);c.in.rotation.set(0,0,0);
 const B=Math.sin(t*9+i*1.3),B2=Math.sin(t*4.5+i*2.1),w=t*9+i*1.3;const arm=(s,u,f)=>{const S=s>0?'Left':'Right';u.x*=s;f.x*=s;aim(c,S+'Arm',S+'ForeArm',u);aim(c,S+'ForeArm',S+'Hand',f)};
 const stance=(dr,wd=.2)=>{c.in.position.y=-dr;leg(c,1,V(wd,.09,.0));leg(c,-1,V(-wd,.09,.0))};
 if(pose=='cheer'){const j=Math.max(0,B)*.28;c.o.position.y+=j;c.in.position.y=0;arm(1,V(.75,.8+B*.25,.1),V(.35,1,.1));arm(-1,V(.75,.8+B*.25,.1),V(.35,1,.1));if(j<=.02)stance(.06-B*.05)}
 if(pose=='dance'){const k=Math.sin(t*6.2+i*3.14);c.in.rotation.y=k*.35;c.in.position.x=k*.1;const dr=.08+.07*Math.abs(Math.cos(t*6.2));c.in.position.y=-dr;leg(c,1,V(.27,.09,k*.08));leg(c,-1,V(-.27,.09,-k*.08));if(k>0){arm(1,V(.75,.65*k+.1,.2),V(.4,1,.1));arm(-1,V(.9,-.25,.25),V(-.5,-.2,.9))}else{arm(-1,V(.75,-.65*k+.1,.2),V(.4,1,.1));arm(1,V(.9,-.25,.25),V(-.5,-.2,.9))}}
 if(pose=='panic'){stance(.05+.03*B,.22);arm(1,V(.95,.42+.1*B,.15),V(-.75,.75,.0));arm(-1,V(.95,.42-.1*B,.15),V(-.75,.75,.0));c.in.rotation.y=B2*.25}
 if(pose=='point'){const s=o.side||1;arm(s,V(.75,.12,.6),V(.8,.16+.05*B2,.6));arm(-s,V(.75,-.7,-.1),V(-.75,-.35,.5));}
 if(pose=='akimbo'){for(const s of[1,-1])arm(s,V(.8,-.75,-.15),V(-.75,-.45,.35))}
 if(pose=='shrug'){const k=.12*B2;for(const s of[1,-1])arm(s,V(.55,-.8,.15),V(.85,.25+k,.5))}
 if(pose=='carry'){for(const s of[1,-1])arm(s,V(.35,-.8,.5),V(-.1,.15,1))}
 if(pose=='pull'){c.in.rotation.x=.22;for(const s of[1,-1])arm(s,V(.4,-.75,.1),V(.1,-.35,.9))}
 if(pose=='crank'){const h=t*5;for(const s of[1,-1])arm(s,V(.35,-.45+.25*Math.sin(h),.75),V(-.15,.15+.45*Math.sin(h),.9+.3*Math.cos(h)));stance(.07+.04*Math.sin(h),.22)}
 if(pose=='direct'){const s=o.side||1;arm(s,V(.6,.75+.3*B2,.35),V(.5,.85,.4+.4*B2));arm(-s,V(.75,-.7,-.1),V(-.75,-.35,.5))}
 if(pose=='surf'){const w=.05*B2;stance(.16+w*.3,.34);c.in.rotation.y=.25;arm(1,V(.95,.1+w,.1),V(.95,.25,-.1));arm(-1,V(.95,.15-w,.1),V(.9,.3+w,.2))}
 if(pose=='tug'){c.in.rotation.x=-.42+.05*B;c.in.position.y=-.10;for(const s of[1,-1])arm(s,V(.22,-.35,.9),V(-.12,.12,1));}
 if(pose=='zip'){stance(.0,.13);arm(1,V(.85,-.55,-.1),V(.75,-.65,.15));arm(-1,V(.42,-.8,.28),V(...o.f));}
 if(pose=='bite'){stance(.03);const s=.06*Math.sin(t*26)*(o.k??1);for(const q of[1,-1])arm(q,V(.75,-.35,.55),V(-.45,.85+s,.55))}
 if(pose=='flipd'){stance(0,.25);for(const s of[1,-1])arm(s,V(.5,.95,.0),V(.1,1,0));c.in.rotation.x=0}
 if(pose=='faint'){stance(0,.2);for(const s of[1,-1])arm(s,V(.9,.3,0),V(.6,.8,0))}
 skin(c,o.face||({cheer:'joy',dance:'joy',surf:'joy',panic:'shock',shrug:'sad',bite:'sad'}[pose]||'smile'),t);
 return c}
export function hideChars(){C.forEach(c=>c.o.visible=false)}
