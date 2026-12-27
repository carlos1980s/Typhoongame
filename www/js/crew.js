// The living crew: skinned sailors posed bone by bone, who work, walk, look at you, brace and run to damage
import * as T from '../lib/three.module.min.js';import{GLTFLoader}from'../lib/GLTFLoader.js';import{MeshoptDecoder}from'../lib/meshopt_decoder.module.js';import{clone}from'../lib/SkeletonUtils.js';
const V=(x,y,z)=>new T.Vector3(x,y,z),q1=new T.Quaternion(),q2=new T.Quaternion(),d0=V(0,0,0),dp=V(0,0,0);
export const PEOPLE={orlov:['Orlov','First officer','B'],belov:['Belov','Sonar','C'],sidorov:['Sidorov','Chief engineer','D'],volkov:['Volkov','Weapons','A'],lapin:['Lapin','Radio','C'],greshko:['Greshko','Helmsman','A'],dunin:['Dunin','Planesman','A'],zorin:['Zorin','Navigator','D'],petrov:['Petrov','Torpedoman','D'],ilyin:['Ilyin','Reactor watch','C'],makarov:['Makarov','Turbine watch','A'],kuzmin:['Kuzmin','Cook','D']};
// who stands where: room, x, y, yaw, stance
const POST=[['orlov','control',.95,-1.35,-.5,'stand'],['greshko','control',-1.6,5.12,0,'sit'],['dunin','control',2.35,5.12,0,'sit'],['belov','control',-2.63,.9,Math.PI/2,'sit'],['volkov','control',2.63,2.4,-Math.PI/2,'sit'],['zorin','control',-2.45,-5.2,0,'lean'],['lapin','control',2.63,-3.2,-Math.PI/2,'sit'],
 ['petrov','torpedo',1.0,72.7,0,'work'],['volkov2','torpedo',-2.42,72.4,Math.PI/2,'work','A'],['ilyin','reactor',-2.13,-14.3,Math.PI/2,'sit'],['sidorov','reactor',.75,-14.9,2.2,'stand'],['makarov','engine',.55,-33.6,-Math.PI/2,'stand'],['mate1','engine',-.5,-41,Math.PI/2,'work','D'],
 ['kuzmin','crew',2.35,48.6,-Math.PI/2,'work'],['mate2','crew',1.88,44.3,-Math.PI/2,'sit','C'],['mate3','crew',3.52,45.6,Math.PI/2,'sit','A'],['mate4','missile',-.78,22,Math.PI/2,'work','C'],['mate5','missile',.78,33.5,-Math.PI/2,'work','D'],['walker','missile',.3,14,0,'walk','A'],['walker2','control',-.35,-7,Math.PI,'walk','D']];
export class Crew{
 constructor(ins){this.ins=ins;this.m=[];this.t=0;this.alarm=0}
 async load(tex){const ld=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder),B={},tl=new T.TextureLoader(),tx=async(n,s)=>{const t=await tl.loadAsync('tex/'+n+'.jpg');t.flipY=false;if(s)t.colorSpace=T.SRGBColorSpace;t.wrapS=t.wrapT=T.RepeatWrapping;return t};
  const[fold,eye]=await Promise.all([tx('fold_normal'),tx('crew_eye',1)]);
  await Promise.all(['A','B','C','D'].map(async n=>{const b=atob((await import(`../models/crew_${n}.js`)).default),a=new Uint8Array(b.length);for(let j=0;j<b.length;j++)a[j]=b.charCodeAt(j);const[g,sk]=await Promise.all([new Promise((r,j)=>ld.parse(a.buffer,'',r,j)),tx('crew_'+n,1)]);
   g.scene.traverse(o=>{if(!o.isMesh)return;const k=o.material.name,m=o.material;m.envMapIntensity=1.25;o.frustumCulled=false;if(k==='skin'){m.map=sk;m.roughness=.5;m.color.setScalar(1.12)}else if(k==='eye'){m.map=eye;m.roughness=.08}else if(k==='suit'||k==='capcloth'){m.normalMap=fold;m.normalScale=new T.Vector2(.75,.75);m.color.multiplyScalar(1.5)}
     if(m.metalness>.5)m.metalness=.8;this.ins.tintMat(m)});B[n]=g.scene}));
  for(const p of POST){const n=p[6]||PEOPLE[p[0]][2],o=clone(B[n]),bones={};o.traverse(q=>{if(q.isBone)bones[q.name]=q});const g=new T.Group();g.add(o);const c={id:p[0],who:PEOPLE[p[0].replace(/2$/,'')],room:p[1],x:p[2],y:p[3],yaw:p[4],hx:p[2],hy:p[3],hyaw:p[4],st:p[5],hst:p[5],g,o,b:bones,ph:Math.random()*9,sp:0,look:0,lookp:0,s:{}};
   c.rest={};for(const k in bones)c.rest[k]={q:bones[k].quaternion.clone(),p:bones[k].position.clone()};c.pelY=0;g.updateMatrixWorld(true);c.pelY=bones.pelvis.getWorldPosition(V(0,0,0)).y;c.legL=c.pelY;this.ins.scene.add(g);this.m.push(c)}
  this.ready=1}
 // aim a bone so that the line to its child points along dir (character space)
 aim(c,bone,child,dir,Q,k=1){const b=c.b[bone];if(!b)return;const r=c.rest[bone],P=Q[b.parent.name]||Q._;d0.copy(c.b[child].position).normalize().applyQuaternion(r.q);dp.copy(dir).normalize().applyQuaternion(q1.copy(P).invert());q2.setFromUnitVectors(d0,dp).multiply(r.q);b.quaternion.slerp(q2,k);Q[bone]=(Q[bone]||new T.Quaternion()).copy(P).multiply(b.quaternion)}
 keep(c,bone,Q){const b=c.b[bone];const P=Q[b.parent.name]||Q._;Q[bone]=(Q[bone]||new T.Quaternion()).copy(P).multiply(b.quaternion)}
 update(dt,S,sub,eye,talk){if(!this.ready)return;this.t+=dt;const t=this.t,rooms=this.ins.info.order,ri=rooms.indexOf(this.ins.room),cas=Object.keys(S.cas);
  const alert=S.light==='red'?1:0;
  this.m.forEach((c,i)=>{ // --- decide
   let run=0;if(c.hst==='walk'||(['mate4','mate5','mate1','kuzmin'].includes(c.id)&&cas.length)){let ty,tx=c.lane??(c.lane=(i%2?-.32:.32));const hit=cas[i%Math.max(1,cas.length)];if(cas.length){const q=S.cas[hit];ty=q.y;tx=q.x*.45;run=1}else{const r=c.id==='walker'?[13,38]:c.id==='walker2'?[-18,3.2]:null;if(r){if(c.goal==null)c.goal=r[1];if(Math.abs(c.y-c.goal)<.6){c.wait=(c.wait||0)+dt;if(c.wait>4){c.goal=c.goal===r[0]?r[1]:r[0];c.wait=0}}ty=c.goal}else{ty=c.hy;tx=c.hx}}
     const dy=ty-c.y,near=Math.abs(dy)<.7;const v=near?0:(run?2.5:1.05)*Math.sign(dy);c.sp+=((Math.abs(v))-c.sp)*Math.min(1,dt*4);let gx=near&&run?tx+Math.sign(tx||1)*.0:c.lane;const pl=Math.abs(-eye.z-c.y)<1.6&&Math.abs(eye.x-c.x)<.7;if(pl)gx=eye.x>0?-.55:.55;if(Math.abs(c.y)<1.1&&c.room!=='x')gx=.72; // round the periscope
     c.x+=cl2(gx-c.x,-dt*1.1,dt*1.1);if(!(pl&&Math.sign(-eye.z-c.y)===Math.sign(v)&&Math.abs(eye.x-c.x)<.42))c.y+=v*dt;const ty2=near?(run?(S.cas[hit]?.x>0?-Math.PI/2:Math.PI/2):c.yaw):v>0?0:Math.PI;c.yaw+=wrap(ty2-c.yaw)*Math.min(1,dt*6);c.st=near?(run?'fix':'stand'):'walk';for(const r of rooms){const R=this.ins.info.rooms[r];if(c.y>=R[0]-.5&&c.y<=R[1]+.5)c.room=r}}
   const vis=Math.abs(rooms.indexOf(c.room)-ri)<2;c.g.visible=vis;if(!vis)return;this.pose(c,dt,t,S,sub,eye,alert,talk&&c.id===talk)})}
 pose(c,dt,t,S,sub,eye,alert,talk){const Q={_:new T.Quaternion()},sit=c.st==='sit',k=Math.min(1,dt*9),p=t+c.ph,br=Math.sin(p*1.5),w=c.st==='walk'?1:0,hit=Math.min(1,S.shake*1.2);
  c.wk=(c.wk||0)+dt*c.sp*4.1;const a=Math.sin(c.wk),b=Math.cos(c.wk),run=c.sp>1.8?1:0,s=w*(.42+.25*run);
  const lean=c.st==='lean'?.42:c.st==='work'||c.st==='fix'?.16:sit?.06+.05*Math.sin(p*.31):w?.05+.13*run:.0;const roll=-sub.roll*.8,brace=hit>.25?1:0;
  c.g.position.set(c.x,0,-c.y);c.g.rotation.y=Math.PI-c.yaw;
  const hip=c.b.pelvis;const seatY=.565;c.py=(c.py??0)+(((sit?seatY-c.pelY:brace?-.10:w?-.025-.03*run+Math.abs(b)*.03:c.st==='fix'?-.22:0))-(c.py??0))*k;c.o.position.y=c.py;
  this.keep(c,'pelvis',Q);const tw=c.st==='stand'||c.st==='sit'?.10*Math.sin(p*.23):w*a*.10;
  this.aim(c,'spine_01','spine_02',V(roll*.4+tw*.1,1,lean*.6),Q,k);this.aim(c,'spine_02','spine_03',V(roll*.7,1,lean+br*.008),Q,k);this.aim(c,'spine_03','neck_01',V(roll,1,lean*1.05+.02+br*.012),Q,k);
  // look at the captain when he is close, otherwise at the work
  const ex=eye.x-c.x,ez=-eye.z-c.y,d=Math.hypot(ex,ez);let ty=0,tp=c.st==='sit'?.16:c.st==='lean'?.5:c.st==='work'||c.st==='fix'?.12:0;const rel=wrap(Math.atan2(ex,ez)-c.yaw);const near=d<(talk?7:2.6)&&Math.abs(rel)<1.7&&!run;if(near){ty=cl2(rel,-1.05,1.05);tp=-.02}else ty=.32*Math.sin(p*.37)*Math.sin(p*.11);if(alert&&sit)ty*=.4;c.look+=(ty-c.look)*Math.min(1,dt*3.2);c.lookp+=(tp-c.lookp)*Math.min(1,dt*3.2);
  const nod=talk?.045*Math.sin(t*9)*Math.sin(t*2.3):0;this.aim(c,'neck_01','head',V(-Math.sin(c.look*.4)*.10,1,.18+c.lookp*.5),Q,k);
  {const h=c.b.head,P=Q.neck_01||Q._;q1.setFromEuler(new T.Euler(c.lookp+nod+.02*br,-c.look,roll*.4,'YXZ'));if(!c.hq){const Z={_:new T.Quaternion()};let n=h,l=[];while(n&&n.isBone){l.unshift(n.name);n=n.parent}const z=new T.Quaternion();for(const x of l)if(c.rest[x])z.multiply(c.rest[x].q);c.hq=z}q2.copy(P).invert().multiply(q1).multiply(c.hq);h.quaternion.slerp(q2,k);if(c.hs==null)c.hs=1}
  for(const[sd,g]of[['l',1],['r',-1]]){const f=g>0?a:-a,u=`_${sd}`; // character left is +x
   this.keep(c,'clavicle'+u,Q);let U,L;const ty_=Math.sin(p*7+g*1.7)*Math.max(0,Math.sin(p*.7+g)),rs=.5+.5*Math.sin(p*.19+g*2);
   if(brace&&!sit){U=V(g*.75,-.6,.35);L=V(g*.2,.35,1)}else if(sit){U=V(g*.26,-.80,.50+.10*rs);L=V(-g*(.10+.10*rs),-.10+.05*ty_,1)}else if(c.st==='work'){U=V(g*.24,-.72,.62+.12*rs);L=V(-g*.14,.22+.10*ty_+.14*rs,1)}else if(c.st==='lean'){U=V(g*.30,-.95,.42);L=V(g*.05,-.92,.34)}
   else if(c.st==='fix'){const h=Math.sin(t*6+g*1.2);U=V(g*.22,-.5,.85);L=V(-g*.18,.30+.32*h,1)}else if(w){U=V(g*.17,-1,-f*s*.9);L=run?V(-g*.05,-.10,1-f*.3):V(g*.05,-1,.22-f*s*.55)}
   else if(talk&&g<0){U=V(g*.28,-.85,.30);L=V(-.12+.12*Math.sin(t*2.4),.05+.22*Math.sin(t*3.1),1)}else if(c.id==='orlov'){U=V(g*.32,-.92,-.24);L=V(-g*.70,-.62,-.30)}else{U=V(g*.17,-1,.02+.02*br);L=V(g*.02,-1,.22)}
   this.aim(c,'upperarm'+u,'lowerarm'+u,U,Q,k);this.aim(c,'lowerarm'+u,'hand'+u,L,Q,k);const H=sit||c.st==='work'?V(-g*.05,-.22+.15*ty_,1):c.st==='lean'?V(0,-.35,.9):L.clone();this.aim(c,'hand'+u,'middle_01'+u,H,Q,k);
   for(const n of['index','middle','ring','pinky'])for(let j=1;j<3;j++){const bb=c.b[`${n}_0${j}${u}`],ch=c.b[`${n}_0${j+1}${u}`];if(!bb||!ch)continue;const cu=(c.st==='fix'||run?1.0:.42)+(sit?.10*Math.sin(p*7+j+n.length):0);const P=Q[bb.parent.name];if(!P)continue;const dir=H.clone().normalize().multiplyScalar(Math.cos(cu*j*.6)).add(V(0,-Math.sin(cu*j*.6),0));this.aim(c,bb.name,ch.name,dir,Q,k)}
   let Th,Ca;if(sit){Th=V(g*.17,-.14,1);Ca=V(g*.02,-1,.05+.10*(g>0?1:-1)*.4)}else if(c.st==='fix'){Th=V(g*.24,-.86,g>0?.62:.05);Ca=V(0,-1,g>0?-.12:-.55)}else if(brace){Th=V(g*.30,-1,.22);Ca=V(g*.10,-1,-.28)}else if(w){Th=V(g*.05,-1,f*s*1.15+.04);Ca=V(g*.02,-1,f*s*.6-Math.max(0,(g>0?b:-b))*(.75+.8*run)*s*1.7)}else{Th=V(g*.10,-1,.02);Ca=V(g*.03,-1,-.03)}
   this.aim(c,'thigh'+u,'calf'+u,Th,Q,k);this.aim(c,'calf'+u,'foot'+u,Ca,Q,k);this.aim(c,'foot'+u,'ball'+u,V(g*.18,-.52+(w?Math.max(0,-f)*.35:0),1),Q,k)}}
}
const cl2=(v,a,b)=>Math.max(a,Math.min(b,v)),wrap=a=>{a%=6.28318;return a>Math.PI?a-6.28318:a<-Math.PI?a+6.28318:a};
