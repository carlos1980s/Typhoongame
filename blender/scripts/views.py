# test renders: CLAY=grey or CLAY=full, V=which cameras
bpy.ops.preferences.addon_enable(module='cycles');sc.render.engine='CYCLES';sc.cycles.samples=int(os.environ.get('SPP',24));sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.render.resolution_x,sc.render.resolution_y=960,640;sc.view_settings.view_transform='AgX' if CLAY=='full' else 'Standard'
for o in list(bpy.data.objects):
    if o.type=='MESH' and o.get('room') not in(os.environ.get('ROOM','control'),'props'):bpy.data.objects.remove(o)
w_=bpy.data.worlds.new('w');sc.world=w_;w_.use_nodes=True;w_.node_tree.nodes['Background'].inputs[0].default_value=(.02,.02,.02,1)
if CLAY=='grey':
    c_=bpy.data.materials.new('clay');c_.use_nodes=True;c_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.5,.5,.5,1);bpy.context.view_layer.material_override=c_
else:
    n=M['props'].node_tree;v_=n.nodes.new('ShaderNodeVertexColor');v_.layer_name='Col';n.links.new(v_.outputs[0],n.nodes['Principled BSDF'].inputs['Base Color'])
CAMS=dict(c1=((0,-6.9,1.6),(0,2,1.3),20),c2=((-.45,-2.4,1.62),(-.4,4,1.3),20),c3=((.3,2.9,1.62),(-1.9,6.4,1.2),20),c4=((.3,1.0,1.6),(-.6,-6,1.2),20),m1=((0,12,1.6),(0,30,1.5),20),q1=((0,42.9,1.6),(.1,56,1.2),20),q2=((.1,49.5,1.6),(-.2,57,1.1),20),t1=((0,61,1.6),(0,75,1.5),20),r1=((-.35,-20.3,1.6),(.2,-10,1.1),20),e1=((0,-24.5,1.6),(0,-45,1.4),20),board=((2.35,-2.3+-1.05,1.62),(4.0,-3.35,1.45),24),side=((-2.75,3.45,1.32),(-3.2,.6,1.28),28),walk=((0,-7.0,1.68),(0,2,1.45),19),helm=((-.6,2.6,1.68),(-2.2,6.2,1.35),22),nav=((-.8,-1.4,1.68),(-3.0,-5.0,1.1),21))
for k in(os.environ.get('V') or 'board,side,walk').split(','):
    p_,a_,f_=CAMS[k];c=bpy.data.cameras.new(k);c.lens=f_;c.clip_start=.02;q=bpy.data.objects.new(k,c);sc.collection.objects.link(q);q.location=p_;q.rotation_euler=(V(a_)-V(p_)).to_track_quat('-Z','Y').to_euler();sc.camera=q;sc.render.filepath=f'{OUT}/v_{k}.png';bpy.ops.render.render(write_still=True);print('VIEW',k,flush=True)
