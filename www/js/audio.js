// Every sound is synthesised, so there are no audio files to license
export class Sound{
 constructor(){this.on=true}
 start(){if(this.c){this.c.resume?.();return}const C=window.AudioContext||window.webkitAudioContext;if(!C)return;const c=this.c=new C(),g=(v,to)=>{const n=c.createGain();n.gain.value=v;n.connect(to);return n};
  this.out=g(.9,c.destination);this.out.gain.value=this.on?.9:0;
  const len=c.sampleRate*3,b=this.nb=c.createBuffer(1,len,c.sampleRate),d=b.getChannelData(0);let l=0;for(let i=0;i<len;i++){l=(l+.04*(Math.random()*2-1))/1.02;d[i]=l*5}
  const loop=(type,f,q,v)=>{const s=c.createBufferSource();s.buffer=b;s.loop=true;const F=c.createBiquadFilter();F.type=type;F.frequency.value=f;F.Q.value=q;const G=g(v,this.out);s.connect(F).connect(G);s.start();return{F,G}};
  this.sea=loop('bandpass',500,.4,0);this.deep=loop('lowpass',150,1,0);this.flow=loop('bandpass',260,.7,0);this.blowN=loop('highpass',900,.3,0);
  this.eng=[38,57,76].map((f,i)=>{const o=c.createOscillator();o.type=i?'sine':'triangle';o.frequency.value=f;const G=g(0,this.out);o.connect(G);o.start();return{o,G,f}});
  const r=this.rev=c.createConvolver(),ib=c.createBuffer(2,c.sampleRate*3.5,c.sampleRate);for(let k=0;k<2;k++){const x=ib.getChannelData(k);for(let i=0;i<x.length;i++)x[i]=(Math.random()*2-1)*Math.pow(1-i/x.length,2.6)}r.buffer=ib;const rg=g(.55,this.out);r.connect(rg)}
 set(v){this.on=v;if(this.c)this.out.gain.setTargetAtTime(v?.9:0,this.c.currentTime,.05)}
 frame(u,under,blow){if(!this.c)return;const t=this.c.currentTime,s=(p,v)=>p.setTargetAtTime(v,t,.25);u=Math.abs(u);s(this.sea.G.gain,under?0:.16);s(this.deep.G.gain,under?.42:.05);s(this.flow.G.gain,(under?.2:.28)*u);s(this.blowN.G.gain,blow*.22);this.eng.forEach((e,i)=>{s(e.o.frequency,e.f*(.75+.6*u));s(e.G.gain,(.03+.075*u)/(i+1))})}
 tone(f,f2,dur,v,type='sine',wet=1,delay=0){if(!this.c)return;const c=this.c,t=c.currentTime+delay,o=c.createOscillator(),g=c.createGain();o.type=type;o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(f2,t+dur);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.012);g.gain.exponentialRampToValueAtTime(.0005,t+dur);o.connect(g);if(wet)g.connect(this.rev);g.connect(this.out);o.start(t);o.stop(t+dur+.05)}
 burst(freq,dur,v,type='lowpass'){if(!this.c)return;const c=this.c,t=c.currentTime,s=c.createBufferSource(),f=c.createBiquadFilter(),g=c.createGain();s.buffer=this.nb;f.type=type;f.frequency.value=freq;g.gain.setValueAtTime(v,t);g.gain.exponentialRampToValueAtTime(.001,t+dur);s.connect(f).connect(g);g.connect(this.rev);g.connect(this.out);s.loop=true;s.start(t,Math.random()*2);s.stop(t+dur)}
 ping(){this.tone(1180,1120,1.3,.24)} echo(d){this.tone(1150,1090,.8,Math.max(.02,.12-d/9000),'sine',1,Math.min(2.5,d/500))}
 enemy(){this.tone(2300,2260,.5,.05)} creak(){const f=90+Math.random()*120;this.tone(f,f*(.6+Math.random()*.9),.5+Math.random(),.09,'sawtooth')}
 boom(v=1){this.burst(120,2.8,1.6*v);this.burst(700,.5,.5*v);this.tone(58,26,1.6,.6*v,'triangle')} splash(v=.4){this.burst(1100,1.6,.5*v,'highpass')} rocket(){this.burst(420,9,1.5);this.burst(1400,6,.5,'bandpass')} thunk(){this.burst(300,.5,.8);this.tone(120,60,.3,.25,'triangle')} step(){this.burst(260,.12,.14)}
 hit(){this.burst(180,1.4,1.2);this.tone(70,34,.9,.5,'triangle')} crack(){this.burst(1900,.35,.55,'bandpass');this.burst(260,1.1,.8)}
 click(){this.tone(620,420,.05,.06,'triangle',0)} alarm(){this.tone(520,520,.22,.09,'square',0);this.tone(410,410,.22,.09,'square',0,.24)} good(){this.tone(523,523,.5,.09);this.tone(784,784,.8,.09,'sine',1,.14)}}
