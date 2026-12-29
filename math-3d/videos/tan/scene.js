import {THREE as T,V,lerp,ss,put,A,P,ICE,INK,RED,BLU,WH,fonts,S,g,reg,mesh,rbox,mat,floor,look,pop,tx,button,run,boom,label} from '/core.js';
await fonts('tanって結局なに横縦高さ角度固定約度坂道球の体積次はº≒→％m倍進むと？どこまでも上へ');
const group=()=>reg(new T.Group()), box=(p,x,y,z,w,h,d,c)=>{
 const m=mesh(rbox(w,h,d,.18),mat(c),p);m.position.set(x,y,z);return m
};
const cart=group(), wheels=[];
box(cart,0,.32,0,1.65,.16,.95,RED);
box(cart,0,.42,0,1.55,.045,.9,INK);
for(const s of [-1,1]){
 box(cart,-.72,.81,s*.37,.065,.86,.065,INK);
 for(const x of [-.53,.53]){
  const wheel=new T.Group();cart.add(wheel);wheels.push(wheel);
  wheel.position.set(x,.145,s*.36);
  for(const [r,d,c] of [[.145,.15,INK],[.099,.164,WH],[.05,.18,RED]]){
   mesh(new T.CylinderGeometry(r,r,d,32),mat(c),wheel).rotation.x=Math.PI/2
  }
  box(wheel,.074,0,s*.084,.044,.028,.01,INK)
 }
}
box(cart,-.72,1.24,0,.11,.11,.95,RED);
const rail=group(),beam=box(rail,0,0,-.65,1,.14,1.3,INK);
const marks=Array.from({length:44},()=>box(rail,0,-.065,.005,.18,.036,.016,WH));
const rad=Math.PI/180, px=185, world=(x,y,z=0)=>V((x-540)/px,(960-y)/px,z);
function ride(t,x,y,angle,length,dist,size,pose){
 const c=Math.cos(angle),s=Math.sin(angle);
 rail.visible=cart.visible=true;
 rail.position.copy(world(x,y));rail.rotation.z=cart.rotation.z=angle;
 beam.scale.x=length/px;beam.position.set(length/px/2,-.07,-.65);
 marks.forEach((m,i)=>{m.position.x=.2+i*.43;m.visible=m.position.x<length/px-.12});
 cart.position.copy(world(x+c*dist,y-s*dist,-.54));cart.scale.setScalar(size);
 wheels.forEach(w=>w.rotation.z=-dist/(px*.145*size));
 const rider=put(0,cart.position.clone().add(V(-s,c,0).multiplyScalar(.45*size)),.35,pose,t,{s:size*.81});
 rider.o.rotateOnWorldAxis(V(0,0,1),angle);
 floor.position.y=(960-y)/px-.17;
 // Front edge of the road lies in z=0. One pixel scale for BOTH axes.
 look([0,0,960/(px*Math.tan(15*rad))],[0,0,0])
}
function line(x,y,X,Y,color,width=9,dash=[]){
 g.save();g.setLineDash(dash);g.lineWidth=width;g.strokeStyle=color;g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke();g.restore()
}
function dot(x,y,c,r=14){g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,7);g.fill()}
const word=(s,y,n,c=INK,k=1)=>tx(s,540,y,n,c,{k,max:950});
const title=()=>{word([['tan',RED],['って、',INK]],308,166);word('結局なに？',482,159)};
const one=A('one'),tw=A('two'),ratio=A('ratio'),si=A('sixty'),hi=A('high'),lim=A('limit'),wall=A('wall');
function diagram(t){
 const intro=t<one, zoom=ss(tw+.24,tw+1.4,t)-ss(P('ratio',1),P('ratio',1)+.67,t);
 const b=ss(si+.4,P('sixty',1)+.25,t),h=ss(hi-.15,hi+1.09,t),f=ss(lim+.2,wall+.65,t);
 const deg=45+15*b+20*h+9.6*f, a=deg*rad;
 // Pull back first, then extend the ramp at the same scale.
 const back=ss(tw-.55,tw+.24,t)-ss(P('ratio',1)+.67,si,t);
 const unit=(580-180*b)/(1+back);
 const u=(h===0?unit:lerp(400*Math.sqrt(3),743,h)/Math.tan(Math.min(a,80*rad))),n=1+zoom,w=u*n,H=w*Math.tan(a);
 const x=lerp(140,540-w/2-63,b),y=1280,X=x+w,Y=y-H;
 const start=intro?A('ans'):one;
 const progress=ss(start+.05,intro?P('ans',2):one+1.8,t);
 const scale=lerp(.72,.55,b)/(1+.28*back);
 const dist=lerp(155*scale,Math.hypot(w,H)-145*scale,progress)-65*Math.sin(Math.PI*ss(hi+1,lim+.15,t));
 return {x,y,X,Y,a,deg,u,n,w,H,dist,scale,start,intro}
}
function model(t){
 const {x,y,a,w,H,dist,scale}=diagram(t);
 ride(t,x,y,a,Math.hypot(w,H),dist,scale,t>hi?'panic':t>tw&&t<ratio?'direct':'surf');
 if(t>wall-.32)boom(t-wall+.32,0,5,0,{v:.6,n:25,s:.55,floor:-2})
}
function explain(t){
 const {x,y,X,Y,a,deg,u,n,w,H,start,intro}=diagram(t);
 const base=ss(intro?P("ans",1)-.15:start,intro?P("ans",2):start+1.1,t),up=ss(intro?P('ans',2)-.3:one+.8,intro?A('name'):one+1.7,t);
 const both=n>1.001,mid=t>=tw&&t<si;
 const m=both?'2':'1', fixed=n===1||n===2;
 line(x,y,X,y,BLU,13);line(X,y,X,Y,RED,13);
 for(const [i,j,c] of [[x,y,BLU],[X,y,BLU],[X,Y,RED]])dot(i,j,c);
 if(base<1)dot(x+w*base,y,BLU,23);
 if(up<1)dot(X,y-up*H,RED,23);
 if(intro&&t>A('name'))dot(X,y-H*ss(A('name'),A('why'),t),RED,20);
 if(both){
  line(x+u,y,x+u,y-u,BLU,6,[12,10]);line(x+u,y-u,X,y-u,RED,6,[12,10]);
  dot(x+u,y,WH,7);dot(X,y-u,WH,7);
  if(n===2)for(let i=0;i<2;i++){
   tx('1',x+u*(i+.5),y-35,66,BLU,{k:pop(t,A('double')+i*.37)});tx('1',X-45,y-u*(i+.5)+20,66,RED,{k:pop(t,P('double',1)+i*.37)})
  }
 }
 if(t>=hi)for(let j=1;j<H/u&&y-u*j>10;j++)line(X-12,y-u*j,X+12,y-u*j,WH,5);
 const r=Math.min(w*.34,126);g.beginPath();g.arc(x,y,r,-a,0);g.lineWidth=7;g.strokeStyle=INK;g.stroke();
 if(t<hi-.15&&fixed&&!both&&w>355)tx(deg===45?'45º':deg===60?'60º':'',x+221,y-54,61);
 tx('横 '+(fixed?m:''),(x+X)/2,y+94,83,BLU);
 const val=intro?(t<A('name')?'？':'tan'):deg===45?(fixed?m:''):deg===60?'約1.73':deg===80?'約5.67':'';
 const yy=Math.max(750,(y+Y)/2);
 if(t<lim+.2)tx('縦',X+163,yy-20,70,RED);
 if(val)tx(val,X+163,yy+75,77,RED,{max:Math.min(250,2*(1050-X-163))});
 if(intro){
  if(t<A('name')){word('横に 1 進むと',315,123,BLU);word('縦は？',490,159,RED,pop(t,P('ans',2)-.25))}
  else {word('この角度の tan',316,118);word('＝ 縦の高さ',482,139,RED,pop(t,A('name')))}
 }else if(t<tw)word([['tan 45º ＝',INK],[' 1',RED]],399,154);
 else if(t<ratio){word('倍進むと？',333,145);if(n===2)word([['横 2',BLU],['  縦 2',RED]],493,134,pop(t,tw+1.4))}
 else if(t<si){word([['tan ＝ ',INK],['縦',RED],[' ÷ ',INK],['横',BLU]],315,135);word([['2',RED],[' ÷ ',INK],['2',BLU],[' ＝ 1',INK]],490,154,pop(t,ratio+.8))}
 else if(t<lim+.2){
  word('横 1 に固定',276,104,BLU);
  const done=deg===45||deg===60||deg===80;
  word([['tan '+(done?deg:deg.toFixed(1))+'º',INK],[done?(deg===45?' ＝ 1':' ≒ '+Math.tan(a).toFixed(2)):'',RED]],460,139)
 }else{
  tx('90ºへ',192,360,94,INK,{k:pop(t,lim+.95)});tx('横 1',831,365,101,BLU);
  tx('高さ',187,850,108,RED);tx('どこまでも',190,975,65);tx('上へ！',203,1101,116,RED)
 }
}
const sign=group();
box(sign,0,1,0,.12,2,.12,INK);
for(const [d,z,c] of [[1.94,0,INK],[1.79,.04,WH]])box(sign,0,2.22,z,d,d,.095,c).rotation.z=Math.PI/4;
const plate=label('10%',1.23,INK,243,467);plate.position.set(0,2.39,.1);sign.add(plate);
const tri=new T.Shape();tri.moveTo(-.68,-.37);tri.lineTo(.68,-.37);tri.lineTo(.68,.04);tri.closePath();
mesh(new T.ShapeGeometry(tri),mat(INK),sign).position.set(0,2.15,.105);
const road=A('road'),calc=A('calc'),deg=A('deg'),next=A('next');
const ball=group();
const slices=Array.from({length:13},(_,i)=>{
 const h=Math.PI/13;
 return mesh(new T.SphereGeometry(1.4,64,8,0,2*Math.PI,i*h,h),mat(i%2?RED:WH,{side:T.DoubleSide}),ball)
});
run([
 ['q',0,t=>{
  ride(t,585,1400,74*rad,882,255+425*Math.sin(.15+t*.96),1.23,'panic')
 },title],
 ['ans',A('ans'),model,explain],
 ['why',A('why'),t=>{
  put(0,V(0,0,0),.26*Math.sin(t*3),'shrug',t,{s:1.33});look([.5,2,13-.9*ss(A('why'),one,t)],[0,1.4,0])
 },t=>{word('なんで',307,134);word('横は 1？',501,171,BLU,pop(t,P('why',1)-.18))}],
 ['one',one,model,explain],
 ['sign',A('sign'),t=>{
  sign.visible=true;sign.position.set(-.7,0,0);sign.rotation.y=.48*Math.sin((t-A('sign'))*2.6);
  put(0,V(1.36,0,0),-.44,t>P('sign',1)-.3?'shrug':'point',t,{s:1.19,side:-1});
  look([.3,2.2,17-1.4*ss(A('sign'),road,t)],[0,1.88,0])
 },t=>{word('坂の標識',310,136);word([['10％',INK],[' ＝ 10º？',RED]],492,142,INK,pop(t,P('sign',1)-.35))}],
 ['road',road,t=>{
  const d=ss(road,calc,t)-.42*ss(calc,deg,t)+.42*ss(deg,next,t);
  ride(t,83,1220,Math.atan(.1),Math.hypot(800,80),180+437*d,1.04,t<deg?'surf':'panic')
 },t=>{
  line(83,1220,883,1220,BLU,10);line(883,1220,883,1140,RED,11);
  dot(83+800*ss(road,P('road',1),t),1220,BLU);
  dot(883,1220-80*ss(P('road',1),calc,t),RED);
  tx('横 100 m',483,1342,99,BLU);tx('10 m',974,1200,57,RED);
  if(t>=deg){
  const f=ss(deg,P('deg',1)+.55,t);
  g.beginPath();g.arc(83,1220,410,-Math.atan(.1)*f,0);g.lineWidth=10;g.strokeStyle=RED;g.stroke()
 }
 if(t<calc){word('10％ の坂',379,156);word('縦 10 m',549,118,RED,pop(t,P('road',1)))}
  else if(t<deg){word([['tan ＝ ',INK],['10',RED],[' ÷ ',INK],['100',BLU]],338,130);word('＝ 0.1',529,180,RED,pop(t,P('calc',1)+.58))}
  else {word('tan ＝ 0.1',317,139);word('約 5.7º',533,202,RED,pop(t,P('deg',1)-.14))}
 }],
 ['next',next,t=>{
  const u=t-next;
  ball.visible=true;ball.position.set(-.7,1.91+.14*Math.sin(4*u),0);ball.rotation.set(.25,.3,.28*Math.sin(2*u));
  slices.forEach((s,i)=>s.position.y=(6-i)*.093*Math.sin(2.15*u)**2);
  put(0,V(1.62,0,.45),-.35,t<P('next',2)?'direct':'cheer',t,{s:1.04,side:-1});
  look([.6*Math.sin(u),2.45,17],[0,1.99,0])
 },t=>{word([['次は ',INK],['球の体積',RED]],308,136);if(t<P('next',2)-.1)word('どう求める？',489,126,INK,pop(t,P('next',1)-.24));else button(t,P('next',2))}]
]);
