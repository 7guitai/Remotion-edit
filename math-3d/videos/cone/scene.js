import {THREE as T,V,clamp,ss,lerp,rv,put,reg,mesh,mat,glass,rbox,look,cam,sun,floor,fonts,tx,button,run,A,P,INK,RED,BLU,WH,ICE,pop} from '/core.js';
import {rod} from '/props.js';
await fonts('円すいはなんで割る？杯目ぴったり底面積×高さ同じ立方体つの頂点向かいへ四角すき間なし横にずらす輪切り広さ半分長どこでも体積アイスコーン中身等分次リミット近づく÷＝→');
const {sin,cos,PI,sqrt}=Math,arr=(n,f)=>Array.from({length:n},(_,i)=>f(i)),group=()=>reg(new T.Group());
const red=mat(RED),ink=mat(INK),blue=mat(BLU),white=mat(WH),wet=mat(BLU,{roughness:.14,clearcoat:1,emissive:BLU,emissiveIntensity:.18});
const ring=(p,r,y,m,d=.025)=>{const a=mesh(new T.TorusGeometry(r,d,10,80),m,p);a.rotation.x=PI/2;a.position.y=y;return a};
const cyl=(p,r,s,h,m,open=false)=>mesh(new T.CylinderGeometry(r,s,h,80,1,open),m,p);
const ball=(p,r,m)=>mesh(new T.SphereGeometry(r,24,16),m,p);
const title=(s,b,c=RED)=>{tx(s,540,b?285:390,158);if(b)tx(b,540,520,170,c)};
const third=[['円柱',INK],[' ÷ 3',RED]];
// 注ぎ口を支点に傾ける。水面は常に水平、残量は相似な斜円すいの体積比。
const jar=group(),cup=group(),liquid=cyl(jar,.99,.99,1,wet),stream=cyl(jar,1,1,1,wet),drops=arr(38,()=>ball(jar,.05,wet));
cyl(jar,1,1,2,glass({opacity:.17}),true).position.y=1;
for(let i=0;i<4;i++)ring(jar,1,i*2/3,i===3||!i?ink:white,i===3||!i?.045:.018);
for(let i of [-1,1])rod(V(i,0,0),V(i,2,0),.021,ink,jar);
const shell=cyl(cup,1,0,2,glass({color:RED,opacity:.33}),true);shell.position.y=-1;
ring(cup,1,0,red,.055);
for(let i of [-1,1])rod(V(i,0,0),V(0,-2,0),.035,red,cup);
const pool=mesh(new T.BufferGeometry(),wet,cup);
function pour(t,n,u){
 jar.visible=cup.visible=true;jar.position.x=1.02;
 const a=1.12*ss(0,.79,u)*(1-ss(.81,1,u)),f=Math.min(1,Math.tan(a)/2),left=Math.pow((1-f)/(1+f),1.5);
 const h=(n+1-(u>.8?0:left))*2/3,x=-.11+.65*ss(0,.34,a),y=2.31-.14*ss(.7,1.11,a);
 cup.rotation.z=-a;cup.position.set(x-cos(a),y+sin(a),0);
 pool.scale.setScalar(.988);pool.visible=left>.0001;
 if(pool.visible){
 const pts=[],edge=arr(81,i=>{const b=2*PI*i/80,r=(1-f)/(1-f*cos(b));return [r*cos(b),2*r-2,r*sin(b)]});
 for(let i=0;i<80;i++)pts.push(0,-2,0,...edge[i+1],...edge[i],...edge[0],...edge[i],...edge[i+1]);
 pool.geometry.dispose();pool.geometry=new T.BufferGeometry();pool.geometry.setAttribute('position',new T.Float32BufferAttribute(pts,3));pool.geometry.computeVertexNormals();
 }
 liquid.visible=h>.001;liquid.scale.y=Math.max(.001,h);liquid.position.y=h/2;
 const r=.205*sin(PI*clamp(u/.741))**.45;
 stream.visible=r>.005;stream.rotation.z=Math.atan2(.3,y-h);stream.scale.set(r*.8,Math.hypot(.3,y-h)+.02,r*.8);stream.position.set(x-1.02+.15,(y+h)/2,0);
 drops.forEach((p,i)=>{const k=(rv(i)+t*2.1)%1,b=i*2.4;p.visible=u<.78&&h>.04&&u>.04;p.scale.setScalar((.4+rv(i+5))*sin(k*PI));p.position.set(x-1.02+.30+cos(b)*k*.60,h+4*k*(1-k)*(.16+.57*rv(i+33)),sin(b)*k*.60)});
 look([-.3+sin(3*t)*.6,4.7+.8*sin(t*2),18.25+.32*cos(3*t)],[-.06,1.99,0]);
}
// 共通頂点を原点に置く。各底面は座標の1つが -2 の面。巡回置換は対角線まわりの回転。
const bud=group(),diag=V(1,1,1).normalize(),pin=ball(bud,.115,white);
const petals=[RED,BLU,INK].map((c,i)=>{
 const p=new T.Group();bud.add(p);
 const vec=(x,y,z)=>V(...[x,y,z,x,y].slice(i,i+3));
 const v=[V(),vec(0,-2,0),vec(-2,-2,0),vec(-2,-2,-2),vec(0,-2,-2)];
 const geo=new T.BufferGeometry(),pts=[];
 for(const j of [0,1,2,0,2,3,0,3,4,0,4,1,1,4,3,1,3,2])pts.push(...v[j].toArray());
 geo.setAttribute('position',new T.Float32BufferAttribute(pts,3));geo.computeVertexNormals();
 const m=mat(c,{side:T.DoubleSide,roughness:.28,emissive:c,emissiveIntensity:.14});mesh(geo,m,p);
 const line=mat(WH,{emissive:WH,emissiveIntensity:.4});
 for(let j=1;j<=4;j++){rod(v[j],v[j%4+1],.016,line,p);rod(v[0],v[j],j===3?.013:.021,line,p)}
 const radial=v[1].clone().projectOnPlane(diag).normalize();
 return {p,v,m,line,radial,axis:diag.clone().negate().cross(radial).normalize()};
});
const flash=reg(new T.PointLight(0xffffff,0,8));
function flower(t){
 bud.visible=true;floor.visible=false;
 const a=t-A('open'),b=t-A('back'),d=ss(-.12,.62,a)+.12*sin(PI*ss(.36,.96,a))-.035*sin(PI*ss(.88,1.32,a)),q=d*(1-ss(0,1.04,b));
 const wind=ss(-.55,-.09,a)-ss(-.09,.25,a),turn=ss(-.13,1.58,a)-ss(-.1,1.14,b);
 bud.rotation.set(.62+.22*sin(t*1.9),-.78+.28*cos(t*1.7),-.15*wind+turn*2.09+.07*sin(t*3),'ZXY');
 const corners=[];
 petals.forEach(({p,v,m,line,radial,axis},i)=>{
 p.position.copy(radial).multiplyScalar(.39*q);p.quaternion.setFromAxisAngle(axis,1.39*q);
 const hot=ss(0,.21,t-P('cut',1)-i*.34);
 line.color.set(hot>.1?WH:ICE);line.emissiveIntensity=.12+hot*.65;
 m.emissiveIntensity=.11+.47*hot*(1-ss(-.17,.24,a))+(i?0:.39*ss(1.2,1.7,b));
 p.updateWorldMatrix(true,false);for(const pt of v)corners.push(pt.clone().applyMatrix4(p.matrixWorld));
 });
 pin.scale.setScalar((1+.32*sin(t*8))*(1-ss(0,.45,q)));pin.material=white;
 flash.visible=true;flash.position.set(0,0,1);flash.intensity=31*Math.exp(-((a-.21)**2)/.075)+6*Math.exp(-((b-1.04)**2)/.025);
 const box=new T.Box3().setFromPoints(corners),mid=box.getCenter(V()),size=box.getSize(V());
 const dist=Math.max(size.x/.264,size.y/.214)*(1+.09*wind-.042*sin(PI*ss(.96,1.24,b)));
 look([mid.x,mid.y+.065,mid.z+dist],[mid.x,mid.y+.065,mid.z]);sun.position.set(-6+10*q,8,7);
}
// 水平断面。正方形の一辺2、円の半径2/√π。各層の上下の辺は頂点からの距離に比例。
const H=2,R=2/sqrt(PI),N=16;
function stack(round){
 const p=group(),layers=arr(N,i=>{
 const f=1-i/N,s=f-1/N;
 const geo=new T.CylinderGeometry(s*(round?R:Math.SQRT2),f*(round?R:Math.SQRT2),H/N,round?80:4);
 if(!round)geo.rotateY(PI/4);
 const ob=mesh(geo,round?blue:red,p);
 return ob;
 });
 return (x,skew,gap,mark,rot=0)=>{
 p.visible=true;p.position.set(x,.04,0);p.rotation.y=rot;
 layers.forEach((o,i)=>{
 const y=(i+.5)*H/N;
 o.material=i===mark?white:round?blue:red;
 o.matrixAutoUpdate=false;
 o.matrix.set(1,-skew/2,0,-skew*y/2,0,1-gap*.36,0,y*(1+gap),0,-skew/2,1,-skew*y/2,0,0,0,1);
 o.matrixWorldNeedsUpdate=true;
 });
 };
}
const square=stack(false),circle=stack(true);
const guide=group();
for(let x of [-1.37,1.25]){
 const isRound=x>0;
 if(isRound)ring(guide,R,0,blue,.035).position.x=x;
 const pts=arr(isRound?8:4,i=>isRound?V(x+R*cos(i*PI/4),0,R*sin(i*PI/4)):V(x+(i<2?-1:1),0,i%3?-1:1));
 pts.forEach((p,i)=>{if(!isRound)rod(p,pts[(i+1)%4],.032,red,guide);rod(p,V(x,H,0),.012,isRound?blue:red,guide)});
}
const cuts=[mesh(new T.BoxGeometry(2,.072,2),red),cyl(null,R,R,.072,blue)].map(reg);
const widths=[-1.37,1.25].map((x,i)=>reg(mesh(rbox((i?R:1)*2,.035,.045),white)));
function compare(t){
 const u=t-A('pair'),v=t-A('half'),w=t-A('area'),z=t-A('scan');
 const high=ss(-.2,.83,w)-ss(-.22,.58,z),a=.28+.115*sin(t*2)+(1.554-.28-.115*sin(t*2))*high;
 if(v<-.12||z>1.68){
 square(-1.37,0,.11*(1-ss(0,1,u)),-1);circle(1.25,0,.11*(1-ss(0,1,u)),-1);
 }else{
 guide.visible=true;guide.children.forEach(o=>{o.visible=high<.82||o.geometry.type==="TorusGeometry"||o.geometry.parameters.radiusTop>.02});
 const f=.5+.49*(1-ss(-.12,.95,v))+.42*sin(PI*2*ss(0,1.68,z));
 cuts.forEach((o,i)=>{o.castShadow=high<.7;o.visible=true;o.scale.set(f,1,f);o.position.set(i?1.25:-1.37,H*(1-f),0);
 const r=widths[i];r.visible=v>1&&z<0;r.position.copy(o.position);r.position.y+=.05;r.scale.x=f});
 }
 const dist=17.95+.45*cos(t*2)+high*.9;
 look([.6*sin(t*1.6)*(1-high),1+dist*sin(a),dist*cos(a)],[0,1,0]);
}
const treat=group();cyl(treat,1,0,2,red).position.y=1;ring(treat,1,2,red,.065);
for(let j=0;j<10;j++)for(let d of [-1,1]){
 const path=arr(26,i=>{const r=.08+.92*i/25,b=j*PI/5+d*r*2;return V(r*cos(b),2*r,r*sin(b))});
 mesh(new T.TubeGeometry(new T.CatmullRomCurve3(path),32,.015,6),red,treat);
}
const scoop=mesh(new T.SphereGeometry(1,56,32,0,PI*2,0,PI/2),white,treat);
const thirds=arr(3,i=>{const o=group();cyl(o,1,1,.66,i===0?red:blue);ring(o,1,.33,white,.014);return o});
const track=group(),bead=ball(track,.29,red);
mesh(rbox(4.4,.15,.55),ink,track);
for(let i=0;i<=4;i++){const m=mesh(rbox(.04,.28,.58),i?white:red,track);m.position.x=2-4/2**i}
const goal=mesh(rbox(.12,2,.58),blue,track);goal.position.set(2.31,1,0);
const start=A('pour')-.14;
const SHOTS=[
['q',0,t=>{pour(t,2,Math.min(.79,.22+t*.41));if(t>1.02)put(0,V(-1.38,0,.7),.45,'cheer',t,{s:.78})},
 t=>title('円すいは、',[['なんで',INK],['3で割る？',RED]])],
['ans',A('ans'),t=>{
 const u=t-A('ans');jar.visible=cup.visible=true;jar.position.x=1.14;liquid.visible=true;liquid.scale.y=2;liquid.position.y=1;stream.visible=false;drops.forEach(p=>p.visible=false);
 cup.rotation.z=0;cup.position.set(-1.14,2.02,0);pool.scale.setScalar(1);pool.visible=true;pool.geometry.dispose();pool.geometry=new T.CylinderGeometry(.986,0,2,80).translate(0,-1,0);
 look([2.8*cos(u*1.3),4+2*sin(u*1.6),16.6+.7*cos(2*u)],[0,1,0]);
},t=>title('円すいの体積',third)],
['pour',start,t=>{const n=clamp((t-start)/.71,0,2.79);pour(t,Math.floor(n),n%1)},t=>title((Math.min(3,1+Math.floor((t-start)/.71)))+'杯目',t>start+2?'ぴったり！':'')],
['why',A('why'),t=>{put(0,V(0,0,0),.3*sin(t*3),'shrug',t,{s:1.34});look([.6*sin(t*3),2.4,12.9+.5*cos(3*t)],[0,1.42,0])},t=>title('でも、','なぜ ÷ 3？')],
['cut',A('cut'),flower,t=>title('1つの角から',t>P('cut',1)?'向かいの3面へ':'')],
['open',A('open'),flower,t=>title('同じ四角すい','3つ！')],
['back',A('back'),flower,t=>title('すき間なし',t>P('back',1)?'1つは3分の1':'')],
['slide',A('slide'),t=>{
 const u=t-A('slide'),s=ss(.54,2.28,u),gap=.33*(ss(0,.56,u)-ss(2.54,3.4,u));
 square(.5*(1-s),1-s,gap,u<3?6:-1,.38+.15*sin(t*2));
 look([0,5+sin(3*t),12.6+.4*cos(t*2)],[0,1.05+gap,0]);
},t=>title('横にずらす',t>P('slide',1)?'広さは同じ':'')],
['pair',A('pair'),compare,t=>title('底面積も',t>P('pair',1)?'高さも同じ':'')],
['half',A('half'),compare,t=>title('高さが半分',t>P('half',1)?'長さも半分':'')],
['area',A('area'),compare,t=>title('広さは',t>P('area',1)?'どちらも4分の1':'')],
['scan',A('scan'),compare,t=>title('どこでも同じ',t>P('scan',1)?'体積も同じ':'')],
['result',A('result'),t=>{
 const u=t-A('result');circle(0,0,.2*(1-ss(0,1,u)),-1);
 jar.visible=true;jar.scale.set(R,1,R);jar.position.x=0;stream.visible=liquid.visible=false;drops.forEach(p=>p.visible=false);
 look([3*sin(t*2),5+1.8*cos(t*2),11.55],[0,1.06,0]);
},t=>title('円すいの体積',third)],
['use',A('use'),t=>{const u=t-A('use');treat.visible=true;treat.rotation.y=u*1.5;treat.position.set(-.48,.18,0);treat.rotation.z=.1*sin(4*u);
 scoop.position.y=2.0+.17*(1-ss(0,.79,u));scoop.scale.y=1+.11*sin(12*u)*Math.exp(-3*Math.max(0,u-.8));
 put(0,V(1.28,0,.12),-.55,u>.84?'cheer':'point',t,{side:-1,s:.91});
 look([.7*sin(u*2),3.3,14.65+.38*cos(t*2)],[0,1.75,0])},t=>title('アイスの','コーンの中身')],
['end',A('end'),t=>{const u=t-A('end'),d=ss(.8,1.72,u);
 thirds.forEach((o,i)=>{o.visible=true;o.position.set(d*(i===0?-.84:.44),.34+i*(.666+.33*d),0)});
 look([2*sin(2*t),5.2,12.7+1.7*d],[0,1+.32*d,0]);
},t=>title('底面積×高さ',t>P('end',1)?'÷ 3':'')],
['next',A('next'),t=>{const u=t-A('next'),k=u*1.75;
 track.visible=true;track.position.y=.68;bead.position.set(2-4*2**(-k),.36+Math.abs(sin(k*PI))*1.42*2**(-k*.42),0);
 put(0,V(-1.36,.76,-.15),.6,'point',t,{s:.98});
 look([2*cos(u*1.6),4.6,18.75-.65*sin(u)],[0,1.56,0]);
},t=>{tx([['次は ',INK],['lim',RED]],540,285,195);if(t<P('next',2)-.1)tx(t<P('next',1)?'リミット':'どこまで近づく？',540,520,137);button(t,P('next',2))}]
];
run(SHOTS,()=>{jar.scale.setScalar(1);sun.intensity=2.15});
