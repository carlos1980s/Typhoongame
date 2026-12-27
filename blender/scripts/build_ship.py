"""Generic patrol frigate (invented design) used as traffic and as the sonar threat. Bow = +Y, z=0 is the waterline."""
import bpy,bmesh,math,os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','out')
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;parts=[]
def mat(n,c,r=.6,e=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(*c,1);b.inputs['Roughness'].default_value=r
    if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
    return m
G=mat('Haze grey',(.33,.38,.41));D=mat('Deck',(.10,.12,.13),.85);W=mat('Windows',(.02,.03,.04),.1);B=mat('Boot red',(.22,.05,.04));L=mat('Lamp',(1,.85,.55),.4,5)
def mesh(n,v,f,m,loc=(0,0,0),bev=0):
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);o.location=loc
    for x in(m if isinstance(m,list) else [m]):me.materials.append(x)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=1,affect='EDGES')
    bm.to_mesh(me);bm.free();parts.append(o);return o
def block(c,s,m=G,tx=.86,ty=.94):
    x,y,z=s[0]/2,s[1]/2,s[2]
    v=[(-x,-y,0),(x,-y,0),(x,y,0),(-x,y,0),(-x*tx,-y*ty,z),(x*tx,-y*ty,z),(x*tx,y*ty,z),(-x*tx,y*ty,z)]
    return mesh('b',v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,c,min(s)*.04)
def cyl(c,r,h,m=G,r2=None,n=12):
    r2=r if r2 is None else r2;v=[(q*math.cos(2*math.pi*i/n),q*math.sin(2*math.pi*i/n),z) for q,z in((r,0),(r2,h)) for i in range(n)]
    return mesh('c',v,[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,c)
v=[];f=[];N=30
for i in range(N+1):
    t=i/N;y=60-120*t;w=7.0*min(1,(1-(1-min(1,t/.42))**2.1))*(1-.18*max(0,(t-.7)/.3));dk=5.2+3.2*max(0,1-t/.45)**2;fl=y+ (0 if t else 0)
    for z,k in((-4.2,.12),(-2.6,.62),(.7,.86),(.71,.862),(dk,1.0)):v.append((w*k+.02,y+(z-dk)*-.0+ (z*.9*max(0,1-t/.2)),z))
for i in range(N):
    for j in range(4):a=i*5+j;f.append((a,a+1,a+6,a+5))
n=len(v);f+=[tuple(q+n for q in x) for x in f];v+=[(-a,b,c) for a,b,c in v]
for i in range(N):a=i*5+4;f.append((a,a+5,a+5+n,a+n))
f.append(tuple(range(N*5,N*5+5))+tuple(range(N*5+4+n,N*5-1+n,-1)))
h=mesh('hull',v,f,[G,B,D])
for p in h.data.polygons:
    z=sum(h.data.vertices[q].co.z for q in p.vertices)/len(p.vertices)
    p.material_index=1 if z<.7 else 2 if abs(p.normal.z)>.8 else 0
    p.use_smooth=p.material_index==0
block((0,8,5.4),(12,34,4.2));block((0,14,9.5),(10.5,15,3.4));block((0,15,12.8),(9,10,2.8));block((0,20.2,13.7),(8.0,.7,1.0),W);block((0,-22,5.2),(11,18,5.4))
block((0,-1,9.5),(5,8,5.0),G,.8,.8);cyl((0,10,15.4),1.5,9,G,.5);cyl((0,10,24),.25,7);block((0,10,20),(6,.7,1.3),D);block((0,10,23.6),(.8,4,.6))
cyl((0,-6,14),2.2,1.6);cyl((0,38,7),2.4,1.0);block((0,38,7.8),(3.6,4.6,2.2));o=cyl((0,40,9),.16,6);o.rotation_euler=(-1.45,0,0)
for x in(-4.6,4.6):block((x,-4,9.4),(1.8,6,1.4),mat('Boat',(.55,.22,.06)))
for c in((0,10,31),(5.1,17,12.4),(-5.1,17,12.4),(0,-58,7)):cyl(c,.28,.5,L,n=8)
bpy.ops.object.select_all(action='DESELECT')
for o in parts:o.select_set(True)
bpy.context.view_layer.objects.active=h;bpy.ops.object.join();h.name='Frigate';bpy.ops.object.transform_apply()
bpy.ops.export_scene.gltf(filepath=OUT+'/frigate.glb',export_format='GLB')
