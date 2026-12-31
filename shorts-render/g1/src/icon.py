import sys; kind=sys.argv[1]; sys.path.insert(0,'pkg'); sys.argv=['x','--','light5','0','0','1','1080','48','/tmp']
import films as F, math, numpy as np; from films import *
R.resolution_x=R.resolution_y=1080; R.film_transparent=kind=='clear'; R.image_settings.file_format='PNG'; R.image_settings.color_mode='RGBA'; S.view_settings.exposure=-.15
bg=wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(.006,.012,.035,1); bg.inputs[1].default_value=1
r=1; jball((0,0,0),r,0,0); 
for o in list(S.collection.objects):
    if o.name.startswith(('jr','c','en')) and o.type in('CURVE','MESH') and not o.name.startswith('jb'): bpy.data.objects.remove(o)
jb=[o for o in S.collection.objects if o.type=='MESH' and o.name.startswith('jb')][0]; bpy.ops.mesh.primitive_uv_sphere_add(segments=192,ring_count=96,radius=1); n_=bpy.context.object; n_.data.shade_smooth(); n_.data.materials.append(jb.data.materials[0] if jb.data.materials else jb.material_slots[0].material); bpy.data.objects.remove(jb)
q=bpy.data.objects.new('q',None); S.collection.objects.link(q); q.rotation_euler=(.22,.16,0); z=-.60; c=math.sqrt(1-z*z)*1.004
curve([(c*math.cos(a),c*math.sin(a),z) for a in np.linspace(0,2*math.pi,145)[:-1]],.026,M((1,.72,.45),.4,0,4.2),True,q)
engrave(q,1.28,onball(1) if 0 else (lambda a,b:(1.006*math.sin(a)*math.cos(b+.13),-1.006*math.cos(a)*math.cos(b+.13),1.006*math.sin(b+.13))),1.3)
area((-3,-4,4),3,420,(1,.95,.88)); area((4,-2,1),2.5,160,(.45,.65,1)); area((0,4,3),3,300,(1,.6,.35))
if kind!='clear':
    box((30,30,.2),(0,6,-1.1),mat('fl',(.010,.020,.050),.16,.2),.01); 
for o in S.objects:
    if o.type=='LIGHT': o.data.shape='DISK'; o.data.size*=.6
cam((0,-9,.35 if kind!='clear' else 0),(0,0,-.02),50 if kind=='clear' else 47)
S.camera.data.lens=130 if kind=='clear' else 112
R.filepath='/tmp/claude-0/s/505959040779/scratchpad/g1/chk/icon_%s.png'%kind; bpy.ops.render.render(write_still=True)
