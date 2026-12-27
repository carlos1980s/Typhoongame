import bpy,math,os,sys
from mathutils import Vector
O='/home/claude/w/out';bpy.ops.wm.open_mainfile(filepath=O+'/typhoon.blend');sc=bpy.context.scene
for o in sc.objects:
    if o.name.startswith('Mast_'):o.hide_render=not o.name.endswith(('Radar','Periscope'))
c=bpy.data.cameras.new('I');c.lens=98;c.clip_end=3000;o=bpy.data.objects.new('I',c);sc.collection.objects.link(o);o.location=(-62,168,15);o.rotation_euler=(Vector((-2,34,9))-o.location).to_track_quat('-Z','Y').to_euler();sc.camera=o
bpy.ops.mesh.primitive_plane_add(size=4000,location=(0,0,3.4));m=bpy.data.materials.new('sea');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.005,.05,.06,1);b.inputs['Roughness'].default_value=.12
n=m.node_tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=.11;n.inputs['Detail'].default_value=5;bu=m.node_tree.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=2.2;co=m.node_tree.nodes.new('ShaderNodeNewGeometry');m.node_tree.links.new(co.outputs['Position'],n.inputs['Vector']);m.node_tree.links.new(n.outputs[0],bu.inputs['Height']);m.node_tree.links.new(bu.outputs[0],b.inputs['Normal']);bpy.context.object.data.materials.append(m)
w=sc.world.node_tree;t=w.nodes.new('ShaderNodeTexGradient');bg=w.nodes['Background'];tc=w.nodes.new('ShaderNodeTexCoord');sx=w.nodes.new('ShaderNodeSeparateXYZ');r=w.nodes.new('ShaderNodeValToRGB');w.links.new(tc.outputs['Generated'],sx.inputs[0]);w.links.new(sx.outputs[2],r.inputs[0]);w.links.new(r.outputs[0],bg.inputs[0]);e=r.color_ramp.elements;e[0].color=(1,.42,.16,1);e[1].color=(.03,.14,.22,1);e[1].position=.42;bg.inputs[1].default_value=1.1
for l in sc.objects:
    if l.type=='LIGHT':l.data.energy=5;l.data.color=(1,.72,.45);l.rotation_euler=(1.15,0,-2.5 if 0 else -.75)
sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.use_denoising=True;sc.render.resolution_x=sc.render.resolution_y=1024;sc.render.filepath=O+'/icon.png';bpy.ops.render.render(write_still=True)
