// Sky, sea surface, underwater light, seabed, drifting ice, particles
import * as T from '../lib/three.module.min.js';
export const U={uT:{value:0},uSun:{value:new T.Vector3(0,.3,-1)},uUnder:{value:0},uNight:{value:0},uHor:{value:new T.Color()},uZen:{value:new T.Color()},uGlow:{value:new T.Color()},
 uDeep:{value:new T.Color()},uFogW:{value:new T.Color()},uTex:{value:null},uPing:{value:new T.Vector4(0,0,0,-1)},uSub:{value:new T.Vector4()},uSub2:{value:new T.Vector4()},uShips:{value:[new T.Vector4(0,0,0,-1),new T.Vector4(0,0,0,-1)]},
 uPack:{value:0},uLin:{value:0},uDim:{value:1},uChop:{value:1},uFlash:{value:0},uRock:{value:null},uRockN:{value:null},uSmoke:{value:null},uFire:{value:new T.Vector4(0,0,0,0)},uRimK:{value:0}};
const S=(r,g,b)=>new T.Color().setRGB(r/255,g/255,b/255,T.LinearSRGBColorSpace); // display-space colour, used as is by the shaders
export const TIMES={
 dusk:{name:'Low sun',sun:[-.55,.17,-.82],hor:S(247,190,140),zen:S(62,104,146),glow:S(255,150,70),sea:S(16,62,78),i:3.1,c:0xffc792,amb:.62,exp:1.05},
 day:{name:'Clear day',sun:[.5,.62,-.6],hor:S(196,222,232),zen:S(44,112,176),glow:S(255,240,214),sea:S(12,84,104),i:3.6,c:0xfff1dc,amb:.8,exp:1.0},
 night:{name:'Aurora night',sun:[.42,.42,-.8],hor:S(28,54,76),zen:S(5,11,28),glow:S(150,180,210),sea:S(5,24,36),i:.9,c:0xa9c8ff,amb:.9,exp:1.25}};
export const WAVES=[[.8,.6,.62,92],[-.35,.94,.38,57],[.98,-.17,.22,33],[-.7,-.7,.11,19],[.2,-.98,.07,11.5]].map(([x,z,a,l])=>{const k=2*Math.PI/l;return{x:x*k,z:z*k,a,w:Math.sqrt(9.8*k)}});
export function waveY(x,z,t){let h=0;for(const w of WAVES)h+=w.a*Math.sin(w.x*x+w.z*z-w.w*t);return h*U.uChop.value}
const waveGL=`vec3 wave(vec2 p){vec3 r=vec3(0.);float a;${WAVES.map(w=>`a=dot(p,vec2(${w.x.toFixed(6)},${w.z.toFixed(6)}))-uT*${w.w.toFixed(5)};r+=vec3(vec2(${(w.x*w.a).toFixed(6)},${(w.z*w.a).toFixed(6)})*cos(a),${w.a.toFixed(3)}*sin(a));`).join('')}return r*uChop;}`;
const common=`precision highp float;uniform float uT,uUnder,uNight,uLin,uDim,uPack,uChop;uniform float uFlash;uniform vec3 uSun,uHor,uZen,uGlow,uDeep,uFogW;uniform sampler2D uTex;`;
const skyGL=`
vec3 sky(vec3 d,float full){
 float h=max(d.y,0.);float s=max(dot(d,uSun),0.);
 vec3 c=mix(uHor,uZen,1.-pow(1.-min(h*1.15,1.),2.6));
 float low=1.-smoothstep(.0,.55,uSun.y);
 c+=uGlow*(pow(s,6.)*.30*low+pow(s,28.)*.16)*(1.-uNight*.7);
 if(full>.5){
  vec2 q=d.xz/(d.y+.16);
  float n=texture2D(uTex,q*.035+uT*.0006).b*.6+texture2D(uTex,q*.11-uT*.0009).b*.3+texture2D(uTex,q*.31).b*.12;
  float cl=smoothstep(.5,.78,n)*smoothstep(.0,.16,d.y);
  vec3 cc=mix(uHor*1.03,vec3(1.),.35)*(1.-uNight*.8)+uGlow*pow(s,5.)*.35;
  c=mix(c,cc,cl*.72*(1.-uNight*.55));
  if(uNight>.5){
   vec2 g=d.xz/(d.y+.35)*62.;vec2 id=floor(g);float r=fract(sin(dot(id,vec2(12.9898,78.233)))*43758.5453);
   vec2 o=fract(g)-.5;c+=vec3(.9,.95,1.)*smoothstep(.12,.0,length(o))*step(.955,r)*(.4+.6*fract(r*91.))*(1.-cl)*smoothstep(.02,.2,d.y);
   for(int i=0;i<5;i++){float f=float(i);vec2 a=d.xz/(d.y+.22+f*.035);float w=texture2D(uTex,vec2(a.x*.045+uT*.0011,a.y*.012+f*.004)).b;
    float band=smoothstep(.09,.0,abs(w-.5+.04*sin(a.x*1.4+uT*.12)));c+=mix(vec3(.10,.95,.52),vec3(.42,.25,.85),f/5.)*band*.13*smoothstep(.04,.3,d.y)*(.55+.45*sin(a.x*2.+uT*.3+f));}
  }
 }
 {float a=acos(clamp(s,0.,1.));if(uNight<.5)c+=(vec3(1.9,1.62,1.15)*exp(-pow(a/.0125,2.))+uGlow*1.1*exp(-a/.028)+uGlow*.32*exp(-a/.12))*full;else c+=vec3(.85,.9,1.)*smoothstep(.0125,.0105,a)*(.75+.35*texture2D(uTex,d.xy*6.).b)*full+vec3(.25,.32,.42)*exp(-a/.05)*full;}
 c+=vec3(1.6,1.45,1.2)*uFlash;return c;}
vec3 waterDome(vec3 d){float up=clamp(d.y*.5+.5,0.,1.);
 vec3 c=mix(uFogW*.34,uFogW,smoothstep(0.,.5,up));c=mix(c,uFogW*1.75+vec3(.02,.07,.07)*uDim,smoothstep(.5,1.,up));
 vec3 t=normalize(cross(uSun,vec3(.3,1.,.1)));vec3 b=cross(uSun,t);float a=atan(dot(d,t),dot(d,b));
 float r=texture2D(uTex,vec2(a*.62,uT*.006)).b*texture2D(uTex,vec2(a*1.7,-uT*.009+.3)).b;float s=max(dot(d,uSun),0.);
 c+=vec3(.55,.95,.9)*smoothstep(.22,.5,r)*pow(s,2.2)*.26*uDim*uDim+vec3(.5,.8,.75)*pow(s,14.)*.3*uDim*uDim;return c;}`;
function noiseTex(){ // tileable: rg = slope, b = height
 const N=256,h=new Float32Array(N*N);let sd=7;const R=()=>(sd=(sd*16807)%2147483647)/2147483647;const W=[];
 for(let i=0;i<46;i++){const m=2+Math.floor(22*R()*R()),a=R()*6.283,kx=Math.round(m*Math.cos(a)),ky=Math.round(m*Math.sin(a));if(kx||ky)W.push([kx,ky,R()*6.283,1/Math.pow(Math.hypot(kx,ky),1.05)])}
 const K=2*Math.PI/N;let mx=0;
 for(const[kx,ky,p,a]of W)for(let y=0;y<N;y++)for(let x=0;x<N;x++)h[y*N+x]+=a*Math.sin((kx*x+ky*y)*K+p);
 for(const v of h)mx=Math.max(mx,Math.abs(v));const d=new Uint8Array(N*N*4),c=v=>Math.max(0,Math.min(255,v));
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){const i=y*N+x,X=y*N+(x+1)%N,Y=((y+1)%N)*N+x;d[i*4]=c(128+(h[X]-h[i])/mx*1400);d[i*4+1]=c(128+(h[Y]-h[i])/mx*1400);d[i*4+2]=c(128+h[i]/mx*160);d[i*4+3]=255}
 const t=new T.DataTexture(d,N,N);t.wrapS=t.wrapT=T.RepeatWrapping;t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t}
U.uTex.value=noiseTex();
{const w=c=>{const t=new T.DataTexture(new Uint8Array(c),1,1);t.needsUpdate=true;return t};U.uRock.value=w([120,118,110,255]);U.uRockN.value=w([128,128,255,255]);U.uSmoke.value=w([160,160,160,255])}
export async function loadWorldTex(){const l=new T.TextureLoader(),g=async(n,s,rep=1)=>{let t;for(let k=0;;k++)try{t=await l.loadAsync('tex/'+n+'.jpg'+(k?'?r='+k:''));break}catch(e){if(k>2)throw e;await new Promise(r=>setTimeout(r,500*(k+1)))}if(s)t.colorSpace=T.SRGBColorSpace;if(rep){t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4}return t};const[a,b,c]=await Promise.all([g('rock_color',1),g('rock_normal'),g('fx_smoke',0,0)]);U.uRock.value=a;U.uRockN.value=b;U.uSmoke.value=c}

export function makeSky(){
 const m=new T.ShaderMaterial({uniforms:U,side:T.BackSide,depthWrite:false,depthTest:false,vertexShader:`varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}`,
 fragmentShader:common+skyGL+`varying vec3 d;void main(){vec3 n=normalize(d);vec3 c=uUnder>.5?waterDome(n):n.y<0.?mix(uHor,uDeep,smoothstep(0.,-.06,n.y)):sky(n,1.);if(uLin>.5)c=pow(c,vec3(2.2))*1.25;gl_FragColor=vec4(c,1.);}`});
 const o=new T.Mesh(new T.SphereGeometry(10,48,32),m);o.frustumCulled=false;o.renderOrder=-10;return o}

export function makeSea(){
 const R=96,A=144,p=[0,0,0],ix=[];
 for(let i=1;i<=R;i++){const r=3*i+Math.pow(i/R,6)*11000;for(let j=0;j<A;j++){const a=(j+(i%2)*.5)/A*Math.PI*2;p.push(r*Math.cos(a),0,r*Math.sin(a))}}
 for(let j=0;j<A;j++)ix.push(0,1+(j+1)%A,1+j);
 for(let i=0;i<R-1;i++)for(let j=0;j<A;j++){const a=1+i*A+j,b=1+i*A+(j+1)%A,c=a+A,d=b+A;ix.push(a,b,c,b,d,c)}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);
 const m=new T.ShaderMaterial({uniforms:{...U},side:T.DoubleSide,transparent:true,
 vertexShader:`precision highp float;uniform float uT,uChop;varying vec3 w;${waveGL}void main(){vec4 q=modelMatrix*vec4(position,1.);float f=exp(-length(position.xz)/1500.);q.y+=wave(q.xz).z*f;w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}`,
 fragmentShader:common+`uniform vec4 uSub,uSub2,uShips[2],uPing;varying vec3 w;${waveGL}${skyGL}
 float wake(vec2 rel,vec2 f,float len,float wid,float spd,float n){ // foam along a hull and trailing behind it
  float al=dot(rel,f),la=abs(dot(rel,vec2(-f.y,f.x)));float hl=len*.5;
  float t=clamp((al+hl)/len,0.,1.);float hw=wid*pow(max(0.,1.-pow(abs(t*2.-1.),3.2)),.6);
  float side=la-hw;float on=step(-hl-1.,al)*step(al,hl+3.);
  float f1=on*smoothstep(3.5+spd*4.,0.,side)*(.42+.9*spd);
  float bow=smoothstep(26.,0.,length(vec2(al-hl+2.,la)))*spd*1.1;
  float b=-al-hl+14.;float tr=step(0.,b)*smoothstep(wid*.75+b*.10,wid*.15,la)*exp(-b/330.)*spd*1.15;
  float vw=abs(la-(wid*.6+(hl-al)*.30));float v=step(al,hl)*smoothstep(5.+(hl-al)*.02,0.,vw)*exp(-(hl-al)/300.)*spd*.75;
  float er=texture2D(uTex,rel*.021+vec2(uT*.01,0.)).b,e2=texture2D(uTex,rel*.075-vec2(0.,uT*.02)).b;float cm=(f1*(.5+.8*e2)+bow*(.6+.7*e2)+tr*smoothstep(.30,.78,er*.55+e2*.55+.22*exp(-b/90.))*1.25+v*(.45+1.*e2));float wash=on*smoothstep(15.+spd*7.,0.,side)*smoothstep(.45,.8,er*.5+e2*.5+.10*spd)*spd*.7;return (cm+wash)*(.45+.95*n);}
 void main(){
  vec3 V=cameraPosition-w;float D=length(V);V/=D;
  vec3 wv=wave(w.xz)*exp(-D/1500.);
  vec2 a=(texture2D(uTex,w.xz*.021+uT*vec2(.011,.007)).rg-.5)+(texture2D(uTex,w.xz*.067-uT*vec2(.013,-.018)).rg-.5)*.7+(texture2D(uTex,w.xz*.0043+uT*.002).rg-.5)*.9;
  float det=mix(.30,.10,smoothstep(100.,2200.,D))*uChop;
  vec3 n=normalize(vec3(-wv.x-a.x*det,1.,-wv.y-a.y*det));
  float fn=texture2D(uTex,w.xz*.09+wv.xy).b*.6+texture2D(uTex,w.xz*.31-uT*.01).b*.4;
  if(uUnder>.5){
   vec3 I=-V;float c=I.y;vec3 col;vec3 nn=normalize(vec3(n.x*2.2,1.,n.z*2.2));
   float win=smoothstep(.60,.74,dot(I,nn));
   vec3 rd=normalize(vec3((I.xz+n.xz*.9)*.8,max(c,.1)));
   vec3 s=sky(normalize(vec3(rd.x,max(rd.y+.25,.1),rd.z)),0.);
   vec3 rim=waterDome(normalize(vec3(I.x+n.x*1.5,-.15,I.z+n.z*1.5)))*1.15;
   col=mix(rim,s*vec3(.62,.95,.98)+uGlow*pow(max(dot(normalize(I+n*.12),uSun),0.),18.)*.7,win);
   col+=vec3(.25,.5,.48)*pow(texture2D(uTex,w.xz*.05+uT*.012).b*texture2D(uTex,w.xz*.043-uT*.01).b*2.2,6.)*.4;
   float f=1.-exp(-D*D*.0000165);f=max(f,1.-uDim);gl_FragColor=vec4(mix(col,waterDome(I),f),1.);return;}
  float ndv=max(dot(n,V),0.02);float F=.02+.98*pow(1.-ndv,5.);F=mix(F,min(F,.62),smoothstep(300.,3000.,D));
  vec3 r=reflect(-V,n);r.y=abs(r.y);vec3 rc=sky(normalize(r),0.);
  float sss=pow(max(dot(-V,normalize(vec3(uSun.x,0.,uSun.z))),0.),3.)*max(0.,wv.z+.6)*.22;
  vec3 body=uDeep*(.75+.35*max(dot(n,uSun),0.))+uDeep*vec3(.7,1.8,1.6)*sss+uDeep*.10*wv.z;
  vec3 col=mix(body,rc,F);
  vec3 H=normalize(V+uSun);vec2 mg=(texture2D(uTex,w.xz*.37+uT*.05).rg-.5)*exp(-D/260.);vec3 n2=normalize(n+vec3(mg.x,0.,mg.y)*.16);float sp=pow(max(dot(n2,H),0.),520.)*1.7+pow(max(dot(n2,H),0.),70.)*.13;sp=sp/(1.+.45*sp);col+=mix(uGlow*1.1,vec3(.55,.65,.8),uNight)*sp;
  float foam=smoothstep(.62,.95,fn+wv.z*.16-.12)*.35*uChop;
  if(uSub2.x>0.)foam+=wake(w.xz-uSub.xy,uSub.zw,uSub2.z,uSub2.w,uSub2.y,fn)*uSub2.x;
  for(int i=0;i<2;i++)if(uShips[i].w>=0.){float h=uShips[i].z;foam+=wake(w.xz-uShips[i].xy,vec2(sin(h),-cos(h)),124.,7.4,uShips[i].w,fn)*1.7;}
  vec3 fc=mix(vec3(.93,.97,.98),uHor,.3)*mix(1.,.42,uNight);
  foam=smoothstep(.22,1.05,foam*(.5+fn));{float s1=texture2D(uTex,w.xz*.16-uT*.01).b,s2=texture2D(uTex,(w.xz+uSun.xz*1.6)*.16-uT*.01).b;fc*=mix(vec3(.60,.70,.78),vec3(1.04),clamp(.62+(s1-s2)*3.2+(foam-.5)*.55,0.,1.));}col=mix(col*mix(vec3(1.),vec3(.34,.40,.46),uPack*(1.-smoothstep(.0,.6,foam))),fc,clamp(foam,0.,.90));
  float far=smoothstep(520.,760.,length(w.xz-uSub.xy))*uPack; // pack ice carried on to the horizon beyond the modelled floes
  if(far>0.){float g=texture2D(uTex,w.xz*.0052).b*.6+texture2D(uTex,w.xz*.019).b*.4;float ic=smoothstep(.34,.40,g);vec3 iw=mix(uHor,vec3(.9,.95,1.),.55)*mix(1.,.45,uNight);col=mix(col,iw*(.8+.3*g),ic*far);}
  float fg=1.-exp(-pow(D*.00021,1.6));col=mix(col,uHor,fg);
  float al=mix(.86,1.,smoothstep(.02,.3,F));al=max(al,smoothstep(150.,600.,D));al=max(al,foam);
  col+=vec3(1.2,1.1,.9)*uFlash*.7;gl_FragColor=vec4(col,al);
 }`});
 const o=new T.Mesh(g,m);o.frustumCulled=false;o.renderOrder=5;return o}

// Adds caustics and the sonar sweep to any standard material
export function wet(m,extra=''){
 m.onBeforeCompile=s=>{s.uniforms.uT=U.uT;s.uniforms.uTex=U.uTex;s.uniforms.uPing=U.uPing;s.uniforms.uUnder=U.uUnder;s.uniforms.uDim=U.uDim;s.uniforms.uRock=U.uRock;s.uniforms.uRockN=U.uRockN;s.uniforms.uFogW=U.uFogW;s.uniforms.uNight=U.uNight;s.uniforms.uHor=U.uHor;
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vW,vO;').replace('#include <project_vertex>',`#include <project_vertex>
  vO=transformed;vec4 wp_=vec4(transformed,1.);
  #ifdef USE_INSTANCING
  wp_=instanceMatrix*wp_;
  #endif
  vW=(modelMatrix*wp_).xyz;`);
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vW,vO;uniform float uT,uUnder,uDim,uNight;uniform vec3 uHor;uniform sampler2D uTex,uRock,uRockN;uniform vec4 uPing;uniform vec3 uFogW;')
  .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+(m.userData.nrm||''))
  .replace('#include <color_fragment>','#include <color_fragment>\n'+extra)
  .replace('#include <opaque_fragment>',`
  if(uUnder<.5){float fr=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);float wl=smoothstep(3.2,.2,vW.y)*step(-1.5,vW.y);outgoingLight*=1.-.35*wl;outgoingLight+=mix(uHor,vec3(dot(uHor,vec3(.33))),.45)*(fr*.13+wl*fr*.30)*mix(1.,.55,uNight);}
  if(uUnder>.5){float up=max(0.,inverseTransformDirection(normal,viewMatrix).y);float dd=max(0.,-vW.y);
   float c1=texture2D(uTex,vW.xz*.034+uT*.011).b,c2=texture2D(uTex,vW.xz*.041-uT*.013+.4).b;float ca=pow(max(0.,1.-abs(c1-c2)*2.4),9.);
   outgoingLight+=diffuseColor.rgb*vec3(.7,1.1,1.)*ca*up*exp(-dd/60.)*4.2;
   float fr=pow(1.-max(0.,dot(normal,normalize(vViewPosition))),3.);outgoingLight+=uFogW*uFogW*fr*(.35+.65*max(0.,inverseTransformDirection(normal,viewMatrix).y*.5+.5))*1.1;
   if(uPing.w>0.){float r=distance(vW,uPing.xyz);float k=uPing.w-r;float b=smoothstep(0.,3.,k)*exp(-max(k,0.)/42.)*exp(-r/900.);
    float cq=vW.y*.055;float gl=(1.-smoothstep(0.,1.6*fwidth(cq)+.004,abs(fract(cq)-.5)))*.9+.20;outgoingLight+=vec3(.10,.85,.62)*b*gl*.8;}}
  #include <opaque_fragment>`)};
 return m}

// ---------------------------------------------------------------- seabed
const hash=(x,y)=>{let h=Math.imul(x|0,374761393)+Math.imul(y|0,668265263);h=Math.imul(h^(h>>>13),1274126177);return((h^(h>>>16))>>>0)/4294967296};
export const rnd=hash;
function vn(x,y){const X=Math.floor(x),Y=Math.floor(y);let u=x-X,v=y-Y;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);const a=hash(X,Y),b=hash(X+1,Y),c=hash(X,Y+1),d=hash(X+1,Y+1);return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v}
const ss=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)};
export const trenchX=z=>260*Math.sin(z/520)+110*Math.sin(z/235);
export function seabed(x,z){
 const w=vn(x/420+9,z/420)*60;
 const ridge=1-Math.abs(2*vn((x+w)/310,(z+w)/310+40)-1);
 let h=-300+190*vn(x/1100,z/1100)*vn(x/700+5,z/700)+62*ridge*ridge+15*(1-Math.abs(2*vn(x/82,z/82)-1))+5*vn(x/27,z/27);
 const m=ss(1300,850,Math.abs(x))*ss(1100,500,z)*ss(-4700,-4200,z);
 if(m>0){const d=Math.abs(x-trenchX(z))+34*(vn(x/90,z/90)-.5);
  const wall=ss(120,250,d);const t=-345+wall*(215+70*vn(x/240+3,z/240)+40*ridge)+14*vn(x/44,z/44)*(1+wall);h=h*(1-m)+t*m}
 const b=ss(1900,1200,Math.abs(x-6000))*ss(3000,2000,Math.abs(z));h-=120*b;if(b>0)h=Math.min(h,-46-190*b);
 return Math.min(h,-46)}
export class Seabed{
 constructor(scene){this.C=260;this.N=26;this.R=3;this.free=[];this.map=new Map();
  const bm=new T.MeshStandardMaterial({roughness:.93,metalness:0,envMapIntensity:.35});bm.userData.nrm=`{vec3 wn=inverseTransformDirection(normal,viewMatrix);vec3 bw=pow(abs(wn),vec3(5.));bw/=(bw.x+bw.y+bw.z);vec3 k=vec3(0.);
    if(bw.y>.03){vec3 t=texture2D(uRockN,vW.xz*.034).xyz*2.-1.;k+=vec3(t.x,0.,t.y)*bw.y;}if(bw.x>.03){vec3 t=texture2D(uRockN,vW.zy*.034).xyz*2.-1.;k+=vec3(0.,t.y,t.x)*bw.x;}if(bw.z>.03){vec3 t=texture2D(uRockN,vW.xy*.034).xyz*2.-1.;k+=vec3(t.x,t.y,0.)*bw.z;}
    float sl=1.-bw.y;vec2 su=vec2((vW.x+vW.z)*.0021,vW.y*.031);float s0=texture2D(uTex,su).b,s1=texture2D(uTex,su+vec2(0.,.022)).b,s2=texture2D(uTex,vec2(su.x*4.,vW.y*.09)).b,s3=texture2D(uTex,vec2(su.x*4.,vW.y*.09+.03)).b;k.y+=((s0-s1)*1.9+(s2-s3)*.35)*sl;
    normal=normalize((viewMatrix*vec4(normalize(wn+k*1.45),0.)).xyz);}`;
  this.mat=wet(bm,`vec3 gn=inverseTransformDirection(normalize(vNormal),viewMatrix);vec3 bw=pow(abs(gn),vec3(5.));bw/=(bw.x+bw.y+bw.z);vec3 rk=vec3(0.),r2=vec3(0.);
   if(bw.y>.03){rk+=texture2D(uRock,vW.xz*.034).rgb*bw.y;r2+=texture2D(uRock,vW.xz*.0061).rgb*bw.y;}if(bw.x>.03){rk+=texture2D(uRock,vW.zy*.034).rgb*bw.x;r2+=texture2D(uRock,vW.zy*.0061).rgb*bw.x;}if(bw.z>.03){rk+=texture2D(uRock,vW.xy*.034).rgb*bw.z;r2+=texture2D(uRock,vW.xy*.0061).rgb*bw.z;}
   float g1=texture2D(uTex,vW.xz*.004).b;float st=texture2D(uTex,vec2((vW.x+vW.z)*.0016,vW.y*.017)).b;vec3 rock=rk*(r2*1.8+.25)*mix(vec3(.62,.70,.74),vec3(1.15,.98,.80),smoothstep(.40,.62,st))*1.35;
   vec3 silt=vec3(.46,.43,.35)*(.70+.5*g1)*(.75+.5*dot(rk,vec3(.33)));float sm=smoothstep(.72,.93,gn.y+.22*(g1-.5)+.25*(dot(rk,vec3(.33))-.35));diffuseColor.rgb=mix(rock,silt,sm);`);
  this.g=new T.Group();scene.add(this.g);{const G=new T.IcosahedronGeometry(1,3),p=G.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),r=.62+.42*vn(x*1.4+9,z*1.4+y*1.1+3)+.20*vn(x*3.4+y*2.7,z*3.1+20);p.setXYZ(i,x*r*1.15,y*r*.8,z*r)}G.computeVertexNormals();this.bo=new T.InstancedMesh(G,this.mat,150);this.bo.frustumCulled=false;this.bo.count=0;this.g.add(this.bo)}const n=2*this.R+1;for(let i=0;i<n*n;i++){const g=new T.PlaneGeometry(this.C,this.C,this.N,this.N);g.rotateX(-Math.PI/2);const m=new T.Mesh(g,this.mat);m.visible=false;this.g.add(m);this.free.push(m)}}
 rocks(x,z){const D=46,cx=Math.floor(x/D),cz=Math.floor(z/D),k=cx+','+cz;if(k===this.bk)return;this.bk=k;let n=0;const o=[];for(let i=cx-7;i<=cx+7;i++)for(let j=cz-7;j<=cz+7;j++){const X=(i+hash(i,j+5))*D,Z=(j+hash(j,i+9))*D,h=seabed(X,Z),g=Math.hypot(seabed(X+4,Z)-h,seabed(X,Z+4)-h)/4;const pr=.16+Math.min(.8,g*.75);if(hash(i+71,j-3)>pr)continue;o.push([X,h,Z,(3+9*Math.pow(hash(i,j+2),2.2))*(1+Math.min(1,g)*.7),hash(i+4,j)*6.28,hash(i,j+8)])}for(const q of o){if(n>=150)break;P.set(q[0],q[1]-q[3]*.18,q[2]);E.set(q[5]*.9,q[4],q[5]*.7);SC.set(q[3]*(1+.5*q[5]),q[3]*(.7+.5*q[5]),q[3]);this.bo.setMatrixAt(n++,M.compose(P,Q.setFromEuler(E),SC))}this.bo.count=n;this.bo.instanceMatrix.needsUpdate=true}
 update(x,z,max=2){this.rocks(x,z);const cx=Math.round(x/this.C),cz=Math.round(z/this.C),R=this.R;
  for(const[k,m]of this.map){if(Math.abs(m.cx-cx)>R||Math.abs(m.cz-cz)>R){this.map.delete(k);m.visible=false;this.free.push(m)}}
  for(let r=0;r<=R&&max>0;r++)for(let i=-r;i<=r&&max>0;i++)for(let j=-r;j<=r&&max>0;j++){if(Math.max(Math.abs(i),Math.abs(j))!==r)continue;const a=cx+i,b=cz+j,k=a+','+b;if(this.map.has(k)||!this.free.length)continue;
   const m=this.free.pop(),p=m.geometry.attributes.position,q=m.geometry.attributes.normal;m.cx=a;m.cz=b;m.position.set(a*this.C,0,b*this.C);const n=this.N+1,s=this.C/this.N,H=new Float32Array((n+2)*(n+2));
   for(let y=-1;y<=n;y++)for(let u=-1;u<=n;u++)H[(y+1)*(n+2)+u+1]=seabed(a*this.C-this.C/2+u*s,b*this.C-this.C/2+y*s);
   for(let y=0;y<n;y++)for(let u=0;u<n;u++){const I=y*n+u,h=(du,dy)=>H[(y+1+dy)*(n+2)+u+1+du];p.setY(I,h(0,0));const nx=h(-1,0)-h(1,0),nz=h(0,-1)-h(0,1),l=Math.hypot(nx,2*s,nz);q.setXYZ(I,nx/l,2*s/l,nz/l)}
   p.needsUpdate=q.needsUpdate=true;m.geometry.computeBoundingSphere();m.visible=true;this.map.set(k,m);max--}}}

// ---------------------------------------------------------------- floating ice
export const PACK={x:-6000,z:0,r:2600};
export function iceDensity(x,z){const d=Math.hypot(x-PACK.x,z-PACK.z);if(d<PACK.r)return d>PACK.r-300?.7:.985;if(d<PACK.r+500)return .45;
 return Math.max(0,vn(x/520+20,z/520)*1.7-.95)*.9}
function floeGeo(seed,seg){const R=[[],[],[],[],[]];for(let i=0;i<seg;i++){const a=(i+.35*(hash(i,seed+4)-.5))/seg*6.2832,c=Math.cos(a),q=Math.sin(a),r=.47+.10*hash(i,seed)+.05*Math.sin(a*2+seed)+.03*hash(i*3,seed+9),n=.05*(hash(i,seed+21)-.5);
  [[.62,.60+n],[.93,.47+n*2],[1,.22],[1.03,-.06],[.78,-1]].forEach(([k,y],l)=>R[l].push([c*r*k,y,q*r*k]))}
 const p=[],tri=(a,b,c)=>p.push(...a,...b,...c);for(let i=0;i<seg;i++){const j=(i+1)%seg;tri([0,.66,0],R[0][j],R[0][i]);for(let l=0;l<4;l++){tri(R[l][i],R[l][j],R[l+1][i]);tri(R[l][j],R[l+1][j],R[l+1][i])}tri([0,-1.25,0],R[4][i],R[4][j])}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.computeVertexNormals();return g}
const M=new T.Matrix4(),Q=new T.Quaternion(),E=new T.Euler(),P=new T.Vector3(),SC=new T.Vector3();
const SNOW=`{vec3 wn=inverseTransformDirection(normal,viewMatrix);if(wn.y>.35){float kd=exp(-length(vViewPosition)/170.);vec2 q=vW.xz;
  #define SH(p) (texture2D(uTex,(p)*.055).b*1.6+texture2D(uTex,(p)*.21+.3).b*.45)
  float h0=SH(q),hx=SH(q+vec2(.45,0.)),hz=SH(q+vec2(0.,.45));wn=normalize(wn+vec3(h0-hx,0.,h0-hz)*(.35+1.0*kd));normal=normalize((viewMatrix*vec4(wn,0.)).xyz);}}`;
export const HULLPAINT=`float hs=texture2D(uTex,vec2(vO.z*.11,vO.y*.016)).b,hb=texture2D(uTex,vec2(vO.z*.021+vO.x*.013,vO.y*.05)).b;diffuseColor.rgb*=.72+.34*hb+.22*hs;float lum=dot(diffuseColor.rgb,vec3(.33));
  float pl=min(abs(fract(vO.z/7.+.5)-.5)*7.,abs(fract(vO.y/2.6+.31)-.5)*2.6);diffuseColor.rgb*=1.-.22*smoothstep(.07,.015,pl);float ru=smoothstep(.60,.80,hs)*smoothstep(7.,.6,vO.y);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.20,.085,.035),ru*.55);diffuseColor.rgb*=1.-.35*smoothstep(1.9,.4,vO.y)*step(.0,vO.y);`;
export class Ice{
 constructor(scene){this.cell=34;this.R=21;const n=2*this.R+1;this.mat=wet(new T.MeshStandardMaterial({color:0xe9f3f7,roughness:.55,emissive:0x2c7f92,emissiveIntensity:0}),`
   float g=texture2D(uTex,vW.xz*.035).b,g4=texture2D(uTex,vW.xz*.2).b;diffuseColor.rgb*=.74+.30*g+.12*g4;float cr=abs(texture2D(uTex,vW.xz*.017+.3).b-.5);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.42,.68,.78),smoothstep(.022,.0,cr)*.55);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.20,.50,.60),smoothstep(.42,-.7,vW.y)*.7);diffuseColor.rgb*=mix(vec3(1.),vec3(.34,.36,.42),uNight*(1.-uUnder));`);this.mat.userData.nrm=SNOW;
  this.v=[floeGeo(3,9),floeGeo(8,10)].map(g=>{const m=new T.InstancedMesh(g,this.mat,Math.ceil(n*n*.6));m.frustumCulled=false;m.receiveShadow=true;scene.add(m);return m});
  this.sh=new T.InstancedMesh(floeGeo(5,7),this.mat,240);this.sh.frustumCulled=false;this.sh.count=0;scene.add(this.sh);this.shards=[];this.list=[];this.st=new Map();this.c=null}
 reset(){this.st.clear();this.shards.length=0;this.c=null}
 build(cx,cz){this.list.length=0;const R=this.R;for(let i=cx-R;i<=cx+R;i++)for(let j=cz-R;j<=cz+R;j++){const x=(i+.5+.55*(hash(i,j)-.5))*this.cell,z=(j+.5+.55*(hash(j,i+77)-.5))*this.cell,de=iceDensity(x,z);if(hash(i+5,j-9)>de)continue;
   const pk=de>.9,k=i+','+j;let s=this.st.get(k);if(!s)s={dx:0,dz:0,rx:0,rz:0,y:0,vx:0,vz:0,vy:0,hit:0};this.list.push({k,s,x,z,r:this.cell*(pk?1.16+.3*hash(i,j+3):.3+.75*hash(i,j+3)),t:pk?1.3+1.5*hash(i+1,j):.8+1.4*hash(i+1,j),a:hash(i,j+11)*6.28,v:hash(i,j+31)>.5?1:0})}}
 near(x,z){let n=0;for(const f of this.list)if(!f.s.hit&&Math.hypot(f.x+f.s.dx-x,f.z+f.s.dz-z)<f.r*.55)n++;return n}
 update(dt,t,sub,fx){const cx=Math.floor(sub.pos.x/this.cell),cz=Math.floor(sub.pos.z/this.cell),c=cx+','+cz;if(c!==this.c){this.c=c;this.build(cx,cz)}
  const n=[0,0],sh=Math.sin(sub.head),ch=-Math.cos(sub.head),act=sub.pos.y>-24;let hits=0;
  for(const f of this.list){const s=f.s;let X=f.x+s.dx,Z=f.z+s.dz;
   if(act){const rx=X-sub.pos.x,rz=Z-sub.pos.z,al=rx*sh+rz*ch,la=rx*-ch+rz*sh,r=f.r*.5;
    if(Math.abs(al)<92+r&&Math.abs(la)<14+r){
     const sail=al<2+r&&al>-34-r&&Math.abs(la)<4+r,top=Math.max(sail?sub.pos.y+18.4:-99,Math.abs(al)<84+r*.4&&Math.abs(la)<11+r*.75?sub.pos.y+8:-99)+al*Math.sin(sub.pitch);
     if(top>-f.t){const sg=la>=0?1:-1,push=Math.max(0,(sail&&sub.pos.y<-9?5:13)+r-Math.abs(la));
      if(!s.hit){s.hit=1;hits++;this.st.set(f.k,s);const cnt=7+Math.floor(hash(cx,la*9)*5);for(let q=0;q<cnt;q++){const a_=(Math.random()-.5)*f.r*.9,l_=(11+Math.random()*7)*sg;this.shard(sub.pos.x+sh*(al+a_)-ch*l_,sub.pos.z+ch*(al+a_)+sh*l_,1.6+Math.pow(Math.random(),2)*6.5,-ch*sg*.35,sh*sg*.35)};fx(X,Z,f.r)}
      const sp=Math.min(push*.55,6);s.vx+=((-ch*sg)*sp-s.vx)*dt*2.2;s.vz+=(sh*sg*sp-s.vz)*dt*2.2;
      const lift=Math.min(Math.max(0,top+.6),4.2)*(push>3?1:.2);s.vy+=(lift-s.y)*dt*9;const tl=Math.min(.55,lift*.14);s.rx+=((sh*sg)*tl-s.rx)*dt*2;s.rz+=((ch*sg)*tl-s.rz)*dt*2}}}
   if(s.hit){s.vy+=(-s.y*5-s.vy*2.6)*dt;s.y+=s.vy*dt;s.dx+=s.vx*dt;s.dz+=s.vz*dt;s.vx*=1-.5*dt;s.vz*=1-.5*dt;s.rx*=1-.5*dt;s.rz*=1-.5*dt}
   const m=this.v[f.v];if(n[f.v]>=m.instanceMatrix.count)continue;const k=f.r>30?.35:1;X=f.x+s.dx;Z=f.z+s.dz;
   const e=6,wy=waveY(X,Z,t);P.set(X,wy*k+s.y+.12*hash(f.x|0,f.z|0),Z);E.set((waveY(X,Z+e,t)-wy)/e*k+s.rx,f.a,-(waveY(X+e,Z,t)-wy)/e*k+s.rz);SC.set(f.r,f.t,f.r);m.setMatrixAt(n[f.v]++,M.compose(P,Q.setFromEuler(E),SC))}
  this.v.forEach((m,i)=>{m.count=n[i];m.instanceMatrix.needsUpdate=true});
  let q=0;for(const s of this.shards){s.vy-=(s.y>.2?9.8:-6*(0-s.y)+s.vy*1.5)*dt;s.x+=s.vx*dt;s.z+=s.vz*dt;s.y+=s.vy*dt;if(s.y<-.6){s.y=-.6;s.vy=Math.abs(s.vy)*.2}if(s.y<.3){s.vx*=1-1.4*dt;s.vz*=1-1.4*dt;s.w*=1-2*dt}s.r+=s.w*dt;P.set(s.x,s.y+waveY(s.x,s.z,t)*.5,s.z);E.set(s.y>.4?s.r:s.r*.1%.3,s.r,0);SC.set(s.s,s.s*.35,s.s);this.sh.setMatrixAt(q++,M.compose(P,Q.setFromEuler(E),SC))}
  this.sh.count=q;this.sh.instanceMatrix.needsUpdate=true;this.mat.emissiveIntensity=U.uUnder.value*.42*U.uDim.value;return hits}
 shard(x,z,s,ox,oz){if(this.shards.length>=240)this.shards.shift();const v=1+Math.random()*4;this.shards.push({x,z,y:.6,s,vx:ox*v+(Math.random()-.5)*2,vz:oz*v+(Math.random()-.5)*2,vy:2+Math.random()*5,r:Math.random()*6,w:(Math.random()-.5)*3})}}

// ---------------------------------------------------------------- icebergs
export class Bergs{
 constructor(scene){this.m=[];const mat=wet(new T.MeshStandardMaterial({color:0xe6f2f7,roughness:.5,flatShading:true,emissive:0x2a7488,emissiveIntensity:.0}),`float g=texture2D(uTex,vW.xz*.01+vW.y*.013).b;diffuseColor.rgb*=.78+.35*g;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.16,.52,.62),smoothstep(3.,-14.,vW.y)*.8);diffuseColor.rgb*=mix(vec3(1.),vec3(.34,.36,.42),uNight*(1.-uUnder));`);mat.userData.nrm=SNOW.replaceAll('.055','.02');this.mat=mat;
  for(let k=0;k<3;k++){const g=new T.IcosahedronGeometry(1,12),p=g.attributes.position;for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i);const f=(a,s)=>vn(x*a+k*13+20,z*a+y*a*1.3+s);let r=.72+.34*f(1.7,3)+.16*f(4,7)+.07*f(9,1);if(y>0){r*=1+.35*Math.pow(f(2.6,11),2)}x*=r;z*=r;y*=r*(y>0?.55:1);p.setXYZ(i,x,y,z)}g.computeVertexNormals();this.m.push(g)}
  this.pool=[...Array(7)].map((_,i)=>{const o=new T.Mesh(this.m[i%3],mat);o.visible=false;scene.add(o);return o});this.on=[]}
 update(x,z){const C=900,cx=Math.floor(x/C),cz=Math.floor(z/C),k=cx+','+cz;this.mat.emissiveIntensity=U.uUnder.value*.3*U.uDim.value;if(k===this.k)return;this.k=k;this.on=[];
  for(let i=cx-2;i<=cx+2;i++)for(let j=cz-2;j<=cz+2;j++){if(hash(i+31,j+7)>.42)continue;const X=(i+.2+.6*hash(i,j+91))*C,Z=(j+.2+.6*hash(i+91,j))*C;if(Math.abs(X)<1300&&Z<1200&&Z>-4900||Math.hypot(X-PACK.x,Z-PACK.z)<PACK.r+500||Math.hypot(X-3000,Z-3000)<520||X>5000&&X<7600&&Math.abs(Z)<2600)continue;this.on.push({x:X,z:Z,r:45+75*hash(i,j+5),a:hash(i,j)*6.28,d:Math.hypot(X-x,Z-z)})}
  this.on.sort((a,b)=>a.d-b.d);this.on.length=Math.min(this.on.length,7);this.pool.forEach((o,i)=>{const b=this.on[i];o.visible=!!b;if(b){o.geometry=this.m[Math.floor(b.a*7)%3];o.position.set(b.x,b.r*.02,b.z);o.scale.set(b.r,b.r*.85,b.r);o.rotation.y=b.a}})}}

// ---------------------------------------------------------------- suspended particles, light shafts, bubbles
export function makeSnow(n=1100){const p=new Float32Array(n*3);for(let i=0;i<n*3;i++)p[i]=Math.random()*120;const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));
 const m=new T.ShaderMaterial({uniforms:{...U,uPR:{value:1}},transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexShader:`uniform float uT,uPR;varying float a;void main(){vec3 p=position+vec3(sin(uT*.2+position.y)*1.5,-uT*.35,cos(uT*.17+position.x)*1.5);p=mod(p-cameraPosition,120.)-60.;float d=length(p);a=smoothstep(60.,25.,d)*smoothstep(1.,5.,d);vec4 q=viewMatrix*vec4(p+cameraPosition,1.);gl_Position=projectionMatrix*q;gl_PointSize=uPR*clamp(46./-q.z,1.2,7.);}`,
 fragmentShader:`precision highp float;uniform float uDim;varying float a;void main(){float r=length(gl_PointCoord-.5);gl_FragColor=vec4(vec3(.55,.8,.76)*(.25+.45*uDim),a*smoothstep(.5,.1,r)*.6);}`});const o=new T.Points(g,m);o.frustumCulled=false;o.renderOrder=8;return o}
export function makeShafts(){const n=9,g=new T.InstancedBufferGeometry(),b=new T.PlaneGeometry(1,1);g.index=b.index;g.attributes.position=b.attributes.position;g.attributes.uv=b.attributes.uv;g.setAttribute('s',new T.InstancedBufferAttribute(new Float32Array([...Array(n*4)].map((_,i)=>hash(i,4))),4));g.instanceCount=n;
 const m=new T.ShaderMaterial({uniforms:{...U},transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending,vertexShader:`attribute vec4 s;uniform vec3 uSun;varying vec2 v;varying float k;uniform float uT;void main(){v=uv;vec2 c=mod(s.xy*420.-cameraPosition.xz,420.)-210.;vec3 o=vec3(c.x,0.,c.y)+vec3(cameraPosition.x,0.,cameraPosition.z);
  vec3 ax=normalize(uSun+vec3(0.,.9,0.));vec3 si=normalize(cross(ax,cameraPosition-o));float L=170.;vec3 p=o-ax*L*(1.-uv.y)+si*position.x*(9.+20.*s.z);k=(.45+.55*sin(uT*(.25+.3*s.w)+s.z*9.))*smoothstep(210.,120.,length(c))*smoothstep(14.,60.,length(c));gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
 fragmentShader:`precision highp float;uniform float uDim;varying vec2 v;varying float k;void main(){float a=smoothstep(0.,.5,v.x)*smoothstep(1.,.5,v.x)*pow(v.y,1.6)*smoothstep(1.,.9,v.y);gl_FragColor=vec4(vec3(.5,.95,.88)*a*k*.15*uDim*uDim,1.);}`});const o=new T.Mesh(g,m);o.frustumCulled=false;o.renderOrder=7;return o}
export class Puffs{constructor(scene,n=520){this.n=n;this.i=0;this.p=new Float32Array(n*3);this.d=new Float32Array(n*3);this.v=[...Array(n)].map(()=>({l:0,x:0,y:0,z:0,k:0}));const g=this.g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(this.p,3));g.setAttribute('d',new T.BufferAttribute(this.d,3));
  this.m=new T.ShaderMaterial({uniforms:{...U,uPR:{value:1}},transparent:true,depthWrite:false,vertexShader:`attribute vec3 d;uniform float uPR;varying float a;varying float k;varying float sd,vz;varying vec3 wp;void main(){vz=d.y;a=d.x;k=floor(d.z);sd=fract(d.z);wp=position;vec4 q=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*q;gl_PointSize=a>0.?uPR*min(d.y*420./-q.z,k>1.5?560.:150.):0.;}`,
   fragmentShader:`precision highp float;uniform vec3 uHor,uSun;uniform vec4 uFire;uniform sampler2D uSmoke;uniform float uNight,uDim,uUnder;varying float a,k,sd,vz;varying vec3 wp;void main(){float r=length(gl_PointCoord-.5)*2.;if(r>1.)discard;vec3 c=k>.5?mix(vec3(.5,.85,.85),vec3(.9),.3)*(.3+.7*uDim):mix(vec3(.95),uHor,.35)*mix(1.,.4,uNight);if(k>1.5){float an=sd*44.+(k<2.5||k>3.5?(1.-a)*.7*(sd-.45):0.);vec2 q=gl_PointCoord-.5;q=vec2(q.x*cos(an)-q.y*sin(an),q.x*sin(an)+q.y*cos(an))*.94+.5;float f=floor(mod(sd*640.+(1.-a)*22.,64.));vec2 tl=vec2(mod(f,8.),floor(f/8.));if(k>5.5&&k<6.5){if(r>.55)discard;gl_FragColor=vec4(vec3(.035,.03,.028)*(.5+.9*gl_PointCoord.y)+vec3(1.2,.5,.1)*smoothstep(.75,1.,a),1.);return;}float den=texture2D(uSmoke,(tl+clamp(q,.03,.97))/8.).r;den=smoothstep(.05,.85,den);if(den<.01)discard;
    vec2 c=gl_PointCoord*2.-1.;vec3 N=normalize(vec3(c.x,-c.y,sqrt(max(0.,1.-r*r))));vec3 S=normalize((viewMatrix*vec4(uSun,0.)).xyz);float l=clamp(dot(N,S)*.5+.5,0.,1.);l=mix(l*.75+.2,den,.55);
    vec3 q3=k>3.5?mix(vec3(.05,.05,.055),vec3(.26,.24,.23),l):k>2.5?mix(vec3(.62,.72,.78),vec3(1.),l):mix(mix(vec3(.44,.43,.46),uHor,.35),vec3(1.,.97,.93),l);q3*=mix(1.,.40,uNight);if(uUnder>.5)q3=vec3(.5,.8,.8)*uDim;
    if(k>4.5&&k<5.5){float ht=clamp(1.55-2.3*(1.-a)+(den-.5)*.95,0.,1.4);vec3 fc=mix(vec3(.05,.045,.045),vec3(.85,.16,.02),smoothstep(.05,.42,ht));fc=mix(fc,vec3(1.35,.62,.12),smoothstep(.40,.80,ht));fc=mix(fc,vec3(1.7,1.45,.95),smoothstep(.85,1.25,ht));fc=mix(fc,fc*(.45+.8*l),1.-smoothstep(.1,.5,ht));gl_FragColor=vec4(fc,smoothstep(.10,.55,den)*min(a*2.6,1.)*.92);return;}
    if(k>6.5){vec3 wc=mix(vec3(.10,.34,.38),vec3(.72,.95,.95),l)*(.35+.75*uDim);wc+=vec3(1.5,.75,.25)*smoothstep(.86,1.,a);gl_FragColor=vec4(wc,den*.62*min(a*1.8,1.));return;}
    float g=uFire.w*exp(-distance(wp,uFire.xyz)/26.)*.72;q3+=vec3(1.5,.62,.18)*g*(1.2-.6*l);gl_FragColor=vec4(q3,(k>2.5&&k<3.5?pow(den,1.6)*.40:den*mix(.52,.38,smoothstep(3.,9.,vz)))*min(a*2.2,1.)*smoothstep(0.,.02,1.-a));return;}float s=k>.5?mix(.25,1.,smoothstep(.55,.95,r))*smoothstep(1.,.93,r)*.6:smoothstep(1.,.1,r)*.38;gl_FragColor=vec4(c,s*min(a*2.,1.));}`});
  const o=this.o=new T.Points(g,this.m);o.frustumCulled=false;o.renderOrder=9;scene.add(o)}
 add(x,y,z,vx,vy,vz,life,size,bub){const i=this.i=(this.i+1)%this.n,v=this.v[i];v.l=v.m=life;v.x=vx;v.y=vy;v.z=vz;v.k=bub;v.g=size;const sd=Math.random()*.9;this.p.set([x,y,z],i*3);this.d.set([1,size,bub+sd],i*3)}
 update(dt){for(let i=0;i<this.n;i++){const v=this.v[i];if(v.l<=0){this.d[i*3]=0;continue}v.l-=dt;const j=i*3;this.p[j]+=v.x*dt;this.p[j+1]+=v.y*dt;this.p[j+2]+=v.z*dt;if(v.k===5){v.x*=1-1.9*dt;v.z*=1-1.9*dt;v.y+=(5.5-v.y)*dt*1.5;this.d[j+1]+=dt*v.g*(.9*v.l/v.m+.12)}else if(v.k===6){v.y-=9.8*dt;if(this.p[j+1]<-1)v.l=0}else if(v.k===7){v.x*=1-2.4*dt;v.z*=1-2.4*dt;v.y+=(3.2-v.y)*dt*1.4;this.d[j+1]+=dt*v.g*.55*v.l/v.m;if(this.p[j+1]>-1)v.l=0}else if(v.k===2||v.k===4){v.x*=1-1.1*dt;v.z*=1-1.1*dt;v.y*=1-.9*dt;this.d[j+1]+=dt*v.g*(.35+.5*v.l/v.m)}else if(v.k===3){v.y-=9.8*dt;this.d[j+1]+=dt*2.6;if(this.p[j+1]<0)v.l=0}else if(v.k){v.y+=(4-v.y)*dt;v.x*=1-dt;v.z*=1-dt;if(this.p[j+1]>-.3)v.l=0}else{v.y-=6*dt;this.d[j+1]+=dt*1.8;if(this.p[j+1]<-.5)v.l=0}this.d[j]=Math.max(0,v.l/v.m)}this.g.attributes.position.needsUpdate=this.g.attributes.d.needsUpdate=true}}
