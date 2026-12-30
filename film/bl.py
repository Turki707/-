import bpy,numpy as np,math
from mathutils import Vector
C=bpy.context
def reset(w,h,spp=24,transparent=True,threads=1):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=4; c.use_adaptive_sampling=True; c.adaptive_threshold=.04
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=transparent
    s.render.threads_mode='FIXED'; s.render.threads=threads; s.render.use_persistent_data=True
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA' if transparent else 'RGB'
    return s
def mat(name,col,rough=.8,metal=0,bump=0,scale=40,var=.25,sheen=0,sss=0,stretch=(1,1,1),emit=None,trans=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=3
    nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector'])
    r=nt.nodes.new('ShaderNodeValToRGB'); c=np.array(col)
    r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7
    r.color_ramp.elements[0].color=(*np.clip(c*(1-var),0,1),1); r.color_ramp.elements[1].color=(*np.clip(c*(1+var),0,1),1)
    nt.links.new(n.outputs['Fac'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    if bump:
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02
        nt.links.new(n.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value=(*emit[0],1); b.inputs['Emission Strength'].default_value=emit[1]
    if trans:  # cloth translucency
        t=nt.nodes.new('ShaderNodeBsdfTranslucent'); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=trans
        nt.links.new(r.outputs[0],t.inputs[0]); nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(t.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],nt.nodes['Material Output'].inputs[0])
    return m
def obj(name,v,f,m,smooth=True,loc=(0,0,0),rotz=0,scale=1):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v],[],[tuple(int(i) for i in q) for q in f]) if len(f)<3000 else fast(me,v,f)
    me.update(); 
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); 
    if m: me.materials.append(m)
    o.location=loc; o.rotation_euler=(0,0,rotz); o.scale=(scale,)*3 if np.isscalar(scale) else scale
    bpy.context.scene.collection.objects.link(o); return o
def fast(me,v,f):
    v=np.asarray(v,np.float32); f=np.asarray(f,np.int32); k=f.shape[1]
    me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32)); me.update(calc_edges=True)
def sun(az,el,col,st,ang=1.5):
    l=bpy.data.lights.new('sun','SUN'); l.energy=st; l.color=col; l.angle=math.radians(ang); o=bpy.data.objects.new('sun',l)
    d=Vector((math.cos(math.radians(el))*math.cos(math.radians(az)),math.cos(math.radians(el))*math.sin(math.radians(az)),math.sin(math.radians(el))))
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def world(col,st):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=st
def cam(loc,look,fov=None,ortho=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    else: c.sensor_fit='VERTICAL'; c.angle=math.radians(fov)
    c.clip_end=20000; bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o; return o
def render(p): bpy.context.scene.render.filepath=p; bpy.ops.render.render(write_still=True)
