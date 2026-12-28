import bpy,json,math,os,sys,random
import numpy as np,cv2
from mathutils import Vector,Matrix
S_='/home/claude/src/';MH=S_+'makehuman/makehuman/data/';MP=S_+'mpfb2/src/mpfb/data/';HERE=os.path.dirname(os.path.abspath(__file__));OUT=HERE+'/../out';nb=13380
V=[];UV=[];F={};g_=None
for l in open(MH+'3dobjs/base.obj'):
    p=l.split()
    if not p:continue
    if p[0]=='v':V.append([float(q) for q in p[1:4]])
    elif p[0]=='vt':UV.append([float(q) for q in p[1:3]])
    elif p[0]=='g':g_=l[2:].strip();F.setdefault(g_,[])
    elif p[0]=='f':F[g_].append([tuple(int(q or 1)-1 for q in c.split('/')[:2]) for c in p[1:]])
V=np.array(V);UV=np.array(UV);BF=F['body']
def tg(n):
    d=np.zeros_like(V)
    for l in open(MH+'targets/'+n+'.target'):
        if l[0]!='#' and l.strip():a=l.split();d[int(a[0])]=[float(q) for q in a[1:4]]
    return d
W=json.load(open(MP+'rigs/standard/weights.game_engine.json'))['weights'];RB=json.load(open(MP+'rigs/standard/rig.game_engine.json'));RB=RB.get('bones',RB)
bone_ix={b:i for i,b in enumerate(RB)};WM=np.zeros((len(V),len(RB)))
for b_,q in W.items():
    for i,w in q:
        if i<len(V):WM[i,bone_ix[b_]]=w
tri=[];[tri.extend([(f[0][0],f[k][0],f[k+1][0]) for k in range(1,len(f)-1)]) for f in BF];tri=np.array(tri)
E=np.array(sorted({tuple(sorted((f[i][0],f[(i+1)%len(f)][0]))) for f in BF for i in range(len(f))}));deg=np.zeros(len(V));np.add.at(deg,E[:,0],1);np.add.at(deg,E[:,1],1)
def norms(p):
    n=np.zeros_like(p);c=np.cross(p[tri[:,1]]-p[tri[:,0]],p[tri[:,2]]-p[tri[:,0]])
    for k in range(3):np.add.at(n,tri[:,k],c)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def smooth(p,mask,it,lam=.6):
    p=p.copy()
    for _ in range(it):s=np.zeros_like(p);np.add.at(s,E[:,0],p[E[:,1]]);np.add.at(s,E[:,1],p[E[:,0]]);p+=(s/np.maximum(deg,1)[:,None]-p)*(lam*mask)[:,None]
    return p
def body(M):
    v=V.copy();a=M['age']
    for k,w in(('young',1-a),('old',a)):
        if w<=0:continue
        v+=w*tg(f'macrodetails/caucasian-male-{k}')
        for mu,wm in(('averagemuscle',1-M['mus']),('maxmuscle',M['mus'])):
            for wt,ww in(('averageweight',1-M['wt']),('maxweight',M['wt'])):v+=w*wm*ww*tg(f'macrodetails/universal-male-{k}-{mu}-{wt}')
    for n,w in M['t']:v+=w*tg(n)
    v*=.1*M['h'];cube=lambda n:v[sorted({i for f in F['joint-'+n] for i,_ in f})].mean(0);v[:,1]-=cube('ground')[1];return v,cube
def garment(P,cube):
    """loose shell round the body and the faces the coverall is cut from"""
    neck,pel,ank,knee=cube('neck'),cube('pelvis'),cube('l-ankle'),cube('l-knee');by=pel[1]+.10;y,x,z=P[:,1],P[:,0],P[:,2]
    cl=np.ones(len(P));cl[nb:]=0;s=smooth(P,cl*np.clip((y-ank[1])/.05,0,1),30);n=norms(s);off=np.full(len(P),.026);leg=np.clip((pel[1]-.10-y)/.20,0,1);off+=leg*.012+.016*np.clip((knee[1]+.05-y)/.30,0,1);arm=np.clip((np.abs(x)-.24)/.05,0,1)*(y>pel[1]);off=off*(1-arm)+.024*arm
    for sd in('l','r'):d=np.linalg.norm(P-cube(sd+'-hand'),axis=1);off*=1-.45*np.exp(-(d/.06)**2)
    off*=1-.70*np.exp(-((y-by)/.022)**4)*(np.abs(x)<.25);off*=1-.55*np.clip((y-(neck[1]-.045))/.05,0,1)
    sh=s+n*off[:,None];sh[:nb]=smooth(sh,cl,2)[:nb];Fs=[]
    ax={sd:(cube(sd+'-hand')-cube(sd+'-elbow')) for sd in('l','r')}
    for f in BF:
        c=P[[i for i,_ in f]].mean(0);sd='l' if c[0]>0 else 'r';w=cube(sd+'-hand');a=ax[sd]/np.linalg.norm(ax[sd])
        if abs(c[0])>.25 and (c-w)@a>-.018:continue
        vee=neck[1]-.012-.088*max(0,min(1,(c[2]-neck[2]-.035)/.045))*max(0,1-abs(c[0])/.050)
        if c[1]>vee and abs(c[0])<.13:continue
        if c[1]<ank[1]+.006:continue
        Fs.append(f)
    ids=np.array(sorted({i for f in Fs for i,_ in f}));return dict(sh=sh,F=Fs,ids=ids,by=by)
