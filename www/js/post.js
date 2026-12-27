// Cinematic finish: anti-aliased frame, bloom, contrast grade, vignette and fine grain
import * as T from '../lib/three.module.min.js';
const VS='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
export class Post{
 constructor(R){this.R=R;this.on=true;this.cam=new T.OrthographicCamera(-1,1,1,-1,0,1);this.q=new T.Mesh(new T.PlaneGeometry(2,2));this.q.frustumCulled=false;this.s=new T.Scene();this.s.add(this.q);const m=(f,u)=>new T.ShaderMaterial({uniforms:u,vertexShader:VS,fragmentShader:'precision highp float;varying vec2 v;'+f,depthTest:false,depthWrite:false,toneMapped:false});
  this.mB=m('uniform sampler2D a;uniform vec2 p;uniform float th;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++){vec2 o=vec2(float(i%2)*2.-1.,float(i/2)*2.-1.);c+=texture2D(a,v+o*p).rgb;}c*=.25;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(th,1.,l),1.);}',{a:{value:null},p:{value:new T.Vector2()},th:{value:.80}});
  this.mG=m('uniform sampler2D a;uniform vec2 d;void main(){vec3 c=texture2D(a,v).rgb*.227;c+=(texture2D(a,v+d*1.385).rgb+texture2D(a,v-d*1.385).rgb)*.316;c+=(texture2D(a,v+d*3.231).rgb+texture2D(a,v-d*3.231).rgb)*.0703;gl_FragColor=vec4(c,1.);}',{a:{value:null},d:{value:new T.Vector2()}});
  this.mF=m(`uniform sampler2D a,b,c;uniform float t,bl,con,sat,vig,gr;uniform vec3 lift;void main(){vec3 x=texture2D(a,v).rgb;vec3 g=texture2D(b,v).rgb+texture2D(c,v).rgb*1.25;x=1.-(1.-x)*(1.-clamp(g*bl,0.,1.));
   x=mix(vec3(dot(x,vec3(.2126,.7152,.0722))),x,sat);x=mix(x,x*x*(3.-2.*x),con);x+=lift*(1.-x)*(1.-x);vec2 q=v-.5;x*=1.-vig*smoothstep(.28,.85,length(q*vec2(1.05,1.)));float n=fract(sin(dot(gl_FragCoord.xy+t,vec2(12.9898,78.233)))*43758.5453);x+=(n-.5)*gr;gl_FragColor=vec4(x,1.);}`,{a:{value:null},b:{value:null},c:{value:null},t:{value:0},bl:{value:.9},con:{value:.28},sat:{value:1.08},vig:{value:.42},gr:{value:.022},lift:{value:new T.Vector3(.0,.004,.008)}})}
 size(w,h,dpr){const W=Math.max(2,Math.round(w*dpr)),H=Math.max(2,Math.round(h*dpr));if(this.w===W&&this.h===H)return;this.w=W;this.h=H;this.free();if(!this.on)return;
  const o={depthBuffer:false,generateMipmaps:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter};this.rt=new T.FramebufferTexture(W,H);this.rt.minFilter=this.rt.magFilter=T.LinearFilter;this.rt.generateMipmaps=false;
  this.b=[4,4,10,10].map(d=>new T.WebGLRenderTarget(Math.max(2,W/d|0),Math.max(2,H/d|0),o))}
 free(){this.rt?.dispose();this.b?.forEach(q=>q.dispose());this.rt=null;this.b=null}
 pass(m,t){this.q.material=m;this.R.setRenderTarget(t);this.R.render(this.s,this.cam)}
 render(scene,cam,o={}){const R=this.R;if(!this.on||!this.rt){R.setRenderTarget(null);R.render(scene,cam);return}
  R.setRenderTarget(null);R.render(scene,cam);R.copyFramebufferToTexture(this.rt);const b=this.b,tm=R.toneMapping,oc=R.outputColorSpace;R.toneMapping=T.NoToneMapping;R.outputColorSpace=T.LinearSRGBColorSpace;
  this.mB.uniforms.a.value=this.rt;this.mB.uniforms.p.value.set(1/this.w*1.5,1/this.h*1.5);this.mB.uniforms.th.value=o.th??.80;this.pass(this.mB,b[0]);
  const g=(s,d,x,y)=>{this.mG.uniforms.a.value=s.texture;this.mG.uniforms.d.value.set(x/s.width,y/s.height);this.pass(this.mG,d)};g(b[0],b[1],1,0);g(b[1],b[0],0,1);g(b[0],b[2],1.4,0);g(b[2],b[3],0,1.4);g(b[3],b[2],1.4,0);g(b[2],b[3],0,1.4);
  const u=this.mF.uniforms;u.a.value=this.rt;u.b.value=b[0].texture;u.c.value=b[3].texture;u.t.value=(u.t.value+7.13)%97;u.bl.value=o.bloom??.85;u.con.value=o.con??.28;u.sat.value=o.sat??1.08;u.vig.value=o.vig??.42;this.pass(this.mF,null);R.toneMapping=tm;R.outputColorSpace=oc}}
