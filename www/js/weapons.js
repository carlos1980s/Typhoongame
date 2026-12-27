// Torpedoes, depth charges, decoys, missile flight and the test-range impact
import * as T from '../lib/three.module.min.js';import{U,waveY,seabed,PACK}from'./env.js';
const cl=(v,a,b)=>Math.max(a,Math.min(b,v)),rr=(a=1)=>(Math.random()-.5)*2*a;
export const RANGES=[{n:'Range North',x:PACK.x,z:PACK.z-900,b:-.2,km:5200},{n:'Range Polar',x:PACK.x+700,z:PACK.z-300,b:.5,km:3900},{n:'Range East',x:PACK.x-600,z:PACK.z+500,b:1.2,km:7100}];
export class Weapons{
 constructor(scene,puffs,smoke,mdl,api){this.lowfx=1;Object.assign(this,{scene,puffs,smoke,api});this.mT=mdl.getObjectByName('Torpedo');this.mM=mdl.getObjectByName('Missile');this.torp=[];this.chg=[];this.dec=[];this.msl=[];this.boom=[];
  const pool=(o,n)=>[...Array(n)].map(()=>{const q=o.clone();q.visible=false;q.position.set(0,-999,0);scene.add(q);return q});this.pT=pool(this.mT,8);this.pM=pool(this.mM,6);
  this.pC=pool(new T.Mesh(new T.CylinderGeometry(.5,.5,1.5,14),new T.MeshStandardMaterial({color:0x3a4446,roughness:.5})),14);
  this.light=new T.PointLight(0xffc27a,0,900,1.2);scene.add(this.light);
  this.fg=new T.ShaderMaterial({uniforms:{...U},transparent:true,depthWrite:false,side:T.DoubleSide,vertexShader:`varying vec2 u;varying float f;void main(){u=uv;vec4 p=modelViewMatrix*vec4(position,1.);f=abs(dot(normalize(normalMatrix*normal),normalize(-p.xyz)));gl_Position=projectionMatrix*p;}`,fragmentShader:`precision highp float;uniform sampler2D uTex;uniform float uT;varying vec2 u;varying float f;void main(){float n=texture2D(uTex,vec2(u.x*2.,u.y*.8+uT*2.7)).b;float a=pow(u.y,1.15)*(.5+n)*smoothstep(0.,.75,f)*1.7;gl_FragColor=vec4(mix(vec3(1.,.42,.08),vec3(1.,.95,.78),smoothstep(.25,.95,u.y*(.6+f*.6))),clamp(a,0.,1.));}`});
  for(const m of this.pM){const c=new T.Mesh(new T.CylinderGeometry(.95,3.4,34,24,8,true).translate(0,-17,0),this.fg);c.rotation.x=Math.PI/2;c.rotation.x=-Math.PI/2;c.position.z=7.6;c.visible=false;m.add(c);m.flame=c}
  this.fb=new T.Mesh(new T.SphereGeometry(1,28,18),new T.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0,blending:T.AdditiveBlending,depthWrite:false,fog:false}));this.fb.visible=false;scene.add(this.fb);
  // rising cloud: a rolling cap, a stem and a ground skirt made of lit smoke puffs, sorted for the range camera
  const N=420,P=[...Array(N)].map((_,i)=>{const k=i<235?0:i<345?1:2;return[k,Math.random(),Math.random(),Math.random()]});const dep=q=>{const f=(q[0]===1?q[2]:q[1])*6.2832;return Math.sin(f)*Math.sin(2.45)+Math.cos(f)*Math.cos(2.45)};P.sort((a,b)=>(a[0]===2)-(b[0]===2)||dep(a)-dep(b));
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(new Float32Array(N*3),3));g.setAttribute('a',new T.Float32BufferAttribute(P.flat(),4));
  this.cm=()=>new T.ShaderMaterial({uniforms:{...U,tt:{value:0},uPX:{value:1}},transparent:true,depthWrite:false,vertexShader:`attribute vec4 a;uniform float tt,uPX;varying float heat,al,sd,big;varying vec2 ro;
   void main(){float R=150.*(1.-exp(-tt*1.25))+15.*min(tt,14.),H=70.+430.*(1.-exp(-tt*.17))+9.*tt;vec3 p;float s;heat=exp(-tt*.2);al=smoothstep(0.,.25,tt);float f=a.y*6.2832;
    if(a.x<.5){float th=a.z*6.2832-tt*.55,q=R*.50*sqrt(a.w);float rr=R*.60+q*cos(th);p=vec3(sin(f)*rr,H+q*.86*sin(th)+R*.22*(1.-rr/R),cos(f)*rr);s=R*(.44+.22*fract(a.w*7.));heat*=1.25-.55*sin(th)-.5*a.w;big=1.;}
    else if(a.x<1.5){float y=a.y;f=a.z*6.2832;float rr=R*(.15+.20*pow(1.-y,3.)+.10*pow(y,5.))*(.5+.6*a.w);p=vec3(sin(f)*rr,H*fract(y+tt*.05),cos(f)*rr);s=R*.36;heat*=.85;al*=smoothstep(.3,1.4,tt);big=.8;}
    else{float w=70.+95.*pow(tt,.75);p=vec3(sin(f)*w*(.35+.75*a.w),14.+a.z*(18.+tt*4.),cos(f)*w*(.35+.75*a.w));s=46.+tt*8.;heat*=.35;al*=exp(-tt*.08)*.75;big=.6;}
    sd=a.w*17.+a.y*5.;float an=sd*3.+tt*.12*(a.z-.5);ro=vec2(cos(an),sin(an));vec4 q=viewMatrix*vec4(p+vec3(modelMatrix[3]),1.);gl_Position=projectionMatrix*q;gl_PointSize=min(uPX*projectionMatrix[1][1]*s/-q.z,340.);}`,
   fragmentShader:`precision highp float;uniform sampler2D uTex;uniform vec3 uSun,uHor;uniform float uNight,uT;varying float heat,al,sd,big;varying vec2 ro;void main(){vec2 c=gl_PointCoord*2.-1.;c.y=-c.y;float r=length(c);if(r>1.)discard;vec2 q=vec2(c.x*ro.x-c.y*ro.y,c.x*ro.y+c.y*ro.x);
    float n=texture2D(uTex,q*.16+sd*.13).b*.6+texture2D(uTex,q*.42+sd*.31).b*.4;float d=smoothstep(1.,.25,r+(n-.5)*1.1);if(d<.01)discard;vec3 N=normalize(vec3(c*.95,sqrt(max(0.,1.-r*r*.9)))+vec3((n-.5)*.9));vec3 S=normalize((viewMatrix*vec4(uSun,0.)).xyz);float l=clamp(dot(N,S)*.55+.45,0.,1.);
    vec3 sm=mix(vec3(.23,.19,.18),vec3(.97,.90,.84),l*(.65+.6*n))*mix(1.,.4,uNight);sm=mix(sm,uHor,.16);float h=clamp(heat*(1.55-n*1.5),0.,1.3);vec3 fi=mix(vec3(.85,.20,.03),vec3(1.,.90,.62),smoothstep(.45,1.1,h));gl_FragColor=vec4(mix(sm,fi,smoothstep(.22,.75,h)),d*al*.86);}`});
  this.clouds=[...Array(4)].map(()=>{const o=new T.Points(g,this.cm());o.frustumCulled=false;o.renderOrder=6;o.visible=false;scene.add(o);return o});
  this.ring=new T.Mesh(new T.RingGeometry(.93,1,96).rotateX(-Math.PI/2),new T.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0,depthWrite:false,side:T.DoubleSide,fog:false}));this.ring.visible=false;scene.add(this.ring);this.flash=0}
 reset(){U.uFire.value.w=0;for(const p of[...this.pT,...this.pM,...this.pC])p.visible=false;this.torp=[];this.chg=[];this.dec=[];this.msl=[];this.imp=null;this.flash=0;this.clouds.forEach(c=>c.visible=false);this.ring.visible=this.fb.visible=false;this.light.intensity=0;this.cam=null}
 fire(sub,i,tg){const m=this.pT.find(p=>!p.visible);if(!m)return false;const s=Math.sin(sub.head),c=-Math.cos(sub.head),x=(i%3-1)*2.2;m.visible=true;this.torp.push({m,x:sub.pos.x+s*92-c*x,y:sub.pos.y-1,z:sub.pos.z+c*92+s*x,h:sub.head,p:0,v:14,t:0,tg});this.api.snd.burst(420,1.3,.9);for(let q=0;q<26;q++)this.puffs.add(sub.pos.x+s*88+rr(2),sub.pos.y-1+rr(1.5),sub.pos.z+c*88+rr(2),s*8+rr(2),1,c*8+rr(2),2.5,.8+Math.random()*1.4,1);return true}
 decoy(sub){this.dec.push({x:sub.pos.x-Math.sin(sub.head)*70,y:sub.pos.y,z:sub.pos.z+Math.cos(sub.head)*70,t:24});this.api.snd.burst(1500,1,.4,'highpass')}
 charge(s,sub,tx,tz,ty){const m=this.pC.find(p=>!p.visible);if(!m)return;m.visible=true;const d=Math.max(1,Math.hypot(tx-s.x,tz-s.z)),t=Math.max(1.6,Math.min(3.6,d/140));this.chg.push({m,x:s.x,y:12,z:s.z,vx:(tx-s.x)/t,vz:(tz-s.z)/t,vy:4.9*t-4,set:ty,w:0})}
 bang(x,y,z,k,nohurt){this.fb.visible=true;this.fb.position.set(x,y,z);this.fbk=1;this.fbs=k;this.light.position.set(x,y+4,z);this.light.color.set(0xffc27a);this.lk=1;const D=this.api.sub.pos,d=Math.hypot(D.x-x,D.y-y,D.z-z);this.api.snd.boom(cl(1.3-d/900,.12,1));
  for(let i=0;i<46;i++){const a=Math.random()*6.28,e=rr(1.4),v=8+Math.random()*16;y<-1.5?this.puffs.add(x+rr(3),y+rr(3),z+rr(3),Math.cos(a)*v*Math.cos(e),Math.sin(e)*v,Math.sin(a)*v*Math.cos(e),2+Math.random()*2.5,1.5+Math.random()*4*k,1):0}
  if(y>-90)for(let i=0;i<34;i++){const h=Math.random();this.smoke.add(x+rr(7),1,z+rr(7),rr(6),(16+44*h)*k*(1+y/110),rr(6),2.2+Math.random()*1.6,4+Math.random()*5,3)}
  const q=cl(1-d/(62*k+22),0,1);this.api.shake(cl(1.3-d/320,0,1.2));if(q>0&&!nohurt)this.api.hurt(q*34*k)}
 update(dt,sub,ships){const S=this.api.snd;
  for(const t of this.torp){t.t+=dt;t.v=Math.min(27,t.v+dt*7);let g=t.tg;if(g&&!g.dead&&t.t>.8){const dx=g.x-t.x,dz=g.z-t.z,d=Math.hypot(dx,dz);let e=(Math.atan2(dx,-dz)-t.h)%6.2832;if(e>Math.PI)e-=6.2832;if(e<-Math.PI)e+=6.2832;if(!t.seek)t.h+=cl(e*1.6,-.42,.42)*dt;else t.h+=cl((t.brg-t.h+9.42477)%6.2832-Math.PI,-.42,.42)*dt;const gy=g.d?.deep?g.y:-3.5;if(t.seek&&d<620)t.seek=0;if(t.seek){t.p*=1-dt;t.y=Math.max(t.y,seabed(t.x,t.z)+15)}const wy=d>220?Math.max(Math.min(t.y,-14),seabed(t.x,t.z)+22):gy;t.p+=(cl((wy-t.y)/Math.max(30,d*.5),-.5,.5)-t.p)*dt*2;if(d<(g.d?.deep?26:30)&&Math.abs(t.y-gy)<14){this.end(t,1.2);this.api.sunk(g);continue}}else t.p*=1-dt;
   const c=Math.cos(t.p)*t.v*dt;t.x+=Math.sin(t.h)*c;t.z-=Math.cos(t.h)*c;t.y=Math.min(-2.2,t.y+Math.sin(t.p)*t.v*dt);t.m.position.set(t.x,t.y,t.z);t.m.rotation.set(t.p,-t.h,0,'YXZ');if(Math.random()<dt*40)this.puffs.add(t.x-Math.sin(t.h)*5,t.y,t.z+Math.cos(t.h)*5,rr(.4),.4,rr(.4),2.4,.5+Math.random()*.5,1);if(t.t>95||t.y<seabed(t.x,t.z)+1)this.end(t,.8)}
  this.torp=this.torp.filter(t=>!t.x_);
  for(const q of this.chg){if(q.y>0||!q.w){q.vy-=9.8*dt;q.x+=q.vx*dt;q.z+=q.vz*dt;q.y+=q.vy*dt;if(q.y<0){q.w=1;for(let i=0;i<8;i++)this.smoke.add(q.x+rr(),.5,q.z+rr(),rr(2),6+Math.random()*7,rr(2),1.2,2,3);if(Math.hypot(q.x-sub.pos.x,q.z-sub.pos.z)<400)S.splash()}}else{q.y-=15*dt;if(q.y<q.set||q.y<seabed(q.x,q.z)+3){this.bang(q.x,q.y,q.z,1);q.m.visible=false;q.x_=1}}q.m.position.set(q.x,q.y,q.z);q.m.rotation.set(q.y*.2,0,q.y*.13)}
  this.chg=this.chg.filter(q=>!q.x_);
  for(const d of this.dec){d.t-=dt;if(Math.random()<dt*50)this.puffs.add(d.x+rr(2),d.y+rr(2),d.z+rr(2),rr(1.5),2,rr(1.5),3,1+Math.random(),1)}this.dec=this.dec.filter(d=>d.t>0);
  if(this.fb.visible){this.fbk-=dt*2.6;const k=1-this.fbk;this.fb.scale.setScalar((3+22*Math.pow(k,.45))*this.fbs);this.fb.material.opacity=Math.max(0,this.fbk)*.95;if(this.fbk<=0)this.fb.visible=false}
  if(this.lk>0){this.lk-=dt*1.8;this.light.intensity=Math.max(0,this.lk)*9000}
  this.flights(dt)}
 end(t,k){this.bang(t.x,t.y,t.z,k);t.m.visible=false;t.x_=1}
 // ------------------------------------------------ missiles: gas ejection, breach, ignition, boost
 launch(sub,j,range,last){const m=this.pM.find(p=>!p.visible);if(!m)return;const h=sub.p[`Hatch_${j%2?'S':'P'}${String((j>>1)+1).padStart(2,'0')}`],p=new T.Vector3();h.getWorldPosition(p);p.addScaledVector(new T.Vector3(j%2?-1.9:1.9,0,0).applyEuler(sub.o.rotation),1);m.visible=true;m.flame.visible=false;const o={m,p,v:18,t:0,ph:0,b:RANGES[range].b,range,last,d:new T.Vector3(0,1,0)};this.msl.push(o);this.follow=o;this.api.snd.burst(300,2.4,1.2);this.api.shake(.7);
  for(let i=0;i<70;i++)this.puffs.add(p.x+rr(2),p.y+Math.random()*6,p.z+rr(2),rr(6),6+Math.random()*13,rr(6),2+Math.random()*2.5,1.4+Math.random()*3.2,1)}
 flights(dt){for(const o of this.msl){o.t+=dt;const{m,p}=o;
   if(o.ph===0){o.v+=(23-o.v)*dt;p.y+=o.v*dt;for(let i=0;i<5;i++)if(p.y<0)this.puffs.add(p.x+rr(1.6),p.y-8+rr(2),p.z+rr(1.6),rr(3),9+Math.random()*7,rr(3),1.8+Math.random()*1.5,1+Math.random()*2.6,1);
    if(p.y>-7&&!o.br){o.br=1;this.api.snd.splash(1);for(let i=0;i<260;i++){const a=Math.random()*6.28,q=Math.pow(Math.random(),.7),v=(1.2+Math.random()*6)*(1.35-q);this.smoke.add(p.x+Math.cos(a)*1.8,.4,p.z+Math.sin(a)*1.8,Math.cos(a)*v,4+q*17,Math.sin(a)*v,1.3+Math.random()*1.9,2+Math.random()*3,3)}}
    if(p.y>17){o.ph=1;o.t=0;o.v=13;m.flame.visible=true;this.api.snd.rocket();this.api.shake(.9);this.lk=0}}
   else{const t=o.t;o.v+=(t<.5?4:20+t*5)*dt;const tilt=cl((t-3.2)*.085,0,.95);o.d.set(Math.sin(o.b)*Math.sin(tilt),Math.cos(tilt),-Math.cos(o.b)*Math.sin(tilt));p.addScaledVector(o.d,o.v*dt);const n=t<10?Math.min(11,4+o.v*dt/1.7):1;
    for(let i=0;i<n;i++){const b=8+Math.random()*o.v*dt;this.smoke.add(p.x-o.d.x*b+rr(1),Math.max(1,p.y-o.d.y*b),p.z-o.d.z*b+rr(1),rr(1.7)-o.d.x*12,rr(2)-o.d.y*(p.y<60?16:12),rr(1.7)-o.d.z*12,8+Math.random()*7,7+Math.random()*4,2)}
    if(p.y<110)for(let i=0;i<10;i++){const a=Math.random()*6.28,v=5+Math.random()*13;this.smoke.add(p.x+rr(4),1.5,p.z+rr(4),Math.cos(a)*v,2+Math.random()*4,Math.sin(a)*v,5+Math.random()*3,13+Math.random()*9,2)}
    this.light.position.copy(p).addScaledVector(o.d,-14);this.light.color.set(0xffa860);this.light.intensity=14000*(.85+Math.random()*.3);U.uFire.value.set(p.x-o.d.x*20,p.y-o.d.y*20,p.z-o.d.z*20,1.15*(.85+Math.random()*.3));m.flame.scale.set(1,1+Math.min(1.2,t*.12)+Math.random()*.12,1)}
   m.position.copy(p);m.quaternion.setFromUnitVectors(new T.Vector3(0,0,-1),o.d);
   if(o.ph&&o.t>15.5){m.visible=false;o.x_=1;this.light.intensity=0;U.uFire.value.w=0;if(o.last)this.api.boosted(o.range)}}
  this.msl=this.msl.filter(o=>!o.x_);
  if(this.imp){const I=this.imp;I.t+=dt;this.flash=Math.max(0,...I.b.map(b=>{const t=I.t-b.d;return t<0?0:t<.12?1:Math.exp(-(t-.12)*1.5)}));I.b.forEach((b,i)=>{const t=I.t-b.d,g=this.clouds[i];if(t<0){g.visible=false;return}if(!b.s){b.s=1;this.api.snd.boom(1);this.api.shake(1.2)}g.visible=true;g.position.set(b.x,0,b.z);g.material.uniforms.tt.value=t;g.material.uniforms.uPX.value=this.api.px();if(i===0){this.ring.visible=t<9;this.ring.position.set(b.x,14+t*4,b.z);this.ring.scale.setScalar(60+330*t);this.ring.material.opacity=Math.exp(-t*.5)*.55}})}
 }
 impact(range,n){const r=RANGES[range];this.reset();this.imp={t:-1.2,x:r.x,z:r.z,b:[...Array(Math.min(n,4))].map((_,i)=>({x:r.x+(i?((i%2)*2-1)*(620+i*60):0),z:r.z-(i?260*i:0),d:i*1.7}))};return this.imp}
}
