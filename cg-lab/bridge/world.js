import {THREE,V,rng,clamp,lerp,ss,noise,fbm,boxUV,rockGeo,blockGeo,prismGeo,logGeo,mergeGeometries} from './lib.js';
import {RGBELoader} from 'three/addons/loaders/RGBELoader.js';
export const U={uT:{value:0},uClipZ:{value:1e3},uRing:{value:0},uInner:{value:0},uUnder:{value:0},uSun:{value:V(.5,.8,.4)},uDeep:{value:new THREE.Color(.02,.30,.31)},uHaze:{value:new THREE.Color(.62,.76,.88)},uCam:{value:V(0,0,0)},uSurge:{value:0}};
export const GLSL=`
uniform float uT,uClipZ,uRing,uInner,uUnder,uSurge;uniform vec3 uSun,uDeep,uHaze;
float wl(vec2 p){return length(p)<uRing?uInner:0.;}
float caus(vec2 p,float t){mat2 m=mat2(.8,.6,-.6,.8);vec2 q=p*1.05;vec2 i=q;float c=1.;for(int n=0;n<4;n++){float tt=t*(1.-(3.5/float(n+1)));i=q+vec2(cos(tt-i.x)+sin(tt+i.y),sin(tt-i.y)+cos(tt+i.x));c+=1./length(vec2(q.x/(sin(i.x+tt)/.005),q.y/(cos(i.y+tt)/.005)));}
 c/=4.;c=1.17-pow(c,1.4);return clamp(pow(abs(c),8.),0.,3.);}
`;
// caustic web from animated cellular ridges (nicer + periodic-free)
const CELL=`
vec2 hh(vec2 p){p=vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3)));return fract(sin(p)*43758.5453);}
float web(vec2 p,float t){vec2 g=floor(p),f=fract(p);float a=8.,b=8.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 o=vec2(x,y);vec2 h=hh(g+o);h=.5+.42*sin(t+6.283*h);float d=length(o+h-f);if(d<a){b=a;a=d;}else if(d<b)b=d;}return b-a;}
float causticWeb(vec2 p,float t){vec2 w=vec2(sin(p.y*1.7+t*.7),cos(p.x*1.5-t*.6))*.22;float d=web(p*.62+w,t*1.1);return pow(1.-smoothstep(0.,.20,d),2.)*.9+pow(1.-smoothstep(0.,.55,d),2.)*.35;}
`;
export const GL=GLSL.replace(/float caus[\s\S]*$/,'')+CELL;
export function patch(m,o={}){m.onBeforeCompile=s=>{Object.assign(s.uniforms,U,o.uniforms||{});
 s.vertexShader='varying vec3 vWP;\n'+(o.vHead||'')+s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
 vec4 _w=vec4(transformed,1.);
 #ifdef USE_INSTANCING
 _w=instanceMatrix*_w;
 #endif
 vWP=(modelMatrix*_w).xyz;`+(o.vMain||''));
 s.fragmentShader='varying vec3 vWP;\n'+GL+(o.head||'')+'\n'+s.fragmentShader
 .replace('#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>
 ${o.noclip?'':'if(vWP.z>uClipZ)discard;'}`)
 .replace('#include <map_fragment>','#include <map_fragment>\n'+(o.map||''))
 .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\n'+(o.rough||'')+`
 {float w_=wl(vWP.xz);float wet=1.-smoothstep(w_+.05,w_+.35,vWP.y);diffuseColor.rgb*=mix(1.,.72,wet);roughnessFactor=mix(roughnessFactor,min(roughnessFactor,.45),wet);}`)
 .replace('#include <opaque_fragment>',`
 {float w_=wl(vWP.xz);float dw=w_-vWP.y;if(dw>0.&&vWP.z<=uClipZ-.02){float lit=clamp(dot(reflectedLight.directDiffuse,vec3(.4)),0.,1.);float c=causticWeb(vWP.xz+uSun.xz*dw*.8,uT*1.6);outgoingLight+=reflectedLight.directDiffuse*c*1.5*exp(-dw*.12)*smoothstep(0.,.25,dw);}
 float dist=length(cameraPosition-vWP);
 if(uUnder>.5){float f=1.-exp(-dist*.055);outgoingLight=mix(outgoingLight*vec3(.55,.95,.95),mix(vec3(.05,.36,.40),vec3(.30,.75,.78),smoothstep(-3.5,1.,vWP.y)),f);}
 else {float f=1.-exp(-max(dist-35.,0.)*.0042);outgoingLight=mix(outgoingLight,uHaze,f*.8);}}
 ${o.end||''}
 #include <opaque_fragment>`)};
 m.customProgramCacheKey=()=>'p'+(o.key||JSON.stringify([o.map,o.end,o.noclip,o.rough,o.vMain]));return m}
const TL=new THREE.TextureLoader();
export function tex(n,k='Color',rep=1){const t=TL.load(`/assets/t/${n}_${k}.jpg`);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rep,rep);t.anisotropy=4;if(k=='Color')t.colorSpace=THREE.SRGBColorSpace;return t}
export function std(n,o={},p={}){const {rep=1,ns=1,...r}=o;const m=new THREE.MeshStandardMaterial({map:tex(n,'Color',rep),normalMap:tex(n,'NormalGL',rep),normalScale:new THREE.Vector2(ns,ns),roughness:.85,...r});return patch(m,p)}
export const cx=z=>z<-26?Math.pow((-z-26)/30,2)*14:0;
export function bed(x,z,bar=true){const d=Math.abs(x-cx(z)+1.2*noise(z*.09,3)*ss(8,30,Math.abs(z)));let y=lerp(-3.2,.5,ss(8.5,14.6,d));y+=ss(13.6,21,d)*6.6;y+=ss(20,60,d)*7*(1+.8*noise(x*.03,z*.03));
 y+=.12*noise(x*.5,z*.5)+.35*fbm(x*.12,z*.12,5)*ss(12,20,d);if(bar)y+=2.98*Math.exp(-Math.pow(x/8,4)-Math.pow((z-22.5)/6.5,4));return y}
export const M={};
export async function buildWorld(scene,ren){
 const hdr=await new RGBELoader().setDataType(THREE.FloatType).loadAsync('/assets/dl/kloofendal_48d_partly_cloudy_puresky_2k.hdr');
 const d=hdr.image.data,W=hdr.image.width,H=hdr.image.height;let mx=0,mi=0;for(let i=0;i<d.length;i+=4){const l=d[i]+d[i+1]+d[i+2];if(l>mx){mx=l;mi=i/4}}
 const su=(mi%W+.5)/W,sv=(Math.floor(mi/W)+.5)/H;for(let i=0;i<d.length;i++)d[i]=Math.min(d[i],9);
 hdr.mapping=THREE.EquirectangularReflectionMapping;hdr.minFilter=THREE.LinearFilter;hdr.magFilter=THREE.LinearFilter;hdr.wrapS=THREE.RepeatWrapping;hdr.needsUpdate=true;
 // equirect dir: u=atan(z,x)/2pi+.5
 const phi=(su-.5)*Math.PI*2,th=(.5-sv)*Math.PI*(hdr.flipY?1:1);const sdir=V(Math.cos(phi)*Math.cos(th),Math.sin(th),Math.sin(phi)*Math.cos(th));
 const want=Math.atan2(.62,-.62); // sun: behind camera, left
 const rot=want-phi; // rotate about y in (x,z) plane
 const sun=V(Math.cos(want)*Math.cos(Math.abs(th)),Math.sin(Math.abs(th)),Math.sin(want)*Math.cos(Math.abs(th))).normalize();
 U.uSun.value.copy(sun);scene.userData={hdr,rot,sun};console.log('sun',su,sv,sun.toArray().map(v=>v.toFixed(2)).join());
 const pm=new THREE.PMREMGenerator(ren);scene.environment=pm.fromEquirectangular(hdr).texture;scene.environmentRotation=new THREE.Euler(0,rot,0);scene.environmentIntensity=.62;
 const L=new THREE.DirectionalLight(0xfff1dc,3.9);L.castShadow=true;L.shadow.mapSize.set(4096,4096);L.shadow.bias=-.0004;L.shadow.normalBias=.035;L.shadow.radius=2.2;scene.add(L,L.target);scene.userData.L=L;
 // sky dome
 const sky=new THREE.Mesh(new THREE.SphereGeometry(400,48,24),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:{m:{value:hdr},r:{value:rot},...U},vertexShader:'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
  fragmentShader:`uniform sampler2D m;uniform float r;uniform vec3 uHaze;varying vec3 d;void main(){vec3 n=normalize(d);float c=cos(r),s=sin(r);vec2 q=vec2(c*n.x+s*n.z,-s*n.x+c*n.z);vec2 uv=vec2(atan(q.y,q.x)/6.2831853+.5,asin(clamp(abs(n.y),0.,1.))/3.1415926+.5);vec3 k=textureLod(m,uv,0.).rgb;k=min(k,vec3(3.));k=mix(k,k*vec3(.80,.98,1.18),.6);gl_FragColor=vec4(mix(uHaze*1.02,k*1.05,smoothstep(0.,.16,n.y)),1.);}`}));
 sky.frustumCulled=false;sky.renderOrder=-10;scene.add(sky);
 // terrain
 const nx=300,nz=300,g=new THREE.PlaneGeometry(1,1,nx,nz);const p=g.attributes.position,uv=g.attributes.uv;const warp=t=>Math.sign(t)*(Math.abs(t)*.35+.65*Math.pow(Math.abs(t),2.6));
 for(let i=0;i<p.count;i++){const x=warp(p.getX(i)*2)*130,z=warp(-p.getY(i)*2)*130-12;p.setXYZ(i,x,bed(x,z),z);uv.setXY(i,x*.16,z*.16)}g.computeVertexNormals();
 const sand=tex('Ground054'),grass=tex('Ground037'),gr2=tex('Grass004'),peb=tex('Rocks011');
 const gm=patch(new THREE.MeshStandardMaterial({map:sand,normalMap:tex('Ground037','NormalGL'),normalScale:new THREE.Vector2(.7,.7),roughness:.95}),{key:'terrain',uniforms:{tG:{value:grass},tG2:{value:gr2},tP:{value:peb},tN:{value:null}},head:'uniform sampler2D tG,tG2,tP;',
  map:`{vec2 u=vWP.xz*.16;vec3 s=texture2D(map,u*1.3).rgb*vec3(1.18,1.1,.98);vec3 pb=texture2D(tP,u*1.9).rgb*1.5;vec3 g=mix(texture2D(tG,u*.9).rgb,texture2D(tG2,u*1.7).rgb*1.35,.6)*vec3(1.05,1.1,.75);float n=texture2D(tG,u*.13).g+texture2D(tP,u*.31).g*.5;
  float k=smoothstep(.35,1.0,vWP.y+ (n-.55)*1.5);s=mix(s,pb,smoothstep(.42,.62,n)*.45);diffuseColor.rgb=mix(s,g*(.7+.6*texture2D(tG,u*.05).g*1.6),k);}`});
 const ter=new THREE.Mesh(g,gm);ter.receiveShadow=true;ter.castShadow=false;scene.add(ter);M.ter=ter;
 // mountains
 const mg=[];{const na=200,nr=44,pos=[],idx=[];for(let i=0;i<=na;i++){const a=i/na*Math.PI*2;for(let j=0;j<=nr;j++){const q=j/nr,rr=98+q*125;const x=Math.cos(a)*rr,z=Math.sin(a)*rr;let rg=0,am=1,f=.017;for(let o=0;o<5;o++){const v=1-Math.abs(noise(x*f+o*31+4,z*f+9));rg+=am*v*v;am*=.5;f*=2.07}const env=Math.sin(clamp(q*1.25)*Math.PI*.5)*(1-.35*q);const y=2+Math.pow(rg/1.9,2.1)*62*env*(.62+.38*noise(a*2.1,7));pos.push(x,y,z);if(i<na&&j<nr){const k=i*(nr+1)+j;idx.push(k,k+1,k+nr+1,k+1,k+nr+2,k+nr+1)}}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();const n=g.attributes.normal;if(n.getY(500)<0){const ix=g.index.array;for(let i=0;i<ix.length;i+=3){const t=ix[i];ix[i]=ix[i+1];ix[i+1]=t}g.computeVertexNormals()}const uv=[];for(let i=0;i<pos.length;i+=3)uv.push(pos[i]*.06,pos[i+2]*.06+pos[i+1]*.05);g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));mg.push(g)}
 const mm=patch(new THREE.MeshStandardMaterial({map:tex('Grass004'),roughness:1,normalMap:tex('Rocks011','NormalGL'),normalScale:new THREE.Vector2(1.6,1.6)}),{key:'mnt',uniforms:{tP:{value:tex('Rock030')}},head:'uniform sampler2D tP;',map:`{vec3 r=texture2D(tP,vMapUv*1.4).rgb*1.7;float n=texture2D(tP,vMapUv*.35).g;vec3 g=diffuseColor.rgb*vec3(.55,.72,.36)*(.75+.7*texture2D(tP,vMapUv*.13).g*2.);diffuseColor.rgb=mix(g,r,smoothstep(.20,.36,n*.6+(1.-normalize(cross(dFdx(vWP),dFdy(vWP))).y)*.22+vWP.y*.001));}`});
 scene.add(new THREE.Mesh(mergeGeometries(mg),mm));
 trees(scene);grassTufts(scene);bankRocks(scene);
}
function leafTex(kind){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');const r=rng(kind+3);g.clearRect(0,0,256,256);for(let i=0;i<120;i++){const a=r()*6.28,q=Math.sqrt(r())*100,x=128+Math.cos(a)*q,y=128+Math.sin(a)*q;g.save();g.translate(x,y);g.rotate(r()*6.28);const l=60+r()*70;g.fillStyle=`rgb(${l*.62|0},${l*1.08|0},${l*.28|0})`;g.beginPath();g.ellipse(0,0,15+r()*7,6+r()*3,0,0,7);g.fill();g.strokeStyle='rgba(20,40,10,.35)';g.beginPath();g.moveTo(-14,0);g.lineTo(14,0);g.stroke();g.restore()}
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t}
function treeGeo(seed,slim){const r=rng(seed),leaf=[],pos=[],nor=[],uv=[],col=[];const cs=[];const n=slim?9:11;for(let i=0;i<n;i++){const a=r()*6.28;if(slim)cs.push([Math.cos(a)*.25,1.4+i*.72,Math.sin(a)*.25,1.0*Math.sin((i+1.6)/(n+1.4)*3.1)+.18]);else{const q=i?1.5*Math.sqrt(r()):0;cs.push([Math.cos(a)*q,3.4+r()*2.3+(i?0:.9),Math.sin(a)*q,1.05+r()*.55])}}
 const N=slim?46:52;const C=V(0,slim?4.5:4,0);for(const[x,y,z,s]of cs)for(let k=0;k<N;k++){const d=V(r()*2-1,r()*2-1,r()*2-1).normalize();const c=V(x,y,z).addScaledVector(d,s*(.72+r()*.3));const w=(slim?.42:.62)*(.8+r()*.5);const t=V(r()*2-1,r()*2-1,r()*2-1).cross(d).normalize(),b=d.clone().cross(t).normalize();t.addScaledVector(d,(r()-.5)*1.1).normalize();
  const nn=d.clone().multiplyScalar(.75).add(c.clone().sub(C).normalize().multiplyScalar(.5)).add(V(0,.25,0)).normalize();const ao=lerp(.42,1.12,clamp((c.y-y)/s*.5+.5))*(.85+r()*.3);const P=[[-1,-1],[1,-1],[1,1],[-1,1]].map(([u,v])=>c.clone().addScaledVector(t,u*w).addScaledVector(b,v*w));for(const i of[0,1,2,0,2,3]){pos.push(P[i].x,P[i].y,P[i].z);nor.push(nn.x,nn.y,nn.z);uv.push([0,1,1,0][i],[0,0,1,1][i]);col.push(ao,ao,ao*.95)}}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));
 const tr=new THREE.CylinderGeometry(.1,.24,slim?3:4.4,8);tr.translate(0,slim?1.2:2,0);return[g,tr]}
function trees(scene){const lt=leafTex(1);const lm=patch(new THREE.MeshStandardMaterial({map:lt,alphaTest:.45,side:THREE.DoubleSide,vertexColors:true,roughness:.8}),{key:'leaf',end:'outgoingLight+=diffuseColor.rgb*vec3(.10,.12,.02);'});
 lm.shadowSide=THREE.DoubleSide;const bm=std('Bark007',{color:0x8a7358});
 const dm=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,map:lt,alphaTest:.45,side:THREE.DoubleSide});
 for(let k=0;k<4;k++){const slim=k==3;const[g,t]=treeGeo(11+k,slim);const r=rng(90+k),list=[];let tries=0;while(list.length<(slim?34:92)&&tries++<9000){const far=r()<.25;const x=(r()*2-1)*(far?75:58),z=far?60-r()*60:-6-r()*72;const d=Math.abs(x-cx(z));if(d<21.5||(Math.abs(z)<7.5&&d<34)||bed(x,z)<5.5)continue;if(z>8&&d<30)continue;list.push([x,z,(slim?1.1:1.05)+r()*.65,r()*6.28])}
  for(const[geo,mat]of[[g,lm],[t,bm]]){const m=new THREE.InstancedMesh(geo,mat,list.length);const o=new THREE.Object3D();list.forEach(([x,z,s,a],i)=>{o.position.set(x,bed(x,z)-.2,z);o.scale.setScalar(s);o.rotation.y=a;o.updateMatrix();m.setMatrixAt(i,o.matrix);if(mat==lm)m.setColorAt(i,new THREE.Color().setHSL(.22+r()*.07,.25,.72+r()*.2))});m.castShadow=true;m.receiveShadow=true;if(mat==lm)m.customDepthMaterial=dm;m.frustumCulled=false;scene.add(m)}}}
function grassTufts(scene){const pos=[],nor=[],col=[];const r=rng(7);for(let i=0;i<16;i++){const a=r()*6.28,q=r()*.22,h=.22+r()*.34,x=Math.cos(a)*q,z=Math.sin(a)*q,b=r()*6.28,w=.022,lx=Math.cos(b)*w,lz=Math.sin(b)*w,tx=x+(r()-.5)*.3,tz=z+(r()-.5)*.3;pos.push(x-lx,0,z-lz,x+lx,0,z+lz,tx,h,tz);for(let k=0;k<3;k++)nor.push(0,1,0);col.push(.35,.4,.3,.35,.4,.3,1.1,1.1,.9)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));
 const m=patch(new THREE.MeshStandardMaterial({color:0x7d9a3c,vertexColors:true,side:THREE.DoubleSide,roughness:.9}),{key:'tuft'});const N=7000,im=new THREE.InstancedMesh(g,m,N),o=new THREE.Object3D();let i=0,t=0;while(i<N&&t++<90000){const x=(r()*2-1)*34,z=-r()*62+26;const y=bed(x,z);if(y<.75||Math.abs(x-cx(z))<12)continue;o.position.set(x,y-.03,z);o.rotation.y=r()*6;o.scale.setScalar(.8+r()*1.3);o.updateMatrix();im.setMatrixAt(i++,o.matrix)}im.count=i;im.receiveShadow=true;im.frustumCulled=false;scene.add(im)}
function bankRocks(scene){const mat=std('Rock030',{rep:1,color:0xd8d2c8});const r=rng(31),o=new THREE.Object3D();for(let k=0;k<4;k++){const g=rockGeo(40+k,.75),N=k==0?160:110,im=new THREE.InstancedMesh(g,mat,N);let i=0,t=0;while(i<N&&t++<9000){const z=-r()*78+30,side=r()<.5?-1:1;const d=k==0?r()*13:11.6+r()*r()*6;const x=cx(z)+side*d;if(Math.hypot(x,z)<9.5||(Math.abs(z)<4&&d>10)||(Math.abs(x)<10&&z>2&&z<30&&k))continue;const s=k==0?.08+r()*.16:.2+Math.pow(r(),3)*1.3;o.position.set(x,bed(x,z)+s*.15,z);o.rotation.set(r()*.6,r()*6.28,r()*.6);o.scale.set(s*(1+r()*.4),s,s);o.updateMatrix();im.setMatrixAt(i++,o.matrix)}im.count=i;im.castShadow=im.receiveShadow=true;im.frustumCulled=false;scene.add(im);(M.rocks=M.rocks||[]).push(im)}}
