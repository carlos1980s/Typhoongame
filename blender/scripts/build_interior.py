"""Interior of the submarine: six linked compartments with ray-traced lighting baked to lightmaps.
+Y = bow, z=0 = deck. The layout is condensed so it plays well on a phone; it is not an engineering drawing."""
import bpy,bmesh,math,os,sys,json,random
from math import sin,cos,pi
from mathutils import Vector as V,Matrix as MX
from mathutils.geometry import tessellate_polygon
HERE=os.path.dirname(os.path.abspath(__file__));OUT=os.path.join(HERE,'..','out');random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
RES=int(os.environ.get('LM',1024));CLAY=os.environ.get('CLAY');SPP=int(os.environ.get('SPP',48))
def img(n,data=False):
    i=bpy.data.images.load(f'{HERE}/tex/{n}.jpg')
    if data:i.colorspace_settings.name='Non-Color'
    return i
IM={}
def mat(name,col=(1,1,1),rough=.5,metal=0,tex=None,nrm=None,emit=0,etex=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Base Color'].default_value=(*col,1)
    if tex:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=IM.setdefault(tex,img(tex))
        if col!=(1,1,1):
            x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;x.inputs[7].default_value=(*col,1);nt.links.new(t.outputs[0],x.inputs[6]);nt.links.new(x.outputs[2],b.inputs['Base Color'])
        else:nt.links.new(t.outputs[0],b.inputs['Base Color'])
    if nrm:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=IM.setdefault(nrm,img(nrm,1));n=nt.nodes.new('ShaderNodeNormalMap');n.inputs[0].default_value=.6;nt.links.new(t.outputs[0],n.inputs[1]);nt.links.new(n.outputs[0],b.inputs['Normal'])
    if emit:b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=emit
    if etex:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=IM.setdefault(etex,img(etex));nt.links.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1
    l=nt.nodes.new('ShaderNodeTexImage');l.name='LM';u=nt.nodes.new('ShaderNodeUVMap');u.uv_map='LM';nt.links.new(u.outputs[0],l.inputs[0])
    return m
P='paint_color';PN='paint_normal'
M=dict(cream=mat('cream',tex=P,nrm=PN,rough=.48),green=mat('green',(.74,.74,.66),tex=P,nrm=PN,rough=.45),dkgreen=mat('dkgreen',(.70,.74,.72),tex=P,nrm=PN,rough=.45),grey=mat('grey',(.60,.63,.60),tex=P,nrm=PN,rough=.45),
 dark=mat('dark',(.085,.10,.105),tex=P,nrm=PN,rough=.42),orange=mat('orange',(.88,.77,.45),tex=P,nrm=PN,rough=.4),blue=mat('blue',(.03,.22,.50),tex=P,nrm=PN,rough=.4),red=mat('red',(.62,.055,.035),rough=.38),yellow=mat('yellow',(.80,.50,.06),rough=.4),
 white=mat('white',(.75,.75,.70),rough=.45),steel=mat('steel',(.55,.57,.58),rough=.28,metal=1),brass=mat('brass',(.72,.50,.20),rough=.26,metal=1),copper=mat('copper',(.62,.32,.20),rough=.32,metal=1),black=mat('black',(.018,.02,.022),rough=.5),
 floor=mat('floor',tex='floor_color',nrm='floor_normal',rough=.42),tread=mat('tread',tex='tread_color',nrm='tread_normal',rough=.38,metal=.6),wood=mat('wood',tex='wood_color',rough=.42),cloth=mat('cloth',(.20,.28,.40),tex='cloth_color',nrm='cloth_normal',rough=.9),leather=mat('leather',(.10,.055,.035),rough=.42),linen=mat('linen',(.80,.80,.74),tex='cloth_color',nrm='cloth_normal',rough=.9),
 panel=mat('panel',tex='panel_color',rough=.36,etex='panel_emit'),tile=mat('tile',(.35,.62,.68),rough=.16),water=mat('water',(.03,.30,.34),rough=.04),glass=mat('glass',(.03,.05,.055),rough=.05),skin=mat('skin',(.62,.38,.27),rough=.55),navy=mat('navy',(.055,.075,.12),rough=.85),hair=mat('hair',(.06,.04,.03),rough=.8),
 rim=mat('rim',(.022,.045,.21),tex=P,nrm=PN,rough=.3),torpc=mat('torpc',(.16,.24,.22),tex=P,nrm=PN,rough=.4),teal=mat('teal',(.030,.21,.30),tex='cloth_color',nrm='cloth_normal',rough=.95),lino=mat('lino',(.20,.27,.37),tex=P,rough=.35),linog=mat('linog',(.085,.20,.135),tex=P,rough=.32),brick=mat('brick',(.30,.11,.075),tex='floor_color',nrm='floor_normal',rough=.4),
 hatch=mat('hatch',(.60,.58,.50),tex=P,nrm=PN,rough=.5),floorg=mat('floorg',(.58,.70,.66),tex='floor_color',nrm='floor_normal',rough=.45),rubber=mat('rubber',(.62,.26,.18),tex='floor_color',nrm='floor_normal',rough=.55),plank=mat('plank',(.62,.50,.42),tex='wood_color',rough=.4),carpet=mat('carpet',(.36,.05,.045),tex='cloth_color',nrm='cloth_normal',rough=.95),curtain=mat('curtain',(.12,.24,.21),tex='cloth_color',nrm='cloth_normal',rough=.95),
 lamp=mat('lamp',(1,.95,.84),emit=5),ember=mat('ember',(1,.42,.12),emit=3),core=mat('core',(.10,.55,1),emit=6),screen=mat('screen',(.01,.03,.028),rough=.12),alarm=mat('alarm',(.55,.03,.02),rough=.3))
MI=list(M)
ROOMS=dict(engine=(-46,-22,3.75,3.55),reactor=(-21,-9,3.25,2.62),control=(-8,8,3.05,2.60),missile=(9,41,3.45,2.85),crew=(42,58,3.45,2.48),torpedo=(59,75,3.60,3.20))
# a submarine is tight: everything beside the aisle moves in by SQ metres, everything overhead is pressed under the lower ceiling
SQ=dict(engine=.55,reactor=.85,missile=.62,crew=.85,torpedo=.62);ZQ=dict(engine=(2.95,5.0,3.38),reactor=(2.05,3.0,2.46),missile=(2.2,5.0,2.70),crew=(2.05,2.85,2.36),torpedo=(2.95,4.0,3.06));SHX=.95
def sqx(room,x,y=99):
    q=SQ.get(room,0)
    if room=='crew' and q and y<49.9:q=1.18
    if room=='reactor' and q and y<-14 and x>3:q=2.15
    return x-math.copysign(q,x) if abs(x)>SHX else x
def sqz(room,z):
    if room not in ZQ:return z
    a,o,n=ZQ[room];return a+(z-a)*(n-a)/(o-a) if z>a else z
class sqoff:
    def __enter__(s):s.a=dict(SQ);s.b=dict(ZQ);SQ.clear();ZQ.clear()
    def __exit__(s,*_):SQ.update(s.a);ZQ.update(s.b)
ORDER=['engine','reactor','control','missile','crew','torpedo']
OBST={r:[] for r in ROOMS};DYN={r:[] for r in ROOMS};LIGHTS=[]
def cell(i,j,w=1,h=1):return (i/4,1-(j+h)/4,(i+w)/4,1-j/4)       # atlas cell -> uv rect
class B:
    """accumulates one mesh; T is the current local transform"""
    def __init__(s,name,room,origin=(0,0,0)):s.n=name;s.room=room;s.v=[];s.f=[];s.m=[];s.uv=[];s.T=MX();s.o=V((sqx(room,origin[0],origin[1]),origin[1],origin[2]))
    def add(s,m,vs,fs,uvs=None,k=.5):
        b=len(s.v);w=[s.T@V(p) for p in vs]
        if s.room in SQ:
            x0,x1=min(p.x for p in w),max(p.x for p in w);z0,z1=min(p.z for p in w),max(p.z for p in w);cx,cz=(x0+x1)/2,(z0+z1)/2;d_=V((sqx(s.room,cx,sum(p.y for p in w)/len(w))-cx,0,(sqz(s.room,cz)-cz) if z0>ZQ[s.room][0]-.02 else 0));w=[p+d_ for p in w]
        s.v+=w
        for i,f in enumerate(fs):
            s.f.append([b+q for q in f]);s.m.append(MI.index(m))
            if uvs:s.uv.append([uvs[i][j] for j in range(len(f))])
            else:
                p=[w[q] for q in f];n=(p[1]-p[0]).cross(p[2]-p[0]);a=max(range(3),key=lambda i:abs(n[i]));s.uv.append([{0:(q.y*k,q.z*k),1:(q.x*k,q.z*k),2:(q.x*k,q.y*k)}[a] for q in p])
    def box(s,m,c,z,b=.015,k=.5):
        h=[q/2 for q in z];b=min(b,*[q*.45 for q in h]);ix={};vs=[]
        for x in(-1,1):
            for y in(-1,1):
                for q in(-1,1):
                    g=(x,y,q)
                    for a in range(3):ix[g,a]=len(vs);vs.append([c[i]+g[i]*(h[i]-(0 if i==a else b)) for i in range(3)])
        F=[]
        for a in range(3):
            u,w=(a+1)%3,(a+2)%3
            for sg in(-1,1):
                def G(p,q):g=[0]*3;g[a]=sg;g[u]=p;g[w]=q;return tuple(g)
                r=[ix[G(-1,-1),a],ix[G(1,-1),a],ix[G(1,1),a],ix[G(-1,1),a]];F.append(r if sg>0 else r[::-1])
            for p in(-1,1):
                for q in(-1,1):
                    def G(t):g=[0]*3;g[a]=t;g[u]=p;g[w]=q;return tuple(g)
                    r=[ix[G(-1),u],ix[G(1),u],ix[G(1),w],ix[G(-1),w]];F.append(r if p*q>0 else r[::-1])
        for g in {k_[0] for k_ in ix}:
            r=[ix[g,0],ix[g,1],ix[g,2]];F.append(r if g[0]*g[1]*g[2]>0 else r[::-1])
        O=V(c)
        for i,f in enumerate(F):
            q=[V(vs[j]) for j in f]
            if (q[1]-q[0]).cross(q[2]-q[0]).dot(sum(q,V())/len(q)-O)<0:F[i]=f[::-1]
        s.add(m,vs,F,None,k)
    def pad(s,m,c,z,e=.42,n=28,l=14,k=1.5):
        """stuffed cushion (superellipsoid)"""
        f=lambda v,q:math.copysign(abs(v)**q,v);vs=[];F=[]
        for i in range(l+1):
            t=-pi/2+pi*i/l
            for j in range(n):u=2*pi*j/n;vs.append((c[0]+z[0]/2*f(cos(t),e)*f(cos(u),e),c[1]+z[1]/2*f(cos(t),e)*f(sin(u),e),c[2]+z[2]/2*f(sin(t),e*1.6)))
        for i in range(l):F+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
        s.add(m,vs,F,None,k)
    def quad(s,m,c,r,u,w,h,uv=(0,0,1,1)):
        c,r,u=V(c),V(r).normalized()*w/2,V(u).normalized()*h/2
        s.add(m,[c-r-u,c+r-u,c+r+u,c-r+u],[(0,1,2,3)],[[(uv[0],uv[1]),(uv[2],uv[1]),(uv[2],uv[3]),(uv[0],uv[3])]])
    def lathe(s,m,o,ax,prof,n=16,k=.5):
        ax=V(ax).normalized();a=ax.orthogonal().normalized();b=ax.cross(a);o=V(o);vs=[];F=[]
        for r,h in prof:vs+=[o+ax*h+(a*cos(2*pi*i/n)+b*sin(2*pi*i/n))*r for i in range(n)]
        for j in range(len(prof)-1):F+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
        if prof[0]!=prof[-1]:
            if prof[0][0]>0:F.append(tuple(range(n))[::-1])
            if prof[-1][0]>0:F.append(tuple((len(prof)-1)*n+i for i in range(n)))
        s.add(m,vs,F,None,k)
    def cyl(s,m,a,b,r,n=12):a,b=V(a),V(b);s.lathe(m,a,b-a,[(r,0),(r,(b-a).length)],n)
    def tube(s,m,pts,r,n=8):
        pts=[V(p) for p in pts];vs=[];F=[];up=None
        for i,p in enumerate(pts):
            d=((pts[i+1]-p).normalized() if i<len(pts)-1 else V())+((p-pts[i-1]).normalized() if i else V());d.normalize()
            a=(up-d*up.dot(d)).normalized() if up else d.orthogonal().normalized();up=a;b=d.cross(a);vs+=[p+(a*cos(2*pi*j/n)+b*sin(2*pi*j/n))*r for j in range(n)]
        for i in range(len(pts)-1):F+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
        s.add(m,vs,F)
    def pipe(s,m,pts,r,fl='steel',step=2.4,n=10):
        """pipe with rounded elbows, colour bands and hangers"""
        if m in('blue','red','cream','copper') and r<.2:fl='blue' if m!='red' else 'red';m='cream' if m!='copper' else 'white'
        q=[V(pts[0])]
        for i in range(1,len(pts)-1):
            a,b,c=V(pts[i-1]),V(pts[i]),V(pts[i+1]);e=min(r*3,(b-a).length*.45,(c-b).length*.45);p,o=b+(a-b).normalized()*e,b+(c-b).normalized()*e
            q+=[(1-t)**2*p+2*t*(1-t)*b+t*t*o for t in(0,.25,.5,.75,1)]
        q.append(V(pts[-1]));s.tube(m,q,r,n)
        for a,b in zip(pts,pts[1:]):
            a,b=V(a),V(b);L=(b-a).length;d=(b-a).normalized();t=step*.5
            while t<L-r*3:s.lathe(fl,a+d*t,d,[(r*1.55,-.03),(r*1.55,.03)],n);t+=step
    def ring(s,m,c,ax,R,r,n=20,k=6):
        ax=V(ax).normalized();a=ax.orthogonal().normalized();b=ax.cross(a);c=V(c);vs=[];F=[]
        for i in range(n):
            d=a*cos(2*pi*i/n)+b*sin(2*pi*i/n);vs+=[c+d*(R+r*cos(2*pi*j/k))+ax*r*sin(2*pi*j/k) for j in range(k)]
        for i in range(n):F+=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for j in range(k)]
        s.add(m,vs,F)
    def wheel(s,c,ax,R=.13,m='blue',spokes=4):
        if m=='red' and random.random()<.75:m='blue'
        ax=V(ax).normalized();c=V(c);a=ax.orthogonal().normalized();b=ax.cross(a);s.cyl('steel',c-ax*R*.9,c+ax*.02,R*.10,6);s.lathe('steel',c-ax*R*.9,ax,[(R*.34,-.02),(R*.34,R*.25)],8);s.ring(m,c,ax,R,R*.11,16,5)
        for i in range(spokes):d=a*cos(2*pi*i/spokes+.4)+b*sin(2*pi*i/spokes+.4);s.cyl(m,c,c+d*R,R*.075,5)
    def gauge(s,c,ax,r,i=None):
        ax=V(ax).normalized();c=V(c);s.lathe('white' if r<.13 else 'grey',c,ax,[(r*1.14,-.05),(r*1.24,.0),(r*1.2,.03),(r*1.02,.026)],24);s.lathe('black',c,ax,[(r*1.02,.0),(r*1.02,.027),(r*.96,.024)],20);i=random.randrange(16) if i is None else i
        up=V((0,0,1));rt=up.cross(ax);n=20;u0,v0,u1,v1=cell(3,2);cu=u0+(i%4+.5)/16;cv=v1-(i//4+.5)/16
        s.add('panel',[c+ax*.0325+(rt*cos(2*pi*j/n)+up*sin(2*pi*j/n))*r for j in range(n)],[tuple(range(n))],[[(cu+cos(2*pi*j/n)*.0258,cv+sin(2*pi*j/n)*.0258) for j in range(n)]])
    def cab(s,c,yaw,w,h,d,cl,m='green',t=0):
        """cabinet standing at c (floor centre of the back edge), front faces local -Y"""
        O=s.T;s.T=O@MX.Translation(c)@MX.Rotation(yaw,4,'Z');s.box(m,(0,-d/2,h/2),(w,d,h),.02);s.box('black',(0,-d/2+.02,.05),(w*.96,d*.98,.1),.005)
        if cl:s.quad('panel',(0,-d-.004,h/2+t),(1,0,0),(0,0,1),w*.93,min(h*.9,w*.93*(cl[3]-cl[1])/(cl[2]-cl[0])),cl)
        s.T=O
    def seat(s,c,yaw):
        O=s.T;s.T=O@MX.Translation(c)@MX.Rotation(yaw,4,'Z');s.lathe('steel',(0,0,0),(0,0,1),[(.26,0),(.26,.03),(.05,.06),(.05,.40)],14);s.lathe('black',(0,0,.36),(0,0,1),[(.07,0),(.16,.04),(.16,.05)],14);s.pad('teal',(0,.01,.46),(.54,.52,.17));s.pad('teal',(0,-.25,.80),(.54,.15,.62));[s.pad('teal',(x_,-.04,.62),(.11,.44,.24),.4) for x_ in(-.29,.29)];s.tube('steel',[(0,-.05,.42),(0,-.30,.43),(0,-.34,.55),(0,-.32,.80)],.018,8)
        s.T=O
    def done(s,sm=42):
        me=bpy.data.meshes.new(s.n);me.from_pydata([tuple(p-s.o) for p in s.v],[],s.f)
        for k in MI:me.materials.append(M[k])
        me.polygons.foreach_set('material_index',s.m);l=me.uv_layers.new(name='UVMap').data
        i=0
        for u in s.uv:
            for q in u:l[i].uv=q;i+=1
        me.validate();o=bpy.data.objects.new(s.n,me);sc.collection.objects.link(o);o.location=s.o
        bm=bmesh.new();bm.from_mesh(me)
        for f in bm.faces:f.smooth=True
        for e in bm.edges:
            if len(e.link_faces)!=2 or e.calc_face_angle(0)>math.radians(sm):e.smooth=False
        bm.to_mesh(me);bm.free();o['room']=s.room;DYN[s.room].append(o);return o
def dyn(name,room,origin):return B(name,room,origin)
def screen(name,room,T,c,r,u,w,h):
    b=B('Screen_'+name,room);b.T=T.copy();b.quad('screen',c,r,u,w,h);b.done()
def area(loc,size,power,col=(1,.93,.80),rot=(0,0,0)):
    l=bpy.data.lights.new('A','AREA');l.shape='RECTANGLE';l.size,l.size_y=size;l.energy=power*1.5;l.color=col;o=bpy.data.objects.new('A',l);rm_=next((k for k,q in ROOMS.items() if q[0]<=loc[1]<=q[1]),'');o.location=(sqx(rm_,loc[0],loc[1]),loc[1],sqz(rm_,loc[2])-(.13 if sqz(rm_,loc[2])!=loc[2] else 0));o.rotation_euler=rot;sc.collection.objects.link(o)
def rrect(w,z0,z1,r,n=9):
    p=[];w/=2
    for cx,cz,a0 in((w-r,z0+r,-pi/2),(w-r,z1-r,0),(-w+r,z1-r,pi/2),(-w+r,z0+r,pi)):p+=[(cx+r*cos(a0+pi/2*i/n),cz+r*sin(a0+pi/2*i/n)) for i in range(n+1)]
    return p
DOOR0=rrect(1.86,.20,2.06,.93);KD=.70;DZ=1.02;DM=lambda yy=0:MX.Translation((0,yy,DZ))@MX.Diagonal((KD,1,KD,1))@MX.Translation((0,-yy,-1.13));DOOR=[(x*KD,(z-1.13)*KD+DZ) for x,z in DOOR0]
def section(hw,h,i=0):
    p=[(hw*.90-i,0)]
    for a in range(9):t=a/8;ang=-.45+t*(pi/2-.1+.45);p.append(((hw-i)*max(0,cos(ang))**.62 if a<8 else hw*.42,(h*.42)+(h*.58-i)*sin(ang) if ang>0 else h*.42+(h*.42)*sin(ang)/sin(.45)*.8))
    p.append((0,h-i));q=p[:-1]+[(0,h-i)]+[(-x,z) for x,z in p[:-1]][::-1];return q
def dress(b,name,yy,sg):
    """valves, risers, boxes and notices crowded round every hatch"""
    q=random.Random(hash((name=='x',round(yy*10)))&0xffff);_,_,hw,h=ROOMS[name];Y=yy+sg*.05
    for s_ in(-1,1):
        for i in range(7):
            x=s_*(.98+i*.17+q.uniform(-.03,.03));ztop=h*.42+(h*.58)*math.sqrt(max(0,1-(abs(x)/hw)**3));z0=q.choice((.05,.05,.9,1.3));r=q.choice((.022,.03,.036,.045))
            if s_<0 and sg>0 and abs(x)<1.25:continue
            if abs(x)>hw*.86:break
            b.tube('white',[(x,Y+sg*.03,z0),(x,Y+sg*.03,ztop-.1)],r,8)
            for z in(z0+.35,ztop-.45):b.lathe('blue',(x,Y+sg*.03,z),(0,0,1),[(r*1.12,-.05),(r*1.12,.05)],8)
            if q.random()<.45:b.wheel((x,Y+sg*.16,q.uniform(.8,1.7)),(0,sg,0),.065,q.choice(('blue','red')))
            elif q.random()<.6:z=q.uniform(1.0,1.75);b.box(q.choice(('orange','white','grey')),(x,Y+sg*.10,z),(.20,.12,.24),.02);b.quad('panel',(x,Y+sg*.163,z),(-sg,0,0),(0,0,1),.15,.15,cell(q.randrange(4),0))
    for x in(-.62,.62):b.box('orange',(x,Y+sg*.05,DZ+KD*1.11+.12),(.26,.12,.17),.02);b.tube('white',[(x,Y+sg*.05,DZ+KD*1.11+.2),(x*1.1,Y+sg*.05,h-.12)],.016,6)
def shell(b,name,fl='floor',wall='cream',low='green',rib=1.6):
    y0,y1,hw,h=ROOMS[name];S=section(hw,h);n=len(S);k=max(2,int((y1-y0)/1.6));vs=[];F=[];Fl=[]
    for i in range(k+1):vs+=[(x,y0+(y1-y0)*i/k,z) for x,z in S]
    for i in range(k):
        for j in range(n-1):(Fl if (S[j][1]+S[j+1][1])/2<h*.30 else F).append((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1)[::-1])
    b.add(wall,vs,F);b.add(low,vs,Fl);w=S[0][0]
    b.add(fl,[(-w,y0,0),(w,y0,0),(w,y1,0),(-w,y1,0)],[(0,1,2,3)],None,.55)
    I=section(hw,h,.16);y=y0+rib/2
    while y<y1:                                   # ring frames
        R=[]
        for dy in(-.035,.035):
            for q in(S,I):R+=[(x,y+dy,z) for x,z in q]
        f=[]
        for j in range(n-1):a=j;f+=[(n+a,n+a+1,3*n+a+1,3*n+a),(a,a+1,n+a+1,n+a),(2*n+a,3*n+a,3*n+a+1,2*n+a+1)]
        b.add(wall,R,f);T=[(x,y+dy,z) for dy in(-.09,.09) for x,z in I];b.add(wall,T,[(j,j+1,n+j+1,n+j) for j in range(n-1)]);y+=rib
    for yy,sg,nm in((y0,1,ORDER.index(name)-1),(y1,-1,ORDER.index(name)+1)):   # bulkheads
        has=0<=nm<len(ORDER);poly=[[V((x,z,0)) for x,z in S]]
        if has:poly.append([V((x,z,0)) for x,z in DOOR])
        pts=[p for q in poly for p in q];tri=tessellate_polygon(poly);b.add(wall,[(p.x,yy,p.y) for p in pts],[t if sg<0 else t[::-1] for t in tri] if 1 else tri)
        if has:
            DR_=DOOR;O0=b.T;b.T=O0@DM(yy);m=len(DOOR0);co=rrect(2.22,.02,2.24,1.11)
            for a_,b_,d0,d1 in((DOOR0,co,.14,.14),(co,co,.14,0)):
                b.add('rim',[(x,yy+sg*d0,z) for x,z in a_]+[(x,yy+sg*d1,z) for x,z in b_],[(j,(j+1)%m,m+(j+1)%m,m+j) for j in range(m)])
            half=yy-sg*.5;b.add('rim',[(x,yy+sg*.14,z) for x,z in DOOR0]+[(x,half,z) for x,z in DOOR0],[(j,(j+1)%m,m+(j+1)%m,m+j) for j in range(m)])
            b.box('lino',(0,yy-sg*.25,.21),(.95,.5,.03),.005);b.box('rim',(0,yy+sg*.20,.10),(1.0,.20,.16),.02)
            for q in range(12):a_=2*pi*q/12+.26;b.box('rim',(cos(a_)*1.03,yy+sg*.18,1.13+sin(a_)*1.03),(.13,.09,.13),.02)
            if sg>0:                               # dished door swung right back: white inside, navy edge, black sector, handles
                O=b.T;b.T=O0@MX.Translation((-1.12*KD,yy+.16,DZ-1.13*KD))@MX.Rotation(math.radians(-80),4,'Z')@MX.Scale(KD,4);c_=(-.98,.10,1.13)
                b.lathe('rim',c_,(0,-1,0),[(.98,-.04),(1.0,.0),(1.0,.07),(.93,.10)],40);b.lathe('white',c_,(0,-1,0),[(.93,.10),(.90,.06),(.55,-.02),(0,-.04)],40);b.lathe('white',c_,(0,1,0),[(.98,.04),(.80,.12),(.40,.19),(0,.21)],40)
                w_=[(c_[0]+sin(t_)*r_,c_[1]-(.062 if r_>.8 else .012),c_[2]+cos(t_)*r_) for r_ in(.20,.88) for t_ in(.55,.85,1.15,1.45)];b.add('black',w_,[(k_,k_+1,k_+5,k_+4) for k_ in range(3)]+[(k_+4,k_+5,k_+1,k_) for k_ in range(3)])
                b.tube('black',[(c_[0]-.42,c_[1]-.03,1.0),(c_[0]-.42,c_[1]-.13,1.0),(c_[0]-.42,c_[1]-.13,1.3),(c_[0]-.42,c_[1]-.03,1.3)],.022,8);b.tube('steel',[(c_[0]+.62,c_[1]-.03,.72),(c_[0]+.62,c_[1]-.16,.72),(c_[0]+.30,c_[1]-.16,.55)],.026,8);b.box('white',(c_[0]-.35,c_[1]-.04,1.62),(.36,.03,.28),.01)
                for z in(.62,1.64):b.box('rim',(.02,.08,z),(.26,.08,.14),.02)
                b.T=O;OBST[name].append((-1.10,-.74,yy,yy+1.45))
            b.T=O0;dress(b,name,yy,sg)
            u=cell(0,3);i={'engine':5,'reactor':4,'control':0,'missile':1,'crew':2,'torpedo':3}[ORDER[nm]];H=(u[3]-u[1])/12
            b.quad('panel',(0,yy+sg*.02,min(DZ+1.11*KD+.16,h-.17)),(-sg,0,0),(0,0,1),1.2,.10,(u[0],u[3]-H*(i+1),u[2],u[3]-H*i))
def tubes(b,name,pos,rot=0,pw=60,L=1.3):
    for x,y,z in pos:
        b.box('white',(x,y,z+.05),(.30,L+.1,.08),.02)
        for d in(-.07,.07):b.cyl('lamp',(x+d,y-L/2,z-.01),(x+d,y+L/2,z-.01),.022,8)
        area((x,y,z-.06),(.26,L),pw)
def cables(b,y0,y1,x,z,n=5,m='black',w=.05):
    for i in range(n):
        o=(i-n/2)*w;b.tube(m if i%3 else 'grey',[(x+o,y0+(y1-y0)*t/14,z-.03*abs(sin(t*pi/2))+random.uniform(-.008,.008)) for t in range(15)],w*.42,6)
    y=y0+.5
    while y<y1:b.box('steel',(x,y,z+.02),(n*w+.1,.05,.02),.004);b.box('steel',(x,y,z-.055),(n*w+.1,.05,.012),.004);y+=1.6
def desk(b,room,c,yaw,w,cl,screens=(),strip=True,h=1.55):
    """operator console, operator sits on the local -Y side"""
    O=b.T;b.T=O@MX.Translation(c)@MX.Rotation(yaw,4,'Z');T=b.T
    b.box('dkgreen',(0,.38,.36),(w,.62,.72),.03);b.box('black',(0,.10,.04),(w*.96,.1,.08),.005)
    y0,z0,y1,z1=-.10,.74,.42,.86;b.add('dkgreen',[(-w/2,y0,z0),(w/2,y0,z0),(w/2,y1,z1),(-w/2,y1,z1),(-w/2,y0,z0-.09),(w/2,y0,z0-.09),(w/2,y1,z1-.2),(-w/2,y1,z1-.2)],[(0,1,2,3),(4,5,1,0),(7,6,5,4),(4,0,3,7),(1,5,6,2)])
    k=max(1,round(w/1.0));sl=V((0,y1-y0,z1-z0))
    for i in range(k):b.quad('panel',(-w/2+w*(i+.5)/k,(y0+y1)/2-.01,(z0+z1)/2+.005),(1,0,0),sl,w/k*.95,.47,(cl[0],cl[3]-.131,cl[2],cl[3]) if i%2==0 else (cl[0],cl[1]+.002,cl[2],cl[1]+.119))
    b.box('dkgreen',(0,.66,(z1+h)/2-.05),(w,.42,h-z1+.1),.03);b.box('dkgreen',(0,.56,h+.05),(w+.04,.72,.08),.025)
    n=len(screens);sw=min(.62,w/max(1,n)-.1)
    for i,s in enumerate(screens):
        x=-w/2+w*(i+.5)/n;z=z1+.09+sw*.75/2
        b.box('black',(x,.435,z),(sw+.08,.04,sw*.75+.08),.015);screen(s,room,T,(x,.411,z),(1,0,0),(0,0,1),sw,sw*.75)
    if strip and h-z1>.62:
        m=int(w/.21)
        for i in range(m):b.gauge((-w/2+w*(i+.5)/m,.445,h-.085),(0,-1,0),.062)
    b.T=O
SK={}
def man(room,c,yaw,pose='sit',cap=1,turn=0):
    J=dict(sit=dict(pel=(0,0,.60),chest=(0,.05,1.02),neck=(0,.07,1.24),shL=(-.19,.05,1.17),elL=(-.25,.22,.96),haL=(-.17,.48,.92),hip=.11,kn=(.13,.42,.58),an=(.13,.40,.12),toe=(.13,.56,.07)),
     stand=dict(pel=(0,0,.98),chest=(0,.0,1.34),neck=(0,.02,1.55),shL=(-.20,.0,1.48),elL=(-.27,-.04,1.20),haL=(-.22,.14,1.02),hip=.10,kn=(.11,.03,.53),an=(.11,-.02,.11),toe=(.11,.14,.06)),
     work=dict(pel=(0,0,.98),chest=(0,.06,1.33),neck=(0,.10,1.54),shL=(-.20,.05,1.46),elL=(-.26,.28,1.27),haL=(-.16,.50,1.33),hip=.10,kn=(.11,.05,.53),an=(.11,-.02,.11),toe=(.11,.14,.06)))[pose]
    mir=lambda p:(-p[0],p[1],p[2]);vs=[];ed=[];rd=[]
    def a(p,r,par=None):
        vs.append(p);rd.append(r)
        if par is not None:ed.append((par,len(vs)-1))
        return len(vs)-1
    pe=a(J['pel'],(.150,.115));mid=a(tuple((V(J['pel'])+V(J['chest']))/2+V((0,.01,0))),(.140,.105),pe);ch=a(J['chest'],(.165,.115),mid);nk=a(J['neck'],(.055,.055),ch)
    hands=[]
    for s in(0,1):
        f=(lambda p:p) if s==0 else mir;sh=a(f(J['shL']),(.078,.074),ch);el=a(f(J['elL']),(.050,.050),sh);ha=a(f(J['haL']),(.036,.034),el);hands.append((f(J['elL']),f(J['haL'])))
        g=1 if s else -1;hp=a((g*J['hip'],J['pel'][1]+.02,J['pel'][2]-.03),(.098,.098),pe);kn=a((g*J['kn'][0],*J['kn'][1:]),(.070,.070),hp);a((g*J['an'][0],*J['an'][1:]),(.050,.050),kn)
    me=bpy.data.meshes.new('sk');me.from_pydata(vs,ed,[]);o=bpy.data.objects.new('sk',me);sc.collection.objects.link(o);o.modifiers.new('s','SKIN').use_smooth_shade=True;o.modifiers.new('d','SUBSURF').levels=2
    for i,r in enumerate(rd):me.skin_vertices[0].data[i].radius=r
    me.skin_vertices[0].data[0].use_root=True;e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    b=B('Crew_%d'%len([1 for q in DYN.values() for w in q if w.name.startswith('Crew')]),room,c);b.T=MX.Translation(c)@MX.Rotation(yaw,4,'Z')
    b.add('navy',[tuple(v.co) for v in e.vertices],[tuple(p.vertices) for p in e.polygons]);bpy.data.objects.remove(o)
    B0=b.T;N=V(J['neck']);b.T=B0@MX.Translation(N)@MX.Rotation(turn,4,'Z')
    def ball(m,c,r,n=14,k=9,lo=0,hi=1):
        vs=[];F=[]
        for i in range(k+1):t=pi*(lo+(hi-lo)*i/k);vs+=[(c[0]+r[0]*sin(t)*cos(2*pi*j/n),c[1]+r[1]*sin(t)*sin(2*pi*j/n),c[2]+r[2]*cos(t)) for j in range(n)]
        for i in range(k):F+=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for j in range(n)]
        b.add(m,vs,F)
    b.cyl('skin',(0,0,-.05),(0,.01,.09),.052,10);ball('skin',(0,.025,.155),(.074,.092,.108));ball('skin',(0,.045,.09),(.052,.062,.05));ball('skin',(0,.116,.145),(.013,.02,.022),8,6)
    for x in(-.075,.075):ball('skin',(x,.015,.15),(.012,.022,.030),8,6)
    for x in(-.028,.028):ball('black',(x,.108,.168),(.010,.007,.006),8,5);b.box('hair',(x,.112,.186),(.03,.008,.006),.002)
    ball('hair',(0,.008,.172),(.080,.094,.102),14,7,0,.56)
    if cap:b.box('navy',(0,.012,.258),(.105,.225,.075),.034);b.box('red',(0,.122,.262),(.016,.006,.016),.003)
    if pose=='sit' and cap:b.ring('black',(0,.01,.17),(0,1,0),.100,.010,16,5);[b.lathe('black',(x,.01,.15),(1,0,0),[(.036,-.016),(.036,.016)],10) for x in(-.088,.088)]
    b.T=B0
    for p,q in hands:d=(V(q)-V(p)).normalized();O=V(q)+d*.05;ball('skin',O,(.034,.046,.026),8,6)
    for g in(-1,1):t=J['toe'];an=J['an'];b.box('black',(g*an[0],(an[1]+t[1])/2+.02,.055),(.095,.28,.10),.035)
    b.v=[p for p in b.v];r=b.done(181 if 0 else 75);return r

# ================================================================ control room
exec(open(HERE+'/control.py').read())
# ================================================================ missile compartment
R_='missile';b=B('Room_missile',R_);shell(b,R_,fl='lino',low='cream');tubes(b,R_,[(0,y,4.78) for y in range(11,41,4)],pw=95,L=1.8);tubes(b,R_,[(x,y,2.75) for x in(-1.35,1.35) for y in(13.7,19.9,26.1,32.3,38.5)],pw=20,L=.9)
nc=cell(1,3)
for i in range(10):
    y=39.0-i*3.1
    for s,x in(('P',-2.75),('S',2.75)):
        g=1 if x<0 else -1;n=i*2+(1 if x<0 else 2)
        b.lathe('orange',(x,y,0),(0,0,1),[(1.16,0),(1.16,.14),(1.08,.16),(1.08,1.02),(1.13,1.04),(1.13,1.14),(1.08,1.16),(1.08,2.9),(1.14,2.92),(1.14,3.06),(1.08,3.08),(1.08,5.0)],56);[b.lathe('dark',(x,y,z_),(0,0,1),[(1.084,-.012),(1.092,0),(1.084,.012)],56) for z_ in(.62,1.62,2.24,3.9)]
        for q in range(20):
            a=2*pi*q/20
            if cos(a)*g>-.35:
                for z in(.17,1.17,3.09):b.lathe('steel',(x+cos(a)*1.12,y+sin(a)*1.12,z-.01),(0,0,1),[(.022,0),(.022,.028)],6)
        fx=x+g*1.09;b.lathe('hatch',(fx-g*.10,y,1.98),(g,0,0),[(.42,0),(.42,.13),(.36,.16),(.12,.18)],24)
        for q in range(10):a=2*pi*q/10;b.lathe('steel',(fx+g*.03,y+cos(a)*.38,1.98+sin(a)*.38),(g,0,0),[(.02,0),(.02,.02)],6)
        b.wheel((fx+g*.22,y,1.98),(g,0,0),.15,'steel')
        for q,a_ in enumerate((-.62,.62)):                          # conduit, junction boxes and hazard plates on the tube wall
            dx,dy=g*cos(a_),sin(a_);o_=lambda r_,z_:(x+dx*r_,y+dy*r_,z_);b.tube('black',[o_(1.11,.2),o_(1.11,1.4),o_(1.13,2.0),o_(1.11,4.8)],.02,6);b.tube('black',[(x+g*cos(a_+.05)*1.11,y+sin(a_+.05)*1.11,.2),(x+g*cos(a_+.05)*1.11,y+sin(a_+.05)*1.11,4.8)],.014,6)
            for z_ in(.8,1.9,2.6,3.6):b.lathe('steel',o_(1.10,z_),(dx,dy,0),[(.045,0),(.045,.05),(.02,.06)],8)
            b.lathe('grey',o_(1.06,1.5 if q else 2.35),(dx,dy,0),[(.12,0),(.12,.12),(.10,.14)],4 if q else 16);b.wheel(o_(1.26,1.5 if q else 2.35),(dx,dy,0),.07,'red' if q else 'yellow')
        hz=cell(3,3);b.quad('panel',(fx+g*.012,y,.80),(0,g,0),(0,0,1),.78,.10,(hz[0],hz[3]-.02,(hz[0]+hz[2])/2,hz[3]-.004))
        u0,v0,u1,v1=nc;k=n-1;cu=u0+(k%5)*205/4096;cv=v1-(k//5)/16;b.box('white',(fx+g*.02,y,2.68),(.03,.38,.46),.01);b.quad('panel',(fx+g*.038,y,2.68),(0,g,0),(0,0,1),.34,.42,(cu,cv-1/16,cu+205/4096,cv))
        b.box('grey',(fx+g*.03,y-.0,1.24),(.12,.62,.30),.02);[b.gauge((fx+g*.092,y+d,1.27),(g,0,0),.075) for d in(-.2,0)]
        l=dyn(f'TubeLamp_{s}{i+1:02d}',R_,(fx+g*.10,y+.2,1.27));l.lathe('alarm',(fx+g*.09,y+.2,1.27),(g,0,0),[(.05,0),(.045,.03),(.02,.045)],12);l.done()
        b.pipe('blue',[(x+g*.35,y+1.42,0),(x+g*.35,y+1.42,4.6)],.05,n=8);b.pipe('red',[(x+g*.6,y+1.5,0),(x+g*.6,y+1.5,3.6),(x-g*.6,y+1.5,3.6)],.035,n=8);b.wheel((x+g*.9,y+1.42,1.2),(g,0,0),.09,'blue')
for x in(-1.25,1.25):b.pipe('steel',[(x,9.1,3.35),(x,40.9,3.35)],.09,n=10);b.pipe('cream',[(x*.72,9.1,3.7),(x*.72,40.9,3.7)],.12,n=10);cables(b,9.1,40.9,x*1.18,3.05,4)
for x in(-1.42,1.42):
    b.cyl('yellow',(x,9.6,1.02),(x,40.4,1.02),.022,6)
OBST[R_]+=[(-4.5,-1.36,9,41),(1.36,4.5,9,41)];b.done()
# ================================================================ crew quarters
R_='crew';b=B('Room_crew',R_);shell(b,R_,fl='linog',wall='cream',low='wood');tubes(b,R_,[(0,y,2.72) for y in(43.8,47.2,50.6,54,57)],pw=30);cables(b,42.1,57.9,-1.0,2.62,4);b.pipe('cream',[(.95,42.1,2.66),(.95,57.9,2.66)],.07)
for k in range(2):
    y=43.7+k*2.15
    for z in(.35,1.08,1.81):
        b.box('wood',(-3.05,y,z),(1.0,2.0,.08),.015);b.box('linen',(-3.05,y,z+.10),(.90,1.90,.13),.05);b.box('cloth',(-3.05,y-.28,z+.17),(.93,1.30,.07),.03);b.box('linen',(-3.05,y+.72,z+.21),(.62,.36,.12),.05);b.box('wood',(-2.55,y,z+.14),(.04,1.9,.16),.01);b.lathe('lamp',(-3.5,y+.85,z+.55),(1,0,0),[(.04,0),(.04,.05)],8)
    for yy in(-1.02,1.02):b.box('wood',(-3.05,y+yy,1.25),(1.05,.05,2.5),.01)
    for q in range(5):b.cyl('steel',(-2.5,y+.95-.0,.35+q*.38),(-2.5,y+.65,.35+q*.38),.013,6)
OBST[R_].append((-4.3,-2.4,42,47.1))
for s_ in(-1,1):
    y=42.4
    while y<57.8:
        if not(s_>0 and 51.7<y<58):
            b.box('wood',(s_*3.93,y+.52,1.36),(.05,1.02,2.10),.004);b.box('steel',(s_*3.90,y,1.36),(.02,.025,2.10),.002)
        y+=1.05
b.box('carpet',(2.7,45.0,.008),(2.6,3.3,.016),.004)
for y in(42.55,44.8,47.05):                       # cabin walls, bunks curtained off
    b.box('wood',(-2.42,y,1.28),(.10,.12,2.56),.015)
b.box('wood',(-2.42,44.8,2.45),(.12,4.6,.16),.015);b.cyl('brass',(-2.36,42.6,2.33),(-2.36,47.0,2.33),.014,8)
for c0,c1 in((42.62,43.25),(44.45,44.98),(46.5,47.0)):
    n_=int((c1-c0)*34);b.add('curtain',[(-2.36+.045*sin(i*1.25)+.01*sin(i*3.1),c0+(c1-c0)*i/n_,z) for z in(.12,1.2,2.31) for i in range(n_+1)],[(r*(n_+1)+i,r*(n_+1)+i+1,(r+1)*(n_+1)+i+1,(r+1)*(n_+1)+i) for r in range(2) for i in range(n_)]+[(r*(n_+1)+i,(r+1)*(n_+1)+i,(r+1)*(n_+1)+i+1,r*(n_+1)+i+1) for r in range(2) for i in range(n_)])
for x0,x1 in((1.0,3.9),(-3.9,-1.0)):              # panelled lower ceiling with battens
    b.box('hatch',((x0+x1)/2,46.6 if x0>0 else 44.8,2.60),(x1-x0,8.6 if x0>0 else 5.2,.05),.01)
    for q in range(8 if x0>0 else 5):b.box('wood',((x0+x1)/2,42.5+q*1.15,2.56),(x1-x0,.07,.05),.008)
for q in range(5):                                # steel lockers with vents by the galley
    y=49.75+q*.42
    b.box('dkgreen',(3.75,y,.98),(.52,.40,1.92),.02);b.box('steel',(3.475,y+.13,1.0),(.02,.03,.14),.004);[b.box('black',(3.482,y,1.66+j*.05),(.012,.22,.014),.002) for j in range(4)]
OBST[R_].append((3.4,4.3,49.5,51.7))
b.box('wood',(3.98,45.0,1.72),(.20,2.4,.04),.008);b.box('wood',(3.98,45.0,2.08),(.20,2.4,.04),.008)       # books over the mess table
random.seed(8)
for z_ in(1.74,2.10):
    y=43.9
    while y<46.05:
        w_=random.uniform(.025,.055);h_=random.uniform(.17,.26)
        if random.random()<.88:b.box(random.choice(('carpet','blue','dkgreen','wood','yellow','grey')),(3.96,y+w_/2,z_+.01+h_/2),(.15,w_*.92,h_),.004)
        y+=w_
b.lathe('dkgreen',(2.7,45.0,1.98),(0,0,1),[(.24,0),(.25,.02),(.09,.15),(.03,.19)],24);b.tube('steel',[(2.7,45.0,2.15),(2.7,45.0,2.58)],.010,6);b.lathe('lamp',(2.7,45.0,1.99),(0,0,1),[(.11,0),(.05,.04)],14);area((2.7,45.0,1.95),(.3,.3),9,(1,.84,.58))
for y in(43.3,46.4):b.box('brass',(4.02,y,1.6),(.05,.46,.34),.01);b.box('blue',(3.99,y,1.6),(.03,.38,.26),.004)
for i in range(3):b.pad('black',(-2.18,43.4+i*.95,.07),(.12,.30,.13),.5,12,6);b.pad('black',(-2.02,43.4+i*.95,.07),(.12,.30,.13),.5,12,6)
b.box('wood',(2.7,45.0,.76),(1.1,2.9,.05),.015)                       # mess table, benches, samovar
for y in(43.9,46.1):b.box('steel',(2.7,y,.38),(.10,.10,.74),.01);b.box('steel',(2.7,y,.02),(.6,.4,.03),.01)
for x in(1.85,3.55):b.box('leather',(x,45,.47),(.40,2.9,.10),.04);b.box('wood',(x,45,.22),(.32,2.7,.42),.01)
for i,(x,y) in enumerate(((2.45,44.1),(2.95,44.7),(2.45,45.4),(2.95,46.0))):b.lathe('white',(x,y,.785),(0,0,1),[(.13,.012),(.09,0),(.09,.006),(.12,.02)],20);b.lathe('steel',(x+.18,y+.12,.785),(0,0,1),[(.036,0),(.036,.09),(.032,.09),(.032,.01)],12);b.lathe('ember' if 0 else 'copper',(x+.18,y+.12,.865),(0,0,1),[(.031,0),(.0,.001)],10)
b.lathe('white',(2.7,45.05,.785),(0,0,1),[(.10,0),(.15,.06),(.14,.06),(.09,.01)],18);[b.lathe('red' if i%2 else 'yellow',(2.7+cos(i*2.1)*.05,45.05+sin(i*2.1)*.05,.80),(0,0,1),[(.0,0),(.032,.015),(.036,.04),(.02,.065),(.0,.07)],10) for i in range(4)]
OBST[R_].append((1.55,4.3,43.4,46.6))
b.box('wood',(3.35,48.3,.46),(1.1,2.0,.92),.015);b.box('steel',(3.35,48.3,.94),(1.14,2.04,.04),.01);b.lathe('brass',(3.3,48.0,.96),(0,0,1),[(.13,0),(.13,.03),(.06,.06),(.09,.12),(.17,.24),(.18,.40),(.13,.47),(.14,.49),(.05,.53),(.05,.60),(.08,.61),(.03,.66)],24);b.cyl('brass',(3.13,48.0,1.12),(3.03,48.0,1.12),.012,8);b.wheel((3.08,48.0,1.17),(0,0,1),.03,'black')
for s in(-1,1):b.tube('brass',[(3.3,48.0+s*.17,1.33),(3.3,48.0+s*.26,1.30),(3.3,48.0+s*.25,1.20),(3.3,48.0+s*.17,1.18)],.012,6)
for i in range(5):b.lathe('white',(3.1+.12*(i%2),48.55+i*.13,.96),(0,0,1),[(.03,0),(.038,.08),(.034,.08),(.027,.01)],10)
OBST[R_].append((2.75,4.3,47.2,49.4))
px,py=-2.6,53.2                                                        # plunge pool
for m,c,z in(('tile',(px-1.2,py,.40),(.16,5.2,.80)),('tile',(px+1.2,py,.40),(.16,5.2,.80)),('tile',(px,py-2.55,.40),(2.4,.16,.80)),('tile',(px,py+2.55,.40),(2.4,.16,.80))):b.box(m,c,z,.02)
with sqoff():b.box('hatch',(0,46.2,2.425),(1.3,8.0,.03),.006)
w=dyn('Pool',R_,(px,py,.62));w.quad('water',(px,py,.62),(1,0,0),(0,1,0),2.3,5.0);w.done();b.box('white',(px,py,.83),(2.62,.0,.0),0)
for m,c,z in((0,(px-1.2,py,.82),(.26,5.3,.05)),(0,(px+1.2,py,.82),(.26,5.3,.05)),(0,(px,py-2.55,.82),(2.2,.26,.05)),(0,(px,py+2.55,.82),(2.2,.26,.05))):b.box('wood',c,z,.015)
for d in(-.22,.22):b.tube('steel',[(px+1.40,py+1.2+d,.0),(px+1.40,py+1.2+d,1.35),(px+1.2,py+1.2+d,1.5),(px+1.0,py+1.2+d,1.35),(px+1.0,py+1.2+d,.5)],.022,8)
for y in(51.4,53.2,55.0):b.box('wood',(-4.0,y,1.65),(.06,1.6,1.3),.01);b.box('ember',(-3.95,y,2.1),(.02,.9,.05),.004)
area((px,py,2.4),(1.2,3.4),45,(.75,.95,1));OBST[R_].append((-4.3,-1.1,50.4,56.0))
b.box('wood',(1.72,54.6,1.3),(.10,5.4,2.6),.01);b.box('wood',(3.0,51.9,1.3),(2.6,.10,2.6),.01)                 # sauna
for z in range(12):b.box('wood',(1.655,54.6,.12+z*.215),(.035,5.4,.18),.012)
b.box('glass',(1.63,53.4,1.55),(.03,.62,.9),.01);b.box('ember',(1.622,53.4,1.55),(.02,.54,.82),.01);b.box('wood',(1.62,55.2,1.05),(.06,.85,2.0),.015);b.box('brass',(1.57,55.5,1.05),(.05,.04,.3),.01);area((1.5,53.4,1.55),(.8,.6),14,(1,.5,.2),(0,-pi/2,0));OBST[R_].append((1.45,4.3,51.8,58))
u=cell(3,3);mx,my=(u[0]+u[2])/2,(u[1]+u[3])/2
b.quad('panel',(2.72,51.83,1.7),(1,0,0),(0,0,1),.8,.8,(u[0],u[1],mx,my));b.quad('panel',(-1.45,57.97,1.55),(1,0,0),(0,0,1),.6,.6,(mx,u[1],u[2],my))
b.done()
# ================================================================ torpedo room
R_='torpedo';b=B('Room_torpedo',R_);shell(b,R_,fl='lino',low='cream');tubes(b,R_,[(x,y,3.72) for x in(-.9,.9) for y in(61.2,64.8,68.4,72)],pw=52)
def torp(b,x,y,z,L=6.6,r=.27,m='torpc'):
    b.lathe(m,(x,y,z),(0,1,0),[(.03,-L/2),(.10,-L/2+.12),(r*.62,-L/2+.5),(r,-L/2+1.3),(r,L/2-1.15)],22);b.lathe('red',(x,y,z),(0,1,0),[(r,L/2-1.15),(r*.99,L/2-.7),(r*.86,L/2-.3),(r*.55,L/2-.06),(0,L/2)],22);b.ring('brass',(x,y+L/2-1.15,z),(0,1,0),r,.012,22,5);b.ring('steel',(x,y-.5,z),(0,1,0),r,.012,22,5)
    for k in range(4):a=pi/4+k*pi/2;b.box('steel',(x+cos(a)*r*.75,y-L/2+.42,z+sin(a)*r*.75),(.03+abs(cos(a))*.22,.35,.03+abs(sin(a))*.22),.004)
    for k in range(5):
        a=k*2*pi/5;b.box('brass',(x+cos(a)*.13,y-L/2+.06,z+sin(a)*.13),(.10,.03,.10),.01)
for s in(-1,1):
    for i in range(3):
        for j in range(2):
            x,z=s*(2.0+j*.72),.62+i*.82
            if not(i==1 and j==0 and s>0):torp(b,x,65.0,z)
            for y in(62.6,65,67.4):b.box('grey',(x,y,z-.31),(.66,.12,.08),.01)
    for y in(62.6,65,67.4):
        for x in(1.64,2.36,3.10):b.box('grey',(s*x,y,1.55),(.07,.14,3.1),.01)
    OBST[R_].append((-4.3 if s<0 else 1.5,-1.5 if s<0 else 4.3,61.4,69))
for i in range(6):
    x,z=(-1.75,0,1.75)[i%3],(1.0,2.35)[i//3];y=74.9
    b.lathe('dkgreen',(x,y,z),(0,-1,0),[(.52,0),(.52,.22),(.42,.24),(.42,.60),(.47,.62),(.47,.72),(.35,.72),(.35,.10)],28)
    for q in range(12):a=2*pi*q/12;b.lathe('steel',(x+cos(a)*.47,y-.22,z+sin(a)*.47),(0,-1,0),[(.022,0),(.022,.025)],6)
    d=dyn(f'TDoor_{i+1}',R_,(x-.47,y-.74,z));d.lathe('brass',(x,y-.73,z),(0,-1,0),[(.44,0),(.44,.06),(.36,.09),(.12,.13)],28);d.ring('steel',(x,y-.86,z),(0,-1,0),.17,.018,20,6);d.cyl('steel',(x-.17,y-.86,z),(x+.17,y-.86,z),.014,6);d.cyl('steel',(x,y-.86,z-.17),(x,y-.86,z+.17),.014,6)
    d.box('steel',(x-.44,y-.75,z),(.14,.10,.16),.02);u=cell(1,3);cu=u[0]+i*205/4096 if i<5 else u[0];cv=u[3] if i<5 else u[3]-1/16;d.quad('panel',(x+.24,y-.825,z+.17),(1,0,0),(0,0,1),.13,.16,(cu,cv-1/16,cu+205/4096,cv));d.done()
    l=dyn(f'TorpLamp_{i+1}',R_,(x+.42,y-.30,z+.52));l.lathe('alarm',(x+.42,y-.28,z+.50),(0,-1,0),[(.05,0),(.045,.03),(.02,.045)],12);l.done()
    b.gauge((x-.30,y-.30,z+.58),(0,-1,0),.08);b.wheel((x+.62,y-.35,z-.1),(0,-1,0),.11,'blue' if i%2 else 'red');b.pipe('blue',[(x+.62,y-.12,z-.1),(x+.62,y-.12,3.7)],.035,n=8)
r=dyn('Torp_ram',R_,(0,69,1.0));torp(r,0,69,1.0);r.done()
b.box('grey',(0,71.8,.02),(.5,4.6,.04),.01)
desk(b,R_,(-3.0,72.4,0),pi/2,1.6,cell(0,2),('torp',));b.cab((4.05,72.2,0),-pi/2,1.6,2.1,.4,cell(3,1),t=.2);OBST[R_]+=[(-4.3,-2.5,71.3,73.5),(3.3,4.3,71,73.4),(-4.3,4.3,73.9,75)]
b.pipe('blue',[(-3.2,59.1,3.35),(-3.2,74.8,3.35)],.09);b.pipe('red',[(3.2,59.1,3.35),(3.2,74.8,3.35)],.07);cables(b,59.1,74.8,0,3.78,8)
b.box('yellow',(0,67,3.55),(.14,14,.10),.01);b.box('yellow',(0,66,3.36),(.35,.6,.30),.03);b.tube('steel',[(0,66,3.2),(0,66,2.6)],.012);b.ring('steel',(0,66,2.54),(1,0,0),.06,.015,12)
b.done()
# ================================================================ reactor control
R_='reactor';b=B('Room_reactor',R_);shell(b,R_,fl='lino',low='cream');tubes(b,R_,[(x,y,2.86) for x in(-1.6,1.6) for y in(-18.8,-15,-11.2)],pw=34);cables(b,-20.9,-9.1,2.9,2.62,7);b.pipe('red',[(-.95,-20.9,2.8),(-.95,-9.1,2.8)],.07);b.pipe('cream',[(.95,-20.9,2.76),(.95,-9.1,2.76)],.09)
desk(b,R_,(-2.75,-15.2,0),pi/2,5.0,cell(2,2),('rx1','rx2','rx3','rx4'),h=1.42);b.seat((-2.15,-14.3,0),pi/2);b.seat((-2.15,-16.1,0),pi/2)
b.box('grey',(-4.05,-15.2,1.62),(.14,5.0,2.3),.02);b.quad('panel',(-3.95,-15.2,2.05),(0,1,0),(0,0,1),4.6,1.35*1.7/1.7,cell(0,1,2));OBST[R_].append((-4.4,-1.8,-17.8,-12.6))
for i in range(4):b.cab((4.2,-19.4+i*1.35,0),-pi/2,1.28,2.15,.45,cell([2,1,2,3][i],1 if i%2==0 else 0),m='grey' if i%2 else 'green',t=.2)
OBST[R_].append((3.4,4.4,-20.2,-14.4))
cx,cy=2.35,-12.2                                                        # inspection well over the core
b.lathe('steel',(cx,cy,0),(0,0,1),[(1.15,0),(1.15,.62),(1.05,.70),(.86,.70),(.86,.02)],36);b.ring('yellow',(cx,cy,.70),(0,0,1),1.05,.03,36)
for q in range(18):a=2*pi*q/18;b.lathe('steel',(cx+cos(a)*.96,cy+sin(a)*.96,.69),(0,0,1),[(.03,0),(.03,.04)],6)
b.lathe('yellow',(cx,cy,0),(0,0,1),[(1.52,.0),(1.52,.012),(1.16,.012)],48)
for q in range(24):
    a=2*pi*q/24;a2=a+pi/24;b.add('black',[(cx+cos(t_)*r_,cy+sin(t_)*r_,.016) for r_,t_ in((1.17,a),(1.51,a+.09),(1.51,a2+.09),(1.17,a2))],[(0,1,2,3)])
for z_ in(.14,.30,.46):b.lathe('dkgreen',(cx,cy,z_),(0,0,1),[(1.15,-.03),(1.20,-.03),(1.20,.03),(1.15,.03)],40)
b.lathe('green',(cx,cy,2.02),(0,0,1),[(1.02,0),(1.10,.03),(1.10,.16),(1.00,.20),(.80,.34),(.40,.44),(.0,.46)],44)               # raised vessel head with drives
for q in range(16):a=2*pi*q/16;b.lathe('steel',(cx+cos(a)*1.05,cy+sin(a)*1.05,2.20),(0,0,1),[(.035,-.24),(.035,.05),(.02,.07)],8)
for q in range(7):
    a=2*pi*q/6;r_=0 if q==6 else .50;X,Y=cx+cos(a)*r_,cy+sin(a)*r_;b.lathe('steel',(X,Y,2.30),(0,0,1),[(.075,0),(.075,.30),(.055,.32),(.055,.70)],12);b.ring('brass',(X,Y,2.62),(0,0,1),.075,.012,12,5);b.cyl('steel',(X,Y,2.04),(X,Y,1.55),.020,8);b.tube('black',[(X,Y,2.9),(X-.3,Y-.1,2.86),(X-1.0,Y-.4,2.80)],.016,6)
for a in range(4):
    q=pi/4+a*pi/2;b.lathe('hatch',(cx+cos(q)*1.28,cy+sin(q)*1.28,0),(0,0,1),[(.09,0),(.09,.05),(.055,.07),(.055,2.95)],14);b.box('grey',(cx+cos(q)*1.16,cy+sin(q)*1.16,2.10),(.18,.18,.10),.02)
for s_,z_ in((1,.40),(-1,.40)):                    # coolant loops
    b.pipe('white',[(cx+s_*.35,cy+1.10,z_),(cx+s_*.35,cy+1.75,z_),(cx+s_*.35,cy+1.75,2.5),(cx+s_*.35,-9.05,2.5)],.17,n=18,step=.9);b.wheel((cx+s_*.35-.0,cy+1.50,1.35),(0,-1,0),.16,'red' if s_>0 else 'blue')
c=dyn('Core',R_,(cx,cy,.1));c.lathe('core',(cx,cy,.06),(0,0,1),[(.84,0),(.0,.001)],32);c.done()
rd=dyn('Rods',R_,(cx,cy,.1))
for i in range(-3,4):
    for j in range(-3,4):
        if i*i+j*j<11:rd.cyl('steel',(cx+i*.2,cy+j*.2,.1),(cx+i*.2,cy+j*.2,.62),.045,8);rd.lathe('brass',(cx+i*.2,cy+j*.2,.62),(0,0,1),[(.05,0),(.03,.05)],8)
rd.done();area((cx,cy,.35),(1.2,1.2),120,(.12,.55,1),(pi,0,0))
for a in range(10):q=a*pi/5;b.cyl('yellow',(cx+cos(q)*1.5,cy+sin(q)*1.5,0),(cx+cos(q)*1.5,cy+sin(q)*1.5,1.05),.020,8)
for z_ in(.55,1.05):b.ring('yellow',(cx,cy,z_),(0,0,1),1.5,.020,44,6)
OBST[R_].append((.75,4.4,-13.8,-10.55))
b.cab((-2.0,-9.04,0),0,1.4,2.1,.35,cell(1,0),t=.2);OBST[R_].append((-2.8,-1.2,-9.5,-9))
with sqoff():                                                         # switchgear fills the hull behind the cabinets
    b.box('grey',(2.72,-17.4,1.12),(1.0,5.6,2.22),.02);[b.box('white',(1.9+q*.25,-17.4,2.32),(.12,5.8,.10),.02) for q in range(4)]
    for q in range(6):b.tube('white',[(1.95+q*.16,-14.5+.05*q,.05),(1.95+q*.16,-14.5+.05*q,2.4)],.035,8);b.lathe('blue',(1.95+q*.16,-14.5+.05*q,1.5),(0,0,1),[(.039,-.05),(.039,.05)],8)
b.done()
# ================================================================ engine room
R_='engine';b=B('Room_engine',R_);shell(b,R_,fl='tread',low='cream');tubes(b,R_,[(0,y,4.75) for y in range(-44,-22,4)],pw=100,L=1.8);tubes(b,R_,[(x,y,3.4) for x in(-4.0,4.0) for y in(-42,-36,-30,-25)],pw=22,L=.9)
for s in(-1,1):
    x=s*2.75;b.lathe('green',(x,-27.5,1.55),(0,1,0),[(.35,-4.0),(.55,-3.95),(.62,-3.4),(1.28,-3.2),(1.28,-3.0),(1.18,-2.95),(1.18,-1.2),(1.28,-1.15),(1.28,-.95),(1.05,-.9),(.92,.8),(1.02,.85),(1.02,1.05),(.80,1.1),(.70,2.3),(.80,2.35),(.80,2.55),(.45,2.6),(.40,3.2)],36)
    for yy,rr in((-3.1,1.24),(-1.05,1.24),(.95,.98)):
        for q in range(24):a=2*pi*q/24;b.lathe('steel',(x+cos(a)*rr,-27.5+yy+.09,1.55+sin(a)*rr),(0,1,0),[(.032,0),(.032,.05)],6)
    for yy in(-2.6,-2.1,-1.6,-.5,.1,.55,1.4,1.9):                   # lagging bands on the casing
        rr=1.19 if yy<-1.2 else (.92+(.8-yy)*.0765 if yy<.85 else .80-(yy-1.1)*.083);b.lathe('steel',(x,-27.5+yy,1.55),(0,1,0),[(rr,-.02),(rr+.012,-.02),(rr+.012,.02),(rr,.02)],40)
    for q in range(5):                                             # steam chest nozzles arching over
        yy=-30.35+q*.34;b.tube('copper',[(x-s*1.12,yy,2.0),(x-s*1.35,yy,2.5),(x-s*.95,yy,2.98),(x,yy,3.08),(x+s*.7,yy,2.75)],.055,10);b.lathe('brass',(x-s*1.05,yy,1.9),(0,0,1),[(.08,0),(.08,.12)],10)
    b.lathe('hatch',(x,-30.55,3.10),(0,1,0),[(.16,0),(.19,.03),(.19,1.66),(.16,1.70)],20)
    b.box('dkgreen',(x-s*1.36,-27.35,1.45),(.10,1.70,.78),.03);[b.gauge((x-s*1.42,-27.98+q*.42,1.60),(-s,0,0),.155) for q in range(4)];[b.lathe(('red','yellow','red')[q%3],(x-s*1.41,-28.05+q*.28,1.22),(-s,0,0),[(.045,0),(.04,.03),(.02,.045)],12) for q in range(6)]
    u=cell(0,3);H=(u[3]-u[1])/12;b.quad('panel',(x-s*1.415,-27.35,1.93),(0,-s,0),(0,0,1),1.3,.108,(u[0],u[3]-H*6,u[2],u[3]-H*5));b.tube('steel',[(x-s*1.36,-26.6,1.1),(x-s*1.36,-26.6,.02)],.03,8);b.tube('steel',[(x-s*1.36,-28.1,1.1),(x-s*1.36,-28.1,.02)],.03,8)
    for q in range(6):b.box('grey',(x-s*1.262,-35.1+q*.42,2.2),(.02,.05,.62),.004)                         # generator cooling fins and terminal box
    b.box('orange',(x-s*1.33,-34.05,.72),(.16,.9,.46),.03);[b.tube('black',[(x-s*1.36,-34.35+q*.2,.5),(x-s*1.40,-34.35+q*.2,.12),(x-s*1.2,-34.35+q*.2,.03)],.03,8) for q in range(4)]
    b.box('grey',(x,-28.8,.25),(1.9,4.6,.5),.04);b.box('grey',(x,-24.6,.45),(1.0,1.2,.9),.04)
    b.box('dkgreen',(x,-34.0,1.35),(2.5,2.8,2.6),.12);b.lathe('dkgreen',(x,-35.42,1.6),(0,1,0),[(.95,0),(.95,2.84)],32);b.box('black',(x-s*1.27,-34,1.7),(.03,1.4,.7),.01);b.gauge((x-s*1.29,-34.35,1.75),(-s,0,0),.16);b.gauge((x-s*1.29,-33.75,1.75),(-s,0,0),.16)
    sh=dyn('Shaft_'+('P' if s<0 else 'S'),R_,(x,-40.6,1.6));sh.lathe('steel',(x,-40.6,1.6),(0,1,0),[(.27,-5.4),(.27,-2.1),(.46,-2.08),(.46,-1.86),(.27,-1.84),(.27,1.9),(.46,1.92),(.46,2.14),(.27,2.16),(.27,5.2)],28)
    for q in range(3):
        a=2*pi*q/3;sh.box('red',(x+cos(a)*.27,-40.2,1.6+sin(a)*.27),(.06+abs(sin(a))*.08,1.2,.06+abs(cos(a))*.08),.005)
    for yy in(-1.97,2.03):
        for q in range(12):a=2*pi*q/12;sh.lathe('brass',(x+cos(a)*.37,-40.6+yy-.13,1.6+sin(a)*.37),(0,1,0),[(.035,0),(.035,.26)],6)
    sh.done()
    for y in(-37.4,-41.6,-44.8):b.box('green',(x,y,.8),(1.1,.7,1.6),.05);b.lathe('green',(x,y-.35,1.6),(0,1,0),[(.42,0),(.42,.7)],20)
    b.pipe('white',[(x,-26.5,2.5),(x,-26.5,4.0),(x*.55,-26.5,4.0),(x*.55,-22.1,4.0)],.24,n=16,step=1.6);b.pipe('white',[(x,-29.5,2.7),(x,-29.5,3.7),(x*1.35,-29.5,3.7),(x*1.35,-45.9,3.7)],.18,n=14);b.wheel((x*.55,-24.5,3.55),(0,0,-1),.20)
    b.pipe('blue',[(s*4.0,-22.1,.9),(s*4.0,-45.9,.9)],.12);b.pipe('red',[(s*4.05,-22.1,1.35),(s*4.05,-45.9,1.35)],.07);b.pipe('copper',[(s*1.35,-31.5,.12),(s*1.35,-45.9,.12)],.05)
    for y in(-31.8,-38.6,-43):b.lathe('blue',(s*4.0,y,.9),(-s,0,0),[(.18,-.1),(.18,.18),(.10,.2),(.10,.26)],14);b.wheel((s*3.62,y,.9),(-s,0,0),.16)
    for y in range(-45,-22,3):b.cyl('yellow',(s*1.15,y,0),(s*1.15,y,1.0),.022,8)
    for z in(.55,1.0):b.cyl('yellow',(s*1.15,-45,z),(s*1.15,-24,z),.022,8)
    OBST[R_].append((-4.6 if s<0 else 1.05,-1.05 if s<0 else 4.6,-46,-23.2))
cables(b,-45.9,-22.1,0,4.55,8);b.cab((0,-45.95,0),pi,1.7,2.2,.4,cell(1,0),t=.2);OBST[R_].append((-1.1,1.1,-46,-45.2))
b.done()

def clutter(room,xs,seed):
    """wall lockers, junction boxes, valves, conduit drops, extinguishers and signs in every free bay"""
    random.seed(seed);y0,y1,hw,h=ROOMS[room];b=B('Clutter_'+room,room);y=y0+1.0
    while y<y1-.8:
        for s in(-1,1):
            x=s*(hw-.10);busy=any(o[0]-.15<x*.94<o[1]+.15 and o[2]-.45<y<o[3]+.45 for o in OBST[room]);k=random.random();z=1.95 if busy else 1.35
            if k<.30:b.box('orange' if k<.20 else 'green',(x-s*.10,y,z),(.18,.42,.55),.03);b.quad('panel',(x-s*.195,y,z),(0,-s,0),(0,0,1),.34,.34,cell(random.randrange(4),0));b.tube('black',[(x-s*.08,y,z+.27),(x-s*.10,y,min(h-.5,z+.9))],.018,6)
            elif k<.52:
                for q in range(3):b.pipe(('blue','cream','red')[q],[(x-s*(.10+q*.02),y-.24+q*.22,.05 if not busy else 1.7),(x-s*(.10+q*.02),y-.24+q*.22,h*.80)],.028+.008*q,n=8,step=1.1);b.wheel((x-s*(.24+q*.02),y-.24+q*.22,z+.1*q),(-s,0,0),.075,('blue','yellow','red')[q])
            elif k<.66 and not busy:b.box('orange',(x-s*.22,y,.95),(.40,.70,1.86),.03);b.box('steel',(x-s*.425,y+.24,1.0),(.02,.03,.16),.004);[b.box('black',(x-s*.425,y,1.62+q*.05),(.01,.36,.015),.002) for q in range(4)];OBST[room].append((x-s*.44 if s>0 else x-.02,x+.02 if s>0 else x+.44,y-.36,y+.36))
            elif k<.80:[(b.box('red',(x-s*.09,y,z-.42+q*.22),(.13,.30,.18),.025),b.tube('black',[(x-s*.16,y-.07,z-.34+q*.22),(x-s*.19,y-.07,z-.33+q*.22),(x-s*.19,y+.07,z-.33+q*.22),(x-s*.16,y+.07,z-.34+q*.22)],.010,5)) for q in range(3)];b.box('steel',(x-s*.03,y,z-.20),(.02,.40,.76),.006);u=cell(0,3);H=(u[3]-u[1])/12;i=random.randrange(12);b.quad('panel',(x-s*.06,y,z+.32),(0,-s,0),(0,0,1),.55,.07,(u[0],u[3]-H*(i+1),u[2],u[3]-H*i))
            else:
                for q in range(2):b.gauge((x-s*.07,y-.13+q*.26,z+.25),(-s,0,0),.085)
                b.box('grey',(x-s*.06,y,z),(.10,.5,.16),.02);b.tube('copper',[(x-s*.07,y-.13,z+.16),(x-s*.09,y-.13,z-.35)],.012,6)
        y+=1.05
    y=y0+.7
    while y<y1-.4:                                 # ceiling: handholds, speakers, junctions
        xs_=random.choice((-1,1))*random.uniform(.55,hw*.42)
        if random.random()<.55:b.box('grey',(xs_,y,h-.34),(.26,.34,.14),.02);b.tube('black',[(xs_,y+.17,h-.34),(xs_,y+.7,h-.27),(xs_*1.3,y+1.1,h-.30)],.016,6)
        else:b.lathe('white',(xs_,y,h-.30),(0,0,-1),[(.10,0),(.11,.05),(.09,.07),(.03,.05)],16)
        y+=1.35
    for s in(-1,1):cables(b,y0+.1,y1-.1,s*hw*.80,h*.76,5,w=.045)
    b.done()
for i_,r_ in enumerate(ROOMS):
    if r_ not in('missile','control'):
        OB_=OBST[r_];OBST[r_]=[(sqx(r_,o[0],(o[2]+o[3])/2) if (o[0]>=0 or o[1]<=0) and abs(o[0]+1.10)>1e-6 else o[0],sqx(r_,o[1],(o[2]+o[3])/2) if o[0]>=0 or o[1]<=0 else o[1],o[2],o[3]) for o in OB_];nq=len(OB_);NEW_=OBST[r_]
        with sqoff():clutter(r_,None,i_+11)
        OBST[r_]=OB_;EXTRA=globals().setdefault('EXTRA',{});EXTRA[r_]=NEW_[nq:]
# ================================================================ export and bake
tris={}
for r,os_ in DYN.items():
    t=0
    for o in os_:
        u=[i for i,m in enumerate(o.data.materials) if any(True for p in o.data.polygons if p.material_index==i)] if len(o.data.polygons)<4000 else sorted(set(p.material_index for p in o.data.polygons))
        mp={k:i for i,k in enumerate(u)};ix=[mp[p.material_index] for p in o.data.polygons];ms=[o.data.materials[i] for i in u];o.data.materials.clear();[o.data.materials.append(m) for m in ms];o.data.polygons.foreach_set('material_index',ix);o.data.calc_loop_triangles();t+=len(o.data.loop_triangles)
    tris[r]=(t,len(os_))
print('TRIS',tris)
for r_ in SQ:
    for i,o in enumerate(OBST[r_]):
        if abs(o[0]+1.10)<1e-6:continue
        if o[0]>=0 or o[1]<=0:
            f_=lambda x:x if abs(x)<.95 or r_=='reactor' and x==.75 else sqx(r_,x,(o[2]+o[3])/2)
            if r_=='reactor' and o[0]==.75:o=(-.06,o[1],o[2],o[3]);f_=lambda x:sqx(r_,x)
            OBST[r_][i]=(f_(o[0]),f_(o[1]),o[2],o[3])
for r_,l_ in EXTRA.items():OBST[r_]+=l_
ST=dict(helm=dict(room='control',use=(-.62,4.25),eye=(-1.88,4.62,1.52),at=(-1.88,7,1.02)),dive=dict(room='control',use=(.62,4.25),eye=(1.88,4.55,1.55),at=(1.88,7,1.0)),sonar=dict(room='control',use=(-.62,1.7),eye=(-.92,1.75,1.52),at=(-2.85,1.95,1.10)),weapons=dict(room='control',use=(.62,1.7),eye=(.92,1.65,1.52),at=(2.85,1.45,1.10)),
 missiles=dict(room='control',use=(.55,-3.9),eye=(.87,-4.15,1.52),at=(2.85,-4.4,1.08)),nav=dict(room='control',use=(-.42,-3.2),eye=(-.62,-3.3,1.98),at=(-2.0,-3.75,.8)),scope=dict(room='control',use=(0,.85),eye=(0,-.62,1.6),at=(0,2,1.55)),
 reactor=dict(room='reactor',use=(-1.35,-15.2),eye=(-1.35,-15.2,1.72),at=(-4,-15.2,1.45)),engine=dict(room='engine',use=(0,-34),eye=(.6,-31.0,1.75),at=(-1.8,-34.5,1.45)),tubes=dict(room='missile',use=(0,24),eye=(.5,14,1.75),at=(-.3,30,1.9)),torpedo=dict(room='torpedo',use=(-1.6,72.2),eye=(-.2,69.6,1.75),at=(0,75,1.6)),samovar=dict(room='crew',use=(2.2,48.0),eye=(2.1,47.6,1.55),at=(3.5,48.1,1.1)),pool=dict(room='crew',use=(-.7,53),eye=(.2,50.6,1.75),at=(-2.6,54.2,.6)))
for k_,d in ST.items():
    if d['room'] in SQ:
        g_=lambda p:(math.copysign(max(abs(p[0])-(1.18 if d['room']=='crew' and p[1]<49.9 else SQ[d['room']]),.15),p[0]) if abs(p[0])>.9 else p[0],*p[1:]);d['use']=g_(d['use']);d['eye']=g_(d['eye']);d['at']=g_(d['at'])
ST['pool']['use']=(.17,53)
ST['engine'].update(eye=(.05,-30.4,1.66),at=(-.55,-36,1.30))
json.dump(dict(rooms=ROOMS,order=ORDER,obst=OBST,stations=ST),open(OUT+'/interior.json','w'))
if CLAY:exec(open(HERE+'/views.py').read());sys.exit()
bpy.ops.preferences.addon_enable(module='cycles');sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SPP;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=4;sc.cycles.sample_clamp_indirect=4
sc.world=bpy.data.worlds.new('W');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
sc.render.bake.use_pass_color=False;sc.render.bake.use_pass_direct=sc.render.bake.use_pass_indirect=True;sc.render.bake.margin=0
import numpy as np,cv2,time,ctypes,glob
def denoise(a):
    """Intel Open Image Denoise, using the copy bundled with Blender"""
    d=next(q+'/bpy/lib' for q in sys.path if os.path.exists(q+'/bpy/lib/libOpenImageDenoise.so.2'));[ctypes.CDLL(f,ctypes.RTLD_GLOBAL) for f in glob.glob(d+'/libtbb.so*')[:1]]
    L=ctypes.CDLL(d+'/libOpenImageDenoise.so.2');P=ctypes.c_void_p;Z=ctypes.c_size_t
    L.oidnNewDevice.restype=P;L.oidnNewFilter.restype=P;L.oidnGetDeviceError.argtypes=[P,ctypes.POINTER(ctypes.c_char_p)]
    dev=P(L.oidnNewDevice(1));L.oidnCommitDevice(dev);a=np.ascontiguousarray(a,np.float32);o=np.zeros_like(a);h,w=a.shape[:2]
    for kind in(b'RTLightmap',b'RT'):
        f=P(L.oidnNewFilter(dev,kind))
        for n,b in((b'color',a),(b'output',o)):L.oidnSetSharedFilterImage(f,n,b.ctypes.data_as(P),ctypes.c_int(3),Z(w),Z(h),Z(0),Z(0),Z(0))
        if kind==b'RT':L.oidnSetFilterBool(f,b'hdr',ctypes.c_bool(True))
        L.oidnCommitFilter(f);L.oidnExecuteFilter(f);e=ctypes.c_char_p();c=L.oidnGetDeviceError(dev,ctypes.byref(e))
        if c==0 and o.max()>0:print('denoised with',kind.decode());return o
        print('denoise',kind,c,e.value)
    return a
def islands(obs):
    """label every UV island, so that light never smears from one part to its neighbour on the sheet"""
    ID=np.zeros((RES,RES),np.int32);n=0
    for o in obs:
        me=o.data;nl=len(me.loops);uv=np.empty(nl*2,np.float32);me.uv_layers['LM'].data.foreach_get('uv',uv);uv=uv.reshape(-1,2);vi=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',vi)
        ky=np.round(uv*65536).astype(np.int64);k=vi.astype(np.int64)*(1<<34)+ky[:,0]*(1<<17)+ky[:,1];_,inv=np.unique(k,return_inverse=True)
        par=list(range(inv.max()+1))
        def fd(a):
            while par[a]!=a:par[a]=par[par[a]];a=par[a]
            return a
        pl=[tuple(q.loop_indices) for q in me.polygons]
        for q in pl:
            r=fd(inv[q[0]])
            for l in q[1:]:par[fd(inv[l])]=r
        lab={}
        for q in pl:
            i=lab.setdefault(fd(inv[q[0]]),len(lab)+1);P_=np.round((np.column_stack([uv[list(q),0],1-uv[list(q),1]])*RES-.5)*16).astype(np.int32);cv2.fillPoly(ID,[P_],int(n+i),cv2.LINE_8,4)
        n+=len(lab)
    return ID
def clean(a,ID):
    L=ctypes.CDLL(HERE+'/isl.so');a=np.ascontiguousarray(a,np.float32);ok=(a.sum(2)>0)&(ID>0);ID=np.where(ok,ID,0).astype(np.int32)
    def fill(x):                                          # background takes the colour of the nearest island
        _,lb=cv2.distanceTransformWithLabels((ID<=0).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);src=np.zeros((lb.max()+1,3),np.float32);yy,xx=np.nonzero(ID>0);src[lb[yy,xx]]=x[yy,xx];return src[lb]
    o=np.zeros_like(a);P=ctypes.c_void_p;L.isl(a.ctypes.data_as(P),ID.ctypes.data_as(P),o.ctypes.data_as(P),RES,RES,7,ctypes.c_float(3.2))
    d=denoise(fill(a));edge=np.zeros((RES,RES),np.uint8);edge[:,1:]|=ID[:,1:]!=ID[:,:-1];edge[1:]|=ID[1:]!=ID[:-1];ds=cv2.distanceTransform(1-edge,cv2.DIST_L2,5);w=np.clip((ds-3)/9,0,1)[...,None];return fill(o*(1-w)+d*w)
for m in M.values():                      # only the lamps' area lights should light the bake
    b_=m.node_tree.nodes['Principled BSDF'];m['es']=b_.inputs['Emission Strength'].default_value;b_.inputs['Emission Strength'].default_value=0
def collapse(r,obs):
    """small raised parts take their light from the point of the console they stand on"""
    if not PROPS[r]:return
    from mathutils.bvhtree import BVHTree
    from mathutils.interpolate import poly_3d_calc
    vs=[];ps=[];uv=[]
    for o in obs:
        b0=len(vs);vs+=[o.matrix_world@v.co for v in o.data.vertices];l=o.data.uv_layers['LM'].data
        for p in o.data.polygons:ps.append([b0+i for i in p.vertices]);uv.append([l[i].uv.copy() for i in p.loop_indices])
    t=BVHTree.FromPolygons(vs,ps);mem={}
    for o,h in PROPS[r]:
        l=o.data.uv_layers['LM'].data
        for p in o.data.polygons:
            for i,vi in zip(p.loop_indices,p.vertices):
                k=tuple(round(q,4) for q in h[vi])
                if k not in mem:
                    c,n,f,d=t.find_nearest(h[vi]);w=poly_3d_calc([vs[q] for q in ps[f]],c);u=V((0,0))
                    for a_,b_ in zip(w,uv[f]):u+=a_*b_
                    mem[k]=u
                l[i].uv=mem[k]
        o.data.calc_loop_triangles();print('PROPS',r,len(o.data.loop_triangles),'tris',len(mem),'points')
only=os.environ.get('ROOMS','').split(',') if os.environ.get('ROOMS') else ORDER
for r in only:
    t0=time.time();obs=DYN[r];bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True);o.data.uv_layers.new(name='LM');o.data.uv_layers.active=o.data.uv_layers['LM']
    bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0012,area_weight=0,correct_aspect=True,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
    im=bpy.data.images.new('LM_'+r,RES,RES,float_buffer=True,alpha=False);im.colorspace_settings.name='Non-Color'
    for m in M.values():n=m.node_tree.nodes['LM'];n.image=im;m.node_tree.nodes.active=n
    for o in bpy.data.objects:o.hide_render=o.type=='MESH' and o.get('room')!=r
    if os.environ.get('NOBAKE'):collapse(r,obs);continue
    bpy.ops.object.bake(type='DIFFUSE')
    a=np.empty(RES*RES*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(RES,RES,4)[::-1,:,:3]
    collapse(r,obs);a=clean(np.clip(a,0,8),islands(obs));np.save(f'{OUT}/lm_{r}.npy',a.astype(np.float16));print('BAKED',r,round(time.time()-t0),'s mean',a[a>0].mean() if (a>0).any() else 0,'p99',np.percentile(a,99),flush=True)
for o in bpy.data.objects:
    if o.type=='MESH':
        o.hide_render=False
        if 'UVMap' in o.data.uv_layers and 'LM' in o.data.uv_layers:o.data.uv_layers.active=o.data.uv_layers['UVMap'];o.data.uv_layers['UVMap'].active_render=True
for m in M.values():m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=m['es']
for r in only:
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in DYN[r]+[q[0] for q in PROPS[r]]]
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/in_{r}.glb',export_format='GLB',use_selection=True,export_image_format='NONE' ,export_apply=True,export_animations=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
for m in M.values():m.node_tree.nodes['LM'].image=None
for i in bpy.data.images:
    if i.filepath:i.pack()
sc.camera=None;bpy.ops.wm.save_as_mainfile(filepath=OUT+'/typhoon_interior.blend',compress=True)
