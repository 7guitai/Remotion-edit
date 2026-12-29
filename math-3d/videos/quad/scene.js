import {THREE,V,clamp,lerp,ss,eOut,put,A,P,Z,TM,ICE,INK,RED,BLU,WH,fonts,S,g,label,reg,mesh,rbox,mat,look,kick,pop,tx,button,run,rv,cam,sun,hemi,ren} from '/core.js';
await fonts('x²＋6x＝16 ±Σ abc 解の公式 どこから来た？幅 庭 もう一つ 左右 正方形 乗 次は 両辺 面積 角 半分 長さ');
const pi=Math.PI,sn=Math.sin,cs=Math.cos,group=()=>reg(new THREE.Group());
const title=(s,b)=>{tx(s,540,b?285:380,162,INK,{max:960});if(b)tx(b,540,520,146,INK,{max:960})};
const box=(p,x,y,z,w,h,d,c,r=.13)=>{let m=mesh(rbox(w,h,d,r),mat(c),p);m.position.set(x,y,z);return m};
const H=.46;
function tile(w,d,c){
 const p=group();
 box(p,0,H/2,0,w,H,d,c,.17);
 const grid=mat(c);grid.color.lerp(new THREE.Color(WH),.14);
 for(let i=1;i<w;i++)box(p,i-w/2,H,0,.014,.007,d-.14,ICE).material=grid;
 for(let j=1;j<d;j++)box(p,0,H,j-d/2,w-.14,.007,.014,ICE).material=grid;
 p.stamps={};
 return p
}
const small=tile(2,2,INK),right=tile(3,2,BLU),bottom=tile(3,2,BLU),cap=tile(3,3,RED);
function place(p,x,z,txt,y=0,r=0,size=1.55){
 p.visible=true;p.position.set(x,y,z);p.rotation.set(0,r,0);p.scale.y=1;
 if(txt&&!p.stamps[txt]){
 const l=label(txt,size,WH,365,480);l.position.y=H+.02;l.rotation.x=-pi/2;p.add(l);p.stamps[txt]=l}
 for(const [s,l] of Object.entries(p.stamps)){l.visible=s===txt;l.rotation.z=-r}
}
const view=(d,a,b,y=.33,z=0,j=0)=>{look([d*cs(a)*sn(b),y+d*sn(a),z+d*cs(a)*cs(b)],[j,y+j*.7,z]);S.fog.near=36;S.fog.far=80};
const proj=(x,y,z)=>{const v=V(x,y,z).project(cam);return [540*(1+v.x),960*(1-v.y)]};
function measure(x,z,X,Z,s,c=INK){
 const a=proj(x,H,z),b=proj(X,H,Z),dx=x===X?15:0,dy=dx?0:15;
 g.save();g.strokeStyle=c;g.lineWidth=6;g.beginPath();
 for(const [u,v] of [a,b]){g.moveTo(u-dx,v-dy);g.lineTo(u+dx,v+dy)}
 g.moveTo(...a);g.lineTo(...b);g.stroke();g.restore();tx(s,(a[0]+b[0])/2,(a[1]+b[1])/2+31,100,c)
}
const dust=Array.from({length:48},()=>reg(new THREE.Mesh(new THREE.SphereGeometry(1,12,8),new THREE.MeshStandardMaterial({color:ICE,roughness:1,transparent:true,depthWrite:false}))));
const ring=reg(new THREE.Mesh(new THREE.RingGeometry(.96,1,96),new THREE.MeshBasicMaterial({color:WH,transparent:true})));ring.rotation.x=-pi/2;
function slam(u){
 const v=clamp(1+u/.69),bounce=Math.max(0,u),h=u<0?3.5+.36*ss(-1,-.69,u)-3.86*v*v:Math.abs(sn(15*u))*.29*Math.exp(-6*u);
 place(cap,1,1,'9',h,.28*(1-ss(.03,.9,v)),2.2);
 cap.rotation.x=-.19*(1-ss(.15,.88,v));cap.scale.y=1-.18*sn(33*bounce)*Math.exp(-9*bounce);
 sun.position.set(-9,10,5);hemi.intensity=1.25-.58*(1-ss(-.12,.09,u));sun.intensity=2.05+1.95*Math.exp(-16*Math.abs(u));
 if(u<0||u>1)return;
 ring.visible=true;ring.position.set(1,.51,1);ring.scale.setScalar(1.4+3*eOut(u));ring.material.opacity=(1-u)**3;
 dust.forEach((m,i)=>{const a=i*2.4,r=1.48/Math.max(Math.abs(sn(a)),Math.abs(cs(a)))+eOut(u)*(1+rv(i)*1.95),s=(.18+.29*rv(i+7))*(.85+u);
 m.visible=true;m.position.set(1+r*cs(a),.18+u*(.55+rv(i+8)),1+r*sn(a));m.scale.set(s,s*.68,s);m.material.opacity=.95*(1-u)**2})
}
function L(num=false){
 place(small,-1.5,-1.5,num?'4':'x²');place(right,1,-1.5,num?'6':'3x');place(bottom,-1.5,1,num?'6':'3x',0,pi/2)
}
const impact=Z('corner')+.08,cut=P('split',1),join=P('fit',1);
const ghost=group();
for(let i=0;i<4;i++)for(let j=0;j<10;j++){
 const s=i<2?-.5:2.5,p=-.35+j*.3;box(ghost,i%2?s:p,.018,i%2?p:s,i%2?.04:.19,.03,i%2?.19:.04,RED)
}
function start(t){
 const u=t-.48,k=ss(-.22,1.45,t);L(true);slam(u);
 view(25.4-4.6*k,.5+.64*k,.49*(1-k)-.04,1.36-1.03*k,0,kick(t,.48,.18))
}
function pieces(t){
 const q=ss(A('area'),A('split'),t),f=ss(cut,cut+.56,t),a=ss(join-.2,join+.55,t),b=ss(join+.14,join+1.14,t);
 const x=lerp(0,-1.5,ss(join-.48,join+.05,t)),z=lerp(-1.46,-1.5,a),s=.25*f;
 place(small,x,z,'x²',.65*(1-q)+.67*sn(pi*a));
 place(right,lerp(1.5+s,1,a),lerp(1.15,-1.5,a),f?'3x':'',1.02*sn(pi*a));
 place(bottom,lerp(-1.5-s,-1.5,b)+.38*sn(pi*b),lerp(1.15,1,b)+.15*sn(pi*b),f?'3x':'', .82*sn(pi*b),pi/2*b);
 view(26.5-1.3*f-4.3*b+2.6*sn(pi*b)+.4*sn(t*2),1.15+.22*q-.32*sn(pi*b),.055*(1-q)+.08*sn(pi*b),.25)
}
const base=[['x²',INK],['＋',INK],['6x',BLU],['＝16',INK]];
function piecesText(t){
 const f=t>=cut;
 title(t<A('split')?base:f?[['6',BLU],['＝3＋3',INK]]:[['6x',BLU],['＝6×x',INK]]);
 if(!f){tx('6x',...offset(proj(0,H,1.15),42),150,WH,{halo:0});measure(-3,2.58,3,2.58,'6',BLU);measure(-3.43,.15,-3.43,2.15,'x')}
 else if(t<join-.48){measure(-3.25,2.57,-.25,2.57,'3',BLU);measure(.25,2.57,3.25,2.57,'3',BLU)}
}
const offset=([x,y],n)=>[x,y+n];
function missing(t){
 L();const u=t-impact,k=ss(-1.65,-1,u)-ss(.03,1.08,u);
 ghost.visible=u<0;ghost.position.y=.025+.02*sn(8*t);
 if(u>=-1.23){slam(u);cap.position.x+=7*(1-ss(-1.23,-.94,u))}
 view(21.1+4.0*k+.38*sn(t*2),1.18-.71*k,.04*sn(t)+.43*k,.3+1.02*k,0,kick(t,impact,.21))
}
const axis=group(),balls=[RED,BLU].map(c=>reg(mesh(new THREE.SphereGeometry(.33,28,18),mat(c))));
box(axis,0,.65,0,11.8,.14,.32,INK);
for(let i=-5;i<=5;i++)box(axis,i,.68,0,.11,i%5?.42:.75,.34,INK);
const arcs=[RED,BLU].map((c,i)=>{
 const pts=Array.from({length:65},(_,n)=>{let u=n/64;return V((i?-5:5)*u,1.37+11*u*(1-u),0)});
 const curve=new THREE.CatmullRomCurve3(pts),m=reg(mesh(new THREE.TubeGeometry(curve,64,.065,8),mat(c)));m.lengths=curve.getLengths(200);return m
});
function jumps(t){
 const check=t>=A('check'),r=t-A('roots');
 axis.visible=true;view(44.6+1.25*sn(1.8*r),.13,.07*sn(r),2.23);S.fog.near=55;
 balls.forEach((m,i)=>{
 const v=clamp((r-.72-i*.94)/.81),a=arcs[i];a.visible=v>0;a.geometry.setDrawRange(0,Math.round(64*a.lengths[Math.round(v*200)]/a.lengths[200])*48);
 m.visible=!i||v>0;m.position.set((i?-5:5)*v,1.38+11*v*(1-v)+.14*Math.abs(sn(5*r))*(v===1?1:0)+.45*(check?Math.max(0,sn(6*r+i*pi)):0),0)
 })
}
function numberText(t){
 const r=t-A('roots'),solve=t>=A('solve'),check=t>=A('check');
 if(check){
 const end=t>P('check',1);
 title([[end?'4＋12':'2²＋6×2',RED],['＝16',INK]],[[end?'64−48':'(−8)²＋6×(−8)',BLU],['＝16',INK]])
 }else if(solve)title([['5−3',RED],['＝2',INK]],[['−5−3',BLU],['＝−8',INK]]);
 else title('(x＋3)²＝25',r<.75?'x＋3＝？':r<2.1?[['5²',RED],['＝',INK],['(−5)²',BLU],['＝25',INK]]:[['x＋3＝',INK],['±5',RED]]);
 for(const i of [0,1,-1]){
 const c=i===0?INK:i>0?RED:BLU,k=i===0?1:pop(t,A('roots')+(i>0?1.48:2.42));
 tx(i===0?'−3':i>0?'2':'−8',...offset(proj(5*i,.2,0),145),132,c,{k});
 if(i)tx(i>0?'＋5':'−5',...offset(proj(i*2.5,4.15,0),-48),126,c,{k:pop(r,i>0?.72:1.66)})
 }
}
function formula(t){
 tx(t<P('rule',1)?'ax²＋bx＋c＝0':'解の公式',540,285,132);
 g.save();g.translate(540,520);g.scale(.96,.96);
 tx('x=',-395,46,146);tx('−b',-170,-14,135);tx('±',-13,-14,138,RED,{halo:0,k:1+.07*sn(6*t)});
 tx('b²−4ac',310,-12,126,INK,{max:355});tx('2a',120,146,131);
 g.strokeStyle=INK;g.lineWidth=12;g.lineJoin='round';g.beginPath();g.moveTo(-280,18);g.lineTo(500,18);g.moveTo(58,-86);g.lineTo(85,-25);g.lineTo(111,-154);g.lineTo(498,-154);g.stroke();g.restore()
}
const stairs=group();
for(let i=0;i<4;i++)for(let j=0;j<=i;j++){
 const b=box(stairs,(i-1.5)*1.03,j+.5,0,.99,.98,1,i===3?RED:BLU);
 b.delay=.14*i+.12*j;b.base=b.position.y
}
const shots=[
 ['q',0,start,t=>title('解の公式',[['答えが',INK],['2つ？',RED]])],
 ['ans',A('ans'),t=>{L();place(cap,1,1,'9',.9*sn(pi*ss(A('ans'),Z('ans'),t)),0,2.2);view(21.8,.99+.15*sn(t*2),.14*sn(t*2))},t=>title('解の公式','どこから来た？')],
 ['area',A('area'),pieces,piecesText],
 ['corner',A('corner')-.22,missing,t=>{
 if(t<A('add')){title([['3×3',INK],['＝9',RED]]);if(t<impact-1.25){tx('?',...offset(proj(1,.1,1),60),210,RED);measure(-.5,-2.97,2.5,-2.97,'3',BLU);measure(-2.82,-.5,-2.82,2.5,'3',BLU)}}
 else if(t<P('add',1))title([['x²＋6x',INK],['＋9',RED],['＝16',INK],['＋9',RED]]);
 else title('(x＋3)²＝25');
 if(t>=A('add')){measure(-2.5,-2.93,-.5,-2.93,'x');measure(-.5,-2.93,2.5,-2.93,'3',BLU)}
 }],
 ['side',A('side'),t=>{L(true);place(cap,1,1,'9',0,0,2.2);view(21.8+.5*sn(2*t),.93+.09*sn(t*2),.06*sn(t),.38,-.11)},t=>{
 title(t>P('side',1)?[['x＝5−3＝',INK],['2',RED]]:'x＋3＝5');
 measure(-2.5,-2.98,-.5,-2.98,t>P('side',1)?'2':'x',RED);measure(-.5,-2.98,2.5,-2.98,'3',BLU)
 }],
 ['why',A('why'),t=>{put(0,V(0,0,0),.25*sn(4*t),'shrug',t,{s:1.34,face:'shock'});look([.7*sn(t*2),2.2,12.4-.55*sn(2*t)],[0,1.38,0])},t=>title('x＝2','もう1つは？')],
 ['roots',A('roots'),jumps,numberText],
 ['use',A('use'),t=>{L(true);place(cap,1,1,'9',0,0,2.2);view(22.2,.98+.11*sn(t*2),.13*sn(t*2),.4,-.1)},t=>{title([['幅は',INK],[' 2m',RED]]);measure(-2.5,-2.98,-.5,-2.98,'2',RED)}],
 ['rule',A('rule'),t=>{const v=t-A('close');L();place(cap,1,1,'9',v<0?0:1.35*sn(pi*ss(0,1.4,v)),0,2.2);view(22.4+.42*sn(2*t),.66+.075*sn(t*2),.145*sn(2*t),.85)},formula],
 ['next',A('next'),t=>{const u=t-A('next');stairs.visible=true;stairs.position.x=-.55;stairs.rotation.y=.35*sn(u*1.7);
 for(const b of stairs.children){const q=clamp((u+.3-b.delay)/.46);b.visible=q>0;b.position.y=b.base+1.12*(1-q*q)+.09*Math.abs(sn(u*4+b.delay*4))}
 put(0,V(2.23,0,.55),-.51,u>2?'cheer':'direct',t,{s:1.1,side:-1});look([1.2*sn(u),4.6,22.8-.45*sn(2*u)],[0,1.92,0])},t=>{tx([['次は ',INK],['Σ',RED]],540,285,196);if(t<P('next',2)-.1)tx('何を足すの？',540,520,138,INK,{k:pop(t,P('next',1))});button(t,P('next',2))}]
];
sun.shadow.mapSize.set(1024,1024);
run(shots,()=>{hemi.intensity=1.25;sun.intensity=2.15});
