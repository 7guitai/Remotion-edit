// 数学ショート（立体）の共通部品。videos/<id>/scene.js から読み込み、最後に run(SHOTS) を呼ぶ
import {THREE,V,clamp,lerp,ss,eOut,eIn} from './lib.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {loadChars,C,put,hideChars,handPos,headPos} from './chars.js';
export {THREE,V,clamp,lerp,ss,eOut,eIn,RoundedBoxGeometry,C,put,hideChars,handPos,headPos};
const qs=new URLSearchParams(location.search);export const w=+(qs.get('w')||540),h=Math.round(w*16/9),k=w/1080,VID=qs.get('v');
export const TM=await(await fetch(`/videos/${VID}/timing.json`)).json(),L=Object.fromEntries(TM.lines.map(l=>[l.id,l]));
export const A=id=>L[id].t,P=(id,j)=>L[id].caps[j][0],Z=id=>L[id].t+L[id].dur; // 行の始まり・j番目の字幕の始まり・行の終わり
window.N=Math.round(TM.end*30);
export const ICE='#DCE8EE',INK='#0B1C2C',RED='#FF4316',BLU='#1F62E0',WH='#FFFFFF';
export const F=s=>`800 ${s}px "LINE Seed JP","Inter Display","Inter","DejaVu Sans"`;
export const fonts=async s=>document.fonts.load(F(60),s+TM.lines.map(l=>l.caps.map(c=>c[1]).join('')).join('')+'0123456789−＋+×÷=＝？?！²（）().,-/ チャンネル登録しました次の動画は');
export const cv=document.createElement('canvas'),ren=new THREE.WebGLRenderer({canvas:cv,antialias:true,preserveDrawingBuffer:true});ren.setSize(w,h,false);ren.shadowMap.enabled=true;ren.shadowMap.type=THREE.PCFSoftShadowMap;
export const out=document.createElement('canvas');out.width=w;out.height=h;document.body.append(out);export const g=out.getContext('2d');
export const S=new THREE.Scene();S.background=new THREE.Color(ICE);S.fog=new THREE.Fog(new THREE.Color(ICE),22,60);
const pm=new THREE.PMREMGenerator(ren);S.environment=pm.fromScene(new RoomEnvironment(),.04).texture;S.environmentIntensity=.28;
export const cam=new THREE.PerspectiveCamera(30,9/16,.1,300);
export const hemi=new THREE.HemisphereLight(0xffffff,0xb4cfe0,1.25);S.add(hemi);export const sun=new THREE.DirectionalLight(0xfff4e6,2.15);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-9,right:9,top:11,bottom:-9,near:1,far:60});sun.shadow.bias=-.0006;sun.shadow.normalBias=.03;sun.shadow.radius=5;S.add(sun,sun.target);
export const mat=(c,o={})=>new THREE.MeshPhysicalMaterial({color:c,roughness:.42,clearcoat:.35,clearcoatRoughness:.3,...o});
export const glass=(o={})=>new THREE.MeshPhysicalMaterial({color:0xbfe0f2,transparent:true,opacity:.22,roughness:.08,metalness:0,clearcoat:1,depthWrite:false,side:THREE.DoubleSide,envMapIntensity:2.2,...o});
// 字を面に貼る。fit=横幅の上限（512のうち）
export const face=(txt,fg,bgc,sz=300,fit=430,W=512,H=512)=>{const c=document.createElement('canvas');c.width=W;c.height=H;const x=c.getContext('2d');if(bgc){x.fillStyle=bgc;x.fillRect(0,0,W,H)}x.fillStyle=fg;x.textAlign='center';x.textBaseline='middle';x.font=F(sz);const m=x.measureText(txt),f=Math.min(1,fit/m.width);x.translate(W/2,H/2);x.scale(f,f);x.fillText(txt,0,(m.actualBoundingBoxAscent-m.actualBoundingBoxDescent)/2);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};
export const label=(txt,s=1,fg=WH,sz=300,fit=430,W=512,H=512)=>{const p=new THREE.Mesh(new THREE.PlaneGeometry(s*W/512,s*H/512),new THREE.MeshBasicMaterial({map:face(txt,fg,null,sz,fit,W,H),transparent:true,depthWrite:false,toneMapped:false}));return p};
export const hideList=[];const reg=o=>{hideList.push(o);S.add(o);return o};export {reg};
export const mesh=(geo,m,par)=>{const o=new THREE.Mesh(geo,m);o.castShadow=o.receiveShadow=true;if(par)par.add(o);return o};
export const rbox=(W,H,D,r=.07)=>new RoundedBoxGeometry(W,H,D,4,Math.min(W,H,D)*r);
export const block=(W,H,D,col,txt,lab=.8,fg=WH,sz=300,o={})=>{const G=new THREE.Group();G.b=mesh(rbox(W,H,D,.08),mat(col,o),G);if(txt!=null){G.p=label(txt,lab,fg,sz);G.p.position.z=D/2+.008;G.add(G.p)}return reg(G)};
export const floor=new THREE.Mesh(new THREE.PlaneGeometry(400,400),new THREE.MeshStandardMaterial({color:0xd3e3ec,roughness:1,envMapIntensity:0}));floor.rotation.x=-Math.PI/2;floor.receiveShadow=true;S.add(floor);
export const sgn=n=>n>0?'+'+n:n<0?'−'+-n:'0',colOf=n=>n>0?RED:n<0?BLU:INK;
const rv=i=>{const x=Math.sin(i*127.1+11.7)*43758.5453;return x-Math.floor(x)};export {rv};
const shards=[...Array(60)].map((_,i)=>reg(mesh(rbox(.2,.2,.2),mat([RED,BLU,INK,'#fff'][i%4]))));
export const boom=(u,x,y,z,o={})=>{if(u<0||u>1.2)return;shards.slice(0,o.n||40).forEach((d,i)=>{const a=i*2.399,v=(3+rv(i)*7)*(o.v||1),vy=(2+rv(i+99)*6)*(o.v||1);const Y=y+vy*u-9*u*u;if(Y<(o.floor??.1))return;d.visible=true;d.position.set(x+Math.cos(a)*v*u,Y,z+Math.abs(Math.sin(a))*v*u);d.rotation.set(u*9+i,u*7,i);d.scale.setScalar((1-u*.6)*(o.s||1));if(o.c)d.material.color.set(o.c[i%o.c.length])})};
const puffs=[...Array(50)].map(()=>reg(new THREE.Mesh(new THREE.SphereGeometry(1,16,12),new THREE.MeshStandardMaterial({color:0xffffff,roughness:1,transparent:true,depthWrite:false}))));
export const smoke=(t,x,y,z,o={})=>{const n=o.n||26;puffs.slice(o.off||0,(o.off||0)+n).forEach((p,i)=>{const L=o.life||1.3,u=((t+i*L/n)%L)/L;p.visible=true;p.position.set(x+(rv(i)-.5)*(o.w||1)+(rv(i+7)-.5)*u*2.2,y+u*(o.h||3.2),z+(rv(i+3)-.5)*.8);p.scale.setScalar((.16+.55*u)*(o.s||1)*(.7+.6*rv(i+5)));p.material.opacity=(o.a||.85)*(1-u)*Math.min(1,u*8);p.material.color.set(o.c||'#ffffff')})};
await loadChars(S,3);export const WD=C[0].act.walk.getClip().duration;
export const look=(p,l,f=30)=>{cam.position.set(...p);cam.up.set(0,1,0);cam.fov=f;cam.updateProjectionMatrix();cam.lookAt(...l);sun.target.position.set(l[0],l[1]>12||l[1]<-6?l[1]:0,0);sun.position.set(l[0]-5,sun.target.position.y+13,9)};
export const mix3=(a,b,q)=>a.map((v,i)=>lerp(v,b[i],q));
export const kick=(t,t0,a=.12)=>t<t0?0:a*Math.exp(-(t-t0)*7)*Math.sin((t-t0)*90);
export const pop=(t,t0,d=.28)=>{const u=clamp((t-t0)/d);return u<=0?0:1+Math.sin(u*Math.PI)*.22*(1-u)-(1-u)**3};
// ---- 2D
export const O={t:0,dark:null};
export const tx=(s,x,y,sz,c=INK,o={})=>{const seg=typeof s=='string'?[[s,c]]:s;g.save();g.font=F(sz);g.textBaseline='alphabetic';const ws=seg.map(q=>g.measureText(q[0]).width),W=ws.reduce((a,b)=>a+b,0),sc=(o.k??1)*Math.min(1,(o.max||1000)/W);if(sc<=0){g.restore();return}g.translate(x,y);g.rotate(o.r||0);g.scale(sc,sc);g.globalAlpha=o.a??1;let q=-W/2;g.lineJoin='round';if(o.halo!==0){g.lineWidth=sz*.26;g.strokeStyle=o.hc||O.dark||ICE;let e=q;seg.forEach((z,i)=>{g.strokeText(z[0],e,0);e+=ws[i]})}seg.forEach((z,i)=>{g.fillStyle=z[1]||c;g.fillText(z[0],q,0);q+=ws[i]});g.restore()};
// 式。[[字,色,出る時刻]] を並べる。場所は最初から決めておき、1つずつその場で出す
export const eq=(parts,y=330,o={})=>{const sz=o.sz||170;g.save();g.font=F(sz);const ws=parts.map(p=>g.measureText(p[0]).width),gp=sz*.16,W=ws.reduce((a,b)=>a+b,0)+gp*(parts.length-1),f=Math.min(1,960/W);g.restore();let x=540-W*f/2;const S1=(p,i)=>{const s=pop(O.t,p[2]??-9);if(s>0)tx(p[0],x+ws[i]*f/2,y,sz*f,p[1]||INK,{k:s,hc:o.hc,halo:o.halo,max:2000})};parts.forEach((p,i)=>{S1(p,i);x+=(ws[i]+gp)*f})};
const sub=t=>{const l=TM.lines.filter(l=>t>=l.t-.06).pop();if(!l)return;const i=l.caps.filter(c=>t>=c[0]-.06).length-1;if(i<0||t>l.t+l.dur+.32)return;const u=clamp((t-l.caps[i][0]+.06)/.12);tx(l.caps[i][1],540,1510+14*(1-u),76,O.dark?WH:INK,{hc:O.dark||ICE,a:u,max:960})};
export const vhs=(t,q)=>{const c=document.createElement('canvas');c.width=w;c.height=h;c.getContext('2d').drawImage(out,0,0);for(let i=0;i<7;i++){const y=((t*(260+i*90)+i*397)%2100-90),H=26+((i*37)%50),d=(18+((i*53)%40))*(i%2?1:-1)*q*(1+.4*Math.sin(t*40+i));g.drawImage(c,0,y*k,w,H*k,d*k,y*k,w,H*k);g.fillStyle=`rgba(255,255,255,${.22*q})`;g.fillRect(0,y*k,w,5*k)}g.fillStyle=`rgba(11,28,44,${.09*q})`;for(let y=0;y<1920;y+=9)g.fillRect(0,y*k,w,4*k)};
export const button=(t,p,y=460)=>{const s=pop(t,p-.1),d=clamp((t-p-.35)/.1),on=t>p+.45;if(s<=0)return;g.save();g.translate(540,y);const q=s*(1-.07*Math.sin(d*Math.PI));g.scale(q,q);g.fillStyle=on?INK:RED;g.beginPath();g.roundRect(-330,-75,660,150,75);g.fill();tx(on?'登録しました':'チャンネル登録',0,27,76,WH,{halo:0});g.restore()};
// SHOTS=[[名前,始まり,3D(t),2D(t),後処理(t)]]
export const run=(SHOTS,reset=()=>{})=>{window.frame=(t,qu=.92)=>{hideChars();hideList.forEach(o=>o.visible=false);floor.visible=true;floor.position.y=0;S.background.set(ICE);S.fog.color.set(ICE);S.fog.near=22;S.fog.far=60;reset();O.t=t;O.dark=null;let s=SHOTS[0];for(const q of SHOTS)if(t>=q[1])s=q;s[2](t);ren.render(S,cam);g.setTransform(1,0,0,1,0,0);g.drawImage(cv,0,0);g.save();g.scale(k,k);s[3](t);g.restore();if(s[4])s[4](t);g.save();g.scale(k,k);sub(t);g.restore();return out.toDataURL('image/jpeg',qu)};window.ready=true};
