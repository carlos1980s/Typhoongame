"""Other vessels: a generic attack submarine, a freighter and a naval helicopter (all invented designs). Bow = +Y, z=0 = waterline / hull centre."""
import bpy,bmesh,math,os
from math import sin,cos,pi
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','out')
def reset():
    global sc,parts,MAT;bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;parts=[];MAT={}
def mat(n,c,r=.6,m=0,e=0):
    if n in MAT:return MAT[n]
    x=bpy.data.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
    MAT[n]=x;return x
def mesh(v,f,m,loc=(0,0,0),rot=(0,0,0),smooth=True,bev=0,name='p'):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;me.materials.append(m);bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=1,affect='EDGES')
    for q in bm.faces:q.smooth=smooth
    for e in bm.edges:
        if len(e.link_faces)==2 and e.calc_face_angle(0)>.6:e.smooth=False
    bm.to_mesh(me);bm.free();parts.append(o);return o
def rings(R,m,cap=1,**k):
    n=len(R[0]);v=[p for r in R for p in r];f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(R)-1) for j in range(n)]
    if cap:f+=[tuple(range(n)),tuple(range(len(v)-n,len(v)))]
    return mesh(v,f,m,**k)
def body(st,m,n=28,**k):   # st: (y, halfwidth, top, bottom, z)
    return rings([[(w*cos(2*pi*j/n),y,z+(t if sin(2*pi*j/n)>0 else b)*sin(2*pi*j/n)) for j in range(n)] for y,w,t,b,z in st],m,**k)
def box(c,s,m,tx=1,ty=1,bev=.04,**k):
    x,y,z=s[0]/2,s[1]/2,s[2];v=[(-x,-y,0),(x,-y,0),(x,y,0),(-x,y,0),(-x*tx,-y*ty,z),(x*tx,-y*ty,z),(x*tx,y*ty,z),(-x*tx,y*ty,z)];return mesh(v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,c,smooth=False,bev=min(s)*bev,**k)
def cyl(c,r,h,m,r2=None,n=14,rot=(0,0,0)):r2=r if r2 is None else r2;return rings([[(q*cos(2*pi*i/n),q*sin(2*pi*i/n),z) for i in range(n)] for q,z in((r,0),(r2,h))],m,loc=c,rot=rot)
def fin(o,span,cr,ct,th,ang,m,sw=0):
    R=[]
    for s,k in((0,1),(1,1)):
        c=cr+(ct-cr)*s;pr=[(t,th*c*1.6*(t**.5)*(1-t)) for t in(0,.05,.2,.45,.75,1)];pr+=[(t,-h) for t,h in pr[-2:0:-1]];R.append([(h,-sw*s-t*c,span*s) for t,h in pr])
    return rings(R,m,loc=o,rot=(0,ang,0))
def done(n,keep=()):
    j=[o for o in parts if o not in keep];bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in j];bpy.context.view_layer.objects.active=j[0];bpy.ops.object.join();j[0].name=n;bpy.ops.object.transform_apply();t=0
    for o in sc.objects:o.data.calc_loop_triangles();t+=len(o.data.loop_triangles)
    print(n,'tris',t);bpy.ops.export_scene.gltf(filepath=f'{OUT}/{n}.glb',export_format='GLB')
# ---- attack submarine, 108 m
reset();H=mat('Hull black',(.035,.042,.048),.55);L=mat('Lower red',(.12,.03,.025),.7);D=mat('Detail',(.09,.10,.105),.5);B=mat('Bronze',(.5,.33,.12),.35,1)
st=[]
for i in range(41):
    t=i/40;y=54-108*t;r=5.2*(min(1,(1-(1-min(1,t/.13))**2.3)**.5)) if t<.13 else 5.2 if t<.62 else 5.2*(1-((t-.62)/.38)**1.8)+.35;st.append((y,max(r,.02),max(r,.02),max(r,.02),0))
body(st,H,36)
R=[]
for z,k in((4.4,1.12),(5.4,1.03),(9.6,.97),(10.2,.90),(10.3,.8)):R.append([((1.45*k)*(abs(sin(a))**.8)*math.copysign(1,sin(a)),16+(-6.4*k)*cos(a)*(1 if cos(a)>0 else .8),z) for a in [2*pi*j/24 for j in range(24)]])
rings(R,H);[fin((0,19,7.6),6.2,3.2,2.2,.07,s*pi/2,H,.6) for s in(1,-1)];[fin((0,-42,0),7.6,6.5,3.6,.08,a,H,2.4) for a in(0,pi/2,pi,-pi/2)]
cyl((0,14,10),.18,4.2,D);cyl((.3,12,10),.3,2.6,D);[box((0,-12+q*7,5.0),(1.6,1.8,.28),D) for q in range(5)]
pr=[]
for b in range(7):
    a=2*pi*b/7;v=[];
    for i in range(6):
        t=i/5;r_=.5+2.3*t;c_=.95*(1-.6*t**4);pit=1.05-.6*t;q=a+.5*t**1.5
        for s in(-.5,.5):v.append((r_*cos(q+s*c_*cos(pit)/r_),-54.3-s*c_*sin(pit),r_*sin(q+s*c_*cos(pit)/r_)))
    pr.append(mesh(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(5)],B,smooth=True))
pr.append(cyl((0,-53.2,0),.62,2.0,B,.1,rot=(pi/2,0,0)));bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in pr];bpy.context.view_layer.objects.active=pr[0];bpy.ops.object.join();pr[0].name='EProp';parts=[o for o in parts if o not in pr];done('attacksub')
# ---- freighter, 150 m
reset();H=mat('Hull navy',(.045,.075,.13),.55);R_=mat('Boot red',(.32,.06,.04),.7);W=mat('House white',(.72,.72,.68),.5);G=mat('Deck green',(.10,.17,.14),.8);K=mat('Glass',(.02,.03,.04),.1);Y=mat('Crane yellow',(.62,.42,.08),.5);O=mat('Lifeboat',(.72,.22,.05),.5)
for lo,hi,m,ex in((-7,.6,R_,1.0),(.6,7.5,H,1.0)):
    RR=[]
    for i in range(33):
        t=i/32;y=75-150*t;w=11.5*min(1,1-(1-min(1,t/.2))**2.2)*(1-.22*max(0,(t-.88)/.12)**2);tp=hi+(2.6*max(0,1-t/.12)**1.4 if hi>1 else 0);RR.append([(w*(.93 if lo<0 else 1),y,lo),(w,y,tp),(-w,y,tp),(-w*(.93 if lo<0 else 1),y,lo)])
    rings(RR,m)
box((0,2,7.4),(20,118,.3),G);cols=[mat('C%d'%i,c,.6) for i,c in enumerate(((.42,.09,.05),(.08,.18,.32),(.45,.38,.30),(.10,.26,.20),(.55,.30,.08),(.35,.36,.37)))]
import random;random.seed(5)
for r in range(8):
    for c in range(7):
        for z in range(random.choice((1,2,2,3))):box((-8.1+c*2.7,50-r*13,7.7+z*2.62),(2.5,12.1,2.55),random.choice(cols),bev=.015)
box((0,-60,7.5),(20,13,11),W,.97,.97);box((0,-58,18.5),(22.6,8,3),W);box((0,-53.9,19.3),(20,.3,1.4),K,bev=0);cyl((0,-65,18),2.4,7,H,2.0);cyl((0,-65,22.5),2.35,1.2,R_);cyl((0,-57,21.5),.3,9,W);box((0,-57,28),(5,.4,.5),W)
for s in(-1,1):box((s*10.6,-62,13),(2,7,2),O,.6,.7);[box((s*10.02,-66+q*3,z),(.1,1.5,.8),K,bev=0) for q in range(4) for z in(9,12,15)]
done('freighter')
# ---- warship (invented design)
reset();G=mat('Grey',(.27,.32,.35),.55);G2=mat('Grey light',(.36,.41,.44),.6);D=mat('Deck',(.075,.095,.10),.85);K=mat('Glass',(.012,.02,.026),.06);B=mat('Boot red',(.20,.035,.03),.7);BK=mat('Boot top',(.012,.014,.016),.6);O=mat('Orange',(.62,.17,.03),.6);WH=mat('White',(.75,.78,.78),.6);L=mat('Lamp',(1,.85,.55),.4,0,5);DK=mat('Dark',(.03,.036,.04),.55)
def hw(t):return 7.1*min(1,(1-(1-min(1,t/.46))**2.3))*(1-.16*max(0,(t-.72)/.28)**1.5)
def dk(t):return 5.4+3.6*max(0,1-t/.42)**1.8
N=48;zs=[(-4.4,.06),(-3.7,.38),(-2.4,.68),(-.9,.83),(.55,.885),(1.15,.90),(2.6,.925),(4.2,.965),(5.0,1.0)]
def hull(a,b,m,inset=0):
    v=[];f=[];n=b-a+1
    for s in(1,-1):
        for i in range(N+1):
            t=i/N
            for j in range(a,b+1):
                z,k=zs[j];d=dk(t);z=z if j<6 else 1.15+(z-1.15)*(d-1.15)/3.85;w=hw(t)*(k+(1-k)*min(1,t/.9)*.55)+.015;fl=max(0,1-t/.22);y=62-124*t+(z*.95 if z<0 else z*.80)*fl;v.append((s*w,y,z))
        o=(0 if s>0 else 1)*(N+1)*n
        for i in range(N):
            for j in range(n-1):q=o+i*n+j;f.append((q,q+1,q+n+1,q+n))
    o=(N+1)*n
    for i in((N,) if b<=8 else ()):
        for j in range(n-1):f.append((i*n+j,i*n+j+1,o+i*n+j+1,o+i*n+j))
    return mesh(v,f,m,name='hull')
hull(0,4,B);hull(4,5,BK);hull(5,8,G)
v=[];f=[]
for i in range(N+1):
    t=i/N;y=62-124*t+dk(t)*.80*max(0,1-t/.22);w=hw(t)-.05;v+=[(-w,y,dk(t)-.12),(w,y,dk(t)-.12)]
mesh(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(N)],D)
# bulwark, rails and stanchions
def P(t,s):return(s*(hw(t)-.12),62-124*t+dk(t)*.80*max(0,1-t/.22),dk(t))
def rod(a,b,r,m,n=4):
    from mathutils import Vector as V
    a,b=V(a),V(b);d=b-a;q=d.to_track_quat('Z','Y');return rings([[tuple(a+q@V((r*cos(2*pi*i/n+.78),r*sin(2*pi*i/n+.78),z))) for i in range(n)] for z in(0,d.length)],m,smooth=False)
for s in(-1,1):
    for i in range(3,46):
        p,q=P(i/48,s),P((i+1)/48,s);rod(p,(p[0],p[1],p[2]+1.05),.035,G2)
        for h in(.55,1.05):rod((p[0],p[1],p[2]+h),(q[0],q[1],q[2]+h),.022,G2,3)
# gun
cyl((0,38,7.0),2.6,.9,G);box((0,37.8,7.8),(3.5,4.8,2.5),G2,.62,.62);rod((0,39.6,9.2),(0,45.6,10.3),.15,DK,8);rod((0,39.4,9.15),(0,41.6,9.55),.26,G2,8)
# vertical launch cells
box((0,28.6,6.0),(6.6,8,1.0),G,1,1);[box((x*1.5-2.25,25.6+y*1.5,7.0),(1.2,1.2,.12),G2,.96,.96,bev=0) for x in range(4) for y in range(5)]
box((0,31.5,5.9),(8,.25,1.7),G,.95,1)
# superstructure, stepped and sloped
box((0,8,5.0),(13.4,33,3.4),G,.93,.985,bev=.02);box((0,11.5,8.4),(11.6,22,3.2),G2,.92,.95,bev=.02);box((0,14.5,11.6),(12.6,11,3.0),G,.88,.84,bev=.02);box((0,13.4,14.6),(7.6,7,1.8),G2,.86,.8,bev=.03)
fr=box((0,19.45,13.0),(11.2,.5,1.05),K,.95,1,bev=0,);[box((x*1.32,19.72,12.95),(.13,.08,1.15),G,bev=0) for x in range(-4,5)]
for s in(-1,1):box((s*5.98,16,13.0),(.12,6.4,1.0),K,.6,1,bev=0);[box((s*6.03,13.4+q*1.3,12.95),(.10,.12,1.1),G,bev=0) for q in range(5)];box((s*7.0,17.6,11.5),(2.2,2.6,.16),D);[rod((s*8.0,16.4+q,11.6),(s*8.0,16.4+q,12.7),.04,G2) for q in(0,1.2,2.4)];rod((s*8,16.4,12.7),(s*8,18.8,12.7),.04,G2)
# portholes, doors, vents, hoses
for s in(-1,1):
    for q in range(9):cyl((s*6.42,-5+q*3.1,7.1),.24,.16,K,rot=(0,s*pi/2,0),n=8)
    for y in(-7,4.6,20):box((s*6.5,y,5.4),(.14,1.0,2.0),G2,bev=0);box((s*6.56,y,5.5),(.1,.1,1.8),DK,bev=0)
    for y in(-2,9,17):box((s*5.62,y,9.3),(.14,1.9,1.0),DK,bev=0);[box((s*5.7,y,9.4+h*.24),(.08,1.8,.06),G2,bev=0) for h in range(4)]
    box((s*6.52,12.5,6.0),(.16,.9,.9),mat('Red',(.55,.03,.02),.5),bev=0)
    # boat bay
    body([(-7.6,.05,.1,.1,10.3),(-6.8,.75,.3,.6,10.2),(-3,.95,.35,.75,10.1),(-.6,.6,.35,.5,10.3),(.2,.05,.2,.1,10.5)],O,n=12,loc=(s*5.3,0,0)) ;[rod((s*6.3,y,8.4),(s*6.3,y,11.6),.13,G2) or rod((s*6.3,y,11.6),(s*5.2,y,12.0),.12,G2) for y in(-6,-1.2)]
    # canister launchers
    for q in range(2):rod((s*1.2,-9.5+q*1.4,9.0),(s*5.6,-8.4+q*1.4,10.8),.55,G2,10)
    # triple tubes and life rafts
    for q in range(3):rod((s*5.4,-17+q*.0,6.0+q*.55),(s*6.2,-12.6,6.0+q*.55),.24,DK,8)
    for q in range(4):cyl((s*6.2,22.5-q*1.7,5.35),.36,1.3,WH,rot=(pi/2,0,0),n=10)
# mast: tapered tower with yards, radar faces and domes
box((0,9.2,14.6),(5.0,5.4,7.2),G,.52,.52,bev=.03);[box((s*1.95,9.2,17.6),(.16,2.4,2.4),DK,.98,1,bev=0,rot=(0,-s*.16,0)) for s in(-1,1)];box((0,11.35,17.6),(2.4,.16,2.4),DK,bev=0,rot=(.17,0,0))
rod((0,9.2,21.8),(0,9.2,31),.34,G2,8);rod((0,9.2,31),(0,9.2,34.5),.09,DK,5)
for z,w in((23,4.6),(25.4,3.4),(28,2.2)):rod((-w,9.2,z),(w,9.2,z),.10,G2,5);[rod((s*w,9.2,z-.6),(s*w,9.2,z+1.3),.05,DK,4) for s in(-1,1)]
for s in(-1,1):rod((s*2.3,9.2,23),(0,9.2,21),.07,G2);rod((0,9.2,30.5),(s*5.4,-14,12.4),.02,DK,3);rod((0,9.2,30.5),(s*4,28,7.4),.02,DK,3)
box((0,9.2,26.2),(5.6,.5,1.2),G2,.9,.6);rings([[(r*cos(2*pi*i/14),13.6+r*sin(2*pi*i/14),16.4+z) for i in range(14)] for r,z in((.9,0),(1.35,.7),(1.4,1.4),(1.0,2.1),(.35,2.5))],WH)
rings([[(r*cos(2*pi*i/14),-11+r*sin(2*pi*i/14),12.0+z) for i in range(14)] for r,z in((.8,0),(1.2,.6),(1.25,1.3),(.85,1.95),(.3,2.3))],WH)
# funnel
box((0,-3.6,8.4),(6.2,8.4,5.4),G2,.72,.78,bev=.04);box((0,-3.9,13.8),(3.9,5.6,.7),DK,.95,.95);[box((s*2.72,-3.6,10.2),(.2,5.4,1.5),DK,.98,.95,bev=0) for s in(-1,1)];[cyl((x,-4+y,14.3),.55,.9,DK,n=10) for x in(-.9,.9) for y in(-1.3,1.3)]
# hangar, close-in gun, flight deck
box((0,-18,5.0),(12.6,18.5,6.6),G,.93,.98,bev=.02);box((0,-27.3,5.3),(8.4,.14,5.4),G2,bev=0);[box((0,-27.4,5.6+q*.7),(8.3,.06,.07),DK,bev=0) for q in range(8)]
cyl((0,-20,11.6),1.1,.7,G2);box((0,-20,12.2),(1.5,1.7,1.7),WH,.8,.8);rod((0,-20.6,13.1),(0,-23.0,13.3),.16,DK,8)
box((0,-41,5.28),(12.0,25,.08),D,bev=0)
def ring(c,r,w,m,n=36):v=[(c[0]+q*cos(2*pi*i/n),c[1]+q*sin(2*pi*i/n),c[2]) for q in(r,r+w) for i in range(n)];mesh(v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,smooth=False)
ring((0,-41,5.40),4.2,.28,WH);[box((x,-41,5.37),(.26,3.2,.04),WH,bev=0) for x in(-.9,.9)];box((0,-41,5.37),(1.8,.26,.04),WH,bev=0);box((0,-30.4,5.37),(10.6,.22,.04),WH,bev=0)
# hull number, anchor, bilge
SEG={'7':'abc','3':'abgcd','1':'bc'}
def dig(ch,s,y,z,h=2.3):
    for g in SEG[ch]:
        u,w,a,b={'a':(0,h,.9,.24),'g':(0,h/2,.9,.24),'d':(0,0,.9,.24),'b':(.55,h*.75,.24,h/2),'c':(.55,h*.25,.24,h/2)}[g];t=(62-(y+s*u))/124;x=s*(hw(t)*(.925+(.075)*min(1,t/.9)*.55)+.33);box((x,y+s*u,z+w-b/2),(.07,a,b),WH,bev=0)
for s in(-1,1):[dig(c,s,27+s*1.6*(i-1),2.6) for i,c in enumerate('731')]
for c in((0,9.2,34.6),(6.7,17.6,12.2),(-6.7,17.6,12.2),(0,-61,6.2),(3,-27.5,11.2),(-3,-27.5,11.2)):cyl(c,.24,.42,L,n=8)
done('frigate')
# ---- destroyer: longer, heavier, two gun mounts, twin funnels, lattice mast
reset();G=mat('Grey',(.225,.265,.30),.55);G2=mat('Grey light',(.31,.355,.39),.6);D=mat('Deck',(.075,.095,.10),.85);K=mat('Glass',(.012,.02,.026),.06);B=mat('Boot red',(.20,.035,.03),.7);BK=mat('Boot top',(.012,.014,.016),.6);O=mat('Orange',(.62,.17,.03),.6);WH=mat('White',(.75,.78,.78),.6);L=mat('Lamp',(1,.85,.55),.4,0,5);DK=mat('Dark',(.03,.036,.04),.55)
def hw(t):return 7.1*min(1,(1-(1-min(1,t/.46))**2.3))*(1-.16*max(0,(t-.72)/.28)**1.5)
def dk(t):return 5.4+3.6*max(0,1-t/.42)**1.8
N=48;zs=[(-4.4,.06),(-3.7,.38),(-2.4,.68),(-.9,.83),(.55,.885),(1.15,.90),(2.6,.925),(4.2,.965),(5.0,1.0)]
def hull(a,b,m,inset=0):
    v=[];f=[];n=b-a+1
    for s in(1,-1):
        for i in range(N+1):
            t=i/N
            for j in range(a,b+1):
                z,k=zs[j];d=dk(t);z=z if j<6 else 1.15+(z-1.15)*(d-1.15)/3.85;w=hw(t)*(k+(1-k)*min(1,t/.9)*.55)+.015;fl=max(0,1-t/.22);y=62-124*t+(z*.95 if z<0 else z*.80)*fl;v.append((s*w,y,z))
        o=(0 if s>0 else 1)*(N+1)*n
        for i in range(N):
            for j in range(n-1):q=o+i*n+j;f.append((q,q+1,q+n+1,q+n))
    o=(N+1)*n
    for i in((N,) if b<=8 else ()):
        for j in range(n-1):f.append((i*n+j,i*n+j+1,o+i*n+j+1,o+i*n+j))
    return mesh(v,f,m,name='hull')
hull(0,4,B);hull(4,5,BK);hull(5,8,G)
v=[];f=[]
for i in range(N+1):
    t=i/N;y=62-124*t+dk(t)*.80*max(0,1-t/.22);w=hw(t)-.05;v+=[(-w,y,dk(t)-.12),(w,y,dk(t)-.12)]
mesh(v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(N)],D)
# bulwark, rails and stanchions
def P(t,s):return(s*(hw(t)-.12),62-124*t+dk(t)*.80*max(0,1-t/.22),dk(t))
def rod(a,b,r,m,n=4):
    from mathutils import Vector as V
    a,b=V(a),V(b);d=b-a;q=d.to_track_quat('Z','Y');return rings([[tuple(a+q@V((r*cos(2*pi*i/n+.78),r*sin(2*pi*i/n+.78),z))) for i in range(n)] for z in(0,d.length)],m,smooth=False)
for s in(-1,1):
    for i in range(3,46):
        p,q=P(i/48,s),P((i+1)/48,s);rod(p,(p[0],p[1],p[2]+1.05),.035,G2)
        for h in(.55,1.05):rod((p[0],p[1],p[2]+h),(q[0],q[1],q[2]+h),.022,G2,3)
# gun
cyl((0,38,7.0),2.6,.9,G);box((0,37.8,7.8),(3.5,4.8,2.5),G2,.62,.62);rod((0,39.6,9.2),(0,45.6,10.3),.15,DK,8);rod((0,39.4,9.15),(0,41.6,9.55),.26,G2,8)
# second mount, superfiring
box((0,30.4,5.9),(7.4,7.0,2.1),G,.94,.94);cyl((0,30.2,8.0),2.3,.7,G);box((0,30.0,8.6),(3.4,4.6,2.4),G2,.62,.62);[rod((x_,31.8,10.0),(x_,37.4,11.2),.14,DK,8) for x_ in(-.45,.45)]
# vertical launch cells

# superstructure, stepped and sloped
box((0,8,5.0),(13.4,33,3.4),G,.93,.985,bev=.02);box((0,11.5,8.4),(11.6,22,3.2),G2,.92,.95,bev=.02);box((0,14.5,11.6),(12.6,11,3.0),G,.88,.84,bev=.02);box((0,13.4,14.6),(7.6,7,1.8),G2,.86,.8,bev=.03)
fr=box((0,19.45,13.0),(11.2,.5,1.05),K,.95,1,bev=0,);[box((x*1.32,19.72,12.95),(.13,.08,1.15),G,bev=0) for x in range(-4,5)]
for s in(-1,1):box((s*5.98,16,13.0),(.12,6.4,1.0),K,.6,1,bev=0);[box((s*6.03,13.4+q*1.3,12.95),(.10,.12,1.1),G,bev=0) for q in range(5)];box((s*7.0,17.6,11.5),(2.2,2.6,.16),D);[rod((s*8.0,16.4+q,11.6),(s*8.0,16.4+q,12.7),.04,G2) for q in(0,1.2,2.4)];rod((s*8,16.4,12.7),(s*8,18.8,12.7),.04,G2)
# portholes, doors, vents, hoses
for s in(-1,1):
    for q in range(9):cyl((s*6.42,-5+q*3.1,7.1),.24,.16,K,rot=(0,s*pi/2,0),n=8)
    for y in(-7,4.6,20):box((s*6.5,y,5.4),(.14,1.0,2.0),G2,bev=0);box((s*6.56,y,5.5),(.1,.1,1.8),DK,bev=0)
    for y in(-2,9,17):box((s*5.62,y,9.3),(.14,1.9,1.0),DK,bev=0);[box((s*5.7,y,9.4+h*.24),(.08,1.8,.06),G2,bev=0) for h in range(4)]
    box((s*6.52,12.5,6.0),(.16,.9,.9),mat('Red',(.55,.03,.02),.5),bev=0)
    # boat bay
    body([(-7.6,.05,.1,.1,10.3),(-6.8,.75,.3,.6,10.2),(-3,.95,.35,.75,10.1),(-.6,.6,.35,.5,10.3),(.2,.05,.2,.1,10.5)],O,n=12,loc=(s*5.3,0,0)) ;[rod((s*6.3,y,8.4),(s*6.3,y,11.6),.13,G2) or rod((s*6.3,y,11.6),(s*5.2,y,12.0),.12,G2) for y in(-6,-1.2)]
    # canister launchers
    for q in range(2):rod((s*1.2,-9.5+q*1.4,9.0),(s*5.6,-8.4+q*1.4,10.8),.55,G2,10)
    # triple tubes and life rafts
    for q in range(3):rod((s*5.4,-17+q*.0,6.0+q*.55),(s*6.2,-12.6,6.0+q*.55),.24,DK,8)
    for q in range(4):cyl((s*6.2,22.5-q*1.7,5.35),.36,1.3,WH,rot=(pi/2,0,0),n=10)
# mast: four-legged lattice with a long search radar and a fire-control drum
box((0,9.6,14.6),(6.6,6.4,2.6),G,.84,.84,bev=.03)
for k in range(7):
    z0,z1=17+k*2.3,17+(k+1)*2.3;r0,r1=2.3-k*.27,2.3-(k+1)*.27;c4=[(-1,-1),(1,-1),(1,1),(-1,1)]
    for q in range(4):
        u,w_=c4[q],c4[(q+1)%4];rod((u[0]*r0,9.6+u[1]*r0,z0),(u[0]*r1,9.6+u[1]*r1,z1),.13,G2,5);rod((u[0]*r0,9.6+u[1]*r0,z0),(w_[0]*r1,9.6+w_[1]*r1,z1),.06,G2,3);rod((u[0]*r1,9.6+u[1]*r1,z1),(w_[0]*r1,9.6+w_[1]*r1,z1),.06,G2,3)
rod((0,9.6,33),(0,9.6,39),.12,DK,5);box((0,9.6,27.6),(3.6,3.2,.2),D);[rod((-w,9.6,z),(w,9.6,z),.09,G2,4) for z,w in((30.4,3.6),(34.8,2.4),(36.8,1.5))]
rings([[(-4.2+8.4*i/14,11.4+.9*(2*i/14-1)**2+dy,28.4+zz) for i in range(15)]+[(4.2-8.4*i/14,11.6+.9*(1-2*i/14)**2+dy,28.4+zz) for i in range(15)] for zz,dy in((0,.25),(1.5,0),(2.3,.2))],G2,smooth=False)
cyl((0,13.4,16.4),1.0,1.4,G2);cyl((0,13.4,17.9),1.55,1.5,DK,1.3,rot=(-1.2,0,0));cyl((0,-15.5,12.6),1.0,1.2,G2);cyl((0,-15.5,13.9),1.4,1.4,DK,1.2,rot=(1.2,0,0))
for s in(-1,1):rod((0,9.6,38),(s*5.2,-26,12),.02,DK,3);rod((0,9.6,38),(s*3.4,33,9),.02,DK,3)
# twin raked funnels
for y in(-1.8,-11.4):
    box((0,y,8.4),(5.2,6.2,6.6),G2,.70,.82,bev=.05);box((0,y-.2,15.0),(3.4,4.8,.8),DK,.95,.95);[cyl((x,y-.2+q,15.6),.5,.9,DK,n=10) for x in(-.8,.8) for q in(-1.1,1.1)];[box((s*2.3,y,10.2),(.2,3.6,1.7),DK,.98,.95,bev=0) for s in(-1,1)]
box((0,-6.6,8.4),(7.4,3.2,2.4),G,.9,.9);[rod((s*1.0,-6.6,10.9),(s*5.4,-6.0,12.0),.42,G2,10) for s in(-1,1)]
# hangar, close-in gun, flight deck
box((0,-20.6,5.0),(12.2,13.4,6.0),G,.93,.98,bev=.02);box((0,-27.3,5.3),(8.4,.14,5.4),G2,bev=0);[box((0,-27.4,5.6+q*.7),(8.3,.06,.07),DK,bev=0) for q in range(8)]
cyl((0,-22,11.0),1.1,.7,G2);box((0,-22,11.6),(1.5,1.7,1.7),WH,.8,.8);rod((0,-22.6,12.5),(0,-25.0,12.7),.16,DK,8)
box((0,-41,5.28),(12.0,25,.08),D,bev=0)
def ring(c,r,w,m,n=36):v=[(c[0]+q*cos(2*pi*i/n),c[1]+q*sin(2*pi*i/n),c[2]) for q in(r,r+w) for i in range(n)];mesh(v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,smooth=False)
ring((0,-41,5.40),4.2,.28,WH);[box((x,-41,5.37),(.26,3.2,.04),WH,bev=0) for x in(-.9,.9)];box((0,-41,5.37),(1.8,.26,.04),WH,bev=0);box((0,-30.4,5.37),(10.6,.22,.04),WH,bev=0)
# hull number, anchor, bilge
SEG={'5':'afgcd','0':'abcdef','8':'abcdefg'}
def dig(ch,s,y,z,h=2.3):
    for g in SEG[ch]:
        u,w,a,b={'a':(0,h,.9,.24),'g':(0,h/2,.9,.24),'d':(0,0,.9,.24),'b':(.55,h*.75,.24,h/2),'c':(.55,h*.25,.24,h/2),'e':(-.55,h*.25,.24,h/2),'f':(-.55,h*.75,.24,h/2)}[g];t=(62-(y+s*u))/124;x=s*(hw(t)*(.925+(.075)*min(1,t/.9)*.55)+.33);box((x,y+s*u,z+w-b/2),(.07,a,b),WH,bev=0)
for s in(-1,1):[dig(c,s,27+s*1.6*(i-1),2.6) for i,c in enumerate('508')]
for c in((0,9.2,34.6),(6.7,17.6,12.2),(-6.7,17.6,12.2),(0,-61,6.2),(3,-27.5,11.2),(-3,-27.5,11.2)):cyl(c,.24,.42,L,n=8)
done('destroyer')
# ---- naval helicopter
reset();G=mat('Grey',(.30,.35,.38),.5);K=mat('Glass',(.015,.025,.03),.06);D=mat('Dark',(.03,.035,.04),.6);R_=mat('Red',(.6,.05,.03),.5)
body([(4.6,.05,.05,.05,-.35),(4.2,.62,.5,.45,-.3),(3.3,1.0,.95,.75,-.15),(2.2,1.15,1.25,.95,0),(.4,1.2,1.35,1.0,0),(-1.6,1.15,1.3,.95,.05),(-2.8,.8,.95,.6,.25),(-4.2,.45,.55,.35,.45),(-8.2,.24,.3,.24,.75)],G);body([(4.05,.3,.4,.15,.0),(3.4,.86,.72,.2,.22),(2.5,1.06,.98,.2,.3),(1.75,1.08,1.06,.2,.3)],K)
box((0,-.4,1.2),(1.3,3.2,.75),G,.7,.8);fin((0,-7.4,.8),2.2,1.5,.9,.12,0,G,.8);[fin((0,-7.2,.8),1.5,.9,.7,.1,s*pi/2,G) for s in(1,-1)];cyl((0,-.3,1.9),.12,.7,D)
for s in(-1,1):cyl((s*1.25,1.7,-1.35),.26,.2,D,rot=(0,pi/2,0));cyl((s*1.1,1.7,-1.3),.07,.7,D);cyl((s*1.55,-.6,-.7),.2,2.4,R_,rot=(pi/2,0,0));box((s*1.15,.6,-.1),(.1,1.1,.9),K,bev=0)
rt=[box((0,3.3,2.55),(.36,6.2,.06),D,.8,1,rot=(0,0,0))]
def blade(a):
    v=[(-.18,.4,0),(.18,.4,0),(.15,6.6,.05),(-.15,6.6,.05)];v=[(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z) for x,y,z in v];return mesh(v+[(x,y,z+.04) for x,y,z in v],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],D,(0,0,0),smooth=False)
bpy.data.objects.remove(rt[0]);parts.pop();rt=[blade(2*pi*i/5) for i in range(5)]+[cyl((0,0,-.1),.3,.3,D)]
bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in rt];bpy.context.view_layer.objects.active=rt[0];bpy.ops.object.join();rt[0].name='Rotor';rt[0].location=(0,-.3,2.6);parts=[o for o in parts if o not in rt];done('helo')
