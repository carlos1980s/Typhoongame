// Enamel instrument faces drawn on small canvases
const $=i=>document.getElementById(i),IV='#f0ead8',INK='#10262a',EN='#7fb5a8',EN2='#4d8177',RED='#c9341f',cl=(v,a,b)=>Math.max(a,Math.min(b,v));
if(!CanvasRenderingContext2D.prototype.roundRect)CanvasRenderingContext2D.prototype.roundRect=function(x,y,w,h,r){this.moveTo(x+r,y);this.arcTo(x+w,y,x+w,y+h,r);this.arcTo(x+w,y+h,x,y+h,r);this.arcTo(x,y+h,x,y,r);this.arcTo(x,y,x+w,y,r);this.closePath()};
function fit(c){const r=Math.min(devicePixelRatio||1,2.5),w=Math.round(c.clientWidth*r),h=Math.round(c.clientHeight*r);if(c.width!==w||c.height!==h){c.width=w;c.height=h}const g=c.getContext('2d');g.setTransform(r,0,0,r,0,0);g.clearRect(0,0,c.clientWidth,c.clientHeight);return[g,c.clientWidth,c.clientHeight]}
function dial(c,val,max,step,label,txt,sub,red,mark){const[g,W]=fit(c);if(!W)return;const R=W/2,a0=2.36,sw=4.71,A=v=>a0+sw*cl(v/max,0,1.02);g.translate(R,R);
 g.fillStyle=EN2;g.beginPath();g.arc(0,0,R-1,0,7);g.fill();g.fillStyle=EN;g.beginPath();g.arc(0,0,R-2.5,0,7);g.fill();g.fillStyle=IV;g.beginPath();g.arc(0,0,R-6,0,7);g.fill();
 if(red){g.strokeStyle=RED;g.lineWidth=4;g.beginPath();g.arc(0,0,R-10,A(red),A(max));g.stroke()}
 g.strokeStyle=g.fillStyle=INK;g.textAlign='center';g.textBaseline='middle';g.font=`700 ${R*.22}px XC`;
 for(let v=0;v<=max+.01;v+=step/2){const M=Math.abs(v/step-Math.round(v/step))<.01,a=A(v);g.lineWidth=M?2:1;g.beginPath();g.moveTo(Math.cos(a)*(R-8),Math.sin(a)*(R-8));g.lineTo(Math.cos(a)*(R-(M?15:12)),Math.sin(a)*(R-(M?15:12)));g.stroke();if(M)g.fillText(Math.round(v),Math.cos(a)*(R-R*.46),Math.sin(a)*(R-R*.46))}
 if(mark!=null){const a=A(mark);g.fillStyle=RED;g.beginPath();g.moveTo(Math.cos(a)*(R-15),Math.sin(a)*(R-15));g.lineTo(Math.cos(a-.12)*(R-6),Math.sin(a-.12)*(R-6));g.lineTo(Math.cos(a+.12)*(R-6),Math.sin(a+.12)*(R-6));g.fill()}
 g.fillStyle=INK;g.font=`700 ${R*.21}px XC`;g.fillText(label,0,R*.80);g.font=`800 ${R*.40}px XC`;g.fillText(txt,0,R*.52);
 const a=A(val);g.save();g.rotate(a);g.fillStyle=RED;g.beginPath();g.moveTo(-R*.16,-3);g.lineTo(R-13,-.8);g.lineTo(R-13,.8);g.lineTo(-R*.16,3);g.fill();g.restore();g.fillStyle=INK;g.beginPath();g.arc(0,0,4.5,0,7);g.fill()}
export const STOPS=[[1,'Full'],[.66,'Half'],[.33,'Slow'],[0,'Stop'],[-.6,'Astern']];
export const telY=(v,h)=>{const y0=16,y1=h-16;return v>=0?y0+(1-v)*(y1-y0)*.75:y0+(y1-y0)*(.75+.25*(-v/.6))};
export const telV=(y,h)=>{const y0=16,y1=h-16,k=(y-y0)/(y1-y0);let v=k<=.75?1-k/.75:-(k-.75)/.25*.6;v=cl(v,-.6,1);for(const[s]of STOPS)if(Math.abs(v-s)<.06)v=s;return v};
export function drawTel(v){const[g,W,H]=fit($('tel'));if(!W)return;g.fillStyle=EN2;g.beginPath();g.roundRect(0,0,W,H,10);g.fill();g.fillStyle=EN;g.beginPath();g.roundRect(1.5,1.5,W-3,H-3,9);g.fill();g.fillStyle=IV;g.beginPath();g.roundRect(5,5,W-10,H-10,6);g.fill();
 g.textBaseline='middle';g.textAlign='left';g.font='700 17px XC';for(const[s,n]of STOPS){const y=telY(s,H);g.fillStyle=s===0?RED:INK;g.fillText(n,12,y+1);g.fillRect(W-31,y-1,8,2)}
 g.fillStyle='#2d4a4c';g.fillRect(W-20,12,5,H-24);const y=telY(v,H);g.fillStyle='#0004';g.beginPath();g.arc(W-17.5,y+3,12,0,7);g.fill();g.fillStyle=RED;g.beginPath();g.arc(W-17.5,y,12,0,7);g.fill();g.fillStyle='#fff6';g.beginPath();g.arc(W-21,y-4,4,0,7);g.fill()}
export function drawDials(s,ground){dial($('dd'),s.depth,500,100,'metres',Math.round(s.depth)+'','',400,s.ballT?0:Math.max(0,-3.6-s.hold));dial($('ds'),Math.abs(s.knots),30,10,'knots',Math.abs(s.knots).toFixed(0),'')}
export function drawComp(h,mk){const[g,W,H]=fit($('comp'));if(!W)return;const d=((h*180/Math.PI)%360+360)%360,px=W/90;g.fillStyle='#0b2a2ea8';g.beginPath();g.roundRect(0,0,W,H,6);g.fill();g.save();g.beginPath();g.rect(4,0,W-8,H);g.clip();g.textAlign='center';g.textBaseline='middle';
 for(let a=Math.ceil((d-50)/5)*5;a<=d+50;a+=5){const x=W/2+(a-d)*px,q=((a%360)+360)%360,M=q%15===0;g.fillStyle=IV;g.fillRect(x-.75,H-(M?9:5),1.5,M?9:5);if(q%45===0){g.font='800 19px XC';g.fillText({0:'N',45:'NE',90:'E',135:'SE',180:'S',225:'SW',270:'W',315:'NW'}[q],x,H/2-4)}else if(q%15===0){g.font='700 14px XC';g.fillText(q,x,H/2-4)}}
 if(mk!=null){let m=((mk-h)*180/Math.PI%360+540)%360-180;const x=W/2+cl(m*px,-W/2+10,W/2-10);g.fillStyle='#ff6a4d';g.beginPath();g.moveTo(x,H-1);g.lineTo(x-7,H-13);g.lineTo(x+7,H-13);g.fill()}
 g.restore();g.fillStyle=RED;g.fillRect(W/2-1,0,2,9)}
export function drawSonar(s,G,con,t,ping,range){const[g,W]=fit($('son'));if(!W)return;const R=W/2;g.translate(R,R);g.fillStyle=EN2;g.beginPath();g.arc(0,0,R-1,0,7);g.fill();g.fillStyle=EN;g.beginPath();g.arc(0,0,R-2.5,0,7);g.fill();g.save();g.beginPath();g.arc(0,0,R-6,0,7);g.fillStyle='#07211f';g.fill();g.clip();const k=(R-6)/range;
 for(const c of G){if(c.v<=0)continue;g.fillStyle=c.v>.66?'#e0583e':c.v>.33?'#c08a4c':'#2f7a68';g.globalAlpha=.85;g.beginPath();g.arc(0,0,c.r1*k,c.a0,c.a1);g.arc(0,0,c.r0*k,c.a1,c.a0,true);g.fill()}g.globalAlpha=1;
 g.strokeStyle='#7fb5a855';g.lineWidth=1;for(const q of[.33,.66]){g.beginPath();g.arc(0,0,(R-6)*q,0,7);g.stroke()}
 const a=t*1.6%6.283;const gr=g.createConicGradient?g.createConicGradient(a-1.1,0,0):null;if(gr){gr.addColorStop(0,'#8ff0d000');gr.addColorStop(.175,'#8ff0d066');gr.addColorStop(.176,'#8ff0d000');g.fillStyle=gr;g.fillRect(-R,-R,W,W)}
 if(ping>0){g.strokeStyle='#d8fff2';g.lineWidth=2;g.beginPath();g.arc(0,0,ping*k,0,7);g.stroke()}
 for(const c of con){const dx=c.x-s.pos.x,dz=c.z-s.pos.z,b=Math.atan2(dx,-dz)-s.head,d=Math.min(Math.hypot(dx,dz)*k,R-12),x=Math.sin(b)*d,y=-Math.cos(b)*d;g.fillStyle=c.c;g.beginPath();if(c.s){g.moveTo(x,y-6);g.lineTo(x+5,y+4);g.lineTo(x-5,y+4)}else g.arc(x,y,4.5,0,7);g.fill()}
 g.fillStyle=IV;g.beginPath();g.ellipse(0,0,2.6,Math.max(6,87*k),0,0,7);g.fill();g.restore()}
