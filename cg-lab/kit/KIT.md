# three.js シーンの依頼：「〇〇の作り方」ショートの全カット
あなたは腕利きの three.js 0.170 プログラマー兼アニメーション演出家です。縦長1080x1920、30fpsの約50秒の動画を、下の台本どおりに全カット実装します。返すのはコードだけです。実行環境は手元になく確認できないので、書いたあと必ず自分で構文・未定義の名前・座標の間違いを見直してください。

## 仕組み
- `frame(t)` が毎フレーム全部を隠してから、今のカットの `SH[id](t,S,E,c)` を呼ぶ。S,E=カットの開始・終了秒、c=字幕ごとの開始秒の配列（c[2]は3つ目の字幕が出る瞬間）。状態を持たない純粋な t の関数として書く（フレームは順不同・並列で描かれる）。乱数は `rv(i)`（0..1固定列）だけを使う。Math.randomは禁止。
- `buildMac(scene)` で起動時に部品を作り `G.名前` に入れる。scene直下のG要素は毎フレーム自動で非表示になる。出すカットで `show(G.x,x,y,z,scale)`（回転は0に戻る）を呼ぶ。InstancedMeshは `inst(mesh,n,(o,i)=>{o.position.set…;o.rotation…;o.scale…;return false で非表示})`。
- 地面の高さは FY=.27。原点が画面中央。石畳の円い広場（半径11.6）、まわりは草原と山と空。
- 画面は細い。カメラ距離14〜15・fov46で、z=0に見える横幅は約 -3.0〜3.0、縦は約 -2〜10。主役は x が -2.8〜2.8、y が FY+0.5〜FY+7 に入れて、画面いっぱいに大きく見せる（小さすぎがいちばん多い失敗）。字幕は画面の下から28%の高さに出るので、大事な物を y=FY〜FY+1.2 だけに置かない。
- 人: `two(t,'pose','pose',{a:{face:'sad'},b:{…}})` で左右手前に2人（いちばんよく使う）。個別は `put(i,V(x,FY,z),yaw,'pose',t,{s:1.4,face:'joy'})`（i=0..5、奇数はヘルメット、身長は約1.75*s）。yaw=0で正面（カメラ向き）、+で画面右向き。pose: cheer dance panic point akimbo shrug faint carry pull crank direct bite surf walk run tug。face: joy shock sad smile。同じカットで同じ番号を2回使わない（two は 0 と 2 を使う）。
- カメラ: `camera((t-S)/(E-S),[[0,[px,py,pz],[lx,ly,lz],fov],[1,[…],[…],fov]])`。毎カット必ず呼ぶ。必ずゆっくり動かす。基本は z 12〜15、y 4〜7、look y 3〜4.5、fov 44〜47。（内部で少し引き、注視点が1下がる）。カットごとに角度を変える（正面だけにしない）。3つ以上のキーも可。2つのカットに分けたいときは if で分岐してよい。
- 粒: `gl(x,y,z,size,alpha,[r,g,b])` 1粒（色は1を超えると光る）。`spark(t,t0,x,y,z,n,seed,{c:GOLD,sp:6,life:.6})` 弾ける。`steam` `smoke` `bub` `ringL`(縦の光の輪) `ringH`(水平の輪) `cross`(赤い×印) `conf`(紙吹雪) `jet([V,V,V],r)` 水や液の筒（1カットに1〜2本） `shake(t,t0,a)` は camera のあとでも前でもなく camera の直前か直後に1回（camera の後に書く）。
- `land(t,t0,h,d)` は上から落ちてt0に着地する高さ、`swing(t,t0)` はポヨンとする拡大率、`rod(mesh,a,b,r)` は2点をつなぐ棒/ロープ（高さ1・半径1の円柱メッシュを渡す）。
- 舞台: buildMac の1行目で `place(scene,'名前')` を呼ぶと、石畳と草原の代わりに別の場所になる。'kitchen'(タイルの台所) 'factory'(明るい工場) 'beach'(砂浜と海) 'snow'(雪原と木) 'lawn'(芝生)。動画ごとに変えるため、下の「絵の指示」にある場所を必ず使う。奥の壁は z=-10〜-12。
- 最初のカットの5秒以内に、物が壊れる・流れる・入らない・あふれる絵を必ず入れる。失敗はカットが進むほど派手にする。
- 夕方・重い空気の演出: `U.uDusk.value=0..1`。
- 材質: `phy(0xRRGGBB,roughness,'一意キー',{clearcoat:…})` つやのある色、`std('Planks012')`（ほか Rock030 Rock035 Ground048 Ground054 PavingStones070 Wood049 Bricks076A）、`metal(0xe6e2da,.3,'st',cap(.8,.8,.8))`、`wmat('key')` 水、`glassMat('key')` ガラス、`glow(r,g,b)` 発光、`soilMat()` 土。patchのkeyはGLSLが違うものだけ別にする。`sbox(mat,scene)` は毎フレーム伸び縮みする箱（`.userData.box(x0,x1,y0,y1,z0,z1)`）。`sweep(geo,[FULL],u=>({x,y,th,ri,ro}),ns)` は中心線に沿った筒（HALFで手前を切った断面）。`mm(geo,mat,parent)` でメッシュ追加、`grp(scene)` でグループ。
- 断面図はとても効く（手前を切って中を見せる）。半透明より「切り欠き」を優先。
- 1フレーム1秒以内で描けるように: 三角形は全体で40万以下、InstancedMeshは1つ300個以下、粒は1カット400以下。

## 演出の基準（これが一番大事）
- 主役が毎カット大きく動く。字幕の言葉の瞬間 c[k] に、その言葉の動きを合わせる（「ポトッ」「ぐにゃ」「割れます」の瞬間に本当に起こす）。
- カットの間ずっと何かが動いている。止まった絵を1秒以上作らない。着地には spark と shake。
- 失敗のカットは人が困る。成功のカットは人が喜ぶ。人は物に触れて働いているように置く。
- 色は明るくはっきり。物はおもちゃのように太く、角を丸く、一目で何か分かる形に。
- reveal は静かに始まり、答えの言葉の瞬間に最大の動き。end は紙吹雪 `conf(t,S-.1)` と6人（0〜5番）の喜び。gag は小さな笑い。
- 見本と同じ見せ方をなぞらず、題材に合う新しい見せ場を作る。

## 使える名前（build側）の実装
```js
// ---------------- pencil parts
const mm=(g,m,p)=>{const q=new THREE.Mesh(g,m);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;p.add(q);return q};
const lathe=(P,seg=72,a=0,l=Math.PI*2)=>new THREE.LatheGeometry(P.map(p=>new THREE.Vector2(...p)),seg,a,l);
const paint=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');f(g,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=4;t.userData={c,g};return t};
export const phy=(c,r,k,o={})=>patch(new THREE.MeshPhysicalMaterial({color:c,roughness:r,clearcoat:.5,clearcoatRoughness:.25,side:THREE.DoubleSide,...o}),{key:'ph'+k,end:'outgoingLight+=diffuseColor.rgb*.07;'});
const grp=(scene)=>{const g=new THREE.Group();scene.add(g);return g};
// ---------------- macaroni: everything soft or turned is a "sweep": annular sectors carried along a centre line
// o.sec [[a0,a1]..], o.f(u)->{x,y,z,th,ri,ro} (th = tilt of the section in the xy plane)
const NS=44,NC=30;
export function sweep(geo,sec,f,ns=NS){const pos=[],ix=[];const P=[...Array(ns+1)].map((_,i)=>{const p=f(i/ns);p.z=p.z||0;p.c=Math.cos(p.th||0);p.s=Math.sin(p.th||0);return p});const V3=(p,r,a)=>{const x=Math.cos(a)*r,z=Math.sin(a)*r;pos.push(p.x+x*p.c,p.y+x*p.s,p.z+z)};let b=0;const grid=(n,m,flip)=>{for(let i=0;i<n;i++)for(let j=0;j<m;j++){const a=b+i*(m+1)+j;flip?ix.push(a,a+m+1,a+1,a+1,a+m+1,a+m+2):ix.push(a,a+1,a+m+1,a+1,a+m+2,a+m+1)}b+=(n+1)*(m+1)};
 for(const S0 of sec){const S=typeof S0=='function'?S0:()=>S0;for(const k of['ro','ri']){P.forEach((p,i)=>{const[a0,a1]=S(i/ns);for(let j=0;j<=NC;j++)V3(p,Math.max(p[k],.001),lerp(a0,a1,j/NC))});grid(ns,NC,k=='ro')}
  for(const e of[0,1]){P.forEach((p,i)=>{const a=S(i/ns)[e];V3(p,Math.max(p.ri,.001),a);V3(p,p.ro,a)});grid(ns,1,e==1)}
  for(const e of[0,1]){const p=P[e?ns:0],[a0,a1]=S(e);for(let j=0;j<=NC;j++){V3(p,Math.max(p.ri,.001),lerp(a0,a1,j/NC));V3(p,p.ro,lerp(a0,a1,j/NC))}grid(NC,1,e==0)}}
 if(!geo.attributes.position||geo.attributes.position.count!=pos.length/3){geo.setAttribute('position',new THREE.BufferAttribute(new Float32Array(pos),3));geo.setIndex(ix)}else{geo.attributes.position.array.set(pos);geo.attributes.position.needsUpdate=true}geo.computeVertexNormals();return geo}
export const HALF=[Math.PI,Math.PI*2],FULL=[0,Math.PI*2];
// ---------------- 金太郎飴. Everything lives in a unit disc (front face z=0, body towards -z, length 1)
const bx=(w,h,d,x=0,y=0,z=0)=>{const g=new THREE.BoxGeometry(w,h,d);g.translate(x,y,z);return g};const cyl=(r0,r1,h,s=32)=>new THREE.CylinderGeometry(r0,r1,h,s);
// see-through water: uDry (x0,x1,y0,y1) cuts a dry window out of faces with z > 1.55
export const DRY={value:new THREE.Vector4(9,9,9,9)};
const wmat=(key,c=0x25a5e6,op=.46)=>patch(new THREE.MeshPhysicalMaterial({color:c,roughness:.08,transparent:true,opacity:op,depthWrite:false,clearcoat:1}),{key:'wt'+key,uniforms:{uDry:DRY},head:'uniform vec4 uDry;',map:'if(vWP.z>1.55&&vWP.x>uDry.x&&vWP.x<uDry.y&&vWP.y>uDry.z&&vWP.y<uDry.w)discard;'});
// box that is stretched every frame: m.userData.box(x0,x1,y0,y1,z0,z1); texture scale stays constant
const sbox=(mat,scene,k=.22)=>{const m=mm(bx(1,1,1,.5,.5,.5),mat,scene);m.userData.box=(x0,x1,y0,y1,z0,z1)=>{m.visible=x1-x0>.005&&y1-y0>.005&&z1-z0>.005;m.position.set(x0,y0,z0);m.scale.set(x1-x0,y1-y0,z1-z0);const p=m.geometry.attributes.position,n=m.geometry.attributes.normal,u=m.geometry.attributes.uv;for(let i=0;i<p.count;i++){const X=lerp(x0,x1,p.getX(i)),Y=lerp(y0,y1,p.getY(i)),Z=lerp(z0,z1,p.getZ(i));Math.abs(n.getX(i))>.5?u.setXY(i,Z*k,Y*k):Math.abs(n.getY(i))>.5?u.setXY(i,X*k,Z*k):u.setXY(i,X*k,Y*k)}u.needsUpdate=true;return m};return m};
const soilMat=()=>{const m=std('Ground048',{color:0xffe2b8});m.color.setRGB(1.75,1.4,1.0);return m};
const glow=(r,g,b)=>new THREE.MeshBasicMaterial({color:new THREE.Color(r,g,b)});
const glassMat=(key,c=0xbfe6ff,op=.28)=>{const m=patch(new THREE.MeshPhysicalMaterial({color:c,roughness:.05,transparent:true,opacity:op,depthWrite:false,clearcoat:1,side:THREE.DoubleSide}),{key:'gl'+key});return m};

```
import済み: THREE,V,rng,clamp,lerp,ss,noise,fbm,boxUV,rockGeo,blockGeo,prismGeo,logGeo,mergeGeometries,eOut,eIn,patch,std,tex,bed,U,M。前半で定義済み: cap,metal,rr(w,h,r)=角丸Shape,ext(shape,depth,bevel)=押し出し(z 0..depth),nu(geo)=merge用。
## 使える名前（main側）の実装
```js
const RND=rng(99),RV=[...Array(4000)].map(()=>RND());const rv=i=>RV[((i%4000)+4000)%4000];
// ballistic burst
function burst(t,t0,x,y,z,n,seed,o={}){n=Math.round(n*2.1);const u=t-t0;const life=o.life||.9;if(u<0||u>life*1.3)return;const sp=o.sp||4,up=o.up||5,r0=o.r||.3,sz=(o.sz||.12)*.62,c=o.c||[.95,.99,1];for(let i=0;i<n;i++){const k=seed*31+i*5;const a=rv(k)*6.283,q=rv(k+1),v=sp*(.3+.7*rv(k+2)),vy=up*(.35+.65*rv(k+3));const L=life*(.6+.7*rv(k+4));if(u>L)continue;const f=u/L;const yy=y+vy*u-4.9*u*u*(o.g??1);if(o.floor!==undefined&&yy<o.floor)continue;W.p.add(x+Math.cos(a)*(r0*q+v*u*.55),yy,z+Math.sin(a)*(r0*q+v*u*.55),sz*(.6+rv(k+2)*.9)*(1+f*(o.grow||.6)),c[0],c[1],c[2],(o.al||.9)*(1-f*f))}}
function camera(u,K){K=K.map(q=>Math.abs(q[1][0])<3.5?[q[0],[q[1][0]*.5,q[1][1],q[1][2]],q[2],q[3]]:q); // K: [[u,pos,look,fov]...]
 let i=0;while(i<K.length-2&&u>K[i+1][0])i++;const a=K[i],b=K[i+1]||a;if(CK.k){const f=q=>{const L=q[2].slice(),P=q[1].map((v,i)=>L[i]+(v-L[i])*CK.k);P[1]=q[1][1];L[1]-=CK.dy;return[q[0],P,L,q[3]]};return cam0(u,f(a),f(b))}return cam0(u,a,b)}
const CK={k:0,dy:0};function cam0(u,a,b){let k=clamp((u-a[0])/((b[0]-a[0])||1));k=k*k*(3-2*k)*.55+k*.45;const P=V(...a[1]).lerp(V(...b[1]),k),L=V(...a[2]).lerp(V(...b[2]),k);cam.position.copy(P);cam.fov=lerp(a[3]||45,b[3]||45,k);cam.updateProjectionMatrix();cam.lookAt(L);return L}
const shake=(t,t0,a,d=.45)=>{const u=t-t0;if(u<0||u>d)return;const k=a*(1-u/d)**2;cam.position.x+=k*Math.sin(u*71);cam.position.y+=k*Math.sin(u*83+1)};

const sign=(x,y,z,s,ry=0)=>{G.sign.visible=true;G.sign.position.set(x,y,z);G.sign.scale.setScalar(s*1.25);G.sign.rotation.set(0,ry,0)};

const FY=.27;// crowd positions are remapped so everybody stays inside the narrow portrait frame
let TIER=0;const at=(i,x,z,yaw,pose,t,o={})=>{const a=Math.abs(x),s=Math.sign(x);if(TIER==1&&a>3.3){if(a<5.3){x=s*2.75;z=4.0}else{x=s*3.6;z=1.8}o={s:1.45,...o}}if(TIER==2&&a>3.3){x=s*3.35;z=2.4;o={s:1.45,...o}}return put(i,V(x,(o.y??FY),z),yaw,pose,t,o)};
const spark=(t,t0,x,y,z,n=50,sd=700,o={})=>burst(t,t0,x,y,z,n,sd,{sp:5,up:4,sz:.11,c:[4,2.5,.7],life:.6,...o});
const show=(g,x=0,y=FY,z=0,s=1)=>{g.visible=true;g.position.set(x,y,z);g.rotation.set(0,0,0);g.scale.setScalar(s);return g};
const jet=(()=>{const m=new THREE.Mesh(new THREE.BufferGeometry(),W.streamMat(.95));m.renderOrder=12;m.frustumCulled=false;m.visible=false;W.S2.add(m);return(P,r=.2)=>{m.visible=true;m.geometry.dispose();m.geometry=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P),24,r,12)}})();const wMesh=[W.S2.children[W.S2.children.length-1]];
const fall=(t,t0,y0,y1)=>{const u=Math.max(0,t-t0);const y=y0-.5*26*u*u;if(y>y1)return y;const T1=Math.sqrt(2*(y0-y1)/26);const v=u-T1;return y1+.35*Math.exp(-v*6)*Math.abs(Math.sin(v*14))};
const steam=(t,x,y,z,n=60,r=2.2,h=5,al=.16,sd=0)=>{for(let i=0;i<n;i++){const p=(t*(.22+.12*rv(i+sd))+rv(i+sd+300))%1,a=rv(i+sd+600)*6.283,q=Math.sqrt(rv(i+sd+900))*r;W.p.add(x+Math.cos(a)*q*(1+p*.5)+Math.sin(t*1.3+i)*.25*p,y+p*h,z+Math.sin(a)*q,.35+1.0*p,.95,.97,1,al*Math.sin(p*3.14159))}};
const conf=(t,t0)=>{const pal=[[1.4,.2,.1],[1.5,1,.1],[.2,.6,1.5],[.3,1.2,.3],[1.4,.4,.9]];for(let i=0;i<240;i++){const u=t-t0-rv(i)*.7;if(u<0)continue;const x=(rv(i+1000)*2-1)*10,z=(rv(i+1300)*2-1)*6+1;const y=15-u*(2.6+2*rv(i+1600))+Math.sin(u*5+i)*.2;if(y<.4)continue;const c=pal[i%5];W.p.add(x+Math.sin(u*2.4+i)*.7,y,z,.10+.06*Math.abs(Math.sin(u*9+i)),c[0],c[1],c[2],.95)}};
const drop=(t,land,h=9,d=.45)=>t<land?h*(1-Math.pow(clamp((t-land+d)/d),2)):.22*Math.exp(-(t-land)*7)*Math.abs(Math.sin((t-land)*22));
const gl=(x,y,z,s=.08,a=.9,c=[.5,3.2,4])=>W.p.add(x,y,z,s,c[0],c[1],c[2],a);const HOT=[4,.5,.2],GOLD=[4,2.4,.5],CY=[1,3,4];
const two=(t,a,b,o={})=>{at(0,-3.9,2.6,.55,a,t,o.a);at(2,3.9,2.4,-.5,b,t,o.b)};
const CY0=FY+4.3;const O3=new THREE.Object3D();
const swing=(t,t0,a=.12)=>1+a*Math.exp(-(t-t0)*7)*Math.sin((t-t0)*24)*(t>t0);
const ringL=(t,x,y,z,r,c=GOLD,n=60,a=.95)=>{for(let i=0;i<n;i++){const q=i/n*6.283+t*2;gl(x+Math.cos(q)*r,y+Math.sin(q)*r,z,.085,a,c)}};
const ringH=(t,x,y,z,r,c=GOLD,n=60,a=.95)=>{for(let i=0;i<n;i++){const q=i/n*6.283+t*2;gl(x+Math.cos(q)*r,y,z+Math.sin(q)*r,.085,a,c)}};
const cross=(x,y,z,s=1.8,a=.95)=>{for(const k of[1,-1])for(let i=0;i<44;i++){const u=(i/43-.5)*2*s;gl(x+u,y+u*k*.9,z,.13,a,HOT)}};
const Y_=V(0,1,0);const rod=(m,a,b,r=.05)=>{const d=b.clone().sub(a),l=d.length()||.001;m.visible=true;m.position.copy(a).addScaledVector(d,.5);m.quaternion.setFromUnitVectors(Y_,d.normalize());m.scale.set(r,l,r);return m};
const inst=(m,n,f)=>{m.visible=true;for(let i=0;i<m.count;i++){O3.position.set(0,0,0);O3.rotation.set(0,0,0);O3.scale.setScalar(1);if(i>=n||f(O3,i)===false)O3.scale.setScalar(0);O3.updateMatrix();m.setMatrixAt(i,O3.matrix)}m.instanceMatrix.needsUpdate=true};
const land=(t,t0,h=9,d=.35)=>t<t0?h*(1-Math.pow(clamp((t-t0+d)/d),2)):.2*Math.exp(-(t-t0)*7)*Math.abs(Math.sin((t-t0)*22));
const bub=(t,x,y0,y1,z,n,w=.5,sd=0)=>{for(let i=0;i<n;i++){const p=(t*(.7+.5*rv(i+sd))+rv(i+sd+4))%1;gl(x+(rv(i+sd+7)*2-1)*w+.08*Math.sin(t*6+i),lerp(y0,y1,p),z+(rv(i+sd+8)-.5)*.5,.05+.07*rv(i+sd+2),.85*Math.sin(p*3.1),[1.5,1.9,2.1])}};
const smoke=(t,x,y,z,n=40,r=.6,h=2,c=[.75,.75,.78],al=.35,sd=0)=>{for(let i=0;i<n;i++){const p=(t*(.5+.3*rv(i+sd))+rv(i+sd+30))%1,a=rv(i+sd+60)*6.283;W.p.add(x+Math.cos(a)*r*(.4+p),y+p*h,z+Math.sin(a)*r*(.4+p),.18+.5*p,c[0],c[1],c[2],al*Math.sin(p*3.14))}};

```
`BB.xxx` で build.js の export を読める。

## 見本（金太郎飴の回。書き方の参考。中身は使い回さない）
### 見本 BUILD
```js
export const COL={wrap:'#ffffff',skin:'#ffe0bd',hair:'#59311c',eye:'#17171c',cheek:'#ff8093',mouth:'#e5281f'};
const el=(x,y,a,b)=>{const s=new THREE.Shape();s.absellipse(x,y,a,b,0,Math.PI*2);return s};
const hairS=()=>{const s=new THREE.Shape(),R=.9,a0=-.12;s.moveTo(R*Math.cos(a0),R*Math.sin(a0));s.absarc(0,0,R,a0,Math.PI-a0,false);s.lineTo(-.72,-.1);s.lineTo(-.66,.36);s.lineTo(.66,.36);s.lineTo(.72,-.1);s.closePath();return s};
const mouthS=()=>{const s=new THREE.Shape();s.moveTo(-.25,-.36);s.quadraticCurveTo(0,-.42,.25,-.36);s.quadraticCurveTo(.16,-.66,0,-.66);s.quadraticCurveTo(-.16,-.66,-.25,-.36);return s};
export const PARTS=[['eye',el(-.27,.06,.085,.125),[-.27,.06]],['eye',el(.27,.06,.085,.125),[.27,.06]],['mouth',mouthS(),[0,-.5]],['cheek',el(-.5,-.24,.135,.12),[-.5,-.24]],['cheek',el(.5,-.24,.135,.12),[.5,-.24]],['hair',hairS(),[0,.62]]];
// 2D face for the cut surface. o: eye mouth cheek hair (0..1 alpha), smear, odd
export function face(g,w,o={}){const R=w/2;g.save();g.setTransform(1,0,0,1,0,0);g.globalAlpha=1;g.fillStyle=o.bg||COL.wrap;g.fillRect(0,0,w,w);g.translate(R,R);g.scale(R,-R);g.beginPath();g.arc(0,0,o.bg?1:.9,0,7);g.fillStyle=COL.skin;g.fill();g.save();g.beginPath();g.arc(0,0,.9,0,7);g.clip();
 const sm=o.smear||0;PARTS.forEach(([k,sh,c],i)=>{const al=o[k]??1;if(al<=0)return;const n=sm>0?7:1;for(let j=0;j<n;j++){g.save();g.globalAlpha=al/(n>1?n*.45:1);g.translate(0,j*sm*.07);if(o.odd){const O2=[[-.13,.14,2.1,1.9,.3],[.10,-.12,.8,.6,-.4],[.12,.10,1.7,.8,.55],[.05,-.12,1.6,1.2,0],[.06,-.2,.7,.8,0],[0,.05,1,1,.13]][i];g.translate(c[0]+O2[0],c[1]+O2[1]);g.rotate(O2[4]);g.scale(O2[2],O2[3]);g.translate(-c[0],-c[1])}
  g.beginPath();const P=sh.getPoints(24);P.forEach((p,q)=>q?g.lineTo(p.x,p.y):g.moveTo(p.x,p.y));g.closePath();g.fillStyle=COL[k];g.fill();g.restore()}});g.restore();g.restore()}
const inEl=(x,y,c,a,b)=>((x-c[0])/a)**2+((y-c[1])/b)**2<1;
export const SK=(()=>{const P=[],d=.165;for(let j=-6;j<=6;j++)for(let i=-6;i<=6;i++){const x=(i+(j&1)*.5)*d,y=j*d*.866;if(Math.hypot(x,y)>.83)continue;if([0,1].some(k=>inEl(x,y,PARTS[k][2],.15,.19))||[3,4].some(k=>inEl(x,y,PARTS[k][2],.19,.18))||inEl(x,y,[0,-.5],.3,.2)||y>.30||(Math.abs(x)>.64&&y>-.17))continue;P.push([x,y])}return P})();
function buildMac(scene){
 const red=phy(0xe5301f,.35,'rl'),yel=phy(0xffb61e,.35,'cl');
 const cm=(c,k)=>phy(new THREE.Color(c).getHex(),.24,'c'+k,{clearcoat:1,clearcoatRoughness:.12});const mat={};for(const k in COL)mat[k]=cm(COL[k],k);
 // striped wrapper so that rolling is visible
 const st=paint(256,16,(g,w,h)=>{g.fillStyle='#fff';g.fillRect(0,0,w,h);g.fillStyle='#ffb9bf';for(let i=0;i<8;i++)g.fillRect(i*32+4,0,9,h)});const side=cm(0xffffff,'sd');side.map=st;
 const tx=f=>paint(768,768,(g,w)=>f(g,w));G.tP=tx((g,w)=>face(g,w));const cap3=(t,k)=>{const m=phy(0xffffff,.28,'k'+k,{clearcoat:.8});m.map=t;return m};
 const dg=new THREE.CylinderGeometry(1,1,1,72);dg.rotateX(Math.PI/2);dg.translate(0,0,-.5);{const p=dg.attributes.position,n=dg.attributes.normal,u=dg.attributes.uv;for(let i=0;i<p.count;i++)if(Math.abs(n.getZ(i))>.5)u.setXY(i,p.getX(i)*.5+.5,p.getY(i)*.5+.5)}
 const full=cap3(tx((g,w)=>face(g,w)),'f'),blank=cap3(tx((g,w)=>face(g,w,{eye:0,mouth:0,cheek:0,hair:0})),'b'),odd=cap3(tx((g,w)=>face(g,w,{odd:1})),'o'),pm=cap3(G.tP,'p');
 const disc=(m)=>mm(dg,[side,m,m],scene);G.dF=disc(full);G.dF2=disc(full);G.dP=disc(pm);G.dW=disc(odd);for(let i=0;i<6;i++)G['dB'+i]=disc(blank);
 G.cd=new THREE.InstancedMesh(dg,[side,full,full],150);G.cd.castShadow=G.cd.receiveShadow=true;G.cd.frustumCulled=false;scene.add(G.cd);
 // log made of rods
 {const g=G.log=grp(scene);G.pt=PARTS.map(([k,s])=>{const e=new THREE.ExtrudeGeometry(s,{depth:1,bevelEnabled:false,curveSegments:24});e.translate(0,0,-1);return mm(e,mat[k],g)});
  const c=new THREE.CylinderGeometry(.085,.085,1,14);c.rotateX(Math.PI/2);c.translate(0,0,-.5);G.sk=new THREE.InstancedMesh(c,mat.skin,SK.length);G.sk.castShadow=G.sk.receiveShadow=true;G.sk.frustumCulled=false;g.add(G.sk);
  const d=new THREE.CylinderGeometry(.9,.9,1,72);d.rotateX(Math.PI/2);d.translate(0,0,-.5);G.core=mm(d,mat.skin,g);G.wr=mm(new THREE.BufferGeometry(),mat.wrap,g)}
 {const g=new THREE.SphereGeometry(1,50,36);const p=g.attributes.position;for(let i=0;i<p.count;i++){const v=V(p.getX(i),p.getY(i),p.getZ(i));v.multiplyScalar(1+.08*fbm(v.x*1.6,v.y*1.6,v.z*1.6,3));p.setXYZ(i,v.x,v.y,v.z)}g.computeVertexNormals();G.bal=mm(g,mat.eye,scene)}
 for(const k of['rA','rB']){const c=new THREE.CapsuleGeometry(1,1,10,30);c.rotateZ(Math.PI/2);G[k]=mm(new THREE.CylinderGeometry(1,1,1,40),mat.eye,scene)}
 // brush, tip at the origin, handle up
 {const g=G.bru=grp(scene);G.btip=mm(lathe([[0,0],[.12,.12],[.26,.45],[.3,.8],[.22,1.1]],30),phy(0x17171c,.4,'bt'),g);mm(lathe([[.24,1.05],[.27,1.1],[.27,1.6],[.2,1.65]],30),G.st,g);const h=mm(new THREE.CylinderGeometry(.17,.21,4.6,24),phy(0xd8432f,.3,'bh'),g);h.position.y=3.9}
 // tongue: tip at the origin, body hangs below
 {const c=new THREE.CapsuleGeometry(1.15,7,16,36);c.translate(0,-4.65,0);c.scale(1,1,.34);G.tng=mm(c,phy(0xff6f86,.18,'tg',{clearcoat:1}),scene)}
 {const b=mm(boxUV(new THREE.BoxGeometry(7.6,.4,4.6),.25),std('Planks012',{color:0xffe9cf}),scene);b.material.color.setRGB(1.9,1.5,1.15);G.tbl=b}
 // scale with a display
 {const g=G.scl=grp(scene);const b=mm(new THREE.CylinderGeometry(2.6,2.9,.55,60),yel,g);b.position.y=.27;const t=G.tK=paint(512,220,(q,w,h)=>{});const m=new THREE.Mesh(new THREE.PlaneGeometry(2.6,1.12),new THREE.MeshBasicMaterial({map:t}));m.position.set(0,.62,2.95);m.rotation.x=-.25;const k=mm(new THREE.BoxGeometry(2.9,1.4,.25),phy(0x2a3340,.4,'kb'),g);k.position.set(0,.62,2.8);k.rotation.x=-.25;g.add(m)}
 // cleaver, edge at the origin
 {const g=G.cut=grp(scene);const b=mm(new THREE.BoxGeometry(.09,1.7,3.0),G.st,g);b.position.set(0,.85,0);const h=mm(new THREE.CylinderGeometry(.2,.2,1.6,20),red,g);h.rotation.x=Math.PI/2;h.position.set(0,1.3,2.2)}
 G.dim=grp(scene);{const m=new THREE.MeshBasicMaterial({color:0xff4a2a});const add=(a,b,r=.05)=>{const c=new THREE.Mesh(new THREE.BoxGeometry(...a),m);c.position.set(...b);G.dim.add(c)};add([2,.035,.035],[0,0,0]);add([.04,.28,.04],[-1,0,0]);add([.04,.28,.04],[1,0,0])}
}

```
### 見本 MAIN
```js
const CY0=FY+4.3;
// painted face, redrawn when its state changes
let pk='';const paintF=o=>{const k=JSON.stringify(o);if(k==pk)return;pk=k;face(G.tP.userData.g,768,o);G.tP.needsUpdate=true};
const kg=s=>{const{c,g}=G.tK.userData;g.fillStyle='#0c1d12';g.fillRect(0,0,c.width,c.height);g.fillStyle='#6dff8a';g.font='900 150px NS';g.textAlign='center';g.textBaseline='middle';g.fillText(s,256,118);G.tK.needsUpdate=true};
const disc=(m,x,y,z,r,l,ry=0,rx=0,rz=0)=>{m.visible=true;m.position.set(x,y,z);m.rotation.set(rx,ry,rz);m.scale.set(r,r,l);return m};
const O3=new THREE.Object3D();
// log: o.r radius, o.l length, o.p(i)->[dx,dy,dz,visible], o.sk(i)->[dx,dy,dz,v]|0, o.core 0/1, o.wrap 0..1, o.ws ring spread
const log=(x,y,z,o)=>{const g=G.log;g.visible=true;g.position.set(x,y,z);g.rotation.set(o.rx||0,o.ry||0,0);const r=o.r??2.5,l=o.l??5;g.scale.set(r,r,1);
 G.pt.forEach((m,i)=>{const p=o.p?o.p(i):[0,0,0,1];m.visible=p[3]>0;m.position.set(p[0],p[1],p[2]||0);m.scale.set(1,1,l*(p[4]??1))});
 G.sk.visible=!!o.sk;if(o.sk){SK.forEach((q,i)=>{const p=o.sk(i);O3.position.set(q[0]+p[0],q[1]+p[1],p[2]-.02);O3.rotation.set(0,0,0);p[3]>0?O3.scale.set(1,1,l):O3.scale.setScalar(0);O3.updateMatrix();G.sk.setMatrixAt(i,O3.matrix)});G.sk.instanceMatrix.needsUpdate=true}
 G.core.visible=!!o.core;G.core.scale.set(1,1,l-.03);G.core.position.z=-.03+(o.cz||0);
 const w=o.wrap||0;G.wr.visible=w>0;if(w>0){const a=w*6.2832;sweep(G.wr.geometry,[[0,a]],u=>({x:0,y:-u,ri:.9,ro:1.0}),2);G.wr.rotation.set(Math.PI/2,0,0);G.wr.scale.set(1,l,1);G.wr.position.z=.005+(o.wz||0)}};
const EXP=PARTS.map(p=>p[2]);const swing=(t,t0,a=.12)=>1+a*Math.exp(-(t-t0)*7)*Math.sin((t-t0)*24)*(t>t0);
const tray=(y=1.6)=>show(G.tbl,0,FY+y-.02,-1.6);
const bar=(r,l,y,z,rot)=>{const g=G.dF;g.visible=true;g.rotation.order='YXZ';g.position.set(l/2,y,z);g.rotation.set(0,Math.PI/2,rot);g.scale.set(r,r,l);return g};
const cand=(n,f)=>{G.cd.visible=true;for(let i=0;i<G.cd.count;i++){O3.position.set(0,0,0);O3.rotation.set(0,0,0);O3.scale.setScalar(0);if(i<n){O3.scale.set(.5,.5,.42);f(O3,i)}O3.updateMatrix();G.cd.setMatrixAt(i,O3.matrix)}G.cd.instanceMatrix.needsUpdate=true};
const pile=(o,i,R=2.7,H=1.7)=>{const a=rv(i+40)*6.283,r=Math.sqrt(rv(i+70))*R;o.position.set(Math.cos(a)*r,FY+.35+rv(i+12)*H*(1-r/R*.85),Math.sin(a)*r*.8+.6);o.rotation.set((rv(i)-.5)*1.3-.35,(rv(i+3)-.5)*1.6,rv(i+6)*6.3)};
const ringL=(t,x,y,z,r,c=GOLD,n=60,a=.95)=>{for(let i=0;i<n;i++){const q=i/n*6.283+t*2;gl(x+Math.cos(q)*r,y+Math.sin(q)*r,z,.085,a,c)}};
const SH={
 hook(t,S,E,c){const k=c[2]-.02,b=c[1]-.05;const f=x=>ss(b+x-.09,b+x+.05,t);paintF({eye:f(.08),mouth:f(.22),cheek:f(.36),hair:f(.5)});
  const s=t>k?swing(t,k,.16):1;disc(G.dP,0,CY0,.6,2.55*s,1.3,t>c[3]?.75*Math.sin((t-c[3])*5)*Math.exp(-(t-c[3])*.6):.18*Math.sin(t*3));
  if(t<k+.12){const P=[[-.27,.06],[.27,.06],[0,-.5],[-.5,-.24],[.5,-.24],[-.6,.5],[.6,.6]];const u=clamp((t-b)/.5)*6,i=Math.min(5,Math.floor(u)),q=u-i;const a=t<b?P[0]:P[i],e=t<b?P[0]:P[i+1];const inn=ss(.0,b,t);const out=ss(k-.05,k+.12,t);const x=lerp(a[0],e[0],q)*2.5+(1-inn)*4+out*6,y=CY0+lerp(a[1],e[1],q)*2.5+(1-inn)*3+out*4;show(G.bru,x,y,.75+.25*Math.abs(Math.sin(u*3.14)),.95).rotation.set(.75,0,-.45)}
  spark(t,k,0,CY0,1.2,130,700,{sp:7,c:GOLD});spark(t,c[3],0,CY0,1.2,80,701,{sp:6,c:CY});
  camera((t-S)/(E-S),[[0,[-3.0,5.2,14.5],[0,4.3,0],46],[.5,[.2,5.2,13],[0,4.2,0],46],[1,[2.8,5.4,14.6],[0,4.3,0],46]]);const j=t>k;two(t,j?'cheer':'point',j?'dance':'direct')},
 lick(t,S,E,c){const l0=c[2]-.15,T=.36;const n=clamp((t-l0)/(T*3));const v=1-ss(.1,.98,n);paintF({eye:v,mouth:v,cheek:v,hair:v,smear:Math.round(n*8)/3});disc(G.dP,0,CY0,.3,2.55,1.3,.1*Math.sin(t*2));
  if(t>c[1]+.05){const u=(t-l0)/T;const up=u<0?ss(-1.2,0,u)*.12:Math.abs(Math.sin(u*Math.PI));const y=CY0+lerp(-3.2,2.1,u>3.02?0:up);const g=show(G.tng,.35*Math.sin(Math.max(0,u)*2.2),y,.98+.25*(1-up),1);g.rotation.x=-.10;g.rotation.z=.12*Math.sin(u*3);
   if(u>0&&u<3)for(let i=0;i<26;i++)gl(rv(i)*3-1.5,y-rv(i+9)*2,1.4+rv(i+5)*.3,.07,.7,[1.2,1.6,2])}
  camera((t-S)/(E-S),[[0,[2.6,5.4,14.5],[0,4.2,0],46],[.6,[1.2,4.6,13],[0,4.1,0],46],[1,[-1.8,4.8,14],[0,4.2,0],46]]);const j=t>c[3]-.05;two(t,j?'panic':t<c[1]?'cheer':'point',j?'shock':'akimbo',{a:j?{face:'shock'}:{},b:j?{face:'shock'}:{}})},
 each(t,S,E,c){const h=c[2]-.08;if(t<h){show(G.tbl,0,FY+1.6,0);cand(12,(o,i)=>{const x=(i%4-1.5)*1.45,z=1.3-Math.floor(i/4)*1.35;o.position.set(x,FY+2.02,z);o.rotation.set(-Math.PI/2,0,0);o.scale.set(.6,.6,.4)});const T=.17,j=Math.min(11,Math.floor((t-S)/T)),p=((t-S)/T)%1;const x=(j%4-1.5)*1.45,z=1.3-Math.floor(j/4)*1.35;show(G.bru,x+.1*Math.sin(t*40),FY+2.1+.5*(1-Math.sin(p*3.14)),z,.62).rotation.set(.35,0,-.4);spark(t,S+j*T,x,FY+2.2,z,10,710+j,{life:.3});
   camera((t-S)/(h-S),[[0,[1.6,9.4,11],[0,2.6,0],45],[1,[-1.4,8.2,11.6],[0,2.8,0],45]]);put(1,V(-1.9,FY,3.4),.4,'crank',t,{s:1.3});put(3,V(1.9,FY,3.4),-.4,'crank',t,{s:1.3,face:'sad'})}
  else{const u=eOut((t-h)/.6);disc(G.dF,-1.35*u,CY0-.9*u+.2,2.2*u,1.55,.55,.42);for(let i=0;i<5;i++){const q=i+1;disc(G['dB'+i],(-1.35+q*.62)*u,CY0+.2+(-.9+q*.62)*u,(2.2-q*1.35)*u-.02*q,1.55,.55,.42);if(t>c[2]+.25+i*.1)ringL(t,(-1.35+q*.62)*u,CY0+.2+(-.9+q*.62)*u,(2.2-q*1.35)*u+.15,1.62,HOT,34,.8)}spark(t,h,0,CY0,1.4,60,712);
   camera((t-h)/(E-h),[[0,[-3.4,5.6,14],[0,4.4,0],45],[1,[-1.6,6.0,13],[.1,4.5,0],45]]);const j=t>c[3];two(t,j?'faint':'shrug',j?'shrug':'point',{a:{face:'sad'},b:{face:j?'sad':'shock'}})}},
 idea(t,S,E,c){const k=ss(c[2]-.1,c[3]+.5,t);const l=lerp(.7,11,eOut(k));tray();disc(G.dF,0,CY0,1.2,2.4,l,0);if(t<c[2])ringL(t,0,CY0,1.35,2.55,GOLD,70,ss(c[1]-.1,c[1]+.1,t));spark(t,c[2]-.05,0,CY0,1.4,110,720,{sp:7,c:GOLD});if(k>0&&k<1)for(let i=0;i<60;i++){const a=rv(i)*6.283;gl(Math.cos(a)*2.55,CY0+Math.sin(a)*2.55,1.2-rv(i+4)*l,.08,.9*(1-k),GOLD)}
  camera((t-S)/(E-S),[[0,[-.6,4.8,13],[0,4.3,0],45],[.5,[2.6,6.0,13.5],[0,4.3,0],46],[1,[7.4,8.6,13.0],[0,3.9,-1.6],47]]);const j=t>c[2];two(t,j?'cheer':'point',j?'dance':'akimbo')},
 eye(t,S,E,c){const p0=c[1]-.05,p1=c[2]+.15,sp=c[2]+.05;const k=ss(p0,p1,t);tray(1.6);const y=FY+3.1;
  if(t<sp){const l=lerp(1.0,3.1,k),r=lerp(1.35,.5,k);if(k<.02){const sq=1+.06*Math.sin(t*9);show(G.bal,0,y,.6).scale.set(1.35*sq,1.35/sq,1.35)}else{const b=show(G.bal,0,y,.6);b.scale.set(l,r*(1+.05*Math.sin(t*20)),r)}put(1,V(-(l+.55),FY,2.2),1.4,k>.02?'pull':'crank',t,{s:1.35});put(3,V(l+.55,FY,2.2),-1.4,k>.02?'pull':'crank',t,{s:1.35})}
  else{const u=ss(sp,c[3]+.05,t);for(const[g,s]of[[G.rA,-1],[G.rB,1]]){show(g,s*lerp(1.45,1.15,u),y+1.1*u,.6+.8*u);g.scale.set(.52,3.0,.52);g.rotation.order='YXZ';g.rotation.set(0,0,Math.PI/2);const q=new THREE.Quaternion().setFromEuler(new THREE.Euler(0,0,Math.PI/2)),e=new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI/2,0,0));g.quaternion.copy(q.slerp(e,u))}spark(t,sp,0,y,1.2,50,730);spark(t,c[3]+.05,0,y+1.1,2.6,80,731,{c:GOLD});const j=t>c[3];put(1,V(-2.75,FY,4),.5,j?'cheer':'point',t,{s:1.45});put(3,V(2.75,FY,4),-.5,j?'dance':'point',t,{s:1.45});if(j)for(const s of[-1,1])for(let i=0;i<30;i++){const a=i/30*6.283+t*2;gl(s*1.15+Math.cos(a)*.66,y+1.1+Math.sin(a)*.66,2.95,.07,.9,GOLD)}}
  camera((t-S)/(E-S),[[0,[-2.0,6.2,14],[0,3.7,0],46],[.55,[.2,5.2,13.6],[0,3.8,0],46],[1,[.9,5.0,13],[0,3.9,0],45]])},
 parts(t,S,E,c){tray();const T=[S-1,S-1,c[1]-.02,c[2]-.02,c[2]+.12,c[2]+.52];const X=1.42;const lk=c[3]-.05;const pp=i=>{const u=(t-T[i])/.28;if(u<0)return[0,0,0,0];const d=EXP[i],q=1-eOut(clamp(u));return[d[0]*(X-1)+(i%2?1:-1)*q*2,d[1]*(X-1)+(i==5?.12:0)+q*1.8,q*3,1,lerp(.12,1,ss(lk,lk+.5,t))]};log(0,CY0,.6,{r:2.0,l:6,p:pp});for(let i=2;i<6;i++){const d=EXP[i];spark(t,T[i]+.24,d[0]*X*2,CY0+d[1]*X*2,.9,34,740+i,{c:GOLD,life:.5})}spark(t,lk,0,CY0,1,90,747,{sp:7});
  camera((t-S)/(E-S),[[0,[-2.0,5.4,13.5],[0,4.3,0],45],[.6,[.6,5.4,13.5],[0,4.3,0],45],[1,[6.4,7.8,12.8],[0,4.0,-1.2],46]]);const j=t>lk;two(t,j?'cheer':'crank',j?'dance':'point')},
 stack(t,S,E,c){tray();const O=[2,3,4,0,1,5];const a=c[2]-.05,d=.24;const pp=i=>{const k=O.indexOf(i),l=a+k*d+.1;const u=clamp((t-l+.24)/.24);const e=EXP[i],X=.42;const q=1-u*u;return[e[0]*X*q,(e[1]*X+(i==5?.12:0))*q+q*.12,0,1]};log(0,CY0,.6,{r:2.35,l:6,p:pp});O.forEach((i,k)=>{const l=a+k*d+.1;spark(t,l,EXP[i][0]*2.35,CY0+EXP[i][1]*2.35,.9,30,750+k,{c:GOLD,life:.45});shake(t,l,.05,.2)});if(t<a+.3)ringL(t,0,CY0,.7,2.35*.92,CY,64,ss(c[1]-.1,c[1]+.1,t));
  camera((t-S)/(E-S),[[0,[5.6,7.4,13.0],[0,4.1,-.8],46],[.5,[.8,5.2,13.6],[0,4.2,0],46],[1,[-2.0,5.0,13],[0,4.2,0],46]]);const j=t>a+1.4;two(t,j?'cheer':'crank',j?'dance':'direct')},
 fill(t,S,E,c){tray();const a=S+.2,b=c[2]+.25,on=t>b+.12;log(0,CY0,.6,{r:2.45,l:6,p:()=>[0,0,0,1],core:on,sk:on?0:i=>{const l=a+(b-a)*(i/SK.length);const u=(t-l+.2)/.2;if(u<0)return[0,0,0,0];const q=1-clamp(u);return[0,0,q*5,1]}});spark(t,b+.12,0,CY0,1,110,760,{sp:7,c:[3,2,1.2]});if(on)ringL(t,0,CY0,.75,2.3,GOLD,64,.8);
  camera((t-S)/(E-S),[[0,[-2.4,5.2,13],[0,4.3,0],46],[.6,[.4,4.8,11.8],[0,4.2,0],46],[1,[2.2,5.2,12.8],[0,4.2,0],46]]);const j=on;two(t,j?'cheer':'crank',j?'dance':'crank')},
 wrap(t,S,E,c){tray();const w=ss(c[2]-.1,c[3]+.55,t);log(0,CY0,.6,{r:2.5,l:6,p:()=>[0,0,0,1],core:1,wrap:Math.max(0,w)});if(t<c[2])ringL(t,0,CY0,.75,2.5*.95,CY,70,ss(c[1]-.1,c[1]+.1,t));if(w>0&&w<1)for(let i=0;i<26;i++){const a=-w*6.283;gl(Math.cos(a)*2.42+(rv(i)-.5)*.5,CY0+Math.sin(a)*2.42+(rv(i+4)-.5)*.5,.8-rv(i+8)*5,.10,.95,GOLD)}spark(t,c[3]+.55,0,CY0,1,100,770,{sp:7,c:GOLD});
  camera((t-S)/(E-S),[[0,[2.4,5.4,12.8],[0,4.2,0],46],[.5,[4.8,6.6,13.0],[0,4.1,-.6],46],[1,[-1.6,5.0,13.6],[0,4.2,0],46]]);const j=t>c[3]+.5;two(t,j?'cheer':'crank',j?'dance':'point')},
 huge(t,S,E,c){const l=c[1]+.05;const h=t<l?9*(1-Math.pow(clamp((t-l+.4)/.4),2)):.18*Math.exp(-(t-l)*7)*Math.abs(Math.sin((t-l)*22));const y=FY+.55+2.75+h;show(G.scl,0,FY,.2,1);const n=clamp((t-c[3]+.1)/.55);kg(t<c[3]-.1?'0 kg':Math.round(50*n)+' kg');disc(G.dF,0,y,1.9,2.7,4.2,.10*Math.sin(t*1.4));spark(t,l,0,FY+.8,2,110,780,{sp:8});shake(t,l,.35,.5);
  const d=ss(c[2]-.05,c[2]+.3,t);if(d>0){const g=show(G.dim,0,y,2.15,1);g.scale.set(2.7*d,2.7,2.7);g.rotation.y=.10*Math.sin(t*1.4)}const f=ss(c[3]-.1,c[3]+.1,t);if(f>0)ringL(t,0,FY+.75,3.5,0,HOT,1,0);
  camera((t-S)/(E-S),[[0,[-2.8,5.4,16],[0,4.0,0],47],[.5,[.2,4.6,14],[0,3.8,0],47],[1,[2.2,4.2,14.4],[0,3.2,0],47]]);const j=t>l;two(t,j?'panic':'direct',j?(t>c[3]?'faint':'shrug'):'point',{a:j?{face:'shock'}:{},b:j?{face:'shock'}:{}})},
 mouth(t,S,E,c){const T=.42,b=c[1]-.1,u=Math.max(0,t-b),p=Math.abs(Math.sin(u/T*Math.PI));const x=-1.55;disc(G.dF,.75,FY+2.75,.2,2.65,3.6,-.32+.03*Math.sin(t*30)*(u>0?1-p:0));const j=t>c[2]+.45;put(1,V(x-.75+(j?-.5:.42*p),FY,2.7),j?.2:1.05,j?'shrug':'bite',t,{s:2.0,face:j?'sad':t<b?'joy':'shock'});for(let i=0;i<5;i++)spark(t,b+T*(i+.5),x+.35,FY+3.2,2.6,18,790+i,{life:.35});at(3,3.9,2.4,-.5,j?'shrug':'point',t);
  camera((t-S)/(E-S),[[0,[-2.8,5.0,14.4],[0,3.6,0],46],[.55,[-1.6,4.2,12.6],[-.2,3.6,0],45],[1,[.6,4.8,14.6],[0,3.6,0],46]])},
 roll(t,S,E,c){const k=ss(c[1]-.1,E-.15,t);const r=lerp(1.9,.42,Math.pow(k,.8)),l=Math.min(15,4.2*(1.9/r)**1.3);show(G.tbl,0,FY+1.6,0);const b=bar(r,l,FY+1.8+r,.0,-(t*5.5));b.position.x=Math.min(l/2,l/2);const pull=t>c[2]-.1;const X=Math.min(2.85,l/2+.65);for(let i=0;i<3;i++)put(1+i,V((i-1)*1.7,FY,3.6),Math.PI,'crank',t+i*.13,{s:1.25});put(4,V(-X,FY,2.0),1.4,pull?'pull':'direct',t,{s:1.4});put(5,V(X,FY,2.0),-1.4,pull?'pull':'direct',t,{s:1.4});for(let i=0;i<40;i++){const q=(t*1.8+rv(i))%1,s=i%2?1:-1;if(pull)gl(s*lerp(.3,3.3,q),FY+1.8+r+(rv(i+3)-.5)*r*2.2,r+.15,.07,.8*Math.sin(q*3.14),GOLD)}
  camera((t-S)/(E-S),[[0,[4.6,6.4,13.5],[0,3.4,0],46],[.5,[2.2,7.0,13.5],[0,3.2,0],46],[1,[-1.6,6.6,13.2],[0,3.0,0],46]])},
 same(t,S,E,c){const k=ss(S,c[1]+.35,t),r=lerp(2.4,.36,k);const y=CY0-.2;disc(G.dF,0,y,.6,r,8,.0);const z=ss(c[2]-.35,c[3]-.05,t);if(t<c[2])ringL(t,0,y,.75,r+.12,CY,46,.9*k);const d=lerp(1,.17,z);CK.dy=d;for(let i=0;i<46;i++){const a=i/46*6.283+t*1.5;if(z>.98)gl(Math.cos(a)*.40,y+Math.sin(a)*.40,.64,.016,.95,GOLD)}if(z<.5){two(t,k>.9?'point':'crank',k>.9?'shrug':'direct',{b:{face:'joy'}});}else{put(1,V(-.62,y-1.45,-.4),.35,t>c[3]?'cheer':'point',t,{s:.52,face:'shock'});put(3,V(.62,y-1.45,-.4),-.35,t>c[3]?'dance':'shrug',t,{s:.52,face:'joy'})}
  const P=(a,b,q)=>[a*q,y+b*q,.6+12.8*q];const u=(t-S)/(E-S);const x=lerp(-1.8,1.3,u);camera(0,[[0,P(x,.9,d),[0,y+.1*d,.6*(1-d)+0],45],[1,P(x,.9,d),[0,y+.1*d,.6*(1-d)],45]])},
 reveal(t,S,E,c){const x=t>c[2]-.05,k=x?eOut((t-c[2]+.05)/.55):0;if(!x){disc(G.dF,0,CY0,.6,2.5,6,.22*Math.sin(t*2));show(G.bru,1.5+.3*Math.sin(t*9),CY0-.3+.4*Math.sin(t*7),1.1,.95).rotation.set(.75,0,-.45);if(t>c[1])for(const s of[1,-1])for(let i=0;i<40;i++){const u=(i/39-.5)*3.6;gl(u+.0,CY0+u*s,1.6,.12,.95,HOT)}}
  else{const q=k*(1+.06*Math.sin(t*4));log(0,CY0,.6,{r:lerp(2.5,1.95,k),l:5,ry:.25*Math.sin((t-c[2])*2),p:i=>{const e=EXP[i];return[e[0]*.42*q,(e[1]*.42+(i==5?.12:0))*q,[1.2,1.2,2.0,1.6,1.6,.4][i]*q,1]},sk:i=>{const e=SK[i];return[e[0]*.42*q,e[1]*.42*q,-1.5*q,1]},wrap:1,wz:-4.2*q})}
  spark(t,c[2]-.02,0,CY0,1.4,150,800,{sp:8,c:GOLD});shake(t,c[2]-.02,.15,.4);
  camera((t-S)/(E-S),[[0,[-1.6,5.0,13.4],[0,4.3,0],46],[.62,[.2,4.8,12.6],[0,4.3,0],46],[1,[4.6,6.8,13.6],[0,4.1,-.4],46]]);two(t,x?'cheer':'point',x?'dance':'akimbo')},
 cut(t,S,E,c){const T=.21,n0=Math.floor((t-S)/T),ph=((t-S)/T)%1;const r=.8,y=FY+3.6;show(G.tbl,-2.6,FY+2.58,0);const e=.55;const b=bar(r,10,y,0,.0);b.position.x=e+.38*ph;const dn=ph<.25?ph/.25:1-(ph-.25)/.75;show(G.cut,e+.04,y+r+.7-dn*2.1,.1,1);
  cand(150,(o,i)=>{if(i<60){if(i>n0*3+2){o.scale.setScalar(0);return}pile(o,i,2.0,1.5);o.position.x=o.position.x*.8+1.4;o.position.z+=.8;return}const j=n0-(i-60),u=t-S-j*T-.05;if(j<0||u<0||u>.62||i>66){o.scale.setScalar(0);return}o.scale.set(r,r,.36);o.position.set(e+.4+2.0*u,y+1.2*u-9.5*u*u,.1+2.2*u);o.rotation.set(u*2,Math.PI/2-u*2.4,u*2)});for(let i=0;i<14;i++)spark(t,S+i*T+.05,e+.1,y+.5,.8,12,810+i,{life:.3});
  camera((t-S)/(E-S),[[0,[5.4,6.2,12.6],[.3,3.4,0],46],[1,[4.0,5.0,12.8],[.4,3.0,0],46]]);two(t,'cheer','dance')},
 end(t,S,E,c){disc(G.dF,0,FY+4.9,.4,2.5*swing(t,S+.1,.1),1.3,.45*Math.sin(t*2));cand(150,(o,i)=>{const u=t-S-rv(i+11)*1.6;if(i<60){pile(o,i,4.3,.7);return}if(u<0){o.scale.setScalar(0);return}o.position.set((rv(i+20)-.5)*9,Math.max(FY+.3,14-2*u-6*u*u),(rv(i+21)-.5)*5-.5);const v=Math.min(u,1.35);o.rotation.set((rv(i)-.5)*.8+(1.35-v)*3,(rv(i+1)-.5)+(1.35-v)*3,v*6)});conf(t,S-.1);spark(t,S+.05,0,FY+5,2,90,820);[[0,-1.7,4.6,.1,'cheer'],[1,1.8,4.7,-.1,'dance'],[2,-3.3,3.4,.35,'dance'],[3,3.4,3.4,-.35,'cheer'],[4,-4.3,1.2,.4,'cheer'],[5,4.4,1.2,-.4,'dance']].forEach(([i,x,z,y,p])=>at(i,x,z,y,p,t));
  camera((t-S)/(E-S),[[0,[-2.6,4.6,15],[0,5.0,0],49],[1,[2.6,7.4,18],[0,5.2,0],48]])},
 gag(t,S,E,c){const f=l=>t<l?8*(1-Math.pow(clamp((t-l+.28)/.28),2)):.15*Math.exp(-(t-l)*7)*Math.abs(Math.sin((t-l)*22));const a=S+.3,b=c[1]+.05,k=c[2]-.02;if(t<k){disc(G.dF,-1.6,FY+3.6+f(a),0,1.45,.8,.2);if(t>b-.28)disc(G.dF2,1.6,FY+3.6+f(b),0,1.45,.8,-.2);show(G.tbl,0,FY+1.95,0);spark(t,a,-1.6,FY+2.4,.8,40,830);spark(t,b,1.6,FY+2.4,.8,40,831)}
  else{disc(G.dW,0,CY0+.1,1.2,2.75*swing(t,k,.2),1.3,.10*Math.sin(t*5),0,.06*Math.sin(t*7));spark(t,k,0,CY0,1.8,130,832,{sp:8,c:HOT});shake(t,k,.2,.4)}
  camera(t<k?0:1,[[0,[0,5.0,14.2],[0,4.0,0],46],[1,[0,4.7,lerp(14,12.6,ss(k,E,t))],[0,4.3,0],46]]);const j=t>=k;two(t,j?'panic':'point',j?'faint':'akimbo',{a:j?{face:'shock'}:{},b:j?{face:'shock'}:{}})}
};

```
## 音の合図（python）
C[id]=字幕の秒の配列, S[id], E[id]=開始/終了秒, END=全体の終わり。使える関数（gはdB、大きいほど大きい音。-3が最大級、-15が控えめ）:
thud(f0,d,n)/wood(f0)/clank(f0,d)/shimmer() は波形なので put(sfx,thud(60,.4,.7),t,db(-6))。秒を直接渡すもの: tick(t,f,g) boom(t,g) pop(t,g) wh(t,g)(風切り) crunch(t,g) glass(t,g) splash(t,g,big) sprg(t,g,f)(びよーん) squish(t,g,d) brushs(t,g) bell(t,f,g) horn(t,g) tone(t,f0,f1,d,g) sad(t) bounce(t,g)。区間: motor(a,b,g,f0,f1) water(a,b,g) hiss(a,b,g) bubs(a,b,g,r) roll(a,b,g) ratch(a,b,n,g) rattle(a,b,g,dt) fizz(a,b,n,g) press(a,b,g) rub(a,b,g)。cheer() は end 用に1回。区間は必ず b>a+0.1。
SEG は「困っている区間」でBGMがこもる [(開始id,終了id),...]（2〜3個、終了idは直った瞬間のカット）。CUT は無音にする秒の組（revealの答えの直前と、gagの落ちの瞬間〜END）。
見本:
```py
c=C['hook'];b=c[1]-.05
for i in range(6):brushs(b+i/12,-8,.1);tick(b+i/12+.06,700+90*i,-13)
put(sfx,shimmer(),c[2],db(-6));pop(c[2],-5);boom(c[2],-7);wh(c[3],-9)
c=C['lick'];l0=c[2]-.15
for i in range(3):squish(l0+i*.36,-4,.3);water(l0+i*.36,l0+i*.36+.3,-13)
sprg(c[3]+.1,-11,240)
c=C['each'];h=c[2]-.08
for j in range(int((h-S['each'])/.17)):brushs(S['each']+j*.17,-12,.1);pop(S['each']+j*.17+.05,-17)
wh(h,-7)
for i in range(5):tick(h+.1+i*.1,520-50*i,-7);
sprg(c[3],-12,200)
c=C['idea'];put(sfx,shimmer(),c[1]-.05,db(-10));wh(c[2]-.1,-5);squish(c[2]-.05,-6,.6);n=int(.8*SR);q=np.arange(n)/SR;y=np.sin(2*np.pi*np.cumsum(np.linspace(180,620,n))/SR)*np.exp(-q/.5);put(sfx,fade(np.stack([y,y],1),.02,.2),c[2]-.05,db(-15));boom(c[3]+.45,-7)
c=C['eye'];squish(c[1]-.05,-4,.7);squish(c[1]+.55,-6,.7);put(sfx,clank(600,.3,.5),c[2]+.05,db(-6));wh(c[2]+.1,-9);pop(c[3]+.05,-5);put(sfx,shimmer(),c[3]+.05,db(-11))
c=C['parts']
for t0,f in((c[1],520),(c[2],640),(c[2]+.14,720),(c[2]+.54,420)):wh(t0,-12);pop(t0+.2,-6);tick(t0+.22,f,-6)
wh(c[3]-.05,-5);squish(c[3]-.05,-7,.5);put(sfx,shimmer(),c[3]+.05,db(-9))
c=C['stack']
for k in range(6):t=c[2]-.05+k*.24+.1;wh(t-.18,-15);tick(t,480+70*k,-3);put(sfx,wood(150+12*k),t,db(-6))
put(sfx,shimmer(),c[2]+1.5,db(-10))
c=C['fill'];a=S['fill']+.2;b=c[2]+.25
for i in range(24):pop(a+(b-a)*i/24,-12);tick(a+(b-a)*i/24,600+18*i,-15)
squish(b+.1,-5,.35);put(sfx,shimmer(),b+.12,db(-9))
c=C['wrap'];a=c[2]-.1;b=c[3]+.55;squish(a,-9,b-a)
for i in range(5):wh(a+(b-a)*i/5,-11,i%4)
pop(b,-5);put(sfx,shimmer(),b,db(-9))
c=C['huge'];wh(c[1]-.3,-8);boom(c[1]+.05,-1);rattle(c[1]+.1,c[1]+.8,-18,.09);wh(c[2]-.05,-10);ratch(c[2]-.05,c[2]+.3,12,-12)
for i in range(8):tick(c[3]-.1+i*.07,1200,-14)
sprg(c[3]+.5,-10,180)
c=C['mouth'];T=.42;b=c[1]-.1
for i in range(5):crunch(b+T*(i+.5),-9);tick(b+T*(i+.5),760,-9)
sprg(c[2]+.45,-11,230)
c=C['roll'];a=c[1]-.1;b=E['roll'];n=int((b-a)*SR);q=np.arange(n)/SR;y=lp(rng.normal(0,1,n),420)*(1+.6*np.sin(2*np.pi*3.2*q));put(sfx,fade(np.stack([y,y],1)/np.abs(y).max(),.15,.25),a,db(-9))
for i in range(4):wh(a+i*.5,-12,i%4)
squish(c[2]-.1,-6,.5);squish(c[3],-6,.6)
c=C['same'];n=int(1.0*SR);q=np.arange(n)/SR;y=np.sin(2*np.pi*np.cumsum(np.linspace(900,260,n))/SR);put(sfx,fade(np.stack([y,y],1),.1,.3),S['same']+.1,db(-19));wh(c[2]-.3,-4);put(sfx,shimmer(),c[3],db(-5));pop(c[3],-6)
c=C['reveal']
for i in range(4):brushs(S['reveal']+.15+i*.25,-13,.16)
sprg(c[1]+.2,-13,200);t=c[2]-.02;wh(t-.02,-3);boom(t,-2);put(sfx,shimmer(),t,db(-4))
for i in range(8):pop(t+i*.05,-11);tick(t+i*.05,500+80*i,-11)
c=C['cut'];T=.21
for i in range(int((E['cut']-S['cut'])/T)):t=S['cut']+i*T+.05;put(sfx,wood(190),t,db(-4));tick(t,980,-6);tick(t+.45,[1300,1500,1180][i%3],-15)
c=C['end'];put(sfx,shimmer(),S['end']+.05,db(-11));put(sfx,thud(48,.6,.6),S['end']+.08,db(-6));q=np.tile(load('bsb/0813.mp3'),(2,1));q/=np.abs(q).max();put(sfx,fade(q[:int((E['end']-S['end']+.1)*SR)],.05,.25),S['end']+.1,db(-9))
for i in range(26):tick(S['end']+.3+i*.075,rng.uniform(900,1700),-19)
c=C['gag'];boom(S['gag']+.3,-8);boom(c[1]+.05,-8);k=c[2]-.02;boom(k,-3);sprg(k+.05,-5,150)
n=int(1.0*SR);q=np.arange(n)/SR
for f in(233,247,349):y=np.sin(2*np.pi*f*q+3*np.sin(2*np.pi*6*q))*np.exp(-q/.5);put(sfx,np.stack([y,y],1),k,db(-15))
SEG=(('lick','idea'),('huge','roll'))
CUT=((C['mouth'][2]+.4,S['roll']),(C['reveal'][1]+.05,C['reveal'][2]-.06),(C['gag'][2]-.08,END))
```
