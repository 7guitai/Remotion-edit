export const COL={wrap:'#ffffff',skin:'#ffe0bd',hair:'#59311c',eye:'#17171c',cheek:'#ff8093',mouth:'#e5281f'};
const el=(x,y,a,b)=>{const s=new THREE.Shape();s.absellipse(x,y,a,b,0,Math.PI*2);return s};
const hairS=()=>{const s=new THREE.Shape(),R=.9,a0=-.12;s.moveTo(R*Math.cos(a0),R*Math.sin(a0));s.absarc(0,0,R,a0,Math.PI-a0,false);s.lineTo(-.72,-.1);s.lineTo(-.66,.36);s.lineTo(.66,.36);s.lineTo(.72,-.1);s.closePath();return s};
const mouthS=()=>{const s=new THREE.Shape();s.moveTo(-.25,-.36);s.quadraticCurveTo(0,-.42,.25,-.36);s.quadraticCurveTo(.16,-.66,0,-.66);s.quadraticCurveTo(-.16,-.66,-.25,-.36);return s};
export const PARTS=[['eye',el(-.27,.06,.085,.125),[-.27,.06]],['eye',el(.27,.06,.085,.125),[.27,.06]],['mouth',mouthS(),[0,-.5]],['cheek',el(-.5,-.24,.135,.12),[-.5,-.24]],['cheek',el(.5,-.24,.135,.12),[.5,-.24]],['hair',hairS(),[0,.62]]];
// 2D face for the cut surface. o: eye mouth cheek hair (0..1 alpha), smear, odd
export function face(g,w,o={}){const R=w/2;g.save();g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.fillStyle=o.bg||COL.wrap;g.fillRect(0,0,w,w);g.translate(R,R);g.scale(R,-R);g.beginPath();g.arc(0,0,o.bg?1:.9,0,7);g.fillStyle=COL.skin;g.fill();g.save();g.beginPath();g.arc(0,0,.9,0,7);g.clip();
 const sm=o.smear||0;PARTS.forEach(([k,sh,c],i)=>{const al=o[k]??1;if(al<=0)return;const n=sm>0?7:1;for(let j=0;j<n;j++){g.save();g.globalAlpha=al/(n>1?n*.45:1);g.translate(0,j*sm*.07);if(o.odd){const O2=[[-.13,.14,2.1,1.9,.3],[.10,-.12,.8,.6,-.4],[.12,.10,1.7,.8,.55],[.05,-.12,1.6,1.2,0],[.06,-.2,.7,.8,0],[0,.05,1,1,.13]][i];g.translate(c[0]+O2[0],c[1]+O2[1]);g.rotate(O2[4]);g.scale(O2[2],O2[3]);g.translate(-c[0],-c[1])}
  g.beginPath();const P=sh.getPoints(24);P.forEach((p,q)=>q?g.lineTo(p.x,p.y):g.moveTo(p.x,p.y));g.closePath();g.fillStyle=COL[k];g.fill();g.restore()}});g.restore();g.restore()}
const inEl=(x,y,c,a,b)=>((x-c[0])/a)**2+((y-c[1])/b)**2<1;
export const SK=(()=>{const P=[],d=.165;for(let j=-6;j<=6;j++)for(let i=-6;i<=6;i++){const x=(i+(j&1)*.5)*d,y=j*d*.866;if(Math.hypot(x,y)>.83)continue;if([0,1].some(k=>inEl(x,y,PARTS[k][2],.15,.19))||[3,4].some(k=>inEl(x,y,PARTS[k][2],.19,.18))||inEl(x,y,[0,-.5],.3,.2)||y>.30||(Math.abs(x)>.64&&y>-.17))continue;P.push([x,y])}return P})();
function buildMac(scene){
 const red=phy(0xe5301f,.35,'rl'),yel=phy(0xffb61e,.35,'cl');
 const cm=(c,k)=>phy(new THREE.Color(c).getHex(),.24,'c'+k,{clearcoat:1,clearcoatRoughness:.12});const mat={};for(const k in COL)mat[k]=cm(COL[k],k);
 // striped wrapper so that rolling is visible
 const st=paint(256,16,(g,w,h)=>{g.fillStyle='#fff';g.fillRect(0,0,w,h);g.fillStyle='#ffb9bf';for(let i=0;i<8;i++)g.fillRect(i*32+4,0,9,h)});const side=cm(0xffffff,'sd');side.map=st;
 const tx=f=>paint(768,768,(g,w)=>f(g,w));G.tP=tx((g,w)=>face(g,w));const cap3=(t,k)=>{const m=phy(0xffffff,.28,'k'+k,{clearcoat:.8});m.map=t;return m};
 const dg=new THREE.CylinderGeometry(1,1,1,72);dg.rotateX(Math.PI/2);dg.translate(0,0,-.5);{const p=dg.attributes.position,n=dg.attributes.normal,u=dg.attributes.uv;for(let i=0;i<p.count;i++)if(Math.abs(n.getZ(i))>.5)u.setXY(i,p.getX(i)*.5+.5,p.getY(i)*.5+.5)}
 const full=cap3(tx((g,w)=>face(g,w)),'f'),blank=cap3(tx((g,w)=>face(g,w,{eye:0,mouth:0,cheek:0,hair:0})),'b'),odd=cap3(tx((g,w)=>face(g,w,{odd:1})),'o'),pm=cap3(G.tP,'p');
 const disc=(m)=>mm(dg,[side,m,m],scene);G.dF=disc(full);G.dF2=disc(full);G.dP=disc(pm);G.dW=disc(odd);for(let i=0;i<6;i++)G['dB'+i]=disc(blank);
 G.cd=new THREE.InstancedMesh(dg,[side,full,full],150);G.cd.castShadow=G.cd.receiveShadow=true;G.cd.frustumCulled=false;scene.add(G.cd);
 // log made of rods
 {const g=G.log=grp(scene);G.pt=PARTS.map(([k,s])=>{const e=new THREE.ExtrudeGeometry(s,{depth:1,bevelEnabled:false,curveSegments:24});e.translate(0,0,-1);return mm(e,mat[k],g)});
  const c=new THREE.CylinderGeometry(.085,.085,1,14);c.rotateX(Math.PI/2);c.translate(0,0,-.5);G.sk=new THREE.InstancedMesh(c,mat.skin,SK.length);G.sk.castShadow=G.sk.receiveShadow=true;G.sk.frustumCulled=false;g.add(G.sk);
  const d=new THREE.CylinderGeometry(.9,.9,1,72);d.rotateX(Math.PI/2);d.translate(0,0,-.5);G.core=mm(d,mat.skin,g);G.wr=mm(new THREE.BufferGeometry(),mat.wrap,g)}
 {const g=new THREE.SphereGeometry(1,50,36);const p=g.attributes.position;for(let i=0;i<p.count;i++){const v=V(p.getX(i),p.getY(i),p.getZ(i));v.multiplyScalar(1+.08*fbm(v.x*1.6,v.y*1.6,v.z*1.6,3));p.setXYZ(i,v.x,v.y,v.z)}g.computeVertexNormals();G.bal=mm(g,mat.eye,scene)}
 for(const k of['rA','rB']){const c=new THREE.CapsuleGeometry(1,1,10,30);c.rotateZ(Math.PI/2);G[k]=mm(new THREE.CylinderGeometry(1,1,1,40),mat.eye,scene)}
 // brush, tip at the origin, handle up
 {const g=G.bru=grp(scene);G.btip=mm(lathe([[0,0],[.12,.12],[.26,.45],[.3,.8],[.22,1.1]],30),phy(0x17171c,.4,'bt'),g);mm(lathe([[.24,1.05],[.27,1.1],[.27,1.6],[.2,1.65]],30),G.st,g);const h=mm(new THREE.CylinderGeometry(.17,.21,4.6,24),phy(0xd8432f,.3,'bh'),g);h.position.y=3.9}
 // tongue: tip at the origin, body hangs below
 {const c=new THREE.CapsuleGeometry(1.15,7,16,36);c.translate(0,-4.65,0);c.scale(1,1,.34);G.tng=mm(c,phy(0xff6f86,.18,'tg',{clearcoat:1}),scene)}
 {const b=mm(boxUV(new THREE.BoxGeometry(7.6,.4,4.6),.25),std('Planks012',{color:0xffe9cf}),scene);b.material.color.setRGB(1.9,1.5,1.15);G.tbl=b}
 // scale with a display
 {const g=G.scl=grp(scene);const b=mm(new THREE.CylinderGeometry(2.6,2.9,.55,60),yel,g);b.position.y=.27;const t=G.tK=paint(512,220,(q,w,h)=>{});const m=new THREE.Mesh(new THREE.PlaneGeometry(2.6,1.12),new THREE.MeshBasicMaterial({map:t}));m.position.set(0,.62,2.95);m.rotation.x=-.25;const k=mm(new THREE.BoxGeometry(2.9,1.4,.25),phy(0x2a3340,.4,'kb'),g);k.position.set(0,.62,2.8);k.rotation.x=-.25;g.add(m)}
 // cleaver, edge at the origin
 {const g=G.cut=grp(scene);const b=mm(new THREE.BoxGeometry(.09,1.7,3.0),G.st,g);b.position.set(0,.85,0);const h=mm(new THREE.CylinderGeometry(.2,.2,1.6,20),red,g);h.rotation.x=Math.PI/2;h.position.set(0,1.3,2.2)}
 G.dim=grp(scene);{const m=new THREE.MeshBasicMaterial({color:0xff4a2a});const add=(a,b,r=.05)=>{const c=new THREE.Mesh(new THREE.BoxGeometry(...a),m);c.position.set(...b);G.dim.add(c)};add([2,.035,.035],[0,0,0]);add([.04,.28,.04],[-1,0,0]);add([.04,.28,.04],[1,0,0])}
}
