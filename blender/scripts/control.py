# Control room, modelled after photographs of the real one. Runs inside build_interior.py.
PJ=json.load(open(HERE+'/tex/panels.json'));PROPS={r:[] for r in ROOMS}
M['cons']=mat('cons',tex='cons_color',nrm='cons_normal',rough=.42,etex='cons_emit')
for k_,c_,r__ in(('cgrey',(.225,.265,.27),.42),('pale',(.43,.445,.41),.45),('gbox',(.52,.44,.26),.45),('ceilw',(.62,.62,.58),.55),('bezel',(.035,.037,.038),.38),('lino2',(.075,.105,.135),.34),('orangew',(.36,.13,.035),.32)):M[k_]=mat(k_,c_,nrm=None if k_ in('lino2','orangew') else PN,rough=r__);[setattr(n_.inputs[0],'default_value',.10) for n_ in M[k_].node_tree.nodes if n_.type=='NORMAL_MAP']
M['props']=mat('props',(1,1,1),rough=.4);MI[:]=list(M)
class Pr:
    """small raised parts: one mesh, colour per vertex, lit by the surface they stand on"""
    def __init__(s):s.v=[];s.f=[];s.c=[];s.h=[];s.T=MX()
    def add(s,vs,fs,col,base,up=V((0,0,1))):
        """vs local to T; faces get flat shading by direction; base = point on the host surface"""
        R3=s.T.to_3x3();nb=s.T@V(base);w=[s.T@V(p) for p in vs]
        for f in fs:
            p=[w[i] for i in f];n=(p[1]-p[0]).cross(p[2]-p[0]);n=n.normalized() if n.length>1e-12 else V((0,0,1));k=.70+.30*n.z+.10*abs(n.x);b=len(s.v);s.v+=p;s.f.append(list(range(b,b+len(p))));s.c+=[tuple(q*k for q in col)]*len(p);s.h+=[nb]*len(p)
    def done(s,name,room):
        me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for p in s.v],[],s.f);me.materials.append(M['props']);me.uv_layers.new(name='UVMap');l=me.uv_layers.new(name='LM');ca=me.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='POINT');ca.data.foreach_set('color',[q for c in s.c for q in(*c,1)]);me.color_attributes.active_color=ca
        o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o['room']='props';PROPS[room].append((o,s.h));return o
pp=Pr();KC=dict(black=(.022,.024,.026),red=(.42,.025,.015),ivory=(.60,.48,.34),green=(.02,.17,.08),white=(.62,.62,.58))
def frame3(r,u):r,u=V(r).normalized(),V(u).normalized();return r,u,r.cross(u)
def ringp(o,r,u,n,x,y,prof,seg,col,cap=0,a0=0):
    vs=[];F_=[]
    for rr,h_ in prof:vs+=[o+r*(x+cos(a0+2*pi*i/seg)*rr)+u*(y+sin(a0+2*pi*i/seg)*rr)+n*h_ for i in range(seg)]
    for j in range(len(prof)-1):F_+=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for i in range(seg)]
    if cap:F_.append(tuple((len(prof)-1)*seg+i for i in range(seg)))
    pp.add(vs,F_,col,o+r*x+u*y+n*.004)
def element(e,o,r,u,n):
    k,x,y=e[0],e[1],e[2];P_=lambda a,b,c:o+r*a+u*b+n*c
    if k=='btn':
        w_,h_,t_=e[3]/2,e[4]/2,e[5];i_=.82;pp.add([P_(x+a*w_*q,y+b_*h_*q,z) for q,z in((1,0),(i_,t_)) for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],KC[e[6]],P_(x,y,.004))
    elif k=='lever':
        a,q=e[3]+pi/2,e[4];ringp(o,r,u,n,x,y,[(.0205*q,0),(.017*q,.006)],12,(.30,.32,.31),1);ca,sa=cos(a),sin(a);S_=[(-.022,.0055,.016),(-.017,.0075,.024),(.004,.0085,.027),(.026,.0048,.020),(.031,.003,.011)];vs=[]
        for t_,w_,h_ in S_:
            for sd,z in((-1,.004),(-1,h_*.8),(-.45,h_),(.45,h_),(1,h_*.8),(1,.004)):vs.append(P_(x+(ca*t_-sa*w_*sd)*q,y+(sa*t_+ca*w_*sd)*q,z*q))
        pp.add(vs,[(i*6+j,i*6+j+1,(i+1)*6+j+1,(i+1)*6+j) for i in range(4) for j in range(5)]+[(5,4,3,2,1,0),tuple(24+j for j in range(6))],(.56,.57,.53),P_(x,y,.004))
    elif k=='knob':
        q=e[3];c_=KC[e[4]];ringp(o,r,u,n,x,y,[(q*1.12,0),(q,.005),(q*.94,.017),(q*.78,.020)],12,c_,1);pp.add([P_(x-.0012,y,.0212),(P_(x+.0012,y,.0212)),P_(x+.0012,y+q*.9,.0206),P_(x-.0012,y+q*.9,.0206)],[(0,1,2,3)],(.7,.7,.66),P_(x,y,.004))
    elif k=='tog':s_=1 if e[3] else -1;ringp(o,r,u,n,x,y,[(.0052,0),(.0052,.006)],6,(.4,.4,.38),1);pp.add([P_(x+a*.002,y+b_*.002,.005) for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))]+[P_(x+a*.003,y+s_*.010+b_*.003,.020) for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],(.62,.62,.6),P_(x,y,.004))
    elif k in('ring','sring'):q=e[3];g_=k=='sring';ringp(o,r,u,n,x,y,[(q*1.20,0),(q*1.17,.010 if not g_ else .007),(q*1.05,.013 if not g_ else .009),(q*1.0,.001)],18,(.045,.048,.05) if not g_ else (.50,.51,.47))
def pan(b,name,o,r,u,sx=1):
    """one panel module: lower left corner o, seen from the side its normal points to"""
    q=PJ[name];r,u,n=frame3(r,u);o=V(o);w,h=q['w'],q['h'];uv=q['uv'];b.add('cons',[o,o+r*w,o+r*w+u*h,o+u*h],[(0,1,2,3)],[[(uv[0],uv[1]),(uv[2],uv[1]),(uv[2],uv[3]),(uv[0],uv[3])]]);pp.T=b.T
    for e in q['el']:
        if e[0]!='mon':element(e,o,r,u,n)
def decal(b,uv,c,r,u,w,h):b.quad('cons',c,r,u,w,h,uv)
def dialg(b,c,ax,r,i=None,rim='pale'):
    """round pressure gauge with a real bezel"""
    G=PJ['G'];i=random.randrange(16) if i is None else i;ax=V(ax).normalized();up=V((0,0,1));rt=up.cross(ax).normalized();u=ax.cross(rt);c=V(c);n=22;cu=G['x']+(.5+i%4)*G['c'];cv=G['y']-(.5+i//4)*G['c']
    b.add('cons',[c+ax*.006+(rt*cos(2*pi*j/n)+u*sin(2*pi*j/n))*r for j in range(n)],[tuple(range(n))],[[(cu+cos(2*pi*j/n)*G['r'],cv+sin(2*pi*j/n)*G['r']) for j in range(n)]])
    pp.T=b.T;ringp(c,rt,u,ax,0,0,[(r*1.30,0),(r*1.26,.013),(r*1.06,.018),(r*.99,.007)],18,(.50,.50,.45) if rim=='pale' else (.05,.05,.05))
    for a in range(0,6,2):x,y=cos(a*pi/3)*r*1.20,sin(a*pi/3)*r*1.20;ringp(c,rt,u,ax,x,y,[(r*.055,.015),(r*.05,.021)],5,(.25,.25,.24),1)
def gboxes(b,x0,x1,y,z,n,tilt=.35):
    """cream instrument boxes above a console, each with its cable"""
    x=x0
    while x<x1-.20:
        k=random.choice((2,3,4,4));w=k*.155+.03
        if x+w>x1:k=int((x1-x-.03)/.155);w=k*.155+.03
        if k<1:break
        O=b.T;b.T=O@MX.Translation((x+w/2,y,z))@MX.Rotation(-tilt,4,'X');b.box('gbox',(0,.07,0),(w-.012,.15,.185),.012)
        for i in range(k):dialg(b,(-w/2+.015+.155*(i+.5),-.006,0),(0,-1,0),.056)
        for sx in(-1,1):
            for sz in(-1,1):pp.T=b.T;ringp(V((0,-.006,0)),V((1,0,0)),V((0,0,1)),V((0,-1,0)),sx*(w/2-.016),sz*.078,[(.006,0),(.005,.004)],6,(.3,.28,.2),1)
        b.T=O
        for i in range(k):
            q=x+.015+.155*(i+.5);b.cyl('pale',(q,y+.05,z-.09),(q,y+.05,z-.135),.016,8);b.tube('ceilw',[(q,y+.05,z-.13),(q,y+.055,z-.17),(q+.02,y+.10,z-.20),(q+.03,y+.22,z-.20)],.010,6)
        x+=w+random.choice((.0,.02,.06))
def monitor(b,room,nm,o,r,u,n):
    """display in a deep bezel with grab handles, standing proud of its rack plate"""
    O=b.T;Q=MX((( r.x,-n.x,u.x,0),(r.y,-n.y,u.y,0),(r.z,-n.z,u.z,0),(0,0,0,1)));b.T=O@MX.Translation(o)@Q
    w,h,d_=.52,.42,.075;fr=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)];I_=[(-.232,-.174),(.232,-.174),(.232,.174),(-.232,.174)];vs=[(x,0,z) for x,z in fr]+[(x,-d_,z) for x,z in fr]+[(x*.985,-d_-.008,z*.985) for x,z in fr]+[(x*1.02,-d_-.008,z*1.02) for x,z in I_]+[(x,-d_+.012,z) for x,z in I_]
    F_=[]
    for k in range(4):F_+=[(k*4+j,k*4+(j+1)%4,(k+1)*4+(j+1)%4,(k+1)*4+j) for j in range(4)]
    b.add('bezel',vs,F_);screen(nm,room,b.T,(0,-d_+.0125,0),(1,0,0),(0,0,1),.464,.348)
    for sx in(-1,1):b.tube('pale',[(sx*.272,-.004,-.15),(sx*.285,-.075,-.145),(sx*.290,-.095,-.10),(sx*.290,-.095,.10),(sx*.285,-.075,.145),(sx*.272,-.004,.15)],.0095,8)
    b.box('pale',(0,-.02,-.245),(.44,.045,.045),.005);pp.T=b.T
    for i in range(6):element(['knob',-.18+i*.03,-.245,.0055,'black'],V((0,-.043,0)),V((1,0,0)),V((0,0,1)),V((0,-1,0)))
    for i in range(5):element(['btn',.05+i*.032,-.245,.018,.010,.006,'ivory'],V((0,-.043,0)),V((1,0,0)),V((0,0,1)),V((0,-1,0)))
    b.T=O
def console(b,room,c,yaw,mods,desks,ups,scr,sign=None,gz=2.215):
    """stepped console: desk, leaning board, overhanging upper panel, instrument boxes. operator on local -Y"""
    O=b.T;b.T=O@MX.Translation(c)@MX.Rotation(yaw,4,'Z');W_=.745;w=W_*len(mods);X0=-w/2;sc_=list(scr)
    prof=[(.02,0),(.02,.10),(.10,.12),(.10,.62),(-.12,.70),(-.12,.755),(-.10,.768),(.385,.885),(.41,.93),(.665,1.695),(.62,1.735),(.51,2.01),(.60,2.06),(.92,2.06),(.92,0)]
    P2=[];F_=[]
    for y,z in prof[:-1]:P2+=[(X0,y,z),(X0+w,y,z)]
    for j in range(len(prof)-2):F_.append((j*2,j*2+1,j*2+3,j*2+2))
    blk=[f for j,f in enumerate(F_) if j in(0,1)];b.add('cgrey',P2,[f for j,f in enumerate(F_) if j not in(0,1)]);b.add('black',P2,blk)
    for sx,g_ in((X0-.026,-1),(X0+w+.026,1)):                                            # end cheeks
        q=[(y+(.0 if y>.5 else -.012),z+.012) for y,z in prof[:-1]];q[0]=(q[0][0],0);nq=len(q);vs=[];F_=[]
        for dx in(0,-g_*.028):vs+=[(sx+dx,y,z) for y,z in q]+[(sx+dx,.935,z) for y,z in q]
        for i in range(nq-1):
            if abs(q[i+1][1]-q[i][1])>1e-6:
                a=(i,i+1,nq+i+1,nq+i);F_.append(a if g_<0 else a[::-1]);c_=tuple(2*nq+k for k in a);F_.append(c_[::-1] if g_<0 else c_)
            e_=(i,2*nq+i,2*nq+i+1,i+1);F_.append(e_ if g_<0 else e_[::-1])
        b.add('cgrey',vs,F_)
    b.cyl('orangew',(X0+.03,-.135,.752),(X0+w-.03,-.135,.752),.026,14)                  # wooden arm rail
    for i in range(int(w/.75)+1):q=X0+.03+(w-.06)*i/int(w/.75);b.cyl('steel',(q,-.135,.752),(q,-.09,.735),.010,6)
    r=V((1,0,0));dv=V((0,.385+.10,.885-.768));bv=V((0,.665-.41,1.695-.93));uv_=V((0,.51-.62,2.01-1.735))
    for i,(m_,ds,up_) in enumerate(zip(mods,desks,ups)):
        x=X0+W_*i;eps=.003;pan(b,ds,V((x,-.10,.768))+V((0,-.23,.97))*eps+dv.normalized()*.002,r,dv);nb=r.cross(bv.normalized());o_=V((x,.41,.93))+nb*eps+bv.normalized()*.003;pan(b,'A3' if m_=='S' else m_,o_,r,bv)
        if m_=='S':
            e=PJ['A3']['el'];q=[z for z in e if z[0]=='mon'][0];monitor(b,room,sc_.pop(0),o_+r*q[1]+bv.normalized()*q[2],r,bv.normalized(),nb)
        nu=r.cross(uv_.normalized());pan(b,up_,V((x,.62,1.735))+nu*eps-uv_.normalized()*.001,r,uv_)
        k=random.random();n_d=r.cross(dv.normalized())
        if k<.55:                                                                       # hinged clear-edge cover standing open, clipboard, log
            q=V((x+.12,.0,.82));b.box('ceilw',tuple(q+V((.12,.06,.016))),(.21,.15,.005),.002)
    gboxes(b,X0+.02,X0+w-.02,.40,gz,w)
    if sign is not None:decal(b,PJ['sign'][sign],(0,.505-.03,2.075),(1,0,0),(0,-.3,.95),.62,.076)
    for i in range(4):                                                                  # kneehole braces and foot rail
        pass
    b.cyl('steel',(X0+.1,-.0,.14),(X0+w-.1,-.0,.14),.016,8);b.T=O
def cabinet(b,c,yaw,w,h,d,st=0,m='cgrey'):
    """equipment cabinet: framed doors, hinges, handle, louvres, plates. front faces local -Y"""
    O=b.T;b.T=O@MX.Translation(c)@MX.Rotation(yaw,4,'Z');b.box(m,(0,-d/2,h/2+.05),(w,d,h-.1),.018);b.box('black',(0,-d/2+.02,.05),(w*.95,d*.95,.1),.004);k=max(1,round(w/.55));f=-d
    for i in range(k):
        x=-w/2+w*(i+.5)/k;dw=w/k-.05;z0,z1=.16,h-.06
        for (a,e_) in([(z0,z1)] if st==0 else [(z0,z0+(z1-z0)*.52),(z0+(z1-z0)*.55,z1)]):
            zc,dh=(a+e_)/2,e_-a;b.box(m,(x,f-.010,zc),(dw,.022,dh),.008);b.box(m,(x,f-.022,zc),(dw-.07,.008,dh-.07),.004)
            for q in(.18,.82):b.cyl('steel',(x-dw/2-.004,f-.020,a+dh*q-.035),(x-dw/2-.004,f-.020,a+dh*q+.035),.008,8)
            b.box('steel',(x+dw/2-.045,f-.030,zc),(.022,.012,.13),.004);b.tube('steel',[(x+dw/2-.045,f-.032,zc-.04),(x+dw/2-.045,f-.062,zc-.035),(x+dw/2-.045,f-.062,zc+.035),(x+dw/2-.045,f-.032,zc+.04)],.007,6)
            if dh>.8:decal(b,PJ['louv'],(x,f-.0275,a+.24),(1,0,0),(0,0,1),min(.30,dw-.12),.28)
            if random.random()<.6 or dh<=.8:decal(b,random.choice(PJ['paper']+[PJ['jbox']]*2),(x-.02,f-.0275,e_-.22),(1,0,0),(0,0,1),.20,.22 if dh>.8 else .20)
            for sx in(-1,1):
                for sz in(-1,1):pp.T=b.T;ringp(V((x,f-.021,zc)),V((1,0,0)),V((0,0,1)),V((0,-1,0)),sx*(dw/2-.02),sz*(dh/2-.02),[(.008,0),(.007,.005)],6,(.4,.41,.4),1)
    b.T=O
def jbox(b,c,ax,w=.24,h=.17,m='gbox'):
    ax=V(ax).normalized();yaw=math.atan2(-ax.x,ax.y)+pi;O=b.T;b.T=O@MX.Translation(c)@MX.Rotation(yaw,4,'Z');b.box(m,(0,-.05,0),(w,.10,h),.015);b.box(m,(0,-.106,0),(w-.025,.012,h-.025),.006)
    if random.random()<.55:decal(b,PJ['jbox'],(0,-.1135,0),(1,0,0),(0,0,1),w*.8,h*.72)
    for sx in(-1,1):b.box('steel',(sx*w*.52,-.075,0),(.016,.05,.045),.004)
    for i in range(3):q=(i-1)*w*.28;b.cyl('pale',(q,-.05,-h/2),(q,-.05,-h/2-.03),.014,8);b.tube('ceilw',[(q,-.05,-h/2-.02),(q,-.045,-h/2-.10),(q+.02,-.015,-h/2-.16),(q+.02,-.01,-h/2-.42)],.0085,6)
    b.T=O
def tubchair(b,c,yaw):
    """deep blue upholstered seat with wrap-round arms, pedestal and rail"""
    O=b.T;b.T=O@MX.Translation(c)@MX.Rotation(yaw,4,'Z');b.lathe('steel',(0,0,0),(0,0,1),[(.25,0),(.25,.015),(.23,.03),(.06,.055),(.045,.08),(.045,.37),(.12,.39),(.12,.41)],22);b.box('bezel',(0,.0,.415),(.42,.42,.03),.012)
    b.pad('teal',(0,.02,.485),(.50,.50,.15),.35,36,12)
    nu,nv=34,9;A0=2.25;out=[]                                                          # shell swept from one arm, round the back, to the other
    for i in range(nu+1):
        t=-1+2*i/nu;a=t*A0;back=max(0,cos(a*.62))**1.1;top=.70+.31*back**1.6;cx,cy=sin(a)*(.285+.01*back),.045-cos(a)*.285-.035*back
        if abs(t)>.80:e_=(abs(t)-.80)/.20;top-=.05*e_*e_
        nx,ny=sin(a),-cos(a);th=.052+.012*back;ln=[]
        for j in range(nv*2):
            q=2*pi*j/(nv*2);oy=cos(q);oz=sin(q);z=(.40+top)/2+(top-.40)/2*math.copysign(abs(oz)**.55,oz);o_=th*math.copysign(abs(oy)**.7,oy);lean=-.10*back*max(0,(z-.55));ln.append((cx+nx*o_,cy+ny*o_+lean,z))
        out+=ln
    m=nv*2;F_=[(i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m) for i in range(nu) for j in range(m)]+[tuple(range(m)),tuple(nu*m+j for j in range(m))[::-1]];b.add('teal',out,F_,None,1.5);b.T=O
def handset(b,x,y,z0,z1,yaw=0):
    """microphone on a coiled cord hanging from the ceiling"""
    n=int((z0-z1)/.0165);b.box('red',(x,y,z0+.02),(.26,.16,.05),.012);b.tube('bezel',[(x+cos(i*1.05)*.011,y+sin(i*1.05)*.011,z0-(z0-z1)*i/(n*6)) for i in range(n*6)][::1],.0036,3);O=b.T;b.T=O@MX.Translation((x,y,z1))@MX.Rotation(yaw,4,'Z');b.box('bezel',(0,0,-.07),(.045,.032,.15),.010);b.box('pale',(0,-.004,-.165),(.050,.040,.055),.010);b.T=O
def luminaire(b,x,y,z,w=.98,d_=.30,on=1):
    b.box('ceilw',(x,y,z+.012),(w+.09,d_+.09,.05),.012);b.box('ceilw',(x,y,z-.018),(w+.05,d_+.05,.02),.006);b.box('lamp',(x,y,z-.026),(w,d_,.016),.006)
    for sx in(-1,1):b.box('steel',(x+sx*(w/2+.03),y,z-.02),(.012,.05,.03),.003)
def web(b,y,ow=.86,oh=2.0):
    """frame that closes the hull except for the aisle"""
    _,_,hw,h=ROOMS['control'];S_=section(hw,h);O_=rrect(ow*2,-.30,oh,.24);O_=[(x,max(z,.0)) for x,z in O_];poly=[[V((x,z,0)) for x,z in S_],[V((x,z,0)) for x,z in O_]];pts=[p for q in poly for p in q];tri=tessellate_polygon(poly)
    for sg in(-1,1):b.add('ceilw',[(p.x,y+sg*.05,p.y) for p in pts],[t if sg<0 else t[::-1] for t in tri])
    m=len(O_)
    for a_,b_ in((O_,O_),):b.add('rim',[(x,y-.09,z) for x,z in a_]+[(x,y+.09,z) for x,z in b_],[(j,(j+1)%m,m+(j+1)%m,m+j)[::-1] for j in range(m)])
    co=[(x*1.05 if abs(x)>.01 else x,z+.045 if z>.1 else z) for x,z in O_]
    for sg in(-1,1):b.add('rim',[(x,y+sg*.09,z) for x,z in O_]+[(x,y+sg*.09,z) for x,z in co],[(j,(j+1)%m,m+(j+1)%m,m+j) if sg<0 else (m+j,m+(j+1)%m,(j+1)%m,j) for j in range(m)]);b.add('rim',[(x,y+sg*.09,z) for x,z in co]+[(x,y+sg*.05,z) for x,z in co],[(j,(j+1)%m,m+(j+1)%m,m+j) if sg<0 else (m+j,m+(j+1)%m,(j+1)%m,j) for j in range(m)])
    q=random.Random(int(y*10))
    for sg in(-1,1):
        for s_ in(-1,1):
            for i in range(3):x=s_*(1.03+i*.15);r_=q.choice((.02,.028,.034));b.tube('ceilw',[(x,y+sg*.09,.05 if i else 1.2),(x,y+sg*.09,2.1)],r_,8);[b.lathe('blue',(x,y+sg*.09,z),(0,0,1),[(r_*1.12,-.04),(r_*1.12,.04)],8) for z in(1.35,1.9)]
            jbox(b,(s_*1.18,y+sg*.12,1.62),(0,sg,0),.24,.18,q.choice(('gbox','cgrey')))
def bundle(b,y0,y1,s,x,z,seed):
    """ventilation trunk, white pipes with blue bands and strapped cables running fore and aft"""
    random.seed(seed);b.tube('ceilw',[(s*(x+.60),y0,z-.02),(s*(x+.60),y1,z-.02)],.135,18)
    y=y0+.4
    while y<y1:b.lathe('ceilw',(s*(x+.60),y,z-.02),(0,1,0),[(.135,-.03),(.158,-.03),(.158,.03),(.135,.03)],18);y+=1.05
    for i,(dx,dz,r_,m_) in enumerate(((.02,.10,.030,'ceilw'),(.11,.09,.038,'ceilw'),(.20,.06,.024,'ceilw'),(.27,.05,.028,'copper'),(.36,.03,.036,'ceilw'),(.45,-.02,.022,'ceilw'))):
        b.tube(m_,[(s*(x+dx),y0,z+dz),(s*(x+dx),y1,z+dz)],r_,10);y=y0+.5+.17*i
        while y<y1:
            q=(s*(x+dx),y,z+dz);b.lathe('blue' if i%3 else 'red' if i==0 else 'blue',q,(0,1,0),[(r_*1.10,-.035),(r_*1.10,.035)],10);b.lathe('ceilw',(q[0],y+.42,q[2]),(0,1,0),[(r_*1.0,-.022),(r_*1.5,-.02),(r_*1.5,.02),(r_*1.0,.022)],8);y+=random.uniform(1.1,1.9)
    for k in range(9):o_=.03+k*.034;b.tube('bezel' if k%4 else 'pale',[(s*(x+o_),y0+(y1-y0)*t/22,z-.055-.018*abs(sin(t*pi/2))-random.uniform(0,.010)) for t in range(23)],.013,5)
    y=y0+.35
    while y<y1:b.box('steel',(s*(x+.16),y,z-.092),(.34,.03,.006),.002);[b.cyl('steel',(s*(x+q),y,z-.09),(s*(x+q),y,z+.20),.005,5) for q in(.0,.33)];y+=.9
# ---------------------------------------------------------------- build
random.seed(5);b=B('Room_control','control');shell(b,'control',fl='lino2',low='ceilw',wall='ceilw');R_='control'
b.box('lino2',(0,0,.004),(1.22,15.6,.008),.003);[b.box('steel',(x,0,.008),(.03,15.6,.010),.003) for x in(-.62,.62)]
CZ=2.245
for x in(-.56,.56):
    for y in(-6.3,-3.9,-.9,2.4,5.5):luminaire(b,x,y,CZ-.05,.66,.24);area((x,y,CZ-.10),(.64,.22),15,(1,.94,.84));area((x*.8,y+1.0,1.55),(.9,1.0),2.4,(1,.95,.88),(pi,0,0))
for y in(-5.5,-1.8,1.9,5.6):
    for s_ in(-1,1):area((s_*2.0,y,1.98),(.9,2.6),2.4,(1,.96,.9),(pi,0,0))
for y in(-5.1,-2.6,1.4,4.0):
    for x in(-.60,.60):b.box('red',(x,y,CZ-.025),(.28,.19,.03),.008);b.box('red',(x,y,CZ-.05),(.18,.10,.035),.012)
for y in range(-8,8):
    for x in(-.56,.56):
        if -1.0<=y<1.0:continue
        b.box('ceilw',(x,y+.5,CZ+.01),(1.122,1.0,.022),.006)
        if y%3==0:decal(b,PJ['perf'],(x,y+.5+.33*(1 if y%2 else -1),CZ-.0015),(1,0,0),(0,-1,0),.62,.26)
for x in(-.30,.30):b.tube('ceilw',[(x,-7.9,CZ-.045),(x,-1.0,CZ-.045)],.016,8);b.tube('ceilw',[(x,1.0,CZ-.045),(x,7.9,CZ-.045)],.016,8)
for s in(-1,1):bundle(b,-7.95,7.95,s,1.22,2.26,40+s)
for y in(-1.85,3.33):web(b,y)
CG=2.165
random.seed(8)
console(b,R_,(-1.90,5.72,0),0,('S','A4','S'),('D3','D1','D2'),('U1','U2','U1'),('helm2','helm3'),0,CG)
console(b,R_,(1.90,5.72,0),0,('S','S','S'),('D2','D1','D2'),('U2','U1','U2'),('dive1','dive2','dive3'),1,CG)
console(b,R_,(-1.95,1.7,0),pi/2,('S','S','A1','S'),('D1','D2','D1','D3'),('U1','U2','U1','U2'),('son1','son2','son3'),2,CG)
console(b,R_,(1.95,1.7,0),-pi/2,('S','A2','S','S'),('D1','D2','D1','D2'),('U2','U1','U1','U2'),('wep1','wep2','wep3'),3,CG)
console(b,R_,(1.95,-3.9,0),-pi/2,('A1','S','S','S'),('D1','D2','D1','D1'),('U1','U2','U2','U1'),('msl1','msl2','msl3'),4,CG)
wash=[]                                                                              # lamps tucked under the instrument boxes
for (cx,cy,yw) in((-1.9,5.72,0),(1.9,5.72,0),(-1.95,1.7,pi/2),(1.95,1.7,-pi/2),(1.95,-3.9,-pi/2)):
    T_=MX.Translation((cx,cy,0))@MX.Rotation(yw,4,'Z')
    for i,cl_ in((-1,(.72,1,.95)),(0,(1,.80,.52)),(1,(.80,1,.96))):
        l=bpy.data.lights.new('A','AREA');l.shape='RECTANGLE';l.size,l.size_y=.8,.05;l.energy=4.2;l.color=cl_;o=bpy.data.objects.new('A',l);o.matrix_world=T_@MX.Translation((i*.95,.30,2.10))@MX.Rotation(-.10,4,'X');sc.collection.objects.link(o)
for q in((-1.40,5.02),(-2.35,5.02),(1.90,5.02)):tubchair(b,(q[0],q[1],0),0)
for q in((-1.30,.9,pi/2),(-1.30,2.5,pi/2),(1.30,2.4,-pi/2),(1.30,.95,-pi/2),(1.30,-3.2,-pi/2)):tubchair(b,q[:2]+(0,),q[2])
for i in range(3):cabinet(b,(-2.80,-7.35+i*.86,0),pi/2,.82,1.98,1.10,i%2)
cabinet(b,(-2.85,-.80,0),pi/2,1.55,1.98,1.15,1);cabinet(b,(2.85,-.80,0),-pi/2,1.55,1.98,1.15,1);cabinet(b,(-2.85,3.95,0),pi/2,.95,1.98,1.10,0);cabinet(b,(2.85,3.95,0),-pi/2,.95,1.98,1.10,0);cabinet(b,(2.85,-6.0,0),-pi/2,.95,1.98,1.10,1)
for i in range(8):                                                                   # steep blue stair to the hatch
    z=.24+i*.26;y=-6.75-i*.115;b.box('rim',(1.42,y,z),(.60,.20,.035),.008);b.box('steel',(1.42,y+.095,z+.012),(.58,.02,.02),.004)
for x in(1.10,1.74):b.add('rim',[(x+d_,-6.58,0) for d_ in(-.02,.02)]+[(x+d_,-6.80,0) for d_ in(-.02,.02)]+[(x+d_,-7.62,2.3) for d_ in(-.02,.02)]+[(x+d_,-7.84,2.3) for d_ in(-.02,.02)],[(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]);b.tube('steel',[(x,-6.52,.0),(x,-6.52,.95),(x,-7.45,2.28)],.016,8)
TX=.72;b.T=MX.Translation((TX,0,0))
# chart table in light oak with drawers
b.box('wood',(-2.35,-3.6,.905),(1.52,2.42,.045),.012);b.box('plank',(-2.35,-3.6,.50),(1.24,2.14,.78),.012);b.box('black',(-2.35,-3.6,.06),(1.16,2.06,.12),.005);screen('nav',R_,b.T,(-2.35,-3.6,.929),(0,-1,0),(1,0,0),2.2,1.3)
for i in range(3):
    for j in range(3):b.box('wood',(-1.722,-4.30+i*.70,.26+j*.235),(.022,.66,.215),.008);b.tube('steel',[(-1.71,-4.36+i*.70,.26+j*.235),(-1.68,-4.36+i*.70,.255+j*.235),(-1.68,-4.24+i*.70,.255+j*.235),(-1.71,-4.24+i*.70,.26+j*.235)],.007,6)
for x in(-3.11,-1.59):b.box('wood',(x,-3.6,.935),(.03,2.42,.03),.008)
b.tube('steel',[(-2.35,-3.6,2.24),(-2.35,-3.6,1.86)],.014,8);b.lathe('rim',(-2.35,-3.6,1.68),(0,0,1),[(.235,0),(.245,.015),(.20,.09),(.08,.17),(.03,.20)],28);b.lathe('ceilw',(-2.35,-3.6,1.682),(0,0,1),[(.225,.0),(.18,.07),(.05,.13)],24);b.lathe('lamp',(-2.35,-3.6,1.71),(0,0,1),[(.0,-.02),(.05,0),(.05,.04),(0,.07)],14);area((-2.35+TX,-3.6,1.68),(.30,.30),15,(1,.82,.55))
b.box('ceilw',(-2.02,-4.45,.945),(.30,.42,.010),.003);b.box('red',(-2.85,-4.5,.95),(.17,.24,.03),.006);b.cyl('brass',(-2.0,-3.0,.94),(-1.9,-2.8,.94),.006,6);b.lathe('brass',(-2.9,-2.75,.93),(0,0,1),[(.05,0),(.05,.05),(.03,.055)],18);b.lathe('steel',(-1.85,-2.62,.93),(0,0,1),[(.040,0),(.043,.095),(.038,.095),(.036,.01)],16)
b.T=MX()
# periscope well; the second mast stands behind it on the centre line
b.lathe('steel',(0,0,0),(0,0,1),[(.40,0),(.40,.04),(.32,.06)],36);b.ring('yellow',(0,0,.045),(0,0,1),.40,.012,36)
b.lathe('ceilw',(0,0,2.06),(0,0,1),[(.26,0),(.40,.0),(.44,.05),(.56,.09),(.62,.13),(.62,.20)],44);b.lathe('steel',(0,0,1.98),(0,0,1),[(.16,.0),(.19,.0),(.24,.03),(.24,.10),(.20,.12)],32);b.ring('red',(0,0,1.95),(0,0,1),.29,.012,28)
b.lathe('steel',(0,-1.22,0),(0,0,1),[(.14,0),(.14,2.4)],40);b.lathe('bezel',(0,-1.22,0),(0,0,1),[(.21,0),(.21,.05),(.16,.07),(.14,.07)],36);b.lathe('ceilw',(0,-1.22,2.12),(0,0,1),[(.14,.0),(.20,.03),(.22,.13)],32);OBST['control'].append((-.18,.18,-1.42,-1.02))
for z in(.9,1.8):b.lathe('brass',(0,-1.22,z),(0,0,1),[(.140,-.02),(.150,-.018),(.150,.018),(.140,.02)],36)
b.tube('steel',[(.20,-1.36,0),(.20,-1.36,2.24)],.012,10)
p=dyn('Periscope',R_,(0,0,0));p.lathe('steel',(0,0,.08),(0,0,1),[(.13,0),(.13,3.6)],32);p.box('cgrey',(0,-.05,1.52),(.34,.34,.44),.05);p.box('cgrey',(0,-.05,1.80),(.26,.26,.14),.04);p.box('bezel',(0,-.25,1.60),(.24,.12,.13),.035);p.lathe('steel',(0,0,1.28),(0,0,1),[(.13,0),(.19,.0),(.19,.03),(.13,.05)],28)
for x in(-.055,.055):p.lathe('bezel',(x,-.30,1.60),(0,-1,0),[(.030,0),(.032,.03),(.044,.055),(.044,.075),(.030,.078)],18)
for s in(-1,1):
    p.cyl('steel',(s*.15,-.03,1.40),(s*.25,-.03,1.40),.026,12);p.cyl('steel',(s*.22,-.03,1.40),(s*.47,-.03,1.36),.015,8);p.cyl('bezel',(s*.30,-.03,1.388),(s*.48,-.03,1.358),.024,12)
    p.lathe('brass',(s*.175,-.05,1.60),(s,0,0),[(.045,0),(.045,.02),(.030,.024),(.030,.035)],16)
p.box('pale',(0,-.225,1.38),(.20,.02,.09),.006);p.done();OBST[R_]+=[(-.30,.30,-.36,.36),(-3.05,-.76,4.62,8),(.76,3.05,4.62,8),(-3.05,-1.12,.1,3.33),(1.12,3.05,.1,3.33),(1.12,3.05,-5.5,-2.3),(-3.05,-.92,-4.9,-2.3),(-3.05,-1.66,-8,-4.9),(-3.05,-1.66,-1.7,.1),(1.66,3.05,-1.7,.1),(-3.05,-1.7,3.33,4.62),(1.7,3.05,3.33,4.62),(1.02,3.05,-8,-5.5),(-3.05,-1.02,-1.95,-1.75),(1.02,3.05,-1.95,-1.75),(-3.05,-1.02,3.23,3.43),(1.02,3.05,3.23,3.43)]
for s,(x,nm) in {'P':(-1.40,'1'),'S':(-2.35,'2')}.items():                                # aircraft-style control yokes on a column
    y=dyn('Yoke_'+nm,R_,(x,5.56,.80));T=MX.Translation((x,5.47,1.02));y.cyl('bezel',(x,5.70,.78),(x,5.49,1.0),.030,14);y.lathe('bezel',(x,5.70,.80),(0,-.3,.95),[(.07,0),(.06,.03),(.035,.06)],16);y.T=T
    y.tube('bezel',[(-.15,.0,.14),(-.185,0,.10),(-.195,0,.02),(-.16,0,-.045),(-.06,0,-.055),(.06,0,-.055),(.16,0,-.045),(.195,0,.02),(.185,0,.10),(.15,0,.14)],.019,12);y.box('cgrey',(0,-.008,-.035),(.13,.06,.10),.02);y.box('red',(-.165,-.018,.135),(.02,.02,.02),.004);y.done()
tl=dyn('Telegraph',R_,(-.64,5.62,.98));tl.T=MX.Translation((-.64,5.62,0));tl.lathe('bezel',(-.05,0,.98),(1,0,0),[(.15,0),(.16,.02),(.16,.08),(.15,.10)],36);tl.box('red',(.0,0,1.20),(.03,.04,.24),.012);tl.lathe('brass',(0,0,1.31),(0,0,1),[(.02,0),(.034,.02),(.034,.05),(.015,.07)],16);tl.done();b.box('cgrey',(-.64,5.62,.45),(.22,.32,.9),.03)
for x,y,yw in((-1.62,.42,.4),(-2.62,5.30,-.3),(1.62,3.0,2.6),(1.62,-5.2,2.8),(2.72,5.30,.2)):handset(b,x,y,2.10,1.62,yw)
random.seed(12)
for s,ys in((-1,(-6.9,-5.9,-5.0,-.95,4.0)),(1,(-6.9,-6.2,-1.2,4.0))):
    for y in ys:jbox(b,(s*2.42,y,2.12),(-s,0,0),random.choice((.26,.34)),.18,random.choice(('gbox','pale','cgrey')))
EX_=((1.42,-5.62),(-1.42,-2.06))
for x,y in EX_:b.lathe('red',(x,y,.12),(0,0,1),[(.072,0),(.080,.02),(.080,.40),(.05,.47),(.025,.49),(.025,.52)],22);b.box('bezel',(x,y,.67),(.05,.12,.03),.008);b.tube('bezel',[(x,y+.04,.64),(x+.02,y+.10,.58),(x+.03,y+.10,.35)],.010,6)
decal(b,PJ['cal'],(-1.19,-1.735,1.18),(-1,0,0),(0,0,1),.26,.31);decal(b,PJ['paper'][0],(1.40,3.225,1.15),(1,0,0),(0,0,1),.22,.28)
# hatch door: ribs, dogs, handwheel, hinge pin (both faces)
pp.T=MX.Translation((-1.12*KD,-8+.16,DZ-1.13*KD))@MX.Rotation(math.radians(-80),4,'Z')@MX.Scale(KD,4);dc=V((-.98,.10,1.13));X_,Z_=V((1,0,0)),V((0,0,1))
for f_,(nrm,rt) in enumerate(((V((0,1,0)),V((-1,0,0))),(V((0,-1,0)),V((1,0,0))))):
    lift=lambda q:(.215-.17*(q/.98)**2.2) if f_==0 else (-.03+.13*(q/.93)**2.0);bs=dc+nrm*(.25 if f_==0 else .12)
    for k in range(8):                                                                # radial ribs
        a=k*pi/4+.2;d_=rt*cos(a)+Z_*sin(a);t_=rt*-sin(a)+Z_*cos(a);R_=(.24,.40,.56,.72,.86);vs=[]
        for q in R_:
            for w_,h_ in((-.022,.0),(-.012,.030),(.012,.030),(.022,.0)):vs.append(dc+d_*q+t_*w_+nrm*(lift(q)+h_-.004))
        pp.add(vs,[(i*4+j,i*4+j+1,(i+1)*4+j+1,(i+1)*4+j)[::-1] for i in range(4) for j in range(3)]+[(0,1,2,3),(19,18,17,16)],(.40,.40,.37),bs)
    for q,w_ in((.22,.030),(.885,.028)):ringp(dc,rt,Z_,nrm,0,0,[(q+w_,lift(min(q+w_,.97))-.004),(q+w_*.6,lift(q)+.022),(q-w_*.6,lift(q)+.022),(q-w_,lift(q-w_)-.004)],40,(.42,.42,.39))
    for k in range(12):a=k*pi/6;ringp(dc,rt,Z_,nrm,cos(a)*.885,sin(a)*.885,[(.020,lift(.885)+.02),(.018,lift(.885)+.036)],6,(.16,.17,.18),1)
    o_=dc+nrm*(lift(0)+.085);ringp(dc,rt,Z_,nrm,0,0,[(.05,lift(0)-.004),(.045,lift(0)+.05),(.022,lift(0)+.055),(.022,lift(0)+.10)],14,(.30,.31,.31),1)
    m_,k2=30,8;vs=[o_+(rt*cos(2*pi*i/m_)+Z_*sin(2*pi*i/m_))*(.165+.014*cos(2*pi*j/k2))+nrm*.014*sin(2*pi*j/k2) for i in range(m_) for j in range(k2)];pp.add(vs,[(i*k2+j,((i+1)%m_)*k2+j,((i+1)%m_)*k2+(j+1)%k2,i*k2+(j+1)%k2) for i in range(m_) for j in range(k2)],(.018,.045,.19),bs)
    for k in range(4):a=k*pi/2+.5;d_=rt*cos(a)+Z_*sin(a);t_=rt*-sin(a)+Z_*cos(a);pp.add([o_+d_*q+t_*w_+nrm*h_ for q in(.02,.16) for w_,h_ in((-.009,0),(0,.010),(.009,0),(0,-.010))],[(j,(j+1)%4,4+(j+1)%4,4+j) for j in range(4)]+[(j,(j+1)%4,4+(j+1)%4,4+j)[::-1] for j in range(4)],(.018,.045,.19),bs)
# printed matter: text on the loose papers, and readouts that differ from desk to desk
class Dec:
    def __init__(s):s.q=[]
    def add(s,T,c,r_,u_,w,h,uv,host):c,r_,u_=T@V(c),(T.to_3x3()@V(r_)).normalized()*w/2,(T.to_3x3()@V(u_)).normalized()*h/2;s.q.append(([c-r_-u_,c+r_-u_,c+r_+u_,c-r_+u_],uv,T@V(host)))
    def done(s,name,room):
        me=bpy.data.meshes.new(name);me.from_pydata([tuple(p) for q in s.q for p in q[0]],[],[tuple(range(i*4,i*4+4)) for i in range(len(s.q))]);me.materials.append(M['cons']);l=me.uv_layers.new(name='UVMap').data;me.uv_layers.new(name='LM')
        for i,(_,u,_) in enumerate(s.q):
            for k,(a,c) in enumerate(((0,1),(2,1),(2,3),(0,3))):l[i*4+k].uv=(u[a],u[c])
        o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o['room']='props';PROPS[room].append((o,[V(q[2]) for q in s.q for _ in range(4)]))
dd=Dec();rs=random.Random(9)
U2=PJ['U2']['uv'];cw,ch=(U2[2]-U2[0])/.745,(U2[3]-U2[1])/.30;DG=[(.045+(i%2)*.115+(.275 if i>3 else 0),.175-((i%4)//2)*.05) for i in range(8)];DGw,DGh=4*.022*.72+.006,.033;DUV=[(U2[0]+x*cw,U2[1]+y*ch,U2[0]+(x+DGw)*cw,U2[1]+(y+DGh)*ch) for x,y in DG]
for (cx,cy,yw,ups_,seed) in((-1.9,5.72,0,'121',5),(1.9,5.72,0,'212',6),(-1.95,1.7,pi/2,'1212',7),(1.95,1.7,-pi/2,'2112',8),(1.95,-3.9,-pi/2,'1221',9)):
    T_=MX.Translation((cx,cy,0))@MX.Rotation(yw,4,'Z');uu=V((0,-.11,.275)).normalized();n_=V((1,0,0)).cross(uu)
    for i,k in enumerate(ups_):
        if k!='2':continue
        o_=V((-.3725*len(ups_)+.745*i,.62,1.735))
        for (x,y),u_ in zip(DG,rs.sample(DUV,8)):c_=o_+V((x+DGw/2,0,0))+uu*(y+DGh/2)+n_*.006;dd.add(T_,c_,(1,0,0),uu,DGw,DGh,u_,c_)
    for i in range(len(ups_)):                                                                # log sheets on every desk
        x=-.3725*len(ups_)+.745*i+.24;c_=V((x+.10*rs.random(),.06,.8395));dd.add(T_,(x,.06,.8395),(1,0,0),(0,1,0),.19,.14,PJ['paper'][i%3],(x,.06,.82))
dd.add(MX(),(-2.02+TX,-4.45,.9512),(0,1,0),(-1,0,0),.38,.28,PJ['paper'][1],(-2.02+TX,-4.45,.93));dd.done('Room_print','control')
for x,y in EX_:                                                # brackets for the extinguishers
    pp.T=MX();sg_=1 if x>0 else -1
    for z in(.22,.50):ringp(V((x,y,z)),V((1,0,0)),V((0,1,0)),V((0,0,1)),0,0,[(.082,-.014),(.088,-.012),(.088,.012),(.082,.014)],18,(.05,.05,.052));pp.add([(x+a*.05*1+sg_*.10,y+b_*.03,z+c_*.014) for a in(-1,1) for b_ in(-1,1) for c_ in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],(.05,.05,.052),(x,y,.3))
pp.T=MX();N_=24                                                                     # ceiling round the periscope trunk
for i in range(N_):
    t0,t1=2*pi*i/N_,2*pi*(i+1)/N_
    def sq_(t):
        c_,s_=cos(t),sin(t);k_=min(1.11/max(abs(c_),1e-6),1.01/max(abs(s_),1e-6));return (c_*k_,s_*k_,CZ-.002)
    pp.add([(cos(t0)*.60,sin(t0)*.60,CZ-.002),(cos(t1)*.60,sin(t1)*.60,CZ-.002),sq_(t1),sq_(t0)],[(0,1,2,3)],(1.45,1.45,1.36),(.8,1.4,CZ-.002))
b.done();pp.done('Room_props','control')
