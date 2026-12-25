import * as THREE from 'three';
import {mergeGeometries,mergeVertices} from 'three/addons/utils/BufferGeometryUtils.js';
export const V=(x,y,z)=>new THREE.Vector3(x,y,z);
export function rng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)|0;let t=Math.imul(a^(a>>>15),1|a);t=(t+Math.imul(t^(t>>>7),61|t))^t;return((t^(t>>>14))>>>0)/4294967296}}
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const lerp=(a,b,t)=>a+(b-a)*t;
export const ss=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
export const eOut=t=>1-Math.pow(1-clamp(t),3);
export const eIn=t=>Math.pow(clamp(t),2.2);
// value noise
const h3=(x,y,z)=>{let n=Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453;return n-Math.floor(n)};
export function noise(x,y,z=0){const X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z);let fx=x-X,fy=y-Y,fz=z-Z;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);fz=fz*fz*(3-2*fz);
 const L=lerp;return L(L(L(h3(X,Y,Z),h3(X+1,Y,Z),fx),L(h3(X,Y+1,Z),h3(X+1,Y+1,Z),fx),fy),L(L(h3(X,Y,Z+1),h3(X+1,Y,Z+1),fx),L(h3(X,Y+1,Z+1),h3(X+1,Y+1,Z+1),fx),fy),fz)*2-1}
export const fbm=(x,y,z=0,o=4)=>{let s=0,a=.5,f=1;for(let i=0;i<o;i++){s+=a*noise(x*f+i*17,y*f,z*f);a*=.5;f*=2.03}return s};
export function boxUV(g,sc=1){ if(g.index)g=g.toNonIndexed(); const p=g.attributes.position,n=p.count,uv=new Float32Array(n*2);const a=V(),b=V(),c=V(),N=V();
 for(let i=0;i<n;i+=3){a.fromBufferAttribute(p,i);b.fromBufferAttribute(p,i+1);c.fromBufferAttribute(p,i+2);N.copy(b).sub(a).cross(c.clone().sub(a));const ax=Math.abs(N.x),ay=Math.abs(N.y),az=Math.abs(N.z);
  [a,b,c].forEach((v,k)=>{let u,w;if(ay>=ax&&ay>=az){u=v.x;w=v.z}else if(ax>=az){u=v.z;w=v.y}else{u=v.x;w=v.y}uv[(i+k)*2]=u*sc;uv[(i+k)*2+1]=w*sc})}
 g.setAttribute('uv',new THREE.BufferAttribute(uv,2));return g}
export function rockGeo(seed,flat=1,detail=4){const r=rng(seed);let g=mergeVertices((()=>{const q=new THREE.IcosahedronGeometry(1,detail);q.deleteAttribute('uv');q.deleteAttribute('normal');return q})(),1e-4);
 const pl=[];for(let i=0;i<9;i++){pl.push([V(r()*2-1,r()*2-1,r()*2-1).normalize(),.58+r()*.28])}
 const p=g.attributes.position,v=V();for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const d=fbm(v.x*1.3+seed,v.y*1.3,v.z*1.3,3);v.multiplyScalar(1+d*.35);for(const[n,k]of pl){const e=v.dot(n)-k;if(e>0)v.addScaledVector(n,-e*.93)}
  v.multiplyScalar(1+.05*fbm(v.x*5,v.y*5+seed,v.z*5,2));v.y*=flat;p.setXYZ(i,v.x,v.y,v.z)}
 g.computeVertexNormals();return boxUV(g,.45)}
export function blockGeo(seed,sx=1,sy=1,sz=1,bev=.05,rough=.018){ // unit dressed stone, soft edges
 let g=new THREE.BoxGeometry(1,1,1,5,5,5);g.deleteAttribute('uv');g.deleteAttribute('normal');g=mergeVertices(g,1e-4);
 const p=g.attributes.position,v=V();const map=t=>{const s=Math.sign(t),a=Math.abs(t);return s*(a>.45?.5:a>.25?.455:a)}; // push rings to edges
 for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);v.set(map(v.x),map(v.y),map(v.z));const ex=Math.abs(v.x)>.49,ey=Math.abs(v.y)>.49,ez=Math.abs(v.z)>.49;const c=ex+ey+ez;if(c>=2){if(ex)v.x*=1-bev*(c==3?1.2:.8);if(ey)v.y*=1-bev*(c==3?1.2:.8);if(ez)v.z*=1-bev*(c==3?1.2:.8)}
  const n=rough;v.x+=n*noise(v.x*4+seed,v.y*4,v.z*4);v.y+=n*noise(v.x*4,v.y*4+seed,v.z*4);v.z+=n*noise(v.x*4,v.y*4,v.z*4+seed);p.setXYZ(i,v.x*sx,v.y*sy,v.z*sz)}
 g.computeVertexNormals();return boxUV(g,.5)}
export function prismGeo(pts,depth,bev=.05,uvs=.5){const s=new THREE.Shape();pts.forEach((p,i)=>i?s.lineTo(p[0],p[1]):s.moveTo(p[0],p[1]));s.closePath();
 let g=new THREE.ExtrudeGeometry(s,{depth:depth-2*bev,bevelEnabled:true,bevelThickness:bev,bevelSize:bev,bevelOffset:-bev,bevelSegments:1,steps:1});g.translate(0,0,-(depth-2*bev)/2);g.deleteAttribute('uv');g.computeVertexNormals();return boxUV(g,uvs)}
export function logGeo(r=.27,h=6,point=true,seed=1){let g=new THREE.CylinderGeometry(r,r*.95,h,14,8,false);const p=g.attributes.position;for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i);const k=1+.09*noise(x*6+seed,y*.8,z*6);const t=point?clamp((y+h/2)/.9,.06,1):1;p.setXYZ(i,x*k*t,y,z*k*t)}
 g.computeVertexNormals();const uv=g.attributes.uv;for(let i=0;i<uv.count;i++)uv.setXY(i,uv.getX(i)*1.2,uv.getY(i)*h*.4);return g.toNonIndexed()}
export {THREE,mergeGeometries,mergeVertices};
