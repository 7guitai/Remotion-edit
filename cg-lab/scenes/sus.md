=====BUILD=====
export const cells=[];
for(let j=-6;j<=6;j++)for(let i=-6;i<=6;i++){
 const x=i+.5*j,y=j*.866025;if(Math.hypot(x,y)<5.35)cells.push([x,y])
}
cells.sort((a,b)=>Math.hypot(...a)-Math.hypot(...b));
function buildMac(scene){place(scene,'lawn');
 const red=phy(0xe53118,.32,'verm'),wine=phy(0x831d14,.45,'ox'),ink=phy(0x152337,.46,'navy'),yellow=phy(0xffb507,.29,'safety'),white=phy(0xfff6db,.34,'ivory'),windowM=metal(0x407798,.13,'glassS',''),steel=metal(0xebf4ff,.24,'brightS','outgoingLight+=vec3(.075,.10,.14);'),dark=metal(0x697689,.38,'deepS',''),wood=std('Planks012'),concrete=std('Rock030',{ns:.56,color:0xffffff}),lamp=glow(5,2.1,.3);
 const part=(p,m,g,x=0,y=0,z=0)=>{const a=mm(g,m,p);a.position.set(x,y,z);return a};
 const box=(p,m,w,h,d,x,y,z,r=0)=>part(p,m,r?ext(rr(w,h,r),d,Math.min(r*.35,d*.22)).translate(0,0,-d/2):bx(w,h,d),x,y,z);
 const wheel=(p,m,r,d,x,y,z,n=32)=>part(p,m,cyl(r,r,d,n).rotateX(Math.PI/2),x,y,z);
 const ball=(p,m,x,y,z,a,b,c)=>part(p,m,new THREE.SphereGeometry(1,32,20).scale(a,b,c),x,y,z);
 const line=(p,m,a,b,r)=>{const v=V(...a),w=V(...b),o=part(p,m,cyl(r,r,v.distanceTo(w),10));o.position.lerpVectors(v,w,.5);o.quaternion.setFromUnitVectors(V(0,1,0),w.sub(v).normalize());return o};
 const batch=(name,g,m,n)=>{const a=G[name]=new THREE.InstancedMesh(g,m,n);a.frustumCulled=false;a.receiveShadow=a.castShadow=true;scene.add(a);return a};
 concrete.color.setRGB(2.3,2.35,2.45);const both=[-1,1];
 // Wind chop, sky reflection and broken trails of sunlight
 const ocean=new THREE.ShaderMaterial({uniforms:{...U,norm:{value:tex('Rock030','NormalGL')},pier:{value:0}},vertexShader:`
 varying vec3 P;uniform float uT;
 void main(){P=(modelMatrix*vec4(position,1.)).xyz;
 P.y+=.055*sin(2.5*P.z+uT*2.7+sin(1.4*P.x))+.026*sin(4.*P.x+5.*P.z-uT*4.);
 gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`,
 fragmentShader:`varying vec3 P;uniform sampler2D norm;uniform float uT,uDusk,pier;
 void main(){
 vec2 p=P.xz,t=uT*vec2(.038,-.061);
 vec2 q=texture2D(norm,p*vec2(.14,.3)+t).xy+texture2D(norm,p.yx*.57-t).yx*.48-.74;
 vec3 n=normalize(vec3(q.x*.86,1.,q.y*.93+.085*cos(P.z*2.5+uT*2.7+sin(1.4*P.x))));
 vec3 v=normalize(cameraPosition-P),r=reflect(-v,n);
 float f=pow(1.-max(dot(n,v),0.),3.);
 vec3 col=mix(vec3(.006,.13,.27),vec3(.01,.55,.64),.44+q.x+.22*sin(p.x+p.y));
 col=mix(col,vec3(.47,.78,1.),f*.62);
 float a=length(vec2(abs(p.x)-2.52,max(abs(p.y)-1.2,0.)))+q.x*.4;
 col*=1.-pier*.6*(1.-smoothstep(.35,1.5,a));
 col+=pier*(1.-smoothstep(.43,.78,a))*smoothstep(-.13,.22,q.y);
 col*=mix(vec3(1.),vec3(.42,.43,.64),uDusk);
 float l=max(dot(r,normalize(vec3(.24,.64,-1.))),0.);
 col+=mix(vec3(1.),vec3(1.7,.58,.15),uDusk)*(pow(l,35.)*.42+pow(l,420.)*4.+smoothstep(.51,.66,q.y));
 gl_FragColor=vec4(col,1.);}`});
 G.ocean=mm(new THREE.PlaneGeometry(42,42,160,160).rotateX(-Math.PI/2),ocean,scene);G.ocean.castShadow=false;
 const tank=patch(new THREE.MeshStandardMaterial({color:0x18afd0,roughness:.2,transparent:true,opacity:.66,depthWrite:false}),{key:'deepSea',end:`
 float h=smoothstep(.67,4.,vWP.y);
 float ribbon=sin(4.*vWP.x+uT+sin(3.*vWP.y+uT*1.6));
 outgoingLight=mix(vec3(.002,.032,.105),vec3(.01,.46,.58),h)*(.88+.12*ribbon);
 outgoingLight+=vec3(.17,.63,.74)*causticWeb(vWP.xy*1.7,uT)*.27*h*h;
 diffuseColor.a=1.-h*.5;`});
 G.depth=mm(new THREE.PlaneGeometry(17,3.2),tank,scene);G.depth.castShadow=false;
 G.bottom=mm(boxUV(bx(17,.6,14),.32),soilMat(),scene);
 for(const s of both){
 const g=G['pier'+s]=grp(scene);
 for(const z of both){
 part(g,concrete,blockGeo(45,1.24,1.55,1.18,.09,.014),0,.775,z);
 box(g,dark,1.02,.16,1,0,1.58,z,.04);
 box(g,red,.48,5.68,.46,0,4.47,z,.045);
 for(const k of both)box(g,wine,.074,5.57,.49,k*.17,4.47,z);
 for(let i=0;i<5;i++){
 const y=1.78+1.31*i;box(g,red,.58,.17,.57,0,y,z,.026);
 for(const x of both)wheel(g,steel,.036,.04,.18*x,y,z+.295,6)}
 box(g,white,.52,.32,.5,0,6.74,z,.025);
 box(g,wine,.61,.16,.6,0,7.32,z,.025);
 wheel(g,dark,.225,.45,0,7.43,z);wheel(g,steel,.105,.49,0,7.43,z);
 ball(g,lamp,0,7.69,z,.076,.105,.076);
 }
 for(const y of [1.8,3.09,5.71,7.02]){box(g,red,.41,.24,2,0,y,0,.03);
 for(const k of both)line(g,wine,[0,y-.58,k],[0,y,k*.4],.088)}
 const cliff=G['cliff'+s]=grp(scene);
 for(let i=0;i<5;i++)part(cliff,std('Rock030'),blockGeo(i+18,3,4.6,1,.24,.12),.12*Math.sin(i*7),2,i-2);
 box(cliff,std('Ground054'),3,.18,5,0,4.33,0,.07);
 for(const z of both)box(cliff,wood,.21,1.36,.23,-s*1.35,4.93,z*.82,.04)
 }
 // Short spans and lifting tackle
 for(const [k,m,n] of [['rope',yellow,220],['stay',steel,200],['tie',ink,260],['hot',lamp,120],['bar',red,90]])batch(k,cyl(1,1,1,10),m,n);
 batch('board',boxUV(bx(.29,.15,1.83),.6),wood,20);
 batch('mesh',bx(1,1,1),steel,290);
 batch('mist',new THREE.IcosahedronGeometry(1,0),white,90);
 for(let i=-10;i<=10;i++){
 const d=G['road'+i]=grp(scene);
 box(d,ink,.494,.23,1.72,0,-.115,0,.022);
 box(d,white,.28,.012,.055,0,.006,0);
 for(const s of both){
 box(d,red,.495,.17,.1,0,-.14,s*.866);
 box(d,white,.49,.07,.08,0,.04,s*.81);
 box(d,dark,.04,.28,.04,0,.17,s*.81);
 box(d,steel,.502,.047,.045,0,.32,s*.81);
 wheel(d,yellow,.04,.06,0,-.14,s*.914,6)}
 }
 {const g=G.car=grp(scene);
 box(g,yellow,1.74,.46,.94,0,.48,0,.13);box(g,windowM,1.08,.56,.86,-.1,.83,0,.18);
 box(g,yellow,.88,.08,.88,-.1,1.105,0,.036);box(g,yellow,.072,.5,.885,-.19,.83,0);
 for(const s of both){for(const z of both){wheel(g,ink,.247,.18,s*.55,.25,z*.46);wheel(g,steel,.136,.192,s*.55,.25,z*.47)}
 box(g,lamp,.06,.14,.2,.87,.54,s*.3,.03)}}
 {const g=G.heli=grp(scene);
 ball(g,yellow,0,0,0,1,.66,.61);ball(g,windowM,.32,.11,0,.78,.553,.59);
 box(g,red,0.9,.22,.57,-.17,.64,0,.09);
 line(g,yellow,[-.68,.06,0],[-2.22,.44,0],.127);
 box(g,red,.27,.84,.11,-2.15,.54,0,.065).rotation.z=.28;
 for(const s of both){line(g,ink,[-.78,-.88,s*.45],[.94,-.88,s*.45],.046);
 for(const x of both)line(g,dark,[x*.43,-.36,s*.31],[x*.43,-.88,s*.45],.042);
 ball(g,lamp,-.5,.03,s*.53,.072,.075,.075)}
 line(g,steel,[0,.65,0],[0,1,0],.066);
 G.rotor=grp(g);G.rotor.position.y=1;G.tail=grp(g);G.tail.position.set(-2.16,.54,.125);
 for(const a of [0,1.571]){box(G.rotor,ink,4.2,.05,.135,0,0,0).rotation.y=a;box(G.tail,white,.87,.085,.043,0,0,0).rotation.z=a}}
 {const g=G.winch=grp(scene);
 wheel(g,dark,1.1,1,0,0,0);
 const rack=G.frameW=grp(scene);
 box(rack,concrete,2.85,.36,2.1,0,.18,0,.064);
 box(rack,ink,2.34,.18,1.8,0,.42,0,.055);
 for(const s of both){
 box(rack,red,.29,2.52,.4,.64*s,1.6,-.79,.033).rotation.z=s*.36;
 wheel(rack,steel,.084,.071,.91*s,.44,.9,6)}
 wheel(rack,dark,.41,.73,0,2.83,-.74);
 for(const z of both)wheel(g,yellow,1.34,.15,0,0,z*.55);
 wheel(g,ink,.96,.06,0,0,.65);wheel(g,steel,.43,.16,0,0,.7);
 for(let i=0;i<8;i++){const a=i*.7854;box(g,yellow,.14,.65,.07,.7*Math.sin(a),.7*Math.cos(a),.7,.023).rotation.z=-a;wheel(g,dark,.066,.07,.31*Math.sin(a),.31*Math.cos(a),.8,6)}
 G.knot=grp(scene);for(let i=-2;i<=2;i++)part(G.knot,i<0?red:yellow,new THREE.TorusGeometry(.225,.091,10,28).rotateY(1.57).rotateZ(.24),i*.135,0,0)}

 // Cold drawn wire with chamfered cut ends
 const wire=lathe([[.51,-1],[.51,-.002],[.46,0],[0,0]],16).rotateX(Math.PI/2);
 const zipped=G.zipped=mm(new THREE.BufferGeometry(),steel,scene);
 const ix=[],N=cells.length*25*9;
 for(let i=0;i<cells.length;i++)for(let j=0;j<24;j++)for(let k=0;k<8;k++){
 const a=(i*25+j)*9+k;ix.push(a,a+1,a+9,a+1,a+10,a+9)}
 zipped.geometry.setIndex(ix);for(const attr of ['position','normal'])zipped.geometry.setAttribute(attr,new THREE.BufferAttribute(new Float32Array(N*3),3));
 const wires=batch('wires',wire,steel,cells.length);
 cells.forEach(([x,y],i)=>{const f=.66+.34*(.5+.5*Math.sin(i*27));wires.setColorAt(i,new THREE.Color(f,f,f))});
 for(let i=0;i<10;i++){
 const g=G['jaw'+i]=grp(scene);
 const sec=(m,a,b,z,d)=>{const sh=new THREE.Shape();sh.absarc(0,0,b,1.268,1.874,false);sh.absarc(0,0,a,1.874,1.268,true);sh.closePath();part(g,m,ext(sh,d,.016),0,0,z)};
 sec(dark,1.86,2.34,-1.5,1.32);sec(yellow,2.34,2.95,-1.4,1.16);
 sec(steel,1.845,1.97,-1.52,1.36);
 box(g,ink,.5,1.36,.53,0,3.57,-.87,.08);
 for(const s of both){wheel(g,ink,.125,.07,s*.44,2.57,-.2);wheel(g,steel,.088,.11,s*.44,2.57,-.17,6)}
 box(g,lamp,.32,.065,.06,0,2.63,-.19)
 }
 G.cuff=grp(scene);
 part(G.cuff,steel,lathe([[1.78,-2],[1.91,-2],[1.91,0],[1.88,.03],[1.78,.03]],80).rotateX(Math.PI/2));
 for(const z of [-.3,-1.76])part(G.cuff,yellow,new THREE.TorusGeometry(1.92,.062,10,64),0,0,z);
 const cable=G.cable=grp(scene);
 for(const [x,y] of cells)part(cable,steel,wire,x*.316,y*.316,0).scale.set(.316,.316,10);
 for(const z of [-.27,-4.6,-8.9]){wheel(cable,dark,1.858,.47,0,0,z,64);wheel(cable,yellow,1.87,.12,0,0,z,64)}
 const scale=G.measure=grp(scene);
 box(scale,yellow,.08,3.65,.09,0,0,0);
 for(const s of both)box(scale,yellow,.76,.087,.09,-.24,s*1.82,0);
 const label=new THREE.MeshBasicMaterial({map:paint(384,160,(g,w,h)=>{g.fillStyle='#ffbc00';g.fillRect(0,0,w,h);g.fillStyle='#111827';g.font='bold 128px Arial';g.textAlign='center';g.fillText('1 m',w/2,125)})});
 part(scale,label,new THREE.PlaneGeometry(1.74,.725),0,0,.1);
 const hook=G.hoist=grp(scene);box(hook,yellow,1.2,.98,.61,0,0,0,.14);
 wheel(hook,dark,.38,.68,0,0,0);wheel(hook,steel,.22,.77,0,0,0,6);
 for(const s of both)line(hook,ink,[s*.31,.34,0],[s*.31,9,0],.046);
 const bob=G.reel=grp(scene);wheel(bob,dark,.33,1.97,0,0,0);
 for(const s of both){wheel(bob,yellow,.41,.1,0,0,s);wheel(bob,steel,.17,.16,0,0,s,6)}
 G.flash=new THREE.PointLight(0xff9d35,60,8);scene.add(G.flash);
 G.rim=new THREE.DirectionalLight(0xffb467,3);scene.add(G.rim);
 // Batch rigid shapes that move together.
 for(const g of [G.cable,G['pier-1'],G.pier1,...Array.from({length:10},(_,i)=>G['jaw'+i])]){
 const bins=new Map();
 for(const m of [...g.children]){
 if(!bins.has(m.material))bins.set(m.material,[]);
 m.updateMatrix();const geometry=m.geometry.index?m.geometry.toNonIndexed():m.geometry.clone();
 bins.get(m.material).push(geometry.applyMatrix4(m.matrix));g.remove(m)
 }
 bins.forEach((list,m)=>mm(mergeGeometries(list),m,g))
 }
}
=====MAIN=====
// Cull off-camera background instances without changing the layout.
const landscape=scene.children.filter(m=>m.isInstancedMesh&&!Object.values(G).includes(m)).map(m=>{
 const a=m.instanceMatrix.array.slice(),c=m.instanceColor?.array.slice();
 m.geometry.computeBoundingSphere();
 const spheres=seqStatic(m.count,i=>m.geometry.boundingSphere.clone().applyMatrix4(new THREE.Matrix4().fromArray(a,i*16)));
 return {m,a,c,spheres}
});
function seqStatic(n,fn){return Array.from({length:n},(_,i)=>fn(i))}
const shadowSize=w<400?768:w<800?1536:3072;
scene.userData.L.shadow.mapSize.set(shadowSize,shadowSize);
function trim(){
 cam.updateMatrixWorld();
 const fr=new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse));
 for(const {m,a,c,spheres} of landscape){
 let j=0;spheres.forEach((s,i)=>{
 if(!fr.intersectsSphere(s))return;
 m.instanceMatrix.array.set(a.subarray(i*16,i*16+16),j*16);
 if(c)m.instanceColor.array.set(c.subarray(i*3,i*3+3),j*3);j++});
 m.count=j;m.instanceMatrix.needsUpdate=true;if(c)m.instanceColor.needsUpdate=true
 }}
const sides=[-1,1],{sin,cos,PI,abs,sqrt}=Math;
const view=(u,...keys)=>{CK.k=0;camera(u,keys.map(([a,x,y,z,h,w=0,d=0,f=45])=>[a,[abs(x)<1.75?2*x:x,y,z],[w,h,d],f]));trim()};
const lines=(k,L)=>inst(G[k],L.length,(o,i)=>{const [a,b,r]=L[i];rod(o,a,b,r)});
const seq=(n,f)=>Array.from({length:n},(_,i)=>f(i));
function surf(y=1,piers=0,z=0){show(G.ocean,0,y,z);G.ocean.material.uniforms.pier.value=piers}
function dusk(d){U.uDusk.value=d;show(G.rim,4,3,-5);G.rim.intensity=3.4*d}
function flare(x,y,z,p){show(G.flash,x,y,z);G.flash.intensity=p}
function dust(t,b,x,y,z,n=48){
 for(let i=0;i<n;i++){const u=t-b-rv(i)*.12;if(u<0||u>.84)continue;
 const a=i*2.4,r=.28+u*(1+rv(i+30)*3);
 gl(x+r*cos(a),y+u*(.3+rv(i+100)*2),z+r*sin(a),.23+u*.95,.32*(1-u/.84),[.76,.59,.43])}}
function spray(t,b,x,y,z){
 const u=t-b;if(u<0||u>1.25)return;
 inst(G.mist,90,(o,i)=>{const f=u-rv(i)*.14,a=i*2.4,r=.35+f*(.6+rv(i+50)*2.4),v=2+rv(i+80)*6,h=f*(v-7*f);if(f<0||h<0)return false;
 o.position.set(x+r*cos(a),y+h,z+r*sin(a));const w=(.05+.14*rv(i+17))*(1-f*.78);o.scale.set(w,w*(1+abs(v-14*f)*.42),w);o.rotation.z=-.4*cos(a)});
 burst(t,b,x,y,z,80,100,{sp:6,up:6,life:1,c:[.74,1.6,2],floor:y})
}
const arc=x=>abs(x)<2.52?5.98+.25*x*x:7.565-(abs(x)-2.52)*1.23;
function towers(y=0){surf(1+y,1);for(const s of sides)show(G['pier'+s],s*2.52,y,0)}
function bridge(t,p=1,count=11,wind=0,when=-10){
 const steel=[],hangers=[];
 for(const s of sides){
 const P=x=>V(x,arc(x),s);for(let i=-24;i<24;i++)if((i+24)/48<p)steel.push([P(i*.21),P((i+1)*.21),.096])
 }
 for(let i=-10;i<=10;i++){const x=i*.5,j=abs(i),w=wind*cos(x*.61),b=when+j*.124,f=ss(b-.44,b,t),h=3.92+.55*w-3.7*(1-f)+.13*sin(21*(t-b))*Math.exp(-7*Math.max(0,t-b))*f;
 if(j>count||f<=0)continue;
 const d=show(G['road'+i],x,h,w*.72);d.rotation.set(.41*w,0,-wind*.33*sin(.61*x));
 for(const s of sides){const top=V(x,arc(x),s),base=V(0,-.11,s*.89).applyQuaternion(d.quaternion).add(d.position);
 hangers.push([top,base,.032]);if(t>b&&t<b+.3)spark(t,b,x,h,s,6,33+j,{life:.28,sp:2,up:2})}
 }
 lines('stay',steel);lines('tie',hangers)
}
function valley(t,S,E,c,sag){
 const u=(t-S)/(E-S),b=c[3]-.21,q=sag?ss(c[2]-.29,b,t):0,breakT=sag?Math.max(0,t-b):0,
 p=sag?1:ss(c[1]-.26,c[2],t),r=sag?1:ss(c[2]-.32,c[3]+.03,t);
 surf(1.05);
 for(const s of sides){show(G['cliff'+s],s*4.15,0,0);
 put(s<0?1:3,V(s*2.93,4.44,1.27),-s*.96,q>.15?'panic':r==1?'cheer':'pull',t,{s:.87,face:q>.15?'shock':'joy'})}
 const pos=(x,z,h=0)=>{const k=1-abs(x)/2.8,a=Math.min(1.46,breakT*4.7),l=2.8*k;
 return V(x+Math.sign(x||.01)*l*(1-cos(a)),4.51+h-.7*(1-(x/2.8)**2)-1.17*q*k-l*sin(a),z)};
 const L=[];
 inst(G.board,20,(o,i)=>{if((i+.5)/20>r)return false;const x=(i-9.5)*.28;
 o.position.copy(pos(x,0));o.rotation.z=Math.atan(.178*x+.42*q*Math.sign(x))+Math.sign(x)*Math.min(1.46,breakT*4.7);
 if(!sag)o.rotation.x=(1-ss(i/20,i/20+.19,r))*1.45});
 for(const z of [-.81,.81])for(let i=-10;i<10;i++){if((i+10)/20>=p)continue;
 const x=i*.28+.00001*Math.sign(i+.5);
 for(const h of [0,.93])L.push([pos(x,z,h),pos(x+.28,z,h),.048]);
 if(i%2==0)L.push([pos(x,z),pos(x,z,.93),.034])}
 lines('rope',L);
 if(sag){const x=-3.9*(1-ss(S-.16,c[2],t)),y=(breakT>0?2.64:pos(Math.max(-2.8,x),0).y)+.092-16*breakT**2;
 show(G.car,x,y,0,1.13).rotation.z=-.2*ss(-2.7,-1.6,x)*(1-q)-breakT*2.45;
 spray(t,b+.31,0,1.05,0);spark(t,b,0,2.8,.8,40);
 view(u,[0,3.6,7,17,4],[.52,0,5.7,16.3,3.8],[1,-.8,4.1,16.85,2.2]);shake(t,b+.31,.19)}
 else{spark(t,c[3],0,4.4,.8,70);view(u,[0,-3.5,8,17,3.8],[1,1.4,5,16.9,3.88])}
}
const SH={
 hook(...a){valley(...a,false)},sag(...a){valley(...a,true)},
 tower(t,S,E,c){
 const u=(t-S)/(E-S);surf(1,1);
 for(const s of sides){const b=c[2]-.25+s*.23,y=land(t,b,4.6,1.23)*.76;
 show(G['pier'+s],s*2.52,y,0).rotation.z=s*.034*y;dust(t,b,s*2.52,1.37,1);spark(t,b,s*2.52,1.55,1,38)}
 spray(t,c[2]-.02,2.52,1,0);
 bridge(t,ss(c[2],c[3]+.21,t),10,0,c[3]-.12);
 view(u,[0,4.7,9,16,6.4],[.6,1.2,4,15.65,4.35],[1,-4,5.8,15,4.1]);shake(t,c[2]-.02,.24)},
 thick(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[1]-.14,c[2]+.23,t),r=.23+.81*k;
 show(G.cable,-.55,3.85,1,r*swing(t,c[2]+.23)).rotation.set(.055,.25-.76*u,.25*sin(t*2));
 if(k>.4)show(G.measure,1.78,3.88,1.48,k*swing(t,c[2]));
 put(1,V(-1.7,FY,2),.6,'point',t,{s:1.27});put(2,V(1.68,FY,2),-.5,k>.7?'panic':'direct',t,{s:1.15,face:'shock'});
 spark(t,c[2]+.2,0,4,1.2,70);view(u,[0,1.6,6,13.5,2.9],[1,-1.45,4.1,14.5,2.84])},
 heavy(t,S,E,c){
 const u=(t-S)/(E-S),b=c[1],h=.046*ss(S,b,t)*(1-ss(b-.08,b,t)),L=[];
 show(G.cable,0,1.62+h,2,.73).rotation.z=.025*sin(t*25);
 for(let i=0;i<6;i++){const s=i%2?1:-1,z=1.37-Math.floor(i/2)*2.31;
 const effort=ss(S,b,t)+.23*sin(t*14+i*.61),slip=ss(c[3]-.18,c[3]+.17,t);
 const a=put(i,V(s*(2.01+.26*effort+.15*slip),FY,z),-s*1.25,slip>.7?'faint':t<b-.3?'crank':'tug',t,{s:1.16,face:slip>.5?'shock':'sad'});
 a.o.rotation.z=-s*(.06*effort+.25*slip);
 for(const k of sides){
 const grip=handPos(i,k).lerp(V(s*2.06,.32,z+.2*k),slip);
 L.push([V(s*1.19,1.37+h,z+.13*k),grip,.047])}
 if(t>b)for(let j=0;j<4;j++){const f=(t*2+rv(i*7+j))%1;
 gl(s*(2.44+.36*f),2.13+.5*sin(f*PI),z+.25*j,.067,1-f,CY)}}
 lines('rope',L);dust(t,b,0,FY,1.7,95);spark(t,b,0,.45,2,42);
 view(u,[0,-.65,6.5,15.3,1.18],[1,1.55,9.3,15.5,.91,0,-.9]);shake(t,b,.28)},
 sea(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(S,c[1]+.5,t),b=c[3],f=ss(c[2]-.35,b,t),d=Math.max(0,t-b),L=[];
 towers(3);show(G.ocean,0,4,-18.8);show(G.depth,0,2.38,2.2);show(G.bottom,0,.55,-4.8);
 for(const s of sides){for(let i=0;i<5;i++){const y=5.18-i*.72*f-d*d*6;
 L.push([V(.76*s,y,0),V(.76*s,y-.72*f,0),.077],[V(.76*s,y,0),V(-.76*s,y-.72*f,0),.043])}
 bub(t,s*.94,1,4,1,13,.35,s+5)}
 for(const s of sides)L.push([V(.76*s,5.18-d*d*6,0),V(.76*s,3.97,0),.085]);lines('bar',L);show(G.road0,0,5.27-d*d*6,0).scale.x=4.4;
 if(d>0)cross(0,3.65,2.45,1.13*ss(0,.16,d));spray(t,b+.45,0,4,0);
 view(u,[0,1.5,10,15.8,5.2],[.58,0,4,13,3.75],[1,-1.3,3.2,12,3.25])},
 heli(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[1]-.36,c[3]+.63,t),x=-2.4+5.3*k,y=8.72+1.1*sin(k*PI)+.12*sin(t*8),L=[];
 towers();show(G.heli,x,y,1,.79).rotation.z=-.21*sin(2*PI*k);
 G.rotor.rotation.y=t*49;G.tail.rotation.z=t*53;
 const P=a=>V(lerp(-2.52,x,a),lerp(7.54,y-.68,a)-sin(a*PI)*(1.7-.81*k),1);
 for(let i=0;i<36;i++)L.push([P(i/36),P((i+1)/36),.038]);lines('rope',L);
 spark(t,c[3]+.54,2.52,7.51,1,50);
 view(u,[0,-3.5,9,12.8,7.5,-2.28],[.5,0,8,16,6.65],[1,3.55,9.3,15.2,7.13,.56])},

 swap(t,S,E,c){
 const u=(t-S)/(E-S),b=c[1]+.32,k=ss(c[2]-.31,E,t),x=-.67+3.03*k,y=4.21,f=ss(c[1]-.44,b,t);
 show(G.frameW,2.27,FY,0);show(G.winch,2.27,3.1,0).rotation.z=-k*6;
 show(G.knot,x,y,0,.03+f).rotation.x=5*k;
 const L=[],R=[];
 for(let i=0;i<115;i++){
 const a=i*.08+3.25*k-9.53;
 if(a>x)continue;
 const P=a=>V(a,y+.024*sin(a*10-32.5*k)+.63*(1-f),.024*cos(a*10-32.5*k));
 R.push([P(a),P(a+.1),.157])}
 if(x<2.27)L.push([V(x,y,0),V(2.27,y,0),.052]);
 lines('rope',L);lines('bar',R);spark(t,b,x,y,0,40);
 put(1,V(1.27,FY,1.5),-.4,'crank',t,{s:1.4});put(3,V(-1.74,FY,1),.55,k?'pull':'point',t,{s:1.52});
 view(u,[0,-.7,5,13.7,2.9,.47],[1,1.3,6,14.5,2.88,.6])},
 grow(t,S,E,c){
 const u=(t-S)/(E-S),L=[],B=[S+.47,c[1],c[2],c[3]+.18];let r=.076;
 for(const b of B){r*=1+ss(b-.24,b,t)*.89;spark(t,b,0,3.6,r,30,80,{life:.34})}
 for(let j=0;j<6;j++){const P=i=>{const a=i*.31+j*PI/3-t*6,x=(i-17)*.34;return V(x,3.65+.048*x*x+r*.67*sin(a),r*.67*cos(a))};
 for(let i=0;i<34;i++)L.push([P(i-.075),P(i+1.075),r*.38])}
 lines('rope',L);put(1,V(-1.68,FY,1.4),.68,'crank',t,{s:1.43});put(3,V(1.67,FY,1.4),-.59,t>c[3]?'panic':'pull',t,{s:1.43,face:'shock'});
 view(u,[0,3.6,6,13,2.82],[1,-1.55,4,13.5,2.7])},
 walk(t,S,E,c){
 const u=(t-S)/(E-S),f=ss(S-.22,c[2]+.39,t),z=-6+12*f,h=-6.36+8.9*ss(S+.12,E+.35,t),A=[],R=[],M=[];
 surf(1);dusk(.42);
 const Y=a=>5+.046*a*a+.09*sin(t*5+a)*cos(a*.22)-.36*Math.exp(-((a-h)**2)*.56);
 for(const s of sides){
 show(G['pier'+s],0,0,s*7.2).rotation.y=PI/2;
 for(let i=-24;i<24;i++){const a=i*.3;for(const y of [0,1.12])A.push([V(s,Y(a)+y,a),V(s,Y(a+.3)+y,a+.3),.049])}
 for(let i=-10;i<=10;i++){const a=i*.66;R.push([V(s,Y(a),a),V(s,Y(a)+1.12,a),.026])}}
 for(let i=-36;i<36;i++){const a=i*.2;if(a>z)break;M.push([V(-1,Y(a),a),V(1,Y(a),a),.037])}
 for(let i=-5;i<=5;i++)for(let j=-9;j<9;j++){const a=j*.8;if(a>=z)break;const b=Math.min(z,a+.8);M.push([V(i*.18,Y(a),a),V(i*.18,Y(b),b),.022])}
 lines('rope',A);lines('tie',R);lines('mesh',M);
 show(G.reel,0,Y(z)+.33,z).rotation.set(0,PI/2,-z*3,'YXZ');
 put(1,V(0,Y(h)+.035,h),.1,'walk',t,{s:1.14,rate:1.44});
 spark(t,c[2]+.39,0,6.9,6,40);
 view(u,[0,6.4,10.5,4,5.97,0,-4.6],[.55,4.3,8.4,7,5.44,0,-.8],[1,1.59,7.52,6.14,6.23,0,1.47])},
 wire(t,S,E,c){
 const u=(t-S)/(E-S),k=ss(c[1]-.19,c[3]+.51,t);
 surf();dusk(.68);show(G['pier-1'],0,0,-9,1.16).rotation.y=PI/2;
 inst(G.wires,BB.cells.length,(o,i)=>{
 const [x,y]=BB.cells[i],a=clamp((k*1.64-.95*rv(i+70))/.67+(i==0?1:0)),z=-9+17*a;
 if(a<=0)return false;
 const r=.18+.12*(1-a),v=sin(PI*a);
 o.position.set(x*r+v*1.4*sin(i*9),5.66+y*r+v*2*cos(i*7),z);
 o.rotation.x=.31*(a-.88)-.26*v*sin(i);o.scale.set(.146,.146,18);
 if(a<1)gl(o.position.x,o.position.y,z+.02,.075,.9,GOLD)
 });
 const L=[];for(let i=0;i<42;i++){const a=i*.4-9;L.push([V(-1,8.55-.17*(a+9),a),V(-1,8.55-.17*(a+9.4),a+.4),.05])}lines('rope',L);
 const z=-8+16*k;show(G.reel,-.99,8.24-.17*(z+9),z,.57).rotation.set(0,PI/2,k*35,'YXZ');
 flare(1,7,z,34);view(u,[0,-3.6,8.5,6,6.69,0,-5.25],[.64,1.1,6.3,12,5.93,0,1],[1,3.6,7,13.8,5.6,0,6])},
 squeeze(t,S,E,c){
 const u=(t-S)/(E-S),b=c[2],k=ss(c[1]-.09,b,t),q=ss(b,c[3],t);
 surf();dusk(.91);
 inst(G.wires,BB.cells.length,(o,i)=>{
 const [x,y]=BB.cells[i],r=.316+.196*(1-k),v=(1-k)*.16;
 o.position.set(x*r+v*sin(i+t*5),4.6+y*r+v*cos(i+t*5),1+v*4*sin(i*5+t));o.scale.set(.316,.316,16)});
 for(let i=0;i<10;i++){const a=i*PI/5+.21*(1-k),r=1.47*(1-k)+1.8*q;
 show(G['jaw'+i],-sin(a)*r,4.6+cos(a)*r,1).rotation.z=a}
 show(G.cuff,0,4.6,-4+4.98*q);
 flare(-2,6,2,28+115*Math.exp(-abs(t-b)*12));
 for(let i=0;i<8;i++)spark(t,b,1.86*sin(i*.785),4.6+1.86*cos(i*.785),1,16,120+i,{life:.46,sp:5,up:2});
 view(u,[0,4.1,6.3,14,4.43],[.51,.15,4.63,13.65,4.58],[1,-4,5.5,11.1,4.5]);shake(t,b,.22)},
 reveal(t,S,E,c){
 const b=c[2],v=t-b;
 if(v<-.35){
 const u=(t-S)/(b-.35-S),y=2.115+.043*sin(u*PI);
 show(G.cable,0,y,2);show(G.hoist,0,6.25+.5*u,0);
 lines('rope',sides.map(s=>[V(s*.32,6+.5*u,0),V(s*1.74,y+.34,0),.091]));
 if(t>c[1]-.18)cross(0,3.61,2.47,2.08*ss(c[1]-.18,c[1]+.06,t));dust(t,c[1],0,.5,1);
 view(u,[0,5.2,5.7,14.8,2.96],[1,1,3.6,15,2.82]);return}
 const u=(v+.35)/(E-b+.35),k=ss(-.35,.08,v),q=ss(.04,1.19,v);
 dusk(.98-.68*q);surf();for(const s of sides)show(G['pier'+s],0,0,s*8,1.09).rotation.y=PI/2;
 // A compression wave runs from the middle to both saddles.
 const {position:P,normal:N}=show(G.zipped,0,0,0).geometry.attributes;
 const Y=z=>5.13+.049*z*z;
 for(let j=0;j<=24;j++){
 const z=(j-12)*2/3,lag=abs(z)*.056,loose=1-ss(-.34+lag,.018+lag,v),slope=.098*z;
 const radius=.034+loose*.49*(1-(z/8)**2),angle=loose*1.27+z*.075;
 BB.cells.forEach(([x,y],i)=>{
 const X=1.09+radius*(cos(angle)*x-sin(angle)*y),H=Y(z)+radius*(sin(angle)*x+cos(angle)*y)+.17*sin(22*v-j*.8)*Math.exp(-4*Math.max(0,v))*sin(j*PI/24);
 for(let l=0;l<=8;l++){const a=l*PI/4,id=(i*25+j)*9+l,dx=cos(a),dy=sin(a);
 P.setXYZ(id,X+.0175*dx,H+.0175*dy,z);N.setXYZ(id,dx,dy,-dy*slope)}
 })
 }
 P.needsUpdate=N.needsUpdate=true;
 const L=[];
 for(let i=-20;i<20;i++){
 const F=j=>V(-1.09,Y(j*.4),j*.4);
 L.push([F(i),F(i+1),.19])}
 lines('stay',L);
 for(const s of sides){
 const z=s*clamp(v/.5)*7.88;
 if(v>0&&v<.5)for(let i=0;i<55;i++)gl(1.09+.34*cos(i),Y(z)+.34*sin(i),z-s*rv(i),.09,.95,GOLD)
 }
 show(G.cuff,1.09,Y(0),.12,.117);
 flare(1,6,2,100*(1-q));spark(t,b,1,5.27,.35,80,900,{sp:9,up:5,life:.65});
 view(u,[0,3.7,5.7,5.3,5.4,1.09],[.22,3.6,5.46,2.4,5.18,1.09],[.49,6.4,4.25,-1,5.1,.4],[1,13.8,10.3,-16,4.32,0,1.3,48]);shake(t,b,.14)},
 deck(t,S,E,c){
 const u=(t-S)/(E-S);towers();bridge(t,1,10,0,c[2]);
 view(u,[0,-5.2,4.6,15,4.76],[.56,-1.2,3.5,14.65,4.19],[1,5,8.5,14,4.16]);shake(t,c[2],.12)},
 end(t,S,E,c){
 const u=(t-S)/(E-S);towers();bridge(t);conf(t,S-.1);
 for(let i=0;i<6;i++)put(i,V((i-2.5)*.76,3.93,.26+.12*(i%2)),.2*sin(t+i),i%2?'cheer':'dance',t,{s:.77,face:'joy'});
 for(const s of sides)spark(t,c[2],s*2.5,7.5,1,35,133+s);
 view(u,[0,1.1,4.4,14.1,5.1],[1,-3.55,6,16,4.62])},
 gag(t,S,E,c){
 const u=(t-S)/(E-S),w=ss(c[1]-.12,c[2],t)*sin((t-c[2])*8+1.52);
 towers();bridge(t,1,10,w);
 for(const s of sides){const a=w*cos(.61),x=s,y=3.92+.55*a;
 put(s<0?1:2,V(x,y,a*.72),-.24*s,t<c[1]?'akimbo':'panic',t,{s:.94,face:t<c[1]?'smile':'shock'}).o.rotation.z=-a*.38}
 for(let i=0;i<10;i++)for(let j=0;j<10;j++){
 const x=(t*11+rv(i)*10)%10-5-j*.089;
 gl(x,3+rv(i+50)*4+.12*sin(2*x+t*8),1.65,.045,.09+j*.035,[1.7,2,2.3])}
 view(u,[0,-1.5,4.9,12,4.81],[1,1.15,3.76,11,4.68]);shake(t,c[2],.16)}
};
=====MIX=====
c=C['hook']
wh(c[1],-6)
for i in range(10):put(sfx,wood(180+12*i),c[2]-.26+i*.09,db(-10))
put(sfx,shimmer(),c[3],db(-7))
c=C['sag']
motor(S['sag'],c[2],-13,69,155)
horn(c[1],-12,.36)
sprg(c[2],-6,270)
crunch(c[3]-.21,-5)
splash(c[3]+.10,-3,True)
c=C['tower']
for b in (c[2]-.48,c[2]-.02):
    wh(b-.31,-8)
    boom(b,-3)
    splash(b,-10,True)
    put(sfx,clank(320,.56),b,db(-7))
ratch(c[3]-.15,E['tower'],16,-10)
c=C['thick']
wh(c[1],-10)
press(c[1],c[2]+.23,-12)
boom(c[2]+.23,-5)
bell(c[3],1080,-8)
c=C['heavy']
boom(c[1],-2)
put(sfx,clank(165,.75),c[1],db(-6))
rattle(c[1],c[3],-15,.13)
sprg(c[3]+.26,-7,190)
c=C['sea']
water(S['sea'],E['sea'],-21)
bubs(c[1],E['sea'],-14,17)
ratch(c[2]-.3,c[3],9,-9)
crunch(c[3],-6)
splash(c[3]+.45,-4,True)
c=C['heli']
motor(S['heli'],E['heli'],-15,98,72)
for i in range(32):wh(S['heli']+.11*i,-23,i%4)
tick(c[3]+.54,980,-5)
c=C['swap']
wh(c[1],-10)
pop(c[1]+.32,-4)
motor(c[2]-.32,E['swap'],-13,75,140)
ratch(c[2]-.32,E['swap'],19,-10)
c=C['grow']
roll(S['grow'],E['grow'],-15)
for i,b in enumerate((S['grow']+.47,c[1],c[2],c[3]+.18)):
    wh(b-.14,-10)
    put(sfx,thud(190-36*i,.36,.35),b,db(-6))
    tick(b,900-130*i,-8)
c=C['walk']
hiss(S['walk'],E['wire'],-24,320,3300)
ratch(S['walk'],c[2]+.39,28,-13)
roll(c[1],c[2]+.39,-13)
put(sfx,clank(520,.6),c[2]+.39,db(-6))
for i in range(9):put(sfx,wood(180),c[1]+.28*i,db(-9))
c=C['wire']
motor(c[1]-.2,c[3]+.5,-16,88,320)
for i in range(24):
    b=c[1]+.086*i
    wh(b,-18,i%4)
    tick(b+.16,960+37*i,-18)
c=C['squeeze']
press(c[1]-.11,c[2],-9)
hiss(c[1],c[2],-14)
boom(c[2],-2)
put(sfx,clank(370,.82),c[2],db(-4))
ratch(c[2]+.12,c[3],9,-12)
tick(c[3],670,-5)
c=C['reveal']
rattle(S['reveal'],c[1],-17,.12)
sprg(c[1],-8,160)
b=c[2]
wh(b-.08,-4)
boom(b,-2)
put(sfx,clank(440,.74),b,db(-5))
put(sfx,shimmer(),b+.06,db(-7))
hiss(b+.12,E['reveal'],-16,260,4100)
c=C['deck']
wh(c[1],-11)
for i in range(11):
    b=c[2]+.124*i
    wh(b-.17,-17)
    tick(b,360+33*i,-7)
    put(sfx,thud(88,.26,.3),b,db(-10))
cheer()
for i in range(12):pop(C['end'][1]+i*.105,-16)
c=C['gag']
hiss(c[1]-.14,END,-10,190,1800)
for i in range(4):sprg(c[2]+.37*i,-8,170+40*(i%2))
SEG=(('sag','tower'),('heavy','heli'))
CUT=((C['reveal'][1]+.23,C['reveal'][2]-.1),(C['gag'][2]-.06,END))
=====END=====
