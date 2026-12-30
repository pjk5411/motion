import bpy,sys,math,random
from mathutils import Vector
import os
_a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
F0,F1,STEP,W,SMP,OUTD=int(_a[0]),int(_a[1]),int(_a[2]),int(_a[3]),int(_a[4]),_a[5]
ROOT=os.path.dirname(os.path.abspath(__file__))+'/'; FPS=24
def setup(): pass
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; R=S.render
R.engine='CYCLES'; R.resolution_x=W; R.resolution_y=W*16//9; R.threads_mode='AUTO'
S.cycles.samples=SMP; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.cycles.transparent_max_bounces=12; S.cycles.sample_clamp_indirect=3
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Punchy' if 'AgX - Punchy' in [i.identifier for i in S.view_settings.bl_rna.properties['look'].enum_items] else 'None'
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True
wd.node_tree.nodes['Background'].inputs[0].default_value=(.004,.006,.013,1); wd.node_tree.nodes['Background'].inputs[1].default_value=1
def mat(n,col,rough=.4,metal=0,em=None,es=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=es
    return m
TILE=mat('tile',(.018,.022,.032),.28,.2); DARK=mat('dark',(.03,.045,.07),.35,.3); STEEL=mat('steel',(.55,.6,.66),.25,1)
BRASS=mat('brass',(.8,.5,.18),.25,1); RIM=mat('rim',(.1,.05,.02),.4,0,(1,.28,.05),5); BLUE=mat('e',(.02,.2,1),.3,0,(.015,.20,1),2.6)
WIRE=mat('wire',(.32,.40,.50),.35,.4); WHITE=mat('white',(.9,.92,.95),.4,0,(1,1,1),.75); RED=mat('red',(1,.15,.05),.4,0,(1,.14,.04),2); PSU=mat('psu',(.08,.13,.2),.35,.2)
def glassmat():
    m=bpy.data.materials.new('glass'); m.use_nodes=True; n=m.node_tree; n.nodes.clear()
    o=n.nodes.new('ShaderNodeOutputMaterial'); mx=n.nodes.new('ShaderNodeMixShader'); t=n.nodes.new('ShaderNodeBsdfTransparent'); g=n.nodes.new('ShaderNodeBsdfGlossy'); f=n.nodes.new('ShaderNodeLayerWeight')
    f.inputs[0].default_value=.35; g.inputs['Roughness'].default_value=.06; t.inputs[0].default_value=(.93,.96,1,1)
    n.links.new(f.outputs['Facing'],mx.inputs[0]); n.links.new(t.outputs[0],mx.inputs[1]); n.links.new(g.outputs[0],mx.inputs[2]); n.links.new(mx.outputs[0],o.inputs[0]); return m
GLASS=glassmat()
def ob(name,me,loc=(0,0,0),m=None,parent=None):
    o=bpy.data.objects.new(name,me); o.location=loc; S.collection.objects.link(o)
    if m and not me.materials: me.materials.append(m)
    if parent: o.parent=parent
    return o
def boxmesh(x,y,z,b=.08,seg=3):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(x,y,z),verts=bm.verts)
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=seg,affect='EDGES',profile=.5)
    me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); me.shade_smooth(); return me
def box(sz,loc,m,b=.08,parent=None,rot=None):
    o=ob('box',boxmesh(*sz,b),loc,m,parent)
    if rot:o.rotation_euler=rot
    return o
def sph(r,m,sc=(1,1,1)):
    import bmesh
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=r); bmesh.ops.scale(bm,vec=sc,verts=bm.verts)
    me=bpy.data.meshes.new('s'); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(m); return me
def lathe(prof,m,n=40):
    vs=[];fs=[]
    for r,z in prof:
        for i in range(n): a=2*math.pi*i/n; vs.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n): k=(i+1)%n; fs.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    me=bpy.data.meshes.new('l'); me.from_pydata(vs,[],fs); me.shade_smooth(); me.materials.append(m); return me
def curve(pts,r,m,closed=False,parent=None):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=5
    s=c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=closed
    for p,q in zip(s.points,pts): p.co=(*q,1)
    c.materials.append(m); o=bpy.data.objects.new('c',c); S.collection.objects.link(o)
    if parent:o.parent=parent
    return o
# 전구: 나사 베이스가 원점 아래, 유리가 +z
PROF=[(.13,0),(.15,.05),(.19,.16),(.29,.32),(.36,.48),(.385,.62),(.36,.77),(.28,.90),(.15,.98),(.001,1.0)]
GL=lathe(PROF,GLASS)
BASE=lathe([(.001,-.36),(.05,-.36),(.07,-.31),(.13,-.27),(.15,-.24),(.13,-.21),(.15,-.18),(.13,-.15),(.15,-.12),(.13,-.09),(.15,-.06),(.14,0),(.13,.02)],STEEL)
SOCK=lathe([(.001,-.5),(.19,-.5),(.21,-.47),(.21,-.12),(.19,-.09),(.165,-.09),(.165,-.36),(.001,-.36)],BRASS)
fil={}
def halomat(g):
    m=bpy.data.materials.new('h'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); N=n.nodes.new
    o=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); t=N('ShaderNodeBsdfTransparent'); e=N('ShaderNodeEmission'); f=N('ShaderNodeLayerWeight'); f.inputs[0].default_value=.5
    a=N('ShaderNodeMath'); a.operation='SUBTRACT'; a.inputs[0].default_value=1; p=N('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=2.2; k=N('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=.72
    e.inputs[0].default_value=(1,.42,.08,1); e.inputs[1].default_value=3.6*g
    n.links.new(f.outputs['Facing'],a.inputs[1]); n.links.new(a.outputs[0],p.inputs[0]); n.links.new(p.outputs[0],k.inputs[0]); n.links.new(k.outputs[0],mx.inputs[0]); n.links.new(t.outputs[0],mx.inputs[1]); n.links.new(e.outputs[0],mx.inputs[2]); n.links.new(mx.outputs[0],o.inputs[0]); return m
def bulb(loc,g,s=1,rot=(0,0,0),out=None,sock=True,parent=None):
    if sock: k=ob('sock',SOCK,loc,parent=parent); k.scale=(s,)*3; k.rotation_euler=rot
    e=bpy.data.objects.new('B',None); S.collection.objects.link(e); e.scale=(s,)*3; e.rotation_euler=rot; e.location=loc
    if parent:e.parent=parent
    if out: e.location=Vector(loc)+Vector(out[0]); e.rotation_euler=out[1]
    ob('g',GL,parent=e); ob('b',BASE,parent=e)
    if g not in fil:
        fil[g]=mat('f%s'%g,(.3,.2,.1) if g else (.10,.09,.08),.4,0,(1,.55,.13),55*g if g else 0)
        if g: fil[(g,'h')]=halomat(g)
    curve([(-.09,0,.02),(-.13,0,.5),(-.07,0,.62),(-.03,0,.50),(.03,0,.62),(.07,0,.50),(.13,0,.62),(.10,0,.5),(.09,0,.02)],.014 if not g else .02,fil[g],parent=e)
    if g:
        ob('halo',sph(.335,fil[(g,'h')],(1,1,1.12)),(0,0,.57),parent=e)
        L=bpy.data.lights.new('p','POINT'); L.energy=26*g*s*s; L.color=(1,.60,.24); L.shadow_soft_size=.25; q=ob('p',L,(0,0,.6),parent=e)
    return e
def floor(z,x0,x1,y0,y1,p=.62,glow=0,holes=()):
    random.seed(7); me=boxmesh(p*.93,p*.93,.3,.05,2); y=y0
    while y<y1:
        x=x0
        while x<x1:
            h=random.choice([0,0,0,.03,-.04,.07]); ob('t',me,(x,y,z-.15+h),TILE); x+=p
        y+=p
    if glow:
        m=bpy.data.meshes.new('gl'); m.from_pydata([(x0,y0,z-.28),(x1,y0,z-.28),(x1,y1,z-.28),(x0,y1,z-.28)],[],[(0,1,2,3)])
        ob('gl',m,m=mat('gl',(0,0,0),1,0,(1,.25,.04),glow))
def area(loc,size,e,col,tgt=(0,0,0),sp=math.pi):
    L=bpy.data.lights.new('a','AREA'); L.size=size; L.energy=e; L.spread=sp; L.color=col; o=ob('a',L,loc); o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def cam(loc,tgt,lens=50,f=None):
    c=bpy.data.cameras.new('c'); c.sensor_fit='HORIZONTAL'; c.lens=lens; o=ob('cam',c,loc); o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=o
    if f: c.dof.use_dof=True; c.dof.focus_distance=(Vector(tgt)-Vector(loc)).length; c.dof.aperture_fstop=f
def text(s,size,loc,m,ext=.03,rot=(math.radians(90),0,0),font='X'):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=ext; c.bevel_depth=.008; c.align_x='CENTER'; c.align_y='CENTER'
    c.font=bpy.data.fonts.load(FONT,check_existing=True); c.materials.append(m); o=bpy.data.objects.new('t',c); o.location=loc; o.rotation_euler=rot; S.collection.objects.link(o); return o
import glob
FONT=(glob.glob(ROOT+'font/*.ttf')+[''])[0]
sm=lambda u:(lambda v:v*v*(3-2*v))(max(0,min(1,u)))
# ---------- 1) 밤거리 간판과 장식 줄 : 원본 lightCv 좌표 (x-560)/100, (380-y)/100 ----------
def street(t):
    pull=t-.6
    # pull<0 전부 켜짐 / 0~ 전구 빠짐 → 줄만 꺼짐
    X=lambda x:(x-560)/100; Z=lambda y:(400-y)/100
    off=pull>0; g=0 if off else 1
    floor(-4.3,-9,9,-13,3.2,glow=2.2)
    box((40,.3,30),(0,3.2,6),mat('wall',(.03,.045,.09),.8),.02)
    # 간판
    box((7.5,.35,3.35),(0,.5,Z(241)),mat('sg',(.04,.09,.16),.35,.3),.16)
    fr=[(-3.72,.28,Z(241)-1.64),(3.72,.28,Z(241)-1.64),(3.72,.28,Z(241)+1.64),(-3.72,.28,Z(241)+1.64)]
    curve(fr,.055,RIM,True)
    for i in range(2):
        for k in range(5): bulb((X(300+k*130),.22,Z(180+i*120)-.36),1,.92,sock=False)
    # 장식 줄
    pts=[(X(60+k*25),-.6,Z(530+math.sin(math.pi*(60+k*25-100)/920)*34)) for k in range(-6,48)]
    curve(pts,.05,DARK if off else DARK)
    for k in range(9):
        x=X(100+k*115); z=Z(560+math.sin(math.pi*k/8)*34)+.32
        out=None
        if k==4 and pull>0:
            p1=sm(pull/.28); f=max(0,pull-.28); zr=-4.0-(z-.35); h0=-.42*p1; H=h0-zr       # H: 바닥까지 높이
            G_=17; tf=math.sqrt(2*H/G_); v=G_*tf
            if f<tf: dz=h0-.5*G_*f*f
            else:
                g_=f-tf; dz=zr
                for k_ in (.36,.15):
                    v*=k_ if k_==.36 else .42; d_=2*v/G_
                    if g_<d_: dz=zr+v*g_-.5*G_*g_*g_; break
                    g_-=d_
            roll=1-math.exp(-1.1*max(0,f-tf*.6)); u=sm(f/(tf+.25))
            px,py=.10*p1+1.15*roll,-.35*p1-.35*u
            out=((px,py,dz),(math.pi+(math.pi/2-.22)*u,2.2*roll,.5*u+.5*roll)); area((x+px+2.2,py-3.6,1.2),.6,60*sm(pull/.5),(.75,.87,1),(x+px,py-.6,z-.35+dz),.35)
        b=bulb((x,-.6,z-.35),(g if k!=4 else (0 if pull>0 else 1)),.86,(math.pi,0,0),out)
    area((-5,-9,6),6,420,(.45,.6,1),(0,0,0)); area((6,-7,-1),5,110,(1,.5,.25),(0,0,-3))
    q=sm((t-3.3)/2.6); w=sm(t/3.3); cam((.35*q,-17.6+.9*w+1.5*q,1.6+.5*q),(0,0,-.75+.75*q),56)
# ---------- 2) 회로 : 원본 cmpCv 의 S0, PA, PB 좌표 그대로 ----------
def path(P):
    L=[0]
    for a,b in zip(P,P[1:]): L.append(L[-1]+math.dist(a,b))
    return P,L
def at(PL,s):
    P,L=PL; s%=L[-1]; i=1
    while L[i]<s:i+=1
    u=(s-L[i-1])/(L[i]-L[i-1]); return tuple(a+(b-a)*u for a,b in zip(P[i-1],P[i]))
def circuit(kind,t,tp,dur):
    pull=(t-tp)/.75; rm=pull>0
    if kind=='S':
        c=400; paths=[[(100,230),(100,40),(700,40),(700,230),(100,230)]]; Bs=[(300,40),(500,40)]; px=100; g=.45; vel=[20]; vel0=[0]
    else:
        X=900; c=X+270; paths=[[(X+40,230),(X+40,40),(X+250,40),(X+250,230),(X+40,230)],[(X+40,230),(X+40,40),(X+500,40),(X+500,230),(X+40,230)]]
        Bs=[(X+250,135),(X+500,135)]; px=X+40; g=1; vel=[40,40]; vel0=[1,0]
    G=lambda p,z=.12:((p[0]-c)/100,(135-p[1])/100,z)
    floor(-.02,-13,13,-7,26,glow=1.6)
    for i,P in enumerate(paths):
        curve([G(p,.1) for p in P[:-1]],.085,WIRE,True)
        PL=path(P); n=int(PL[1][-1]//30)
        for k in range(n):
            q=at(PL,(k+.5)*30-(min(t,tp) if vel0[i]==0 else t)*vel[i])
            if any(math.dist(q,b)<30 for b in Bs) or (abs(q[0]-px)<40 and abs(q[1]-135)<60): continue
            if kind=='P' and i==1 and q[0]<=X+250 : continue   # 공통 구간은 한 번만
            ob('e',EL,G(q,.2))
    box((.8,1.15,1.0),G((px,135),.5),PSU,.1)
    text('+',.55,(G((px,135))[0],G((px,95))[1]-.18,1.02),RED,.02,(0,0,0)); text('−',.55,(G((px,135))[0],G((px,175))[1]+.18,1.02),BLUE,.02,(0,0,0))
    for i,b in enumerate(Bs):
        q=G(b,.66); last=(i==1 and rm)
        out=None
        if last: u=sm(pull); bob=.05*math.sin(max(0,t-tp-.75)*2.2); out=(((-.05 if kind=="S" else -.42)*u,.1*u,1.35*u+bob),(.15*u,-.45*u,3*u)); area((q[0]+2,-3,5),1.2,130*u,(.75,.87,1),(q[0],q[1],2))
        bulb(q,0 if last or (rm and kind=='S') else g,1.25,(0,0,0),out)
        box((.62,.62,.14),G(b,.08),DARK,.05)
    area((-4,-5,8),5,300,(.55,.7,1),(0,0,0)); area((5,4,5),4,170,(1,.55,.25),(0,0,0))
    k=1.07-.09*sm(t/dur); sx=.35*math.sin(t*.45-.6); cam((sx,-7.3*k,7.6*k),(0,.35,.3),50,None)
EL=sph(.075,BLUE)
# ---------- 3) 원본 멀티탭 시뮬레이션을 3D 화면으로 ----------
def screen(img,t):
    floor(-3.5,-14,14,-15,22,glow=2.4)
    e=bpy.data.objects.new('S',None); S.collection.objects.link(e); e.rotation_euler=(0,0,math.radians(-6+8*sm(t/4.9))); e.location=(0,0,1.0)
    w,h=11.3,11.3*686/1290
    box((w+.35,.3,h+.35),(0,.17,0),DARK,.14,e); hw,hh=w/2+.17,h/2+.17
    curve([(-hw,0,-hh),(hw,0,-hh),(hw,0,hh),(-hw,0,hh)],.05,RIM,True,e)
    me=bpy.data.meshes.new('p'); me.from_pydata([(-w/2,-.02,-h/2),(w/2,-.02,-h/2),(w/2,-.02,h/2),(-w/2,-.02,h/2)],[],[(0,1,2,3)])
    uv=me.uv_layers.new(); 
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=c
    m=bpy.data.materials.new('im'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; tx=n.nodes.new('ShaderNodeTexImage'); tx.image=bpy.data.images.load(img)
    n.links.new(tx.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.5; b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0
    ob('p',me,m=m,parent=e)
    area((-4,-8,8),6,300,(.5,.65,1),(0,0,-3)); area((0,-3,-1),3,120,(1,.35,.1),(0,0,-4))
    over=1 if t>2.0 else 0; sh=.05*math.exp(-3*(t-2.0))*math.sin(60*t) if over else 0; cam((sh,-22.2+1.3*sm(t/4.9),2.2+sh),(sh,0,-.35),62)
# ---------- 4) 엔딩 타일 ----------
def ending(t):
    floor(0,-9,9,-11,20,glow=2.4)
    for i,ch in enumerate('jaeverse'):
        x=(i-3.5)*1.02; box((.95,.95,.5),(x,.6,.25),DARK,.09); text(ch,.78,(x,.62,.51),WHITE,.02,(0,0,0))
    for i,ch in enumerate('과학'):
        x=(i-.5)*1.22; box((1.15,1.15,.5),(x,-.62,.25),mat('or',(1,.23,.03),.4,0,(1,.2,.02),.35),.1); text(ch,.85,(x,-.6,.51),WHITE,.02,(0,0,0))
    bulb((0,2.55,.5),1 if t>.12 else 0,1.9); area((-4,-5,8),5,330,(.6,.72,1),(0,0,0))
    k=1.10-.10*sm(t/1.9); cam((0,-5.4*k,11.2*k),(0,.6,0),50)

# ---------- 5) 우리 집 : TV는 꺼도 냉장고는 그대로 ----------
import numpy as np
def tvimg():
    n='tvpic'
    if n in bpy.data.images: return bpy.data.images[n]
    w,hh=320,180; y,x=np.mgrid[0:hh,0:w]/np.array([hh,w]).reshape(2,1,1); a=np.ones((hh,w,4),np.float32)
    a[...,0]=.98-.75*y;a[...,1]=.50-.10*y;a[...,2]=.22+.55*y
    d=(x-.66)**2*3.16+(y-.52)**2; a[d<.022]=[1,.88,.45,1]
    for c,o,f,s in(((.30,.16,.42),.38,5,.09),((.13,.09,.28),.24,8,.07)): a[y<o+s*np.sin(f*x*2+o*9)]=[*c,1]
    im=bpy.data.images.new(n,w,hh); im.pixels.foreach_set(a.ravel()); im.use_fake_user=True; return im
def home(t):
    off=t>2.45                                    # 24.6초에 TV만 끈다
    wall=mat('hw',(.10,.17,.17),.85); wood=[mat('wd%d'%i,c,.35) for i,c in enumerate(((.16,.075,.03),(.20,.10,.045),(.13,.06,.025)))]
    box((40,.3,30),(0,3.3,6),wall,.02); box((40,.25,.55),(0,3.1,-3.75),mat('sk',(.55,.55,.5),.5),.05)
    random.seed(4)
    for i in range(-14,15):
        o=random.uniform(-3,3)
        for j in range(-3,3): box((.86,5.9,.2),(i*.88,j*6+o,-4.12),random.choice(wood),.02)
    # TV + 장
    box((5.0,1.5,1.15),(-2.55,1.9,-3.42),mat('cab',(.30,.17,.08),.45),.07)
    for x in(-3.75,-1.35): box((2.25,.06,.85),(x,1.13,-3.42),mat('cab2',(.36,.21,.10),.45),.04)
    box((4.7,.18,2.75),(-2.55,1.9,-1.25),mat('tvb',(.012,.012,.015),.25),.06); box((1.5,.6,.1),(-2.55,1.9,-2.79),STEEL,.03); box((.3,.12,.35),(-2.55,1.9,-2.65),STEEL,.02)
    w,hh=4.46,2.5; me=bpy.data.meshes.new('p'); me.from_pydata([(-w/2,0,-hh/2),(w/2,0,-hh/2),(w/2,0,hh/2),(-w/2,0,hh/2)],[],[(0,1,2,3)]); uv=me.uv_layers.new()
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=c
    m=bpy.data.materials.new('im'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.01,.01,.013,1); b.inputs['Roughness'].default_value=.12
    if not off:
        tx=n.nodes.new('ShaderNodeTexImage'); tx.image=tvimg(); n.links.new(tx.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.5
        area((-2.55,1.0,-1.25),2.4,60,(1,.55,.45),(-2.55,-6,-3))
    ob('scr',me,(-2.55,1.79,-1.22),m)
    ob('led',sph(.045,mat('ld',(0,0,0),.4,0,(1,.05,.02) if off else (.1,1,.3),9)),(-.42,1.78,-2.52))
    # 냉장고
    fr=mat('fr',(.62,.66,.70),.28,.75); box((2.75,2.1,5.9),(2.75,1.7,-1.05),fr,.13)
    box((2.68,.16,3.5),(2.75,.58,.10),fr,.08); box((2.68,.16,2.15),(2.75,.58,-2.82),fr,.08)
    for z,l in((-.55,1.5),(-2.35,.9)): box((.10,.14,l),(1.75,.42,z),STEEL,.045)
    box((.95,.03,.52),(3.05,.49,.95),mat('dp',(.01,.015,.03),.2),.01); text('3\u2103',.36,(3.05,.46,.95),mat('dg',(0,0,0),.4,0,(.12,.62,1),7),.005)
    area((3.0,-.9,1.2),.5,9,(.3,.65,1),(3.0,.5,.9))
    # 벽 콘센트와 따로 가는 두 전선 (나란히 = 길이 따로)
    box((1.25,.12,.78),(.62,3.08,1.95),mat('pl',(.85,.85,.82),.4),.08)
    glow=lambda on:mat('cd%d'%on,(.2,.1,.04),.5,0,(1,.42,.08),5 if on else 0)
    for x in(.34,.90): box((.42,.10,.52),(x,2.99,1.95),mat('pi',(.70,.70,.68),.5),.05); box((.30,.32,.34),(x,2.84,1.95),mat('pg',(.05,.05,.06),.4),.06)
    curve([(.34,2.72,1.95),(.30,2.70,1.55),(.02,2.8,.9),(-.10,2.85,-.2),(-.10,2.85,-1.6),(-.45,2.7,-2.3),(-1.2,2.4,-2.6)],.055,glow(not off))
    curve([(.90,2.72,1.95),(.98,2.70,1.55),(1.12,2.8,.9),(1.14,2.85,-.4),(1.30,2.7,-1.4),(1.6,2.5,-1.9)],.055,glow(True))
    area((-5,-8,7),5,430,(1,.86,.70),(0,1,-1)); area((5,-7,5),4,150,(.55,.72,1),(1.5,1,-1))
    cam((-.5+.9*sm(t/4.4),-16.4+.7*sm(t/4.4),.6),(0,0,-1.75),56)
# ---------- 6) 예고 : 선풍기와 난로 ----------
def fanheat(t):
    fl=mat('fl2',(.045,.03,.075),.22,.1); box((40,30,.3),(0,0,-3.85),fl,.02); box((40,.3,30),(0,4.5,6),mat('w2',(.09,.05,.14),.8),.02)
    c=Vector((-2.5,0,.15)); bl=mat('fb',(.10,.50,.95),.3); wh=mat('fw',(.80,.86,.92),.35)
    ob('b0',lathe([(.001,0),(1.15,0),(1.2,.06),(1.12,.16),(.4,.26),(.16,.34),(.001,.36)],wh),(c.x,.35,-3.7)); curve([(c.x,.35,-3.5),(c.x,.35,c.z)],.12,wh)
    mo=ob('mo',lathe([(.001,-.5),(.34,-.45),(.42,-.1),(.42,.35),(.36,.45),(.001,.45)],wh),(c.x,.25,c.z)); mo.rotation_euler=(math.pi/2,0,0)
    e=bpy.data.objects.new('F',None); S.collection.objects.link(e); e.location=(c.x,-.38,c.z); e.rotation_euler=(0,t*15,0)
    for k in range(3):
        vs=[];fs=[]; n=14
        for i in range(n+1):
            r=.25+1.35*i/n; wd=.62*math.sin(math.pi*min(1,.18+.80*i/n))**.6
            for j in range(9): a=(j/8-.5)*2*wd/ max(r,.55)+k*2.0944+.25*i/n; vs.append((r*math.cos(a),.22*(j/8-.5),r*math.sin(a)))
        for i in range(n):
            for j in range(8): q=i*9+j; fs.append((q,q+1,q+10,q+9))
        me=bpy.data.meshes.new('bl'); me.from_pydata(vs,[],fs); me.shade_smooth(); ob('bl',me,m=bl,parent=e)
    hb=ob('hub',sph(.30,wh,(1,.6,1)),parent=e)
    circ=lambda r,y,n=56:[(c.x+r*math.cos(2*math.pi*i/n),y,c.z+r*math.sin(2*math.pi*i/n)) for i in range(n)]
    curve(circ(1.85,-.38),.055,STEEL,True)
    for r,y in((1.35,-.78),(.8,-.88),(.3,-.92)): curve(circ(r,y),.018,STEEL,True)
    for i in range(28):
        a=2*math.pi*i/28; P=lambda r,y:(c.x+r*math.cos(a),y,c.z+r*math.sin(a)); curve([P(.3,-.92),P(.8,-.88),P(1.35,-.78),P(1.7,-.6),P(1.85,-.38)],.013,STEEL)
    # 난로
    X=2.5; bd=mat('hb',(.78,.20,.10),.35); box((3.5,1.0,4.6),(X,.7,-1.15),bd,.28); box((2.9,.2,3.3),(X,.22,-.85),mat('rf',(.75,.72,.68),.18,1),.06)
    for x in(-1.3,1.3): box((.35,1.3,.3),(X+x,.7,-3.55),DARK,.08)
    p=.86+.14*math.sin(t*5); 
    for i in range(4):
        z=.42-i*.84; ro=ob('rod',lathe([(.001,-1.32),(.12,-1.32),(.12,1.32),(.001,1.32)],mat('rd%d'%i,(.3,.05,.02),.5,0,(1,.17,.02),9*p*sm((t+.5)*1.2))),(X,-.06,z)); ro.rotation_euler=(0,math.pi/2,0)
        for x in(-1.36,1.36): box((.16,.34,.34),(X+x,-.04,z),wh,.05)
    for i in range(11): curve([(X-1.35+i*.27,-.42,-2.45),(X-1.35+i*.27,-.42,.75)],.018,STEEL)
    for z in(-2.45,.75): curve([(X-1.42,-.42,z),(X+1.42,-.42,z)],.03,STEEL)
    area((X,-1.2,-.8),2.2,130*p,(1,.32,.10),(X,-6,-3)); area((-5.5,-6,4),3,330,(.45,.70,1),(c.x,0,0)); area((0,-8,7),5,260,(.95,.85,1),(0,0,-1)); area((-2.5,3,3),2,120,(.3,.5,1),(-2.5,4.4,0))
    cam((.0,-16.6+.7*sm(t/2.6),.8),(0,0,-1.7),56)
# ================= 시간표 (나레이션 8번 목소리에 맞춤) =================
TOTAL=36.15; N=int(round(TOTAL*FPS))
def frame(t):
    if t<6.7: street(t)
    elif t<15.2: circuit('S',t-6.7,11.6-6.7,8.5)
    elif t<22.1: circuit('P',t-15.2,18.95-15.2,6.9)
    elif t<26.55: home(t-22.1-.05)
    elif t<31.4: screen(ROOT+'sim/s%03d.jpg'%min(119,int(round((t-26.5)*FPS))),t-26.55)
    elif t<34.15: fanheat(t-31.4)
    else: ending(t-34.15)
CUTS=[6.7,15.2,22.1,26.55,31.4,34.15]
CAP=__import__('json').load(open(ROOT+'text/time.json',encoding='utf-8'))
def blur(a,r):                                     # 상자 흐림 3번 = 부드러운 번짐
    r=max(1,int(r))
    for _ in range(3):
        for ax in(0,1):
            p=np.concatenate([np.repeat(a.take([0],ax),r+1,ax),a,np.repeat(a.take([-1],ax),r,ax)],ax); c=np.cumsum(p,ax,dtype=np.float64); n=a.shape[ax]
            a=((c.take(range(2*r+1,2*r+1+n),ax)-c.take(range(0,n),ax))/(2*r+1)).astype(np.float32)
    return a
def px(path):
    im=bpy.data.images.load(path); im.colorspace_settings.name='Non-Color'; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h,w,4)
def fit(a,w,h):
    H,W_=a.shape[:2]
    if (W_,H)==(w,h): return a
    y=(np.arange(h)*H/h).astype(int); x=(np.arange(w)*W_/w).astype(int); return a[y][:,x]
_ov={}; LOGO=ROOT+'text/'
def overlay(n,w,h):
    if n not in _ov: _ov[n]=fit(px(ROOT+'text/'+n+'.png'),w,h)
    return _ov[n]
def finish(raw,t,out):
    a=px(raw)[...,:3]; h,w=a.shape[:2]; hi=np.clip((a-.59)*1.5,0,1); q=4; s=hi[:h//q*q,:w//q*q].reshape(h//q,q,w//q,q,3).mean((1,3))
    for r,k in((w*.008,.35),(w*.03,.30),(w*.08,.22)):
        b=blur(s,r/q); yi=np.clip((np.arange(h)+.5)/q-.5,0,h//q-1); xi=np.clip((np.arange(w)+.5)/q-.5,0,w//q-1); y0=yi.astype(int); x0=xi.astype(int); y1=np.minimum(y0+1,h//q-1); x1=np.minimum(x0+1,w//q-1); fy=(yi-y0)[:,None,None]; fx=(xi-x0)[None,:,None]
        a=a+k*((b[y0][:,x0]*(1-fx)+b[y0][:,x1]*fx)*(1-fy)+(b[y1][:,x0]*(1-fx)+b[y1][:,x1]*fx)*fy)
    for c in CUTS:                                  # 장면이 바뀔 때 0.12초 빛이 살짝 스침
        d=abs(t-c)
        if d<.12: a=a*(1-.55*(1-d/.12))
    a=np.clip(a,0,1)
    for n,t0,t1 in CAP:
        if t0<=t<t1:
            o=overlay(n,w,h); al=o[...,3:]*min(1,(t-t0)/.10+.25); a=a*(1-al)+o[...,:3]*al
    im=bpy.data.images.new('o',w,h); im.colorspace_settings.name='Non-Color'; f=np.ones((h,w,4),np.float32); f[...,:3]=a; im.pixels.foreach_set(f.ravel()); im.filepath_raw=out; im.file_format='PNG'; im.save(); bpy.data.images.remove(im)
def flat(out,t0,t):                                # 뮤즈와 같은 엔딩 : 로고·슬로건·도장 (3D 없이 바로)
    h=W*16//9; o=fit(px(LOGO+'end.png'),W,h)[...,:3]; bg=np.array([11,17,32],np.float32)/255; u=sm((t-t0)/.25); a=bg+(o-bg)*u
    im=bpy.data.images.new('o',W,h); im.colorspace_settings.name='Non-Color'; f=np.ones((h,W,4),np.float32); f[...,:3]=a; im.pixels.foreach_set(f.ravel()); im.filepath_raw=out; im.file_format='PNG'; im.save(); bpy.data.images.remove(im)
def gpu():
    p=bpy.context.preferences.addons.get('cycles')
    if not p: return 'CPU'
    p=p.preferences
    for k in('OPTIX','CUDA','HIP','ONEAPI','METAL'):
        try:
            p.compute_device_type=k; p.get_devices(); d=[x for x in p.devices if x.type==k]
            if d:
                for x in p.devices: x.use=(x.type==k)
                S.cycles.device='GPU'; return k+' '+d[0].name
        except Exception: pass
    return 'CPU'
keep=lambda c:[setattr(x,'use_fake_user',True) for x in c]
if __name__=='__main__':
    import time; os.makedirs(OUTD,exist_ok=True); print('장치:',gpu(),flush=True); keep(bpy.data.materials); keep(bpy.data.meshes)
    R.image_settings.file_format='PNG'
    for i in range(F0,min(F1,N-1)+1,STEP):
        out=os.path.join(OUTD,'f_%04d.png'%i)
        if os.path.exists(out): continue             # 끊겨도 이어서
        t0=time.time(); t=i/FPS
        if t>=34.15: flat(out+'.tmp.png',34.15,t); os.replace(out+'.tmp.png',out); print('FRAME',i,round(time.time()-t0,1),flush=True); continue
        for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
        fil.clear(); bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
        frame(t); raw=os.path.join(OUTD,'raw_%04d.png'%i); R.filepath=raw; bpy.ops.render.render(write_still=True)
        finish(raw,t,out+'.tmp.png'); os.replace(out+'.tmp.png',out); os.remove(raw); print('FRAME',i,round(time.time()-t0,1),flush=True)
