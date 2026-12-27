"""Interior of the submarine: six linked compartments with ray-traced lighting baked to lightmaps.
+Y = bow, z=0 = deck. The layout is condensed so it plays well on a phone; it is not an engineering drawing."""
import bpy,bmesh,math,os,sys,json,random
from math import sin,cos,pi
from mathutils import Vector as V,Matrix as MX
from mathutils.geometry import tessellate_polygon
HERE=os.path.dirname(os.path.abspath(__file__));OUT=os.path.join(HERE,'..','out');random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
RES=int(os.environ.get('LM',2048));SPP=int(os.environ.get('SPP',48))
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
M=dict(cream=mat('cream',tex=P,nrm=PN,rough=.48),green=mat('green',(.50,.66,.58),tex=P,nrm=PN,rough=.45),dkgreen=mat('dkgreen',(.20,.31,.28),tex=P,nrm=PN,rough=.45),grey=mat('grey',(.42,.46,.47),tex=P,nrm=PN,rough=.45),
 dark=mat('dark',(.085,.10,.105),tex=P,nrm=PN,rough=.42),orange=mat('orange',(.86,.33,.13),tex=P,nrm=PN,rough=.4),blue=mat('blue',(.12,.30,.55),tex=P,nrm=PN,rough=.4),red=mat('red',(.62,.055,.035),rough=.38),yellow=mat('yellow',(.80,.50,.06),rough=.4),
 white=mat('white',(.75,.75,.70),rough=.45),steel=mat('steel',(.55,.57,.58),rough=.28,metal=1),brass=mat('brass',(.72,.50,.20),rough=.26,metal=1),copper=mat('copper',(.62,.32,.20),rough=.32,metal=1),black=mat('black',(.018,.02,.022),rough=.5),
 floor=mat('floor',tex='floor_color',nrm='floor_normal',rough=.42),tread=mat('tread',tex='tread_color',nrm='tread_normal',rough=.38,metal=.6),wood=mat('wood',tex='wood_color',rough=.36),cloth=mat('cloth',(.20,.28,.40),tex='cloth_color',nrm='cloth_normal',rough=.9),leather=mat('leather',(.10,.055,.035),rough=.42),linen=mat('linen',(.80,.80,.74),tex='cloth_color',nrm='cloth_normal',rough=.9),
 panel=mat('panel',tex='panel_color',rough=.36,etex='panel_emit'),tile=mat('tile',(.35,.62,.68),rough=.16),water=mat('water',(.03,.30,.34),rough=.04),glass=mat('glass',(.03,.05,.055),rough=.05),skin=mat('skin',(.62,.38,.27),rough=.55),navy=mat('navy',(.055,.075,.12),rough=.85),hair=mat('hair',(.06,.04,.03),rough=.8),
 lamp=mat('lamp',(1,.95,.84),emit=5),ember=mat('ember',(1,.42,.12),emit=3),core=mat('core',(.10,.55,1),emit=6),screen=mat('screen',(.01,.03,.028),rough=.12),alarm=mat('alarm',(.55,.03,.02),rough=.3))
MI=list(M)
ROOMS=dict(engine=(-46,-22,4.6,5.2),reactor=(-21,-9,4.4,3.1),control=(-8,8,4.6,3.1),missile=(9,41,4.5,5.2),crew=(42,58,4.3,2.95),torpedo=(59,75,4.3,4.2))
ORDER=['engine','reactor','control','missile','crew','torpedo']
OBST={r:[] for r in ROOMS};DYN={r:[] for r in ROOMS};LIGHTS=[]
def cell(i,j,w=1,h=1):return (i/4,1-(j+h)/4,(i+w)/4,1-j/4)       # atlas cell -> uv rect
class B:
    """accumulates one mesh; T is the current local transform"""
    def __init__(s,name,room,origin=(0,0,0)):s.n=name;s.room=room;s.v=[];s.f=[];s.m=[];s.uv=[];s.T=MX();s.o=V(origin)
    def add(s,m,vs,fs,uvs=None,k=.5):
        b=len(s.v);w=[s.T@V(p) for p in vs];s.v+=w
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
        """pipe with rounded elbows, flanges and hangers"""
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
    def wheel(s,c,ax,R=.13,m='red',spokes=4):
        ax=V(ax).normalized();c=V(c);a=ax.orthogonal().normalized();b=ax.cross(a);s.cyl('steel',c-ax*R*.9,c+ax*.02,R*.10,6);s.lathe('steel',c-ax*R*.9,ax,[(R*.34,-.02),(R*.34,R*.25)],8);s.ring(m,c,ax,R,R*.11,16,5)
        for i in range(spokes):d=a*cos(2*pi*i/spokes+.4)+b*sin(2*pi*i/spokes+.4);s.cyl(m,c,c+d*R,R*.075,5)
    def gauge(s,c,ax,r,i=None):
        ax=V(ax).normalized();c=V(c);s.lathe('black',c,ax,[(r*1.1,-.05),(r*1.16,.0),(r*1.1,.028),(r*1.0,.022)],20);i=random.randrange(16) if i is None else i
        up=V((0,0,1));rt=up.cross(ax);n=20;u0,v0,u1,v1=cell(3,2);cu=u0+(i%4+.5)/16;cv=v1-(i//4+.5)/16
        s.add('panel',[c+ax*.024+(rt*cos(2*pi*j/n)+up*sin(2*pi*j/n))*r for j in range(n)],[tuple(range(n))],[[(cu+cos(2*pi*j/n)*.0258,cv+sin(2*pi*j/n)*.0258) for j in range(n)]])
    def cab(s,c,yaw,w,h,d,cl,m='green',t=0):
        """cabinet standing at c (floor centre of the back edge), front faces local -Y"""
        O=s.T;s.T=O@MX.Translation(c)@MX.Rotation(yaw,4,'Z');s.box(m,(0,-d/2,h/2),(w,d,h),.02);s.box('black',(0,-d/2+.02,.05),(w*.96,d*.98,.1),.005)
        if cl:s.quad('panel',(0,-d-.004,h/2+t),(1,0,0),(0,0,1),w*.93,min(h*.9,w*.93*(cl[3]-cl[1])/(cl[2]-cl[0])),cl)
        s.T=O
    def seat(s,c,yaw):
        O=s.T;s.T=O@MX.Translation(c)@MX.Rotation(yaw,4,'Z');s.lathe('steel',(0,0,0),(0,0,1),[(.26,0),(.26,.03),(.05,.06),(.05,.40)],14);s.box('leather',(0,0,.46),(.48,.48,.11),.045);s.box('leather',(0,-.25,.86),(.46,.09,.52),.04);s.box('steel',(0,-.27,.62),(.07,.04,.3),.005)
        for x in(-.28,.28):s.box('black',(x,.0,.68),(.06,.34,.05),.015);s.box('steel',(x,-.05,.56),(.03,.04,.22),.004)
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
    l=bpy.data.lights.new('A','AREA');l.shape='RECTANGLE';l.size,l.size_y=size;l.energy=power*1.5;l.color=col;o=bpy.data.objects.new('A',l);o.location=loc;o.rotation_euler=rot;sc.collection.objects.link(o)
def rrect(w,z0,z1,r,n=5):
    p=[];w/=2
    for cx,cz,a0 in((w-r,z0+r,-pi/2),(w-r,z1-r,0),(-w+r,z1-r,pi/2),(-w+r,z0+r,pi)):p+=[(cx+r*cos(a0+pi/2*i/n),cz+r*sin(a0+pi/2*i/n)) for i in range(n+1)]
    return p
DOOR=rrect(1.0,.16,2.08,.42)
def section(hw,h,i=0):
    p=[(hw*.90-i,0)]
    for a in range(9):t=a/8;ang=-.45+t*(pi/2-.1+.45);p.append(((hw-i)*max(0,cos(ang))**.62 if a<8 else hw*.42,(h*.42)+(h*.58-i)*sin(ang) if ang>0 else h*.42+(h*.42)*sin(ang)/sin(.45)*.8))
    p.append((0,h-i));q=p[:-1]+[(0,h-i)]+[(-x,z) for x,z in p[:-1]][::-1];return q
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
            m=len(DOOR);co=rrect(1.22,.05,2.19,.5)
            for a_,b_,d0,d1 in((DOOR,co,.10,.10),(co,co,.10,0)):
                b.add('orange',[(x,yy+sg*d0,z) for x,z in a_]+[(x,yy+sg*d1,z) for x,z in b_],[(j,(j+1)%m,m+(j+1)%m,m+j) for j in range(m)])
            half=yy-sg*.5;b.add('grey',[(x,yy+sg*.10,z) for x,z in DOOR]+[(x,half,z) for x,z in DOOR],[(j,(j+1)%m,m+(j+1)%m,m+j) for j in range(m)])
            if sg>0:                               # open door leaf, wheel and dogs
                O=b.T;b.T=O@MX.Translation((-.66,yy+.12,0))@MX.Rotation(math.radians(-14),4,'Z');L=rrect(1.12,.10,2.14,.46);off=-.60
                b.add('orange',[(x+off,.02,z) for x,z in L]+[(x+off,.10,z) for x,z in L],[tuple(range(m)),tuple(range(m,2*m))[::-1]]+[(j,(j+1)%m,m+(j+1)%m,m+j) for j in range(m)])
                b.wheel((off,.22,1.12),(0,1,0),.19,'steel',5)
                for z in(.55,1.65):b.box('steel',(off+.38,.12,z),(.22,.04,.06))
                b.T=O;OBST[name].append((-1.85,-.62,yy,yy+.45))
            u=cell(0,3);i={'engine':5,'reactor':4,'control':0,'missile':1,'crew':2,'torpedo':3}[ORDER[nm]];H=(u[3]-u[1])/12
            b.quad('panel',(0,yy+sg*.02,2.36),(-sg,0,0),(0,0,1),1.5,.125,(u[0],u[3]-H*(i+1),u[2],u[3]-H*i))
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
    for i in range(k):b.quad('panel',(-w/2+w*(i+.5)/k,(y0+y1)/2-.01,(z0+z1)/2+.005),(1,0,0),sl,w/k*.95,.47,(cl[0],cl[1]+.10,cl[2],cl[3]))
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
b=B('Room_control','control');shell(b,'control');R_='control'
tubes(b,R_,[(x,y,2.86) for x in(-1.9,1.9) for y in(-6,-2.2,1.6,5.4)],pw=34)
for x in(-3.05,3.05):cables(b,-7.9,7.9,x,2.62,6)
b.pipe('blue',[(-1.0,-7.9,2.80),(-1.0,7.9,2.80)],.055);b.pipe('cream',[(1.0,-7.9,2.78),(1.0,7.9,2.78)],.075);b.pipe('red',[(.75,-7.9,2.86),(.75,7.9,2.86)],.035);b.pipe('copper',[(-1.22,-7.9,2.83),(-1.22,2.2,2.83),(-3.9,2.2,2.55)],.03)
desk(b,R_,(-2.35,5.7,0),0,2.9,cell(0,2),('helm1','helm2','helm3'));b.seat((-1.6,5.1,0),0);b.seat((-3.05,5.1,0),0)
desk(b,R_,(2.35,5.7,0),0,2.9,cell(1,2),('dive1','dive2','dive3'));b.seat((2.35,5.1,0),0)
for x in(-3.5,3.5):b.cab((x,7.95,0),0,1.5,2.2,.35,cell(3 if x>0 else 2,1),t=.15)
desk(b,R_,(-3.25,1.7,0),pi/2,3.4,cell(2,2),('son1','son2','son3'));b.seat((-2.65,.9,0),pi/2);b.seat((-2.65,2.5,0),pi/2)
desk(b,R_,(3.25,1.7,0),-pi/2,3.4,cell(0,2),('wep1','wep2','wep3'));b.seat((2.65,2.4,0),-pi/2);b.seat((2.65,.95,0),-pi/2)
desk(b,R_,(3.25,-3.9,0),-pi/2,3.4,cell(1,2),('msl1','msl2','msl3'));b.seat((2.65,-3.2,0),-pi/2)
b.box('red',(2.98,-5.15,1.02),(.16,.22,.26),.02);b.box('red',(2.98,-2.65,1.02),(.16,.22,.26),.02)
b.box('wood',(-2.35,-3.6,.88),(1.5,2.4,.08),.02);b.box('dkgreen',(-2.35,-3.6,.44),(1.2,2.1,.84),.03);screen('nav',R_,MX(),(-2.35,-3.6,.926),(0,-1,0),(1,0,0),2.2,1.3)
b.tube('steel',[(-2.35,-3.6,2.9),(-2.35,-3.6,2.0)],.02);b.lathe('dkgreen',(-2.35,-3.6,1.86),(0,0,1),[(.26,0),(.27,.02),(.10,.16),(.04,.20)],20);b.lathe('lamp',(-2.35,-3.6,1.875),(0,0,1),[(.12,0),(.06,.04)],14);area((-2.35,-3.6,1.84),(.3,.3),26,(1,.85,.6))
b.box('white',(-2.0,-4.3,.945),(.42,.30,.012),.003);b.cyl('brass',(-2.0,-3.0,.94),(-1.9,-2.8,.94),.008,6)
for i in range(3):b.cab((-4.35,-7.2+i*1.12+.0,0),pi/2,1.05,2.1,.42,cell(i,0),t=.2)
for i in range(1):b.cab((4.35,-7.2,0),-pi/2,1.05,2.1,.42,cell(2,1),t=.2)
for s in(-1,1):b.cab((s*2.0,-7.96,0),pi,1.3,2.1,.32,cell(0 if s<0 else 3,0),t=.18)
b.lathe('steel',(0,0,0),(0,0,1),[(.55,0),(.55,.05),(.42,.07),(.42,.07)],28);b.ring('yellow',(0,0,.055),(0,0,1),.55,.02,32)
b.lathe('steel',(0,0,2.55),(0,0,1),[(.34,.6),(.34,.1),(.27,0),(.22,.02)],24);b.ring('red',(0,0,2.42),(0,0,1),.36,.018,24)
for a in range(3):b.cyl('steel',(cos(a*2.1)*.30,sin(a*2.1)*.30,2.42),(cos(a*2.1)*.30,sin(a*2.1)*.30,2.62),.012,6)
p=dyn('Periscope',R_,(0,0,0));p.lathe('steel',(0,0,.08),(0,0,1),[(.13,0),(.13,3.6)],20);p.box('grey',(0,-.04,1.52),(.32,.34,.46),.05);p.box('black',(0,-.25,1.58),(.22,.10,.12),.03)
for x in(-.055,.055):p.lathe('black',(x,-.27,1.58),(0,-1,0),[(.034,0),(.040,.07),(.030,.072)],12)
for s in(-1,1):p.cyl('steel',(s*.14,-.02,1.40),(s*.44,-.02,1.40),.018,8);p.cyl('black',(s*.28,-.02,1.40),(s*.46,-.02,1.40),.027,8)
p.gauge((0,-.215,1.36),(0,-1,0),.045,3);p.done();OBST[R_]+=[(-.5,.5,-.5,.5),(-4.6,-.85,4.65,8),(.85,4.6,4.65,8),(-4.6,-2.3,-.2,3.6),(2.3,4.6,-.2,3.6),(2.3,4.6,-5.8,-2.0),(-3.2,-1.5,-4.9,-2.3),(-4.6,-3.8,-8,-4),(3.8,4.6,-8,-6),(-2.7,-1.3,-8,-7.5),(1.3,2.7,-8,-7.5)]
for s,(x,nm) in {'P':(-1.6,'1'),'S':(-3.05,'2')}.items():
    y=dyn('Yoke_'+nm,R_,(x,5.58,.80));y.cyl('steel',(x,5.72,.78),(x,5.50,.98),.024,8);T=MX.Translation((x,5.48,1.0));y.T=T
    y.tube('black',[(-.17,0,.13),(-.19,0,.02),(-.12,0,-.06),(0,0,-.04),(.12,0,-.06),(.19,0,.02),(.17,0,.13)],.017,8);y.box('dkgreen',(0,.0,-.02),(.09,.05,.09),.015);y.done()
tl=dyn('Telegraph',R_,(-.98,5.62,.98));tl.T=MX.Translation((-.98,5.62,0));tl.lathe('brass',(-.05,0,.98),(1,0,0),[(.16,0),(.16,.10)],28);tl.box('red',(.0,0,1.20),(.045,.05,.26),.012);tl.lathe('brass',(0,0,1.33),(0,0,1),[(.02,0),(.036,.02),(.036,.05),(.015,.07)],10);tl.done();b.box('dkgreen',(-.98,5.62,.45),(.26,.34,.9),.03)
u=cell(0,3);H=(u[3]-u[1])/12
for i,c,rt in((6,(-3.70,1.7,1.72),(0,1,0)),(8,(3.70,1.7,1.72),(0,-1,0)),(9,(3.70,-3.9,1.72),(0,-1,0)),(7,(-2.35,6.0,1.72),(1,0,0)),(10,(-3.95,-3.5,2.25),(0,1,0))):b.quad('panel',c,rt,(0,0,1),1.3,.108,(u[0],u[3]-H*(i+1),u[2],u[3]-H*i))
b.lathe('brass',(0,7.9,2.62),(0,-1,0),[(.17,0),(.17,.05),(.15,.05)],24);b.gauge((0,7.86,2.62),(0,-1,0),.14,2)
for y,x in((-6.3,4.0),(7.0,-4.1)):b.lathe('red',(x*.0+ (4.0 if x>0 else -4.15),-6.0 if x>0 else 4.3,.15),(0,0,1),[(.075,0),(.075,.42),(.03,.5),(.03,.56)],12)
b.done();man(R_,(-1.6,5.12,.0),0);man(R_,(2.35,5.12,0),0);man(R_,(-2.63,.9,0),pi/2);man(R_,(2.63,2.4,0),-pi/2);man(R_,(-2.45,-5.22,0),0,'work');man(R_,(2.63,-3.2,0),-pi/2,cap=1)
# ================================================================ missile compartment
R_='missile';b=B('Room_missile',R_);shell(b,R_,fl='tread',low='cream');tubes(b,R_,[(0,y,4.78) for y in range(11,41,4)],pw=95,L=1.8);tubes(b,R_,[(x,y,2.75) for x in(-1.35,1.35) for y in(13.7,19.9,26.1,32.3,38.5)],pw=20,L=.9)
nc=cell(1,3)
for i in range(10):
    y=39.0-i*3.1
    for s,x in(('P',-2.75),('S',2.75)):
        g=1 if x<0 else -1;n=i*2+(1 if x<0 else 2)
        b.lathe('orange',(x,y,0),(0,0,1),[(1.16,0),(1.16,.14),(1.08,.16),(1.08,1.02),(1.13,1.04),(1.13,1.14),(1.08,1.16),(1.08,2.9),(1.14,2.92),(1.14,3.06),(1.08,3.08),(1.08,5.0)],36)
        for q in range(20):
            a=2*pi*q/20
            if cos(a)*g>-.35:
                for z in(.17,1.17,3.09):b.lathe('steel',(x+cos(a)*1.12,y+sin(a)*1.12,z-.01),(0,0,1),[(.022,0),(.022,.028)],6)
        fx=x+g*1.09;b.lathe('cream',(fx-g*.10,y,1.98),(g,0,0),[(.42,0),(.42,.13),(.36,.16),(.12,.18)],24)
        for q in range(10):a=2*pi*q/10;b.lathe('steel',(fx+g*.03,y+cos(a)*.38,1.98+sin(a)*.38),(g,0,0),[(.02,0),(.02,.02)],6)
        b.wheel((fx+g*.22,y,1.98),(g,0,0),.15,'steel')
        u0,v0,u1,v1=nc;k=n-1;cu=u0+(k%5)*205/4096;cv=v1-(k//5)/16;b.box('white',(fx+g*.02,y,2.68),(.03,.38,.46),.01);b.quad('panel',(fx+g*.038,y,2.68),(0,g,0),(0,0,1),.34,.42,(cu,cv-1/16,cu+205/4096,cv))
        b.box('grey',(fx+g*.03,y-.0,1.24),(.12,.62,.30),.02);[b.gauge((fx+g*.092,y+d,1.27),(g,0,0),.075) for d in(-.2,0)]
        l=dyn(f'TubeLamp_{s}{i+1:02d}',R_,(fx+g*.10,y+.2,1.27));l.lathe('alarm',(fx+g*.09,y+.2,1.27),(g,0,0),[(.05,0),(.045,.03),(.02,.045)],12);l.done()
        b.pipe('blue',[(x+g*.35,y+1.42,0),(x+g*.35,y+1.42,4.6)],.05,n=8);b.pipe('red',[(x+g*.6,y+1.5,0),(x+g*.6,y+1.5,3.6),(x-g*.6,y+1.5,3.6)],.035,n=8);b.wheel((x+g*.9,y+1.42,1.2),(g,0,0),.09,'blue')
for x in(-1.25,1.25):b.pipe('steel',[(x,9.1,3.35),(x,40.9,3.35)],.09,n=10);b.pipe('cream',[(x*.72,9.1,3.7),(x*.72,40.9,3.7)],.12,n=10);cables(b,9.1,40.9,x*1.18,3.05,4)
for x in(-1.42,1.42):
    b.cyl('yellow',(x,9.6,1.02),(x,40.4,1.02),.022,6)
OBST[R_]+=[(-4.5,-1.36,9,41),(1.36,4.5,9,41)];b.done();man(R_,(-.75,22,0),pi/2,'work');man(R_,(.8,33.5,0),-pi/2,'work')
# ================================================================ crew quarters
R_='crew';b=B('Room_crew',R_);shell(b,R_,low='wood');tubes(b,R_,[(0,y,2.72) for y in(43.8,47.2,50.6,54,57)],pw=30);cables(b,42.1,57.9,-1.0,2.62,4);b.pipe('cream',[(.95,42.1,2.66),(.95,57.9,2.66)],.07)
for k in range(2):
    y=43.7+k*2.15
    for z in(.35,1.08,1.81):
        b.box('wood',(-3.05,y,z),(1.0,2.0,.08),.015);b.box('linen',(-3.05,y,z+.10),(.90,1.90,.13),.05);b.box('cloth',(-3.05,y-.28,z+.17),(.93,1.30,.07),.03);b.box('linen',(-3.05,y+.72,z+.21),(.62,.36,.12),.05);b.box('wood',(-2.55,y,z+.14),(.04,1.9,.16),.01);b.lathe('lamp',(-3.5,y+.85,z+.55),(1,0,0),[(.04,0),(.04,.05)],8)
    for yy in(-1.02,1.02):b.box('wood',(-3.05,y+yy,1.25),(1.05,.05,2.5),.01)
    for q in range(5):b.cyl('steel',(-2.5,y+.95-.0,.35+q*.38),(-2.5,y+.65,.35+q*.38),.013,6)
OBST[R_].append((-4.3,-2.4,42,47.1))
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
b.done();man(R_,(1.88,44.3,-.08),-pi/2,cap=0);man(R_,(3.52,45.6,-.08),pi/2,cap=0);man(R_,(2.35,48.6,0),-pi/2,'work',cap=0)
# ================================================================ torpedo room
R_='torpedo';b=B('Room_torpedo',R_);shell(b,R_,fl='tread',low='grey');tubes(b,R_,[(x,y,3.72) for x in(-.9,.9) for y in(61.2,64.8,68.4,72)],pw=52)
def torp(b,x,y,z,L=6.6,r=.27,m='dkgreen'):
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
b.done();man(R_,(-2.42,72.4,0),pi/2,'work');man(R_,(1.0,72.6,0),0,'work')
# ================================================================ reactor control
R_='reactor';b=B('Room_reactor',R_);shell(b,R_,low='green');tubes(b,R_,[(x,y,2.86) for x in(-1.6,1.6) for y in(-18.8,-15,-11.2)],pw=34);cables(b,-20.9,-9.1,2.9,2.62,7);b.pipe('red',[(-.95,-20.9,2.8),(-.95,-9.1,2.8)],.07);b.pipe('cream',[(.95,-20.9,2.76),(.95,-9.1,2.76)],.09)
desk(b,R_,(-2.75,-15.2,0),pi/2,5.0,cell(2,2),('rx1','rx2','rx3','rx4'),h=1.42);b.seat((-2.15,-14.3,0),pi/2);b.seat((-2.15,-16.1,0),pi/2)
b.box('grey',(-4.05,-15.2,1.62),(.14,5.0,2.3),.02);b.quad('panel',(-3.95,-15.2,2.05),(0,1,0),(0,0,1),4.6,1.35*1.7/1.7,cell(0,1,2));OBST[R_].append((-4.4,-1.8,-17.8,-12.6))
for i in range(4):b.cab((4.2,-19.4+i*1.35,0),-pi/2,1.28,2.15,.45,cell([2,1,2,3][i],1 if i%2==0 else 0),m='grey' if i%2 else 'green',t=.2)
OBST[R_].append((3.4,4.4,-20.2,-14.4))
cx,cy=2.6,-11.6                                                        # inspection well over the core
b.lathe('steel',(cx,cy,0),(0,0,1),[(1.15,0),(1.15,.62),(1.05,.70),(.86,.70),(.86,.02)],36);b.ring('yellow',(cx,cy,.70),(0,0,1),1.05,.03,36)
for q in range(18):a=2*pi*q/18;b.lathe('steel',(cx+cos(a)*.96,cy+sin(a)*.96,.69),(0,0,1),[(.03,0),(.03,.04)],6)
c=dyn('Core',R_,(cx,cy,.1));c.lathe('core',(cx,cy,.06),(0,0,1),[(.84,0),(.0,.001)],32);c.done()
rd=dyn('Rods',R_,(cx,cy,.1))
for i in range(-3,4):
    for j in range(-3,4):
        if i*i+j*j<11:rd.cyl('steel',(cx+i*.2,cy+j*.2,.1),(cx+i*.2,cy+j*.2,.62),.045,8);rd.lathe('brass',(cx+i*.2,cy+j*.2,.62),(0,0,1),[(.05,0),(.03,.05)],8)
rd.done();area((cx,cy,.35),(1.0,1.0),36,(.15,.6,1),(pi,0,0))
for a in range(4):q=pi/4+a*pi/2;b.cyl('yellow',(cx+cos(q)*1.35,cy+sin(q)*1.35,0),(cx+cos(q)*1.35,cy+sin(q)*1.35,1.05),.022,8)
b.ring('yellow',(cx,cy,1.05),(0,0,1),1.35,.022,40,6);OBST[R_].append((1.05,4.4,-13.1,-10.1))
b.cab((-2.0,-9.04,0),0,1.4,2.1,.35,cell(1,0),t=.2);OBST[R_].append((-2.8,-1.2,-9.5,-9));b.done();man(R_,(-2.13,-14.3,0),pi/2);man(R_,(-2.13,-16.1,0),pi/2);man(R_,(2.75,-17.4,0),-pi/2,'work')
# ================================================================ engine room
R_='engine';b=B('Room_engine',R_);shell(b,R_,fl='tread',low='cream');tubes(b,R_,[(0,y,4.75) for y in range(-44,-22,4)],pw=100,L=1.8);tubes(b,R_,[(x,y,3.4) for x in(-4.0,4.0) for y in(-42,-36,-30,-25)],pw=22,L=.9)
for s in(-1,1):
    x=s*2.75;b.lathe('green',(x,-27.5,1.55),(0,1,0),[(.35,-4.0),(.55,-3.95),(.62,-3.4),(1.28,-3.2),(1.28,-3.0),(1.18,-2.95),(1.18,-1.2),(1.28,-1.15),(1.28,-.95),(1.05,-.9),(.92,.8),(1.02,.85),(1.02,1.05),(.80,1.1),(.70,2.3),(.80,2.35),(.80,2.55),(.45,2.6),(.40,3.2)],36)
    for yy,rr in((-3.1,1.24),(-1.05,1.24),(.95,.98)):
        for q in range(24):a=2*pi*q/24;b.lathe('steel',(x+cos(a)*rr,-27.5+yy+.09,1.55+sin(a)*rr),(0,1,0),[(.032,0),(.032,.05)],6)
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
b.done();man(R_,(.55,-33.6,0),-pi/2,'stand');man(R_,(-.5,-41,0),pi/2,'work')

# ================================================================ export and bake
tris={}
for r,os_ in DYN.items():
    t=0
    for o in os_:
        u=[i for i,m in enumerate(o.data.materials) if any(True for p in o.data.polygons if p.material_index==i)] if len(o.data.polygons)<4000 else sorted(set(p.material_index for p in o.data.polygons))
        mp={k:i for i,k in enumerate(u)};ix=[mp[p.material_index] for p in o.data.polygons];ms=[o.data.materials[i] for i in u];o.data.materials.clear();[o.data.materials.append(m) for m in ms];o.data.polygons.foreach_set('material_index',ix);o.data.calc_loop_triangles();t+=len(o.data.loop_triangles)
    tris[r]=(t,len(os_))
print('TRIS',tris)
ST=dict(helm=dict(room='control',use=(-1.35,4.45),eye=(-2.72,4.6,1.60),at=(-2.5,7,1.08)),dive=dict(room='control',use=(1.35,4.45),eye=(2.35,4.35,1.65),at=(2.35,7,1.0)),sonar=dict(room='control',use=(-1.95,1.7),eye=(-2.25,1.75,1.55),at=(-4.2,1.95,1.12)),weapons=dict(room='control',use=(1.95,1.7),eye=(2.25,1.65,1.55),at=(4.2,1.45,1.12)),
 missiles=dict(room='control',use=(1.95,-3.9),eye=(2.2,-4.15,1.55),at=(4.2,-4.4,1.10)),nav=dict(room='control',use=(-1.2,-3.2),eye=(-1.2,-3.3,2.1),at=(-2.6,-3.75,.8)),scope=dict(room='control',use=(0,-.95),eye=(0,-.75,1.6),at=(0,2,1.55)),
 reactor=dict(room='reactor',use=(-1.35,-15.2),eye=(-1.35,-15.2,1.72),at=(-4,-15.2,1.45)),engine=dict(room='engine',use=(0,-34),eye=(.6,-31.0,1.75),at=(-1.8,-34.5,1.45)),tubes=dict(room='missile',use=(0,24),eye=(.5,14,1.75),at=(-.3,30,1.9)),torpedo=dict(room='torpedo',use=(-1.6,72.2),eye=(-.2,69.6,1.75),at=(0,75,1.6)),samovar=dict(room='crew',use=(2.2,48.0),eye=(2.1,47.6,1.55),at=(3.5,48.1,1.1)),pool=dict(room='crew',use=(-.7,53),eye=(.2,50.6,1.75),at=(-2.6,54.2,.6)))
json.dump(dict(rooms=ROOMS,order=ORDER,obst=OBST,stations=ST),open(OUT+'/interior.json','w'))
bpy.ops.preferences.addon_enable(module='cycles');sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SPP;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=4;sc.cycles.sample_clamp_indirect=4
sc.world=bpy.data.worlds.new('W');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
sc.render.bake.use_pass_color=False;sc.render.bake.use_pass_direct=sc.render.bake.use_pass_indirect=True;sc.render.bake.margin=6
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
for m in M.values():                      # only the lamps' area lights should light the bake
    b_=m.node_tree.nodes['Principled BSDF'];m['es']=b_.inputs['Emission Strength'].default_value;b_.inputs['Emission Strength'].default_value=0
only=os.environ.get('ROOMS','').split(',') if os.environ.get('ROOMS') else ORDER
for r in only:
    t0=time.time();obs=DYN[r];bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True);o.data.uv_layers.new(name='LM');o.data.uv_layers.active=o.data.uv_layers['LM']
    bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0012,area_weight=0,correct_aspect=True,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
    im=bpy.data.images.new('LM_'+r,RES,RES,float_buffer=True,alpha=False);im.colorspace_settings.name='Non-Color'
    for m in M.values():n=m.node_tree.nodes['LM'];n.image=im;m.node_tree.nodes.active=n
    for o in bpy.data.objects:o.hide_render=o.type=='MESH' and o.get('room')!=r
    bpy.ops.object.bake(type='DIFFUSE')
    a=np.empty(RES*RES*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(RES,RES,4)[::-1,:,:3]
    a=denoise(np.clip(a,0,8));np.save(f'{OUT}/lm_{r}.npy',a.astype(np.float16));print('BAKED',r,round(time.time()-t0),'s mean',a[a>0].mean() if (a>0).any() else 0,'p99',np.percentile(a,99),flush=True)
for o in bpy.data.objects:
    if o.type=='MESH':
        o.hide_render=False
        if 'LM' in o.data.uv_layers:o.data.uv_layers.active=o.data.uv_layers['UVMap'];o.data.uv_layers['UVMap'].active_render=True
for m in M.values():m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=m['es']
for r in only:
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in DYN[r]]
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/in_{r}.glb',export_format='GLB',use_selection=True,export_image_format='NONE' ,export_apply=True,export_animations=False)
for m in M.values():m.node_tree.nodes['LM'].image=None
for i in bpy.data.images:
    if i.filepath:i.pack()
sc.camera=None;bpy.ops.wm.save_as_mainfile(filepath=OUT+'/typhoon_interior.blend',compress=True)
