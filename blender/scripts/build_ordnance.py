"""Simplified torpedo and ballistic missile shapes for the game (outer look only)."""
import bpy,math,os
from math import sin,cos,pi
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','out');bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def mat(n,c,r=.45,m=0):
    x=bpy.data.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return x
G=mat('Body green',(.13,.17,.14));W=mat('White',(.72,.72,.68));K=mat('Black',(.02,.022,.025));R=mat('Red band',(.55,.05,.03));B=mat('Brass',(.5,.33,.12),.3,1)
def lathe(prof,ms,n=36):
    v=[(r*cos(2*pi*i/n),h,r*sin(2*pi*i/n)) for r,h in prof for i in range(n)];f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    me=bpy.data.meshes.new('l');me.from_pydata(v,[],f);o=bpy.data.objects.new('l',me);sc.collection.objects.link(o)
    u=[];[u.append(m) for m in ms if m not in u];[me.materials.append(m) for m in u]
    for k,p in enumerate(me.polygons):p.use_smooth=True;p.material_index=u.index(ms[k//n])
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent();bpy.ops.object.mode_set(mode='OBJECT');bpy.ops.object.shade_auto_smooth(angle=.6);bpy.ops.object.convert(target='MESH');o.select_set(False);return o
def fin(y,r0,r1,ch,a,m,t=.03):
    c,s=cos(a),sin(a);v=[(c*r-s*q,y+d,s*r+c*q) for r,k in((r0,1),(r1,.6)) for q in(-t,t) for d in(-ch/2*k,ch/2*k)]
    me=bpy.data.meshes.new('f');me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.materials.append(m);o=bpy.data.objects.new('f',me);sc.collection.objects.link(o);return o
def join(n,os_):
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in os_];bpy.context.view_layer.objects.active=os_[0];bpy.ops.object.join();os_[0].name=n
join('Torpedo',[lathe([(.02,-4),(.12,-3.85),(.22,-3.3),(.33,-2.3),(.33,2.5),(.33,2.62),(.33,3.2),(.28,3.7),(.16,3.95),(0,4)],[K,B,G,G,R,K,K,K,K])]+[fin(-3.3,.15,.42,.6,pi/4+k*pi/2,G) for k in range(4)]+[fin(-3.8,.08,.33,.14,k*2*pi/6,B,.02) for k in range(6)])
join('Missile',[lathe([(.0,-7.4),(.75,-7.5),(.95,-8.1),(.90,-8.1),(.7,-7.3),(1.18,-7.3),(1.2,-7.2),(1.2,-2.0),(1.2,-1.8),(1.2,2.4),(1.2,2.6),(1.2,5.2),(1.2,5.4),(1.12,6.2),(.86,7.2),(.5,7.9),(.2,8.15),(0,8.2)],[K,K,K,K,K,K,G,K,G,W,G,R,G,G,G,K,K])]+[fin(-6.6,1.18,1.32,1.1,pi/4+k*pi/2,K) for k in range(4)])
bpy.ops.export_scene.gltf(filepath=OUT+'/ordnance.glb',export_format='GLB')
