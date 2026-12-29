import {C,THREE as T,V,clamp,lerp,ss,put,A,P,Z,TM,ICE,INK,RED,BLU,WH,fonts,S,g,reg,mesh,rbox,mat,floor,look,pop,tx,button,run,cam,WD} from '/core.js';
await fonts('三角形の角はなんで180º？赤い矢印顔の向き前進後ろ歩き左回り合計出発到着半回転平面地球北極赤道直角次は坂高さ水平距離tan＝＋ABC÷↔');
const pi=Math.PI,D=pi/180,{cos,sin}=Math,colors=[BLU,'#375982',RED];
const proj=p=>{let v=p.clone().project(cam);return [540*(1+v.x),960*(1-v.y)]};
const basic=color=>new T.MeshBasicMaterial({color,side:T.DoubleSide});
const group=()=>reg(new T.Group());
// A narrow navy silhouette keeps white limbs readable from overhead.
const outline=new T.MeshBasicMaterial({color:INK,side:T.BackSide});
const actor=C[0];
for(const part of [...actor.L,...actor.J,actor.hd.children[0]]){
 const rim=new T.Mesh(part.geometry,outline);
 if(actor.L.includes(part))rim.scale.set(1.25,1,1.25);
 else rim.scale.setScalar(part===actor.hd.children[0]?1.056:1.21);
 part.add(rim)
}
const road=group(),L=6,H=L*sin(50*D)*sin(70*D)/sin(60*D);
const start=V(0,0,2),points=[V(-3,0,2),V(-3+H/Math.tan(50*D),0,2-H),V(3,0,2)];
const ends=[0,50,110,180];
function bar(parent,p,q,width,height,m){
 const v=q.clone().sub(p),o=mesh(new T.BoxGeometry(width,height,v.length()),m,parent);
 o.position.copy(p).lerp(q,.5);o.rotation.y=Math.atan2(v.x,v.z);return o
}
const asphalt=mat(INK,{clearcoat:0}),paint=basic(WH);
const sectors=points.map((p,i)=>{
 const q=points[(i+1)%3],n=Math.round(q.distanceTo(p)/.48);
 bar(road,p,q,.49,.1,asphalt);
 mesh(new T.CylinderGeometry(.245,.245,.1,40),asphalt,road).position.copy(p);
 for(let j=0;j<n;j++){
 const at=u=>p.clone().lerp(q,(j+u)/n).add(V(0,.056,0));
 bar(road,at(.22),at(.73),.05,.01,paint).castShadow=false
 }
 const from=(ends[i]-(i===1?180:0))*D,span=(ends[i+1]-ends[i])*D;
 const o=mesh(new T.CircleGeometry(1.32,90,from,span),basic(colors[i]),road);
 o.rotation.x=-pi/2;o.position.copy(p);o.position.y=.066;o.castShadow=false;
 return o
});
for(let i=0;i<3;i++)for(let j=0;j<4;j++){
 const b=mesh(new T.BoxGeometry(.135,.014,.125),basic((i+j)%2?WH:BLU),road);
 b.position.set((i-1)*.135,.065,2+(j-1.5)*.125)
}
function arrow(x,y,a,len,c,w=24){
 g.save();g.translate(x,y);g.rotate(a);g.beginPath();
 for(const [u,v] of [[0,-.5],[len-1.4*w,-.5],[len-1.4*w,-1.12],[len,0],[len-1.4*w,1.12],[len-1.4*w,.5],[0,.5]])g.lineTo(u,v*w);
 g.closePath();g.lineJoin='round';g.strokeStyle=WH;g.lineWidth=10;g.stroke();g.fillStyle=c;g.fill();g.restore()
}
function sector(x,y,r,a,b,c){
 g.beginPath();g.moveTo(x,y);g.arc(x,y,r,-a*D,-b*D,true);g.closePath();
 g.fillStyle=c;g.fill();g.strokeStyle=WH;g.lineWidth=5;g.stroke()
}
const moves=[[7.55,9.8],[12.97,15.29],[17.96,20.69],[22.16,23.69]];
const turns=[[11.45,12.8],[16.22,17.65],[20.76,22.06]];
const route=[start,...points,start];
function state(t){
 const intro=t<A('arrow'),replay=t>=A('why')&&t<A('sum');
 const u=intro?lerp(8.4,23.7,t/A('arrow')):replay?lerp(7.55,23.7,(t-A('why'))/(A('sum')-A('why'))):t;
 let p=start.clone(),leg=-1,phase=0;
 moves.forEach(([a,b],i)=>{
 if(u<a)return;
 const f=clamp((u-a)/(b-a)),q=.75*f+.25*ss(0,1,f);
 p=route[i].clone().lerp(route[i+1],q);
 if(f<1){leg=i;phase=10*WD+(i%2?1:-1)*q*route[i].distanceTo(route[i+1])/1.22*WD}
 });
 const parts=turns.map(([a,b])=>ss(a,b,u));
 const angle=parts.reduce((n,v,i)=>n+v*(ends[i+1]-ends[i]),0);
 return {angle,p,leg,phase,parts,u,intro,replay}
}
function walk(t){
 const {angle,p,leg,phase,parts,u,intro,replay}=state(t);
 floor.material.color.set('#9eb8cd');
 road.visible=true;
 const change=t<A('flat')?0:sin((t-A('flat'))*2.5);
 road.scale.set(1-.29*Math.max(0,change),1,1+.33*Math.min(0,change));
 road.position.z=2*(1-road.scale.z);S.fog.near=45;S.fog.far=80;
 sectors.forEach((o,i)=>{
 const f=intro?1:parts[i];o.visible=f>0;o.geometry.setDrawRange(0,3*Math.round(90*f));
 o.scale.setScalar(1+.15*sin(pi*ss(29.4+i*.57,30+i*.57,t)))
 });
 const close=t>=A('arrow')&&t<A('start'),home=t>=A('home')&&t<A('why');
 const pose=leg>=0?'walk':home?'shrug':t>A('sum')?'cheer':close?'point':'idle';
 put(0,p.clone().add(V(0,.08,0)),pi/2+angle*D,pose,leg>=0?phase:t,{s:1.08,face:home?'shock':undefined});
 const zoom=close?1:home?ss(23.7,24.8,t)*.76:0;
 const first=intro?.95*(1-ss(-.12,1.25,t)):0;
 const focus=zoom+first;
 const elevation=lerp(51+5*sin(t*1.14),13,focus)*D;
 const radius=lerp(28.9+.75*cos(t*1.45),11.5,focus);
 const x=focus*p.x,z=lerp(.15,p.z,focus),y=lerp(.73,1.06,focus);
 look([x+(home?-1:1)*zoom*4.2+first*4,radius*sin(elevation)+y,z+radius*cos(elevation)],[x,y,z])
}
function dial(angle,y,r){
 sector(540,y,r,0,180,'#8ca9c1');
 for(let i=0;i<3;i++){
 if(angle<=ends[i])continue;
 const b=Math.min(angle,ends[i+1]),a=(ends[i]+b)*D/2;
 sector(540,y,r,ends[i],b,colors[i]);
 if(b-ends[i]>34)tx('ABC'[i],540+r*.68*cos(a),y-r*.68*sin(a)+21,64,WH,{halo:0})
 }
 arrow(540,y,-angle*D,r+24,RED,19)
}
function overlay(t){
 const {angle,p,leg,intro,replay,u}=state(t);
 const [x,y]=proj(p.clone().add(V(0,.1,0)));
 const [xx,yy]=proj(p.clone().add(V(cos(angle*D),.1,-sin(angle*D))));
 const a=Math.atan2(yy-y,xx-x);
 const close=t>=A('arrow')&&t<A('start'),home=t>=A('home')&&t<A('why');
 if(intro){tx('三角形の角は、',540,310,122);tx([['なんで'],['180º',RED],['？']],540,475,155)}
 else if(close){tx('顔の向き',540,380,158);arrow(x+100,y-290,0,260+24*sin(t*7),RED,52);return}
 else if(home){
 tx('同じ場所で',540,300,113);tx('真逆！',540,490,184,RED,{k:pop(t,24.75)});
 arrow(x-48*cos(a),y-48*sin(a),a+pi,218,BLU,42);tx('出発',x+177,y-80,66,BLU);
 tx('到着',x-175,y-80,66,RED)
 }else if(t<9.8){tx(t<7.55?'右向きで出発':'後ろ歩き',540,392,142)}
 else if(t>=A('flat')){
 tx(t<A('earth')?'どんな形でも？':'平面なら',540,303,120);
 tx('180º',540,484,190,RED)
 }else{
 const sum=t>=A('sum');
 const title=sum?(t<P('sum',1)?[['50º',BLU],['＋60º＋'],['70º',RED]]:t<P('sum',2)?'半回転':[['半回転＝'],['180º',RED]]):leg>=0?(leg%2?'前進':'後ろ歩き'):'左に回る';
 tx(title,540,222,sum?109:92);
 dial(angle,505,216);
 if(sum&&t<P('sum',1)){
   for(let i=0;i<3;i++){
    const f=ss(29.43+i*.52,30.27+i*.52,t);
    if(f<=0||f>=1)continue;
    const [sx,sy]=proj(points[i]);
    const offset=i===1?-180*(1-f):0;
    sector(lerp(sx,540,f),lerp(sy,505,f),lerp(146,216,f),ends[i]+offset,ends[i+1]+offset,colors[i])
   }
 }
 if(!sum)tx(Math.round(angle)+'º',164,445,91,RED)
 }
 if(!close&&!home){
 points.forEach((q,i)=>{
 const [X,Y]=proj(q.clone().add(V(0,.1,0)));
 if(!(t>=A('sum')&&t<P('sum',1))&&!intro&&p.distanceTo(q)>1.65&&t<A('flat'))tx('ABC'[i],X+[62,-99,-60][i],Y+[82,12,82][i],70,colors[i])
 })
 }
 const gap=home?48:32;
 const offset=Math.min(1035-x,ss(52,92,angle)*(1-ss(110,147,angle))*151);
 arrow(x+gap*cos(a)+offset,y+gap*sin(a),a,home?218:intro&&t<.6?190:115,RED,home?42:27);
 if(leg>=0&&!intro&&!replay&&((u<9.27)||(u>13.12&&u<15.01)||(u>18.35&&u<20.15)||(u>22.28&&u<23.6))){
 const b=a+(leg%2?0:pi);
 const dist=leg===1||leg===2?-82:85;
 const mx=x+dist*sin(b),my=y-dist*cos(b);
 arrow(mx,my,b,104,BLU,19)
 }
}
// The three mutually orthogonal unit vectors define one octant.
const earth=group(),R=3,root2=Math.SQRT1_2;
const axes=[V(0,1,0),V(-root2,0,root2),V(root2,0,root2)];
const sphere=mesh(new T.SphereGeometry(R,112,72),mat('#1f62e0',{roughness:.76,clearcoat:.15}),earth);
function tube(pts,w,c,parent=earth){
 const curve=new T.CatmullRomCurve3(pts);
 const m=mesh(new T.TubeGeometry(curve,pts.length*2,w,8),basic(c),parent);
 m.castShadow=false;return m
}
const samples=(n,f)=>Array.from({length:n+1},(_,i)=>f(i/n));
for(let i=0;i<12;i++){
 const lon=i*pi/12;
 tube(samples(96,f=>V(sin(2*pi*f)*cos(lon),cos(2*pi*f),sin(2*pi*f)*sin(lon)).multiplyScalar(R)),.009,'#80b6fa')
}
for(let i=-5;i<=5;i++){
 const lat=i*pi/12;
 tube(samples(96,f=>V(cos(lat)*cos(2*pi*f),sin(lat),cos(lat)*sin(2*pi*f)).multiplyScalar(R)),i?.009:.025,i?'#80b6fa':WH)
}
const arc=(i,f)=>axes[i].clone().multiplyScalar(cos(f*pi/2)).addScaledVector(axes[(i+1)%3],sin(f*pi/2));
const arcs=axes.map((v,i)=>{
 const pts=samples(96,f=>arc(i,f).multiplyScalar(R+.035));
 const path=[tube(pts,.087,WH),tube(pts.map(p=>p.clone().setLength(R+.107)),.063,RED)];
 const marker=mesh(new T.SphereGeometry(.135,24,20),basic(RED),earth);marker.position.copy(v).multiplyScalar(R+.08);
 const square=[0,1].map(j=>tube(samples(16,f=>v.clone().addScaledVector(axes[(i+1)%3],.23*(j?f:1)).addScaledVector(axes[(i+2)%3],.23*(j?1:f)).setLength(R+.05)),.038,WH));
 return {path,marker,square}
});
const tip=mesh(new T.SphereGeometry(.15,24,20),mat(WH),earth);
const reveal=[44.55,43.65,44.1],times=[A('pole'),P('pole',1),P('pole',2),A('right')];
function globe(t){
 earth.visible=true;floor.visible=false;earth.rotation.order='YXZ';
 earth.rotation.set(.51+.12*cos(t*1.3),-1.6*(1-ss(37.3,39.5,t))+.17*sin(t*1.44),0);
 const r=26.4+.7*cos(t*1.7)+9*(1-ss(37.4,38.5,t));look([0,0,r],[0,.05,0]);
 tip.visible=t<A('right');
 arcs.forEach(({path,marker,square},i)=>{
 const f=ss(times[i],times[i+1]-.08,t);
 path.forEach(m=>m.geometry.setDrawRange(0,Math.round(f*194)*48));
 marker.visible=t>=times[i];square.forEach(m=>m.visible=t>=reveal[i]);
 if(t>=times[i]||i===0)tip.position.copy(arc(i,f)).multiplyScalar(R+.13)
 })
}
function geoText(t){
 const done=t>=A('right');
 tx(!done?(t<times[0]?'地球の上なら？':t<times[1]?'北極から赤道へ':t<times[2]?'赤道を¼周':'北極へ戻る'):'90º＋90º＋90º',540,done?247:333,120);
 if(t>P('wow',1)-.18)tx('270º',540,445,158,RED,{k:pop(t,P('wow',1)-.18)});
 axes.forEach((v,i)=>{
 const [x,y]=proj(earth.localToWorld(v.clone().multiplyScalar(R+.13)));
 if(done){tx('90º',x,y+(i?93:216),77,RED,{k:pop(t,reveal[i])})}
 else if(t>=times[0]&&i===0)tx('北極',x,y-48,66);
 });
 if(!done&&t>=times[1])tx('赤道',540,1385,68)
}
const ramp=group();
const slope=mesh(rbox(1,.17,.96),mat(INK),ramp);
const post=mesh(rbox(.14,1,.2),mat(RED),ramp);
bar(ramp,V(-2,.1,0),V(.8,.1,0),.3,.16,mat(BLU));
function next(t){
 floor.material.color.set('#b6ccdc');ramp.visible=true;const h=1.85+.9*sin((t-A('next'))*2-.9);
 slope.position.set(-.6,.22+h/2,0);slope.rotation.z=Math.atan2(h,2.8);slope.scale.x=Math.hypot(h,2.8);
 post.scale.y=h;post.position.set(.8,.16+h/2,0);
 put(0,V(1.84,0,.2),-.6,'point',t,{s:1.07,side:-1});
 look([1.3,3.4,17.6],[0,1.6,0])
}
run([['walk',0,walk,overlay],['earth',P('earth',1),globe,geoText],['next',A('next'),next,t=>{
 tx([['次は '],['tan',RED]],540,298,160);
 if(t<P('next',2)-.1)tx([['高さ',RED],[' ÷ '],['水平距離',BLU]],540,480,106,INK,{k:pop(t,P('next',1))});
 else button(t,P('next',2))
}]])
