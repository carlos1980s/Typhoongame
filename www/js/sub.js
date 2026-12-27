// The Blender model with its moving parts, plus how 48,000 tonnes behaves
import * as T from '../lib/three.module.min.js';
export const b64=s=>{if(Uint8Array.fromBase64)return Uint8Array.fromBase64(s);const b=atob(s),n=b.length,a=new Uint8Array(n);for(let i=0;i<n;i++)a[i]=b.charCodeAt(i);return a};
import{GLTFLoader}from'../lib/GLTFLoader.js';
import{wet}from'./env.js';import{MeshoptDecoder}from'../lib/meshopt_decoder.module.js';
const cl=(v,a,b)=>Math.max(a,Math.min(b,v));
export const SURF=-3.6,SCOPE=-24.5,MAXU=13.4;
export function loadB64(s){const a=b64(s);return new Promise((r,j)=>new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parse(a.buffer,'',g=>r(g.scene),j))}
export class Sub{
 constructor(g){this.o=new T.Group();this.o.rotation.order='YXZ';this.o.add(g);this.g=g;this.p={};const seen=new Set();
  g.traverse(o=>{this.p[o.name]=o;if(o.isMesh){o.castShadow=o.receiveShadow=true;const m=o.material;if(!seen.has(m)){seen.add(m);if(m.map)m.map.anisotropy=8;if(!/Light/.test(m.name))wet(m);if(/Hull|Plating|Deck/.test(m.name)){m.color.setRGB(1.30,1.42,1.60);m.envMapIntensity=.55}}}});
  this.hatch=Object.keys(this.p).filter(k=>/^Hatch_[PS]\d\d$/.test(k)).sort().map(k=>this.p[k]);this.mast=Object.keys(this.p).filter(k=>/^Mast_[A-Z][a-z]+$/.test(k)).map(k=>({o:this.p[k],y:this.p[k].position.y,v:0,t:0,n:k.slice(5)}));
  this.bx=[this.p.BowPlane_P.position.x,this.p.BowPlane_S.position.x];
  this.spot=new T.SpotLight(0xd8fff2,0,520,.55,1,1.0);this.spot.position.set(0,-1,-88);this.spot.target.position.set(0,-24,-240);this.o.add(this.spot,this.spot.target);
  this.pos=new T.Vector3();this.reset(0,SURF,0,0)}
 reset(x,y,z,h){this.pos.set(x,y,z);this.head=h;this.pitch=this.roll=this.yaw=this.u=this.vy=0;this.thr=0;this.rud=this.rudA=0;this.pl=this.plA=0;this.ball=y>-10?1:0;this.ballT=this.ball;this.hold=y>-10?SCOPE:y;this.hull=100;this.rpm=0;this.hT=0;this.ho=Array(20).fill(0);this.hs=null;this.cap=1;this.heavy=0;this.blow=0;this.bump=0;this.scope=0;this.sync(0)}
 get depth(){return Math.max(0,SURF-this.pos.y)} get knots(){return this.u*1.944}
 dive(){if(this.ballT){this.ballT=0;this.hold=SCOPE;return'Flooding ballast. Levelling off at periscope depth.'}this.hold=Math.min(this.pos.y,this.hold)-40;return'Going down to '+Math.round(SURF-this.hold)+' m'}
 rise(){this.ballT=1;return'Blowing ballast. Surfacing.'}
 step(dt,waveAt,ice){
  const under=this.pos.y<-14,max=under?MAXU:MAXU*.82,max2=max*this.cap,tu=this.thr>=0?Math.min(this.thr*max,max2):this.thr*max*.5;
  this.u+=(tu-this.u)*dt*(Math.abs(tu)>Math.abs(this.u)?.13:.085);this.rpm+=((this.thr)*7.5-this.rpm)*dt*.7;
  this.rudA+=cl(this.rud-this.rudA,-dt*1.1,dt*1.1);this.plA+=cl(this.pl-this.plA,-dt*1.3,dt*1.3);
  const f=cl(this.u/6,-.7,1.35),yt=this.rudA*(.05*f+.010*(this.thr<0?-1:1));this.yaw+=(yt-this.yaw)*dt*.7;this.head+=this.yaw*dt;
  const was=this.ball;this.ball+=cl(this.ballT-this.ball,-dt*.16,dt*.22);this.blow=this.ball>was?1:this.ball<was?.5:0;
  let pt=0,vt=0;
  if(this.ball>.55||this.ballT){                                   // rising or riding on the surface
   const e=SURF+waveAt*.35-this.pos.y;if(e>8){vt=3.4*this.ball;pt=.07*cl(this.u/6,0,1);if(ice&&this.pos.y>-19.5&&this.pos.y<-14)vt=.7}else vt=cl(e*.55,-1.5,3);if(this.pl<-.4&&Math.abs(e)<4)this.hint=1}
  else{const s=this.plA,sp=cl(Math.abs(this.u)/5,0,1);
   if(Math.abs(s)>.06){pt=s*.30*sp;vt=s*1.5;this.hold=this.pos.y+this.vy*2.2}
   else{const e=this.hold-this.pos.y;pt=cl(e*.011,-.24,.24)*sp;vt=cl(e*.07,-1.7,1.4)}
   if(this.pos.y>SCOPE+1&&vt>0){vt=cl((SCOPE+1.5-this.pos.y)*.4,-1,1);pt=0;this.hold=SCOPE}}
  if(this.heavy>.02){vt-=this.heavy*(this.ballT?1.2:1.9);}
  this.pitch+=(pt-this.pitch)*dt*.42;this.vy+=(vt-this.vy)*dt*.75;this.roll+=(cl(this.yaw*this.u*.42,-.2,.2)-this.roll)*dt*.8;
  const c=Math.cos(this.pitch)*this.u;this.pos.x+=Math.sin(this.head)*c*dt;this.pos.z-=Math.cos(this.head)*c*dt;let dy=this.vy+(this.ball>.55?0:Math.sin(this.pitch)*this.u*.85);if(!this.ballT&&this.pos.y>SCOPE&&dy>0&&this.ball<.5)dy=Math.min(dy,.4);this.pos.y+=dy*dt;this.dy=dy;
  this.bump*=1-2*dt;this.sync(dt)}
 sync(dt){const p=this.p,o=this.o,b=this.bump||0;o.position.copy(this.pos);o.rotation.set(this.pitch,-this.head,-this.roll+b*.03*Math.sin(performance.now()*.03));
  if(p.Prop_P){p.Prop_P.rotation.z+=this.rpm*dt;p.Prop_S.rotation.z-=this.rpm*dt;p.Rudder_Upper.rotation.y=p.Rudder_Lower.rotation.y=this.rudA*.5;p.SternPlane_P.rotation.x=p.SternPlane_S.rotation.x=-this.plA*.4-this.pitch*.3;p.BowPlane_P.rotation.x=p.BowPlane_S.rotation.x=this.plA*.4;
   const r=this.pos.y>-12&&!this.show?1:0;this.ret=(this.ret??r)+cl(r-(this.ret??r),-dt*.4,dt*.4);p.BowPlane_P.position.x=this.bx[0]+6.6*this.ret;p.BowPlane_S.position.x=this.bx[1]-6.6*this.ret}
  this.hatch.forEach((h,i)=>{const row=i%10,j=row*2+(i>9?1:0),want=this.hs?this.hs[j]==='open'||this.hs[j]==='shut'?1:0:this.hT?1:0,del=this.hs?0:row*.12;this.ht=this.ht||[];const q=this.ho[i]+=cl(want-this.ho[i],-dt*.35,dt*(.28+.2*(1-row/10)));const e=q*q*(3-2*q);h.rotation.z=(h.position.x<0?1:-1)*e*1.75});
  for(const m of this.mast){m.v+=cl(m.t-m.v,-dt*.45,dt*.45);const e=m.v*m.v*(3-2*m.v);m.o.position.y=m.y-11.6*(1-e);m.o.visible=m.v>.01}
  this.spot.intensity=this.pos.y<-40?cl((-this.pos.y-40)/60,0,1)*110:0;this.spot.visible=true}
 masts(names){for(const m of this.mast)m.t=names===true||(names&&names.includes(m.n))?1:0}}
