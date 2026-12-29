import {THREE,V,rng} from './lib.js';
import {U,GL} from './world.js';
function nTex(){const S=256,h=new Float32Array(S*S);const r=rng(3);const waves=[];for(let i=0;i<60;i++){const f=1+Math.floor(r()*r()*13);const a=r()*6.283;const kx=Math.round(Math.cos(a)*f),ky=Math.round(Math.sin(a)*f);if(!kx&&!ky)continue;waves.push([kx,ky,r()*6.28,1/Math.pow(Math.hypot(kx,ky),1.15)])}
 for(let y=0;y<S;y++)for(let x=0;x<S;x++){let s=0;for(const[a,b,p,w]of waves){const q=Math.sin((a*x+b*y)/S*6.2832+p);s+=w*(1-Math.abs(q)*1.6)}h[y*S+x]=s}
 const d=new Uint8Array(S*S*4);for(let y=0;y<S;y++)for(let x=0;x<S;x++){const g=(a,b)=>h[((b+S)%S)*S+(a+S)%S];const dx=(g(x+1,y)-g(x-1,y))*9,dy=(g(x,y+1)-g(x,y-1))*9;const i=(y*S+x)*4;d[i]=128+Math.max(-127,Math.min(127,dx*14));d[i+1]=128+Math.max(-127,Math.min(127,dy*14));d[i+2]=Math.max(0,Math.min(255,128+h[y*S+x]*32));d[i+3]=255}
 const t=new THREE.DataTexture(d,S,S);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t}
export const W={};
export function pipeline(ren,scene,w,h,sky){
 const mk=(o={})=>new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,...o});
 const A=mk({samples:4,depthTexture:new THREE.DepthTexture(w,h,THREE.UnsignedIntType)});const B=mk();const AO=new THREE.WebGLRenderTarget(w>>1,h>>1);const BL=[2,4].map(k=>new THREE.WebGLRenderTarget((w/k/2)|0,(h/k/2)|0,{type:THREE.HalfFloatType}));
 const com={...U,tC:{value:A.texture},tD:{value:A.depthTexture},tAO:{value:AO.texture},res:{value:new THREE.Vector2(w,h)},nf:{value:new THREE.Vector2()},iP:{value:new THREE.Matrix4()},sky:{value:sky.hdr},rot:{value:sky.rot},tN:{value:nTex()},iPV:{value:new THREE.Matrix4()}};W.com=com;
 const DZ=`uniform sampler2D tD;uniform vec2 nf,res;float vz(vec2 uv){float d=texture2D(tD,uv).r;return nf.x*nf.y/(nf.y-d*(nf.y-nf.x));}`;
 const fsV='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}';
 const quad=(fs,u)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({vertexShader:fsV,fragmentShader:fs,uniforms:u,depthTest:false,depthWrite:false}));m.frustumCulled=false;const s=new THREE.Scene();s.add(m);return{s,m}};
 const oc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
 const ao=quad(`varying vec2 vUv;uniform mat4 iP;${DZ}
 vec3 vp(vec2 uv){float z=vz(uv);vec4 p=iP*vec4(uv*2.-1.,.5,1.);p.xyz/=p.w;return p.xyz/(-p.z)*z;}
 void main(){vec3 P=vp(vUv);if(P.z<-120.){gl_FragColor=vec4(1.);return;}vec2 e=2./res;vec3 a=vp(vUv+vec2(e.x,0.))-P,b=P-vp(vUv-vec2(e.x,0.)),c=vp(vUv+vec2(0.,e.y))-P,d=P-vp(vUv-vec2(0.,e.y));vec3 dx=abs(a.z)<abs(b.z)?a:b,dy=abs(c.z)<abs(d.z)?c:d;vec3 N=normalize(cross(dx,dy));
 float R=.85,o=0.;float rn=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))));for(int i=0;i<12;i++){float t=(float(i)+rn)*2.3999;float r=sqrt((float(i)+.6)/12.)*R;vec2 off=vec2(cos(t),sin(t))*r/(-P.z)*1.25*vec2(res.y/res.x,1.);off=clamp(off,-.09,.09);vec3 Q=vp(vUv+off)-P;float l=length(Q);o+=max(0.,dot(Q,N)/l-.12)*smoothstep(R*2.2,R*.4,l);}
 gl_FragColor=vec4(vec3(clamp(1.-o/12.*2.1,0.,1.)),1.);}`,{tD:com.tD,nf:com.nf,res:com.res,iP:com.iP});
 // copy with AO
 const S2=new THREE.Scene();const copy=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({uniforms:com,depthTest:false,depthWrite:false,vertexShader:fsV,fragmentShader:`varying vec2 vUv;uniform sampler2D tC,tAO;uniform float uUnder;${DZ}
 void main(){vec3 c=texture2D(tC,vUv).rgb;float z=vz(vUv);float a=0.,w=0.;vec2 e=2./res;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 u=vUv+vec2(x,y)*e*1.3;float zz=vz(u);float k=exp(-abs(zz-z)*3.);a+=texture2D(tAO,u).r*k;w+=k;}a/=w;if(z<200.)c*=mix(1.,a,.85);if(uUnder>.5&&z>250.)c=vec3(.16,.60,.63);gl_FragColor=vec4(c,1.);}`}));
 copy.frustumCulled=false;copy.renderOrder=-100;S2.add(copy);
 // water
 const wg=new THREE.PlaneGeometry(1,1,150,260);{const p=wg.attributes.position;for(let i=0;i<p.count;i++){const v=-p.getY(i)*2,u=p.getX(i)*2;p.setXYZ(i,u*24,0,(v<0?-Math.pow(-v,1.7)*95:v*46))}}
 const wv=`varying vec3 P;varying vec4 C;uniform float uT,uRing,uInner,uSurge;uniform vec2 dummy;
 float bend(float z){return z<-26.?pow((-z-26.)/30.,2.)*14.:0.;}
 void main(){vec3 p=position;p.x+=bend(p.z);float r=length(p.xz);bool in_=r<uRing;p.y=in_?uInner:.05*sin(p.x*.9+uT*1.7)+.05*sin(p.z*.7-uT*3.1+p.x*.3)+uSurge*(.22*sin(p.z*1.1-uT*7.+p.x*.5)+.16*sin(p.z*.6-uT*5.-p.x*.9));P=p;C=projectionMatrix*viewMatrix*vec4(p,1.);gl_Position=C;}`;
 const wm=new THREE.ShaderMaterial({uniforms:{...com,uPier:{value:0},uFoam:{value:0},uLeak:{value:0},uRW:{value:.55}},vertexShader:wv,side:THREE.DoubleSide,depthWrite:true,fragmentShader:`varying vec3 P;varying vec4 C;uniform sampler2D tC,tN,sky;uniform float rot,uPier,uFoam,uLeak,uRW;${GL}${DZ}
 vec3 env(vec3 n,float l){float c=cos(rot),s=sin(rot);n.y=abs(n.y);vec2 q=vec2(c*n.x+s*n.z,-s*n.x+c*n.z);vec2 uv=vec2(atan(q.y,q.x)/6.2831853+.5,asin(clamp(n.y,0.,1.))/3.1415926+.5);return min(textureLod(sky,uv,l).rgb,vec3(2.5));}
 void main(){if(P.z>uClipZ)discard;float r=length(P.xz);bool in_=uRing>0.&&r<uRing;if(uRing>0.&&abs(r-uRing)<uRW)discard;
 vec2 uv=C.xy/C.w*.5+.5;float d=C.w;float zs=vz(uv);if(zs<d)discard;
 float fl=in_?.12:1.;vec2 q=P.xz;vec3 n1=texture2D(tN,q*.07+vec2(.01,-.16)*uT*fl).xyz,n2=texture2D(tN,q*.17*mat2(.8,.6,-.6,.8)+vec2(-.05,-.22)*uT*fl).xyz,n3=texture2D(tN,q*.42+vec2(.05,-.55)*uT*fl).xyz;
 vec2 nn=((n1.xy-.5)*.9+(n2.xy-.5)*.7+(n3.xy-.5)*.35)*(in_?.35:1.)*(1.+uSurge*.9);nn*=1./(1.+d*.012);vec3 N=normalize(vec3(-nn.x*.55,1.,-nn.y*.55));vec3 I=normalize(P-cameraPosition);
 if(uUnder>.5){float w=causticWeb(P.xz*.9,uT*1.5)+.6*causticWeb(P.xz*.35+3.,uT);vec3 c=mix(vec3(.16,.60,.63),vec3(.75,1.05,1.),clamp(w*.75,0.,1.));c=mix(c,vec3(.24,.70,.73),1.-exp(-d*.05));gl_FragColor=vec4(c,1.);return;}
 vec2 o=nn*vec2(1.,-1.)*.055*clamp((zs-d)*.5,0.,1.)/(1.+d*.04);float z2=vz(uv+o);vec2 u2=z2>d?uv+o:uv;z2=max(z2>d?z2:zs,d);float th=z2-d;float dep=th*max(-I.y,.12)*1.15;
 vec3 c=texture2D(tC,u2).rgb;c*=exp(-th*vec3(.24,.055,.05)*.75-dep*vec3(.18,.02,.03));c=mix(c,uDeep*vec3(1.,1.25,1.2),1.-exp(-dep*.24));
 float F=.02+.98*pow(1.-max(dot(-I,N),0.),5.);vec3 R=reflect(I,N);vec3 e=env(R,2.5)*vec3(.8,.93,1.);c=mix(c,e,clamp(F*.85,0.,.7));
 vec3 Hh=normalize(uSun-I);c+=vec3(1.,.95,.85)*pow(max(dot(Hh,N),0.),900.)*5.*(in_?.2:1.);
 float ft=n3.z*.5+n2.z*.6;float foam=smoothstep(.32,.0,zs-d+(ft-.55)*.35)*.85*smoothstep(.25,.75,ft+.25);if(in_)foam*=mix(1.,.12,smoothstep(-2.,-2.9,uInner));
 vec2 qw=q+vec2(sin(q.y*.13+uT*.2)*1.9,sin(q.x*.21)*2.3);float big=texture2D(tN,q*.021+vec2(.0,-uT*.03)).z;float st=texture2D(tN,vec2(qw.x*.23,qw.y*.047-uT*.2)).z*.45+texture2D(tN,vec2(qw.x*.61+.3,qw.y*.13-uT*.5)).z*.3+big*.35;foam+=smoothstep(.66-.13*uFoam,.86-.12*uFoam,st)*(.12+uFoam*.95)*(in_?0.:1.);
 if(uPier>0.){float hw=1.9;float zz=q.y+4.6;float ax=abs(q.x);float k=hw*clamp(zz/3.,0.,1.)+.12+max(zz-7.,0.)*.10;float band=exp(-pow((ax-k)/(.22+max(zz,0.)*.035),2.))*step(-.2,zz)*exp(-max(zz,0.)*.055);float bow=exp(-pow(length(q-vec2(0.,-4.9))/.7,2.));foam+=uPier*(band*smoothstep(.40,.62,n1.z*.35+texture2D(tN,qw*vec2(.31,.10)+vec2(.2,-uT*.33)).z*.4+texture2D(tN,q*vec2(.55,.21)*mat2(.96,.28,-.28,.96)+vec2(0.,-uT*.6)).z*.3)*1.2+bow*.9);}
 if(uRing>0.&&!in_){float g=r-uRing-.75;foam+=exp(-g*g*6.)*smoothstep(.35,.7,ft)*.7;}
 if(in_&&uLeak>0.){float g=uRing-r-1.2;foam+=uLeak*exp(-g*g*1.2)*smoothstep(.3,.6,ft);}
 c=mix(c,vec3(.92,.97,.98)*(.95),clamp(foam,0.,.95));
 float fg=1.-exp(-max(d-35.,0.)*.0042);c=mix(c,uHaze,fg*.8);gl_FragColor=vec4(c,1.);}`});
 const wat=new THREE.Mesh(wg,wm);wat.frustumCulled=false;wat.visible=false;S2.add(wat);W.mat=wm;W.mesh=wat;
 // soft particles
 const MAX=5000;const pg=new THREE.InstancedBufferGeometry();pg.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));pg.setIndex([0,1,2,0,2,3]);const pa=new THREE.InstancedBufferAttribute(new Float32Array(MAX*4),4),pc=new THREE.InstancedBufferAttribute(new Float32Array(MAX*4),4);pg.setAttribute('a',pa);pg.setAttribute('c',pc);
 const pm=new THREE.ShaderMaterial({uniforms:com,transparent:true,depthWrite:false,vertexShader:`attribute vec4 a,c;varying vec4 k;varying vec2 q;varying vec4 C;void main(){k=c;q=position.xy;vec4 v=viewMatrix*vec4(a.xyz,1.);v.xy+=position.xy*a.w;C=projectionMatrix*v;gl_Position=C;}`,fragmentShader:`varying vec4 k;varying vec2 q;varying vec4 C;${DZ}void main(){float r=dot(q,q);if(r>1.)discard;vec2 uv=C.xy/C.w*.5+.5;float dz=vz(uv)-C.w;if(dz<0.)discard;vec3 c=k.rgb*(.78+.3*(q.y*.6-q.x*.5+.3));gl_FragColor=vec4(c,k.a*(1.-r*r)*clamp(dz*4.,0.,1.));}`});
 const pts=new THREE.Mesh(pg,pm);pts.frustumCulled=false;pts.renderOrder=20;S2.add(pts);
 W.p={n:0,add(x,y,z,s,r,g,b,al){if(this.n>=MAX||al<=.01||z>U.uClipZ.value)return;const i=this.n++;pa.setXYZW(i,x,y,z,s);pc.setXYZW(i,r,g,b,al)}};
 // clear jets/streams
 W.S2=S2;W.streamMat=(op=1)=>new THREE.ShaderMaterial({uniforms:{...com,op:{value:op}},transparent:true,depthWrite:false,side:THREE.DoubleSide,vertexShader:`varying vec2 v;varying vec4 C;varying vec3 N;void main(){v=uv;N=normalize(normalMatrix*mat3(modelMatrix)*normal);C=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position=C;}`,fragmentShader:`varying vec2 v;varying vec4 C;varying vec3 N;uniform sampler2D tN;uniform float uT,op;${DZ}void main(){vec2 uv=C.xy/C.w*.5+.5;if(vz(uv)<C.w)discard;float n=texture2D(tN,vec2(v.x*1.7-uT*2.3,v.y*2.)).z*.6+texture2D(tN,vec2(v.x*4.-uT*4.,v.y*3.)).z*.4;gl_FragColor=vec4(mix(vec3(.45,.78,.85),vec3(1.),smoothstep(.35,.65,n)),op*(.55+.45*smoothstep(.3,.6,n)));}`});
 // bloom + final
 const dn=quad(`varying vec2 vUv;uniform sampler2D t;uniform vec2 px;uniform float th;void main(){vec3 s=vec3(0.);for(int y=-1;y<=2;y++)for(int x=-1;x<=2;x++)s+=min(texture2D(t,vUv+(vec2(x,y)-.5)*px).rgb,vec3(6.));s/=16.;gl_FragColor=vec4(max(s-th,0.),1.);}`,{t:{value:null},px:{value:new THREE.Vector2()},th:{value:0}});
 const fin=quad(`varying vec2 vUv;uniform sampler2D t,b1,b2;uniform float uUnder,fl,uDusk;vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
 void main(){vec3 c=texture2D(t,vUv).rgb;c+=texture2D(b1,vUv).rgb*.10+texture2D(b2,vUv).rgb*.13;c*=mix(vec3(1.),vec3(1.08,.62,.42),uDusk);c=aces(c*.80);c=pow(c,vec3(1./2.2));float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,1.16);vec2 q=vUv-.5;c*=1.-dot(q,q)*.32;c=mix(c,vec3(1.),fl);gl_FragColor=vec4(c,1.);}`,{t:{value:B.texture},b1:{value:BL[0].texture},b2:{value:BL[1].texture},uUnder:U.uUnder,uDusk:U.uDusk,fl:{value:0}});W.fin=fin;
 return cam=>{U.uCam.value.copy(cam.position);com.nf.value.set(cam.near,cam.far);com.iP.value.copy(cam.projectionMatrixInverse);pg.instanceCount=W.p.n;pa.needsUpdate=pc.needsUpdate=true;
  ren.toneMapping=THREE.NoToneMapping;ren.shadowMap.needsUpdate=true;
  ren.setRenderTarget(A);ren.render(scene,cam);ren.setRenderTarget(AO);ren.render(ao.s,oc);
  ren.setRenderTarget(B);ren.render(S2,cam);
  dn.m.material.uniforms.t.value=B.texture;dn.m.material.uniforms.th.value=.95;dn.m.material.uniforms.px.value.set(1.5/w,1.5/h);ren.setRenderTarget(BL[0]);ren.render(dn.s,oc);
  dn.m.material.uniforms.t.value=BL[0].texture;dn.m.material.uniforms.th.value=0;dn.m.material.uniforms.px.value.set(8/w,8/h);ren.setRenderTarget(BL[1]);ren.render(dn.s,oc);
  ren.setRenderTarget(null);ren.render(fin.s,oc)}
}
