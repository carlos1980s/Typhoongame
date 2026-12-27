"""Typhoon-class (Project 941) submarine, built from public dimensions: 175 m x 23 m.
Run:  python3 textures.py && python3 build_typhoon.py      (needs `pip install bpy`)
or open Blender > Scripting and run this file.
Blender +Y = bow, +X = starboard, +Z = up, 1 unit = 1 m, origin = hull centre."""
import bpy,bmesh,math,os,sys
from mathutils import Vector
from math import sin,cos,pi
HERE=os.path.dirname(os.path.abspath(__file__));OUT=os.path.join(HERE,'..','out')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;L=175.0
Y=lambda s:L/2-s                       # s = metres from the bow
root=bpy.data.objects.new('Typhoon',None);sc.collection.objects.link(root)

# ---------------------------------------------------------------- materials
def img(n,data=False):
    i=bpy.data.images.load(f'{HERE}/tex/{n}.jpg')
    if data:i.colorspace_settings.name='Non-Color'
    return i
def mat(name,color=(.1,.1,.1),rough=.5,metal=0,emit=None,tex=None,ns=1.0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    nt=m.node_tree;b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if emit:b.inputs['Emission Color'].default_value=(*emit[0],1);b.inputs['Emission Strength'].default_value=emit[1]
    if tex:
        c,n,o=[nt.nodes.new('ShaderNodeTexImage') for _ in range(3)]
        c.image=img(tex+'_color');n.image=img(tex+'_normal',1);o.image=img(tex+'_orm',1)
        nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=ns
        sp=nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(c.outputs[0],b.inputs['Base Color']);nt.links.new(n.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal'])
        nt.links.new(o.outputs[0],sp.inputs[0]);nt.links.new(sp.outputs['Green'],b.inputs['Roughness'])
    return m
HULL=mat('Hull',tex='hull',ns=.6);PLATE=mat('Plating',tex='plate',ns=.55)
BRONZE=mat('Propeller bronze',(.42,.24,.10),.32,1);STEEL=mat('Mast steel',(.36,.39,.40),.42,.7)
GLASS=mat('Bridge glass',(.012,.02,.025),.06,0);DARK=mat('Recess',(.012,.014,.015),.8)
RED=mat('Red star',(.55,.02,.015),.5);WHITE=mat('White paint',(.62,.62,.58),.6);LINER=mat('Hatch liner',(.40,.16,.07),.6)
LG=mat('Light green',(0,.2,.08),.3,0,((.05,1,.3),6));LR=mat('Light red',(.3,0,0),.3,0,((1,.06,.03),6));LW=mat('Light white',(.5,.5,.5),.3,0,((1,.93,.8),6))

# ---------------------------------------------------------------- helpers
def obj(name,verts,faces,m,uv=None,smooth=True,parent=root,loc=(0,0,0),sharp=35):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in verts],[],faces);me.validate()
    o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.parent=parent;o.location=loc
    me.materials.append(m)
    l=me.uv_layers.new(name='UVMap')
    if uv:
        for poly in me.polygons:
            for li in poly.loop_indices:l.data[li].uv=uv[me.loops[li].vertex_index]
    fix(o,smooth,sharp)
    if not uv:boxuv(o)
    return o
def fix(o,smooth=True,sharp=35):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for f in bm.faces:f.smooth=smooth
    for e in bm.edges:
        if len(e.link_faces)==2 and e.calc_face_angle(0)>math.radians(sharp):e.smooth=False
    bm.to_mesh(o.data);bm.free()
def boxuv(o,k=1/12):
    me=o.data;l=me.uv_layers[0].data
    for p in me.polygons:
        n=p.normal;a=max(range(3),key=lambda i:abs(n[i]))
        for li in p.loop_indices:
            c=me.vertices[me.loops[li].vertex_index].co+o.location
            l[li].uv={0:(c.y*k,c.z*k),1:(c.x*k,c.z*k),2:(c.y*k,c.x*k)}[a]
def loft(rings,closed=True,cap=(1,1)):
    n=len(rings[0]);v=[p for r in rings for p in r];f=[]
    for i in range(len(rings)-1):
        for j in range(n if closed else n-1):
            k=(j+1)%n;f.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    if cap[0]:f.append(tuple(range(n)))
    if cap[1]:f.append(tuple(range((len(rings)-1)*n,len(rings)*n)))
    return v,f
def sgn(a,p):return math.copysign(abs(a)**p,a)
def box(name,c,s,m,bev=0,**k):
    x,y,z=[q/2 for q in s]
    v=[(a,b,d) for a in(-x,x) for b in(-y,y) for d in(-z,z)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=obj(name,v,f,m,smooth=False,loc=c,**k)
    if bev:bevel(o,bev)
    return o
def bevel(o,w,seg=2):
    bm=bmesh.new();bm.from_mesh(o.data)
    e=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.6]
    bmesh.ops.bevel(bm,geom=e,offset=w,segments=seg,affect='EDGES',profile=.5);bm.to_mesh(o.data);bm.free();fix(o,True,50);boxuv(o)
def lathe(name,prof,m,axis='z',seg=32,**k):
    """prof = [(r, h)...]"""
    R=[]
    for r,h in prof:
        ring=[]
        for i in range(seg):
            a=2*pi*i/seg;x,y=r*cos(a),r*sin(a)
            ring.append((x,y,h) if axis=='z' else (x,h,y))
        R.append(ring)
    closed=prof[0]==prof[-1]
    v,f=loft(R,True,(0,0) if closed else (1,1));return obj(name,v,f,m,**k)
def cyl(name,c,r,h,m,seg=16,axis='z',r2=None,**k):return lathe(name,[(r,0),(r if r2 is None else r2,h)],m,axis,seg,loc=c,**k)
def tube(name,pts,r,m,seg=5,**k):
    R=[]
    for i,p in enumerate(pts):
        p=Vector(p);d=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized()
        a=d.cross(Vector((0,0,1)));a=a.normalized() if a.length>.01 else Vector((1,0,0));b=d.cross(a)
        R.append([p+a*r*cos(2*pi*j/seg)+b*r*sin(2*pi*j/seg) for j in range(seg)])
    v,f=loft(R);return obj(name,v,f,m,**k)
def join(name,objs):
    """merge static parts into one mesh, keeping materials (fewer draw calls on phones)"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();objs[0].name=name;objs[0].data.name=name;return objs[0]
def foil(name,root_c,tip_c,rc,tc,th,m,span='x',sweep=0,**k):
    """symmetrical wing section, span along x or z, chord along y (leading edge toward the bow)"""
    N=10;prof=[]
    for i in range(N+1):
        t=(1-cos(pi*i/N))/2;prof.append((t,5*.18*(.2969*t**.5-.126*t-.3516*t*t+.2843*t**3-.1036*t**4)/.18))
    pr=prof+[(t,-h) for t,h in prof[-2:0:-1]];R=[]
    for q,(s,scale) in enumerate([(0,1),(.5,1),(.93,1),(1,.55)]):
        ch=rc+(tc-rc)*s;p=root_c+(tip_c-root_c)*s;off=-sweep*s
        R.append([( (p,off-t*ch,h*th*ch*scale) if span=='x' else (h*th*ch*scale,off-t*ch,p)) for t,h in pr])
    v,f=loft(R);return obj(name,v,f,m,sharp=50,**k)

# ---------------------------------------------------------------- outer hull
HW,HT,HB=11.65,7.45,7.55
def section(s):
    if s<24:
        q=(1-(1-s/24)**2.25)**(1/2.15);return HW*q,HT*(1-(1-s/24)**2.6)**(1/2.1),HB*(1-(1-s/24)**2.2)**(1/2.0),-0.4*(1-s/24)
    if s<112:return HW,HT,HB,0
    t=(s-112)/(169-112);e=t*t*(3-2*t)
    w=HW*(1-t**1.75)+.35*t;return w,HT*(1-t**1.9)+.5*t,HB*(1-t**1.7)+.5*t,1.1*e
st=[24*(1-cos(pi/2*i/22)) for i in range(1,23)]+[24+88*i/40 for i in range(1,41)]+[112+57*i/34 for i in range(1,35)]
N=48;rings=[];uv=[]
def girth(s):
    w,t,b,z0=section(s);r=[]
    for j in range(N+1):
        a=pi*j/N;p=2/2.35;r.append((w*sgn(sin(a),p),z0+(t if a<pi/2 else b)*sgn(cos(a),p)))
    return r
V=[(0,Y(0),-.4)]*(N+1);UV=[(0,1-j/N) for j in range(N+1)]
for s in st:
    for j,(x,z) in enumerate(girth(s)):V.append((x,Y(s),z));UV.append((s/L,1-j/N))
R=len(st)+1;F=[]
for i in range(R-1):
    for j in range(N):
        a=i*(N+1)+j;q=(a,a+1,a+N+2,a+N+1)
        F.append(q if i else (a,a+N+2,a+N+1))
F.append(tuple((R-1)*(N+1)+j for j in range(N+1)))
n=len(V);F+= [tuple(n+i for i in f) for f in F];V+=[(-x,y,z) for x,y,z in V];UV+=UV
hull=obj('Hull',V,F,HULL,uv=UV)
bm=bmesh.new();bm.from_mesh(hull.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.002);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(hull.data);bm.free()

# ---------------------------------------------------------------- casing (flat missile deck)
static=[]
CZ=8.05
def casing(s):
    a=min(1,max(0,(s-13)/13));b=min(1,max(0,(150-s)/34));k=min(sin(a*pi/2),sin(b*pi/2));return 6.9*(.35+.65*k),k
R=[]
for i in range(49):
    s=13+137*i/48;w,k=casing(s);w0,t0,b0,z0=section(s);top=z0+t0
    zt=top-.7+ (CZ-top+.7)*min(1,k*1.5) if s<90 else max(top-.5,top-.5+(CZ-top+.5)*k)
    ring=[]
    for j in range(25):
        a=pi*j/24;ring.append((w*sgn(cos(a),.42),Y(s),zt-1.9+1.9*sgn(sin(a),.42) if j not in(0,24) else zt-3.2))
    R.append(ring)
v,f=loft(R,False,(1,1));static.append(obj('Casing',v,f,PLATE,sharp=40))
for x in(-6.1,6.1):                      # handrails
    pts=[(x,Y(s),CZ+1.0) for s in range(30,86,5)];static.append(tube('Rail',pts,.045,STEEL,4))
    for p in pts:static.append(tube('Post',[(p[0],p[1],CZ-.3),p],.045,STEEL,4))

# ---------------------------------------------------------------- 20 missile hatches, two rows of ten, ahead of the sail
for i in range(10):
    for sd,x in(('P',-2.75),('S',2.75)):
        s=31+i*5.35;c=(x,Y(s),CZ-.05)
        static.append(lathe('Coaming',[(1.95,-.4),(1.95,.10),(1.72,.16),(1.72,-.4)],PLATE,loc=c,seg=28))
        static.append(lathe('Tube',[(1.70,-.35),(1.70,.02)],LINER,loc=c,seg=28))
        # hinge on the outboard side so the lid swings up and out
        hx=x+math.copysign(1.9,x);d=-math.copysign(1.9,x)
        lid=lathe(f'Hatch_{sd}{i+1:02d}',[(1.70,.06),(1.74,.20),(1.62,.30),(.5,.36)],PLATE,seg=28,loc=(hx,Y(s),CZ-.05))
        for q in lid.data.vertices:q.co.x+=d
        lid.data.update()

# ---------------------------------------------------------------- sail
def oval(z,s0,s1,w,n=40,p=.72,nose=.9):
    c,h=(s0+s1)/2,(s1-s0)/2;r=[]
    for j in range(n):
        a=2*pi*j/n;fx=cos(a);r.append((w*sgn(sin(a),p if fx<0 else nose),Y(c-h*sgn(fx,.86)),z))
    return r
v,f=loft([oval(6.2,83,127,6.3),oval(8.3,83.6,126,6.0),oval(9.9,85.5,123,5.35),oval(10.7,88,120.5,4.5),oval(11.0,90,119,3.9)])
static.append(obj('Sail base',v,f,PLATE,sharp=60))
SR=[oval(10.6,91.2,118,3.55),oval(12.5,91.5,117.6,3.45),oval(15.2,92.0,117,3.3),oval(16.6,92.2,116.6,3.22),oval(17.0,92.6,116.2,2.95),oval(17.05,93.2,115.6,2.6)]
v,f=loft(SR);static.append(obj('Sail',v,f,PLATE,sharp=60))
ST=17.05
win=oval(14.95,91.93,117,3.38,n=88)         # wrap-around bridge windows
for j in list(range(-8,9)):
    a,b=Vector(win[j%88]),Vector(win[(j+1)%88]);d=(b-a);a=a+d*.1;b=b-d*.1
    o=Vector((d.y,-d.x,0)).normalized()*.05
    if o.dot(Vector((a.x,a.y-Y(98),0)))<0:o=-o
    static.append(obj('Window',[a+o,b+o,b+o+Vector((0,0,.85)),a+o+Vector((0,0,.85)),a-o*3,b-o*3,b-o*3+Vector((0,0,.85)),a-o*3+Vector((0,0,.85))],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2)],GLASS,smooth=False))
static.append(box('Bridge well',(0,Y(96.5),ST+.02),(3.2,3.4,.1),DARK))
for a in(-1.65,1.65):static.append(box('Bridge coaming',(a,Y(96.5),ST+.28),(.14,3.6,.56),PLATE,.04))
static.append(box('Bridge screen',(0,Y(94.7),ST+.32),(3.4,.14,.64),PLATE,.04))
for x in(-1,1):                                # escape chambers beside the sail, doors, star
    static.append(lathe('Escape chamber',[(2.0,-2.2),(2.0,.22),(1.75,.42),(.4,.5)],PLATE,loc=(x*4.0,Y(107),9.75),seg=32))
    static.append(lathe('Chamber ring',[(1.25,.42),(1.35,.56),(1.2,.6),(1.1,.42)],WHITE,loc=(x*4.0,Y(107),9.77),seg=32))
    static.append(box('Door',(x*3.48,Y(112.5),12.1),(.12,.95,2.0),DARK,.03))
    for k in range(9):static.append(box('Rung',(x*(3.42-k*.028),Y(108.5),11.2+k*.6),(.16,.55,.07),STEEL))
    P=[];cz,cy=13.2,Y(98.6)
    for k in range(10):
        r=1.15 if k%2==0 else .45;a=pi/2+k*pi/5;z=cz+r*sin(a);P.append((x*(3.37+(15.2-z)*.056+.07),cy+r*cos(a),z))
    P+= [(p[0]-x*.3,p[1],p[2]) for p in P]
    static.append(obj('Star',P,[tuple(range(10)),tuple(range(19,9,-1))]+[(i,(i+1)%10,10+(i+1)%10,10+i) for i in range(10)],RED,smooth=False))
for k in range(5):static.append(box('Mast well',(0 if k%2 else .5,Y(101+k*2.6),ST+.03),(1.0,1.3,.1),DARK))

# ---------------------------------------------------------------- masts (each its own object, raised = local z 0)
def mast(name,s,x,parts):
    o=join(name,parts);o.location=(x,Y(s),ST);return o
O=(0,0,0)
mast('Mast_Periscope',101,.5,[cyl('a',O,.20,9.5,STEEL),cyl('b',(0,0,9.5),.13,1.2,STEEL),box('c',(0,0,10.95),(.34,.42,.62),STEEL,.06),box('g',(0,.22,11.0),(.2,.03,.26),GLASS)])
mast('Mast_Attack',103.6,0,[cyl('a',O,.16,8.4,STEEL),cyl('b',(0,0,8.4),.09,1.5,STEEL),cyl('c',(0,0,9.9),.12,.3,GLASS)])
mast('Mast_Radar',106.2,.5,[cyl('a',O,.32,5.4,STEEL),box('b',(0,0,5.6),(.6,.6,.5),STEEL,.08),box('c',(0,0,6.15),(3.3,.42,.62),PLATE,.12)])
mast('Mast_Snorkel',108.8,0,[cyl('a',O,.55,4.6,PLATE,20),lathe('b',[(.55,0),(.85,.25),(.85,1.0),(.6,1.25)],PLATE,loc=(0,0,4.6),seg=20)])
mast('Mast_Comms',111.4,.5,[cyl('a',O,.26,6.0,STEEL),lathe('b',[(.26,0),(.78,.35),(.78,1.3),(.45,1.85),(.1,2.0)],WHITE,loc=(0,0,6.0),seg=20)])

# ---------------------------------------------------------------- stern: shaft fairings, ducts, propellers
PX,PZ,PS=5.35,.9,159.0
for x in(-1,1):
    R=[]
    for i in range(20):
        t=i/19;s=122+(PS-1.0-122)*t;r=3.9*(1-t**2.1)+.78;ox=PX*(.86+.14*t);oz=PZ*t
        R.append([(x*ox+r*cos(2*pi*j/28),Y(s),oz+r*sin(2*pi*j/28)) for j in range(28)])
    v,f=loft(R);static.append(obj('Shaft fairing',v,f,PLATE,sharp=60))
    static.append(lathe('Duct',[(2.92,1.9),(3.08,2.05),(3.26,1.7),(3.3,.8),(3.12,-1.2),(3.02,-1.45),(2.94,-1.3),(2.88,.4),(2.92,1.9)],PLATE,axis='y',seg=48,loc=(x*PX,Y(PS),PZ),sharp=60))
    for a in(pi/2,pi*7/6,pi*11/6):              # struts
        c,s_=cos(a),sin(a);q=[]
        for r in(.6,3.05):
            for dy,w in((1.75,.02),(1.35,.13),(.75,.1),(.35,.02)):q.append((c*r-s_*w,dy,s_*r+c*w))
            for dy,w in((.75,-.1),(1.35,-.13)):q.append((c*r-s_*w,dy,s_*r+c*w))
        static.append(obj('Strut',q,[(0,1,2,3,4,5),(6,11,10,9,8,7)]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],PLATE,loc=(x*PX,Y(PS)+.35,PZ)))
    parts=[lathe('Hub',[(.78,1.0),(.8,.3),(.74,-.5),(.5,-1.3),(.12,-1.75)],BRONZE,axis='y',seg=24)]
    for b in range(7):                          # seven skewed, twisted blades
        VV=[];K=9;M=6
        for side in(1,-1):
            for i in range(K+1):
                t=i/K;r=.68+2.12*t;ch=(1.0+1.15*sin(pi*min(1,t*.95+.1))**.8)*(1-.72*t**7);pit=math.radians(66-38*t);skew=.62*t**1.6
                for j in range(M+1):
                    u=j/M-.5;th=.075*(1-t*.75)*(1-(2*u)**2)*side
                    along=u*ch;tang=along*cos(pit)-th*sin(pit);ax=along*sin(pit)+th*cos(pit)
                    a=2*pi*b/7+x*(skew+tang/r);VV.append((r*cos(a),-ax*1.0-.15*t,r*sin(a)))
        FF=[];n=(K+1)*(M+1)
        for sd in(0,1):
            for i in range(K):
                for j in range(M):
                    q=sd*n+i*(M+1)+j;fa=(q,q+1,q+M+2,q+M+1);FF.append(fa if sd else fa[::-1])
        o=obj('Blade',VV,FF,BRONZE,sharp=80)
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();parts.append(o)
    p=join('Prop_'+('S' if x>0 else 'P'),parts);p.location=(x*PX,Y(PS),PZ)
    # fixed stabiliser with moving stern plane
    static.append(foil('Stabiliser',x*3,x*12.4,9.0,4.6,.13,PLATE,sweep=3.2,loc=(0,Y(145.6),PZ)))
    foil('SternPlane_'+('S' if x>0 else 'P'),x*0,x*3.7,3.0,2.5,.16,PLATE,loc=(x*8.85,Y(154.0),PZ))
    # retractable bow planes
    foil('BowPlane_'+('S' if x>0 else 'P'),0,x*6.2,3.9,3.2,.14,PLATE,sweep=.4,loc=(x*9.6,Y(24),2.2))
# fins and rudders
static.append(foil('Upper fin',1,11.6,14.5,6.6,.11,PLATE,span='z',sweep=6.9,loc=(0,Y(149.5),0)))
static.append(foil('Lower fin',-.5,-8.3,12.5,6.4,.11,PLATE,span='z',sweep=5.1,loc=(0,Y(151.5),0)))
foil('Rudder_Upper',0,8.6,4.1,3.5,.17,PLATE,span='z',loc=(0,Y(163.2),2.6))
foil('Rudder_Lower',0,-6.6,4.1,3.5,.17,PLATE,span='z',loc=(0,Y(163.2),-1.3))
# lights, bollards
static+= [cyl('LightP',(-3.2,Y(100),16.0),.17,.3,LR,10),cyl('LightS',(3.2,Y(100),16.0),.17,.3,LG,10),cyl('LightT',(0,Y(156.5+6.9),11.55),.16,.35,LW,10),cyl('LightF',(0,Y(93.4),ST+.6),.16,.35,LW,10)]
for s in(22,27,128,134):
    for x in(-4,4):static.append(cyl('Bollard',(x,Y(s),CZ-(.1 if s<100 else .35 if s<130 else .8)),.2,.6,STEEL,10))
join('Superstructure',static)

# ---------------------------------------------------------------- ambient occlusion into vertex colours
meshes=[o for o in sc.objects if o.type=='MESH']
bpy.ops.preferences.addon_enable(module='cycles');sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=48
sc.world=bpy.data.worlds.new('World');sc.world.light_settings.distance=9
for o in meshes:
    a=o.data.color_attributes.new('Col','FLOAT_COLOR','CORNER');o.data.color_attributes.active_color=a;o.data.attributes.render_color_index if 0 else None
sc.render.bake.target='VERTEX_COLORS'
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:o.select_set(True)
bpy.context.view_layer.objects.active=meshes[0];bpy.ops.object.bake(type='AO')
import numpy as np
for o in meshes:                                # soften + average per vertex so shading stays smooth
    at=o.data.color_attributes['Col'];n=len(at.data);c=np.empty(n*4,np.float32);at.data.foreach_get('color',c);c=c.reshape(-1,4)[:,0]
    vi=np.empty(n,np.int32);o.data.loops.foreach_get('vertex_index',vi);nv=len(o.data.vertices)
    m=np.bincount(vi,c,nv)/np.maximum(np.bincount(vi,minlength=nv),1);m=np.clip(.25+.8*m,0,1)[vi].astype(np.float32)
    at.data.foreach_set('color',np.column_stack([m,m,m,np.ones_like(m)]).ravel())
for m in(HULL,PLATE):                           # multiply AO into the Blender material as well
    nt=m.node_tree;b=nt.nodes['Principled BSDF'];src=b.inputs['Base Color'].links[0].from_socket
    mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs['Factor'].default_value=1
    ca=nt.nodes.new('ShaderNodeVertexColor');ca.layer_name='Col'
    nt.links.new(src,mx.inputs[6]);nt.links.new(ca.outputs[0],mx.inputs[7]);nt.links.new(mx.outputs[2],b.inputs['Base Color'])
tri=0
for o in meshes:o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
print('TRIANGLES',tri,'OBJECTS',len(meshes))
for i in bpy.data.images:
    if i.filepath:i.pack()
bpy.ops.export_scene.gltf(filepath=OUT+'/typhoon.glb',export_format='GLB',export_yup=True,export_image_format='AUTO',export_apply=True,export_animations=False,export_vertex_color='ACTIVE')

# ---------------------------------------------------------------- studio scene for the .blend + preview renders
def cam(name,loc,at,lens):
    c=bpy.data.cameras.new(name);c.lens=lens;c.clip_end=2000;o=bpy.data.objects.new(name,c);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
cams=[cam('Cam_Bow',(75,150,34),(0,8,2),50),cam('Cam_Stern',(38,-122,17),(1,-58,2),42),cam('Cam_Sail',(-36,32,25),(0,-8,10),40)]
sun=bpy.data.lights.new('Sun','SUN');sun.energy=4;sun.angle=.05;sun.color=(1,.86,.7);so=bpy.data.objects.new('Sun',sun);so.rotation_euler=(.95,.25,.75);sc.collection.objects.link(so)
w=sc.world;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.55,.66,1);w.node_tree.nodes['Background'].inputs[1].default_value=.9
sc.camera=cams[0];sc.render.resolution_x,sc.render.resolution_y=1280,640;sc.view_settings.look='AgX - Medium High Contrast' if 0 else 'None'
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/typhoon.blend')
if 'render' in sys.argv:
    sc.cycles.samples=24;sc.cycles.use_denoising=True
    for c in cams:
        sc.camera=c;sc.render.filepath=f'{OUT}/prev_{c.name}.png';bpy.ops.render.render(write_still=True)
