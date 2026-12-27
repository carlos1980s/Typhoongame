# Original sound effects, synthesised offline in layers with a steel-hull reverb
import numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
sr=32000;R=np.random.default_rng(4);O='/home/claude/typhoongame/www/audio/fx_'
T=lambda d:np.arange(int(sr*d))/sr
N=lambda d:R.standard_normal(int(sr*d))
def bp(x,a,b,o=2):return sosfilt(butter(o,[a,b],'band',fs=sr,output='sos'),x)
def lp(x,a,o=2):return sosfilt(butter(o,a,'low',fs=sr,output='sos'),x)
def hp(x,a,o=2):return sosfilt(butter(o,a,'high',fs=sr,output='sos'),x)
def steel(d=2.2,br=1.):
    t=T(d);x=N(d)*np.exp(-t*3.2/d*1.6)*.5
    for f in(61,97,143,211,302,418,577,790,1130):x+=np.sin(2*np.pi*f*t+R.random()*6)*np.exp(-t*(1.4+f/420)/br)*.55
    x[0]=6;return x/np.sqrt((x**2).sum())
IR=steel();SEA=lp(N(3)*np.exp(-T(3)*1.7),900);SEA/=np.sqrt((SEA**2).sum())
def rv(x,ir=IR,w=.5,tail=1.6):y=np.concatenate([x,np.zeros(int(sr*tail))]);z=fftconvolve(y,ir)[:len(y)];return y+z*w*np.abs(y).max()/max(1e-6,np.abs(z).max())
def out(n,x,k='56k'):
    x=np.tanh(x/np.abs(x).max()*1.7);x*=np.minimum(1,np.arange(len(x))[::-1]/(sr*.15));x=x/np.abs(x).max()*.9;sf.write('/tmp/s.wav',x.astype(np.float32),sr);subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/s.wav','-ac','1','-b:a',k,O+n+'.mp3'],check=True)
def sweep(f0,f1,d,c=3):t=T(d);f=f1+(f0-f1)*np.exp(-t*c);return np.sin(2*np.pi*np.cumsum(f)/sr)
# explosion under water: crack, body, bubble pulses, long rumble
t=T(4.2);x=hp(N(4.2),900)*np.exp(-t*46)*1.1+lp(N(4.2),420)*np.exp(-t*3.4)*2.6+lp(N(4.2),95)*np.exp(-t*1.1)*5+sweep(92,24,4.2,2.6)*np.exp(-t*1.5)*1.5
for q,(a,b) in enumerate(((.52,.7),(.96,.42),(1.33,.25))):m=np.clip((t-a)/.03,0,1);x+=lp(N(4.2),240)*m*np.exp(-np.maximum(0,t-a)*6)*b*2.2
out('boom',rv(x,SEA,.7))
# hull groans
for q in range(3):
    d=2.6+q*.5;t=T(d);f=[74,58,112][q]*(1+.22*np.sin(t*[2.1,1.3,2.9][q])+.10*np.cumsum(N(d))/sr**.5);st=np.sin(2*np.pi*np.cumsum(f)/sr);st=np.sign(st)*np.abs(st)**.35*(.6+.4*np.sin(t*[41,29,57][q]))
    e=np.sin(np.pi*np.clip(t/d,0,1))**1.4;x=(bp(st,90,1500)+.4*bp(N(d),200,900)*np.abs(st))*e;out(f'groan{q}',rv(x,IR,1.1,2))
# klaxon
t=T(2.4);f=np.where((t%1.2)<.78,1,0)*1.;f=lp(f,18);car=310+95*np.minimum(1,(t%1.2)*6);p=2*np.pi*np.cumsum(car)/sr;x=(np.sign(np.sin(p))*.5+np.sin(2*p)*.3+np.sin(3.02*p)*.25)*f;out('klaxon',rv(bp(x,260,3200),IR,.45,1.2))
# hatch / latch, torpedo tube, water jet loop, splash, hit
x=np.zeros(int(sr*1.1))
for a,k in((0,1),(.13,.5),(.44,.9)):
    i=int(a*sr);u=T(.5);h=sum(np.sin(2*np.pi*f*u+R.random()*6)*np.exp(-u*g)*w for f,g,w in((93,14,1),(188,20,.8),(407,26,.6),(912,40,.4),(1740,60,.25)))+hp(N(.5),1500)*np.exp(-u*120)*.8;x[i:i+len(u)]+=h[:len(x)-i]*k
out('hatch',rv(x,IR,.6))
t=T(2.6);x=lp(N(2.6),500)*np.exp(-t*2.4)*2+bp(N(2.6),700,3400)*np.exp(-((t-.25)/.35)**2)+sweep(160,48,2.6,2)*np.exp(-t*2.6);out('tube',rv(x,IR,.5))
t=T(4);x=bp(N(4),500,6500)*(.8+.2*lp(N(4),6)*30)+lp(N(4),260)*1.3;c=int(sr*.5);w=np.linspace(0,1,c);x=np.concatenate([x[c:-c],x[-c:]*(1-w)+x[:c]*w]);x=x/np.abs(x).max()*.8;sf.write('/tmp/s.wav',x.astype(np.float32),sr);subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/s.wav','-ac','1','-b:a','48k',O+'jet.mp3'])
t=T(2.8);x=hp(N(2.8),600)*np.exp(-t*2.2)*np.minimum(1,t*30)+lp(N(2.8),300)*np.exp(-t*4)*1.6;x+=sum(np.where(t>a,hp(N(2.8),1800)*np.exp(-np.maximum(0,t-a)*18),0)*.35 for a in R.random(14)*1.8);out('splash',x)
t=T(2);x=lp(N(2),700)*np.exp(-t*9)*2+sum(np.sin(2*np.pi*f*t)*np.exp(-t*g)*w for f,g,w in((47,3,1.2),(83,4,1),(171,6,.7),(333,7,.5),(610,10,.3)));out('hit',rv(x,IR,1,2))
t=T(9);x=lp(N(9),180)*3+bp(N(9),200,1400)*(1+.5*lp(N(9),14)*22)+bp(N(9),1500,5000)*.35;out('rocket',x*np.minimum(1,t*9)*np.exp(-t*.28),'48k')
t=T(1.8);x=sum(np.where(t>a,bp(N(1.8),700,4200)*np.exp(-np.maximum(0,t-a)*q),0)*w for a,q,w in((0,40,1.4),(.09,60,.8),(.22,30,1),(.5,25,.5)))+lp(N(1.8),160)*np.exp(-t*3)*3;out('ice',rv(x,SEA,.4,1))
