import {THREE as T,V,clamp,lerp,ss,put,A,P,ICE,INK,RED,BLU,WH,fonts,S,g,reg,mesh,rbox,mat,glass,floor,boom,look,kick,pop,tx,button,run,cam,sun,label} from '/core.js';
await fonts('同じ数長さが減った？元の本等分すき間拡大倍どの桁も次端答え名札つ最後はない解公式目盛り未満なら…m');
const {sin,cos,PI,exp}=Math,group=()=>reg(new T.Group()),box=(p,m,w,h,d,x,y,z,r=.12)=>{
 const o=mesh(r?rbox(w,h,d,r):new T.BoxGeometry(w,h,d),m,p);o.position.set(x,y,z);return o};
const ink=mat(INK),blue=mat(BLU),red=mat(RED),white=mat(WH),cocoa=mat(RED,{roughness:.32,clearcoat:.64});
cocoa.color.multiplyScalar(.59);
const pieces=[-1,0,1].map(()=>{
 const p=group();box(p,cocoa,1.6,1.6,.25,0,0,0);
 for(const i of [-1,1])for(const j of [-1,1]){
  const x=i*.4,y=j*.4;
  const tile=box(p,cocoa,.77,.77,.29,x,y,.24,.2);
  const pos=tile.geometry.attributes.position;
  for(let k=0;k<pos.count;k++){const f=1-.55*(pos.getZ(k)+.145);pos.setXY(k,pos.getX(k)*f,pos.getY(k)*f)}
  tile.geometry.computeVertexNormals();
  box(p,cocoa,.49,.49,.042,x,y,.39,.45);
 }
 return p
});
const ruler=group();
box(ruler,blue,4.8,.41,.22,0,0,0,.06);
for(let i=0;i<=50;i++){let h=i%5?.105:.255;box(ruler,white,.022,h,.015,(i-25)*.0955,.192-h/2,.115,0)}
function bar(t,{gap=0,bend=0,tilt=-.46,roll=0,y=3,lift=0,spin=0,rule=false}={}){
 pieces.forEach((p,i)=>{let j=i-1;p.visible=true;p.position.set(j*(1.6+gap),y+j*roll*1.6+(j?0:lift),0);
 p.rotation.set(tilt+spin*(j||.91),j*bend,roll+j*bend*.52,'ZYX')});
 ruler.visible=rule;ruler.position.set(0,y-1.09,.05);ruler.rotation.z=roll
}
const title=(a,b,c=INK,d=RED,k=1)=>{tx(a,540,285,179,c,{max:946});if(b)tx(b,540,520,171,d,{k,max:945})};
const same=[['0.999…',RED],['＝',INK],['1',BLU]];
const actor=(t,pose,x=0,y=3.85,s=.62)=>put(0,V(x,y,.07),-.2*sin(t*2),pose,t,{s,side:-1});
const view=(t,z=18.7,x=0,y=3.27)=>look([x,4+.36*sin(t*2),z],[0,y,0]);
const hit=.88,join=P('whole',1)-.1;
const shots=[
['q',0,t=>{
 const a=1-ss(-.24,hit,t),b=Math.max(0,t-hit),r=exp(-4*b)*sin(11*b);
 bar(t,{gap:.51*a,bend:.7*a,tilt:-.5+.29*r,spin:7.52*a,roll:.43*a-.11*r,lift:.94*a,rule:t>=hit});
 boom(t-hit,0,3,.4,{v:.77,s:.65,n:36});if(t>hit)actor(t,'panic',1.15,3.83,.61*pop(t,hit));
 view(t,18.35+4.8*a+1.1*r+.45*sin(2*t),-1.8*a+1.8*sin(t*2)+kick(t,hit,.32))
},t=>title(same,'なんで？',INK,INK)],
['ans',A('ans'),t=>{
 let u=t-A('ans');bar(t,{rule:true,tilt:-.32-.25*sin(2*u)});actor(t,'cheer',0,3.87);
 view(t,19-.83*sin(u*1.45),3*cos(u*1.32))
},t=>title(same,'同じ数',INK,RED,pop(t,P('ans',1)))],
['cut',A('cut'),t=>{
 const u=t-P('cut',1),q=ss(.06,.58,u),recoil=q+.28*sin(8*(u-.35))*exp(-3*Math.max(0,u-.35))*q;
 bar(t,{gap:.44*recoil,bend:.26*recoil,rule:u<.1,tilt:-.46-.24*cos(t*2),lift:.5*q});
 view(t,18.35+3.45*q+.53*sin(t*2),2.8*sin(t*1.4))
},t=>title('1 m','3等分',BLU,RED,pop(t,P('cut',1)))],
['one',A('one'),t=>{
 const u=t-A('one'),q=ss(0,1.3,u);
 bar(t,{gap:.44+2*q,bend:.26,tilt:-.45+.27*sin(2*t),y:3.5});
 view(t,21.5-13.42*q+.35*sin(t*2),1.7*sin(1.7*u),3.57)
},t=>{title('1 m ÷ 3','',INK);tx('1',451,424,120,RED);tx('3',451,565,120,RED);g.fillStyle=RED;g.fillRect(380,449,142,12);tx('＝',278,520,129);tx('m',646,520,142,RED) }],
['three',A('three'),t=>{
 const u=t-A('three');bar(t,{gap:2,tilt:-.42-.37*cos(2*u),roll:.13*sin(t*2),y:3.5});
 view(t,8.14+.4*cos(t*2),-2.1*cos(1.8*u),3.56)
},t=>{const n=Math.min(6,3+Math.floor(Math.max(0,t-P('three',1))*3));title('1 ÷ 3','0.'+'3'.repeat(n)+'…',INK,RED)}],
['sum',A('sum'),t=>{
 let u=t-A('sum');look([0,3,17],[0,3,0]);
 pieces.forEach((p,i)=>{p.visible=true;p.scale.setScalar(.5);p.position.set(-1.8,4.44-i*.95,0);p.rotation.set(-.29,.4*sin(3*u-i),.1*sin(4*u-i))})
},t=>{
 const u=t-A('sum'),n=Math.floor(Math.max(0,t-P('sum',1))*2.6);
 tx('3＋3＋3',540,285,162);tx('＝9',540,520,181,RED,{k:pop(t,P('sum',1)+1.15)});
 for(let i=0;i<3;i++){
 let y=708+i*200;tx('0.',472,y,144);for(let j=0;j<3;j++)tx('3',606+j*109,y,144,n===j?RED:INK,{k:n===j?1.18:1});tx('…',955,y,116)}
 tx('＋',323,1108,115);g.fillStyle=INK;g.fillRect(254,1153,761,12);
 if(t>P('sum',1)){tx('0.',472,1326,144,RED);for(let j=0;j<3;j++)tx('9',606+109*j,1326,144,RED,{k:pop(t,P('sum',1))*(j===n?1.18:1)});tx('…',955,1326,116,RED,{k:pop(t,P('sum',1))})}
}],
['whole',A('whole'),t=>{
 const a=1-ss(join-1.15,join,t),r=kick(t,join,.15);
 bar(t,{gap:.48*a,lift:.65*a,bend:.27*a,rule:t>=join,tilt:-.45+r+.15*sin(t*2)});
 view(t,18.6+3.4*a+r,2.3*sin(t*1.6));if(t>=join)actor(t,'cheer',0,3.8,.61*pop(t,join))
},t=>title('0.999…','＝1',RED,BLU,pop(t,join))],
['gap',A('gap'),t=>{
 const u=t-A('gap'),q=ss(.85,3.5,u);bar(t,{tilt:-.22*(1-q),rule:true});
 if(u<1.2)actor(t,'shrug',1.48,3.82,.58*(1-ss(.6,1.2,u)));
 look([2.35*q,3.6,18.45-9*q],[2.26*q,3.1-.54*q,0])
},t=>title('でも、','すき間は？',INK,INK,pop(t,P('gap',1)))]
];
// The lens tracks the shared endpoint. Each decade is a real flight through another graduated rim.
const lens=group(),ring=(p,r,w,m)=>mesh(new T.TorusGeometry(r,w,12,80),m,p);
ring(lens,1,.091,ink);ring(lens,.92,.024,white);
const pane=mesh(new T.CircleGeometry(.92,64),glass({opacity:.11}),lens);pane.castShadow=false;
const grip=box(lens,ink,.27,1.02,.25,.94,-1.11,0,.42);grip.rotation.z=.7;
box(lens,red,.29,.17,.27,.77,-.91,0).rotation.z=.7;
const rims=Array.from({length:6},(_,i)=>{
 const p=group();ring(p,1,.066,ink);ring(p,.926,.021,i%2?blue:red);
 for(let j=0;j<40;j++){const a=j*PI/20;let o=box(p,white,.017,j%5?.052:.115,.025,.99*sin(a),.99*cos(a),.064,0);o.rotation.z=-a;o.castShadow=false}
 return p
});
const ends=group();
for(let i=0;i<2;i++){
 const y=i?-.52:.52;
 box(ends,i?blue:red,9,1.04,.4,-4.5,y,0,0);
 const l=label(i?'1':'0.999…',1,WH,270,790,1024);l.position.set(-.96,y,.212);ends.add(l)
}
const marks=Array.from({length:101},(_,i)=>box(ends,white,.023,.2,.012,0,0,.21,0));
// Twin pointers share x=0 with both end faces.
const tips=[-1,1].map(i=>{
 const a=mesh(new T.ConeGeometry(.16,.29,3),ink,ends);
 a.rotation.set(0,0,PI/2);a.position.set(.22,i*.52,.19);return a
});
const light=reg(new T.PointLight(0xe4f6ff,10,7));
const start=A('fall')-.55,stop=A('none'),depth=t=>{
 const u=clamp((t-start)/(stop-start));return 6*(u-.085*sin(2*PI*u))
};
function dive(t){
 const u=t-A('lens'),d=depth(t),a=ss(1.76,2.85,u),end=ss(stop,stop+1.45,t);
 floor.visible=false;ends.visible=true;ends.position.set(.72+.18*end,0,-1.4);
 tips.forEach(o=>{o.visible=t>=start;o.position.x=.175+.12*(1+cos(2*PI*d+4*t))});
 const phase=d%1,step=.64*10**phase;
 marks.forEach((o,i)=>{o.position.x=-i*step/10;o.scale.y=i%10?.48:1.45;o.visible=i>0&&i*step/10<6});
 const z=12.6-2.5*a+.6*sin(PI*2*d)+end*(1.2+.55*sin(3*t));
 look([.42*sin(PI*d)+.8*(1-a),.55*cos(d*PI),z],[0,0,-1.4],32);
 cam.rotateZ(.145*sin(PI*d));
 lens.visible=u<2.85;lens.position.set(lerp(-.6,.04,ss(-.38,.83,u)),.08*sin(3*u)*(1-a),.6+12*a);
 lens.rotation.set(.25*(1-a),.25*sin(3*u),-.68+.12*sin(4*u));lens.scale.setScalar(1.41+.055*sin(2*u));
 rims.forEach((p,i)=>{
  const f=d-i;p.visible=t>start-.32&&f>-3.2&&f<1.05;
  const dist=12*(1-f);p.position.set(0,0,z-dist);p.scale.setScalar(1.87*ss(start-.32,start+.12,t)*ss(-3.2,-2.5,f));
  p.rotation.set(.13*sin(PI*f),.15*sin(PI*f),d*.63+i)
 });
 light.visible=true;light.position.set(2*sin(PI*d),2*cos(PI*d),1.4);light.intensity=3+2*sin(d*PI*2);
 sun.position.set(-6+10*sin(d*PI),5,8)
}
shots.push(['lens',A('lens'),dive,t=>title('虫眼鏡で','10倍ずつ',INK,BLU,pop(t,P('lens',1)))],
 ['fall',A('fall'),dive,t=>{const G=g.createLinearGradient(0,0,0,680);G.addColorStop(0,'rgba(220,232,238,.93)');G.addColorStop(.8,'rgba(220,232,238,.9)');G.addColorStop(1,'rgba(220,232,238,0)');g.fillStyle=G;g.fillRect(0,0,1080,680);const n=Math.min(6,1+Math.floor(depth(t)));title(10**n+'倍',t<P('fall',1)?'すき間は？':t<A('digits')?'1目盛り？':t<P('digits',1)?'1目盛り未満':'次も9',BLU,INK)}],
 ['none',A('none'),dive,t=>title('すき間','＝0',INK,RED,pop(t,A('none')))]);
// A single bar has two names. The teaser traces two roots of a parabola.
const arc=group();
box(arc,ink,4.5,.055,.1,0,0,0);box(arc,ink,.055,3.5,.1,0,.32,0);
const pts=Array.from({length:81},(_,i)=>{let x=(i-40)*.05;return V(x,.8*x*x-1.25,.1)});
mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),96,.068,12),blue,arc);
const balls=[-1,1].map(()=>mesh(new T.SphereGeometry(.177,32,24),red,arc));
for(const id of ['tags','close'])shots.push([id,A(id),t=>{
 const u=t-A(id);bar(t,{rule:true,tilt:-.54+.22*sin(t*2),roll:.046*sin(3*t)});
 actor(t,id==='tags'?'direct':'dance',.58*sin(2*t),3.81,.61);view(t,18.72+.48*cos(2*t),3*sin(1.6*t))
},t=>id==='tags'?title('名札は2つ',same,INK,RED,pop(t,P('tags',1))):title(same,'最後の9はない',INK,INK,pop(t,P('close',1)-.35))]);
shots.push(['next',A('next'),t=>{
 const u=t-A('next');arc.visible=true;arc.position.y=2.55;arc.rotation.y=.42*cos(u*1.9);
 balls.forEach((o,i)=>{let x=(i?1:-1)*(2-.75*ss(.12,1.54,u));o.position.set(x,.8*x*x-1.25,.21);o.scale.setScalar(1+.3*sin(6*u)**2)});
 view(t,17.6+.58*sin(t*2),-.5,2.92)
},t=>{title('解の公式',t<P('next',2)-.1?'答えが2つ？':'',INK,RED,pop(t,P('next',1)));button(t,P('next',2))}]);
run(shots,()=>pieces.forEach(p=>p.scale.setScalar(1)));
