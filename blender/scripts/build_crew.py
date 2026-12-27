"""Four sailors built from the CC0 MakeHuman base mesh: real anatomy, own coveralls, boots and caps, full skeleton."""
import bpy,bmesh,json,math,os,sys,random
import numpy as np,cv2
from mathutils import Vector,Matrix
S='/home/claude/src/';MH=S+'makehuman/makehuman/data/';MP=S+'mpfb2/src/mpfb/data/'
HERE=os.path.dirname(os.path.abspath(__file__));OUT=HERE+'/../out'
V=[];UV=[];F={};J={};g=None
for l in open(MH+'3dobjs/base.obj'):
    p=l.split()
    if not p:continue
    if p[0]=='v':V.append([float(q) for q in p[1:4]])
    elif p[0]=='vt':UV.append([float(q) for q in p[1:3]])
    elif p[0]=='g':g=l[2:].strip();F.setdefault(g,[])
    elif p[0]=='f':F[g].append([tuple(int(q or 1)-1 for q in c.split('/')[:2]) for c in p[1:]])
V=np.array(V);UV=np.array(UV)
def tg(n):
    d=np.zeros_like(V)
    for l in open(MH+'targets/'+n+'.target'):
        if l[0]!='#' and l.strip():a=l.split();d[int(a[0])]=[float(q) for q in a[1:4]]
    return d
W=json.load(open(MP+'rigs/standard/weights.game_engine.json'))['weights'];RB=json.load(open(MP+'rigs/standard/rig.game_engine.json'));RB=RB.get('bones',RB)
bone_ix={b:i for i,b in enumerate(RB)};WM=np.zeros((len(V),len(RB)))
for b,q in W.items():
    for i,w in q:
        if i<len(V):WM[i,bone_ix[b]]=w
def msk(n):
    m=cv2.imread(MP+f'textures/mpfb_{n}.jpg',0);return cv2.resize(m,(1024,1024)).astype(np.float32)/255
MASK={k:msk(k) for k in('lips','eyelids','ears','face','fingernails')}
MEN=[dict(n='A',age=.25,mus=.22,wt=.35,skin=(196,142,116),hair=(48,34,26),beard=.35,cap='pilotka',t=[('nose/nose-hump-incr',.6),('chin/chin-width-incr',.7),('head/head-square',.6),('mouth/mouth-angles-up',.45)],h=1.0,suit=(.062,.170,.355)),
 dict(n='B',age=.75,mus=.2,wt=.55,skin=(188,128,104),hair=(96,90,86),beard=.7,cap='pilotka',t=[('nose/nose-scale-horiz-incr',.6),('head/head-rectangular',.6),('chin/chin-prominent-incr',.4),('mouth/mouth-angles-up',.25)],h=1.02,suit=(.052,.135,.285)),
 dict(n='C',age=0,mus=.15,wt=.2,skin=(214,164,140),hair=(122,82,46),beard=.10,cap='headset',t=[('nose/nose-point-up',.6),('head/head-oval',.8),('chin/chin-triangle',.4),('mouth/mouth-angles-up',.5)],h=.97,suit=(.062,.170,.355)),
 dict(n='D',age=.4,mus=.35,wt=.45,skin=(176,120,92),hair=(26,22,20),beard=.6,cap='none',t=[('nose/nose-hump-incr',.3),('nose/nose-scale-depth-incr',.5),('head/head-round',.6),('mouth/mouth-angles-up',.45)],h=1.0,suit=(.070,.180,.345))]
BF=F['body'];adj=None
def build(M):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;random.seed(M['n']);rng=np.random.default_rng(ord(M['n']))
    v=V.copy();a=M['age']
    for k,w in(('young',1-a),('old',a)):
        if w<=0:continue
        v+=w*tg(f'macrodetails/caucasian-male-{k}')
        for mu,wm in(('averagemuscle',1-M['mus']),('maxmuscle',M['mus'])):
            for wt,ww in(('averageweight',1-M['wt']),('maxweight',M['wt'])):v+=w*wm*ww*tg(f'macrodetails/universal-male-{k}-{mu}-{wt}')
    for n,w in M['t']:v+=w*tg(n)
    v*=.1*M['h']
    cube=lambda n:v[sorted({i for f in F['joint-'+n if not n.startswith('joint') else n] for i,_ in f})].mean(0)
    v[:,1]-=cube('ground')[1];cube_=cube
    P=v                                                # y up, +z front, metres
    neck=cube('neck');head=cube('head');hd2=cube('head-2');wrl,wrr=cube('l-hand'),cube('r-hand');ank=cube('l-ankle');knee=cube('l-knee');pel=cube('pelvis')
    nb=13380;B=lambda b:WM[:,bone_ix[b]]
    hw=sum(B(b) for b in RB if any(b.startswith(q) for q in('hand','thumb','index','middle','ring','pinky')))
    headw=B('head')+B('neck_01')*.6
    # vertex normals and adjacency on the body
    tri=[];[tri.extend([(f[0][0],f[k][0],f[k+1][0]) for k in range(1,len(f)-1)]) for f in BF];tri=np.array(tri)
    def norms(p):
        n=np.zeros_like(p);c=np.cross(p[tri[:,1]]-p[tri[:,0]],p[tri[:,2]]-p[tri[:,0]])
        for k in range(3):np.add.at(n,tri[:,k],c)
        return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    E=np.array(sorted({tuple(sorted((f[i][0],f[(i+1)%len(f)][0]))) for f in BF for i in range(len(f))}));deg=np.zeros(len(P));np.add.at(deg,E[:,0],1);np.add.at(deg,E[:,1],1)
    def smooth(p,mask,it,lam=.6):
        p=p.copy()
        for _ in range(it):
            s=np.zeros_like(p);np.add.at(s,E[:,0],p[E[:,1]]);np.add.at(s,E[:,1],p[E[:,0]]);p+=(s/np.maximum(deg,1)[:,None]-p)*(lam*mask)[:,None]
        return p
    foot=np.clip((ank[1]+.10-P[:,1])/.03,0,1);foot[nb:]=0
    # ---- cloth shell
    cl=np.ones(len(P));cl[nb:]=0
    s=smooth(P,cl*np.clip((P[:,1]-ank[1])/.05,0,1),38);s=smooth(s,foot,26,.7);n=norms(s)
    y,x,z=P[:,1],P[:,0],P[:,2]
    off=.0235+.007*np.exp(-((y-pel[1])/.22)**2)+.004*np.exp(-((y-knee[1])/.12)**2)
    def crease(c,ax,amp,fr,r):
        d=np.linalg.norm(P-c,axis=1);t=(P-c)@ax;return amp*1.15*np.sin(t*fr*.62+1.5*np.sin(x*22+z*19))*np.exp(-(d/r)**2)
    up=np.array([0,1,0.])
    for sd in('l','r'):
        for jn,amp,fr,r in(('elbow',.0085,150,.085),('knee',.0095,120,.11),('ankle',.0085,170,.10),('shoulder',.0075,100,.11),('hand',.0060,190,.07),('upper-leg',.0085,95,.12)):
            c=cube(f'{sd}-{jn}');nx={'elbow':'hand','hand':'elbow','shoulder':'elbow','knee':'ankle','ankle':'knee','upper-leg':'knee'}[jn];ax=cube(f'{sd}-{nx}')-c;ax/=np.linalg.norm(ax);off+=crease(c,ax,amp,fr,r)
    off+=.0045*np.sin(y*46+2*np.sin(x*14))*np.exp(-((y-pel[1]-.16)/.10)**2)+.0015*np.sin(x*31+y*24+2*np.sin(z*18))
    belt=np.exp(-((y-(pel[1]+.10))/.02)**8);off=off*(1-belt*.75)
    sh=s+n*off[:,None]
    boot=s+n*(.011)*np.ones((len(P),1));boot[:,1]=np.maximum(boot[:,1],.018)
    # ---- mesh pieces
    vs=[];vb=[];fs=[];fu=[];fm=[]
    def piece(p,faces,mat,wsrc):
        ix={}
        for f in faces:
            r=[]
            for i,t in f:
                if i not in ix:ix[i]=len(vs);vs.append(p[i]);vb.append(wsrc[i])
                r.append(ix[i])
            fs.append(r);fu.append([UV[t] for _,t in f]);fm.append(mat)
        return ix
    armh=np.maximum(0,hw);cen=lambda f:P[[i for i,_ in f]].mean(0)
    dL=(wrl-cube('l-elbow'));dL/=np.linalg.norm(dL);dR=(wrr-cube('r-elbow'));dR/=np.linalg.norm(dR)
    isHand=lambda c:(c-wrl)@dL>-.012 if c[0]>.25 else (c-wrr)@dR>-.012 if c[0]<-.25 else False
    collar=neck[1]+.012
    skinF,suitF,bootF=[],[],[]
    for f in BF:
        c=cen(f);h=isHand(c)
        ncut=collar-.055*max(0,min(1,(c[2]-neck[2])/.09))
        if h or (c[1]>ncut-.03 and abs(c[0])<.095):skinF.append(f)
        if not h and not(c[1]>ncut and abs(c[0])<.13):suitF.append(f) if c[1]>ank[1]+.012 else None
    piece(P,skinF,0,WM);n0=len(vs);piece(sh,suitF,1,WM);n1=len(vs)
    for sd,f_ in(('l','helper-l-eye'),('r','helper-r-eye')):              # eyeballs with a painted iris
        ids=sorted({i for f in F[f_] for i,_ in f});c=P[ids].mean(0);R=np.linalg.norm(P[ids]-c,axis=1).max()*.985;b0=len(vs);N,K=16,12
        for i in range(K+1):
            t=math.pi*i/K
            for j in range(N+1):q=2*math.pi*j/N;vs.append(c+R*np.array([math.sin(t)*math.cos(q),math.sin(t)*math.sin(q),math.cos(t)]));w=np.zeros(len(RB));w[bone_ix['head']]=1;vb.append(w)
        for i in range(K):
            for j in range(N):
                a_=b0+i*(N+1)+j;r=[a_,a_+N+1,a_+N+2,a_+1];fs.append(r);fm.append(3)
                fu.append([(.5+.5*(qi/K)*math.cos(2*math.pi*qj/N),.5+.5*(qi/K)*math.sin(2*math.pi*qj/N)) for qi,qj in((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
    HW=np.zeros(len(RB));HW[bone_ix['head']]=1
    def loft(rings,mat,w,close=True,cap=False,uvs=8):
        b0=len(vs);n=len(rings[0])
        for r in rings:
            for p in r:vs.append(np.array(p));vb.append(w if not callable(w) else w(np.array(p)))
        for i in range(len(rings)-1):
            for j in range(n if close else n-1):k=(j+1)%n;fs.append([b0+i*n+j,b0+i*n+k,b0+(i+1)*n+k,b0+(i+1)*n+j]);fm.append(mat);fu.append([(j/n*uvs,i),(k/n*uvs if k else uvs,i),(k/n*uvs if k else uvs,i+1),(j/n*uvs,i+1)])
        if cap:fs.append([b0+(len(rings)-1)*n+j for j in range(n)]);fm.append(mat);fu.append([(vs[q][0]*4,vs[q][2]*4) for q in fs[-1]])
    # nearest-surface weights for add-ons
    from mathutils.kdtree import KDTree
    kd=KDTree(nb);[kd.insert(P[i],i) for i in range(nb)];kd.balance();near=lambda p:WM[kd.find(p)[1]]
    for sd,sg in(('l',1),('r',-1)):                       # boots: a last fitted round the foot, with a proper sole
        A0=cube(f'{sd}-ankle');T1=cube(f'{sd}-toe-2-4');ax_=T1-A0;ax_[1]=0;ax_/=np.linalg.norm(ax_);sx_=np.array([ax_[2],0,-ax_[0]]);ids=[i for i in range(nb) if P[i,1]<ank[1]+.05 and P[i,0]*sg>0 and P[i,1]<.16];q=P[ids]-A0;fz=q@ax_;fx_=q@sx_;fy=P[ids][:,1];z0,z1=fz.min()-.010,fz.max()+.012;NS=15
        def sec(t,gr=0,lo=None,hi=None):
            zz=z0+(z1-z0)*t;k=np.abs(fz-zz)<.022;e_=math.sqrt(max(0,1-(2*max(t,0)-1)**6)) if 0<t<1 else 0
            mx,mn=(fx_[k].max(),fx_[k].min()) if k.any() else (.03,-.03);tp=fy[k].max() if k.any() else .05;return zz,mx,mn,tp
        rings=[];sol=[];soh=[]
        ts=[.0,.03,.09,.17,.27,.38,.49,.60,.70,.79,.87,.93,.97,1.0];cc=[sec(max(.05,min(.95,t))) for t in ts];zs=[z0+(z1-z0)*t for t in ts]
        for i,(t,(_,mx,mn,tp)) in enumerate(zip(ts,cc)):
            nbk=cc[max(0,i-1):i+2];mx=np.mean([w_[1] for w_ in nbk]);mn=np.mean([w_[2] for w_ in nbk]);tp=min(np.mean([w_[3] for w_ in nbk]),.115) if t<.45 else max(.055,np.mean([w_[3] for w_ in nbk]));rd=math.sqrt(max(.02,1-abs(2*t-1)**5));c_=(mx+mn)/2;hw_=((mx-mn)/2+.007)*(.55+.45*rd);tp_=.030+(tp-.030+.012)*(.62+.38*rd)
            rings.append([tuple(A0*np.array([1,0,1])+ax_*zs[i]+sx_*(c_+hw_*math.copysign(abs(math.cos(b_))**.75,math.cos(b_)))+np.array([0,.022+(tp_-.022)*max(0,math.sin(b_))**.8 if math.sin(b_)>0 else .022,0])) for b_ in np.linspace(0,2*math.pi,20,endpoint=False)])
            for lst,yy in((sol,0.0),(soh,.026)):lst.append((c_,hw_+.004,zs[i]))
        loft(rings,2,near,cap=True);loft([rings[0],[tuple(np.mean(rings[0],0)+(np.array(p_)-np.mean(rings[0],0))*.05) for p_ in rings[0]]],2,near)
        ol=[A0*np.array([1,0,1])+ax_*z_+sx_*(c_+h_) for c_,h_,z_ in sol]+[A0*np.array([1,0,1])+ax_*z_+sx_*(c_-h_) for c_,h_,z_ in sol[::-1]];loft([[tuple(p_+np.array([0,.0,0])) for p_ in ol],[tuple(p_+np.array([0,.026,0])) for p_ in ol]],10,near,cap=True)
        sh_=[i for i in range(nb) if ank[1]-.01<P[i,1]<ank[1]+.13 and P[i,0]*sg>0];cr=[]
        for yy in(ank[1]-.02,ank[1]+.03,ank[1]+.07):
            k=[i for i in sh_ if abs(P[i,1]-max(yy,ank[1]+.012))<.02];c_=P[k].mean(0);rr_=np.percentile(np.linalg.norm((P[k]-c_)[:,[0,2]],axis=1),70)+.012;cr.append([(c_[0]+math.sin(b_)*rr_,yy,c_[2]+math.cos(b_)*rr_) for b_ in np.linspace(0,2*math.pi,20,endpoint=False)])
        loft(cr,2,near)
    # belt, collar, cuffs follow the shell by slicing it
    def ringat(yy,scale,cx=0,cz=None,xm=.24,n=40):
        ids=[i for i in range(nb) if abs(P[i,1]-yy)<.016 and abs(P[i,0])<xm];q=sh[ids];c=q.mean(0);out=[]
        for j in range(n):
            a_=2*math.pi*j/n;d=np.array([math.sin(a_),math.cos(a_)]);t=((q[:,[0,2]]-c[[0,2]])@d).max();out.append((c[0]+d[0]*t*scale,yy,c[2]+d[1]*t*scale))
        return out
    by=pel[1]+.10;loft([ringat(by+dy,sc_) for dy,sc_ in((-.021,1.0),(-.021,1.035),(.021,1.035),(.021,1.0))],4,near)
    bz=max(p[2] for p in ringat(by,1.035));loft([[(x_,by+y_,bz+z_) for x_,y_ in((-.026,-.022),(.026,-.022),(.026,.022),(-.026,.022))] for z_ in(-.004,.007)],5,near,cap=True)
    cy=neck[1]-.004;nr=[i for i in range(nb) if abs(P[i,1]-cy-.02)<.014 and abs(P[i,0])<.10];nc=P[nr].mean(0);rx=np.abs(P[nr,0]-nc[0]).max();rz=np.abs(P[nr,2]-nc[2]).max()
    CW=np.zeros(len(RB));CW[bone_ix['spine_03']]=.62;CW[bone_ix['neck_01']]=.38
    def col(dy,k,dr=0):
        A_=np.linspace(.0,2*math.pi,36,endpoint=False);return [(nc[0]+math.sin(a_)*(rx*k),cy+dy-(.030+dr)*max(0,math.cos(a_))**2,nc[2]+math.cos(a_)*(rz*k)+.004) for a_ in A_]
    loft([col(-.040,1.20),col(-.004,1.07),col(.014,1.04),col(.019,1.075),col(.014,1.115),col(-.006,1.17,.012),col(-.026,1.27,.030),col(-.031,1.25,.030),col(-.030,1.16,.028)],1,CW)
    for sd,wr_ in(('l',wrl),('r',wrr)):                    # button cuffs that close round the wrist
        el=cube(f'{sd}-elbow');dz=(wr_-el);dz/=np.linalg.norm(dz);ux=np.cross(dz,[0,1,0]);ux/=np.linalg.norm(ux);uy=np.cross(ux,dz);ids=[i for i in range(nb) if abs((P[i]-wr_)@dz)<.02 and np.linalg.norm(P[i]-wr_)<.07];c_=P[ids].mean(0);ea=np.percentile(np.abs((P[ids]-c_)@ux),92);eb=np.percentile(np.abs((P[ids]-c_)@uy),92);CU=np.zeros(len(RB));CU[bone_ix[f'lowerarm_{sd}']]=1
        rg=lambda t_,k_:[tuple(c_+dz*t_+ux*math.cos(b_)*(ea+k_)+uy*math.sin(b_)*(eb+k_)) for b_ in np.linspace(0,2*math.pi,24,endpoint=False)]
        loft([rg(-.075,.012),rg(-.070,.021),rg(-.030,.017),rg(-.022,.014),rg(-.018,.0165),rg(.004,.0155),rg(.009,.012),rg(.007,.003),rg(-.012,.0)],1,CU)
    # chest pocket flaps, name tape, shoulder boards sit just off the cloth
    def patch(cx,cyy,w,h,mat,lift=.006,bul=.004):
        rows=[]
        for i in range(5):
            r=[]
            for j in range(6):
                px,py=cx+(j/5-.5)*w,cyy+(i/4-.5)*h;ids=[k for k in range(nb) if abs(sh[k,0]-px)<.035 and abs(sh[k,1]-py)<.035 and n[k,2]>.15];zz=np.average(sh[ids,2],weights=np.exp(-((sh[ids,0]-px)**2+(sh[ids,1]-py)**2)/.0003)) if ids else sh[:nb,2].max()
                e_=min(i,4-i,1)*min(j,5-j,1);r.append((px,py,zz+lift*(.35 if not e_ else 1)+bul*(1-(2*j/5-1)**2)*e_))
            rows.append(r)
        loft(rows,mat,near,close=False,uvs=1)
    chy=cube('spine-1')[1]-.075
    for sx in(-1,1):patch(sx*.088,chy-.03,.105,.12,1);patch(sx*.088,chy+.036,.112,.034,1,.011)
    patch(.088,chy+.074,.092,.030,6,.008,0)
    for q_,(dx_,w_,h_) in enumerate(((-.030,.004,.018),(-.024,.010,.004),(-.018,.004,.009),(-.002,.004,.018),(.005,.010,.004),(.005,.010,.0035),(.012,.004,.012),(.028,.004,.018))):patch(.088+dx_,chy+.074+(.007 if q_ in(1,4) else -.004 if q_==5 else 0),w_,h_,8,.0105,0)
    nc_z=float(P[:nb][np.abs(P[:nb,1]-cube('spine-1')[1])<.03][:,2].mean());ba=np.array([-.085,cube('l-shoulder')[1]+.028,nc_z]);bb=np.array([.165,pel[1]+.045,nc_z]);cc_=(ba+bb)/2;ud=(bb-ba)/2;ul=np.linalg.norm(ud);ud/=ul;pn=np.cross(ud,[0,0,1]);tk=[i for i in range(nb) if abs((sh[i]-cc_)@pn)<.022 and abs(sh[i,0])<.215 and armh[i]<.05];qv=sh[tk]-cc_;qa=np.arctan2(qv[:,2],qv@ud);qr=np.linalg.norm(qv-np.outer(qv@pn,pn),axis=1);sr=[]
    for t_ in np.linspace(0,2*math.pi,44,endpoint=False):
        df=np.abs((qa-t_+math.pi)%(2*math.pi)-math.pi);k=df<.17;sr.append((np.max(qr[k]) if k.any() else ul)+.004)
    sr=np.array(sr);sr=np.convolve(np.r_[sr[-2:],sr,sr[:2]],np.ones(5)/5,'valid')
    loft([[tuple(cc_+ud*math.cos(t_)*(r_+dr)+np.array([0,0,1])*math.sin(t_)*(r_+dr)+pn*o_) for t_,r_ in zip(np.linspace(0,2*math.pi,44,endpoint=False),sr)] for o_,dr in((-.016,.0),(-.015,.004),(.015,.004),(.016,.0))],4,near)
    hx_,hy_=max(p_[0] for p_ in ringat(pel[1]-.03,1.0)),pel[1]-.055
    BW=np.zeros(len(RB));BW[bone_ix['pelvis']]=1
    rb=lambda X_,s_:[(X_,hy_+s_*.068*math.copysign(abs(math.cos(b_))**.35,math.cos(b_)),nc_z+.02+s_*.092*math.copysign(abs(math.sin(b_))**.35,math.sin(b_))) for b_ in np.linspace(0,2*math.pi,24,endpoint=False)]
    loft([rb(hx_-.012,.9),rb(hx_+.002,1.0),rb(hx_+.066,1.0),rb(hx_+.080,.9)],9,BW,cap=True);loft([rb(hx_+.030,1.012),rb(hx_+.031,1.03),rb(hx_+.041,1.03),rb(hx_+.042,1.012)],8,BW)
    patch(0,chy-.06,.034,.26,1,.006,.001);patch(0,chy-.06,.006,.26,5,.010,0)
    zx=[(x_,yy,0) for x_ in(0,)for yy in(0,)]
    # ---- hair and headgear, shaped on the skull
    uvq={};[uvq.setdefault(i,t) for f in BF for i,t in f];isE=lambda i:MASK['ears'][min(1023,int((1-UV[uvq[i]][1])*1024)),min(1023,int(UV[uvq[i]][0]*1024))]>.25;hid=[i for i in range(nb) if B('head')[i]>.85 and P[i,1]>head[1]-.03 and i in uvq and not isE(i)];HP=P[hid];HC=np.array([0,head[1]+.075,HP[:,2].mean()-.004])
    def skull(a_,el,add):
        d=np.array([math.sin(a_)*math.cos(el),math.sin(el),math.cos(a_)*math.cos(el)]);q=HP-HC;c=q@d;r_=np.linalg.norm(q-np.outer(c,d),axis=1);k=(r_<.030)&(c>0);t=c[k].max() if k.any() else .1;return HC+d*(t+add)
    N=36
    def hl(a_):                                        # hairline height by angle (front high, nape low)
        f=math.cos(a_);return .62 if f>.62 else .16+.46*max(0,min(1,(f-.18)/.44)) if f>.02 else .16-.50*max(0,min(1,(.02-f)/.30))
    if M['cap']!='x':
        rows=[]
        for i in range(11):
            t=i/10;rows.append([skull(2*math.pi*j/N,hl(2*math.pi*j/N)*(1-t)+1.5*t,(-.002 if i==0 else .003 if i==1 else .007+(.004*math.sin(j*5+i*3)+.003*math.sin(j*9))*.5)) for j in range(N)])
        loft(rows,7,HW,cap=True)
    if M['cap']=='pilotka':
        base=[skull(2*math.pi*j/N,.50+.10*math.cos(2*math.pi*j/N),.013) for j in range(N)];top=[]
        for j,p in enumerate(base):a_=2*math.pi*j/N;top.append((HC[0]+(p[0]-HC[0])*.20,HC[1]+.150-.012*abs(math.cos(a_)),HC[2]+(p[2]-HC[2])*1.02))
        mid=[tuple(np.array(b_)*.55+np.array(t_)*.45+np.array([(b_[0]-HC[0])*.22,0,0])) for b_,t_ in zip(base,top)];fold=[tuple(np.array(b_)*.72+np.array(t_)*.28+np.array([(b_[0]-HC[0])*.24,0,(b_[2]-HC[2])*.05])) for b_,t_ in zip(base,top)]
        low=[tuple(np.array(b_)*1+np.array([(b_[0]-HC[0])*.06,-.004,(b_[2]-HC[2])*.05])) for b_ in base]
        loft([base,low,fold,mid,top],8,HW,cap=True);bz_=max(p[2] for p in fold);loft([[(math.sin(k*math.pi/5)*r_*(1 if k%2==0 else .45),HC[1]+.093+math.cos(k*math.pi/5)*r_*(1 if k%2==0 else .45),bz_+d_) for k in range(10)] for r_,d_ in((.013,0),(.011,.006))],9,HW,cap=True)
    if M['cap']=='officer':
        A=[2*math.pi*j/N for j in range(N)];band=[skull(a_,.46+.07*math.cos(a_),.010) for a_ in A];b2=[(p[0]*1.02,p[1]+.030,HC[2]+(p[2]-HC[2])*1.02) for p in band]
        out_=[(HC[0]+math.sin(a_)*.122,HC[1]+.098+.014*math.cos(a_),HC[2]+math.cos(a_)*.136) for a_ in A];in_=[(HC[0]+math.sin(a_)*.110,HC[1]+.109+.013*math.cos(a_),HC[2]+math.cos(a_)*.124) for a_ in A];c_=[(HC[0]+math.sin(a_)*.04,HC[1]+.110+.004*math.cos(a_),HC[2]+math.cos(a_)*.05) for a_ in A]
        loft([band,b2],4,HW);loft([b2,out_,in_,c_],8,HW,cap=True)
        vz=[a_ for a_ in np.linspace(-.95,.95,17)];r0=[skull(a_,.50,.010) for a_ in vz];r1=[(p[0]*1.10,p[1]-.018-.012*math.cos(a_*1.4),p[2]+.052*math.cos(a_*1.5)) for p,a_ in zip(r0,vz)];r2=[(p[0],p[1]-.003,p[2]-.002) for p in r1];loft([r0,r1,r2,[(p[0],p[1]-.004,p[2]) for p in r0]],10,HW,close=False)
        fz=max(p[2] for p in b2);loft([[(math.sin(2*math.pi*k/12)*r_,HC[1]+.088+math.cos(2*math.pi*k/12)*r_*1.1,fz+.004+d_) for k in range(12)] for r_,d_ in((.017,-.004),(.015,.005),(.007,.008))],5,HW,cap=True)
    if M['cap']=='headset':
        ear=P[[i for i in range(nb) if B('head')[i]>.9 and P[i,0]>.066 and head[1]+.02<P[i,1]<head[1]+.09]].mean(0)
        for sx in(-1,1):loft([[(sx*(ear[0]+d_),ear[1]+math.cos(2*math.pi*k/20)*r_*1.12,ear[2]+math.sin(2*math.pi*k/20)*r_) for k in range(20)] for r_,d_ in((.030,-.012),(.040,-.006),(.040,.008),(.034,.022),(.030,.024))],4 if 0 else 10,HW,cap=True)
        arc=lambda r_,w_:[tuple(skull(math.pi/2 if t>0 else -math.pi/2,math.pi/2-abs(t),r_)+np.array([0,0,w_])) for t in np.linspace(-1.50,1.50,25)];loft([arc(.012,-.010),arc(.017,-.010),arc(.017,.010),arc(.012,.010)],10,HW,close=False)
        m0=ear+np.array([.012,-.02,.02]);loft([[(m0[0]*(1-t)+.012*t+math.sin(q)*.0028,m0[1]*(1-t)+(head[1]-.022)*t+math.cos(q)*.0028,m0[2]+(HP[:,2].max()+.012-m0[2])*math.sin(t*1.57)) for q in np.linspace(0,2*math.pi,6,endpoint=False)] for t in np.linspace(0,1,9)],10,HW)
    # ---- textures: paint the skin in UV space
    T=1024;sk=np.ones((T,T,3),np.float32)*np.array(M['skin'],np.float32);PM=np.zeros((T,T,3),np.float32);HM=np.zeros((T,T),np.float32)
    for f in skinF:
        for k in range(1,len(f)-1):
            t3=[f[0],f[k],f[k+1]];q=np.array([[UV[t][0]*T,(1-UV[t][1])*T] for _,t in t3]);x0,y0=np.floor(q.min(0)).astype(int)-1;x1,y1=np.ceil(q.max(0)).astype(int)+1;x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,T-1),min(y1,T-1)
            if x1<=x0 or y1<=y0:continue
            X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
            if abs(d)<1e-9:continue
            a_=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d;b_=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d;c_=1-a_-b_;ok=(a_>-.02)&(b_>-.02)&(c_>-.02);pp=a_[...,None]*P[t3[0][0]]+b_[...,None]*P[t3[1][0]]+c_[...,None]*P[t3[2][0]];PM[y0:y1+1,x0:x1+1][ok]=pp[ok];HM[y0:y1+1,x0:x1+1][ok]=1
    nz=lambda c,s_=0:cv2.resize(rng.random((c,c)).astype(np.float32),(T,T),interpolation=cv2.INTER_CUBIC)-.5
    X,Y,Z=PM[...,0],PM[...,1],PM[...,2];ey=np.array([P[sorted({i for f in F['helper-l-eye'] for i,_ in f})].mean(0)])[0];face=((Y>head[1]-.03)&(HM>0)).astype(np.float32)
    lipc=np.array([np.average(X*0),0,0]);lm=MASK['lips'];ly=(Y*lm).sum()/max(lm.sum(),1) if lm.sum() else head[1];lz=Z[(lm>.5)&(HM>0)].max() if ((lm>.5)&(HM>0)).any() else .1
    def tint(m,c,k):
        nonlocal sk
        m=np.clip(m,0,1)[...,None]*k;sk=sk*(1-m)+sk*np.array(c,np.float32)*m
    G=lambda d,r_:np.exp(-(d/r_)**2)
    ax=np.abs(X)
    tint(G(np.hypot(ax-.045,(Y-(ey[1]-.040))),.024)*(Z>0)*face,(1.05,.80,.76),.55);tint(G(np.hypot(X,Y-(ey[1]-.045)),.016)*(Z>0)*face,(1.05,.80,.78),.5);tint(MASK['ears']*face,(1.04,.78,.74),.5);tint(lm,(.86,.56,.55),.85)
    tint(G(np.hypot(ax-ey[0],(Y-ey[1])*1.4),.021)*(Z>0)*face,(.80,.70,.70),.55+.25*a)
    by_=ey[1]+.0215+.004*np.clip((ax-.02)/.03,0,1)-.006*np.clip((ax-.042)/.02,0,1);br=G(Y-by_,.0052)*np.clip((ax-.010)/.008,0,1)*np.clip((.060-ax)/.012,0,1)*(Z>0)*face
    streak=cv2.GaussianBlur(rng.random((T,T)).astype(np.float32),(3,3),0);br=np.clip(br*(1.15+1.6*(streak-.5)),0,1);sk=sk*(1-br[...,None]*.88)+np.array(M['hair'],np.float32)*br[...,None]*.88
    bd=np.clip((ey[1]-.052-Y)/.018,0,1)*np.clip((Y-(ey[1]-.155))/.03,0,1)*(HM>0)*(1-lm)*np.clip((Z-(HC[2]-.03))/.03,0,1);bd=bd*(.55+.9*rng.random((T,T)).astype(np.float32));sk=sk*(1-np.clip(bd*M['beard'],0,.8)[...,None])+np.array(M['hair'],np.float32)*np.clip(bd*M['beard'],0,.8)[...,None]
    sk*=(1+.10*nz(24)+.09*nz(90)+.09*nz(420)+.05*(rng.random((T,T))-.5))[...,None];tint(MASK['fingernails'],(1.08,.98,.96),.6)
    k=cv2.dilate(HM,np.ones((9,9)));sk=cv2.inpaint(np.clip(sk,0,255).astype(np.uint8),((HM==0)&(k>0)).astype(np.uint8),3,cv2.INPAINT_TELEA) if 0 else sk
    D=f'{HERE}/tex/crew_{M["n"]}.jpg';cv2.imwrite(D,np.clip(sk,0,255).astype(np.uint8)[:,:,::-1],[1,88])
    if not os.path.exists(HERE+'/tex/crew_eye.jpg'):
        I=256;yy,xx=np.mgrid[0:I,0:I];r_=np.hypot(xx-I/2,yy-I/2)/(I/2);an=np.arctan2(yy-I/2,xx-I/2);ir=(r_<.30);e_=np.ones((I,I,3),np.float32)*np.array([226,218,210],np.float32);e_*=(1-.25*np.clip((r_-.3)/.7,0,1))[...,None];c_=np.array([92,116,128],np.float32)*(.75+.35*np.sin(an*23+3*np.sin(an*7)))[...,None]*(1.15-.9*np.clip((r_-.2)/.1,0,1))[...,None];e_[ir]=c_[ir];e_[r_<.115]=10;cv2.imwrite(HERE+'/tex/crew_eye.jpg',cv2.GaussianBlur(e_,(3,3),0)[:,:,::-1],[1,90])
    # ---- Blender object
    T3=lambda p:(p[0],-p[2],p[1])
    me=bpy.data.meshes.new('Sailor');me.from_pydata([T3(p) for p in vs],[],fs);ob=bpy.data.objects.new('Sailor_'+M['n'],me);sc.collection.objects.link(ob)
    def mat(n,c,r,m=0,tex=None):
        q=bpy.data.materials.new(n);q.use_nodes=True;b=q.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
        if tex:t=q.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(tex);q.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
        return q
    hc=tuple((np.array(M['hair'])/255)**2.2)
    for q in(mat('skin',(1,1,1),.52,0,D),mat('suit',M['suit'],.86),mat('boots',(.012,.012,.013),.38),mat('eye',(1,1,1),.08,0,HERE+'/tex/crew_eye.jpg'),mat('leather',(.025,.017,.012),.42),mat('brass',(.75,.52,.2),.3,1),mat('tape',(.62,.60,.52),.8),mat('hair',hc,.72),mat('capcloth',(.014,.017,.026),.88),mat('star',(.55,.02,.015),.4),mat('gloss',(.01,.01,.011),.22)):me.materials.append(q)
    l=me.uv_layers.new(name='UVMap').data;i=0
    for p,u in zip(me.polygons,fu):
        k=4 if p.material_index in(1,2) else 1;p.use_smooth=True
        for q in u:l[i].uv=(q[0]*k,q[1]*k);i+=1
    me.polygons.foreach_set('material_index',fm);cols=[]
    for q in me.materials:b_=q.node_tree.nodes['Principled BSDF'];cols.append((q.name.split('.')[0],tuple(b_.inputs['Base Color'].default_value)))
    ca=me.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='CORNER');me.color_attributes.active_color=ca
    SOFT=('suit','tape','hair','capcloth','star');mm=[q.name.split('.')[0] for q in me.materials]
    for pg in me.polygons:
        nm,cc=cols[pg.material_index];cc=(1,1,1,1) if nm in('skin','eye') else cc
        for li in pg.loop_indices:ca.data[li].color=cc
        if nm not in('skin','eye'):pg.material_index=mm.index('suit') if nm in SOFT else mm.index('boots')
    for n_ in('suit','boots'):me.materials[mm.index(n_)].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(1,1,1,1)
    ar=bpy.data.armatures.new('Rig');ao=bpy.data.objects.new('Rig',ar);sc.collection.objects.link(ao);bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
    for b,q in RB.items():
        e_=ar.edit_bones.new(b);h_=cube_(q['head'].get('cube_name','joint-ground')[6:] if 'cube_name' in q['head'] else 'ground');tl=cube_(q['tail']['cube_name'][6:]) if q['tail'].get('cube_name') else h_+np.array([0,.1,0]);e_.head=T3(h_);e_.tail=T3(tl if np.linalg.norm(tl-h_)>.005 else h_+np.array([0,.03,0]))
    for b,q in RB.items():
        if q['parent']:ar.edit_bones[b].parent=ar.edit_bones[q['parent']]
    bpy.ops.object.mode_set(mode='OBJECT')
    VB=np.array(vb);VB[VB<.02]=0
    for k in range(len(VB)):
        o_=np.argsort(VB[k])[:-4];VB[k,o_]=0;s_=VB[k].sum();VB[k]=VB[k]/s_ if s_ else np.eye(len(RB))[bone_ix['spine_02']]
    for b,ix in bone_ix.items():
        gvg=ob.vertex_groups.new(name=b);nzv=np.nonzero(VB[:,ix])[0]
        for k in nzv:gvg.add([int(k)],float(VB[k,ix]),'REPLACE')
    ob.modifiers.new('a','ARMATURE').object=ao;ob.parent=ao
    # thin out the polygons that never show detail; keep the head as sculpted
    vg=ob.vertex_groups.new(name='_dec');[vg.add([k],1.0 if n0<=k<n1 else 0.0,'REPLACE') for k,fm_ok in ((k,True) for k in range(len(vs)))]
    dm=ob.modifiers.new('d','DECIMATE');dm.ratio=.93;dm.vertex_group='_dec';dm.vertex_group_factor=1.0;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d');ob.vertex_groups.remove(ob.vertex_groups['_dec'])
    lo=ob.copy();lo.data=ob.data.copy();lo.name='Low_'+M['n'];sc.collection.objects.link(lo);d2=lo.modifiers.new('d','DECIMATE');d2.ratio=.17;bpy.context.view_layer.objects.active=lo;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
    ob.data.calc_loop_triangles();print('MAN',M['n'],'tris',len(ob.data.loop_triangles),'height',round(max(p[1] for p in vs),2))
    bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=f'{OUT}/crew_{M["n"]}.glb',export_format='GLB',export_image_format='NONE',export_animations=False,export_skins=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
    if 'render' in sys.argv:
        bpy.ops.preferences.addon_enable(module='cycles');sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True;sc.render.resolution_x,sc.render.resolution_y=700,900
        w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.4,.45,.5,1);w.node_tree.nodes['Background'].inputs[1].default_value=.6
        L=bpy.data.lights.new('k','AREA');L.energy=130;L.size=1;o=bpy.data.objects.new('k',L);sc.collection.objects.link(o);o.location=(1.3,-1.8,2.6);o.rotation_euler=(Vector((0,0,1.3))-o.location).to_track_quat('-Z','Y').to_euler()
        lo.hide_render=True
        for nm_ in('suit','boots'):
            mt=bpy.data.materials[nm_];vn=mt.node_tree.nodes.new('ShaderNodeVertexColor');vn.layer_name='Col';mt.node_tree.links.new(vn.outputs[0],mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
        for nm,loc,at,ln in(('full',(1.1,-3.4,1.35),(0,0,.93),52),('face',(.32,-.85,1.70*M['h']),(0,-.02,1.62*M['h']),60)):
            c=bpy.data.cameras.new(nm);c.lens=ln;q=bpy.data.objects.new(nm,c);sc.collection.objects.link(q);q.location=loc;q.rotation_euler=(Vector(at)-q.location).to_track_quat('-Z','Y').to_euler();sc.camera=q;sc.render.filepath=f'{OUT}/man_{M["n"]}_{nm}.png';bpy.ops.render.render(write_still=True)
for M in MEN:
    if len(sys.argv)<2 or 'only' not in sys.argv or M['n'] in sys.argv:build(M)
