// Reactor, air, noise, tubes, damage control. Simplified game rules, tuned for play.
const cl=(v,a,b)=>Math.max(a,Math.min(b,v));
export const ROOMN={engine:'Engine room',reactor:'Reactor control',control:'Control room',missile:'Missile compartment',crew:'Crew quarters',torpedo:'Torpedo room'};
export class Systems{
 constructor(say,snd){this.say=say;this.snd=snd;this.reset()}
 reset(o={}){Object.assign(this,{rst:0,warm:0,pw:45,rods:45,temp:265,pump:0,auto:true,scram:0,air:100,light:'normal',scopeUp:false,flick:0,shake:0,cas:{},party:null,tea:0,decoys:8,stock:14,wp:null,noise:0,quiet:false,tgt:null,
  tubes:[...Array(6)].map((_,i)=>({st:i<4?'loaded':'empty',k:0})),mis:Array(20).fill('ready'),msl:{range:0,n:1,st:'idle',k:0,keys:[0,0]}},o)}
 get cap(){const q=this.cas.engine?.5:1;return (this.scram?.22:cl(.12+this.pw/88,.12,1))*q*(this.cut?.8:1)}
 update(dt,sub){const th=Math.abs(sub.thr);
  if(this.auto&&!this.scram){this.rods=cl(12+th*84,12,96);if(this.quiet)this.rods=Math.min(this.rods,40);this.pump=this.pw>62?1:0}
  if(this.quiet)this.pump=0;
  const tg=this.scram?0:this.rods;this.pw+=cl(tg-this.pw,-dt*(this.scram?30:7),dt*5);
  const eq=175+this.pw*(this.pump?1.70:2.05);this.temp+=(eq-this.temp)*dt*.09;
  if(this.temp>335&&!this.scram&&!this.warm){this.warm=1;this.say('Reactor too hot. Speed is cut until you ease off.',1);this.voice?.('hot');this.snd.alarm()}if(this.temp<318)this.warm=0;if(this.temp>335){if(!this.cut)this.voice?.('toohot');this.cut=1}else if(this.temp<326)this.cut=0;
  if(this.temp>358&&!this.scram){this.doScram();this.say('Reactor shut itself down. Too hot.',1)}
  if(this.scram>0&&this.rst){this.rst-=dt;if(this.rst<=0){this.rst=0;this.scram=0;this.rods=20;(this.voice?.('react'),this.say('Reactor critical. Power coming back.'))}}
  if(sub.blow===1)this.air=Math.max(0,this.air-dt*4.4);else if(sub.depth<4)this.air=Math.min(100,this.air+dt*3);
  this.tea=Math.max(0,this.tea-dt);this.flick=Math.max(0,this.flick-dt);this.shake*=Math.exp(-dt*2.2);
  let heavy=0;for(const r in this.cas){const c=this.cas[r];if(c.t==='flood'){c.v=Math.min(1,c.v+dt*(.006+.00002*sub.depth));heavy+=c.v}else{c.v=Math.min(1,c.v+dt*.012);if(c.v>.5)this.burn=(this.burn||0)+dt*.5}
   if(this.party===r){c.fix+=dt/(this.tea>0?16:30)*(this.cas.crew?.6:1);if(c.fix>=1)this.fixed(r)}}
  sub.heavy=heavy;
  for(const t of this.tubes){if(t.st==='loading'){t.k+=dt*(this.cas.torpedo?0:1)*(this.rl||1)/14;if(t.k>=1){t.st='loaded';t.k=0;this.snd.thunk();this.voice?.('loaded')}}else if(t.st==='flooding'){t.k+=dt/4;if(t.k>=1){t.st='ready';t.k=0;this.snd.click();this.voice?.('flooded')}}}
  this.noise=(.08+.85*Math.pow(Math.abs(sub.u)/13.4,2)+(this.pump?.14:0))*(this.nq||1)+(sub.blow>0?.35:0)+(sub.pos.y>-30?.8:0)+(this.msl.st==='firing'?1.5:0)}
 doScram(){this.voice?.('scram');this.scram=1;this.rst=0;this.flick=1.5;this.snd.alarm()}
 restart(){if(this.scram&&!this.rst){this.rst=9;this.say('Restarting the reactor. About ten seconds.')}}
 hit(d,sub){this.shake=Math.min(1.6,this.shake+d*.07);this.flick=Math.max(this.flick,d*.08);if(d>7&&Math.random()<.35+d*.025){const R=Object.keys(ROOMN).filter(r=>!this.cas[r]);if(!R.length)return;const r=R[Math.floor(Math.random()*R.length)],Y={engine:-34,reactor:-18.4,control:-6.6,missile:26,crew:49.8,torpedo:70}[r],t=Math.random()<.68?'flood':'fire';this.cas[r]={t,v:.08,fix:0,x:(Math.random()<.5?-1:1)*({missile:.62,engine:.55,reactor:.6,torpedo:.75}[r]||.8),y:Y};this.say((t==='flood'?'Flooding in the ':'Fire in the ')+ROOMN[r].toLowerCase()+'!',1);this.voice?.(t);this.snd.alarm()}}
 fixed(r){delete this.cas[r];if(this.party===r)this.party=null;this.say(ROOMN[r]+' secure.');this.voice?.('fixed');this.snd.good()}
 load(i){const t=this.tubes[i];if(t.st==='empty'){if(!this.stock)return this.say('No torpedoes left on the racks.');if(this.tubes.some(q=>q.st==='loading'))return this.say('The rammer is busy.');this.stock--;t.st='loading';t.k=0;this.snd.thunk()}else if(t.st==='loaded'){t.st='flooding';t.k=0;this.snd.burst(700,1.6,.25)}}
}
