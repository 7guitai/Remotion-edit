import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
export {THREE,mergeGeometries,RoundedBoxGeometry};
const qs=new URLSearchParams(location.search);export const W=1080,H=1920,SC=+(qs.get('w')||1080)/1080;
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,x)=>a+(b-a)*x;
export const ss=(t,a,b)=>{const x=cl((t-a)/(b-a));return x*x*(3-2*x)};
export const out=(t,a,d=.5)=>1-Math.pow(1-cl((t-a)/d),3);
export const back=(t,a,d=.45)=>{const x=cl((t-a)/d)-1;return 1+2.7*x*x*x+1.7*x*x};
export const spr=(t,a,f=18,d=6)=>t<a?0:1-Math.exp(-(t-a)*d)*Math.cos((t-a)*f);
export const fall=(t,a,d=.3)=>{const x=cl((t-a)/d);return x*x};
export const rnd=s=>{let a=s*7919+13;return()=>{a=(a*1664525+1013904223)%4294967296;return a/4294967296}};
export const gl=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});gl.setSize(W*SC,H*SC,false);gl.shadowMap.enabled=true;gl.shadowMap.type=THREE.PCFSoftShadowMap;gl.toneMapping=THREE.ACESFilmicToneMapping;gl.toneMappingExposure=1.12;
const pm=new THREE.PMREMGenerator(gl);export const ENV=pm.fromScene(new RoomEnvironment(),.04).texture;
export const cvt=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');f(g,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;return t};
export const rep=(t,x,y=x)=>{const q=t.clone();q.wrapS=q.wrapT=THREE.RepeatWrapping;q.repeat.set(x,y);q.needsUpdate=true;return q};
export const mat=(c,o={})=>new THREE.MeshPhysicalMaterial({color:c,roughness:.5,envMap:ENV,envMapIntensity:.35,...o});
export const gloss=(c,o={})=>mat(c,{roughness:.28,clearcoat:.7,clearcoatRoughness:.15,envMapIntensity:.55,...o});
export const metal=(c=0xc8ccd2,o={})=>mat(c,{metalness:.9,roughness:.3,envMapIntensity:1,...o});
export const lit=(c,i=1)=>new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i)});
export const mesh=(g,m,x=0,y=0,z=0,p)=>{const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p?.add(o);return o};
export const box=(w,h,d,r=0)=>r?new RoundedBoxGeometry(w,h,d,3,r):new THREE.BoxGeometry(w,h,d);export const cyl=(r,h,n=28,r2=r)=>new THREE.CylinderGeometry(r2,r,h,n);
export const grp=(p,x=0,y=0,z=0)=>{const g=new THREE.Group();g.position.set(x,y,z);p.add(g);return g};
export const wood=(c1='#d9a566',c2='#b97f42')=>cvt(512,512,(g,w,h)=>{const r=rnd(5);for(let i=0;i<4;i++){g.fillStyle=i%2?c1:'#d29a58';g.fillRect(0,i*128,w,128);g.strokeStyle=c2;for(let k=0;k<16;k++){g.globalAlpha=.25+.3*r();g.lineWidth=1+2*r();g.beginPath();const y=i*128+r()*128;g.moveTo(0,y);g.bezierCurveTo(170,y+14*r(),340,y-14*r(),512,y);g.stroke()}g.globalAlpha=1;g.fillStyle='rgba(70,35,10,.55)';g.fillRect(0,i*128,w,4)}});
export const tile=(a,b,l='#00000022',n=4)=>cvt(512,512,(g,w)=>{const s=w/n;for(let i=0;i<n;i++)for(let j=0;j<n;j++){g.fillStyle=(i+j)%2?a:b;g.fillRect(i*s,j*s,s,s);g.strokeStyle=l;g.lineWidth=4;g.strokeRect(i*s,j*s,s,s)}});
export const sign=(s,w,h,bg,fg,o={})=>cvt(w,h,g=>{g.fillStyle=bg;g.fillRect(0,0,w,h);if(o.b){g.strokeStyle=o.b;g.lineWidth=h*.06;g.strokeRect(h*.06,h*.06,w-h*.12,h-h*.12)}let z=h*.62;g.font=`900 ${z}px NS`;const q=g.measureText(s).width;if(q>w*.86)z*=w*.86/q;g.font=`900 ${z}px NS`;g.textAlign='center';g.textBaseline='middle';g.fillStyle=fg;g.fillText(s,w/2,h/2+z*.04)});
export const glowT=cvt(128,128,g=>{const r=g.createRadialGradient(64,64,0,64,64,64);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(.3,'rgba(255,255,255,.45)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,128,128)});
export const puffT=cvt(128,128,g=>{const r=rnd(3);for(let i=0;i<26;i++){const x=64+(r()-.5)*60,y=64+(r()-.5)*60,q=18+r()*16,k=g.createRadialGradient(x,y,0,x,y,q);k.addColorStop(0,'rgba(255,255,255,.28)');k.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=k;g.fillRect(0,0,128,128)}});
// sprite pool: P.put(x,y,z,size,color,alpha,add)
export function pool(sc,n=160){const a=[];for(let i=0;i<n;i++){const s=new THREE.Sprite(new THREE.SpriteMaterial({transparent:true,depthWrite:false}));s.visible=false;sc.add(s);a.push(s)}let k=0;return{reset(){a.forEach(s=>s.visible=false);k=0},put(x,y,z,s,c=0xffffff,al=1,add=true){if(k>=n||al<=0)return;const q=a[k++];q.visible=true;q.position.set(x,y,z);q.scale.setScalar(s);const m=q.material;m.map=add?glowT:puffT;m.blending=add?THREE.AdditiveBlending:THREE.NormalBlending;m.color.set(c);m.opacity=al;m.needsUpdate=true}}}
export function scn(bg,o={}){const s=new THREE.Scene();s.background=new THREE.Color(bg);const d=new THREE.DirectionalLight(o.c??0xfff0dc,o.i??2.6);d.position.set(...(o.p||[3,6,5]));d.target.position.set(...(o.t||[0,1,0]));d.castShadow=true;d.shadow.mapSize.set(2048,2048);const q=o.s??4,c=d.shadow.camera;c.left=c.bottom=-q;c.right=c.top=q;c.near=.1;c.far=30;d.shadow.bias=-.0006;d.shadow.normalBias=.02;d.shadow.radius=4;s.add(d,d.target);const h=new THREE.HemisphereLight(o.sky??0xbfd4ff,o.gnd??0x8a6a4a,o.amb??1.1);s.add(h);if(o.fog)s.fog=new THREE.Fog(bg,...o.fog);s.P=pool(s);s.D=d;s.H=h;return s}
export const pt=(s,c,i,x,y,z,d=0)=>{const l=new THREE.PointLight(c,i,d,1.7);l.position.set(x,y,z);s.add(l);return l};
export const cam=new THREE.PerspectiveCamera(40,W/H,.03,200);
// keys: [u,[pos],[look],fov]; hand = handheld amount
export function shot(t,S,E,K,hand=.012,sh=0){const u=cl((t-S)/(E-S));let i=0;while(i<K.length-2&&u>K[i+1][0])i++;const a=K[i],b=K[i+1]||a;let k=cl((u-a[0])/((b[0]-a[0])||1));k=.55*k*k*(3-2*k)+.45*k;const L=(p,q)=>p.map((v,n)=>lerp(v,q[n],k)),p=L(a[1],b[1]),l=L(a[2],b[2]);const h=hand;cam.position.set(p[0]+Math.sin(t*1.7)*h+sh*Math.sin(t*91),p[1]+Math.sin(t*2.3+1)*h+sh*Math.sin(t*77),p[2]);cam.fov=lerp(a[3]||40,b[3]||40,k);cam.up.set(Math.sin(a[4]?lerp(a[4],b[4]||0,k):b[4]?lerp(0,b[4],k):0),1,0);cam.lookAt(...l);cam.updateProjectionMatrix()}
export const kick=(t,a,g=.05,d=.35)=>t<a||t>a+d?0:g*(1-(t-a)/d)**2;
