"""Cloth-simulated coverall on the CC0 MakeHuman body. Writes the draped shape and bakes its folds to maps."""
import bpy,sys,os,math,numpy as np,cv2
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__));sys.argv=[sys.argv[0],'only'];exec(open(HERE+'/mhbase.py').read())
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
P,cube=body(dict(age=.35,mus=.3,wt=.38,t=[],h=1.0));G=garment(P,cube)
T3=lambda p:(p[0],-p[2],p[1])
def obj(n,vs,fs):
    me=bpy.data.meshes.new(n);me.from_pydata([T3(p) for p in vs],[],fs);o=bpy.data.objects.new(n,me);sc.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    return o
bod=obj('body',P[:nb],[[i for i,_ in f] for f in BF]);co=bod.modifiers.new('c','COLLISION');bod.collision.thickness_outer=.004;bod.collision.cloth_friction=12
ids=G['ids'];ix={v:k for k,v in enumerate(ids)};fs=[[ix[i] for i,_ in f] for f in G['F']]
g=obj('cloth',G['sh'][ids],fs);bpy.context.view_layer.objects.active=g;m=g.modifiers.new('s','SUBSURF');m.levels=2;bpy.ops.object.modifier_apply(modifier='s');me=g.data;print('cloth verts',len(me.vertices))
co_=np.array([v.co for v in me.vertices]);Y=co_[:,2];X=np.abs(co_[:,0]);pin=np.zeros(len(co_))
# open edges are sewn into collar, cuffs and hems; the waist is held by the belt
cnt={}
for p in me.polygons:
    for e in p.edge_keys:cnt[e]=cnt.get(e,0)+1
bd={i for e,c in cnt.items() if c==1 for i in e};bdp=co_[list(bd)]
from mathutils.kdtree import KDTree
kd=KDTree(len(bdp));[kd.insert(Vector(p),i) for i,p in enumerate(bdp)];kd.balance();dd=np.array([kd.find(Vector(p))[2] for p in co_]);pin=np.clip(1-(dd-.012)/.03,0,1)
pin=np.maximum(pin,np.clip(1-(np.abs(Y-G['by'])-.012)/.016,0,1)*(X<.24));vg=g.vertex_groups.new(name='pin');[vg.add([i],float(w),'REPLACE') for i,w in enumerate(pin) if w>0]
c=g.modifiers.new('cl','CLOTH');s=c.settings;s.quality=7;s.mass=.22;s.tension_stiffness=s.compression_stiffness=22;s.shear_stiffness=7;s.bending_stiffness=.35;s.air_damping=1.6;s.vertex_group_mass='pin';s.pin_stiffness=1;s.shrink_min=-.115;c.collision_settings.collision_quality=3;c.collision_settings.distance_min=.004;c.collision_settings.use_self_collision=False;c.point_cache.frame_end=60
import time;t=time.time()
for f in range(1,61):sc.frame_set(f)
ev=g.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();S=np.array([v.co for v in ev.vertices]);print('sim',round(time.time()-t),'s moved',np.abs(S-co_).max(),np.isnan(S).any())
hi=obj('hi',[(p[0],p[2],-p[1]) for p in S],[tuple(p.vertices) for p in me.polygons]);bpy.data.objects.remove(g)
hi.modifiers.new('s','SUBSURF').levels=1;hi.modifiers['s'].render_levels=1
n=len(ids);lo_=S[:n].copy()                                    # the base verts carry the big shape; the rest becomes the normal map
nbr=[[] for _ in range(n)]
for f in fs:
    for a,b in zip(f,f[1:]+f[:1]):nbr[a].append(b);nbr[b].append(a)
for _ in range(2):lo_=np.array([lo_[i]*.55+.45*lo_[nbr[i]].mean(0) for i in range(n)])
np.savez(HERE+'/tex/drape.npz',ids=ids,low=np.stack([lo_[:,0],lo_[:,2],-lo_[:,1]],1),base=G['sh'][ids])
lo=obj('lo',[(p[0],p[2],-p[1]) for p in lo_],fs);uv=lo.data.uv_layers.new(name='U').data;k=0
for f in G['F']:
    for _,q in f:uv[k].uv=UV[q];k+=1
bpy.ops.preferences.addon_enable(module='cycles');sc.render.engine='CYCLES';sc.cycles.samples=64
ml=bpy.data.materials.new('m');ml.use_nodes=True;lo.data.materials.append(ml);im=bpy.data.images.new('b',2048,2048,float_buffer=True);im.colorspace_settings.name='Non-Color';nd=ml.node_tree.nodes.new('ShaderNodeTexImage');nd.image=im;ml.node_tree.nodes.active=nd
bod.hide_render=True;b=sc.render.bake;b.use_selected_to_active=True;b.cage_extrusion=.018;b.max_ray_distance=.05;b.margin=10;b.normal_space='TANGENT'
bpy.ops.object.select_all(action='DESELECT');hi.select_set(True);lo.select_set(True);bpy.context.view_layer.objects.active=lo
for ty in('NORMAL','AO'):
    sc.cycles.samples=4 if ty=='NORMAL' else 48
    if ty=='AO':w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=.06
    bpy.ops.object.bake(type=ty);a=np.empty(2048*2048*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(2048,2048,4)[::-1,:,:3];np.save(HERE+f'/tex/drape_{ty}.npy',a.astype(np.float16));print(ty,a.mean((0,1)))
# grey look
sc.render.resolution_x,sc.render.resolution_y=640,860;lo.hide_render=True;bod.hide_render=False;L=bpy.data.lights.new('k','AREA');L.energy=90;L.size=.7;o=bpy.data.objects.new('k',L);sc.collection.objects.link(o);o.location=(1.6,-1.6,2.4);o.rotation_euler=(Vector((0,0,1.2))-o.location).to_track_quat('-Z','Y').to_euler();sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.2,.2,.22,1);sc.cycles.samples=16;sc.cycles.use_denoising=True
for nm,p in(('f',(.9,-3.1,1.2)),('b',(-1.0,3.1,1.2))):
    c=bpy.data.cameras.new(nm);c.lens=52;q=bpy.data.objects.new(nm,c);sc.collection.objects.link(q);q.location=p;q.rotation_euler=(Vector((0,0,.95))-q.location).to_track_quat('-Z','Y').to_euler();sc.camera=q;sc.render.filepath=OUT+f'/drape_{nm}.png';bpy.ops.render.render(write_still=True)
