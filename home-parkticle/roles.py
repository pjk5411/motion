# 홈페이지 팍티클의 변신 12가지 (투명 그림)   python roles.py 폭 표본 이름...
import sys; WW,SM=int(sys.argv[1]),int(sys.argv[2]); KS=sys.argv[3:]; sys.path.insert(0,'pkg'); sys.argv=['x','--','light5','0','0','1',str(WW),str(SM),'/tmp']
import films as F, math, random, numpy as np; from films import *
R.resolution_x=R.resolution_y=WW; R.film_transparent=True; R.image_settings.file_format='PNG'; R.image_settings.color_mode='RGBA'
def flat(y,x0=0,z0=0): return lambda a,b:(x0+a,y,z0+b)
def cylf(r,z0): return lambda a,b:(r*1.008*math.sin(a/r),-r*1.008*math.cos(a/r),z0+b)
def sphf(r,zc=0): return lambda a,b:(r*1.006*math.sin(a/r)*math.cos(b/r),-r*1.006*math.cos(a/r)*math.cos(b/r),zc+r*1.006*math.sin(b/r))
def SP(*a): return ob('sp',sph(*a))
def E(rot=(0,0,0)):
    q=bpy.data.objects.new('q',None); S.collection.objects.link(q); q.rotation_euler=rot; return q
def glassy(c,a=.3): return clear(c,.45,a,c)
def cell():
    e=E((.12,0,.10)); box((1.72,.95,1.5),(0,0,0),glassy((.42,.95,.36),.42),.30,e); 
    for x,z,y in((-.56,.42,-.3),(.58,.46,-.25),(-.58,-.44,-.3),(.60,-.38,-.3),(.05,.56,-.1),(0,-.58,-.2)):
        o=SP(.17,M((.03,.42,.05),.35),(1.25,.6,.8)); o.location=(x,y,z); o.parent=e
    o=SP(.44,M((1,.25,.03),.3)); o.location=(0,-.25,0); o.parent=e
    q=E(); q.parent=e; q.location=(0,-.25,0); engrave(q,.80,sphf(.44),1.1)
def bottle():
    e=E((.06,.14,0)); m=clear((.62,.84,1),.55,.10,(.62,.84,1))
    def L(p,m): o=ob('l',lathe(p,m,64)); o.parent=e; return o
    L([(.001,-.95),(.36,-.95),(.43,-.88),(.43,.18),(.38,.40),(.20,.62),(.155,.70),(.155,.80)],m)
    L([(.001,.99),(.19,.99),(.20,.96),(.20,.78),(.17,.77)],M((1,.25,.03),.35)); L([(.436,-.42),(.436,.10)],M((1,.25,.03),.4)); engrave(e,.56,cylf(.437,-.16),1.1)
def weight():
    e=E((.22,0,0)); m=mat('wt',(.62,.66,.72),.22,1)
    def L(p): o=ob('l',lathe(p,m,80)); o.parent=e
    L([(.001,-.62),(.78,-.62),(.85,-.55),(.85,.20),(.78,.28),(.20,.30),(.13,.38),(.13,.52),(.27,.58),(.30,.68),(.24,.78),(.001,.80)]); engrave(e,.66,cylf(.85,-.10),1.0)
    o=curve([(.856*math.cos(a),.856*math.sin(a),-.52) for a in np.linspace(0,2*math.pi,97)[:-1]],.018,M((1,.35,.08),.4,0,3),True,e)
def moon12():
    m=bpy.data.materials.new('mn'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.95
    t=n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.9; t.inputs['Detail'].default_value=7; r=n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.40; r.color_ramp.elements[0].color=(.16,.16,.17,1); r.color_ramp.elements[1].position=.60; r.color_ramp.elements[1].color=(.62,.61,.58,1); g=n.nodes.new('ShaderNodeTexCoord')
    n.links.new(g.outputs['Object'],t.inputs['Vector']); n.links.new(t.outputs['Fac'],r.inputs[0]); n.links.new(r.outputs[0],b.inputs['Base Color'])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160,ring_count=80,radius=.9); o=bpy.context.object; o.data.shade_smooth(); o.data.materials.append(m); q=E(); engrave(q,.95,sphf(.9),.55)
    for l in [o for o in S.objects if o.type=='LIGHT']: bpy.data.objects.remove(l)
    L=bpy.data.lights.new('s','SUN'); L.energy=4.6; L.angle=.01; o=ob('s',L); o.rotation_euler=(math.radians(90),0,math.radians(90)); wd.node_tree.nodes['Background'].inputs[1].default_value=.25      # 오른쪽 반쪽이 밝은 상현달
def sign(k,col):
    o=SP(.9,M(col,.28)); q=E((0,0,0)); engrave(q,.92,lambda a,b:sphf(.9)(a-.16,b+.10),1.05); w=M((1,1,1),.4,0,1.6); f=sphf(.9)
    c=(.45,-.38)
    curve([f(c[0]+t,c[1]) for t in np.linspace(-.17,.17,9)],.045,w)
    if k=='+': curve([f(c[0],c[1]+t) for t in np.linspace(-.17,.17,9)],.045,w)
def elec12(): sign('-',(.02,.18,.95))
def ion(): sign('+',(.95,.05,.04))
def balloon():
    m=mat('bl',(.85,.02,.05),.14); o=ob('l',lathe([(.001,1.0),(.25,.97),(.50,.84),(.68,.60),(.74,.30),(.68,-.02),(.50,-.34),(.25,-.58),(.07,-.68)],m,80)); md=o.modifiers.new('s','SUBSURF'); md.levels=md.render_levels=2
    ob('l',lathe([(.05,-.66),(.13,-.78),(.001,-.76)],m,32)); curve([(.05*math.sin(i*.9),0,-.76-i*.03) for i in range(9)],.012,M((.9,.9,.9),.5)); q=E(); q.location=(0,0,.26); engrave(q,.86,sphf(.745),1.05)
def heart12():
    pts=[]; n,k=96,26
    for j in range(k+1):                                 # 두께가 둥근 하트
        w=abs(math.sin(math.pi*j/k))**.55; y=-.42*math.cos(math.pi*j/k)
        for i in range(n):
            t=2*math.pi*i/n; x=16*math.sin(t)**3; z=13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t); pts.append((x/17.5*w,y,(z+2)/17.5*w+.02))
    me=bpy.data.meshes.new('h'); me.from_pydata(pts,[],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k) for i in range(n)]); me.shade_smooth(); m=mat('ht',(.80,.015,.03),.18); ob('h',me,m=m); q=E(); engrave(q,.86,lambda a,b:(a,-.455+.32*(a*a+b*b),b+.05),1.05)
def beaker():
    e=E((.16,0,0)); g=clear((.75,.9,1),.55,.08,(.75,.9,1))
    def L(p,m): o=ob('l',lathe(p,m,72)); o.parent=e; return o
    L([(.001,-.85),(.58,-.85),(.66,-.78),(.66,.68),(.74,.78)],g); L([(.001,-.80),(.60,-.80),(.625,-.74),(.625,.28),(.001,.28)],clear((.75,.88,1),.25,.10,(.55,.80,1)))
    L([(.001,-.80),(.60,-.80),(.625,-.74),(.625,-.46),(.40,-.40),(.001,-.36)],M((1,.62,.01),.7,0,.35)); random.seed(3)
    for i in range(26): o=SP(.035,M((1,.62,.01),.7,0,.35)); a=random.random()*6.28; r=random.random()*.5; o.location=(r*math.cos(a),r*math.sin(a),-.3+random.random()*.5); o.parent=e
    engrave(e,.74,cylf(.67,.02),1.3)
def cloud12():
    o=meta('hc',[(-.52,0,0,.40,.34,.32),(0,0,.22,.50,.42,.46),(.50,0,.02,.42,.36,.34),(0,0,-.08,.80,.36,.26)],M((.86,.90,.96),.9),.05,(0,0,.18),.92); q=E(); engrave(q,.78,lambda a,b:(a,-.56+.30*(a*a+b*b),b+.34),.9) if 0 else engrave(q,.70,flat(-.66,0,.30),1.0)
    for x,z in((-.5,-.42),(-.18,-.62),(.16,-.44),(.48,-.64)): o=SP(.07,M((.10,.48,1),.15,0,.5)); o.scale=(.75,.75,1.7); o.location=(x,0,z)
    for o in S.objects:
        if o.type=='MESH' and o.name.startswith('en'):
            o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(1,.22,.02,1); o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.18,.02,1)
def eye12():
    o=SP(.9,M((.93,.92,.90),.12)); N=96; rg=random.Random(2)
    def ring(r0,r1,m,h): 
        f=lambda r,a:(h*r*math.cos(a),-h*math.sqrt(.81-r*r),h*r*math.sin(a)); vs=[f(r0+(r1-r0)*j/6,2*math.pi*i/N) for j in range(7) for i in range(N)]; me=bpy.data.meshes.new('r'); me.from_pydata(vs,[],[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(6) for i in range(N)]); me.shade_smooth(); ob('r',me,m=m)
    ring(.0,.56,M((.05,.018,.004),.25),1.004); ring(.0,.53,M((.38,.15,.03),.22),1.008); ring(.0,.32,M((.004,.004,.005),.06),1.016)
    for i in range(110):
        a=i/110*6.283; r0,r1=.33,.44+rg.random()*.08; curve([(1.013*r*math.cos(a),-1.013*math.sqrt(.81-r*r),1.013*r*math.sin(a)) for r in np.linspace(r0,r1,5)],.006,M((.75,.36,.07) if i%3 else (.16,.055,.01),.3))
    q=E(); engrave(q,.50,lambda a,b:tuple(1.024*v/1.006 for v in sphf(.9)(a,b)),1.5)
T=dict(cell=cell,bottle=bottle,weight=weight,moon=moon12,elec=elec12,ion=ion,balloon=balloon,heart=heart12,beaker=beaker,cloud=cloud12,eye=eye12)
for k in KS:
    for o in list(S.objects): bpy.data.objects.remove(o)
    wd.node_tree.nodes['Background'].inputs[0].default_value=(.10,.13,.20,1); wd.node_tree.nodes['Background'].inputs[1].default_value=1; S.view_settings.exposure=0
    area((-3,-4,4),3,330,(1,.96,.90)); area((4,-2,1),2.5,130,(.45,.65,1)); area((0,-6,-1),3,60,(1,1,1)); area((0,4,3),3,220,(1,.7,.45))
    T[k](); cam((0,-12,0),(0,0,0),100); S.camera.data.type='ORTHO'; S.camera.data.ortho_scale=2.1
    R.filepath='/tmp/claude-0/s/505959040779/scratchpad/g1/role/%s.png'%k; bpy.ops.render.render(write_still=True)
