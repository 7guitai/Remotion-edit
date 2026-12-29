=====BUILD=====
function buildMac(scene){place(scene,'lawn');
 const pi=Math.PI, root=k=>G[k]=grp(scene), plc=(p,g,m,x=0,y=0,z=0)=>{const b=mm(g,m,p);b.position.set(x,y,z);return b},
 box=(p,m,w,h,d,x,y,z,r=0)=>plc(p,r?new THREE.ExtrudeGeometry(rr(w,h,r),{curveSegments:3,depth:d-.024,bevelSize:.012,bevelThickness:.012,bevelOffset:-.012,bevelSegments:1}).translate(0,0,.012-d/2):bx(w,h,d),m,x,y,z),
 drum=(p,m,r,l,x,y,z,n=32)=>plc(p,cyl(r,r,l,n).rotateZ(pi/2),m,x,y,z),
 arc=(ri,ro,l,a=-pi/2,b=pi/2,bv=.012)=>{const s=new THREE.Shape();s.absarc(0,0,ro,a,b);s.absarc(0,0,ri,b,a,true);s.closePath();return boxUV(ext(s,l,bv).translate(0,0,-l/2).rotateY(pi/2),.58)},
 band=(p,m,x,r,R,l,a,b)=>plc(p,arc(r,R,l,a,b),m,x),
 batch=(p,g,m,n)=>{const b=new THREE.InstancedMesh(g,m,n);b.frustumCulled=false;b.castShadow=b.receiveShadow=true;p.add(b);return b},
 coat=c=>phy(c,.32,'enamel'),yellow=coat(0xffaf06),red=coat(0xf22e0d),blue=coat(0x008bbf),white=coat(0xe8f3fc),black=coat(0x122334),tyre=coat(0x16181a),
 silver=metal(0xe1ebfb,.23,'chromium',cap(.55,.6,.65)),gun=metal(0x536278,.38,'gun',cap(.18,.21,.25)),light=glow(5,3,.95),ice=glow(1.2,3,5),soil=soilMat();
 const cement=patch(new THREE.MeshStandardMaterial({color:0xc7c4b9,roughness:.88,normalMap:tex('Rock030','NormalGL'),normalScale:new THREE.Vector2(.18,.18)}),{key:'cast',uniforms:{grain:{value:tex('Rock030')}},head:'uniform sampler2D grain;',map:`vec3 q=vWP;vec2 uv=vec2(q.x+.51*q.z,q.y+.73*q.z);float f=texture2D(grain,uv*.44).g;diffuseColor.rgb*=.61+f*.85+.22*texture2D(grain,uv*3.).r;diffuseColor.rgb*=1.-.35*smoothstep(1.,1.65,3.65-q.y);`});
 const plate=patch(new THREE.MeshStandardMaterial({color:0x98bbd1,roughness:.31,metalness:.83,envMapIntensity:1.65}),{key:'scuff',uniforms:{wear:{value:tex('Rock035')}},head:'uniform sampler2D wear;',rough:`vec2 uv=vec2(vWP.x+vWP.z*.54,vWP.y+vWP.z*.4);float a=texture2D(wear,uv*vec2(.6,4.)).r;roughnessFactor+=a*.36-.07;diffuseColor.rgb*=.76+a*.78;`});
 const stripe=coat(0xffffff);stripe.map=paint(512,64,g=>{g.fillStyle='#ffba00';g.fillRect(0,0,512,64);g.fillStyle='#151922';for(let x=-64;x<550;x+=64){g.beginPath();g.moveTo(x,0);g.lineTo(x+32,0);g.lineTo(x,64);g.lineTo(x-32,64);g.fill()}});
 const label=(p,w,h,x,y,z,draw)=>plc(p,new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map:paint(1024,512,draw),side:THREE.DoubleSide}),x,y,z);
 // The TBM axis runs left to right. Both halves have the same split flanges.
 const shell=root('skin'),lid=root('lid');
 for(const p of [shell,lid]){
 band(p,plate,0,1.69,1.88,3.6);
 for(const x of [-1.69,-.59,.59,1.69]){
 band(p,gun,x,1.615,1.92,.135);band(p,x*x>1?yellow:silver,x,1.607,1.934,.083);
 for(let i=-6;i<=6;i++){const a=i*.242;drum(p,silver,.048,.165,x,1.779*Math.sin(a),-1.779*Math.cos(a),6)}
 }
 for(const s of [-1,1]){
 box(p,yellow,3.59,.207,.07,0,s*1.787,.013,.035);
 box(p,black,2.94,.055,.02,0,s*1.787,.057);
 for(let i=-6;i<=6;i++)plc(p,cyl(.048,.048,.04,6).rotateX(pi/2),silver,i*.267,s*1.787,.08);
 box(p,ice,2.75,.045,.07,0,s*1.49,-.54);
 }
 }
 const wheel=root('wheel');
 for(const [m,r,R,l,x] of [[red,1.46,1.86,.29,0],[silver,1.72,1.82,.32,.025],[yellow,1.48,1.59,.36,0],[gun,.78,.87,.26,0]])band(wheel,m,x,r,R,l,0,pi*2-.002);
 for(let i=0;i<8;i++){
 const g=grp(wheel);g.rotation.x=pi*i/4;box(g,red,.34,1.35,.32,0,.96,0,.055);
 for(let j=0;j<4;j++){box(g,silver,.18,.17,.26,.201,.57+j*.27,.016,.035).rotation.z=-.29;drum(g,gun,.054,.05,.294,.58+j*.27,.016,6)}
 for(let j=0;j<3;j++){const a=(j-1)*.256;const h=grp(g);h.rotation.x=a;box(h,gun,.24,.26,.21,.185,1.756,0,.04);box(h,yellow,.13,.19,.22,.313,1.78,0,.025).rotation.x=.26}
 }
 drum(wheel,gun,.54,.54,0,0,0);drum(wheel,yellow,.43,.23,.29,0,0,8);drum(wheel,silver,.23,.19,.46,0,0,6);
 const motor=root('drive');
 for(const [m,r,l,x] of [[silver,.32,2.45,.18],[gun,1,.37,1.31],[red,.87,.17,1.09],[blue,.65,1.14,.43],[gun,.73,.14,-.18],[yellow,.53,.48,-.49],[silver,.38,.14,-.78]])drum(motor,m,r,l,x,0,0);
 for(let j=0;j<16;j++){const g=grp(motor);g.rotation.x=pi*j/8;box(g,blue,1.08,.105,.063,.43,.672,0);drum(g,silver,.062,.08,.975,.777,0,6)}
 for(let i=0;i<4;i++){const s=i%2?-1:1;
 const path=new THREE.CatmullRomCurve3([V(-.6,s*.32,.32),V(-.48,s*.64,.57),V(.18,s*(.88+i*.055),.65),V(1,s*.75,.55)]);
 plc(motor,new THREE.TubeGeometry(path,18,.042,7),i<2?black:red)}
 const jacks=root('jacks');G.rams=[];
 for(const a of [-1.31,-.85,0,.85,1.31]){
 const g=grp(jacks);g.rotation.x=a;
 for(const [m,r,l,x] of [[yellow,.157,1.34,-.93],[black,.167,.1,-1.51],[gun,.17,.12,-.32],[silver,.14,.085,-1.61]])drum(g,m,r,l,x,0,-1.337,16);
 const d=drum(g,silver,.102,1,-1.72,0,-1.337,16),foot=drum(g,yellow,.212,.12,-1.78,0,-1.337,12);G.rams.push([d,foot])
 }
 // Precast segments with beveled joints, recessed fasteners and dark gaskets
 const segment=(p,a,b,len,R=1.59)=>{
 band(p,cement,0,1.27,R,len,a+.009,b-.009);
 for(const x of [-1,1])for(const v of [a+.14,b-.14]){
 const g=grp(p);g.rotation.x=v;drum(g,gun,.072,.032,x*len/2,0,-1.428,12);drum(g,silver,.044,.049,x*len/2,0,-1.428,6);
 plc(g,cyl(.045,.045,.025,8).rotateX(pi/2),gun,x*len*.32,0,-1.267)}
 };
 for(let i=0;i<6;i++){const a=-pi/2+i*pi/3;segment(root('seg'+i),a,a+pi/3,1.2)}
 for(const [key,r] of [['lining',1.59],['final',1.88]]){
 const p=root(key);for(let i=0;i<3;i++)segment(p,-pi/2+i*pi/3,-pi/2+(i+1)*pi/3,1.17,r);
 box(p,black,1.19,.093,.097,0,.76,-.97);box(p,ice,.77,.049,.108,0,.76,-.95);
 box(p,yellow,1.19,.091,.073,0,-.63,-1.059);
 // group static pieces by material
 const groups=new Map();p.updateMatrixWorld(true);p.traverse(q=>{if(q.isMesh){if(!groups.has(q.material))groups.set(q.material,[]);let g=q.geometry.clone().applyMatrix4(q.matrixWorld);groups.get(q.material).push(g.index?g.toNonIndexed():g)}});
 p.clear();for(const [m,gs] of groups)mm(mergeGeometries(gs),m,p);
 for(let i=1;i<20;i++){G[key+i]=p.clone();scene.add(G[key+i])}
 }
 G.chips=batch(scene,rockGeo(77,.9,0),soil,144);
 G.drops=batch(scene,new THREE.IcosahedronGeometry(1,0),phy(0x84e1fc,.08,'drop',{clearcoat:1}),128);
 const wet=patch(new THREE.MeshStandardMaterial({color:0x087e9d,roughness:.1,metalness:.48,envMapIntensity:2,normalMap:tex('Rock035','NormalGL'),normalScale:new THREE.Vector2(.38,.38)}),{key:'runoff',end:`float f=causticWeb(vWP.xz*3.,uT*2.);outgoingLight+=vec3(.11,.39,.52)*f*(.35+smoothstep(1.1,1.8,vWP.z));`});
 G.pool=mm(new THREE.PlaneGeometry(12,2.2,100,22).rotateX(-pi/2),wet,scene);
 for(let i=0;i<9;i++)G['earth'+i]=sbox(soil,scene,.39);
 const street=root('street');
 box(street,black,13,.16,3.8,0,.08,-1.46);
 for(let i=-7;i<=7;i++)box(street,white,.52,.018,.069,i*.85,.167,-1.16);
 for(let i=-4;i<=4;i++){
 const h=1.05+1.63*(.5+.5*Math.sin(i*7.72+2));
 const x=i*1.36;box(street,[white,yellow,blue][(i+6)%3],1.16,h,1.13,x,.16+h/2,-2.7,.046);box(street,white,1.22,.1,1.19,x,h+.18,-2.7);
 for(let j=0;j<h-.38;j+=.43)for(const s of [-1,0,1])box(street,black,.234,.26,.03,x+s*.325,.46+j,-2.125)
 }
 const car=(i)=>{const g=root('car'+i),m=[red,yellow,blue,white][i%4];box(g,m,1.4,.4,.74,0,.37,0,.11);box(g,black,.86,.37,.668,-.06,.653,0,.115);box(g,m,.82,.064,.695,-.06,.825,0,.03);
 for(const s of [-1,1]){box(g,light,.055,.13,.165,.699,.386,s*.21);for(const k of [-1,1]){plc(g,cyl(.197,.197,.124,18).rotateX(pi/2),tyre,.44*k,.2,s*.337);plc(g,cyl(.1,.1,.135,10).rotateX(pi/2),silver,.44*k,.2,s*.344)}}};
 for(let i=0;i<8;i++)car(i);
 for(let i=0;i<2;i++){const g=root('barr'+i);box(g,stripe,2.32,.37,.11,0,.61,0);for(const s of [-1,1]){box(g,red,.098,.77,.1,s*.96,.4,0);box(g,black,.32,.09,.48,s*.96,.045,0);plc(g,cyl(.105,.12,.16),light,s*.96,.877,0)}}
 const road=root('road');box(road,black,6,.15,4,0,-.075,0);for(let i=-3;i<=3;i++)box(road,white,.47,.01,.085,.87*i,.008,0);
 G.other=road.clone();scene.add(G.other);
 const lift=root('lift');box(lift,yellow,3.58,.31,.35,0,2.45,0,.07);box(lift,stripe,3.22,.185,.02,0,2.45,.182);
 for(const s of [-1,1]){plc(lift,cyl(.045,.045,13),gun,s*1.29,8.9,0);for(const k of [-1,1])plc(lift,cyl(.064,.064,1.23),silver,s*1.29,1.9,k*.42).rotation.x=-k*.65}
 const wagon=root('cart');box(wagon,yellow,3.22,.22,1.61,0,.4,0,.08);box(wagon,stripe,3.05,.16,.02,0,.4,.82);
 for(const s of [-1,1])for(const k of [-1,1]){plc(wagon,cyl(.205,.205,.22,16).rotateX(pi/2),gun,s*1.12,.207,k*.67);plc(wagon,cyl(.1,.1,.24,8).rotateX(pi/2),red,s*1.12,.207,k*.67)}
 const checks=coat(0xffffff);checks.map=paint(800,100,g=>{for(let i=0;i<32;i++)for(let j=0;j<4;j++){g.fillStyle=(i+j)%2?'#111625':'#fff';g.fillRect(i*25,j*25,25,25)}});
 for(let i=0;i<2;i++){const g=root('flag'+i);box(g,checks,2.23,.37,.035,1.115,0,0);box(g,red,2.23,.06,.048,1.115,.198,0)}
 const base=root('channel');box(base,cement,12,.31,1.83,0,1.545,1.38);box(base,gun,12,.16,.15,0,1.717,2.22);
 for(let i=-5;i<=5;i++){box(base,gun,.074,1.18,1.7,i, .85,1.34);box(base,yellow,.21,.081,.18,i,1.73,2.25)}
 const deck=root('deck');box(deck,gun,5.72,.16,1.16,0,1.63,2.65);box(deck,stripe,5.72,.11,.03,0,1.63,3.24);
 for(const s of [-1,1])box(deck,gun,.148,1.35,.148,s*1.81,.94,2.68);
 const pad=root('pad');box(pad,cement,5.42,.28,3.4,0,1.57,.5);for(const s of [-1,1])box(pad,gun,4.8,.36,.56,0,1.81,s*.98);
 G.wall=sbox(cement,scene);G.stop=sbox(stripe,scene);
 const arrow=root('arrow');box(arrow,red,1.39,.24,.12,.04,0,0,.08);for(const s of [-1,1])box(arrow,red,.83,.25,.13,-.45,.214*s,0,.08).rotation.z=s*.75;
 const train=root('train');
 for(let i=0;i<4;i++){
 const x=-3.66*i;box(train,white,3.51,1.63,1.53,x,1.015,0,.225);box(train,black,3.54,.652,1.56,x,1.29,0,.145);
 for(const s of [-1,1]){box(train,blue,3.52,.223,1.565,x,.792,0);box(train,red,3.46,.044,1.58,x,.626,0);
 for(let j=-2;j<=2;j++)box(train,white,.085,.67,.056,x+j*.58,1.286,s*.777);
 for(const k of [-1,1])plc(train,cyl(.192,.192,.15,16).rotateX(pi/2),gun,x+k*1.08,.195,s*.505)}
 box(train,gun,2.13,.134,1.02,x,1.88,0,.042);
 }
 for(const s of [-1,1]){box(train,light,.064,.155,.329,1.768,.76,.481*s,.026);box(train,black,.078,.187,.36,1.755,.445,s*.48)}
 box(train,ice,.062,.115,.58,1.775,1.73,0);
 const track=root('track');for(const s of [-1,1])box(track,silver,16,.144,.135,0,-.072,s*.506);for(let i=0;i<40;i++)box(track,gun,.19,.104,1.7,-7.8+i*.4,-.19,0);
 const ticket=root('ticket');box(ticket,yellow,5.4,2.67,.18,0,0,0,.185);
 label(ticket,5.23,2.49,0,0,.096,(g,w,h)=>{
 g.fillStyle='#ffe1a0';g.fillRect(0,0,w,h);g.fillStyle='#10314b';g.fillRect(0,0,w,105);g.fillStyle='#fff';g.font='900 65px NS';g.fillText('地下鉄　　片道きっぷ',43,77);g.fillStyle='#10314b';g.font='900 91px NS';g.fillText('出発駅 → 到着駅',56,245);g.fillStyle='#c5240f';g.font='900 118px NS';g.fillText('￥ ?,???,???,???',34,407);for(let i=0;i<163;i++)g.fillRect(42+i*5,441,1+i%4,48);g.strokeStyle='#10314b';g.setLineDash([12,9]);g.lineWidth=4;g.strokeRect(883,-12,151,550)});
 const purse=root('purse');for(const s of [-1,1]){const g=grp(purse);g.rotation.x=s*.54;box(g,red,1.38,.926,.184,0,.42,0,.19);box(g,black,1.26,.855,.096,0,.45,-s*.111,.14);box(g,yellow,1.45,.109,.16,0,.92,0,.05);plc(g,new THREE.SphereGeometry(.121,14,10),yellow,s*.108,1.046,0)}
 // Combine stationary details into material batches, preserving all moving pivots.
 for(const name of ['wheel','skin','lid','drive','street','cart','train','track',...Array.from({length:8},(_,i)=>'car'+i)]){
 const p=G[name],sets=new Map();p.updateMatrixWorld(true);
 p.traverse(o=>{if(!o.isMesh)return;let g=o.geometry.clone().applyMatrix4(o.matrixWorld);if(!sets.has(o.material))sets.set(o.material,[]);sets.get(o.material).push(g.index?g.toNonIndexed():g)});
 p.clear();for(const [m,gs] of sets)mm(mergeGeometries(gs),m,p)
 }
 G.beam=new THREE.PointLight(0xff8925,0,6);scene.add(G.beam);
}
=====MAIN=====
const Y=3.65,pi=Math.PI,sin=Math.sin,cos=Math.cos;
// Compact distant scenery batches into the portrait frustum each frame.
scene.userData.L.shadow.mapSize.setScalar(w<500?768:3072);
const distant=scene.children.filter(o=>o.isInstancedMesh&&o!==G.chips&&o!==G.drops).map(o=>{
 const all=[],m=new THREE.Matrix4();o.geometry.computeBoundingSphere();
 for(let j=0;j<o.count;j++){o.getMatrixAt(j,m);all.push(o.geometry.boundingSphere.clone().applyMatrix4(m))}
 return [o,all,o.instanceMatrix.array.slice(),o.instanceColor?.array.slice()]
});
const frustum=new THREE.Frustum();
scene.onBeforeRender=(renderer,sc,view)=>{
 frustum.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(view.projectionMatrix,view.matrixWorldInverse));
 for(const [o,all,data,tint] of distant){
 let count=0;
 for(let i=0;i<all.length&&count<300;i++){
 if(!frustum.intersectsSphere(all[i]))continue;
 o.instanceMatrix.array.set(data.subarray(16*i,16*i+16),16*count);
 if(tint)o.instanceColor.array.set(tint.subarray(3*i,3*i+3),3*count);
 count++
 }
 o.count=count;o.instanceMatrix.needsUpdate=true;if(tint)o.instanceColor.needsUpdate=true;
 }
};
function lens(u,...keys){
 CK.k=0;
 camera(u,keys.map(([f,x,y,z,a=0,b=3.05,d=0,v=44])=>[f,[Math.abs(x)<1.75?x*2:x,y,z],[a,b,d],v]));
}
function actor(i,x,y,z,r,p,t,s=1,face='smile'){put(i,V(x,y,z),r,p,t,{s,face})}
function team(t,p='point',q='direct',face='smile',x=1.84,z=1.83,s=1.18){
 actor(1,-x,FY,z,.48,p,t,s,face);actor(2,x,FY,z,-.55,q,t,s,face)
}
const slab=(i,...args)=>G['earth'+i].userData.box(...args);
function city(t,roof=true,end=7){
 slab(0,-7,7,FY,1.71,-4,1.52);slab(1,-7,7,1.71,5.58,-4,-2.04);slab(2,end,7,1.71,5.58,-2.04,.58);
 if(roof){slab(3,-7,7,5.58,6.44,-4,.58);show(G.street,0,6.44,0);
 for(let i=0;i<5;i++)show(G['car'+i],(t*1.38+i*2.65)%13.25-6.62,6.604,-.32,.72)}
}
function shield(x,y,a,closed=0,ram=0,cut=true){
 show(G.skin,x,y,0);
 if(closed>0)show(G.lid,x,y,0).rotation.x=pi*closed;
 if(!cut)return;
 show(G.drive,x,y,0);show(G.wheel,x+1.99,y,0).rotation.x=a;
 show(G.jacks,x,y,0);for(const [d,f] of G.rams){d.position.x=-1.68-ram/2;d.scale.x=.21+ram;f.position.x=-1.74-ram}
}
function lining(x,n,whole=false,finish=0){
 for(let j=0;j<n;j++)for(let k=0;k<=(+whole);k++){
 const i=j*2+k,key=(j<finish?'final':'lining')+(i||'');
 show(G[key],x-.6-j*1.2,Y,0).rotation.x=k*pi
 }
}
function glowAt(x,y,z,p,c=0xff8822){show(G.beam,x,y,z);G.beam.intensity=p;G.beam.color.setHex(c)}
function grit(t,x,y,z,r=.12,n=94){
 inst(G.chips,n,(o,i)=>{const u=(t*1.68+rv(i))%1,b=rv(i+90);
 o.position.set(x-u*(.3+rv(i+10)*2.1),y+b*2.66+u*1.45-4*u*u,z+u*rv(i+51)*1.64);
 o.scale.setScalar(r*(.28+rv(i+12))*(1-u*u));o.rotation.set(u*12,i,u*6)})
 smoke(t,x,y+.35,z,24,.37,1.81,[.63,.39,.21],.22)
}
function dust(t,b,x,y,z,n=42){
 const u=t-b;if(u<0||u>1.15)return;
 for(let i=0;i<n;i++){const a=rv(i)*6.28,l=rv(i+44)*3.2*u;
 gl(x+l*cos(a),y+u*(.4+rv(i+9)*2.48),z+l*sin(a),.24+u*.77,.24*(1-ss(.08,.76,u)),[.6,.39,.23])}
}
function runoff(t,x,b,strength=1){
 show(G.channel,0,0);const u=Math.max(t-b,0),p=show(G.pool,0,1.775,1.12),a=p.geometry.attributes.position;
 p.material.normalMap.offset.set(t*.27,t*.14);p.material.normalMap.repeat.set(6,1.3);
 for(let i=0;i<a.count;i++){const X=a.getX(i),z=a.getZ(i),r=Math.hypot(X-x,z);
 a.setY(i,.026*sin(7*X+t*5+z*4)+.02*cos(z*14+X*4-t*6)+strength*.34*sin(10*r-31*u)*Math.exp(-((r-u*3)**2)*2-u*1.6))}
 a.needsUpdate=true;p.geometry.computeVertexNormals();
 inst(G.drops,128,(o,i)=>{let v=u-rv(i+41)*.14;if(v<=0)return false;
 const h=1.785+(3+rv(i+90)*5)*strength*v-11*v*v;if(h<1.77)return false;
 o.position.set(x+(rv(i)-.5)*v*8,h,1.06+(rv(i+21)-.5)*v*3.3);
 o.scale.set(.024,.04+Math.abs(v-.26)*.25,.024).multiplyScalar(.54+rv(i+7));o.rotation.z=(.5-rv(i))*1.45})
}
function impact(t,b,x,y,z,p=.19){
 spark(t,b,x,y,z,48,8,{life:.52,sp:6,up:5});dust(t,b,x,y,z);shake(t,b,p)
}
function subway(x,extent=8,y=2.02){
 show(G.track,extent-8,y,0);show(G.train,x,y,0)
}
const SH={
 hook(t,S,E,c){
 const u=(t-S)/(E-S),h=ss(c[1]-.44,c[2]+.24,t),x=-2.32+9.32*h;
 city(t,true,x);if(h<1)grit(t,x,2.16,.54,.16);
 if(h>.48)subway(-6+ss(c[2],E+.31,t)*12,Math.min(8,x));
 team(t,h<.8?'crank':'cheer',h<.8?'point':'dance',h<.8?'smile':'joy');
 lens(u,[0,-4.8,6.5,15,0,3.63],[1,2.88,4.2,14.4,0,3.43]);spark(t,c[3],0,3,.94,38)
 },
 fall(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3],h=ss(c[1]-.5,c[2],t),x=-.2+h*1.94;
 city(t,true,x);actor(1,x-1.33,1.71,.06,1.05-h*.78,t<c[2]?'crank':'panic',t,1.34,t<c[2]?'smile':'shock');
 if(t<c[2])grit(t,x,1.84,.36);else inst(G.chips,144,(o,i)=>{
 const v=t-b+.46-rv(i+22)*.41,r=.18+rv(i)*.37,f=rv(i+53)*3.8-1.94;
 const stop=1.72+r*.6+rv(i+17)*(1.9-Math.abs(f)*.59);
 o.position.set(.19+f,Math.max(stop,5.56-17*Math.max(0,v)**2),.46+rv(i+46)*.72);o.scale.setScalar(r);o.rotation.set(i,Math.min(.5,Math.max(v,0))*8,i*2)});
 actor(0,-1.45,FY,2.5,.62,t<c[2]?'point':'panic',t,1.13,'shock');
 lens(u,[0,-2.9,4.6,10.8],[1,.7,3,10.53,0,3.47]);impact(t,b,0,1.94,1.35,.31);dust(t,b+.11,.54,1.96,1.22,16)
 },
 road(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[1]-.26,c[2],t),r=1.23*k;
 for(const s of [-1,1]){slab(s+1,s<0?-7:r,s<0?-r:7,FY,3.35,-2,2);show(s<0?G.road:G.other,s*(3+r),3.5,0);
 if(k>.56)show(G['barr'+(s+1)/2],s*(r+.18),3.5+land(t,c[2],3,.35),0).rotation.y=pi/2;
 for(let i=0;i<4;i++){const q=ss(S,c[3]+i*.19,t);show(G['car'+((s+1)*2+i)],s*(2.49+i*1.53+(1-q)*.9),3.5+.053*Math.max(0,sin(t*13+i))*q,-s*.87,.94).rotation.y=s>0?pi:0}}
 slab(1,-1.25,1.25,FY,3.34-k*3,-2,2);if(k>0&&k<1)grit(t,.61,3.34-k*3,1.49);
 actor(3,-1.82,3.5,1.56,.67,k>.56?'panic':'direct',t,.89,k>.56?'shock':'sad');
 lens(u,[0,4.8,11.7,13,0,3.3],[1,10.5,14.3,7.8,0,3.53]);impact(t,c[2],0,3.54,1)
 },
 pit(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[1]-.43,c[2]-.14,t),h=6.43-4.72*k;
 slab(0,-7,-2.62,FY,6.43,-3,.61);slab(1,2.62,7,FY,6.43,-3,.61);slab(2,-2.62,2.62,FY,h,-3,.61);slab(3,-2.62,2.62,h,6.43,-3,-2.15);
 if(k<1)grit(t,1.21,h,.23,.205);
 const b=c[3]+.34,y=Y+11.3*(1-ss(c[2]-.87,b,t))+.13*Math.abs(sin(21*(t-b)))*ss(b-.04,b,t)*Math.exp(-8*Math.max(0,t-b));
 const x=-.16+.21*sin(4*t)*clamp((y-Y)/4);
 shield(x,y,.35,1);show(G.lift,x,y,0);
 team(t,'direct','point');lens(u,[0,-3.8,10,16,0,3.8],[.53,2.8,6.6,16,0,5.15],[1,4.1,4.2,13.8]);impact(t,b,0,1.71,.57)
 },
 shell(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3],k=ss(c[1]-.33,c[2]-.26,t);
 city(t,false);shield(0,Y,.28,1-k);
 actor(1,-.92,2.02,.36,.41,k>.89?'akimbo':'direct',t,1.03,'joy');
 inst(G.chips,109,(o,i)=>{const a=b-.46+rv(i)*.83,v=t-a,r=.13+rv(i+21)*.21,x=rv(i+39)*3.56-1.78;
 o.position.set(x+Math.sign(x)*Math.max(0,v)*1.62,5.54+r*.58+(v<0?Math.min(7,-v*9):Math.max(0,v*(2+rv(i+44)*3)-6*v*v)),rv(i+22)*.59-.48);o.rotation.set(i,t*4,x);o.scale.setScalar(r)});
 lens(u,[0,6,6.2,11.8],[1,-2.32,3.72,12.33]);impact(t,b,0,5.6,.04,.1)
 },
 face(t,S,E,c){
 const u=(t-S)/(E-S),v=Math.max(0,t-c[2]+.32),x=-1.26+.8*ss(c[2],E,t);
 shield(x,Y,.25+v*v*4.35,.99);slab(0,-7,7,FY,1.71,-3,1.51);
 if(t>c[3]-.44){grit(t,x+2.28,2.08,.84,.175);spark(t,c[3],x+2.25,3.81,1.63,40)}
 lens(u,[0,7.7,5.95,8.8,.36,3.17],[.64,10.2,3.45,1,.83,3.55],[1,9.9,2.72,4.1,1.21,3.32]);shake(t,c[3],.12)
 },
 stuck(t,S,E,c){
 const u=(t-S)/(E-S),v=ss(c[1]-.27,c[1]+.33,t),x=-.04+v*.174*sin(t*13);
 city(t,true,2.73);shield(x,Y,t*5);
 for(let i=0;i<2;i++){actor(1+i,-1.35+i*1.69,1.71,1.09,1.23-.89*ss(c[2],c[3],t),t<c[3]?'run':'shrug',t*1.68,1.09,'sad');smoke(t,-1.72+i*1.69,1.74,1.13,14,.26,.4,[.8,.63,.4],.19)}
 lens(u,[0,-4.35,4.39,11.6],[1,2.52,3.46,10.51]);if(t>=c[3])cross(0,4.36,1.78,.88)
 },
 ring(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3],x=-.79;
 show(G.pad,.6,0,0);shield(1.63,Y,.18,1);
 for(let i=0;i<6;i++){const a=b-(5-i)*.214,d=clamp((a-t)/.62),v=pi*(i-1)/3;
 if(t<a-.64)continue;
 show(G['seg'+i],x-3.17*d,Y+sin(v)*d*3.6,-cos(v)*d*3.6).rotation.x=-.59*d;
 spark(t,a,x-.56,Y+sin(v)*1.43,-cos(v)*1.43,16,60+i,{life:.35})}
 lens(u,[0,-7.9,5.23,8.9,-.26,3.17],[1,-9.02,3.3,1.26,-.74,3.59]);shake(t,b,.115)
 },
 push(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[2]-.15,c[3]+.38,t),x=-.22+1.28*k;
 city(t,true,2.06+1.28*k);lining(-2.02,4);shield(x,Y,k*7,0,k*1.28);if(k>0)grit(t,x+2.27,2.07,.49);
 actor(1,-1.28,FY,1.95,.32,k>.71?'cheer':'point',t,1.13,'joy');
 lens(u,[0,-4.24,4.05,11.71,-.89,2.98],[1,2.71,5.32,13.4,.12,2.87]);impact(t,c[2],-1.96,2.41,.03,.09)
 },
 rep(t,S,E,c){
 const u=(t-S)/(E-S),q=u*4,i=Math.floor(q),v=q-i,k=ss(0,.64,v),x=-2.43+1.2*(i+k),b=S+(i+.91)*(E-S)/4;
 city(t,true,x+2.34);lining(-4.23+i*1.2,3+i);shield(x,Y,t*7,0,1.2*(k-ss(.65,.94,v)));grit(t,x+2.34,2.07,.56);
 show(G.lining18,x-2.4,Y+land(t,b,6,.32),0);
 actor(3,x-1.02,FY,1.76,1.27,'run',t,1.04,'joy');
 lens(u,[0,-5.91,6.35,13,-2.69,2.88],[1,5.95,4,13.74,2.19,2.83]);impact(t,b,x-2.38,2.46,.11,.084)
 },
 goal(t,S,E,c){
 const u=(t-S)/(E-S),b=c[1]+.24,v=Math.max(0,t-b),k=ss(S-.12,b,t),x=-2.24+2.24*k-.31*Math.exp(-5*v)*Math.abs(sin(v*13));
 U.uDusk.value=.44;city(t,false);show(G.deck,0,0);lining(-4.04,3);shield(x,Y,8*Math.min(t,b)+1.1*(1-Math.exp(-v*5)),0,x+2.24);
 G.wall.userData.box(2.53,4.52,1.71,6.27,-2.4,.69);G.stop.userData.box(2.53,4.52,5.76,6.09,.7,.73);
 const f=ss(b,b+.49,t);
 for(const s of [-1,1]){
 const i=(s+1)/2;actor(i,s*1.82,1.71,2.51,-s*.32,t<c[2]?'direct':'panic',t,1.06,t<c[2]?'joy':'shock');
 const g=show(G['flag'+i],s*1.82,3.37,2.87);g.rotation.z=(s>0?pi:0)-s*f*(1.28+.21*sin(12*t));g.scale.x=.82-.42*f
 }
 if(t>b-.24&&t<b+.53)grit(t,2.48,2.1,.63,.158);
 runoff(t,2.01,b,1.24);glowAt(1.78,3.34,1.19,3+39*Math.exp(-v*8)*k);
 lens(u,[0,4.38,5.71,15.78,-.32,3.38],[.31,2.85,3.4,14.43,-.27,3.3],[1,-2.68,4.61,14.11,.27,3.26]);impact(t,b,2.32,3.45,1.02,.32)
 },
 back(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3],v=Math.max(0,t-b),r=ss(c[1]-.22,c[2]+.13,t),d=ss(b-.61,b,t),x=.21+1.45*(r-d)+.49*Math.exp(-4*v)*Math.abs(sin(v*12));
 city(t,false);lining(-1.59,4,true);shield(x,Y,-d*4.41,1-.998*ss(S,c[1]+.77,t));
 U.uDusk.value=.59;runoff(t,-1.54,b,1.24);glowAt(-1.31,3.62,1.53,6+38*Math.exp(-8*v)*d,v>0?0xff4e12:0x38c8ff);
 if(t>c[1]&&t<b)show(G.arrow,.04-.43*sin(t*9),4.24,1.84,.91);
 if(t>=b)cross(-1.58,Y,1.91,.69);
 actor(3,-.43,FY,2.99,.16,v?'panic':'tug',t,1.11,v?'shock':'sad');
 lens(u,[0,-5.33,5.9,12.93,-.37,3.32],[.54,4.61,4.17,12.23,-.95,3.22],[1,1.72,2.89,12.42,-.74,3.04]);impact(t,b,-1.62,Y,1.34,.35);dust(t,b+.06,-1.52,2,1.44)
 },
 strip(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[1]-.28,c[2]+.28,t),b=c[3],d=ss(b-.22,E+.12,t),v=Math.max(0,t-b),x=.21;
 U.uDusk.value=.31;city(t,false);lining(-1.59,4);shield(x,Y,0,0,0,false);
 const cx=-7.25*d,cz=2.77;
 show(G.cart,cx,FY,cz);
 const a=ss(c[2]-.24,b,t),h=1.67+.143*Math.abs(sin(v*21))*Math.exp(-v*6);
 show(G.drive,x-.82*k+cx,Y+sin(pi*k)*.64-(Y-h)*a,cz*k,1-.32*k).rotation.x=-k*2;
 show(G.wheel,x+1.99-1.27*k+cx,Y+sin(pi*k)*1.48-(Y-h)*a,cz*k,1-.54*k).rotation.set(t*2,.93*k,0,'YXZ');
 show(G.jacks,x-.36*k+cx,Y-(Y-1.51)*a,cz*k,1-.52*k);
 glowAt(.32,3.57,1.53,7+sin(19*t)*4,0x55ceff);runoff(t,.38,c[2],.78);
 for(const s of [-1,1])actor(s+2,s*1.97+cx,FY,cz+.09,-s*1.15,d?'run':'crank',t,1.08,'joy');
 spark(t,c[1],1.87,Y,.84,58,91,{c:CY});spark(t,c[2],-.85,3,.7,32);
 lens(u,[0,4.88,5.47,15.85,-.65,2.71],[.52,2.16,5.08,15.78,-.19,2.55],[1,-4.3,3.68,14.48,-.13,2.61]);impact(t,b,0,.74,3,.17)
 },
 reveal(t,S,E,c){
 const u=(t-S)/(E-S),b=c[2],a=ss(b-.12,b+.79,t),p=ss(b-.21,b+.46,t),fly=ss(b+.01,E+.18,t);
 U.uDusk.value=.86*(1-a);
 city(t,false);
 const x=.21;lining(-1.59,9,true);
 shield(x,Y,0,p,0,false);
 for(let j=0;j<3;j++){
 const k=ss(b-.07+j*.142,b+.38+j*.142,t);
 for(let i=0;i<2;i++){
 const g=show(G['final'+(2*j+i||'')],-.99+1.2*j,Y,0);
 g.rotation.x=pi*i+(1-k)*.81;g.scale.set(1,k,k);g.visible=k>.01
 }}
 if(a===1){G.skin.visible=G.lid.visible=false}
 for(let j=0;j<3;j++){
 const g=G['final'+(2*j||'')];
 if(g.visible)g.scale.x=1.01;
 }
 if(fly>.4)glowAt(1.12-6*fly,Y+.08,0,10,0x66dfff);
 runoff(t,.28,b,1.18);
 const q=clamp((t-b+.025)*1.48),l=-1.59+3.6*q;
 if(fly<=.4)glowAt(l,Y+.14,.13,2+44*sin(pi*q)+9*a,0xffbc58);
 if(q>0&&q<1)for(let i=0;i<112;i++){const v=i*pi/56;gl(l+rv(i)*.29,Y+1.72*sin(v),1.72*cos(v),.13,.95,GOLD)}
 for(let i=0;i<3;i++)spark(t,b+.142*i,-1.12+1.2*i,3.79,.47,32,80+i,{sp:6,life:.55});
 lens(u,[0,-4.22,4.21,10.21,0,3.37],[.47,3.84,3.01,8.83,.23,3.63],[.68,8.99,4.22,4.11,.14,3.54],[.85,7.19,3.87,.32,-1,3.61],[1,2.86,3.61,0,-3,3.64,0,61]);shake(t,b,.224)
 },
 rail(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[1]-.39,c[2],t),x=-4.85+12*ss(c[2]-.36,E+.19,t);
 city(t);lining(6,10);subway(x,-5+13*k,2.59);
 glowAt(x+1.97,3.39,.63,7);
 spark(t,c[1]+.35,0,2.59,.51,36);
 lens(u,[0,-4.28,5.44,10.93,0,3.12],[1,6.74,3.13,9.44,.74,3.53])
 },
 end(t,S,E,c){
 const u=(t-S)/(E-S);city(t);lining(6,10);subway(-1.44+u*5.91,8,2.59);
 conf(t,S-.1);spark(t,c[2],0,4.41,1.31,63);
 for(let i=0;i<6;i++){const s=i%2?1:-1,j=i>>1;actor(i,s*(.61+1.22*j),FY,3.63-j*.88,-s*.26,(i+j)%2?'dance':'cheer',t,1.18,'joy')}
 lens(u,[0,-2.33,4.66,17.8,0,3.01,0,48],[1,3.35,7.12,19.2,0,3.04,0,47])
 },
 gag(t,S,E,c){
 const u=(t-S)/(E-S),b=c[2],k=ss(b-.12,b+.38,t),a=c[1]-.03;
 show(G.ticket,0,5.21+land(t,a,5,.69),0,1+.06*k).rotation.set(-.08,.19*sin(t*3),-.1+.055*sin(t*5));
 actor(1,-1.31,FY,.86,.44,k?'faint':'point',t,1.7,k?'shock':'smile');
 actor(2,1.21,FY,.87,-.32,k?'shrug':'akimbo',t,1.66,k?'sad':'joy');
 show(G.purse,.64,1.69+.42*k,2.11,.76+.48*k).rotation.set(.32+k*.54,.09,-.3+.17*sin(11*t));
 lens(u,[0,3.31,5.34,14.43],[.54,.62,4.17,12.49],[1,-2.33,5.77,12.8,0,2.88]);impact(t,b,0,3.87,.62,.18)
 }
};
=====MIX=====
def latch(t,f=490,g=-7):
    put(sfx,clank(f,.42,.57),t,db(g))
    put(sfx,thud(80,.28,.55),t,db(g-2))
c=C['hook']
roll(.16,c[2]+.12,-12)
for i in range(6):crunch(.22+i*.21,-13)
wh(c[3],-7)
motor(c[3],E['hook'],-11,85,205)
c=C['fall']
for i in range(4):crunch(S['fall']+i*.28,-10)
rattle(c[2],E['fall']-.15,-13,.055)
boom(c[3],-4)
sad(c[3]+.19)
c=C['road']
crunch(c[1],-6)
roll(c[1],c[2],-12)
latch(c[2])
horn(c[2]+.08,-11)
horn(c[3]+.21,-14)
c=C['pit']
roll(c[1]-.31,c[2]-.15,-11)
motor(c[2]-.64,c[3]+.28,-10,155,45)
ratch(c[2]-.5,c[3]+.18,20,-15)
boom(c[3]+.34,-3)
latch(c[3]+.36,317)
c=C['shell']
wh(c[1],-8)
latch(c[2]-.26)
for i in range(7):
    t=c[3]-.45+.119*i
    crunch(t,-16)
    latch(t,320+i*53,-13)
c=C['face']
motor(c[1],E['face'],-9,49,170)
rattle(c[2],E['face'],-15,.067)
crunch(c[3],-5)
c=C['stuck']
motor(S['stuck'],c[3],-15,115,61)
ratch(c[1],c[3],17,-11)
sad(c[3])
c=C['ring']
for i in range(6):
    t=c[3]-(5-i)*.214
    wh(t-.15,-16)
    latch(t,390+65*i,-8)
bell(c[3]+.1,1250,-11)
c=C['push']
latch(c[1])
press(c[2]-.16,c[3]+.38,-9)
hiss(c[2],c[3]+.34,-15)
boom(c[3],-7)
a=S['rep']
d=(E['rep']-a)/4
motor(a,E['rep'],-15,75,142)
for i in range(4):
    t=a+i*d
    roll(t,t+.57,-14)
    crunch(t+.22,-10)
    wh(t+.66,-12)
    latch(t+.91*d,396+70*i,-7)
c=C['goal']
t=c[1]+.24
motor(S['goal'],t,-9,143,53)
boom(t,-3)
latch(t,281,-5)
splash(t+.05,-8,True)
water(t+.12,t+.92,-17)
sad(c[2]+.26)
c=C['back']
press(c[1]-.22,c[2]+.13,-13)
wh(c[2],-11)
motor(c[3]-.6,c[3],-10,55,154)
t=c[3]
boom(t,-3)
latch(t,233,-4)
splash(t+.06,-9,True)
rattle(t+.08,t+.58,-13)
c=C['strip']
for i in (1,2):
    latch(c[i],600+150*i,-6)
    wh(c[i]+.13,-9)
splash(c[2],-13,False)
boom(c[3],-6)
roll(c[3],E['strip'],-9)
c=C['reveal']
t=c[2]
water(S['reveal'],c[1]+.21,-24)
boom(t,-3)
splash(t+.04,-9,True)
for i in range(3):latch(t+i*.142,386+i*156,-7)
put(sfx,shimmer(),t+.19,db(-6))
wh(t+.94,-5)
c=C['rail']
ratch(c[1]-.3,c[2],15,-10)
motor(c[2],E['rail'],-9,60,186)
wh(c[3],-6)
c=C['end']
cheer()
put(sfx,shimmer(),c[2],db(-8))
roll(S['end'],E['end'],-17)
c=C['gag']
wh(c[1]-.28,-8)
boom(c[1]-.03,-6)
boom(c[2],-4)
sprg(c[2]+.05,-6,145)
sad(c[2]+.62)
SEG=(('fall','pit'),('stuck','ring'),('goal','reveal'))
CUT=((C['reveal'][1]+.36,C['reveal'][2]-.04),(C['gag'][2]-.03,END))
=====END=====
