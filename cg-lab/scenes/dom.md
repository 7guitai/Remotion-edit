=====BUILD=====
function buildMac(scene){place(scene,'lawn');
 const {PI:p,cos,sin}=Math,D=2*p,root=k=>G[k]=grp(scene),
 part=(g,m,a,x=0,y=0,z=0)=>{let o=mm(a,m,g);o.position.set(x,y,z);return o},
 box=(g,m,x,y,z,w,h,d,r=0)=>part(g,m,r?new THREE.ExtrudeGeometry(rr(w,h,r),{curveSegments:3,depth:d,bevelThickness:.012,bevelSize:.012,bevelSegments:2}).translate(0,0,-d/2):bx(w,h,d),x,y,z),
 disc=(g,m,x,y,z,r,l,n=48)=>part(g,m,cyl(r,r,l,n).rotateX(p/2),x,y,z),
 tor=(g,m,x,y,z,r,b)=>part(g,m,new THREE.TorusGeometry(r,b,8,64),x,y,z),
 tube=(g,m,P,r)=>part(g,m,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P.map(v=>V(...v))),28,r,10)),
 batch=(g,m,a,n)=>{let o=new THREE.InstancedMesh(a,m,n);o.castShadow=o.receiveShadow=true;o.frustumCulled=false;g.add(o);return o},
 many=(g,m,a,n,f)=>{let q=batch(g,m,a,n);for(let i=0;i<n;i++){let o=new THREE.Object3D(),c=f(o,i);o.updateMatrix();q.setMatrixAt(i,o.matrix);if(c)q.setColorAt(i,new THREE.Color(c))}return q},
 coat=c=>phy(c,.32,'paint'),red=coat(0xee3015),gold=coat(0xffae00),ink=coat(0x102039),blue=coat(0x0072bf),white=coat(0xf7fafb),rub=coat(0x19212b),
 steel=metal(0xc1d3de,.24,'SS',cap(.42,.5,.6)),dark=metal(0x536785,.36,'br',cap(.13,.16,.21)),ice=glow(1.1,3.4,5),lit=glow(5,3.7,1.8),
 cement=patch(new THREE.MeshStandardMaterial({color:0xd2ccc0,normalMap:tex('Rock030','NormalGL'),normalScale:new THREE.Vector2(.17,.17),roughness:.84}),{key:'formed',head:'uniform sampler2D grit;',uniforms:{grit:{value:tex('Rock030')}},map:`
 vec2 q=vec2(vWP.x+.55*vWP.z,vWP.y+.43*vWP.z);
 float gr=texture2D(grit,q*.35).r;
 diffuseColor.rgb*=(.46+gr*.88+.35*texture2D(grit,q*4.).g)*(.58+.42*smoothstep(.25,1.1,vWP.y));`}),
 label=(g,x,y,z,w,h,f)=>part(g,new THREE.MeshBasicMaterial({map:paint(1024,256,f)}),new THREE.PlaneGeometry(w,h),x,y,z),
 bolts=(g,x,y,z,R,n,r=.044)=>many(g,steel,cyl(r,r,.064,6).rotateX(p/2),n,(o,i)=>{o.position.set(x+R*cos(i*D/n),y+R*sin(i*D/n),z);o.rotation.z=i});
 const turf=phy(0xffffff,.91,'grass',{clearcoat:0});
 turf.map=paint(1024,1024,g=>{
 for(let i=0;i<20;i++){g.fillStyle=i%2?'#42ad47':'#57bf52';g.fillRect(i*52,0,52,1024)}
 const circle=(x,y,r,c)=>{g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,D);g.fill()};
 g.fillStyle='#d57c40';g.beginPath();g.moveTo(512,785);g.arc(512,785,518,-p*.75,-p*.25);g.fill();
 g.save();g.translate(512,544);g.rotate(p/4);g.fillStyle='#53ad46';g.fillRect(-146,-146,292,292);g.strokeStyle='white';g.lineWidth=6;g.strokeRect(-170,-170,340,340);
 for(let x of [-170,170])for(let y of [-170,170]){circle(x,y,37,'#d57c40');g.fillStyle='white';g.fillRect(x-12,y-12,24,24)}
 g.restore();circle(512,534,55,'#d57c40');g.fillStyle='white';g.fillRect(490,528,44,12);
 for(let s of [-1,1]){g.beginPath();g.moveTo(512,785);g.lineTo(512+s*480,305);g.stroke()}
 for(let i=0;i<80000;i++){g.fillStyle=i%2?'#ffffff22':'#14160920';g.fillRect(i*713%1024,((i*i*1.79)%1024),2,2)}
 });
 const field=root('field');part(field,cement,cyl(3.66,3.69,.36,80),0,.18);
 part(field,turf,new THREE.CircleGeometry(3.56,96).rotateX(-p/2),0,.37);
 for(let j=0;j<2;j++){
 const g=root('stand'+j),arc=(m,r,y,h,d=.12)=>part(g,m,lathe([[r-d,y],[r,y],[r,y+h],[r-d,y+h],[r-d,y]],60,p*(j-.5),p),0,0);
 arc(cement,3.59,.34,3.64);arc(blue,2.61,.37,.48);arc(gold,2.64,.83,.06);
 for(let k=0;k<7;k++){
 let r=2.76+k*.106,y=.86+k*.39;
 arc(k===3?red:ink,r+.06,y,.33,.22);arc(steel,r+.07,y+.33,.06,.22);
 many(g,white,new THREE.IcosahedronGeometry(.063,0),54,(o,i)=>{
 let a=(i+.5)*p/54+j*p-p/2;o.position.set((r-.241)*sin(a),y+.299,(r-.241)*cos(a));if(i%9===0)o.scale.y=0.001;return [0xffc99c,0xe3edfa,0xc48a66][(i+k)%3]});
 many(g,white,bx(.127,.158,.12),54,(o,i)=>{let a=(i+.5)*p/54+j*p-p/2;o.position.set((r-.212)*sin(a),y+.153,(r-.212)*cos(a));o.rotation.y=a;if(i%9===0)o.scale.y=.31;return [0x109bea,0xff4622,0xfaf5cc,0xffb319,0x0066be][(i*i+3*k+i)%5]});
 }
 arc(ink,3.62,3.73,.42,.37);arc(ice,3.64,3.9,.047,.4);arc(steel,3.68,4.15,.18,.5);arc(gold,3.69,4.32,.08,.55);
 for(let k=0;k<4;k++){arc(k===1?blue:dark,3.62,.48+k*.79,.56);arc(white,3.67,1.04+k*.79,.14)}
 many(g,cement,bx(.12,3.4,.21),26,(o,i)=>{let a=(i+.5)*p/26+j*p-p/2;o.position.set(3.62*sin(a),2.04,3.62*cos(a));o.rotation.y=a});
 }
 const lights=root('lights');
 for(let s of [-1,1]){
 let g=grp(lights);g.position.set(s*2.23,0,-3.31);g.rotation.y=-s*.42;
 for(let x of [-.32,.32])part(g,steel,cyl(.047,.087,5.68,10),x,2.84);
 for(let i=0;i<6;i++)box(g,dark,0,3.56+i*.35,0,.73,.057,.06).rotation.z=i%2?.5:-.5;
 box(g,ink,0,5.94,0,1.55,.87,.18,.09);
 many(g,lit,cyl(.107,.1,.09,10).rotateX(p/2),15,(o,i)=>{o.position.set((i%5-2)*.29,5.94+(.0+Math.floor(i/5)-1)*.26,.13)});
 }
 const ribs=root('ribs');
 for(let i=0;i<2;i++)part(ribs,i?gold:dark,lathe([[2.72,-.32+i*.2],[2.82,-.32+i*.2],[2.82,-.01],[2.72,-.01]],48,p/2,p));
 G.beam=batch(scene,steel,bx(1,.31,.16),24);
 G.stud=batch(scene,gold,cyl(.053,.053,.041,6).rotateX(p/2),24);
 const col=root('post');part(col,cement,cyl(.31,.42,3.7),0,1.85);
 for(let y of [.12,.42,3.4,3.62])part(col,y===.42?gold:dark,cyl(.5,.51,.18),0,y);
 for(let s of [-1,1])G['cord'+s]=part(scene,gold,cyl(1,1,1,8));
 const ball=root('ball');part(ball,white,new THREE.SphereGeometry(.26,32,24));for(let s of [-1,1])tor(ball,red,s*.15,0,0,.213,.013).rotation.y=p/2;
 // Parametric canopy. The stitches and the cable grid share material coordinates.
 const grid=G.grid={value:0};
 const fabric=patch(new THREE.MeshStandardMaterial({side:THREE.DoubleSide,color:0xfffcf0,roughness:.62}),{key:'woven',uniforms:{grid},vHead:'varying vec2 uv0;\n',vMain:'uv0=uv;',head:'varying vec2 uv0;uniform float grid;',map:`
 vec2 uv=uv0*4.5;vec2 d=abs(fract(uv+.5)-.5);
 float w=max(.008,fwidth(uv.x)*.55);
 float a=min(d.x,d.y);
 float cable=1.-smoothstep(.013,.013+w,a);
 float on=smoothstep(length(uv)*.14,length(uv)*.14+.09,grid);
 diffuseColor.rgb*=1.-.13*(1.-smoothstep(0.,.06,a))-.04*sin(uv.x*170.)*sin(uv.y*170.);
 diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.029,.09,.16),cable*(.22+.78*on));
 `,end:'outgoingLight+=diffuseColor.rgb*.21;'});
 for(let i=0;i<2;i++){G['roof'+i]=part(scene,fabric,new THREE.PlaneGeometry(1,1,96,46));G['iron'+i]=part(scene,steel,new THREE.PlaneGeometry(1,1,96,46))}
 const water=patch(new THREE.MeshPhysicalMaterial({color:0x039ee9,clearcoat:1,roughness:.095,normalMap:tex('Rock035','NormalGL'),normalScale:new THREE.Vector2(.36,.36),side:THREE.DoubleSide}),{key:'surge',end:'outgoingLight+=vec3(.01,.17,.29)*(.65+.42*sin(30.*vWP.y+uT*16.));'});
 G.pool=part(scene,water,new THREE.PlaneGeometry(1,1,96,46));
 G.spill=part(scene,water,new THREE.PlaneGeometry(1,1,32,40));
 G.drops=batch(scene,ice,cyl(.008,.014,.36,4),245);
 G.foam=batch(scene,white,new THREE.IcosahedronGeometry(1,0),180);
 G.wind=batch(scene,ice,mergeGeometries([cyl(.047,.047,.72,8).translate(0,-.09,0),cyl(.002,.147,.29,8).translate(0,.4,0)]),96);
 G.flash=new THREE.PointLight(0x50edff,35,10);scene.add(G.flash);
 const blower=root('blower');
 box(blower,ink,0,-1.97,-.22,4.9,.44,1.83,.14);box(blower,red,0,0,-.44,4.32,4.16,.86,.36);
 disc(blower,dark,0,0,.02,2.06,.24);tor(blower,steel,0,0,.22,1.84,.14);
 tor(blower,gold,0,0,.34,1.74,.046);disc(blower,rub,0,0,.16,1.72,.06);
 bolts(blower,0,0,.17,2,24,.067);
 let rotor=G.rotor=grp(blower);
 for(let i=0;i<9;i++){let a=grp(rotor);a.rotation.z=i*D/9;box(a,steel,.18,.97,.34,.51,1.35,.078,.22).rotation.set(.12,.36,-.25)}
 disc(rotor,red,0,0,.46,.49,.29);disc(rotor,steel,0,0,.64,.34,.12);bolts(rotor,0,0,.72,.24,6);
 for(let r of [.64,1,1.36,1.69])tor(blower,dark,0,0,.73,r,.022);
 for(let i=0;i<4;i++)box(blower,dark,0,0,.75,.042,3.51,.06).rotation.z=i*p/4;
 const weave=root('weave');
 for(let k=0;k<2;k++)for(let i=-10;i<=10;i++){
 let a=Array.from({length:85},(_,j)=>{let x=(j-42)*.072,y=i*.288;return k?[x,y,.067*cos(x*p/.288+i*p)]:[y,x,-.067*cos(x*p/.288+i*p)]});
 part(weave,k?white:steel,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(a.map(v=>V(...v))),128,.125,8))
 }
 G.film=box(scene,glassMat('film',0x64d8ff,.26),0,0,0,5.98,6,.12,.06);
 // Entrance with steel lintel, glazing, precast joints, apron and drains
 const wet=patch(new THREE.MeshPhysicalMaterial({color:0x838587,clearcoat:.91,roughness:.19,normalMap:tex('Rock035','NormalGL'),normalScale:new THREE.Vector2(.13,.13)}),{key:'wetfloor',uniforms:{grit:{value:tex('Rock030')}},head:'uniform sampler2D grit;',rough:`
 vec2 st=vWP.xz;float r=texture2D(grit,st*.245).r+.23*texture2D(grit,st*1.1).g;
 float puddle=smoothstep(.48,.56,r);
 diffuseColor.rgb*=mix(vec3(.41,.53,.62),vec3(1.7,1.61,1.41),puddle)*(.56+.71*r);
 roughnessFactor=.084+.79*puddle;`,end:`
 vec2 uvp=vWP.xz;
 float ref=exp(-abs(abs(uvp.x)-1.46+.14*sin(uvp.y*41.))*8.);
 outgoingLight+=vec3(1.4,.68,.25)*ref*(1.-puddle)*exp(-abs(uvp.y)*.34);
 outgoingLight+=vec3(.03,.46,.9)*exp(-abs(uvp.x)*1.3-abs(uvp.y)*.42)*(1.-puddle);`});
 const hall=root('hall'),pane=glassMat('pane',0x56c9fa,.32);
 box(hall,wet,0,-.22,0,22,.44,30);
 for(let s of [-1,1]){
 box(hall,ink,s*2.65,2.83,.065,.71,1.44,.138,.09);
 box(hall,steel,s*2.65,2.83,.16,.57,1.29,.081,.06);
 for(let j=0;j<6;j++)box(hall,j===0?lit:dark,s*2.65,3.26-j*.176,.227,.43,.079,.088,.021).rotation.x=.32;
 }
 box(hall,ink,0,3,-5.5,16,6,.4);
 for(let s of [-1,1]){
 for(let i=0;i<5;i++){box(hall,cement,5.44*s,.46+i*.94,-.45,7.9,.919,.94,.026);
 for(let a of [1.73,2.77,3.33])disc(hall,dark,s*a,.46+i*.94,.046,.043,.03,8)}
 box(hall,red,s*1.48,2.21,.07,.21,4.44,.25,.055);
 box(hall,steel,s*1.64,2.21,.05,.076,4.44,.16);
 box(hall,lit,s*1.48,2.2,.212,.054,3.96,.032);
 box(hall,gold,s*1.26,.009,3,.07,.014,6);
 for(let z of [-1.4,-3.7])box(hall,ice,s*.95,2,z,.067,4,.09)
 }
 box(hall,ink,0,5.04,-.12,18,1.37,1.12,.08);
 box(hall,steel,0,5.84,.14,18,.23,2.77,.08);
 box(hall,red,0,5.99,.11,18,.14,2.87);
 for(let i=-12;i<=12;i++)box(hall,dark,i*.45,6.53,0,.065,1,.09);
 box(hall,steel,0,7,0,15,.09,.09);
 box(hall,lit,0,5.7,1.39,11,.035,.09);
 label(hall,0,5.02,.47,4.43,1.11,g=>{g.fillStyle='#ffae11';g.fillRect(0,27,194,195);g.fillStyle='#111e34';g.font='bold 145px sans-serif';g.fillText('03',3,177);g.fillStyle='white';g.font='900 142px sans-serif';g.fillText('DOME',244,177);g.fillStyle='#59ecff';g.fillText('››',811,167)});
 box(hall,dark,0,.01,1.97,12,.02,.23);
 many(hall,steel,bx(.037,.024,.21),116,(o,i)=>{o.position.set((i-58)*.077,.018,1.97)});
 for(let i=0;i<5;i++)box(hall,steel,0,.003,2.55+i*1.1,16,.005,.018);
 const leaf=(g,w,x,m)=>{box(g,m,x,2.15,0,w,4.17,.06,.04);
 for(let y of [.12,1.48,4.21])box(g,y===1.48?gold:steel,x,y,0,w,.135,.147,.03);
 for(let s of [-1,1])box(g,dark,x+s*w*.48,2.16,0,.087,4.24,.104)};
 let door=root('door');leaf(door,2.68,1.34,blue);box(door,ink,1.34,2.93,.041,1.99,1.7,.05,.17);box(door,steel,1.34,2.93,.078,1.81,1.51,.045,.13);
 box(door,red,1.34,1.57,.18,2.28,.24,.21,.072);
 G.loop=batch(scene,gold,mergeGeometries([cyl(.037,.037,.5,8),cyl(0,.116,.24,8).translate(0,.33,0)]),9);
 const drum=root('drum');
 for(let y of [.088,4.32]){
 part(drum,dark,cyl(1.67,1.67,.16,72),0,y);
 part(drum,gold,cyl(1.68,1.68,.051,72),0,y+.03)}
 for(let s of [0,p]){part(drum,pane,new THREE.CylinderGeometry(1.59,1.59,4.05,40,1,true,s+.78,1.58),0,2.2);
 for(let a of [.78,2.36])part(drum,steel,cyl(.059,.059,4.15),1.59*sin(s+a),2.18,1.59*cos(s+a))}
 let wings=G.wings=grp(drum);part(wings,red,cyl(.128,.142,4.25),0,2.2);
 for(let i=0;i<4;i++){let g=grp(wings);leaf(g,1.49,.78,pane);g.rotation.y=i*p/2}
 const hat=root('hat');part(hat,red,new THREE.SphereGeometry(.415,24,12,0,D,0,p/2));part(hat,red,cyl(.4,.43,.058),0,0,.21).scale.z=1.33;part(hat,white,cyl(.062,.07,.062),0,.42);disc(hat,white,0,.19,.36,.098,.04);
 const paper=G.paper=batch(scene,white,bx(.109,.009,.218),98);
 for(let i=0;i<98;i++)paper.setColorAt(i,new THREE.Color([0xffffff,0xffbd3d,0x13cfff,0xff5e24][i%4]));
 // Paired pressure transducers
 const rack=root('rack');
 box(rack,ink,0,.38,0,5.9,.65,1.4,.15);box(rack,steel,0,.72,0,5.7,.125,1.26,.05);
 for(let j=0;j<2;j++){
 const s=j*2-1,x=s*1.37,m=j?red:blue;
 tube(rack,m,[[x,2.4,0],[x,1.5,0],[s*.58,1.12,.19],[s*.55,.68,.16]],.186);
 tube(rack,steel,[[x,1.82,0],[s*2.27,1.43,0],[s*2.42,.73,0]],.091);
 for(let y of [1.64,1.91,2.09])part(rack,steel,cyl(.278,.278,.15,8),x,y);
 disc(rack,dark,x,1.71,.23,.148,.51);tor(rack,m,x,1.71,.57,.31,.061);
 for(let a of [0,1,2])box(rack,m,x,1.71,.56,.069,.62,.078).rotation.z=a*p/3;
 const g=grp(rack);g.position.set(x,3.48,0);
 disc(g,steel,0,0,0,1.34,.67,80);tor(g,dark,0,0,.34,1.21,.111);tor(g,m,0,0,.437,1.16,.054);bolts(g,0,0,.437,1.267,12,.048);
 let dial=paint(768,768,c=>{c.fillStyle='#f8f4df';c.fillRect(0,0,768,768);c.translate(384,384);
 for(let i=-40;i<=40;i++){c.save();c.rotate(i*.0404);c.fillStyle=i>=25?'#fc4121':'#182338';c.fillRect(-3,-364,i%5?5:10,i%5?21:50);c.restore()}
 c.textAlign='center';c.fillStyle='#112646';c.font='bold 59px sans-serif';c.fillText('100',0,-242);c.fillText('99',-177,-151);c.fillText('101',177,-151);c.font='bold 54px sans-serif';c.fillText('%',0,104);
 c.fillStyle=j?'#d72308':'#0070c3';c.font='900 72px sans-serif';c.fillText(j?'IN':'OUT',0,209)});
 part(g,new THREE.MeshBasicMaterial({map:dial}),new THREE.CircleGeometry(1.13,72),0,0,.424);
 let needle=G['pin'+j]=grp(g);box(needle,red,0,.34,.471,.072,1.28,.04,.031);disc(g,steel,0,0,.53,.169,.14);disc(g,ink,0,0,.61,.1,.05);
 label(g,0,-.858,.45,.91,.228,c=>{c.fillStyle='#101c28';c.fillRect(0,0,1024,256);c.fillStyle='#4bffe3';c.textAlign='center';c.font='bold 242px monospace';c.fillText(j?'100.3%':'100.0%',512,211)});
 }
}
=====MAIN=====
scene.userData.L.shadow.mapSize.setScalar(w<500?512:2048);
const distant=scene.children.filter(o=>o.isInstancedMesh&&!Object.values(G).includes(o)).map(o=>{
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
const {sin,cos,PI,abs,sqrt,exp}=Math,side=[-1,1],floorY=.64;
function lens(u,...keys){
 CK.k=0;camera(u,keys.map(([a,x,y,z,h,d=0,b=0,f=45])=>[a,[x,y,z],[b,h,d],f]))
}
function man(i,t,x,y,z,s,pose,face,yaw=0){return put(i,V(x,y,z),yaw,pose,t,{s,face,side:x>0?-1:1}).o}
function park(full=false){show(G.field);show(G.stand1);if(full)show(G.stand0);show(G.lights)}
function light(x,y,z,k,c=0x55dfff){let l=show(G.flash,x,y,z);l.color.setHex(c);l.intensity=k}
function surface(m,n,h,f){
 let a=m.geometry.attributes;for(let i=0;i<=h;i++)for(let j=0;j<=n;j++){
 let k=i*(n+1)+j,[x,y,z,u,v]=f(j/n,i/h);a.position.setXYZ(k,x,y,z);a.uv.setXY(k,u??x/3.6,v??z/3.6)}
 a.position.needsUpdate=a.uv.needsUpdate=true;m.geometry.computeVertexNormals()
}
function roof(t,H,full=0,net=0,sway=0,loose=0,Y=4.67,R=3.57,iron=false){
 G.grid.value=net;
 for(let b=1;b>=1-full;b--){
 const m=show(G[(iron?'iron':'roof')+b],0,Y,0);
 surface(m,96,46,(v,r)=>{
 let a=PI*(b+v),x=cos(a)*r,z=sin(a)*r,q=1-r*r,
 y=H*q**(H>2?.68:.88)+loose*(.11*sin(18*a+t*5)*r+.18*sin(31*r-7*t))*sqrt(q)*r,
 k=ss(.62*r,.62*r+.1,net);
 y+=k*.113*abs(sin(x*PI*4.5)*sin(z*PI*4.5))*ss(1,.91,r);
 return [R*x+sway*q,y+sway*x*q,R*z,x,z]
 })
 }}
function dust(t,b,y,z,r){
 let u=t-b;if(u<0||u>1.32)return;
 for(let i=0;i<136;i++){
 let a=i*2.4,q=r*(rv(i)*.54+.31+u*.54);
 gl(q*cos(a),y+(.2+rv(i+221)*2)*sqrt(u),z+sin(a)*q,.093+u*(.38+.57*rv(i+72)),.155*(1-u/1.32),[.73,.46,.25])}
 spark(t,b,0,y,z,56,72,{sp:7,r,life:.48,sz:.067})
}
function arrows(t,k=1,H=2){
 inst(G.wind,44,(o,i)=>{
 let x=(i%11-5)*.51,z=.61-Math.floor(i/11)*.68,a=(t*.94+.62*rv(i)+.18*abs(x))%1,q=1-(x*x+z*z)/12.9;
 o.position.set(x,1.03+a*(3.05+H*q),z);o.rotation.z=-x*.104;o.scale.setScalar(k*(.55+.51*sin(a*PI))*ss(0,.13,a)*ss(1,.85,a))});
 for(let i=0;i<91;i++){let a=(t*1.12+rv(i))%1,x=(rv(i+55)-.5)*5;gl(x,1+a*(3.38+H*(1-x*x/13)),rv(i+115)*2-1.5,.039,k*sin(a*PI),CY)}
}
const apron=FY+.22;
function entry(t){show(G.hall,0,apron);U.uDusk.value=.36;light(-.7,2.3,-1.2,24)}
function gust(t,b){
 let k=ss(b,b+.32,t);if(!k)return;
 inst(G.paper,52,(o,i)=>{let a=(rv(i)+t*1.38)%1;if(a>(t-b)*1.38)return false;
 o.position.set((rv(i+60)-.5)*(2+a*4),.12+rv(i+280)*(1.6+3*a),a*7);o.rotation.set(t*9+i,t*8+i,a*9)});
 inst(G.wind,13,(o,i)=>{let a=(rv(i)+t*1.62)%1;if(a>(t-b)*1.62)return false;
 o.position.set((rv(i+12)-.5)*(2+a*3),.52+rv(i+151)*3.17,a*6.4);o.rotation.set(1.57,(rv(i+12)-.5)*.73,0);o.scale.set(.74,1.73,.74)});
 for(let i=0;i<60;i++){let a=(rv(i)+t*1.31)%1;gl((rv(i+42)-.5)*(2+4*a),.19+rv(i+161)*3,a*k*6,.035,k*sin(a*PI),CY)}
}
const SH={
 hook(t,S,E,c){
 let u=(t-S)/(E-S),k=ss(c[1]-.34,c[2],t);
 park(true);if(k)roof(t,1.82*k,1,k,0,1-k,4.67+1.24*(1-k),3.56*k);
 for(let s of side){
 man(s+2,t,s*1.27,FY,4.11,1.15,k<1?'direct':'akimbo','joy',-s*.46);
 if(k>0&&k<1)rod(G['cord'+s],handPos(s+2,-s),V(s*1.56*k,4.67+1.24*(1-k),3.2*k),.029*sin(k*PI)**.3)
 }
 spark(t,c[3],0,5.19,2,62,24,{sp:7});lens(u,[0,1,18,12,1.03],[.56,-1,11.9,16,1.32],[1,-3.6,6,18,1.59])},
 pillar(t,S,E,c){
 let b=c[3],v=t-4.94,k=ss(S,c[1]+.22,t),j=clamp((t-c[2]+.5)/(b-c[2]+.5));
 park();show(G.post,.56,floorY,0).scale.y=k*1.2;
 let x=v<0?.004+5*v:.004-3.1*v;
 show(G.ball,x,3.51-1.1*v-5.3*v*v,.21+abs(v)*2).rotation.x=12*t;
 let r=Math.max(0,t-b);
 man(1,t,-1.46+j*1.52-.95*ss(0,.47,r),floorY,.42,.99,r?'panic':j?'run':'point',r?'shock':'smile',1.18-1.4*ss(0,.42,r)).rotation.z=.53*sin(r*6)*exp(-r*1.4);
 lens((t-S)/(E-S),[0,-3.7,3.4,10,1.88],[.63,-.4,2.6,9,2.03],[1,1,2,8.9,1.88]);shake(t,b,.154);spark(t,4.94,.18,3.55,.33,30,71,{sz:.069,life:.36});spark(t,b,.13,2.1,.7,18,72,{sz:.062,life:.29})},
 heavy(t,S,E,c){
 let b=c[3],u=(t-S)/(E-S),f=ss(c[1]-.3,c[1]+.13,t),a=ss(c[1],c[2],t),k=ss(c[2],b-.14,t),v=t-b;
 park();if(f<1)show(G.post,0,floorY,0).scale.y=1.1*(1-f);
 const y=1.65+land(t,b,3.02,.36)+1.37*(1-a),bend=.48-1.15*k;
 roof(t,bend,0,0,0,0,y,2.79,true);show(G.ribs,0,y,0);
 for(let m of [G.beam,G.stud])inst(m,24,(o,i)=>{
 const x=(i-11.5)*.233,q=1-(x/2.8)**2;
 o.position.set(x,y+bend*q**.88-.16,m===G.stud?.092:0);
 o.rotation.z=Math.atan(-bend*1.76*x*q**(-.12)/7.84);
 if(m===G.beam)o.scale.x=.24/cos(o.rotation.z)
 });
 for(let s of side)man(s+2,t,s*1.61,floorY,2.53,.93,k>.33?'panic':'direct',k>.3?'shock':'smile',-s*.46);
 lens(u,[0,1.6,5.8,13.4,2.3],[.58,1,2.02,13.5,2.13],[1,-1,5.2,13.3,1.29]);shake(t,b,.33);dust(t,b,.8,.7,3.1)},
 cloth(t,S,E,c){
 let k=ss(c[2]-.6,c[3],t),y=ss(S,c[1],t);
 park();roof(t,.31-2.39*k+.085*sin(t*8),0,0,0,1,4.67+1-y);
 man(0,t,0,floorY,.21,1.01,k>.52?'panic':'akimbo',k>.52?'shock':'joy');
 lens((t-S)/(E-S),[0,-3.7,4,11,2.52],[.52,.5,1.55,9.3,2.39],[1,1.4,1.05,6.61,1.94])},
 rain(t,S,E,c){
 let u=(t-S)/(E-S),a=ss(c[1]-.47,c[2],t),v=t-c[2],k=ss(0,.56,v),r=3.61*sqrt(1-Math.max(0,1-(.13+2.22*a)/2.19)**(1/.88));
 U.uDusk.value=.66;park(true);roof(t,-2.19,1,0,0,.46);
 surface(show(G.pool,0,0,0),96,46,(b,q)=>{let x=q*r*cos(b*6.283),z=q*r*sin(b*6.283);return[x,2.61+2.22*a+.047*sin(9*z+6*t)*cos(x*7-t*5)+.11*k*sin(4*z-t*9),z,x+t*.24,z]});
 inst(G.drops,245,(o,i)=>{o.position.set(rv(i)*9-4.5,4.45+((rv(i+61)-t*1.68+32)%1)*7,rv(i+132)*8-4);o.rotation.z=.16});
 if(k){surface(show(G.spill,0,0,0),32,40,(b,q)=>{let s=(b-.5)*2,d=q*k;return[s*(1.29+d)*sqrt(k),4.84-4.53*d*d+.095*sin(s*17-d*12+t*8),3.42+1.77*d-.16*s*s+.067*sin(23*s+t*6),b,d-t*2]});
 inst(G.foam,180,(o,i)=>{let a=(rv(i)+t*1.56)%1,d=a*k;o.position.set((rv(i+30)-.5)*(2.5+d*2)*sqrt(k),4.87-4.54*d*d+rv(i+153)*.29,3.42+1.84*d+rv(i+66)*.31);o.scale.setScalar(.016+.053*rv(i+94))});steam(t,0,.5,5,37,1.39,.97,k*.088)}
 lens(u,[0,-4,13,12.6,4.5],[.49,1,10.4,13.1,4.55,1.3],[1,4,4.1,13,3.39,3]);shake(t,c[3],.13)},
 air(t,S,E,c){
 let k=ss(c[1]-.3,c[2],t),a=ss(c[2]-.28,c[3],t);show(G.blower,0,2.46,0);G.rotor.rotation.z=-k*(t-c[1])*17;
 inst(G.wind,28,(o,i)=>{let b=i*2.4,q=(rv(i)+t)%1;o.position.set(cos(b)*(1+q*.5),2.46+sin(b)*(1+q*.5),1+4*q);o.rotation.x=PI/2;o.scale.setScalar(a*sin(q*PI))});light(1,3,2,9*k);
 lens((t-S)/(E-S),[0,-4.3,4.2,11.2,2.26],[.48,0,2.1,10.8,2.14],[1,6.4,4.9,10.3,2.03,1.26])},
 rise(t,S,E,c){
 let k=ss(c[1]-.45,c[2]+.26,t),h=-2.16+4.19*k+.15*sin(k*PI*3);
 park();roof(t,h,0,0,0,1-k);arrows(t,ss(S,c[1],t),h);light(0,2,1,18*k);
 man(1,t,-1,floorY,1.6,.91,k<.54?'direct':'cheer','joy');
 lens((t-S)/(E-S),[0,1.4,1.6,9.4,2.04],[1,-1,.91,11.8,3.11])},
 balloon(t,S,E,c){
 let k=ss(c[1]-.32,c[2]+.28,t),v=Math.max(0,t-c[3]+.28);
 park(true);roof(t,1.76+k*2.56+.51*sin(v*11),1,0,1.43*sin(v*8.6)*exp(-v*.43),.46);
 for(let s of side)man(s+2,t,s*1.28,FY,4.03,1.14,'panic','shock',-s*.52);
 lens((t-S)/(E-S),[0,-3.6,8.2,17,2.38],[.55,0,6,18,3.06],[1,4.6,4.3,19.4,2.66])},
 cable(t,S,E,c){
 let k=ss(c[2]-.39,c[3]+.58,t);
 park(true);roof(t,3.93-2.15*k,1,k,.73*(1-k)*sin(t*6),.22*(1-k));
 if(k<.72&&k>0){let r=5.1*k;ringH(t,0,4.81+(3.93-2.15*k)*Math.max(0,1-r*r/13)**.68,0,r,CY,85)}
 lens((t-S)/(E-S),[0,6.3,10,15,4.12],[.61,-3.7,16.9,10.2,4.63],[1,-6,18.5,3.7,4.6])},
 membr(t,S,E,c){
 let u=(t-S)/(E-S),k=ss(c[1]-.08,c[2]+.52,t);
 show(G.weave,0,3.6,0).rotation.z=.22;let m=show(G.film,-2.91*(1-k),3.6-.65*(1-k),.82-.56*k);m.rotation.z=.22;m.scale.x=Math.max(.001,k);
 lens(u,[0,4,6.6,10,3.78],[.51,1.1,4.5,4,3.64],[1,-4.8,4.9,3.2,3.54])},
 door(t,S,E,c){
 let b=c[1],v=t-b,k=ss(-.06,.41,v),a=ss(c[2],c[3]+.1,t),f=Math.max(0,t-c[3]+.23);
 entry(t);show(G.door,-1.34,apron,.2).rotation.y=-k*(1.81+.17*exp(-5*Math.max(0,v-.41))*sin(18*(v-.41)));
 let x=.71+.29*a,z=1.04+2.31*a;
 man(0,t,x,apron,z,1.36,v<0?'crank':a?'panic':'shrug',v<0?'smile':'shock',-.61+.48*k);
 let h=headPos(0,0,.092);show(G.hat,h.x-f*1.68,h.y+f*(6.66-5.41*f),h.z+f*1.47,.99).rotation.set(f*8,-.54+f*5,3*f);
 gust(t,b+.22);dust(t,c[2],.5,1,1.2);
 lens((t-S)/(E-S),[0,4.2,3.3,10,2.57,.7],[.54,1,1.65,11.8,2.52,1.17],[1,1.4,4.1,14,2.77,1.6]);shake(t,b+.4,.131)},
 revolv(t,S,E,c){
 let u=(t-S)/(E-S),a=ss(c[1]-.52,c[1]+.52,t),q=Math.max(0,t-c[2]+.38),v=q*3.72*ss(0,.57,q);
 entry(t);let raise=ss(S-.16,c[1]+.48,t);
 show(G.drum,0,apron,0).scale.y=raise;G.wings.rotation.y=v+.78;
 inst(G.loop,9,(o,i)=>{let theta=v*.69+i*PI*2/9;
 o.position.set(sin(theta)*1.91,1.6*raise+.53,cos(theta)*1.91);
 o.rotation.set(0,theta,-PI/2,'YXZ');o.scale.setScalar(ss(.02,.43,q))});
 for(let i=0;i<68;i++){
 let a=t*3+i*2.4,r=1.23*sqrt(rv(i+45));
 gl(r*sin(a),.55+3.68*rv(i+101)*raise,r*cos(a),.044,a>0?raise*.79:0,CY)
 }
 inst(G.wind,18,(o,i)=>{let w=(t*1.1+rv(i))%1;o.position.set((i%3-1)*.69,1+(i%6)*.54,-3.35+w*1.83);o.rotation.x=PI/2;o.scale.setScalar(a*sin(w*PI))});
 man(1,t,-1.33,apron,2.23,1.19,q>1?'cheer':'point','joy',.64);
 spark(t,c[1]+.48,0,.58,.95,36);spark(t,c[3],0,4.42,1,44,43,{c:CY});
 lens(u,[0,-4.9,4.3,13.6,3.36],[.46,0,2.08,11.6,2.4],[1,3.6,9.6,11.76,2.12]);shake(t,c[1]+.48,.18)},
 press(t,S,E,c){
 let u=(t-S)/(E-S),a=ss(S-.14,c[1],t),v=Math.max(0,t-c[2]+.11),k=ss(0,.34,v);
 entry(t);show(G.door,-1.34,apron,.2);show(G.rack,0,apron,2.13);
 for(let j=0;j<2;j++){
 G['pin'+j].rotation.z=1.96*(1-a)-.17*sin(14*a)*sin(a*PI)-j*k*(.242+.126*exp(-4*v)*sin(21*v))+.008*sin(22*t+j);
 man(j+1,t,(j*2-1)*1.98,apron,3.25,.89,k?'direct':'crank',k?'shock':'smile',j?-.68:.66)}
 light(-1.6,4.31,3.22,6);spark(t,c[2]+.17,1.62,4.88,2.65,15);
 lens(u,[0,5,5.89,16.1,2.4,2],[.43,0,3.79,14.8,3,2],[.74,-1.3,3.53,14.57,2.84,2],[1,.6,4.18,14.5,2.77,2])},
 reveal(t,S,E,c){
 let u=(t-S)/(E-S),b=c[2],v=t-b,j=ss(c[1]-.12,c[1]+.76,t),k=ss(-.22,.51,v),l=ss(-.53,.06,v),
 h=-1.66*j+3.58*k+.29*k*exp(-4*Math.max(0,v-.42))*sin((v-.34)*11);
 U.uDusk.value=.93-.77*k;
 park();roof(t,h,0,k,0,.81*(1-k)*j);
 if(j<1)show(G.post,0,floorY,0).scale.y=1.09*(1-j);
 dust(t,c[1]+.48,.67,0,1.26);arrows(t,l,h);
 light(0,1.9+k*2.3,0,5+18*l+78*sin(k*PI));
 for(let s of side)man(s+2,t,1.51*s,floorY,1.65,.8,k>.6?'cheer':'direct',k>.6?'joy':'shock',-s*.82);
 if(v>-.22&&v<.8)ringH(t,0,1.2+4.8*k,0,2.62-.96*k,GOLD,65,sin(k*PI));
 spark(t,b+.31,0,4.53,.2,55,812,{sp:8,life:.6,sz:.068});
 lens(u,[0,-6.8,5.7,13.98,2.09],[.46,1,2.63,12.84,2.04],[.606,0,1.04,11.75,1.97],[.79,-1.6,2.98,15.2,2.96],[1,4.7,5.9,16.33,2.37]);shake(t,b,.205)},
 fan(t,S,E,c){
 let u=(t-S)/(E-S);park();roof(t,1.86,0,1);show(G.blower,0,2.35,3.01,.78);G.rotor.rotation.z=-t*11;
 for(let j=0;j<4;j++)man(j,t,(j-1.5)*1.14,floorY,-.64,.73,j%2?'cheer':'dance','joy');
 show(G.ball,sin(t*4)*1.7,1.8+abs(cos(t*4)),0,.53);light(-1,3.1,5,7);
 lens(u,[0,4.8,10.72,13.31,1.48,1.45],[.45,1,6.1,13.41,1.95,2.1],[1,-3.6,2.86,11.87,1.83,3])},
 end(t,S,E,c){
 let u=(t-S)/(E-S);park(true);roof(t,1.84+.12*sin(u*6.28),1,1);conf(t,S-.1);spark(t,c[2],0,5.32,2.11,63);
 for(let i=0;i<6;i++)man(i,t,(i-2.5)*1.05,FY,4.73-.147*(i-2.5)**2,1.03,i%2?'cheer':'dance','joy',.13*(2.5-i));
 lens(u,[0,-1.6,5.86,19.29,1.39],[1,1.7,7.32,19.72,1.25])},
 gag(t,S,E,c){
 let u=(t-S)/(E-S),b=c[3],a=ss(S,c[1]+.33,t);
 entry(t);show(G.door,-1.34,apron,.2).rotation.y=-2.57*a;gust(t,c[2]);
 for(let j=0;j<3;j++){
 let v=Math.max(0,t-b-.16*j),z=-1.18+(t-S)*1.28-j*1.19+v*2.15;
 man(j,t,(1-j)*(.51+.128*Math.max(0,z)),apron,z,1.15,v?'run':'walk',t>c[2]?'shock':'joy',(1-j)*.25).rotation.x=.38*ss(0,.18,v)}
 lens(u,[0,4,3.51,10.66,2.1],[.6,1,2.51,12.8,2.21,1.3],[1,1,2.12,17.6,1.77,4.3]);shake(t,b,.12)}
};
=====MIX=====
c=C['hook']
wh(c[1],-7)
brushs(c[1],-11,.54)
put(sfx,shimmer(),c[2],db(-9))
pop(c[3],-6)
c=C['pillar']
ratch(S['pillar'],c[1]+.21,7,-12)
wh(c[2],-9)
put(sfx,clank(840,.47),4.94,db(-3))
boom(c[3],-5)
sprg(c[3]+.09,-8,172)
c=C['heavy']
press(c[1],c[2],-10)
put(sfx,clank(250,.7),c[2],db(-6))
rattle(c[2],c[3],-13,.08)
wh(c[3]-.21,-6)
boom(c[3],-1)
crunch(c[3]+.03,-5)
roll(c[3],E['heavy'],-13)
c=C['cloth']
brushs(c[1]-.22,-9,.4)
tone(c[2]-.34,520,123,.86,-14)
squish(c[3],-6,.48)
c=C['rain']
hiss(S['rain'],E['rain'],-18)
water(c[1]-.34,E['rain'],-10)
splash(c[2],-7)
splash(c[3],-3,True)
c=C['air']
tick(c[1],640,-5)
motor(c[1]-.27,E['air'], -10,43,153)
hiss(c[2],E['air'],-11)
wh(c[3],-7)
c=C['rise']
hiss(S['rise'],c[2]+.33,-14)
tone(c[1]-.36,132,637,1.16,-15)
put(sfx,shimmer(),c[2],db(-11))
c=C['balloon']
press(c[1]-.3,c[2]+.26,-11)
for i in range(3):sprg(c[3]-.12+.38*i,-6-i*2,211-i*24)
c=C['cable']
wh(c[1],-12)
ratch(c[2]-.4,c[3]+.51,17,-12)
for i in range(7):tick(c[2]+i*.212,520+113*i,-11)
bell(c[3]+.57,1090,-10)
c=C['membr']
wh(c[1]-.2,-11)
rub(c[1],c[2],-12)
glass(c[2],-8)
c=C['door']
tick(c[1],484,-4)
wh(c[1]+.22,-6)
boom(c[1]+.41,-8)
hiss(c[1]+.19,E['door'],-9)
wh(c[3]-.07,-4)
sprg(c[3],-8,330)
c=C['revolv']
wh(c[1],-6)
boom(c[1]+.48,-4)
motor(c[2]-.23,E['revolv'],-16,60,92)
for j in range(5):wh(c[2]+.42*j,-14,j%4)
bell(c[3],1210,-8)
c=C['press']
ratch(S['press'],c[1],13,-15)
hiss(c[1],c[2]+.17,-15)
tick(c[2]+.17,763,-5)
glass(c[3],-10)
c=C['reveal']
roll(c[1],c[2]-.52,-14)
crunch(c[1]+.48,-6)
wh(c[2]-.07,-3)
boom(c[2],-2)
hiss(c[2],E['reveal'],-10)
put(sfx,shimmer(),c[2]+.31,db(-5))
c=C['fan']
motor(S['fan'],E['fan'],-14,98,103)
hiss(c[1],E['fan'],-20)
for j in range(3):put(sfx,wood(265),c[1]+j*.786,db(-10))
cheer()
pop(C['end'][2],-6)
c=C['gag']
wh(c[1],-9)
hiss(c[2],END,-10)
wh(c[3],-5)
for j in range(13):put(sfx,wood(148+22*(j%2)),c[3]+.122*j,db(-12))
sprg(c[3]+.08,-8,158)
SEG=(('pillar','air'),('balloon','cable'),('door','revolv'))
CUT=((C['reveal'][2]-.45,C['reveal'][2]-.04),(C['gag'][3],END))
=====END=====
