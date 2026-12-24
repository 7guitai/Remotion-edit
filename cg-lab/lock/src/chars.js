import {THREE,V,clamp,lerp} from './lib.js';
import {patch} from './world.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import * as SK from 'three/addons/utils/SkeletonUtils.js';
export const C=[];
export async function loadChars(scene,n=6){const g=await new GLTFLoader().loadAsync('/assets/dl/Xbot.glb');console.log(g.animations.map(a=>a.name+a.duration.toFixed(2)).join());
 const mats={g:[[0xf2b63a,1,.27],[0x8a5d14,1,.4]],s:[[0xc4d0dd,1,.24],[0x46566a,1,.4]]};const mk=([c,m,r])=>patch(new THREE.MeshStandardMaterial({color:c,metalness:m,roughness:r,envMapIntensity:1.9}),{noclip:true,key:'chr'});
 for(const k in mats)mats[k]=mats[k].map(mk);
 const hatM=patch(new THREE.MeshStandardMaterial({color:0xd8261c,roughness:.35}),{noclip:true,key:'hat'});
 for(let i=0;i<n;i++){const o=SK.clone(g.scene);const kind=i%2?'s':'g';o.traverse(m=>{if(m.isMesh){m.material=mats[kind][/Joint/i.test(m.name)?1:0];m.castShadow=m.receiveShadow=true;m.frustumCulled=false}});const b={};o.traverse(q=>{if(q.isBone)b[q.name.replace('mixamorig','')]=q});
  if(kind=='s'){const h=new THREE.Group();const d=new THREE.Mesh(new THREE.SphereGeometry(13.2,28,14,0,6.3,0,1.6),hatM);d.scale.set(1,.95,1.12);const e=new THREE.Mesh(new THREE.CylinderGeometry(15,15.4,1.1,28),hatM);e.scale.z=1.25;e.position.z=2;const f=new THREE.Mesh(new THREE.BoxGeometry(3,2,13),hatM);f.position.y=12;d.castShadow=e.castShadow=true;h.add(d,e,f);h.position.set(0,10.5,2);h.rotation.x=-.08;b.Head.add(h);o.userData.hat=h}
  const w=new THREE.Group();w.add(o);w.visible=false;scene.add(w);const mix=new THREE.AnimationMixer(o);const act={};g.animations.forEach(a=>act[a.name]=mix.clipAction(a));C.push({o:w,in:o,b,mix,act,kind})}}
const q1=new THREE.Quaternion(),q2=new THREE.Quaternion(),q3=new THREE.Quaternion(),a=V(),b=V();
function aim(c,bone,child,dir){const B=c.b[bone],K=c.b[child];B.updateWorldMatrix(true,true);a.setFromMatrixPosition(B.matrixWorld);b.setFromMatrixPosition(K.matrixWorld).sub(a).normalize();const d=dir.clone().normalize().applyQuaternion(c.o.getWorldQuaternion(q3));q1.setFromUnitVectors(b,d);B.getWorldQuaternion(q2);q1.multiply(q2);B.parent.getWorldQuaternion(q2).invert();B.quaternion.copy(q2.multiply(q1));B.updateWorldMatrix(false,true)}
function leg(c,s,foot,bend=.0){ // foot target in char local meters
 const S=s>0?'Left':'Right';const H=c.b[S+'UpLeg'],K=c.b[S+'Leg'],F=c.b[S+'Foot'];c.o.updateWorldMatrix(true,true);const inv=c.o.matrixWorld.clone().invert();const h=a.setFromMatrixPosition(H.matrixWorld).applyMatrix4(inv).clone(),k=V().setFromMatrixPosition(K.matrixWorld).applyMatrix4(inv),f=V().setFromMatrixPosition(F.matrixWorld).applyMatrix4(inv);const l1=h.distanceTo(k),l2=k.distanceTo(f);const d=foot.clone().sub(h);const L=Math.min(d.length(),(l1+l2)*.999);d.normalize();const ca=clamp((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1),an=Math.acos(ca);const pole=V(s*.35,0,1);const ax=pole.sub(d.clone().multiplyScalar(pole.dot(d))).normalize();const kn=h.clone().addScaledVector(d,Math.cos(an)*l1).addScaledVector(ax,Math.sin(an)*l1);aim(c,S+'UpLeg',S+'Leg',kn.clone().sub(h));aim(c,S+'Leg',S+'Foot',h.clone().addScaledVector(d,L).sub(kn));aim(c,S+'Foot',S+'ToeBase',V(s*.25,-.45,1))}
// place char i: pos, yaw, pose name, phase time
export function put(i,p,yaw,pose='idle',t=0,o={}){const c=C[i];c.o.visible=true;c.o.position.copy(p);c.o.rotation.set(0,yaw,0);c.o.scale.setScalar(o.s||1.12);const clip=pose=='walk'||pose=='carry'||pose=='pull'?'walk':pose=='run'?'run':'idle';for(const k in c.act){c.act[k].stop()}const A=c.act[clip];A.play();A.setEffectiveWeight(1);c.mix.setTime((t*(o.rate||1)+i*.37)%100);c.in.position.set(0,0,0);c.in.rotation.set(0,0,0);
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
 return c}
export function hideChars(){C.forEach(c=>c.o.visible=false)}
