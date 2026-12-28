"""Four sailors: CC0 MakeHuman bodies and photo skins, hair cards, and a cloth-simulated coverall cut like the one in the reference photographs."""
import bpy,sys,os,math,gzip,struct,json,numpy as np,cv2
ARG=list(sys.argv[1:]);HERE=os.path.dirname(os.path.abspath(__file__));exec(open(HERE+'/mhbase.py').read())
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
DR=np.load(HERE+'/tex/drape.npz')
MEN=[dict(n='A',age=.45,mus=.3,wt=.55,skin='middleage',gain=(1.0,.97,.95),hair=None,brow='eyebrow001',hc=(.20,.14,.09),t=[('nose/nose-hump-incr',.45),('chin/chin-width-incr',.6),('head/head-square',.45),('mouth/mouth-angles-up',.3)],h=1.0,suit=(.085,.185,.335),tag='ГКП',watch=1),
 dict(n='B',age=.85,mus=.2,wt=.6,skin='old',gain=(.95,.92,.92),hair='short04',brow='eyebrow001',hc=(.30,.285,.27),t=[('nose/nose-scale-horiz-incr',.5),('head/head-rectangular',.5),('chin/chin-prominent-incr',.4)],h=1.02,suit=(.055,.125,.245),tag='СПК'),
 dict(n='C',age=0,mus=.15,wt=.25,skin='young',gain=(1,.97,.95),hair='short04',brow='eyebrow001',hc=(.17,.10,.05),t=[('nose/nose-point-up',.4),('head/head-oval',.6),('chin/chin-triangle',.3),('mouth/mouth-angles-up',.35)],h=.98,suit=(.085,.185,.335),tag='ГАК',cap='headset'),
 dict(n='D',age=.3,mus=.35,wt=.45,skin='middleage',gain=(.90,.84,.80),hair=None,buzz=.7,brow='eyebrow001',hc=(.045,.032,.025),t=[('nose/nose-hump-incr',.3),('nose/nose-scale-depth-incr',.4),('head/head-round',.5)],h=1.0,suit=(.10,.20,.33),tag='БЧ-5',watch=1)]
# ---- where the pieces of the photo skin go on one 1024 sheet: src u0,v0(top),w,h -> dst x,y,scale
REG=[(.630,.165,.370,.690,0,0,1484),(.350,.795,.390,.205,552,0,1200),(.215,.0,.33,.165,552,250,1000)]
def suv(u,v):
    t=1-v
    for a,b,w,h,x,y,s in REG:
        if a-.002<=u<=a+w+.002 and b-.002<=t<=b+h+.002:return((x+(u-a)*s)/1024,1-(y+(t-b)*s)/1024)
    return None
def sheet(M):
    sk=cv2.imread(HERE+f'/tex/mh/{M["skin"]}_caucasian_male_2k.webp').astype(np.float32);A=np.zeros((1024,1024,3),np.float32)+np.median(sk.reshape(-1,3),0);g=np.array(M['gain'][::-1],np.float32)
    for a,b,w,h,x,y,s in REG:
        X,Y=int(w*s),int(h*s);Y=min(Y,1024-y);X=min(X,1024-x);m=np.array([[2048/s,0,a*2048],[0,2048/s,b*2048]],np.float32);A[y:y+Y,x:x+X]=cv2.warpAffine(sk,m,(X,Y),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    hv=cv2.cvtColor(np.clip(A,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32);red=np.clip((hv[:,:,1]-112)/70,0,1);gr0=A.mean(2,keepdims=True);A=A+(gr0*np.array([.86,.97,1.14],np.float32)-A)*(.16+.50*red)[...,None]
    A=np.clip(A*g,0,255)
    if not M['hair']:
        P,cube=body(M);hd=cube('head');mk=np.zeros((1024,1024),np.float32)
        for f in BF:
            c=P[[i for i,_ in f]].mean(0)
            if c[1]<hd[1]+.0:continue
            v=np.clip(max((c[1]-hd[1]-(.112 if M.get('buzz') else .132))/.018,(min(c[1]-hd[1]-.01,.05)/.05 if c[2]<P[BF[0][0][0]][2]*0+hd[2]-.005 else 0)),0,1);q=[suv(*UV[t]) for _,t in f]
            if v>0 and all(q):cv2.fillPoly(mk,[np.array([[x*1024,(1-y)*1024] for x,y in q],np.int32)],float(v))
        mk=cv2.GaussianBlur(mk,(0,0),15);R=np.random.default_rng(1);no=np.clip(cv2.GaussianBlur(R.standard_normal((1024,1024)).astype(np.float32),(0,0),.7)*1.5+.55,0,1);bz=M.get('buzz',0);A*=(1-mk*np.clip((.20+.30*bz)+(.26+.10*bz)*no,0,.9))[...,None];gr=A.mean(2,keepdims=True)*np.array([1.02,1,.99],np.float32);A=A+(gr-A)*((.60+.15*bz)*mk)[...,None]
    A=np.clip(A+.5*(A-cv2.GaussianBlur(A,(0,0),1.3)),0,255)
    def mask(f,x,y,s,g=1):
        q=cv2.imread(HERE+f'/tex/mh/{f}.webp',-1).astype(np.float32);l=q[:,:,:3].mean(2)/255;a=q[:,:,3]/255 if q.shape[2]==4 else 1;A[y:y+s,x:x+s]=cv2.resize(np.clip((.25+.75*l)*a*g,0,1)*255,(s,s),interpolation=cv2.INTER_AREA)[...,None]
    if M['hair']:mask('hair-'+M['hair'],552,420,472)
    mask('eyebrows-'+M['brow'],552,895,128,1.25);mask('eyelashes-eyelashes01',684,895,128,.8)
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('RGB',(200,64),(226,224,214));ft=ImageFont.truetype(HERE+'/tex/cyrillic.ttf',50);f2=ImageFont.truetype(HERE+'/tex/latin.ttf',50);d=ImageDraw.Draw(im);x=26
    for c in M['tag']:q=ft if c>='\u0400' else f2;d.text((x,34),c,font=q,fill=(26,26,30),anchor='lm');x+=q.getlength(c)+3
    d.rectangle((3,3,196,60),outline=(150,150,146),width=2);A[900:964,820:1020]=np.asarray(im)[:,:,::-1];p=HERE+f'/tex/crew_{M["n"]}.jpg';cv2.imwrite(p,A.astype(np.uint8),[1,90,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]);return p
def cover_maps():
    """coverall sheet: fold normals, and paint = soft shade in the folds, seams, wear"""
    n=np.load(HERE+'/tex/drape_NORMAL.npy').astype(np.float32)*2-1;ao=np.load(HERE+'/tex/drape_AO.npy').astype(np.float32)[:,:,0];hole=ao<=0;bad=(n[:,:,2]<.62)|hole
    f=lambda a,s:cv2.GaussianBlur(a,(0,0),s);wt=(~bad).astype(np.float32);sm=np.stack([f(n[:,:,i]*wt,14)/np.maximum(f(wt,14),1e-3) for i in range(3)],-1);k=np.clip(f(bad.astype(np.float32),5)*2.2,0,1)[...,None];n=n*(1-k)+sm*k;n[:,:,2]=np.maximum(n[:,:,2],.3)
    R=np.random.default_rng(3);H=2048;yy,xx=np.mgrid[0:H,0:H].astype(np.float32);n=.35*n+.65*np.stack([f(n[:,:,i],5) for i in range(3)],-1);w=.030*R.standard_normal((H,H)).astype(np.float32);n[:,:,0]+=w;n[:,:,1]+=.5*w;n/=np.linalg.norm(n,axis=2,keepdims=True)
    n=cv2.resize(n,(1024,1024),interpolation=cv2.INTER_AREA);n[:,:,:2]*=1.75;n/=np.linalg.norm(n,axis=2,keepdims=True);cv2.imwrite(HERE+'/tex/cover_normal.jpg',((n[:,:,::-1]*.5+.5)*255).astype(np.uint8),[1,88,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    a=np.where(hole,1,ao);a=f(a,2);a=np.clip(.42+.60*a,.35,1.02);nn=n;hi=cv2.resize(np.clip(1-nn[:,:,2],0,1),(H,H));gy_=cv2.resize(nn[:,:,1],(H,H));a=a*(1+.16*np.clip(hi*3,0,1))*(1+.16*np.clip(gy_,-1,1));nz=lambda c:cv2.resize(R.standard_normal((c,c)).astype(np.float32),(H,H),interpolation=cv2.INTER_CUBIC);a*=1+.035*nz(9)+.022*nz(60)+.045*R.standard_normal((H,H)).astype(np.float32)
    # double-stitched seams along the pattern pieces
    edge={}
    ids=set(DR['ids'].tolist())
    for q in BF:
        if all(i in ids for i,_ in q):
            for (i,s),(j,t) in zip(q,q[1:]+q[:1]):edge.setdefault((min(i,j),max(i,j)),[]).append((s,t) if i<j else (t,s))
    lay=np.zeros((H,H),np.float32)
    for e_,l in edge.items():
        if len(l)==1 or l[0]!=l[1]:
            for s,t in l:p=[(int(UV[q][0]*H),int((1-UV[q][1])*H)) for q in(s,t)];cv2.line(lay,p[0],p[1],1,4,cv2.LINE_AA)
    a=a*(1-.20*f(lay,1.0));a=cv2.resize(np.clip(a,.2,1.1),(1024,1024),interpolation=cv2.INTER_AREA);cv2.imwrite(HERE+'/tex/cover_color.jpg',np.clip(a*232,0,255).astype(np.uint8),[1,88])
cover_maps()
def proxy(f,P):
    d=gzip.open(HERE+f'/proxies/{f}.glb.gz').read();l=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+l]);b=d[28+l:]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t={5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'}[a['componentType']];s=v.get('byteStride') or c*np.dtype(t).itemsize;o=v['byteOffset']+a.get('byteOffset',0);r=np.stack([np.frombuffer(b,t,c,o+s*k) for k in range(a['count'])]);return r.astype(np.float64)/({'u1':255,'u2':65535,'i2':32767}[t] if a.get('normalized') else 1)
    p=j['meshes'][0]['primitives'][0];at=p['attributes'];ks=list(at);v3=[k for k in ks if j['accessors'][at[k]]['type']=='VEC3'];B_=acc(at[[k for k in v3 if j['accessors'][at[k]]['componentType']==5123][0]]).astype(int);fl=[k for k in v3 if j['accessors'][at[k]]['componentType']==5126 and k!='NORMAL'];uv=acc(at['TEXCOORD_0']);ix=acc(p['indices']).astype(int).reshape(-1,3)
    X=[acc(at[k]) for k in fl];Wt=[x for x in X if abs(np.median(x.sum(1))-1)<.02][0];Of=[x for x in X if x is not Wt][0]
    m=[q for q in MAN if q['file'].endswith(f+'.glb.gz')][0];s=np.array([abs(P[a][k]-P[b_][k])/c for k,(a,b_,c) in enumerate(m['scale'])]);return (P[B_]*Wt[...,None]).sum(1)+Of*s,uv,ix
MAN=json.load(open('/home/claude/src/hf/assets/human/manifest.json'))['proxies']
def build(M):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;P,cube=body(M);G=garment(P,cube);sh=G['sh'].copy();sh[DR['ids']]+=(DR['low']-DR['base'])
    neck,head,pel=cube('neck'),cube('head'),cube('pelvis');ank=cube('l-ankle');by=G['by'];wr={s:cube(s+'-hand') for s in 'lr'};vs=[];vb=[];fs=[];fu=[];fm=[];fc=[]
    SK,CV,CL,GL,EY,HR=range(6);HWt=np.zeros(len(RB));HWt[bone_ix['head']]=1
    kd=KDTree(nb);[kd.insert(P[i],i) for i in range(nb)];kd.balance()
    def near(p):
        w=np.zeros(len(RB))
        for _,i,d in kd.find_n(p,5):w+=WM[i]/(d+.004)
        return w/w.sum()
    def piece(p,faces,mat,uvf,col=(1,1,1)):
        ix={}
        for f in faces:
            r=[]
            for i,t in f:
                if i not in ix:ix[i]=len(vs);vs.append(p[i]);vb.append(WM[i])
                r.append(ix[i])
            fs.append(r);fu.append([uvf(t) for _,t in f]);fm.append(mat);fc.append(col)
    def hem(p,faces,cond,it=14):
        p=p.copy();cn={}
        for f in faces:
            q=[i for i,_ in f]
            for a,b in zip(q,q[1:]+q[:1]):k=(min(a,b),max(a,b));cn[k]=cn.get(k,0)+1
        nb_={}
        for (a,b),c in cn.items():
            if c==1:nb_.setdefault(a,[]).append(b);nb_.setdefault(b,[]).append(a)
        L=[i for i in nb_ if len(nb_[i])==2 and cond(p[i])]
        for _ in range(it):
            o=p.copy()
            for i in L:p[i]=.4*o[i]+.3*(o[nb_[i][0]]+o[nb_[i][1]])
        return p
    def loft(rings,mat,col,w=near,close=True,cap=0,uvr=None):
        b0=len(vs);n=len(rings[0]);m=len(rings)
        for r in rings:
            for p in r:vs.append(np.array(p,float));vb.append(w(vs[-1]) if callable(w) else w)
        for i in range(m-1):
            for j in range(n if close else n-1):
                k=(j+1)%n;fs.append([b0+i*n+j,b0+i*n+k,b0+(i+1)*n+k,b0+(i+1)*n+j]);fm.append(mat);fc.append(col);q=[(j/n,i/m),((j+1)/n,i/m),((j+1)/n,(i+1)/m),(j/n,(i+1)/m)]
                fu.append([(a*2.0,b_*.35) for a,b_ in q] if uvr is None else [(uvr[0]+(uvr[2]-uvr[0])*a*n/(n-1 if not close else n),uvr[1]+(uvr[3]-uvr[1])*b_*m/(m-1)) for a,b_ in q])
        for s,on in((0,cap&1),(m-1,cap&2)):
            if on:f=[b0+s*n+j for j in range(n)];fs.append(f if s else f[::-1]);fm.append(mat);fc.append(col);fu.append([(.5,.5)]*n)
    # ---- skin, undershirt, coverall
    ax={s:(wr[s]-cube(s+'-elbow'))/np.linalg.norm(wr[s]-cube(s+'-elbow')) for s in 'lr'};skin=[];shirt=[];tn=norms(P)
    for f in BF:
        c=P[[i for i,_ in f]].mean(0);sd='l' if c[0]>0 else 'r'
        if abs(c[0])>.25 and (c-wr[sd])@ax[sd]>-.05:skin.append(f);continue
        if abs(c[0])<.115 and c[1]>neck[1]-.17:
            lim=neck[1]+.004-.052*max(0,min(1,(c[2]-neck[2])/.07));skin.append(f) if c[1]>lim-.03 else None;(shirt if c[1]<=lim+.004 and c[1]>neck[1]-.17 and c[2]>neck[2]-.03 else []).append(f)
    ok=[f for f in skin if all(suv(*UV[t]) for _,t in f)];shirt+=[f for f in skin if f not in ok and P[f[0][0]][1]>1];piece(P,ok,SK,lambda t:suv(*UV[t]));nsk=len(vs)
    shirt=[f for f in shirt if abs(P[f[0][0]][0])<.112 and P[f[0][0]][1]>neck[1]-.125];us=P+tn*.0030;nk_=lambda q:q[1]>neck[1]-.16 and abs(q[0])<.14;us=hem(us,shirt,nk_,10);piece(us,shirt,CL,lambda t:tuple(UV[t]*3),(.42,.45,.48));n0=len(vs)
    vee=lambda c:neck[1]-.002-.112*max(0,min(1,(c[2]-neck[2]-.02)/.05))*max(0,1-abs(c[0])/.050)
    suit=[f for f in G['F'] if not(sh[[i for i,_ in f]].mean(0)[1]>vee(sh[[i for i,_ in f]].mean(0)) and abs(sh[f[0][0]][0])<.13)];sh=hem(sh,suit,nk_);piece(sh,suit,CV,lambda t:tuple(UV[t]),M['suit']);n1=len(vs);S=M['suit']
    bt=BVHTree.FromPolygons([Vector(p) for p in sh[:nb]],[[i for i,_ in f] for f in G['F']]);bb=BVHTree.FromPolygons([Vector(p) for p in P[:nb]],[[i for i,_ in f] for f in BF])
    def ray(o,d,t=bt,far=1.2):h=t.ray_cast(Vector(o),Vector(d).normalized(),far);return (np.array(h[0]),np.array(h[1])) if h[0] else (None,None)
    def onto(p,l,t=bt):c,n,_,_=t.find_nearest(Vector(p));n=np.array(n);c=np.array(c);return c+n*l
    def lay(p,l,front=0):
        h,n=ray([p[0],p[1]+.12,p[2]],[0,-1,0],far=.30)
        if front or h is None or n[1]<.30 or abs(h[1]-p[1])>.11:
            h2,n2=ray([p[0],p[1],p[2]+.35],[0,0,-1],far=.45)
            if h2 is not None and p[2]>neck[2]:h,n=h2,n2
        return h+n*l if h is not None else onto(p,l)
    # ---- open shirt collar: stands at the nape, folds, lies on the shoulders and runs down into the V
    lp=[];cy=neck[1]+.004;NC=41
    for k in range(NC):
        t=(-1+2*k/(NC-1))*.665;u=abs(t);sg=1 if t>=0 else -1;a=math.pi*(1-min(u/.72,1)*.74);d=np.array([math.sin(a)*sg,0,math.cos(a)]);o=np.array([0,cy+.020-.016*min(u/.72,1),neck[2]+.004]);h,_=ray(o,d,bb,.25);q=(h if h is not None else o+d*.06)+d*.010
        if u>.72:
            e_=(u-.72)/.28;a0=math.pi*.26;h0,_=ray(np.array([0,cy+.004,neck[2]+.004]),[math.sin(a0)*sg,0,math.cos(a0)],bb,.25);x=(h0[0])*(1-e_)**1.15+.004*sg*0;yy=cy+.004-.118*e_;hh,_=ray([x,yy,neck[2]+.4],[0,0,-1]);q=np.array([x,yy,(hh[2] if hh is not None else h0[2])+.004]);q[2]=max(q[2],0)
        lp.append((q,u,sg))
    rows=[[] for _ in range(9)]
    for q,u,sg in lp:
        ou=np.array([q[0],0,q[2]-neck[2]]);ou/=max(np.linalg.norm(ou),1e-6);e_=max(0,(u-.72)/.28);st=.021*(1-e_)**.8+.003;wd=.047+.022*math.exp(-((u-.74)/.12)**2);wd*=1
        dn=ou*.66+np.array([0,-.76,0]) if u<.6 else np.array([sg*.92,-.25+.55*e_,.10]);dn/=np.linalg.norm(dn)
        up=np.array([0,1,0])*st;rows[0].append(q-np.array([0,.012,0]));rows[1].append(q+up*.55);rows[2].append(q+up+ou*.002);rows[3].append(q+up*1.10+ou*.009);rows[4].append(q+up*.92+ou*.015)
        for r_,f_,l_ in((5,.40,.012),(6,.75,.011),(7,1.0,.009)):rows[r_].append(lay(q+up*(1-f_)*.75+ou*.012+dn*wd*f_,l_+.008*(1-f_),u>.70))
        rows[8].append(lay(q+ou*.012+dn*wd*.97,.001,u>.70))
    loft(rows,CL,S,close=False)
    # ---- things sewn on or worn over the cloth
    def patch(cx,cyy,w,h,col,mat=CL,lift=.005,bul=.0,nx=7,ny=7,uvr=None,cut=0):
        R_=[]
        for i in range(ny):
            r=[]
            for j in range(nx):
                px,py=cx+(j/(nx-1)-.5)*w,cyy+(i/(ny-1)-.5)*h
                if cut and i==0:py+=cut*abs(2*j/(nx-1)-1)
                q,_=ray([px,py,1],[0,0,-1],far=1.5);e_=0 if i in(0,ny-1) or j in(0,nx-1) else 1;q=q if q is not None else np.array([px,py,.1]);r.append((px,py,q[2]+(lift+bul*(1-(2*j/(nx-1)-1)**2)*(1-(2*i/(ny-1)-1)**2) if e_ else .0005)))
            R_.append(r)
        z=np.array([[p[2] for p in r] for r in R_]);z=cv2.GaussianBlur(np.pad(z,1,mode='edge').astype(np.float32),(3,3),.7)[1:-1,1:-1]
        loft([[(p[0],p[1],float(z[i,j])) for j,p in enumerate(r)] for i,r in enumerate(R_)],mat,col,close=False,uvr=uvr)
    chy=cube('spine-1')[1]-.045;dk=tuple(q*.86 for q in S)
    patch(0,(by+chy-.02)/2+.01,.036,chy-by-.03,S,lift=.006,ny=14)
    for sx in(-1,1):patch(sx*.092,chy-.075,.112,.125,S,lift=.006,bul=.004,ny=8);patch(sx*.092,chy-.018,.118,.042,S,lift=.012,cut=.010)
    patch(.092,chy+.022,.088,.030,(1,1,1),SK,.010,0,8,5,(822/1024,1-962/1024,1018/1024,1-902/1024))
    for k in range(5):                                                                                          # buttons
        yy=by+.05+k*(chy-by-.03)/4.4;q,_=ray([0,yy,1],[0,0,-1],far=1.5)
        if q is not None:loft([[(math.cos(a)*r_,yy+math.sin(a)*r_,q[2]+z_) for a in np.linspace(0,2*math.pi,10,endpoint=False)] for r_,z_ in((.0062,.005),(.0062,.0095),(.0045,.0105))],GL,(.05,.12,.24),cap=2)
    def hoop(yy,dl,n=44,xm=.27):
        c=np.array([0,yy,pel[2]-.01]);r=[]
        for a in np.linspace(0,2*math.pi,n,endpoint=False):
            d=np.array([math.sin(a),0,math.cos(a)]);h,_=ray(c,d,bb,.4);r.append(np.linalg.norm(h-c) if h is not None else .15)
        r=np.array(r);r=(np.roll(r,1)+r*2+np.roll(r,-1))/4;return [c+np.array([math.sin(a),0,math.cos(a)])*(q+dl) for a,q in zip(np.linspace(0,2*math.pi,n,endpoint=False),r)]
    BK=(.020,.021,.024);loft([hoop(by+d_,e_) for d_,e_ in((-.020,.010),(-.021,.0215),(.021,.0215),(.020,.010))],CL,BK);zb=max(p[2] for p in hoop(by,.0215))
    loft([[(x_*k_,by+y_*k_,zb+z_) for x_,y_ in((-.030,-.025),(.030,-.025),(.030,.025),(-.030,.025))] for z_,k_ in((-.004,1),(.004,1),(.006,.9))],GL,(.30,.30,.29),cap=2)
    # olive webbing strap over the left shoulder to the red breathing kit on the right hip
    ba=np.array([.092,cube('l-shoulder')[1]+.050,neck[2]-.005]);_h,_n=ray([.098,neck[1]+.25,neck[2]-.012],[0,-1,0],far=.5);ba=_h+np.array([0,.004,0]) if _h is not None else ba;b_b=np.array([-.175,pel[1]+.02,pel[2]-.005]);cc=(ba+b_b)/2;ud=ba-b_b;ul=np.linalg.norm(ud)/2;ud/=2*ul;pn=np.cross(ud,[0,0,1]);rr=[];TT=np.linspace(0,2*math.pi,60,endpoint=False)
    for t in TT:
        d=ud*math.cos(t)+np.array([0,0,1])*math.sin(t);h=None;q=cc+d*.9;h,_=ray(q,-d,bt,.9);rr.append(np.linalg.norm(h-cc) if h is not None else np.nan)
    rr=np.array(rr);gd=~np.isnan(rr);rr=np.interp(np.arange(60),np.nonzero(gd)[0],rr[gd]);rr=np.minimum(rr,ul*1.2);rr=np.maximum(rr,(np.roll(rr,1)+np.roll(rr,-1))/2);raw_=np.minimum(rr,ul*1.2);rr=np.convolve(np.r_[rr[-3:],rr,rr[:3]],np.ones(7)/7,'valid');rr=np.maximum(rr,raw_+.002);rr=np.maximum(rr,(np.roll(rr,1)+np.roll(rr,-1))/2)
    loft([[cc+(ud*math.cos(t)+np.array([0,0,1])*math.sin(t))*(r_+dr)+pn*o_ for t,r_ in zip(TT,rr)] for o_,dr in((-.017,.004),(-.017,.0085),(.017,.0085),(.017,.004))],CL,(.105,.098,.052))
    BW=np.zeros(len(RB));BW[bone_ix['pelvis']]=1;hx=min(p[0] for p in hoop(pel[1]-.03,.036));hy=pel[1]-.065;hz=pel[2]+.015;sq=lambda v,p_:math.copysign(abs(v)**p_,v)
    rb=lambda X_,k_,e_=.42:[(X_,hy+k_*.078*sq(math.cos(a),e_),hz+k_*.098*sq(math.sin(a),e_)) for a in np.linspace(0,2*math.pi,32,endpoint=False)];RD=(.40,.016,.012)
    loft([rb(hx+.004,.90),rb(hx-.002,.98),rb(hx-.036,1.0),rb(hx-.0365,1.035),rb(hx-.046,1.035),rb(hx-.0465,1.0),rb(hx-.078,.97),rb(hx-.088,.88),rb(hx-.091,.6)],GL,RD,BW,cap=2)
    for zz in(-.055,.055):loft([[(hx-.041+a_*.014,hy+.079+c_*.020,hz+zz+b_c*.012) for a_,b_c in((-1,-1),(1,-1),(1,1),(-1,1))] for c_ in(-1,.35)],GL,(.36,.36,.35),BW,cap=3)
    loft([[(hx-.0915,hy+.012+math.cos(a)*.02,hz+math.sin(a)*.045) for a in np.linspace(0,2*math.pi,4,endpoint=False)+math.pi/4],[(hx-.0925,hy+.012+math.cos(a)*.019,hz+math.sin(a)*.044) for a in np.linspace(0,2*math.pi,4,endpoint=False)+math.pi/4]],GL,(.6,.6,.56),BW,cap=2)
    for s in 'lr':                                                                                              # buttoned cuffs
        dz=ax[s];c0=wr[s];ux=np.cross(dz,[0,1,0]);ux/=np.linalg.norm(ux);uy=np.cross(ux,dz);CU=np.zeros(len(RB));CU[bone_ix['lowerarm_'+s]]=1
        def cr(t_,k_,n=26):
            o=c0+dz*min(t_,-.005);r=[]
            for a in np.linspace(0,2*math.pi,n,endpoint=False):d=ux*math.cos(a)+uy*math.sin(a);h,_=ray(o,d,bb,.12);r.append(np.linalg.norm(h-o) if h is not None else .032)
            r=np.array(r);r=(np.roll(r,1)+r+np.roll(r,-1))/3;return [c0+dz*t_+(ux*math.cos(a)+uy*math.sin(a))*(q*.5+r.mean()*.5+k_) for a,q in zip(np.linspace(0,2*math.pi,n,endpoint=False),r)]
        loft([cr(-.088,.010),cr(-.084,.021),cr(-.060,.0185),cr(-.024,.0165),cr(-.020,.0145),cr(-.019,.003),cr(-.016,-.008),cr(-.020,-.024)],CL,S,CU)
        if s=='l' and M.get('watch'):
            loft([cr(-.012,.002),cr(-.012,.0055),cr(.004,.0055),cr(.004,.002)],GL,(.20,.20,.19),CU);tp=uy if uy[1]>0 else -uy;h,_=ray(c0-dz*.005,tp,bb,.12);o=(h if h is not None else c0+tp*.03)+tp*.003;b2=np.cross(dz,tp)
            loft([[o+tp*z_+(dz*math.cos(a)+b2*math.sin(a))*r_ for a in np.linspace(0,2*math.pi,20,endpoint=False)] for r_,z_ in((.018,0),(.0195,.004),(.0185,.008),(.0160,.009))],GL,(.22,.22,.21),CU);loft([[o+tp*z_+(dz*math.cos(a)+b2*math.sin(a))*r_ for a in np.linspace(0,2*math.pi,16,endpoint=False)] for r_,z_ in((.0160,.0085),(.0158,.0087))],GL,(.34,.33,.30),CU,cap=2)
    # ---- shoes: last, welt, sole, laces
    for sd,sg in(('l',1),('r',-1)):
        A0=cube(f'{sd}-ankle');T1=cube(f'{sd}-toe-2-4');a_=T1-A0;a_[1]=0;a_/=np.linalg.norm(a_);sx_=np.array([a_[2],0,-a_[0]]);ids=[i for i in range(nb) if P[i,1]<.13 and P[i,0]*sg>0];q=P[ids]-A0;fz=q@a_;fx=q@sx_;fy=P[ids][:,1];z0,z1=fz.min()-.008,fz.max()+.014;ts=np.linspace(0,1,18);cc_=[]
        for t in ts:
            zz=z0+(z1-z0)*min(max(t,.05),.95);k=np.abs(fz-zz)<.02;cc_.append((fx[k].max(),fx[k].min(),fy[k].max()) if k.any() else (.03,-.03,.05))
        cc_=np.array(cc_);cc_=(np.roll(cc_,1,0)*0+cc_);rings=[];ol=[]
        for i,t in enumerate(ts):
            lo_,hi_=max(0,i-1),i+2;mx,mn=cc_[lo_:hi_,0].mean(),cc_[lo_:hi_,1].mean();tp=min(cc_[lo_:hi_,2].mean(),.112 if t<.42 else .075);rd=math.sqrt(max(.03,1-abs(2*t-1)**4.5));c_=(mx+mn)/2;hw=((mx-mn)/2+.006)*(.50+.50*rd);tp=.028+(tp-.016)*(.55+.45*rd);O=A0*np.array([1,0,1])+a_*(z0+(z1-z0)*t);ol.append((O,c_,hw))
            rings.append([O+sx_*(c_+hw*sq(math.cos(b),.8))+np.array([0,.020+(tp-.020)*max(0,math.sin(b))**.75,0]) for b in np.linspace(0,2*math.pi,24,endpoint=False)])
        SH=(.013,.012,.012);loft(rings,GL,SH,cap=3)
        for y0,y1,g_ in((0,.018,.004),(.018,.024,.0065)):R2=lambda yy,e_:[O+sx_*(c_+h_+e_)+np.array([0,yy,0]) for O,c_,h_ in ol]+[O+sx_*(c_-h_-e_)+np.array([0,yy,0]) for O,c_,h_ in ol[::-1]];loft([R2(y0,g_-.002),R2(y0+.002,g_),R2(y1,g_)],CL,(.02,.018,.016),cap=2)
        for k in range(4):
            t=.40+k*.055;O=A0*np.array([1,0,1])+a_*(z0+(z1-z0)*t);j=int(t*17);yt=max(p[1] for p in rings[j]);loft([[O+sx_*(ol[j][1]+x_)+np.array([0,yt+.001-abs(x_)*.35,0])+a_*z_+np.array([0,h_,0]) for z_,h_ in((-.003,0),(0,.003),(.003,0),(0,-.002))] for x_ in np.linspace(-.022,.022,6)],CL,(.03,.03,.03))
    # ---- eyes
    for f_ in('helper-l-eye','helper-r-eye'):
        ids=sorted({i for f in F[f_] for i,_ in f});c=P[ids].mean(0);R_=np.linalg.norm(P[ids]-c,axis=1).max()*.985;b0=len(vs);N,K=18,12
        for i in range(K+1):
            t=math.pi*i/K
            for j in range(N+1):q=2*math.pi*j/N;vs.append(c+R_*np.array([math.sin(t)*math.cos(q),math.sin(t)*math.sin(q),math.cos(t)]));vb.append(HWt)
        for i in range(K):
            for j in range(N):o=b0+i*(N+1)+j;fs.append([o,o+N+1,o+N+2,o+1]);fm.append(EY);fc.append((1,1,1));fu.append([(.5+.5*(qi/K)*math.cos(2*math.pi*qj/N),.5+.5*(qi/K)*math.sin(2*math.pi*qj/N)) for qi,qj in((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
    # ---- hair, brows, lashes from CC0 cards
    for f,x,y,s,c in((('hair-'+M['hair'],552,420,472,M['hc']) if M['hair'] else (None,)*5),('eyebrows-'+M['brow'],552,895,128,tuple(q*1.3+.045 for q in M['hc'])),('eyelashes-eyelashes01',684,895,128,(.012,.010,.009))):
        if not f:continue
        p,uv,ix=proxy(f,P);b0=len(vs);vs+=list(p);vb+=[HWt]*len(p)
        for t in ix:fs.append([b0+i for i in t]);fm.append(HR);fc.append(c);fu.append([((x+uv[i][0]*s)/1024,1-(y+uv[i][1]*s)/1024) for i in t])
    hid=[i for i in range(nb) if WM[i,bone_ix['head']]>.85 and P[i,1]>head[1]];HP=P[hid];HC=np.array([0,head[1]+.085,HP[:,2].mean()-.004])
    def sk(a,el,add):d=np.array([math.sin(a)*math.cos(el),math.sin(el),math.cos(a)*math.cos(el)]);h,_=ray(HC+d*.4,-d,bb,.45);return HC+d*((np.linalg.norm(h-HC) if h is not None else .1)+add)
    if M.get('cap')=='pilotka':
        N=48;A=[2*math.pi*j/N for j in range(N)];base=[sk(a,.44+.08*math.cos(a),.014) for a in A];b0_=np.array(base);NV=(.018,.021,.034);cx=HC[0];mz=HC[2]
        lv=lambda k_,wx,dy,out:[np.array([cx+(p[0]-cx)*wx+out*math.copysign(1,p[0]-cx)*min(1,abs(p[0]-cx)/.04),p[1]*(1-k_)+k_*(HC[1]+.142+.010*math.cos(a)**2)+dy,mz+(p[2]-mz)*(1+.03*k_)]) for p,a in zip(b0_,A)]
        loft([lv(0,1,0,0),lv(0,1.05,-.003,.003),lv(.30,1.05,0,.005),lv(.58,.93,0,.006),lv(.60,.88,.002,.002),lv(.58,.84,0,-.002),lv(.86,.42,0,0),lv(1.0,.10,-.010,.002),lv(1.0,.02,-.016,0)],CL,NV,HWt,cap=2)
        q=sk(0,.80,.0);zf=max(p[2] for p in lv(.45,1,0,.005));st=[(math.sin(k*math.pi/5)*r_,math.cos(k*math.pi/5)*r_) for k in range(10) for r_ in((.012 if k%2==0 else .005),)];loft([[(x_*k_,HC[1]+.098+y_*k_,zf+z_) for x_,y_ in st] for k_,z_ in((1,.002),(1,.005),(.3,.007))],GL,(.45,.02,.015),HWt,cap=2)
    if M.get('cap')=='headset':
        for sx in(-1,1):
            ear=P[[i for i in hid if P[i,0]*sx>.066 and head[1]+.02<P[i,1]<head[1]+.10]].mean(0);C_=lambda r_,d_,k=1.18:[(ear[0]+sx*d_,ear[1]+math.cos(a)*r_*k,ear[2]+math.sin(a)*r_) for a in np.linspace(0,2*math.pi,26,endpoint=False)]
            loft([C_(.026,-.006),C_(.038,-.004),C_(.041,.004),C_(.036,.010)],CL,(.02,.02,.021),HWt);loft([C_(.034,.008),C_(.036,.013),C_(.034,.026),C_(.026,.031),C_(.010,.032)],GL,(.055,.058,.06),HWt,cap=2)
        tp_=HP[:,1].max();arc=lambda r_,w_:[np.array([math.copysign(abs(math.sin(t))**.85,t)*(ear[0]-.006+r_),ear[1]+.030+(tp_-ear[1]-.030+r_-.006)*math.cos(t)**.9,ear[2]+w_]) for t in np.linspace(-1.5708,1.5708,31)];loft([arc(.024,-.012),arc(.031,-.010),arc(.031,.010),arc(.024,.012)],CL,(.022,.022,.023),HWt,close=False)
        m0=ear+np.array([.024,-.02,.01]);lp_=P[BF[0][0][0]]*0;mt=np.array([.026,head[1]-.028,HP[:,2].max()-.010]);loft([[m0*(1-t)+mt*t+np.array([.030*math.sin(t*3.14),0,0])+np.array([math.sin(q)*.0024,math.cos(q)*.0024,0]) for q in np.linspace(0,2*math.pi,6,endpoint=False)] for t in np.linspace(0,1,11)],GL,(.02,.02,.02),HWt);loft([[mt+np.array([(k_-.5)*.022,math.cos(q)*r_,math.sin(q)*r_]) for q in np.linspace(0,2*math.pi,10,endpoint=False)] for k_,r_ in((0,.002),(.1,.007),(.9,.007),(1,.002))],CL,(.015,.015,.015),HWt)
    # ---- Blender object, colours, rig, weights
    T3=lambda p:(p[0],-p[2],p[1]);me=bpy.data.meshes.new('Sailor');me.from_pydata([T3(p) for p in vs],[],fs);ob=bpy.data.objects.new('Sailor_'+M['n'],me);sc.collection.objects.link(ob);D=sheet(M)
    def mat(n,r,tex=None,nrm=None,m=0):
        q=bpy.data.materials.new(n);q.use_nodes=True;nt=q.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=r;b.inputs['Base Color'].default_value=(1,1,1,1)
        if 'render' in ARG or 'blend' in ARG:
            vc=nt.nodes.new('ShaderNodeVertexColor');vc.layer_name='Col';src=vc.outputs[0]
            if tex and n!='hair':
                t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(tex,check_existing=True);x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;nt.links.new(t.outputs[0],x.inputs[6]);nt.links.new(src,x.inputs[7]);src=x.outputs[2]
            if n=='hair':
                t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(tex,check_existing=True);mm_=nt.nodes.new('ShaderNodeMapRange');mm_.inputs[1].default_value=.04;mm_.inputs[2].default_value=.20;nt.links.new(t.outputs[0],mm_.inputs[0]);nt.links.new(mm_.outputs[0],b.inputs['Alpha']);x=nt.nodes.new('ShaderNodeVectorMath');x.operation='SCALE';g2=nt.nodes.new('ShaderNodeMapRange');g2.inputs[3].default_value=.35;g2.inputs[4].default_value=1.9;nt.links.new(t.outputs[0],g2.inputs[0]);nt.links.new(src,x.inputs[0]);nt.links.new(g2.outputs[0],x.inputs[3]);src=x.outputs[0]
            nt.links.new(src,b.inputs['Base Color'])
            if n=='skin':z1=nt.nodes.new('ShaderNodeTexNoise');z1.inputs['Scale'].default_value=420;z1.inputs['Detail'].default_value=4;bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.22;bp.inputs['Distance'].default_value=.0009;tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Object'],z1.inputs[0]);nt.links.new(z1.outputs[0],bp.inputs['Height']);nt.links.new(bp.outputs[0],b.inputs['Normal']);b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Radius'].default_value=(.012,.005,.003)
            if nrm:t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(nrm,check_existing=True);t.image.colorspace_settings.name='Non-Color';k=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(t.outputs[0],k.inputs[1]);nt.links.new(k.outputs[0],b.inputs['Normal'])
        return q
    for q in(mat('skin',.46,D),mat('cover',.88,HERE+'/tex/cover_color.jpg',HERE+'/tex/cover_normal.jpg'),mat('suit',.88),mat('boots',.36),mat('eye',.06,HERE+'/tex/crew_eye.jpg'),mat('hair',.55,D)):me.materials.append(q)
    l=me.uv_layers.new(name='UVMap').data;l.foreach_set('uv',[c for f in fu for q in f for c in q]);me.polygons.foreach_set('material_index',fm);ca=me.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='CORNER');me.color_attributes.active_color=ca;ca.data.foreach_set('color',[c for f,k in zip(fs,fc) for _ in f for c in(*k,1)]);me.polygons.foreach_set('use_smooth',[True]*len(fs))
    ar=bpy.data.armatures.new('Rig');ao=bpy.data.objects.new('Rig',ar);sc.collection.objects.link(ao);bpy.context.view_layer.objects.active=ao;bpy.ops.object.mode_set(mode='EDIT')
    for b,q in RB.items():
        e_=ar.edit_bones.new(b);h_=cube(q['head'].get('cube_name','joint-ground')[6:] if 'cube_name' in q['head'] else 'ground');tl=cube(q['tail']['cube_name'][6:]) if q['tail'].get('cube_name') else h_+np.array([0,.1,0]);e_.head=T3(h_);e_.tail=T3(tl if np.linalg.norm(tl-h_)>.005 else h_+np.array([0,.03,0]))
    for b,q in RB.items():
        if q['parent']:ar.edit_bones[b].parent=ar.edit_bones[q['parent']]
    bpy.ops.object.mode_set(mode='OBJECT');VB=np.array(vb);VB[VB<.02]=0
    for k in range(len(VB)):o_=np.argsort(VB[k])[:-4];VB[k,o_]=0;s_=VB[k].sum();VB[k]=VB[k]/s_ if s_ else np.eye(len(RB))[bone_ix['spine_02']]
    for b,ix in bone_ix.items():
        g=ob.vertex_groups.new(name=b);[g.add([int(k)],float(VB[k,ix]),'REPLACE') for k in np.nonzero(VB[:,ix])[0]]
    ob.modifiers.new('a','ARMATURE').object=ao;ob.parent=ao
    if 'blend' not in ARG:                                   # the phone version keeps the head whole and thins the rest
        g=ob.vertex_groups.new(name='_d');hb=bone_ix['head'];[g.add([k],0.0 if VB[k,hb]>.3 or (vs[k][1]>neck[1]-.17 and abs(vs[k][0])<.16) else 1.0,'REPLACE') for k in range(len(VB))];d1=ob.modifiers.new('d1','DECIMATE');d1.ratio=.70;d1.vertex_group='_d';d1.vertex_group_factor=1;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_move_to_index(modifier='d1',index=0);bpy.ops.object.modifier_apply(modifier='d1');ob.vertex_groups.remove(ob.vertex_groups['_d'])
    lo=ob.copy();lo.data=ob.data.copy();lo.name='Low_'+M['n'];sc.collection.objects.link(lo);d2=lo.modifiers.new('d','DECIMATE');d2.ratio=.17 if 'blend' in ARG else .22;bpy.context.view_layer.objects.active=lo;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
    ob.data.calc_loop_triangles();lo.data.calc_loop_triangles();print('MAN',M['n'],'tris',len(ob.data.loop_triangles),len(lo.data.loop_triangles),{me.materials[k].name:sum(1 for q in fm if q==k) for k in range(6)})
    if 'blend' in ARG:sc.view_layers[0].update();bpy.data.objects.remove(lo);[i.pack() for i in bpy.data.images if i.filepath];bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/man_{M["n"]}.blend',compress=True);return
    if 'render' in ARG:
        bpy.ops.preferences.addon_enable(module='cycles');sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.render.resolution_x,sc.render.resolution_y=560,720;sc.view_settings.view_transform='AgX';w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.28,.3,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
        L=bpy.data.lights.new('k','AREA');L.energy=130;L.size=.8;o=bpy.data.objects.new('k',L);sc.collection.objects.link(o);o.location=(1.3,-1.8,2.6);o.rotation_euler=(Vector((0,0,1.3))-o.location).to_track_quat('-Z','Y').to_euler();lo.hide_render=True
        for nm,loc,at,ln in(('full',(.95,-2.9,1.35),(0,0,.92),50),('face',(.42,-1.05,1.66*M['h']),(0,-.02,1.52*M['h']),58)):
            c=bpy.data.cameras.new(nm);c.lens=ln;q=bpy.data.objects.new(nm,c);sc.collection.objects.link(q);q.location=loc;q.rotation_euler=(Vector(at)-q.location).to_track_quat('-Z','Y').to_euler();sc.camera=q;sc.render.filepath=f'{OUT}/man_{M["n"]}_{nm}.png';bpy.ops.render.render(write_still=True)
    else:
        for q in me.materials:q.name=q.name.split('.')[0]
        bpy.ops.object.select_all(action='SELECT');bpy.ops.export_scene.gltf(filepath=f'{OUT}/crew_{M["n"]}.glb',export_format='GLB',export_image_format='NONE',export_animations=False,export_skins=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
for M in MEN:
    if not any(a in 'ABCD' for a in ARG) or M['n'] in ARG:build(M)
