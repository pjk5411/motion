import bpy,sys,math,random
from mathutils import Vector
import os
_a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
EP=_a[0]; F0,F1,STEP,W,SMP,OUTD=int(_a[1]),int(_a[2]),int(_a[3]),int(_a[4]),int(_a[5]),_a[6]
ROOT=os.path.dirname(os.path.abspath(__file__))+'/'; FPS=24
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
    c=bpy.data.cameras.new('c'); c.sensor_fit='HORIZONTAL'; c.lens=lens; c.shift_y=SH; o=ob('cam',c,loc); o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.camera=o
    if f: c.dof.use_dof=True; c.dof.focus_distance=(Vector(tgt)-Vector(loc)).length; c.dof.aperture_fstop=f
def text(s,size,loc,m,ext=.03,rot=(math.radians(90),0,0),font='X'):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=ext; c.bevel_depth=.008; c.align_x='CENTER'; c.align_y='CENTER'
    c.font=bpy.data.fonts.load(FONT,check_existing=True); c.materials.append(m); o=bpy.data.objects.new('t',c); o.location=loc; o.rotation_euler=rot; S.collection.objects.link(o); return o
import glob
FONT=(glob.glob(ROOT+'font/*.ttf')+[''])[0]
SH=0
S.view_settings.exposure=0 if EP in('heat3','solar7') else .55
sm=lambda u:(lambda v:v*v*(3-2*v))(max(0,min(1,u)))

import json,numpy as np
TM=json.load(open(ROOT+EP+'/time.json',encoding='utf-8')); SS=TM['S']; CAP=TM['CAP']; TEND=TM['end']; TOTAL=TEND+2.0; N=int(round(TOTAL*FPS)); CUTS=[]
s0=lambda i:SS[i][0]; s1=lambda i:SS[i][1]
def hx(h): return tuple((lambda c:c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(1,3,5))
_m={}
def M(col,rough=.4,metal=0,es=0,em=None):
    if isinstance(col,str): col=hx(col)
    if isinstance(em,str): em=hx(em)
    k=(tuple(round(c,3) for c in col),rough,metal,round(es,2),em)
    if k not in _m: _m[k]=mat('m',col,rough,metal,em or (col if es else None),es)
    return _m[k]
def clear(tint=(.93,.96,1),face=.35,alpha=0,col=(1,1,1)):       # 유리·물·비닐 (잡티 없는 간단 투명)
    k=('c',tint,face,alpha,col)
    if k in _m: return _m[k]
    m=bpy.data.materials.new('cl'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); A=n.nodes.new
    o=A('ShaderNodeOutputMaterial'); mx=A('ShaderNodeMixShader'); t=A('ShaderNodeBsdfTransparent'); g=A('ShaderNodeBsdfGlossy'); f=A('ShaderNodeLayerWeight'); f.inputs[0].default_value=face; g.inputs['Roughness'].default_value=.06; t.inputs[0].default_value=(*tint,1)
    n.links.new(f.outputs['Facing'],mx.inputs[0]); n.links.new(t.outputs[0],mx.inputs[1]); n.links.new(g.outputs[0],mx.inputs[2]); last=mx
    if alpha:
        m2=A('ShaderNodeMixShader'); d=A('ShaderNodeEmission'); d.inputs[0].default_value=(*col,1); d.inputs[1].default_value=.7; m2.inputs[0].default_value=alpha; n.links.new(mx.outputs[0],m2.inputs[1]); n.links.new(d.outputs[0],m2.inputs[2]); last=m2
    n.links.new(last.outputs[0],o.inputs[0]); _m[k]=m; return m
_s={}
def ball(p,r,m,sc=(1,1,1)):
    k=(round(r,3),m.name,sc)
    if k not in _s: _s[k]=sph(r,m,sc); _s[k].use_fake_user=True
    return ob('s',_s[k],p)
def cyl(a,b,r,m,r2=None,n=40):
    a,b=Vector(a),Vector(b); L=(b-a).length; o=ob('cy',lathe([(.0001,0),(r,0),(r if r2 is None else r2,L),(.0001,L)],m,n),a); o.data.set_sharp_from_angle(angle=.7); o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); return o
def tube(z0,z1,r,m,x=0,y=0): return ob('tb',lathe([(r,z0),(r,z1)],m,56),(x,y,0))
def arrow(a,b,m,r=.10):
    a,b=Vector(a),Vector(b); L=(b-a).length
    if L<.05: return
    h=min(.5,L*.55); c=a+(b-a)*((L-h)/L); cyl(a,c,r,m); cyl(c,b,r*2.6,m,.001)
def lab(s,p,size=.5,m=None,sh=True):
    if sh: 
        o=text(s,size,(p[0],p[1]+.05,p[2]),M((.01,.012,.02),.8),.001); o.data.offset=size*.075
    return text(s,size,p,m or M((.9,.9,.9),.5,0,1.3),.012)
def room(wall,fl,zf=-4.3,yw=6,key=(1,.95,.88),ke=700,fill=(.7,.85,1),fe=350,amb=.35,ambc=None,rough=.45):
    box((60,.3,50),(0,yw,8),M(wall,.9),.02); box((60,60,.3),(0,0,zf-.15),M(fl,rough),.02)
    c=ambc or fill; b=wd.node_tree.nodes['Background']; b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=amb
    area((-6,-10,9),5,ke*.82,key,(0,0,-1)); area((7,-9,4),6,fe,fill,(0,0,-1))
def view(t,d,z=0,dist=17,dx=.5,push=.7,x=0,h=1.2,lens=56,tz=None):
    u=sm(t/max(d,.1)); cam((x-dx+2*dx*u,-dist+push*u,z+h),(x,0,z if tz is None else tz),lens)
ease=lambda t,a,b:sm((t-a)/(b-a))
lerp=lambda a,b,u:a+(b-a)*u
def pop(t,a,d=.28):                                                # 톡 나타나기
    u=(t-a)/d
    return 0 if u<=0 else 1 if u>=1 else 1+.25*math.sin(math.pi*u)*(1-u)-(1-u)**3
def discs(n,r,w,h,v,T,seed,pos=None,wh=None,sub=20):                # 겹치지 않는 입자 : 벽·입자 모두 탄성 충돌
    rg=np.random.default_rng(seed); P=[]
    if pos is None:
        while len(P)<n:
            p=rg.uniform((-w/2+r*1.05,-h/2+r*1.05),(w/2-r*1.05,h/2-r*1.05))
            if all(np.hypot(*(p-q))>2.15*r for q in P): P.append(p)
        P=np.array(P)
    else: P=np.array(pos,float)
    a=rg.uniform(0,2*np.pi,n); V=v*np.c_[np.cos(a),np.sin(a)]; dt=1/FPS/sub; out=[];hits=[];cnt=0; last=np.full(n,-9.); hp=np.zeros((n,2)); iu=np.triu_indices(n,1)
    for f in range(int(T*FPS)+2):
        out.append(P.copy()); hits.append((cnt,last.copy(),hp.copy()))
        for k in range(sub):
            P=P+V*dt; tt=f/FPS+k*dt; W_,H_=(w,h) if wh is None else wh(tt); lim=np.array([W_/2-r,H_/2-r])
            o=np.abs(P)>lim; go=o&(np.sign(P)==np.sign(V))
            for i in np.where(go.any(1))[0]: cnt+=1; last[i]=tt; hp[i]=np.where(go[i],np.sign(P[i])*(lim+r),P[i])
            V=np.where(go,-V,V); P=np.clip(P,-lim,lim)
            D=P[iu[0]]-P[iu[1]]; q=np.where((D**2).sum(1)<4*r*r)[0]
            for z in q:
                i,j=iu[0][z],iu[1][z]; d=P[i]-P[j]; L=np.hypot(*d) or 1e-6; u=d/L; vn=(V[i]-V[j])@u
                if vn<0: V[i]-=vn*u; V[j]+=vn*u
                e=(2*r-L)/2; P[i]+=u*e; P[j]-=u*e
            P=np.clip(P,-lim,lim)
    return out,hits
def ending(t):
    floor(0,-9,9,-11,20,glow=2.4)
    for i,ch in enumerate('jaeverse'):
        x=(i-3.5)*1.02; box((.95,.95,.5),(x,.6,.25),DARK,.09); text(ch,.78,(x,.62,.51),WHITE,.02,(0,0,0))
    for i,ch in enumerate('과학'):
        x=(i-.5)*1.22; box((1.15,1.15,.5),(x,-.62,.25),mat('or',(1,.23,.03),.4,0,(1,.2,.02),.35),.1); text(ch,.85,(x,-.6,.51),WHITE,.02,(0,0,0))
    bulb((0,2.55,.5),1 if t>.12 else 0,1.9); area((-4,-5,8),5,330,(.6,.72,1),(0,0,0))
    k=1.10-.10*sm(t/1.9); cam((0,-5.4*k,11.2*k),(0,.6,0),50)


SC={}
# ================= 힘 6 부력 : 햇살 드는 항구 옆 수조 =================
def f6_ship(x,z,m1=None):
    e=bpy.data.objects.new('ship',None); S.collection.objects.link(e); e.location=(x,0,z)
    hull=m1 or M('#66717d',.40,.25); n=24; vs=[];fs=[]
    for i in range(n+1):
        u=i/n; w=.95*(math.sin(math.pi*min(1,.10+u*.98))**.55 if u<.9 else math.sin(math.pi*.982)**.55*(1-u)/.1+.02); L=-1.9+3.8*u+(.28*u)
        for a in range(9):
            q=(a/8-.5)*2; s=abs(q)**.75; vs.append((L*(.90+.10*s),w*q,-.75+1.35*s**2.2))
    for i in range(n):
        for a in range(8): k=i*9+a; fs.append((k,k+1,k+10,k+9))
    me=bpy.data.meshes.new('h'); me.from_pydata(vs,[],fs); me.shade_smooth(); ob('hull',me,(0,0,0),hull,e)
    box((3.5,1.2,.1),(0,0,.42),M('#6b7480',.5,.5),.03,e); box((1.35,.9,.75),(-.75,0,.8),M('#f2f4f6',.5),.08,e); box((.8,.7,.45),(-.85,0,1.35),M('#f2f4f6',.5),.06,e)
    for i in range(3): box((.22,.04,.2),(-1.15+i*.4,-.46,.85),M('#1c3550',.2),.02,e)
    f=ob('fn',lathe([(.17,0),(.17,.65),(.0001,.65)],M('#e2502c',.5)),(-.6,0,1.5),parent=e)
    for i in range(2): box((.75,.7,.5),(.55+i*.8,0,.72),M(('#f2a531','#2f7fd6')[i],.5),.04,e)
    return e
def f6_tank(zs,zb,w=9.2,d=2.6,t=0,yb=0):
    ob('wt',boxmesh(w-.2,d-.2,zs-zb,.03),(0,yb,(zs+zb)/2),clear((.86,.96,1),.10,.10,(.20,.62,.92)))
    n=60; vs=[(-w/2+.1+(w-.2)*i/n,yb+(-d/2+.1 if j==0 else d/2-.1),zs+.035*math.sin(i*.55+t*3)+.02*math.sin(i*1.3-t*4)) for j in(0,1) for i in range(n+1)]
    me=bpy.data.meshes.new('sf'); me.from_pydata(vs,[],[(i,i+1,n+2+i,n+1+i) for i in range(n)]); me.shade_smooth(); ob('sf',me,m=clear((.75,.93,1),.5,.35,(.35,.75,.95)))
    curve([(a,b-d/2+.02 if False else yb-d/2,zs+.03*math.sin(a*3.4+t*3)) for a in np.linspace(-w/2+.1,w/2-.1,50) for b in(0,)],.028,M('#d8f4ff',.3,0,.9))
    fr=M('#dfe7ee',.25,.6)
    for x in(-w/2,w/2):
        for y in(-d/2,d/2): box((.09,.09,zs-zb+1.0),(x,yb+y,(zs+zb)/2+.5),fr,.02)
    for z in(zb,zs+1.0):
        for y in(-d/2,d/2): box((w,.09,.09),(0,yb+y,z),fr,.02)
    box((w,d,.14),(0,yb,zb-.07),M('#c9d6df',.5),.03)
def f6_room(zf=-4.2): 
    room('#8fd0ee','#e6d2ad',zf,7,(1,.95,.85),620,(.65,.85,1),300,.42)
    ob('sun',sph(.95,M('#ffe08a',.5,0,2.2)),(3.6,6.2,5.6))
    for x,z,s in((-3.4,5.0,1),(-1.6,6.3,.7)):
        for i,(a,b,r) in enumerate(((-.7,0,.5),(0,.2,.7),(.75,0,.5))): ob('cl',sph(r*s,M('#ffffff',.9,0,.35),(1,.4,.75)),(x+a*s,6,z+b*s))
    box((60,.3,3.6),(0,6.7,-3.0),M('#3f9fcf',.3),.02)
def f6(t):
    red=M('#ff3b30',.4,0,1.1)
    if t<s0(2)-.2:                                        # 쇳덩이와 배
        f6_room(); zs,zb=.45,-3.7; f6_tank(zs,zb,t=t); d0=.12
        f6_ship(1.75,zs+.22+.05*math.sin(t*2.4)).rotation_euler=(0,.03*math.sin(t*2),0)
        T1=.32
        if t<d0+T1: z=1.7-.5*17*max(0,t-d0)**2; r=.25*t
        else: u=t-d0-T1; z=max(zb+.62,.83-2.5*u-.0*u); r=.12+.35*min(1,u/1.4)
        c=box((1.2,1.2,1.2),(-2.35,0,z),M('#66717d',.40,.25),.07); fin=z<=zb+.63; c.rotation_euler=(0,0 if fin else .25*math.sin(r*6),r)
        u=t-d0-T1-.05
        if 0<u<.9:
            random.seed(2)
            for i in range(26):
                a=random.uniform(0,6.28); v=random.uniform(1.2,3.6); q=random.uniform(.4,1.5); zz=zs+v*u-.5*9*u*u
                if zz>zs: ball((-2.35+q*math.cos(a)*(u+.3),q*.6*math.sin(a)*(u+.3),zz),.045+.05*random.random(),M('#e2f7ff',.1,0,.5))
        random.seed(3)
        for i in range(16):
            a=.55+.09*i; zz=zb+1.2+(t-a)*2.1
            if t>a and zz<zs-.1: ball((-2.35+random.uniform(-.5,.5)+.08*math.sin(t*7+i),-.5+random.random()*.6,zz),.05+.05*random.random(),clear((.9,.97,1),.6,.25))
        view(t,s0(2),.55,17.3,.5,1.2,h=.7)
    elif t<s0(5)-.25:                                     # 용수철저울 : 5.10 / 4.80 / 4.50 N (원본 값)
        f6_room(); zs,zb=-.35,-4.0; f6_tank(zs,zb,6.4,2.6,t,0)
        a,b,c,d=s0(3)-.35,s0(3)+1.0,s0(4)+.7,s0(4)+1.9
        dn=2.85*ease(t,a,b)+.6*ease(t,c,d); bot=.75-dn; hh=1.6; top=bot+hh; sub=max(0,min(1,(zs-bot)/hh)); val=5.10-.60*sub; x=-1.2
        cyl((x,0,bot),(x,0,top),.62,M('#b7a03f',.25,.9)); cyl((x,0,top),(x,0,top+.18),.12,STEEL); curve([(x,0,top+.15),(x,0,top+1.55)],.03,M('#e8edf2',.4,.5))
        z0=top+1.35; st=.30*(val/5.1); box((1.0,.5,2.6),(x,0,z0+1.45+st*.0),M('#fff6df',.4),.12); box((.36,.04,2.0),(x,-.26,z0+1.5),M('#2a3340',.5),.05)
        for i in range(11): box((.16 if i%5 else .3,.03,.035),(x+.36,-.27,z0+.6+i*.18),M('#2a3340',.5),.005)
        pz=z0+.6+1.8*(1-(val-3.6)/1.8*.9); curve([(x+.10*math.sin(k*.9),-.28,lerp(pz,z0+2.45,k/70)) for k in range(71)],.018,STEEL); box((.62,.06,.09),(x+.1,-.31,pz),red,.02)
        curve([(x,0,z0+2.75),(x,0,z0+3.05),(x,0,z0+9)],.045,STEEL)
        box((3.1,.2,1.25),(2.35,-1.4,2.55),M('#14202e',.4),.12); lab('%.2f N'%(math.floor(val*100+.5)/100),(2.35,-1.52,2.55),.86,M('#7cf29a',.4,0,1.6) if sub==0 else M('#ffd60a',.4,0,1.6),False)
        if sub>.05: 
            q=2.0*sub; arrow((x+1.15,-1.5,bot+.05),(x+1.15,-1.5,bot+.05+q),red,.10); lab('부력',(x+2.35,-1.5,bot+q*.6),.78,M('#ffffff',.5,0,1.2))
        view(t-s0(2),s0(5)-s0(2),.35,17.3,.45,.7,h=.8)
    elif t<s0(6)-.25:                                     # 가라앉은 쇳덩이에도 부력
        u=t-s0(5)+.25; f6_room(-5); zs,zb=2.7,-1.9; f6_tank(zs,zb,8.2,2.6,t); box((60,3.4,3),(0,0,-3.55),M('#cdb68c',.7),.05)
        cz=zb+.95; box((1.9,1.9,1.9),(0,0,cz),M('#66717d',.40,.25),.09); a=pop(u,.5); b=ease(u,1.9,2.4); y=-1.7
        if a: arrow((-.45,y,cz),(-.45,y,cz+1.05*a),red); lab('부력',(-1.75,y,cz+.95),.80,M('#ffffff',.5,0,1.2))
        if b: arrow((.45,y,cz),(.45,y,cz-2.35*b),red); lab('중력',(1.75,y,cz-.9),.80,M('#ffffff',.5,0,1.2))
        view(u,s0(6)-s0(5),-.1,15.5,.5,.8,h=.7)
    elif t<s0(8)-.35:                                     # 배 : 잠긴 부피가 커서 부력 = 중력
        u=t-s0(6)+.25; f6_room(); zs,zb=.35,-3.7; f6_tank(zs,zb,t=t); bob=.05*math.sin(t*2.4)*max(0,1-u/6)
        e=f6_ship(0,zs+.12+bob); e.scale=(1.75,)*3; g=pop(u,.3)
        if g: 
            box((6.6,1.9,1.02),(0.1,-.1,zs-.55+bob),clear((.45,.75,1),.05,.38+.10*math.sin(t*5),(.1,.55,1)),.45); lab('잠긴 부피',(0,-1.9,zs-.75),.78,M('#ffffff',.5,0,1.3))
        v=ease(u,2.3,3.1); y=-2.0
        if v: arrow((-3.35,y,zs-.4),(-3.35,y,zs-.4-2.1*v),red,.12); arrow((3.35,y,zs-.4),(3.35,y,zs-.4+2.1*v),red,.12); lab('중력',(-3.1,y,zs+.12),.74,M('#ffffff',.5,0,1.2)); lab('부력',(3.1,y,zs-.98),.74,M('#ffffff',.5,0,1.2))
        view(u,s0(8)-s0(6),.4,17.3,.5,.9,h=.7)
    else:                                                 # 예고 : 굴러가는 공
        u=t-s0(8)+.35; room('#9fdcf5','#3f9a45',-3.0,16,(1,.96,.86),650,(.7,.88,1),300,.45,rough=.9)
        for i in range(-7,8): box((1.0,60,.02),(i*2.0,0,-2.98),M('#49ab50',.9),.005)
        X=-3.3+1.45*min(u,2.9); r=.85; e=bpy.data.objects.new('b',None); S.collection.objects.link(e); e.location=(X,0,-3+r); e.rotation_euler=(0,(X+3.3)/r,0)
        ob('bl',sph(r,M('#fbfbfb',.4)),parent=e); g=(1+5**.5)/2
        for a in(-1,1):
            for b in(-g,g):
                for p in((0,a,b),(a,b,0),(b,0,a)):
                    v=Vector(p).normalized(); o=ob('p',lathe([(.0001,.0),(.27,-.045),(.27,-.12)],M('#1b1f27',.5),5),v*(r+.012),parent=e); o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
        s=ease(u,1.7,2.9)*.5; hx_=.95; h=box((.55,1.3,.55),(hx_,-4.2+1.5*s,-2.15),M('#e4572e',.5),.1); cyl((hx_,-4.6+1.5*s,-2.15),(hx_+.5,-7.6+1.5*s,-.6),.10,M('#b8834f',.6))
        cam((0,-15.5+.5*sm(u/3),2.6),(0,0,-1.6),56)
SC['force6']=dict(f=f6)
# ================= 기체 3 보일 법칙 : 밝은 파스텔 =================
def g3_cyl(x,V,k,P=None,r=1.35,zb=-3.3,col='#7cc4ff',wt=None):
    H=V*.235; g=clear((.95,.98,1),.45); tube(zb,zb+5.6,r,g,x); cyl((x,0,zb-.35),(x,0,zb),r+.18,M('#ff8a5c',.4)); cyl((x,0,zb-.62),(x,0,zb-.34),.30,M('#5f6b7c',.4))
    ob('air',lathe([(.0001,.02),(r-.05,.02),(r-.05,H-.02),(.0001,H-.02)],clear((.70,.87,1),.05,.30,hx(col)),56),(x,0,zb)); 
    cyl((x,0,zb+H),(x,0,zb+H+.32),r-.03,M('#f4f6f9',.3)); cyl((x,0,zb+H+.3),(x,0,zb+H+1.5),.16,M('#c8d0da',.3,.6)); cyl((x,0,zb+H+1.45),(x,0,zb+H+1.62),1.15,M('#f4f6f9',.3))
    top=zb+H+1.62
    for i in range(int(k)): cyl((x,0,top+i*.62),(x,0,top+i*.62+.58),.88,M('#6f7787',.35,.6))
    return top
def g3_room(c='#ffd9e3',f='#ffeef2'): room(c,f,-3.95,6,(1,.97,.93),520,(.86,.88,1),380,.55,(1,.95,.96))
def g3_V(t,a,V0,V1): u=t-a; return V0 if u<=0 else V1+(V0-V1)*math.exp(-7*u)*math.cos(15*u)
_g3={}
def g3_wt(x,top,u,h=3):  # 떨어지는 추
    return None
def g3(t):
    if t<s0(2)-.2:
        g3_room(); d=.5; T1=.42
        V=g3_V(t,T1,20,10); top=g3_cyl(0,V,1 if t>=T1 else 0)
        if t<T1: z=top+1.9-.5*21.5*t*t; cyl((0,0,max(top,z)),(0,0,max(top,z)+.58),.88,M('#6f7787',.35,.6))
        q=ease(t,s0(1)+.75,s0(1)+1.5)
        if q: 
            p=.5+.5*math.sin(t*9); curve([(.62*math.cos(a),-1.7,-3.66+.23*math.sin(a)) for a in np.linspace(0,6.28,40)],.05,M('#ff3b30',.4,0,1.2+p),True); lab('꽉 막힘!',(0,-1.95,-2.75),.62,M('#ffd60a',.5,0,1.0))
        cam((0,-17.3+2.4*q,.9-.6*q),(0,0,.15-.75*q),56)
    elif t<s0(4)-.35:
        g3_room('#cfe8ff','#eaf4ff'); a=s0(2)+1.0; b=s0(3)+.35; k=(t>=a)+(t>=b); V=g3_V(t,a,20,10) if t<b else g3_V(t,b,10,20/3)
        top=g3_cyl(-1.55,V,k); 
        for tt,kk in((a,0),(b,1)):
            u=tt-t
            if 0<u<.55: z=top+kk*.62+2.6*(1-(1-u/.55)**2); cyl((-1.55,0,z),(-1.55,0,z+.58),.88,M('#6f7787',.35,.6))
        n=1+k; Vs=['20 mL','10 mL','6.7 mL'][k]
        for z,h,v,c in((2.15,'압력','%d기압'%n,'#ff6b5e'),(-.75,'부피',Vs,'#1a73e8')):
            box((3.0,.25,2.3),(2.35,0,z),M('#ffffff',.5),.2); text(h,.56,(2.35,-.16,z+.55),M('#4b5563',.6),.01); text(v,.86,(2.35,-.16,z-.38),M(c,.5,0,.25),.02)
        view(t-s0(2),s0(4)-s0(2),.25,17.3,.35,.7,h=.8)
    elif t<s0(7)-.3:
        g3_room('#d9f2e3','#eefaf2'); tt=t-s0(4)+.35
        if 'L' not in _g3: 
            _g3['L']=discs(12,.17,3.5,5.2,2.6,14,G3SEED[0]); _g3['R']=discs(12,.17,3.5,2.6,2.6,14,G3SEED[1])
        f=int(round(tt*FPS)); c0=int(round((s0(5)-s0(4)+.35)*FPS)); zb=-2.9
        for x,k,h,nm in((-2.15,'L',5.2,'처음'),(2.15,'R',2.6,'부피 1/2')):
            P,Hh=_g3[k]; P=P[f]; cnt,last,hp=Hh[f]; box((3.9,.5,h+.4),(x,.45,zb+h/2),M('#ffffff',.6),.12); box((3.5,.06,h),(x,.17,zb+h/2),M('#22405f',.7),.02)
            curve([(x-1.8,0,zb+h+.05),(x-1.8,0,zb-.05),(x+1.8,0,zb-.05),(x+1.8,0,zb+h+.05)],.06,M('#c8d0da',.3,.6)); box((3.72,.55,.18),(x,0,zb+h+.10),M('#ff8a5c',.4),.05)
            for i in range(12):
                ball((x+P[i][0],0,zb+h/2+P[i][1]),.17,M('#4da3ff',.35,0,.35)); dt=f/FPS-last[i]
                if 0<=dt<.13: ball((x+hp[i][0]*.985,-.02,zb+h/2+hp[i][1]*.985),.12,M('#ffd60a',.4,0,5*(1-dt/.16)),(1,.5,1))
            lab(nm,(x,-.1,zb-.62),.64,M('#1f2d3d',.6),False)
            if f>=c0: lab('충돌 %d번'%(cnt-Hh[c0][0]),(x,-.1,zb+h+.66),.72,M('#d93025',.5,0,.3),False)
        q=pop(t,s0(6)+.1)
        if q: 
            u=.5+.5*math.sin(t*8)
            arrow((2.15,-.9,zb+.35),(2.15,-.9,zb+.35+2.0*q),M('#ff3b30',.4,0,1.2),.13); arrow((-2.15,-.9,zb+3.85),(-2.15,-.9,zb+3.85+1.0*q),M('#ff3b30',.4,0,1.2),.13)
        view(tt,s0(7)-s0(4),.35,17,.3,.5,h=.5)
    elif t<s0(8)-.35:
        u=t-s0(7)+.3; g3_room('#ffe6b8','#fff4dc'); ax=M('#4b5563',.5); O=(-3.3,-2.35); sx,sz=1.55,.27; F=lambda p,v:(O[0]+p*sx,-.2,O[1]+v*sz)
        box((8.7,.3,8.0),(.05,.3,.05),M('#ffffff',.6),.2); arrow(F(0,0),(3.9,-.2,O[1]),ax,.05); arrow(F(0,0),(O[0],-.2,3.75),ax,.05)
        text('압력(기압)',.42,(2.35,-.2,O[1]-.98),ax,.01); text('부피(mL)',.42,(O[0]+3.9,-.2,3.45),ax,.01)
        e=.95+3.15*ease(u,.5,2.3); curve([F(p,20/p) for p in np.linspace(.95,max(.96,e),60)],.07,M('#1a73e8',.4,0,.5))
        for i,(p,v,l) in enumerate(((1,20,'20'),(2,10,'10'),(3,20/3,'6.7'),(4,5,'5'))):
            text(str(p),.40,(O[0]+p*sx,-.2,O[1]-.40),ax,.01)
            if e>=p: x,y,z=F(p,v); ball((x,y-.1,z),.17,M('#ff6b5e',.4,0,.4)); text(l,.52,(x+.52,y,z+.38),M('#d93025',.5),.01)
        view(u,s0(8)-s0(7),.35,17,.3,.6,h=.4)
    else:
        u=t-s0(8)+.35; room('#a9dcf7','#7cc47a',-4.0,14,(1,.96,.9),600,(.75,.88,1),350,.5,rough=.9); up=ease(u,.7,2.6)
        for x,h,w in((3.4,8.5,5.2),(-4.6,5.5,4.4)): 
            ob('mt',lathe([(w,0),(w*.55,h*.42),(w*.28,h*.72)],M('#6f9f86',.9),9),(x,8,-4)); ob('sn',lathe([(w*.28,h*.72),(w*.10,h*.93),(.001,h)],M('#ffffff',.8),9),(x,8,-4))
        s=1+.0*up; e=bpy.data.objects.new('b',None); S.collection.objects.link(e); e.location=(-.6+.6*up,0,-1.9+1.6*up); e.rotation_euler=(0,.08*math.sin(u*5),.0); th=.55+.75*ease(u,1.2,2.8)
        n=28; vs=[];fs=[]
        for j in range(n+1):
            for i in range(n+1): a,b=i/n*2-1,j/n*2-1; q=((1-a**4)*(1-b**4))**.5; vs.append((1.75*a*(1-.05*q),0,2.35*b*(1-.04*q),q))
        W_=[(x,-th*q,z) for x,_,z,q in vs]+[(x,th*q,z) for x,_,z,q in vs]; m=(n+1)**2
        for j in range(n):
            for i in range(n): k=j*(n+1)+i; fs+=[(k,k+1,k+n+2,k+n+1),(m+k,m+k+n+1,m+k+n+2,m+k+1)]
        me=bpy.data.meshes.new('bag'); me.from_pydata(W_,[],fs); me.shade_smooth(); ob('bag',me,m=M('#ff5a36',.22,.35),parent=e)
        o=text('과자',1.15,(0,-th-.04,.35),M('#ffe066',.4,0,.4),.02); o.parent=e
        view(u,3.6,.3,17.3,.4,.8,h=.6)
SC['gas3']=dict(f=g3); G3SEED=(5,5)
# ================= 열 3 전도 : 눈 내린 밤 캠핑 =================
def heatcol(u):
    K=((0,(.05,.16,.50)),(.35,(.45,.10,.45)),(.65,(.95,.20,.05)),(1,(1,.72,.16))); u=max(0,min(1,u))
    for (a,c),(b,d) in zip(K,K[1:]):
        if u<=b: v=(u-a)/(b-a); return tuple(round(x+(y-x)*v,2) for x,y in zip(c,d))
    return K[-1][1]
def h3_fire(x,z,t,s=1,y=0):
    wo=M('#6b3f22',.85)
    for a in(.5,-.5,0): 
        p=Vector((math.cos(a*1.2)*1.2*s,math.sin(a*1.2)*1.0*s,.0)); cyl(Vector((x,y,z+.16*s))-p,Vector((x,y,z+.22*s))+p,.17*s,wo)
    random.seed(1)
    for i in range(9):
        ph=(t*1.3+i/9)%1; a=i*2.4; r=.55*s*(1-ph)*(.4+.6*random.random()); h=.62*s*(1-ph)+.05
        c=((1,.72,.18),(1,.42,.05),(1,.20,.02))[min(2,int(ph*3))]; o=ob('fl',lathe([(.0001,-.35),(.42,0),(.34,.45),(.14,1.0),(.0001,1.45)],M(tuple(round(v,2) for v in c),.6,0,3.2),14),(x+r*math.cos(a)+.10*math.sin(t*8+i),y+r*math.sin(a),z+.3*s+ph*1.5*s)); o.scale=(h,h,h*1.15)
    L=bpy.data.lights.new('f','POINT'); L.energy=(300+40*math.sin(t*17)+25*math.sin(t*29))*s*s; L.color=(1,.50,.18); L.shadow_soft_size=.5; ob('f',L,(x,y-1.3,z+1.6*s))
def h3_night(t,zf=-3.6):
    room('#101c3a','#c9d8ee',zf,13,(.60,.75,1),260,(.45,.6,1),160,.10,(.25,.4,.9),.8); random.seed(5)
    for i in range(40): ball((random.uniform(-9,9),12.5,random.uniform(-1,9.5)),random.choice((.03,.05)),M('#ffffff',.5,0,3))
    for x,h in((-5.2,6.2),(-2.6,4.6),(3.6,5.4),(6.0,7)):
        for k in range(4): ob('tr',lathe([(h*.26*(1-k*.2),0),(.0001,h*.40)],M('#1d4a44' if k%2 else '#235a52',.9),12),(x,9,zf+h*.12+k*h*.2))
    for i in range(34):
        z=8-((t*.9+i*.37)%12); 
        if z>zf: ball((random.uniform(-7,7)+.25*math.sin(t+i),random.uniform(2.5,7),z),.045,M('#ffffff',.6,0,.8))
def rod(a,b,r,f,n=36):
    a,b=Vector(a),Vector(b)
    for i in range(n):
        u=f((i+.5)/n); cyl(a+(b-a)*(i/n),a+(b-a)*((i+1)/n+.002),r,M(heatcol(u),.35,.3,round(.25+1.6*u*u,1)),n=24)
def h3(t):
    if t<s0(2)-.2:
        h3_night(t); h3_fire(-2.35,-3.6,t,1.25); w=ease(t,-.15,1.5); a,b=(-2.2,-.2,-1.75),(2.35,-.2,.35)
        rod(a,b,.17,lambda x:max(0,min(1,1.25*w+.0-x*(1.35-.75*w))))
        d=(Vector(b)-Vector(a)).normalized(); e=Vector(b)+d*1.35; hot=ease(t,.9,1.5); cyl(b,e,.30,M(tuple(lerp(p,q,hot) for p,q in zip(hx('#5a4636'),(1,.16,.05))),.5,0,round(1.1*hot,1)))
        cyl((1.35,.2,-3.6),(1.35,-.1,-.35),.09,M('#6b3f22',.8)); cyl((1.75,-.6,-3.6),(1.35,-.1,-.25),.09,M('#6b3f22',.8))
        if hot>.1:
            for i in range(3): 
                X=e.x-.9+i*.55; curve([(X+.13*math.sin(k*.6+t*7+i),-.5,e.z+.35+k*.07) for k in range(14)],.045,M('#ffb199',.5,0,1.4*hot))
        q=pop(t,.12)
        if q and t<s0(1): o=text('앗!',1.5*q,(2.3,-.6,2.95+.08*math.sin(t*18)),M('#ffd60a',.4,0,1.5),.06); o.rotation_euler=(math.pi/2,-.12,0)
        view(t,s0(2),.15,17,.45,1.2,h=.6)
    elif t<s0(6)-.35:                                     # 막대 속 입자 : 제자리에서 흔들림만 전달
        u=t-s0(2)+.2; h3_night(t,-4.6); nx,nz,sp=10,6,.90; zc=.35
        box((9.6,.3,6.1),(0,.75,zc),M('#1b2436',.6),.2); curve([(-4.75,.1,zc-2.95),(4.75,.1,zc-2.95),(4.75,.1,zc+2.95),(-4.75,.1,zc+2.95)],.07,M('#aab6c4',.3,.7),True)
        h3_fire(-3.6,-4.4,t,.95,-.2)
        a=s0(2)+1.2; w=(t-a)*2.05                            # 흔들림이 번진 칸 수
        for i in range(nx):
            T_=sm((w-i*.95)/2.2)*(1-.045*i); 
            for j in range(nz):
                ph=i*2.1+j*1.7; am=.035+.135*T_; f1=9+(i*7+j*3)%5; x=(i-4.5)*sp+am*math.sin(f1*1.9*t+ph); z=zc+(j-2.5)*sp+am*math.cos(f1*1.7*t+ph*1.3); y_=(i==3 and j==3)
                ball((x,-.05,z),.265,M('#ffd60a',.35,0,.9) if y_ else M(heatcol(T_),.4,0,.45))
                if y_ and t>s0(4)-.15:
                    c=((i-4.5)*sp,zc+(j-2.5)*sp); curve([(c[0]+.44*math.cos(q),-.35,c[1]+.44*math.sin(q)) for q in np.linspace(0,6.28,36)],.035,M('#ffffff',.4,0,1.6),True)
        view(u,s0(6)-s0(2),.0,17.2,.35,.8,h=.5)
    elif t<s0(7)-.35:                                     # 구리·철·유리 : 실제 열확산율, 30배 빠르게
        u=max(0,t-s0(6)+.05)*30; room('#20263a','#2b3350',-3.9,6,(.8,.88,1),420,(.6,.7,1),260,.22)
        for k,(n,al,c) in enumerate((('구리',1.11e-4,'#c8743c'),('철',2.3e-5,'#8b95a1'),('유리',3.4e-7,'#bfe6ee'))):
            z=2.6-k*2.35; box((8.9,.3,1.75),(0,.6,z),M('#161b2b',.6),.15); q=2*math.sqrt(al*max(u,1e-3)); rod((-2.35,-.1,z),(4.1,-.1,z),.36,lambda x:math.erfc(x*.20/q),44); lab(n,(-3.4,-.1,z),.66,M(c,.4,0,.9),False)
        cyl((-2.75,-.1,3.4),(-2.75,-.1,-2.9),.16,M((1,.35,.06),.5,0,3))
        lab('실제보다 30배 빠르게',(0,-.3,-3.75),.44,M('#cfd9e8',.5,0,1.0),False); view(u/30,s0(7)-s0(6),.1,17,.35,.7,h=.4)
    else:                                                 # 예고 : 불에 닿지 않은 눈사람
        u=t-s0(7)+.35; h3_night(t); h3_fire(-2.35,-3.6,t,1.45); wh=M('#f4f8ff',.7); x=2.1; s=1-.03*u
        for z,r in((-2.55,1.15*s),(-1.05,.82*s),(.12,.60*s)): ball((x,0,z-.05*u),r,wh)
        for a in(-.2,.2): ball((x+a-.12,-.53,.25-.05*u),.07,M('#14161c',.4))
        cyl((x-.1,-.5,.05-.05*u),(x-.62,-.95,.0-.05*u),.10,M('#ff8a2a',.6),.01); cyl((x,0,.55-.05*u),(x,0,.62-.05*u),.72,M('#2b2f3a',.6)); cyl((x,0,.6-.05*u),(x,0,1.3-.05*u),.45,M('#2b2f3a',.6))
        curve([(x+.62*math.cos(a),.62*math.sin(a),-.42-.05*u) for a in np.linspace(0,6.28,30)],.13,M('#e4413a',.7),True)
        for i in range(4): 
            v=(u*.8+i*.27)%1; ball((x-1.0+.45*i,-1.0,-1.5-1.9*v*v),.075,M('#9fd8ff',.1,0,.5),(1,1,1.4))
        q=pop(u,.5)
        if q: text('?',1.7*q,(.0,-.6,1.9),M('#ffd60a',.4,0,1.4),.07)
        view(u,3.6,.15,17,.4,.8,h=.6)
SC['heat3']=dict(f=h3)
# ================= 생물 2 세포 : 민트빛 표본대 (원본 LF2 좌표·색) =================
AP=[[0,-1],[.62,-.86],[1.02,-.3],[.94,.42],[.56,.92],[-.12,1.02],[-.74,.78],[-1.04,.14],[-.86,-.56],[-.44,-.94]]; AN_=[-.2,-.18]; AM=[[.47,-.4,.5],[-.47,.5,-.6],[.37,.56,.2],[.62,.14,1.3]]
PCH=[[.14,.14,0],[.39,.11,0],[.63,.13,0],[.86,.17,.5],[.9,.4,1.57],[.89,.64,1.57],[.82,.86,-.4],[.58,.88,0],[.3,.87,0],[.11,.62,1.57],[.12,.4,1.57]]; PNU=[.29,.3]; PMI=[[.7,.37,.4],[.27,.7,-.5],[.62,.7,.9]]
def slab(pts,y,th,m,bev=.08):
    c=bpy.data.curves.new('sl','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=th/2; c.bevel_depth=bev; c.bevel_resolution=3; s=c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=True
    for p,q in zip(s.points,pts): p.co=(q[0],q[1],0,1)
    c.materials.append(m); o=bpy.data.objects.new('sl',c); o.location=(0,y,0); o.rotation_euler=(math.pi/2,0,0); S.collection.objects.link(o); return o
def blob(cx,cz,rx,rz,n=9):
    P=[(cx+a*rx,cz-b*rz) for a,b in AP]; o=[]
    for i in range(len(P)):
        a,b,c=P[i-1],P[i],P[(i+1)%len(P)]; p=((a[0]+b[0])/2,(a[1]+b[1])/2); q=((b[0]+c[0])/2,(b[1]+c[1])/2)
        for k in range(n): u=k/n; o.append(tuple((1-u)**2*p[j]+2*u*(1-u)*b[j]+u*u*q[j] for j in(0,1)))
    return o
def rrect(cx,cz,w,h,r,n=8): return [(cx+sx*(w/2-r)+r*math.cos(a0+math.pi/2*k/n),cz+sz*(h/2-r)+r*math.sin(a0+math.pi/2*k/n)) for sx,sz,a0 in((1,1,0),(-1,1,math.pi/2),(-1,-1,math.pi),(1,-1,1.5*math.pi)) for k in range(n+1)]
def org(x,z,a,m,sy,rot,y=-.42,rib=None):
    o=ob('or',sph(1,m,(1,.55,sy)),(x,y,z)); o.scale=(a,a,a); o.rotation_euler=(0,rot,0)
    if rib=='mi': curve([(-.72+i*.18,-.50*(1-.25*abs(i-4)/4),(-1 if i%2 else 1)*sy*.45) for i in range(9)],.07,M('#ffd9bd',.5,0,.3),parent=o)
    if rib=='ch': [curve([(i*.42,-.47,-sy*.5),(i*.42,-.47,sy*.5)],.075,M('#1f6b2b',.6),parent=o) for i in(-1,0,1)]
    return o
def nuc(x,z,r,g=0): ball((x,-.42,z),r,M('#8f70cc',.35,0,.15+g),(1,.6,.9)); ball((x+r*.25,-.42-r*.5,z-r*.12),r*.27,M('#4a3282',.4))
def animal(cx,cz,r,sx=1,sz=1,hl=''):
    P=blob(cx,cz,r*sx,r*sz); gl=.9 if hl=='mem' else 0; slab(P,0,.55,M('#f6d3d9',.42,0,.05)); curve([(a,-.36,b) for a,b in P],.05+(.05 if gl else 0),M('#c0506a',.4,0,.2+1.6*gl),True)
    nuc(cx+AN_[0]*r*sx,cz-AN_[1]*r*sz,r*.24*(1.18 if hl=='nu' else 1),.6*(hl=='nu')); [org(cx+a*r*sx,cz-b*r*sz,r*.15*(1.3 if hl=='mi' else 1),M('#f08a4b',.4,0,.7 if hl=='mi' else .12),.52,q,rib='mi') for a,b,q in AM]
def plant(cx,cz,w,h,hl='',tw=None):
    k=min(w,h); t=tw or k*.065; g=1.5 if hl=='wall' else .06; slab(rrect(cx,cz,w,h,k*.12),.04,.62,M('#9fc24a' if hl=='wall' else '#b7cd6b',.45,0,g*.5)); m=.9 if hl=='mem' else 0
    slab(rrect(cx,cz,w-2*t,h-2*t,k*.09),-.05,.66,M('#e6f3cf',.45,0,.05),.04); curve([(a,-.40,b) for a,b in rrect(cx,cz,w-2*t,h-2*t,k*.09)],.035+(.05 if m else 0),M('#c0506a',.4,0,.2+1.6*m),True); X=lambda p:cx-w/2+p*w; Z=lambda p:cz+h/2-p*h
    nuc(X(PNU[0]),Z(PNU[1]),k*.12*(1.18 if hl=='nu' else 1),.6*(hl=='nu')); [org(X(a),Z(b),k*.075*(1.3 if hl=='mi' else 1),M('#f08a4b',.4,0,.7 if hl=='mi' else .12),.52,q,rib='mi') for a,b,q in PMI]
    [org(X(a),Z(b),k*.072*(1.22 if hl=='chl' else 1),M('#4fae49',.4,0,.55 if hl=='chl' else .08),.58,q,rib='ch') for a,b,q in PCH]
def l2_room(): room('#7fd6c6','#d8f5ee',-4.0,6,(1,.98,.94),520,(.8,.95,1),380,.5,(.85,1,.97))
def press(t,f,zb=-3.0,k=1,arrow_=True):                      # 원본 : 입안 상피세포 -46 %, 잎의 세포 -6 %
    st=M('#dbe3ec',.25,.7); box((9.4,2.4,.3),(0,0,zb-.15),st,.08); H=4.0*k; ha,hp=H*(1-.46*f),H*(1-.06*f); wa=1+.34*f
    animal(-2.25,zb+ha/2+.02,H/2/1.02*.94,wa*.90,ha/H*1.0); plant(2.25,zb+hp/2+.02,H*.93*(1+.03*f),hp-.1)
    for x,h in((-2.25,ha),(2.25,hp)):
        z=zb+h; box((4.1,1.8,.26),(x,0,z+.16),st,.07)
        if arrow_: arrow((x,-.2,z+2.0+.35*(1-f)),(x,-.2,z+.36+.35*(1-f)),M('#ff3b30',.4,0,1.0),.17)
def l2(t):
    if t<s0(2)-.2:
        l2_room(); f=ease(t,.1,.75)*(1-ease(t,s0(1)+.9,s0(1)+1.7)); press(t,f+.03*math.sin(t*22)*math.exp(-4*max(0,t-.75))*(t>.75)); 
        if t<s0(1)+.6: lab('같은 힘',(0,-.4,2.6),.70,M('#ffffff',.5,0,1.2))
        view(t,s0(2),.05,17.2,.4,1.0,h=.7)
    elif t<s0(4)-.3:
        l2_room(); u=t-s0(3); hl='' if u<0 else 'nu' if u<.6 else 'mem' if u<1.35 else 'mi'; 
        for x in(-2.3,2.3): cyl((x,0,-3.6),(x,0,-3.3),1.9,M('#ffffff',.4))
        b=.05*math.sin(t*2); animal(-2.3,-.6+b,1.95,1,1.12,hl); plant(2.3,-.6-b,3.7,4.5,hl)
        lab('입안 상피세포',(-2.3,-.5,2.25),.66,M('#ffffff',.5,0,1.2)); lab('잎의 세포',(2.3,-.5,2.25),.66,M('#ffffff',.5,0,1.2))
        if hl: lab(dict(nu='핵',mem='세포막',mi='마이토콘드리아')[hl],(0,-.9,3.45),.92,M('#ffd60a',.5,0,1.2))
        view(t-s0(2),s0(4)-s0(2),.0,17.2,.35,.6,h=.6)
    elif t<s0(6)-.3:
        l2_room(); u=t-s0(4)+.3; g=t<s0(5)-.1
        if g: 
            plant(0,-.15,5.4,6.2,'wall' if u>1.2 and int(u*3)%4 else ''); 
            q=pop(u,1.5)
            if q: lab('단단한 벽',(0,-1.0,3.6),1.0*q,M('#ffd60a',.5,0,1.2))
        else:
            v=t-s0(5); f=ease(v,.0,.6)*(1-ease(v,1.9,2.4)); press(t,f)
        cam((.35*math.sin(t*.5),-17+.5*sm(u/6),.6),(0,0,.1),56)
    elif t<s0(7)-.35:
        l2_room(); u=t-s0(6)+.3; plant(0,-.1,6.4,6.6,'chl' if u>.3 else ''); q=pop(u,2.2); z=ease(u,.1,1.2)
        if u>1.6:
            for i in range(5): v=(u*.7+i*.2)%1; o=cyl((-3.6+i*.9+1.2*v,-1.6,4.4-2.2*v),(-3.35+i*.9+1.2*v,-1.6,3.95-2.2*v),.05,M('#ffe27a',.4,0,2.2))
        if q: lab('엽록체',(.25,-1.0,-.35),1.1*q,M('#ffffff',.5,0,1.3))
        cam((0,-17.4+1.0*z,.7),(0,0,.1),56)
    else:
        u=t-s0(7)+.35; room('#f7b7a0','#ffe2d6',-4.0,6,(1,.95,.9),520,(1,.85,.85),330,.45,(1,.93,.9)); random.seed(8)
        for i in range(26):
            a=.045*i; u0=u-a*1.2+.4
            if u0<0: continue
            r,c=i//5,i%5; z=-3.55+r*.78; z+=max(0,2.2-.5*14*u0*u0) if u0<.6 else 0; x=(c-2+(r%2)*.5-.25)*1.72; o=ob('ms',lathe([(.0001,-1.0),(.12,-.7),(.28,-.25),(.30,0),(.28,.25),(.12,.7),(.0001,1.0)],M('#d9534f' if (r+c)%2 else '#e8716a',.45),20),(x,random.uniform(-.4,.4),z)); o.rotation_euler=(0,math.pi/2+random.uniform(-.08,.08),0); ball((x,o.location.y-.24,z),.13,M('#8f70cc',.4),(1.3,.6,.8))
        q=pop(u,1.6)
        if q: text('?',2.6*q,(0,-.6,2.4),M('#ffd60a',.4,0,.9),.09)
        view(u,3.6,.1,17.2,.35,.8,h=.6)
SC['life2']=dict(f=l2)
# ================= 태양계 7 달의 위상 : 깊은 우주 (햇빛은 계산으로 : 해 쪽 반구만 밝다) =================
def sunmat(kind,L,k=1.0,amb=.010):
    m=bpy.data.materials.new('sl'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); A=n.nodes.new; ln=n.links.new
    o=A('ShaderNodeOutputMaterial'); e=A('ShaderNodeEmission'); g=A('ShaderNodeNewGeometry'); tc=A('ShaderNodeTexCoord'); v=A('ShaderNodeVectorMath'); v.operation='DOT_PRODUCT'; L=Vector(L).normalized(); v.inputs[1].default_value=L
    noi=A('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value=1.7 if kind=='moon' else 1.35; noi.inputs['Detail'].default_value=6; ln(tc.outputs['Object'],noi.inputs['Vector']); r=A('ShaderNodeValToRGB'); C=r.color_ramp
    if kind=='moon':
        C.elements[0].position=.38; C.elements[0].color=(.33,.33,.36,1); C.elements[1].position=.60; C.elements[1].color=(.86,.84,.78,1)
        vo=A('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=5.5; ln(tc.outputs['Object'],vo.inputs['Vector']); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.12; sq=A('ShaderNodeMath'); sq.operation='POWER'; sq.inputs[1].default_value=.5; ln(vo.outputs['Distance'],sq.inputs[0]); ln(sq.outputs[0],bp.inputs['Height']); ln(bp.outputs['Normal'],v.inputs[0])
    else:
        C.elements[0].position=.50; C.elements[0].color=(.02,.12,.42,1); C.elements[1].position=.53; C.elements[1].color=(.10,.34,.09,1); x=C.elements.new(.66); x.color=(.45,.36,.18,1); ln(g.outputs['Normal'],v.inputs[0])
    ln(noi.outputs['Fac'] if 'Fac' in noi.outputs else noi.outputs[0],r.inputs[0]); w=A('ShaderNodeMapRange'); w.inputs[1].default_value=-.02; w.inputs[2].default_value=.45; w.inputs[3].default_value=amb; w.inputs[4].default_value=1.05*k; ln(v.outputs['Value'],w.inputs[0]); ln(r.outputs[0],e.inputs[0]); ln(w.outputs[0],e.inputs[1]); ln(e.outputs[0],o.inputs[0]); return m
def stars(zc=0):
    b=wd.node_tree.nodes['Background']; b.inputs[0].default_value=(.004,.007,.022,1); random.seed(11)
    for i in range(150): ball((random.uniform(-16,16),22,zc+random.uniform(-22,24)),random.choice((.03,.04,.06)),M(random.choice(('#ffffff','#bcd4ff','#ffe3b8')),.5,0,random.choice((1.5,3,5))))
    for x,z,c,r in((-6,5,(.10,.05,.30),7),(7,-4,(.02,.10,.28),8)): 
        m=bpy.data.materials.new('nb'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); A=n.nodes.new; o=A('ShaderNodeOutputMaterial'); mx=A('ShaderNodeMixShader'); tr=A('ShaderNodeBsdfTransparent'); e=A('ShaderNodeEmission'); f=A('ShaderNodeLayerWeight'); f.inputs[0].default_value=.5; e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=.16; s=A('ShaderNodeMath'); s.operation='SUBTRACT'; s.inputs[0].default_value=1; p=A('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=3; ln=n.links.new
        ln(f.outputs['Facing'],s.inputs[1]); ln(s.outputs[0],p.inputs[0]); ln(p.outputs[0],mx.inputs[0]); ln(tr.outputs[0],mx.inputs[1]); ln(e.outputs[0],mx.inputs[2]); ln(mx.outputs[0],o.inputs[0]); ob('nb',sph(r,m),(x,26,z))
def moon(p,r,a):                                              # a : 해에서 잰 달의 공전각(도). 0 삭, 90 상현, 180 보름, 270 하현 (지구에서 본 모습)
    a=math.radians(a); return ob('mo',sph(r,sunmat('moon',(math.sin(a),math.cos(a),0))),p)
PHN=((45,'초승달'),(90,'상현달'),(180,'보름달'),(270,'하현달'),(315,'그믐달'))
def word_t(i,c,nw):                                            # 문장 i의 c번째 낱말이 나오는 때(글자 비율)
    return lerp(s0(i),s1(i),c/nw)
def so7(t):
    if t<s0(2)-.2:                                        # 한 입씩
        stars(); st=[.12,.55,.98,1.41]; k=sum(sm((t-a)/.13) for a in st); a=180+k*32; e=moon((0,0,.55),2.75,a); e.scale=(1+.03*math.sin(min(3.14,max(0,(t*2.32-.28)%1*3.14*1.6))) if t<1.9 else 1,)*3
        view(t,s0(2),.35,17,.3,1.0,h=0)
    elif t<s0(3)-.25:                                     # 햇빛을 받는 반쪽은 늘 밝다
        stars(); u=t-s0(2)+.2; ob('mo',sph(2.1,sunmat('moon',(1,-.30,.05))),(-1.35,0,.3)).rotation_euler=(0,0,u*.5)
        ob('su',sph(1.7,M((1,.45,.06),.5,0,2.2)),(5.2,1,.3)); 
        for i in range(5):
            z=.3+(i-2)*.95; v=(u*.8)%1; [arrow((3.2-w_*1.3-v*1.3+.0,-.4,z),(2.45-w_*1.3-v*1.3,-.4,z),M('#ffd60a',.4,0,1.6),.045) for w_ in(0,1) if 2.45-w_*1.3-v*1.3>.85+.12*(i-2)**2*-1]
        lab('햇빛',(3.0,-.8,3.25),.66,M('#ffd60a',.5,0,1.3),False); view(u,s0(3)-s0(2),.2,17,.35,.7,h=0)
    elif t<s0(4)-.25:                                     # 위(북극 쪽)에서 본 공전 + 지구에서 본 모습
        stars(); u=t-s0(3)+.25; D=s0(4)-s0(3); a=20+ (255)*ease(u,.3,D-.1)*1.0; R0=2.55; c=(-.2,-1.55)
        ob('ea',sph(.62,sunmat('earth',(1,0,0),1.1)),(c[0],0,c[1])); curve([(c[0]+R0*math.cos(q),0,c[1]+R0*math.sin(q)) for q in np.linspace(0,6.28,80)],.018,M('#8fa6c8',.5,0,.7),True)
        q=math.radians(a); p=(c[0]+R0*math.cos(q),0,c[1]+R0*math.sin(q)); ob('mo',sph(.42,sunmat('moon',(1,0,0),1.1)),p); d=Vector((math.cos(q),0,math.sin(q))); curve([Vector((c[0],-.2,c[1]))+d*x for x in(.75,R0-.55)],.022,M('#ffd60a',.5,0,1.2))
        for i in range(4): z=c[1]+(i-1.5)*1.2; arrow((4.6,-.2,z),(3.75,-.2,z),M('#ffd60a',.4,0,1.6),.05)
        lab('햇빛',(3.95,-.3,c[1]+2.55),.60,M('#ffd60a',.5,0,1.3),False); lab('지구',(c[0],-.9,c[1]-1.0),.54,M('#bcd9ff',.5,0,1.2))
        ob('fr',lathe([(1.42,-.05),(1.5,0),(1.42,.05)],M('#dfe7ee',.4,0,.6),64),(-1.2,-.3,3.05)).rotation_euler=(math.pi/2,0,0); ob('bk',lathe([(.0001,0),(1.42,0)],M('#050a1a',.9),64),(-1.2,.9,3.05)).rotation_euler=(math.pi/2,0,0)
        moon((-1.2,0,3.05),1.12,a); lab('지구에서',(2.0,-.3,3.45),.66,M('#ffffff',.5,0,1.2),False); lab('본 모습',(2.0,-.3,2.65),.66,M('#ffffff',.5,0,1.2),False)
        cam((0,-17.2,.35),(0,0,.35),56)
    elif t<s0(6)-.3:                                      # 차오르고 줄어드는 순서
        stars(); L5=len('그다음엔오른쪽부터줄어서하현달그믐달'); L4=len('오른쪽부터차올라서초승달상현달보름달')
        K=[(s0(4)-.25,2),(word_t(4,9.2,L4),45),(word_t(4,12.2,L4),90),(word_t(4,15.2,L4),180),(s0(5)+.2,180),(word_t(5,12.2,L5),270),(word_t(5,15.4,L5),315),(s0(6),330)]; a=K[-1][1]
        for (x,v),(y,w) in zip(K,K[1:]):
            if x<=t<y: a=lerp(v,w,sm((t-x)/(y-x)*1.25)); break
        moon((0,0,1.0),2.35,a); n=0
        for i,(g,nm) in enumerate(PHN):
            if a>=g-1.5: moon((-3.5+i*1.75,-.2,-3.05),.52,g); lab(nm,(-3.5+i*1.75,-.6,-3.98),.52,M('#ffd60a' if abs(a-g)<12 else '#dfe7ee',.5,0,1.2),False)
        cam((0,-17.2,.2),(0,0,.2),56)
    elif t<s0(7)-.35:                                     # 약 한 달 주기
        stars(); u=t-s0(6)+.3; D=s0(7)-s0(6); h=(u/D*8.4)%8; nm=('삭','초승달','상현달','','보름달','','하현달','그믐달')
        for i in range(8):
            q=math.pi/2-i*math.pi/4; p=(3.0*math.cos(q),0,.35+3.0*math.sin(q)); on=max(0,1-min(abs(h-i),8-abs(h-i))); moon(p,.62*(1+.32*on),i*45 if i else 0)
            if i==0: curve([(p[0]+.62*math.cos(w_),-.1,p[2]+.62*math.sin(w_)) for w_ in np.linspace(0,6.28,40)],.016,M('#8fa6c8',.5,0,.8),True)
            if nm[i]: lab(nm[i],(p[0]*.60 if i%4 else 0,-.9,.35+(p[2]-.35)*(.60 if i%4 else .60)),.52,M('#ffd60a' if on>.4 else '#cfd9e8',.5,0,1.1),False)
        lab('약 한 달',(0,-.5,.35),.72,M('#ffffff',.5,0,1.3),False); cam((0,-17.2+.5*sm(u/D),.2),(0,0,.2),56)
    else:                                                 # 예고 : 태양이 사라졌다고?
        stars(); u=t-s0(7)+.35; v=ease(u,.6,3.0); ob('su',sph(2.2,M((1,.42,.05),.5,0,2.2)),(0,3,.6)); q=lerp(-4.6,-1.55,v); ob('bl',sph(1.98,mat('blk',(.002,.002,.004),1)),(q,0,.6)); view(u,3.4,.3,17,.2,.6,h=0)
SC['solar7']=dict(f=so7)
# ================= 상태변화 5 질량과 부피 : 서늘한 하늘빛 실험실 =================
def s5_room(c='#a9c9ff',f='#e9f1ff'): room(c,f,-4.0,6,(1,.98,.95),520,(.75,.86,1),380,.5,(.9,.95,1))
def pillow(w,h,th,z,m):
    n=30; vs=[];fs=[]
    for sg in(-1,1):
        for j in range(n+1):
            for i in range(n+1): a,b=i/n*2-1,j/n*2-1; q=((1-abs(a)**3.2)*(1-abs(b)**3.2))**.55; vs.append((w/2*a*(1-.05*q),sg*th*q+.03*math.sin(9*a+3*b)*q*(1-min(1,th)),z+h/2+h/2*b*(1-.03*q)))
    m_=(n+1)**2
    for j in range(n):
        for i in range(n): k=j*(n+1)+i; fs+=[(k,k+1,k+n+2,k+n+1),(m_+k,m_+k+n+1,m_+k+n+2,m_+k+1)]
    me=bpy.data.meshes.new('pl'); me.from_pydata(vs,[],fs); me.shade_smooth(); return ob('pl',me,m=m)
def s5_scale(u,ic,z=-3.9,g=0):
    box((5.6,2.6,1.25),(0,0,z+.72),M('#5f7fb8',.35,.1),.2); box((5.2,2.4,.2),(0,0,z+1.52),M('#e9eef5',.25,.7),.08); box((2.9,.1,.86),(0,-1.31,z+.72),M('#08120c',.3),.05); text('61.7 g',.66,(0,-1.4,z+.72),M('#7cf29a',.4,0,2.0+g),.01)
    zz=z+1.64; w=3.2+1.9*u; h=2.5+2.6*u; pillow(w,h,.38+1.0*u,zz,clear((.95,.97,1),.42,.07,(.75,.88,1))); box((w*.62,.16,.22),(0,0,zz+h-.02),M('#ff7a59',.4),.05)
    if ic>.12: 
        c=box((1.25*ic,1.05*ic,1.1*ic),(0,0,zz+.60*ic+.10),M('#f7fbff',.75,0,.25),.10*ic)
    return zz+h
_s5={}
def s5(t):
    if t<s0(2)-.35:
        s5_room(); u=1-math.exp(-2.6*max(0,t-.05)); u=min(1,u*1.02); q=ease(t,s0(1)+.75,s0(1)+1.6); s5_scale(u,1-u*1.0,g=1.2*q*(.5+.5*math.sin(t*9))); 
        cam((0,-17.4+1.7*q,.8-.4*q),(0,0,.2-.35*q),56)
    elif t<s0(4)-.35:                                     # 입자 36개 : 고체 → 기체
        s5_room('#8fb4f2','#dfeaff'); a=s0(3)+1.95; r=.20; sp=.46; L0=[((i-2.5)*sp,-2.35+(j)*sp) for j in range(6) for i in range(6)]; BW,BH=8.0,6.0; zc=.1
        box((8.7,.4,6.7),(0,.6,zc),M('#ffffff',.6),.2); box((8.0,.06,6.0),(0,.37,zc),M('#17325c',.7),.02)
        rel=t-a; 
        if 'P' not in _s5: _s5['P']=discs(36,r,BW,BH,3.3,9,4,pos=[(x,-BH/2+r+.02+(j_*sp)) for (x,_),j_ in zip(L0,[k//6 for k in range(36)])])[0]
        P=_s5['P'][0 if rel<0 else min(len(_s5['P'])-1,int(rel*FPS))]
        for i,p in enumerate(P):
            am=.022*(1-ease(rel,0,.01)); ball((p[0]+am*math.sin(t*31+i*2.1),0,zc+p[1]+am*math.cos(t*27+i*1.3)+(.03 if rel<0 else 0)),r,M('#ff9f43',.35,0,.35))
        w=ease(rel,-.05,.8); x=lerp(1.72,BW/2+.05,w); z1=lerp(zc-BH/2+3.1,zc+BH/2+.05,w); z0_=zc-BH/2-.05; curve([(-x,-.25,z0_),(x,-.25,z0_),(x,-.25,z1),(-x,-.25,z1)],.055,M('#dff0ff',.3,0,.9),True)
        lab('고체' if rel<.15 else '기체',(-2.6,-.5,4.0),.80,M('#1d3f78',.6),False); lab('입자 36개',(1.8,-.5,4.0),.76,M('#c0392b',.6),False)
        view(t-s0(2),s0(4)-s0(2),.3,17.2,.3,.5,h=.4)
    elif t<s0(5)-.35:                                     # 부피는 달라지고 질량은 그대로
        s5_room(); u=t-s0(4)+.35; s5_scale(1,0,g=.8*(.5+.5*math.sin(t*7)) if u>1.9 else 0); q=pop(u,.9); v=pop(u,2.3)
        if q: 
            for s in(-1,1): arrow((s*1.0,-1.6,.35),(s*2.35*q,-1.6,.35),M('#0a5cff',.4,0,.8),.11)
            lab('부피 커짐',(0,-1.8,1.35),.84,M('#ffffff',.5,0,1.2))
        if v: lab('그대로!',(0,-1.8,-1.85),.84*v,M('#ffd60a',.5,0,1.2))
        view(u,s0(5)-s0(4),.15,17.2,.35,.7,h=.6)
    elif t<s0(7)-.4:
        g=t<s0(6)-.2
        if g:                                               # 얼 때 : 대부분 줄고, 물은 커진다 (원본 눈금 물 30→얼음 33칸)
            s5_room('#bfe3ff','#eef7ff'); u=t-s0(5)+.35; a=s0(5)+1.0; b=s0(5)+2.7
            for x,nm,k,tt,c0,c1 in((-2.2,'다른 물질',.90,a,'#ffb14d','#ffd9a0'),(2.2,'물',1.10,b,'#4aa8ff','#e8f6ff')):
                w=ease(t,tt,tt+.8); H=3.6*lerp(1,k,w); zb=-3.3; tube(zb,zb+5.4,1.45,clear((.96,.98,1),.45),x); cyl((x,0,zb-.2),(x,0,zb),1.6,M('#ffffff',.4))
                cyl((x,0,zb+.02),(x,0,zb+H),1.38,M(tuple(lerp(p,q,w) for p,q in zip(hx(c0),hx(c1))),lerp(.12,.55,w),0,.12)); curve([(x+1.5*math.cos(q),1.5*math.sin(q),zb+3.6) for q in np.linspace(0,6.28,50)],.035,M('#ff3b30',.5,0,.9),True)
                lab(nm,(x,-1.7,zb+5.95),.74,M('#1d3f78',.6),False)
                if w>.3: z=zb+3.6; arrow((x,-1.7,z+.0),(x,-1.7,z+(.95 if k>1 else -.95)),M('#0a5cff',.4,0,.8),.12); lab('얼면 커짐' if k>1 else '얼면 줄어듦',(x,-1.75,z+(1.4 if k>1 else -1.45)),.62,M('#ffffff',.5,0,1.1))
            view(u,s0(6)-s0(5),.2,17.2,.35,.6,h=.7)
        else:                                               # 물 : 촘촘 / 얼음 : 빈 곳이 많은 구조 (같은 입자 36개)
            s5_room('#8fb4f2','#dfeaff'); r=.245; Hc=[]; s=.56
            for j in range(6):
                for i in range(6): Hc.append(((i-2.5)*s*1.02+(j%2)*.27-.13,(j-2.5)*s*.92))
            a=.62; hexp=[]
            for q in range(-6,7):
                for p in range(-6,7):
                    X=a*3**.5*(p+q/2); Z=a*1.5*q; hexp+=[(X,Z+a/2),(X+a*3**.5/2,Z+a)]
            hexp=sorted(set((round(x,3),round(z,3)) for x,z in hexp),key=lambda p:max(abs(p[0])*1.0,abs(p[1]-.0)*.62))[:36]
            for x,zc,nm,P,w,h in((-2.35,.2,'물',Hc,3.95,4.0),(2.35,.2,'얼음',hexp,4.3,6.9)):
                box((w+.25,.4,h+.25),(x,.6,zc),M('#ffffff',.6),.15); box((w,.06,h),(x,.37,zc),M('#17325c',.7),.02)
                for i,p in enumerate(P): ph=t*8+i*1.9; ball((x+p[0]+.018*math.sin(ph),0,zc+p[1]+.018*math.cos(ph*.9)),r,M('#7cd0ff' if nm=='얼음' else '#4da3ff',.35,0,.35))
                lab(nm,(x,-.5,zc+h/2+.6),.80,M('#1d3f78',.6),False)
            view(t-s0(6),s0(7)-s0(6),.3,17.2,.25,.5,h=.4)
    else:                                                 # 예고 : 얼음이 녹는데 온도계가 멈춘다
        u=t-s0(7)+.4; s5_room('#ffd2b0','#fff0e4'); k=1-.10*u; zb=-3.4; tube(zb,zb+3.9,2.3,clear((.95,.98,1),.45)); cyl((0,0,zb+.02),(0,0,zb+.5+.35*u),2.2,clear((.70,.88,1),.2,.25,(.25,.6,1))); random.seed(6)
        for i in range(9): x,y=random.uniform(-1.3,1.3),random.uniform(-.9,.9); o=box((1.0*k,1.0*k,1.0*k),(x,y,zb+.6+(i//3)*.85*k),clear((.86,.95,1),.55,.32,(.8,.93,1)),.12); o.rotation_euler=(random.random(),random.random(),random.random()*3)
        x=.75; tube(zb+1.2,zb+7.4,.20,clear((.97,.98,1),.5),x,-1.0); ball((x,-1.0,zb+1.1),.33,M('#ff3b30',.35,0,.5)); cyl((x,-1.0,zb+1.2),(x,-1.0,zb+4.3),.11,M('#ff3b30',.4,0,.7)); [box((.22,.03,.035),(x+.36,-1.05,zb+2.2+i*.38),M('#5b6472',.5),.005) for i in range(13)]
        q=pop(u,1.7)
        if q: text('멈춤?',.95*q,(-1.75,-1.2,2.4),M('#e4413a',.5,0,.5),.04)
        view(u,3.8,.3,17.2,.35,.8,h=.7)
SC['state5']=dict(f=s5)
def _cuts():
    if EP=='force6': return [s0(2)-.2,s0(5)-.25,s0(6)-.25,s0(8)-.35]
    if EP=='gas3': return [s0(2)-.2,s0(4)-.35,s0(7)-.3,s0(8)-.35]
    if EP=='heat3': return [s0(2)-.2,s0(6)-.35,s0(7)-.35]
    if EP=='life2': return [s0(2)-.2,s0(4)-.3,s0(5)-.1,s0(6)-.3,s0(7)-.35]
    if EP=='solar7': return [s0(2)-.2,s0(3)-.25,s0(4)-.25,s0(6)-.3,s0(7)-.35]
    return [s0(2)-.35,s0(4)-.35,s0(5)-.35,s0(6)-.2,s0(7)-.4]
SC[EP]['cuts']=_cuts()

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
_ov={}; BL=1 if EP in('heat3','solar7') else .16; LOGO=ROOT+'brand/'
def overlay(n,w,h):
    if n not in _ov: _ov[n]=fit(px((LOGO if n.startswith('logo') else ROOT+EP+'/text/')+n+'.png'),w,h)
    return _ov[n]
def finish(raw,t,out):
    a=px(raw)[...,:3]; h,w=a.shape[:2]; hi=np.clip((a-.59)*1.5,0,1); q=4; s=hi[:h//q*q,:w//q*q].reshape(h//q,q,w//q,q,3).mean((1,3))
    for r,k in((w*.008,.35),(w*.03,.30),(w*.08,.22)):
        b=blur(s,r/q); yi=np.clip((np.arange(h)+.5)/q-.5,0,h//q-1); xi=np.clip((np.arange(w)+.5)/q-.5,0,w//q-1); y0=yi.astype(int); x0=xi.astype(int); y1=np.minimum(y0+1,h//q-1); x1=np.minimum(x0+1,w//q-1); fy=(yi-y0)[:,None,None]; fx=(xi-x0)[None,:,None]
        a=a+BL*k*((b[y0][:,x0]*(1-fx)+b[y0][:,x1]*fx)*(1-fy)+(b[y1][:,x0]*(1-fx)+b[y1][:,x1]*fx)*fy)
    if BL<1: g=a.mean(2,keepdims=True); a=np.clip(g+(a-g)*1.38,0,1); a=a+(a*a*(3-2*a)-a)*.35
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

def main():
    global SH
    import time
    os.makedirs(OUTD,exist_ok=True); print('장치:',gpu(),flush=True); keep(bpy.data.materials); keep(bpy.data.meshes)
    CUTS.extend(SC[EP]['cuts']+[TEND]); R.image_settings.file_format='PNG'
    fr=[int(x) for x in os.environ['LIST'].split()] if os.environ.get('LIST') else range(F0,min(F1,N-1)+1,STEP)
    for i in fr:
        out=os.path.join(OUTD,'f_%04d.png'%i)
        if os.path.exists(out): continue             # 끊겨도 이어서
        t0=time.time(); t=i/FPS
        if t>=TEND: flat(out+'.tmp.png',TEND,t); os.replace(out+'.tmp.png',out); print('FRAME',i,round(time.time()-t0,1),flush=True); continue
        SH=0 if t<CUTS[0] else -.105
        for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
        fil.clear(); _m.clear(); _s.clear(); [setattr(x,'use_fake_user',False) for x in list(bpy.data.materials)+list(bpy.data.meshes) if x.name not in KEEP]
        bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
        bg=wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(.004,.006,.013,1); bg.inputs[1].default_value=1
        if t>=TEND: ending(t-TEND)
        else: SC[EP]['f'](t)
        raw=os.path.join(OUTD,'raw_%04d.png'%i); R.filepath=raw; bpy.ops.render.render(write_still=True)
        finish(raw,t,out+'.tmp.png'); os.replace(out+'.tmp.png',out); os.remove(raw); print('FRAME',i,round(time.time()-t0,1),flush=True)
KEEP={x.name for x in list(bpy.data.materials)+list(bpy.data.meshes)}
if __name__=='__main__': main()
