export const FAST=[];
export default function(X){const {K,A,Aset,B,Bset,C3,Cset,D3,Dset,fold,F,G3,SH,OV,L,C,END,lie,PR,LIE,CURL,Hh,PO,mixP,stars,puff,boom,text,g2,V,pal}=X;const {THREE,cl,lerp,ss,out,back,spr,fall,shot,kick,W,H,cam}=K;const PI=Math.PI,sin=Math.sin,cos=Math.cos,abs=Math.abs;
const fast=(a,b)=>FAST.push([a,b]);const SIT=(t,o={})=>PO.sit(t,{hip:[0,.5,0],...o});
// water splash: drops thrown from (x,y,z)
const splash=(s,t,a,x,y,z,n=40,p=1,T=.9)=>{for(let i=0;i<n;i++){const u=t-a-(i%5)*.03;if(u<0||u>T)continue;const q=i*2.4,v=(.5+.9*((i*.37)%1))*p,w=(1.6+1.6*((i*.61)%1))*p;s.P.put(x+cos(q)*v*u,y+w*u-3.2*u*u,z+sin(q)*v*u*.8,(.10+.12*((i*.77)%1))*p*(1-u/T*.5),0x2fa8ff,.95*cl((T-u)*5),false)}};
const fire=(s,t,x,y,z,k=1,n=22)=>{for(let i=0;i<n;i++){const u=(t*1.7+i/n)%1;s.P.put(x+.14*k*sin(i*9+t*6),y+u*.75*k,z+.08*sin(i*5),(.38*(1-u)+.08)*k,u<.3?0xffd030:u<.6?0xff8a10:0xe8380c,.9*(1-u),false)}};
const smoke=(s,t,x,y,z,n=14,r=.25,h=1.2,c=0xe8e8ee,al=.55)=>{for(let i=0;i<n;i++){const u=(t*.55+i/n)%1;s.P.put(x+r*u*sin(i*7+t),y+h*u,z+r*u*cos(i*5),.14+.4*u,c,al*(1-u)*cl(u*8),false)}};
const sweat=(t)=>({head:[.1*sin(t*20),0,.05*sin(t*17)]});
// 1 hook : frame 0 = being thrown off the home toilet in the aisle
const h3=C('hook',3)-.02;const FLY=(t)=>({hip:[0,.62,0],lf:[-.3,.3,.3],rf:[.3,.25,.35],lh:[-.45,1.5,.1],rh:[.45,1.5,.1],head:[0,-.1,.12]});
const hc=[[0,[.28,1.25,1.75],[0,.98,-.2],46],[.4,[.5,1.3,2.5],[0,1.0,-.1],46],[1,[-.35,1.45,3.7],[0,1.25,-.2],46]];
SH.hook=(t,S,E)=>{const k=ss(t,.15,.6),j=(1-k);Aset(t,.07*j*cos(t*14));A.g.at(0,.18*j,0,0,.85).pose(mixP(FLY(t),SIT(t,t>h3?{lh:[-.38,1.3,.1],rh:[.38,1.3,.1]}:{lh:[-.2,.62,.3],rh:[.2,.62,.3]}),k)).face(t<.35?'shock':t<h3?'smile':'happy');A.p.forEach((a,i)=>a.face(t<h3?'shock':'flat'));
 if(t<.7)splash(A,t+.28,0,0,.42,.05,34,.8);A.sg.visible=t>h3-.3;A.sg.position.set(0,lerp(3.2,1.86,fall(t,h3-.28,.28)),.0);A.sg.rotation.z=t>h3?.1*Math.exp(-(t-h3)*5)*cos((t-h3)*22):0;puff(A,t,h3,0,1.86,.1,10,.9);shot(t,S,E,hc,.01,.03*j+kick(t,h3,.05));return A};
fast(h3-.28,h3+.04);OV.hook=t=>{boom('ガタッ!',870,200,120,t,-.02,.5,{rot:.12});boom('ドンッ!',800,760,120,t,h3,.5,{rot:.12})};
// 2 slosh
const s1=C('slosh',1)-.4;
SH.slosh=(t,S,E)=>{const k=ss(t,s1-.1,s1+.15);const r=.2*k*sin((t-s1)*6.2+.4);Aset(t,r);A.g.at(.1*sin(t*9)*k,.22*abs(sin((t-s1)*6))*k,0,.2*sin(t*8)*k,.85).pose(mixP(SIT(t),{...FLY(t),lh:[-.4,1.1+.3*sin(t*15),.25],rh:[.4,1.1-.3*sin(t*15),.25]},k)).face(t<s1?'n':t<s1+.9?'shock':'cry');A.p.forEach((a,i)=>a.pose(PO.sit(t,k>.3?{lh:[-.3,1.45,.1],rh:[.3,1.45,.1],head:[i%2?-.5:.5,0,.2*sin(t*9+i)]}:{})).face(k>.3?(i%2?'shock':'cry'):'n'));
 A.t.w.visible=t<s1+.3;for(const a of[s1,s1+.45,s1+.95])splash(A,t,a,0,.45,.05,64,1.45);shot(t,S,E,[[0,[-.2,1.45,3.2],[0,.95,0],46],[.3,[.05,1.4,2.9],[0,.95,0],48],[1,[.15,1.15,2.1],[0,.9,0],52]],.01,k*.03);return A};
fast(s1,s1+.35);OV.slosh=t=>{boom('ザッパーン!',540,430,170,t,s1+.05,.75);boom('ビチャッ',270,1000,130,t,s1+.85,.5,{c:'#7fd4ff'})};
// 3 dry : bowl close, home toilet becomes a steel one
const d1=C('dry',1)+.05;
SH.dry=(t,S,E)=>{const h=t<d1;Bset({home:h});if(h){B.h.w.visible=true;B.h.w.position.y=lerp(.35,.24,ss(t,S+.3,d1-.1));const q=1-.45*ss(t,S+.3,d1-.1);B.h.w.scale.set(q,1,1.25*q)}else{const k=spr(t,d1,20,8);B.r.t.scale.set(1+.15*(1-k),.7+.3*k,1);puff(B,t,d1,-.27,.4,-.6,12,.7)}if(t>d1+.3)for(let i=0;i<6;i++)B.P.put(-.27+.1*sin(i*2),.36,-.84+.1*cos(i*2),.05,0x7fd4ff,.9);
 B.g.at(.3,.0,-.5,-.8,.8).pose(h?PO.stand(t,{lean:.35,lh:[-.3,.9,.3],rh:[.25,1.1,.4]}):PO.stand(t,{rh:[.45,1.45,.3],lh:[-.25,.8,.1]})).face(h?'sad':'happy');shot(t,S,E,[[0,[-.35,1.8,1.5],[-.03,.6,-.65],46],[.5,[-.25,1.75,1.35],[-.03,.6,-.65],46],[1,[.1,1.6,2.1],[0,.68,-.6],46]],.008,kick(t,d1,.04));return B};
OV.dry=t=>boom('ポンッ!',560,420,170,t,d1,.55);
// 4 stuck
const u1=C('stuck',1);
SH.stuck=(t,S,E)=>{Bset();B.r.t.scale.set(1,1,1);B.r.t.l.rotation.x=-.12;B.q.at(-.27,.27+.02*abs(sin(t*8)),-.84,.62,.15*sin(t*3),0,-.55);B.q.sad(0);const p=abs(sin(t*9));B.g.at(.3,0,-.5,-.75,.8).pose(PO.stand(t,{lean:.3,rh:[.12,.95-.1*p,.5],lh:[-.34,.98,.3]})).face(t<u1?'n':t<u1+.9?'grit':'cry');
 B.g.visible=t>=u1;if(t<u1)shot(t,S,u1,[[0,[-.3,1.5,.25],[-.25,.36,-.75],46],[1,[-.27,1.15,-.1],[-.27,.36,-.8],44]],.006);else shot(t,u1,E,[[0,[-.4,1.55,1.7],[0,.62,-.6],46],[1,[-.25,1.5,1.3],[.0,.66,-.6],46]],.008,.008);return B};
OV.stuck=t=>{boom('どーん',540,560,160,t,L.stuck.S+.1,.65,{c:'#ffd9a0'});for(let i=0;i<4;i++)boom('カチッ',[800,300,820,290][i],[620,540,860,760][i],105,t,u1+.1+i*.28,.26,{c:'#fff',rot:i%2?-.15:.15})};
// 5 suck
const k1=C('suck',1)+.05;
SH.suck=(t,S,E)=>{Bset();const u=cl((t-k1)/.3),sp=Math.max(0,t-S-.2);B.q.at(-.27+.05*sin(sp*26)*(1-u),lerp(.26,.02,u*u),-.84+.05*cos(sp*26)*(1-u),.62*(1-.75*u),sp*sp*26,0,-.5*(1-u));B.q.sad(1);if(u>=1)B.q.visible=false;B.g.at(.28,0,-.3,-1.0,.82).pose(PO.stand(t,{lean:.35,lh:[-.05,.75,.55],rh:[.25,.9,.45]}))
 .face('shock');B.g.visible=false;for(let i=0;i<46;i++){const v=(t*2.6+i/46)%1,q=i*2.4+v*5,r=.5*(1-v)+.02;B.P.put(-.27+cos(q)*r,.42+.55*(1-v)-.1*v,-.84+sin(q)*r,.05+.06*(1-v),0xbfe8ff,.75*cl(v*5),false)}shot(t,S,E,[[0,[-.1,1.75,.5],[-.22,.45,-.78],46],[.5,[-.25,1.35,-.15],[-.27,.35,-.82],46],[1,[-.27,1.0,-.45],[-.27,.3,-.84],48]],.006,.012);return B};
fast(k1,k1+.3);OV.suck=t=>boom('シュゴッ!!',540,470,200,t,k1,.9,{rot:-.08});
// 6 press : x-ray plane
const p1=C('press',1),p2=C('press',2)-.05;
SH.press=(t,S,E)=>{Cset({x:1});const s=C3;s.pl.rotation.z=.03*sin(t*1.5);s.pl.position.y=.05*sin(t*2);s.c.forEach((c,i)=>c.position.z=((i*7.1%18)-t*5+80)%20-13);s.g.at(0,-.2,.55,-.6,.42).pose(SIT(t,{lh:[-.38,1.2,.2],rh:[.38,1.2,.2]})).face('smile');s.pe.visible=t>p2;const k=out(t,p2,.25);s.pe.scale.setScalar(1);
 for(let i=0;i<90;i++){const z=-2.3+4.9*((i*.377+t*.03)%1),q=i*2.4+t*.8,r=.12+.36*((i*.618)%1);s.P.put(cos(q)*r,sin(q)*r+.06,z,.075,0xff8a1f,.95,false)}for(let i=0;i<14;i++)s.P.put(-2.2+4.4*((i*.37)%1),-1.6+3*((i*.61)%1),4-((t*5+i*1.3)%9),.085,0xffffff,.95,false);
 if(t>p2)for(let i=0;i<20;i++){const u=(t*2.2+i/20)%1;s.P.put(.06*sin(i*4),-.75-.3*u,-3.3-1.5*u,.1+.2*u,0xffa53a,.9*(1-u),false)}
 shot(t,S,E,[[0,[4.6,1.0,3.4],[0,-.05,.7],44],[.45,[4.4,.5,1.4],[0,-.1,-.1],44],[.72,[3.8,.1,-.9],[0,-.3,-1.9],44],[1,[3.0,-.1,-2.4],[0,-.45,-2.9],44]],.01,kick(t,p2,.05));return s};
OV.press=t=>{if(t>S0('press')+.25&&t<p1+.7){const a=cl((t-S0('press')-.25)*8);g2.save();g2.globalAlpha=a*cl((p1+.7-t)*8);text('外 うすい',760,360,92,{c:'#fff',ol:'#1560b0'});text('中 ぎゅうぎゅう',470,1120,92,{c:'#ff9a2a',ol:'#3a1800'});g2.restore()}boom('スポッ!',330,520,150,t,p2+.02,.6)};
const S0=id=>L[id].S;
// 7 speed : pipe ride
const v1=C('speed',1)-.05;
SH.speed=(t,S,E)=>{const s=G3;s.tx.offset.y=-(t-S)*7;const q=s.q;const k=ss(t,v1,v1+.25);q.at(.14*sin(t*7),-.34+.1*sin(t*9),-1.2+.5*k+.15*sin(t*5),1.15,.25*sin(t*6),.35*sin(t*7));q.sad(t<v1?1:0);s.qq.forEach((m,i)=>{const z=-9+((t*13+i*3.3)%11);m.position.set(.6*cos(i*2.2+t),.55*sin(i*2.2+t),z);m.rotation.set(t*9+i,t*5,i)});for(let i=0;i<40;i++){const z=-16+((t*34+i*3.1)%18),a=i*2.4;for(const d of[0,.25,.5])s.P.put(.92*cos(a),.92*sin(a),z-d,.09,0xfff6d8,.8-d,false)}
 shot(t,S,E,[[0,[.25,.15,1.5],[0,-.1,-2],58],[.3,[-.2,.3,1.2],[0,-.05,-2],66],[1,[.2,.0,1.0],[0,-.05,-2],74]],.03,.03);return s};
fast(L.speed.S,L.speed.E);OV.speed=t=>{const n=Math.round(200*out(t,L.speed.S+.1,.75));if(t>L.speed.S+.08)text('時速'+n+'km',540,420,150+8*sin(t*40),{f:'DG',w:.13,c:'#fff',ol2:'#e8322b',rot:-.05})};
// 8 roar
const r1=C('roar',1);
SH.roar=(t,S,E)=>{Bset();B.r.t.l.rotation.x=-.12;const g=B.g;const n=t<r1;const sh=n?.02*sin(t*70):0;g.at(.1+sh,0,-.2,n?.15:-.1,.85).pose(n?PO.stand(t,{lean:-.05,lh:[-.3,1.5,.1],rh:[.3,1.5,.1],el:[0,-.2,.4],hip:[0,.72,0]}):PO.point(t,-.45,1.15,.1)).face(n?'grit':'smile');if(n)for(let i=0;i<5;i++){const u=(t*2.4+i/5)%1;for(let j=0;j<22;j++){const a=j/22*6.28;B.P.put(-.27+cos(a)*(.15+.9*u),.5+.2*u+sin(a)*(.15+.9*u),-.7+.5*u,.07,0xffffff,.55*(1-u),false)}}
 shot(t,S,E,[[0,[.35,1.1,1.9],[0,.95,-.4],48],[.62,[-.1,1.15,1.7],[.02,.98,-.4],50],[.66,[-.5,1.25,2.2],[-.02,.95,-.5],46],[1,[-.3,1.25,2.4],[-.02,.95,-.5],46]],.008,n?.022:0);return B};
OV.roar=t=>boom('ゴォォォッ!!',540,290,165,t,L.roar.S+.02,r1-L.roar.S,{c:'#fff',ol2:'#1c5fd0',rot:-.05});
// 9 fall
const f1=C('fall',1)-.1,f2=C('fall',1)+.62;
SH.fall=(t,S,E)=>{const s=F;s.pl.sh.visible=true;s.pl.gl.visible=false;s.q.sad(1);s.b.at(-.95,0,-.6,.5,Hh);
 if(t<f1){s.a.visible=s.b.visible=false;const u=t-S;s.pl.visible=true;s.pl.rotation.y=.25;s.pl.position.set(.3+u*.25,16+.1*sin(t*3),-2+u*1.6);const k=u-.35;s.q.at(.15,15.45-.9*Math.max(0,k)**2,-3.1+u*1.4,k>0?.8:.001,t*3,t*6);shot(t,S,f1,[[0,[2.3,15.3,1.8],[.2,15.8,-1.6],46],[1,[1.5,14.9,1.3],[.15,14.75,-1.5],46]],.02);return s}
 s.pl.visible=false;const hit=t>f2;const d=t-f2;const y0=1.52;s.a.at(0,0,0,.15,Hh).pose(hit?PO.stand(t,{hip:[0,.8-.25*Math.exp(-d*6)*abs(cos(d*16)),0],lh:[-.4,.95,.15],rh:[.4,.95,.15]}):PO.stand(t,{rh:[.2,1.0,.3],head:[0,-.5*ss(t,f1+.25,f1+.5),0]})).face(hit?(d<.5?'shock':'cry'):t>f1+.35?'n':'smile');s.q.at(0,hit?y0-.1*Math.exp(-d*6)*abs(cos(d*16)):lerp(9,y0,cl((t-f1)/(f2-f1))**1.5),.0,1.0,hit?.15:t*3,hit?.06*sin(t*9):(t-f1)*9);s.q.sad(hit?0:1);s.b.pose(PO.point(t,.5,1.5,.3)).face(hit?'happy':'n');if(hit)stars(s,t,f2,0,1.6,.2,12,.7,0xffb060);
 if(!hit)shot(t,f1,f2,[[0,[.9,.9,2.6],[0,1.9,0],50],[1,[.5,1.0,2.9],[0,1.5,0],46]],.01);else shot(t,f2,E,[[0,[.4,1.35,2.5],[0,1.35,0],44],[1,[.1,1.4,2.9],[-.1,1.25,0],44]],.01,kick(t,f2,.08));return s};
fast(f1,f2+.03);OV.fall=t=>{boom('ひゅ〜っ',330,560,130,t,L.fall.S+.45,.8,{c:'#fff',ol2:'transparent'});boom('ベチャッ!',560,420,190,t,f2,.75)};
// 10 tank
const t1=C('tank',1);
SH.tank=(t,S,E)=>{Cset({x:1,tk:1});const s=C3;s.c.forEach((c,i)=>c.position.z=((i*7.1%18)-t*5+80)%20-13);s.q.forEach((q,i)=>{const a=S+.15+i*.27,u=t-a;if(u<0)return;const z=-2.28-.1*(i%3)*1.5,x=(i%2?.12:-.1);const k=cl(u/.28);q.at(lerp(0,x,k),lerp(-.25,-.43+(i>2?.15:0),k)+.25*sin(k*PI)-.0+.012*sin(t*6+i),lerp(-1.3,z,k),.42,PI*.5+.4*sin(t*2+i),.15*sin(t*4+i));q.sad(0)});
 shot(t,S,E,[[0,[3.4,.6,-.7],[0,-.15,-2.0],44],[.5,[2.7,.4,-2.1],[0,-.15,-2.45],44],[1,[2.3,.3,-2.7],[0,-.15,-2.55],44]],.008);return s};
OV.tank=t=>{for(let i=0;i<4;i++)boom('ポチャッ',[300,790,330,780][i],[620,520,860,790][i],105,t,L.tank.S+.4+i*.3,.3,{c:'#ffd9a0',rot:i%2?.14:-.14})};
// 11 ground
const g1=C('ground',1),g2_=C('ground',2)-.05;
SH.ground=(t,S,E)=>{if(t<g1){Cset({ap:1});shot(t,S,g1,[[0,[4.6,.4,7.4],[0,-.1,.6],44],[1,[3.8,-.3,6.4],[0,-.1,.8],44]],.01);return C3}
 Bset();B.q.at(-.27,.27,-.84,.62,.2*sin(t*2),0,-.5);B.q.sad(0);const p=abs(sin(t*11));B.g.at(.3,0,-.5,-.75,.8).pose(PO.stand(t,{lean:.3,rh:[.15,.98-.12*p,.5],lh:[-.34,.98,.3]})).face(t<g2_?'n':'angry');shot(t,g1,E,[[0,[-.25,1.6,.9],[-.1,.5,-.72],46],[.5,[-.35,1.55,1.3],[-.02,.6,-.65],46],[1,[-.45,1.5,1.7],[0,.68,-.6],46]],.008);return B};
OV.ground=t=>{boom('とうちゃく〜',560,470,150,t,L.ground.S+.15,.7,{c:'#fff',ol2:'#1c5fd0'});boom('シーン…',560,470,130,t,g1+.15,.8,{c:'#cfe0ff',ol2:'transparent',rot:0});boom('カチカチッ',780,760,110,t,g2_+.05,.7,{c:'#fff',rot:.12})};
// 12 pump
const m1=C('pump',1)-.05;
SH.pump=(t,S,E)=>{Cset({x:1,ap:1,tk:1,fan:1});const s=C3;const k=ss(t,S+.45,S+.9);s.fb.rotation.x=40*Math.max(0,t-S-.45)*k;s.fan.scale.setScalar(.3+.55*back(t,S+.02,.3));if(k>0)for(let i=0;i<30;i++){const u=(t*2+i/30)%1;s.P.put(.1*sin(i*3)*(1-u),lerp(-.35,.2,u),-2.55+.25*cos(i*5)*(1-u),.06,0xffa53a,.9*(1-u),false);s.P.put(.0,.5+.5*u,-2.5-.5*u,.08+.16*u,0xffffff,.6*(1-u),false)}
 const u=cl((t-m1-.1)/.55);s.q.forEach((q,i)=>{if(i<3){q.at(i%2?.1:-.1,-.43,-2.35-.15*i,.42,PI*.5+.3*sin(t*3+i))}});if(u>0){const p=s.pc.getPoint(u);s.q[3].at(p.x,u<1?p.y-.05:-.28,u<1?p.z:-2.45,u<1?.36:.42,PI*.5,u<1?t*14:0)}
 s.g.at(.0,-.5,-1.35,PI*.5,.42).pose(PO.point(t,.4,1.3,-.1)).face(t<m1?'n':'happy');shot(t,S,E,[[0,[2.3,.9,-2.2],[0,-.2,-2.45],46],[.42,[2.5,.7,-2.0],[0,-.25,-2.35],46],[1,[3.6,.5,-1.2],[0,-.4,-1.75],46]],.008,k*.008);return s};
OV.pump=t=>{boom('ブォォォン',560,440,150,t,L.pump.S+.45,.85,{c:'#fff',ol2:'#ff7a1f'});boom('シュゴッ!',620,520,170,t,m1+.35,.65)};
// 13 door
const o1=C('door',1)-.22,o2=C('door',1)+.5;
SH.door=(t,S,E)=>{Dset();const s=D3;const k=cl((t-o1)/.16);const open=-2.0*k*k+.16*(t>o1+.16?Math.exp(-(t-o1-.16)*7)*cos((t-o1)*30):0);s.sd.rotation.y=open;const hit=t>o1+.12;const d=t-o1-.12;s.a.at(lerp(1.5,-.42,ss(t,S+.3,o1+.05)),0,.72,hit?.25:-PI/2,Hh).pose(hit?{...PO.stand(t),lean:-.35*Math.exp(-d*1.5),lh:[-.4,1.35,.2],rh:[.3,1.45,.2]}:PO.walk(t*9)).face(hit?'dead':'smile');s.g.at(.12,0,-.45+.3*k,0,Hh).pose(PO.stand(t,{rh:[.32,1.1,.4],lh:[-.28,1.0,.25]})).face(hit?'shock':'n');s.g.visible=t>o1;if(hit)stars(s,t,o1+.13,-.45,1.35,.95,12,.6);
 shot(t,S,E,[[0,[.7,1.5,3.7],[0,1.02,0],46],[.45,[.4,1.45,3.5],[0,1.02,0],46],[1,[-.35,1.4,3.0],[-.12,1.05,.2],46]],.01,kick(t,o1+.13,.09));return s};
fast(o1,o1+.2);OV.door=t=>{boom('バンッ!',560,420,210,t,o1+.13,.7)};
// 14 fold
const e1=C('fold',1)-.1;
SH.fold=(t,S,E)=>{Dset({bf:1});const s=D3;const k=ss(t,e1-.25,e1+.1);fold(k+.04*(t>e1+.1?Math.exp(-(t-e1-.1)*8)*cos((t-e1)*30):0));s.a.at(lerp(-1.5,.9,cl((t-S)/(E-S))),0,1.05,PI/2,Hh).pose(PO.walk(t*9)).face('smile');s.g.at(.06,0,-.5,0,Hh).pose(t>e1?PO.cheer(t*.8):PO.stand(t)).face('happy');s.g.visible=k>.1;shot(t,S,E,[[0,[-.7,1.5,3.6],[0,1.02,0],46],[1,[.6,1.5,3.4],[0,1.02,0],46]],.01);return s};
OV.fold=t=>boom('パタンッ!',560,420,160,t,e1,.6);
// 15 faint
const q1=C('faint',0)+.55,q2=C('faint',1);
SH.faint=(t,S,E)=>{Dset({bf:1});const s=D3;s.dm.opacity=.3;s.dm.depthWrite=false;const k=fall(t,q1,.35);s.g.at(.05,0,-.55,.1*(1-k),Hh).pose(mixP(PO.stand(t,{head:[.2*sin(t*9),0,.15*sin(t*7)],lh:[-.1,1.5,.2],hip:[.05*sin(t*6),.8,0]}),{hip:[0,.18,.1],lean:-.15,side:.25,lf:[-.2,.06,.5],rf:[.2,.06,.5],lh:[-.42,.1,.2],rh:[.42,.1,.2],head:[.1,.3,.35]},k)).face(t<q1?'sad':'dead');const b=abs(sin(t*13));s.fa.at(.46,0,.6,-2.5,Hh).pose(t>q2-.2?PO.stand(t,{lh:[-.15,1.25,.35+.12*b],rh:[.15,1.25,.35+.12*(1-b)]}):PO.stand(t)).face('shock');s.fa.visible=t>q2-.25;
 shot(t,S,E,[[0,[.0,1.35,3.0],[0,.95,-.2],44],[.5,[-.15,1.3,3.1],[0,.85,-.2],44],[1,[-.5,1.35,3.5],[.12,.85,0],46]],.01,kick(t,q1+.33,.06));return s};
OV.faint=t=>{boom('バタッ!',540,470,170,t,q1+.3,.55);for(let i=0;i<3;i++)boom('ドンドン!',[760,330,770][i],[560,500,760][i],115,t,q2+.1+i*.3,.3,{c:'#fff',rot:i%2?-.14:.14})};
// 16 open
const w1=C('open',1);
SH.open=(t,S,E)=>{Dset({bf:1});const s=D3;const k=ss(t,w1-.1,w1+.25);fold(k);s.dm.opacity=1;s.l.intensity=2.2+2*k;const r=ss(t,w1+.55,w1+1.1);s.fa.at(lerp(.44,.46,k),0,lerp(.6,.55,k),lerp(-2.6,-1.9,k)+r*1.4,Hh).pose(t<w1?PO.stand(t,{lh:[-.1,1.35,.45],rh:[.2,.85,.1]}):mixP(PO.stand(t,{lh:[-.2,.9,.55],rh:[.2,.9,.55]}),PO.stand(t,{rh:[.3,1.5,.2],lh:[-.35,1.0,.2]}),r)).face(t<w1?'n':r>.5?'happy':'shock');
 s.g.visible=k>.05;s.g.at(lerp(0,-.3,r),0,lerp(-.55,.5,r),0,Hh).pose(mixP({hip:[0,.18,.1],lean:-.15,side:.25,lf:[-.2,.06,.5],rf:[.2,.06,.5],lh:[-.42,.1,.2],rh:[.42,.1,.2],head:[.1,.3,.35]},PO.stand(t,{lh:[-.3,1.45,.2],rh:[.25,.8,.1]}),r)).face(r>.5?'smile':'dead');if(k>0)for(let i=0;i<10;i++)s.P.put(-.3+.6*((i*.37)%1),.3+1.5*((i*.61+t*.1)%1),-.3,.07,0xffe9a0,.6*k);
 shot(t,S,E,[[0,[.3,1.45,3.1],[.14,.98,.2],46],[.45,[.1,1.45,3.3],[.1,.95,0],46],[1,[-.35,1.4,3.6],[.05,.9,.1],46]],.01,kick(t,w1,.04));return s};
OV.open=t=>{boom('カチャッ',330,520,140,t,w1-.1,.6,{c:'#fff'});boom('助かった〜',360,470,110,t,w1+1.05,.9,{w:.13,c:'#fff',ol2:'#1fa79c'})};
// 17 smoke
const cig=(x,y,z)=>{B.cig.visible=true;B.cig.position.set(x,y,z)};
SH.smoke=(t,S,E)=>{Bset({sn:0,l:1.1,d:1.3,h:.95});const a=B.x;a.at(-.27,0,-.72,.25,.85).pose(SIT(t,{rh:[.1,.98+.03*sin(t*3),.38],lh:[-.25,.6,.3],head:[.55*sin(t*2.6),0,0]})).face(t<C('smoke',1)+.3?'flat':'happy');cig(-.12,.92,-.35);smoke(B,t,-.12,.95,-.3,16,.3,1.2);shot(t,S,E,[[0,[.5,1.2,1.5],[-.15,.85,-.6],44],[.5,[.1,1.0,1.1],[-.2,.85,-.6],44],[1,[-.2,.95,.8],[-.22,.88,-.6],46]],.01);return B};
OV.smoke=t=>{boom('コソコソ…',380,470,120,t,L.smoke.S+.15,.9,{c:'#fff',ol2:'transparent'});boom('ぷは〜',760,500,140,t,C('smoke',1)+.35,.9,{c:'#fff',ol2:'transparent',rot:.1})};
// 18 sensor
const n1=C('sensor',1)-.35;
SH.sensor=(t,S,E)=>{Bset();const al=t>n1;const bl=al&&(t*7%1)<.55;B.r.sl.visible=bl;B.fl.color.set(0xff2a1a);B.fl.position.set(-.1,1.9,-.3);B.fl.intensity=bl?5:0;B.x.at(-.27,0,-.72,.15,.85).pose(SIT(t,al?{lh:[-.38,1.4,.1],rh:[.38,1.4,.1],head:[0,-.75,0]}:{rh:[.1,.98,.38],head:[0,-.2,0]})).face(al?'shock':'happy');cig(-.12,al?1.3:.92,-.35);smoke(B,t,-.14,1.0,-.45,18,.25,1.2);
 if(!al)shot(t,S,n1,[[0,[.25,1.25,.9],[-.22,1.95,-.6],50],[1,[.05,1.5,.5],[-.24,2.05,-.6],50]],.008);else shot(t,n1,E,[[0,[-.02,2.06,.0],[-.22,.7,-.66],62],[1,[.1,1.9,.35],[-.2,.8,-.62],60]],.008,.012);return B};
OV.sensor=t=>boom('ピピピピッ!!',540,430,170,t,n1,L.sensor.E-n1,{c:'#fff',ol2:'#ff2a1a',rot:-.06});
// 19 trash
const z1=C('trash',1)+.35,z2=C('trash',2)-.3;
SH.trash=(t,S,E)=>{Bset();const k=cl((t-z1)/.25);const f=ss(t,z2,z2+.35);B.r.fl.rotation.x=-.9*sin(cl((t-z1)/.45)*PI);const a=B.x;const bx=.43;B.fl.color.set(0xff6a1a);B.fl.position.set(.3,.7,.1);B.fl.intensity=f*(4+1.5*sin(t*31));if(f>0){fire(B,t,bx,.5,-.45,.6+1.0*f,30);smoke(B,t,bx,1.1,-.45,10,.4,1.0,0x3a3a44,.6*f)}
 a.at(lerp(-.05,-.32,f),0,-.25,lerp(.9,.7,f),.85).pose(t<z1?PO.stand(t,{rh:[.2,1.1+.05*sin(t*30),.35],lh:[-.35,1.1,.1],head:[.5*sin(t*12),0,0]}):f>0?PO.cheer(t*1.6):PO.stand(t,{lean:.35,rh:[.25,.72,.5],lh:[-.3,.9,.1]})).face(t<z1?'grit':f>0?'shock':'smile');if(t<z1+.25)cig(lerp(.2,bx,k),lerp(.95,.56,k),lerp(-.0,-.5,k));
 shot(t,S,E,[[0,[-.2,1.3,2.3],[0,.9,-.4],46],[.38,[-.1,1.25,2.0],[.08,.78,-.5],46],[.7,[-.2,1.2,2.2],[.06,.85,-.5],46],[1,[-.35,1.2,2.6],[.06,1.0,-.5],46]],.01,f*.02);return B};
OV.trash=t=>{boom('ポイッ',640,640,130,t,z1+.02,.5,{c:'#fff',rot:.1});boom('ボワッ!!',520,420,200,t,z2+.05,.95,{c:'#ffe12e',ol2:'#ff3b10'})};
// 20 ash
const a1=C('ash',1)-.03,a2=C('ash',2);
SH.ash=(t,S,E)=>{Dset({bf:1,ash:1});const s=D3;const k=back(t,a1,.25);s.ad.rotation.x=.75*cl(t<a1?0:k,0,1.2);s.at.scale.setScalar(t<a1?1:1+.5*Math.exp(-(t-a1)*4)+.35);const e=t>a2-.1;s.g.at(.36,0,.4,-.45,Hh).pose(e?PO.point(t,-.5,1.45,-.1,{rh:[.25,.8,.05],lh:[-.6,1.42,.05]}):PO.stand(t)).face(e?'happy':'n');s.b.at(-.98,0,.75,1.0,Hh).pose(PO.stand(t,{rh:[.1,1.3,.3]})).face('sad');s.b.visible=false;s.g.visible=e;
 if(!e)shot(t,S,a2-.1,[[0,[-.1,1.62,.95],[-.18,1.5,0],42],[.4,[-.05,1.55,.9],[-.18,1.42,0],42],[.55,[-.0,1.35,.85],[-.18,1.22,0],44],[1,[.1,1.35,1.0],[-.17,1.25,0],44]],.005,kick(t,a1,.02));else shot(t,a2-.1,E,[[0,[.1,1.45,2.7],[.06,1.05,.1],46],[1,[-.1,1.45,3.2],[.06,1.0,.1],46]],.01);return s};
OV.ash=t=>{boom('カパッ!',640,620,170,t,a1,.6)};
// 21 end
const y2=C('end',2)-.02;
SH.end=(t,S,E)=>{Bset();B.sg.visible=t>y2-.3;B.sg.position.y=lerp(3.6,2.42,fall(t,y2-.28,.28));B.sg.rotation.z=t>y2?.07*Math.exp(-(t-y2)*5)*cos((t-y2)*22):0;const c=t>y2-.1;B.g.at(.02,0,-.2,0,.85).pose(c?PO.cheer(t):PO.stand(t,{lh:[-.36,.95,.1],rh:[.36,.95,.1]})).face('happy');B.fa.at(-.47,0,.12,.25,.8).pose(c?PO.cheer(t+.3):PO.stand(t)).face('happy');B.x.at(.5,0,.15,-.25,.8).pose(PO.stand(t,{lh:[-.1,1.0,.3],rh:[.1,1.0,.3]})).face('sad');
 if(t>y2)for(let i=0;i<50;i++){const u=t-y2,q=i*2.4;B.P.put(cos(q)*(.2+1.1*u)*((i*.37)%1+.3),2.3+1.2*u*((i*.61)%1)-1.5*u*u,.2+.3*sin(i),.09,pal[i%6],1,false)}shot(t,S,E,[[0,[.15,1.3,2.3],[0,1.15,-.3],46],[.5,[.1,1.35,3.6],[0,1.3,-.3],46],[1,[-.15,1.4,4.2],[0,1.35,-.3],46]],.008,kick(t,y2,.05));return B};
fast(y2-.28,y2+.04);OV.end=t=>boom('完成!',820,760,130,t,y2+.02,.9,{rot:.12});
// 22 loop
const x1=C('loop',0)+.5,x2=C('loop',2)-.05;
SH.loop=(t,S,E)=>{const on=t>x1;const T=END-.02;const k=ss(t,T-.55,T-.03),sk=cl((t-x2+.1)*3);Aset(t,.07*k+.03*sk*(1-k)*sin(t*22));A.bs.visible=true;A.bf.material=A.bm[on?1:0];A.bs.visible=t<x2+.05;if(on)A.p.forEach((a,i)=>a.pose(PO.sit(t,{lh:[-.1,.62,.15],rh:[.1,.62,.15]})).face('smile'));
 A.g.at(0,.18*k+.03*sk*abs(sin(t*20))*(1-k),0,0,.85).pose(mixP(SIT(t,on?{lh:[-.15,.8,.35],rh:[.15,.8,.35]}:{}),FLY(t),k)).face(t<x1?'smile':t<x2?'n':k>.5?'shock':'grit');if(k>.3)splash(A,t,T-.3,0,.42,.05,34,.8);
 if(t<x2)shot(t,S,x2,[[0,[.1,1.5,2.1],[0,2.0,.0],46],[.45,[.1,1.5,2.0],[0,2.05,0],46],[1,[-.3,1.4,3.3],[0,1.25,-.1],46]],.008,kick(t,x1,.02));else shot(t,x2,T,[[0,[-.4,1.4,2.9],[0,1.05,-.1],46],[1,hc[0][1],hc[0][2],hc[0][3]]],.01*(1-k),.02*sk*(1-k)+.03*k);return A};
OV.loop=t=>{boom('ポーン♪',540,1020,130,t,x1,.75,{c:'#ffd21f',ol2:'#2a1d00',rot:0})};
}
