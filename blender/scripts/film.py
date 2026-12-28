"""Pre-rendered dive scene. SHOT=int|sea|under, FR=start:end:step, RX,RY,SPP"""
import bpy,os,sys,math,numpy as np
from mathutils import Vector as V,Matrix as MX,Quaternion as Q
HERE=os.path.dirname(os.path.abspath(__file__));OUT=HERE+'/../out';FO=HERE+'/../film';SHOT=os.environ['SHOT'];a,b,st=[int(q) for q in os.environ.get('FR','0:1:1').split(':')];RX,RY=int(os.environ.get('RX',960)),int(os.environ.get('RY',540));SPP=int(os.environ.get('SPP',24));FPS=24
sm=lambda x,p=0,q=1:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-p)/(q-p))))
bpy.ops.wm.open_mainfile(filepath=OUT+('/typhoon_interior.blend' if SHOT=='int' else '/typhoon.blend'));sc=bpy.context.scene
bpy.ops.preferences.addon_enable(module='cycles');sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=SPP;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=3;sc.cycles.glossy_bounces=3;sc.cycles.sample_clamp_indirect=3;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.03;sc.render.use_persistent_data=True
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=RX,RY,100;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.render.image_settings.file_format='PNG'
for o in [o for o in bpy.data.objects if o.type=='CAMERA']:bpy.data.objects.remove(o)
c=bpy.data.cameras.new('cam');cam=bpy.data.objects.new('cam',c);sc.collection.objects.link(cam);sc.camera=cam;c.clip_start=.03;c.clip_end=20000
def look(p,t,roll=0,lens=35):cam.location=p;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(V(t)-V(p)).to_track_quat('-Z','Y')@Q((0,0,1),roll);c.lens=lens
def shake(t,s):return V((math.sin(t*2.1)+.5*math.sin(t*5.3+1),math.sin(t*1.7+2)+.5*math.sin(t*4.1),math.sin(t*2.6+4)+.4*math.sin(t*6.1)))*s
world=sc.world or bpy.data.worlds.new('w');sc.world=world;world.use_nodes=True;wn=world.node_tree
def nodes(nt,**k):return {n:nt.nodes.new(t) for n,t in k.items()}
if SHOT=='int':
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.get('room') not in('control','props'):bpy.data.objects.remove(o)
        elif o.type=='LIGHT' and not -8.2<o.matrix_world.translation.y<8.2:bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        if o.type=='LIGHT':
            up=(o.matrix_world.to_3x3()@V((0,0,-1))).z
            if up>.5:o.data.energy*=.25
            elif o.matrix_world.translation.y<2 and o.data.size>.5:o.data.energy*=.55
    k_=bpy.data.lights.new('key','AREA');k_.energy=17;k_.size=.5;k_.color=(1,.86,.68);ko=bpy.data.objects.new('key',k_);sc.collection.objects.link(ko);ko.location=(-1.9,6.15,2.05);ko.rotation_euler=(V((-1.6,5.1,1.25))-ko.location).to_track_quat('-Z','Y').to_euler()
    k2=bpy.data.lights.new('rim','AREA');k2.energy=9;k2.size=.4;k2.color=(.62,.85,1);kr=bpy.data.objects.new('rim',k2);sc.collection.objects.link(kr);kr.location=(-.7,4.1,2.2);kr.rotation_euler=(V((-1.6,5.05,1.4))-kr.location).to_track_quat('-Z','Y').to_euler()
    n=bpy.data.materials['props'].node_tree;v_=n.nodes.new('ShaderNodeVertexColor');v_.layer_name='Col';n.links.new(v_.outputs[0],n.nodes['Principled BSDF'].inputs['Base Color'])
    wn.nodes['Background'].inputs[0].default_value=(.01,.011,.012,1)
    # pictures on the displays, painted here
    import cv2
    def scr(name,fn):
        im=np.zeros((384,512,3),np.uint8);fn(im);im=im.astype(np.float32)/255;im=im+cv2.GaussianBlur(im,(0,0),5)*.8;im*=(.86+.14*np.sin(np.arange(384)*1.6))[:,None,None];p=FO+f'/{name}.png';cv2.imwrite(p,np.clip(im[:,:,::-1]*255,0,255).astype(np.uint8));o=bpy.data.objects.get('Screen_'+name)
        if not o:return
        m=bpy.data.materials.new('s_'+name);m.use_nodes=True;nt=m.node_tree;b_=nt.nodes['Principled BSDF'];t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(p);nt.links.new(t.outputs[0],b_.inputs['Emission Color']);b_.inputs['Emission Strength'].default_value=1.5;b_.inputs['Base Color'].default_value=(.008,.012,.012,1);b_.inputs['Roughness'].default_value=.12;o.data.materials.clear();o.data.materials.append(m)
    G=(64,255,158);A=(255,158,51);C_=(102,216,255)
    def horizon(i):
        cv2.line(i,(20,220),(490,170),G,3)
        for k in range(-3,4):cv2.line(i,(180,196+k*42),(330,180+k*42),G,1,cv2.LINE_AA)
        cv2.circle(i,(256,190),150,G,2,cv2.LINE_AA);cv2.putText(i,'-07',(222,350),0,1.3,A,3,cv2.LINE_AA)
    def depth(i):
        P=[(20+k*8,int(90+170*sm(k,8,58))) for k in range(60)];cv2.polylines(i,[np.array(P)],False,G,3,cv2.LINE_AA)
        for k in range(8):cv2.line(i,(20,40+k*42),(492,40+k*42),(13,56,41),1)
        cv2.putText(i,'042 M',(290,80),0,1.4,A,3,cv2.LINE_AA)
    def bars(i):
        for k in range(8):h=60+(k*53)%170;cv2.rectangle(i,(40+k*56,330),(76+k*56,330-h),C_,-1)
        cv2.putText(i,'TRIM',(40,60),0,1.2,A,3,cv2.LINE_AA)
    for s_,f_ in(('helm1',horizon),('helm2',depth),('helm3',bars),('dive1',bars),('dive2',depth),('dive3',horizon),('wep1',bars),('wep2',depth),('wep3',horizon),('nav',depth)):scr(s_,f_)
    def man(k,x,y,yaw):
        with bpy.data.libraries.load(OUT+f'/man_{k}.blend') as (fr,to):to.objects=list(fr.objects)
        R=[o for o in to.objects if o and o.type=='ARMATURE'][0]
        for o in to.objects:
            if o:sc.collection.objects.link(o)
        R.location=(x,y,0);R.rotation_euler=(0,0,yaw);return R
    M1=man('A',-1.65,5.0,math.pi);M2=man('C',2.35,5.0,math.pi);REST={}
    def pose(R,t,hands,look_,lean=.10,seat=.60):
        pb=R.pose.bones
        for p in pb:p.rotation_mode='QUATERNION';p.matrix_basis=MX()
        R.location.z=0;bpy.context.view_layer.update();W=lambda n:R.matrix_world@pb[n].head;R.location.z=seat-W('pelvis').z;bpy.context.view_layer.update();iR=R.matrix_world.to_3x3().inverted()
        def aim(bn,ch,d,k=1):
            p=pb[bn];cur=(pb[ch].head-p.head).normalized();q=cur.rotation_difference((iR@V(d)).normalized());q=Q().slerp(q,k);m=p.matrix.copy();h=p.head.copy();p.matrix=MX.Translation(h)@q.to_matrix().to_4x4()@MX.Translation(-h)@m;bpy.context.view_layer.update()
        for bn,ch,k in(('spine_01','spine_02',.6),('spine_02','spine_03',1),('spine_03','neck_01',1.1)):aim(bn,ch,(0,lean*k,1))
        p=pb['neck_01'];h=p.head.copy();q=Q((iR@V((0,0,1))).normalized(),look_[0]*.35);p.matrix=MX.Translation(h)@q.to_matrix().to_4x4()@MX.Translation(-h)@p.matrix;bpy.context.view_layer.update()
        p=pb['head'];h=p.head.copy();q=Q((iR@V((0,0,1))).normalized(),look_[0]*.65)@Q((iR@V((1,0,0))).normalized(),look_[1]);p.matrix=MX.Translation(h)@q.to_matrix().to_4x4()@MX.Translation(-h)@p.matrix;bpy.context.view_layer.update()
        for s_,g in(('l',-1),('r',1)):                                              # facing +Y: his left hand is at -X
            S=W('upperarm_'+s_);L1=(W('lowerarm_'+s_)-S).length;L2=(W('hand_'+s_)-W('lowerarm_'+s_)).length;T=V(hands[s_])-S;d=min(T.length,(L1+L2)*.985);T=T.normalized()*d;k=(L1*L1-L2*L2+d*d)/(2*d);h2=math.sqrt(max(0,L1*L1-k*k));D=T.normalized();e=V((g*.55,-.25,-1));e=(e-D*e.dot(D)).normalized();E_=D*k+e*h2
            aim('upperarm_'+s_,'lowerarm_'+s_,E_);aim('lowerarm_'+s_,'hand_'+s_,T-E_);aim('hand_'+s_,'middle_01_'+s_,(-g*.10,1,.12))
            for f in('index','middle','ring','pinky'):
                for j,cu in((1,.75),(2,1.9)):aim(f'{f}_0{j}_{s_}',f'{f}_0{j+1}_{s_}',(-g*.25*j,math.cos(cu),-math.sin(cu)))
            aim('thigh_'+s_,'calf_'+s_,(g*.16,1,-.10));aim('calf_'+s_,'foot_'+s_,(g*.02,.12,-1));aim('foot_'+s_,'ball_'+s_,(g*.12,1,-.42))
    Y=bpy.data.objects['Yoke_1'];Y0=Y.location.copy();c.dof.use_dof=True;c.dof.aperture_fstop=2.0
    def frame(f):
        t=f/FPS;p=sm(t,.5,1.7);dy=.085*p;w=-.06*math.sin(t*1.3);Y.location=Y0+V((0,dy,-.012*p));Y.rotation_euler=(0,w,0);y=5.47+dy;br=.004*math.sin(t*1.9)
        g=lambda sx:V((-1.65+sx*.190*math.cos(w),y-.095,1.045+sx*.19*-math.sin(w)-.012*p))
        pose(M1,t,dict(l=g(-1),r=g(1)),(.10*sm(t,1.4,2.2)-.04,.02+.10*sm(t,0,.6)-.05*p),.10+.07*p+br);z=.80
        pose(M2,t,dict(l=(2.18,5.60+.01*math.sin(t*3),.84+.012*max(0,math.sin(t*6))),r=(2.52,5.62,.84)),(.1,.16),.12+br)
        k=t/2.8;look(V((-2.62+.16*k,5.37-.03*k,1.31+.03*k))+shake(t,.0022),V((-1.42,5.06,1.17))+shake(t+9,.002),0,27);c.dof.focus_distance=(cam.location-(M1.matrix_world@M1.pose.bones['head'].head)).length-.06
else:
    for o in list(bpy.data.objects):
        if o.type=='LIGHT' or (o.type=='MESH' and o.parent is None and 'yph' not in o.name and o.dimensions.x>400):bpy.data.objects.remove(o)
    root=bpy.data.objects['Typhoon'];sun=bpy.data.lights.new('sun','SUN');so=bpy.data.objects.new('sun',sun);sc.collection.objects.link(so)
    print([ (o.name,tuple(round(q,1) for q in o.dimensions)) for o in bpy.data.objects if o.type=='MESH'][:30])
    rng=np.random.default_rng(4)
    def cloud(name,rad,col,rough=.5,emit=0):
        me=bpy.data.meshes.new(name);o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);m=bpy.data.materials.new(name);m.use_nodes=True;b_=m.node_tree.nodes['Principled BSDF'];b_.inputs['Base Color'].default_value=(*col,1);b_.inputs['Roughness'].default_value=rough;b_.inputs['Subsurface Weight'].default_value=.0;b_.inputs['Emission Color'].default_value=(*col,1);b_.inputs['Emission Strength'].default_value=emit
        ng=bpy.data.node_groups.new(name,'GeometryNodeTree');ng.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry');ng.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry');i_=ng.nodes.new('NodeGroupInput');q=ng.nodes.new('GeometryNodeMeshToPoints');at=ng.nodes.new('GeometryNodeInputNamedAttribute');at.data_type='FLOAT';at.inputs[0].default_value='r';ng.links.new(at.outputs[0],q.inputs['Radius']);s=ng.nodes.new('GeometryNodeSetMaterial');s.inputs['Material'].default_value=m;u=ng.nodes.new('NodeGroupOutput');ng.links.new(i_.outputs[0],q.inputs[0]);ng.links.new(q.outputs[0],s.inputs[0]);ng.links.new(s.outputs[0],u.inputs[0]);o.modifiers.new('g','NODES').node_group=ng;me.materials.append(m)
        def put(p,r):
            me.clear_geometry();me.vertices.add(len(p));me.vertices.foreach_set('co',p.astype(np.float32).ravel());a_=me.attributes.new('r','FLOAT','POINT') if 'r' not in me.attributes else me.attributes['r'];a_.data.foreach_set('value',r.astype(np.float32));me.update()
        return put
    VENT=[(sx*x,y) for y in np.linspace(48,-34,9) for sx in(-1,1) for x in(4.2,7.4)]
if SHOT=='sea':
    sun.energy=4.2;sun.angle=.03;sun.color=(1,.80,.60);so.rotation_euler=(math.radians(80),0,math.radians(118))
    n=nodes(wn,tc='ShaderNodeTexCoord',mp='ShaderNodeMapping',nz='ShaderNodeTexNoise',cr='ShaderNodeValToRGB',sx='ShaderNodeSeparateXYZ',g='ShaderNodeValToRGB',mx='ShaderNodeMix');bg=wn.nodes['Background'];L=wn.links.new;L(n['tc'].outputs['Generated'],n['mp'].inputs[0]);n['mp'].inputs['Scale'].default_value=(1.3,1.3,5.5);L(n['mp'].outputs[0],n['nz'].inputs['Vector']);n['nz'].inputs['Scale'].default_value=2.1;n['nz'].inputs['Detail'].default_value=9;n['nz'].inputs['Roughness'].default_value=.60;L(n['nz'].outputs[0],n['cr'].inputs[0]);e=n['cr'].color_ramp.elements;e[0].position=.38;e[1].position=.66;L(n['tc'].outputs['Generated'],n['sx'].inputs[0]);L(n['sx'].outputs['Z'],n['g'].inputs[0]);r=n['g'].color_ramp;r.elements[0].color=(.60,.50,.42,1);r.elements[1].position=.55;r.elements[1].color=(.16,.23,.33,1);q=r.elements.new(.10);q.color=(.50,.47,.46,1);n['mx'].data_type='RGBA';n['mx'].blend_type='MULTIPLY';n['mx'].inputs['Factor'].default_value=.85;L(n['g'].outputs[0],n['mx'].inputs[6]);e[0].color=(.42,.45,.52,1);e[1].color=(1.25,1.18,1.08,1);L(n['cr'].outputs[0],n['mx'].inputs[7]);L(n['mx'].outputs[2],bg.inputs[0]);bg.inputs[1].default_value=1.12
    def ocean(name,size,rep,loc,res):
        me=bpy.data.meshes.new(name);me.from_pydata([(0,0,0),(1,0,0),(1,1,0),(0,1,0)],[],[(0,1,2,3)]);o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);m=o.modifiers.new('o','OCEAN');m.geometry_mode='GENERATE';m.repeat_x=m.repeat_y=rep;m.spatial_size=size;m.size=1;m.resolution=m.viewport_resolution=res;m.wind_velocity=11;m.wave_scale=1.35;m.wave_scale_min=.02;m.choppiness=1.15;m.wave_alignment=.35;m.wave_direction=.9;m.use_foam=True;m.foam_layer_name='foam';m.foam_coverage=-.02;m.random_seed=3;o.location=loc;return o,m
    oc,om=ocean('sea',160,7,(0,0,0),13)
    m=bpy.data.materials.new('sea');m.use_nodes=True;nt=m.node_tree;b_=nt.nodes['Principled BSDF'];b_.inputs['Base Color'].default_value=(.008,.030,.036,1);b_.inputs['Roughness'].default_value=.09;b_.inputs['IOR'].default_value=1.333
    n=nodes(nt,geo='ShaderNodeNewGeometry',vc='ShaderNodeVertexColor',mp='ShaderNodeMapping',nz='ShaderNodeTexNoise',vo='ShaderNodeTexVoronoi',bp='ShaderNodeBump',n2='ShaderNodeTexNoise',ln='ShaderNodeVectorMath',ad='ShaderNodeMath',mu='ShaderNodeMath',sr='ShaderNodeMapRange',fm='ShaderNodeBsdfDiffuse',mix='ShaderNodeMixShader',th='ShaderNodeMath',n3='ShaderNodeTexNoise');L=nt.links.new;n['vc'].layer_name='foam'
    n['n2'].inputs['Scale'].default_value=1.7;n['n2'].inputs['Detail'].default_value=7;L(n['geo'].outputs['Position'],n['n2'].inputs['Vector']);L(n['n2'].outputs[0],n['bp'].inputs['Height']);n['bp'].inputs['Strength'].default_value=.32;n['bp'].inputs['Distance'].default_value=.22;L(n['bp'].outputs[0],b_.inputs['Normal'])
    # white water: an ellipse round the waterline, stretched into a wake, broken up by noise
    L(n['geo'].outputs['Position'],n['mp'].inputs[0]);n['mp'].vector_type='TEXTURE';L(n['mp'].outputs[0],n['ln'].inputs[0]);n['ln'].operation='LENGTH';L(n['ln'].outputs['Value'],n['sr'].inputs[0]);n['sr'].inputs[1].default_value=1.55;n['sr'].inputs[2].default_value=.98;n['nz'].inputs['Scale'].default_value=.55;n['nz'].inputs['Detail'].default_value=10;n['nz'].inputs['Roughness'].default_value=.68;L(n['geo'].outputs['Position'],n['nz'].inputs['Vector'])
    n['ad'].operation='ADD';L(n['sr'].outputs[0],n['ad'].inputs[0]);n['mu'].operation='MULTIPLY';L(n['vc'].outputs[0],n['mu'].inputs[0]);n['mu'].inputs[1].default_value=.75;L(n['mu'].outputs[0],n['ad'].inputs[1]);n['th'].operation='MULTIPLY_ADD';L(n['ad'].outputs[0],n['th'].inputs[0]);n['th'].inputs[1].default_value=.72;L(n['nz'].outputs[0],n['th'].inputs[2]);s2=nt.nodes.new('ShaderNodeMapRange');s2.inputs[1].default_value=.66;s2.inputs[2].default_value=.98;L(n['th'].outputs[0],s2.inputs[0]);n['fm'].inputs[0].default_value=(.80,.86,.88,1);L(b_.outputs[0],n['mix'].inputs[1]);L(n['fm'].outputs[0],n['mix'].inputs[2]);L(s2.outputs[0],n['mix'].inputs[0]);L(n['mix'].outputs[0],nt.nodes['Material Output'].inputs[0]);oc.data.materials.append(m)
    spray=cloud('spray',.05,(.86,.90,.92),.6,.05);NP=190000;vi=rng.integers(0,len(VENT),NP);t0=rng.uniform(-1.5,5,NP);sp=rng.uniform(.55,1,NP)**.6;an=rng.uniform(0,6.28,NP);sd=rng.exponential(.16,NP);rr=rng.uniform(.005,.016,NP)*rng.choice([1,1,1,2.2],NP);dr=rng.uniform(.5,1.2,NP)
    def hull(t):d=sm(t,-.8,5.0)*9.5;return V((0,-26+5.2*t,-d-1.2)),math.radians(-3.2*sm(t,-.5,1.8))
    def frame(f):
        t=f/FPS;p,pi_=hull(t);root.location=p;root.rotation_euler=(pi_,0,0);om.time=2+t*1.0;oc.location=(-560,-420,0);ex=max(.10,1-(-p.z)/11.5);n['mp'].inputs['Location'].default_value=(p.x,p.y-6-5*(1-ex),0);n['mp'].inputs['Scale'].default_value=(5+8.5*ex,24+66*ex,40)
        ag=t-t0;life=1.15;ok=(ag>0)&(ag<life*1.6);P=np.zeros((NP,3));H=[hull(q) for q in(t,)]
        vx=np.array([VENT[i] for i in vi]);hy=np.array([-26+5.2*q for q in t0]);hz=np.array([hull(float(q))[0].z for q in np.linspace(-1.5,5,60)]);hzz=np.interp(t0,np.linspace(-1.5,5,60),hz)
        base=np.maximum(hzz+7.6,-.2);P[:,0]=vx[:,0]+np.cos(an)*sd*(2+6*ag)+ag*2.0*dr;P[:,1]=vx[:,1]+hy+np.sin(an)*sd*(2+6*ag)+1.2*ag;P[:,2]=base+sp*11.5*ag-.5*9.0*ag**2*dr;ok&=(P[:,2]>-.3)&(hzz<-1.4);spray(P[ok] if ok.any() else np.zeros((1,3))-99,(rr*(1+ag*.9))[ok] if ok.any() else np.ones(1)*.01)
        k=t/4;look(V((-46+3*k,40+6*k,5.2-.9*k))+shake(t,.10),V((-1,p.y+14+3*k,3.6-3.0*k))+shake(t+5,.12),.012*math.sin(t*.9),30)
if SHOT=='under':
    FOG=(.006,.070,.105);sun.energy=9;sun.color=(.55,.92,1);sun.angle=.05;so.rotation_euler=(math.radians(14),math.radians(10),0);sun.use_nodes=True;nt=sun.node_tree
    n=nodes(nt,tc='ShaderNodeNewGeometry',vo='ShaderNodeTexVoronoi',cr='ShaderNodeValToRGB',nz='ShaderNodeTexNoise',ad='ShaderNodeVectorMath');em=[q for q in nt.nodes if q.type=='EMISSION'][0]
    wn.nodes['Background'].inputs[0].default_value=(*FOG,1);wn.nodes['Background'].inputs[1].default_value=1
    def wet(m,k=.0100):
        nt=m.node_tree;o=[q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'][0];s=o.inputs[0].links
        if not s:return
        s=s[0].from_socket;q=nodes(nt,lp='ShaderNodeLightPath',e='ShaderNodeEmission',mx='ShaderNodeMixShader',m1='ShaderNodeMath',m2='ShaderNodeMath',m3='ShaderNodeMath',ge='ShaderNodeNewGeometry',sx='ShaderNodeSeparateXYZ',cr='ShaderNodeValToRGB');L=nt.links.new;q['m1'].operation='MULTIPLY';q['m1'].inputs[1].default_value=-k;L(q['lp'].outputs['Ray Length'],q['m1'].inputs[0]);q['m2'].operation='EXPONENT';L(q['m1'].outputs[0],q['m2'].inputs[0]);q['m3'].operation='SUBTRACT';q['m3'].inputs[0].default_value=1;L(q['m2'].outputs[0],q['m3'].inputs[1])
        L(q['ge'].outputs['Incoming'],q['sx'].inputs[0]);L(q['sx'].outputs['Z'],q['cr'].inputs[0]);r=q['cr'].color_ramp;r.elements[0].position=0;r.elements[0].color=(.012,.120,.165,1);r.elements[1].position=.75;r.elements[1].color=(.001,.016,.030,1);mp=nt.nodes.new('ShaderNodeMapRange');mp.inputs[1].default_value=-1;mp.inputs[2].default_value=1;nt.links.new(q['sx'].outputs['Z'],mp.inputs[0]);L(mp.outputs[0],q['cr'].inputs[0]);r.elements[0].color=(.10,.42,.50,1);z=r.elements.new(.45);z.color=(.009,.085,.125,1);L(q['cr'].outputs[0],q['e'].inputs[0]);L(q['m3'].outputs[0],q['mx'].inputs[0]);L(s,q['mx'].inputs[1]);L(q['e'].outputs[0],q['mx'].inputs[2]);L(q['mx'].outputs[0],o.inputs[0])
    for m in bpy.data.materials:
        if m.use_nodes and m.node_tree and m.name not in('sun',):
            wet(m)
    # water ceiling with a bright window overhead, and a sphere of open water
    me=bpy.data.meshes.new('ceil');S=1500;me.from_pydata([(-S,-S,0),(S,-S,0),(S,S,0),(-S,S,0)],[],[(0,3,2,1)]);ce=bpy.data.objects.new('ceil',me);sc.collection.objects.link(ce);ce.location=(0,0,0);ce.visible_shadow=False;ce.visible_diffuse=False;m=bpy.data.materials.new('ceil');m.use_nodes=True;nt=m.node_tree;L=nt.links.new;q=nodes(nt,ge='ShaderNodeNewGeometry',mp='ShaderNodeMapping',a='ShaderNodeTexNoise',b='ShaderNodeTexNoise',r='ShaderNodeMapRange',e='ShaderNodeEmission',cr='ShaderNodeValToRGB');CM=q['mp'];L(q['ge'].outputs['Position'],CM.inputs[0]);L(CM.outputs[0],q['a'].inputs['Vector']);q['a'].inputs['Scale'].default_value=.055;q['a'].inputs['Detail'].default_value=8;q['a'].inputs['Distortion'].default_value=.35;q['a'].inputs['Roughness'].default_value=.62;L(q['a'].outputs[0],q['cr'].inputs[0]);r=q['cr'].color_ramp;r.elements[0].position=.40;r.elements[0].color=(.008,.080,.115,1);r.elements[1].position=.62;r.elements[1].color=(.010,.11,.15,1);z=r.elements.new(.505);z.color=(.42,.95,1.0,1);z=r.elements.new(.47);z.color=(.03,.24,.30,1);z=r.elements.new(.54);z.color=(.03,.24,.30,1)
    gl=nodes(nt,d='ShaderNodeVectorMath',m='ShaderNodeMapRange',mx='ShaderNodeMix');SUNP=(-20,18,0);gl['d'].operation='DISTANCE';L(q['ge'].outputs['Position'],gl['d'].inputs[0]);SP=gl['d'];L(gl['d'].outputs['Value'],gl['m'].inputs[0]);gl['m'].interpolation_type='SMOOTHERSTEP';gl['m'].inputs[1].default_value=95;gl['m'].inputs[2].default_value=0;gl['m'].inputs[3].default_value=.55;gl['m'].inputs[4].default_value=5.5;L(gl['m'].outputs[0],q['e'].inputs[1])
    L(q['cr'].outputs[0],q['e'].inputs[0]);L(q['e'].outputs[0],nt.nodes['Material Output'].inputs[0]);me.materials.append(m);wet(m,.0085)
    me=bpy.data.meshes.new('ball');import bmesh;bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=16,radius=900);bm.to_mesh(me);ba=bpy.data.objects.new('ball',me);sc.collection.objects.link(ba);ba.visible_shadow=False;ba.visible_diffuse=False;m=bpy.data.materials.new('ball');m.use_nodes=True;me.materials.append(m);wet(m,.02)
    fill=bpy.data.lights.new('fill','SUN');fo=bpy.data.objects.new('fill',fill);sc.collection.objects.link(fo);fill.energy=.35;fill.color=(.2,.7,.9);fill.angle=3;fo.rotation_euler=(math.radians(20),0,0)
    # moving light net thrown on the hull by the waves
    gob=bpy.data.meshes.new('gobo');gob.from_pydata([(-300,-300,0),(300,-300,0),(300,300,0),(-300,300,0)],[],[(0,1,2,3)]);go=bpy.data.objects.new('gobo',gob);sc.collection.objects.link(go);go.location=(0,0,.5);go.visible_camera=False;go.visible_diffuse=False;go.visible_glossy=False;m=bpy.data.materials.new('gobo');m.use_nodes=True;nt=m.node_tree;L=nt.links.new;q=nodes(nt,ge='ShaderNodeNewGeometry',mp='ShaderNodeMapping',v='ShaderNodeTexVoronoi',nz='ShaderNodeTexNoise',mx='ShaderNodeMix',r='ShaderNodeValToRGB',t='ShaderNodeBsdfTransparent');GM=q['mp'];L(q['ge'].outputs['Position'],GM.inputs[0]);L(GM.outputs[0],q['nz'].inputs['Vector']);q['nz'].inputs['Scale'].default_value=.35;q['mx'].data_type='VECTOR';q['mx'].inputs['Factor'].default_value=.55;L(GM.outputs[0],q['mx'].inputs[4]);sc_=nt.nodes.new('ShaderNodeVectorMath');sc_.operation='SCALE';sc_.inputs[3].default_value=9;L(q['nz'].outputs[1],sc_.inputs[0]);L(sc_.outputs[0],q['mx'].inputs[5]);L(q['mx'].outputs[1],q['v'].inputs['Vector']);q['v'].feature='SMOOTH_F1';q['v'].inputs['Scale'].default_value=.55;L(q['v'].outputs['Distance'],q['r'].inputs[0]);r=q['r'].color_ramp;r.elements[0].position=.30;r.elements[0].color=(.22,.24,.25,1);r.elements[1].position=.80;r.elements[1].color=(1,1,1,1);L(q['r'].outputs[0],q['t'].inputs[0]);L(q['t'].outputs[0],nt.nodes['Material Output'].inputs[0]);gob.materials.append(m)
    bub=cloud('bub',.05,(.55,.85,.90),.15,.12);wet(bpy.data.materials['bub']);NP=26000;vi=rng.integers(0,len(VENT),NP);t0=rng.uniform(-6,4,NP);an=rng.uniform(0,6.28,NP);sd=rng.exponential(.5,NP);rr=rng.exponential(.045,NP)+.02
    HP=lambda t:V((0,-66+10.5*t,-24-2.8*t))
    def frame(f):
        t=f/FPS;p=HP(t);root.location=p;root.rotation_euler=(math.radians(-6.5),0,0);CM.inputs['Location'].default_value=(t*.8,t*.5,t*.55);GM.inputs['Location'].default_value=(t*.7,t*.3,t*.6);ag=t-t0;vx=np.array([VENT[i] for i in vi]);P=np.stack([vx[:,0]+np.cos(an)*sd*(1+.8*ag)+.5*np.sin(ag*4+an),vx[:,1]+(-66+10.5*t0)+np.sin(an)*sd*(1+.8*ag)+3.0*(1-np.exp(-ag)),-24-2.8*t0+7.9-vx[:,1]*math.sin(math.radians(6.5))+2.6*ag],1);ok=(ag>0)&(P[:,2]<-.3);bub(P[ok],(rr*(1+.10*ag))[ok])
        k=t/3.4;SP.inputs[1].default_value=(6,34,0);look(V((-31+3*k,58-16*k,-50+1.5*k))+shake(t,.12),V((-1,p.y+44-10*k,p.z+4.5)),.03*math.sin(t*.7),19)
import time
for f in range(a,b,st):
    p=f'{FO}/{SHOT}_{f:04d}.png' if 'TEST' not in os.environ else f'{FO}/test_{SHOT}_{f}.png'
    if os.path.exists(p) and 'TEST' not in os.environ:continue
    t=time.time();frame(f);sc.render.filepath=p;bpy.ops.render.render(write_still=True);print('FRAME',SHOT,f,round(time.time()-t,1),flush=True)
