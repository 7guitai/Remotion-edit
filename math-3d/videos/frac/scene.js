import {THREE as T,S,V,clamp,lerp,ss,A,P,INK,BLU,RED,WH,ICE,fonts,F,g,reg,mesh,rbox,mat,glass,put,look,sun,cam,kick,pop,tx,button,run,rv,label,O,floor} from '/core.js';
await fonts('なんで逆に？壁枚缶分広さ同じ倍まず半分をつ何買う次は→…');
const pi=Math.PI,sin=Math.sin,cos=Math.cos,group=()=>reg(new T.Group());
const metal=mat(INK,{metalness:.38}),silver=mat(ICE,{metalness:.68,roughness:.21}),blue=mat(BLU),wet=mat(RED,{roughness:.19,clearcoat:1});
const dk=mat(INK);
const at=(obj,x,y,z)=>{obj.position.set(x,y,z);return obj};
const box=(p,m,x,y,z,w,h,d)=>at(mesh(rbox(w,h,d,.16),m,p),x,y,z,w);
const many=(n,f)=>Array.from({length:n},(_,i)=>f(i));
const ring=(p,r,d,m,y)=>{let o=at(mesh(new T.TorusGeometry(r,d,10,64),m,p),0,y,0);o.rotation.x=pi/2;return o};
// Cylindrical measuring tin. The same height always represents the same volume.
const cans=many(2,()=>{
 const c=group(),cyl=(r,h,m,y,open=false)=>at(mesh(new T.CylinderGeometry(r,r,h,64,1,open),m,c),0,y,0);
 cyl(.98,.1,silver,-1.25);
 const shell=cyl(1,2.4,glass({opacity:.22}),0,true);shell.castShadow=false;
 for(const d of [-1,1]){
  ring(c,1,.08,metal,d*1.22);ring(c,1,.048,silver,d*1.3);
  ring(c,1,.038,blue,d*1.12);
  box(c,silver,d*.995,0,0,.066,2.45,.091);
  const lug=cyl(.14,.14,metal,.72);lug.rotation.z=pi/2;lug.position.x=d;
 }
 c.bail=at(mesh(new T.TorusGeometry(1.09,.042,10,48,pi),silver,c),0,.72,0);
 box(c.bail,blue,0,1.07,0,.74,.18,.18);
 c.fill=cyl(.985,1,wet,0);c.lines=[0,-.4,.4].map(y=>ring(c,1,.033,metal,y));
 return c
});
function can(x,v,n,t,{i=0,y=1.36,z=0,s=1,tilt=0,rx=0}={}){
 const c=cans[i];c.visible=true;at(c,x,y,z);c.scale.setScalar(s);c.rotation.set(rx,0,tilt);
 c.fill.scale.y=Math.max(.001,v*2.4);c.fill.position.y=-1.2+1.2*v;
 c.lines.forEach((l,j)=>l.visible=n===(j?3:2));c.bail.rotation.x=-.48+.23*sin(3*t)-tilt*.6;return c
}
// Masonry is textured independently of the quarter- and half-wall divisions.
const W=3.15,H=3.86,step=W+.24;
const walls=many(3,i=>{
 const p=group(),cv=document.createElement('canvas');cv.width=640;cv.height=784;
 const ctx=cv.getContext('2d'),map=new T.CanvasTexture(cv);map.colorSpace=T.SRGBColorSpace;
 box(p,metal,0,H/2+.12,-.22,W+.09,H+.12,.38);
 box(p,silver,0,H+.23,-.18,W+.2,.14,.58);box(p,metal,0,.08,-.16,W+.2,.16,.62);
 const f=at(mesh(new T.PlaneGeometry(W,H),mat(WH,{map,roughness:.65}),p),0,H/2+.12,0);
 f.castShadow=false;
 return (x,amount,parts,splash=-1,bounce=0)=>{
  p.visible=true;at(p,x,bounce,0);
  ctx.fillStyle='#edf6fc';ctx.fillRect(0,0,640,784);
  ctx.fillStyle=RED;
  if(splash<0)ctx.fillRect(0,0,640*clamp(amount-i),784);
  else{
   ctx.save();ctx.beginPath();ctx.rect(0,0,i?320:640,784);ctx.clip();
   ctx.beginPath();
   for(let j=0;j<=256;j++){
    let a=2*pi*j/256,r=1120*splash*(1+(.13*sin(7*a)+.12*sin(13*a+2)+.09*cos(21*a))*(1-splash));
    ctx.lineTo(506-i*step*640/W+r*cos(a),375+r*sin(a))
   }
   ctx.fill();ctx.restore()
  }
  for(let j=0;j<8;j++){
   for(let k=-1;k<4;k++){
    let a=k*160+(j%2)*80,b=j*98;
    ctx.fillStyle='rgba(11,28,44,.15)';ctx.fillRect(a,b,160,4);ctx.fillRect(a,b,4,98);
    ctx.fillStyle='rgba(255,255,255,.21)';ctx.fillRect(a+4,b+4,156,3)
   }
  }
  ctx.fillStyle=INK;for(let j=1;j<parts;j++)ctx.fillRect(640*j/parts-4,0,8,784);
  map.needsUpdate=true
 }
});
function wall(x,n,v,d,sp=-1,b=0){for(let i=0;i<n;i++)walls[i](x+i*step,v,d,sp,b)}
function view(t,width,x=0,y=2.37,angle=.14*sin(1.9*t),height=.105){
 const dist=width/.30144;look([x+angle*dist,y+height*dist,dist],[x,y,0]);
 S.fog.near=50;S.fog.far=100;sun.position.set(-6+sin(t*2)*2,9,6);sun.intensity=2.05
}
// A stream leaves the tipped lip, arcs toward the first wall and fans out on impact.
const blobs=many(124,i=>reg(mesh(new T.SphereGeometry(1,16,10),wet)));
function throwPaint(t){
 const hit=.49,u=t-hit,q=ss(.08,.59,t),slide=ss(.43,1.15,t),land=ss(.4,1.24,t);
 const rot=-.79+.23*sin(14*t)*(1-q)-.66*q+1.45*slide;
 const c=can(-1.16+.27*q-1.28*slide,1-ss(.14,.54,t),0,t,{z:5-3*slide,y:2.33+.16*sin(pi*q)-1.4*land+.18*Math.abs(sin(15*(t-1.24)))*land*Math.exp(-6*Math.max(0,t-1.24)),rx:-.94*q+.32*(1-q)+.94*slide,tilt:rot,s:1.02-.34*slide});
 const start=c.localToWorld(V(.35,1.18,.26)),end=V(-.78,2.16,.15);
 wall(-step/2,2,1.5,2,ss(0,.55,u),Math.abs(kick(t,hit,.1)));
 blobs.forEach((b,i)=>{
  if(i<48){
   const a=i/47,h=clamp((t+.32 )/.81),tail=ss(.26,.77,t);
   if(a>h||a<tail||tail>=1)return;
   b.visible=true;b.position.copy(start).lerp(end,a);b.position.y+=1.45*sin(pi*a)+.15*sin(13*a+t*15);
   b.position.x+=.87*sin(pi*a)*(1-q)+.21*sin(a*7+5*t)*sin(pi*a);
   const r=(.28+.17*sin(a*12-14*t)+.12*rv(i))*Math.min(1,(a-tail+.08)*9);
   b.scale.set(r*1.3,r,r*1.4)
  }else{
   const age=u-.13*rv(i+6),a=i*2.4,speed=2+rv(i)*6,z=rv(i+5)*8;
   if(age<=0||age>.84)return;
   const v=V(speed*cos(a),speed*sin(a)+2,z);
   b.position.copy(end).addScaledVector(v,age);b.position.y-=8*age*age;
   if(b.position.y<0)return;
   b.visible=true;v.y-=16*age;b.quaternion.setFromUnitVectors(V(0,1,0),v.normalize());
   const r=(.04+.16*rv(i+8))*(1-age/.84);b.scale.set(r,r*(1.35+rv(i+4)*2),r)
  }
 });
 view(t,8.1-.74*ss(.4,2.6,t),kick(t,hit),2.52,-.11*(1-q)-.12*sin(3*t),.19-.12*q);
 cam.rotateZ(.085*(1-q)+kick(t,hit,.025));sun.intensity+=2.6*Math.exp(-Math.abs(u)*11)
}
// Stacked fractions. The numerator and denominator trade places around the bar.
function formula(str,y=400,size=158,turn=0){
 const tokens=str.split(' ');g.save();g.font=F(size);
 const widths=tokens.map(s=>s.includes('/')?size*.83:g.measureText(s.slice(1)).width);
 const gap=size*.085,width=widths.reduce((a,b)=>a+b,0)+gap*(tokens.length-1),scale=Math.min(1,955/width);
 g.translate(540,y);g.scale(scale,scale);let x=-width/2;
 tokens.forEach((s,j)=>{
  const w=widths[j],col=({r:RED,b:BLU,k:INK})[s[0]],txt=s.slice(1);x+=w/2;
  if(txt.includes('/')){
   const a=s[0]=='r'?turn*pi:0;
   g.fillStyle=col;if(turn===0||turn===1||s[0]!="r")g.fillRect(x-w*.46,-size*.037,w*.92,size*.074);
   txt.split('/').forEach((d,i)=>{const h=(2*i-1)*size*.38;tx(d,x+h*sin(a),size*.23+h*cos(a),size*.64,col,{halo:0})})
  }else if(!(turn>0&&turn<1&&["＝","×"].includes(txt)))tx(txt,x,size*.36,size,col,{halo:0});
  x+=w/2+gap
 });g.restore()
}
const pair=(a,b)=>{formula(a,285,145);formula(b,520,143)};
const show=(t,v,n=2,count=2,parts=n==2?4:2,area=v*1.5)=>{
 const x=count===1?1.25:-.44;
 wall(x,count,area,parts);can(x-3.04,v,n,t,{y:1.61,s:1.12,z:.24});
 if(t>=A("split"))doses(t,v*n,n,x);
 view(t,(count===1?6.86:10.63)+.24*sin(t*2.55),count===1?-.06:-.21,2.27,.09*sin(t*2.4),.08+.055*cos(t*2))
};
// Each white drop pairs one measured dose with the area it paints.
const marks=many(6,()=>{
 const m=group(),shape=new T.Shape();shape.moveTo(0,.23);shape.bezierCurveTo(.04,.11,.16,.02,.16,-.04);shape.bezierCurveTo(.16,-.25,-.16,-.25,-.16,-.04);shape.bezierCurveTo(-.16,.02,-.04,.11,0,.23);
 mesh(new T.ExtrudeGeometry(shape,{depth:.028,bevelSize:.012,bevelThickness:.008}),mat(WH),m);return m
});
function doses(t,num,den,x){
 for(let i=0;i<den;i++){
  const v=ss(i+.65,i+1,num);if(!v)continue;
  let u=(i+.5)*1.5/den;
  const a=marks[i],b=marks[i+3];a.visible=b.visible=true;
  at(a,x-3.04,1.61+1.12*(2.4*(i+.5)/den-1.2),1.42);
  at(b,x+Math.floor(u)*step+(u%1-.5)*W,2.05,.08);
  a.scale.setScalar(v);b.scale.setScalar(v*(1.65+.24*sin(t*6-i*1.5)))
 }
}
const shots=[
 ['q',0,throwPaint,t=>pair('k3/4 k÷ b1/2','kなぜ r逆さま？')],
 ['ans',A('ans'),t=>{show(t,1);const u=t-A('ans');view(t,7.0+3.8*ss(.55,1.7,u),-1.9*(1-ss(.55,1.7,u))-.2,2.27)},t=>pair('b1缶分','k3/4 k÷ b1/2 k＝ r3/2')],
 ['half',A('half'),t=>show(t,.5,2,1,4,.75*ss(-.15,1.1,t-P('half',1))),t=>pair('b1/2 k缶',t<P('half',1)?'k壁は？':'k壁 r3/4 k枚')],
 ['one',A('one'),t=>{show(t,.5+.5*ss(0,1.2,t-A('one')),2,2,4,.75);put(0,V(2.66,0,2),-.35,'shrug',t,{s:1.19})},t=>pair('b1缶 kなら？','k3/4 k÷ b1/2')],
 ['twice',A('twice'),t=>{const v=.5+.5*ss(0,1,t-A('twice'));show(t,v,2,2,4,.75+.75*ss(-.1,1,t-P('twice',1)))},t=>pair('b1/2 k缶 r×2','k3/4 k枚 '+(t<P('twice',1)?'k→ k？':'r×2'))],
 ['result',A('result'),t=>{wall(-step/2,2,1.5,2);view(t,7.65+.22*cos(t*2.6));put(0,V(2.45,0,1.38),-.51,'cheer',t,{s:.92})},t=>formula(t<P('result',1)?'k1枚 k＋ r1/2 k枚':'k3/4 k×2 k＝ r3/2')],
 ['rule',A('rule'),t=>{const u=t-A('rule');S.background.set(RED);S.fog.color.set(RED);floor.visible=false;const b=ss(-.05,.35,t-P('rule',1));can(-1.25*b,.5,2,t,{y:1.7,s:1.1,tilt:.08*sin(t*4)});if(b>0)can(1.25*b,.5,2,t+1,{i:1,y:1.7,s:1.1,tilt:-.08*sin(t*4)});cans.forEach(c=>c.fill.material=dk);view(t,6.4+kick(t,P('rule',1)+.05,.5),0,2.2)},t=>{O.dark=RED;const y=t<P('rule',1)?410:285;tx('÷ 1/2',540,y,190,WH,{halo:0});if(t>=P('rule',1))tx('＝ ×2',540,540,240,WH,{halo:0,k:pop(t,P('rule',1))})}],
 ['why',A('why'),t=>{can(-1.32,2/3,3,t,{s:1.18,y:1.6,tilt:.09*sin(t*3)});put(0,V(1.35,0,0),-.32,'shrug',t,{s:1.8});view(t,6.6+.45*sin(2*t),0,2)},t=>{formula(t<P('why',1)?'k÷ b2/3 k→ k× k？':'k÷ b2/3 k→ k× r2/3',285,151,ss(-.01,.56,t-P('why',1)));tx('なんで？',540,520,150)}],
 ['third',A('third'),t=>show(t,2/3,3,1,2,ss(-.9,.35,t-P('third',1))),t=>pair('b2/3 k缶','k壁 r1枚')],
 ['split',A('split'),t=>show(t,(2-ss(.28,1.26,t-A('split')))/3,3,1),t=>pair('kまず r半分','b2/3 k缶 k÷2 k＝ b1/3 k缶')],
 ['three',A('three'),t=>{const u=t-A('three');show(t,(1+ss(.26,.89,u)+ss(1.12,1.78,u))/3,3)},t=>pair('b1/3 k缶 r×3','r1/2 k枚 k×3')],
 ['flip',A('flip'),t=>{show(t,1,3);const q=ss(0,1.6,t-A('flip'));view(t,10.6-3.3*q,-.2+1.05*q,2.27)},t=>{formula('k÷2 k×3',285,145);formula(t<P('flip',1)?'k÷ b2/3 k＝ k× k？':'k÷ b2/3 k＝ k× r3/2',520,143)}],
 ['use',A('use'),t=>{wall(-step,3,0,1);put(0,V(0,0,2.2),.3*sin(t*3),'shrug',t,{s:1.95});view(t,11.6+.45*sin(t*2),0,2.6,.25*sin(2*t))},t=>pair('k壁 r3枚','b何缶 k買う？')],
 ['buy',A('buy'),t=>{const u=t-A('buy'),v=ss(1.26,1.95,u);wall(-step,3,1.5*(ss(0,.7,u)+v),2);for(let i=0;i<(v>0?2:1);i++)can((i?1:-1)*2.53,1,0,t,{i,s:.75,y:1.03+(i?1-v:0)*3.2,z:1.65});view(t,11.4+.24*cos(3*t),0,2.78)},t=>pair('k3 k÷ r3/2',t<P('buy',1)?'k？':'k＝ b2缶')],
 ['end',A('end'),t=>{const u=ss(.3,1.72,t-A('end'));show(t,(2+u)/3,3)},t=>pair('b1缶分 kに','rそろえる！')],
 ['next',A('next'),t=>{const u=t-A('next');wall(-.86,1,1-.1**(1+Math.floor(u*1.4)),1);put(0,V(1.72,0,.45),-.55,'point',t,{s:1.35,side:-1});view(t,6.85+.25*sin(t*2),0,2.43)},t=>{tx('0.999…',540,285,198,RED);if(t<P('next',2)-.1)tx('1と同じ？',540,520,149);button(t,P('next',2))}]
];
run(shots,()=>cans.forEach(c=>c.fill.material=wet))
