=====BUILD=====
function buildMac(scene){place(scene,'beach');
 // The point is offshore. Keep the sky and distant headlands.
 for(const m of scene.children)if(m.isMesh&&m.renderOrder!==-10&&m.material.customProgramCacheKey()!=='pmnt')m.visible=false;
 const ridge=scene.children.find(m=>m.isMesh&&m.material.customProgramCacheKey()==='pmnt');
 const sky=scene.children.find(m=>m.renderOrder===-10),night={value:0};
 sky.material.uniforms.night=night;
 if(ridge){
 const compile=ridge.material.onBeforeCompile;
 ridge.material.onBeforeCompile=s=>{compile(s);s.uniforms.night=night;
 s.fragmentShader='uniform float night;'+s.fragmentShader.replace('#include <opaque_fragment>','outgoingLight*=mix(vec3(1.),vec3(.023,.076,.155),night);\n#include <opaque_fragment>')}
 }
 sky.material.fragmentShader='uniform float night;'+sky.material.fragmentShader.replace('vec4(q3,1.)','vec4(mix(q3,q3*vec3(.015,.061,.19),night),1.)');
 const pi=Math.PI,root=k=>G[k]=grp(scene),add=(p,m,g,x=0,y=0,z=0)=>{const a=mm(g,m,p);a.position.set(x,y,z);return a},
 box=(p,m,w,h,d,x,y,z,r=0)=>add(p,m,r?new THREE.ExtrudeGeometry(rr(w,h,r),{depth:d-.024,curveSegments:3,bevelThickness:.012,bevelSize:.012,bevelOffset:-.012,bevelSegments:1}).translate(0,0,.012-d/2):bx(w,h,d),x,y,z),
 disc=(p,m,r,h,y,x=0,z=0,n=36)=>add(p,m,cyl(r,r,h,n),x,y,z),
 line=(p,m,a,b,r)=>{let v=V(...a),u=V(...b),q=add(p,m,cyl(r,r,v.distanceTo(u),10));q.position.lerpVectors(v,u,.5);q.quaternion.setFromUnitVectors(V(0,1,0),u.sub(v).normalize());return q},
 hoop=(p,m,r,d,y)=>add(p,m,new THREE.TorusGeometry(r,d,7,48).rotateX(pi/2),0,y),
 batch=(k,g,m,n)=>{let a=G[k]=new THREE.InstancedMesh(g,m,n);a.frustumCulled=false;a.castShadow=a.receiveShadow=true;scene.add(a);return a},
 enamel=c=>phy(c,.32,'boat'),red=enamel(0xec2715),gold=enamel(0xffab04),white=enamel(0xf8f1d7),blue=enamel(0x00649d),ink=enamel(0x102234),
 iron=metal(0x526376,.32,'wrought',''),steel=metal(0xc2d7e5,.23,'galv','outgoingLight+=vec3(.055,.07,.09);'),lamp=glow(6,3,.49),wood=std('Planks012'),bark=std('Wood049'),
 rock=std('Rock035',{color:0x515a66,ns:.9,roughness:.42}),stone=std('Rock030',{ns:.43},{key:'salt',map:`diffuseColor.rgb*=.76+texture2D(map,vMapUv*5.).g*.91;`});
 stone.color.setRGB(4.62,4.55,4.31);
 const ocean=new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{...U,night,rough:{value:tex('Rock035','NormalGL')},foam:{value:tex('Rock030')},front:{value:0},size:{value:0},reef:{value:new THREE.Vector3()},wake:{value:new THREE.Vector3()}},
 vertexShader:`uniform float uT,front,size; varying vec3 P;varying float crest;
 void main(){
 P=(modelMatrix*vec4(position,1.)).xyz;
 vec2 p=P.xz;
 float d=p.x-front+.21*p.y+.041*p.y*p.y+.17*sin(p.y*2.+uT*4.)+.14*cos(4.*p.y-uT*3.);
 float lip=exp(-d*d*.54)*size*(1.-smoothstep(4.,10.,abs(p.y)))*(.94+.08*sin(p.y*3.+uT*5.));
 crest=lip;
 P.y+=.17*sin(p.x*1.72-p.y*.82-uT*3.)+.072*cos(2.7*p.y+uT*3.+sin(p.x*2.))+.039*sin(dot(p,vec2(4.,5.))+uT*5.)+lip;
 P.x+=lip*.46+.073*cos(p.x*1.72-p.y*.82-uT*3.);
 gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`,
 fragmentShader:`uniform float uT,uDusk,night;uniform sampler2D rough,foam;uniform vec3 reef,wake;varying vec3 P;varying float crest;
 void main(){
 vec2 p=P.xz+vec2(.84,.19)*crest,t=vec2(-.071,.046)*uT;
 vec2 a=texture2D(rough,p*vec2(.19,.33)+t).xy-.5;
 vec2 b=texture2D(rough,p.yx*.67-t).yx-.5;
 float m=texture2D(foam,p*.24+t+a*.13).g;
 float h=texture2D(foam,p*1.05-t+b*.18).r;
 vec3 faceN=normalize(cross(dFdx(P),dFdy(P)));
 float swell=cos(p.x*1.72-p.y*.82-uT*3.), chop=sin(2.7*p.y+uT*3.+sin(p.x*2.)),ripple=cos(dot(p,vec2(4.,5.))+uT*5.);
 vec3 n=normalize(mix(vec3(-.292*swell+.144*chop*cos(2.*p.x)-.156*ripple,1.,.139*swell+.194*chop-.195*ripple),faceN,smoothstep(.01,.68,crest)));
 n=normalize(n+vec3(a.x+b.x*.46,0.,a.y+b.y*.5)*.86);
 vec3 v=normalize(cameraPosition-P),r=reflect(-v,n);
 float f=pow(1.-clamp(dot(v,n),0.,1.),3.);
 float shore=length(P.xz-reef.xy)-reef.z+.3*sin(3.*p.x+uT*3.)+.18*sin(p.y*6.-uT*5.)+a.x*.64;
 vec2 k=p-wake.xy;
 float bow=abs(length(k*vec2(.68,1.))-1.64)-.23*wake.z;
 float surf=max((1.-smoothstep(-.32,1.06,shore))*(1.-smoothstep(2.2,2.98,P.y-crest)),wake.z*(1.-smoothstep(-.12,.82,bow)));
 float spray=smoothstep(.84,3.21,crest);
 vec3 c=mix(vec3(.003,.066,.178),vec3(.008,.53,.57),clamp(.34+.18*sin(p.x*.93+p.y)+.32*a.y+.46*surf+.29*crest,0.,1.));
 c=mix(c,vec3(.43,.72,.94),f*.73);
 c*=1.-.53*(1.-smoothstep(-.4,.56,shore));
 float froth=smoothstep(.69,1.11,m*1.6+h*.83+max(surf,spray)*.85+.21*a.y);
 if(crest>.28){vec2 uv=P.zy*vec2(.41,.48)+t*2.;float rim=texture2D(foam,uv+a*.17).r+texture2D(foam,uv*3.-b*.22).g;froth=max(froth,smoothstep(.42,.78,rim+.12*crest)*smoothstep(.28,1.3,crest));}
 c=mix(c,vec3(.82,1.12,1.21),froth);
 c*=mix(vec3(1.),vec3(.042,.18,.35),night);
 float ray=dot(normalize(P.xz+.001),vec2(sin(3.72*uT),cos(3.72*uT)));c+=vec3(1.,.52,.09)*night*smoothstep(46.9,47.87,uT)*smoothstep(.92,1.,ray)*(.04+abs(a.y)*.31+pow(max(0.,r.y),8.));float s=max(0.,dot(r,normalize(vec3(.31,.53,-1.))));
 c+=mix(vec3(1.),vec3(2.,.73,.19),uDusk)*(pow(s,34.)*.51+pow(s,460.)*6.)*(1.-night*.8);
 gl_FragColor=vec4(mix(c,vec3(.46,.66,.84)*(1.-night*.87),smoothstep(22.,115.,length(p))),1.);}`});
 const grid=new THREE.PlaneGeometry(24,24,114,108).rotateX(-pi/2),p=grid.attributes.position;
 const edge=x=>x+Math.sign(x)*Math.max(0,Math.abs(x)-9)**4*2;
 for(let i=0;i<p.count;i++)p.setXYZ(i,edge(p.getX(i)),0,edge(p.getZ(i)));
 G.sea=add(scene,ocean,grid);G.sea.castShadow=false;
 batch('spray',new THREE.IcosahedronGeometry(1,0),new THREE.MeshBasicMaterial({color:0xe3faff}),288).castShadow=false;
 batch('grit',rockGeo(71,.9,0),stone,115);
 const isle=root('isle');
 add(isle,rock,boxUV(cyl(2.98,3.5,3,13),.4),0,-1.505);
 for(let i=0;i<31;i++){
 const a=i*2.4,r=2.86+.33*Math.sin(i*8),q=add(isle,rock,rockGeo(i+31,.77,2),r*Math.sin(a),-1.03-.37*Math.sin(i*3),r*Math.cos(a));
 q.rotation.set(.22,i,.28);q.scale.set(.82,1.07,.87)}
 // Eight interlocking voussoirs. Each radial edge has the same dovetail in its local frame.
 const sh=new THREE.Shape(),A=pi/8;
 const side=(a,d,u)=>[Math.sin(a)*d+Math.cos(a)*u,Math.cos(a)*d-Math.sin(a)*u];
 const profile=[[.26,0],[.53,0],[.48,.145],[.78,.145],[.73,0],[1,0]];
 sh.moveTo(...side(-A,.26,0));for(const [d,u] of profile.slice(1))sh.lineTo(...side(-A,d,u));
 for(let i=1;i<=9;i++)sh.lineTo(...side(-A+i*2*A/9,1,0));
 for(const [d,u] of profile.slice(0,-1).reverse())sh.lineTo(...side(A,d,u));sh.closePath();
 const wedge=boxUV(ext(sh,.62,.019).translate(0,0,-.31).rotateX(pi/2),1.12);
 const blocks=batch('blocks',wedge,stone,160);
 for(let i=0;i<160;i++){
 let f=.85+.15*Math.sin(i*81),band=[3,4,8].includes(Math.floor(i%80/8));
 blocks.setColorAt(i,band?new THREE.Color(1.94,.046,.017):new THREE.Color(f,f,f))}
 batch('core',cyl(.265,.265,.615,16),rock,20);
 for(let j=0;j<10;j++){
 const mat=new THREE.MeshBasicMaterial({map:paint(192,192,(g,w)=>{g.fillStyle='#082441';g.beginPath();g.arc(96,96,92,0,7);g.fill();g.strokeStyle='#ffc541';g.lineWidth=8;g.stroke();g.fillStyle='white';g.textAlign='center';g.font='bold 133px Arial';g.fillText(j+1,96,142)}),transparent:true,alphaTest:.45});
 batch('mark'+j,new THREE.PlaneGeometry(1,1),mat,32).castShadow=false
 }
 for(let i=0;i<3;i++)G['pile'+i]=add(scene,stone,blockGeo(71+i,2.27-i*.34,1.04,1.82-i*.22,.17,.059));
 const beam=root('wooden');
 for(let s of [-1,1])for(let z of [-1,1])line(beam,bark,[s*1.35,0,z*1.35],[s*.68,5,z*.68],.17);
 for(let i=0;i<3;i++){
 let r=1.35-.22*i,y=i*1.64;
 for(let a=0;a<4;a++){
 const g=grp(beam);g.rotation.y=a*pi/2;
 box(g,wood,r*2+.28,.27,.22,0,y+.17,r);
 for(let s of [-1,1]){line(g,wood,[s*r,y+.22,r],[-s*(r-.22),y+1.74,r-.22],.084);
 add(g,iron,cyl(.087,.087,.08,6).rotateX(pi/2),s*r,y+.17,r+.12)}
 }}
 box(beam,wood,2.35,.26,2.35,0,5,0);
 for(let s of [-1,1])for(let z of [-1,1])box(beam,bark,.14,1.51,.14,s*.84,5.85,z*.84);
 add(beam,red,cyl(.1,1.7,.75,4).rotateY(pi/4),0,6.91);
 const oil=root('oil');disc(oil,iron,.42,.18,.09);disc(oil,lamp,.28,.87,.6);disc(oil,iron,.39,.15,1.06);
 const bucket=root('bucket');add(bucket,steel,cyl(.31,.23,.49),0,-.53);hoop(bucket,red,.302,.04,-.29);add(bucket,iron,new THREE.TorusGeometry(.3,.026,6,20,pi),0,-.3);
 batch('fire',new THREE.IcosahedronGeometry(1,1),new THREE.MeshBasicMaterial({color:new THREE.Color(3,.17,.009),transparent:true,opacity:.71,depthWrite:false,blending:THREE.AdditiveBlending}),82);
 batch('rain',cyl(.009,.009,1,4),glow(.41,.66,1),230).castShadow=false;
 const bolt=root('bolt');
 for(let i=0;i<14;i++){let a=j=>[.39*Math.cos(j*3)+.2*j,13-j*.89,-3];line(bolt,glow(5,8,12),a(i),a(i+1),.067)}
 for(let s of [-1,1]){
 const shape=new THREE.Shape(),points=[[-1.16,-1],[-1.16,1],[0,1],[0,.28],[.6,.51],[.6,-.51],[0,-.28],[0,-1]];
 if(s>0)points[0][0]=points[1][0]=1.16;
 points.forEach(([x,y],i)=>i?shape.lineTo(x,y):shape.moveTo(x,y));shape.closePath();
 G['lock'+s]=add(scene,s<0?stone:enamel(0xff9321),boxUV(ext(shape,.77,.047).translate(0,0,-.385),.59));
 const tool=root('tool'+s);disc(tool,bark,.048,1.03,.15);box(tool,steel,.64,.21,.23,0,.58,0,.042);box(tool,gold,.18,.227,.246,0,.58,0)
 }
 const timer=root('timer');for(let s of [-1,1]){
 disc(timer,gold,.52,.13,s*.77);
 disc(timer,iron,.04,1.51,0,.43*s);
 add(timer,glassMat('clock'),cyl(s>0?.41:.04,s>0?.04:.41,.7),0,s*.35);
 G['sand'+s]=add(scene,gold,cyl(s>0?.37:.035,s>0?.035:.37,.64))}

 // Riveted coaster, curved sheer, rubbing strakes and tyre fenders.
 const boat=root('boat');
 for(let [y,r,d,m] of [[-.13,.81,.72,red],[.26,1,.21,blue],[.39,1,.07,white],[.51,1,.19,blue],[.62,1.03,.069,steel],[.67,.99,.055,wood]]){
 const g=cyl(r,y<0?.53:r,d,36).scale(3,1,1.61),a=g.attributes.position;
 for(let i=0;i<a.count;i++)a.setY(i,a.getY(i)+.34*(a.getX(i)/3)**4);
 g.computeVertexNormals();add(boat,m,g,0,y)}
 for(let s of [-1,1]){
 for(let i=-2;i<=2;i++){
 const z=s*1.59*Math.sqrt(1-(i*.31)**2);
 add(boat,ink,new THREE.TorusGeometry(.229,.092,8,22),i*.93,.34,z).rotation.y=s*i*.18;
 line(boat,steel,[i*.93,.51,z],[i*.91,.77,z*.92],.027)}
 box(boat,gold,.1,.83,.1,-1.95,1.1,.57*s)}
 box(boat,white,1.04,1.21,1.5,-1.82,1.37,0,.09);box(boat,ink,1.06,.48,1.51,-1.82,1.63,0,.07);
 box(boat,red,1.22,.15,1.72,-1.82,2.04,0,.05);
 disc(boat,iron,.11,.84,2.51,-2.16,-.52);disc(boat,lamp,.13,.14,2.98,-2.16,-.52);
 for(let s of [-1,1]){
 for(let i=0;i<4;i++)box(boat,steel,.038,.5,.056,-2.28+i*.31,1.63,.762*s);
 for(let i=-3;i<=3;i++)add(boat,steel,cyl(.035,.035,.048,6).rotateX(pi/2),i*.55,.51,s*1.61*Math.sqrt(1-(i*.55/3)**2));
 line(boat,steel,[-1.16,.81,s*1.36],[1.66,.81,s*1.26],.031);
 for(let j=0;j<4;j++)disc(boat,iron,.043,.21,.742,-1.16+.94*j,s*(1.36-.033*j),8)
 }
 const yard=root('yard'),grass=std('Ground037',{color:0xb3d258});
 box(yard,stone,14,3,14,-4,-1.61,-1);
 box(yard,wood,14,.22,14,-4,-.11,-1);
 for(let i=-4;i<=3;i++){box(yard,iron,.15,.31,1.49,3,-.15,i*1.6);
 disc(yard,gold,.12,.43,.17,2.88,i*1.6);disc(yard,iron,.15,.11,.39,2.88,i*1.6)}
 for(let j=0;j<3;j++){
 const x=-3+j*2.55;
 box(yard,wood,2.41,2.04,2.6,x,1,-5);box(yard,blue,1.4,1.8,.1,x,.9,-3.65);
 for(let s of [-1,1])box(yard,red,1.61,.18,3,x+s*.63,2.33,-5).rotation.z=-s*.52}
 const hill=root('hill');add(hill,grass,boxUV(cyl(3.22,5,2.98,25),.41),0,-1.49);
 for(let i=0;i<8;i++){
 let x=2.83*Math.sin(2*i),z=-2+.7*Math.cos(i);
 disc(hill,bark,.109,1.07,.52,x,z);
 for(let j=0;j<3;j++)add(hill,enamel(0x348540),cyl(.03,.7-.12*j,1.54,9),x,1.42+.45*j,z)}
 // Circumferential steel setting jig with flanged rollers, hex nuts and lifting eyes.
 const jig=root('jig');
 hoop(jig,iron,1.07,.057,0);hoop(jig,steel,1.07,.033,.101);
 for(let j=0;j<12;j++){
 const g=grp(jig);g.rotation.y=j*pi/6;
 box(g,gold,.23,.21,.146,0,.024,1.073,.028);
 for(let s of [-1,1])add(g,steel,cyl(.035,.035,.069,6).rotateX(pi/2),.059*s,.043,1.147);
 if(j%3===0){disc(g,iron,.057,.28,.17,0,1.07,10);add(g,steel,new THREE.TorusGeometry(.104,.033,7,16),0,.38,1.07)}
 }
 const scaffold=root('scaffold');
 for(let s of [-1,1]){
 for(let z of [-1,1]){
 disc(scaffold,iron,.082,7,3.5,s*2.59,z*1.93,12);
 for(let j=0;j<6;j++)disc(scaffold,gold,.114,.145,j*1.29,s*2.59,z*1.93,12)}
 for(let j=0;j<=5;j++){
 let y=.13+j*1.29;
 box(scaffold,steel,.26,.14,4.08,s*2.59,y,0);
 box(scaffold,iron,5.33,.12,.15,0,y,-1.93);
 if(j<5)line(scaffold,steel,[s*2.59,y,-1.93],[s*2.59,y+1.29,1.93],.052)}
 }
 const equal=root('equal');
 for(let s of [-1,1])box(equal,lamp,1.07,.168,.19,0,s*.203,0,.065);
 const crane=root('crane');
 for(let s of [-1,1]){
 line(crane,iron,[s*.16,1.46,0],[s*.16,12,0],.038);
 line(crane,steel,[s*1.36,0,0],[s*.17,1.51,0],.049)}
 box(crane,gold,.8,.88,.43,0,1.91,0,.12);
 for(let i=-1;i<=1;i++)box(crane,ink,.13,.38,.04,i*.22,1.8,.22).rotation.z=-.45;
 add(crane,steel,cyl(.18,.18,.47,12).rotateX(pi/2),0,2.1,0);
 const top=root('top');
 for(let [m,r,y,h] of [[iron,1.27,.07,.14],[red,1.51,.18,.13],[white,1.49,.27,.08],[iron,1,.36,.17],[red,.93,.53,.23],[steel,.94,.68,.08],[glassMat('lens'),.85,1.28,1.19],[red,1.07,1.92,.17],[iron,1.1,2.03,.066],[gold,.09,2.88,.72]])disc(top,m,r,h,y);
 add(top,red,lathe([[1.14,2.06],[.84,2.42],[.45,2.62],[.13,2.67],[0,2.68]],48));
 for(let j=0;j<16;j++){
 let a=j*pi/8,x=Math.sin(a),z=Math.cos(a);
 disc(top,iron,.031,.72,.67,1.42*x,1.42*z,8);
 if(j%2===0)disc(top,iron,.052,1.27,1.27,.865*x,.865*z,8);
 disc(top,steel,.052,.074,.334,1.28*x,1.28*z,6)}
 for(let y of [.67,1.03])hoop(top,iron,1.42,.036,y);
 for(let i=0;i<9;i++)disc(top,steel,.51,.078,.83+i*.113);
 G.bulb=disc(scene,lamp,.536,.98,0);
 const shaft=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,
 vertexShader:'varying float d;varying float angle;void main(){d=uv.y;vec4 v=modelViewMatrix*vec4(position,1.);angle=abs(dot(normalize(normalMatrix*normal),normalize(v.xyz)));gl_Position=projectionMatrix*v;}',
 fragmentShader:'varying float d;varying float angle;void main(){gl_FragColor=vec4(1.,.71,.27,.82*d*d*smoothstep(.015,.9,angle));}'});
 G.ray=add(scene,shaft,new THREE.CylinderGeometry(.31,2.65,24,36,1,true).translate(0,-12,0).rotateX(-pi/2));G.ray.castShadow=false;
 const trim=root('trim');
 for(let y of [1.55,3.65,5.39]){
 const z=y<2?1.565:y<4?1.147:1.018;
 box(trim,white,.63,.89,.24,0,y,z,.14);box(trim,ink,.45,.71,.27,0,y,z,.11);
 box(trim,gold,.046,.66,.29,0,y,z);box(trim,gold,.45,.053,.29,0,y,z)}
 const tree=root('tree');
 const leaf=std('Ground037',{color:0x8cd431,transparent:true,opacity:.91,depthWrite:false,ns:.24});
 const amber=std('Bark007',{color:0xffca72,transparent:true,opacity:.72,depthWrite:false,ns:.5});
 amber.color.setRGB(3.2,1.73,.65);leaf.color.setRGB(.79,1.6,.28);
 add(tree,amber,lathe([[2.26,0],[1.88,.86],[1.57,1.82],[1.28,3.05],[1.09,4.51],[1.01,6.32]],42));
 for(let j=0;j<11;j++){
 const g=grp(tree);g.rotation.y=j*2.4;
 const path=new THREE.CatmullRomCurve3([V(0,.046,2.53),V(.05,.46,1.93),V(.11,1.46,1.61),V(.02,3.17,1.17)]);
 add(g,amber,new THREE.TubeGeometry(path,15,.134,8))}
 for(let i=0;i<7;i++){let a=i*2.4;
 add(tree,leaf,new THREE.SphereGeometry(1,14,10),1.14*Math.sin(a),6.24+.45*Math.sin(i*7),.75*Math.cos(a)).scale.set(1.31,1.16,1.22);
 line(tree,amber,[0,4.54,0],[2*Math.sin(a),6.64,.9*Math.cos(a)],.19)}
 G.flash=new THREE.PointLight(0xff9219,1,9);G.rim=new THREE.DirectionalLight(0xffb455,2);scene.add(G.flash,G.rim);
 for(const g of [top,beam,boat,jig,scaffold,crane,yard,trim,isle]){
 let bins=new Map();g.updateMatrixWorld(true);
 g.traverse(q=>{if(!q.isMesh)return;let m=q.material;if(!bins.has(m))bins.set(m,[]);
 let a=q.geometry.clone().applyMatrix4(q.matrixWorld);bins.get(m).push(a.index?a.toNonIndexed():a)});
 g.clear();for(let [m,v] of bins)mm(mergeGeometries(v),m,g)}
}
=====MAIN=====
const {sin,cos,PI,abs,max,min,exp}=Math,B=2.12,sides=[-1,1],uni=G.sea.material.uniforms;
scene.userData.L.shadow.mapSize.setScalar(w<400?640:w<800?1280:2304);
function view(u,...keys){
 CK.k=0;camera(u,keys.map(([f,x,y,z,h,a=0,d=0,v=45])=>[f,[abs(x)<1.75?x*2:x,y,z],[a,h,d],v]))
}
function actor(i,x,y,z,r,p,t,s=1,f='smile'){return put(i,V(x,y,z),r,p,t,{s,face:f})}
function flare(x,y,z,p,c=0xff8b22){show(G.flash,x,y,z);G.flash.intensity=p;G.flash.color.setHex(c)}
function sea(t,y=1,d=0,n=0,x=0,r=1){
 show(G.sea,0,y);U.uDusk.value=d;uni.night.value=n;uni.front.value=-30;uni.size.value=0;uni.wake.value.set(0,0,0);
 uni.reef.value.set(x,0,r?3.46*r:-12);
 if(r)show(G.isle,x,B,0,r);
 scene.userData.L.intensity=(3.8-d*1.7)*(1-.89*n);scene.environmentIntensity=.65-.32*n;
 show(G.rim,4,4,-5);G.rim.intensity=.51+3*d+1.4*n;G.rim.color.setHex(n>.55?0x73bfff:0xffae56);
}
function wave(t,b,h=4,x=-2.6){
 let v=t-b;uni.front.value=x+7*min(v,.32);uni.size.value=h*ss(-1.38,-.55,v)*(1-ss(-.09,.41,v));
 foam(t,b,x,1,0,h);if(v<.23&&v>-.83)for(let i=0;i<95;i++){let z=(rv(i)-.5)*11,p=(t*3+rv(i+128))%1;gl(uni.front.value-.21*z-.041*z*z+h*.37+.94*p,1+uni.size.value*(.84+.13*sin(3*z+t*5))+.96*sin(PI*p),z,.048+rv(i+4)*.125,.88*(1-p),[1.38,1.81,2.22])}
}
function foam(t,b,x,y,z,h){
 inst(G.spray,288,(o,i)=>{
 let k=i*4,f=t-b-rv(k)*.29,a=rv(k+1)*6.28,p=rv(k+2),v=(.46+.68*p)*Math.sqrt(h*32),dy=f*(v-9*f);
 if(f<0||dy<0)return false;
 let dx=cos(a)*(.26+f*4.4)+f*2.2,dz=sin(a)*(1.77+f*3.3);
 o.position.set(x+dx,y+dy,z+dz);
 let s=(.034+.103*rv(k+3))*(1-.66*p);
 o.scale.set(s,s*(1+abs(v-18*f)*.27),s);o.rotation.z=-Math.atan2(4*cos(a)+2,v-18*f);
 if(i%3===0)gl(x+dx,y+dy,z+dz,.14+f*.23,.36*(1-p*.85),[1,1.42,1.72])
 })
}
function dust(t,b,x,y,z,r=1,n=53){
 for(let i=0;i<n;i++){
 let f=t-b-.084*rv(10+i);if(f<0||f>.84)continue;
 let a=i*2.4,R=r*(.28+f*(1+rv(i)*3.72));
 gl(x+R*cos(a),y+f*(.4+rv(i+40)*1.83),z+R*sin(a),r*(.23+f*1.18),.24*(1-f/.84),[.84,.65,.41])}
}
// Chips ejected from the bedding seam and caught on the next ledge.
function spall(t,b,period,x){
 inst(G.grit,110,(o,i)=>{
 const j=Math.floor(i/11),f=t-b-period*j-.046*rv(i+85);
 if(f<0||f>.65)return false;
 const a=rv(i+17)*4.9-2.45,r=1.01+1.09*(1-j/10)**2.35+f*(.81+2.22*rv(i+38));
 o.position.set(x+sin(a)*r,B+.04+j*.62+f*(1.62+rv(i)*2.38-10.5*f),cos(a)*r);
 o.rotation.set(i+9*f,14*f,i*.8);o.scale.setScalar((.027+.063*rv(i+22))*(1-f/.65))
 })
}
function hit(t,b,x,y,z,a=.17){shake(t,b,a);dust(t,b,x,y,z);spark(t,b,x,y,z,31,182,{life:.41})}
function sail(t,x,y,z,s=1,angle=0){
 const g=show(G.boat,x,y+.103*sin(t*4),z,s);g.rotation.set(.055*sin(3*t),angle,.092*cos(t*4),'YXZ');
 g.updateMatrixWorld(true);uni.wake.value.set(x,z,s);return g
}
function stonework(fn,second=false){
 const labels=Array.from({length:10},()=>[]),centers=[];
 inst(G.blocks,second?160:80,(o,i)=>{
 const j=Math.floor((i%80)/8),k=i%8,a=k*PI/4+(j%2)*PI/8,r=1.01+1.09*(1-j/10)**2.35;
 const q=fn(j,k,a,r,i>=80);if(!q)return false;
 const {x=0,y=B+j*.62+.31,z=0,R=r,s=1,angle=a,roll=0,tilt=0,num=0}=q;
 o.position.set(x,y,z);o.rotation.set(tilt,angle,roll,'ZXY');o.scale.set(R*s,s,R*s);
 if(k===0&&q.core!==false)centers.push([q.cx??x,q.cy??y,q.cz??z,R*s,s*(q.fill??1),q.cy===undefined?roll:0,q.cy===undefined?tilt:0]);
 if(num>0)labels[j].push([o.position.clone(),o.quaternion.clone(),R*s,s,num])
 });
 inst(G.core,centers.length,(o,i)=>{let [x,y,z,r,s,a,b]=centers[i];o.position.set(x,y,z);o.scale.set(r,s,r);o.rotation.set(b,0,a,'ZXY')});
 labels.forEach((list,j)=>{if(list.length)inst(G['mark'+j],32,(o,i)=>{
 const q=list[i>>1];if(!q)return false;
 let [p,a,r,s,n]=q,top=i%2;
 o.position.set(0,top?.316*s:0,top?.69*r:1.006*r).applyQuaternion(a).add(p);
 o.quaternion.copy(a);if(top)o.rotateX(-PI/2);o.scale.setScalar(min(.49*s,.42*r)*n)
 })})
}
function work(t,s,x,y,z,run=0){
 let a=actor(s+2,x,y,z,-s*1.17,run?'run':'crank',t*1.56,.96,run?'shock':'smile');
 let p=handPos(s+2,-s);
 show(G['tool'+s],p.x,p.y,p.z).rotation.z=s*(run?.3:1.01+.84*sin(t*12));
 return a
}
function chips(t,y){
 inst(G.grit,115,(o,i)=>{let f=(rv(i)+t*1.81)%1,s=i%2?1:-1;
 o.position.set(s*(.85+f*rv(i+5)*1.65),y+f*(3*rv(i+70)-4*f),.4+f*rv(i+6));
 o.rotation.set(i,f*8,t*5);o.scale.setScalar((1-f)*(.032+rv(i+9)*.097))})
}
function beacon(t,x,y,z,on=1){
 show(G.top,x,y,z);if(!on)return;
 show(G.bulb,x,y+1.27,z,on);let a=t*3.72;
 show(G.ray,x,y+1.28,z,on).rotation.set(.127,a,0,'YXZ');
 flare(x+sin(a),y+1.27,z+cos(a),24*on);
 for(let j=0;j<12;j++)gl(x,y+1.27,z+.55,.23+.045*j,.046*on,GOLD)
}
const SH={
 hook(t,S,E,c){
 const u=t/E;sea(t);foam(t,S+.1,-2.56,1,0,2.9);
 view(u,[0,4.4,7.6,13.4,3.41],[1,-1.47,4.14,11.68,3.35]);
 for(let j=0;j<3;j++){
 const b=.23+j*.59,h=land(t,b,j?9:1.52,.51);if(t<b-.51)continue;
 show(G['pile'+j],h*.14*(j%2?1:-1),B+.52+1.04*j+h,0).rotation.set(0,j*.19,h*.08);
 hit(t,b,0,B+j*1.04,.78,.12)}
 for(let s of sides)actor(s+2,1.71*s,B,.64,-s*.72,t<c[2]?'direct':'akimbo',t,1.21,'joy');
 if(t>c[3]){ringH(t,0,5.35,0,1.16,GOLD,52);spark(t,c[3],0,5.3,0)}
 },
 wave(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3]-.42;
 sea(t,1,.12);wave(t,b,4.8);
 for(let i=0;i<3;i++){let f=max(0,t-b-.19*(2-i));
 show(G['pile'+i],f*(i===2?-3.3:i===1?3.61:.86),B+.52+1.04*i+f*(10-9*f),f*(i-1)).rotation.set(f*4,i*.19+f*3,f*(i-1.4)*3)}
 for(let s of sides)actor(s+2,s*1.62,B,1.78,-s*.93,t>b-.43?'tug':'panic',t,1,'shock').o.rotation.x=.46*ss(b-.4,b,t);
 view(u,[0,-5.3,4.22,14.5,3.26],[.53,-1.31,3.51,14.9,3.54,-.16],[1,3.7,6.81,14.5,4.29]);shake(t,b,.34)
 },
 wood(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3],v=max(0,t-b),d=ss(c[1],c[2],t),l=exp(-abs(t-c[2]-.32)*10);
 sea(t,1,.27*d,d*.98-l*.7);wave(t,b,5.8);
 show(G.wooden,5*v+4*v*v,B+land(t,c[1],.34,.32)*ss(c[1]-.54,c[1]-.26,t)+v*(5-7*v),-v).rotation.z=.056*sin(t*16)*d-v*1.77;
 if(l>.06){show(G.bolt,-3.6,0,0);flare(-2,7,0,205*l,0x99ccff)}
 inst(G.rain,230,(o,i)=>{o.position.set(rv(i)*14-7,(rv(i+55)*15+150-t*14)%15,rv(i+92)*9-4);o.rotation.z=.41;o.scale.y=d*(.22+rv(i)*.56)});
 view(u,[0,4.51,6,16,4.93],[.63,-1.5,3.31,14.6,4.78],[1,-4.2,4.77,14,3.49,.86]);shake(t,b,.33);dust(t,c[1],0,B,1)
 },
 fire(t,S,E,c){
 const b=c[3],u=(t-S)/(E-S),f=ss(c[2]-.25,b,t),k=ss(b-.17,E,t);
 sea(t,1,.39,.64);show(G.wooden,0,B);
 show(G.oil,.38*f,B+5.13+.36*f,0).rotation.z=1.57*f;
 flare(.35,B+5.75-1.8*k,1.17,8+k*(108+34*sin(t*41)));
 inst(G.fire,82,(o,i)=>{let p=(t*2+rv(i))%1,a=i*2.4,r=k*(.4+rv(i+37)),h=rv(i+73);
 o.position.set(.31+r*sin(a)+.39*p,B+5.23+p*2-k*h*3.85,cos(a)*r+.59);o.scale.set(.18*(1-p),.64*(1-p),.16*(1-p)).multiplyScalar(k*1.8);o.rotation.z=-.44*sin(i+t*12)});
 if(k){for(let i=0;i<68;i++){let f=(t*1.6+rv(i))%1;gl(1.08*sin(i)+f*.38,7.46+f*3.5-k*rv(i+43)*4,1.09*cos(i),(.08+rv(i+67)*.29)*k,1-f,[5,1.49,.085])}smoke(t,.21,8,0,87,1,4,[.16,.14,.15],.66*k);spark(t,b,.2,7.61,1,70,52,{c:HOT})}
 let x=1.48*sin(6*t),r=cos(t*6);actor(1,x,B,2.03,r,'run',t*1.55,1.08,'shock');
 let p=handPos(1,1);show(G.bucket,p.x,p.y,p.z).rotation.z=r*.53;
 view(u,[0,-4.8,6.28,14,4.79],[.56,1.4,6.59,14.05,4.54],[1,3.8,5.73,14.93,4.96]);shake(t,b,.17)
 },
 slide(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3],v=max(0,t-b),f=ss(b-.09,b+.5,t),roll=-.38*ss(b+.16,b+.86,t)-.07*sin(v*14)*exp(-v*2);
 sea(t);wave(t,b,4.21);
 stonework((j,k,a)=>{if(j>7)return;let h=land(t,j?c[2]+.061*j:c[1],j?12:3,j?1.12:.69),d=(j-3.5)*.62;
 if(j<4)return {R:1.54,y:B+(j+.5)*.62+h};
 return {R:1.54,y:B+2.48+d*cos(roll)+h+.29*abs(sin(roll)),x:f*1.24-d*sin(roll),roll}});
 actor(0,-1.38,B,1.91,.45,v?'panic':'direct',t,1.04,v?'shock':'joy');
 view(u,[0,4,6.13,13.32,3.68],[.6,-1.4,4,15,4.1],[1,1.54,5,16.1,4.26,.56]);hit(t,c[2],0,B,1);hit(t,b,.49,4.55,1.5,.27)
 },
 key(t,S,E,c){
 const b=c[2],u=(t-S)/(E-S),f=1-ss(c[1]-.34,b-.34,t),h=clamp((b-t)/.53),v=max(0,t-c[3]);
 sea(t);for(let s of sides){
 show(G['lock'+s],s*(.007+.4*f),4.45,s>0?h*1.18:0,1.44).rotation.set(-.22*f,0,-s*f*.084);
 actor(s+2,s*1.83,B,2.03,-s*.81,v?'crank':'point',t,1.09,v?'sad':'smile')}
 view(u,[0,-1.55,7.4,14.54,4.13],[.41,1.49,5.73,15.25,4.42],[1,.09,4.41,14.23,4.03]);hit(t,b,.36,4.76,.58);
 if(v>0)for(let s of sides)for(let i=0;i<23;i++)gl(s*(2.7-(v*2+i/23)%1*.76),4.71,.78,.093,.88,GOLD)
 },
 tide(t,S,E,c){
 const u=(t-S)/(E-S),p=ss(c[1]-.57,c[2],t)-ss(c[3]-.18,E,t),y=2.94-2.61*p;
 sea(t,y,.17);foam(t,c[3]+.11,-2.94,y,0,2.49);
 show(G.timer,1.18,5.31,1);
 for(let s of sides){const f=s>0?1-u:u;show(G['sand'+s],1.18,5.31+s*(.68-.32*f),1).scale.set(Math.sqrt(f),f,Math.sqrt(f))}
 view(u,[0,4.9,7.68,13.8,3.43],[.55,0,10.71,13.51,2.79],[1,-4,6.89,13.43,3.26])
 },
 rush(t,S,E,c){
 const u=(t-S)/(E-S),f=ss(c[2]-.62,c[3]+.05,t),y=1+1.67*f,b=c[3],v=ss(b+.4,E,t);
 sea(t,y);show(G.pile0,0,B+.52,0);if(t<b-.29)chips(t,B+1);
 const g=sail(t,0,y,3.89+v,.68);
 for(let s of sides){let k=ss(b-.52+.12*s,b+.36+.12*s,t),p=g.localToWorld(V(.11+s*.88,.73,0));
 work(t,s,lerp(s*1.72,p.x,k),lerp(B,p.y,k)+1.14*sin(k*PI),lerp(.36,p.z,k),k>0)}
 view(u,[0,4.8,6.12,11.77,3.11],[.55,-1.45,9.01,13.66,3.25,0,1.65],[1,-4.6,6,14.21,3.69,0,3.22]);shake(t,b,.16)
 },
 land(t,S,E,c){
 let u=(t-S)/(E-S),b=c[3],k=ss(c[2],b,t);show(G.scaffold,0,B).scale.y=1-.98*ss(b-.49,b+.58,t);
 sea(t,1,.14,0,0,0);show(G.yard,0,B);
 stonework((j,i,a,r)=>{
 let f=clamp((b+(j-5)*.119+i*.009-t)/.76),d=(1-cos(f*PI))*.5,l=a+.49*d;
 return {cx:0,cz:0,x:sin(l)*d*.66,z:cos(l)*d*.66-.62*d,y:B+.31+.62*j+sin(f*PI)*.43,angle:l}});
 for(let s of sides)if(t<b)work(t,s,s*1.57,B,2.53);else actor(s+2,s*1.57,B,2.53,-s*.47,"cheer",t,.96,"joy");
 if(k<.77)chips(t,B+1.1);
 view(u,[0,4.1,8.97,14.3,4.46],[.52,-1.49,4.63,14.15,4.2],[1,-3.62,2.99,15.35,3.98]);
 for(let j=0;j<10;j++){let a=b+(j-5)*.119;dust(t,a,0,B+j*.62,1.24,.68,18);shake(t,a,.083,.18)}
 },
 num(t,S,E,c){
 const u=(t-S)/(E-S),v=ss(c[2]+.19,E+.29,t),x=v*9.5,z=5.07+v*1.92;
 sea(t,1,.3,0,0,0);show(G.yard,0,B,-.26).rotation.y=-PI/2;
 const ship=sail(t,x,1,z,1.22,-.12);
 stonework((j,i,a,r)=>{
 const b=c[2]+.078*(9-j)+i*.009,f=ss(b-.55,b,t),d=sin(f*PI),s=1-.54*f;
 const p=ship.localToWorld(V(.74,.71+(9.5-j)*.286,0));
 const q=V(.0,B+.31+.62*j,0).lerp(p,f);
 return {cx:q.x,cz:q.z,R:lerp(r,1.56,f),x:q.x+d*sin(a+f*2)*1.53,y:q.y+d*(1.86+.36*cos(a)),z:q.z+d*cos(a+f*2)*1.45,s,angle:a+d*.82-.12*f,roll:f*ship.rotation.z,tilt:f*ship.rotation.x,num:ss(c[1]-.58+j*.066,c[1]-.34+j*.066,t)}
 });
 for(let j=0;j<10;j++){let b=c[2]+j*.078;dust(t,b,x+.8,1.85+j*.34,z,.52,12)}
 let p=ship.localToWorld(V(-1.72,2.11,.22));actor(1,p.x,p.y,p.z,.48,v?'cheer':'direct',t,.65,'joy').o.rotation.z=ship.rotation.z;
 view(u,[0,-4.6,7.03,15.09,4.15],[.37,1.18,9.48,18.12,4.15,-.46,1.98],[.7,4.5,6.73,21.19,2.92,.02,5.24],[1,6.1,4.56,22.96,2.43,0,6.82]);cam.position.x+=x;
 if(v)foam(t,c[3]-.07,x+2.83,1,z,1.81);
 if(v)for(let i=0;i<118;i++){
 let f=(rv(i)+t*1.29)%1,a=i%2?1:-1;
 gl(x+2.39-f*6.16,1.24+.24*sin(t*7+i)*sin(PI*f),z+a*(1.09+1.59*f+.36*rv(i+6)),(.13+.34*rv(i+31))*sin(PI*f),.72,[1.08,1.56,1.81])}
 shake(t,c[2],.19)
 },
 place(t,S,E,c){
 const u=(t-S)/(E-S),b=c[2]-.67;
 sea(t,.81,.19);foam(t,S+.09,-2.8,.9,0,2.57);
 let lift=clamp((t-b+.18)/2.31),R=1.12+1.12*(1-lift)**2.35;
 let cage=show(G.jig,0,B+.19+5.76*lift,0);cage.scale.set(R,1,R);cage.rotation.y=t*2;cage.position.y+=ss(E-.48,E+.04,t)*6.5;
 if(t<b+.66)sail(t,-3.63-4.5*(t-S),.81,-1.49,.86,-1.27);
 stonework((j,i,a,r)=>{
 let at=b+j*.219+.023*i,v=t-at;if(v<-.89)return;
 let f=clamp(-v/.69),l=a+f*.84,d=f*f*6.41+max(0,-v-.69)*23,up=2.03*(1-(1-f)**2);
 return {cx:0,cz:0,cy:B+j*.62+.31*ss(-.22,0,v),fill:ss(-.22,0,v),core:v>-.22,x:d*sin(l),z:d*cos(l),y:B+.31+j*.62+up+.062*abs(sin(v*24))*exp(-max(0,v)*11),angle:l,tilt:.36*f*cos(l),roll:-.4*f*sin(l),num:1-ss(c[3]+.56,E,t)}
 });
 for(let j=0;j<10;j++){let a=b+j*.219+.09;
 dust(t,a,0,B+j*.62,1.13,.58,18);
 if(abs(t-a)<.21)spark(t,a,0,B+j*.62+.24,1.12,13,91+j,{life:.23,up:2})}
 view(u,[0,-3.82,16.47,6,2.11],[.33,.13,16.54,.71,2.94],[.66,5.6,17.6,7.96,4.76],[1,-1.31,8.31,13.4,4.25]);
 spall(t,b+.09,.219,0);for(let j=0;j<10;j++)shake(t,b+j*.219+.09,.098,.21)
 },
 base(t,S,E,c){
 const u=(t-S)/(E-S),b=c[1],k=ss(c[2]-.41,c[3]+.15,t),g=ss(c[3]-.87,c[3]-.21,t)*(1-ss(E-.53,E,t));
 sea(t,1,.34);wave(t,c[3]+.12,3.7);
 stonework((j,i,a,r)=>{
 let f=ss(b-.45+j*.088,b+.21+j*.088,t);
 return {R:lerp(1.42,r,f)+.19*sin(f*PI),angle:a+.28*sin(f*PI)}});
 if(g>.001)show(G.tree,0,B,0,1.07*g).rotation.z=.037*sin(t*5);
 let y=B+.14+k*5.72,R=1.23+1.04*(1-k)**3;
 for(let j=0;j<2;j++)ringH(t,0,y+j*.135,0,R+.13*j,GOLD,69,1-g);
 view(u,[0,5.91,4.9,12.69,4.35],[.36,.46,2.52,13.53,4.54],[.73,-4.81,5.53,15.12,5.18],[1,1.45,6.21,14.41,4.49]);hit(t,b,0,B,1.91,.21);shake(t,c[3]+.12,.19)
 },
 reveal(t,S,E,c){
 const b=c[2],v=t-b,u=(t-S)/(E-S),k=ss(-.54,.19,v),light=ss(-.27,.39,v);
 sea(t,1.16,.73-.54*light,.39*(1-light),2.37,.87);
 show(G.yard,-3.14,B);foam(t,b,3.93,1,-1.56,6.25);
 stonework((j,i,a,r,left)=>{
 let x=left?-2.37:2.37,f=left?clamp((.048*j+.013*i-v)/.43):0;
 if(f>=1)return;
 let l=a-1.59*f,d=f*f*2.88;
 return {cx:x,cz:0,cy:B+j*.62+.31*ss(.34,0,f),fill:ss(.34,0,f),core:f<.34,x:x+d*sin(l)-d*1.06,y:B+.31+j*.62+3.91*(1-(1-f)**2)+14*f**6,z:d*cos(l),angle:l,roll:f*.36*sin(l),num:.96*ss(-.24,.17,v)*(i===0?1:0)}},true);
 for(let i=0;i<10;i++){let a=b+.048*i;
 dust(t,a,-2.37,B+.62*i,1.09,.64,8)}
 spall(t,b,.048,-2.37);let h=clamp(v/.56)*6.05;
 if(v>0&&v<.61)for(let s of sides)ringH(t,2.37*s,B+h,0,1.22+(1-h/6.05)**3,GOLD,41);
 flare(-.03,B+h,1,66*exp(-abs(v-.25)*4));
 for(let s of sides)actor(s+2,2.37*s-.8,B,2.28,-s*.32,k>.8?'cheer':'point',t,.81,'joy');
 if(v>.53)show(G.equal,0,5.83,1,.96*ss(.53,.72,v)*swing(t,b+.72,.26));
 view(u,[0,6,5.85,12.83,4.45,2.37],[.46,1.54,3.29,11.61,4.72,2.37],[.65,-1.08,6.5,20.69,4.43],[1,1.36,5.03,20.97,3.86]);shake(t,b,.23)
 },
 light(t,S,E,c){
 const u=(t-S)/(E-S),b=c[2],v=t-b,k=ss(c[1],b+.61,t),h=land(t,b,2.01,1.71),x=.12*h*sin(t*3);
 sea(t,1,.58*(1-k),k);stonework(()=>({}));show(G.trim,0,B);
 beacon(t,x,B+6.2+h,0,ss(b,b+.23,t));
 show(G.crane,x,B+6.46+h+7*ss(b+.045,b+.78,t));
 view(u,[0,-5.3,10.31,15.15,7.57],[.42,.27,8.6,12.71,7.23],[1,5.17,3.9,15.66,5.45]);hit(t,b,0,B+6.2,.81)
 },
 end(t,S,E,c){
 const u=(t-S)/(E-S);sea(t,1,.17);stonework(()=>({}));show(G.trim,0,B);beacon(t,0,B+6.2,0);
 wave(t,c[1],4.14,-3.16);conf(t,S-.1);
 for(let i=0;i<6;i++){
 const a=(i-2.5)*.443;
 actor(i,2.56*sin(a),B,2.56*cos(a),-.37*a,i%2?'cheer':'dance',t,.79,'joy')}
 view(u,[0,3.62,4.91,17.8,4.68],[1,-4.21,5.96,18.57,4.53]);shake(t,c[1],.24)
 },
 gag(t,S,E,c){
 const u=(t-S)/(E-S),b=c[3],f=ss(c[2]-.38,b+.14,t),x=5.97*f,h=4.13*sin(f*PI)+(t<b+.14?0:land(t,b+.14,.42,.18));
 sea(t,1,.17);show(G.hill,5.97,B);
 stonework(j=>j<5?{}:{x,y:B+.31+.62*j-3.1*f+h});
 beacon(t,x,B+6.2-3.1*f+h,0);
 for(let i=0;i<4;i++)actor(i,4.51+i*.976,B,1.89,.45-i*.27,t<b?'point':i===1?'faint':'shrug',t,.94,t<b?'smile':'shock');
 view(u,[0,4.28,6.41,17.7,5.01],[.26,-1.29,5.23,17.53,5.37],[.47,5.89,7.44,24.32,5.23,4.14],[.63,7.16,5.37,14.84,4.56,5.82],[1,4.32,3.58,14.08,3.54,5.97]);hit(t,b+.14,5.97,B,1.09,.27)
 }
};
=====MIX=====
def seat(t,f=380,g=-8):
    put(sfx,thud(68,.32,.69),t,db(g))
    put(sfx,clank(f,.29,.4),t,db(g-3))
def breaker(t,g=-6):
    hiss(t-.74,t+.84,g-12,290,6900)
    boom(t,g-1)
    splash(t,g,True)
    splash(t+.26,g-6,False)
for i in range(3):
    t=.23+i*.59
    wh(t-.08,-12)
    seat(t,235+i*77)
    crunch(t,-13)
splash(.12,-10)
put(sfx,shimmer(),C['hook'][3],db(-11))
b=C['wave'][3]-.42
breaker(b)
for i in range(3):
    sprg(b+i*.19,-8,290+i*99)
    wh(b+i*.19,-10)
c=C['wood']
boom(c[1],-6)
rattle(c[1],c[3],-15,.087)
hiss(c[1],E['wood'],-14,300,5300)
boom(c[2]+.32,-3)
crunch(c[2]+.35,-8)
breaker(c[3],-4)
c=C['fire']
tick(c[2],680,-6)
glass(c[3]-.06,-8)
wh(c[3],-5)
hiss(c[3]-.1,E['fire'],-10,230,5200)
fizz(c[3],E['fire'],21,-14)
c=C['slide']
for i in range(8):seat(c[2]+.061*i,250+40*i,-12)
breaker(c[3])
rub(c[3],c[3]+.56,-9)
sad(c[3]+.49)
c=C['key']
wh(c[1],-10)
seat(c[2],580,-4)
for i in range(3):tick(c[3]+i*.29,320,-8)
c=C['tide']
water(S['tide'],c[2],-18)
for i in range(7):tick(c[1]+i*.34,1360,-16)
splash(c[3]+.14,-8,True)
c=C['rush']
for i in range(6):
    tick(c[1]-.43+.233*i,760,-8)
    crunch(c[1]-.42+.233*i,-16)
water(c[2]-.31,c[3]+.61,-12)
wh(c[3]-.31,-9)
splash(c[3]+.32,-7)
c=C['land']
for i in range(7):
    t=S['land']+.14+i*.24
    tick(t,870,-12)
    crunch(t,-12)
for i in range(10):seat(c[3]+(i-5)*.119,275+i*42,-10)
c=C['num']
for i in range(10):
    tick(c[1]-.43+i*.066,890+60*i,-12)
    t=c[2]+.078*i
    wh(t-.25,-16)
    seat(t,280+i*25,-11)
horn(c[3],-12,.52)
motor(c[3]-.27,E['num'],-11,68,160)
splash(c[3],-8,True)
c=C['place']
for i in range(10):
    t=c[2]-.58+i*.219
    wh(t-.21,-12)
    seat(t,331+44*i,-6)
    crunch(t,-15)
bell(c[3]+.58,1180,-11)
c=C['base']
boom(c[1],-5)
roll(c[1],c[2]+.24,-12)
wh(c[2],-9)
put(sfx,shimmer(),c[3]-.32,db(-11))
breaker(c[3]+.12,-8)
c=C['reveal']
water(S['reveal'],c[1]+.13,-23)
b=c[2]
wh(b-.08,-4)
boom(b,-2)
splash(b+.05,-7,True)
for i in range(10):seat(b+.048*i,270+51*i,-11)
put(sfx,shimmer(),b+.33,db(-5))
bell(b+.55,1310,-8)
c=C['light']
ratch(S['light'],c[2],17,-14)
seat(c[2],420,-4)
put(sfx,shimmer(),c[2]+.12,db(-7))
wh(c[3],-9)
cheer()
breaker(C['end'][1],-9)
for i in range(10):pop(C['end'][2]+i*.09,-18)
c=C['gag']
crunch(c[2]-.27,-9)
wh(c[2],-5)
seat(c[3]+.14,310,-4)
sprg(c[3]+.18,-5,159)
sad(c[3]+.53)
SEG=(('wave','key'),('tide','land'))
CUT=((C['reveal'][1]+.28,C['reveal'][2]-.09),(C['gag'][3]-.02,END))
=====END=====
