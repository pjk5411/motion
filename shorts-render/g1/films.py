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
S.view_settings.exposure=0 if EP in('heat3','solar7','force6','gas3','elec6','state5') else .55
sm=lambda u:(lambda v:v*v*(3-2*v))(max(0,min(1,u)))

import json,numpy as np
TM=json.load(open(ROOT+EP+'/time.json',encoding='utf-8')); SS=TM['S']; CAP=TM['CAP']; TEND=TM['end']; TOTAL=TEND+5.2; N=int(round(TOTAL*FPS)); CUTS=[]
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
TAGS=[]; RINGS=[]; LEAD=[]                        # 설명글자·충돌 고리·지시선 : 3D 뒤에 자막처럼 또렷하게 얹는다
def tag(s,p,size=66,col='#ffffff',al=1.0,sc=1.0):  # p : 가리키는 3D 자리(글자 한가운데), size : 1080 폭 기준 글자 크기
    TAGS.append((s,tuple(p),int(size),col,al,sc))
def lab(s,p,size=.7,m=None,sh=True):               # 예전 방식으로 부른 설명글자도 새 방식으로
    c='#ffffff'
    if m:
        q=m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
        if q[0]>.6 and q[2]<.2: c='#ffd60a' if q[1]>.4 else '#ff6a55'
    tag(s,p,round(size*88/2)*2,c)
def tagfile(s,size,col):
    import hashlib
    d=ROOT+'labels/'; f=d+hashlib.md5(('%s|%d|%s'%(s,size,col)).encode()).hexdigest()[:12]+'.png'
    if not os.path.exists(f):
        os.makedirs(d,exist_ok=True); from PIL import Image,ImageDraw,ImageFont,ImageFilter
        F=ImageFont.truetype(FONT,size); w=int(F.getlength(s))+60; h=int(size*1.25)+44; c=tuple(int(col[i:i+2],16) for i in(1,3,5)); k=max(4,round(size*.085)); im=Image.new('RGBA',(w,h)); d_=ImageDraw.Draw(im); y=h/2
        d_.text((w/2,y+3),s,font=F,anchor='mm',fill=(0,0,0,200),stroke_width=k+2,stroke_fill=(0,0,0,200)); im=im.filter(ImageFilter.GaussianBlur(5)); d_=ImageDraw.Draw(im); d_.text((w/2,y),s,font=F,anchor='mm',fill=(0,0,0,255),stroke_width=k,stroke_fill=(0,0,0,255)); d_.text((w/2,y),s,font=F,anchor='mm',fill=c+(255,)); im.save(f+'.%d.png'%os.getpid()); os.replace(f+'.%d.png'%os.getpid(),f)
    return f
def marks(a):
    from bpy_extras.object_utils import world_to_camera_view as wc
    h,w=a.shape[:2]; q=w/1080; bpy.context.view_layer.update(); P2=lambda p:(lambda v:(v.x*w,v.y*h))(wc(S,S.camera,Vector(p)))
    def put(cx,cy,R_,fn,col):                       # 한 조각만 계산
        x0,x1,y0,y1=max(0,int(cx-R_)),min(w,int(cx+R_)+2),max(0,int(cy-R_)),min(h,int(cy+R_)+2)
        if x1<=x0 or y1<=y0: return
        Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32)+.5; m=np.clip(fn(X,Y),0,1)[...,None]; a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-m)+np.array(col,np.float32)*m
    Y_=(1,.84,.04)
    for p,r,u in RINGS:                              # 수업자료와 같은 노란 고리 : 입자 크기 1.1배 → 3.7배로 퍼지며 사라진다
        cx,cy=P2(p); e=P2((p[0]+r,p[1],p[2])); r_=math.hypot(e[0]-cx,e[1]-cy); rr=r_*(1.1+2.2*u); wd_=max(1.4,r_*.48*(1-.25*u))
        put(cx,cy,r_*3.2,lambda X,Y:.60*(1-u)**1.5*np.exp(-((X-cx)**2+(Y-cy)**2)/(1.25*r_)**2),(1,.93,.55)); put(cx,cy,rr+wd_*2,lambda X,Y:(1-u)**.5*np.clip(wd_/2+.5-np.abs(np.hypot(X-cx,Y-cy)-rr),0,1),Y_)
    for A_,B_,col,al in LEAD:
        x0,y0=P2(A_); x1,y1=P2(B_); L=math.hypot(x1-x0,y1-y0)+1e-6
        def ds(X,Y): z=np.clip(((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/L**2,0,1); return np.hypot(X-x0-z*(x1-x0),Y-y0-z*(y1-y0))
        c_=((x0+x1)/2,(y0+y1)/2); put(*c_,L/2+14*q,lambda X,Y:al*.75*np.clip(5.5*q+.5-ds(X,Y),0,1),(0,0,0)); put(*c_,L/2+14*q,lambda X,Y:al*np.clip(2.6*q+.5-ds(X,Y),0,1),tuple(int(col[i:i+2],16)/255 for i in(1,3,5))); put(x1,y1,12*q,lambda X,Y:al*np.clip(8*q+.5-np.hypot(X-x1,Y-y1),0,1),tuple(int(col[i:i+2],16)/255 for i in(1,3,5)))
    for s_,p,size,col,al,sc in TAGS:
        f=tagfile(s_,size,col); g=_ov.get(f)
        if g is None: g=_ov[f]=px(f)
        g=fit2(g,max(2,int(g.shape[1]*q*sc)),max(2,int(g.shape[0]*q*sc))); cx,cy=P2(p); x0=int(round(min(max(cx-g.shape[1]/2,14*q),w-14*q-g.shape[1]))); y0=int(round(cy-g.shape[0]/2)); gh,gw=g.shape[:2]
        if x0<0 or y0<0 or y0+gh>h or x0+gw>w: continue
        m=g[...,3:]*al; a[y0:y0+gh,x0:x0+gw]=a[y0:y0+gh,x0:x0+gw]*(1-m)+g[...,:3]*m
    return a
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
# ================= 힘 6 부력 (새로) : 노을 지는 항구, 물속 단면 =================
def nodes(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; return m,n,n.nodes['Principled BSDF'],n.nodes.new,n.links.new
def ramp(A,L,fac,stops):
    r=A('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1) if len(c)==3 else c
    L(fac,r.inputs[0]); return r
def T_(key,c1,c2,sc=3,r1=.3,r2=.6,metal=0,bump=.15,det=8,brick=None,stretch=(1,1,1),fine=0):
    k=('T',key)
    if k in _m: return _m[k]
    m,n,b,A,L=nodes(key); tc=A('ShaderNodeTexCoord'); mp=A('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; L(tc.outputs['Object'],mp.inputs[0])
    no=A('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=sc; no.inputs['Detail'].default_value=det; no.inputs['Roughness'].default_value=.62; L(mp.outputs[0],no.inputs['Vector'])
    r=ramp(A,L,no.outputs[0],((.36,hx(c1)),(.66,hx(c2)))); L(r.outputs[0],b.inputs['Base Color'])
    q=A('ShaderNodeMapRange'); q.inputs[1].default_value=.35; q.inputs[2].default_value=.65; q.inputs[3].default_value=r1; q.inputs[4].default_value=r2; L(no.outputs[0],q.inputs[0]); L(q.outputs[0],b.inputs['Roughness'])
    b.inputs['Metallic'].default_value=metal; bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.08; L(no.outputs[0],bp.inputs['Height']); last=bp
    if fine:
        n2=A('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=sc*fine; n2.inputs['Detail'].default_value=4; L(mp.outputs[0],n2.inputs['Vector']); b2=A('ShaderNodeBump'); b2.inputs['Strength'].default_value=bump*.8; b2.inputs['Distance'].default_value=.03; L(n2.outputs[0],b2.inputs['Height']); L(bp.outputs[0],b2.inputs['Normal']); last=b2
    L(last.outputs[0],b.inputs['Normal']); _m[k]=m; return m
def emi(key,build):                                    # 투명 + 빛 (물속 안개, 빛줄기, 수면 아래 배경)
    k=('E',key)
    if k in _m: return _m[k]
    m=bpy.data.materials.new('E'+str(key)); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); o=n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(build(n.nodes.new,n.links.new),o.inputs[0]); _m[k]=m; return m
def zfac(A,L,z0,z1):
    g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); q=A('ShaderNodeMapRange'); q.inputs[1].default_value=z0; q.inputs[2].default_value=z1; L(s.outputs['Z'],q.inputs[0]); return q.outputs[0]
def quad(vs,m,nm='q'):
    me=bpy.data.meshes.new(nm); me.from_pydata(vs,[],[(0,1,2,3)]); uv=me.uv_layers.new()
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=c
    o=ob(nm,me,m=m); o.visible_shadow=False; return o
def grid(x0,x1,ys,nx,fz,m,smooth=True):
    xs=np.linspace(x0,x1,nx); X_,Y_=np.meshgrid(xs,ys); Z_=fz(X_,Y_); vs=np.c_[X_.ravel(),Y_.ravel(),Z_.ravel()]; ny=len(ys)
    i=np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1].ravel(); me=bpy.data.meshes.new('gr'); me.from_pydata(vs.tolist(),[],np.c_[i,i+1,i+nx+1,i+nx].tolist()); me.shade_smooth(); return ob('gr',me,m=m)
def dusk(k=1.0):                                       # 하늘 : 수평선 주황 → 보라 → 남색, 해가 진 자리의 빛
    n=wd.node_tree; bg=n.nodes['Background']
    if not bg.inputs[0].links:
        A=n.nodes.new; L=n.links.new; tc=A('ShaderNodeTexCoord'); tc.name='dk'; s=A('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],s.inputs[0])
        r=ramp(A,L,s.outputs['Z'],((0,(.004,.007,.014)),(.002,(.80,.23,.05)),(.04,(.60,.15,.05)),(.12,(.20,.055,.085)),(.24,(.040,.026,.085)),(.42,(.010,.014,.045)),(.8,(.004,.006,.018))))
        d=A('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; v=Vector((.16,1,.03)).normalized(); d.inputs[1].default_value=v; L(tc.outputs['Generated'],d.inputs[0])
        p=A('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=70; L(d.outputs['Value'],p.inputs[0]); w=A('ShaderNodeMix'); w.data_type='RGBA'; w.blend_type='ADD'; w.inputs[0].default_value=1
        c=A('ShaderNodeMix'); c.data_type='RGBA'; c.inputs[6].default_value=(0,0,0,1); c.inputs[7].default_value=(1.3,.46,.10,1); L(p.outputs[0],c.inputs[0]); L(r.outputs[0],w.inputs[6]); L(c.outputs[2],w.inputs[7]); L(w.outputs[2],bg.inputs[0])
    bg.inputs[1].default_value=k
def winmat(i):                                         # 멀리 보이는 건물 : 칸마다 켜지고 꺼진 창
    k=('win',i)
    if k in _m: return _m[k]
    m,n,b,A,L=nodes('win'); g=A('ShaderNodeNewGeometry'); mp=A('ShaderNodeVectorMath'); mp.operation='MULTIPLY'; mp.inputs[1].default_value=(1.5,0,1.25); L(g.outputs['Position'],mp.inputs[0])
    f=A('ShaderNodeVectorMath'); f.operation='FLOOR'; L(mp.outputs[0],f.inputs[0]); w=A('ShaderNodeTexWhiteNoise'); L(f.outputs[0],w.inputs['Vector']); fr=A('ShaderNodeVectorMath'); fr.operation='FRACTION'; L(mp.outputs[0],fr.inputs[0]); s=A('ShaderNodeSeparateXYZ'); L(fr.outputs[0],s.inputs[0])
    def mth(op,a,c):
        q=A('ShaderNodeMath'); q.operation=op
        for j,x in enumerate((a,c)):
            if isinstance(x,(int,float)): q.inputs[j].default_value=x
            else: L(x,q.inputs[j])
        return q.outputs[0]
    on=mth('GREATER_THAN',w.outputs['Value'],.66); a=mth('MULTIPLY',on,mth('MULTIPLY',mth('GREATER_THAN',s.outputs['X'],.45),mth('GREATER_THAN',s.outputs['Z'],.45)))
    b.inputs['Base Color'].default_value=(.012,.011,.02,1); b.inputs['Roughness'].default_value=.8; b.inputs['Emission Color'].default_value=(1,.55,.2,1); L(mth('MULTIPLY',a,3.2),b.inputs['Emission Strength']); _m[k]=m; return m
def harbour(zs,y=46):                                  # 건너편 부두 : 건물, 컨테이너 크레인, 등대
    random.seed(11); x=-30
    while x<30:
        w=random.uniform(2.2,4.6); h=random.uniform(1.6,5.2)*(1.25 if abs(x)>6 else .55); box((w,2,h),(x+w/2,y+random.uniform(0,4),zs+h/2-.2),winmat(0),.02); x+=w+random.uniform(-.2,.9)
    ir=M('#0d0d16',.7)
    for cx,s in((-9.5,1.0),(-4.6,.8),(11.5,1.1)):
        yy=y-3
        for dx in(-1.1,1.1): curve([(cx+dx*s,yy,zs),(cx+dx*s*.8,yy,zs+6.4*s)],.11*s,ir)
        curve([(cx-3.2*s,yy,zs+5.4*s),(cx+5.4*s,yy,zs+5.4*s)],.13*s,ir); curve([(cx-3.2*s,yy,zs+5.5*s),(cx,yy,zs+8.0*s),(cx+5.4*s,yy,zs+5.5*s)],.05*s,ir); curve([(cx-1*s,yy,zs+2.6*s),(cx+1*s,yy,zs+2.6*s)],.08*s,ir)
        for p in((cx,zs+8.1*s),(cx+5.4*s,zs+5.6*s)): ball((p[0],yy-.2,p[1]),.13,M('#ff2010',.4,0,14))
    for i in range(16): ball((-15+i*2.05+random.uniform(-.4,.4),y-5,zs+.75),.10,M((1,.62,.25),.4,0,20))
def sea(zs,zb,t,W_=13,yf=-2.4,amp=1.0):                # 물 표면 + 앞쪽 단면 + 물속
    wv=lambda x,y:zs+amp*(.040*np.sin(x*1.5+t*2.0+y*.5)+.028*np.sin(x*2.9-t*2.6+y*1.1)+.030*np.sin(y*1.9+t*1.7+x*.4))
    k=('sea',)
    m,n,b,A,L=nodes('sea'); g=A('ShaderNodeNewGeometry'); no=A('ShaderNodeTexNoise'); no.noise_dimensions='4D'; no.inputs['Scale'].default_value=1.5; no.inputs['Detail'].default_value=7; no.inputs['W'].default_value=t*.35; mp=A('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.55,1); L(g.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],no.inputs['Vector'])
    bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.25; L(no.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); b.inputs['Base Color'].default_value=(.004,.022,.035,1); b.inputs['Roughness'].default_value=.07; b.inputs['Specular IOR Level'].default_value=.9
    ys=np.r_[np.linspace(yf,3,44),np.geomspace(3.2,60,50)]; o=grid(-34,34,ys,240,wv,m); o.visible_shadow=False
    # 물속
    def wall(A,L):
        r=ramp(A,L,zfac(A,L,zb-.5,zs),((0,(.002,.010,.024)),(.45,(.004,.050,.085)),(.85,(.012,.17,.23)),(1,(.05,.36,.40)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); e.inputs[1].default_value=1.0; return e.outputs[0]
    quad([(-30,8.6,zb-3),(30,8.6,zb-3),(30,8.6,zs-.1),(-30,8.6,zs-.1)],emi('wall',wall))
    sand=T_('sand','#5d5138','#a08c62',1.6,.8,.95,0,.6,8,fine=9)
    grid(-16,16,np.linspace(yf+.02,9,60),110,lambda x,y:zb+.10*np.sin(x*2.1+y*.9+1.2*np.sin(y*.7))+.07*np.sin(x*.7-y*1.3),sand)
    random.seed(5)
    for i in range(26):
        x=random.uniform(-7,7); y=random.uniform(.8,7); r=random.uniform(.10,.42)
        o=ob('rk',sph(r,T_('rock','#20262b','#4b5558',3,.6,.9,0,.7),(1,.8,random.uniform(.45,.8))),(x,y,zb+.05)); o.rotation_euler=(0,0,random.uniform(0,3))
    def fog(A,L):
        r=ramp(A,L,zfac(A,L,zb-.5,zs),((0,(.002,.018,.034)),(1,(.020,.21,.26)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); mx=A('ShaderNodeMixShader'); mx.inputs[0].default_value=.17; L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    for y in(1.5,2.8,4.2,5.6,7): quad([(-30,y,zb-1),(30,y,zb-1),(30,y,zs-.08),(-30,y,zs-.08)],emi('fog',fog))
    def ray(A,L):                                      # 비스듬한 빛줄기
        u=A('ShaderNodeUVMap'); s=A('ShaderNodeSeparateXYZ'); L(u.outputs[0],s.inputs[0]); r=ramp(A,L,s.outputs['X'],((0,(0,0,0)),(.5,(1,1,1)),(1,(0,0,0)))); r.color_ramp.interpolation='EASE'; q=A('ShaderNodeMath'); q.operation='MULTIPLY'; L(r.outputs[0],q.inputs[0]); p=A('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=1.7; L(s.outputs['Y'],p.inputs[0]); L(p.outputs[0],q.inputs[1])
        e=A('ShaderNodeEmission'); e.inputs[0].default_value=(.42,.85,.80,1); z=A('ShaderNodeMath'); z.operation='MULTIPLY'; z.inputs[1].default_value=.15; L(q.outputs[0],z.inputs[0]); L(z.outputs[0],e.inputs[1]); a=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],a.inputs[0]); L(e.outputs[0],a.inputs[1]); return a.outputs[0]
    random.seed(8)
    for i in range(9):
        x=-6.5+i*1.6+random.uniform(-.5,.5)+.18*math.sin(t*.6+i*2); w=random.uniform(.35,1.0); y=random.uniform(.9,6); quad([(x-2.4-w,y,zb+.2),(x-2.4+w*1.3,y,zb+.2),(x+w*.6,y,zs-.05),(x-w*.6,y,zs-.05)],emi('ray',ray))
    # 앞쪽 단면 : 살짝 비치는 물 + 수면 선
    xs=np.linspace(-W_,W_,160); zt=wv(xs,yf); vs=[(x,yf,zb-12) for x in xs]+[(x,yf,z) for x,z in zip(xs,zt)]; q=len(xs)
    def front(A,L):
        tr=A('ShaderNodeBsdfTransparent'); r=ramp(A,L,zfac(A,L,zb,zs),((0,(.42,.68,.76)),(1,(.80,.95,.96)))); L(r.outputs[0],tr.inputs[0]); return tr.outputs[0]
    me=bpy.data.meshes.new('fr'); me.from_pydata(vs,[],[(i,i+1,q+i+1,q+i) for i in range(q-1)]); o=ob('fr',me,m=emi('front',front)); o.visible_shadow=False
    curve([(x,yf-.01,z-.01) for x,z in zip(xs,zt)],.022,M((.35,.75,.80),.1,0,.55))
    box((60,6,15),(0,yf+3.02,zb-7.72),T_('soil','#17130d','#3a2f1f',1.3,.85,.95,0,.6,9,fine=7),.02)         # 바닥 흙 단면
    area((-3,-3,zs+7),4,420,(.45,.92,1),(0,0,zb),1.4)
    return wv
def tex_hull(zw):                                      # 물 위 남색, 흘수선 흰 띠, 물 아래 붉은 도료
    k=('hull',round(zw,3))
    if k in _m: return _m[k]
    m,n,b,A,L=nodes('hull'); tc=A('ShaderNodeTexCoord'); s=A('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],s.inputs[0]); q=A('ShaderNodeMapRange'); q.inputs[1].default_value=-1; q.inputs[2].default_value=1; L(s.outputs['Z'],q.inputs[0]); u=(zw+1)/2
    r=ramp(A,L,q.outputs[0],((0,(.24,.022,.012)),(u+.015,(.62,.62,.58)),(u+.045,(.018,.045,.085)))); r.color_ramp.interpolation='CONSTANT'
    no=A('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=4; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.7; mp=A('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(2.2,1,.45); L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],no.inputs['Vector'])
    w=A('ShaderNodeMix'); w.data_type='RGBA'; rr=ramp(A,L,no.outputs[0],((.56,(0,0,0)),(.72,(.8,.8,.8)))); L(rr.outputs[0],w.inputs[0]); L(r.outputs[0],w.inputs[6]); w.inputs[7].default_value=(.16,.055,.02,1); L(w.outputs[2],b.inputs['Base Color'])
    b.inputs['Metallic'].default_value=.35; b.inputs['Roughness'].default_value=.38
    br=A('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=2.6; br.inputs['Mortar Size'].default_value=.012; br.inputs['Brick Width'].default_value=.8; br.inputs['Row Height'].default_value=.42; c=A('ShaderNodeCombineXYZ'); L(s.outputs['X'],c.inputs[0]); L(s.outputs['Z'],c.inputs[1]); L(c.outputs[0],br.inputs['Vector'])
    bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.03; bp.invert=True; L(br.outputs['Fac'],bp.inputs['Height']); b2=A('ShaderNodeBump'); b2.inputs['Strength'].default_value=.12; b2.inputs['Distance'].default_value=.05; L(no.outputs[0],b2.inputs['Height']); L(bp.outputs[0],b2.inputs['Normal']); L(b2.outputs[0],b.inputs['Normal']); _m[k]=m; return m
def hullmesh(m,sc=1.0,zmax=9):
    n=64; k=18; vs=[];fs=[]
    for i in range(n+1):
        u=i/n; w=.92*(min(1,(u+.03)/.20)**.5)*(1-max(0,(u-.62)/.38)**2.3)+.015
        for a in range(k+1):
            q=(a/k-.5)*2; s=abs(q); zz=-.78+1.42*(max(0,(s-.52)/.48))**1.15; prof=math.copysign(min(1,(s/.52)**.55 if s<.52 else 1),q); zz=-.78+(1.42*((s-.52)/.48) if s>.52 else .16*(s/.52)**3-.0)
            fl=(zz+.78)/1.42; ww=w*(.80+.20*min(1,fl*1.6)); x=-2.0+4.0*u*(1-.0)+(.42*u**5)*fl-.10*(1-u)**6*(1-fl); shr=.20*max(0,u-.72)/.28*fl
            vs.append((x*sc,prof*ww*sc,min(zmax,zz*sc+shr)))
    for i in range(n):
        for a in range(k): j=i*(k+1)+a; fs.append((j,j+1,j+k+2,j+k+1))
    fs.append(tuple(range(k,-1,-1))); me=bpy.data.meshes.new('h'); me.from_pydata(vs,[],fs); me.shade_smooth(); me.materials.append(m); me.set_sharp_from_angle(angle=.9); return me
def ship(x,z,zw,t,sc=1):                               # 화물선
    e=bpy.data.objects.new('ship',None); S.collection.objects.link(e); e.location=(x,0,z); e.scale=(sc,)*3
    ob('hull',hullmesh(tex_hull(zw)),(0,0,0),parent=e); wh=T_('swh','#b9bdbb','#e3e2dc',5,.35,.55,0,.08); dk=T_('deck','#30201a','#4a2f24',5,.6,.8,0,.2); lit=M((1,.50,.15),.4,0,4); st=M('#aeb6bd',.35,.8)
    box((3.75,1.35,.05),(0,0,.52),dk,.02,e)
    for zz,w,d,h,xo in((.80,.95,1.25,.5,-1.36),(1.24,.80,1.10,.38,-1.38),(1.58,.86,1.42,.30,-1.36)):
        box((w,d,h),(xo,0,zz),wh,.035,e)
        nn=4 if h<.45 else 5
        for i in range(nn): box((.11,.02,.13),(xo-w*.36+i*w*.72/(nn-1),-d/2-.005,zz+.02),lit,.015,e)
        for i in range(5): box((.02,.13,.12),(xo+w/2+.005,-d*.36+i*d*.18,zz+.03),lit,.01,e)
    ob('fn',lathe([(.17,0),(.155,.62),(.12,.62),(.12,.5),(.0001,.5)],T_('fun','#a02c12','#d2461f',5,.35,.55,0,.08)),(-1.62,0,1.72),parent=e); ob('fb',lathe([(.163,.38),(.160,.5)],M('#f1efe8',.4)),(-1.62,0,1.72),parent=e)
    curve([(-1.18,0,1.7),(-1.18,0,2.62)],.022,st,False,e); curve([(-1.18,-.25,2.3),(-1.18,.25,2.3)],.014,st,False,e); q=ball((0,0,0),.045,M((1,.10,.04),.4,0,30)); q.parent=e; q.location=(-1.18,0,2.66)
    cols=('#b5391c','#1f5f8f','#c98a1e','#2d6b52','#8d2f2a','#456d86'); random.seed(3)
    for i in range(4):
        for j in range(3):
            for l in range(2 if i in(0,3) else 3):
                if l==2 and j==0: continue
                c=random.choice(cols); m=T_('ct'+c,c,c,30,.4,.6,.15,.05); bx=box((.56,.36,.29),(-.52+i*.60,-.42+j*.40,.70+l*.30),m,.012,e)
                if j==0:
                    for r in range(9): box((.022,.012,.23),(-.52+i*.60-.23+r*.0575,-.42-.183,.70+l*.30),m,.004,e)
    for sy in(-1,1):
        P=[(-1.95+3.6*i/24,sy*(.70 if i<18 else .70-.55*((i-17)/7)**2),.60+.02*(i>19)*(i-19)) for i in range(25)]
        curve([(a,b,c+.16) for a,b,c in P],.008,st,False,e); curve([(a,b,c+.08) for a,b,c in P],.006,st,False,e)
        for p in P[::2]: curve([p,(p[0],p[1],p[2]+.16)],.007,st,False,e)
    curve([(1.45,0,.6),(1.45,0,1.25)],.03,wh,False,e); ball0=ball((0,0,0),.04,M((1,.8,.5),.4,0,20)); ball0.parent=e; ball0.location=(1.45,0,1.28)
    L=bpy.data.lights.new('wl','POINT'); L.energy=2.2*sc*sc; L.color=(1,.6,.28); L.shadow_soft_size=.2; ob('wl',L,(-.6,-1.1,1.7),parent=e); return e
def ironblock(p,s,r=0,tilt=0):
    m=T_('iron','#7b848c','#a9b1b8',2.2,.20,.42,.9,.07,10,fine=10); e=box((s,s,s),p,m,.055*s); e.rotation_euler=(0,tilt,r); o=ob('ring',lathe([(.13*s,0),(.13*s,.08*s),(.0001,.08*s)],STEEL),(0,0,s/2),parent=e)
    curve([(.13*s*math.cos(a),0,s/2+.17*s+.13*s*math.sin(a)) for a in np.linspace(0,6.28,28)],.032*s,STEEL,True,e); engrave(e,s*.36,lambda a,b:(a,-s*.503,b+s*.22),.9); return e
def bubbles(pts):
    m=clear((.95,1,1),.62,.10,(.6,1,1))
    for p,r in pts: ball(p,r,m)
def garrow(a,b,r=.11): arrow(a,b,M((.9,.03,.015),.45,0,.75,(1,.03,.015)),r)
def duskkey():
    area((9,16,5),7,2300,(1,.42,.14),(0,0,0)); area((-8,-10,7),6,300,(.42,.60,1),(0,0,.5)); area((-6,-9,1),2.5,130,(.6,.9,1),(-2.3,0,-2.8),.9)
def dock(zf,t):                                        # 나무 부두 위 실험대
    dusk(.75); harbour(zf+1.2,40); random.seed(6); me=[boxmesh(1.02,34,.22,.035,2) for _ in range(1)][0]
    ws=[T_('w%d'%i,c,d,1.5,.22,.55,0,.35,9,stretch=(5,.35,1),fine=6) for i,(c,d) in enumerate((('#2a170c','#5d3820'),('#331d10','#6b4327'),('#23130a','#4f2f1b')))]
    for i in range(-9,10):
        o=ob('pl',me.copy(),(i*1.08,-8.3,zf-.11+random.uniform(-.015,.015))); o.data.materials.clear(); o.data.materials.append(ws[i%3]); 
    m,n,b,A,L=nodes('sw'); b.inputs['Base Color'].default_value=(.004,.02,.035,1); b.inputs['Roughness'].default_value=.12; no=A('ShaderNodeTexNoise'); no.noise_dimensions='4D'; no.inputs['W'].default_value=t*.35; no.inputs['Scale'].default_value=.8; no.inputs['Detail'].default_value=6; g=A('ShaderNodeNewGeometry'); L(g.outputs['Position'],no.inputs['Vector']); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.3; L(no.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    quad([(-60,8,zf-1.0),(60,8,zf-1.0),(60,75,zf-1.0),(-60,75,zf-1.0)],m)
    for x in(-6.2,6.2): cyl((x,7.6,zf-2),(x,7.6,zf+1.6),.34,ws[0]); cyl((x,7.6,zf+1.55),(x,7.6,zf+1.75),.40,M('#20242a',.4,.6))
    curve([(-6.2+12.4*i/30,7.6,zf+1.35-.55*math.sin(math.pi*i/30)) for i in range(31)],.07,T_('rope','#6b5232','#a58253',9,.8,.9,0,.5))
def gtank(zs,zb,w,d,t):                                # 유리 수조와 물
    gl=clear((.96,.99,1),.22); H=zs-zb+1.0
    for a in(-1,1): box((.07,d,H),(a*w/2,0,zb+H/2),gl,.01); box((w,.07,H),(0,a*d/2,zb+H/2),gl,.01)
    ed=M((.55,.80,.80),.12,0,.35)
    for a in(-1,1):
        for b in(-1,1): curve([(a*w/2,b*d/2,zb),(a*w/2,b*d/2,zb+H)],.026,ed)
    curve([(-w/2,-d/2,zb+H),(w/2,-d/2,zb+H),(w/2,d/2,zb+H),(-w/2,d/2,zb+H)],.034,ed,True)
    box((w+.25,d+.25,.16),(0,0,zb-.08),M('#15181d',.3,.7),.04)
    ob('wt',boxmesh(w-.16,d-.16,zs-zb-.02,.02),(0,0,(zs+zb)/2),clear((.72,.92,.97),.06,.07,(.06,.42,.52))).visible_shadow=False
    m=clear((.70,.94,.98),.50,.16,(.25,.70,.75)); grid(-w/2+.09,w/2-.09,np.linspace(-d/2+.09,d/2-.09,24),70,lambda x,y:zs+.018*np.sin(x*3+t*3)+.014*np.sin(x*5.1-t*3.7+y*3),m).visible_shadow=False
    curve([(x,-d/2+.02,zs+.018*math.sin(x*3+t*3)) for x in np.linspace(-w/2+.08,w/2-.08,60)],.02,M((.5,.9,.95),.1,0,.9))
def scale_(x,z0,val):                                  # 용수철저울
    bd=T_('body','#8f949a','#d2d6da',9,.22,.38,.85,.06,stretch=(1,1,8)); blk=M('#0c0f13',.35)
    box((1.05,.42,2.75),(x,0,z0+1.45),bd,.13); box((.92,.05,2.35),(x,-.215,z0+1.45),blk,.05); pz=z0+.6+1.8*(1-(val-3.6)/1.8*.9)
    for i in range(21): box((.26 if i%5==0 else .13,.02,.022),(x+.28,-.25,z0+.55+i*.093),M((.9,.92,.95),.4,0,1.1),.004)
    curve([(x-.12+.095*math.cos(k*.55),-.30+.05*math.sin(k*.55),lerp(pz,z0+2.5,k/160)) for k in range(161)],.017,STEEL); box((.70,.05,.06),(x+.02,-.31,pz),M((1,.12,.04),.4,0,5),.015)
    cyl((x,0,z0+2.8),(x,0,z0+3.0),.10,STEEL); curve([(x+.13*math.cos(a),0,z0+3.1+.13*math.sin(a)) for a in np.linspace(0,6.28,24)],.03,STEEL,True); curve([(x,0,z0+3.2),(x,0,z0+11)],.028,M('#b9c0c7',.3,.9))
def f6(t):
    if t<s0(2)-.2:                                        # 쇳덩이와 배
        zs,zb=.45,-3.9; dusk(); harbour(zs); duskkey(); wv=sea(zs,zb,t); d0=.12
        e=ship(1.85,zs+.30+.05*math.sin(t*2.4),-.30,t,1.12); e.rotation_euler=(0,.022*math.sin(t*2),0)
        T1=.85; d0=0; p0=(-2.35,-.3,.83); q=opening(t,(-2.35,-6,2.52),.0128,p0,T1,.62)   # 공이 화살표에서 나와 쇳덩이로
        if q: (x_,y_,z_),r_,sp=q; mu=(t-.50)/.30; morph((x_,y_,z_),(r_,)*3,mu,'#98a1a9',rot=(0,sp*(1-sm(mu)),.45*sm(mu))); puff((x_,y_,z_),r_*1.5,(t-.58)/.35)
        else: u=t-T1; z=max(zb+.66,.83-2.5*u); r=.45+.2*min(1,u/1.4); fin=z<=zb+.67; glowline(ironblock((-2.35,-.3,z),1.25,r,0 if fin else .25*math.sin(r*6)),(.625,)*3,24,z=-.12,r=.020)
        u=t-T1-.02
        if 0<u<.9:
            random.seed(2); P=[]
            for i in range(60):
                a=random.uniform(0,6.28); v=random.uniform(1.2,3.9); q=random.uniform(.4,1.5); zz=zs+v*u-.5*9*u*u
                if zz>zs: P.append(((-2.35+q*math.cos(a)*(u+.3),-.3+q*.6*math.sin(a)*(u+.3),zz),.03+.05*random.random()))
            bubbles(P)
        random.seed(3); P=[]
        for i in range(34):
            a=.92+.05*i; zz=zb+1.2+(t-a)*2.1
            if t>a and zz<zs-.1: P.append(((-2.35+random.uniform(-.55,.55)+.08*math.sin(t*7+i),-.9+random.random()*.7,zz),.03+.075*random.random()**2))
        bubbles(P)
        if t>d0+T1+1.7: 
            u=t-d0-T1-1.7; random.seed(9)                 # 바닥에 이는 모래
            for i in range(14): a=random.uniform(0,6.28); q=.7+.9*(1-math.exp(-2.5*u)); ball((-2.35+q*math.cos(a),-.5+.5*q*math.sin(a),zb+.12+.25*(1-math.exp(-3*u))*random.random()),.05,M('#8d7b55',.9))
        view(t,s0(2),.55,17.3,.5,1.2,h=.9)
    elif t<s0(5)-.25:                                     # 용수철저울 : 5.10 / 4.50 N
        zf=-4.1; zs,zb=-.35,-3.85; dock(zf,t); gtank(zs,zb,6.4,2.8,t)
        a,b,c,d=s0(3)-.35,s0(3)+1.0,s0(4)+.7,s0(4)+1.9
        dn=2.85*ease(t,a,b)+.6*ease(t,c,d); bot=.75-dn; hh=1.6; top=bot+hh; sub=max(0,min(1,(zs-bot)/hh)); val=5.10-.60*sub; x=-1.2
        br=T_('brs','#c99536','#dba847',3,.22,.32,.85,.01); P=[(.0001,0),(.56,0),(.62,.06),(.62,.38),(.585,.41),(.585,.47),(.62,.50),(.62,1.12),(.585,1.15),(.585,1.21),(.62,1.24),(.62,hh-.07),(.55,hh),(.16,hh),(.13,hh+.12),(.0001,hh+.12)]
        mu=(t-s0(2)+.10)/.45
        if mu<1: morph((x,0,bot+.8),(.62+.06*(1-mu),)*2+(.66+.14*mu,),mu,'#cf9f42',.85,.27,True,(0,2.2*(1-sm(mu)),0)); puff((x,-.2,bot+.8),1.0,(mu-.3)/1.1)
        else: o=ob('w',lathe(P,br,64),(x,0,bot)); o.data.set_sharp_from_angle(angle=.6); glowline(o,(.60,.60,1),2,True,z=.81,r=.030); engrave(o,.50,lambda a,b:(.628*math.sin(a/.62),-.628*math.cos(a/.62),b+1.17),.9)
        curve([(x,0,top+.1),(x,0,top+1.5)],.024,M('#c9d0d6',.25,.9)); scale_(x,top+1.35,val)
        box((3.2,.24,1.35),(2.35,-1.4,2.55),M('#0a0d12',.25,.4),.12); on=(.25,1,.45) if sub==0 else (1,.62,.06); curve([(2.35+a_*1.5,-1.53,2.55+b_*.58) for a_,b_ in((-1,-1),(1,-1),(1,1),(-1,1))],.018,M(on,.4,0,1.4),True); text('%.2f N'%(math.floor(val*100+.5)/100),.86,(2.35,-1.54,2.55),M(on,.4,0,3.2),.01)
        if sub>.05: q=2.0*sub; garrow((x+1.15,-1.7,bot+.05),(x+1.15,-1.7,bot+.05+q),.10); lab('부력',(x+2.3,-1.7,bot+q*.6),.78,M('#ffffff',.5,0,1.6))
        for i in range(7): bulb((-6.3+i*2.1,3.2,6.2-.75*math.sin(math.pi*(i+.5)/7)),1,1.15,(math.pi,0,0))
        curve([(-8+16*i/40,3.2,6.55-.85*math.sin(math.pi*min(1,max(0,(i/40*16-1)/14)))) for i in range(41)],.03,M('#0b0c10',.6))
        area((-6,-9,8),4,520,(.62,.74,1),(0,0,-1)); area((6,9,4),5,1100,(1,.45,.16),(0,0,-1)); area((4,-8,2),3,150,(1,.70,.42),(0,0,-1)); area((0,.4,5),1.5,90,(.7,.95,1),(0,0,-3),1.2); area((-4.5,-6,.5),2,170,(1,.86,.62),(x,0,bot+.8),.8); S.collection.objects[-1].visible_glossy=False
        u=sm((t-s0(2))/(s0(5)-s0(2))); cam((-.45+.9*u,-17.3+.7*u,1.55),(0,0,.35),56,.16)
    elif t<s0(6)-.25:                                     # 가라앉은 쇳덩이에도 부력
        u=t-s0(5)+.25; zs,zb=3.1,-2.4; dusk(); harbour(zs); duskkey(); sea(zs,zb,t); cz=zb+1.0; glowline(ironblock((0,-.4,cz),2.0,.0),(1,1,1),24,z=-.55,r=.030); a=pop(u,.5); b=ease(u,1.9,2.4); y=-2.7
        area((-4,-6,3),3,260,(.55,.90,1),(0,0,cz)); random.seed(4); bubbles([((random.uniform(-1,1)+.06*math.sin(t*5+i),-1.5,cz+.9+((t*1.3+i*.37)%4.2)),.03+.06*random.random()**2) for i in range(12) if cz+.9+((t*1.3+i*.37)%4.2)<zs-.1])
        if a: garrow((-.72,y,cz),(-.72,y,cz+1.05*a)); lab('부력',(-1.75,y,cz+.95),.80,M('#ffffff',.5,0,1.6))
        if b: garrow((.72,y,cz),(.72,y,cz-2.35*b)); lab('중력',(1.75,y,cz-.9),.80,M('#ffffff',.5,0,1.6))
        view(u,s0(6)-s0(5),-1.0,15.5,.5,.8,h=.7)
    elif t<s0(8)-.35:                                     # 배 : 잠긴 부피가 커서 부력 = 중력
        u=t-s0(6)+.25; zs,zb=.35,-4.0; dusk(); harbour(zs); duskkey(); sea(zs,zb,t); bob=.05*math.sin(t*2.4)*max(0,1-u/6); sc=1.72; z0=zs+.30*sc/1.12*.95+bob; zw=(zs-z0)/sc
        mu=ease(u,.10,.45); e=ship(-.15,z0,-.29,t,sc); e.scale=(sc*(.25+.75*mu)*(1+.06*math.sin(math.pi*mu)),sc*(.45+.55*mu),sc*(.45+.55*mu)) if mu>.35 else (1e-4,)*3
        if mu<=.35: k_=1+.9*mu; glowline(ironblock((-.15,-.4,zs+.2),1.7*k_,0),(.85*k_,)*3,24,z=-.1,r=.03)
        puff((-.15,-1.2,zs+.3),2.0,(u-.16)/.55); curve([(-1.93+3.9*i/40,-.945*(min(1,(i/40+.03)/.20)**.5)*(1-max(0,(i/40-.62)/.38)**2.3)-.012,.44+.20*max(0,i/40-.72)/.28) for i in range(39)],.014,M((1,.62,.32),.4,0,4.2),False,e); g=pop(u,.95)
        if g:
            def gw(A,L):
                e=A('ShaderNodeEmission'); e.inputs[0].default_value=(.06,.55,1,1); e.inputs[1].default_value=1.1; lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.4; q=A('ShaderNodeMapRange'); q.inputs[3].default_value=.30+.08*math.sin(t*5); q.inputs[4].default_value=.95; L(lw.outputs['Facing'],q.inputs[0]); mx=A('ShaderNodeMixShader'); L(q.outputs[0],mx.inputs[0]); L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
            o=ob('sub',hullmesh(emi('gw',gw),1.035,zw),(-.15,0,z0)); o.scale=(sc,)*3; o.visible_shadow=False; lab('잠긴 부피',(-.1,-2.6,zs-.95),.78,M('#ffffff',.5,0,1.8))
        v=ease(u,2.3,3.1); y=-2.7
        if v: garrow((-3.55,y,zs-.4),(-3.55,y,zs-.4-2.1*v),.12); garrow((3.45,y,zs-2.5),(3.45,y,zs-2.5+2.1*v),.12); lab('중력',(-3.1,y,zs-2.95),.74,M('#ffffff',.5,0,1.6)); lab('부력',(3.1,y,zs-2.95),.74,M('#ffffff',.5,0,1.6))
        view(u,s0(8)-s0(6),.4,17.3,.5,.9,h=.9)
    else: f6_ball(t)
def grass(x0,x1,y0,y1,z,n,seed=1):                     # 잔디 : 잎 하나하나
    rg=np.random.default_rng(seed); x=rg.uniform(x0,x1,n); y=y0+(y1-y0)*rg.random(n)**1.35; h=rg.uniform(.10,.24,n); a=rg.uniform(0,6.28,n); w=.014+.010*(y-y0)/(y1-y0); lx=rg.normal(0,.07,n); ly=rg.normal(0,.07,n)
    c,s=np.cos(a)*w,np.sin(a)*w; V=np.empty((n*3,3)); V[0::3]=np.c_[x-c,y-s,np.full(n,z)]; V[1::3]=np.c_[x+c,y+s,np.full(n,z)]; V[2::3]=np.c_[x+lx,y+ly,z+h]
    me=bpy.data.meshes.new('gs'); me.vertices.add(n*3); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(n*3); me.loops.foreach_set('vertex_index',np.arange(n*3)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,n*3,3)); me.polygons.foreach_set('loop_total',np.full(n,3)); me.update()
    m,nn,b,A,L=nodes('blade'); g=A('ShaderNodeNewGeometry'); s_=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s_.inputs[0]); q=A('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=1/3.2; L(s_.outputs['X'],q.inputs[0]); f=A('ShaderNodeMath'); f.operation='FRACT'; L(q.outputs[0],f.inputs[0]); t=A('ShaderNodeMath'); t.operation='GREATER_THAN'; t.inputs[1].default_value=.5; L(f.outputs[0],t.inputs[0])
    mx=A('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(.045,.20,.030,1); mx.inputs[7].default_value=(.10,.33,.045,1); L(t.outputs[0],mx.inputs[0]); L(mx.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.55; return ob('gs',me,m=m)
def f6_ball(t):
    u=t-s0(8)+.35; zf=-3.0; bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.006,.010,.024,1); bg.inputs[1].default_value=1
    box((70,60,.3),(0,14,zf-.15),T_('soil2','#0b1a0a','#16300f',2,.8,.95,0,.4),.02); grass(-10,10,-12.5,21,zf,190000)
    # 관중석과 조명탑
    for i in range(7): box((70,1.6,1.0),(0,24+i*1.6,zf+.6+i*.95),M('#0c121f',.7),.03)
    rg=random.Random(3)
    for i in range(210): ball((rg.uniform(-17,17),23.3+(k:=rg.randrange(7))*1.6,zf+1.35+k*.95),.10,M(rg.choice(((1,.75,.45),(.5,.7,1),(1,.9,.8),(1,.4,.3))),.5,0,rg.choice((.5,1.2,3))))
    for x in(-10.5,10.5):
        cyl((x,30,zf),(x,30,9.2),.18,M('#20283a',.4,.7)); box((4.4,.3,2.5),(x,29.8,10),M('#10151f',.5),.05)
        for i in range(5):
            for j in range(3): ball((x-1.6+i*.8,29.5,9.2+j*.8),.27,M((.85,.93,1),.4,0,26))
        area((x*1.1,24,12),4,4600,(.80,.90,1),(0,0,zf),1.6)
    area((-5,-9,7),4,950,(.78,.88,1),(0,0,zf)); area((6,-6,3),2.5,90,(1,.72,.45),(0,0,zf))
    X=-3.3+1.45*min(u,2.9); r=.85; jball((X,0,zf+r+.10),r,(X+3.3)/r-.5,0,.95)
    s=ease(u,1.7,2.9)*.5; hx_=.95; y=-4.2+1.5*s
    box((.62,1.35,.62),(hx_,y,zf+.95),T_('rub','#121417','#24282d',14,.45,.6,0,.12),.12); 
    for a in(-.46,.46): box((.65,.07,.65),(hx_,y+a,zf+.95),M('#c8502a',.4),.03)
    cyl((hx_,y-.1,zf+1.1),(hx_+1.3,y-3.0,zf+3.2),.105,T_('hw','#6b3f1c','#a96c35',2.5,.3,.5,0,.2,9,stretch=(6,1,1)))
    cam((0,-15.5+.5*sm(u/3),2.2),(0,0,-1.5),56,.20)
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
def g3_lab(zf=-3.95,dim=1.0):                      # 밤의 과학실
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.010,.016,.034,1); bg.inputs[1].default_value=.7
    box((40,13,.5),(0,2.2,zf-.25),T_('rz','#07090d','#12171f',2.2,.12,.30,.1,.05),.05)
    curve([(-20,-4.3,zf-.06),(20,-4.3,zf-.06)],.035,M('#c98a45',.3,.9)); box((40,.4,12),(0,-4.0,zf-6.6),T_('wd','#1a0f08','#3a2212',1.5,.3,.6,0,.3,9,stretch=(1,1,.3),fine=5),.03)
    box((60,.3,34),(0,12.0,4),T_('wl','#10192a','#1b2740',.8,.6,.85,0,.10),.01)
    wx=-4.7; box((6.6,.3,8.2),(wx,11.8,4.3),M('#05070c',.5),.05)                # 창밖 : 달과 도시 불빛
    def sky(A,L): r=ramp(A,L,zfac(A,L,.2,8.4),((0,(.16,.20,.42)),(.45,(.030,.055,.17)),(1,(.006,.012,.05)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=1.5; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(wx-3.1,11.6,.4),(wx+3.1,11.6,.4),(wx+3.1,11.6,8.2),(wx-3.1,11.6,8.2)],emi('g3sky',sky)); rg=random.Random(5)
    ball((wx+1.2,11.4,6.6),.62,M((1,.96,.84),.5,0,5))
    for i in range(60): ball((wx+rg.uniform(-2.9,2.9),11.4,.6+2.0*rg.random()**2),.055,M(rg.choice(((1,.66,.30),(1,.85,.6),(.5,.75,1))),.5,0,rg.choice((3,6,10))))
    for x in(-1,1): box((.16,.25,8.0),(wx+x*3.2,11.3,4.3),M('#2a3344',.5),.03)
    box((.12,.2,7.8),(wx,11.3,4.3),M('#2a3344',.5),.02); box((6.5,.2,.12),(wx,11.3,4.0),M('#2a3344',.5),.02)
    for k,z in enumerate((1.6,4.9)):                                             # 선반과 빛나는 플라스크
        box((8.6,1.4,.16),(5.2,10.6,z),T_('sh','#2b190d','#54331a',2,.3,.6,0,.2,9,stretch=(.4,3,1)),.03)
        curve([(1.1,10.0,z-.12),(9.4,10.0,z-.12)],.035,M((1,.55,.2),.4,0,5))
        for i,c in enumerate(((.05,.75,.95),(1,.35,.06),(.25,.95,.35),(.65,.25,1),(1,.72,.10))[k:] ):
            x=2.0+i*1.55+.4*k; r=.46+.10*((i+k)%2); ob('fl',lathe([(.0001,0),(r,.05),(r*.98,.35),(.16,1.05),(.15,1.55),(.20,1.60)],clear((.9,.96,1),.35),40),(x,10.4,z+.09)); ob('lq',lathe([(.0001,.06),(r*.92,.08),(r*.90,.34),(r*.58,.62),(.0001,.62)],M(c,.25,0,1.5),40),(x,10.4,z+.09))
    area((-5,-8,7),4,1250*dim,(.66,.79,1),(0,0,-1)); area((6.5,5,5),3,1300*dim,(1,.56,.24),(0,0,-1)); area((-3.4,-2.5,1.5),2.2,170*dim,(.70,.88,1),(.3,0,-1)); S.collection.objects[-1].visible_glossy=True; area((0,-9,-7),4,240*dim,(1,.72,.45),(0,-4,-6)); area((3.5,-7,3),2,260*dim,(1,.78,.55),(0,0,-.5)); S.collection.objects[-1].visible_glossy=False
G3H=.165
def g3_iron(p,line=False,u=1,rot=(0,0,0)):         # 쇠추 (줄이 있으면 PARKTICLE)
    if not line: cyl((p[0],p[1],p[2]-.36),(p[0],p[1],p[2]+.36),.80,T_('ir3','#7d868f','#b9c1c9',3,.30,.5,.45,.08)); return
    m=max(0,min(1,u)); e=morph(p,(.62+.18*m,.62+.18*m,.62-.26*m),u,'#b4bcc4',.45,.36,True,rot)
    if u>=1: engrave(e,.60,lambda a,b:(.806*math.sin(a/.8),-.806*math.cos(a/.8),b),1)
def g3_cy(x,V,t,glow=0,zb=-3.3,r=1.30):            # 유리 실린더, 갇힌 공기, 피스톤
    H=V*G3H; g=clear((.96,.99,1),.28); br=T_('br3','#b9853a','#e0b05a',3,.18,.34,.95,.02); tube(zb,zb+4.35,r,g,x)
    for z in(zb+4.35,): curve([(x+r*math.cos(a),r*math.sin(a),z) for a in np.linspace(0,6.2832,60)],.05,M((.55,.80,.92),.15,0,.5),True)
    ob('bs',lathe([(.0001,-.62),(r+.45,-.62),(r+.45,-.50),(r+.12,-.30),(r+.12,.06),(r+.02,.06),(r+.02,0),(.0001,0)],br,64),(x,0,zb))
    o=ob('air',lathe([(.0001,.02),(r-.06,.02),(r-.06,H-.02),(.0001,H-.02)],clear((.95,.985,1),.02,.018+.10*glow,(.25,.65,1)),64),(x,0,zb)); o.visible_shadow=False
    st=T_('st3','#98a1ab','#d2d9e0',5,.18,.32,.60,.03); cyl((x,0,zb+H),(x,0,zb+H+.13),r-.02,M('#111317',.6)); cyl((x,0,zb+H+.13),(x,0,zb+H+.36),r-.05,st); cyl((x,0,zb+H+.36),(x,0,zb+H+1.05),.17,st); cyl((x,0,zb+H+1.05),(x,0,zb+H+1.22),1.02,st)
    for i in range(0,25):                                                         # 눈금
        z=zb+i*G3H; L_=.34 if i%5==0 else .17; a0=-math.pi/2-.62; curve([(x+(r+.012)*math.cos(a0+q*L_),(r+.012)*math.sin(a0+q*L_),z) for q in(0,.5,1)],.011 if i%5 else .017,M((.85,.95,1),.5,0,1.1))
    return zb+H+1.22
def g3_panel(x,y,z,w,h,c,k=1.2):
    box((w,.24,h),(x,y,z),M('#0a0d12',.25,.4),.12); curve([(x+a*(w/2-.10),y-.13,z+b*(h/2-.10)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],.018,M(c,.4,0,k),True)
def g3(t):
    if t<s0(2)-.2:                                        # 공이 화살표에서 나와 쇠추로 변해 피스톤 위에 툭
        g3_lab(); T1=.85; V=g3_V(t,T1,20,10); top=g3_cy(.55,V,t,math.exp(-max(0,t-T1)*2)*(t>T1)); p0=(.55,0,-3.3+20*G3H+1.22+.36)
        q=opening(t,(-2.35,-6,2.40),.0128,p0,T1,.62)
        if q: p,r_,sp=q; mu=(t-.50)/.32; (g3_iron(p,True,mu,(0,sp*(1-sm(mu)),0)) if mu>0 else morph(p,(r_,)*3,0,'#8d969e',cyl_=True,rot=(0,sp,0))); puff(p,.95,(t-.58)/.35)
        else: g3_iron((.55,0,top+.36),True,1)
        q=ease(t,s0(1)+.75,s0(1)+1.5)
        if q:
            u=.5+.5*math.sin(t*9); curve([(.55+1.62*math.cos(a),-1.62*math.sin(a) if False else -.05+1.62*math.sin(a),-3.36) for a in np.linspace(0,6.28,60)],.055,M((1,.10,.05),.4,0,1.5+2*u),True); k_=pop(t,s0(1)+1.05); LEAD.append(((-2.05,-1.6,-1.35),(-.62,-1.6,-3.30),'#ffd60a',min(1,k_))); tag('막힌 입구',(-2.25,-1.6,-1.0),76,'#ffd60a',min(1,k_),max(.05,k_))
        cam((.10*math.sin(t*.5),-17.3+3.0*q,.9-.3*q),(.25*q,0,.05-1.0*q),56,.30)
    elif t<s0(4)-.35:                                     # 압력 1 → 2 → 3 기압
        g3_lab(); a=s0(2)+1.0; b=s0(3)+.35; k=(t>=a)+(t>=b); V=g3_V(t,a,20,10) if t<b else g3_V(t,b,10,20/3); x=-1.75; top=g3_cy(x,V,t,math.exp(-(t-(b if t>=b else a))*2)*(k>0))
        for i in range(2):
            tt=(a,b)[i]; u=tt-t
            if u<=0: g3_iron((x,0,top+.36+i*.72),i==0)
            elif u<.5: g3_iron((x,0,top+.36+i*.72+3.0*(1-(1-u/.5)**2)),i==0)
        n=1+k; Vs=['20','10','6.7'][k]; f=1+1.6*math.exp(-5*(t-(b if t>=b else a)))*(k>0)
        for z,h,v,w,c in((1.75,'압력','%d'%n,'기압',(1,.30,.12)),(-1.15,'부피',Vs,'mL',(.12,.62,1))):
            g3_panel(2.15,-1.0,z,3.3,2.45,c); tag(h,(2.15,-1.14,z+.62),62); tag(v+' '+w if h=='부피' else v+w,(2.15,-1.14,z-.34),96,('#ff7a5c','#5cc8ff')[h=='부피'],1,1+.16*math.exp(-5*(t-(b if t>=b else a)))*(k>0))
        u=sm((t-s0(2))/(s0(4)-s0(2))); cam((-.4+.8*u,-17.3+.7*u,1.0),(0,0,.0),56,.30)
    elif t<s0(7)-.3:                                      # 속을 들여다보면 : 12개 중 하나가 PARKTICLE
        g3_lab(-4.6,.45); tt=t-s0(4)+.35
        if 'L' not in _g3: _g3['L']=discs(12,.17,3.5,5.2,2.6,14,G3SEED[0]); _g3['R']=discs(12,.17,3.5,2.6,2.6,14,G3SEED[1])
        f=int(round(tt*FPS)); c0=int(round((s0(5)-s0(4)+.35)*FPS)); zb=-3.05; fr=clear((.93,.98,1),.34); st=T_('st3','#98a1ab','#d2d9e0',5,.18,.32,.60,.03)
        for x,k,h,nm in((-2.15,'L',5.2,'처음'),(2.15,'R',2.6,'부피 절반')):
            P,Hh=_g3[k]; P=P[f]; cnt,last,hp=Hh[f]; box((3.62,.05,h+.05),(x,.42,zb+h/2),M('#06121f',.35,.2),.01)
            for a in(-1,1): box((.10,.9,h+.1),(x+a*1.81,0,zb+h/2),fr,.02); curve([(x+a*1.81,-.44,zb),(x+a*1.81,-.44,zb+h)],.028,M((.30,.75,1),.2,0,1.1))
            box((3.9,1.05,.22),(x,0,zb-.13),T_('br3','#b9853a','#e0b05a',3,.18,.34,.95,.02),.04); box((3.5,.9,.24),(x,0,zb+h+.13),st,.04); cyl((x,0,zb+h+.25),(x,0,zb+h+.85),.15,st)
            for i in range(12):
                p=(x+P[i][0],0,zb+h/2+P[i][1]); dt=f/FPS-last[i]
                if i==4: jball(p,.17,tt*2.5,0); L=bpy.data.lights.new('pl','POINT'); L.energy=5; L.color=(1,.4,.1); ob('pl',L,(p[0],-.7,p[2]))
                else: ball(p,.17,M('#3f9dff',.25,0,.55))
                if 0<=dt<.30: RINGS.append(((x+hp[i][0],-.1,zb+h/2+hp[i][1]),.17,dt/.30))
            tag(nm,(x,-.75,zb-.72),62)
            if f>=c0: tag('충돌 %d번'%(cnt-Hh[c0][0]),(x,-.5,zb+h+1.30),72,'#ffd60a')
        q=pop(t,s0(6)+.1)
        if q: garrow((2.15,-.9,zb+.45),(2.15,-.9,zb+.45+1.9*q),.13); garrow((-2.15,-.9,zb+3.75),(-2.15,-.9,zb+3.75+.95*q),.13)
        area((-2,-7,3),4,150,(.7,.85,1),(0,0,-1)); u=sm(tt/(s0(7)-s0(4))); cam((-.3+.6*u,-17.2+.5*u,.9),(0,0,-.15),56,.45)
    elif t<s0(8)-.35:                                     # 반비례 그래프 : 공이 곡선을 타고 내려간다
        u=t-s0(7)+.3; g3_lab(-4.9,.4); O=(-3.0,-2.75); sx,sz=1.55,.27; F=lambda p,v:(O[0]+p*sx,-.2,O[1]+v*sz); wh=M('#e6f0ff',.5,0,1.1); box((8.3,.16,7.9),(.15,.25,.35),M('#050a13',.22,.3),.12); gr=M((.10,.30,.55),.5,0,.35)
        for i in range(1,5): curve([F(i,0),F(i,21)],.010,gr); curve([F(0,i*5),F(4.3,i*5)],.010,gr)
        arrow(F(0,0),(4.0,-.2,O[1]),wh,.035); arrow(F(0,0),(O[0],-.2,3.65),wh,.035); tag('압력 (기압)',(2.55,-.2,O[1]-1.02),52); tag('부피 (mL)',(O[0]+1.35,-.2,3.80),52)
        e=1+3.0*ease(u,.5,2.4); c=(.10,.55,1)
        if e>1.01: curve([F(p,20/p) for p in np.linspace(1,e,70)],.055,M(c,.4,0,2.2))
        for i,(p,v,l) in enumerate(((1,20,'20'),(2,10,'10'),(3,20/3,'6.7'),(4,5,'5'))):
            tag(str(p),(O[0]+p*sx,-.2,O[1]-.40),50); curve([F(p,0),F(p,v)],.012,M((1,.5,.2),.5,0,.8*(e>=p-.01))) if e>=p-.01 else None
            if e>=p-.01: a_,b_,z=F(p,v); ball((a_,b_-.05,z),.11,M('#ffd60a',.4,0,2.2)); tag(l,(a_+(.62 if i<3 else .15),b_,z+(.50 if i<3 else 1.0)),60,'#ffd60a')
        x_,y_,z_=F(e,20/e); d=math.hypot(1*sx,20/e**2*sz); jball((x_+.30*20/e**2*sz/d,y_-.15,z_+.30*sx/d),.27,(e-1)*6,0); L=bpy.data.lights.new('pl','POINT'); L.energy=22; L.color=(1,.4,.1); ob('pl',L,(x_,-1.3,z_+.3))
        k=sm(u/(s0(8)-s0(7))); cam((-.35+.7*k,-17.3+.5*k,.8),(0,0,-.1),56,.45)
    else: g3_bag(t)
def g3_bag(t):                                     # 예고 : 새벽 산길, 공을 따라 오르는 과자 봉지
    u=t-s0(8)+.35; up=ease(u,.7,2.6); dusk(.8); zf=-3.7
    rk=T_('rk','#1d2433','#4a5468',.7,.7,.95,0,.9,10,fine=5); sn=T_('snw','#aebfe0','#eef4ff',1.4,.5,.8,0,.35)
    for i,(x,y,h,w) in enumerate(((5.6,17,11.5,8.5),(-7.0,20,9.0,8.0),(0,30,8.0,10))):
        def H(X_,Y_,x=x,y=y,h=h,w=w,i=i):
            a=np.arctan2(Y_-y,X_-x); d=np.hypot(X_-x,Y_-y)/w; return zf-1.2+h*np.maximum(0,1-d)**1.25*(1+.10*np.sin(a*5+i)+.07*np.sin(a*11+2*i+d*9))+.35*np.sin(X_*1.3+i)*np.sin(Y_*1.7)*np.minimum(1,d*2)*(d<1)
        o=grid(x-w,x+w,np.linspace(y-w,y+w,110),110,H,rk); me=o.data; me.materials.append(sn)
        for p in me.polygons: p.material_index=1 if p.center.z>zf-1.2+h*.50+.5*math.sin(p.center.x*2.3) and p.normal.z>.42 else 0
    grid(-14,14,np.linspace(-15.5,14,130),110,lambda X_,Y_:zf+.10*np.sin(X_*1.1+.4)*np.cos(Y_*.9)+.045*np.sin(X_*3.1+Y_*2.3)+.06*np.maximum(0,X_),T_('pth','#2b2620','#5a4c3c',2.2,.8,.95,0,.8,9,fine=6)); random.seed(8)
    for i in range(46): x=random.uniform(-6.5,6.5); y=random.uniform(-4.5,7); r=random.uniform(.05,.26); ball((x,y,zf+.06*max(0,x)+r*.3),r,rk,(1,.8,.7))
    rg=random.Random(21); [ball((x,y,zf+.06*max(0,x)+r*.3),r,rk,(1,.8,.7)) for x,y,r in((rg.uniform(-4.5,4.5),rg.uniform(-10.5,-4.5),rg.uniform(.04,.17)) for _ in range(26))]
    duskkey(); area((-5,-8,6),4,560,(.70,.80,1),(0,0,-1)); area((6,6,5),3,800,(1,.5,.2),(0,0,-1))
    e=bpy.data.objects.new('b',None); S.collection.objects.link(e); e.location=(.75,0,-.75+.55*up); e.rotation_euler=(0,.07*math.sin(u*5),.0); th=.50+.85*ease(u,1.2,2.8); n=44; vs=[];fs=[]
    for j in range(n+1):
        for i in range(n+1): a,b=i/n*2-1,j/n*2-1; q=((1-a**4)*(1-b**4))**.5; cr=.05*(1.6-th)*math.sin(a*9+b*5)*math.sin(b*8-a*3)*q; vs.append((1.75*a*(1-.05*q),0,2.30*b*(1-.04*q),q*th+cr))
    W_=[(x,-q,z) for x,_,z,q in vs]+[(x,q,z) for x,_,z,q in vs]; m=(n+1)**2
    for j in range(n):
        for i in range(n): k=j*(n+1)+i; fs+=[(k,k+1,k+n+2,k+n+1),(m+k,m+k+n+1,m+k+n+2,m+k+1)]
    me=bpy.data.meshes.new('bag'); me.from_pydata(W_,[],fs); me.shade_smooth(); ob('bag',me,m=T_('foil','#c02a0c','#f0501c',2,.20,.34,.75,.05),parent=e)
    for a in(-1,1): box((3.45,.05,.22),(0,0,a*2.22),M('#d8dde4',.25,.9),.02,e)
    o=text('과자',1.10,(0,-th-.06,.35),M('#ffe066',.4,0,1.2),.03); o.parent=e
    X=-3.1+1.15*min(u,2.4)*.9; r=.62; jball((X,-1.6,zf+r+.05),r,(X+3.1)/r,0); L=bpy.data.lights.new('pl','POINT'); L.energy=40; L.color=(1,.4,.1); ob('pl',L,(X,-2.9,zf+1.3))
    cam((-.2+.4*sm(u/3),-17.2+.6*sm(u/3),.9),(0,0,-.1),56,.25)
SC['gas3']=dict(f=g3); G3SEED=(5,5)
# ================= 열 3 전도 : 눈 내린 밤 캠핑 =================
def heatcol(u):
    K=((0,(.05,.16,.50)),(.35,(.45,.10,.45)),(.65,(.95,.20,.05)),(1,(1,.72,.16))); u=max(0,min(1,u))
    for (a,c),(b,d) in zip(K,K[1:]):
        if u<=b: v=(u-a)/(b-a); return tuple(round(x+(y-x)*v,2) for x,y in zip(c,d))
    return K[-1][1]
def rod(a,b,r,f,n=36,base=(.32,.35,.40)):          # 달궈지는 쇠막대 : 차가운 곳은 쇠빛, 뜨거운 곳은 붉게 빛남
    a,b=Vector(a),Vector(b)
    for i in range(n):
        u=max(0,min(1,f((i+.5)/n))); q=sm(u*1.6); c=tuple(round(x+(y-x)*q,2) for x,y in zip(base,(1,.22+.45*u*u,.03+.20*u**3))); cyl(a+(b-a)*(i/n),a+(b-a)*((i+1)/n+.002),r,M(c,.32,round(.9*(1-q),1),round(3.2*max(0,u-.12)**1.4,1),(1,.20+.40*u*u,.02)),n=28)
def flame(x,y,z,w,h,t,sd=0):                       # 불꽃 : 위로 흐르는 무늬로 만든 진짜 같은 불
    def f(A,L):
        uv=A('ShaderNodeUVMap'); sp=A('ShaderNodeSeparateXYZ'); L(uv.outputs[0],sp.inputs[0])
        def ma(op,a,b=None):
            q=A('ShaderNodeMath'); q.operation=op
            for i,v in enumerate((a,b)):
                if v is None: continue
                if isinstance(v,(int,float)): q.inputs[i].default_value=v
                else: L(v,q.inputs[i])
            return q.outputs[0]
        U,V=sp.outputs[0],sp.outputs[1]; cb=A('ShaderNodeCombineXYZ'); L(ma('MULTIPLY',U,2.4),cb.inputs[0]); L(ma('SUBTRACT',ma('MULTIPLY',V,2.0),t*2.3),cb.inputs[1]); cb.inputs[2].default_value=sd*7.3+t*.5
        no=A('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.0; no.inputs['Detail'].default_value=5; no.inputs['Distortion'].default_value=.7; L(cb.outputs[0],no.inputs['Vector']); n=ma('SUBTRACT',no.outputs[0],.5)
        x_=ma('ABSOLUTE',ma('ADD',ma('MULTIPLY',ma('SUBTRACT',U,.5),2),ma('MULTIPLY',ma('MULTIPLY',n,V),1.5))); wd_=ma('MULTIPLY',ma('POWER',ma('SUBTRACT',1,V),.75),ma('MINIMUM',1,ma('ADD',.55,ma('MULTIPLY',V,3))))
        d=ma('ADD',ma('SUBTRACT',wd_,x_),ma('MULTIPLY',n,.9)); r=ramp(A,L,d,((.02,(0,0,0)),(.16,(.75,.05,.004)),(.42,(1,.24,.02)),(.75,(1,.58,.10)),(1,(1,.86,.45)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=3.4; L(r.outputs[0],e.inputs[0]); a=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],a.inputs[0]); L(e.outputs[0],a.inputs[1]); return a.outputs[0]
    quad([(x-w,y,z),(x+w,y,z),(x+w,y,z+h),(x-w,y,z+h)],emi(('fl',x,y,sd),f))
def h3_fire(x,z,t,s=1,y=0):
    bk=T_('bark','#1a100a','#4a2c18',4,.7,.95,0,.9,9,stretch=(1,1,1),fine=4); random.seed(2)
    for i in range(6):
        a=i*1.05+.3; p=Vector((math.cos(a)*1.05*s,math.sin(a)*.95*s,0)); cyl(Vector((x,y,z+.72*s))-p*.10,Vector((x,y,z+.10*s))+p,.145*s,bk)
    for i in range(26): a=random.uniform(0,6.28); q=random.random()**.6*.62*s; ball((x+q*math.cos(a),y+q*math.sin(a),z+.10*s),.09*s,M(random.choice(((1,.16,.02),(1,.35,.05),(.30,.04,.01))),.8,0,random.choice((.6,2.5,5))),(1,1,.7))
    for i in range(11): a=i*.571; ball((x+1.30*s*math.cos(a),y+1.15*s*math.sin(a),z+.10*s),.24*s,T_('stn','#23262c','#5a606a',3,.7,.95,0,.6),(1.1,1,.75))
    flame(x,y+.25,z+.10*s,1.05*s,3.0*s,t,1); flame(x-.12*s,y-.10,z+.05*s,.80*s,2.3*s,t*1.1,2); flame(x+.18*s,y-.35,z,.62*s,1.6*s,t*1.2,3)
    for i in range(16):                                                           # 불티
        ph=(t*.55+i*.137)%1; ball((x+.5*s*math.sin(i*2.1)+.35*math.sin(t*2+i)*ph,y-.3+.4*math.cos(i*1.7),z+.8*s+ph*4.2*s),.028*(1-ph*.6),M((1,.45,.08),.5,0,9))
    L=bpy.data.lights.new('f','POINT'); L.energy=(520+60*math.sin(t*17)+40*math.sin(t*29))*s*s; L.color=(1,.42,.12); L.shadow_soft_size=.45; o=ob('f',L,(x,y-.9,z+1.5*s)); o.visible_glossy=False
def pine(x,y,z,h,sd):                              # 눈 쌓인 전나무
    k=('pine',sd%4)
    if k not in _s:
        rg=np.random.default_rng(sd%4+3); vs=[];fs=[]; n=34
        for q in range(9):
            r=.30*(1-q/9.6)**.9; z0=.10+q*.098; z1=z0+.19; b=len(vs); vs.append((0,0,z1))
            for i in range(n): a=2*math.pi*i/n+q*.4; rr=r*(1 if i%2 else .62)*rg.uniform(.82,1.12); vs.append((rr*math.cos(a),rr*math.sin(a),z0-.030*(i%2)+rg.uniform(-.012,.012)))
            fs+=[(b,b+1+i,b+1+(i+1)%n) for i in range(n)]
        me=bpy.data.meshes.new('pn'); me.from_pydata(vs,[],fs); me.materials.append(T_('pn1','#061512','#12332a',9,.8,.95,0,.5)); me.materials.append(T_('pn2','#8fa6cc','#dfe9ff',5,.6,.9,0,.4))
        for p in me.polygons: p.material_index=1 if rg.random()<.42 else 0
        _s[k]=me
    o=ob('pn',_s[k],(x,y,z)); o.scale=(h,)*3; o.rotation_euler=(0,0,sd*1.3); cyl((x,y,z-.2),(x,y,z+h*.16),h*.025,M('#1a100a',.9))
def h3_night(t,zf=-3.6,tent=True):                 # 눈 내리는 밤 캠핑장
    bg=wd.node_tree.nodes['Background']; A=wd.node_tree.nodes.new; L=wd.node_tree.links.new
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.012,.022,.060,1); bg.inputs[1].default_value=.55
    def sky(A,L): r=ramp(A,L,zfac(A,L,zf,zf+30),((0,(.050,.10,.24)),(.35,(.012,.030,.10)),(1,(.002,.005,.022)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,45,zf-8),(60,45,zf-8),(60,45,60),(-60,45,60)],emi('nsky',sky)); rg=random.Random(4)
    for i in range(130): ball((rg.uniform(-22,22),44,rg.uniform(3,30)),rg.choice((.03,.045,.07)),M((.85,.92,1),.5,0,rg.choice((3,6,12))))
    ball((11.5,43,27.2) if t<s0(2)-.2 else (9.5,43,19.5),1.5,M((.95,.97,1),.5,0,2.6))
    sn=T_('snow','#9fb4d8','#eaf1ff',1.2,.45,.75,0,.35,9,fine=14)
    grid(-32,32,np.linspace(-16,44,136),150,lambda X_,Y_:zf+.16*np.sin(X_*.55+.6)*np.cos(Y_*.42)+.07*np.sin(X_*1.7+Y_*1.1)+.030*np.sin(X_*4.1-Y_*2.7)+np.maximum(0,Y_-9)*.05-.10*np.exp(-(X_**2+Y_**2)/9),sn)
    for i,(x,y,h) in enumerate(((-6.4,12,9.5),(-3.4,16,8.5),(6.6,13,10.5),(3.4,18,8),(-10,17,12),(10.5,19,12),(-.4,24,9),(-6.5,25,12),(6.5,27,13),(13,26,13),(-14,24,14))): pine(x,y,zf+max(0,y-9)*.05-.1,h,i)
    if tent:                                                                      # 불 켜진 텐트
        tx,ty=4.3,8.5; me=bpy.data.meshes.new('tent'); me.from_pydata([(-1.9,-1.4,0),(1.9,-1.4,0),(0,-1.4,2.5),(-1.9,2,0),(1.9,2,0),(0,2,2.5)],[],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2)]); o=ob('tent',me,(tx,ty,zf),m=T_('tnt','#a8481a','#e0782e',3,.6,.8,0,.2)); q=me.materials[0].node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(1,.32,.06,1); q.inputs['Emission Strength'].default_value=.75; curve([(tx-1.9,ty-1.42,zf),(tx,ty-1.42,zf+2.5),(tx+1.9,ty-1.42,zf)],.05,M('#2a1408',.7)); curve([(tx,ty-1.43,zf),(tx,ty-1.43,zf+2.4)],.035,M((1,.75,.35),.5,0,4))
    for i in range(110):                                                          # 내리는 눈
        z=9-((t*.85+i*.373)%13); y=(-3.5,3,6,9)[i%4]+(i*.71%2); 
        if z>zf: ball((((i*2.917)%17)-8.5+.30*math.sin(t*1.1+i),y,z),.030+.018*(i%3),M('#ffffff',.6,0,.55))
    area((-6,-8,9),5,420,(.42,.60,1),(0,0,-1)); area((7,8,7),5,520,(.45,.62,1),(0,0,-1))
def h3(t):
    if t<s0(2)-.2:                                        # 공이 화살표에서 나와 손잡이가 된다 → 끝만 불에 닿았는데 손잡이까지 뜨거워짐
        h3_night(t); h3_fire(-2.45,-3.6,t,1.15,.2); T1=.85; w=ease(t,-.4,1.9); a,b=Vector((-2.45,-.1,-1.55)),Vector((1.75,-.1,.10)); d=(b-a).normalized(); e=b+d*.55; k=1-.9*math.exp(-max(0,t-T1)*9)*(0<t-T1); 
        dz=.10*math.exp(-6*max(0,t-T1))*math.sin(26*(t-T1)) if t>T1 else 0; b=b+Vector((0,0,dz)); e=e+Vector((0,0,dz)); rod(a,b,.115,lambda x:max(0,min(1,1.25*w-x*(1.45-.80*w))))
        for x_ in(1.05,): cyl((x_-.45,.25,-3.7),(x_+.06,0,-.05),.085,T_('bark','#1a100a','#4a2c18',4,.7,.95,0,.9,9,fine=4)); cyl((x_+.55,-.35,-3.7),(x_-.04,-.05,.0),.085,T_('bark','#1a100a','#4a2c18',4,.7,.95,0,.9,9,fine=4))
        q=opening(t,(-2.35,-6,2.52),.0128,tuple(e),T1,.62); hot=ease(t,1.5,2.5)
        if q: p,r_,sp=q; mu=(t-.50)/.32; morph(p,(r_,)*3,mu,'#8a5a34',0,.55,rot=(0,sp*(1-sm(mu)),0)) if mu>0 else jball(p,r_,sp,0); puff(p,.95,(t-.58)/.35)
        else:
            c=tuple(lerp(x,y,hot) for x,y in zip(hx('#8a5a34'),(1,.13,.03))); m=mat('hd',c,.5,0,(1,.14,.02),1.9*hot); g=bpy.data.objects.new('h',None); S.collection.objects.link(g); g.location=e; ob('hb',sph(.62,m),parent=g); glowline(g,(.62,.62,.62),2); engrave(g,.62,onball(.62),1)
        if hot>.1:
            for i in range(4):
                X=e.x-.45+i*.30; curve([(X+.10*math.sin(j*.55+t*7+i),e.y-.1,e.z+.80+j*.075) for j in range(int(15*hot))] if hot>.2 else [(X,0,e.z+.8),(X,0,e.z+.82)],.028,M((1,.35,.18),.5,0,1.5*hot))
            L=bpy.data.lights.new('hl','POINT'); L.energy=70*hot; L.color=(1,.25,.06); ob('hl',L,(e.x,-1.6,e.z+.5))
        u=sm(t/s0(2)); cam((-.35+.7*u,-17.3+1.1*u,1.0),(0,0,-.1),56,.32)
    elif t<s0(6)-.35:                                     # 막대 속 : 제자리에서 흔들림만 전해진다
        u=t-s0(2)+.2; h3_night(t,-4.7,False); nx,nz,sp=10,6,.90; zc=.35; h3_fire(-4.05,-4.60,t,.74,-.2)
        box((9.7,.25,6.15),(0,.75,zc),M((.012,.022,.045),.25,.3),.18); ed=lambda c,k_:M(c,.3,0,k_)
        for i in range(24): U=i/24; T_e=sm(((t-s0(2)-1.2)*2.05-U*9.5)/2.2)*(1-.4*U); c=tuple(round(x+(y-x)*T_e,2) for x,y in zip((.25,.60,1),(1,.25,.10))); [curve([(-4.8+9.6*U,.1,zc+q*3.0),(-4.8+9.6*(U+1/24),.1,zc+q*3.0)],.045,ed(c,1.6)) for q in(-1,1)]
        a=s0(2)+1.2; w=(t-a)*2.05
        for i in range(nx):
            T_h=sm((w-i*.95)/2.2)*(1-.045*i)
            for j in range(nz):
                ph=i*2.1+j*1.7; am=.030+.140*T_h; f1=9+(i*7+j*3)%5; x=(i-4.5)*sp+am*math.sin(f1*1.9*t+ph); z=zc+(j-2.5)*sp+am*math.cos(f1*1.7*t+ph*1.3); me_=(i==3 and j==3)
                if me_:
                    jball((x,-.08,z),.265,.5*math.sin(f1*1.9*t+ph)*T_h,0)
                    if t>s0(4)-.15: c=((i-4.5)*sp,zc+(j-2.5)*sp); k_=pop(t,s0(4)-.15); curve([(c[0]+.50*k_*math.cos(q),-.45,c[1]+.50*k_*math.sin(q)) for q in np.linspace(0,6.28,48)],.030,M((1,.84,.04),.4,0,3),True); tag('제자리에서 흔들흔들',(c[0]+.4,-.45,zc+3.75),66,'#ffd60a',min(1,k_),max(.05,k_)); LEAD.append(((c[0]+.2,-.45,zc+3.40),(c[0]+.06,-.45,c[1]+.60),'#ffd60a',min(1,k_)))
                else: c=tuple(round(p+(q-p)*T_h,2) for p,q in zip((.07,.30,.95),(.95,.05,.16))); ball((x,-.05,z),.265,M(c,.25,0,round(.30+.55*T_h,1)))
        v=sm(u/(s0(6)-s0(2))); area((0,-8,4),4,240,(.75,.85,1),(0,0,0)); S.collection.objects[-1].visible_glossy=False; cam((-.35+.7*v,-17.3+.8*v,.9),(0,0,.05),56,.45)
    elif t<s0(7)-.35:                                     # 구리·철·유리 : 실제 열확산율, 30배 빠르게. 촛농으로 붙인 구슬이 녹아 떨어진다
        U=max(0,t-s0(6)+.05); u=U*30; h3_night(t,-4.6,False); X0,X1=-2.35,4.0; bx=.40; fr=(bx-X0)/(X1-X0)
        for k,(n,al,c,bs) in enumerate((('구리',1.11e-4,'#ff9a5c',(.72,.30,.13)),('철',2.3e-5,'#dfe6ee',(.40,.43,.48)),('유리',3.4e-7,'#9fe6f5',(.35,.62,.68)))):
            z=2.75-k*2.35; box((9.0,.25,1.95),(0,.9,z-.12),M((.012,.020,.038),.25,.3),.14); ht=lambda x,al=al,u_=u:math.erfc(x*.20/(2*math.sqrt(al*max(u_,1e-3)))); rod((X0,-.1,z+.25),(X1,-.1,z+.25),.24,ht,44,bs); tag(n,(-3.55,-.1,z+.25),84,c)
            tm=next((q/20 for q in range(400) if ht(fr,al,q/20*30)>.34),99); fall=U-tm; r=.30; z0=z+.25-.24-.10-r; zb=z-.92+r
            if fall<0: P=(bx,-.12,z0); cyl((bx,-.12,z0+r-.06),(bx,-.12,z+.06),.13,M((.95,.90,.75),.5,0,.15))
            else:
                g=9; T_f=math.sqrt(2*max(.02,z0-zb)/g); P=(bx+.30*min(1,max(0,fall-T_f)*2),-.12,z0-.5*g*fall*fall if fall<T_f else zb+.16*abs(math.sin(9*(fall-T_f)))*math.exp(-5*(fall-T_f)))
            jball(P,r,(P[0]-bx)/r,0) if k==0 else ball(P,r,T_('st3','#98a1ab','#d2d9e0',5,.18,.32,.60,.03))
        flame(-2.75,-.35,-3.2,.70,7.2,t,5); L=bpy.data.lights.new('f','POINT'); L.energy=260; L.color=(1,.42,.12); ob('f',L,(-2.8,-1.8,0)).visible_glossy=False
        tag('실제보다 30배 빠르게',(0,-.3,-3.72),48,'#cfd9e8'); area((0,-8,5),4,300,(.8,.88,1),(0,0,0)); S.collection.objects[-1].visible_glossy=False; v=sm(U/(s0(7)-s0(6))); cam((-.35+.7*v,-17.3+.7*v,.7),(0,0,.0),56,.45)
    else:                                                 # 예고 : 불에 닿지 않은 눈사람이 녹는다. 공이 굴러와 구경한다
        u=t-s0(7)+.35; h3_night(t); h3_fire(-2.45,-3.6,t,1.35,.2); wh=T_('snow','#9fb4d8','#eaf1ff',1.2,.45,.75,0,.35,9,fine=14); x=2.0; s=1-.03*u; ck=M('#14161c',.4)
        for z,r in((-2.55,1.15*s),(-1.05,.82*s),(.12,.60*s)): ball((x,0,z-.05*u),r,wh)
        for a in(-.2,.2): ball((x+a-.14,-.55,.27-.05*u),.07,ck)
        for a in(-.5,-.05,.4): ball((x-.10,-.80+.05*a,-1.05+a*.9-.05*u),.065,ck)
        cyl((x-.1,-.5,.05-.05*u),(x-.62,-.95,.0-.05*u),.10,M('#ff8a2a',.6),.01); cyl((x,0,.55-.05*u),(x,0,.62-.05*u),.72,T_('felt','#0c0d11','#23262e',12,.85,.98,0,.3)); cyl((x,0,.6-.05*u),(x,0,1.3-.05*u),.45,T_('felt','#0c0d11','#23262e',12,.85,.98,0,.3)); cyl((x,0,.62-.05*u),(x,0,.80-.05*u),.465,M('#b3261e',.8))
        curve([(x+.62*math.cos(a),.62*math.sin(a),-.42-.05*u) for a in np.linspace(0,6.28,30)],.13,T_('scf','#8d1712','#d8352b',14,.85,.98,0,.5),True)
        for sg in(-1,1): curve([(x+sg*.70,-.1,-1.0-.05*u),(x+sg*1.25,-.3,-.55-.05*u),(x+sg*1.65,-.35,-.40-.05*u),(x+sg*1.85,-.4,-.10-.05*u)],.045,T_('bark','#1a100a','#4a2c18',4,.7,.95,0,.9,9,fine=4))
        for i in range(5): v=(u*.8+i*.27)%1; ball((x-1.0+.42*i,-1.0,-1.4-2.0*v*v),.06,M('#9fd8ff',.08,0,.6),(1,1,1.5))
        X=-.95+1.05*(1-math.exp(-1.1*u)); r=.42; jball((X,-2.2,-3.62+r),r,(X+1)/r,0); L=bpy.data.lights.new('pl','POINT'); L.energy=22; L.color=(1,.4,.1); ob('pl',L,(X,-3.4,-2.7))
        v=sm(u/3); cam((-.35+.7*v,-17.2+.8*v,.95),(0,0,-.15),56,.30)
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
def gelm(col,core,rim,p_=.35):                     # 속이 비치고 가장자리가 빛나는 젤리 같은 막
    def f(A,L):
        e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=1.0; lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=p_; q=A('ShaderNodeMapRange'); q.inputs[1].default_value=.05; q.inputs[2].default_value=.95; q.inputs[3].default_value=core; q.inputs[4].default_value=rim; L(lw.outputs['Facing'],q.inputs[0])
        g=A('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.16; g.inputs[0].default_value=(1,1,1,1); m0=A('ShaderNodeMixShader'); m0.inputs[0].default_value=.10; L(A('ShaderNodeBsdfTransparent').outputs[0],m0.inputs[1]); L(g.outputs[0],m0.inputs[2]); mx=A('ShaderNodeMixShader'); L(q.outputs[0],mx.inputs[0]); L(m0.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    return emi(('gel',tuple(round(v,2) for v in col),round(core,2),round(rim,2),p_),f)
def gel(P,th,m,y=0,ex=2.2,parent=None):            # 윤곽을 부풀려 통통하게
    P=np.array(P); c=P.mean(0); n=len(P); K=12; vs=[]; fs=[]
    for sg in(-1,1):
        for k in range(K+1): s=math.sin(math.pi/2*(1-k/K)) if k<K else .0005; h=th*(1-s**ex)**(1/ex) if s<1 else 0; vs+=[(c[0]+(a-c[0])*s,y+sg*h,c[1]+(b-c[1])*s) for a,b in P]
    for q in(0,1):
        o=q*(K+1)*n
        for k in range(K):
            for i in range(n): j=(i+1)%n; f=(o+k*n+i,o+k*n+j,o+(k+1)*n+j,o+(k+1)*n+i); fs.append(f if q else f[::-1])
    me=bpy.data.meshes.new('gel'); me.from_pydata(vs,[],fs); me.shade_smooth(); o=ob('gel',me,m=m,parent=parent); o.visible_shadow=False; return o
def micro(t,c=(.02,.30,.34),c2=(.10,.75,.80),cells=1):     # 현미경으로 들여다본 어두운 물속
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(c[0]*.10,c[1]*.10,c[2]*.12,1); bg.inputs[1].default_value=1
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); d=A('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(0,20,1.5); L(g.outputs['Position'],d.inputs[0]); q=A('ShaderNodeMapRange'); q.inputs[1].default_value=0; q.inputs[2].default_value=17; L(d.outputs['Value'],q.inputs[0]); r=ramp(A,L,q.outputs[0],((0,tuple(v*.62 for v in c)),(.45,tuple(v*.22 for v in c)),(1,tuple(v*.03 for v in c)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-40,20,-40),(40,20,-40),(40,20,40),(-40,20,40)],emi(('mbg',c),f)); rg=random.Random(6)
    for i,(x,z,y,s) in enumerate(((-6.2,4.6,9,2.6),(5.8,5.6,11,3.0),(7.0,-3.6,8,2.4),(-7.4,-3.2,11,3.0),(.6,8.2,13,2.6),(1.2,-7.8,9,2.8)) if cells else ()):
        x+=.35*math.sin(t*.35+i); z+=.30*math.cos(t*.3+i*2); gel(blob(x,z,s,s*.9),s*.45,gelm(c2,.02,.30),y); ball((x-.2*s,y,z+.1*s),s*.24,gelm(tuple(min(1,v*1.1) for v in c2),.10,.35))
    for i in range(70): x,y,z=rg.uniform(-8,8),rg.uniform(-5,9),rg.uniform(-8,8); ball((x+.4*math.sin(t*.5+i),y,z+.35*math.sin(t*.4+i*1.7)),rg.choice((.018,.03,.05)),M(tuple(min(1,.35+v) for v in c2),.5,0,rg.choice((.8,1.6,3))))
    area((-5,-7,7),4,520,(.72,.92,1),(0,0,0)); area((6,5,5),4,600,(.45,1,.90),(0,0,0)); area((3,-8,-4),3,140,(1,.72,.80),(0,0,0)); S.collection.objects[-1].visible_glossy=False
def org(x,z,a,m,sy,rot,y=-.10,rib=None):
    o=ob('or',sph(1,m,(1,.62,sy)),(x,y,z)); o.scale=(a,a,a); o.rotation_euler=(0,rot,0)
    if rib=='mi': curve([(-.72+i*.18,-.57*(1-.25*abs(i-4)/4),(-1 if i%2 else 1)*sy*.45) for i in range(9)],.06,M((1,.78,.70),.5,0,1.2),parent=o)
    if rib=='ch':
        for i in(-1,0,1):
            for j in(-1,0,1): p=Vector((i*.42,-.55+.10*abs(i),j*.24)); cyl(p-Vector((0,0,.07)),p+Vector((0,0,.07)),.15,M((.10,.42,.10),.5,0,.25)).parent=o
    return o
def nuc(x,z,r,g=0,u=1,rot=0):                      # 핵 : 화살표에서 나온 공이 둘로 갈라져 하나씩 된다 (빛나는 줄이 남는다)
    if u<=0: return
    c=tuple(a+(b-a)*sm(u) for a,b in zip((.95,.155,.012),(.42,.22,.85))); e=bpy.data.objects.new('nc',None); S.collection.objects.link(e); e.location=(x,-.16,z); e.rotation_euler=(0,rot,0); ob('nu',sph(r,mat('nuc%.2f'%u,c,.28,0,c,.45+1.3*g)),parent=e); glowline(e,(r,r,r),2); engrave(e,r*1.0,onball(r),1)
def animal(cx,cz,r,sx=1,sz=1,hl='',nu=1):
    P=blob(cx,cz,r*sx,r*sz); gl=hl=='mem'; gel(P,.62,gelm((1,.42,.55),.16,.95)); curve([(a,0,b) for a,b in P],.045+(.055 if gl else 0),M((1,.25,.42),.35,0,1.0+3.2*gl),True)
    nuc(cx+AN_[0]*r*sx,cz-AN_[1]*r*sz,r*.25*(1.2 if hl=='nu' else 1),1.0*(hl=='nu'),nu); [org(cx+a*r*sx,cz-b*r*sz,r*.16*(1.3 if hl=='mi' else 1),M((.95,.22,.20),.3,0,1.5 if hl=='mi' else .30),.52,q,rib='mi') for a,b,q in AM]
    rg=random.Random(2); [ball((cx+rg.uniform(-.65,.65)*r*sx,rg.uniform(-.25,.2),cz+rg.uniform(-.65,.65)*r*sz),.028,M((1,.70,.78),.5,0,1.2)) for _ in range(26)]
def plant(cx,cz,w,h,hl='',tw=None,nu=1,ch=1):
    k=min(w,h); t=tw or k*.075; g=hl=='wall'; O=rrect(cx,cz,w-t,h-t,k*.12); I=rrect(cx,cz,w-2*t,h-2*t,k*.09); m=T_('wal%d'%g,'#4f7a1e','#a9d14a',5,.45,.7,0,.5,9,fine=4)
    if g: q=m.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(.75,1,.12,1); q.inputs['Emission Strength'].default_value=1.1
    for y in(-.30,0,.30): curve([(a,y,b) for a,b in O],t*.56,m,True)
    curve([(a,-.30-t*.55,b) for a,b in O],.022,M((.80,1,.35),.4,0,1.6+3*g),True)
    gel(I,.50,gelm((.35,.95,.55),.10,.70),ex=5); f=hl=='mem'; curve([(a,-.12,b) for a,b in I],.035+(.055 if f else 0),M((1,.25,.42),.35,0,1.0+3.2*f),True); X=lambda p:cx-w/2+p*w; Z=lambda p:cz+h/2-p*h
    nuc(X(PNU[0]),Z(PNU[1]),k*.125*(1.2 if hl=='nu' else 1),1.0*(hl=='nu'),nu); [org(X(a),Z(b),k*.080*(1.3 if hl=='mi' else 1),M((.95,.22,.20),.3,0,1.5 if hl=='mi' else .30),.52,q,rib='mi') for a,b,q in PMI]
    [org(X(a),Z(b),k*.076*(1.22 if hl=='chl' else 1),M((.13,.62,.10),.3,0,1.3 if hl=='chl' else .22),.58,q,rib='ch') for a,b,q in PCH]
def press(t,f,zb=-3.0,k=1,arrow_=True,nu=1):       # 원본 : 입안 상피세포 -46 %, 잎의 세포 -6 %
    gl=clear((.90,.98,1),.45,.10,(.35,.80,.95)); ed=M((.45,.90,1),.3,0,2.0); H=4.0*k; ha,hp=H*(1-.46*f),H*(1-.06*f); wa=1+.34*f
    def plate(x,z,w): box((w,2.0,.24),(x,0,z),gl,.05); [curve([(x-w/2,-1.0,z+a),(x+w/2,-1.0,z+a)],.020,ed) for a in(-.11,.11)]
    plate(0,zb-.13,9.4); animal(-2.25,zb+ha/2+.02,H/2/1.02*.94,wa*.90,ha/H,nu=nu); plant(2.25,zb+hp/2+.02,H*.93*(1+.03*f),hp-.1,nu=nu)
    for x,h in((-2.25,ha),(2.25,hp)):
        z=zb+h; plate(x,z+.17,4.1)
        if arrow_: garrow((x,-.2,z+1.75+.35*(1-f)),(x,-.2,z+.36+.35*(1-f)),.15)
def l2(t):
    if t<s0(2)-.2:
        micro(t); T1=.62; q=opening(t,(-2.35,-6,2.52),.0128,(0,-1.2,.55),T1,.40); v=ease(t,T1,1.0); f=ease(t,1.05,1.65)*(1-ease(t,s0(1)+.9,s0(1)+1.7)); press(t,f+.03*math.sin(t*22)*math.exp(-4*max(0,t-1.65))*(t>1.65),zb=-3.3,k=.92,nu=ease(t,.92,1.25) if t>.98 else 0)
        if q: p,r_,sp=q; jball(p,r_,sp,0)
        elif t<=.98:                                      # 공이 둘로 갈라져 각 세포 속으로
            for x,z in((-2.60,-1.15),(1.45,-.70)): p=(x*v,-1.2+1.05*v,.55+(z-.55)*v+.9*4*v*(1-v)*.5); jball(p,.40+.05*v,v*4*(1 if x>0 else -1),0)
        puff((0,-1.2,.55),.8,(t-T1)/.3)
        if 1.05<t<s0(1)+.6: tag('같은 힘',(0,-.4,1.75),76,'#ffffff',ease(t,1.05,1.2))
        u=sm(t/s0(2)); cam((-.35+.7*u,-17.3+.9*u,.6),(0,0,-.15),56,.5)
    elif t<s0(4)-.3:
        micro(t); u=t-s0(3); hl='' if u<0 else 'nu' if u<.6 else 'mem' if u<1.35 else 'mi'; b=.06*math.sin(t*2); animal(-2.3,-.6+b,1.95,1,1.12,hl); plant(2.3,-.6-b,3.7,4.5,hl)
        tag('입안 상피세포',(-2.3,-.5,2.30),64); tag('잎의 세포',(2.3,-.5,2.30),64)
        if hl: k_=pop(t,s0(3)+(0 if hl=='nu' else .6 if hl=='mem' else 1.35),.2); tag(dict(nu='핵',mem='세포막',mi='마이토콘드리아')[hl],(0,-.9,3.55),96,'#ffd60a',1,max(.05,k_))
        v=sm((t-s0(2))/(s0(4)-s0(2))); cam((-.35+.7*v,-17.3+.7*v,.6),(0,0,.05),56,.5)
    elif t<s0(6)-.3:
        u=t-s0(4)+.3; micro(t)
        if t<s0(5)-.1:
            plant(0,-.15,5.4,6.2,'wall' if u>1.2 and int(u*3)%4 else ''); k_=pop(u,1.5)
            if k_: tag('단단한 벽',(1.15,-1.0,3.85),84,'#ffd60a',min(1,k_),max(.05,k_)); LEAD.append(((1.6,-1.0,3.50),(2.35,-.8,2.35),'#ffd60a',min(1,k_)))
        else: v=t-s0(5); press(t,ease(v,.0,.6)*(1-ease(v,1.9,2.4)))
        cam((.35*math.sin(t*.5),-17+.5*sm(u/6),.6),(0,0,.1),56,.5)
    elif t<s0(7)-.35:
        u=t-s0(6)+.3; micro(t,(.05,.30,.16),(.30,.85,.40)); plant(0,-.1,6.2,6.5,'chl' if u>.3 else ''); k_=pop(u,2.2); z=ease(u,.1,1.2)
        if u>1.2:                                         # 햇빛 줄기
            a=ease(u,1.2,1.9)
            def f_(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(1,.80,.30,1); g=A('ShaderNodeNewGeometry'); sp=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sp.inputs[0]); L(_mapr(A,L,sp.outputs[2],-5.0,3.5,0,.026*a),e.inputs[1]); ad=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); return ad.outputs[0]
            for i in range(4):
                for j in range(7): x=-5.2+i*1.7; C_=lambda z:x+.4+3.55*(6.5-z)/9.9; W_=lambda z:(.4+.25*(6.5-z)/9.9)*(1-.13*j); y_=-1.3-i*.02-j*.002; quad([(C_(13)-W_(13),y_,13),(C_(13)+W_(13),y_,13),(C_(-13)+W_(-13),y_,-13),(C_(-13)-W_(-13),y_,-13)],emi(('ray%.2f'%a,),f_))
        if k_: tag('엽록체',(.25,-1.0,-.45),104,'#ffd60a',min(1,k_),max(.05,k_))
        cam((0,-17.4+1.0*z,.7),(0,0,.1),56,.5)
    else:                                                 # 예고 : 근육세포 더미 위로 공이 통통
        u=t-s0(7)+.35; micro(t,(.30,.05,.05),(.90,.25,.22)); random.seed(8); mm=[gelm(c,.42,1.0) for c in((.85,.13,.10),(1,.26,.20))]
        for i in range(26):
            u0=u-.054*i+.4
            if u0<0: continue
            r,c=i//5,i%5; z=-3.75+r*.72+(max(0,2.2-7*u0*u0) if u0<.6 else 0); x=(c-2+(r%2)*.5-.25)*1.72; y=random.uniform(-.4,.4); o=ob('ms',lathe([(.0001,-1.02),(.10,-.75),(.25,-.30),(.31,0),(.25,.30),(.10,.75),(.0001,1.02)],mm[(r+c)%2],24),(x,y,z)); o.rotation_euler=(0,math.pi/2+random.uniform(-.08,.08),0); ball((x,y-.06,z),.13,M((.42,.22,.85),.3,0,.7),(1.4,.8,.9))
        top=-3.75+4*.72+.31+.55; v=max(0,u-1.35); hh=abs(math.cos(4.3*v))*math.exp(-1.0*v)*2.6; jball((-1.6+.42*v,-.5,top+hh),.55,v*1.2,0) if u>1.0 else None
        k_=pop(u,1.6)
        if k_: tag('?',(1.5,-.6,2.3),230,'#ffd60a',min(1,k_),max(.05,k_))
        v=sm(u/3); cam((-.35+.7*v,-17.3+.7*v,.7),(0,0,.0),56,.5)
SC['life2']=dict(f=l2)
# ================= 태양계 7 달의 위상 : 깊은 우주 (햇빛은 계산으로 : 해 쪽 반구만 밝다) =================
def _mapr(A,L,x,a,b,c,d):
    q=A('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; [q.inputs[i+1].__setattr__('default_value',v) for i,v in enumerate((a,b,c,d))]; L(x,q.inputs[0]); return q.outputs[0]
def _nz(A,L,v,s,d=7,r=.55):
    n=A('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; L(v,n.inputs['Vector']); return n.outputs[0]
def _mth(A,L,op,a,b):
    m=A('ShaderNodeMath'); m.operation=op
    for i,x in enumerate((a,b)): m.inputs[i].__setattr__('default_value',x) if isinstance(x,(int,float)) else L(x,m.inputs[i])
    return m.outputs[0]
def sunmat(kind,Ld,k=1.0,amb=.012,r=1.0):          # 햇빛은 계산으로 : 해 쪽 반구만 밝다. 크레이터는 밝고 어두운 경계에서 도드라진다
    Ld=Vector(Ld).normalized()
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); g=A('ShaderNodeNewGeometry'); v=A('ShaderNodeVectorMath'); v.operation='DOT_PRODUCT'; v.inputs[1].default_value=Ld; V=tc.outputs['Generated']
        if kind=='moon':
            H=None
            for s,w,x0 in((3.2,1.0,.25),(7.5,.55,.40),(17,.26,.45),(40,.10,.5)):
                vo=A('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=s; L(V,vo.inputs['Vector']); d=vo.outputs['Distance']; bowl=_mapr(A,L,d,.10,.30,-1.0,.55); out=_mapr(A,L,d,.30,.48,0,-.55); h=_mth(A,L,'ADD',bowl,out); sp=A('ShaderNodeSeparateColor'); L(vo.outputs['Color'],sp.inputs[0]); on=_mapr(A,L,sp.outputs[0],x0,x0+.15,0,w); h=_mth(A,L,'MULTIPLY',h,on); H=h if H is None else _mth(A,L,'ADD',H,h)
            H=_mth(A,L,'ADD',H,_mth(A,L,'MULTIPLY',_nz(A,L,V,14),.5)); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.045*r; L(H,bp.inputs['Height']); L(bp.outputs['Normal'],v.inputs[0])
            col=ramp(A,L,_nz(A,L,V,2.6,8,.6),((.40,(.17,.17,.19)),(.50,(.42,.41,.41)),(.62,(.80,.78,.73)))).outputs[0]
        else:
            L(g.outputs['Normal'],v.inputs[0]); land=ramp(A,L,_nz(A,L,V,2.7,9,.6),((.49,(.010,.07,.30)),(.515,(.06,.22,.05)),(.60,(.30,.24,.10)),(.70,(.55,.48,.36)))).outputs[0]; mx=A('ShaderNodeMix'); mx.data_type='RGBA'; L(_mapr(A,L,_nz(A,L,V,4.5,10,.68),.50,.66,0,.9),mx.inputs[0]); L(land,mx.inputs[6]); mx.inputs[7].default_value=(.95,.97,1,1); col=mx.outputs[2]
        e=A('ShaderNodeEmission'); L(col,e.inputs[0]); L(_mapr(A,L,v.outputs['Value'],-.03,.42,amb,1.5*k),e.inputs[1]); return e.outputs[0]
    return emi(('sl',kind,tuple(round(x,3) for x in Ld),round(k,3),round(amb,3),round(r,2)),f)
def stars(t=0,dim=1):                              # 은하수가 흐르는 밤하늘
    b=wd.node_tree.nodes['Background']; b.inputs[0].default_value=(.002,.004,.012,1)
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); q=_mth(A,L,'ADD',_mth(A,L,'MULTIPLY',s.outputs[0],.80),_mth(A,L,'MULTIPLY',s.outputs[2],-.60)); sc=A('ShaderNodeVectorMath'); sc.operation='SCALE'; sc.inputs['Scale'].default_value=.1; L(g.outputs['Position'],sc.inputs[0]); V=sc.outputs[0]
        n=_nz(A,L,V,1.6,9,.62); q=_mth(A,L,'ADD',q,_mth(A,L,'MULTIPLY',_mth(A,L,'SUBTRACT',n,.5),14)); band=_mth(A,L,'SUBTRACT',1,_mapr(A,L,_mth(A,L,'ABSOLUTE',q,0),0,8.5,0,1)); dust=_mapr(A,L,_nz(A,L,V,3.4,9,.65),.38,.62,.15,1); c=ramp(A,L,_nz(A,L,V,.9,3),((.3,(.10,.16,.55)),(.55,(.32,.18,.50)),(.75,(.60,.36,.30)))); e=A('ShaderNodeEmission'); L(c.outputs[0],e.inputs[0]); L(_mth(A,L,'MULTIPLY',_mth(A,L,'MULTIPLY',band,dust),.17*dim),e.inputs[1]); return e.outputs[0]
    quad([(-30,30,-34),(30,30,-34),(30,30,34),(-30,30,34)],emi(('mw',dim),f)); rg=random.Random(11)
    for i in range(330): x,z=rg.uniform(-17,17),rg.uniform(-23,24); ball((x,24,z),rg.choice((.018,.022,.03,.045)),M(rg.choice(('#ffffff','#bcd4ff','#ffe3b8')),.5,0,rg.choice((1.2,2.5,5))*(.75+.25*math.sin(t*3+i))))
def halo(p,r,col,k,name='h',ext=1):                       # 둘레로 번지는 빛
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); d=A('ShaderNodeVectorMath'); d.operation='LENGTH'; L(tc.outputs['Object'],d.inputs[0]); e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); L(_mth(A,L,'MULTIPLY',_mth(A,L,'POWER',_mapr(A,L,d.outputs['Value'],0,r,1,0),2.2),k),e.inputs[1]); ad=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); return ad.outputs[0]
    q=r*ext; o=quad([(-q,0,-q),(q,0,-q),(q,0,q),(-q,0,q)],emi((name,round(r,2),round(k,3),col),f)); o.location=p; return o
def corona(p,G,name='cor'):                        # 여러 빛무리를 화면보다 큰 판 한 장에 (판의 경계가 보이지 않게)
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); T=None
        for x,z,r,k in G:
            d=A('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(x,0,z); L(tc.outputs['Object'],d.inputs[0]); v=_mth(A,L,'MULTIPLY',_mth(A,L,'POWER',_mapr(A,L,d.outputs['Value'],0,r,1,0),2.2),k); T=v if T is None else _mth(A,L,'ADD',T,v)
        e=A('ShaderNodeEmission'); e.inputs[0].default_value=(.73,.85,1,1); L(T,e.inputs[1]); ad=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); return ad.outputs[0]
    o=quad([(-22,0,-22),(22,0,-22),(22,0,22),(-22,0,22)],emi((name,tuple(round(g[3],3) for g in G)),f)); o.location=p; return o
def sunball(p,r,t,mark=1,ext=1):                          # PARKTICLE 의 역할 : 태양
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); V=tc.outputs['Generated']; lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.4; c=ramp(A,L,_nz(A,L,V,7,9,.65),((.35,(.95,.13,.005)),(.52,(1,.30,.02)),(.68,(1,.62,.12)))); e=A('ShaderNodeEmission'); L(c.outputs[0],e.inputs[0]); L(_mapr(A,L,lw.outputs['Facing'],.1,1,1.55,.75),e.inputs[1]); return e.outputs[0]
    e=bpy.data.objects.new('sn',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=(0,.12*math.sin(t),0); ob('su',sph(r,emi(('sun',),f)),parent=e); halo((p[0],p[1]+r*.2,p[2]),r*2.3,(1,.36,.06),.9,ext=ext)
    if mark: glowline(e,(r,r,r),2); engrave(e,r,onball(r),1)
def earth(p,r,Ld,t):
    ob('ea',sph(r,sunmat('earth',Ld,1.1,.02,r)),p).rotation_euler=(0,-t*.35,0); ob('at',sph(r*1.05,gelm((.25,.55,1),0,.55,.25)),p)
def moon(p,r,a,k=1,amb=.012):                       # a : 해에서 잰 달의 공전각(도). 0 삭, 90 상현, 180 보름, 270 하현 (지구 북반구에서 본 모습)
    a=math.radians(a); return ob('mo',sph(r,sunmat('moon',(math.sin(a),math.cos(a),0),k,amb,r)),p)
PHN=((45,'초승달'),(90,'상현달'),(180,'보름달'),(270,'하현달'),(315,'그믐달'))
def word_t(i,c,nw): return lerp(s0(i),s1(i),c/nw)
SY='#ffd60a'
def sunrays(xs,zs,u,y=-.4,n=2,stop=None):             # 흘러오는 햇빛
    a,b=xs
    for z in zs:
        for j in range(n):
            v=((u*.55+j/n)%1); x=a+(b-a)*v; e=stop(z) if stop else b
            if x-.7<e: continue
            arrow((x,y,z),(x-.7,y,z),M((1,.50,.02),.4,0,.9),.055)
def so7(t):
    if t<s0(2)-.2:                                        # 공이 우리 등 뒤로 날아가 태양이 되고, 보름달이 켜진다 → 한 입씩
        stars(t); T1=.62; p0=(-.75,-6,-.55); q=opening(t,(-2.35,-6,2.52),.0128,p0,T1,.40); li=ease(t,.80,.98); st=[1.18,1.45,1.72,1.99]; k=sum(sm((t-a)/.13) for a in st); e=moon((0,0,.05),2.75,180+k*32,.10+.90*li); e.scale=(1+.03*sum(math.exp(-9*(t-a))*(t>a) for a in st),)*3; e.rotation_euler=(.1,0,.5+t*.02)
        if t<.95: area((-4,-13,6),3,900,(1,.95,.9),(-1,-6,0)); area((4,-11,1),3,350,(.6,.75,1),(-1,-6,0))
        if q: p,r_,sp=q; jball(p,r_,sp,0)
        elif t<.90: v=((t-T1)/.28)**1.6; jball((p0[0]+3.0*v,p0[1]-10.5*v,p0[2]-1.2*v+1.0*math.sin(math.pi*v)),.40,v*7,0)
        view(t,s0(2),.35,17,.3,1.0,h=0)
    elif t<s0(3)-.25:                                     # 햇빛을 받는 반쪽은 늘 밝다
        stars(t); u=t-s0(2)+.2; ob('mo',sph(2.1,sunmat('moon',(1,-.30,.05),1,.012,2.1)),(-1.75,0,.0)).rotation_euler=(.1,0,.5+u*.45); sunball((4.35,1.5,.0),1.75,t)
        sunrays((3.0,-.2),[(i-2)*.95 for i in range(5)],u,stop=lambda z:-1.75+math.sqrt(max(0,2.1**2-z*z))+.15)
        tag('햇빛',(1.7,-.8,2.75),80,SY); tag('태양',(3.35,-.8,2.25),64)
        if t>s0(2)+1.4: a_=ease(t,s0(2)+1.4,s0(2)+1.65); tag('밝은 반쪽',(-.95,-2.2,-2.75),76,SY,a_); LEAD.append(((-.95,-2.2,-2.40),(-.75,-2.0,-1.15),SY,a_))
        view(u,s0(3)-s0(2),.2,17,.35,.7,h=0)
    elif t<s0(4)-.25:                                     # 위(북극 쪽)에서 본 공전 + 지구에서 본 모습
        stars(t); u=t-s0(3)+.25; D=s0(4)-s0(3); a=20+255*ease(u,.3,D-.1); R0=2.0; c=(-.75,-1.10)
        earth((c[0],0,c[1]),.66,(1,0,0),t); curve([(c[0]+R0*math.cos(q),0,c[1]+R0*math.sin(q)) for q in np.linspace(0,6.28,80)],.018,M('#8fa6c8',.5,0,.7),True); sunball((5.35,0,c[1]),1.75,t,0)
        q=math.radians(a); p=(c[0]+R0*math.cos(q),0,c[1]+R0*math.sin(q)); ob('mo',sph(.42,sunmat('moon',(1,0,0),1.1,.02,.42)),p); d=Vector((math.cos(q),0,math.sin(q))); curve([Vector((c[0],-.2,c[1]))+d*x for x in(.80,R0-.55)],.024,M(SY,.5,0,1.2))
        sunrays((3.4,2.0),[c[1]+(i-1)*1.05 for i in range(3)],u,-.6,2)
        w_=sm((a-115)/50)*math.pi/2; tag('지구',(c[0]+1.02,-.9,c[1]-.72),56); tag('달',(p[0]-.80*math.sin(w_),-.9,p[2]-.72*math.cos(w_)),56); tag('태양',(3.65,-.9,c[1]+2.1),60,SY)
        ob('fr',lathe([(1.42,-.05),(1.5,0),(1.42,.05)],M('#dfe7ee',.4,0,.8),64),(-1.2,-.3,2.95)).rotation_euler=(math.pi/2,0,0); ob('bk',lathe([(.0001,0),(1.42,0)],M('#03060f',.9),64),(-1.2,.9,2.95)).rotation_euler=(math.pi/2,0,0)
        moon((-1.2,0,2.95),1.12,a); tag('지구에서',(1.85,-.3,3.30),76); tag('본 모습',(1.85,-.3,2.50),76); cam((0,-17.2,.35),(0,0,.35),56)
    elif t<s0(6)-.3:                                      # 차오르고 줄어드는 순서
        stars(t); L5=len('그다음엔오른쪽부터줄어서하현달그믐달'); L4=len('오른쪽부터차올라서초승달상현달보름달')
        K=[(s0(4)-.25,2),(word_t(4,9.2,L4),45),(word_t(4,12.2,L4),90),(word_t(4,15.2,L4),180),(s0(5)+.2,180),(word_t(5,12.2,L5),270),(word_t(5,15.4,L5),315),(s0(6),330)]; a=K[-1][1]
        for (x,v),(y,w) in zip(K,K[1:]):
            if x<=t<y: a=lerp(v,w,sm((t-x)/(y-x)*1.25)); break
        moon((0,0,1.0),2.35,a).rotation_euler=(.1,0,.5)
        for i,(g,nm) in enumerate(PHN):
            if a>=g-1.5: on=abs(a-g)<12; moon((-3.5+i*1.75,-.2,-2.75),.52*(1.15 if on else 1),g); tag(nm,(-3.5+i*1.75,-.6,-3.62),56,SY if on else '#ffffff')
        cam((0,-17.2,.2),(0,0,.2),56)
    elif t<s0(7)-.35:                                     # 약 한 달 주기
        stars(t); u=t-s0(6)+.3; D=s0(7)-s0(6); h=(u/D*8.4)%8; nm=('삭','초승달','상현달','','보름달','','하현달','그믐달')
        for i in range(8):
            q=math.pi/2-i*math.pi/4; p=(3.1*math.cos(q),0,.35+3.1*math.sin(q)); on=max(0,1-min(abs(h-i),8-abs(h-i))); moon(p,.62*(1+.32*on),i*45,1,.03 if i==0 else .012)
            if i==0: rr=.62*(1+.32*on); curve([(p[0]+rr*math.cos(w_),-.1,p[2]+rr*math.sin(w_)) for w_ in np.linspace(0,6.28,40)],.016,M('#8fa6c8',.5,0,.8),True)
            if nm[i]: tag(nm[i],(p[0],-.9,p[2]-1.08),54,SY if on>.4 else '#ffffff')
        tag('약 한 달',(0,-.5,.35),84,SY); cam((0,-17.2+.5*sm(u/D),.2),(0,0,.2),56)
    else:                                                 # 예고 : 달이 해를 가린다 (북반구에서 남쪽 하늘을 보면 오른쪽=서쪽에서 들어온다)
        u=t-s0(7)+.35; v=ease(u,.3,2.35); tot=sm((v-.90)/.10); stars(t,.3+.7*tot); sunball((0,3,.6),2.2,t,1,4); q=lerp(4.7,0,v); ob('bl',lathe([(max(.0001,2.03*math.sin(b)),-2.03*math.cos(b)) for b in np.linspace(0,math.pi,97)],mat('blk',(.002,.002,.004),1),192),(q,0,.6*.98+.0))
        if tot>0: corona((0,3.4,.6),[(0,0,5.6,1.5*tot)]+[(x,z,4.6,.55*tot) for x,z in((-1.7,.5),(1.6,-.6),(.7,1.5),(-.6,-1.6))])
        k_=pop(u,1.5)
        if k_: tag('?',(3.0,-.6,3.6),200,SY,min(1,k_),max(.05,k_))
        view(u,3.4,.0,17,.0,.6,h=0)
SC['solar7']=dict(f=so7)
# ================= 상태변화 5 질량과 부피 : 서늘한 하늘빛 실험실 =================
def s5_lab(zf=-3.95,dim=1.0):                      # 얼음 창고 같은 어두운 실험실 : 뒤에서 비추는 푸른 빛, 성에 낀 금속 탁자
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.010,.024,.040,1); bg.inputs[1].default_value=.7
    box((40,13,.5),(0,2.2,zf-.25),T_('fr5','#5f7f92','#c4dbe6',2.4,.22,.55,.55,.10,8,fine=6),.05); curve([(-20,-4.3,zf-.06),(20,-4.3,zf-.06)],.03,M((.35,.80,1),.4,0,1.6)); box((40,.4,12),(0,-4.0,zf-6.6),T_('mt5','#0b141c','#1b2b38',1.5,.3,.6,.4,.10,6),.03)
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); d=A('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(0,12,1.0); L(g.outputs['Position'],d.inputs[0]); r=ramp(A,L,_mapr(A,L,d.outputs['Value'],0,13,0,1),((0,(.05,.36,.58)),(.40,(.015,.12,.24)),(1,(.002,.012,.030)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=dim; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-30,12,-16),(30,12,-16),(30,12,24),(-30,12,24)],emi(('s5bg',dim),f))
    for i in range(9):                                      # 성에 낀 창고 벽 : 세로 골과 고드름
        x=-8.8+i*2.2; box((.10,.3,26),(x,11.6,4),M('#0a1a26',.5,.4),.02)
    rg=random.Random(3); ice=clear((.85,.96,1),.5,.18,(.45,.80,1)); box((24,.5,.5),(0,9.5,8.3),M('#0a1a26',.4,.5),.06)
    for i in range(34): x=-8.5+i*.52+rg.uniform(-.15,.15); h=rg.uniform(.5,2.0); ob('ic',lathe([(.0001,-h),(.05,-h*.75),(.12,-h*.25),(.17,0),(.0001,0)],ice,14),(x,9.3,8.1))
    area((0,9,4),7,1500*dim,(.35,.78,1),(0,0,-1)); area((-5,-8,7),4,900*dim,(.75,.88,1),(0,0,-1)); area((6.5,3,5),3,900*dim,(.45,.80,1),(0,0,-1)); area((3.8,-7,3),2.2,330*dim,(1,.66,.40),(0,0,-.8)); S.collection.objects[-1].visible_glossy=False
def mist(t,zf,h=1.5,k=.55):                         # 드라이아이스 연기 : 실험대 위를 낮게 흐른다
    for i,y in enumerate((-3.4,-2.0,1.9,3.6)):
        def f(A,L,i=i):
            g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); mp=A('ShaderNodeVectorMath'); mp.operation='MULTIPLY_ADD'; mp.inputs[1].default_value=(.42,.42,.95); mp.inputs[2].default_value=(t*(.16+.05*i)*(1 if i%2 else -1)+i*3.7,t*.05,-t*.06); L(g.outputs['Position'],mp.inputs[0])
            n=_mapr(A,L,_nz(A,L,mp.outputs[0],1.5,6,.58),.40,.72,0,1); u=_mapr(A,L,s.outputs[2],zf,zf+h*(.75+.12*i),1,0); al=_mth(A,L,'MULTIPLY',_mth(A,L,'MULTIPLY',n,u),k); e=A('ShaderNodeEmission'); e.inputs[0].default_value=(.52,.70,.95,1); e.inputs[1].default_value=.50; mx=A('ShaderNodeMixShader'); L(al,mx.inputs[0]); L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
        o=quad([(-9,y,zf+.01),(9,y,zf+.01),(9,y,zf+h*1.3),(-9,y,zf+h*1.3)],emi(('mist',i),f)); o.visible_shadow=False
def pillow(w,h,th,z,m):
    n=64; vs=[];fs=[]
    for sg in(-1,1):
        for j in range(n+1):
            for i in range(n+1): a,b=i/n*2-1,j/n*2-1; q=((1-abs(a)**3.2)*(1-abs(b)**3.2))**.55; e_=1-q; wr=.05*math.sin(13*a+2*math.sin(4*b))*e_*q*4+.035*math.sin(11*b+3*a)*e_*q*4+.02*math.sin(23*a-17*b)*(1-min(1,th))*q; pf=min(1,max(0,th-.38)); a_=a*(1-.13*pf*(1-b*b)*a*a*0-.10*pf*abs(b)**4); vs.append((w/2*a_*(1-.05*q),sg*(th*q+wr),z+h/2+h/2*b*(1-.03*q)*(1-.10*pf*abs(a)**4)))
    m_=(n+1)**2
    for j in range(n):
        for i in range(n): k=j*(n+1)+i; fs+=[(k,k+1,k+n+2,k+n+1),(m_+k,m_+k+n+1,m_+k+n+2,m_+k+1)]
    me=bpy.data.meshes.new('pl'); me.from_pydata(vs,[],fs); me.shade_smooth(); o=ob('pl',me,m=m); o.visible_shadow=False; return o
def dryice(p,ic,u=1,rot=(0,0,0)):                   # PARKTICLE 의 역할 : 드라이아이스 조각
    e=morph(p,(.62*ic,.52*ic,.55*ic),u,'#eaf4ff',0,.55,False,rot)
    if u>=1 and ic>.3: engrave(e,.55*ic,lambda a,b:(a*ic if False else a,-.53*ic,b),.8*ic)
def s5_scale(u,ic,g=0,z=-3.95,clip=1,num='61.7 g',ice=True):
    st=T_('st3','#98a1ab','#d2d9e0',5,.18,.32,.60,.03); box((5.6,2.6,1.25),(0,0,z+.72),T_('sc5','#141a24','#222c3c',4,.25,.45,.4,.04),.2); box((5.2,2.4,.2),(0,0,z+1.52),st,.08); box((3.1,.1,.90),(0,-1.31,z+.72),M('#04120b',.2),.05)
    curve([(a*1.48,-1.37,z+.72+b*.40) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],.018,M((.15,1,.45),.4,0,.9+1.5*g),True); tag(num,(0,-1.42,z+.72),78,'#7cf29a',1,1+.10*g)
    zz=z+1.64; w=3.2+1.9*u; h=2.5+2.6*u; pillow(w,h,.38+1.0*u,zz,gelm((.62,.88,1),.07,.62,.42))
    if clip>0: box((w*.62,.18,.24),(0,0,zz+h-.02+1.2*(1-clip)),M((.95,.16,.03),.3,0,.25),.06)
    if ice and ic>.10: dryice((0,0,zz+.12+.55*ic),ic)
    return zz+h
_s5={}
def s5(t):
    if t<s0(2)-.35:                                       # 공이 드라이아이스가 되어 봉지로 쏙 → 집게 → 빵빵
        zf=-3.95; s5_lab(zf); mist(t,zf); T1=.85; zz=zf+1.64; p0=(0,0,zz+.67); v=max(0,t-1.10); u=min(1,1.02*(1-math.exp(-2.4*v))); q=ease(t,s0(1)+.75,s0(1)+1.6); op=opening(t,(-2.35,-6,1.95),.0128,p0,T1,.62)
        if op: p,r_,sp=op; mu=(t-.50)/.32; (dryice(p,1,mu,(0,sp*(1-sm(mu)),0)) if mu>0 else jball(p,r_,sp,0)); puff(p,.95,(t-.58)/.35)
        s5_scale(u,1-u,g=1.0*q*(.5+.5*math.sin(t*9)),clip=ease(t,.88,1.08),num='61.7 g' if t>.95 else '- - -',ice=not op)
        cam((0,-17.3+1.9*q,.25-.3*q),(0,0,-.40-.25*q),56,.35)
    elif t<s0(4)-.35:                                     # 입자 36개 : 고체 → 기체, 그중 하나가 PARKTICLE
        s5_lab(-4.6,.40); a=s0(3)+1.95; r=.20; sp=.46; BW,BH=8.0,6.0; zc=-.15
        box((8.7,.4,6.7),(0,.6,zc),T_('sc5','#141a24','#222c3c',4,.25,.45,.4,.04),.2); box((8.0,.06,6.0),(0,.37,zc),M('#04101d',.35,.2),.02); rel=t-a
        if 'P' not in _s5: _s5['P']=discs(36,r,BW,BH,3.3,9,4,pos=[((k%6-2.5)*sp,-BH/2+r+.02+(k//6)*sp) for k in range(36)])
        PP,HH=_s5['P']; f=0 if rel<0 else min(len(PP)-1,int(rel*FPS)); P=PP[f]; am=.022*(rel<0)
        for i,p in enumerate(P):
            c=(p[0]+am*math.sin(t*31+i*2.1),0,zc+p[1]+am*math.cos(t*27+i*1.3)+(.03 if rel<0 else 0))
            if i==20: jball(c,r,max(0,rel)*2.5,0); L=bpy.data.lights.new('pl','POINT'); L.energy=6; L.color=(1,.4,.1); ob('pl',L,(c[0],-.8,c[2]))
            else: ball(c,r,M('#8fd0ff',.25,0,.50))
            if rel>.8 and i<len(HH[f][1]):
                dt=f/FPS-HH[f][1][i]
                if 0<=dt<.30: hp=HH[f][2][i]; RINGS.append(((hp[0],-.1,zc+hp[1]),r,dt/.30))
        w=ease(rel,-.05,.8); x=lerp(1.72,BW/2+.05,w); z1=lerp(zc-BH/2+3.1,zc+BH/2+.05,w)
        if rel>=0: mx=np.array([(max(abs(q[0]) for q in Q),max(q[1] for q in Q)) for Q in PP[:f+1]]).max(0); x=min(BW/2+.05,max(x,mx[0]+r+.06)); z1=min(zc+BH/2+.05,max(z1,zc+mx[1]+r+.06))      # 테두리는 늘 입자보다 바깥
        z0_=zc-BH/2-.05; curve([(-x,-.25,z0_),(x,-.25,z0_),(x,-.25,z1),(-x,-.25,z1)],.045,M((.35,.78,1),.3,0,1.3),True)
        tag('고체' if rel<.15 else '기체',(-2.5,-.5,3.75),88,'#ffd60a',1,1+.2*math.exp(-6*max(0,rel-.15))*(rel>.15)); tag('입자 36개',(1.7,-.5,3.75),80)
        area((-2,-7,3),4,150,(.7,.85,1),(0,0,-1)); view(t-s0(2),s0(4)-s0(2),.0,17.2,.3,.5,h=.7)
    elif t<s0(5)-.35:                                     # 부피는 달라지고 질량은 그대로
        s5_lab(); mist(t,-3.95,1.1,.35); u=t-s0(4)+.35; s5_scale(1,0,g=.8*(.5+.5*math.sin(t*7)) if u>1.9 else 0); q=pop(u,.9); v=pop(u,2.3)
        if q:
            for s in(-1,1): arrow((s*1.0,-1.6,.15),(s*2.35*min(1,q),-1.6,.15),M((.01,.16,1),.4,0,.8),.11)
            tag('부피 커짐',(0,-1.8,1.15),88,'#ffffff',min(1,q),max(.05,q))
        if v: tag('그대로!',(2.95,-1.8,-2.45),80,'#ffd60a',min(1,v),max(.05,v)); LEAD.append(((2.6,-1.8,-2.75),(1.75,-1.5,-3.10),'#ffd60a',min(1,v)))
        view(u,s0(5)-s0(4),-.55,17.2,.35,.7,h=.9)
    elif t<s0(7)-.4:
        if t<s0(6)-.2:                                      # 얼 때 : 대부분 줄고, 물은 커진다 (원본 눈금 물 30→얼음 33칸)
            s5_lab(); mist(t,-3.95,.9,.30); u=t-s0(5)+.35; a=s0(5)+1.0; b=s0(5)+2.7
            for x,nm,k,tt,c0,c1 in((-2.2,'다른 물질',.90,a,(.95,.36,.03),(1,.62,.30)),(2.2,'물',1.10,b,(.03,.34,.95),(.74,.90,1))):
                w=ease(t,tt,tt+.8); H=3.6*lerp(1,k,w); zb=-3.65; tube(zb,zb+5.0,1.45,clear((.96,.99,1),.30),x); curve([(x+1.45*math.cos(q),1.45*math.sin(q),zb+5.0) for q in np.linspace(0,6.2832,60)],.05,M((.55,.80,.92),.15,0,.5),True); cyl((x,0,zb-.28),(x,0,zb),1.75,T_('br3','#b9853a','#e0b05a',3,.18,.34,.95,.02))
                c=tuple(lerp(p,q,w) for p,q in zip(c0,c1)); cyl((x,0,zb+.02),(x,0,zb+H),1.38,mat('fr%d%.2f'%(k>1,w),c,lerp(.08,.55,w),0,c,.25)); curve([(x+1.5*math.cos(q),1.5*math.sin(q),zb+3.6) for q in np.linspace(0,6.28,50)],.035,M('#ffd60a',.5,0,1.6),True)
                tag(nm,(x,-1.7,zb+6.05),76)
                if w>.3: z=zb+3.6; arrow((x,-1.7,z),(x,-1.7,z+(.95 if k>1 else -.95)),M((.01,.16,1),.4,0,.8),.12); tag('얼면 커짐' if k>1 else '얼면 줄어듦',(x,-1.75,z+(1.35 if k>1 else -1.40)),68,'#ffd60a',ease(w,.3,.6))
            view(u,s0(6)-s0(5),.0,17.2,.35,.6,h=.9)
        else:                                               # 물 : 촘촘 / 얼음 : 빈 곳이 많은 구조 (같은 입자 36개)
            s5_lab(-4.6,.40); r=.245; s=.56; Hc=[((i-2.5)*s*1.02+(j%2)*.27-.13,(j-2.5)*s*.92) for j in range(6) for i in range(6)]
            a=.62; hexp=[((i-2.5)*a*3**.5/2,(q-2.5)*a*1.5+a/4*(1 if (i+q)%2 else -1)) for q in range(6) for i in range(6)]      # 이웃 거리가 모두 a 인 벌집 배열 36개
            for x,zc,nm,P,w,h in((-2.35,.1,'물',Hc,3.95,4.0),(2.35,.1,'얼음',hexp,3.6,5.9)):
                box((w+.25,.4,h+.25),(x,.6,zc),T_('sc5','#141a24','#222c3c',4,.25,.45,.4,.04),.15); box((w,.06,h),(x,.37,zc),M('#04101d',.35,.2),.02); curve([(x+a_*w/2,.30,zc+b_*h/2) for a_,b_ in((-1,-1),(1,-1),(1,1),(-1,1))],.025,M((.35,.78,1),.3,0,1.2),True)
                for i,p in enumerate(P):
                    ph=t*8+i*1.9; c=(x+p[0]+.018*math.sin(ph),0,zc+p[1]+.018*math.cos(ph*.9))
                    if i==14: jball(c,r,.3*math.sin(t*2),0)
                    else: ball(c,r,M('#9fdcff' if nm=='얼음' else '#3f9dff',.25,0,.55))
                tag(nm,(x,-.5,zc+h/2+.55),84,'#ffd60a')
            area((-2,-7,3),4,170,(.7,.85,1),(0,0,-1)); view(t-s0(6),s0(7)-s0(6),.0,17.2,.25,.5,h=.7)
    else:                                                 # 예고 : 얼음이 녹는데 온도계가 멈춘다
        u=t-s0(7)+.4; zf=-3.95; s5_lab(zf); mist(t,zf,.8,.25); k=1-.10*u; zb=zf+.05; tube(zb,zb+3.9,2.1,clear((.95,.98,1),.34),-.5); curve([(-.5+2.1*math.cos(q),2.1*math.sin(q),zb+3.9) for q in np.linspace(0,6.2832,60)],.05,M((.55,.80,.92),.15,0,.6),True); cyl((-.5,0,zb+.02),(-.5,0,zb+.5+.35*u),2.02,clear((.60,.86,1),.2,.16,(.10,.45,.95))); random.seed(6)
        for i in range(9): x,y=-.5+random.uniform(-1.15,1.15),random.uniform(-.8,.8); o=box((1.0*k,1.0*k,1.0*k),(x,y,zb+.6+(i//3)*.85*k),gelm((.80,.95,1),.22,.90,.45),.12); o.rotation_euler=(random.random(),random.random(),random.random()*3)
        x=.35; tube(zb+1.2,zb+7.2,.20,clear((.97,.98,1),.5),x,-1.0); ball((x,-1.0,zb+1.1),.33,M((1,.06,.03),.25,0,.9)); cyl((x,-1.0,zb+1.2),(x,-1.0,zb+4.3),.11,M((1,.06,.03),.4,0,1.2)); [box((.22,.03,.035),(x+.36,-1.05,zb+2.2+i*.38),M((.9,.95,1),.5,0,1.2),.005) for i in range(13)]
        e_=1-math.exp(-1.8*max(0,u-.2)); jball((5.6-2.75*e_,-1.2,zf+.02+.55),.55,-(2.75*e_)/.55,0)
        q=pop(u,1.7)
        if q: tag('멈춤?',(-1.75,-1.2,2.35),100,'#ffd60a',min(1,q),max(.05,q)); LEAD.append(((-1.0,-1.2,2.1),(x-.15,-1.1,zb+4.3),'#ffd60a',min(1,q)))
        view(u,3.8,.0,17.2,.35,.8,h=.9)
SC['state5']=dict(f=s5)
# ================= 빛 5 물체의 색 : 밤의 극장 무대 (조명 색이 바뀌면 실제로 그 빛만으로 다시 계산된다) =================
WH=(1,.96,.90); GR=(0,1,.0); RD=(1,.02,.0); BL_=(.02,.10,1)
def mixc(a,b,u): return tuple(x+(y-x)*sm(u) for x,y in zip(a,b))
L5A=Vector((-4.4,3.0,9.0))                        # 빛줄기가 나오는 왼쪽 조명
def l5_stage(c,t,k=1.0,beam=1.0,zf=-3.6,tx=0,aim=None):     # 무대 : 모든 조명이 색 c 하나뿐이다
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(c[0]*.006,c[1]*.006,c[2]*.006,1); bg.inputs[1].default_value=1
    box((44,30,.4),(0,3,zf-.2),T_('stg','#6b4a2e','#a9794c',1.2,.28,.55,0,.12,8,stretch=(.25,2.2,1),fine=6),.02)
    for i in range(24): box((.02,30,.02),(-13.2+i*1.15,3,zf+.004),M('#1b1008',.9),.004)
    cu=T_('cur','#b9b2ab','#efe9e2',1.6,.75,.95,0,.10,6)                          # 막 : 흰 천이라 조명 색을 그대로 띤다
    grid(-16,16,np.linspace(0,26,60),420,lambda X_,Y_:0*X_,cu); o=S.collection.objects[-1]; V=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); x,z=V[:,0].copy(),V[:,1].copy(); V[:,2]=zf+z; V[:,1]=9.5+.45*np.sin(x*3.1+.6*np.sin(x*.7))+.10*np.sin(x*7.3+z*.15); o.data.vertices.foreach_set('co',V.ravel()); o.data.update()
    up=0 if t<s0(2)-.2 else 2.0; bl=M('#0b0c10',.35,.6); cyl((-12,3.2,7.6+up),(12,3.2,7.6+up),.13,bl)
    for i,x in enumerate((-4.4,-1.5,1.5,4.4)):                                     # 무대 조명
        a=Vector((x,3.0,7.0+up)); d=((aim if aim and i==0 else Vector((tx*.8,0,-1.2)))-a).normalized(); cyl(a-d*.55,a+d*.55,.34,bl,.46); cyl(a+d*.53,a+d*.56,.42,M(tuple(max(.02,v) for v in c),.4,0,5)); cyl((x,3.2,7.6+up),(x,3.0,7.0+up),.05,bl)
        if beam:
            def f(A,L):
                g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); L(_mth(A,L,'MULTIPLY',_mapr(A,L,s.outputs[2],zf,7,.0,.075*beam),_mapr(A,L,lw.outputs['Facing'],.15,.95,1,0)),e.inputs[1]); ad=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); return ad.outputs[0]
            o=cyl(a+d*.6,a+d*11,.42,emi(('bm',tuple(round(v,2) for v in c),round(beam,2)),f),2.1); o.visible_shadow=False
    for p,sz,e in(((-5,-7,8),2.2,900),((5,-6,7),2.2,620),((0,5,8.5),4,900),((-3,-9,1),3,120)): area(p,sz,e*k,c,(tx,0,-1.5)); S.collection.objects[-1].visible_glossy=p[2]>5
BER=((0,-1.12),(.16,-1.05),(.36,-.84),(.60,-.50),(.80,-.12),(.92,.24),(.93,.50),(.80,.72),(.54,.84),(.22,.86),(0,.84))
def berry(p,R,u=1,rot=(0,0,0),dark=0):              # PARKTICLE 의 역할 : 딸기. 줄과 p⃗ 는 스스로 빛나지 않는 흰 칠이다
    u=max(0,min(1,u)); e=bpy.data.objects.new('be',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=rot; q=np.linspace(0,1,61); bz=np.array(BER); ti=np.linspace(0,1,len(bz)); w=sm(u)
    def cr(y): 
        out=[]
        for v in q:
            i=min(len(y)-2,int(v*(len(y)-1))); f=v*(len(y)-1)-i; a,b,c,d=y[max(0,i-1)],y[i],y[i+1],y[min(len(y)-1,i+2)]; out.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
        return np.array(out)
    r=(np.sin(q*math.pi)*(1-w)+np.maximum(0,cr(bz[:,0]))*w)*R; z=(-np.cos(q*math.pi)*(1-w)+cr(bz[:,1])*w)*R; r[0]=r[-1]=1e-4
    if u<1: m=mat('bem',mixc((.95,.155,.012),(.80,.010,.008),w),.24,0,(1,.13,.01),.30*(1-w))
    else: m=_m.setdefault(('ber',),mat('ber',(.80,.0035,.004),.26))
    m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.35; ob('be',lathe(list(zip(r,z)),m,72),parent=e)
    rad=lambda zz:float(np.interp(zz,z,r)); wh=M('#fff6ea',.5) if u>=1 else M((1,.72,.45),.4,0,4.2*(1-w)+.0)
    zl=.18*R*w; rr=rad(zl)*1.006; curve([(rr*math.cos(a),rr*math.sin(a),zl) for a in np.linspace(0,2*math.pi,97)[:-1]],R*.026,wh,True,e)
    def f(a,b): zz=.50*R*w+(1-w)*.45*R+b; rq=rad(zz)*1.012; qn=a/max(.2*R,rq); return (rq*math.sin(qn),-rq*math.cos(qn),zz)
    engrave(e,R*.62,f,1-w)
    if u>.55:
        g=ease(u,.55,1); sd=M('#e8c25a',.45); 
        for i in range(120):                                                       # 씨
            zz=(-1.0+1.72*(i+.5)/120)*R; a=i*2.39996; rq=rad(zz)
            if abs(zz-zl)<.075*R or (zz>.12*R and math.cos(a+math.pi/2)>.86 and zz<.86*R): continue
            o=ob('sd',sph(.034*R*g,sd,(1,.5,1.7)),(rq*math.cos(a)*1.0,rq*math.sin(a)*1.0,zz),parent=e); o.rotation_euler=(0,0,a+math.pi/2)
        lf=T_('leaf5','#0d5a12','#2c9a2a',5,.45,.65,0,.25)
        for i in range(9):
            a=i*2*math.pi/9; n=9; vs=[]; 
            for j in range(n+1): v=j/n; L_=.78*R*g*v; h=.86*R+.16*R*math.sin(v*2.6)-.30*R*v**2.2; wd_=.17*R*g*math.sin(math.pi*min(1,.12+.88*v)**.8); vs+=[(L_,-wd_,h),(L_,0,h+.03*R),(L_,wd_,h)]
            me=bpy.data.meshes.new('lf'); me.from_pydata(vs,[],[(j*3+k,j*3+k+1,j*3+k+4,j*3+k+3) for j in range(n) for k in(0,1)]); me.shade_smooth(); ob('lf',me,m=lf,parent=e).rotation_euler=(0,0,a)
        curve([(0,0,.84*R),(.03*R,0,1.05*R),(.12*R,0,1.24*R*g+.0)],.055*R,lf,parent=e)
    return e
def cup(x,y,z,s=1):                                 # 흰 컵
    m=T_('por','#f1efeb','#fbfaf7',2,.16,.24,0,.0); ob('cu',lathe([(.0001,.05),(.52,.05),(.58,0),(.64,.04),(.86,.55),(.95,1.25),(.97,1.62),(.92,1.64),(.89,1.60),(.86,1.2),(.76,.55),(.5,.18),(.0001,.16)],m,72),(x,y,z)).scale=(s,)*3; curve([(x+s*(.90+.52*math.sin(a)),y,z+s*(.92+.46*math.cos(a))) for a in np.linspace(.15,2.95,24)],.085*s,m)
def cactus(x,y,z,s=1):                              # 초록 선인장과 파란 화분 (수업자료 물체)
    ob('po',lathe([(.0001,0),(.55,0),(.72,.85),(.80,.85),(.80,1.05),(.68,1.05),(.66,.9),(.0001,.9)],mat('pot5',(.004,.05,.62),.35),56),(x,y,z)).scale=(s,)*3; gm=mat('cac5',(.006,.33,.012),.55); n=14
    for dx,dz,h,r in((0,.9,1.9,.46),(-.62,1.75,.8,.22),(.62,1.45,.95,.22)):
        vs=[];fs=[];K=18;m=n*6
        for j in range(K+1):
            v=j/K; rr=r*min(1,math.sqrt(max(0,1-max(0,(v-.72)/.28)**2))+.001)
            for i in range(m): a=2*math.pi*i/m; q=rr*(1+.09*math.cos(n*a)); vs.append((q*math.cos(a),q*math.sin(a),h*v))
        fs=[(j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i) for j in range(K) for i in range(m)]; me=bpy.data.meshes.new('ca'); me.from_pydata(vs,[],fs); me.shade_smooth(); ob('ca',me,(x+dx*s,y,z+dz*s),gm).scale=(s,)*3
        if dx: curve([(x,y,z+(dz+.12)*s),(x+dx*s*.8,y,z+(dz-.02)*s),(x+dx*s,y,z+(dz+.12)*s)],.17*s,gm)
def table(z=-2.55,w=4.6):
    m=T_('tb5','#cfc8bf','#efeae3',2,.20,.35,0,.03); ob('tb',lathe([(.0001,-.26),(w*.96,-.26),(w,-.20),(w,-.05),(w*.985,0),(.0001,0)],m,120),(0,.4,z)); cyl((0,.4,z-1.2),(0,.4,z-.26),.42,M('#1a1b20',.3,.8))
def beamray(a,b,c,t,k=1,n=7,r=.05,cut=1.0):         # 빛 한 줄기 : 흐르는 점선 (빛 자체이므로 조명과 관계없이 제 색)
    a,b=Vector(a),Vector(b); D=(b-a).length; cyl(a,a+(b-a)*cut,r*.45,M(c,.4,0,.55*k)).visible_shadow=False
    for i in range(n):
        v=(t*.75+i/n)%1; e=min(cut,v+.45/n)
        if v<cut and e>v: cyl(a+(b-a)*v,a+(b-a)*e,r,M(c,.4,0,2.0*k)).visible_shadow=False
def eye(p,r=.72,look=(-1,0,0)):
    q=(Vector(look)).to_track_quat('Z','Y').to_euler(); e=bpy.data.objects.new('ey',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=q; ob('ey',sph(r,mat('eye5',(.92,.90,.88),.12)),parent=e)
    for rr,h,c in((.46,.012,(.10,.045,.015)),(.22,.03,(.002,.002,.002))): z=math.sqrt(1-rr*rr)*r; ob('ir',lathe([(.0001,r*1.0+h-.02),(rr*r*.6,r*.955+h),(rr*r,z+h)],mat('ir5%.2f'%rr,c,.08),48),parent=e)
def l5(t):
    G0=1.20; G1=s0(1)+1.75
    if t<s0(2)-.2:                                        # 공 → 딸기 → 조명만 바꿨는데 까맣게
        u=ease(t,G0,G0+.14)*(1-ease(t,G1,G1+.5)); c=mixc(WH,GR,u); l5_stage(c,t); table(); cactus(-2.55,.7,-2.55,.92); cup(2.35,.3,-2.55,1.0); T1=.85; p0=(-.05,-.55,-1.12)
        cyl((p0[0],p0[1],-2.55),(p0[0],p0[1],-2.36),.52,T_('por','#f1efeb','#fbfaf7',2,.16,.24,0,.0),.80)
        q=opening(t,(-2.35,-6,1.72),.0128,p0,T1,.70)
        if q: p,r_,sp=q; mu=(t-.48)/.34; (berry(p,r_+(1.12-r_)*sm(mu),mu,(0,sp*(1-sm(mu)),0)) if mu>0 else jball(p,r_,sp,0)); puff(p,.9,(t-.56)/.35)
        else: berry(p0,1.12,1,(0,.05*math.exp(-6*(t-T1))*math.sin(26*(t-T1)),.0))
        v=sm(t/s0(2)); cam((-.35+.7*v,-17.2+1.5*v,.9),(0,0,-.35),56,.35)
    elif t<s0(6)-.3:                                      # 흰빛 속 여러 색 → 빨강만 반사 → 눈 ; 초록 조명에는 빨강이 없다
        gn=t>=s0(5)-.35; c=GR if gn else WH; l5_stage(c,t,.42 if not gn else .60,.25,aim=Vector((-1.10,-1.5,-1.15))); table(-3.0,3.2); p0=(-1.55,-.5,-1.62); R=1.05; berry(p0,R,1,(0,0,0)); cyl((p0[0],p0[1],-3.0),(p0[0],p0[1],-2.76),.52,T_('por','#f1efeb','#fbfaf7',2,.16,.24,0,.0),.80); y=-1.5; hit=Vector((-1.10,y,-1.15)); src=L5A+(hit-L5A).normalized()*.58; nrm=Vector((.80,0,1.0)).normalized()*.23; side=Vector((.9,0,.38)).normalized()*.36
        cs=((RD,-1),(GR,0),(BL_,1)); ey=Vector((3.15,y,1.65)); eye(ey,.80,(hit-ey).normalized()+Vector((0,-.75,0)))
        if not gn:
            a=ease(t,s0(2)-.1,s0(2)+.7); ab=ease(t,s0(3)+1.35,s0(3)+1.9); rf=max(0,min(1,(t-s0(3)-.35)/.80)); fl_=max(0,math.sin((t-s0(4)-.15)*7.5)) if s0(4)+.15<t<s0(4)+1.80 else 0; go=ease(t,s0(4)-.1,s0(4)+.7)
            for c_,i in cs: beamray(src+side*i*.62,hit+side*i*.75,c_,t,1,11,.060,a*(1 if i==-1 or ab<=0 else 1))
            if t>s0(2)+.3: tag('하얀 빛',(-1.35,y,4.35),84,'#ffffff',ease(t,s0(2)+.3,s0(2)+.5))
            if rf>0:
                s_=hit-side*.75; beamray(s_,ey-Vector((.62,0,.42)),RD,t,1.1+1.6*fl_,8,.070+.030*fl_,rf); tag('반사',(1.05,y,-.75),84,'#ff6a55',ease(rf,.4,.8))
                for z_ in(.15,.75,1.35):                      # 눈에 들어오는 순간 반짝
                    v_=(t-s0(4)-z_)/.60
                    if 0<v_<1: RINGS.append((tuple(ey-Vector((.55,.35,.36))),.42,v_))
            if ab>0:
                tag('흡수',(-3.42,y,-1.55),84,'#ffffff',ab); LEAD.append(((-2.86,y,-1.55),(-2.18,y,-1.50),'#ffffff',ab))
                for c_,i in cs[1:]: w_=((t-s0(3)-1.35)*1.4)%1; q_=hit+side*i*.75+Vector((-.20,.0,-.45))*w_; ball((q_[0],y-.02,q_[2]),.12*(1-w_)+.01,M(c_,.4,0,1.6*(1-w_)))
            if go>.6: tag('빨갛게 보여!',(1.70,y,3.05),80,'#ff6a55',ease(go,.6,1))
        else:
            u=t-s0(5)+.35; beamray(src,hit,GR,t,1,11,.075,ease(u,.1,.7)); k_=pop(u,1.9)
            if k_: tag('빨간빛 없음',(1.55,y,-.55),84,'#ff6a55',min(1,k_),max(.05,k_))
            tag('초록 조명',(-1.25,y,4.35),80,'#7cf29a',ease(u,.2,.4)); w_=(u*1.4)%1; ball((hit[0]-.2*w_,y-.02,hit[2]-.45*w_),.12*(1-w_)+.01,M(GR,.4,0,1.6*(1-w_)))
            k2=pop(u,3.0)
            if k2: tag('까맣게!',(1.70,y,3.05),92,'#ffd60a',min(1,k2),max(.05,k2))
        v=sm((t-s0(2))/(s0(6)-s0(2))); cam((-.3+.6*v,-17.2+.5*v,.75),(0,0,.05),56,.45)
    elif t<s0(7)-.35:                                     # 흰 컵은 조명 색 그대로
        u=t-s0(6)+.3; l5_stage(GR,t); table(); cactus(-2.75,1.0,-2.55,.86); berry((-.55,.1,-1.45),.88); cyl((-.55,.1,-2.55),(-.55,.1,-2.38),.42,T_('por','#f1efeb','#fbfaf7',2,.16,.24,0,.0),.66); cup(1.75,-.7,-2.55,1.25)
        k_=pop(u,.8)
        if k_: tag('흰 컵',(1.75,-1.6,.15),84,'#ffffff',min(1,k_),max(.05,k_)); LEAD.append(((1.75,-1.6,-.22),(1.75,-1.6,-1.05),'#ffffff',min(1,k_)))
        view(u,s0(7)-s0(6),-.35,16.6,.35,1.6,x=.25*sm(u/2),h=1.0)
    else:                                                 # 예고 : 빨강, 초록, 파랑 전구뿐인 화면에 노란 바나나?
        u=t-s0(7)+.35; l5_stage((.62,.72,1),t,.20,0); table(-3.0,3.6); box((5.9,.35,4.1),(0,.6,.35),M('#0b0c10',.25,.5),.18); box((5.5,.06,3.7),(0,.40,.35),M((1,.62,.0),.4,0,.95),.04); cyl((0,.8,-3.0),(0,.8,-1.7),.25,M('#0b0c10',.3,.6)); box((2.2,1.2,.12),(0,.7,-2.94),M('#0b0c10',.3,.6),.05); area((0,-.6,.35),3,90,(1,.62,.05),(0,-5,-2))
        for i,(c_,nm) in enumerate(((RD,'빨강'),(GR,'초록'),(BL_,'파랑'))): q_=pop(u,.9+.22*i); x=-1.5+1.5*i; (ball((x,-1.2,-1.95),.36*q_,M(c_,.25,0,1.7)) if q_>.02 else None)
        q_=pop(u,2.5)
        if q_: tag('노란색?',(0,-.2,.45),130,'#ffffff',min(1,q_),max(.05,q_))
        e_=1-math.exp(-1.6*max(0,u-.3)); jball((-5.6+2.75*e_,-1.9,-3.0+.52),.50,(2.75*e_)/.50,0); view(u,4.2,-.2,17.2,.35,.8,h=.9)
SC['light5']=dict(f=l5)
# ================= 특성 3 기체의 용해도 : 한여름 바닷가, 똑같은 콜라 두 병 =================
COLA=(.055,.012,.004); FOAM=(.95,.80,.60)
def p3_beach(zf=-3.2,t=0,k=1.0,sun=True):
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.32,.55,.85,1); bg.inputs[1].default_value=.42*k
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[2],-1.2,17,0,1),((0,(.55,.80,.92)),(.22,(.16,.47,.80)),(1,(.015,.12,.42)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.80*k; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,60,-20),(60,60,-20),(60,60,50),(-60,60,50)],emi(('p3sky',k),f))
    sea=T_('sea3','#07587a','#16a3b4',.55,.08,.22,0,.22,8,stretch=(.35,1.6,1)); box((140,44,.2),(0,36,zf-1.35),sea,.0)
    fo=M((.9,.97,1),.6,0,.35)
    for j in range(3): curve([(x,14.6+j*1.5+.35*math.sin(x*.7+j*2+t*.6),zf-1.22) for x in np.linspace(-22,22,80)],.07-.015*j,fo)
    sand=T_('snd3','#b88a55','#e6c692',1.3,.85,.98,0,.30,9,fine=9); box((80,18,.3),(0,6,zf-1.45),sand,.0)
    wood=T_('wd3','#8a552a','#c98a4c',1.1,.38,.62,0,.14,8,stretch=(.22,2.4,1),fine=6)
    for i in range(4): box((26,1.42,.26),(0,-2.35+i*1.48,zf-.13),wood,.04)
    [box((26,.24,1.36),(0,-3.10,zf-.70-1.38*i),wood,.03) for i in range(8)]; box((26,.1,14),(0,-2.92,zf-7.2),M('#5a3217',.7),.0)
    for x,y,h,l in((-6.6,11,10.5,1.3),(7.4,13,12.0,-1.5)):                          # 야자수
        P=[(x+l*(v**2),y,zf-1.3+h*v) for v in np.linspace(0,1,12)]; curve(P,.20,T_('tr3','#4b3420','#7e5c3a',5,.8,.95,0,.3)); lf=mat('pl3',(.02,.17,.035),.5)
        for i in range(9):
            a=i*2*math.pi/9+.3; L_=3.4; n=10; vs=[]
            for j in range(n+1): v=j/n; d=L_*v; w=.42*math.sin(math.pi*min(1,.08+.92*v)**.8); c_=(P[-1][0]+d*math.cos(a),y+d*math.sin(a),P[-1][2]+.75*math.sin(v*2.2)-1.9*v*v+.03*math.sin(t*1.3+i)); vs+=[(c_[0]-w*math.sin(a),c_[1]+w*math.cos(a),c_[2]-.18*w),c_,(c_[0]+w*math.sin(a),c_[1]-w*math.cos(a),c_[2]-.18*w)]
            me=bpy.data.meshes.new('pf'); me.from_pydata(vs,[],[(j*3+q,j*3+q+1,j*3+q+4,j*3+q+3) for j in range(n) for q in(0,1)]); me.shade_smooth(); ob('pf',me,m=lf)
    if sun:
        L=bpy.data.lights.new('sun','SUN'); L.energy=2.7*k; L.angle=.03; L.color=(1,.93,.80); o=ob('sun',L,(0,0,10)); o.rotation_euler=(Vector((.55,.75,-1.0))).to_track_quat('-Z','Y').to_euler()
    area((-5,-9,5),5,330*k,(.95,.97,1),(0,0,-1))
BOT=((.0001,0),(.56,0),(.64,.06),(.67,.20),(.66,1.0),(.67,1.9),(.62,2.25),(.44,2.65),(.27,2.98),(.225,3.25),(.225,3.52),(.265,3.55),(.265,3.66),(.215,3.68))
def spl(P,n=70):                                     # 매끈한 병 윤곽
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(P),axis=0).T))]; q=np.linspace(0,d[-1],n); return [(float(np.interp(v,d,[p[0] for p in P])),float(np.interp(v,d,[p[1] for p in P]))) for v in q]
def bottle(x,y,z,t,lv=2.75,cap=1,bub=0,s=1.0,cold=False,seed=1):
    pr=spl(BOT); ob('bo',lathe(pr,clear((.93,.99,.97),.42),72),(x,y,z)).scale=(s,)*3
    li=[(max(.0001,r-.035),zz+.03) for r,zz in pr if zz<lv]; li.append((li[-1][0],lv)); li.append((.0001,lv)); ob('li',lathe(li,mat('cola',COLA,.10,0,(.42,.10,.02),.10),72),(x,y,z)).scale=(s,)*3
    curve([(x+s*(li[-2][0])*math.cos(a),y+s*(li[-2][0])*math.sin(a),z+s*lv) for a in np.linspace(0,6.2832,40)],.018*s,M((.75,.36,.12),.3,0,.4))
    lb=mat('lb3',(.95,.93,.88),.45); ob('lb',lathe([(.676,.92),(.686,.94),(.686,1.72),(.676,1.74)],lb,72),(x,y,z)).scale=(s,)*3
    for zz in(1.0,1.66): curve([(x+s*.69*math.cos(a),y+s*.69*math.sin(a),z+s*zz) for a in np.linspace(0,6.2832,60)],.016*s,M((.02,.30,.62),.4,0,.15))
    tx=text('콜라',.46*s,(x,y-.70*s,z+1.31*s),mat('lt3',(.55,.02,.01),.4),.004)
    if cap: capat((x,y,z+3.70*s),s)
    rg=random.Random(seed)
    for i in range(bub):                                                            # 병 속에서 올라오는 기포
        a=rg.uniform(-1.25,1.25); v=(rg.random()+t*rg.uniform(.35,.75))%1; zz=.1+(lv-.12)*v; r=float(np.interp(zz,[p[1] for p in pr[:60]],[p[0] for p in pr[:60]]))+.004
        if .90<zz<1.76: continue
        ball((x+s*r*math.sin(a),y-s*r*math.cos(a),z+s*zz),s*rg.uniform(.018,.040),M((1,.86,.66),.2,0,.45))
    if cold:
        for i in range(70): a=rg.uniform(-1.5,1.5); zz=rg.uniform(.1,3.0); r=float(np.interp(zz,[p[1] for p in pr[:60]],[p[0] for p in pr[:60]]))+.004; ball((x+s*r*math.sin(a),y-s*r*math.cos(a),z+s*zz),s*rg.uniform(.012,.030),clear((.97,.99,1),.55,.12,(.8,.95,1)),(1,.6,1.2))
def capat(p,s=1,rot=(0,0,0)):
    n=84; pr=((.0001,.11),(.20,.11),(.27,.07),(.31,-.09)); vs=[]
    for j,(r,z) in enumerate(pr):
        for i in range(n): a=2*math.pi*i/n; q=r*(1+(.05*math.cos(21*a) if j==3 else 0)); vs.append((q*math.cos(a),q*math.sin(a),z))
    me=bpy.data.meshes.new('cp'); me.from_pydata(vs,[],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(3) for i in range(n)]); me.shade_smooth(); o=ob('cp',me,p,mat('cap3',(.02,.32,.62),.25,.75)); o.scale=(s*1.02,)*3; o.rotation_euler=rot
def gush(x,y,z,u,s=1.0,k=1.0,seed=5):                # 넘치는 거품 : 위로 솟는 덩어리 + 병을 타고 흐르는 거품
    if u<=0: return
    rg=random.Random(seed); m=mat('foam3',FOAM,.42,0,(1,.75,.48),.10); top=z+3.68*s; h=k*2.1*min(1,u*3.2)*(.80+.20*math.exp(-u*.5)+.05*math.sin(u*13)); n=46
    pr=[]; 
    for j in range(n+1):
        v=j/n; r=(.21+.30*v**1.4*(1+.10*math.sin(9*v-u*14)))*(1 if v<.86 else math.sqrt(max(0,1-((v-.86)/.14)**2))+.001); pr.append((r*s,h*v))
    o=ob('gu',lathe(pr,m,48),(x,y,top-.05)); me=o.data; V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); a=np.arctan2(V[:,1],V[:,0]); q=1+.13*np.sin(3*a+V[:,2]*5-u*17)+.08*np.sin(7*a-V[:,2]*9+u*23); V[:,:2]*=q[:,None]; me.vertices.foreach_set('co',V.ravel()); me.update()
    for i in range(int(230*k)):                                                     # 튀는 거품 방울
        life=rg.uniform(.75,1.25); ph=(u*1.05+i/230*3)%life if u>life else u*1.05-rg.random()*.5
        if ph<0: continue
        a=rg.uniform(0,6.283); vh=rg.uniform(.25,1.5)*s; v0=rg.uniform(4.2,7.4)*math.sqrt(k); zz=top+v0*ph-6.2*ph*ph; X=x+vh*ph*math.cos(a)+.2*s*math.cos(a); Y=y+vh*ph*math.sin(a)*.7
        if zz<z+.06 or (Y<y and abs(X-x)<.74*s and .84*s<zz-z<1.82*s): continue
        ball((X,Y,zz),s*rg.uniform(.035,.135)*(1-.35*ph),m)
    d=min(1,max(0,(u-.18)/.75)); pb=spl(BOT); zt=3.60; zb=zt*(1-d)
    if d>0:                                                                           # 병 겉을 타고 내려오는 거품
        for i in range(int(420*k)):
            a=rg.uniform(-2.0,2.0); st=rg.uniform(.55,1.0); lo=zt*(1-d*st); zz=rg.uniform(lo,zt); r=float(np.interp(zz,[p[1] for p in pb[:62]],[p[0] for p in pb[:62]]))+.03
            q_=rg.uniform(.04,.105)
            if .84<zz<1.82 and abs(a)<1.35: continue
            ball((x+s*r*math.sin(a),y-s*r*math.cos(a),z+s*zz),s*q_,m)
    if d>=1:
        g=min(1,(u-.93)/1.6)
        for i in range(int(190*g)): a=rg.uniform(0,6.283); R_=(.62+1.15*g*rg.random()**.6)*s; ball((x+R_*math.cos(a)*1.15,y+R_*math.sin(a)*.75,z+.02),s*rg.uniform(.05,.14),m,(1,1,.5))
def icebox(x,y,z,s=1.0,h=1.55,n=26,seed=2):          # 얼음 통
    ob('ib',lathe([(.0001,0),(1.08*s,0),(1.22*s,h*s),(1.27*s,h*s),(1.25*s,(h+.05)*s)],clear((.90,.97,1),.36),64),(x,y,z)); curve([(x+1.25*s*math.cos(a),y+1.25*s*math.sin(a),z+h*s) for a in np.linspace(0,6.2832,60)],.035*s,M((.75,.90,1),.15,0,.4),True); rg=random.Random(seed); m=gelm((.70,.90,1),.24,.95,.45)
    for i in range(n):
        a=i*2.39996; zz=.22+(h+.02)*(i/n); R_=.88+.10*zz/h; o=box((.36*s,)*3,(x+s*R_*math.cos(a),y+s*R_*math.sin(a),z+s*zz),m,.05*s); o.rotation_euler=(rg.random()*3,rg.random()*3,rg.random()*3)
def _esc(n,w,lv,top,v,pe,T,seed,r=.17,mark=3):       # 물속 이산화 탄소 입자 : 물 표면에 닿으면 확률 pe 로 빠져나간다
    rg=np.random.default_rng(seed); P=[]
    while len(P)<n:
        p=np.array([rg.uniform(-w/2+r,w/2-r),rg.uniform(r,lv-r)])
        if all(np.hypot(*(p-q))>2.3*r for q in P): P.append(p)
    P=np.array(P); a=rg.uniform(0,6.283,n); V=v*np.c_[np.cos(a),np.sin(a)]; O=np.zeros(n,bool); out=[]; sb=8; dt=1/FPS/sb
    for f in range(int(T*FPS)+2):
        out.append((P.copy(),O.copy()))
        for _ in range(sb):
            P=P+V*dt; o=np.abs(P[:,0])>w/2-r; V[o,0]=-np.sign(P[o,0])*np.abs(V[o,0]); P[o,0]=np.sign(P[o,0])*(w/2-r); o=P[:,1]<r; V[o,1]=np.abs(V[o,1]); P[o,1]=r
            for i in np.where(~O&(P[:,1]>lv-r)&(V[:,1]>0))[0]:
                if rg.random()<pe and f>8: O[i]=True; V[i]=[V[i,0]*.35,max(1.6,abs(V[i,1]))]
                else: V[i,1]=-abs(V[i,1]); P[i,1]=lv-r
            for i in range(n):
                for j in range(i+1,n):
                    if O[i] or O[j]: continue
                    d=P[j]-P[i]; q=np.hypot(*d)
                    if 1e-6<q<2*r:
                        u=d/q; rv=(V[i]-V[j])@u
                        if rv>0: V[i]-=rv*u; V[j]+=rv*u
                        P[i]-=u*(2*r-q)/2; P[j]+=u*(2*r-q)/2
    return out
_p3={}
def p3(t):
    zf=-3.2
    if t<s0(2)-.2:                                          # 공이 쿵 → 두 병이 동시에 열린다 : 미지근한 쪽만 넘친다
        p3_beach(zf,t); T1=.85; p0=(0,-1.55,zf+.50); u=t-T1; bx=1.95
        for x,cold in((-bx,0),(bx,1)):
            bottle(x,0,zf+(.12 if cold else 0),t,2.75 if cold or u<0 else max(2.0,2.75-.35*u),u<0,(10 if cold else 34) if u>0 else 3,1.0,cold,3+cold)
            if u>=0:
                w=u; zz=zf+3.7+6.0*w-5.2*w*w; X=x+(-1.0 if x<0 else .9)*w
                if w<1.35: capat((X,-.6*w,zz),1,(7*w,5*w,0))
        icebox(bx,0,zf); gush(-bx,0,zf,u)
        if u>.05:                                          # 차가운 쪽 : 살짝 올라오는 기포뿐
            rg=random.Random(8)
            for i in range(9): v=(u*.9+i/9)%1; ball((bx+rg.uniform(-.13,.13),-.05,zf+.12+3.55+.42*v),.035*(1-v)+.008,M((1,.9,.75),.2,0,.5))
        q=opening(t,(-2.35,-6,2.10),.0128,p0,T1,.50)
        if q: jball(q[0],q[1],q[2],0)
        else: b=abs(math.sin(u*7))*math.exp(-3.5*u)*.45; jball((p0[0],p0[1],p0[2]+b),.50,.6*(1-math.exp(-2*u)),0)
        a=ease(t,1.25,1.5); tag('미지근한 콜라',(-bx,-1.9,zf-.30),58,'#ff9a6b',a); tag('차가운 콜라',(bx,-1.9,zf-.30),58,'#8fe0ff',a)
        view(t,s0(2),-.45,17.4,.35,1.2,h=1.3)
    elif t<s0(4)-.3:                                        # 크게 본 병 속 : 녹아 있던 기체가 기포로
        p3_beach(-6.2,t,.62); S_=3.1; bz=-6.2; u=t-s0(3)-.75; lv=2.62; y=0; pr=spl(BOT)
        ob('bo',lathe(pr,clear((.93,.99,.97),.42),96),(0,y,bz)).scale=(S_,)*3; li=[(max(.0001,r-.03),zz) for r,zz in pr if zz<lv]; li+=[(li[-1][0],lv),(.0001,lv)]; o=ob('li',lathe(li,mat('colb',(.13,.030,.008),.12,0,(.42,.12,.03),.22),96),(0,y,bz)); o.scale=(S_,S_*.25,S_)
        R_=lambda z:float(np.interp((z-bz)/S_,[p[1] for p in pr[:62]],[p[0] for p in pr[:62]]))*S_
        if 'D' not in _p3:
            rg=np.random.default_rng(5); P=[]
            while len(P)<26:
                z=rg.uniform(-2.9,1.75); x=rg.uniform(-1,1)*(R_(z)-.35)
                if all(math.hypot(x-a,z-b)>.52 for a,b in P): P.append((x,z))
            i0=min(range(26),key=lambda i:math.hypot(P[i][0]+.35,P[i][1]+.55)); C=[(-.95,-1.9),(.85,-1.3),(-.30,-.5),(.55,.55),(-.6,.9)]; _p3['D']=(P,i0,C)
        P,i0,C=_p3['D']; pc=M((.80,.90,1),.25,0,.55); ys=-.9
        own=[min(range(5),key=lambda c:math.hypot(P[i][0]-C[c][0],P[i][1]-C[c][1])) for i in range(26)]; cnt={}
        for i,(x,z) in enumerate(P):
            c=own[i]; k_=cnt.get(c,0); cnt[c]=k_+1; ph=t*2.2+i*1.7; X,Z=x+.07*math.sin(ph),z+.07*math.cos(ph*.8); g=ease(u,.15+.16*(4-c),.75+.16*(4-c)) if k_<4 else 0; ub=max(0,u-(.75+.16*(4-c))); cz=C[c][1]+.35*ub+1.05*ub*ub; cx=C[c][0]*(1-min(1,ub*.45))
            a=k_*1.571+t*1.5; ov_=max(0,cz-4.75); cz=min(cz,4.75)+.38*math.tanh(ov_/.38); X=lerp(X,cx+.20*math.cos(a)+(1 if (k_+c)%2 else -1)*ov_*(.75+.22*k_),g); dr=ov_*(.10+.26*((k_+c*1.7)%4)); Z=lerp(Z,cz+.20*math.sin(a)*math.exp(-ov_)-(dr if (k_+c)%2 else min(dr,.42)),g)
            if abs(X)>5.6: continue
            if i==i0: jball((X,ys-.12,Z),.23,t*1.5,0); L=bpy.data.lights.new('pl','POINT'); L.energy=5; L.color=(1,.4,.1); ob('pl',L,(X,ys-1.0,Z))
            else: ball((X,ys,Z),.155,pc)
        for c in range(5):
            tb=.45+.16*(4-c); g=ease(u,tb,tb+.35); ub=max(0,u-(.75+.16*(4-c)))
            if g>0: cz=C[c][1]+.35*ub+1.05*ub*ub; cx=C[c][0]*(1-min(1,ub*.45)); po_=1-sm((cz-4.70)/.45); po_>.02 and ball((cx,ys-.02,min(cz,5.0)),.52*g*(1+.06*ub)*po_,clear((.99,.99,1),.62,.07,(.9,.96,1)))
        if u>0:
            rg=random.Random(4)
            for i in range(34):
                v=(u*rg.uniform(.45,.8)-rg.random()*.8)
                if v>0: v%=1; z=-4.6+6.4*v; x=rg.uniform(-.85,.85)*(R_(z)-.15); ball((x,ys+.2,z),.03+.05*v,clear((1,.97,.92),.6,.25,(1,.9,.75)))
        w=max(0,u); zz=bz+3.70*S_+.9*w-5.5*w*w; capat((-8*w,0,zz),S_,(0,-1.5*w,0)) if w<.85 else None
        if t<s0(3)-.1: tag('이산화 탄소',(0,-1.6,-3.55),84,'#ffffff',ease(t,s0(2)+.5,s0(2)+.8)); LEAD.append(((.25,-1.6,-3.15),(P[i0][0]*.6,-1.3,P[i0][1]-.75),'#ffffff',ease(t,s0(2)+.6,s0(2)+.9)))
        k_=pop(u,.60)
        if k_: tag('압력 낮아짐',(-2.45,-1.6,3.65),72,'#8fe0ff',min(1,k_),max(.05,k_))
        k2=pop(u,1.9)
        if k2: tag('기포',(2.35,-1.6,.6),92,'#ffd60a',min(1,k2),max(.05,k2))
        view(t-s0(2),s0(4)-s0(2),-.35,17.2,.3,.6,h=.7)
    elif t<s0(5)-.3:                                        # 입자 : 차가움과 따뜻함 (같은 수 16개에서 시작)
        p3_beach(-4.4,t,.55); u=t-s0(4)+.3; W_,lv=3.45,3.55; z0=-2.95; H_=5.9
        for x,nm,v,pe,sd,col,hx_ in((-2.12,'차가운 콜라',.75,.07,11,(.20,.62,1),'#8fe0ff'),(2.12,'따뜻한 콜라',2.5,.42,11,(1,.36,.08),'#ff9a6b')):
            if nm not in _p3: _p3[nm]=_esc(16,W_,lv,H_,v,pe,s0(5)-s0(4)+.6,sd)
            P,O=_p3[nm][min(len(_p3[nm])-1,int(u*FPS))]
            box((W_+.35,.4,H_+.35),(x,.6,z0+H_/2),M('#101a28',.4,.3),.14); box((W_,.06,H_),(x,.37,z0+H_/2),M('#3d6684',.6),.02); box((W_,.05,lv),(x,.31,z0+lv/2),mat('lq3',(.10,.026,.008),.3,0,(.42,.12,.03),.30),.0); curve([(x-W_/2,.22,z0+lv),(x+W_/2,.22,z0+lv)],.035,M((1,.70,.38),.4,0,1.2)); curve([(x-W_/2,.22,z0+H_),(x-W_/2,.22,z0),(x+W_/2,.22,z0),(x+W_/2,.22,z0+H_)],.045,M(col,.4,0,1.3))
            hot=_p3[nm]; te=[next((f for f,q in enumerate(hot) if q[1][i]),9999)/FPS for i in range(16)]; mk=min(range(16),key=lambda i:abs(te[i]-3.3)) if x>0 else -1
            for i in range(16):
                p=P[i]
                f_=1-sm((p[1]-H_-.35)/.45)
                if f_<.03: continue
                c=(x+p[0],0,z0+p[1])
                if i==mk: jball(c,.23*f_,u*2,0)
                else: ball(c,.17*f_,M((.80,.90,1),.25,0,.55))
            tag(nm,(x,-.5,z0-.52),68,hx_)
        k_=pop(u,2.9)
        if k_: tag('더 많이 빠져나가!',(1.55,-.9,z0+H_+1.42),70,'#ffd60a',min(1,k_),max(.05,k_))
        view(u,s0(5)-s0(4),-.15,17.2,.25,.5,h=.7)
    elif t<s0(6)-.3:                                        # 녹는 양 막대 (물 100 g, 1기압 : 0℃ 0.34 / 20℃ 0.17 / 60℃ 0.06 g)
        p3_beach(zf,t,.62); u=t-s0(5)+.3; M_=lerp(s0(5),s1(5),.60)
        A_=t<M_; bars=((-2.35,.34,'0℃',(.05,.45,1)),(0,.17,'20℃',(.85,.55,.10)),(2.35,.06,'60℃',(1,.13,.03))) if A_ else ((-1.6,.17,'1기압',(.85,.55,.10)),(1.6,.34,'2기압',(.10,.75,.35))); v=u if A_ else t-M_
        for i,(x,a,nm,c) in enumerate(bars):
            h=max(.03,a*13.6*ease(v,.15+.22*i,.65+.22*i)); cyl((x,0,zf),(x,0,zf+.10),.98,M('#e9eef4',.3,.2)); cyl((x,0,zf+.10),(x,0,zf+.10+h),.76,mat('bar%s'%nm,c,.22,0,c,.30)); tube(zf+.1,zf+5.2,.80,clear((.95,.99,1),.30),x)
            tag(nm,(x,-1.7,zf-.55),76)
        tag('녹는 양 (이산화 탄소)',(0,-1.0,zf+6.35),66); k_=pop(v,1.35)
        if k_: tag('뜨거울수록 적게' if A_ else '세게 누를수록 많이',(0.9 if A_ else -1.0,-1.6,zf+4.65),72,'#ffd60a',min(1,k_),max(.05,k_))
        jball((3.7 if A_ else 3.6,-1.5,zf+.42),.42,-t*.4,0); view(u,s0(6)-s0(5),-.35,17.4,.3,.6,h=1.1)
    elif t<s0(7)-.3:                                        # 차가운 콜라 : 녹아 있는 이산화 탄소가 많다
        p3_beach(zf,t); u=t-s0(6)+.3; icebox(0,0,zf,1.35); bottle(0,0,zf+.15,t,2.75,u<.55,16,1.32,True,4); w=u-.55
        if 0<=w<1.2: capat((.9*w,-.5*w,zf+.15+3.7*1.32+5.6*w-5.2*w*w),1.32,(6*w,4*w,0))
        if w>0:
            rg=random.Random(3)
            for i in range(46):
                ph=(w*1.1+i/46)%1; a=rg.uniform(-1,1); X=a*(.10+.75*ph); ball((X,-.1,zf+5.0+1.25*ph*(1-.5*abs(a))),.045*(1-ph)+.006,M((1,.95,.85),.2,0,.9))
        k_=pop(u,1.35)
        if k_: tag('톡!',(1.75,-1.4,2.75),130,'#ffd60a',min(1,k_),max(.05,k_))
        jball((-2.55,-1.2,zf+.62+.35*abs(math.sin(u*5))*math.exp(-u*.7)),.62,.3*u,0); view(u,s0(7)-s0(6),-.25,17.0,.4,.9,h=1.1)
    else:                                                   # 예고 : 얼음 하나와 얼음 산, 녹는 온도는?
        p3_beach(zf,t); u=t-s0(7)+.3; m=gelm((.70,.90,1),.24,.95,.45); rg=random.Random(6)
        ob('pt',lathe([(.0001,0),(.9,0),(1.2,.12),(1.22,.16),(.0001,.10)],M('#f3f5f8',.2),64),(-2.4,0,zf)); ob('pt',lathe([(.0001,0),(1.5,0),(2.05,.14),(2.08,.18),(.0001,.10)],M('#f3f5f8',.2),64),(1.65,0,zf)); box((.85,)*3,(-2.4,0,zf+.55),m,.10).rotation_euler=(0,0,.5)
        for lay,(n,R_) in enumerate(((9,1.15),(6,.75),(3,.38),(1,0))):
            for i in range(n): a=i*2*math.pi/n+lay*.5; box((.80,)*3,(1.65+R_*math.cos(a),R_*math.sin(a),zf+.52+lay*.72),m,.10).rotation_euler=(rg.random()*.3,rg.random()*.3,rg.random()*3)
        for x,z in((-2.4,2.0),(1.65,4.35)): k_=pop(u,1.5+(x>0)*.3); (tag('? ℃',(x,-1.2,zf+z),110,'#ffd60a',min(1,k_),max(.05,k_)) if k_ else None)
        e_=1-math.exp(-1.6*max(0,u-.3)); jball((-5.8+4.7*e_,-1.75,zf+.45),.45,(4.7*e_)/.45,0); view(u,4,-.3,17.2,.35,.8,h=1.1)
SC['prop3']=dict(f=p3)
# ================= 동물 6 혈액순환 : 몸속을 비추는 붉은 방, 두 갈래로 이어진 한 바퀴 =================
_a6={}
def _cr(P,n=14):                                     # 매끈한 길 (캐트멀-롬)
    P=[np.array(p,float) for p in P]; Q=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(Q)-2):
        for j in range(n):
            u=j/n; a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(o+[P[-1]])
class Way:
    def __init__(s,P): s.P=_cr(P); s.d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.P,axis=0),axis=1))]; s.L=s.d[-1]
    def __call__(s,u): q=min(1,max(0,u))*s.L; return tuple(float(np.interp(q,s.d,s.P[:,k])) for k in range(3))
# 마주 본 사람 : 화면 오른쪽이 그 사람의 왼쪽 → 좌심실·좌심방은 화면 오른쪽
SEG=dict(ao=[(.72,-.1,-.55),(1.55,-.1,-1.0),(2.75,0,-.95),(3.05,0,-1.75),(2.75,0,-2.55),(1.95,0,-2.70)],bo=[(1.95,0,-2.70),(1.0,0,-2.70),(-1.0,0,-2.70),(-1.95,0,-2.70)],vc=[(-1.95,0,-2.70),(-2.75,0,-2.55),(-3.05,0,-1.6),(-2.85,0,.1),(-2.0,0,.72),(-.78,-.1,.62)],hr=[(-.78,-.1,.62),(-.80,-.15,.05),(-.62,-.2,-.55)],pa=[(-.62,-.2,-.55),(-.28,-.55,.15),(-.22,-.60,.95),(-.75,-.35,1.50),(-1.9,0,1.62),(-2.55,0,2.0),(-2.35,0,2.52),(-1.75,0,2.62)],lu=[(-1.75,0,2.62),(-.8,0,2.62),(.8,0,2.62),(1.75,0,2.62)],pv=[(1.75,0,2.62),(2.35,0,2.52),(2.55,0,1.95),(1.95,0,1.25),(.80,-.1,.68)],hl=[(.80,-.1,.68),(.82,-.15,.10),(.72,-.1,-.55)])
ORD=('ao','bo','vc','hr','pa','lu','pv','hl'); WAY={k:Way(v) for k,v in SEG.items()}
CUM=dict(zip(ORD,np.r_[0,np.cumsum([WAY[k].L for k in ORD])][:-1])); LTOT=sum(WAY[k].L for k in ORD)
def sat(k,u=0): return (CUM[k]+u*WAY[k].L)/LTOT       # 어느 구간의 어디 → 한 바퀴 속 자리(0~1)
def whereis(s):
    q=(s%1)*LTOT
    for k in ORD:
        if q<=CUM[k]+WAY[k].L: return k,(q-CUM[k])/WAY[k].L
    return 'hl',1.0
def rich(s):                                          # 산소가 많은 정도 : 온몸에서 줄고 폐에서 늘어난다
    k,u=whereis(s); return 1.0 if k in('ao','pv','hl') else 0.0 if k in('vc','hr','pa') else 1-sm((u-.25)/.5) if k=='bo' else sm((u-.25)/.5)
def wpos(s,br=0):
    k,u=whereis(s); x,y,z=WAY[k](u)
    if k in('bo','lu') and br: z+=br*max(0,math.sin(math.pi*u))**.7*(.62 if k=='bo' else .50)
    return x,y,z
def bcol(v): return lerp(.26,.88,v),lerp(.008,.035,v),lerp(.018,.030,v)
def bmat(v): v=round(v*5)/5; c=bcol(v); return mat('bl%.1f'%v,c,.34,0,c,.35+.55*v)
def rbc(p,r,m,rot=(0,0,0)):                           # 적혈구 : 가운데가 오목한 원반
    if 'rbc' not in _s: _s['rbc']=lathe([(.0001,-.05),(.22,-.07),(.44,-.17),(.68,-.29),(.88,-.24),(1.0,0),(.88,.24),(.68,.29),(.44,.17),(.22,.07),(.0001,.05)],None,20)
    o=bpy.data.objects.new('rb',_s['rbc']); S.collection.objects.link(o); o.location=p; o.scale=(r,)*3; o.rotation_euler=rot
    o.material_slots[0].link='OBJECT'; o.material_slots[0].material=m; return o
JD=((0,.020),(.14,.026),(.27,.060),(.38,.135),(.49,.245),(.60,.335),(.70,.370),(.80,.350),(.89,.275),(.96,.150),(1.0,0))   # 적혈구 반쪽의 두께 : 가운데가 오목하다
def jcell(p,r,rot=(0,0,0),ox=4,sp=0,u=1):            # 적혈구가 된 공 : 붉은 주황, 오목한 가운데에 p⃗. u : 0 공 → 1 적혈구
    e=bpy.data.objects.new('jc',None); S.collection.objects.link(e); e.location=p; w=sm(u); e.rotation_euler=(rot[0]+.46*w,rot[1],rot[2]+.58*w); k=round(w*12)/12
    n=25; q=np.linspace(0,1,n); D=np.array(JD); d=np.r_[0,np.cumsum(np.hypot(*np.diff(D,axis=0).T))]; a=q*math.pi/2; X=(1-w)*np.sin(a)+w*np.interp(q*d[-1],d,D[:,0]); Z=(1-w)*np.cos(a)+w*np.interp(q*d[-1],d,D[:,1]); X[0]=1e-4; Z[-1]=0
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); sp_=A('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sp_.inputs[0]); h=_mth(A,L,'SQRT',_mth(A,L,'ADD',_mth(A,L,'MULTIPLY',sp_.outputs[0],sp_.outputs[0]),_mth(A,L,'MULTIPLY',sp_.outputs[1],sp_.outputs[1])),0); mix=lambda c1,c2:tuple(x+(y-x)*k for x,y in zip(c1,c2)); c0=(.95,.155,.012)
        c=ramp(A,L,h,((0,mix(c0,(.20,.006,.002))),(.30,mix(c0,(.30,.010,.003))),(.60,mix(c0,(.92,.090,.012))),(1,mix(c0,(.72,.045,.007))))); b=A('ShaderNodeBsdfPrincipled'); L(c.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.24; b.inputs['Coat Weight'].default_value=.5; L(c.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=lerp(.30,.10,k); return b.outputs[0]
    pr=[(x,-z) for x,z in zip(X,Z)]+[(x,z) for x,z in zip(X[::-1][1:],Z[::-1][1:])]; o=ob('jcb',lathe(pr,emi(('jc',k),f),64),parent=e); o.scale=(r,)*3; o.rotation_euler=(math.pi/2,0,0); dep=lambda h:float(np.interp(h,X,Z))
    curve([(r*1.004*math.cos(b),0,r*1.004*math.sin(b)) for b in np.linspace(0,6.2832,73)[:-1]],r*.030,M((1,.62,.30),.4,0,3.6),True,e); engrave(e,r*lerp(1.05,1.12,w),lambda a_,b_:(a_,-r*(dep(min(.98,math.hypot(a_,b_)/r))+.018),b_),.75)
    for i in range(4):
        if i<math.ceil(ox-1e-6): a=sp+i*math.pi/2+.785; k_=min(1,ox-i); ob('ox',sph(r*.20*max(.05,k_),OX()),(r*1.12*math.cos(a),-r*.05,r*1.12*math.sin(a)),parent=e)
    L_=bpy.data.lights.new('jl','POINT'); L_.energy=5.5*(r/.42)**1.6; L_.shadow_soft_size=.12; L_.color=(1,.80,.66); ob('jl',L_,(p[0]-1.9*r,p[1]-1.7*r,p[2]+2.3*r)).visible_glossy=False; return e
def OX(): return M((.72,.93,1),.22,0,1.3)
def meta(key,balls,m,res=.13,loc=(0,0,0),sc=1.0):     # 둥근 덩어리들을 하나로 매끈하게 잇기
    if key not in _a6:
        d=bpy.data.metaballs.new('mb'); d.resolution=d.render_resolution=res; d.threshold=.35
        for x,y,z,rx,ry,rz in balls: e=d.elements.new(); e.type='ELLIPSOID'; e.co=(x,y,z); e.radius=1.45; e.size_x,e.size_y,e.size_z=rx,ry,rz
        o=bpy.data.objects.new('mb%d'%len(_a6),d); S.collection.objects.link(o); bpy.context.view_layer.update(); g=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(g)); V=np.array([v.co for v in me.vertices]); F=[tuple(p.vertices) for p in me.polygons]; bpy.data.objects.remove(o); bpy.data.metaballs.remove(d); _a6[key]=(V.tolist(),F)
    V,F=_a6[key]; me=bpy.data.meshes.new('mt'); me.from_pydata(V,[],F); me.shade_smooth(); o=ob('mt',me,loc,m); o.scale=(sc,)*3 if not isinstance(sc,tuple) else sc; return o
def inner(t,k=1.0):                                   # 몸속 배경 : 깊은 자주색 + 흐릿한 사람 윤곽
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.030,.010,.030,1); bg.inputs[1].default_value=1
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); d=A('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(0,16,.3); L(g.outputs['Position'],d.inputs[0]); r=ramp(A,L,_mapr(A,L,d.outputs['Value'],0,15,0,1),((0,(.20*k,.040*k,.105*k)),(.5,(.062*k,.013*k,.055*k)),(1,(.010,.005,.020)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-40,16,-40),(40,16,-40),(40,16,40),(-40,16,40)],emi(('a6bg',k),f)); rg=random.Random(4)
    for i in range(60): x,y,z=rg.uniform(-8,8),rg.uniform(3,10),rg.uniform(-8,9); ball((x+.4*math.sin(t*.4+i),y,z+.3*math.sin(t*.35+i*1.7)),rg.choice((.02,.035,.05)),M((1,.45,.50),.5,0,rg.choice((.5,1.1,2.0))))
    area((-5,-8,7),4,560,(1,.90,.86),(0,0,0)); area((6,4,5),4,480,(1,.45,.55),(0,0,0)); area((4,-8,-5),3,170,(.75,.80,1),(0,0,0)); S.collection.objects[-1].visible_glossy=False
BODY=[(0,0,3.3,1.0,.8,1.25),(0,0,1.9,.55,.5,.8),(0,0,.6,2.3,.9,.9),(0,0,-1.0,2.15,.9,1.5),(0,0,-3.0,1.9,.9,1.5),(0,0,-4.6,2.0,.9,1.2)]+[(s*1.05,0,-5.6-1.3*i,.85,.7,1.1) for s in(-1,1) for i in range(4)]+[(s*(2.55+.25*i),0,.2-1.15*i,.62,.6,.95) for s in(-1,1) for i in range(5)]
def rimm(col,k):                                      # 가장자리만 은은하게 (반사 없음)
    def f(A,L):
        e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.22; q=_mapr(A,L,lw.outputs['Facing'],.05,.95,0,k); mx=A('ShaderNodeMixShader'); L(q,mx.inputs[0]); L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    return emi(('rimm',col,k),f)
def human(): meta('body',BODY,rimm((.95,.34,.50),.34),.22,(0,4.2,1.75),1.62)
def beat(t):                                          # 심장 박동 : 심방이 먼저, 심실이 뒤이어
    p=(t*1.25)%1; g=lambda c:math.exp(-((p-c)/.07)**2); return g(.18),g(.36)
def heart(t,hi=0,al=1.0):
    a,v=beat(t); w=meta('heart',[(-.72,0,.62,.62,.6,.58),(.72,0,.62,.62,.6,.58),(-.55,0,-.35,.78,.7,.95),(.62,0,-.45,.86,.72,1.12),(.40,0,-1.15,.45,.45,.55)],gelm((1,.20,.20),.05,.85,.30),.12,(0,.25,0),1.10-.035*v)
    for x,z,rx,rz,c,b in((-.76,.64,.50,.42,0,a),(.78,.66,.50,.42,1,a),(-.62,-.38,.50,.72,0,v),(.70,-.46,.50,.82,1,v)):   # 네 방
        c_=bcol(c); q=1-.13*b; ball((x,.25,z),1,gelm(c_,.55,1.0 if c else .75),(rx*q,.42*q,rz*q))
    for s,k in((-1,0),(1,1)): curve([(s*.76+(-.42+.84*i/8)*1,-.15,.13-.10*math.sin(math.pi*i/8)) for i in range(9)],.030,M((1,.80,.72),.4,0,.5))
    curve([(.05,-.12,1.0),(.03,-.16,.2),(.08,-.16,-.6),(.18,-.10,-1.2)],.055,M((.95,.42,.38),.45,0,.25))
def vessel(k,r=.36,hi=None):
    if k in('bo','lu'):
        for b in BR: P=[(q[0],q[1],q[2]+b*max(0,math.sin(math.pi*u))**.7*(.62 if k=='bo' else .50)) for u in np.linspace(0,1,30) for q in [WAY[k](u)]]; curve(P,.155,clear((1,.86,.86),.38,.05,(1,.35,.35)))
    else: curve([WAY[k](u) for u in np.linspace(0,1,46)],r,clear((1,.85,.85),.40,.05 if not hi else .30,hi or (1,.35,.35)))
BR=(-1,-.5,0,.5,1)
def flow(t,n=150,skip=None,v=.050):                   # 흐르는 적혈구
    rg=random.Random(12)
    for i in range(n):
        s=(i/n+t*v+rg.uniform(-.004,.004))%1; k,u=whereis(s); br=rg.choice(BR); o=rg.uniform(0,6.283); q=rg.uniform(0,.17)
        rs=(rg.uniform(0,3)+t*.7,rg.uniform(0,3)+t*.5,rg.uniform(0,3))
        if skip is not None and abs((s-skip+.5)%1-.5)*LTOT<.50: continue
        x,y,z=wpos(s,br)
        if k in('bo','lu'): rbc((x,y,z),.125,bmat(rich(s)),rs)
        else: rbc((x+q*math.cos(o),y+q*.6*math.sin(o),z+q*math.sin(o)),.17,bmat(rich(s)),rs)
def tissue(t,given=0,js=None):                        # 온몸의 세포들 (가지 사이사이)
    rg=random.Random(3); m=[gelm(c,.22,.75) for c in((1,.62,.40),(1,.52,.46),(.98,.70,.52))]
    for i in range(12):
        x=-1.45+(i%6)*.58; z=-2.70+(.98 if i<6 else -.98)+rg.uniform(-.08,.08); r=rg.uniform(.25,.30); ball((x,.12,z),r,m[i%3],(1.05,.9,1)); ball((x+.03,-.02,z),r*.36,M((.60,.22,.62),.4,0,.5))
def lungs(t,al=1):
    b=1+.030*math.sin(t*1.9); m=gelm((1,.50,.56),.07,.62,.28)
    for s in(-1,1): meta('lu%d'%s,[(s*1.05,0,.72,.52,.5,.70),(s*1.25,0,.05,.80,.6,.90),(s*1.40,0,-.55,.92,.6,.62)],m,.14,(0,.55,2.62),(b,1,b))
def alve(t):                                          # 폐포 : 작은 공기주머니와 산소
    rg=random.Random(9); m=clear((1,.95,.96),.55,.10,(1,.72,.76))
    for i in range(12): x=-1.45+(i%6)*.58; z=2.62+(.82 if i<6 else -.80); ball((x,.25,z),.27,m); [ball((x+.12*math.sin(t*2+i+j*2),.0,z+.12*math.cos(t*1.7+i*2+j*2)),.040,OX()) for j in range(2)]
def heartmap(t,skip=None,hi={},n=150):
    inner(t); human(); lungs(t); alve(t); tissue(t); heart(t); [vessel(k,hi=hi.get(k)) for k in ORD if k not in('hr','hl')]; flow(t,n,skip)
def jgo(s,r=.40,t=0,ox=None,br=0,u=1):
    p=wpos(s,br); p=(p[0],p[1]-.42,p[2]); v=rich(s); jcell(p,r,(.22*math.sin(t*2.1),.0,.30*math.sin(t*1.6)),2+2*v if ox is None else ox,t*.8,u); return p
def ways(t,keys):                                     # 시간 → 한 바퀴 속 자리
    return float(np.interp(t,[a for a,_ in keys],[b for _,b in keys]))
def a6(t):
    if t<s0(2)-.2:                                    # 공이 좌심실로 쏙 → 적혈구가 되어 한 바퀴
        T1=.80; q=opening(t,(-2.35,-6,2.05),.0128,(.72,-1.2,-.35),T1,.42); K=[(T1+.25,0),(1.95,sat('bo',.5)),(2.75,sat('hr',.5)),(3.85,sat('lu',.5)),(4.75,sat('hl',.6)),(5.3,1.0)]; s=ways(t,K); heartmap(t,s if t>T1 else None)
        mu=max(0,min(1,(t-.52)/.60)); wb=(.22*math.sin(t*2.1),0,.30*math.sin(t*1.6))       # 날아오면서 납작해지고 가운데가 쏙 들어간다
        if q: jcell(q[0],q[1],(wb[0]*mu,q[2]*(1-sm(mu)),wb[2]*mu),0,0,mu) if mu>0 else jball(q[0],q[1],q[2],0)
        elif t<T1+.22: w=(t-T1)/.22; w_=wpos(0,0); jcell((lerp(.72,w_[0],sm(w)),lerp(-1.2,w_[1]-.42,sm(w)),lerp(-.35,w_[2],sm(w))),.42,wb,0,t*.8,mu)
        else: jgo(s if t<5.3 else 1.0,.42,t,4*ease(t,1.02,1.35) if t<1.35 else None,0,mu)
        for a,x,n_ in((2.62,-2.35,'1번'),(4.55,2.35,'2번')):
            k_=pop(t,a)
            if k_: tag(n_,(x,-1.2,-.35 if x>0 else -.35),104,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.35+.7*u,-17.6+.6*u,.35),(0,0,-.20),53,.5)
    elif t<s0(4)-.3:                                  # 온몸순환
        a=s0(2); K=[(a-.2,0),(a+.9,.0),(a+2.0,sat('bo',.05)),(s1(2)+.1,sat('bo',.95)),(s0(3)+.9,sat('vc',.90)),(s0(3)+1.3,sat('hr',.15))]; s=ways(t,K); g=(1,.52,.10); done=t>s0(3)+1.25
        heartmap(t,s,{k:g for k in('ao','vc')} if done else {},130); jgo(s,.42,t,None)
        for i,(tb,cx,cz) in enumerate(((.30,.87,-1.72),(.55,.29,-3.68),(.75,-.29,-1.72))):   # 산소를 세포에 건넨다
            t0=float(np.interp(sat('bo',tb),[b for _,b in K],[c for c,_ in K])); w=t-t0
            if 0<w<1.6: v=sm(w/.7); p=wpos(sat('bo',tb)); ball((lerp(p[0],cx,v),-.55+.3*v,lerp(p[2],cz,v)),.095,OX()); RINGS.append(((cx,-.4,cz),.24,(w-.7)/.35)) if w>.7 and w<1.05 else None
        al=ease(t,a+.2,a+.45)*(1-ease(t,a+1.6,a+1.9)); 
        if al>0: tag('좌심실',(2.05,-1.0,.05),88,'#ffd60a',al); LEAD.append(((1.55,-1.0,-.12),(.95,-.6,-.42),'#ffd60a',al))
        k_=pop(t,a+2.1)
        if k_ and not done: tag('온몸',(0,-1.0,-1.02 if 0 else -4.35),76,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,s0(3)+1.4)
        if k_: tag('온몸순환',(0,-1.2,-1.62),108,'#ffd60a',min(1,k_),max(.05,k_))
        z=ease(t,a+.7,a+1.9)*(1-ease(t,s0(3)-.1,s0(3)+.9)); cam((.2*math.sin(t*.5),-17+3.3*z,-.35-.80*z),(0,0,-.55-1.0*z),53,.5)
    elif t<s0(5)-.3:                                  # 허파순환
        a=s0(4); C=[x[1] for x in TM['CAP'] if a-.1<=x[1]<s1(4)] if 0 else None; K=[(a-.3,sat('hr',.1)),(a+.6,sat('hr',.9)),(a+2.1,sat('lu',.04)),(a+3.4,sat('lu',.96)),(a+4.5,sat('hl',.05)),(a+5.0,sat('hl',.85))]; s=ways(t,K); done=t>a+4.75; g=(.30,.80,1)
        heartmap(t,s,{k:g for k in('pa','pv')} if done else {},130); jgo(s,.42,t)
        for i,(tb,cx,cz) in enumerate(((.38,-.29,3.44),(.60,.29,1.82))):                       # 폐포에서 산소를 받는다
            t0=float(np.interp(sat('lu',tb),[b for _,b in K],[c for c,_ in K])); w=t-t0+.5
            if 0<w<.5: v=sm(w/.5); p=wpos(s); ball((lerp(cx,p[0],v),-.25-.4*v,lerp(cz,p[2],v)),.095,OX())
        k_=pop(t,a+1.6)
        if k_ and not done: tag('폐',(0,-1.0,4.25),92,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,a+4.85)
        if k_: tag('허파순환',(0,-1.4,1.62),108,'#8fe0ff',min(1,k_),max(.05,k_))
        z=ease(t,a+.6,a+1.9)*(1-ease(t,a+3.6,a+4.6)); cam((.2*math.sin(t*.5),-17+3.6*z,.5+.9*z),(0,0,.35+1.15*z),53,.5)
    elif t<s0(6)-.3:                                  # 두 번의 까닭
        a=s0(5); u=t-a; L1=u<1.05; hi={k:(.30,.80,1) for k in('pa','pv')} if L1 else {k:(1,.52,.10) for k in('ao','vc')} if u<2.0 else {**{k:(.30,.80,1) for k in('pa','pv')},**{k:(1,.52,.10) for k in('ao','vc')}}
        s=ways(t,[(a-.3,sat('hr',.7)),(a+.95,sat('hl',.5)),(a+1.05,1.0),(a+2.1,1+sat('hr',.5)),(a+3.6,1+sat('hl',.9))]); heartmap(t,s,hi,140); jgo(s,.42,t)
        k_=pop(t,a+.15); tag('폐로 한 번',(0,-1.2,4.30),84,'#8fe0ff',min(1,k_),max(.05,k_)) if k_ else None
        k_=pop(t,a+1.1); tag('온몸으로 한 번',(0,-1.2,-3.98),84,'#ffb35c',min(1,k_),max(.05,k_)) if k_ else None
        cam((-.3+.6*sm(u/4),-17.2,.4),(0,0,.15),52,.5)
    elif t<s0(7)-.3:                                  # 폐동맥 가까이 : 산소가 적은 혈액
        a=s0(6); u=t-a+.3; inner(t,.8); [setattr(o_,'visible_glossy',False) for o_ in S.collection.objects if o_.type=='LIGHT' and o_.data.type=='AREA']; D=[(-3.9,0,-3.4),(-1.9,-.2,-1.7),(.1,0,.35),(2.1,.2,1.9),(4.2,0,3.0)]; E=[(4.4,1.2,-3.6),(2.4,1.1,-2.0),(.0,1.0,-.2)]; W=_a6.setdefault('w',Way(D)); curve([W(q) for q in np.linspace(0,1,60)],1.28,clear((1,.84,.86),.42,.05,(.9,.25,.32))); rg=random.Random(7); s=.5+.03*math.sin(t*.8)
        for i in range(74):
            v=(i/74+t*.055)%1; x,y,z=W(v); o=rg.uniform(0,6.283); q=1.0*math.sqrt(rg.random()); rr=(rg.uniform(0,3)+t*.6,rg.uniform(0,3)+t*.4,rg.uniform(0,3)); X,Y,Z=x+q*math.cos(o)*.72,y+q*.7*math.sin(o)+.15,z+q*math.cos(o)*-.72
            if math.hypot(X-W(s)[0],Z-W(s)[2])<.92 and Y<.75: continue
            rbc((X,Y,Z),.34,bmat(0),rr)
        p=W(s); jcell((p[0],-1.0,p[2]),.78,(.15*math.sin(t*1.7),0,.22*math.sin(t*1.3)),2,t*.5)
        tag('폐동맥',(-1.95,-1.4,2.95),104,'#ffffff',ease(u,.2,.5)); LEAD.append(((-1.25,-1.4,2.45),(.35,-1.0,1.55),'#ffffff',ease(u,.35,.65)))
        k_=pop(t,a+3.55)
        if k_: tag('산소 적음',(2.0,-1.6,-1.75),104,'#8fe0ff',min(1,k_),max(.05,k_))
        k_=pop(t,a+2.0)
        if k_: tag('폐로 가는 길',(2.25,-1.4,3.75),72,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/5),-17.2+.5*sm(u/5),.6),(0,0,.3),52,.5)
    else:                                             # 예고 : 숨을 따라 폐 속으로
        u=t-s0(7)+.3; inner(t); b=1+.05*sm(u/1.6); m=gelm((1,.50,.56),.07,.75,.28)
        for s in(-1,1): meta('lb%d'%s,[(s*1.05,0,.72,.52,.5,.70),(s*1.25,0,.05,.80,.6,.90),(s*1.40,0,-.55,.92,.6,.62)],m,.10,(0,.4,-.7),(1.62*b,1.4,1.62*b))
        tr=clear((1,.92,.92),.42,.10,(1,.72,.74)); T0=[(0,-.2,6.5),(0,-.2,1.55)]; curve(T0,.42,tr); [curve([(.45*math.cos(q),-.2+.45*math.sin(q),1.75+.42*i) for q in np.linspace(0,6.2832,33)],.045,M((1,.80,.78),.45,0,.25)) for i in range(12)]
        def tree(p,a,l,r,d):
            q=(p[0]+l*math.sin(a),p[1],p[2]-l*math.cos(a)); curve([p,q],r,tr)
            if d: tree(q,a-.42,l*.70,r*.66,d-1); tree(q,a+.50,l*.70,r*.66,d-1)
        for s in(-1,1): tree((0,-.2,1.60),s*.88,1.50,.27,3)
        W=_a6.setdefault('air',Way([(0,-.35,6.2),(0,-.35,3.6),(0,-.35,1.7),(.95,-.4,.72)])); rg=random.Random(2)
        for i in range(26): v=(rg.random()+t*rg.uniform(.35,.6))%1; x,y,z=W(v); s=rg.choice((-1,1)); ball((s*x+rg.uniform(-.22,.22),y+.1,z),.06,OX())
        v=sm((u-.2)/2.3); p=W(v); jball((p[0],p[1]-.45,p[2]),.42,v*7,0); k_=pop(u,1.9)
        if k_: tag('?',(2.45,-1.0,1.9),230,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/4),-17.3+.5*sm(u/4),.6),(0,0,.3),52,.5)
SC['anim6']=dict(f=a6)
# ================= 식물 1 광합성 : 아침 햇살 드는 들판의 버드나무 → 잎의 구멍 → 엽록체 속 =================
_p1={}
OC=(.80,.030,.018); HC=(.92,.95,1.0); CC=(.045,.050,.060)          # 산소 빨강, 수소 하양, 탄소 검정 (모형 색)
def p1_sky(k=1.0):
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.62,.70,.86,1); bg.inputs[1].default_value=.50*k
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[2],-3,26,0,1),((0,(1.0,.80,.50)),(.20,(.92,.74,.60)),(.48,(.36,.60,.82)),(1,(.07,.26,.58)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.74*k; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-70,60,-20),(70,60,-20),(70,60,60),(-70,60,60)],emi(('p1sky',k),f))
def p1_field(zf=-3.3,t=0,k=1.0,n=150000):              # 들판 : 풀잎, 언덕, 먼 숲, 울타리
    p1_sky(k); box((90,60,.3),(0,14,zf-.15),T_('soil1','#1f3d12','#4d7a22',.9,.8,.98,0,.3,8),0); g=grass(-11,11,-14.5,18,zf,n,3); g.data.materials.clear(); g.data.materials.append(T_('gr1','#2f6a14','#8fbf3a',.55,.5,.7,0,0,4))
    for y,h,c1,c2,ph in((44,5.2,'#6f9a86','#9dbf9a',0),(34,3.7,'#4b7d45','#83ab55',1.7),(26,2.1,'#2f6a2a','#76a83c',3.1)): grid(-60,60,[y,y+7,y+14],90,lambda X,Y,h=h,ph=ph,y=y:zf-1.5+h*(.55+.45*np.sin(X*.13+ph)*np.cos(X*.05+ph*2))*np.where(Y<y+1,0,1)**1*1.0+np.where(Y<y+1,-3,1.0),T_('hl%d'%y,c1,c2,.25,.8,.95,0,.2))
    rg=random.Random(5); lf=[mat('fo%d'%i,c,.7) for i,c in enumerate(((.035,.17,.030),(.075,.27,.040),(.13,.34,.05)))]
    for i in range(26): x=rg.uniform(-17,17); y=rg.uniform(19,24); r=rg.uniform(.9,1.7); [ball((x+rg.uniform(-.7,.7)*r,y,zf+.5+r*rg.uniform(.4,1.5)),r*rg.uniform(.55,.85),lf[rg.randrange(3)]) for _ in range(4)]
    wd_=T_('fn1','#a8875e','#e5cfa5',2,.6,.85,0,.25,stretch=(.4,3,1))
    for i in range(15): x=-12.6+i*1.8; box((.20,.16,1.5),(x,11,zf+.72),wd_,.04)
    for z in(.55,1.10): box((27,.10,.17),(0,10.88,zf+z),wd_,.03)
    fl=[M(c,.5,0,.15) for c in((1,1,.96),(1,.78,.10),(1,.45,.55))]
    for i in range(70): x,y=rg.uniform(-6,6),rg.uniform(-6,9); (None if math.hypot(x,y)<1.9 else ball((x,y,zf+.24),.055,fl[i%3],(1,1,.6)))
    L=bpy.data.lights.new('sun1','SUN'); L.energy=3.5*k; L.angle=.04; L.color=(1,.83,.60); ob('sun1',L,(0,0,10)).rotation_euler=(Vector((-.75,.55,-.85))).to_track_quat('-Z','Y').to_euler(); area((-6,-8,5),5,260*k,(.80,.90,1),(0,0,-.5))
def leaves(P,D,S_,m,seed=1):                          # 버들잎 수천 장을 한 덩어리로 : 자리 P, 뻗는 쪽 D, 길이 S_
    n=len(P); rg=np.random.default_rng(seed); P=np.array(P); D=np.array(D); D/=np.linalg.norm(D,axis=1)[:,None]; U=rg.normal(0,1,(n,3)); W=np.cross(D,U); W/=np.linalg.norm(W,axis=1)[:,None]; S_=np.array(S_)[:,None]; N=np.cross(D,W)
    V=np.empty((n*6,3)); V[0::6]=P; V[1::6]=P+D*S_*.33+W*S_*.15+N*S_*.05; V[2::6]=P+D*S_*.33-W*S_*.15+N*S_*.05; V[3::6]=P+D*S_*.70+W*S_*.11; V[4::6]=P+D*S_*.70-W*S_*.11; V[5::6]=P+D*S_-N*S_*.10; b=np.arange(n)*6
    F=np.concatenate([np.c_[b,b+1,b+2,b+2],np.c_[b+1,b+3,b+4,b+2],np.c_[b+3,b+5,b+4,b+4]]); me=bpy.data.meshes.new('lv'); me.from_pydata(V.tolist(),[],[f[:3] if f[3]==f[2] else f for f in F.tolist()]); return ob('lv',me,m=m)
def willow(x,y,z,g,t=0,H=5.3,seed=4,dens=1.0):        # 버드나무 : g=0 어린 묘목 → 1 다 자란 나무
    bark=T_('brk','#4a3420','#8b6a44',4,.75,.95,0,.55,9,stretch=(2.5,2.5,.6)); q=lerp(.24,1,g); h=H*q; rg=random.Random(seed); P=[];D=[];Z=[]
    tw=[(x+.13*q*math.sin(v*4.1)*(1+v),y,z+h*.62*v) for v in np.linspace(0,1,14)]; r0=lerp(.05,.34,g**1.2)
    for a,b,i in zip(tw,tw[1:],range(13)): curve([a,b],r0*(1-.045*i),bark)
    [curve([(x+.18*r0*3*math.cos(a),y+.18*r0*3*math.sin(a),z+.35*r0*3),(x+r0*2.0*math.cos(a),y+r0*2.0*math.sin(a),z-.02)],r0*.42,bark) for a in np.linspace(0,6.28,7)[:-1]] if g>.3 else None
    top=Vector(tw[-1]); nb=int(lerp(5,26,g))
    for i in range(nb):
        a=i*2.39996+.4; e=lerp(1.45,.15,(i/nb)**.8)+rg.uniform(-.1,.1); L_=h*rg.uniform(.30,.40); st=Vector(tw[rg.randrange(9,14)]) if i>4 else top; dr=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e)*.8,math.sin(e))); sw=.05*math.sin(t*1.4+i)
        B=[st+dr*L_*v+Vector((sw*v*v,0,-.18*L_*v*v)) for v in np.linspace(0,1,8)]; o=curve([tuple(p) for p in B],r0*.34,bark); [setattr(p,'radius',1-.93*j/7) for j,p in enumerate(o.data.splines[0].points)]
        for j in range(int(lerp(4,12,g)*dens)):                                       # 늘어지는 가는 가지와 잎
            v=rg.uniform(.25,1); p=st+dr*L_*v+Vector((0,0,-.18*L_*v*v)); w=Vector((rg.uniform(-1,1),rg.uniform(-1,1),0))*.30*h/H; dl=h*rg.uniform(.12,.42); C=[p+w*u+Vector((.07*math.sin(t*1.6+i+j+u*2)*u,0,.10*dl*math.sin(math.pi*u)-dl*u*u)) for u in np.linspace(0,1,9)]; curve([tuple(c) for c in C],.010*q+.003,bark)
            m_=int(26*dens)
            for k in range(m_): u=(k+rg.random())/m_; f=u*8; i0=min(7,int(f)); c=C[i0].lerp(C[i0+1],f-i0); P.append(tuple(c)); D.append((rg.uniform(-.7,.7),rg.uniform(-.7,.7),rg.uniform(-1.1,.05))); Z.append(rg.uniform(.16,.30)*lerp(.8,1,g))
    leaves(P,D,Z,T_('wl1','#4f8f1c','#b9dd4e',1.6,.42,.62,0,0,4),seed)
def barrel(x,y,z,r=1.22,h=1.25):                      # 나무통 화분과 흙
    wd_=T_('br1','#7a4a22','#c08a4c',2.2,.45,.7,0,.35,8,stretch=(3,3,.35)); n=22
    for i in range(n): a=i*2*math.pi/n; o=box((r*2*math.pi/n*.97,.12,h),(x+r*math.sin(a),y-r*math.cos(a),z+h/2),wd_,.025); o.rotation_euler=(0,0,a)
    for zz in(.20,.80): curve([(x+(r+.075)*math.cos(a),y+(r+.075)*math.sin(a),z+h*zz) for a in np.linspace(0,6.2832,70)[:-1]],.045,M('#5d646c',.32,.9),True)
    ob('so',lathe([(.0001,.10),(r*.5,.06),(r*.93,0),(r*.93,-.4)],T_('dirt','#2a180c','#5e3c20',7,.9,1,0,.8,9),40),(x,y,z+h-.12))
def jcarb(p,r,u=1,spin=0):                             # PARKTICLE 의 역할 : 탄소. 다른 탄소와 같은 검은색에 가는 주황 줄과 p⃗ 만 남는다 (u 0 공 → 1 탄소)
    k=round(sm(u)*12)/12
    if k<=0: return jball(p,r*1.15,spin,0)
    c=tuple(lerp(a,b,k) for a,b in zip((.95,.155,.012),CC)); g=lerp(.30,0,k); r=r*lerp(1.15,1,k); e=bpy.data.objects.new('jk',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=(0,spin*(1-k),0); ob('jk',sph(r,mat('jk%.2f'%k,c,.22,0,(1,.13,.01),g)),parent=e)
    q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.004*math.cos(a),r*1.004*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.036,M((1,.34,.05),.4,0,3.4),True,q); engrave(e,r*1.10,onball(r),.8); return e
def mol(p,kind,s=1,rot=0,jack=False,tl=0):            # 입자 모형 : 이산화 탄소, 물, 산소
    R=lambda a,b:(p[0]+s*(a*math.cos(rot)-b*math.sin(rot)),p[1],p[2]+s*(a*math.sin(rot)+b*math.cos(rot))); O=mat('mO',OC,.22,0,OC,.35); H=mat('mH',HC,.25,0,HC,.25); C=mat('mC',CC,.22)
    if kind=='co2': [ball(R(a,0),.17*s,O) for a in(-.30,.30)]; (jcarb(R(0,0),.20*s,1 if jack is True else jack,0) if jack else ball(R(0,0),.20*s,C))
    elif kind=='h2o': ball(R(0,0),.19*s,O); [ball(R(a,-.15),.115*s,H) for a in(-.18,.18)]
    elif kind=='o2': [ball(R(a,0),.18*s,O) for a in(-.145,.145)]
def glucose(p,s=1,rot=0,jack=True,al=1):              # 포도당 : 탄소 5 + 산소 1 고리에 탄소 하나가 달림 (p⃗ 가 새겨진 탄소가 PARKTICLE)
    O=mat('mO',OC,.22,0,OC,.35); C=mat('mC',CC,.22); H=mat('mH',HC,.25,0,HC,.25); bd=M('#c9d2da',.3,0,.1); Q=[]
    for i in range(6): a=rot+math.pi/6+i*math.pi/3; Q.append((p[0]+.62*s*math.cos(a),p[1]+.10*s*(-1)**i,p[2]+.62*s*math.sin(a)))
    a=rot+math.pi/6+math.pi/3; six=(p[0]+1.20*s*math.cos(a),p[1],p[2]+1.20*s*math.sin(a))
    for i in range(6): curve([Q[i],Q[(i+1)%6]],.055*s,bd)
    curve([Q[1],six],.055*s,bd)
    for i,q in enumerate(Q):
        if i==0: ball(q,.21*s,O)
        elif i==4 and jack: jcarb((q[0],q[1]-.02,q[2]),.22*s)
        else: ball(q,.22*s,C)
        if i in(2,3,4,5): b=rot+math.pi/6+i*math.pi/3; e=(p[0]+1.08*s*math.cos(b),q[1],p[2]+1.08*s*math.sin(b)); curve([q,e],.045*s,bd); ball(e,.16*s,O); ball((e[0]+.17*s*math.cos(b+.5),e[1]-.03,e[2]+.17*s*math.sin(b+.5)),.095*s,H)
    ball(six,.22*s,C); e=(six[0]+.42*s*math.cos(a-.9),six[1],six[2]+.42*s*math.sin(a-.9)); curve([six,e],.045*s,bd); ball(e,.16*s,O)
def leafskin(open_=1.0,t=0):                          # 잎 뒷면 : 퍼즐처럼 맞물린 세포와 공변세포, 기공
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.30,.46,.30,1); bg.inputs[1].default_value=.45
    if 'skin' not in _m:
        m,nn,b,A,L=nodes('skin'); g=A('ShaderNodeNewGeometry'); ns=A('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.5; L(g.outputs['Position'],ns.inputs['Vector']); mv=A('ShaderNodeVectorMath'); mv.operation='MULTIPLY_ADD'; mv.inputs[1].default_value=(.75,0,.75); L(ns.outputs['Color'],mv.inputs[0]); L(g.outputs['Position'],mv.inputs[2]); v=A('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=.62; L(mv.outputs[0],v.inputs['Vector'])
        r=ramp(A,L,v.outputs['Distance'],((0,(.27,.56,.14)),(.022,(.22,.50,.11)),(.055,(.100,.34,.055)),(.6,(.14,.44,.080)))); L(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.38; bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.35; r2=ramp(A,L,v.outputs['Distance'],((0,(0,0,0)),(.22,(1,1,1)))); L(r2.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); _m['skin']=m
    gc=T_('gd1','#4f9a22','#a5d84c',2.2,.30,.5,0,.15); dk=mat('hole',(.004,.012,.004),.9); chl=mat('gch',(.05,.36,.03),.35,0,(.10,.60,.04),.18)
    for i,(cx,cz,s) in enumerate(((0,-.55,1.55),(-3.3,2.5,.85),(3.2,3.2,.80),(3.3,-3.4,.85),(-3.1,-3.9,.80))):
        o_=open_*(1 if i==0 else .8); ball((cx,.62,cz),1,dk,(.62*s*o_+.04,.10,1.02*s))
        for sg in(-1,1):
            Pn=[(cx+sg*s*((.22+.40*o_)*math.cos(q)+.16),.36,cz+s*1.22*math.sin(q)) for q in np.linspace(-1.38,1.38,22)]
            o=curve(Pn,s*.40,gc)
            for j,p in enumerate(o.data.splines[0].points): p.radius=.62+.38*math.cos((j-10.5)/8.2)
            [ball(Pn[j],s*.40*(.62+.38*math.cos((j-10.5)/8.2)),gc) for j in(0,-1)]
            for j in(3,7,11,15,18): a=Pn[j]; ball((a[0]+sg*.03,a[1]-.29*s,a[2]),.095*s,chl,(1,.6,1))
    if 'plate' not in _p1:                              # 구멍 난 겉면
        _p1['plate']=1
    n=230; X=np.linspace(-14,14,n); Zz=np.linspace(-14,14,n); XX,ZZ=np.meshgrid(X,Zz); Y=np.full_like(XX,.55)+.05*np.sin(XX*1.3)*np.cos(ZZ*1.1); vs=np.c_[XX.ravel(),Y.ravel(),ZZ.ravel()]; ok=np.ones(n*n,bool)
    for cx,cz,s in((0,-.55,1.55),(-3.3,2.5,.85),(3.2,3.2,.80),(3.3,-3.4,.85),(-3.1,-3.9,.80)): ok&=((vs[:,0]-cx)/(.80*s))**2+((vs[:,2]-cz)/(1.25*s))**2>1
    i=np.arange((n-1)*n).reshape(n-1,n)[:,:-1].ravel(); F=np.c_[i,i+1,i+n+1,i+n]; F=F[ok[F].all(1)]; me=bpy.data.meshes.new('sk'); me.from_pydata(vs.tolist(),[],F.tolist()); me.shade_smooth(); ob('sk',me,m=_m['skin']); box((40,.1,40),(0,1.5,0),dk,0)
    area((-5,-7,6),4,620,(1,.95,.82),(0,0,0)); area((5,-6,-4),4,130,(.70,1,.75),(0,0,0))
def chloro(t,lit,pulse=0):                            # 잎 세포 속 엽록체 : 겉막과 동전처럼 쌓인 초록 원반
    micro(t,(.10,.32,.05),(.42,.90,.25),0); wl=T_('wal0','#4f7a1e','#a9d14a',5,.45,.7,0,.5,9,fine=4)      # 여기는 잎 세포 하나의 안쪽 : 세포벽과 여러 엽록체
    for d_,r_,m_ in((0,.52,wl),(.75,.09,M((.75,1,.40),.4,0,1.0))): curve([(a_,6.0,b_) for a_,b_ in rrect(0,-1.2,11.9-2*d_,17.2-2*d_,2.6)],r_,m_,True)
    dm=mat('thyb',(.02,.20,.012),.4,0,(.20,1,.05),.05+.10*round(lit,1)) if lit in(0,1) else mat('thyb%.1f'%lit,(.02,.20,.012),.4,0,(.20,1,.05),.05+.10*round(lit,1))
    for i,(x,z,y,a,k) in enumerate(((-3.7,4.5,5.4,.35,.62),(3.6,4.9,5.8,-.30,.60),(-4.1,.9,6.4,1.35,.55),(4.3,.9,6.2,1.75,.55),(-3.2,-4.1,5.6,-.25,.60),(3.7,-3.6,5.4,.30,.62))):
        x+=.10*math.sin(t*.4+i*2); z+=.10*math.cos(t*.35+i); e=bpy.data.objects.new('bc',None); S.collection.objects.link(e); e.location=(x,y,z); e.rotation_euler=(0,a,0); e.scale=(k,k,k); o=ob('bc',sph(1,gelm((.45,1,.25),.05,.70)),parent=e); o.scale=(2.7,1.2,1.65); o.visible_shadow=False
        for u_,v_ in((-1.55,0),(-.55,.55),(-.45,-.55),(.60,.5),(.55,-.6),(1.55,0)):
            for j in range(3): ob('bt',lathe([(.0001,-.06),(.34,-.06),(.40,0),(.34,.06),(.0001,.06)],dm,24),(u_,-.9,v_+(j-1)*.17),parent=e)
    ob('ch',sph(1,gelm((.45,1,.25),.03,.85),),(0,.35,-.35)).scale=(3.15,1.35,2.35)
    c=(.025,.26,.015); m=mat('thy%.1f'%lit,c,.32,0,(.20,1,.05),.05+.38*lit)
    for i,(x,z,k) in enumerate(((-2.0,.35,4),(-1.15,1.10,4),(1.15,1.15,4),(2.05,.30,4),(1.55,-1.25,4),(-1.55,-1.30,4),(0,1.45,3))):
        for j in range(k): b=.03*math.sin(t*2+i+j); ob('th',lathe([(.0001,-.06),(.34,-.06),(.40,0),(.34,.06),(.0001,.06)],m,28),(x+b*.4,-.55,z*.92-.30+(j-k/2)*.165+b*.4))
def sunray(t,a):
    if a<=0: return
    def f_(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(1,.84,.36,1); g=A('ShaderNodeNewGeometry'); sp=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sp.inputs[0]); L(_mapr(A,L,sp.outputs[2],-1.5,5.5,0,.034*a),e.inputs[1]); ad=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); return ad.outputs[0]
    m=emi(('sr%.2f'%a,),f_)
    for i in range(4):
        for j in range(7): x=-4.6+i*1.55; C_=lambda z:x+.4+.36*(6.5-z); W_=lambda z:(.36+.025*(6.5-z))*(1-.13*j); y_=-1.35-i*.02-j*.002; quad([(C_(13)-W_(13),y_,13),(C_(13)+W_(13),y_,13),(C_(-13)+W_(-13),y_,-13),(C_(-13)-W_(-13),y_,-13)],m)
def drift(a,b,u,w=.0): u=sm(u); return (lerp(a[0],b[0],u)+w*math.sin(u*7),lerp(a[1],b[1],u),lerp(a[2],b[2],u)+w*math.cos(u*5))
def pl1(t):
    zf=-3.3
    if t<s0(2)-.2:                                    # 5년 : 묘목이 큰 나무로. 흙은 그대로
        T1=.80; p0=(1.95,-2.2,zf+.46); g=sm((t-T1)/(2.75-T1)); p1_field(zf,t); barrel(0,0,zf); willow(0,0,zf+1.12,g,t)
        q=opening(t,(-2.35,-6,2.05),.0128,p0,T1,.46)
        if q: jball(q[0],q[1],q[2],0)
        else: u=t-T1; jball((p0[0],p0[1],p0[2]+abs(math.sin(u*7))*math.exp(-3.5*u)*.45),.46,.5*(1-math.exp(-2*u)),0)
        if T1<t<s0(1)-.05: n=1+min(4,int((t-T1)/(2.75-T1)*5)); tag('%d년'%n,(-2.75,-1.5,-.55),110,'#ffd60a',ease(t,T1,T1+.15))
        k_=pop(t,s0(1)+.15)
        if k_: tag('나무',(-2.93,-1.4,.60),64,'#ffffff',min(1,k_),max(.05,k_)); tag('2.2 → 76.7 kg',(-2.93,-1.4,.02),48,'#b9f06a',min(1,k_),max(.05,k_))
        k_=pop(t,s0(1)+1.75)
        if k_: tag('흙',(-2.93,-1.4,-1.05),64,'#ffffff',min(1,k_),max(.05,k_)); tag('90.7 → 90.6 kg',(-2.93,-1.4,-1.62),48,'#ffb35c',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.4+.8*u,-17.5+.5*u,.55),(0,0,-.35),52,.5)
    elif t<s0(3)-.2:                                  # 잎 뒷면의 구멍으로 이산화 탄소가 쏙
        a=s0(2); u=t-a+.2; op=.25+.75*ease(u,.3,1.3); leafskin(op,t); rg=random.Random(3); T2=s1(2)-.45
        for i in range(9):
            st=(rg.uniform(-3.4,3.4),rg.uniform(-2.6,-1.4),rg.uniform(-2.6,3.6)); w=(u*rg.uniform(.35,.5)+rg.random())%1.25; inn=i%3==0
            if inn and w>.45: v=(w-.45)/.7; p=drift(st,(.02,1.0,-.55+rg.uniform(-.5,.5)),v); s=.95*(1-.35*sm(v)); (mol(p,'co2',s,t*.8+i) if v<.93 else None)
            else: mol((st[0]+.25*math.sin(t*.7+i),st[1],st[2]+.22*math.cos(t*.6+i*2)),'co2',.95*min(1,w*6,(1.25-w)*6) if inn else .95,t*.35+i)
        v=min(1,max(0,(t-(T2-.9))/1.1)); p=drift((-1.9+.10*math.sin(t*1.5),-3.0,1.55),(0,.95,-.55),v,.0); s=lerp(1.75,1.0,sm(v)); cu=ease(u,.45,1.05); ro=.35*math.sin(t*.9)*(1-v)+v*1.2; ox_=ease(u,.95,1.35)
        if ox_<1: jcarb(p,.20*s*lerp(1.5,1,cu),cu); [ball((p[0]+q_*s*lerp(1.5,.30,ox_)*math.cos(ro),p[1],p[2]+q_*s*lerp(1.5,.30,ox_)*math.sin(ro)),.17*s*max(.03,ox_),mat('mO',OC,.22,0,OC,.35)) for q_ in(-1,1)] if ox_>0 else None
        else: mol(p,'co2',s,ro,True)
        al=ease(u,1.25,1.5)*(1-ease(t,T2-.75,T2-.5)); 
        if al>0: tag('이산화 탄소',(-1.75,-3.0,2.55),84,'#ffffff',al)
        k_=pop(u,1.9); 
        if k_: tag('잎의 구멍 (기공)',(1.35,-1.2,-3.15),76,'#ffd60a',min(1,k_),max(.05,k_))
        z=ease(t,T2-.5,s0(3)-.2); cam((.25*math.sin(t*.6),-17+3.8*z,.5-.6*z),(0,0,-.05-.45*z),53,.5)
    elif t<s0(6)-.3:                                  # 엽록체 속 : 물이 오고, 빛을 받아 포도당과 산소
        a=s0(3); b=s0(4); lit=ease(t,b+.05,b+.7); R0=b+1.75; R1=b+2.45; chloro(t,lit); sunray(t,lit); c0=(0,-1.45,-.45)
        tb=[(-4.9,-.2,-6),(-3.9,-.2,-3.6),(-3.0,-.4,-2.3),(-2.1,-.7,-1.5)]; W=_p1.setdefault('w',Way(tb)); curve([W(q) for q in np.linspace(0,1,30)],.40,clear((.88,.95,1),.42,.06,(.30,.65,1))); fl=max(0,1-abs(t-R1)/.35)
        for i in range(6):                                                                # 물 6, 이산화 탄소 6
            an=i*math.pi/3+t*.5; h=(c0[0]-1.25+.42*math.cos(an)*1.5,c0[1],c0[2]-.25+.75*math.sin(an)); u=min(1,max(0,(t-a-.05-i*.16)/1.35)); g=sm((t-R0)/(R1-R0)); p=W(u*1.0) if u<1 else None; q=drift(W(1),h,(t-a-1.4-i*.16)/.6) if u>=1 else p; q=(lerp(q[0],c0[0],g),lerp(q[1],c0[1],g),lerp(q[2],c0[2],g))
            if t<R1: mol(q,'h2o',.98*(1-.55*g),t*.8+i)
            an=i*math.pi/3-t*.45; st=(4.6+.2*i,-1.4,2.6-.55*i); h=(c0[0]+1.35+.62*math.cos(an),c0[1],c0[2]+.20+.92*math.sin(an)); q=drift(st,h,(t-a+.55-i*.13)/1.5); q=(lerp(q[0],c0[0],g),lerp(q[1],c0[1],g),lerp(q[2],c0[2],g))
            if t<R1: mol((q[0],q[1]-(.30 if i==0 else 0),q[2]),'co2',(1.12 if i==0 else .86)*(1-.55*g),t*.5+i,i==0)
        if fl>0: ball((0,-1.5,-.45),.35+1.0*(1-fl),emi(('fl%.1f'%fl,),lambda A,L:(lambda e:(e.inputs[0].__setattr__('default_value',(1,.86,.35,1)),e.inputs[1].__setattr__('default_value',5*fl),(lambda mx:(mx.inputs[0].__setattr__('default_value',.65*fl),L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]),L(e.outputs[0],mx.inputs[2]),mx.outputs[0])[-1])(A('ShaderNodeMixShader')))[-1])(A('ShaderNodeEmission'))))
        if t>=R1-.05:
            v=pop(t,R1-.05,.35); glucose((-.05,-1.75,-.62),1.16*max(.05,v),.10*math.sin(t*.9)); 
            for i in range(6): w=max(0,(t-R1-.10*i)/2.4); q=drift((.4,-1.5,.2),(2.3+.38*i,-1.7,3.3+.62*(i%3)),w,.12); (mol(q,'o2',.92*min(1,w*8),t*.9+i) if 0<w<1 else None)
        k_=pop(t,a+.75); al=1-ease(t,R0-.2,R0)
        if k_ and al>0: tag('물',(-3.0,-1.5,-.95),92,'#8fd0ff',min(1,k_)*al,max(.05,k_)); tag('이산화 탄소',(2.15,-1.6,1.42),64,'#ffffff',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+.25); al=1-ease(t,R1-.25,R1-.05)
        if k_ and al>0: tag('엽록체',(0,-2,-2.62),100,'#b9f06a',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+.05); al=1-ease(t,b+.05,b+.25)
        if k_ and al>0: tag('잎 세포',(0,-1.6,3.30),92,'#ffffff',min(1,k_)*al,max(.05,k_))
        k_=pop(t,b+.35); al=1-ease(t,R1-.1,R1+.1)
        if k_ and al>0: tag('빛',(-2.1,-1.6,3.55),100,'#ffd60a',min(1,k_)*al,max(.05,k_))
        k_=pop(t,R1+.05); al=1-ease(t,s0(5)-.15,s0(5)+.05)
        if k_: tag('포도당',(0,-2,-2.45),92,'#ffd60a',min(1,k_),max(.05,k_))
        k_=pop(t,b+3.75)
        if k_ and al>0: tag('산소',(3.35,-1.8,.72),92,'#ff9a8a',min(1,k_)*al,max(.05,k_))
        k_=pop(t,s0(5)+.1)
        if k_: tag('광합성',(0,-1.9,3.35),150,'#ffd60a',min(1,k_),max(.05,k_))
        cam((.3*math.sin(t*.45),-17.2+.5*sm((t-a)/6),.55),(0,0,-.05),53,.5)
    elif t<s0(7)-.3:                                  # 공기와 물이 나무의 몸이 된다 : 줄기 속에서 빛나는 공
        a=s0(6); u=t-a+.3; p1_field(zf,t); barrel(0,0,zf); willow(0,0,zf+1.12,1,t)
        for i in range(12): v=(u*.42+i/12)%1; s_=-1 if i%2 else 1; st=(s_*(3.6+.3*(i%3)),-1.9,2.6-.45*i%3.6-.2); q=drift(st,(s_*.5,-1.5,.9+.12*i),v,.10); mol(q,'co2',.66*min(1,v*7,(1-v)*7)+.001,t+i)
        for i in range(7): v=(u*.5+i/7)%1; ball((.16*math.sin(i*2+v*5),-.55,zf+1.1+2.7*v),.085,M((.35,.72,1),.15,0,1.2),(1,.7,1.3))
        jcarb((.02,-.62,zf+2.35+.05*math.sin(t*3)),.35,1-ease(t,a+1.55,a+2.15),.15*math.sin(t*1.4)); L=bpy.data.lights.new('jl','POINT'); L.energy=8+18*ease(t,a+1.55,a+2.15); L.color=(1,.45,.12); ob('jl',L,(0,-1.6,zf+2.35))
        k_=pop(t,a+1.05)
        if k_: tag('이산화 탄소',(-2.75,-1.6,-.95),68,'#ffffff',min(1,k_),max(.05,k_)); tag('물',(1.95,-1.6,-1.75),92,'#8fd0ff',min(1,k_),max(.05,k_)); LEAD.append(((1.55,-1.5,-1.8),(.35,-.8,-1.55),'#8fd0ff',min(1,k_)))
        w=sm(u/3); cam((.4-.8*w,-17.2+.7*w,.55),(0,0,-.25),52,.5)
    else:                                             # 예고 : 등불이 하나씩 켜진다
        u=t-s0(7)+.3; p1_field(zf,t,.16,90000); barrel(0,0,zf); willow(0,0,zf+1.12,.42,t); n=0
        for i,x in enumerate((-2.0,0,2.0)):
            on=ease(u,.55+.5*i,.70+.5*i); curve([(x,0,9),(x,0,4.05)],.025,M('#22262c',.5,.5)); ob('sh',lathe([(.10,.55),(.18,.45),(.62,0),(.58,0),(.15,.42)],M('#2b5d4a',.35,.5),40),(x,0,3.55)); ball((x,0,3.62),.22,M((1,.86,.52),.3,0,.2+9*on)); 
            if on>0: L=bpy.data.lights.new('lp','SPOT'); L.energy=900*on; L.color=(1,.84,.55); L.spot_size=1.25; L.spot_blend=.6; L.shadow_soft_size=.15; ob('lp',L,(x,-.4,3.45)).rotation_euler=(Vector((-x*.35,.25,-3))).to_track_quat('-Z','Y').to_euler()
        e_=1-math.exp(-1.6*max(0,u-.2)); jball((-5.6+3.65*e_,-2.1,zf+.46),.46,3.65*e_/.46,0); k_=pop(u,1.95)
        if k_: tag('?',(2.45,-1.4,.1),230,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/4),-17.3,.6),(0,0,-.1),52,.5)
SC['plant1']=dict(f=pl1)
# ================= 별 4 별의 색 : 산꼭대기 천문대의 밤 → 대장간 → 별 =================
STC=((0,(1,.075,.012)),(.5,(1,.27,.03)),(1,(1,.60,.09)),(1.5,(1,.84,.45)),(2,(.92,.95,1)),(2.5,(.42,.62,1)),(3,(.10,.27,1)))
def stc(u):                                           # 0 적색 · 1 황색 · 2 백색 · 3 청색
    u=max(0,min(3,u))
    for (a,c),(b,d) in zip(STC,STC[1:]):
        if u<=b: v=(u-a)/(b-a); return tuple(round(lerp(x,y,v),2) for x,y in zip(c,d))
def star(p,r,u,t,mark=0,k=1.0,h=1.0,sp=0):             # 별 : 끓는 듯한 겉면 + 가장자리 + 번지는 빛
    u=round(u*20)/20; c=stc(u); q=.62 if u<1.3 else .86 if u<2.4 else .55
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); V=tc.outputs['Generated']; lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.38; d=tuple(v*q*(.55 if i and u<2 else 1) for i,v in enumerate(c)); b=tuple(min(1,v*1.10+.05) for v in c); cr=ramp(A,L,_nz(A,L,V,7.5,9,.66),((.34,d),(.52,c),(.70,b))); e=A('ShaderNodeEmission'); L(cr.outputs[0],e.inputs[0]); L(_mapr(A,L,lw.outputs['Facing'],.1,1,1.30*k,.70*k),e.inputs[1]); return e.outputs[0]
    e=bpy.data.objects.new('st',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=(0,sp+.10*math.sin(t*.8),0); ob('sb',sph(r,emi(('star',u,round(k,2)),f)),parent=e); halo((p[0],p[1]+r*.25,p[2]),r*2.5*h,c,1.0*k*h,'hs')
    if mark:
        w=math.exp(-((u-1.7)/.75)**2); mc=(1,round(lerp(.86,.10,w),2),round(lerp(.70,.004,w),2)); o=engrave(e,r*1.02,onball(r),1.03); b=o.data.materials[0].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*mc,1); b.inputs['Emission Color'].default_value=(*mc,1); b.inputs['Emission Strength'].default_value=lerp(2.6,1.0,w)
        q_=ob('jr',None,parent=e); q_.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.004*math.cos(a),r*1.004*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.026,M(mc,.4,0,lerp(4.0,1.2,w)),True,q_)
    return e
def peak(zf,t,k=1.0):                                 # 산꼭대기 : 바위 능선과 천문대
    rk=T_('pk1','#0d1220','#2b3550',.8,.85,.98,0,.6,9,fine=6)
    grid(-34,34,np.linspace(-15,20,90),170,lambda X,Y:zf-.10+.22*np.sin(X*.9+.4)*np.cos(Y*.7)+.12*np.sin(X*2.3+Y*1.9)+.05*np.sin(X*6.1-Y*5.3)-np.maximum(0,Y-7)*.16-np.maximum(0,np.abs(X)-6)*.05,rk)
    for y,h,c1,c2,ph in((26,3.4,'#0a1430','#16244a',.4),(23,2.2,'#070d20','#0f1a36',2.2)): grid(-40,40,[y,y+3,y+6],170,lambda X,Y,h=h,ph=ph,y=y:zf-2.2+h*(.5+.5*np.sin(X*.21+ph))+.5*np.abs(np.sin(X*.83+ph*3))+.22*np.abs(np.sin(X*2.1+ph))-np.where(Y>y+1,0,4),T_('rg%d'%y,c1,c2,.5,.9,1,0,0))
    for x,y,s in((3.5,5.5,1.0),(-4.6,9,.72)):                                          # 천문대 : 원통 + 열린 지붕
        w=T_('dm','#8f9ab4','#dfe6f4',1.4,.45,.6,0,.08); R=1.45*s; z0=zf-.35; cyl((x,y,z0),(x,y,z0+1.15*s),R,w); curve([(x+R*1.02*math.cos(a),y+R*1.02*math.sin(a),z0+1.15*s) for a in np.linspace(0,6.2832,60)],.06*s,M('#4a5672',.35,.7),True)
        ob('dc',lathe([(R*math.cos(a),R*math.sin(a)*1.02) for a in np.linspace(0,math.pi/2-.001,18)],w,56),(x,y,z0+1.18*s)); P=[(x-.30*s+R*1.015*math.cos(a)*-.34,y-R*1.02*math.cos(a)*.94,z0+1.18*s+R*1.03*math.sin(a)) for a in np.linspace(.18,1.45,20)]
        for a,b in zip(P,P[1:]): cyl(a,b,.20*s,M((1,.42,.12),.6,0,.9),n=12)
        for j in(-1,0,1): box((.20*s,.05,.34*s),(x+j*.62*s,y-math.sqrt(R*R-(j*.62*s)**2)-.01,z0+.58*s),M((1,.70,.32),.5,0,4.5*k),.01)
        L=bpy.data.lights.new('wl','POINT'); L.energy=26*s; L.color=(1,.62,.25); ob('wl',L,(x,y-2.0*s,zf+.7))
    area((-6,-9,8),5,420*k,(.45,.60,1),(0,0,-2)); area((7,7,8),4,620*k,(.40,.55,1),(0,3,-3))
ORI=dict(be=(-1.55,2.05),bl=(1.02,1.82),a1=(-.42,.02),a2=(-.05,.20),a3=(.32,.40),sa=(-1.02,-1.72),ri=(1.55,-1.45)); OLN=(('be','bl'),('be','a1'),('bl','a3'),('a1','a2'),('a2','a3'),('a1','sa'),('a3','ri'),('sa','ri'))
def anvil(x,y,z):                                     # 모루와 통나무
    m=T_('anv','#1c2026','#4a525c',3,.28,.5,.85,.18); wd_=T_('stp','#2a180c','#6b4424',3,.7,.9,0,.5,8,stretch=(3,3,.4)); cyl((x,y,z),(x,y,z+1.25),1.15,wd_); [curve([(x+1.17*math.cos(a),y+1.17*math.sin(a),z+h) for a in np.linspace(0,6.2832,60)],.045,M('#3a4048',.4,.9),True) for h in(.25,1.0)]
    box((1.7,1.1,.24),(x,y,z+1.37),m,.05); box((.85,.75,.46),(x,y,z+1.70),m,.10); box((2.5,1.15,.46),(x,y,z+2.12),m,.05); ob('hn',lathe([(.0001,1.25),(.10,1.0),(.30,.35),(.42,0)],m,32),(x+1.22,y,z+2.14)).rotation_euler=(0,math.pi/2-.10,0); return z+2.35
def smithy(t,heat):                                   # 어두운 대장간
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.030,.022,.020,1); bg.inputs[1].default_value=1; zf=-3.9
    box((30,.4,26),(0,6.2,4),T_('brk4','#2c1c17','#6a4232',1.1,.75,.95,0,.5,8,fine=5),0); [box((30,.06,.07),(0,5.97,zf+.62*j),M('#120c0a',.95),0) for j in range(26)]; [box((.07,.06,.56),(-13+1.4*i+(j%2)*.7,5.97,zf+.31+.62*j),M('#120c0a',.95),0) for j in range(22) for i in range(20) if abs(-13+1.4*i)<8]
    box((40,40,.3),(0,-4,zf-.15),T_('flr4','#17120f','#4b3a2c',.8,.6,.9,0,.5,9,fine=6),0)
    for x in(-2.9,2.9): box((1.1,1.5,3.6),(x,5.2,zf+1.8),T_('stn','#3a3533','#837a72',1.6,.8,.95,0,.6),.10)          # 화로
    box((7.2,1.7,.8),(0,5.15,zf+3.95),T_('stn','#3a3533','#837a72',1.6,.8,.95,0,.6),.10); box((4.8,1.2,.9),(0,5.2,zf+.45),T_('stn','#3a3533','#837a72',1.6,.8,.95,0,.6),.05); rg=random.Random(2)
    for i in range(80): x=rg.uniform(-2.1,2.1); y=rg.uniform(4.7,5.6); g=rg.random()*(.6+.4*math.sin(t*3+i)); ball((x,y,zf+.95+rg.uniform(0,.25)),rg.uniform(.10,.19),M((round(.25+.75*max(0,g),1),round(.10+.12*max(0,g),2),.01),.8,0,round(3.6*max(0,g),1)))
    for i,x in enumerate((-1.4,-.5,.45,1.35)): flame(x,5.0-.1*(i%2),zf+1.0,1.25,1.5+.5*(i%2)+.25*math.sin(t*5+i*2),t,i)
    hd=M('#8a5a30',.6); st=M('#6b7480',.3,.9)
    for i,x in enumerate((-4.0,-3.45,3.5,4.05)): curve([(x,5.85,1.7),(x,5.85,3.1)],.05,hd); box((.52,.24,.26),(x,5.80,3.15),st,.04)
    L=bpy.data.lights.new('hr','POINT'); L.energy=780+80*math.sin(t*11)+30*math.sin(t*23); L.color=(1,.42,.12); L.shadow_soft_size=.6; ob('hr',L,(0,4.0,zf+1.9)); area((-5,-7,6),4,640,(.55,.68,1),(0,0,-1)); area((5,-7,3),3,380,(1,.72,.45),(0,0,-1))
IRK=((0,(.17,.18,.20),0),(500,(.17,.17,.18),0),(700,(.45,.022,.006),.9),(900,(.85,.060,.010),2.0),(1100,(1,.24,.02),3.0),(1200,(1,.52,.08),3.8),(1400,(1,.86,.52),5.0))
def ironball(p,r,T,t):                                # PARKTICLE 의 역할 : 달군 쇠공
    for (a,c,e),(b,d,f) in zip(IRK,IRK[1:]):
        if T<=b: v=(T-a)/(b-a); col=tuple(round(lerp(x,y,v),2) for x,y in zip(c,d)); es=round(lerp(e,f,v),1); break
    m=mat('ib%s%.1f'%(col,es),col,.34,.9 if T<500 else .2,col,es*.62); e=bpy.data.objects.new('ib',None); S.collection.objects.link(e); e.location=p; ob('ibb',sph(r,m),parent=e); w=sm((T-950)/350); mc=(1,round(lerp(.80,.07,w),2),round(lerp(.62,.004,w),2)); o=engrave(e,r*1.02,onball(r),1.04); b=o.data.materials[0].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*mc,1); b.inputs['Emission Color'].default_value=(*mc,1); b.inputs['Emission Strength'].default_value=lerp(2.4,.8,w)
    q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.004*math.cos(a),r*1.004*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.026,M(mc,.4,0,lerp(4.0,1.0,w)),True,q)
    if T>500: halo((p[0],p[1]+r*.3,p[2]),r*2.6,col,.16*es,'hi'); L=bpy.data.lights.new('ig','POINT'); L.energy=26*es; L.color=tuple(max(.04,v) for v in col); L.shadow_soft_size=r; ob('ig',L,(p[0],p[1]-1.4,p[2]+.5))
def tscale(t,u,al,z=-3.15):                            # 온도 막대 : 색이 이어지는 띠와 손잡이
    n=48; W_=6.4
    for i in range(n): x=-W_/2+W_*(i+.5)/n; box((W_/n*1.02,.10,.26),(x,-1.2,z),M(stc(3*(i+.5)/n),.5,0,1.1),0)
    x=-W_/2+W_*u/3; ball((x,-1.42,z),.27,M('#ffffff',.3,0,1.3)); tag('낮은 온도',(-2.45,-1.3,z-.66),58,'#ffffff',al); tag('높은 온도',(2.45,-1.3,z-.66),58,'#ffffff',al)
def s4(t):
    zf=-3.55
    if t<s0(2)-.2:                                    # 천문대 밤하늘 : 공이 하늘에 걸려 빨간 별이 된다
        T1=.80; p0=(-1.75,-1.2,.35); stars(t,1.25); peak(zf,t); q=opening(t,(-2.35,-6,2.05),.0128,p0,T1,.62); v=ease(t,T1-.05,T1+.35); b=ease(t,.35,.75)
        if q: jball(q[0],q[1],q[2],0)
        else: star(p0,.62+.36*v,0,t,1,.9+.5*math.exp(-6*(t-T1)),max(.02,v)); L=bpy.data.lights.new('l1','POINT'); L.energy=130*v; L.color=(1,.16,.05); ob('l1',L,(-1.75,-1.0,-1.1))
        star((1.75,-1.0,.35),.98,3,t,0,1.0,1); L=bpy.data.lights.new('l2','POINT'); L.energy=130; L.color=(.2,.4,1); ob('l2',L,(1.75,-1.0,-1.1))
        k_=pop(t,1.30); 
        if k_: tag('빨간 별',(-1.75,-2.2,-1.35),74,'#ff8a70',min(1,k_),max(.05,k_)); tag('파란 별',(1.75,-2.2,-1.35),74,'#9cc4ff',min(1,k_),max(.05,k_))
        k_=pop(t,s0(0)+2.25)
        if k_: tag('더 뜨거워!',(1.75,-2.2,2.00),84,'#ffd60a',min(1,k_),max(.05,k_))
        k_=pop(t,s0(1)+1.7)
        if k_: tag('왜?',(-1.75,-2.2,2.05),120,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.35+.7*u,-17.4+.6*u,.35),(0,0,-.30),52,.5)
    elif t<s0(3)-.25:                                 # 대장간 : 쇠공이 빨강 → 노랑 → 하양에 가깝게
        T=float(np.interp(t,(s0(2)+.3,7.69,8.9,9.5,10.2,10.9),(150,520,900,1080,1230,1400))); smithy(t,T); top=anvil(0,0,-3.9); r=1.12; ironball((0,-.05,top+r),r,T,t); rg=random.Random(6)
        for i in range(int(46*sm((T-600)/600))): v=(t*rg.uniform(.35,.7)+rg.random())%1; ball((rg.uniform(-1.6,1.6)+.4*math.sin(t*2+i),rg.uniform(-.8,.6),top+.2+4.6*v),.030*(1-v)+.006,M((1,.45,.08),.5,0,6))
        nm,c=('700 ℃','#ff6a4a') if T<800 else ('900 ℃','#ff7a50') if T<1000 else ('1,100 ℃','#ffa24a') if T<1160 else ('1,200 ℃','#ffd23c') if T<1320 else ('1,400 ℃','#fff6c8')
        if T>=640: tag('약 '+nm,(0,-1.4,2.95),96,c,ease(T,640,720))
        k_=pop(t,7.75); al=1-ease(T,930,995)
        if k_ and al>0: tag('붉은색',(2.65,-1.4,.75),80,'#ff7a5c',min(1,k_)*al,max(.05,k_))
        k_=pop(t,10.0); al=1-ease(t,10.75,10.9)
        if k_ and al>0: tag('노란색',(2.65,-1.4,.75),80,'#ffd23c',min(1,k_)*al,max(.05,k_))
        k_=pop(t,10.95)
        if k_: tag('거의 흰색',(2.60,-1.4,.75),80,'#fff6dc',min(1,k_),max(.05,k_))
        z=ease(t,s0(2)-.2,s0(3)); cam((-.3+.6*z,-17.0+1.5*z,.75),(0,0,-.35),52,.5)
    elif t<s0(4)-.3:                                  # 같은 공이 별로 : 표면 온도에 따라 적 → 황 → 백 → 청
        a=s0(3); u=float(np.interp(t,(a+1.0,15.05,15.42,15.68,15.95,16.18,16.55),(0,0,1,1,2,2,3))); w=t-a+.25; stars(t,1.1); g=ease(w,0,.7); star((0,0,.45),lerp(1.12,1.95,g),u,t,1,1.0,.75)
        nm=(('적색','약 3,300 ℃','#ff8a70'),('황색','약 5,500 ℃','#ffd76a'),('백색','약 9,700 ℃','#ffffff'),('청색','약 30,000 ℃','#8fb8ff'))[int(u+.5)]; al=ease(t,a+.95,a+1.2); tag(nm[0],(0,-2.2,4.15),112,nm[2],al); tag(nm[1],(0,-2.2,3.25),74,'#ffffff',al)
        k_=pop(t,a+.15); al2=1-ease(t,a+.8,a+.95)
        if k_ and al2>0: tag('별',(0,-2.2,3.7),120,'#ffd60a',min(1,k_)*al2,max(.05,k_))
        tscale(t,u,ease(t,a+.5,a+.9),-3.0); cam((.3*math.sin(t*.4),-17.2,.55),(0,0,.0),52,.5)
    elif t<s0(5)-.3:                                  # 우리 태양은 황색 별
        a=s0(4); w=t-a+.3; stars(t,1.1); R=((-3.10,.68,0,'적색'),(-1.08,.92,1,'황색'),(1.15,.85,2,'백색'),(3.10,.84,3,'청색')); f_=ease(t,a+.7,a+1.1)
        for i,(x,r,u,nm) in enumerate(R): v=pop(w,.05+.10*i); star((x,.12*i,.35),r*max(.05,v)*(1+.22*f_*(i==1)),u,t,i==1,1 if i==1 else 1-.45*f_,.55+.15*(i==1)*f_); tag(nm,(x,-1.6,-1.45),70,'#ffffff',min(1,v)*(1 if i==1 else 1-.35*f_))
        k_=pop(t,a+.75)
        if k_: tag('태양',(-1.08,-1.6,2.75),104,'#ffd60a',min(1,k_),max(.05,k_))
        k_=pop(t,a+1.35)
        if k_: tag('표면 약 5,500 ℃',(-.35,-1.6,-2.75),82,'#ffd76a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/3),-17.2+.4*sm(w/3),.55),(0,0,.05),52,.5)
    elif t<s0(6)-.3:                                  # 오리온자리 : 가지 않고도 비교한다
        a=s0(5); w=t-a+.3; stars(t,1.0); peak(zf,t); P={k:(x*1.12,3,z*1.08+1.75) for k,(x,z) in ORI.items()}; g=ease(w,.2,1.0)
        for i,(p,q) in enumerate(OLN): curve([P[p],tuple(lerp(P[p][j],P[q][j],max(.01,g)) for j in range(3))],.016,M((.45,.62,1),.5,0,.9))
        for k,p in P.items():
            if k=='be': star(p,.42,0,t,1,1.1,1.25)
            elif k=='ri': star(p,.36,2.6,t,0,1.2,1.25)
            else: star(p,.13,2.4,t,0,1.3,1.5)
        k_=pop(w,.75)
        if k_: tag('베텔게우스',(-1.55,1.5,4.80),64,'#ff8a70',min(1,k_),max(.05,k_)); tag('리겔',(2.95,1.5,.35),64,'#a9caff',min(1,k_),max(.05,k_))
        k_=pop(t,a+2.35)
        if k_: tag('더 뜨거운 별',(1.75,1.5,-.85),84,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/4),-17.4,.45),(0,0,.0),52,.5)
    else:                                             # 예고 : 하늘을 가로지르는 뿌연 띠
        u=t-s0(6)+.3; stars(t,2.0+4.2*ease(u,.2,1.4)); peak(zf,t); e_=1-math.exp(-1.6*max(0,u-.2)); jball((-5.6+3.75*e_,-1.2,zf+.62),.55,3.75*e_/.55,0); L=bpy.data.lights.new('jl','POINT'); L.energy=40; L.color=(1,.45,.15); ob('jl',L,(-1.85,-3,zf+1.6)); k_=pop(u,1.75)
        if k_: tag('?',(1.2,-1.2,1.9),260,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/4),-17.4,.45),(0,0,.0),52,.5)
SC['star4']=dict(f=s4)
# ================= 지권 6 암석의 순환 : 화산이 보이는 산 위 → 마그마 방 → 강 → 땅속 → 다시 마그마 =================
def rmat(kind,g=0,w=0,sc=1.0):                         # 암석 겉면. g : 0 굳음 → 1 녹음(마그마), w : 줄무늬가 휘는 정도
    g=round(g*20)/20; w=round(w*20)/20; k=('rk',kind,g,w,sc)
    if k in _m: return _m[k]
    m,n,b,A,L=nodes('rk'+str(k)); tc=A('ShaderNodeTexCoord'); mp=A('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sc,)*3; L(tc.outputs['Object'],mp.inputs[0]); V=mp.outputs[0]; nz=_nz(A,L,V,2.3,8,.6); fi=_nz(A,L,V,22,4,.6)
    if kind=='gran':
        vo=A('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=7.5; L(V,vo.inputs['Vector']); sp=A('ShaderNodeSeparateColor'); L(vo.outputs['Color'],sp.inputs[0]); r=ramp(A,L,sp.outputs[0],((0,(.030,.030,.036)),(.17,(.035,.034,.040)),(.18,(.60,.56,.52)),(.45,(.62,.59,.55)),(.46,(.58,.36,.28)),(.68,(.55,.34,.27)),(.69,(.36,.36,.38)),(1,(.80,.78,.74)))); r.color_ramp.interpolation='CONSTANT'; col=r.outputs[0]
    else:
        s=A('ShaderNodeSeparateXYZ'); L(V,s.inputs[0]); n1=_nz(A,L,V,.55,3,.5); q=_mth(A,L,'ADD',_mth(A,L,'MULTIPLY',s.outputs[2],1.0),_mth(A,L,'MULTIPLY',_mth(A,L,'SUBTRACT',n1,.5),.25+3.0*w)); q=_mth(A,L,'ADD',q,_mth(A,L,'MULTIPLY',_mth(A,L,'SUBTRACT',nz,.5),.10+.25*w))
        def bands(cs,f):
            u=_mth(A,L,'FRACT',_mth(A,L,'MULTIPLY',q,f),0); st=[]
            for i,c in enumerate(cs): st+=[((i+.12)/len(cs),c),((i+.88)/len(cs),c)]
            return ramp(A,L,u,st).outputs[0]
        a=bands(((.46,.29,.14),(.62,.45,.26),(.33,.19,.10),(.54,.40,.27),(.40,.20,.09)),.42); c=bands(((.70,.68,.65),(.07,.07,.085),(.52,.44,.42),(.12,.11,.13)),1.05); mx=A('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[0].default_value=min(1,w*1.15); L(a,mx.inputs[6]); L(c,mx.inputs[7]); col=mx.outputs[2]
    d=A('ShaderNodeMix'); d.data_type='RGBA'; d.blend_type='MULTIPLY'; d.inputs[0].default_value=.55; L(col,d.inputs[6]); L(ramp(A,L,fi,((.30,(.45,.45,.45)),(.65,(1,1,1)))).outputs[0],d.inputs[7]); L(d.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62
    bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.05; L(_mth(A,L,'ADD',nz,_mth(A,L,'MULTIPLY',fi,.5)),bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    if g>0:                                            # 달아오르는 틈 → 전체
        h=_mth(A,L,'ADD',_mth(A,L,'MULTIPLY',nz,-2.9),1.80*g+.62); h=_mth(A,L,'MINIMUM',_mth(A,L,'MAXIMUM',h,0),1); L(ramp(A,L,h,((0,(0,0,0)),(.18,(.30,.008,.001)),(.45,(.80,.055,.003)),(.75,(1,.14,.008)),(1,(1,.30,.025)))).outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.0; dk=A('ShaderNodeMix'); dk.data_type='RGBA'; dk.inputs[0].default_value=min(1,g*1.1); L(d.outputs[2],dk.inputs[6]); dk.inputs[7].default_value=(.03,.012,.008,1); L(dk.outputs[2],b.inputs['Base Color'])
    _m[k]=m; return m
def rmesh(sd,n=0):                                     # 각진 바위 조각
    k=('rf',sd)
    if k not in _s:
        import bmesh
        rg=np.random.default_rng(sd+5); bm=bmesh.new(); P=rg.normal(size=(16,3)); P/=np.linalg.norm(P,axis=1)[:,None]
        for p in P*rg.uniform(.80,1.0,(16,1)): bm.verts.new(p)
        r=bmesh.ops.convex_hull(bm,input=bm.verts); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.09,segments=2,affect='EDGES'); me=bpy.data.meshes.new('rf'); bm.to_mesh(me); bm.free(); _s[k]=me; keep(bpy.data.meshes) if 0 else None
    return _s[k].copy()
def rock(p,r,kind='gran',g=0,w=0,rot=0,sc=(1,1,1),mark=1,az=0,parent=None,ks=1.0):   # PARKTICLE 의 역할 : 암석
    e=bpy.data.objects.new('rk',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=(0,rot,az); e.scale=sc
    if parent: e.parent=parent
    ob('rb',sph(r,rmat(kind,g,w,ks/r if r>.5 else 1.0/max(r,.05))),parent=e)
    if mark:
        h=sm((g-.35)/.3); mc=(round(lerp(1,.20,h),2),round(lerp(.13,.004,h),3),round(lerp(.008,.001,h),3)); o=engrave(e,r*1.10,onball(r*1.004),1.04); b=o.data.materials[0].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*mc,1); b.inputs['Emission Color'].default_value=(*mc,1); b.inputs['Emission Strength'].default_value=lerp(1.5,.5,h)
        q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.006*math.cos(a),r*1.006*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.030,M(mc,.4,0,round(lerp(2.4,.6,h),1)),True,q)
    return e
def nolink(c=(.006,.006,.010)):
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(*c,1); bg.inputs[1].default_value=1
def plight(p,e,c,r=.6): L=bpy.data.lights.new('pl','POINT'); L.energy=e; L.color=c; L.shadow_soft_size=r; ob('pl',L,p)
C6SKY=((0,(1.0,.42,.12)),(.16,(.85,.28,.14)),(.36,(.30,.16,.22)),(.62,(.045,.085,.18)),(1,(.008,.022,.070)))
def volcano(t,zf,hw=2.9):                                     # 화산이 보이는 산꼭대기의 저녁
    nolink((.10,.09,.14)); K=C6SKY
    quad([(-70,60,-18),(70,60,-18),(70,60,60),(-70,60,60)],emi('c6sky',lambda A,L:(lambda e:(L(ramp(A,L,zfac(A,L,-3,34),K).outputs[0],e.inputs[0]),e.outputs[0])[1])(A('ShaderNodeEmission'))))
    vm=T_('vol','#170f16','#4a2f33',.5,.85,1,0,.8,9,fine=6); P=[(1.7,8.6),(2.1,8.9),(3.0,7.6),(4.6,5.0),(7.2,1.9),(11.5,-1.0),(19,-3.5)]; o=ob('vo',lathe(P,vm,120),(5.6,44,zf-1.6)); me=o.data; c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); a=np.arctan2(c[:,1],c[:,0]); f=1+.07*np.sin(a*9)+.04*np.sin(a*21+1); c[:,0]*=f; c[:,1]*=f; me.vertices.foreach_set('co',c.ravel()); me.update()
    halo((5.6,41,zf+7.8),4.2,(1,.22,.03),1.5+.25*math.sin(t*5),'vh')
    for k,(x0,sw) in enumerate(((4.9,.4),(6.1,-.5))): curve([(x0+sw*math.sin(j*.9)+(x0-5.6)*j*.55,43.2-j*.9-1.2,zf+7.1-j*1.25) for j in range(5)],.13,M((1,.16,.02),.6,0,3.2))
    for i in range(9): u=(t*.10+i/9)%1; ball((5.6+1.4*math.sin(i*2.1)+5*u*u,42.5,zf+7.9+9*u),.7+2.4*u,emi(('smk',round(1-u,1)),lambda A,L,u=round(1-u,1):gelmix(A,L,(.10,.07,.10),.40*u)))
    for y,h,c1,c2,ph in((27,3.6,'#1c1420','#3a2832',.2),(17,2.6,'#120e16','#2c2028',2.4)): grid(-42,42,[y,y+3,y+7],220,lambda X,Y,h=h,ph=ph,y=y:zf-4.3+h*(.5+.5*np.sin(X*.24+ph))+.7*np.abs(np.sin(X*.71+ph*3))+.28*np.abs(np.sin(X*2.3+ph))-np.where(Y>y+1,0,5),T_('cr%d'%y,c1,c2,.6,.9,1,0,.6))
    rk=T_('led','#3a3438','#8f8580',.9,.75,.95,0,.9,9,fine=6)      # 바위가 얹힌 봉우리 끝 : 가장자리가 뚝 떨어진다
    def gz(X,Y):
        X=np.asarray(X,float); Y=np.asarray(Y,float); e_=hw+.45*np.sin(Y*1.3+.6)+.22*np.sin(Y*3.7)+np.maximum(0,-Y-2)*.16; d=np.maximum(0,np.abs(X-.1)-e_)+np.maximum(0,Y-1.5-.3*np.sin(X*2.1))*.9
        return zf+(.16*np.sin(X*1.1+.5)*np.cos(Y*.8)+.10*np.abs(np.sin(X*2.1+Y*1.4))+.05*np.abs(np.sin(X*5.3-Y*4.1)))*np.minimum(1,(X**2+Y**2)/5+.12)-1.9*d**.9-.35*np.abs(np.sin(d*3.1+X))*np.minimum(1,d)
    grid(-9,9,np.linspace(-15,7,170),300,gz,rk)
    cl=emi('sea6',lambda A,L:gelmix(A,L,(.80,.47,.40),.20)); rc=random.Random(12)
    for i in range(46):                                                                # 발아래 깔린 구름
        x=-15+30*((i*.618)%1)+.5*math.sin(t*.25+i); y=9+5*rc.random(); o=ball((x,y,zf-3.6+.5*rc.random()),1.5+1.1*rc.random(),cl,(1.7,1,.42))
    rg=random.Random(4)
    for i in range(26):
        x=rg.choice((-1,1))*rg.uniform(2.0,hw+.5); y=rg.uniform(-4,1.2); s=rg.uniform(.10,.36); o=ob('st',rmesh(i%6),(x,y,float(gz(x,y))+s*.40),rk); o.scale=(s,s*.9,s*.75); o.rotation_euler=(rg.random()*6,rg.random()*6,0)
    area((7,18,9),6,2600,(1,.46,.18),(0,0,-1)); area((-6,-10,8),6,820,(.62,.74,1),(0,0,-1)); area((5,-9,3),4,260,(1,.72,.50),(0,0,-1))
def gelmix(A,L,c,a):
    e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); m=A('ShaderNodeMixShader'); lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; L(_mapr(A,L,lw.outputs['Facing'],.15,.9,a,0),m.inputs[0]); L(A('ShaderNodeBsdfTransparent').outputs[0],m.inputs[1]); L(e.outputs[0],m.inputs[2]); return m.outputs[0]
def cave(t,g,pool=1,zp=-2.35):                          # 땅속 마그마 방 : 바위벽과 녹은 바닥
    nolink((.004,.003,.004)); g=round(g*20)/20
    wl=T_('cvw','#140d0d','#4a332c',.7,.85,1,0,1.0,9,fine=6); X=np.linspace(-14,14,150)
    vs=[];nz=90
    for j,z in enumerate(np.linspace(-8,13,nz)):
        for x in X: vs.append((x,3.6-.055*x*x-.030*(z-.6)**2+.55*math.sin(x*1.3+z*.8)*math.cos(z*1.1)+.22*abs(math.sin(x*3.1+z*2.3))+.10*math.sin(x*7-z*6),z))
    i=np.arange((nz-1)*150).reshape(nz-1,150)[:,:-1].ravel(); me=bpy.data.meshes.new('cv'); me.from_pydata(vs,[],np.c_[i,i+1,i+151,i+150].tolist()); me.shade_smooth(); ob('cv',me,m=wl)
    if pool: grid(-14,14,np.linspace(-13,5,110),200,lambda X_,Y_:zp+.07*np.sin(X_*1.3+t*.9)*np.cos(Y_*1.1-t*.6)+.04*np.sin(X_*2.7-Y_*2.1+t*1.3),rmat('gran',g*.80,0,.62))
    if g>.05: plight((-3,-3,zp+1.2),330*g,(1,.30,.06),1.2); plight((3.2,-2,zp+1.0),330*g,(1,.30,.06),1.2); plight((0,2.2,zp+.8),260*g,(1,.24,.04),1)
    area((-6,-10,7),5,380+520*(1-g),(.70,.80,1),(0,0,0)); area((6,-9,5),4,120+300*(1-g),(1,.78,.60),(0,0,0))
    rg=random.Random(3)
    for i in range(int(46*g)): v=(t*rg.uniform(.16,.34)+rg.random())%1; ball((rg.uniform(-4.4,4.4)+.3*math.sin(t+i),rg.uniform(-2.5,2),zp+6.5*v),.035*(1-v)+.008,M((1,.35,.05),.5,0,5))
def slope(X): X=np.asarray(X,float); return -3.05+4.35/(1+np.exp((X+1.15)*2.1))+.10*np.sin(X*2.7)*(X<0.3)
def frag(i,u,rg):                                     # 조각 하나의 길 : 비탈을 튀며 내려가 물에 실려 쌓인다
    pass
def river(t,a):
    nolink((.09,.11,.15)); K=((0,(.34,.40,.46)),(.5,(.16,.21,.29)),(1,(.05,.075,.13)))
    quad([(-60,40,-14),(60,40,-14),(60,40,40),(-60,40,40)],emi('c6rn',lambda A,L:(lambda e:(L(ramp(A,L,zfac(A,L,-4,20),K).outputs[0],e.inputs[0]),e.outputs[0])[1])(A('ShaderNodeEmission'))))
    for y,h,c1,c2,ph in((26,5.2,'#33424e','#4c5c68',.9),(15,3.6,'#22303a','#394a52',2.9)): grid(-42,42,[y,y+3,y+7],220,lambda X,Y,h=h,ph=ph,y=y:-2.8+h*(.5+.5*np.sin(X*.26+ph))+.6*np.abs(np.sin(X*.83+ph*3))+.2*np.abs(np.sin(X*2.6+ph))-np.where(Y>y+1,0,5),T_('rv%d'%y,c1,c2,.6,.9,1,0,.6))
    gm=T_('slp','#3b342f','#8a7a6a',1.0,.8,.95,0,.8,9,fine=6); grid(-9,9,np.linspace(-2.2,9,70),260,lambda X,Y:slope(X)+.12*np.sin(Y*1.9+X)*np.minimum(1,np.abs(Y+.6)/2)+.05*np.abs(np.sin(X*5+Y*4)),gm)
    X=np.linspace(-9,9,220); Z=slope(X)+.05*np.abs(np.sin(X*5-8.8)); n=len(X); me=bpy.data.meshes.new('fr'); me.from_pydata([(x,-2.2,z) for x,z in zip(X,Z)]+[(x,-2.2,-18) for x in X],[],[(i,i+1,n+i+1,n+i) for i in range(n-1)]); ob('fr',me,m=rmat('sed',0,.12,.8))
    wz=-1.25; quad([(-.55,-2.15,wz-2.2),(9,-2.15,wz-2.2),(9,-2.15,wz),(-.55,-2.15,wz)],emi('wtf',lambda A,L:flatmix(A,L,(.03,.22,.34),.26)))
    m,n_,b,A,L=nodes('wts'); b.inputs['Base Color'].default_value=(.05,.24,.34,1); b.inputs['Roughness'].default_value=.10; b.inputs['Alpha'].default_value=.80; no=A('ShaderNodeTexNoise'); no.noise_dimensions='4D'; no.inputs['W'].default_value=t*.9; no.inputs['Scale'].default_value=1.6; g=A('ShaderNodeNewGeometry'); mp=A('ShaderNodeMapping'); mp.inputs['Location'].default_value=(-t*1.8,0,0); L(g.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],no.inputs['Vector']); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.2; L(no.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    quad([(-1.2,-2.15,wz),(9,-2.15,wz),(9,9,wz),(-1.2,9,wz)],m)
    for i in range(70):
        v=(t*1.9+i*.618)%1; x=(i*2.399)%13-6.5; z=7.5-12*v
        if z>max(float(slope(x+.25*v)),wz)+.05: cyl((x+.25*v,-3.4+(i%5)*1.6,z),(x+.27*v,-3.4+(i%5)*1.6,z+.42),.011,M((.70,.84,1),.5,0,.55),n=6)
    area((-6,-10,9),6,1500,(.80,.90,1),(0,0,-1)); area((6,-9,5),5,520,(1,.86,.70),(0,0,-2)); area((3,8,8),5,900,(.70,.85,1),(0,0,-1))
    tb=a+1.45; R=1.22; p=(-3.05,-.6,float(slope(-3.05))+R*.86)
    if t<tb:
        k=.03*math.sin(t*46)*sm((t-tb+.45)/.4); rock((p[0]+k,p[1],p[2]),R,'gran',0)
        for i in range(int(6*ease(t,tb-.7,tb-.1))):                                   # 금이 간다
            q=i*1.05+.3; curve([(p[0]+k+R*1.01*math.cos(q)*s_*math.cos(.2*s_*math.sin(i*3+s_*9)),p[1]-R*1.01*math.sqrt(max(0,1-(s_*.96)**2))-.01,p[2]+R*1.01*math.sin(q)*s_) for s_ in np.linspace(.12,.92,8)],.022,M('#100c0a',.9))
    else:
        rg=random.Random(8); u=t-tb; puff(p,R*1.1,min(1,u/.30)) if 0 else None; N=54
        for i in range(N+1):
            mk=i==N; r=.44 if mk else rg.choice((.13,.17,.22,.28,.33)); d=0 if mk else rg.uniform(0,.30); q=rg.uniform(0,6.28); s_=R*rg.random()**.5*.8; x0,z0=p[0]+s_*math.cos(q),p[2]+s_*math.sin(q); y=-1.75 if mk else rg.uniform(-1.75,1.6); x1=1.55 if mk else rg.uniform(.75,5.2); col=min(3,int(rg.random()*2.6)); T=1.75 if mk else rg.uniform(1.2,2.1); v=max(0,min(1,(u-d)/T)); vv=1-(1-v)**1.7; x=lerp(x0,x1,vv); gr=float(slope(x))+r*.85; zt=gr+(0 if mk else .22*col*(r<.25)); hop=.75*abs(math.sin(v*math.pi*3.2))*(1-v)**1.3; w_=sm(v*4.5); z=lerp(z0-1.2*u*u*0,gr,w_)+hop; z=max(gr,z) if v<.8 else lerp(max(gr,z),zt,sm((v-.8)/.2)); an=(x-x0)/r*.8
            if mk: rock((x,lerp(p[1]-.4,y,w_),z),r,'gran',0,0,an-(x1-x0)/r*.8)
            else: o=ob('fg',rmesh(i%6),(x,lerp(p[1],y,w_),z),rmat('gran',0,0,1.6)); o.scale=(r*1.1,)*3; o.rotation_euler=(i*1.3,an+i,i*.7)
        for i in range(130):                                                          # 고운 모래
            d=rg.uniform(.2,.9); v=max(0,min(1,(u-d)/1.5)); x1=rg.uniform(.6,5.4); y=rg.uniform(-2.0,1); ball((lerp(p[0]+rg.uniform(-.8,.8),x1,v**.8),y,float(slope(lerp(p[0],x1,v**.8)))+.05+.9*(1-v)*abs(math.sin(v*6+i))),.045*(v>0)+.0001,M(rg.choice(('#d9b27c','#b98d5c','#efe2cc')),.8))
def flatmix(A,L,c,a):
    e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); m=A('ShaderNodeMixShader'); m.inputs[0].default_value=a; L(A('ShaderNodeBsdfTransparent').outputs[0],m.inputs[1]); L(e.outputs[0],m.inputs[2]); return m.outputs[0]
def deepbg(hot=0):                                     # 땅속 배경 : 아래로 갈수록 뜨겁다
    nolink((.014,.012,.016)); h=round(hot*10)/10; K=((0,(.02+.85*h,.012+.12*h,.012)),(.22,(.03+.30*h,.018+.025*h,.020)),(.5,(.035,.026,.030)),(1,(.020,.022,.034)))
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); n=_nz(A,L,g.outputs['Position'],.22,8,.62); e=A('ShaderNodeEmission'); L(ramp(A,L,zfac(A,L,-14,14),K).outputs[0],e.inputs[0]); L(_mapr(A,L,n,.30,.70,.45,1.35),e.inputs[1]); return e.outputs[0]
    quad([(-40,16,-40),(40,16,-40),(40,16,26),(-40,16,26)],emi(('dbg',h),f))
def block(zb,h,w,g=0,W=6.3):                           # 암석 덩이 : 쌓인 층 → (열·압력) → 휜 줄무늬
    o=box((W,3.0,4.0),(0,1.2,0),rmat('sed',g,w,1.0),.14); o.location=(0,1.2,zb+h/2); o.scale=(1,1,h/4.0); return o
def pebs(zb,h,w=0):                                    # 층 속 조각들 : 열과 압력을 받으면 납작하게 눌리며 줄무늬에 녹아든다
    rg=random.Random(5); k=1-sm((w-.35)/.5)
    for i in range(26):
        x=rg.uniform(-2.8,2.8); z=rg.uniform(.08,.92); s_=rg.uniform(.10,.25)
        if k<.03 or abs(x)<1.15 and -.36<z-.45<.36: continue
        o=ob('pb',rmesh(i%6),(x,-.30+.24*(1-k),zb+h*z),rmat('gran',0,0,1.4)); v=sm(w/.7); o.rotation_euler=(i*(1-v),i*2*(1-v),i*.5); o.scale=(s_*1.15*(1+.9*v),s_,s_*(1-.72*v))
def fred(): return M((.95,.055,.035),.4,0,1.1)
def crust6(t):
    if t<s0(2)-.2:                                    # 산꼭대기 : 공이 화강암 바위가 된다 → 옛날엔 마그마
        zf=-3.0; T1=.80; R=1.62; p0=(0,-.6,zf+R*.93); volcano(t,zf); q=opening(t,(-2.35,-6,2.05),.0128,(p0[0],p0[1],zf+.62),T1,.62); g=ease(t,1.85,2.55)*(1-ease(t,3.55,4.25))
        if q: jball(q[0],q[1],q[2],0)
        else:
            v=max(.02,pop(t,T1-.02)); r=lerp(.62,R,min(1.05,v)); rock((p0[0],p0[1],zf+r*.93),r,'gran',max(g,.55*(1-ease(t,T1,T1+.35)))); puff((0,-.8,zf+r),R*1.2,min(1,(t-T1)/.35)) if t<T1+.35 else None
        if g>.05: plight((0,-3.4,-.6),420*g,(1,.30,.06)); halo((0,1.2,p0[2]),R*2.4,(1,.24,.03),1.0*g,'mh'); rg=random.Random(6)
        for i in range(int(34*g)): v=(t*random.Random(i).uniform(.3,.6)+i*.37)%1; ball((-1.6+3.2*((i*.618)%1)+.3*math.sin(t*2+i),-1.2,p0[2]+3.6*v),.035*(1-v)+.006,M((1,.40,.06),.5,0,5))
        k_=pop(t,1.95); al=1-ease(t,3.5,3.7)
        if k_ and al>0: tag('먼 옛날',(0,-2.4,1.75),96,'#ffb35c',min(1,k_)*al,max(.05,k_))
        k_=pop(t,s0(1)+.55)
        if k_: tag('영원히?',(0,-2.4,1.75),110,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.5+1.0*u,-17.4+.9*u,.55),(0,0,-.25),52,.5)
    elif t<s0(3)-.25:                                 # 땅속 : 마그마가 식어 굳으면 화성암
        a=s0(2); g=1-ease(t,a+.75,a+1.75); cave(t,g); rock((0,-1.0,-.35-.25*(1-g)+.10*math.sin(t*1.6)*g),1.85,'gran',g)
        if g>.05: halo((0,1.0,-.3),3.6,(1,.26,.03),.6*g,'mh')
        k_=pop(t,a+.10); al=1-ease(t,a+1.05,a+1.2)
        if k_ and al>0: tag('마그마',(0,-2.4,2.95),112,'#ff9a4a',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+1.80)
        if k_: tag('화성암',(0,-2.4,2.95),120,'#ffd60a',min(1,k_),max(.05,k_))
        z=sm((t-a+.2)/3); cam((-.4+.8*z,-17.2+.9*z,.75),(0,0,.0),52,.5)
    elif t<s0(4)-.25:                                 # 땅 위 : 부서지고 실려 쌓인다
        a=s0(3); river(t,a); k_=pop(t,a+1.50); al=1-ease(t,a+2.55,a+2.7)
        if k_ and al>0: tag('부서짐',(-1.6,-2.6,3.75),100,'#ffffff',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+2.95)
        if k_: tag('쌓임',(2.2,-2.6,.05),100,'#ffd60a',min(1,k_),max(.05,k_))
        z=sm((t-a+.25)/4); cam((-.5+1.0*z,-17.6+.7*z,.55),(-.15+.3*z,0,.05),52,.5)
    elif t<s0(5)-.25:                                 # 눌리고 굳으면 퇴적암
        a=s0(4); u=t-a+.25; deepbg(.1); c=ease(t,a+.35,a+1.15); h=lerp(4.7,3.55,c); zb=-2.75; block(zb,h,0); r=.88; rock((0,-.42,zb+h*.40),r,'gran',0,0,0); pebs(zb,h)
        fl=ease(u,.0,.5); zt=zb+h
        for i,(c1,c2) in enumerate((('#a8713c','#e0b578'),('#7a4c28','#bd8a55'))): gr=max(.02,ease(t,a-.30+.22*i,a+.12+.22*i)); z=zt+.46*i+.23*gr; box((6.3,3.0,.46*gr),(0,1.2,z),T_('nl%d'%i,c1,c2,2.4,.8,.95,0,.7,9,fine=6),.10)
        for i in range(150):                                                          # 쏟아지는 모래와 자갈
            rr=random.Random(i); t0=a-.35+.75*rr.random(); v=(t-t0)/.42
            if 0<v<1: x=rr.uniform(-3,3); z=lerp(zt+4.6,zt+.3,v*v); s_=.05+.11*((i*.71)%1)**3; ball((x,-.2+1.2*((i*.29)%1),z),s_,M(('#d9b27c','#b98d5c','#efe2cc','#8c8a88')[i%4],.8))
        A_=ease(t,a+.35,a+.55)*(1-ease(t,a+1.25,a+1.38))
        if A_>.35: [arrow((x,-.9,zt+1.05+1.55),(x,-.9,zt+1.05+1.55-1.45*A_),fred(),.17) for x in(-1.9,0,1.9)]
        k_=pop(t,a+1.35)
        if k_: tag('퇴적암',(0,-2.2,zt+2.25),120,'#ffd60a',min(1,k_),max(.05,k_))
        area((-6,-10,8),5,1100,(.86,.92,1),(0,0,-1)); area((6,-9,4),4,620,(1,.82,.62),(0,0,-1)); area((0,6,9),5,500,(.6,.75,1),(0,0,0)); cam((-.4+.8*sm(u/2.6),-17.2+.5*sm(u/2.6),.75),(0,0,.0),52,.5)
    elif t<s0(6)-.25:                                 # 깊은 땅속 : 녹지 않고 열과 압력 → 변성암
        a=s0(5); u=t-a+.25; ht=ease(t,a+.3,a+1.6); w=ease(t,a+1.55,a+3.35); deepbg(.2+.8*ht); h=lerp(3.75,3.15,w); zb=-2.10; block(zb,h,w); pebs(zb,h,w); rock((0,-.42,zb+h*.5),.88,'gran',0,0,0,(lerp(1,1.42,w),1,lerp(1,.66,w))); plight((-2.2,-3.2,-4.4),900*ht,(1,.20,.03),1); plight((2.2,-3.2,-4.4),900*ht,(1,.20,.03),1)
        A_=ease(t,a+1.55,a+1.9)
        if A_>.35:
            for x in(-2.0,0,2.0): arrow((x,-.9,zb+h+1.75),(x,-.9,zb+h+1.75-1.55*A_),fred(),.18); arrow((x,-.9,zb-1.55),(x,-.9,zb-1.55+1.40*A_),fred(),.18)
        for i in range(int(40*ht)): v=(t*random.Random(i).uniform(.25,.5)+i*.37)%1; ball((-4.6+9.2*((i*.618)%1),-1+2*((i*.41)%1),-6.5+4.6*v),.04*(1-v)+.008,M((1,.30,.04),.5,0,4))
        k_=pop(t,a+.75); al=1-ease(t,a+1.6,a+1.75)
        if k_ and al>0: tag('녹지 않고',(0,-2.2,2.95),100,'#ffffff',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+1.95); al=1-ease(t,a+3.1,a+3.25)
        if k_ and al>0: tag('열과 압력',(0,-2.2,3.95),100,'#ff8a70',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+3.35)
        if k_: tag('변성암',(0,-2.2,3.95),120,'#ffd60a',min(1,k_),max(.05,k_))
        area((-6,-10,8),5,1000,(.86,.92,1),(0,0,-1)); area((6,-9,4),4,420,(1,.82,.62),(0,0,-1)); cam((-.4+.8*sm(u/4.6),-17.4+.8*sm(u/4.6),.75),(0,0,.1),52,.5)
    elif t<s0(7)-.25:                                 # 더 뜨거워져 녹으면 다시 마그마
        a=s0(6); u=t-a+.25; g=ease(t,a-.1,a+1.0); s_=ease(t,a+.65,a+1.55); cave(t,lerp(.55,1,g)); z=lerp(-2.10,-5.2,s_)
        if s_<.99: block(z,lerp(3.15,2.4,s_),1,min(1,.10+g))
        w=1-s_; rock((0,-.75,lerp(-.52,-.45,s_)+.08*math.sin(t*2)*s_),lerp(.88,1.75,s_),'gran',min(1,.10+g*1.1),0,0,(lerp(1.42,1,s_),1,lerp(.66,1,s_))); halo((0,1.5,-.4),4.0,(1,.26,.03),.7*g,'mh')
        k_=pop(t,a+1.15)
        if k_: tag('다시 마그마',(0,-2.4,2.95),112,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.4+.8*sm(u/2.3),-17.2+.8*sm(u/2.3),.75),(0,0,.0),52,.5)
    elif t<s0(8)-.3:                                  # 순서는 하나가 아니다 : 암석의 순환
        a=s0(7); u=t-a+.25; deepbg(.6); P=dict(m=(-2.55,0,-1.75),i=(-2.0,0,1.95),d=(1.95,0,1.95),s=(2.55,0,-1.75),k=(0,0,-2.35)); P=dict(i=(0,0,3.30),d=(2.62,0,1.45),s=(1.75,0,-1.75),k=(-1.75,0,-1.75),m=(-2.62,0,1.45)); r=.74
        def ar(p,q,m,k,rr=.075):
            if k<=.02: return
            A_,B=Vector(P[p]),Vector(P[q]); d=(B-A_).normalized(); s=A_+d*(r+.16); e=B-d*(r+.20); arrow(tuple(s),tuple(s+(e-s)*max(.12,k)),m,rr)
        for i,n in enumerate('idskm'):
            v=pop(u,.05+.07*i)
            if not v: continue
            x,y,z=P[n]
            if n=='d':
                for j in range(15): o=ob('pd',rmesh(j%6),(x-.55+.275*(j%5),y-.25+.25*(j//5),z-.38+.32*(j//5)+.05*math.sin(j*3)),rmat('gran',0,0,1.6)); o.scale=(.20*v,)*3; o.rotation_euler=(j,j*2,j)
            else: rock((x,y,z),r*max(.05,v),dict(i='gran',s='sed',k='sed',m='gran')[n],1 if n=='m' else 0,1 if n=='k' else 0,mark=0,ks=2.0 if n in 'sk' else 1.0)
            tag(dict(i='화성암',d='퇴적물',s='퇴적암',k='변성암',m='마그마')[n],(x,-1.6,z-1.12 if n in 'sk' else z+1.12),66,'#ffb35c' if n=='m' else '#ffffff',min(1,v))
        wm=M((.80,.86,.95),.4,0,.7); ym=M((1,.68,.05),.4,0,1.3)
        for i,(p,q) in enumerate(('mi','id','ds','sk','km')): ar(p,q,wm,ease(u,.35+.10*i,.65+.10*i))
        for i,(p,q) in enumerate(('ik','kd','sm')): ar(p,q,ym,ease(t,a+.95+.16*i,a+1.3+.16*i),.06)
        W_='mikdsm'; f=max(0,min(4.999,(t-a-.75)/.62)); j=int(f); v=sm(f-j); A_,B=Vector(P[W_[j]]),Vector(P[W_[j+1]]); q=A_+(B-A_)*v; k_=pop(u,.6)
        if k_: jball((q.x,-1.25,q.z),.40*max(.05,k_),(q.x)*2.2,0)
        area((-6,-10,8),6,1300,(.86,.92,1),(0,0,.5)); area((6,-9,4),5,700,(1,.82,.62),(0,0,.5)); cam((-.35+.7*sm(u/4.6),-17.4,.75),(0,0,.25),52,.5)
    else:                                             # 예고 : 바위 옆에 흙과 새싹
        u=t-s0(8)+.3; zf=-3.0; volcano(t,zf,6.5); rock((-1.35,.4,zf+1.35),1.5,'gran',0,mark=0); so=T_('soil','#24150c','#5a3a22',2.6,.9,1,0,1,9,fine=7); X=np.linspace(.2,3.6,60)
        grid(.1,3.7,np.linspace(-2.6,.8,60),70,lambda X_,Y_:zf-.10+.85*np.exp(-(((X_-1.9)/.95)**2+((Y_+.9)/.90)**2))+.03*np.sin(X_*17)*np.cos(Y_*15),so); g=ease(u,.3,1.5); z0=zf+.70; gm=M('#6fd03c',.45,0,.12); top=(1.9+.10*g,-.95,z0+1.35*g+.02); curve([(1.9,-.9,z0-.1),(1.88,-.92,z0+.7*g),top],.065,gm)
        for s_ in(-1,1):
            if g>.3: o=ball((top[0]+s_*.46*g,-.95,top[2]+.15*g),.52*g,gm,(1,.55,.20)); o.rotation_euler=(.2,-s_*.55,0)
        e_=1-math.exp(-1.7*max(0,u-.2)); jball((-5.6+5.95*e_,-2.7,zf+.50),.50,5.95*e_/.50,0); k_=pop(u,1.65)
        if k_: tag('?',(1.9,-2.4,1.95),230,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.4+.8*sm(u/4),-17.4,.55),(0,0,-.25),52,.5)
SC['crust6']=dict(f=crust6)
# ================= 물질의 구성 4 원자의 구조 : 밤의 축구 경기장 → 원자 속 =================
def pball(p,r,kind,al=1,glow=0):                       # 양성자 · 중성자 · 전자. 색과 함께 기호를 적는다
    c,sg={'p':((.86,.085,.045),'+'),'n':((.34,.38,.45),''),'e':((.030,.30,.85),'−')}[kind]; g=round(glow*10)/10
    ball(p,r,mat('pb%s%.1f'%(kind,g),c,.26,0,c,(.12 if kind!='e' else .35)+1.1*g))
    if sg: o=text(sg,r*1.55,(p[0],p[1]-r*(1.0 if sg=='+' else .93),p[2]+(r*.03 if sg=='+' else 0)),M('#ffffff',.5,0,1.5),r*.05)
def prot(p,r,u=1,g=0):                                 # PARKTICLE 의 역할 : 원자핵 속 양성자 (u : 0 주황 공 → 1 빨간 양성자). 색과 크기는 다른 양성자와 같다
    u=round(u*20)/20; g=round(g*10)/10; c=tuple(round(lerp(a,b,u),3) for a,b in zip((.95,.155,.012),(.86,.085,.045))); e=bpy.data.objects.new('pr',None); S.collection.objects.link(e); e.location=p
    ob('eb',sph(r,mat('prj%.2f%.1f'%(u,g),c,.26,0,c,.12+1.1*g)),parent=e); q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.004*math.cos(a),r*1.004*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.030,M((1,.62,.25),.4,0,4.2),True,q)
    f,f0=onball(r*1.01,.16),onball(r,.16); w=sm(u); engrave(e,r*lerp(1.05,1.12,w),lambda a,b:f0(a-.20*r*w,b+r*lerp(.30,.10,w)))
    if u>.55: [curve([f(.46*r+(j*.045*r if h else 0),-.36*r+(0 if h else j*.045*r)) for j in range(-4,5)],r*.062,M((1,1,1),.4,0,2.2),parent=e) for h in(0,1)]
    return e
def epos(i,t,R,c=(0,0,0)):                             # 정해진 고리를 돌지 않는다 : 원자핵 둘레를 이리저리
    a=3.1*t+i*2.1+.9*math.sin(t*1.7+i*1.3); b=1.05*math.sin(t*2.3+i*2.4); r=R*(.72+.24*math.sin(t*2.9+i*2.6)); return (c[0]+r*math.cos(a)*math.cos(b),c[1]+r*.8*math.sin(a)*math.cos(b),c[2]+r*math.sin(b))
def trail(f,t,r,n=9,dt=.016,col=(.10,.45,1)):
    for j in range(1,n): p=f(t-j*dt); ball(p,r*(1-j/n)*.80,emi(('tr',round(j/n,2),col),lambda A,L,j=j:gelmix(A,L,col,.15*(1-j/n))))
def nuc4(p,s,np_,nn,t,glow=0,cnt=None,jack=0):                 # 원자핵 : 빽빽하게 뭉친 양성자와 중성자
    k=('nuc',np_,nn)
    if k not in _s:
        rg=np.random.default_rng(np_*7+nn); X=rg.normal(size=(np_+nn,3))*.8
        for _ in range(900):
            X*=.985; D=X[:,None]-X[None]; d=np.linalg.norm(D,axis=2)+np.eye(len(X))*9; o=np.maximum(0,2-d); X+=(D/d[...,None]*o[...,None]).sum(1)*.25
        X-=X.mean(0); best=(-1,)                                                       # 양성자가 모두 앞에서 보이는 방향으로 돌린다
        for _ in range(500):
            q_,_r=np.linalg.qr(rg.normal(size=(3,3))); Y=X@q_; vis=[i for i in range(len(Y)) if all(Y[j,1]>=Y[i,1]-.05 or math.hypot(Y[i,0]-Y[j,0],Y[i,2]-Y[j,2])>1.62 for j in range(len(Y)) if j!=i)]; pr=[]
            for i in sorted(vis,key=lambda i:Y[i,1]):
                if len(pr)<np_ and all(math.hypot(Y[i,0]-Y[j,0],Y[i,2]-Y[j,2])>1.75 for j in pr): pr.append(i)
            sc=len(pr)*10+(min(4,len(vis)-len(pr)) if len(pr)==np_ else 0)-.2*sum(Y[i,1] for i in pr)
            if sc>best[0]: best=(sc,Y,pr)
        X,pr=best[1:]; assert len(pr)==np_,len(pr)
        _s[k]=(X,pr)
    X,pr=_s[k]; r=.40*s
    for i,x in enumerate(X):
        q=(p[0]+x[0]*r+.02*s*math.sin(t*9+i*2),p[1]+x[1]*r,p[2]+x[2]*r+.02*s*math.cos(t*8+i)); P_=i in pr
        g=glow if P_ and (cnt is None or pr.index(i)<cnt) else 0
        if jack and i==pr[0]: prot(q,r*(1+.10*g),1,g); continue
        pball(q,r*(1+.10*g),'p' if P_ else 'n',1,g)
def atombg(t,z=0,k=1.0):                               # 원자 속 : 짙은 남색 빈 공간과 옅은 전자 구름
    nolink((.004,.008,.020))
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); mp=A('ShaderNodeMapping'); mp.inputs['Location'].default_value=(t*.25,0,t*.12); L(g.outputs['Position'],mp.inputs[0]); n=_nz(A,L,mp.outputs[0],.16,7,.6); e=A('ShaderNodeEmission'); L(ramp(A,L,n,((.34,(.0010,.0022,.008)),(.54,(.0035,.0085,.028)),(.74,(.016,.022,.070)))).outputs[0],e.inputs[0]); e.inputs[1].default_value=k; return e.outputs[0]
    quad([(-40,20,-40),(40,20,-40),(40,20,40),(-40,20,40)],emi(('abg',round(t*8)),f)); rg=random.Random(12)
    for i in range(90): ball((rg.uniform(-9,9),rg.uniform(4,15),(rg.uniform(-13,13)+t*.35+13)%26-13),rg.choice((.018,.026,.036)),M((.45,.70,1),.5,0,rg.choice((.5,1.0,2.0))))
    area((-6,-10,8),5,760,(.88,.94,1),(0,0,0)); area((6,-9,3),4,300,(1,.80,.62),(0,0,0)); area((0,5,7),5,500,(.35,.60,1),(0,0,0))
def ant(x,y,z,s,t):                                    # 개미 한 마리
    m=M('#1a0e0a',.22,0); b=.02*math.sin(t*7); H=z+.42*s+b; ball((x-.74*s,y,H+.10*s),.27*s,m,(1,.9,.9)); ball((x-.18*s,y,H),.25*s,m,(1.45,.75,.75)); ball((x+.25*s,y,H+.03*s),.12*s,m); ball((x+.80*s,y,H+.10*s),.40*s,m,(1.30,.95,.88))
    for i,(x0,x1) in enumerate(((-.38,-.80),(-.18,-.12),(.0,.62))):
        for sd in(-1,1): w=.07*s*math.sin(t*9+i*2+sd); curve([(x+x0*s,y+sd*.12*s,H-.05*s),(x+(x0+(x1-x0)*.45)*s+w,y+sd*.42*s,H+.24*s),(x+x1*s+w,y+sd*.66*s,z+.02)],.034*s,m)
    for sd in(-1,1): curve([(x-.88*s,y+sd*.08*s,H+.28*s),(x-1.10*s,y+sd*.16*s,H+.60*s+.03*math.sin(t*5+sd)),(x-1.42*s,y+sd*.22*s,H+.50*s)],.024*s,m); ball((x-.90*s,y+sd*.17*s-.02,H+.16*s),.055*s,M('#e8f0ff',.1,0,.5))
def m4_stadium(t,zf=-3.0):
    nolink((.006,.010,.024)); box((90,90,.3),(0,24,zf-.15),T_('soil2','#0b1a0a','#16300f',2,.8,.95,0,.4),.02); grass(-10,10,-12.5,23,zf,190000)
    quad([(-60,60,-10),(60,60,-10),(60,60,50),(-60,60,50)],emi('nsk',lambda A,L:(lambda e:(L(ramp(A,L,zfac(A,L,-2,30),((0,(.030,.055,.13)),(.4,(.010,.020,.060)),(1,(.003,.006,.020)))).outputs[0],e.inputs[0]),e.outputs[0])[1])(A('ShaderNodeEmission'))))
    rg=random.Random(3)
    for i in range(9): curve([(26*math.sin(a)*(1+.035*i),6+22*math.cos(a)*(1+.045*i),zf+.6+i*.82) for a in np.linspace(-1.35,1.35,40)],.50,M('#0f1728',.7))
    for i in range(520): a=rg.uniform(-1.2,1.2); k=rg.randrange(9); ball((26*math.sin(a)*(1+.035*k),6+22*math.cos(a)*(1+.045*k)-.45,zf+1.25+k*.82),.13,M(rg.choice(((1,.75,.45),(.5,.7,1),(1,.9,.8),(1,.4,.3),(.4,1,.7))),.5,0,rg.choice((.4,1.0,2.6))))
    for x,y in((-11.5,33),(11.5,33)):
        cyl((x,y,zf),(x,y,8.6),.20,M('#20283a',.4,.7)); box((5,.3,2.9),(x,y-.2,9.4),M('#10151f',.5),.05)
        for i in range(5):
            for j in range(3): ball((x-1.8+i*.9,y-.5,8.5+j*.9),.30,M((.85,.93,1),.4,0,26))
        area((x*1.1,24,13),4,4600,(.80,.90,1),(0,0,zf),1.6)
    curve([(8.2*math.cos(a),7+7.0*math.sin(a),zf+.17) for a in np.linspace(0,6.2832,90)],.10,M('#e8f0ea',.8,0,.12),True); cyl((-14,7,zf+.16),(14,7,zf+.16),.10,M('#e8f0ea',.8,0,.12))
    area((-5,-9,7),4,1050,(.78,.88,1),(0,0,zf)); area((6,-7,4),3,320,(1,.78,.55),(1,0,zf))
def elem4(t):
    if t<s0(2)-.2:                                    # 축구장만 한 원자 : 원자핵은 개미 한 마리, 공은 전자가 되어 관중석 쪽을 누빈다
        zf=-3.0; T1=.80; R=.72; m4_stadium(t,zf); p0=(-2.05,-1.6,zf+R+.08); cyl((.95,-1.5,zf),(.95,-1.5,zf+.20),1.95,T_('spot','#c9d4cc','#f4f8f4',6,.8,.95,0,.4)); ant(1.05,-1.6,zf+.20,1.12,t)
        q=opening(t,(-2.35,-6,1.15),.0128,p0,T1,R)
        if q: jball(q[0],q[1],q[2],0)
        else:
            t2=s0(1)-.15; h=abs(math.sin((t-T1)*5))*.35*math.exp(-2.4*(t-T1)); u=ease(t,t2,t2+.45)
            if t<t2: jball((p0[0],p0[1],p0[2]+h),R,0,0)
            else:
                v=ease(t,t2,t2+.75); p1=(.95,-2.75,zf+.20+.36); prot((lerp(p0[0],p1[0],v),lerp(p0[1],p1[1],v),lerp(p0[2],p1[2],v)+1.3*math.sin(math.pi*v)),lerp(R,.36,v),ease(t,t2+.2,t2+.75))      # 개미 옆, 원자핵 자리로 폴짝
        for i in(0,1,2):                                                               # 전자들
            v=ease(t,s0(1)+.1+.15*i,s0(1)+.5+.15*i)
            if v>.02: g=lambda s,i=i:(3.6*math.cos(2.4*s+i*2.2),6+3*math.sin(1.9*s+i),3.0+1.7*math.sin(3.0*s+i*1.9)); trail(g,t,.42*v); pball(g(t),.54*v,'e')
        k_=pop(t,2.25)
        if k_: tag('원자핵',(1.0,-2.4,-.55),104,'#ff9d8f',min(1,k_),max(.05,k_))
        k_=pop(t,s0(1)+.35)
        if k_: tag('나머지는?',(0,-2.4,1.45),112,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.5+1.0*u,-17.4+1.0*u,1.0),(0,0,-.45),52,.35)
    elif t<s0(3)-.3:                                  # 원자 속으로 : 한가운데의 원자핵
        a=s0(2); atombg(t); z=ease(t,a-.2,a+1.9); s=lerp(.10,1.95,z**1.6); c=(0,0,.35)
        for i in range(60):                                                            # 빨려 들어가는 느낌
            rr=random.Random(i); v=((t-a+.2)*.8+rr.random())%1; b=rr.uniform(0,6.28); r=1.2+10*v; k=(1-ease(t,a+1.3,a+1.9))
            if k>.05: cyl((r*math.cos(b),2-16*v,.35+r*math.sin(b)),(r*1.10*math.cos(b),2-16*v-1.0,.35+r*1.10*math.sin(b)),.020*k,M((.35,.65,1),.5,0,1.6),n=6)
        nuc4(c,s,3,4,t,ease(t,a+3.0,a+3.4)*(.6+.4*math.sin(t*7)),None,1); halo((0,2.5,.35),3.6*z+.6,(1,.30,.16),.35,'nh')
        for i in(0,1,2):
            R=lerp(1.2,6.8,z); f=lambda s,i=i:epos(i,s*.8,R,c)
            trail(f,t,.26); pball(f(t),lerp(.10,.40,z),'e')
        k_=pop(t,a+2.35); al=1-ease(t,a+3.75,a+3.9)
        if k_ and al>0: tag('(+)전하',(0,-2.4,3.75),104,'#ff9d8f',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+4.10)
        if k_: tag('원자핵',(0,-2.4,3.75),124,'#ffd60a',min(1,k_),max(.05,k_))
        cam((.35*math.sin(t*.5),-17.2,.55),(0,0,.0),52,.5)
    elif t<s0(4)-.25:                                 # 둘레의 전자, 나머지는 빈 공간
        a=s0(3); w=t-a+.3; atombg(t); z=ease(t,a-.3,a+.9); c=(0,0,.55); R=lerp(6.8,3.0,z); nuc4(c,lerp(1.95,.52,z),3,4,t,0,None,1); halo((0,2.5,.55),3.9,(.10,.35,1),.12*z*(1-ease(t,a+2.5,a+3.3)),'ec')
        for i in(0,1,2): f=lambda s,i=i:epos(i,s,R,c); trail(f,t,.27); pball(f(t),.40,'e')
        k_=pop(t,a+1.0); al=1-ease(t,a+3.0,a+3.15)
        if k_ and al>0: tag('전자 (-)',(0,-3.4,4.15),112,'#9fd3ff',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+3.35)
        if k_: tag('대부분 빈 공간',(0,-3.4,4.15),108,'#ffd60a',min(1,k_),max(.05,k_)); LEAD.append(((-.75,-3.4,3.75),(-1.45,0,1.75),'#ffd60a',min(1,k_)))
        cam((.35*math.sin(t*.5),-17.2,.55),(0,0,.0),52,.5)
    elif t<s0(6)-.3:                                  # 양성자 수가 원소를 정한다
        a=s0(4); w=t-a+.25; atombg(t); b=s0(5)
        for x,n,nn,nm,T0 in((-2.35,3,4,'리튬',a+.15),(2.35,4,5,'베릴륨',a+1.40)):
            v=max(.02,pop(w,.02+.12*(x>0))); c=(x,0,1.05); cn=int(max(0,min(n,(t-T0)/.17))); g=1 if t<b else .55+.45*math.sin((t-b)*7); nuc4(c,1.02*min(1,v),n,nn,t,g,cn,x<0); halo((x,2.5,1.05),2.35,(.10,.35,1),.30,'e2')
            for i in range(n):
                f=lambda s,i=i:epos(i+(x>0)*1.7,s*.85,2.0,c); trail(f,t,.20)
                pball(f(t),.31,'e')
            if cn: tag('양성자 %d개'%cn,(x,-2.2,-1.45),78,'#ff9d8f',1)
            k_=pop(t,T0+(.85 if n==3 else .70))
            if k_: tag(nm,(x,-2.2,3.75),100,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,b+1.40)
        if k_: tag('양성자 수가 정해!',(0,-2.2,-2.55),100,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/5.6),-17.2,.6),(0,0,.0),52,.5)
    elif t<s0(7)-.3:                                  # 전자 하나가 떠나도 여전히 리튬
        a=s0(6); w=t-a+.3; atombg(t); c=(0,0,.55); nuc4(c,1.40,3,4,t,.85*ease(t,a+1.3,a+1.6),None,1); halo((0,2.5,.55),2.9,(.10,.35,1),.30,'e3')
        def ep_(i,s): q=epos(i,s,2.8,c); return (q[0],q[1],q[2] if q[2]>c[2] else c[2]-(c[2]-q[2])*.46)    # 아래 글자 자리는 비켜 돈다
        for i in(1,2): f=lambda s,i=i:ep_(i,s); trail(f,t,.27); pball(f(t),.42,'e')
        def f(s): v=ease(s,a+.35,a+1.35); q=ep_(0,s); e_=(3.5+.12*math.sin(s*3),-1.2,3.75+.12*math.cos(s*2.3)); return tuple(lerp(x,y,v) for x,y in zip(q,e_))
        trail(f,t,.30); pball(f(t),.42,'e'); k_=pop(t,a+1.25)
        if k_: tag('전자 2개',(-1.9,-2.4,3.75),88,'#9fd3ff',min(1,k_),max(.05,k_))
        else: tag('전자 3개',(-1.9,-2.4,3.75),88,'#9fd3ff',ease(w,.1,.3))
        k_=pop(t,a+1.45)
        if k_: tag('양성자 3개 그대로',(0,-2.4,-1.70),84,'#ff9d8f',min(1,k_),max(.05,k_))
        k_=pop(t,a+2.60)
        if k_: tag('여전히 리튬!',(0,-2.4,-2.72),108,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/4),-17.2,.6),(0,0,.0),52,.5)
    else:                                             # 예고 : 양성자 수대로 줄 세우기
        u=t-s0(7)+.3; atombg(t,k=.8); SY='H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca'.split(); CP=[(0,0),(7,0)]+[(i,1) for i in range(8)]+[(i,2) for i in range(8)]+[(0,3),(1,3)]; CC=('#c94a3c','#d07a2e','#b99a2a','#4f9a4a','#2f9a8c','#3a7ec8','#6a5fd0','#a050b8'); P=[(-4.13+1.18*x,0,3.30-1.38*y) for x,y in CP]; n=max(0,min(20,(u-.25)/.105))
        for i in range(20):
            v=max(0,min(1,(n-i)*1.0)); x,y,z=P[i]
            if v<=0: box((1.06,.10,1.24),(x,.10,z),M('#101a30',.5,.2),.06); continue
            k=1+.18*math.sin(v*math.pi); box((1.06*k,.28,1.24*k),(x,0,z),M(CC[CP[i][0]],.38,.1,.10),.08); text(SY[i],.60*k,(x,-.17*k,z-.14),M('#ffffff',.5,0,.9),.012); text(str(i+1),.28*k,(x-.27,-.17*k,z+.40),M('#ffffff',.5,0,.9),.008)
        j=min(18.999,max(0,n-.5)); i=int(j); v=sm(j-i); A_,B=P[i],P[i+1]; d=math.hypot(A_[0]-B[0],A_[2]-B[2]); e_=ease(u,2.5,3.1); q=(lerp(A_[0],B[0],v),-1.0,lerp(A_[2],B[2],v)+.22+.35*math.sin(v*math.pi)); q=tuple(lerp(a_,b_,e_) for a_,b_ in zip(q,(-.55,-1.0,-.84))); jball(q,.44,j*1.2,0); k_=pop(u,2.85)
        if k_: tag('?',(2.1,-1.6,-1.0),230,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/4.3),-17.2,.6),(0,0,.0),52,.5)
SC['elem4']=dict(f=elem4)
# ================= 사람 : MakeHuman 기본 몸 (CC0, 자유 사용). 관절을 돌려 자세를 잡는다 =================
HU={}
def hu_():
    if not HU:
        d=np.load(ROOT+'hu/hu.npz'); HU.update(V=d['V'].astype(float),F=[tuple(dict.fromkeys(f)) for f in d['F'].tolist()],H=d['H'].astype(float),T=d['T'].astype(float),P=d['P'],B={b:i for i,b in enumerate(d['B'].tolist())},I=d['I'],W=d['W'].astype(float))
    return HU
def _unit(v): v=np.asarray(v,float); return v/max(1e-9,np.linalg.norm(v))
def _rot(a,ang): a=_unit(a); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+math.sin(ang)*K+(1-math.cos(ang))*K@K
def _turn(a,b):                                            # a 방향을 b 방향으로 돌리는 가장 짧은 회전
    a,b=_unit(a),_unit(b); c=float(a@b); x=np.cross(a,b)
    return np.eye(3) if np.linalg.norm(x)<1e-7 else _rot(x,math.acos(max(-1,min(1,c))))
def _frame(d,up): d=_unit(d); s=_unit(np.cross(d,up)); return np.array([d,s,np.cross(s,d)]).T
def hu_pose(aim={},hand={},curl={}):                       # aim 뼈 : 향할 방향 / hand 'R' : (손끝 방향, 손등 방향) / curl 'R' : (네 손가락, 엄지) 굽힘
    h=hu_(); B,H,T,P=h['B'],h['H'],h['T'],h['P']; n=len(P); R=[None]*n; O=np.zeros((n,3)); NM={i:b for b,i in B.items()}; TO={'upperarm01':'lowerarm01','lowerarm01':'wrist','upperleg01':'lowerleg01'}
    def rest(s): w,f3,f2,f5=(H[B[k+'.'+s]] for k in('wrist','finger3-1','finger2-1','finger5-1')); d=_unit(f3-w); l=f2-f5; u=np.cross(l,d) if s=='L' else np.cross(d,l); return d,_unit(u),_unit(l)   # 손끝, 손등, 새끼→검지
    for i in range(n):
        p=P[i]; Rp=R[p] if p>=0 else np.eye(3); O[i]=O[p]+Rp@(H[i]-H[p]) if p>=0 else H[i]; R[i]=Rp; b=NM[i]; k,_,s=b.partition('.')
        if b in aim: R[i]=_turn(Rp@(H[B[TO[k]+'.'+s]]-H[i]),aim[b])@Rp
        if k=='lowerarm02' and s in hand:                 # 팔뚝이 손목 쪽으로 절반쯤 비틀린다
            d,u,l=rest(s); ax=_unit(H[B['wrist.'+s]]-H[B['lowerarm01.'+s]]); Ra=Rp; w_=Ra@u; t_=np.asarray(hand[s][1],float); a_=Ra@ax; w_=_unit(w_-a_*(w_@a_)); t_=_unit(t_-a_*(t_@a_)); g=math.atan2(float(np.cross(w_,t_)@a_),float(w_@t_)); R[i]=_rot(a_,g*.55)@Rp
        if k=='wrist' and s in hand: d,u,l=rest(s); R[i]=_frame(*hand[s])@_frame(d,u).T
        if s in curl and k[:6]=='finger':
            d,u,l=rest(s); c=curl[s][1] if k[6]=='1' else curl[s][0]; c=c if not hasattr(c,'__len__') else c[int(k[6])-2]; ax=R[B['wrist.'+s]]@(l if s=='R' else -l)*(1 if s=='R' else 1)
            if k[6]=='1': ax=_unit(ax*.25+R[B['wrist.'+s]]@u*(.9 if s=='R' else -.9))
            fit=len(curl[s])>2 and k[6]!='1'; Rq=Rp             # 셋째 값이 있으면 네 손가락을 가지런히 모은 뒤 굽힌다
            if fit and k[8]=='1':
                Rw=R[B['wrist.'+s]]; D_,U_,L_=Rw@d,Rw@u,Rw@l; f_=Rp@(H[B['%s-2.%s'%(k[:7],s)]]-H[i]); f_=_unit(f_-U_*(f_@U_)); g_=D_+L_*(-.12,-.05,0,.03)[int(k[6])-2]; g_=_unit(g_-U_*(g_@U_)); Rq=_rot(U_,math.atan2(float(np.cross(f_,g_)@U_),float(f_@g_)))@Rp
            R[i]=_rot(ax,c*{'1':.9,'2':1.25 if fit else 1.1,'3':.75}[k[8]]*HU.get('sg',1))@Rq
    A=np.array(R); t_=O-np.einsum('nij,nj->ni',A,H); V=h['V']; X=np.einsum('vkij,vj->vki',A[h['I']],V)+t_[h['I']]; X=(X*h['W'][...,None]).sum(1); return X,(lambda b,e=0:(O[B[b]]+A[B[b]]@((T if e else H)[B[b]]-H[B[b]])))
def hu_part(s='R'):                                        # 손과 팔뚝만
    if 'prt' not in HU:
        h=hu_(); ok=np.array([any(x in b for x in('wrist','metacarpal','finger','lowerarm')) and b.endswith('.R') for b in h['B']]); w=(ok[h['I']]*h['W']).sum(1); HU['prt']=[f for f in h['F'] if min(w[list(f)])>.5]
    return HU['prt']
def hu_mesh(X,m,loc=(0,0,0),s=1.0,F=None,sub=0):
    me=bpy.data.meshes.new('hu'); F=F or hu_()['F']; u=sorted({i for f in F for i in f}) if F is not hu_()['F'] else None
    if u is not None: q={i:j for j,i in enumerate(u)}; X=X[u]; F=[tuple(q[i] for i in f) for f in F]
    me.from_pydata((X*s+np.array(loc)).tolist(),[],F); me.shade_smooth(); o=ob('hu',me,m=m)
    if sub: z=o.modifiers.new('s','SUBSURF'); z.levels=z.render_levels=sub
    return o
def hu_skin():                                             # 살갗 : 속이 비치는 부드러운 색과 아주 얕은 결
    k='huskin'
    m=T_(k,'#d99a78','#eebb9b',3.0,.42,.58,0,.10,7); b=m.node_tree.nodes['Principled BSDF']
    for a,v in(('Subsurface Weight',.18),('Subsurface Scale',.12)): b.inputs[a].default_value=v
    b.inputs['Subsurface Radius'].default_value=(1,.35,.2); return m
def hu_sleeve(w,e,m,k=1.0,off=.62,seed=6):                 # 손목 w 에서 팔꿈치 e 쪽으로 이어지는 소매
    d=_unit(np.array(e)-np.array(w)); a=np.array(w)+d*off*k; n1=_unit(np.cross(d,(0,1,.01))); n2=np.cross(d,n1); rg=np.random.default_rng(seed); ph=rg.uniform(0,6,(3,4)); V=[]; Q=56; L_=np.r_[np.linspace(0,.5,9),np.linspace(.6,9,70)]
    for l in L_:
        r=.64+.045*l+(.045 if l<.42 else 0)+(.02 if .36<l<.44 else 0)
        for b in np.linspace(0,6.2832,Q+1)[:-1]: f=0 if l<.45 else min(1,(l-.45)/.5)*(.040*math.sin(2.6*l+2*math.cos(b+ph[0,0])+ph[0,1])+.026*math.sin(4.3*l-3*b+ph[1,1])+.016*math.sin(7*l+2*b+ph[2,2])); g=r*(1+f)*k; V.append(a+d*l*k+n1*g*math.cos(b)+n2*g*math.sin(b)*.92)
    F=[(i*Q+j,i*Q+(j+1)%Q,(i+1)*Q+(j+1)%Q,(i+1)*Q+j) for i in range(len(L_)-1) for j in range(Q)]; n=len(V); V+=[a+d*.5*k+(n1*.52*math.cos(b)+n2*.48*math.sin(b))*k for b in np.linspace(0,6.2832,Q+1)[:-1]]
    F+=[(j,n+j,n+(j+1)%Q,(j+1)%Q) for j in range(Q)]; me=bpy.data.meshes.new('sl'); me.from_pydata([tuple(v) for v in V],[],F); me.shade_smooth(); ob('sl',me,m=m)
# ================= 운동 3 자유 낙하 : 커다란 진공 실험실 =================
def v3_hall(t,zf=-3.2,sc=0,air=0,floor_=True,warm=1.0):    # 강철 갈비가 둘러싼 진공 실험실. sc : 떨어지는 만큼 벽이 위로 흐른다
    nolink((.010,.012,.018)); W_=T_('v3w','#2b333d','#4a5663',1.6,.35,.6,.75,.10,6); G_=M('#8a96a4',.28,.9); r=11.5
    arc=lambda z,rr=r:[(rr*math.sin(a),2+rr*math.cos(a)*.95,z) for a in np.linspace(-1.35,1.35,44)]
    n=44; A_=np.linspace(-1.45,1.45,n); vs=[(12*math.sin(a),2+12*math.cos(a)*.95,z) for z in(-16,18) for a in A_]; me=bpy.data.meshes.new('vw'); me.from_pydata(vs,[],[(i,i+1,n+i+1,n+i) for i in range(n-1)]); me.shade_smooth(); ob('vw',me,m=W_)
    st=2.15
    for i in range(-8,9):
        z=(i*st+sc)%(17*st)-8.5*st
        if floor_ and z<zf-.5: continue
        k=int(round((z-sc)/st))%2
        curve(arc(z),.26,G_)
        if k: curve(arc(z+st/2,11.35),.055,M((1,.50,.16),.4,0,round(6.5*warm,1)))
    for a in(-1.0,-.5,0,.5,1.0): curve([(11.2*math.sin(a),2+11.2*math.cos(a)*.95,z) for z in(-16,18)],.16,G_)
    if floor_:
        box((60,60,.4),(0,6,zf-.2),T_('v3f','#1b2129','#333d48',1.1,.12,.32,.6,.05,6),.02)
        for rr in(3.2,6.0): curve([(rr*math.cos(a),1.2+rr*math.sin(a),zf+.02) for a in np.linspace(0,6.2832,80)],.035,M((1,.50,.16),.4,0,3.2),True)
    if air>.02:
        rg=random.Random(5)
        for i in range(int(150*air)):
            x,y,z=rg.uniform(-5.6,5.6),rg.uniform(-2.6,4),rg.uniform(-9,9); z=(z+sc+.25*math.sin(t*1.3+i)+9)%18-9
            if not floor_ or z>zf+.1: ball((x+.25*math.sin(t*1.1+i*2),y,z),.052,M((.45,.78,1),.4,0,2.4))
    area((-6,-9,8),5,900,(.90,.95,1),(0,0,-.5)); area((6.5,-7,4),3.5,420,(1,.74,.48),(0,0,-.5)); area((0,5,9),5,700,(.55,.75,1),(0,1,-2))
def v3_feather(p,s=1.0,rot=(0,0,0),k=1.0):                 # 깃털 : 깃대와 가는 깃가지
    if 'v3fe' not in _s:
        V=[];F=[];rg=np.random.default_rng(4); n=120; sp=lambda u:np.array((lerp(-1.25,1.25,u),0,.26*(u-.45)**2-.06))
        for sd in(-1,1):
            for i in range(n):
                u=.14+.85*i/n; a=sp(u); L=(.74 if sd<0 else .60)*math.sin(min(1,(1-u)*2.6+.10)*math.pi/2)*min(1,(u-.08)/.16)*(1+.05*rg.normal()); th=lerp(1.0,.42,u)
                L*=(1-.35*math.exp(-((u-.42-.18*sd)/.016)**2)-.3*math.exp(-((u-.70+.05*sd)/.014)**2))
                pts=[a+np.array((math.cos(th-.35*q)*L*q,-.10*q*q,sd*math.sin(th-.35*q)*L*q)) for q in(0,.35,.7,1.0)]; w=np.array((.0085,0,0)); b=len(V)
                for j,q in enumerate(pts): h=1-.55*j/3; V+= [tuple(q-w*h),tuple(q+w*h)]
                F+=[(b+2*j,b+2*j+1,b+2*j+3,b+2*j+2) for j in range(3)]
        me=bpy.data.meshes.new('fe'); me.from_pydata(V,[],F); _s['v3fe']=me; me.use_fake_user=True; _s['v3sp']=sp
    e=bpy.data.objects.new('fe',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=rot; e.scale=(s,s,s); o=ob('fe',_s['v3fe'],parent=e); o.data.materials.clear(); o.data.materials.append(M((.93,.95,1.0),.75,0,round(.30*k,2)))
    sp=_s['v3sp']; curve([tuple(sp(u)) for u in np.linspace(-.10,1,16)],.022,M('#fff3dc',.5,0,.25),False,e); return e
def v3_iron(p,r,u=1,spin=0,az=0):                          # PARKTICLE 의 역할 : 쇠공 (u : 0 주황 공 → 1 쇠공)
    u=round(u*20)/20; c=tuple(round(lerp(a,b,u),3) for a,b in zip((.95,.155,.012),(.44,.48,.54))); e=bpy.data.objects.new('ir',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=(0,spin,az)
    ob('ib',sph(r,mat('ib%.2f'%u,c,lerp(.20,.27,u),u,(1,.13,.01),.30*(1-u))),parent=e); q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.004*math.cos(a),r*1.004*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.028,M((1,.52,.18),.4,0,4.4),True,q); engrave(e,r*1.05,onball(r)); return e
def v3_mag(x,z,on=1):                                      # 천장에서 내려온 전자석
    cyl((x,0,z+.42),(x,0,14),.10,M('#8a96a4',.3,.9)); cyl((x,0,z),(x,0,z+.50),.52,M('#b8292a',.35,.2)); cyl((x,0,z-.12),(x,0,z+.02),.56,M('#c4ccd6',.22,1))
    for i in range(4): curve([(x+.545*math.cos(a),.545*math.sin(a),z+.10+i*.10) for a in np.linspace(0,6.2832,40)],.035,M('#d07a2e',.3,.9),True)
    ball((x+.30,-.44,z+.42),.075,M((.2,1,.4) if on else (1,.12,.05),.4,0,6))
def v3_grip(x,z,op=0):                                     # 깃털 집게
    cyl((x,0,z+.40),(x,0,14),.08,M('#8a96a4',.3,.9)); box((.50,.34,.30),(x,0,z+.42),M('#4d5a68',.35,.6),.06)
    for s_ in(-1,1): box((.07,.20,.46),(x+s_*(.05+.20*op),0,z+.10),M('#c4ccd6',.25,1),.02,rot=(0,-s_*.35*op,0))
def v3_flut(t,z0,v): return .55*math.sin(t*3.6),z0-v*t+.10*math.cos(t*7.2),.42*math.sin(t*3.6+.6)      # 팔랑거림
def motion3(t):
    zf=-3.2; Z0=2.15; R_=.62
    if t<s0(2)-.2:
        T1=.80; b=s0(1)-.12; vac=ease(t,b,b+1.0); v3_hall(t,zf,0,1-vac); p0=(-1.55,-.2,zf+R_)
        r1=1.95; r2=b+1.45; q=opening(t,(-2.75,-6,1.15),.0128,p0,T1,R_); XB,XF=-1.55,1.55; top=Z0-.12-R_
        lift=ease(t,1.10,1.60); lift2=ease(t,b+.15,b+1.0); back=t>b
        if q: jball(q[0],q[1],q[2],0)
        else:
            if t<r1: h=abs(math.sin((t-T1)*7))*.22*math.exp(-4*(t-T1)); z=lerp(p0[2]+h,top,lift**2); u=ease(t,T1,T1+.35)
            elif not back: z=max(p0[2],top-16*(t-r1)**2); u=1; k=t-r1-math.sqrt((top-p0[2])/16); z+=(.16*abs(math.sin(k*9))*math.exp(-5*k) if k>0 else 0)
            elif t<r2: z=lerp(p0[2],top,lift2); u=1
            else: z=max(p0[2],top-9*(t-r2)**2); u=1; k=t-r2-math.sqrt((top-p0[2])/9); z+=(.12*abs(math.sin(k*9))*math.exp(-5*k) if k>0 else 0)
            v3_iron((XB,-.2,z),R_,u); puff((XB,-.2,z),R_*1.3,(t-T1)/.4)
            if back and t>r2: tr=t-r2
        FZ=top-.02; fzf=zf+.42
        if t<r1: v3_feather((XF,-.2,FZ),1.0,(0,.10,0)); fx=0
        elif not back: dx,z,ro=v3_flut(t-r1,FZ,1.05); v3_feather((XF+dx*.6,-.2,z),1.0,(0,ro,0))
        elif t<r2: d,z,ro=v3_flut(b-r1,FZ,1.05); v3_feather((lerp(XF+d*.6,XF,lift2),-.2,lerp(z,FZ,lift2)),1.0,(0,lerp(ro,.10,lift2),0))
        else: v3_feather((XF,-.2,max(fzf,FZ-9*(t-r2)**2)),1.0,(0,.10,0))
        v3_mag(XB,Z0,not(r1<t<b or t>r2)); v3_grip(XF,Z0-.55,1 if(r1<t<b+.6 or t>r2) else 0)
        k_=pop(t,b+.55)
        if k_: tag('공기 없음',(0,-2.4,3.05),92,'#8fe0ff',min(1,k_),max(.05,k_))
        k_=pop(t,r2+.80)
        if k_: tag('동시에!',(0,-2.4,-1.0),124,'#ffd60a',min(1,k_),max(.05,k_))
        elif r1+.45<t<b: k_=pop(t,r1+.45); tag('먼저!',(XB,-2.4,-1.35),92,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.5+1.0*u,-17.2,.2),(0,0,-.30),52,.6)
    elif t<s0(3)-.3:                                     # 공기 중 : 공기 저항은 떨어지는 반대쪽으로
        a=s0(2); w=t-a+.2; v3_hall(t,0,0,0,False,.8); XB,XF=-2.0,2.0; zb=1.05+.05*math.sin(t*2); ro=.30*math.sin(t*3.2); zz=1.05+.10*math.cos(t*6.4)
        box((.10,.5,30),(0,.4,0),M('#6b7785',.3,.9),.02); rg=random.Random(8)
        for i in range(150):                              # 떨어지는 만큼 공기가 위로 스친다 : 쇠공 쪽은 빠르게, 깃털 쪽은 천천히
            L_=i%2; x=rg.uniform(.35,4.6)*(-1 if L_ else 1); y=rg.uniform(-1.2,3); z0_=rg.uniform(0,18); vv=(8.5 if L_ else 1.6); z=(z0_+vv*w)%18-9; c=XB if L_ else XF; dx=x-c; rr=math.hypot(dx,z-1.05)
            if rr<1.25: x=c+math.copysign(max(abs(dx),1.0*math.sqrt(max(0,1-((z-1.05)/1.25)**2))+.1),dx)
            m=M((.45,.78,1),.4,0,2.2)
            cyl((x,y,z-(.42 if L_ else .10)),(x,y,z),.030,m,n=6)
        v3_iron((XB,0,zb),.95,1,0); v3_feather((XF+.18*math.sin(t*3.2),0,zz),1.15,(0,ro,0))
        g=ease(t,a+.25,a+.65); g2=ease(t,a+1.55,a+2.1); RD=M((.95,.030,.018),.4,0,1.1); OR=M((1,.80,.10),.4,0,.9)
        if g>.03: arrow((XB,-1.15,zb-.75),(XB,-1.15,zb-.75-2.55*g),RD,.15); arrow((XF,-1.15,zz-.35),(XF,-1.15,zz-.35-1.10*g),RD,.11)
        if g2>.03: arrow((XB,-1.15,zb+.90),(XB,-1.15,zb+.90+.62*g2),OR,.11); arrow((XF,-1.15,zz+.40),(XF,-1.15,zz+.40+1.02*g2),OR,.11)
        k_=pop(t,a+.55); al=1-ease(t,a+4.2,a+4.35)
        if k_: tag('중력',(XB,-2.4,-3.05),92,'#ff8a78',min(1,k_),max(.05,k_)); tag('중력',(XF,-2.4,-1.35),92,'#ff8a78',min(1,k_),max(.05,k_))
        k_=pop(t,a+2.0)
        if k_: tag('공기 저항',(0,-2.4,3.75),112,'#ffd60a',min(1,k_),max(.05,k_))
        k_=pop(t,a+5.2)
        if k_: tag('천천히',(XF,-2.4,-2.75),92,'#ffffff',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/6.8),-17.2,.4),(0,0,.0),52,.6)
    elif t<s0(4)-.3:                                     # 진공 : 중력만 받아 함께 떨어진다
        a=s0(3); w=t-a+.3; v3_hall(t,0,1.9*w*w,0,False); XB,XF=-1.75,1.75; z=1.15+.06*math.sin(t*1.7); v3_iron((XB,0,z),.95,1,0); v3_feather((XF,0,z),1.15,(0,.08,0)); g=ease(t,a+1.0,a+1.45); RD=M((.95,.030,.018),.4,0,1.1); rg=random.Random(4)
        if g>.03: arrow((XB,-1.15,z-.75),(XB,-1.15,z-.75-2.55*g),RD,.15); arrow((XF,-1.15,z-.35),(XF,-1.15,z-.35-1.10*g),RD,.11)
        k_=pop(t,a+.15)
        if k_: tag('진공',(0,-2.4,3.75),112,'#8fe0ff',min(1,k_)*(1-ease(t,a+2.45,a+2.6)),max(.05,k_))
        k_=pop(t,a+1.35)
        if k_: tag('중력',(XB,-2.4,-2.95),92,'#ff8a78',min(1,k_),max(.05,k_)); tag('중력',(XF,-2.4,-1.35),92,'#ff8a78',min(1,k_),max(.05,k_))
        k_=pop(t,a+2.70)
        if k_: tag('자유 낙하',(0,-2.4,3.75),130,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/4.3),-17.2,.4),(0,0,.0),52,.6)
    elif t<s0(5)-.3:                                     # 1초마다 9.8 m/s 씩
        a=s0(4); w=t-a+.3; v3_hall(t,-9,0,0,False,.8); n=max(0,min(3,(w-.25)/.92)); X=-2.55; Z=lambda s:3.95-7.0*(s/3)**2; r=.38; BL=M((1,.42,.01),.45,0,.75)
        box((.12,.12,8.6),(-3.55,.4,.35),M('#c4ccd6',.3,.8),.02)
        for i in range(4):
            box((.42,.10,.05),(-3.40,.2,Z(i)),M('#ffffff',.4,0,1.0),.01)
            if n>=i-.02:
                if n>i+.12 or i==3 and n>=3:
                    ob('gh',sph(r,clear((.62,.70,.80),.5,.10,(.6,.75,1))),(X,.3,Z(i)))
                k_=min(1,max(0,(n-i)*4)) if i<3 else pop(w,.25+.92*3)
                if k_>.05: tag(('0 m/s','9.8 m/s','19.6 m/s','29.4 m/s')[i],(X+(1.85 if i==0 else 2.35),-1.2,Z(i)),78,'#9fd3ff' if i else '#ffffff',min(1,k_),1); tag('%d초'%i,(-4.32,-1.2,Z(i)),66,'#ffffff',min(1,k_),1)
        for i in range(3):                                   # 공과 공 사이 : 1초 동안 떨어진 거리. 점점 길어진다
            if n>i+.02: cyl((X,.3,Z(i)-.02),(X,.3,Z(min(n,i+1))+.02),.085,BL); cyl((X-.20,.3,Z(i)),(X+.20,.3,Z(i)),.045,BL)
        v3_iron((X,-.2,Z(n)),r,1,0)
        k_=pop(t,a+1.55)
        if k_: tag('1초마다 +9.8 m/s',(1.45,-2.0,-1.35),92,'#ffd60a',min(1,k_),max(.05,k_))
        cam((.25*math.sin(t*.5),-17.2,.4),(0,0,.0),52,.7)
    elif t<s0(6)-.3:                                     # 무거워도 가벼워도 동시에
        a=s0(5); w=t-a+.3; v3_hall(t,zf,0,0); r0=a+1.15; X=(-2.55,0,2.55); top=2.55; f=lambda h:max(h,top-8.2*max(0,t-r0)**2); v3_iron((X[0],-.2,f(zf+.66)),.66,1,0); T_('v3wd','#7a4a20','#c08a4a',3,.4,.7,0,.25,8,None,(1,1,5)); ball((X[1],-.2,f(zf+.66)),.66,_m[('T','v3wd')]); v3_feather((X[2],-.2,f(zf+.40)),.95,(0,.08,0))
        hit=r0+math.sqrt((top-zf-.6)/8.2)
        for x in X:
            u=(t-hit)/.6
            if 0<u<1: curve([(x+(.5+1.2*u)*math.cos(b),-.2+(.5+1.2*u)*math.sin(b),zf+.05) for b in np.linspace(0,6.2832,48)],.05*(1-u)+.004,M((1,.62,.2),.4,0,round(6*(1-u),1)),True)
        v3_mag(X[0],top+.78,t<r0); v3_grip(X[1],top+.72,t>r0); v3_grip(X[2],top-.42,t>r0)
        for x,n,c in zip(X,('쇠공','나무공','깃털'),('#ffffff',)*3): tag(n,(x,-2.0,-.55 if t<r0 else 3.95),76,c,ease(t,a-.1,a+.1) if t<r0 else 0)
        k_=pop(t,hit+.12)
        if k_: tag('동시에 도착!',(0,-2.4,.55),124,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/3.6),-17.2,.4),(0,0,-.05),52,.6)
    else:                                                # 예고 : 가방을 들고 가만히
        u=t-s0(6)+.3; v3_hall(t,zf,0,0,True,.8); s_=.012*math.sin(t*2.4); x=.55; C=T_('v3bg','#1c4a8c','#2d6fc0',5,.6,.85,0,.3,8); C2=M('#14305c',.7); z=-1.05+s_
        box((2.7,1.25,2.35),(x,0,z),C,.42); box((2.0,.42,1.15),(x,-.70,z-.45),C,.22); box((1.9,.04,.07),(x,-.925,z-.02),M('#e8b04a',.3,.9),.01); box((2.72,1.27,.10),(x,0,z+.45),C2,.04)
        curve([(x+.86*(1 if math.cos(b)>0 else -1)*abs(math.cos(b))**.5,0,z+1.12+.62*abs(math.sin(b))**.5) for b in np.linspace(0,math.pi,48)],.10,C2)   # 위가 납작한 손잡이
        K=19.0                                            # 손잡이를 감아쥔 오른손 (사람 모형)
        if 'v3h' not in _s: _s['v3h']=hu_pose({'upperarm01.R':(.10,.10,-1),'lowerarm01.R':(-.06,.03,-1)},{'R':((0,0,-1),(.15,-1,.12))},{'R':((1.2,1.15,1.1,1.08),0,1)})
        Y_,J_=_s['v3h']; g_=np.mean([J_('finger%d-%d.R'%(a,b)) for a in(3,4) for b in(1,2,3)]+[J_('finger%d-3.R'%a,1) for a in(3,4)],0)*K; o_=np.array([x+.08,0,z+1.74])-g_; hu_mesh(Y_,hu_skin(),o_,K,hu_part(),1); hu_sleeve(J_('wrist.R')*K+o_,J_('lowerarm01.R')*K+o_,T_('v3sl','#6b2f3a','#8c4250',7,.8,.95,0,.4),.72)
        X=roll(-6.2,-2.65,u,.1,1.5,.62); jball((X[0],-1.3,zf+.62),.62,X[1],0); k_=pop(u,.3+3.0)
        if k_: tag('일?',(-2.35,-2.0,.95),190,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/4.5),-17.2,.2),(0,0,-.05),52,.6)
SC['motion3']=dict(f=motion3)
# ================= 화학 반응 6 질량 보존 : 오래된 실험실, 뚜껑을 닫은 유리 상자 =================
def r6_lab(t,zf=-3.0,k=1.0,lamp=1):                               # 돌벽, 선반의 유리병, 나무 탁자
    nolink((.012,.010,.010)); WB=T_('r6w','#2a2420','#5a4c40',1.3,.8,.95,0,.5,8); WD=T_('r6t','#3a1f10','#7a4826',1.4,.28,.55,0,.22,8,None,(.35,3,3))
    box((40,.5,40),(0,9,6),WB,.02); rg=random.Random(6)
    for j in range(16):
        for i in range(9): box((3.0+rg.uniform(-.2,.2),.35,1.32),(-13+i*3.2+(j%2)*1.6,8.65+rg.uniform(-.08,.08),-6+j*1.42),T_('r6b%d'%rg.randrange(3),*(('#3a322b','#6a5b4c'),('#2f2925','#574a40'),('#443830','#786553'))[rg.randrange(3)],1.6,.75,.95,0,.6),.10)
    box((26,5.6,.7),(0,1.2,zf-.35),WD,.08)
    for i in range(7): box((3.6,.35,9),(-11+3.7*i,-1.7,zf-5.2),WD,.06)
    for z in(3.55,6.6):
        box((20,1.6,.22),(0,7.6,z-.1),WD,.04); x=-6.6
        while x<6.8:
            r=rg.uniform(.28,.50); h=rg.uniform(.9,1.7); c=rg.choice(((.95,.42,.08),(.15,.55,.85),(.75,.12,.10),(.25,.70,.35),(.85,.70,.20)))
            ob('bt',lathe([(.001,0),(r,0),(r,h*.62),(r*.42,h*.80),(r*.38,h),(r*.46,h+.04)],clear((.85,.92,.92),.4),28),(x,7.4,z)); ob('lq',lathe([(.001,.03),(r*.9,.03),(r*.9,h*.45),(.001,h*.45)],mat('r6q%.2f%.2f'%c[:2],c,.15,0,c,.55*k),28) if False else lathe([(.001,.03),(r*.9,.03),(r*.9,h*.45),(.001,h*.45)],M(c,.2,0,.5),28),(x,7.4,z)); x+=r*2+rg.uniform(.25,.7)
    for x in(-5.9,5.9):                                   # 등불
        if lamp: cyl((x,3.2,zf),(x,3.2,zf+.18),.55,M('#c98a3a',.25,1)); cyl((x,3.2,zf+.18),(x,3.2,zf+1.0),.10,M('#c98a3a',.25,1)); ball((x,3.2,zf+1.75),.55,M((1,.42,.09),.5,0,2.2),(.85,.85,1.15))
        plight((x*.93,3.6,zf+2.4),300*k,(1,.52,.20),.5)
    area((-6,-9,8),5,1050*k,(1,.93,.84),(0,0,-.5)); area((6,-7,5),3.5,330*k,(.70,.84,1),(0,0,-.5)); area((0,4,9),4,340*k,(1,.70,.40),(0,2,-2))
def r6_scale(z,val,w=5.6,y=0):                             # 전자저울 (숫자는 늘 그대로)
    box((w,3.0,.95),(0,y,z+.475),T_('r6s','#23282f','#343b45',5,.3,.45,.4,.05),.14); box((w*.94,2.8,.16),(0,y,z+1.05),M('#c4ccd6',.22,1),.05); box((2.7,.06,.66),(0,y-1.50,z+.46),M('#04140c',.3),.03); text(val,.56,(0,y-1.56,z+.45),M((.25,1,.55),.5,0,3.0),.006)
def r6_atom(p,k,s=1.0,jack=0,g=0):                         # 수소 하양, 탄소 검정, 산소 빨강. jack : PARKTICLE 이 맡은 산소
    r,c={'H':(.40,HC),'C':(.60,(.050,.056,.068)),'O':(.58,OC)}[k]; r*=s
    if not jack: ball(p,r,mat('r6%s%.1f'%(k,g),c,.20,0,c,(.12 if k!='C' else .5)+.8*g)); return
    u=1; e=bpy.data.objects.new('jo',None); S.collection.objects.link(e); e.location=p; ob('ob',sph(r*1.02,mat('r6J%.1f'%g,OC,.20,0,OC,.12+.8*g)),parent=e); q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.026*math.cos(a),r*1.026*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.034,M((1,.62,.25),.4,0,4.6),True,q); engrave(e,r*1.10,onball(r*1.02))
def r6_shift(p,r,u):                                       # 주황 공 → 산소 원자
    u=round(u*20)/20; c=tuple(round(lerp(a,b,u),3) for a,b in zip((.95,.155,.012),OC)); e=bpy.data.objects.new('js',None); S.collection.objects.link(e); e.location=p; ob('sb',sph(r,mat('r6u%.2f'%u,c,.20,0,c,.3-.15*u)),parent=e); q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.004*math.cos(a),r*1.004*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.032,M((1,.62,.25),.4,0,4.6),True,q); engrave(e,r*1.05,onball(r))
R6A=['C','H','H','H','H','O','O','O','O']                   # 5번이 PARKTICLE
def r6_before(w):                                          # 메테인 1, 산소 2
    c=(-2.15,0,1.35); Q=[c]+[(c[0]+.74*a,-.25*b,c[2]+.66*d) for a,b,d in((-1,1,.72),(1,1,.72),(-.78,1,-.95),(.78,1,-.95))]
    for (x,z,a) in((1.95,2.35,.25),(1.95,-.05,-.3)): Q+=[(x+s_*.50*math.cos(a),0,z+s_*.50*math.sin(a)) for s_ in(-1,1)]
    return Q
def r6_after(w):                                           # 이산화 탄소 1, 물 2
    Q=[None]*9; c=(-2.0,0,1.35); Q[0]=c; Q[5]=(c[0]-.98,-.05,c[2]); Q[6]=(c[0]+.98,-.05,c[2])
    for o,h,(x,z) in((7,(1,2),(1.95,2.45)),(8,(3,4),(1.95,.10))): Q[o]=(x,0,z); Q[h[0]]=(x-.56,-.18,z-.46); Q[h[1]]=(x+.56,-.18,z-.46)
    return Q
def r6_free(t): return [(-2.75+2.75*(j%3)+.22*math.sin(t*2.6+i*2.1),.3*math.sin(i*1.9+t),-.55+1.80*(j//3)+.20*math.sin(t*2.2+i*1.3)) for i,j in enumerate((3,0,4,1,2,6,7,8,5))]     # 오가는 길에 서로 스치지 않게 고른 자리
def r6_draw(Q,t,s=1.0,o=(0,0,0),jack=True,g=0,jit=.03):
    for i,(k,q) in enumerate(zip(R6A,Q)): r6_atom((o[0]+s*q[0]+jit*math.sin(t*5+i*2.1),o[1]+s*q[1],o[2]+s*q[2]+jit*math.cos(t*4.3+i*1.7)),k,s,jack and i==5,g)
def r6_box(lid=1.0,z0=-1.75,z1=3.55,w=4.45,d=1.35):         # 유리 상자와 뚜껑
    F=M('#c98a3a',.25,1); G=clear((.93,.97,1),.22)
    for x in(-w,w):
        for y in(-d,d): cyl((x,y,z0),(x,y,z1),.075,F,n=12)
    for z in(z0,z1):
        for y in(-d,d): cyl((-w,y,z),(w,y,z),.075,F,n=12)
        for x in(-w,w): cyl((x,-d,z),(x,d,z),.075,F,n=12)
    quad([(-w,d,z0),(w,d,z0),(w,d,z1),(-w,d,z1)],G); box((2*w,2*d,.10),(0,0,z0-.02),F,.03)
    if lid>.01: box((2*w+.3,2*d+.3,.20),(0,0,z1+.12+3.2*(1-lid)),F,.06); cyl((-.5,0,z1+.45+3.2*(1-lid)),(.5,0,z1+.45+3.2*(1-lid)),.10,F)
def r6_wool(c,r,t,burn):                                   # 강철 솜 : 뒤엉킨 가는 쇠줄. burn 0 처음 → 1 다 탐
    rg=np.random.default_rng(3); k=[]
    for i in range(150):
        a=rg.normal(size=3); a/=np.linalg.norm(a); b=rg.normal(size=3); b-=a*(a@b); b/=np.linalg.norm(b); n=np.cross(a,b); q0=rg.uniform(.35,1)*r; ph=rg.uniform(0,6.28); L=rg.uniform(1.2,3.0)
        P=[(c[0]+(q0*math.cos(ph+u)*b[0]+q0*math.sin(ph+u)*n[0])*1.15,c[1]+q0*math.cos(ph+u)*b[1]+q0*math.sin(ph+u)*n[1],c[2]+.72*(q0*math.cos(ph+u)*b[2]+q0*math.sin(ph+u)*n[2])) for u in np.linspace(0,L,9)]
        x=(P[4][0]-c[0])/r+rg.normal()*.12; f=burn*3.4-1.7; h=math.exp(-((x-f)/.30)**2)*(0<burn<1); done=x<f
        k.append((P,h,done))
    for P,h,done in k: curve(P,.020*r,M((1,round(.22+.35*h,1),.03),.5,0,round(1+13*h)) if h>.12 else (M('#23262e',.75,.2) if done else M('#aab4c0',.28,1)))
def react6(t):
    zf=-3.0
    if t<s0(2)-.2:                                       # 마개로 막은 병 속에서 강철 솜을 태운다
        T1=.80; R_=.60; r6_lab(t,zf); X=1.05; zb=zf+1.13; r6_scale(zf,'250.0 g',4.6); X=0; T0=.35; bu=max(0,min(1,(t-T0)/2.7))
        ob('fl',lathe([(.001,0),(1.55,.02),(1.72,.25),(1.70,.9),(1.35,1.75),(.62,2.45),(.50,2.75),(.50,3.15),(.60,3.22)],clear((.93,.97,1),.30),64),(X,0,zb)); cyl((X,0,zb+2.95),(X,0,zb+3.5),.50,T_('cork','#7a5230','#b98a5a',9,.8,.95,0,.4),.58)
        r6_wool((X,0,zb+.98),1.12,t,bu); f=bu*3.4-1.7
        if 0<bu<1:
            fx=max(-1.1,min(1.1,f*1.1)); plight((X+fx,-1.0,zb+1.2),150+30*math.sin(t*31),(1,.45,.12),.3); rg=random.Random(9)
            for i in range(26): ph=(t*1.7+rg.random())%1; a=rg.uniform(-1.5,1.5); ball((X+fx+.62*math.sin(a)*ph,-.2+rg.uniform(-.5,.4),zb+1.0+1.25*ph*math.cos(a)-.35*ph*ph),.024*(1-ph*.6),M((1,.60,.15),.4,0,16))
        p0=(-3.55,-1.3,zf+R_); q=opening(t,(-2.75,-6,1.15),.0128,p0,T1,R_)
        if q: jball(q[0],q[1],q[2],0)
        else:
            h=abs(math.sin((t-T1)*6))*.28*math.exp(-3*(t-T1)); a1=s0(1)-.05; u=ease(t,a1,a1+.45); v=ease(t,a1,a1+.65); p=(lerp(p0[0],-2.85,v),-1.9,lerp(p0[2]+h,1.0+.08*math.sin(t*4),v)); r6_shift(p,lerp(R_,1.0,v),u); puff(p,1.25,(t-a1-.1)/.5)
        k_=pop(t,2.35)
        if k_: LEAD.append(((2.55,-2.4,-.30),(1.10,-1.6,zf+.70),'#ffd60a',min(1,k_))); tag('그대로!',(3.1,-2.4,.10),104,'#ffd60a',min(1,k_),max(.05,k_))
        k_=pop(t,s0(1)+.45)
        if k_: tag('원자',(-2.85,-2.4,2.42),112,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.5+1.0*u,-17.2,.35),(0,0,-.25),52,.7)
    elif t<s0(3)-.3:                                     # 메테인 1, 산소 2 → 뚜껑 닫기
        a=s0(2); w=t-a+.2; r6_lab(t,zf+.05,.8,0); r6_scale(zf+.05,'80.0 g',7.0); ld=ease(t,a+2.35,a+2.85); r6_box(ld); Q=r6_before(t); D=[]
        for i,q in enumerate(Q): T0=a-.1 if i<5 else a+1.15+.25*(i>6); v=ease(t,T0,T0+.55); D.append((q[0],q[1],q[2]+6.5*(1-v)))
        sh=.10*ease(t,a+3.1,a+3.5); r6_draw(D,t*(1+2*sh*10),g=0,jit=.03+sh)
        for s_,x,z,T0,c in(('메테인',-2.15,-.35,a+.35,'#ffffff'),('산소',1.95,1.15,a+1.75,'#ff9d8f')):
            k_=pop(t,T0)
            if k_: tag(s_,(x,-2.0,z),88,c,min(1,k_),max(.05,k_))
        if t>a+3.15: plight((0,-1,1.2),900*math.exp(-3*(t-a-3.15)),(1,.62,.25),1.0)
        cam((-.35+.7*sm(w/4.2),-17.2,.4),(0,0,.0),52,.7)
    elif t<s0(4)-.3:                                     # 떨어졌다가 새로 짝을 짓는다
        a=s0(3); w=t-a+.3; r6_lab(t,zf+.05,.8,0); r6_scale(zf+.05,'80.0 g',7.0); r6_box(1); B,F,A_=r6_before(t),r6_free(t),r6_after(t); u=ease(t,a-.05,a+.65); v=ease(t,a+1.15,a+2.15); Q=[tuple(lerp(lerp(x,y,u),z,v) for x,y,z in zip(b,f,c)) for b,f,c in zip(B,F,A_)]; r6_draw(Q,t,g=round(.5*math.sin(min(1,max(0,(w-.3)/2))*math.pi),1),jit=.04)
        for s_,x,z,T0,c in(('이산화 탄소',-2.0,.15,a+2.45,'#ffffff'),('물',3.45,1.28,a+3.35,'#8fd0ff')):
            k_=pop(t,T0)
            if k_: tag(s_,(x,-2.0,z),88,c,min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/5),-17.2,.4),(0,0,.0),52,.7)
    elif t<s0(5)-.3:                                     # 세어 보기
        a=s0(4); w=t-a+.3; r6_lab(t,zf+.05,.8,0); r6_scale(zf+.05,'80.0 g',7.0); r6_box(1); A_=r6_after(t); u=ease(t,a+.05,a+.85); G=[(-.55,-.2,2.55)]+[(-.55+1.22*i,-.2,1.20) for i in range(4)]+[(-.55+1.22*i,-.2,-.25) for i in range(4)]; g=max(0,math.sin((t-a-3.3)*6))*.6 if t>a+3.3 else 0; r6_draw([tuple(lerp(x,y,u) for x,y in zip(p,q)) for p,q in zip(A_,G)],t,g=round(g,1),jit=.015)
        for s_,z,T0,c in(('탄소 1개',2.55,a+.95,'#ffffff'),('수소 4개',1.20,a+1.75,'#ffffff'),('산소 4개',-.25,a+2.5,'#ff9d8f')):
            k_=pop(t,T0)
            if k_: tag(s_,(-2.75,-1.6,z),84,c,min(1,k_),max(.05,k_))
        k_=pop(t,a+3.45)
        if k_: tag('반응 전과 똑같아!',(0,-2.4,-1.48),100,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(w/4.9),-17.2,.4),(0,0,.0),52,.7)
    elif t<s0(6)-.3:                                     # 양팔저울 : 반응 전 = 반응 후
        a=s0(5); w=t-a+.3; r6_lab(t,zf,.85); F=M('#c98a3a',.22,1); ti=.045*math.sin(w*3.4)*math.exp(-1.1*w); zt=3.05; cyl((0,.4,zf),(0,.4,zf+.22),1.25,F); cyl((0,.4,zf+.2),(0,.4,zt),.13,F,.10); ball((0,.4,zt+.12),.24,F); L_=2.62; cyl((-L_*math.cos(ti),.4,zt-L_*math.sin(ti)),(L_*math.cos(ti),.4,zt+L_*math.sin(ti)),.095,F); cyl((0,.2,zt),(2.2*math.sin(ti),.2,zt-1.15),.03,M('#ff5a3c',.4,0,.8),.01)
        for s_,Q,j in((-1,r6_before(t),False),(1,r6_after(t),True)):
            x=s_*L_*math.cos(ti); z=zt+s_*L_*math.sin(ti); zp=z-4.35
            for b in(-1,1): cyl((x,.4,z),(x+b*2.05,0,zp+.08),.022,M('#e8c07a',.3,1),n=8)
            cyl((x,0,zp-.12),(x,0,zp),2.0,F,2.15); r6_draw([(q[0],q[1],q[2]) for q in Q],t,.50,(x+.02,-.4,zp+1.22),j,0,.012)
        for s_,x,T0 in(('반응 전',-L_,a+.1),('반응 후',L_,a+.35)):
            k_=pop(t,T0)
            if k_: tag(s_,(x,-2.0,3.80),84,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,a+1.75); al=1-ease(t,a+2.95,a+3.1)
        if k_ and al>0: tag('종류와 수 같음',(0,-2.8,-2.55),92,'#8fe0ff',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+3.35)
        if k_: tag('질량도 그대로!',(0,-2.8,-2.55),112,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/4.9),-17.2,.4),(0,0,.0),52,.7)
    else:                                                # 예고 : 물을 이루는 원소의 질량비
        u=t-s0(6)+.3; r6_lab(t,zf,.8); b=.10*math.sin(t*1.6); r6_atom((0,0,1.1+b),'O',2.35,1); [r6_atom((s_*1.38,-.55,-.02+b),'H',2.35) for s_ in(-1,1)]
        for s_,x,z,T0,c in(('산소',2.45,2.35,.55,'#ff9d8f'),('수소',-2.75,-1.15,.8,'#ffffff')):
            k_=pop(u,T0)
            if k_: tag(s_,(x,-2.4,z),96,c,min(1,k_),max(.05,k_))
        k_=pop(u,1.95)
        if k_: tag('질량비  ? : ?',(0,-2.4,-2.35),120,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/3.6),-17.2,.4),(0,0,.0),52,.7)
SC['react6']=dict(f=react6)
# ================= 날씨 8 구름 생성 : 한여름 들판과 하늘 =================
W8W=(.03,.32,.95)
def w8_sky(h=0,k=1.0,gr=0):                                     # 하늘 : 높이 오를수록 짙은 파랑
    nolink((.20,.36,.62)); a=lambda c,d:(lambda q:tuple(lerp(v,(q[0]*.25+q[1]*.45+q[2]*.30)*w,gr) for v,w in zip(q,(.80,.98,1.22))))([lerp(x,y,h)*k for x,y in zip(c,d)])
    def f(A,L):
        r=ramp(A,L,zfac(A,L,-9,16),((0,a((.62,.80,.92),(.30,.56,.86))),(.45,a((.20,.48,.86),(.09,.28,.66))),(1,a((.045,.20,.58),(.022,.085,.32))))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.80; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-90,60,-160),(90,60,-160),(90,60,70),(-90,60,70)],emi(('w8s',round(h,2),k,gr),f)); L=bpy.data.lights.new('sun','SUN'); L.energy=3.4*k; L.color=(1,.95,.86); L.angle=.02; o=ob('sun',L,(0,0,20)); o.rotation_euler=(math.radians(48),0,math.radians(-32))
    area((-6,-10,4),6,300*k,(.85,.93,1),(0,0,0))
def w8_puffs(key,C,n,m,r0=.55,r1=1.5):                     # 뭉게구름 : 겹친 둥근 덩이 수백 개를 한 덩어리로
    if ('w8c',key) not in _s:
        import bmesh
        rg=np.random.default_rng(len(key)*7+3); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); U=np.array([v.co for v in bm.verts]); F0=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); V=[];F=[]
        for i in range(n):
            c,s=C[rg.integers(len(C))]; d=rg.normal(size=3); d/=np.linalg.norm(d); d[2]=abs(d[2])*1.0 if rg.random()<.8 else d[2]*.25; q=np.array(c)+d*np.array(s)*rg.uniform(.55,1.0); r=rg.uniform(r0,r1)*(.55+.45*min(s)); P=U*r*(1+.10*np.sin(U[:,:1]*7+i)*np.sin(U[:,1:2]*6+i*2)*np.sin(U[:,2:]*8)); P[:,2]=np.where(P[:,2]+q[2]<c[2]-s[2]*.30,(c[2]-s[2]*.30-q[2])+.18*(P[:,2]+q[2]-c[2]+s[2]*.30),P[:,2]); F.append(F0+len(V)*len(U)); V.append(P+q)
        me=bpy.data.meshes.new('cl'); me.from_pydata(np.concatenate(V).tolist(),[],np.concatenate(F).tolist()); me.shade_smooth(); me.use_fake_user=True; _s[('w8c',key)]=me
    o=ob('cl',_s[('w8c',key)]); o.data.materials.clear(); o.data.materials.append(m); return o
def w8_cm(d=0):
    m=T_('w8cm%.1f'%d,*(('#eef3fa','#ffffff') if d<.5 else ('#737e8c','#a3aebc')),1.4,.9,1,0,.6,8,fine=3); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(.80,.89,1,1); b.inputs['Emission Strength'].default_value=.22 if d<.5 else .13; return m
W8C1=[((2.1,14,5.6),(3.0,1.6,1.4)),((.4,14,4.9),(3.2,1.6,1.0)),((4.6,14,4.9),(2.2,1.5,.9)),((2.4,14,7.2),(1.9,1.4,1.5))]
def w8_field(t,zf=-3.2,k=1.0):
    box((160,150,.4),(0,42,zf-.2),T_('w8g','#2c5a1c','#5f9a34',1.2,.8,.95,0,.4),.02); grass(-10,10,-13,24,zf,150000)
    for x,y,r,h in((-16,46,20,3.6),(13,50,22,4.6),(0,56,26,3.0)): ob('hl',lathe([(r*math.cos(a),h*math.sin(a)) for a in np.linspace(0,1.57,14)],T_('w8h','#355f2a','#6a9a48',.5,.8,.95,0,.3),50),(x,y,zf-.1))
def w8_vap(p,r=.10,k=1.0): ball(p,r,M(W8W,.25,0,round(.45*k,1)))
def w8_jvap(p,r,u=1,back=0):                               # PARKTICLE 의 역할 : 수증기 입자 → 물방울 (u 0 주황, 1 파랑)
    u=round(u*20)/20; c=tuple(round(lerp(a,b,u),3) for a,b in zip((.95,.155,.012),(.030,.33,.90))); e=bpy.data.objects.new('jv',None); S.collection.objects.link(e); e.location=p; ob('vb',sph(r,mat('w8v%.2f'%u,c,.18,0,c,.30)),parent=e); q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.004*math.cos(a),r*1.004*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.034,M((1,.55,.20),.4,0,4.6),True,q); engrave(e,r*1.05,onball(r)); return e
def w8_drop(p,r,j=0,sc=(1,1,1)):                           # 물방울
    if ('w8d',) not in _m:
        m=mat('w8dr',(.02,.22,.66),.04,0,(.03,.28,.85),.12); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.02; b.inputs['Alpha'].default_value=.62; _m[('w8d',)]=m
    ball(p,r,_m[('w8d',)],sc)
    if j:
        e=bpy.data.objects.new('jd',None); S.collection.objects.link(e); e.location=p; q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.01*math.cos(a),r*1.01*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.034,M((1,.48,.14),.4,0,4.6),True,q); engrave(e,r*1.05,onball(r*1.01))
def w8_parcel(c,R,t,n=26,jr=.36,sp=1.0,k=1.0):             # 공기 덩어리 : 얇은 막과 속의 수증기
    o=ob('pc',sph(R,emi(('w8p',round(k,1)),lambda A,L:(lambda e,lw,mx:(L(_mapr(A,L,lw.outputs['Facing'],.35,1,.03,.55*k),mx.inputs[0]),L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]),L(e.outputs[0],mx.inputs[2]),mx.outputs[0])[3])((lambda e:(setattr(e.inputs[0],'default_value',(.80,.95,1,1)),e)[1])(A('ShaderNodeEmission')),(lambda l:(setattr(l.inputs[0],'default_value',.5),l)[1])(A('ShaderNodeLayerWeight')),A('ShaderNodeMixShader')))),c); o.visible_shadow=False; rg=random.Random(7)
    for i in range(n):
        a=i*2.3999; r=math.sqrt((i+.8)/n)*.86; b=.18*math.sin(t*2.2*sp+i*1.9); d=.18*math.cos(t*2.6*sp+i*2.7); w8_vap((c[0]+R*(r*math.cos(a)+b*.5),c[1]-.25*R,c[2]+R*(r*math.sin(a)+d*.5)),.13)
    if jr: p=(c[0]+R*.30*math.sin(t*1.5*sp),c[1]-R*.55,c[2]+R*.30*math.cos(t*1.9*sp)); w8_jvap(p,jr,1); return p
def cloud8(t):
    if t<s0(2)-.2:                                       # 들판 : 구름 속 물은 땅 가까이의 수증기였다
        zf=-3.2; T1=.80; R_=.64; w8_sky(0); w8_field(t); w8_puffs('a',W8C1,520,w8_cm(),.30,.95); p0=(-2.0,-1.4,zf+R_+.05); q=opening(t,(-2.75,-6,1.15),.0128,p0,T1,R_); m1=2.05
        if q: jball(q[0],q[1],q[2],0)
        else:
            h=abs(math.sin((t-T1)*5.5))*.34*math.exp(-2.5*(t-T1)); u=ease(t,m1,m1+.5); v=ease(t,m1+.1,m1+1.1); p=(lerp(p0[0],-1.2+.35*math.sin(t*1.6),v),-1.4,lerp(p0[2]+h,-.95+.18*math.sin(t*2.3),v)); w8_jvap(p,R_*lerp(1,.86,u),u); puff(p,.85,(t-m1-.1)/.5); rg=random.Random(3)
            for i in range(46):                            # 땅 가까이의 수증기
                k=ease(t,m1+.25+.015*i,m1+.7+.015*i)
                if k>.03: x,y=rg.uniform(-5,5),rg.uniform(-.6,6); w8_vap((x+.3*math.sin(t*1.2+i),y,zf+.7+rg.random()*2.5+.15*math.sin(t*1.7+i*2)),.13*k)
                else: rg.uniform(0,1),rg.uniform(0,1),rg.random()
        k_=pop(t,.95); al=1-ease(t,s0(1)+.0,s0(1)+.2)
        if k_: tag('구름',(1.35,-2.4,2.05),104,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,m1+.55)
        if k_: tag('수증기',(1.45,-2.4,-1.15),108,'#8fe0ff',min(1,k_),max(.05,k_))
        k_=pop(t,s0(1)+1.35)
        if k_: tag('어떻게?',(1.35,-2.4,.55),120,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.5+1.0*u,-17.2,.1),(0,0,.15),52,.8)
    elif t<s0(3)-.3:                                     # 공기 덩어리가 올라가며 부푼다
        a=s0(2); w=t-a+.2; u=ease(t,a+.6,a+6.4); H=lerp(0,13,u); w8_sky(u*.8); w8_field(t,-3.6-H*.9)
        R1=lerp(1.35,2.45,ease(t,a+2.6,a+6.2)); c=(0,0,.75+.10*math.sin(t*1.5)); w8_parcel(c,R1,t); rg=random.Random(2)
        for i in range(120):                               # 둘레의 공기 : 높이 오를수록 드물다
            x,y=rg.uniform(-5.5,5.5),rg.uniform(-1,3); z0_=i/120; z=-7+26*z0_**1.7-H*1.15
            if math.hypot(x,z-c[2])>R1+.35 and -7<z<8: ball((x+.1*math.sin(t*3+i),y,z+.1*math.cos(t*2.7+i)),.07,M('#ffffff',.5,0,1.2))
        if t<a+2.4:
            for i in range(5): ph=(t*.9+i/5)%1; x=-3.2+1.6*i; cyl((x,.5,-3.2+2.0*ph),(x,.5,-2.7+2.0*ph),.05,M((1,.50,.12),.4,0,round(3*(1-ph)*(1-ease(t,a+2,a+2.4)),1)),n=8)
        g=ease(t,a+.75,a+1.1)
        if g>.03: arrow((3.55,-.5,-1.2),(3.55,-.5,-1.2+2.6*g),M((.02,.20,.85),.4,0,.35),.15)
        k_=pop(t,a+3.35); al=1-ease(t,a+4.75,a+4.9)
        if k_ and al>0: tag('기압 낮아짐',(0,-2.4,4.05),108,'#8fe0ff',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+5.0)
        if k_: tag('부피 커짐',(0,-2.4,4.05),112,'#ffd60a',min(1,k_),max(.05,k_))
        cam((.25*math.sin(t*.5),-17.2,.4),(0,0,.0),52,.8)
    elif t<s0(4)-.3:                                     # 단열 팽창 : 온도가 낮아진다
        a=s0(3); w=t-a+.3; w8_sky(.8); u=sm(w/3.0); R1=lerp(2.25,2.75,u); c=(-.75,0,.75+.08*math.sin(t*1.5)); w8_parcel(c,R1,t,sp=lerp(1,.55,u))
        z0_,z1_=-1.4,2.9; x=3.05; ob('th',lathe([(.001,0),(.30,.02),(.30,z1_-z0_),(.001,z1_-z0_+.22)],clear((.93,.97,1),.3),30),(x,0,z0_)); ball((x,0,z0_-.12),.46,M((.95,.06,.04),.3,0,.6)); T=lerp(25,20,u); h=(T-10)/20*(z1_-z0_); cyl((x,0,z0_),(x,0,z0_+h),.17,M((.95,.06,.04),.3,0,.6))
        for i in range(9): box((.22 if i%2 else .36,.03,.035),(x+.12,-.31,z0_+.25+i*.46),M('#22303c',.6),.005)
        tag('%d ℃'%round(T),(x-.15,-2.0,3.62),96,'#ff9a6b' if T>22.5 else '#8fe0ff',ease(w,.05,.25))
        k_=pop(t,a+1.05); al=1-ease(t,a+1.95,a+2.1)
        if k_ and al>0: tag('온도 낮아짐',(-.75,-2.4,4.05),100,'#8fe0ff',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+2.2)
        if k_: tag('단열 팽창',(-.75,-2.4,4.05),120,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/3.8),-17.2,.4),(0,0,.0),52,.8)
    elif t<s0(5)-.3:                                     # 이슬점 : 먼지에 달라붙어 물방울
        a=s0(4); w=t-a+.3; w8_sky(.9,.62); c=(0,0,.75); g=ease(t,a+1.5,a+3.5); Rd=1.02+1.05*g; rg=np.random.default_rng(5)
        _s.setdefault('w8k',None); k=rmesh(3); o=ob('ds',k,c,T_('w8ds','#4a3524','#8a6844',4,.8,.95,0,.6)); o.scale=(.92,.92,.92); o.rotation_euler=(.4,t*.25,.3)
        for i in range(90):                                # 수증기가 모여든다
            d=rg.normal(size=3); d/=np.linalg.norm(d); T0=a+.9+2.3*rg.random(); far=rg.uniform(3.2,6.4); v=ease(t,T0,T0+.8); r=lerp(far,.95,v)
            if v<.98 and (abs(d[1])*r<3 or d[1]>0): w8_vap((c[0]+d[0]*r+.12*math.sin(t*2+i),min(3,d[1]*r),c[2]+d[2]*r*1.1+.12*math.cos(t*2.3+i)),.15)
        if g>.01: w8_drop(c,Rd)
        v=ease(t,a+.55,a+1.35); p=(lerp(-3.6,c[0]-.62,v),lerp(-1.2,-.95,v),lerp(3.0,c[2]+.45,v)); ph=ease(t,a+2.55,a+3.15)
        if ph<1: w8_jvap(p,lerp(.48,.40,v)*(1-.0*ph),1)
        if ph>.02: w8_drop(c,Rd+.01,1) if ph>.98 else None
        k_=pop(t,a+.05); al=1-ease(t,a+1.0,a+1.15)
        if k_ and al>0: tag('이슬점 도달!',(0,-2.4,4.05),108,'#ffd60a',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+1.3); al=1-ease(t,a+2.9,a+3.05)
        if k_ and al>0: tag('응결핵 (작은 먼지)',(0,-2.4,4.05),92,'#ffcf9a',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+3.15)
        if k_: tag('물방울',(0,-2.4,4.05),124,'#8fe0ff',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/4.5),-17.2,.4),(0,0,.0),52,.8)
    elif t<s0(6)-.3:                                     # 수없이 모이면 구름
        a=s0(5); w=t-a+.3; z=ease(t,a-.2,a+1.9); w8_sky(.55); s=math.exp(lerp(0,-3.3,z)); rg=np.random.default_rng(8); cl=ease(t,a+.75,a+1.6)
        if cl<.98:
            for i in range(1500):                           # 멀어질수록 작아지는 물방울들
                b=rg.uniform(0,6.283); q=1.9+90*rg.random()**2.2; x,y,zz=q*math.cos(b),rg.uniform(0,3),q*math.sin(b); r=rg.uniform(.38,.60)
                X_,Z_=x*s,.7+zz*s
                if abs(X_)<6 and abs(Z_)<9 and math.hypot(x,zz)>1.75 and (z<.45 or (X_/4.6)**2+((Z_-.9)/2.6)**2<1.1): w8_drop((X_,y*s+.2,Z_),max(.050,r*s))
        if cl>.02:
            o=w8_puffs('c',[((0,0,.6),(2.7,.9,.9)),((-1.6,0,.35),(1.7,.8,.75)),((1.8,0,.35),(1.8,.8,.75)),((.2,0,1.7),(1.6,.8,1.2))],560,w8_cm(),.22,.62); o.location=(0,1.2,.2); o.scale=(max(.01,cl),)*3
        rj=max(.36,1.45*s); w8_drop((0,-1.6,.75),max(.50,1.45*s),1)
        k_=pop(t,a+1.95)
        if k_: tag('구름!',(0,-2.4,4.05),150,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(w/3.4),-17.2,.4),(0,0,.0),52,.8)
    else:                                                # 예고 : 먹구름 속 물방울
        u=t-s0(6)+.3; w8_sky(.7,.42,.85); w8_puffs('d2',[((0,3.2,1.2),(4.3,1.0,2.2)),((-2.6,3.2,.4),(2.6,1.0,1.7)),((2.7,3.2,.5),(2.6,1.0,1.7)),((.3,3.2,3.4),(2.8,1.0,1.6))],1500,w8_cm(1),.24,.66); rg=random.Random(4); g=ease(u,2.0,2.9)
        for i in range(64):                                # 물방울은 구름 속에 모여 떠다닌다
            q=i*2.3999; d=math.sqrt((i+1.5)/66); x,z=4.3*d*math.cos(q)*(1 if math.sin(q)<.3 else .72),1.25+d*math.sin(q)*(2.3 if math.sin(q)>0 else .95); w8_drop((x+.20*math.sin(t*1.9+i*1.7),rg.uniform(-.4,.6),z+.20*math.cos(t*2.3+i*2.1)),rg.uniform(.09,.17))
        for i in range(12): b=i*.5236+.25*t; r=lerp(2.0+.5*(i%2),.2,ease(u,1.9+.05*i,2.5+.05*i)); w8_drop((r*1.15*math.cos(b),-.5,1.0+r*math.sin(b)*(.8 if math.sin(b)>0 else .42)),.20)      # 둘레의 물방울이 모여 커진다
        w8_drop((0,-.9,1.0),lerp(.50,1.25,g),1); k_=pop(u,2.35)
        if k_: tag('빗방울?',(0,-2.4,3.75),124,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/3.8),-17.2,.4),(0,0,.0),52,.8)
SC['cloud8']=dict(f=cloud8)
# ================= 수권 7 해류 : 진짜 해안선으로 만든 태평양과 바다 =================
# 육지 윤곽 : Natural Earth 1:110m (퍼블릭 도메인)
O7L=[[[146.52,-41.04],[146.92,-41.09],[147.56,-40.93],[148.52,-40.96],[148.51,-41.92],[148.06,-42.59],[148.06,-43.08],[147.54,-43.06],[147.07,-43.49],[146.46,-43.51],[145.92,-43.57],[145.53,-42.47],[145.52,-42.02],[144.59,-40.91],[144.53,-40.47],[145.53,-41.02]],[[173.02,-41.54],[173.92,-41.09],[174.06,-41.43],[174.02,-41.96],[173.01,-42.92],[172.56,-43.59],[173.06,-44.08],[172.54,-44.06],[171.57,-43.99],[170.96,-45.01],[170.42,-46.07],[170.03,-46.47],[169.52,-46.52],[168.59,-46.41],[168.03,-46.47],[166.53,-46.02],[166.93,-44.96],[168.5,-44.03],[169.0,-43.93],[169.58,-43.53],[170.51,-43.03],[171.02,-42.53],[171.48,-41.93],[171.95,-41.48],[171.93,-40.94],[173.05,-40.55],[173.07,-41.08]],[[175.52,-37.04],[175.42,-36.59],[176.06,-36.93],[176.02,-37.46],[177.01,-37.92],[177.56,-38.09],[178.06,-37.58],[178.54,-37.56],[178.57,-38.49],[177.96,-39.01],[176.92,-39.07],[177.03,-39.47],[177.02,-40.02],[176.59,-40.41],[176.03,-41.47],[175.03,-41.52],[174.43,-41.46],[175.0,-40.53],[175.0,-39.93],[174.08,-39.53],[174.01,-39.03],[174.52,-39.03],[174.48,-37.93],[174.45,-37.48],[174.43,-36.44],[174.05,-36.05],[173.07,-35.08],[172.47,-34.56],[172.99,-34.45],[173.45,-35.08],[174.48,-35.55],[174.43,-35.99]],[[166.52,-22.54],[165.92,-22.09],[165.56,-21.43],[165.02,-20.96],[164.01,-20.42],[164.06,-20.09],[164.56,-20.08],[165.04,-20.56],[165.57,-20.99],[165.96,-21.01],[166.42,-21.57],[167.03,-21.97]],[[144.02,-14.54],[144.42,-14.09],[145.06,-14.43],[145.52,-14.96],[145.51,-15.42],[145.56,-16.59],[145.56,-17.08],[146.04,-17.06],[146.07,-17.99],[145.96,-18.51],[146.42,-19.07],[147.53,-19.47],[148.02,-20.02],[149.09,-20.41],[148.53,-20.47],[149.53,-21.52],[149.43,-22.46],[150.0,-22.03],[150.5,-22.43],[151.08,-23.53],[151.51,-24.03],[152.02,-24.53],[152.98,-25.43],[152.95,-25.98],[152.93,-26.44],[153.05,-27.55],[153.57,-28.08],[153.47,-29.06],[153.49,-29.45],[152.95,-30.58],[152.98,-31.05],[152.93,-31.49],[152.46,-32.47],[151.45,-32.92],[151.48,-34.07],[151.02,-34.42],[150.49,-34.92],[150.5,-35.51],[150.02,-36.41],[150.08,-37.01],[150.05,-37.5],[149.51,-37.95],[148.48,-37.96],[147.54,-37.92],[146.93,-38.46],[146.58,-38.92],[145.41,-38.43],[145.09,-38.42],[144.94,-37.91],[144.57,-37.94],[143.5,-39.05],[142.55,-38.42],[141.96,-38.49],[141.49,-38.42],[140.42,-37.96],[140.02,-37.58],[140.04,-36.59],[139.55,-36.0],[139.08,-35.58],[138.06,-35.58],[138.47,-35.01],[138.08,-34.49],[137.46,-35.05],[137.07,-35.55],[137.43,-34.54],[137.52,-33.99],[138.06,-33.49],[137.96,-33.02],[137.06,-33.98],[136.58,-34.02],[136.01,-34.98],[135.06,-34.56],[134.98,-33.93],[134.42,-32.94],[133.98,-32.94],[134.41,-32.52],[132.92,-31.97],[132.46,-31.96],[131.58,-31.57],[129.57,-31.58],[127.98,-32.01],[127.0,-32.41],[126.05,-32.03],[124.96,-32.43],[124.07,-33.0],[123.97,-33.41],[123.47,-34.06],[123.07,-33.94],[122.03,-33.92],[121.58,-33.96],[120.56,-34.05],[119.94,-33.97],[119.54,-34.56],[118.98,-34.43],[118.51,-34.49],[117.94,-35.0],[117.5,-35.07],[116.59,-34.99],[115.41,-34.45],[115.09,-33.98],[114.97,-33.56],[115.53,-33.55],[115.51,-32.98],[116.08,-32.08],[115.5,-31.46],[114.94,-30.52],[114.92,-29.96],[114.93,-29.52],[114.57,-29.0],[114.57,-28.45],[114.07,-28.07],[113.92,-27.58],[113.57,-26.48],[113.5,-26.06],[114.03,-26.53],[113.54,-25.51],[114.0,-25.95],[113.93,-26.49],[113.95,-25.94],[113.5,-24.91],[113.44,-24.42],[113.55,-24.0],[113.56,-23.48],[114.03,-22.93],[113.42,-22.44],[113.98,-22.03],[114.09,-22.45],[114.5,-22.01],[115.57,-21.57],[116.04,-20.95],[116.55,-20.53],[117.05,-20.55],[117.48,-20.51],[118.01,-20.57],[118.98,-20.59],[119.04,-19.94],[119.44,-19.96],[120.06,-19.91],[121.06,-19.51],[121.59,-18.91],[121.5,-18.45],[122.07,-18.0],[122.57,-17.96],[122.46,-17.45],[123.01,-16.57],[123.48,-17.58],[124.0,-17.01],[123.49,-16.48],[123.93,-15.92],[124.53,-16.44],[124.57,-15.49],[124.92,-14.96],[125.01,-14.44],[125.51,-14.44],[125.59,-14.03],[125.94,-14.52],[126.05,-14.01],[126.52,-14.07],[127.04,-14.04],[127.94,-14.43],[128.51,-15.0],[129.07,-15.07],[129.54,-15.03],[129.44,-14.47],[129.98,-13.53],[130.58,-13.55],[130.0,-13.09],[130.44,-12.43],[131.05,-11.99],[131.45,-12.49],[132.41,-11.96],[132.54,-11.47],[132.02,-11.58],[132.45,-10.99],[132.98,-11.41],[133.58,-12.06],[134.52,-11.96],[135.43,-12.03],[136.04,-11.93],[136.47,-12.05],[137.06,-12.48],[136.5,-13.04],[136.42,-13.59],[136.01,-13.56],[136.09,-14.07],[135.49,-14.52],[135.45,-14.96],[136.53,-15.46],[136.92,-16.03],[137.5,-16.01],[138.42,-17.06],[139.08,-17.06],[139.56,-17.44],[139.98,-17.51],[141.06,-17.47],[141.06,-16.95],[141.53,-16.43],[141.56,-16.06],[141.54,-15.07],[141.49,-14.52],[141.45,-13.42],[141.43,-13.09],[141.97,-12.41],[141.46,-12.44],[141.94,-11.98],[142.08,-11.46],[142.09,-10.99],[142.59,-10.44],[143.05,-10.93],[143.02,-12.03],[143.01,-12.55],[143.55,-13.06],[143.51,-13.49],[143.53,-13.95]],[[123.5,-10.42],[123.44,-9.92],[123.97,-9.51],[125.06,-9.02],[125.01,-8.59],[126.05,-8.49],[126.47,-8.45],[126.96,-8.51],[127.43,-8.52],[126.95,-8.54],[126.05,-9.04],[125.0,-9.41],[124.58,-9.96]],[[110.52,-7.04],[110.92,-6.59],[112.56,-6.93],[113.02,-7.46],[114.51,-7.92],[115.56,-8.59],[114.56,-9.08],[113.54,-8.56],[112.57,-8.49],[111.46,-8.51],[110.42,-8.07],[109.53,-7.47],[108.52,-7.52],[108.59,-7.91],[106.53,-7.47],[106.53,-7.02],[105.43,-6.96],[106.0,-6.03],[107.5,-5.93],[108.08,-6.53],[108.51,-6.53],[108.52,-7.03]],[[151.5,-5.42],[151.44,-5.92],[150.97,-6.01],[150.06,-6.52],[149.51,-6.59],[149.05,-5.99],[148.47,-5.45],[149.46,-5.51],[149.93,-5.52],[149.95,-5.04],[150.05,-5.54],[151.0,-5.41],[151.08,-4.96],[151.51,-5.04],[151.44,-3.92],[152.0,-4.07],[152.52,-4.45],[152.52,-4.92],[151.92,-5.49]],[[134.52,-3.04],[135.42,-3.59],[136.56,-2.43],[137.52,-1.46],[138.51,-1.42],[139.06,-2.09],[140.06,-2.58],[141.04,-2.56],[142.57,-3.49],[144.46,-4.01],[145.42,-4.57],[146.03,-4.97],[146.02,-5.52],[147.59,-5.91],[148.03,-6.47],[147.03,-6.52],[146.93,-7.46],[148.0,-8.03],[148.5,-8.93],[149.58,-9.03],[149.51,-9.53],[150.02,-9.53],[149.48,-9.93],[150.95,-10.48],[150.43,-10.44],[150.05,-10.55],[149.07,-10.58],[147.97,-10.06],[146.99,-9.45],[146.45,-9.08],[145.98,-8.05],[144.43,-7.49],[143.96,-7.97],[143.45,-7.92],[143.48,-9.07],[142.52,-9.42],[141.99,-8.92],[141.0,-9.01],[140.02,-8.41],[139.08,-8.01],[139.05,-8.5],[137.51,-8.45],[137.98,-7.46],[138.54,-7.42],[138.43,-5.96],[138.08,-5.42],[135.91,-4.43],[135.09,-4.42],[133.44,-3.41],[133.57,-3.94],[133.0,-4.05],[133.05,-3.42],[131.96,-2.99],[132.99,-2.42],[133.92,-2.46],[133.52,-2.08],[132.04,-2.09],[132.05,-1.5],[131.08,-1.58],[130.56,-1.08],[131.97,-0.51],[132.58,-0.49],[133.96,-1.05]],[[124.52,0.46],[123.42,-0.09],[122.56,0.57],[121.02,0.54],[120.01,0.08],[120.06,-0.59],[121.06,-1.58],[121.54,-1.06],[123.57,-0.49],[123.46,-1.01],[122.92,-1.07],[122.53,-1.47],[121.52,-2.02],[122.59,-2.91],[122.53,-3.47],[123.03,-4.52],[122.93,-5.46],[122.5,-5.53],[122.0,-5.43],[122.58,-4.53],[121.51,-5.03],[121.52,-4.53],[121.48,-3.93],[120.95,-3.48],[120.93,-2.44],[120.55,-3.05],[120.57,-4.08],[120.47,-5.56],[119.99,-5.45],[119.45,-5.58],[119.48,-4.55],[119.43,-3.49],[118.96,-3.47],[118.95,-2.92],[118.98,-2.07],[119.52,-1.42],[119.99,0.08],[120.0,0.49],[121.02,1.59],[121.58,0.99],[123.05,1.0],[124.01,1.05],[124.98,1.54]],[[128.52,0.46],[127.92,0.41],[128.06,-0.43],[128.52,-0.96],[128.01,-0.92],[127.56,-0.59],[127.56,0.92],[127.54,1.94],[128.07,2.01],[127.96,1.49],[128.42,1.43],[128.53,1.03]],[[104.52,-6.04],[103.92,-5.09],[102.56,-3.93],[102.02,-3.46],[101.51,-2.92],[101.06,-2.09],[100.06,-0.58],[99.54,-0.06],[99.07,1.01],[98.46,1.99],[97.42,2.43],[97.03,3.53],[96.52,3.98],[95.59,5.09],[95.53,5.53],[96.03,5.48],[97.43,5.04],[98.5,4.47],[99.0,3.57],[99.58,2.97],[100.51,1.97],[101.52,1.97],[102.48,1.57],[102.95,0.52],[103.93,0.06],[103.55,-0.55],[104.07,-1.08],[104.47,-1.06],[104.49,-1.95],[104.95,-2.58],[105.48,-2.55],[105.93,-2.99],[105.96,-4.47],[105.95,-5.92]],[[119.02,0.96],[117.92,0.91],[117.56,0.07],[117.52,-0.96],[116.51,-1.42],[116.56,-2.59],[116.06,-4.08],[116.04,-3.56],[115.07,-3.99],[114.46,-3.51],[113.92,-3.57],[113.53,-2.97],[112.02,-3.52],[111.59,-2.91],[111.03,-2.97],[110.03,-3.02],[109.93,-1.46],[109.5,-1.53],[109.0,-0.43],[109.08,0.47],[109.01,1.47],[109.52,1.97],[110.48,1.57],[110.95,2.02],[111.43,2.56],[112.05,2.95],[113.07,2.92],[113.47,3.94],[113.99,4.55],[114.45,4.92],[115.48,5.45],[115.93,6.01],[116.46,7.03],[116.95,7.08],[117.48,6.43],[117.52,6.08],[118.49,5.58],[119.0,5.49],[119.02,5.09],[118.58,4.99],[118.55,4.5],[118.01,4.05],[117.48,3.04],[118.04,2.58],[117.93,2.04]],[[126.52,7.96],[126.42,6.91],[126.06,6.57],[126.02,7.54],[125.51,7.08],[125.56,5.91],[125.56,5.42],[124.04,5.94],[124.07,7.01],[123.96,7.49],[123.42,7.93],[123.53,7.53],[123.02,7.48],[122.09,7.09],[122.53,8.03],[123.03,8.48],[123.43,8.54],[124.0,7.97],[124.5,8.57],[125.08,8.97],[125.51,8.97],[125.52,9.97],[125.98,9.57],[126.45,9.02],[126.43,8.56]],[[122.02,17.96],[121.92,18.41],[122.56,18.07],[122.02,18.04],[122.51,17.08],[122.56,16.41],[121.56,15.92],[121.54,14.94],[121.57,14.51],[122.46,13.99],[122.42,14.43],[124.03,14.03],[124.02,12.98],[124.09,12.59],[123.53,13.03],[123.03,13.48],[122.43,13.04],[122.0,13.97],[121.0,13.57],[120.58,13.97],[120.51,14.47],[121.02,14.47],[120.48,15.07],[120.45,14.52],[119.93,15.06],[120.05,15.45],[120.07,16.42],[120.47,15.94],[120.49,17.55],[120.45,18.42],[121.48,18.45]],[[109.52,17.96],[108.42,18.41],[108.56,19.57],[109.02,20.04],[110.01,20.08],[111.06,19.91],[111.06,19.42],[110.54,19.44],[110.57,18.51]],[[120.52,21.96],[119.92,22.91],[120.06,23.57],[120.52,24.54],[121.51,25.58],[122.06,24.91],[122.06,24.42],[121.04,22.94]],[[135.02,33.96],[133.92,32.91],[134.06,33.57],[133.52,33.54],[133.01,32.58],[132.56,32.91],[132.56,33.42],[133.04,33.94],[133.57,34.01],[133.96,34.49],[134.42,33.93]],[[140.52,36.46],[140.92,35.91],[140.56,35.07],[139.02,34.54],[137.01,34.58],[136.06,33.41],[135.06,33.92],[135.04,34.44],[133.57,34.51],[131.96,33.99],[130.92,33.93],[132.03,33.03],[131.52,31.48],[130.59,31.09],[130.03,31.53],[130.53,32.48],[129.93,32.54],[129.5,33.47],[130.5,33.57],[131.08,33.97],[132.01,34.47],[132.52,35.47],[134.48,35.57],[135.45,35.52],[136.43,37.56],[137.55,36.95],[139.07,37.92],[139.47,37.94],[139.99,39.55],[139.95,40.42],[140.48,40.95],[141.43,41.51],[141.96,40.03],[141.95,39.08],[140.98,37.93],[141.02,37.08]],[[144.52,43.96],[145.42,44.41],[145.56,43.57],[144.02,43.04],[143.01,42.08],[141.56,42.41],[141.06,41.42],[140.04,41.44],[140.07,42.51],[140.46,43.49],[141.42,43.43],[141.53,45.03],[142.02,45.48],[143.09,44.59],[144.03,44.03]],[[236.02,48.46],[234.42,48.91],[234.06,49.07],[233.02,49.54],[233.01,50.08],[232.06,49.91],[231.56,50.42],[231.54,50.94],[232.57,50.51],[233.46,50.49],[233.92,50.43],[234.53,50.03],[235.02,49.48],[236.09,49.09],[236.53,48.53]],[[144.52,48.96],[142.92,49.41],[142.56,48.07],[143.52,47.04],[143.51,46.08],[142.56,46.41],[142.06,45.92],[142.04,46.94],[142.07,48.01],[141.96,48.99],[141.92,49.43],[142.03,51.03],[141.52,51.98],[141.59,53.59],[142.53,54.03],[142.03,53.98],[142.43,54.54],[143.0,53.47],[143.5,52.57],[143.08,51.97],[143.51,50.47]],[[206.02,56.46],[205.42,56.91],[205.56,57.57],[206.02,58.04],[207.01,58.08],[207.56,57.91],[208.06,57.42],[207.04,56.94]],[[275.02,64.96],[274.92,63.11],[274.56,63.07],[274.02,63.54],[273.01,63.58],[273.56,63.91],[274.06,64.92],[274.04,65.44],[275.07,65.51]],[[185.5,66.58],[185.44,67.08],[187.97,66.99],[190.06,65.98],[189.01,65.41],[187.55,65.51],[187.47,64.55],[186.96,64.49],[185.93,64.48],[185.45,64.46],[184.05,64.96],[184.0,65.59],[183.08,65.54],[181.51,65.46],[180.94,65.58],[181.5,65.93],[180.02,66.05],[180.52,65.58],[179.92,65.01],[179.99,68.92],[182.53,68.06],[185.02,66.96],[185.06,66.5]],[[263.52,68.96],[262.42,68.91],[261.56,69.07],[260.02,69.54],[261.01,69.58],[262.06,69.91],[263.06,69.92],[263.54,69.44],[264.57,69.01]],[[269.52,68.46],[270.92,69.41],[272.06,68.57],[271.52,68.04],[272.51,67.08],[273.56,67.91],[274.56,68.92],[274.54,69.94],[275.07,70.01],[274.96,66.49],[273.92,66.43],[274.03,66.03],[273.02,64.98],[272.59,65.09],[271.53,64.03],[270.03,63.98],[269.43,63.54],[269.0,62.97],[268.0,63.07],[267.08,61.97],[266.01,60.97],[265.52,59.97],[265.48,59.07],[266.95,59.02],[266.93,58.06],[267.55,56.95],[269.07,57.42],[270.97,56.94],[271.99,56.55],[272.45,55.92],[273.98,55.45],[274.93,55.51],[274.96,29.53],[274.45,29.58],[273.98,29.93],[273.52,30.58],[272.49,30.58],[271.5,30.49],[271.02,30.59],[270.58,29.99],[270.55,29.5],[271.01,29.55],[270.48,29.04],[270.04,29.58],[269.93,29.04],[269.08,29.08],[268.41,29.57],[267.59,29.58],[266.94,30.09],[266.07,29.56],[265.5,29.45],[264.55,28.58],[263.46,28.51],[262.99,28.08],[262.42,27.54],[262.52,26.42],[262.54,25.91],[263.05,26.0],[262.58,24.92],[262.56,24.42],[261.97,22.99],[262.08,22.51],[262.46,21.95],[262.57,21.45],[262.93,20.46],[263.52,20.01],[263.56,19.51],[263.96,18.98],[265.06,18.52],[265.58,17.98],[266.51,18.52],[267.06,18.44],[267.98,18.57],[268.42,19.06],[268.98,19.56],[269.41,19.98],[269.42,20.53],[269.46,21.04],[270.58,21.43],[271.57,21.42],[272.48,21.49],[273.0,21.59],[273.05,20.97],[272.46,20.57],[272.57,19.5],[272.47,19.09],[271.97,18.44],[271.57,18.56],[272.03,18.58],[272.08,18.04],[271.56,17.45],[271.94,17.53],[271.54,16.94],[271.98,17.07],[271.51,16.51],[271.44,16.0],[271.0,15.93],[271.59,15.51],[271.41,16.05],[272.09,15.52],[271.97,15.94],[272.53,15.95],[273.01,16.02],[273.58,15.92],[274.0,16.04],[274.44,15.98],[274.92,16.04],[274.93,9.98],[275.07,9.5],[274.57,10.05],[274.07,9.93],[273.92,10.42],[274.57,11.02],[274.0,10.94],[274.53,10.97],[274.04,11.49],[273.5,12.05],[272.93,12.51],[272.45,13.06],[272.5,13.59],[271.94,13.58],[272.05,13.0],[271.56,13.02],[271.03,13.57],[270.42,13.56],[269.98,13.47],[269.59,14.05],[269.0,13.99],[268.57,13.93],[268.04,14.55],[266.55,15.47],[266.05,15.95],[265.48,15.99],[264.51,15.93],[263.98,15.91],[263.54,15.56],[262.44,16.04],[262.06,16.09],[261.06,16.49],[260.59,16.59],[259.0,17.05],[258.57,17.5],[258.07,18.04],[257.46,18.05],[256.51,18.43],[255.98,18.42],[255.0,19.49],[254.49,20.02],[254.43,20.58],[254.53,21.06],[254.57,21.51],[254.42,22.04],[254.51,22.56],[254.01,23.06],[253.09,23.97],[251.94,24.48],[251.55,24.99],[250.52,25.43],[250.54,25.96],[250.44,26.57],[250.01,26.5],[249.57,26.93],[249.54,27.97],[248.94,28.03],[247.98,28.47],[248.08,28.95],[247.5,29.41],[246.94,30.07],[247.05,31.01],[245.95,31.51],[244.91,32.04],[245.04,31.53],[245.02,30.92],[245.45,30.01],[246.48,29.09],[247.08,28.44],[247.02,28.04],[247.43,27.47],[248.04,27.07],[248.47,26.45],[248.56,25.52],[249.0,25.46],[249.42,24.91],[249.51,24.44],[250.09,24.43],[249.99,23.98],[250.45,23.54],[250.53,23.04],[249.92,22.97],[249.5,23.49],[248.92,23.94],[248.58,24.44],[248.06,24.56],[247.98,25.49],[247.56,26.03],[247.06,26.55],[246.53,27.07],[246.56,26.44],[246.04,26.93],[245.49,26.98],[244.95,27.58],[244.93,27.91],[245.47,27.59],[245.96,28.06],[245.94,28.52],[245.08,29.54],[244.59,29.51],[244.09,30.06],[243.55,31.07],[243.52,31.47],[243.01,32.45],[242.55,32.94],[242.01,33.51],[241.53,33.55],[241.43,34.02],[240.98,34.02],[240.53,34.52],[239.54,34.5],[239.49,34.96],[238.45,36.04],[237.54,37.45],[237.58,38.03],[237.01,38.06],[236.5,39.0],[235.96,39.94],[235.54,40.56],[236.03,40.98],[236.01,42.01],[235.58,42.98],[235.94,43.57],[236.07,45.42],[235.95,47.02],[235.55,47.52],[235.44,47.93],[235.5,48.56],[236.95,47.92],[237.51,46.94],[237.42,47.55],[237.56,47.98],[236.96,48.96],[234.97,50.01],[234.51,50.47],[232.52,51.03],[232.01,51.48],[232.02,52.52],[230.97,52.96],[230.51,53.52],[229.52,54.48],[229.51,55.09],[228.99,55.06],[227.92,55.57],[228.08,56.46],[226.41,57.0],[225.94,58.08],[225.07,58.08],[223.52,58.0],[222.06,58.53],[219.95,59.58],[218.99,59.55],[217.5,59.94],[215.96,60.01],[213.94,60.41],[212.99,61.05],[212.02,60.47],[212.04,60.0],[211.59,60.05],[210.56,59.46],[209.44,59.45],[208.49,59.0],[207.95,59.55],[208.57,60.47],[209.5,61.02],[209.54,61.44],[207.96,60.54],[207.51,60.07],[205.99,59.48],[206.47,58.95],[206.03,57.96],[204.57,57.46],[203.53,57.51],[203.52,57.07],[201.94,56.44],[201.43,55.92],[200.51,55.44],[199.56,55.41],[198.98,55.5],[197.95,54.97],[196.95,54.46],[195.08,54.49],[195.98,55.02],[197.03,55.53],[197.93,56.01],[199.54,56.05],[200.02,56.43],[201.43,56.97],[202.58,57.5],[202.57,58.49],[203.05,59.0],[202.04,58.47],[201.57,58.96],[200.91,58.54],[200.53,59.03],[200.03,58.52],[199.43,59.03],[198.41,58.44],[197.99,58.48],[197.93,59.49],[197.52,59.98],[196.04,59.95],[195.44,60.54],[194.53,60.49],[194.43,61.03],[194.04,61.44],[194.53,61.97],[195.07,62.55],[195.46,63.08],[195.91,62.94],[196.95,63.04],[197.5,63.49],[198.45,63.55],[198.93,63.95],[198.56,64.49],[199.07,65.02],[198.55,64.94],[197.47,64.48],[197.0,64.5],[196.56,64.44],[195.06,64.57],[193.42,64.41],[192.96,64.98],[192.08,65.42],[193.55,66.0],[195.43,66.48],[196.48,66.45],[195.96,65.99],[198.58,65.99],[197.58,66.42],[196.42,66.92],[195.53,67.45],[194.51,68.05],[192.97,68.45],[194.04,69.0],[195.44,68.93],[197.04,69.56],[197.07,70.0],[197.94,70.45],[198.99,70.56],[201.03,70.96],[202.05,70.99],[203.59,71.49],[205.06,70.91],[205.54,70.48],[206.0,70.95],[208.08,70.95],[207.51,70.52],[209.56,70.49],[210.56,70.5],[212.58,70.04],[214.57,70.08],[215.05,69.93],[216.43,70.02],[217.96,69.98],[218.94,69.55],[221.06,69.43],[222.5,68.98],[223.55,68.99],[224.54,69.51],[225.59,69.49],[227.09,69.48],[228.44,70.05],[229.96,70.01],[231.03,69.95],[231.42,70.09],[232.06,70.43],[232.56,70.46],[233.95,69.55],[235.55,70.06],[235.43,69.54],[236.99,69.47],[237.54,70.06],[238.47,69.94],[240.09,69.58],[242.46,69.06],[243.93,69.07],[245.05,68.95],[245.96,68.52],[244.47,68.04],[246.52,67.45],[249.02,67.91],[249.93,67.94],[250.97,67.41],[252.08,67.95],[250.96,68.48],[252.08,68.47],[252.99,68.46],[254.09,68.98],[254.43,68.53],[255.54,67.98],[256.95,67.98],[258.49,67.59],[260.06,68.02],[261.44,68.03],[261.55,68.42],[262.48,68.47],[264.01,68.03],[263.94,67.49],[264.59,67.91],[265.48,67.97],[265.98,69.07],[264.49,69.57],[263.51,69.99],[263.46,71.06],[265.03,71.95],[265.93,71.93],[267.07,71.48],[268.56,70.07],[267.45,69.42],[269.44,69.55]],[[245.52,72.46],[247.42,72.91],[249.06,72.57],[250.02,73.04],[251.01,72.58],[252.06,71.41],[252.56,71.92],[251.54,72.94],[252.57,73.01],[253.46,72.99],[254.42,72.43],[255.03,71.53],[255.52,70.98],[257.09,70.59],[259.03,70.03],[259.03,69.48],[257.43,69.54],[258.0,68.97],[257.5,69.07],[256.08,68.97],[254.01,68.97],[253.02,68.97],[250.98,69.07],[247.95,68.52],[246.43,68.56],[246.05,68.95],[245.07,69.42],[243.97,68.94],[242.49,70.05],[243.45,69.92],[244.98,69.95],[246.43,70.01],[247.46,70.53],[245.45,70.58],[243.48,70.43],[242.02,70.58],[241.49,71.08],[244.0,71.49],[242.52,71.59],[240.58,71.49],[241.55,72.5],[242.01,72.55],[244.98,73.54],[246.04,73.08]],[[274.02,72.46],[274.92,73.41],[275.06,70.07],[273.02,70.54],[271.51,70.58],[270.56,70.91],[271.56,70.92],[270.04,70.94],[270.07,72.01],[270.46,72.99],[271.42,73.43],[274.03,74.03],[273.52,72.98]],[[261.02,73.46],[262.42,73.91],[263.06,73.57],[262.02,73.04],[263.51,72.58],[263.56,71.41],[261.56,71.42],[260.54,71.44],[260.07,71.51],[257.46,72.49],[257.42,72.93],[259.53,72.53],[258.52,73.48],[259.59,74.09]],[[142.02,72.96],[139.92,73.41],[141.06,74.07],[142.02,74.04],[143.51,73.58],[143.56,72.91]],[[265.52,71.96],[264.42,71.91],[264.06,73.07],[264.02,73.54],[264.51,74.08],[265.56,73.91],[267.56,73.92],[269.54,73.94],[268.07,73.01],[266.96,72.99]],[[237.02,70.96],[236.42,71.41],[234.06,72.07],[234.52,72.04],[235.01,73.08],[236.06,73.41],[235.06,74.42],[238.54,74.44],[240.07,74.01],[242.46,73.99],[243.42,73.93],[244.53,73.53],[243.02,72.98],[241.09,72.59],[239.53,72.03],[239.53,71.48]],[[149.52,74.46],[147.92,74.91],[146.06,75.07],[146.52,75.54],[148.01,75.58],[150.56,74.91]],[[266.02,74.46],[264.42,74.41],[263.06,75.07],[263.52,75.54],[265.01,75.58],[266.06,75.41],[266.56,74.92]],[[144.52,74.96],[140.42,74.91],[139.06,74.57],[137.02,75.54],[137.51,76.08],[139.06,75.91],[141.56,75.92],[145.04,75.44]],[[262.52,76.46],[262.42,75.41],[262.06,75.07],[260.02,75.04],[259.01,75.08],[259.06,75.41],[257.56,75.42],[257.54,76.44],[258.57,76.51],[259.96,76.49],[261.42,76.43]],[[253.02,75.96],[253.92,75.91],[254.56,75.57],[253.52,75.04],[250.51,75.08],[248.06,74.41],[246.56,74.42],[246.04,74.44],[248.07,75.01],[243.46,74.99],[242.42,74.93],[243.53,76.03],[244.52,76.48],[247.59,76.09],[249.03,75.53],[251.03,75.48],[249.43,76.54],[250.5,76.97],[251.5,76.57],[252.08,75.97]],[[266.52,76.96],[268.42,76.91],[269.56,76.57],[269.02,76.04],[270.01,76.08],[271.06,75.41],[272.06,75.42],[273.54,75.44],[275.07,75.51],[274.96,74.49],[273.92,74.43],[272.03,74.53],[270.02,74.48],[267.59,75.09],[267.03,75.53],[267.03,75.98],[265.93,76.54],[264.0,76.47],[263.0,77.07],[263.58,76.97],[265.51,76.97]],[[243.52,76.96],[242.92,76.41],[242.06,76.57],[240.02,76.04],[238.51,76.08],[237.06,75.91],[239.06,76.92],[241.04,77.44],[242.57,77.51],[243.96,77.49]],[[107.02,76.46],[107.92,76.41],[111.06,76.57],[113.52,76.04],[114.01,76.08],[114.06,75.41],[113.06,74.92],[110.04,74.44],[109.57,74.01],[110.46,73.99],[111.92,73.93],[113.03,74.03],[113.52,73.48],[114.09,73.59],[115.53,74.03],[119.03,73.48],[118.93,73.04],[123.0,72.97],[123.5,73.57],[125.58,73.47],[127.01,73.47],[128.52,72.97],[128.98,72.57],[128.45,72.02],[129.43,71.06],[131.55,70.95],[132.57,71.92],[133.97,71.44],[135.49,71.55],[137.45,71.42],[137.98,71.45],[139.93,71.51],[138.96,72.53],[140.45,73.08],[149.48,71.93],[150.52,71.58],[152.99,71.08],[157.0,70.99],[159.02,71.09],[160.08,70.49],[159.55,69.5],[161.01,69.55],[162.48,69.54],[164.04,69.58],[165.93,69.54],[168.08,69.58],[169.41,68.57],[171.09,69.08],[169.94,69.59],[170.57,70.06],[173.5,69.95],[175.55,70.08],[178.46,69.51],[179.99,69.08],[179.92,65.04],[178.52,64.42],[177.54,64.41],[178.55,64.0],[179.08,63.42],[179.56,62.92],[179.47,62.49],[179.08,62.51],[177.46,62.45],[174.57,61.95],[173.43,61.46],[172.02,61.01],[170.56,60.51],[170.46,59.98],[169.06,60.52],[166.58,59.98],[166.01,60.02],[165.06,59.44],[163.48,60.07],[162.92,59.06],[161.98,58.06],[162.91,57.48],[162.92,56.03],[161.96,56.04],[161.58,55.43],[162.07,54.92],[160.48,54.49],[160.0,53.09],[158.55,52.97],[157.96,52.07],[157.07,51.0],[156.47,51.59],[155.97,52.94],[155.57,55.56],[156.03,57.08],[157.08,57.54],[157.06,57.95],[158.44,58.03],[160.04,59.44],[161.98,60.57],[163.51,61.01],[164.44,62.5],[163.5,62.43],[162.59,61.51],[159.91,60.55],[159.59,62.02],[156.47,61.44],[154.03,59.95],[155.01,59.02],[153.08,58.92],[151.5,59.04],[151.44,59.48],[149.92,59.54],[148.43,58.98],[145.57,59.5],[142.07,59.05],[139.07,56.93],[134.92,54.42],[136.57,54.52],[137.0,53.94],[138.03,53.97],[139.04,54.49],[140.0,54.05],[141.43,53.01],[141.45,52.06],[140.5,51.09],[140.44,50.08],[140.05,48.5],[138.56,47.02],[138.03,46.57],[136.92,45.06],[135.48,43.97],[135.09,43.55],[133.5,42.99],[133.07,42.93],[132.54,43.55],[131.05,42.47],[131.05,41.95],[130.48,42.49],[130.01,41.93],[129.48,41.41],[129.54,41.06],[128.94,40.54],[128.56,40.09],[128.06,39.99],[127.59,40.09],[127.5,39.55],[127.57,39.0],[128.07,39.04],[128.46,38.55],[129.01,37.43],[129.48,36.92],[129.5,35.49],[128.99,35.02],[127.93,35.08],[127.53,34.56],[126.57,34.51],[126.42,35.04],[126.51,35.56],[126.01,36.56],[127.09,36.97],[125.94,37.48],[125.55,37.99],[125.52,37.43],[125.04,37.96],[124.44,38.07],[125.01,38.5],[125.07,38.93],[125.54,39.47],[124.44,39.53],[124.48,39.97],[123.08,39.45],[122.0,38.91],[120.94,39.07],[121.55,39.51],[121.45,40.01],[121.91,40.54],[121.54,41.03],[121.02,40.42],[119.45,40.01],[118.98,39.59],[118.08,38.94],[117.52,38.54],[117.93,37.97],[119.04,38.07],[118.97,37.45],[119.56,37.02],[121.0,37.96],[121.42,37.41],[122.51,37.44],[122.59,36.93],[120.99,36.48],[120.45,36.04],[119.53,35.54],[118.92,34.97],[120.0,34.49],[120.42,33.44],[121.08,32.44],[122.06,31.56],[121.98,30.99],[121.56,30.53],[121.56,30.05],[122.03,30.07],[122.06,28.94],[121.54,27.93],[120.99,27.98],[120.45,27.08],[119.43,25.41],[118.47,24.59],[117.46,23.56],[115.94,23.02],[115.08,22.54],[114.09,22.01],[114.09,22.56],[113.05,22.07],[112.02,21.47],[111.01,21.45],[110.55,20.44],[110.01,20.51],[109.53,21.05],[109.93,21.52],[108.48,21.52],[108.03,21.52],[106.54,20.5],[105.99,19.96],[105.45,19.04],[106.54,17.95],[107.58,16.53],[108.51,16.06],[109.0,15.5],[109.46,13.44],[109.04,11.56],[108.53,10.98],[107.01,10.51],[106.58,9.48],[104.94,8.57],[105.07,8.92],[104.95,10.02],[104.55,10.52],[103.44,10.43],[103.0,11.06],[102.45,11.92],[101.51,12.44],[100.92,12.55],[101.06,13.48],[99.96,13.46],[99.97,12.51],[99.51,10.97],[99.02,10.03],[99.01,8.98],[100.02,9.02],[100.47,8.46],[100.51,7.52],[101.02,6.98],[101.51,6.59],[101.99,6.06],[102.42,6.07],[103.08,5.46],[103.41,5.0],[103.44,4.08],[103.57,3.58],[103.52,3.0],[104.06,2.53],[103.95,1.58],[103.49,1.05],[102.5,1.94],[101.46,3.01],[101.44,3.41],[100.49,4.05],[100.52,4.97],[100.04,5.5],[100.59,6.05],[100.06,6.46],[99.44,6.95],[99.49,7.5],[98.95,8.05],[98.57,8.47],[98.5,8.02],[98.04,8.44],[98.46,9.04],[98.51,10.07],[98.49,10.48],[98.97,11.45],[98.53,11.96],[98.57,12.96],[98.03,13.51],[98.02,15.07],[97.44,15.94],[96.93,16.92],[96.51,16.44],[95.56,15.41],[94.98,16.0],[94.95,75.97],[95.95,75.96],[96.58,75.99],[98.98,76.52],[101.03,76.53],[100.93,77.01],[102.04,77.55],[104.52,77.43],[105.93,77.47],[104.58,77.0],[107.07,76.99]],[[262.52,77.96],[261.92,77.91],[261.56,78.57],[261.52,79.04],[262.51,79.08],[263.06,78.91],[264.56,78.42],[264.04,77.94]],[[260.52,77.96],[258.42,77.91],[257.06,78.57],[255.02,78.54],[256.01,78.58],[254.56,78.91],[254.56,79.42],[256.54,78.94],[259.07,79.01],[259.96,78.49]],[[99.52,77.96],[101.42,78.91],[102.06,79.57],[103.02,79.54],[105.51,78.58],[105.06,78.41]],[[98.02,78.96],[94.92,78.91],[95.06,81.37],[96.02,81.54],[98.01,80.58],[100.06,79.91],[100.06,78.92]],[[274.02,79.46],[272.92,78.91],[271.06,78.57],[269.02,78.04],[267.01,78.58],[266.06,78.91],[267.06,79.42],[265.04,79.44],[264.07,79.51],[263.46,79.99],[263.92,80.43],[264.53,81.03],[265.52,80.98],[267.59,81.59],[269.03,80.53],[270.53,80.48],[271.93,80.54],[273.0,79.47]],[[275.05,76.56],[274.0,76.46],[272.42,76.48],[270.48,76.42],[270.42,77.09],[272.03,76.95],[271.49,78.09],[272.57,78.06],[274.98,77.5],[273.53,77.92],[272.01,78.46],[273.07,78.92],[274.53,79.07],[274.95,79.57],[273.57,79.41],[273.04,80.41],[275.0,80.19],[274.95,80.47],[272.56,80.47],[270.44,81.04],[269.99,81.55],[268.45,81.47],[268.55,82.0],[270.0,81.95],[270.91,82.08],[272.93,82.56],[274.48,82.58],[274.98,82.58]]]
O7T=math.radians(38); O7K=.0675; O7KY=.098; O7Z=.75
def o7p(lon,lat,h=0):                                      # 경도·위도·높이 → 비스듬히 세운 지도 위의 자리
    v=(lat-30)*O7KY; return ((lon-185)*O7K,v*math.sin(O7T)-h*math.cos(O7T),O7Z+v*math.cos(O7T)+h*math.sin(O7T))
def o7_map(t,k=1.0):
    from mathutils import Matrix
    nolink((.10,.16,.24)); mt=Matrix(((1,0,0,0),(0,math.sin(O7T),-math.cos(O7T),0),(0,math.cos(O7T),math.sin(O7T),O7Z),(0,0,0,1)))
    m,n,b,A,L=nodes('o7s'); g=A('ShaderNodeTexCoord'); no=A('ShaderNodeTexNoise'); no.noise_dimensions='4D'; no.inputs['Scale'].default_value=5.5; no.inputs['Detail'].default_value=6; no.inputs['W'].default_value=t*.5; L(g.outputs['Object'],no.inputs['Vector']); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.45; bp.inputs['Distance'].default_value=.10; L(no.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    n2=A('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=.55; n2.inputs['Detail'].default_value=5; L(g.outputs['Object'],n2.inputs['Vector']); r=ramp(A,L,n2.outputs[0],((.35,(.004,.075,.20)),(.65,(.010,.175,.33)))); L(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.18
    me=bpy.data.meshes.new('os'); me.from_pydata([(-40,-26,0),(40,-26,0),(40,45,0),(-40,45,0)],[],[(0,1,2,3)]); ob('os',me,m=m).matrix_world=mt
    if 'o7m' not in _s:
        from mathutils.geometry import tessellate_polygon
        def land(d,h0,h1):
            V=[];F=[]
            for P in O7L:
                Q=[P[i] for i in range(len(P)) if P[i]!=P[i-1]]
                if len(Q)<3: continue
                q=np.array([((x-185)*O7K,(y-30)*O7KY) for x,y in Q]); a=((q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]).sum())
                if a<0: q=q[::-1]
                q0=q
                if d: e=np.roll(q,-1,0)-np.roll(q,1,0); e/=np.linalg.norm(e,axis=1)[:,None]+1e-9; q=q+np.c_[e[:,1],-e[:,0]]*d
                b=len(V); n=len(q)
                if d: V+=[(x,y,h1) for x,y in q]+[(x,y,h1) for x,y in q0]; F+=[(b+k,b+n+k,b+n+(k+1)%n,b+(k+1)%n) for k in range(n)]; continue      # 얕은 바다는 해안선을 따라 얇은 띠로만
                V+=[(x,y,h1) for x,y in q]+[(x,y,h0) for x,y in q]; F+=[tuple(b+k for k in f) for f in tessellate_polygon([[Vector((x,y,0)) for x,y in q]])]; F+=[(b+k,b+n+k,b+n+(k+1)%n,b+(k+1)%n) for k in range(n)]
            me=bpy.data.meshes.new('ld'); me.from_pydata(V,[],F); me.update(); me.use_fake_user=True; return me
        _s['o7m']=(land(0,-.02,.15),land(.055,-.02,.016))
    for me,mm in zip(_s['o7m'],(T_('o7l','#5d7a35','#b59a5c',.9,.8,.95,0,.9,9,fine=5),M((.10,.62,.66),.4,0,.25))): o=ob('ld',me); o.data.materials.clear(); o.data.materials.append(mm); o.matrix_world=mt
    area((-6,-10,9),5,1150*k,(1,.96,.88),(0,0,.5)); area((6,-8,3),5,420*k,(.70,.86,1),(0,0,.5)); area((0,-1,12),5,520*k,(1,.92,.8),(0,1.5,2)); S.collection.objects[-1].visible_glossy=False
O7C=[[(244,15),(228,13.5),(210,13),(190,13),(170,13),(152,13.5),(136,14),(127,15.5)],[(127,15.5),(123.5,19.5),(122.6,23.5),(124.5,26.5),(128.5,29.2),(132.5,31.6),(136.5,33.0),(139.8,34.0),(143,35.8)],[(143,35.8),(152,38.3),(165,40.3),(180,41.6),(196,42.4),(212,42.8),(226,43.2),(232,43.8)],[(232,43.8),(233.6,40),(236,36),(239.4,32),(243.5,27),(247,22.5),(246.6,18.5),(244,15)]]
_o7={}
def o7_way(P,n=600):                                       # 길이를 고르게 나눈 길
    k=(len(P),P[0],P[-1])
    if k not in _o7:
        Q=np.array(P,float); D=np.r_[0,np.cumsum(np.hypot(*(np.diff(Q,axis=0)*[1,1.3]).T))]; u=np.linspace(0,D[-1],n); W_=np.c_[np.interp(u,D,Q[:,0]),np.interp(u,D,Q[:,1])]
        for _ in range(14): W_[1:-1]=(W_[:-2]+2*W_[1:-1]+W_[2:])/4
        _o7[k]=W_
    return _o7[k]
def o7_at(W_,u): x=max(0,min(1,u))*(len(W_)-1); i=min(len(W_)-2,int(x)); return tuple(W_[i]+(W_[i+1]-W_[i])*(x-i))
def o7_loop(): return o7_way([q for c in O7C for q in c[:-1]]+[O7C[0][0]],900)
def o7_ball(p,r,spin=0): jball(p,r,spin,0)
def o7_wind(P,t,m,r=.05,n=5,hd=.0):                        # 바람 : 흘러가는 화살표 줄
    W_=o7_way(P)
    for i in range(n):
        ph=(t*.32+i/n)%1; a,b=max(0,ph-.10),min(1,ph+.06)
        if b-a>.05: q=[o7p(*o7_at(W_,u),.42) for u in np.linspace(a,b,7)]; f=min(1,ph/.12,(1-ph)/.12); curve(q[:-1],r*max(.1,f),m); cyl(q[-2],q[-1],r*2.8*max(.1,f),m,.001)
def o7_flow(t,u0=0,u1=1,al=1.0,n=46,v=.055,r=.050):        # 해류 : 시계 방향으로 이어지는 흐름
    W_=o7_loop(); m=M((.55,.95,1),.4,0,2.2)
    for i in range(n):
        ph=(i/n+t*v)%1
        if u0<=ph<=u1: b=min(1,ph+.013); curve([o7p(*o7_at(W_,q),.07) for q in np.linspace(ph,b,4)],r,m)
    for i in range(8):
        ph=(i/8+t*v)%1
        if u0<=ph<=u1-.02: cyl(o7p(*o7_at(W_,ph),.09),o7p(*o7_at(W_,min(1,ph+.018)),.09),.19,M((1,.80,.10),.4,0,.9),.001)
def o7_pet(p,s,rot,c=(.55,.85,1)):                         # 페트병
    o=ob('pt',lathe([(.001,0),(.24,.01),(.25,.08),(.23,.30),(.25,.45),(.25,.72),(.11,.95),(.10,1.02),(.10,1.08)],clear((.86,.94,.97),.5,.12,c),24),p); o.scale=(s,)*3; o.rotation_euler=rot; q=ob('cp',lathe([(.001,0),(.125,0),(.125,.13),(.001,.13)],M(c,.4),20),(0,0,1.06),parent=o)
def o7_day(k=1.0): w8_sky(.15,k); w8_puffs('e',[((-9,46,6.0),(5,2,1.6)),((8,50,7.5),(6,2,2.0)),((1,56,5.2),(5,2,1.2))],420,w8_cm(),.35,1.1)
def ocean7(t):
    if t<s0(2)-.2:                                       # 태평양 지도 : 일본 앞바다에 띄운 공
        T1=.80; R_=.46; o7_map(t); J=(146,33.5); p0=o7p(*J,R_*.72); q=opening(t,(-2.35,-6,2.05),.0128,p0,T1,R_)
        if q: jball(q[0],q[1],q[2],0)
        else: h=abs(math.sin((t-T1)*6))*.30*math.exp(-3*(t-T1)); jball((p0[0],p0[1],p0[2]+h+.03*math.sin(t*3)),R_,0,0)
        for i in range(3):
            u=(t-T1-.16*i)/1.0
            if 0<u<1: curve([tuple(np.array(o7p(*J,.03))+np.array(((.4+1.1*u)*math.cos(a),(.4+1.1*u)*math.sin(a)*math.sin(O7T),(.4+1.1*u)*math.sin(a)*math.cos(O7T)))) for a in np.linspace(0,6.2832,44)[:-1]],.03*(1-u)+.003,M((.7,.97,1),.4,0,1.6),True)
        k_=pop(t,1.0)
        if k_: tag('일본',(-3.35,-2.4,2.30),84,'#ffffff',min(1,k_),max(.05,k_))
        W_=o7_way(O7C[2]); g=ease(t,1.75,3.0)
        for i in range(22):
            u=.10+.90*i/21
            if u<=.10+.92*g: x=o7p(*o7_at(W_,u),.12); ball((x[0],x[1],x[2]-.35+.75*math.sin(u*3.14)),.075,M((1,.80,.08),.4,0,1.6))
        k_=pop(t,2.75)
        if k_: tag('북아메리카',(3.15,-2.4,2.45),84,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,s0(1)+1.15)
        if k_: tag('누가 옮겼지?',(0,-2.4,-.55),124,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.5+1.0*u,-17.2,.6),(0,0,.1),52,1.2)
    elif t<s0(3)-.3:                                     # 바람이 수면을 민다
        a=s0(2); w=t-a+.2; o7_day(); zs,zb=.35,-3.9; wv=sea(zs,zb,t,amp=1.5); v=ease(t,a+.9,a+2.6); x=-3.0+.95*max(0,w-1.0)*v; x=min(x,2.9); z=float(wv(np.array(x),np.array(-.9)))+.28; jball((x,-.9,z),.66,.10*math.sin(t*2.2)+x*.25,0); m=M('#ffffff',.5,0,1.5); g=ease(t,a+.05,a+.6); rg=random.Random(6)
        for i in range(15):                                # 바람 줄기
            y,zz=rg.uniform(-1,2.5),rg.uniform(1.0,4.3); ph=(t*(.42+.12*rg.random())+rg.random())%1; X=-8+16*ph; Q=[(X+1.9*s_,y,zz+.13*math.sin((X+1.9*s_)*1.3+i)) for s_ in np.linspace(0,1,12)]; curve(Q,.026*g+.001,m)
        g2=ease(t,a+3.7,a+4.5)
        if g2>.03:
            for i in range(3):
                for j in range(4): X=((-6+3.2*j+1.5*(i%2)+t*(1.7-.45*i)+7)%13)-6.8; L_=(1.35-.35*i)*g2; arrow((X,-2.0,-.30-.72*i),(X+L_,-2.0,-.30-.72*i),M((.35,.90,1),.4,0,round(1.6-.4*i,1)),.085)
        k_=pop(t,a+.35)
        if k_: tag('바람',(0,-2.4,3.75),124,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,a+4.55)
        if k_: tag('해류',(0,-3.2,-2.50),130,'#8fe0ff',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/6),-17.2,.75),(0,0,.15),52,.9)
    elif t<s0(4)-.3:                                     # 무역풍과 편서풍
        a=s0(3); w=t-a+.3; o7_map(t); WH=M('#ffffff',.4,0,1.6); YL=M((1,.80,.10),.4,0,1.3); W0=o7_way([(104,0),(268,0)],60)
        for i in range(30): ball(o7p(106+5.6*i,0,.10),.035,M('#ff8a5c',.4,0,1.5))
        tag('적도',o7p(253,-4.2,.3),58,'#ffb08a',1)
        if t>a+.05: [o7_wind([(238,y),(190,y-1),(136,y+1)],t+.17*i,YL,.075) for i,y in enumerate((9,16,23))]
        if t>a+2.25: [o7_wind([(146,y),(190,y+2),(228,y+1)],t+.21*i,WH,.075) for i,y in enumerate((36,42,48))]
        k_=pop(t,a+1.0)
        if k_: tag('무역풍',o7p(185,-9,.3),104,'#ffd60a',min(1,k_),max(.05,k_))
        k_=pop(t,a+2.75)
        if k_: tag('편서풍',(0,-2.4,3.45),104,'#ffffff',min(1,k_),max(.05,k_))
        o7_ball(o7p(149,30.5,.33),.40); cam((-.3+.6*sm(w/5),-17.2,.6),(0,0,.1),52,1.2)
    elif t<s0(5)-.3:                                     # 육지에 막혀 방향이 바뀌고, 시계 방향으로 돈다
        a=s0(4); w=t-a+.3; o7_map(t); g=ease(t,a-.1,a+3.6); o7_flow(t,0,g)
        for (lo,la),T0 in(((124.5,20),a+1.1),((235.5,41),a+2.3)):
            u=(t-T0)/.8
            if 0<u<1: c=np.array(o7p(lo,la,.12)); curve([tuple(c+np.array(((.3+.8*u)*math.cos(b),0,(.3+.8*u)*math.sin(b)))) for b in np.linspace(0,6.2832,40)[:-1]],.05*(1-u)+.004,M((1,.35,.15),.4,0,3),True)
        k_=pop(t,a+1.15); al=1-ease(t,a+2.75,a+2.9)
        if k_ and al>0: tag('육지를 만나면 꺾여!',(.45,-2.4,.10),78,'#ffb08a',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+4.35)
        if k_:
            tag('시계 방향',(.45,-2.4,.62),108,'#ffd60a',min(1,k_),max(.05,k_))
        o7_ball(o7p(149,30.5,.33),.40); cam((-.3+.6*sm(w/6.5),-17.2,.6),(0,0,.1),52,1.2)
    elif t<s0(6)-.3:                                     # 해류를 타고 태평양을 건넌다
        a=s0(5); w=t-a+.3; o7_map(t); o7_flow(t); W_=o7_way(O7C[2]); u=sm((t-a-.05)/2.0)*.97; q=o7p(*o7_at(W_,u),.33); f=lambda s:o7p(*o7_at(W_,s),.12); u_=max(.012,u)
        if u>.03: curve([f(s) for s in np.linspace(0,u,30)],.10,M((1,.20,.02),.4,0,.9))
        jball((q[0],q[1]-.05,q[2]+.03*math.sin(t*5)),.46,u*9,0); k_=pop(t,a+1.95)
        if k_: tag('건넜다!',(1.2,-2.4,3.55),124,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/3),-17.2,.6),(0,0,.1),52,1.2)
    else:                                                # 예고 : 한곳에 모이는 바다 쓰레기
        u=t-s0(6)+.3; o7_day(.9); zs,zb=.35,-3.9; wv=sea(zs,zb,t,amp=1.5); g=ease(u,.0,2.2); rg=random.Random(3); CC_=((.55,.85,1),(1,.45,.35),(.45,.85,.45),(1,.82,.30))
        for i in range(17):
            x1=rg.uniform(-2.5,2.5); y=rg.uniform(-1.9,2.4); x=x1+(1-g)*(7 if i%2 else -7)*rg.uniform(.7,1.3); z=float(wv(np.array(x),np.array(y)))
            if i%4==3: ob('bg',lathe([(.001,-.25),(.28,-.16),(.34,.10),(.20,.30),(.10,.36),(.24,.55)],clear((.96,.97,1),.55,.30,(.95,.97,1)),26),(x,y,z)).rotation_euler=(.4*math.sin(t+i),.5,i)
            else: o7_pet((x,y,z+.05),1.55,(1.45+.12*math.sin(t*1.7+i),.10*math.cos(t*1.3+i),i*1.7),CC_[i%4])
        x=0; jball((-3.3+1.2*g,-1.9,float(wv(np.array(-2.1),np.array(-1.9)))+.30),.62,.1*math.sin(t*2),0); k_=pop(u,1.75)
        if k_: tag('왜 모일까?',(0,-2.4,3.35),128,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/3),-16.4,5.2),(0,0,.10),52,.9)
SC['ocean7']=dict(f=ocean7)
# ================= 유전 9 분리의 법칙 : 완두가 자라는 아침 온실 =================
PY,PG=(.88,.60,.016),(.085,.40,.022)
def g9_house(t,zf=-3.1,k=1.0):                             # 유리온실, 완두 덩굴, 나무 탁자
    nolink((.10,.13,.085))
    def f(A,L):
        r=ramp(A,L,zfac(A,L,-8,14),((0,(.10*k,.20*k,.07*k)),(.42,(.42*k,.55*k,.24*k)),(.75,(.80*k,.80*k,.50*k)),(1,(.55*k,.72*k,.78*k)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.36; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,34,-30),(60,34,-30),(60,34,50),(-60,34,50)],emi(('g9s',k),f)); F=M('#e8e6da',.5)
    for x in np.linspace(-13.5,13.5,10): cyl((x,17,-6),(x,17,10.5),.16,F,n=10); cyl((x,17,10.5),(x*.4,17,16),.16,F,n=10)
    for z in(1.5,6.0,10.5): cyl((-20,17,z),(20,17,z),.13,F,n=10)
    if 'g9v' not in _s:
        rg=np.random.default_rng(3); P=[];D=[];S__=[];C=[]
        for i in range(15):
            x=-10.5+1.5*i+rg.uniform(-.3,.3); y=rg.uniform(7,11); h=rg.uniform(7,11.5); q=[(x+.45*math.sin(z*1.1+i),y+.3*math.cos(z*.9+i),zf-1+z) for z in np.linspace(0,h,26)]; C.append(q)
            for p in q:
                for _ in range(9): P.append(np.array(p)+rg.normal(size=3)*.42); D.append(rg.normal(size=3)+[0,-.4,.1]); S__.append(rg.uniform(.55,1.15))
        _s['g9v']=(P,D,S__,C)
    P,D,S__,C=_s['g9v']; leaves(P,D,S__,T_('g9l','#2f7a22','#7fbf45',2,.45,.7,0,.2)); [curve(q,.05,M('#5a9a35',.6)) for q in C]; rg=random.Random(5)
    for i in range(26): q=C[i%15][5+(i*7)%19]; [ball((q[0]+.4*math.cos(b)+rg.uniform(-.2,.2),q[1]-.7,q[2]+.13*math.sin(b)),.20,M('#f3e8ff',.6,0,.15),(1,.5,1)) for b in(0,2.1,4.2)]
    box((26,5.4,.6),(0,1.0,zf-.3),T_('g9t','#8a5e34','#c89a62',1.5,.4,.65,0,.25,8,None,(.35,3,3)),.07)
    for i in range(7): box((3.6,.35,9),(-11+3.7*i,-1.75,zf-5.1),T_('g9t2','#6a4424','#a87a48',1.5,.5,.75,0,.25,8,None,(3,3,.35)),.06)
    area((-6,-9,8),5,560*k,(1,.96,.86),(0,0,-.5)); area((6,-7,4),4,230*k,(.86,1,.80),(0,0,-.5)); area((3,6,10),4,420*k,(1,.90,.62),(0,0,-2)); S.collection.objects[-1].visible_glossy=False
def g9_mat(g): 
    g=round(g*20)/20; c=tuple(round(lerp(a,b,g),3) for a,b in zip(PY,PG)); m=mat('pea%.2f'%g,c,.34,0,c,.10); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value=.35; return m
def g9_pea(p,r,g=0,wr=0,rot=0):                            # 완두씨 (g 0 노랑 1 초록, wr 주름)
    if wr:
        import bmesh
        if 'g9w' not in _s:
            bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1); V=np.array([v.co for v in bm.verts]); F=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); rg=np.random.default_rng(2); q=V.copy()
            for f_,a_ in((2.2,.22),(4.3,.10)): q=q+a_*np.sin(f_*q[:,[1,2,0]]+rg.uniform(0,6,3))
            d=np.zeros(len(V))
            for f_,a_ in((5.0,.055),(8.5,.028)):
                n=rg.normal(size=(3,3)); n/=np.linalg.norm(n,axis=1)[:,None]; d-=a_*np.maximum(0,1-abs(sum(np.sin(f_*(q@n[i])+i*1.7) for i in range(3)))/.75)**1.5
            _s['g9w']=(V*(1+d)[:,None],F)
        V,F=_s['g9w']; me=bpy.data.meshes.new('wp'); me.from_pydata((V*r).tolist(),[],F); me.shade_smooth(); me.materials.append(g9_mat(g)); o=ob('wp',me,p)
    else: o=ob('pe',sph(r,g9_mat(g)),p)
    ball((p[0]+.30*r,p[1]-.80*r,p[2]-.52*r),r*.11,M('#4a3a18',.7),(1.5,.6,.8)); return o
def g9_film(c,o_,k):                                       # 번쩍임 없이 속이 잘 보이는 막
    def f(A,L):
        e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=.8; lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.40; mx=A('ShaderNodeMixShader'); L(_mapr(A,L,lw.outputs['Facing'],.10,.95,o_,k),mx.inputs[0]); L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    return emi(('g9f',c,round(o_,2),round(k,2)),f)
def g9_glass(p,r,c=PY,k=1.0,o_=.10):                       # 속이 보이는 완두 · 세포
    o=ob('gp',sph(r,g9_film(c,o_,.85*k)),p); o.visible_shadow=False; return o
def g9_gene(p,r,g,t=0,j=0,al=1):                           # 유전자 : 노랑 Y, 초록 y. j : PARKTICLE 이 맡은 y
    c=PG if g else PY
    if not j:
        if g: c=(.06,.52,.05)
        ball(p,r,mat('gy' if g else 'gY',c,.22,0,c,.38 if g else .55)); text('y' if g else 'Y',r*1.35,(p[0],p[1]-r*.98,p[2]+(.10*r if g else 0)),M('#ffffff',.5,0,1.3),r*.05); return
    u=round(j*20)/20; q_=tuple(round(lerp(a,b,u),3) for a,b in zip((.95,.155,.012),(.06,.52,.05))); e=bpy.data.objects.new('jg',None); S.collection.objects.link(e); e.location=p; ob('jb',sph(r,mat('gj%.2f'%u,q_,.22,0,q_,.38)),parent=e); q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.004*math.cos(a),r*1.004*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*lerp(.034,.075,u),M((1,round(lerp(.62,.16,u),2),round(lerp(.25,.01,u),2)),.4,0,round(lerp(4.6,1.1,u),1)),True,q); f0=onball(r); pk=1-sm(max(0,min(1,(u-.20)/.40))); yk=sm(max(0,min(1,(u-.40)/.45)))
    if pk>.06: engrave(e,r*1.05,lambda a,b:f0(a*pk,b*pk))
    if yk>.06: text('y',r*1.35*yk,(p[0],p[1]-r*.98,p[2]+.10*r*yk),M('#ffffff',.5,0,1.3),r*.05)
def g9_chr(x,z,h,g,t,s=1.0,y=0,j=1):                       # 염색체 한 가닥과 그 위의 유전자
    c=M((.20,.07,.62) if g else (.50,.09,.55),.35,0,.12); w=.05*math.sin(t*2+x); P=[(x+w*math.sin(u*3),y,z-h/2+h*u) for u in np.linspace(0,1,14)]; curve(P,.20*s,c); ball(P[0],.20*s,c); ball(P[-1],.20*s,c); g9_gene((x,y-.12*s,z+h*.16),.44*s,g,t,j if g else 0)
def g9_pod(x,z,t,G,op=1.0,r=.50):                          # 벌어진 꼬투리와 씨
    n=len(G); L_=n*r*.98+.55; m=T_('g9p','#3f8a2a','#8fcf55',2.4,.4,.6,0,.25)
    for sd in(1,-1):
        V=[];F=[]; K=26;Q=9
        for i in range(K):
            u=i/(K-1)*2-1; w=(1-abs(u)**2.6)**.6 if abs(u)<1 else 0
            for j_ in range(Q): a=j_/(Q-1)*1.75; V.append((x+u*L_,.10+.70*w*math.cos(a)*.75,z+sd*(.86*w*math.sin(a)*(.55+.45*op))-.02))
        F=[(i*Q+j_,i*Q+j_+1,(i+1)*Q+j_+1,(i+1)*Q+j_) for i in range(K-1) for j_ in range(Q-1)]; me=bpy.data.meshes.new('pd'); me.from_pydata(V,[],F); me.shade_smooth(); ob('pd',me,m=m)
    curve([(x-L_,.1,z),(x-L_-.35,.1,z+.12),(x-L_-.60,.1,z+.42)],.09,m); [g9_pea((x+(i-(n-1)/2)*r*1.93,-.10,z),r*op,g) for i,g in enumerate(G)]
def gene9(t):
    zf=-3.1
    if t<s0(2)-.2:                                       # 노란 부모, 초록 자손
        T1=.80; R_=.52; g9_house(t,zf); a1=s0(1)-.05; hd=ease(t,a1+.6,a1+1.2); PL,PR=(-1.55,0,1.15),(1.55,0,1.15); b=.05*math.sin(t*2.2)
        for i,p in enumerate((PL,PR)):
            p=(p[0],p[1],p[2]+b*(1 if i else -1))
            if i==0 and hd>.02: g9_glass(p,1.08,PY,1,lerp(.75,.16,hd))
            else: g9_pea(p,1.08,0)
        text('×',1.0,(0,-.4,1.15),M('#ffffff',.5,0,1.0),.06); op=pop(t,1.30)
        if op>.05: g9_pod(.35,-1.75,t,(0,0,1,0),min(1,op),.60)
        p0=(-3.55,-1.0,zf+R_); q=opening(t,(-2.35,-6,2.05),.0128,p0,T1,R_)
        if q: jball(q[0],q[1],q[2],0)
        else:
            h=abs(math.sin((t-T1)*6))*.30*math.exp(-3*(t-T1)); u=ease(t,a1,a1+.9); v=ease(t,a1+.1,a1+.95); g9_gene((lerp(p0[0],PL[0],v),lerp(p0[1],-.35,v),lerp(p0[2]+h,PL[2]-b,v)+1.0*math.sin(v*math.pi)),lerp(R_,.50,v),1,t,max(.001,u))
        k_=pop(t,.95)
        if k_: tag('부모',(0,-2.4,2.75),84,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,1.55)
        if k_: tag('자손',(3.35,-2.4,-1.70),84,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,a1+1.05)
        if k_: tag('여기 숨었나?',(0,-2.4,-.42),104,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.5+1.0*u,-17.2,.45),(0,0,-.15),52,.7)
    elif t<s0(4)-.3:                                     # 유전자 한 쌍, 우성과 숨은 유전자
        a=s0(2); b=s0(3); w=t-a+.2; g9_house(t,zf,.92); c=(0,.4,.95); o=ease(t,b+1.35,b+1.75)*(1-ease(t,b+3.35,b+3.8)); r=2.35*(1+.0*w)
        if o>.97: g9_pea(c,r,0)
        else: g9_glass(c,r,PY,1,lerp(.10,.92,o)); g9_chr(-.85,.95,3.0,0,t,1.12,-.3); g9_chr(.85,.95,3.0,1,t,1.12,-.3)
        if t<b-.1:
            k_=pop(t,a+.9); al=1-ease(t,a+1.95,a+2.1)
            if k_ and al>0: tag('유전자 한 쌍',(0,-2.8,4.0),104,'#ffd60a',min(1,k_)*al,max(.05,k_))
            k_=pop(t,a+2.2)
            if k_: tag('Y 노란색',(-2.45,-2.8,-1.72),88,'#ffd60a',min(1,k_),max(.05,k_))
            k_=pop(t,a+3.45)
            if k_: tag('y 초록색',(2.45,-2.8,-1.72),88,'#8ff06a',min(1,k_),max(.05,k_))
        k_=pop(t,b+1.55); al=1-ease(t,b+3.2,b+3.35)
        if k_ and al>0: tag('우성 : 노란색',(0,-2.8,4.0),112,'#ffd60a',min(1,k_)*al,max(.05,k_))
        k_=pop(t,b+3.7)
        if k_: tag('숨은 유전자',(0,-2.8,4.0),112,'#8ff06a',min(1,k_),max(.05,k_)); LEAD.append(((.95,-2.4,3.55),(1.0,-1.0,1.95),'#8ff06a',min(1,k_)))
        cam((-.4+.8*sm(w/10),-17.2,.5),(0,0,.0),52,.28)
    elif t<s0(5)-.3:                                     # 생식세포로 하나씩 나뉜다
        a=s0(4); w=t-a+.3; g9_house(t,zf,.80); u=ease(t,a+1.0,a+2.4); d=lerp(.80,2.30,u); r=lerp(2.25,1.62,u); z=1.05; V=[]
        CB=(.16,.60,.95)
        if u<.02: g9_glass((0,.4,z),r,CB,1,.10)
        elif u<.98:                                       # 하나였던 세포가 잘록해지며 둘로
            for i in range(40):
                q=i/39*2-1; X=q*(d*u*1.0+r); e_=lambda x0:max(0,1-((X-x0)/r)**2)**.5*r; h=max(e_(-d*u),e_(d*u)); V+=[(X,.4+h*math.cos(b),z+h*math.sin(b)) for b in np.linspace(0,6.2832,33)[:-1]]
            me=bpy.data.meshes.new('sp'); me.from_pydata(V,[],[(i*32+j,i*32+(j+1)%32,(i+1)*32+(j+1)%32,(i+1)*32+j) for i in range(39) for j in range(32)]); me.shade_smooth(); ob('sp',me,m=g9_film(CB,.10,.85)).visible_shadow=False
        else: [g9_glass((s_*d,.4,z),r,CB,1,.10) for s_ in(-1,1)]
        g9_chr(-d,z,2.1,0,t,.95,-.3); g9_chr(d,z,2.1,1,t,.95,-.3)
        k_=pop(t,a+2.2)
        if k_: [tag('생식세포',(s_*2.30,-2.4,-1.15),84,'#9fe6ff',min(1,k_),max(.05,k_)) for s_ in(-1,1)]
        k_=pop(t,a+3.0)
        if k_: tag('분리의 법칙',(0,-2.8,3.95),124,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/5),-17.2,.5),(0,0,.0),52,.28)
    elif t<s0(6)-.3:                                     # y 끼리 만나면 초록, 많이 세면 약 3 : 1
        a=s0(5); w=t-a+.3; g9_house(t,zf,.88); b=a+3.05
        if t<b:
            v=ease(t,a+.35,a+1.3); d=lerp(2.45,.62,v); z=1.05; g=ease(t,a+1.45,a+1.95)
            if g<.05: [g9_glass((s_*lerp(2.45,.45,v),.4,z),lerp(1.50,1.85,v),(.16,.60,.95),1,.10) for s_ in(-1,1)]
            elif g<.97: g9_glass((0,.4,z),2.15,PG,1,lerp(.12,.85,g))
            else: g9_pea((0,.4,z),2.15,1)
            if g<.97: [g9_chr(s_*d,z,2.0,1,t,.92,-.3,1 if s_>0 else 0) for s_ in(-1,1)]
            k_=pop(t,a+1.85)
            if k_: tag('초록 완두!',(0,-2.8,3.95),124,'#8ff06a',min(1,k_),max(.05,k_))
        else:
            n=0; rg=random.Random(11); GR=[1]*9+[0]*27; rg.shuffle(GR); box((8.0,.5,5.5),(0,1.35,.80),T_('g9t','#8a5e34','#c89a62',1.5,.4,.65,0,.25),.12)
            [box(s_,p,T_('g9t2','#6a4424','#a87a48',1.5,.5,.75,0,.25),.08) for s_,p in(((8.3,1.3,.24),(0,.75,3.62)),((8.3,1.3,.24),(0,.75,-2.02)),((.24,1.3,5.8),(-4.1,.75,.8)),((.24,1.3,5.8),(4.1,.75,.8)))]; J=GR.index(1)
            for i,g in enumerate(GR):
                k_=pop(t,b+.05+.028*i)
                if k_>.05: x,z=-3.30+(i%8)*.943 if i<32 else -1.41+(i-32)*.943,2.98-(i//8)*1.08; g9_pea((x,.55,z),.43*min(1.1,k_),g)
            lit=ease(t,b+1.0,b+1.3)
            k_=pop(t,b+2.45)
            if k_: tag('노란색 : 초록색',(0,-2.8,4.60),76,'#ffffff',min(1,k_),max(.05,k_))
            k_=pop(t,b+2.65)
            if k_: tag('약 3 : 1',(0,-2.8,-2.45),124,'#ffd60a',min(1,k_),max(.05,k_))
            R_=.42; X=roll(-6,-3.45,t,b+.3,b+1.5,R_); jball((X[0],-1.2,zf+R_),R_,X[1],0)
        cam((-.35+.7*sm(w/7.2),-17.2,.5),(0,0,.0),52,.28 if t<b else .7)
    else:                                                # 예고 : 색과 모양이 함께
        u=t-s0(6)+.3; g9_house(t,zf); b=.05*math.sin(t*2)
        g9_pea((-1.95,0,.95+b),1.35,0); g9_pea((1.95,0,.95-b),1.35,1,1); X=roll(-6.4,-.0,u,.05,1.5,.55); jball((X[0],-1.9,zf+.55),.55,X[1],0)
        for s_,x,T0 in(('둥글다',-1.95,1.0),('주름지다',1.95,1.25)):
            k_=pop(u,T0)
            if k_: tag(s_,(x,-2.4,-.95),88,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(u,2.35)
        if k_: tag('함께 유전되면?',(0,-2.4,3.75),108,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/3.6),-17.2,.45),(0,0,.0),52,.7)
SC['gene9']=dict(f=gene9)
# ================= 자극 8 무조건반사 : 저녁 부엌 → 몸속 신경의 길 =================
def n8_hand(x,z,y=-.5,cur=0,s=1.0):                        # 옆에서 본 오른손 (손끝이 -x 쪽). cur 0 짚음 → 1 움찔 오므림. (x,y,z) 는 집게손가락 끝
    K=24.0*s; X,J=hu_pose({'upperarm01.R':(-.3,0,-1),'lowerarm01.R':(-1,-.02,-.05-.10*cur)},{'R':((-1,-.10,-.10+.30*cur),(-.10,-.42,1))},{'R':((.10+.55*cur,.16+.60*cur,.24+.62*cur,.34+.62*cur),.10+.30*cur)}); q=J('finger2-3.R',1)*K; o=np.array([x,y,z])-q; hu_mesh(X,hu_skin(),o,K,hu_part(),1)
    w=J('wrist.R')*K+o; e=J('lowerarm01.R')*K+o; d=_unit(e-w); a=w+d*.62; n1=_unit(np.cross(d,(0,1,0))); n2=np.cross(d,n1); rg=np.random.default_rng(6); ph=rg.uniform(0,6,(3,4)); V=[]; Q=56; L_=np.r_[np.linspace(0,.5,9),np.linspace(.6,9,70)]
    for l in L_:                                           # 소매 : 접힌 단과 비스듬한 주름
        r=.64+.045*l+(.045 if l<.42 else 0)+(.02 if .36<l<.44 else 0)
        for b in np.linspace(0,6.2832,Q+1)[:-1]:
            f=0 if l<.45 else min(1,(l-.45)/.5)*(.040*math.sin(2.6*l+2*math.cos(b+ph[0,0])+ph[0,1])+.026*math.sin(4.3*l-3*b+ph[1,1])+.016*math.sin(7*l+2*b+ph[2,2])); g=r*(1+f); V.append(a+d*l+n1*g*math.cos(b)*1.0+n2*g*math.sin(b)*.92)
    F=[(i*Q+j,i*Q+(j+1)%Q,(i+1)*Q+(j+1)%Q,(i+1)*Q+j) for i in range(len(L_)-1) for j in range(Q)]; n=len(V)
    for b in np.linspace(0,6.2832,Q+1)[:-1]: V.append(a+d*.5+n1*.52*math.cos(b)+n2*.48*math.sin(b))
    F+=[(j,n+j,n+(j+1)%Q,(j+1)%Q) for j in range(Q)]; me=bpy.data.meshes.new('sl'); me.from_pydata([tuple(v) for v in V],[],F); me.shade_smooth(); ob('sl',me,m=T_('n8sl','#1f4b85','#386fae',9,.78,.95,0,.30,6))
def n8_kitchen(t,zf=-3.0,k=1.0):
    nolink((.03,.02,.015)); box((30,.4,30),(0,6.5,6),M('#c9b89c',.8),.02); rg=random.Random(4)
    for j in range(9):
        for i in range(17): box((1.62,.14,1.12),(-13.9+i*1.72+(j%2)*.86,6.25,zf+.9+j*1.20),T_('n8b%d'%rg.randrange(3),*(('#2d6a72','#3f8a90'),('#357a80','#4b9a9c'),('#2a5f6a','#3a7f88'))[rg.randrange(3)],2,.10,.25,0,.05),.05)
    box((28,5.6,.55),(0,2.4,zf-.27),T_('n8c','#3a3d42','#6a6e74',3.0,.12,.30,.1,.05),.06); [box((4.0,.35,8.5),(-12.4+4.14*i,-.1,zf-4.8),T_('n8w','#5a3218','#8a5630',1.4,.4,.65,0,.2,8,None,(3,3,.4)),.08) for i in range(7)]; [cyl((-12.4+4.14*i-1.0,-.42,zf-1.5),(-12.4+4.14*i+1.0,-.42,zf-1.5),.07,BRASS) for i in range(7)]
    curve([(-9,5.9,5.0),(9,5.9,5.0)],.07,STEEL)
    for i,(x,r) in enumerate(((-4.2,.8),(-1.9,.62),(3.0,.75),(5.0,.6))): cyl((x,5.7,5.0),(x,5.7,3.9),.05,STEEL); ball((x,5.6,3.9-r*.8),r,M('#c8743a',.25,1) if i%2 else STEEL,(1,.35,1))
    area((-6,-9,8),5,700*k,(1,.90,.76),(0,0,-.5)); area((6,-7,5),4,380*k,(.78,.88,1),(0,0,-.5)); area((0,3,9),4,420*k,(1,.76,.48),(0,3,-2))
def n8_pot(x,z,t,s=1.0,hot=1.0):                           # 뜨거운 냄비
    m=T_('n8p','#8f1d16','#c23a26',2,.15,.28,.2,.03); ob('po',lathe([(.001,.02),(1.35*s,.02),(1.55*s,.16*s),(1.60*s,1.75*s),(1.68*s,1.82*s)],m,60),(x,.4,z)); ob('ld',lathe([(1.66*s,1.82*s),(1.60*s,1.98*s),(.9*s,2.28*s),(.001,2.38*s)],m,60),(x,.4,z)); ball((x,.4,z+2.56*s),.22*s,M('#20242a',.4)); curve([(x+1.62*s*math.cos(a),.4+1.62*s*math.sin(a),z+.10*s) for a in np.linspace(0,6.2832,60)[:-1]],.05*s,M((1,.22,.04),.4,0,3*hot),True)
    for i in range(16): a=i*.3927; [ball((x+1.35*s*math.cos(a),.4+1.35*s*math.sin(a),z-.10*s),.10*s,M((.08,.35,1),.4,0,4),(.7,.7,1.8))]
    def st_(A,L):
        uv=A('ShaderNodeUVMap'); mp=A('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.1,1); mp.inputs['Location'].default_value=(0,-t*.55,t*.12); L(uv.outputs[0],mp.inputs[0]); n=_nz(A,L,mp.outputs[0],2.0,5,.6); s_=A('ShaderNodeSeparateXYZ'); L(uv.outputs[0],s_.inputs[0]); r1=ramp(A,L,n,((.46,(0,0,0)),(.72,(1,1,1)))); r2=ramp(A,L,s_.outputs[0],((0,(0,0,0)),(.5,(1,1,1)),(1,(0,0,0)))); r3=ramp(A,L,s_.outputs[1],((0,(1,1,1)),(1,(0,0,0)))); q=A('ShaderNodeMath'); q.operation='MULTIPLY'; L(r1.outputs[0],q.inputs[0]); L(r2.outputs[0],q.inputs[1]); p=A('ShaderNodeMath'); p.operation='MULTIPLY'; L(q.outputs[0],p.inputs[0]); L(r3.outputs[0],p.inputs[1]); g=A('ShaderNodeMath'); g.operation='MULTIPLY'; g.inputs[1].default_value=.42; L(p.outputs[0],g.inputs[0]); e=A('ShaderNodeEmission'); mx=A('ShaderNodeMixShader'); L(g.outputs[0],mx.inputs[0]); L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    quad([(x-1.7*s,.2,z+2.2*s),(x+1.7*s,.2,z+2.2*s),(x+2.1*s,.2,z+5.6*s),(x-2.1*s,.2,z+5.6*s)],emi('n8st',st_))
def n8_sig(p,r,t,u=1):                                     # PARKTICLE 의 역할 : 신경을 달리는 전기 신호. u 0 공 → 1 찌릿한 불꽃
    w=sm(u); k=round(w*10)/10
    if k<.05: jball(p,r,0,0); return
    halo((p[0],p[1]+.05,p[2]),r*2.6,(1,.62,.12),round(.20*k,2),'n8h')
    def f(A,L):
        lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.45; c=ramp(A,L,lw.outputs['Facing'],((0,tuple(lerp(a,b,k) for a,b in zip((.95,.20,.02),(.95,.16,.005)))),(.55,tuple(lerp(a,b,k) for a,b in zip((.95,.155,.012),(1,.20,.008)))),(1,tuple(lerp(a,b,k) for a,b in zip((.80,.10,.01),(1,.62,.10)))))); e=A('ShaderNodeEmission'); L(c.outputs[0],e.inputs[0]); e.inputs[1].default_value=lerp(.8,.85,k); return e.outputs[0]
    e=bpy.data.objects.new('sg',None); S.collection.objects.link(e); e.location=p; ob('sg',sph(r*.86,emi(('n8s',k),f)),parent=e); engrave(e,r*1.0,onball(r*.88),1); rg=random.Random(int(t*12)); m=M((1,.86,.30),.3,0,5)
    for i in range(7):                                       # 사방으로 튀는 번개 줄기 (1초에 12번 모양이 바뀐다)
        a=i*2*math.pi/7+rg.uniform(-.25,.25); l=r*rg.uniform(1.55,2.15)*w; P=[]
        for q in range(5): v=q/4; d=r*.80+(l-r*.80)*v; o=(rg.uniform(-.20,.20)*r if 0<q<4 else 0); P.append((d*math.cos(a)-o*math.sin(a),-.05,d*math.sin(a)+o*math.cos(a)))
        if l>r*.95:
            for b,c in zip(P,P[1:]): cyl(b,c,r*.055,m,n=8).parent=e
N8K=15.2; N8X=2.20; N8Z=4.35-15.2                          # 키, 몸 가운데 x, 발바닥 높이
N8ARM=[0,0]                                                # 냄비에서 떼는 정도, 컵을 들어 올리는 정도
N8OL=(6.113,2.506,2.342,3.861)                             # 처음 대본에 맞춘 길이 (빠르기 환산용)
def n8_arm(o=(0,0),s=1.0,grip=0):                          # 오른팔 자세와 신경이 지나는 점들
    a,c=(round(v*40)/40 for v in N8ARM); k=('n8a',a,c,grip)
    if k not in _s:
        up=_unit((lerp(lerp(-.62,-.62,a),-.66,c),-.12,lerp(lerp(-.80,-.80,a),-.72,c))); fo=_unit((lerp(lerp(-1,-.72,a),-.98,c),lerp(-.20,-.30,a),lerp(lerp(-.10,.72,a),.16,c))); hd=(lerp(-1,-.86,a),-.14,lerp(-.34,.42,a)) if not grip else (-1,-.16,-.02)
        X,J=hu_pose({'upperarm01.R':up,'lowerarm01.R':fo,'upperarm01.L':(.20,0,-1),'lowerarm01.L':(.06,-.16,-1),'upperleg01.R':(-.07,0,-1),'upperleg01.L':(.07,0,-1)},{'R':(hd,(lerp(-.25,.30,a),-.35,1) if not grip else (-.1,-1,.15)),'L':((0,-.12,-1),(1,-.35,0))},{'R':((.95,1.0,1.05,1.05),.75) if grip else ((.18+.25*a,.22+.28*a,.28+.3*a,.34+.3*a),.15+.2*a),'L':((.30,.34,.38,.42),.25)})
        Y=lambda p,d=0:np.array([p[0]*N8K+N8X,p[1]*N8K-d,p[2]*N8K+N8Z]); ft=Y(J('finger2-3.R',.6),.10); w=Y(J('wrist.R'),.28); e=Y(J('lowerarm01.R'),.45); sh=Y(J('upperarm01.R'),.55); cz=Y((0,0,.795))[2]; cx=N8X; kn=Y(J('finger2-1.R'),.2)
        n_=lambda p,q:np.array([-(q-p)[2],0,(q-p)[0]])/max(1e-6,math.hypot(*(q-p)[[0,2]]))*-.17
        C=lambda z,x=0:np.array([cx+x,-.95,z]); u1=n_(sh,e); u2=n_(e,w); SN=[ft,kn,w-u2*.6,e-u2*.6,sh-u1*.6,C(cz-.28)]; MO=[C(cz+.14),sh+u1*1.1,e+u1*.9,e+(w-e)*.45+u2*1.2]
        T_0=Y((0,0,.945))[2]; _s[k]=(X,SN,[C(cz-.28),C(cz+.9),C(T_0-.55),C(T_0+.10)],[C(T_0+.10),C(T_0-.55),C(cz+.9),C(cz+.14)],MO,Y(J('finger2-1.R')),ft)
    return _s[k]
def n8_path(P):                                            # 부드러운 길 80점
    Q=np.array(P,float); D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; v=np.linspace(0,D[-1],80); W_=np.stack([np.interp(v,D,Q[:,i]) for i in range(3)],1)
    for _ in range(40): W_[1:-1]=(W_[:-2]+2*W_[1:-1]+W_[2:])/4
    return W_
def n8_at(W_,u,o=(0,0),s=1.0,dy=0):
    x=max(0,min(1,u))*79; i=min(78,int(x)); q=W_[i]+(W_[i+1]-W_[i])*(x-i); return (o[0]+s*q[0],s*q[1]-dy,o[1]+s*q[2])
def n8_len(W_): return float(np.linalg.norm(np.diff(W_,axis=0),axis=1).sum())
def n8_ways(grip=0): X,SN,UP,DN,MO,kn,ft=n8_arm(grip=grip); return [n8_path(P) for P in(SN,UP,DN,MO)]
def n8_dark(t):
    nolink((.004,.006,.016)); atombg(t*.6,k=.75)
def n8_body(t,o=(0,0),s=1.0,brain=.25,cord=.25,hs=.12,hm=.12,grip=0):        # 비치는 몸, 뇌, 척수, 팔의 두 신경
    X,SN,UP,DN,MO,kn,ft=n8_arm(grip=grip); P_=lambda x,y,z:(o[0]+s*x,y*s,o[1]+s*z); hu_mesh(X,rimm((.25,.55,1.0),.62),(o[0]+s*N8X,0,o[1]+s*N8Z),N8K*s)
    pk=round(brain*10)/10; m=T_('n8br%.1f'%pk,'#b04a5c','#f09aa4',9,.35,.5,0,.9,3); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.32,.36,1); b.inputs['Emission Strength'].default_value=.12+1.1*pk
    zb=N8Z+.957*N8K; ob('br',sph(.60*s,m,(1.0,.95,.76)),P_(N8X,-.10,zb)); ob('ce',sph(.27*s,m,(1.25,.9,.72)),P_(N8X+.02,.05,zb-.52)); cg=round(cord*10)/10; CM=mat('n8c%.1f'%cg,(.95,.70,.25),.35,0,(1,.62,.12),.25+1.6*cg)
    z1,z0=zb-.48,N8Z+.560*N8K; curve([P_(N8X,-.30-.10*math.sin(u*5),z1+(z0-z1)*u) for u in np.linspace(0,1,30)],.125*s,CM)
    for i in range(12): z=z1-.55-(z1-z0-.6)*i/12; w_=.34 if i<2 else .62; [curve([P_(N8X,-.35,z),P_(N8X+q*w_*.5,-.35,z-.10),P_(N8X+q*w_,-.30,z-.30)],.027*s,CM) for q in(-1,1)]
    W_=n8_ways(grip); [curve([n8_at(w,u,o,s) for u in np.linspace(0,1,48)],.050*s,M(c,.4,0,round(.5+2.2*h,1))) for w,c,h in((W_[0],(.05,.50,1),hs),(W_[3],(1,.20,.05),hm))]
def n8_v(v,seq='SM',grip=0):                                 # 대본의 시간에 맞는 빠르기
    L=[n8_len(w) for w in n8_ways(grip)]; k=[0,3] if seq=='SM' else [1]; return v*sum(L[i] for i in k)/sum(N8OL[i] for i in k)
def n8_run(t,T0,seq,v,o=(0,0),s=1.0,r=.36,show=True,grip=0): # 이어진 길(0 감각 1 척수→대뇌 2 대뇌→척수 3 운동)을 같은 빠르기로 달린다
    d=(t-T0)*v; A_=n8_ways(grip); seq=[A_[i] for i in seq]
    for i,P in enumerate(seq):
        L=n8_len(P)
        if d<L or i==len(seq)-1: u=max(0,min(1,d/L)); break
        d-=L
    if show and t>T0-.4:
        p=n8_at(P,u,o,s,.3)
        for j in range(1,7):
            q=d-j*.13
            if q>0: a=n8_at(P,q/L,o,s,.2); ball(a,r*(1-j/7.5)*.62,M((1,.42,.05),.4,0,2.4))
        n8_sig(p,r,t)
    return i,u
def n8_cup(x,z,s=1.0,m=1,y=-.1): ob('cu',lathe([(.001,0),(.42*s,0),(.50*s,.10*s),(.55*s,1.05*s),(.50*s,1.05*s),(.46*s,.12*s),(.001,.10*s)],M('#e8eef6',.25),40),(x,y,z)); curve([(x-m*.52*s,y,z+.85*s),(x-m*.95*s,y,z+.75*s),(x-m*.95*s,y,z+.35*s),(x-m*.50*s,y,z+.25*s)],.075*s,M('#e8eef6',.25))
def n8_hot(ft,t,k=.43):                                    # 손끝이 닿은 냄비 (부엌의 그 냄비)
    x,z=ft[0]-.36,ft[2]-2.10*k-.06; y=ft[1]-.4; n=len(S.collection.objects); n8_pot(x,z,t,k,1.0)
    for o in list(S.collection.objects)[n:]: o.location.y+=y
    halo((x,y+1.1,z+.6),2.0,(1,.25,.05),.36,'n8hot')
def reflex8(t):
    if t<s0(2)-.2:                                       # 뜨거운 냄비에 손이 닿는 순간
        zf=-3.0; T1=.80; R_=.55; n8_kitchen(t,zf); X=-1.05; n8_pot(X,zf+.28,t,1.05); th=1.45; go=ease(t,.55,th); bk=ease(t,1.82,2.05); hx_=lerp(5.0,X+1.56,go)+2.05*bk; hz=-1.55+1.35*bk+.05*math.sin(t*3); n8_hand(hx_,hz,-.40,bk*.75,1.0)
        p0=(3.4,-2.2,zf+R_); pL=(-3.85,-1.6,zf+R_); q=opening(t,(-2.35,-6,2.05),.0128,pL,T1,R_); tip=(hx_,-1.0,hz+.05)
        if q: jball(q[0],q[1],q[2],0)
        elif t<th+.02: h=abs(math.sin((t-T1)*6))*.30*math.exp(-3*(t-T1)); v=ease(t,T1+.12,th); jball((lerp(pL[0],tip[0],v),lerp(pL[1],tip[1],v),lerp(pL[2]+h,tip[2],v)+1.9*math.sin(v*math.pi)),lerp(R_,.36,v),v*5,0)
        else: u=ease(t,th+.02,1.95); g=ease(t,s0(1)+.1,s0(1)+1.0); p=(hx_+1.5*u+1.1*g,-1.35,hz+.10+.30*u+.05*g); n8_sig(p,.38,t,ease(t,th+.02,th+.25))
        v=(t-th)/.55
        if 0<v<1: [cyl((X+1.75+.2*math.cos(b)+1.0*v*math.cos(b),-1.2,-1.45+(.2+1.0*v)*math.sin(b)),(X+1.75+(.55+1.3*v)*math.cos(b),-1.2,-1.45+(.55+1.3*v)*math.sin(b)),.05*(1-v)+.004,M((1,.75,.12),.4,0,4),n=8) for b in np.linspace(0,6.2832,11)[:-1]]
        k_=pop(t,th+.04); al=1-ease(t,2.5,2.65)
        if k_ and al>0: tag('앗!',(.55,-2.4,.95),130,'#ff8a5c',min(1,k_)*al,max(.05,k_))
        k_=pop(t,2.72)
        if k_: tag('손이 먼저!',(.3,-2.4,1.95),108,'#ffffff',min(1,k_)*(1-ease(t,s0(1)-.1,s0(1)+.05)),max(.05,k_))
        k_=pop(t,s0(1)+.35)
        if k_: tag('누가 명령?',(.3,-2.4,1.95),124,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.5+1.0*u,-17.2,.45),(0,0,-.2),52,.7)
    elif t<s0(3)-.3:                                     # 의식적 반응 : 대뇌까지 갔다가 내려온다
        a=s0(2); w=t-a+.2; n8_dark(t); up=ease(t,a+4.45,a+4.95); N8ARM[:]=[0,0]; v_=n8_v(3.9,grip=1); N8ARM[:]=[0,up]; i,u=n8_run(t,a+.55,(0,1,2,3),v_,grip=1,r=.32); br=max(0,1-abs((t-a-2.75)/.8)); n8_body(t,brain=br,cord=.8*(i in(1,2)),hs=.8*(i==0),hm=.8*(i==3),grip=1); kn=n8_arm(grip=1)[5]; n8_cup(kn[0]-.66,kn[2]-.62,.85,-1,kn[1]-.10)
        for s_,p,T0,z in(('척수',(-.35,-2.0,-1.45),a+1.75,88),('대뇌',(3.55,-2.0,3.25),a+2.55,100)):
            k_=pop(t,T0)
            if k_:
                tag(s_,p,z,'#ffd60a' if s_=='대뇌' else '#ffffff',min(1,k_),max(.05,k_))
                if s_=='척수': LEAD.append(((.45,-2.0,-1.38),(2.02,-.5,-1.15),'#ffffff',min(1,k_)))
        k_=pop(t,a+4.55)
        if k_: tag('의식적 반응',(-2.55,-2.4,-3.20),116,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/6),-17.2,.6),(0,0,.05),52,.7)
    elif t<s0(4)-.3:                                     # 무조건반사 : 척수가 바로 명령
        a=s0(3); w=t-a+.3; n8_dark(t); N8ARM[:]=[0,0]; v_=n8_v(3.9); tm=a+.75+sum(n8_len(n8_ways()[q]) for q in(0,3))/v_; ft=n8_arm()[6]; N8ARM[:]=[ease(t,tm-.06,tm+.26),0]; i,u=n8_run(t,a+.75,(0,3),v_,r=.32); hit=ease(t,a+2.15,a+2.3)*(1-ease(t,a+3.3,a+3.7)); n8_hot(ft,t); n8_body(t,brain=0,cord=max(.1,hit),hs=.8*(i==0),hm=.8*(i==1))
        k_=pop(t,a+2.15)
        if k_: tag('척수',(-.35,-2.0,-1.45),100,'#ffd60a',min(1,k_),max(.05,k_)); LEAD.append(((.55,-2.0,-1.38),(2.02,-.5,-1.15),'#ffd60a',min(1,k_)))
        k_=pop(t,a+2.35); al=1-ease(t,a+4.9,a+5.05)
        if k_ and al>0: tag('바로 명령!',(-2.55,-2.4,-3.20),108,'#ffffff',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+5.05)
        if k_: tag('무조건반사',(-2.55,-2.4,-3.20),124,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/6),-17.2,.6),(0,0,.05),52,.7)
    elif t<s0(5)-.3:                                     # 같은 빠르기로 달려도 길이 짧으면 먼저
        a=s0(4); w=t-a+.3; N8ARM[:]=[0,0]; n8_dark(t); s_=.55; T0=a+.25; O1,O2=(-2.95,.35),(2.05,.35); v_=n8_v(5.4); A1=n8_run(t,T0,(0,1,2,3),v_,O1,s_,.25); A2=n8_run(t,T0,(0,3),v_,O2,s_,.25)
        n8_body(t,O1,s_,.6*(A1[0] in(1,2)),.4,.5,.5); 
        n8_body(t,O2,s_,0,.4,.5,.5); n=T0+sum(n8_len(n8_ways()[q]) for q in(0,3))/v_; tag('의식적 반응',(-1.95,-2.4,3.55),72,'#ffffff',ease(w,.1,.35)); tag('무조건반사',(2.95,-2.4,3.55),72,'#ffffff',ease(w,.1,.35)); k_=pop(t,n)
        if k_: tag('먼저!',(1.75,-2.8,-2.35),112,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/4.4),-17.2,.6),(0,0,.05),52,.9)
    elif t<s0(6)-.3:                                     # 대뇌에도 전달된다
        a=s0(5); w=t-a+.3; N8ARM[:]=[0,0]; ft=n8_arm()[6]; N8ARM[:]=[1,0]; n8_dark(t); i,u=n8_run(t,a-.1,(1,),n8_v(1.75,'U'),r=.34); g=ease(t,a+1.15,a+1.45)*(.75+.25*math.sin(t*9)); n8_hot(ft,t); n8_body(t,brain=g,cord=.6*(1-ease(t,a+1.1,a+1.4)),hs=.5)
        k_=pop(t,a+.45)
        if k_: tag('대뇌에도 전달',(-2.65,-2.4,3.45),88,'#ffffff',min(1,k_)*(1-ease(t,a+1.6,a+1.75)),max(.05,k_))
        k_=pop(t,a+1.80)
        if k_: tag('앗, 뜨거워!',(-2.65,-2.4,3.45),104,'#ff8a5c',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/3.4),-17.2,.6),(0,0,.05),52,.7)
    else:                                                # 예고 : 키가 자라는 몸
        u=t-s0(6)+.3; n8_dark(t); zf=-2.85; box((40,8,.3),(0,2,zf-.15),T_('n8f','#10162a','#1c2742',2,.25,.45,.2,.05),.02); g=ease(u,.35,3.1); H_=lerp(4.0,6.5,g); k=('n8g',)
        if k not in _s: _s[k]=hu_pose({'upperarm01.R':(-.17,0,-1),'lowerarm01.R':(-.05,-.15,-1),'upperarm01.L':(.17,0,-1),'lowerarm01.L':(.05,-.15,-1),'upperleg01.R':(-.07,0,-1),'upperleg01.L':(.07,0,-1)},{'R':((0,-.12,-1),(-1,-.35,0)),'L':((0,-.12,-1),(1,-.35,0))},{'R':((.3,.34,.38,.42),.25),'L':((.3,.34,.38,.42),.25)})[0]
        hu_mesh(_s[k],rimm((.25,.60,1.0),.80),(.35,0,zf),H_); x=3.35; box((.34,.16,6.9),(x,.2,zf+3.45),M('#e8b04a',.5),.03)
        for i in range(24): box((.20 if i%4 else .34,.04,.035),(x-.02,.09,zf+.28*i+.14),M('#2a1c08',.6),.005)
        zt=zf+H_; cyl((-.9,-.2,zt),(x,-.2,zt),.04,M((1,.80,.08),.4,0,2)); R_=.52; X=roll(-6.2,-2.75,u,.05,1.4,R_); jball((X[0],-1.3,zf+R_),R_,X[1],0); arrow((-1.75,-.3,-1.1),(-1.75,-.3,-1.1+2.5*max(.05,g)),M((.45,1,.35),.4,0,.9),.13)
        k_=pop(u,3.05)
        if k_: tag('무엇이 조절할까?',(0,-2.4,-2.10) if 0 else (0,-2.4,4.55),104,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/4.6),-17.2,.6),(0,0,.05),52,.8)
SC['reflex8']=dict(f=reflex8)
def e6s(t):                                        # 전기 6 첫 장면 : 공이 화살표에서 나와 장식 줄 전구를 톡 쳐서 뺀다
    pull=t-.85
    # pull<0 전부 켜짐 / 0~ 전구 빠짐 → 줄만 꺼짐
    X=lambda x:(x-560)/100; Z=lambda y:(400-y)/100
    TH=4.12; TJ=3.62; off=pull>0; g=0 if off else 1
    floor(-4.3,-9,9,-13,3.2,glow=2.2)
    box((40,.3,30),(0,3.2,6),mat('wall',(.03,.045,.09),.8),.02)
    # 간판
    box((7.5,.35,3.35),(0,.5,Z(241)),mat('sg',(.04,.09,.16),.35,.3),.16)
    fr=[(-3.72,.28,Z(241)-1.64),(3.72,.28,Z(241)-1.64),(3.72,.28,Z(241)+1.64),(-3.72,.28,Z(241)+1.64)]
    curve(fr,.055,RIM,True)
    for i in range(2):
        for k in range(5):
            if (i,k)!=(1,1) or t<TH: bulb((X(300+k*130),.22,Z(180+i*120)-.36),1,.92,sock=False)
            else:                                     # 간판에서도 하나 빠진다 : 나머지 아홉 개는 그대로 (병렬)
                L0=(X(430),.22,.64); ob('sock',SOCK,(L0[0],.22,.64)).scale=(.92,)*3; f=t-TH; G_=16; zr=-4.02-L0[2]; tf=(1.2+math.sqrt(1.44-2*G_*zr))/G_
                if f<tf: dz=1.2*f-.5*G_*f*f
                else:
                    g_=f-tf; v=G_*tf-1.2; dz=zr
                    for c_ in(.30,.12):
                        v*=c_; d_=2*v/G_
                        if g_<d_: dz=zr+v*g_-.5*G_*g_*g_; break
                        g_-=d_
                r1=f if f<tf else tf+(1-math.exp(-2.2*(f-tf)))/2.2; u=sm(f/tf); bulb(L0,0,.92,sock=False,out=((.75*r1,-3.0*min(f,tf)-.8*max(0,r1-tf),dz),(math.pi/2-.22+(-math.pi/2+.22)*(1-u),1.6*r1,.6*u+.4*r1))); area((L0[0]+.75*r1+1.6,-6.5,-1.5),.8,45*sm(f/.4),(.75,.87,1),(L0[0]+.75*r1,-2.8,L0[2]+dz),.4)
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
    p0=(.02,-1.75,-.62); q_=opening(t,(-2.72,-6,1.98),.0120,p0,.85,.36); r=.36; zf=-4.3+.02+r
    if q_: p,r_,sp=q_; jball(p,r_,sp,0)
    else:                                             # 튕겨 나와 바닥에 떨어져 구른다
        def ground(t):
            u=t-.85; vx,vy,vz=-1.55,-.75,1.7; g_=15; T_f=(vz+math.sqrt(vz*vz+2*g_*(p0[2]-zf)))/g_
            if u<T_f: p=(p0[0]+vx*u,p0[1]+vy*u,p0[2]+vz*u-.5*g_*u*u)
            else:
                w_=u-T_f; h=0; v_=3.0; z0=w_
                for _ in range(3):
                    d_=2*v_/g_
                    if z0<d_: h=v_*z0-.5*g_*z0*z0; break
                    z0-=d_; v_*=.42
                e_=(1-math.exp(-1.5*w_))/1.5; p=(p0[0]+vx*(T_f+e_),p0[1]+vy*(T_f+e_*.6),zf+h)
            return p
        if t<TJ: p=ground(t)
        else:                                         # 다시 뛰어올라 간판 전구 하나를 톡
            A_=ground(TJ); B_=(X(430)-.12,-.52,1.02); D_=TH-TJ; g_=15
            if t<TH: w_=(t-TJ)/D_; p=tuple(A_[i]+(B_[i]-A_[i])*w_ for i in(0,1))+(A_[2]+(B_[2]-A_[2])*w_+.5*g_*D_*D_*w_*(1-w_),)
            else:
                w_=t-TH; vz=1.6; T2=(vz+math.sqrt(vz*vz+2*g_*(B_[2]-zf)))/g_
                if w_<T2: r1=w_; h=B_[2]+vz*w_-.5*g_*w_*w_
                else:
                    z0=w_-T2; h=zf; v_=3.4; r1=T2+(1-math.exp(-1.5*z0))/1.5
                    for _ in range(3):
                        d_=2*v_/g_
                        if z0<d_: h=zf+v_*z0-.5*g_*z0*z0; break
                        z0-=d_; v_*=.42
                p=(B_[0]-1.35*r1,B_[1]-.75*r1,h)
        jball(p,r,p[0]/r,0); L=bpy.data.lights.new('jl','POINT'); L.energy=30; L.color=(1,.38,.10); L.shadow_soft_size=.3; ob('jl',L,(p[0],p[1]-.9,p[2]+.8))
    puff((.02,-1.0,-.70),.45,(t-.85)/.25); puff((X(430),-.4,1.05),.45,(t-TH)/.25)
    q=sm((t-3.3)/2.6); w=sm(t/3.3); cam((.35*q,-17.6+.9*w+1.5*q,1.6+.5*q),(0,0,-.75+.75*q),56)
SC['elec6']=dict(f=lambda t:e6s(t))
# >>> force7
# ================= 힘 7 힘과 운동 : 저녁의 실내 체육관. PARKTICLE 은 굴러가는 축구공 =================
def f7_fr(): return M((.95,.030,.018),.4,0,1.1)            # 힘 = 빨강
def f7_mv(): return M((.015,.16,1),.4,0,.75)                # 운동 = 파랑
def f7_hall(t,k=1.0,line=True):                            # 나무 마루, 흰 선, 벽의 나무 창살과 불빛 띠
    nolink((.012,.014,.022)); key=('T','f7fl')
    if key not in _m:
        m,n,b,A,L=nodes('f7fl'); g=A('ShaderNodeNewGeometry'); mp=A('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.pi/2); L(g.outputs['Position'],mp.inputs[0])
        br=A('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=4.2; br.inputs['Row Height'].default_value=.42; br.inputs['Mortar Size'].default_value=.008; br.inputs['Color1'].default_value=(*hx('#43311f'),1); br.inputs['Color2'].default_value=(*hx('#624833'),1); br.inputs['Mortar'].default_value=(.010,.006,.004,1); L(mp.outputs[0],br.inputs['Vector'])
        m2=A('ShaderNodeMapping'); m2.inputs['Scale'].default_value=(9,.55,1); L(g.outputs['Position'],m2.inputs[0]); gr=_nz(A,L,m2.outputs[0],1.2,8,.65); mx=A('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; L(br.outputs['Color'],mx.inputs[6]); L(ramp(A,L,gr,((.30,(.50,.46,.42)),(.70,(1.15,1.12,1.08)))).outputs[0],mx.inputs[7]); L(mx.outputs[2],b.inputs['Base Color'])
        L(_mapr(A,L,gr,.3,.7,.20,.34),b.inputs['Roughness']); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.02; L(br.outputs['Fac'],bp.inputs['Height']); bp.invert=True; L(bp.outputs[0],b.inputs['Normal']); _m[key]=m
    quad([(-45,-45,0),(45,-45,0),(45,45,0),(-45,45,0)],_m[key]).visible_shadow=True
    if line:
        W_=M('#dfe6ea',.5,0,.10)
        for x in(-5.6,5.6): box((.14,60,.012),(x,0,.006),W_,.002)
        box((40,.14,.012),(0,5.6,.006),W_,.002)
        for r in(2.95,3.09): pass
        n=96; vs=[(r*math.cos(a),5.6+r*math.sin(a),.014) for r in(2.95,3.09) for a in np.linspace(0,2*math.pi,n+1)[:-1]]; me=bpy.data.meshes.new('ci'); me.from_pydata(vs,[],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]); ob('ci',me,m=W_)
    WL=T_('f7w','#171d2b','#28324a',1.2,.6,.8,0,.15,6); box((70,.4,22),(0,24,11),WL,.02); wd1=T_('f7wd','#6b4424','#93643a',3,.4,.6,0,.15,7,None,(1,1,.2))
    for i in range(-16,17): box((.22,.30,5.2),(i*1.2,23.6,2.6),wd1,.03)
    for z,c,e in((5.5,(1,.52,.18),5.5),(12.5,(.35,.60,1),2.2)): box((60,.12,.14),(0,23.5,z),M(c,.4,0,round(e*k,1)),.02)
    for i in(-2,-1,0,1,2): box((4.6,.10,3.6),(i*6.2,23.7,9.0),M((.04,.08,.20),.25,0,.16),.03); box((.14,.2,3.6),(i*6.2,23.55,9.0),M('#0d1118',.5),.02)
    for i in(-1.5,-.5,.5,1.5):                             # 천장 등 (가운데 로고 자리는 비운다)
        box((1.1,7,.14),(i*7,8,15.2),M((.95,.97,1),.4,0,.8),.03)
    n0={o.name for o in bpy.data.objects}; area((-7,-9,11),5,1150*k,(1,.93,.82),(0,0,0)); area((8,-6,9),5,620*k,(.72,.84,1),(0,0,0)); area((0,13,10),6,900*k,(1,.72,.45),(0,2,0))
    for o in bpy.data.objects:
        if o.name not in n0: o.visible_glossy=False      # 바닥에 조명이 하얗게 비치지 않게
def f7_poly():                                             # 축구공 : 오각형 12 + 육각형 20, 이음매가 살짝 파인 겉면 (반지름 1)
    if 'f7b' in _s: return _s['f7b']
    g=(1+5**.5)/2; P=np.array([v for a in(-1,1) for b in(-g,g) for v in((0,a,b),(a,b,0),(b,0,a))],float); P/=np.linalg.norm(P[0]); D=P@P.T; near=[[j for j in range(12) if j!=i and D[i,j]>.4] for i in range(12)]; faces=[]
    def order(c,Q): c=_unit(c); a=_unit(np.cross(c,(.3,.5,.81))); b=np.cross(c,a); return sorted(Q,key=lambda q:math.atan2(q@b,q@a))
    for i in range(12): faces.append((1,order(P[i],[P[i]*2/3+P[j]/3 for j in near[i]])))
    for i in range(12):
        for j in near[i]:
            for k in near[i]:
                if i<j<k and k in near[j]: T=(i,j,k); faces.append((0,order(P[i]+P[j]+P[k],[P[a]*2/3+P[b]/3 for a in T for b in T if a!=b])))
    white=next(f for f in faces if f[0]==0); c=_unit(sum(white[1])); Rm=_turn(c,_unit((0,-math.cos(.62),math.sin(.62))))      # 흰 육각형이 p⃗ 자리에 오게
    V=[];F=[];I=[]; S_=np.r_[np.linspace(0,.86,8)[1:],.92,.96,.985,1.0]; E_=7
    for pen,Q in faces:
        c=sum(Q)/len(Q); B=[Q[i]+(Q[(i+1)%len(Q)]-Q[i])*u/E_ for i in range(len(Q)) for u in range(E_)]; n=len(B); o=len(V); V.append(Rm@_unit(c))
        for s_ in S_: V+=[Rm@_unit(c+(q-c)*s_)*(1-.030*max(0,(s_-.90)/.10)**2) for q in B]
        F+=[(o,o+1+i,o+1+(i+1)%n) for i in range(n)]; I+=[pen]*n
        for r in range(len(S_)-1): a=o+1+r*n; F+=[(a+i,a+n+i,a+n+(i+1)%n,a+(i+1)%n) for i in range(n)]; I+=[pen]*n
    me=bpy.data.meshes.new('f7b'); me.from_pydata([tuple(v) for v in V],[],F); me.materials.append(None); me.materials.append(None); me.polygons.foreach_set('material_index',I); me.shade_smooth(); me.use_fake_user=True; _s['f7b']=me; return me
def f7_roll(*legs):                                        # (dx,dy) 를 차례로 구른 뒤의 방향 (반지름 1 기준)
    from mathutils import Matrix
    q=Matrix.Identity(3)
    for dx,dy in legs:
        d=math.hypot(dx,dy)
        if d>1e-6: q=Matrix.Rotation(d,3,Vector((-dy/d,dx/d,0)))@q
    return q
def f7_ball(p,r,Q=None,u=1,mark=1,pre=0):                  # PARKTICLE 의 역할 : 축구공 (u : 0 주황 공 → 1 축구공). mark 0 은 보통 축구공
    from mathutils import Matrix
    u=round(u*16)/16; O=(.95,.155,.012); mk_=lambda c,n:mat(n,tuple(lerp(a,b,u) for a,b in zip(O,c)),lerp(.20,.34,u),0,(1,.13,.01),.30*(1-u)); k=('f7m',u)
    if k not in _m: _m[k]=(mk_((.86,.87,.88),'f7a'),mk_((.014,.016,.022),'f7p'))
    e=bpy.data.objects.new('fb',None); S.collection.objects.link(e); R_=(Q or Matrix.Identity(3))@Matrix.Rotation(pre,3,'X'); e.matrix_world=Matrix.Translation(p)@R_.to_4x4(); o=ob('fb',f7_poly(),parent=e); o.scale=(r,)*3
    for i in(0,1): o.material_slots[i].link='OBJECT'; o.material_slots[i].material=_m[k][i]
    if mark:
        q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.006*math.cos(a),r*1.006*math.sin(a),0) for a in np.linspace(0,6.2832,97)[:-1]],r*.030,M((1,.34,.05),.4,0,2.6),True,q); n=engrave(e,r*1.05,onball(r)); 
        if u>.5:
            m=n.data.materials[0].copy(); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(1,.22,.02,1); b.inputs['Emission Color'].default_value=(1,.20,.015,1); b.inputs['Emission Strength'].default_value=.9; n.data.materials[0]=m
    return e
def f7_dot(x,y,u=1,col=(.10,.42,1),r=.15): 
    if u>.03: cyl((x,y,.012),(x,y,.035),r*min(1.15,u),M(col,.5,0,1.5),n=24)
def f7_dash(a,b,col='#f4f7fa',es=.9,w=.07,L_=.34,gap=.26,u=1):      # 바닥 점선
    a,b=np.array(a,float),np.array(b,float); D=np.linalg.norm(b-a); d=(b-a)/D; x=0
    while x<D*u:
        y=min(D*u,x+L_); c=(a+d*(x+y)/2); o=box((y-x,w,.014),(c[0],c[1],.016),M(col,.5,0,es),.002,rot=(0,0,math.atan2(d[1],d[0]))); x+=L_+gap
def f7_punch(x,y,R_,T,t,sl=0):                                  # 옆에서 툭 : 용수철이 달린 빨간 고무판 (T 에 닿는다). x : 공 왼쪽 끝
    e=0 if t<T-.10 else (t-T+.10)/.10 if t<T else 1+.10*math.sin(min(1,(t-T)/.08)*math.pi) if t<T+.08 else 1-ease(t,T+.08,T+.55); X0=x-1.15; X=lerp(X0,x,e); z=R_; X-=sl; X0-=sl; bx=X0-.85
    box((1.15,1.25,1.15),(bx-.2,y,.62),M('#2a3342',.35,.5),.10); box((.10,1.0,.9),(bx+.38,y,z),M('#c4ccd6',.25,1),.03); box((1.17,1.27,.10),(bx-.2,y,1.02),M((1,.52,.18),.4,0,1.6),.02)
    n=90; curve([(lerp(bx+.42,X-.16,i/n),y+.20*math.cos(i/n*6*6.2832),z+.20*math.sin(i/n*6*6.2832)) for i in range(n+1)],.035,M('#d5dde6',.22,1)); cyl((X-.20,y,z),(X-.10,y,z),.40,M('#c4ccd6',.25,1)); cyl((X-.10,y,z),(X,y,z),.44,M('#d4261c',.45,0,.12))
def f7_hit(p,u,R_=.7):                                     # 맞는 순간 퍼지는 고리
    if 0<u<1: curve([(p[0]+.02,p[1]+(R_*.5+1.0*u)*math.cos(a),p[2]+(R_*.5+1.0*u)*math.sin(a)) for a in np.linspace(0,6.2832,49)[:-1]],.05*(1-u)+.004,M((1,.68,.05),.4,0,round(6*(1-u),1)),True)
def f7_wheel(t,w):                                         # 밤의 관람차 : 가운데를 향한 힘, 접선 방향의 운동
    dusk(.55); c=(0,0,4.9); R_=3.25; n=10; st=M('#cfd8e4',.3,.7,.05); box((90,90,.3),(0,20,-.15),T_('soil2','#0b1a0a','#16300f',2,.8,.95,0,.4),.02)
    harbour(0,40); W_=.62
    for y in(-.45,.45):
        curve([(R_*math.cos(a),y,c[2]+R_*math.sin(a)) for a in np.linspace(0,6.2832,97)[:-1]],.065,st,True); curve([(R_*.62*math.cos(a),y,c[2]+R_*.62*math.sin(a)) for a in np.linspace(0,6.2832,73)[:-1]],.04,st,True)
        for i in range(n): a=w*W_+i*6.2832/n; cyl((0,y,c[2]),(R_*math.cos(a),y,c[2]+R_*math.sin(a)),.035,st,n=10)
        for s_ in(-1,1): cyl((s_*2.0,y*2.2,0),(0,y*1.5,c[2]),.11,M('#8494ab',.4,.6))
    cyl((0,-.75,c[2]),(0,.75,c[2]),.34,M((1,.60,.20),.4,0,1.8)); CC=('#d8456a','#f0c929','#3a9ad9','#4db06a','#a865c9')
    for i in range(40): a=w*W_+i*6.2832/40; ball((R_*math.cos(a),-.52,c[2]+R_*math.sin(a)),.055,M(((1,.72,.30),(.45,.75,1))[i%2],.4,0,7))
    for i in range(n):
        a=w*W_+i*6.2832/n; x,z=R_*math.cos(a),c[2]+R_*math.sin(a); m=M('#ff7a2b' if i==2 else CC[i%5],.4,0,.10); cyl((x,-.5,z),(x,.5,z),.06,st); cyl((x,0,z),(x,0,z-.25),.04,st); box((.80,.80,.10),(x,0,z-.28),m,.03); box((.80,.80,.34),(x,0,z-.88),m,.07)
        for dx in(-.36,.36):
            for dy in(-.36,.36): cyl((x+dx,dy,z-.75),(x+dx,dy,z-.28),.025,st,n=8)
        if i==2: f7_ball((x,-.05,z-.58),.31,None,1)
    a=w*W_+2*6.2832/n; x,z=R_*math.cos(a),c[2]+R_*math.sin(a); d=(math.cos(a),math.sin(a)); arrow((x-1.15*d[0],-1.0,z-1.15*d[1]),(x-2.55*d[0],-1.0,z-2.55*d[1]),f7_fr(),.14); arrow((x-.35*d[1],-1.0,z+.35*d[0]),(x-1.95*d[1],-1.0,z+1.95*d[0]),f7_mv(),.10)
    tag('힘',(x-1.85*d[0]+.66,-1.0,z-1.85*d[1]-.1),84,'#ff8a78',1); tag('운동 방향',(x-1.6*d[1]-.1,-1.0,z+1.6*d[0]+.75),76,'#8fc8ff',1)
    area((-6,-9,8),5,800,(1,.85,.66),(0,0,4)); area((6,-8,4),5,420,(.62,.76,1),(0,0,4))
def force7(t):
    R_=.72
    def vcam(tx,ty,pitch,D,lens=40,z=0): a=math.radians(pitch); cam((tx,ty-D*math.cos(a),z+D*math.sin(a)),(tx,ty,z),lens)
    if t<s0(2)-.2:                                        # 굴러가는 공을 옆에서 툭
        f7_hall(t); T1=.80; TT=s0(1)-.02; VY=1.62; VX=1.55; x0=-.85; y0=-5.1; p0=(x0,y0,R_); pc=33; D=16.0; a=math.radians(pc); C=Vector((0,-1.3-D*math.cos(a),D*math.sin(a))); fw=Vector((0,math.cos(a),-math.sin(a))); up=Vector((0,math.sin(a),math.cos(a))); lo=C+fw*11.2+up*(.35)+Vector((-1.75,0,0))
        q=opening(t,tuple(lo),.0128,p0,T1,R_); yT=y0+VY*(TT-T1)
        f7_punch(x0-R_,yT,R_,TT,t,5*(1-ease(t,1.05,1.65)))
        if q: jball(q[0],q[1],q[2],0)
        else:
            d1=VY*(min(t,TT)-T1); d2=max(0,t-TT); h=abs(math.sin((t-T1)*7))*.20*math.exp(-4.5*(t-T1)); p=(x0+VX*d2,y0+d1+VY*d2,R_+h); f7_ball(p,R_,f7_roll((0,d1/R_),(VX*d2/R_,VY*d2/R_)),ease(t,T1,T1+.4),pre=-(VY*(TT-T1)/R_-.25)*0); puff(p,R_*1.3,(t-T1)/.4)
            for i in range(1,14):                          # 같은 시간마다 바닥에 점
                T=T1+.42*i
                if t>T+.25: b=max(0,T-TT); f7_dot(x0+VX*b,y0+VY*(T-T1),ease(t,T+.25,T+.4))
        v=ease(t,1.35,2.1)*(1-ease(t,TT+.5,TT+.9)*.0); 
        if v>.02: f7_dash((x0,yT+1.0),(x0,yT+5.2),u=v)
        v=ease(t,2.30,2.75)
        if v>.02: f7_dash((x0+1.1,yT),(x0+4.5,yT),'#ffd60a',1.1,u=v)
        k_=pop(t,2.42)
        if k_ and t<TT+.25: tag('이쪽?',(x0+3.1,yT,.55),96,'#ffd60a',min(1,k_)*(1-ease(t,TT+.1,TT+.25)),max(.05,k_))
        k_=pop(t,1.45)
        if k_ and t<TT: tag('굴러가던 길',(x0+.1,yT+4.2,.6),66,'#ffffff',min(1,k_),max(.05,k_))
        f7_hit((x0-R_,yT,R_),(t-TT)/.45); k_=pop(t,TT-.02)
        if k_ and t<TT+1.1: tag('툭!',(x0-2.2,yT,2.2),112,'#ff8a78',min(1,k_)*(1-ease(t,TT+.95,TT+1.1)),max(.05,k_))
        k_=pop(t,TT+1.05)
        if k_: tag('비스듬히!',(x0+2.7,yT-2.1,.1),112,'#ffd60a',min(1,k_),max(.05,k_))
        vcam(0,-1.3,pc,D,47)
    elif t<s0(3)-.3:                                      # 앞으로 + 옆으로 = 비스듬히
        a=s0(2); w=t-a+.2; f7_hall(t); TT=a+.55; VY=.92; VX=.70; x0=-2.05; yT=-3.25; r=.66; f7_punch(x0-r,yT,r,TT,t); b=t-TT; d2=max(0,b); x,y=x0+VX*d2,yT+VY*b; f7_ball((x,y,r),r,f7_roll((0,VY*min(0,b)/r),(VX*d2/r,VY*d2/r))); f7_hit((x0-r,yT,r),b/.45)
        for i in range(-2,9):
            T=TT+.62*i
            if t>T+.50 and T>a-1: q=max(0,.62*i); f7_dot(x0+VX*q,yT+VY*.62*i,ease(t,T+.5,T+.7))
        f7_dash((x0,yT+.9),(x0,yT+7.6))
        Z=r; A1=2.15; A2=A1*VX/VY; g=ease(t,a-.1,a+.3); arrow((x,y+.62,Z),(x,y+.62+A1*g,Z),f7_mv(),.11)
        k_=pop(t,a+.15)
        if k_: tag('앞으로',(x-1.75,y+2.1,Z),88,'#8fc8ff',min(1,k_)*(1-ease(t,C7('*비스듬히* 가는')-.1,C7('*비스듬히* 가는')+.05)),max(.05,k_))
        g=ease(t,TT,TT+.25)
        if g>.03: arrow((x+.62,y,Z),(x+.62+A2*g,y,Z),f7_mv(),.11)
        k_=pop(t,C7('거기에'))
        if k_: tag('옆으로',(x+1.75,y-1.0,Z),88,'#8fc8ff',min(1,k_)*(1-ease(t,C7('*비스듬히* 가는')-.1,C7('*비스듬히* 가는')+.05)),max(.05,k_))
        T=C7('*비스듬히* 가는'); g=ease(t,T-.05,T+.35)
        if g>.03: l_=math.hypot(VX,VY); c=(VX/l_,VY/l_); arrow((x+.62*c[0],y+.62*c[1],Z+.02),(x+(.62+3.0*g)*c[0],y+(.62+3.0*g)*c[1],Z+.02),M((1,.62,.03),.4,0,1.5),.15)
        k_=pop(t,T+.2)
        if k_: tag('비스듬히!',(x+1.75,y+3.6,Z),112,'#ffd60a',min(1,k_),max(.05,k_))
        vcam(.1,-.3,52,15.6,43)
    elif t<s0(4)-.3:                                      # 나란한 방향 : 빨라지고, 느려지고
        a=s0(3); f7_hall(t,line=False); V0=1.95; AC=.68; r=.60; T2=C7('반대')-.1
        for x,T0,sg,lbl,Tl in((-2.3,a+.15,1,'빨라져!',C7('점점 *빨라')),(2.3,T2,-1,'느려져!',C7('점점 *느려'))):
            w=max(0,min(9 if sg>0 else 2.8,t-T0)); f=lambda q:-4.55+V0*q+sg*.5*AC*q*q; y=f(w); on=t>T0
            f7_dash((x,-4.5),(x,3.6),es=.35); f7_ball((x,y,r),r,f7_roll((0,(y+4.55)/r)),1,mark=(sg>0) if t<T2-.02 else (sg<0))
            for i in range(0,8):
                q=.36*i
                if w>q+.28: f7_dot(x,f(q),ease(w,q+.28,q+.42))
            if on:
                g=ease(t,T0,T0+.25)*(1-ease(w,2.55,2.75) if sg>0 else 1); Z=r
                ty=y-1.45*sg
                if g<.03: pass
                elif sg>0: arrow((x,y-.66-1.25*g,Z),(x,y-.66,Z),f7_fr(),.15); ty=y-1.45
                else: arrow((x,y+.66+1.25*g,Z),(x,y+.66,Z),f7_fr(),.15); ty=y+1.45
                tag('힘',(x-.85*sg,ty,Z),84,'#ff8a78',g); v=(V0+sg*AC*w)*(g if sg>0 and w>1 else 1); arrow((x+sg*.95,y-.2,Z),(x+sg*.95,y-.2+v*.72,Z),f7_mv(),min(.10,.13*v*.72))
            k_=pop(t,Tl-.05)
            if k_: tag(lbl,(x*1.16,5.9,.4),100,'#ffd60a',min(1,k_),max(.05,k_))
            tag('같은 방향' if sg>0 else '반대 방향',(x,-5.45,.1),72,'#ffffff',ease(t,a-.1,a+.1) if sg>0 else ease(t,T2-.1,T2+.1))
        vcam(0,-.55,52,17.0,46)
    elif t<C7('*관람차*')-.1:                             # 계속 수직으로 : 방향만 바뀐다
        a=s0(4); f7_hall(t,line=False); w=t-a+.3; W_=1.42; Rc=2.65; cy=-.4; th=lambda q:-2.2+W_*q; A=th(w); r=.60; x,y=Rc*math.cos(A),cy+Rc*math.sin(A); d=(math.cos(A),math.sin(A)); tn=(-d[1],d[0])
        from mathutils import Matrix
        Q=Matrix.Rotation(W_*w,3,'Z')@f7_roll((Rc*W_*w/r*math.cos(-2.2+math.pi/2),Rc*W_*w/r*math.sin(-2.2+math.pi/2)))
        f7_ball((x,y,r),r,Q); cyl((0,cy,0),(0,cy,.95),.13,M('#c4ccd6',.25,1)); ball((0,cy,1.0),.21,M((1,.55,.2),.4,0,1.6)); cyl((0,cy,0),(0,cy,.06),.55,M('#2a3342',.35,.5)); cyl((0,cy,r),(x-d[0]*r,y-d[1]*r,r),.035,M('#e8dcc2',.7,0,.1),n=10)
        for i in range(0,40):
            q=.30*i
            if w>q+.26 and w-q<4.1: f7_dot(Rc*math.cos(th(q)),cy+Rc*math.sin(th(q)),ease(w,q+.26,q+.4)*(1-ease(w,q+3.8,q+4.1)),r=.13)
        arrow((x-d[0]*.64,y-d[1]*.64,r+.12),(x-d[0]*1.95,y-d[1]*1.95,r+.12),f7_fr(),.14); arrow((x+tn[0]*.64,y+tn[1]*.64,r),(x+tn[0]*2.45,y+tn[1]*2.45,r),f7_mv(),.12); k_=pop(t,a+.5)
        s_=.34; c1=(x-d[0]*.78,y-d[1]*.78)                # 직각 표시
        if k_: tag('수직',(0,4.15,.4),112,'#ffffff',min(1,k_)*(1-ease(t,C7('속력은')-.25,C7('속력은')-.1)),max(.05,k_)); tag('힘',(x-d[0]*1.35+tn[0]*-.80,y-d[1]*1.35+tn[1]*-.80,r),80,'#ff8a78',min(1,k_),max(.05,k_))
        T=C7('운동 *방향만*'); k_=pop(t,C7('속력은'))
        if k_: tag('속력 그대로',(0,4.15,.4),108,'#8fc8ff',min(1,k_)*(1-ease(t,T-.12,T)),max(.05,k_))
        k_=pop(t,T)
        if k_: tag('방향만 바뀜!',(0,4.15,.4),112,'#ffd60a',min(1,k_),max(.05,k_))
        vcam(0,-.1,52,16.4,54)
    elif t<s0(5)-.3: w=t-C7('*관람차*')+.1; f7_wheel(t,w); cam((-.3+.6*sm(w/1.6),-17.6,4.6),(0,0,4.35),46)
    elif t<s0(6)-.3:                                      # 비스듬한 방향 : 던져 올린 공
        a=s0(5); f7_hall(t); w=max(0,t-a+.1); TF=3.95; q=min(w,TF); r=.60; f=lambda s_:(-3.15+6.3*s_/TF,1.75+4*2.55*(s_/TF)*(1-s_/TF)); x,z=f(q); f7_ball((x,-2.0,z),r,f7_roll((q*1.1,0)))
        for i in range(0,15):
            s_=.30*i
            if q>s_+.22: ball((f(s_)[0],-2.0,f(s_)[1]),.10*ease(q,s_+.22,s_+.36)+.001,M((.10,.42,1),.5,0,1.8))
        g=ease(t,a+.05,a+.4); vx=6.3/TF; vz=4*2.55/TF*(1-2*q/TF); K=.80; l_=math.hypot(vx,vz)
        if g>.03: arrow((x,-2.75,z-.5),(x,-2.75,z-.5-1.30*g),f7_fr(),.14); arrow((x+vx/l_*.64,-2.0,z+vz/l_*.64),(x+vx/l_*(.64+l_*K*g),-2.0,z+vz/l_*(.64+l_*K*g)),f7_mv(),.12); tag('중력',(x-1.12,-2.75,z-1.25),84,'#ff8a78',g)
        k_=pop(t,C7('속력과'))
        if k_: tag('속력도 방향도!',(0,-2.4,6.15),112,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/4),-17.6,4.1),(0,0,3.1),46)
    else:                                                 # 예고 : 가만히 떠 있는 풍선
        u=t-s0(6)+.3; f7_hall(t,.85); c=(.75,-1.6,3.85); m,n,b,A,L=nodes('bal'); b.inputs['Base Color'].default_value=(.80,.03,.05,1); b.inputs['Roughness'].default_value=.16; b.inputs['Coat Weight'].default_value=.6; b.inputs['Subsurface Weight'].default_value=.25
        pr=[(.001,-1.62),(.10,-1.60),(.16,-1.55),(.07,-1.46),(.10,-1.40)]+[(1.25*math.sin(q)**(1.0 if q<1.57 else .88),1.35*-math.cos(q) if q>1.57 else -1.40*math.cos(q)) for q in np.linspace(.12,math.pi-.001,40)]; ob('ba',lathe(pr,m,64),c)
        curve([(c[0]+.05*math.sin(i*.45),c[1],c[2]-1.6-i*.075) for i in range(20)],.018,M('#f2ead8',.7)); X=roll(-6.0,-2.05,u,.1,1.6,.68); f7_ball((X[0],-2.4,.68),.68,f7_roll((X[1],0)),pre=0)
        k_=pop(t,C7('*힘*이'))
        if k_: tag('힘?',(-1.95,-2.4,3.1),190,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/3.6),-17.6,3.3),(0,0,2.55),46)
def C7(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))      # 자막이 시작하는 때
SC['force7']=dict(f=force7)
# <<< force7
# >>> gas5
# ================= 기체 5 오줌싸개 인형 : 해 질 녘 도자기 공방. PARKTICLE 은 인형 속 공기 입자 =================
G5W=(.03,.30,.95)
def C5(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def g5_prof(k=1.0):                                        # 인형 윤곽 (반지름, 높이). k : 안쪽 벽
    if ('p',k) not in _g5:
        P=g5_cr([(.58,0),(.80,.07),(.90,.30),(.90,.55),(.80,.85),(.58,1.08),(.32,1.23),(.29,1.30),(.37,1.38),(.50,1.52),(.565,1.76),(.50,2.02),(.31,2.22),(.10,2.295)],8); P=[(max(.0,x),z) for x,z in P]
        if k<1: P=[(max(.01,x-.075),.075+(z*(2.295-.15)/2.295)) for x,z in P]
        _g5[('p',k)]=P
    return _g5[('p',k)]
def g5_cr(P,n=14): return [tuple(float(a) for a in q) for q in _cr(P,n)]
def g5_hw(z): P=g5_prof(.9); return float(np.interp(z,[p[1] for p in P],[p[0] for p in P],left=0,right=0))
def g5_level(w):                                           # 속 부피 가운데 물이 w 만큼일 때 물 높이
    z=np.linspace(.075,2.22,400); v=np.cumsum([g5_hw(q)**2 for q in z]); return float(np.interp(w*v[-1],v,z))
_g5={}; G5H=.20                                            # 구멍 높이
def g5_sim(key,n,T,spd,flo,seed,leave=()):                 # 인형 속 입자 : 벽과 입자끼리 부딪힘. leave : 구멍으로 나가는 때
    if key in _g5: return _g5[key]
    rg=np.random.default_rng(seed); r=.062; P=[]
    while len(P)<n:
        z=rg.uniform(flo(0)+.1,2.1); x=rg.uniform(-.85,.85)
        if abs(x)<g5_hw(z)-r and all(math.hypot(x-a,z-b)>2.2*r for a,b in P): P.append((x,z))
    P=np.array(P); a=rg.uniform(0,6.283,n); V=np.c_[np.cos(a),np.sin(a)]; st=np.zeros(n); gone=np.full(n,-1.); out=[]; sub=10; dt=1/FPS/sub
    for f in range(int(T*FPS)+3):
        out.append((P.copy(),V.copy()*spd(f/FPS),gone.copy()))
        for s_ in range(sub):
            t=f/FPS+s_*dt; v=spd(t); fl=flo(t)
            for q in leave:
                if t-dt<q<=t: c=[i for i in range(1,n) if gone[i]<0]; i=min(c,key=lambda i:math.hypot(P[i][0]-.8,P[i][1]-G5H)); gone[i]=t
            for i in range(n):
                if gone[i]>=0:
                    if t-gone[i]<.45: d=np.array((.86,G5H))-P[i]; P[i]+=d*min(1,dt*9)
                    continue
                q=P[i]+V[i]*v*dt
                if q[1]<fl+r: q[1]=max(q[1],min(fl+r,P[i][1]+.03)); V[i][1]=abs(V[i][1])
                if q[1]>2.14: V[i][1]=-abs(V[i][1]); q[1]=P[i][1]
                h=g5_hw(q[1])-r
                if abs(q[0])>h:
                    g=(g5_hw(q[1]+.02)-g5_hw(q[1]-.02))/.04; N=np.array((-np.sign(q[0]),g)); N/=np.hypot(*N); k=V[i]@N
                    if k<0: V[i]=V[i]-2*k*N
                    q=P[i]+N*.004
                P[i]=q
            A=np.nonzero(gone<0)[0]; D=P[A][:,None]-P[A][None]; R_=np.hypot(D[...,0],D[...,1])
            for a_,b_ in zip(*np.nonzero(np.triu(R_<2*r,1))):
                i,j=A[a_],A[b_]; N=D[a_,b_]/max(R_[a_,b_],1e-6); k=(V[i]-V[j])@N
                if k<0: V[i]=V[i]-k*N; V[j]=V[j]+k*N; V[i]/=max(np.hypot(*V[i]),.01); V[j]/=max(np.hypot(*V[j]),.01)
    _g5[key]=out; return out
def g5_shop(t,zf=-3.3,k=1.0,dim=1.0):                     # 나무 탁자, 그릇이 놓인 선반, 창으로 드는 노을
    nolink((.030,.020,.016)); box((40,9,.5),(0,1.5,zf-.25),T_('g5t','#5a3318','#9a6233',1.1,.28,.5,0,.18,8,None,(.35,2.2,1)),.06); box((40,.3,9),(0,-2.75,zf-4.9),T_('g5u','#2c180c','#54331b',1.3,.45,.65,0,.2,8,None,(.5,1,2)),.04); [box((.05,.34,8.6),(i*1.9+.6,-2.76,zf-4.95),M('#150b05',.8),.01) for i in range(-5,5)]
    box((40,.3,30),(0,8,4),T_('g5w','#4a3a33','#6d5647',.7,.7,.9,0,.25,9),.02); wd1=T_('g5s','#3c2110','#6e4422',2,.4,.6,0,.2,7,None,(.3,2,2))
    gl=[T_('g5c%d'%i,a,b,3,.12,.3,0,.05) for i,(a,b) in enumerate((('#7fa79a','#b4d2c2'),('#dcd6c6','#f4efe2'),('#35597f','#6f97bd'),('#a9542f','#cf7e4c'),('#3a3a40','#62626c')))]; rg=random.Random(8)
    for z in(-.6,2.6,5.8):
        box((17,1.5,.22),(0,7.1,z),wd1,.04)
        for i in range(11):
            x=-7.6+i*1.52; h=rg.uniform(.8,1.9); w=rg.uniform(.38,.62); q=rg.choice((.5,.9,1.15)); ob('pt',lathe(g5_cr([(.001,.0),(w*.6,0),(w,h*.45),(w*q*.75,h*.85),(w*q*.8,h)],6),gl[rg.randrange(5)],32),(x,6.9,z+.11))
    area((-7,-7,7),4,620*k*dim,(1,.82,.60),(0,0,-.5)); area((7,-7,3),4,300*k*dim,(.62,.76,1),(0,0,-.5)); area((0,4.5,8.5),4,420*k*dim,(1,.62,.32),(0,7,2)); area((-5,5,4),3,260*dim,(1,.66,.34),(0,0,0))
def g5_steam(x,y,z,w,h,t,k=.5,sd=0):                      # 모락모락 김
    def f(A,L):
        uv=A('ShaderNodeUVMap'); s=A('ShaderNodeSeparateXYZ'); L(uv.outputs[0],s.inputs[0]); U,V=s.outputs[0],s.outputs[1]; c=A('ShaderNodeCombineXYZ'); L(_mth(A,L,'MULTIPLY',U,1.6),c.inputs[0]); L(_mth(A,L,'SUBTRACT',_mth(A,L,'MULTIPLY',V,1.5),t*.55),c.inputs[1]); c.inputs[2].default_value=sd*5.1+t*.15
        n=_mapr(A,L,_nz(A,L,c.outputs[0],1.7,5,.55),.44,.74,0,1); e1=_mth(A,L,'SUBTRACT',1,_mapr(A,L,_mth(A,L,'ABSOLUTE',_mth(A,L,'SUBTRACT',U,.5),0),.08,.5,0,1)); e2=_mth(A,L,'MULTIPLY',_mapr(A,L,V,0,.2,0,1),_mapr(A,L,V,.35,1,1,0)); e=A('ShaderNodeEmission'); e.inputs[0].default_value=(1,.95,.90,1); L(_mth(A,L,'MULTIPLY',_mth(A,L,'MULTIPLY',n,_mth(A,L,'MULTIPLY',e1,e2)),k),e.inputs[1]); ad=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); return ad.outputs[0]
    quad([(x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h)],emi(('g5st',sd,round(t,3),round(k,2)),f))
def g5_cer(): return T_('g5d','#efe7d6','#fbf7ee',2,.10,.20,0,.02)
def g5_doll(x,z,s,sm_=0):                                  # 겉모습 : 흰 도자기 아이. sm_ : 시원한 얼굴
    W_=g5_cer(); ob('do',lathe([(.001,0)]+g5_prof(),W_,72),(x,0,z)).scale=(s,)*3; P=lambda a,b,c:(x+a*s,b*s,z+c*s); hr=M('#1d1a1c',.25); bl=M('#2b5f9e',.18); ink=M('#241b18',.3)
    g=ob('hr',sph(.60*s,hr,(1,1,1)),P(0,.07,1.84)); 
    for a in(-1,1): ball(P(a*.44,.05,2.30),.20*s,hr); cyl(P(a*.36,.05,2.17),P(a*.41,.05,2.24),.085*s,M('#d4452e',.4)); ball(P(a*.565,0,1.70),.11*s,W_); ball(P(a*.33,-.435,1.60),.085*s,M('#f0a08c',.3),(1,.35,.7))
    ob('ve',lathe(g5_cr([(.915,.34),(.925,.55),(.825,.86),(.60,1.095),(.335,1.24)],8),bl,72),(x,0,z)).scale=(s,)*3
    for z_ in(.52,.80): r_=.945 if z_<.6 else .865; curve([P(r_*math.cos(a),r_*math.sin(a),z_) for a in np.linspace(0,6.2832,73)[:-1]],.022*s,M('#f2d27a',.25,.6),True)
    for a in(-1,1): curve([P(a*.20+.095*math.cos(q),-.555+.02*abs(math.cos(q)),1.77+(.055+.03*sm_)*math.sin(q)) for q in np.linspace(.15,math.pi-.15,14)],.016*s,ink); cyl(P(a*.72,-.35,.98),P(a*.50,-.80,.62),.12*s,bl,.10*s); ball(P(a*.47,-.86,.57),.115*s,W_)
    o_=.045+.045*sm_; curve([P(o_*1.3*math.cos(q),-.560,1.555+o_*math.sin(q)) for q in (np.linspace(0,6.2832,25)[:-1] if sm_>.3 else np.linspace(math.pi,2*math.pi,14))],.016*s,M('#b8402f',.3),sm_>.3)
    cyl(P(.80,0,G5H),P(1.16,0,G5H),.085*s,W_,.075*s); cyl(P(1.155,0,G5H),P(1.168,0,G5H),.052*s,M('#1a0f0a',.6))
def g5_cut(x,z,s,lv=0,lit=1):                              # 반으로 자른 인형 : 뒤쪽 반, 잘린 면, 속의 물
    key=('cut',); W_=g5_cer()
    if key not in _s:
        I=g5_prof(.9); O=g5_prof(); n=36; vs=[(r*math.cos(a),r*math.sin(a),q) for r,q in I for a in np.linspace(0,math.pi,n+1)]; m=n+1; fs=[(j*m+i,(j+1)*m+i,(j+1)*m+i+1,j*m+i+1) for j in range(len(I)-1) for i in range(n)]; a=bpy.data.meshes.new('c1'); a.from_pydata(vs,[],fs); a.shade_smooth(); a.use_fake_user=True
        vs=[];fs=[]
        for sg in(-1,1):
            o=len(vs)
            for (r,q),(r2,q2) in zip(O,I): vs+=[(sg*r,0,q),(sg*r2,0,q2)]
            for j in range(len(O)-1):
                if sg>0 and G5H-.07<(O[j][1]+O[j+1][1])/2<G5H+.07: continue
                fs.append((o+2*j,o+2*j+1,o+2*j+3,o+2*j+2))
            vs+=[(0,0,O[0][1]),(0,0,I[0][1])]; fs.append((len(vs)-2,len(vs)-1,o+1,o)); vs+=[(0,0,O[-1][1]),(0,0,I[-1][1])]; e=o+2*len(O)-2; fs.append((len(vs)-2,len(vs)-1,e+1,e))
        b=bpy.data.meshes.new('c2'); b.from_pydata(vs,[],fs); b.use_fake_user=True; _s[key]=(a,b)
    a,b=_s[key]; o=ob('c1',a,(x,0,z),T_('g5i','#4b3a44','#6a5258',2,.5,.7,0,.05)); o.scale=(s,)*3
    for i in(0,1): o.visible_shadow=False
    ob('c3',lathe([(.001,.076),(.50,.076)],T_('g5i','#4b3a44','#6a5258',2,.5,.7,0,.05),40),(x,0,z)).scale=(s,)*3
    o=ob('c2',b,(x,-.01,z),M('#fff6e6',.5,0,.55)); o.scale=(s,)*3; P=lambda a,c,y=0:(x+a*s,y,z+c*s); hr=M('#1d1a1c',.35)
    for q in(-1,1): ball(P(q*.44,2.30,.25),.20*s,hr); ball(P(q*.60,1.70,.1),.10*s,W_)
    for d in(-1,1): curve([P(.84,G5H+d*.066),P(1.16,G5H+d*.066)],.022*s,M('#fff6e6',.5,0,.55))
    if lv>.085:
        q=[v for v in np.linspace(.077,lv,26)]; vs=[(-g5_hw(v),0,v) for v in q]+[(g5_hw(v),0,v) for v in q[::-1]]; me=bpy.data.meshes.new('wa'); me.from_pydata(vs,[],[tuple(range(len(vs)))]); o=ob('wa',me,(x,-.02,z),M((.02,.30,.85),.2,0,.75)); o.scale=(s,)*3; h=g5_hw(lv); curve([P(-h+.02,lv,-.04),P(h-.02,lv,-.04)],.020*s,M((.45,.85,1),.2,0,2.0))
def g5_gas(x,z,s,S_,t,tail=1):                             # 공기 입자 : 하나(0번)가 PARKTICLE
    f=min(len(S_)-1,max(0,int(round(t*FPS)))); P,V,G=S_[f]; m=M('#ffe08a',.3,0,1.0); tl=M('#c98a2a',.5,0,.5)
    for i in range(len(P)):
        p=(x+P[i][0]*s,-.14,z+P[i][1]*s)
        if G[i]>=0 and f/FPS-G[i]>.45: continue
        if G[i]<0 and tail:
            v=V[i]*s*.11*tail; a=(p[0]-v[0],-.08,p[2]-v[1]); cyl(a,(p[0],-.08,p[2]),.003,tl,.045*s,n=10)
        if i==0: jball(p,.105*s,t*3,0); L=bpy.data.lights.new('pl','POINT'); L.energy=5; L.color=(1,.4,.1); ob('pl',L,(p[0],-.9,p[2]))
        else: ball(p,.062*s,m)
    return P,G
def g5_bath(z0,z1,w,col,col2,key,ice=False,t=0):           # 유리 수조 (앞면이 트인 그림)
    def f(A,L):
        uv=A('ShaderNodeUVMap'); s=A('ShaderNodeSeparateXYZ'); L(uv.outputs[0],s.inputs[0]); e=A('ShaderNodeEmission'); L(ramp(A,L,s.outputs[1],((0,col2),(1,col))).outputs[0],e.inputs[0]); e.inputs[1].default_value=1; return e.outputs[0]
    quad([(-w/2-.1,2.6,z0),(w/2+.1,2.6,z0),(w/2+.1,2.6,z1),(-w/2-.1,2.6,z1)],emi(('bath',key),f)); g=clear((.93,.98,1),.34); fr=M('#cfe8ff',.2,0,.8)
    for a in(-1,1): box((.14,4.6,z1-z0+.7),(a*(w/2+.07),.35,(z0+z1)/2+.35),g,.03); curve([(a*(w/2+.07),-1.95,z0-.1),(a*(w/2+.07),-1.95,z1+.7)],.03,fr)
    box((w+.4,4.8,.16),(0,.35,z0-.08),T_('g5b','#3a4756','#5f6f80',2,.3,.5,.6,.05),.03); n=60; curve([(-w/2+w*i/n,-1.9,z1+.035*math.sin(i*.55+t*3)) for i in range(n+1)],.035,M((.70,.92,1),.2,0,1.5))
    quad([(-w/2,-1.9,z1),(w/2,-1.9,z1),(w/2,2.6,z1),(-w/2,2.6,z1)],M(col,.15,0,.6))
    if ice:
        rg=random.Random(4); m=clear((.90,.97,1),.55,.16,(.75,.92,1))
        for i in range(8): x_=-w/2+.75+i*(w-1.5)/7; box((rg.uniform(.6,.85),.75,rg.uniform(.55,.75)),(x_,rg.uniform(-1.2,-.3),z1-.12+.05*math.sin(t*2+i)),m,.10,rot=(rg.uniform(-.3,.3),rg.uniform(-.4,.4)+.05*math.sin(t*2+i*2),rg.uniform(-.5,.5)))
def g5_kettle(x,z,tilt,s=1.0,pour=None,t=0):              # 구리 주전자. 기울이면 주둥이에서 물이 나온다. 돌려줌 : 주둥이 끝
    e=bpy.data.objects.new('ke',None); S.collection.objects.link(e); e.location=(x,0,z); e.rotation_euler=(0,-tilt,0); e.scale=(s,)*3; cp=T_('g5k','#a04a22','#d98a52',2,.16,.30,.95,.04); dk=M('#2a1a12',.4); br=M('#d8a24a',.22,1)
    ob('k1',lathe([(.001,-.75)]+g5_cr([(.80,-.75),(1.02,-.55),(1.08,-.1),(.90,.40),(.50,.66)],8)+[(.50,.70),(.44,.78),(.001,.86)],cp,64),parent=e); ob('k2',sph(.12,dk),(0,0,.94),parent=e)
    for o,r in((curve([(.9*-1-.0,0,-.15),(-1.25,0,.05),(-1.50,0,.38),(-1.72,0,.62)],.14,cp,parent=e),0),): pass
    curve([(.45*math.cos(a)*1.9,0,.55+1.0*math.sin(a)) for a in np.linspace(.1,math.pi-.1,26)],.075,dk,parent=e); curve([(1.0*math.cos(a),1.0*math.sin(a),-.42) for a in np.linspace(0,6.2832,65)[:-1]],.03,br,True,e)
    c,s_=math.cos(tilt),math.sin(tilt); a,b=-1.74*s,.64*s; return x+a*c-b*s_,z+b*c+a*s_
def g5_pour(p,q,t,u=1):                                    # 쏟아지는 물줄기 p → 머리 q, 몸을 타고 흐르는 물
    n=24; L_=[(p[0]+(q[0]-p[0])*(1-(1-i/n)**2)**.9,-.02+.012*math.sin(i*1.1-t*30),p[2]+(q[2]-p[2])*(i/n)**1.35) for i in range(n+1)]; L_=L_[:max(2,int(len(L_)*min(1,u)))]; curve(L_,.10,g5_wm()); curve([(a+.03,b-.07,c) for a,b,c in L_],.03,M((.8,.95,1),.1,0,1.0))
def g5_wm(): return clear((.50,.80,1),.45,.38,(.25,.62,1))
def g5_wet(x,z,s,t,u):                                     # 겉을 타고 내려가는 뜨거운 물
    O=g5_prof(); rg=random.Random(3)
    zb=2.30-2.24*min(1,u*1.15); L=[(r+.022+.008*math.sin(q*20+t*22),q) for r,q in O if q>=zb]
    if len(L)>2: ob('we',lathe(L,clear((.80,.93,1),.42,.10,(.55,.82,1)),56),(x,0,z)).scale=(s,)*3
    for i in range(7):
        a=math.pi+math.pi*(i+.5)/7; ph=rg.uniform(0,1); L_=[]; z1=2.29-2.2*min(1,u*1.3+ph*.15)
        for q in np.linspace(2.28,max(.05,z1),26): r=float(np.interp(q,[p[1] for p in O],[p[0] for p in O]))+.055*(1 if q>1.35 else 1.0)+.006*math.sin(q*16+t*16+i); L_.append((x+r*s*math.cos(a+.05*math.sin(q*6+i)),r*s*math.sin(a+.05*math.sin(q*6+i)),z+q*s))
        if len(L_)>2 and u>.03: curve(L_,.026+.016*ph,g5_wm())
def g5_jet(a,zl,t,T0,T1=99,vx=3.2,vz=.9,r=.085):            # 구멍에서 뿜는 물줄기 (T0 부터). zl : 떨어지는 높이
    G_=6.5; w=min(t,T1)-T0
    if t<T0: return None
    tl=(vz+math.sqrt(vz*vz+2*G_*(a[2]-zl)))/G_; q0=max(0,t-T1); q1=min(t-T0,tl); f=lambda q:(a[0]+vx*q,a[1],a[2]+vz*q-G_*q*q/2)
    if q1-q0<.02: return f(tl) if t-T0>tl else None
    n=30; L_=[f(q0+(q1-q0)*i/n) for i in range(n+1)]; L_=[(x,y+.02*math.sin(i*1.3-t*35),z+.015*math.sin(i*1.7-t*40)) for i,(x,y,z) in enumerate(L_)]; curve(L_,r,g5_wm()); curve([(x-.01,y-r*.8,z+.03) for x,y,z in L_],r*.35,M((.85,.96,1),.1,0,1.1)); rg=random.Random(int(t*FPS))
    if t-T0>=tl:
        x,y,z=f(tl)
        for i in range(12): b=rg.uniform(0,6.28); d=rg.uniform(.05,.55); ball((x+d*math.cos(b),y+d*math.sin(b)*.6,z+rg.uniform(.02,.55)*(1-d)),rg.choice((.03,.045,.06)),g5_wm())
        return f(tl)
def g5_basin(x,z,lv):                                      # 놋대야
    br=T_('g5br','#a9742c','#e3b65c',2,.14,.28,.95,.03); ob('ba',lathe([(.001,0),(.85,0)]+g5_cr([(.9,.02),(1.18,.30),(1.32,.66),(1.46,.74)],6)+[(1.46,.79),(1.30,.72),(1.14,.32),(.85,.07),(.001,.07)],br,64),(x,0,z)); r=float(np.interp(lv,(.07,.32,.72),(.85,1.14,1.30))); cyl((x,0,z+lv-.02),(x,0,z+lv),r,M((.05,.34,.62),.06,0,.10))
def g5_stand(x,z,h=1.3): 
    w=T_('g5sd','#6b3c1b','#b87b43',2,.3,.5,0,.15,7,None,(.4,2,2)); box((2.7,2.2,.24),(x,0,z+h-.12),w,.05)
    for a in(-1,1): box((.24,1.9,h-.2),(x+a*1.05,0,z+(h-.2)/2),w,.04)
def gas5(t):
    zf=-3.9; Z5=g5_level(1-30/36*278/293)
    if t<s0(2)-.2:                                        # 뜨거운 물을 부었더니, 쉬~
        g5_shop(t,zf); H_=1.50; x,z,s=-.95,zf+H_,1.64; g5_stand(x,zf,H_); TJ=C5('*뜨거운 물*')+1.12; TP=C5('*뜨거운 물*')+.10; g5_doll(x,z,s,ease(t,TJ,TJ+.2)); T1=.92; h=(x+1.17*s,-.05,z+G5H*s); q=opening(t,(-2.35,-6,2.52),.0128,h,T1,.09)
        if q: jball(q[0],q[1],q[2],0)
        puff((h[0],-.2,h[2]),.30,(t-T1+.05)/.35); g5_basin(3.05,zf,.16+.26*ease(t,TJ+.4,s0(2)))
        u=ease(t,TP-1.0,TP-.2); tl=.95*ease(t,TP-.45,TP+.05); kx=x+2.0+5*(1-u); kz=z+2.32*s+1.55; a,b=g5_kettle(kx,kz,tl,1.0); 
        if t>TP: g5_pour((a,0,b),(x+.05,-.1,z+2.30*s),t,(t-TP)/.16); g5_wet(x,z,s,t,(t-TP-.14)/.7); g5_steam(x,-1.9,z+.9*s,5.2,5.2,t,.42*ease(t,TP+.2,TP+1))
        e=g5_jet((h[0],0,h[2]),zf+.45,t,TJ,vx=3.3)
        k_=pop(t,TJ+.05)
        if k_: tag('쉬~!',(h[0]+1.35,-.4,h[2]+1.45),128,'#8fd0ff',min(1,k_),max(.05,k_)*(1+.03*math.sin(t*22)))
        for s_,T,dx in(('건전지 없음',.62,-4.1),('펌프 없음',1.02,-4.1)):
            k_=pop(t,T)
            if k_: tag(s_,(dx,-1.2,-.75-.85*(T>.9)),62,'#ffffff',min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(t/5),-17.3,.9),(0,0,.25),56)
    elif t<s0(4)-.25:                                     # 담그기 : 뜨거운 물 → 찬물 (속을 잘라 본 모습)
        g5_shop(t,-4.0,.55,.55); hot=t<s0(3)-.2; a=s0(2)-.2 if hot else s0(3)-.2; w=t-a; s=2.25; x,z=-.35,-3.20; w_=8.6; z1=2.85
        D=s0(3)-s0(2) if hot else s0(4)-s0(3); z=z+(4.2 if False else 0)+1.6*(1-ease(w,0,.45)) ; h=(x+1.16*s,0,z+G5H*s)
        if hot:
            g5_bath(-3.42,z1,w_,(.045,.21,.27),(.40,.085,.02),'h',t=t); T2=C5('일부가 구멍'); LV=[T2-a-.25+.42*i for i in range(6)]; S_=g5_sim('hot',36,D+.3,lambda q:.42+.62*sm((q-.5)/2.2),lambda q:.075,7,LV); g5_cut(x,z,s); P,G=g5_gas(x,z,s,S_,w)
            for i,g in enumerate(G):                       # 나간 공기는 거품이 되어 떠오른다
                if g>=0 and w-g>.45:
                    q=w-g-.45; zz=h[2]+2.1*q+.9*q*q
                    if zz<z1-.1: ball((h[0]+.25+.35*sm(q*2)+.10*math.sin(q*9+i),-.2,zz),.20+.05*sm(q),clear((.95,.98,1),.45,.18,(1,.9,.7))); ball((h[0]+.25+.35*sm(q*2)+.10*math.sin(q*9+i),-.2,zz),.085,M('#ffe08a',.3,0,1.0))
            g5_steam(-1.5,-2.2,z1-.1,5,3.2,t,.35,1); g5_steam(2,-2.1,z1-.1,4.5,2.8,t,.3,2); tag('뜨거운 물',(-2.75,-2.0,z1-.55),76,'#ffb37a')
            k_=pop(t,C5('인형 속 공기')+.9)
            if k_: tag('공기 부피 커짐',(-.35,-2,z1+1.15),92,'#ffd60a',min(1,k_),max(.05,k_))
            k_=pop(t,T2+.05)
            if k_: garrow2=arrow((h[0]+.05,-.5,h[2]-.42),(h[0]+1.35,-.5,h[2]-.42),M((1,.62,.03),.4,0,1.5),.11); tag('공기 일부',(h[0]+.55,-.6,h[2]-.92),62,'#ffe08a',min(1,k_),max(.05,k_))
        else:
            g5_bath(-3.42,z1,w_,(.03,.20,.42),(.008,.055,.18),'c',True,t); T2=C5('*물이*')-.1; f=lambda q:.075+(Z5-.075)*sm((q+a-C5('공기의 부피가/*줄')+.1)/2.9); S_=g5_sim('cold',30,D+.3,lambda q:1.0-.66*sm((q-.35)/2.0),lambda q:f(q),9); g5_cut(x,z,s,f(w)); g5_gas(x,z,s,S_,w)
            for i in range(14):                            # 첨벙
                q=w-.18; v=1.6+(i%4)*.55; zz=z1+v*q*2-6*q*q; 
                if 0<q and zz>z1-.05: ball((x+(i-6.5)*.34*(1+q),-1.95,zz),.07,g5_wm())
            tag('찬물',(-3.05,-2.0,z1-.85),80,'#9fdcff'); k_=pop(t,C5('공기의 부피가/*줄')+.55)
            if k_: tag('공기 부피 줄어듦',(-.1,-2,z1+1.25),92,'#ffd60a',min(1,k_),max(.05,k_))
            if f(w)>.09 and f(w)<Z5-.002:
                for i in range(3): q=(t*1.3+i/3)%1; xx=h[0]+1.45-1.9*q; ball((xx,-.3,h[2]),.09,M((.35,.78,1),.3,0,1.3))
            k_=pop(t,T2)
            if k_: arrow((h[0]+1.55,-.5,h[2]-.42),(h[0]+.15,-.5,h[2]-.42),M((.10,.52,1),.4,0,1.5),.12); tag('물',(h[0]+.85,-.6,h[2]-.95),80,'#8fd0ff',min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(w/D),-17.4+.5*sm(w/D),.5),(0,0,-.05),56)
    elif t<s0(5)-.25:                                     # 머리에 붓기 : 공기가 물을 밀어낸다
        a=s0(4)-.25; w=t-a; D=s0(5)-s0(4); g5_shop(t,zf,.75,.8); H_=1.35; s=2.05; x,z=-1.05,zf+H_; g5_stand(x,zf,H_); TP=C5('꺼내서')+.75; TJ=C5('공기의 부피가/다시')+.10; T2=s0(5)-.3; f=lambda q:Z5-(Z5-G5H+.02)*sm((q+a-TJ)/(T2-TJ)*.93); h=(x+1.16*s,0,z+G5H*s)
        S_=g5_sim('pour',30,D+.3,lambda q:.34+.74*sm((q+a-TP-.2)/1.6),f,12); g5_cut(x,z,s,f(w)); g5_gas(x,z,s,S_,w); g5_basin(3.15,zf,.14+.30*ease(t,TJ+.3,T2))
        u=ease(t,TP-.95,TP-.2); tl=.95*ease(t,TP-.45,TP+.05); a_,b_=g5_kettle(x+2.0+5*(1-u),z+2.32*s+1.55,tl)
        if t>TP:
            g5_pour((a_,0,b_),(x+.05,-.1,z+2.32*s),t,(t-TP)/.16); O=g5_prof(); uu=min(1,(t-TP-.14)/.7)
            for sg in(-1,1):
                if uu>.05: curve([(x+sg*(r+.035+.006*math.sin(q*15+t*15))*s,-.03,z+q*s) for r,q in O[::-1] if q>2.29-2.25*uu and not(sg>0 and abs(q-G5H)<.10)] or [(x,0,z),(x,0,z+.01)],.045,g5_wm())
            g5_steam(x,-1.9,z+1.1*s,5.4,4.6,t,.34*ease(t,TP+.2,TP+1))
        g5_jet((h[0],0,h[2]),zf+.42,t,TJ,vx=3.0); zz=z+f(w)*s
        k_=pop(t,TJ+.05)
        if k_:
            for dx in(-.95,0,.95): arrow((x+dx,-.55,zz+.20+1.15*min(1,k_)),(x+dx,-.55,zz+.14),M((.95,.030,.018),.4,0,1.2),.085)
            tag('공기 부피 커짐',(-.1,-1.2,5.0),100,'#ffd60a',min(1,k_),max(.05,k_))
        k_=pop(t,C5('물을 *밀어'))
        if k_: tag('밀어냄!',(2.55,-.6,h[2]+1.55),100,'#ff8a78',min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(w/D),-17.3,.6),(0,0,.0),56)
    elif t<s0(6)-.3:                                      # 입자로 : 같은 수, 같은 크기, 더 빠르게, 더 멀리
        a=s0(5)-.25; w=t-a; D=s0(6)-s0(5); g3_lab(-4.6,.45); T2=C5('더 *빨라'); W_=3.4; zb=-3.05; h0=2.75; hc=lambda q:h0; hh=lambda q:h0*(1+.27*sm((q+a-T2-.1)/1.5)); vc=lambda q:1.15; vh=lambda q:1.15+1.9*sm((q+a-T2+.15)/.9)
        fr=clear((.93,.98,1),.34); st=T_('g5p','#98a1ab','#d2d9e0',5,.18,.32,.60,.03)
        for xx,key,hf,vf,nm,c in((-2.15,'L',hc,vc,'낮은 온도','#9fdcff'),(2.15,'R',hh,vh,'높은 온도','#ffb37a')):
            S_=g5_box(key,14,W_,hf,vf,D+.4,21); P,V=S_[min(len(S_)-1,int(round(w*FPS)))]; H_=hf(w); hot=key=='R'; g=sm((t-T2+.3)/.8) if hot else 0
            box((W_+.1,.05,H_+.05),(xx,.42,zb+H_/2),M((.010+.06*g,.020,.040-.02*g),.35,.2),.01)
            for q in(-1,1): box((.10,.9,5.2),(xx+q*(W_/2+.06),0,zb+2.6),fr,.02); curve([(xx+q*(W_/2+.06),-.44,zb),(xx+q*(W_/2+.06),-.44,zb+5.2)],.024,M((.30,.75,1),.2,0,.9))
            box((W_+.35,1.05,.22),(xx,0,zb-.13),T_('g5pb','#b9853a','#e0b05a',3,.18,.34,.95,.02),.04); box((W_-.02,.9,.26),(xx,0,zb+H_+.14),st,.04); cyl((xx,0,zb+H_+.26),(xx,0,zb+H_+.75),.15,st)
            for i in range(len(P)):
                p=(xx+P[i][0],0,zb+P[i][1]); v=V[i]*.10; cyl((p[0]-v[0],.05,p[2]-v[1]),(p[0],.05,p[2]),.004,M('#c98a2a',.5,0,.5),.11,n=10)
                if i==3: jball(p,.17,t*2.5,0); L=bpy.data.lights.new('pl','POINT'); L.energy=5; L.color=(1,.4,.1); ob('pl',L,(p[0],-.7,p[2]))
                else: ball(p,.17,M('#ffe08a',.3,0,.8))
            if hot and g>.02: box((W_,.8,.10),(xx,0,zb-.32),M((1,.20,.03),.4,0,round(4*g,1)),.03)
            tag(nm if (not hot or g>.3) else '같은 온도',(xx,-.75,zb-.95),66,c if (not hot or g>.3) else '#9fdcff')
        for i in range(24): x_=-4.0+i*.34; (box((.20,.04,.05),(x_,-.5,zb+h0),M((1,.84,.04),.4,0,1.2),.01) if t>T2 else None)
        k_=pop(t,a+.45)
        if k_ and t<T2: tag('입자 수도 크기도 같아',(0,-.6,zb+h0+2.2),78,'#ffffff',min(1,k_)*(1-ease(t,T2-.15,T2)),max(.05,k_))
        k_=pop(t,T2+.15); T3=C5('기체는')
        if k_ and t<T3: tag('더 빠르게, 더 멀리',(0,-.6,zb+h0+3.0),90,'#ffd60a',min(1,k_)*(1-ease(t,T3-.15,T3)),max(.05,k_))
        k_=pop(t,T3+.1)
        if k_: tag('온도 ↑  부피 ↑',(0,-.6,zb+h0+3.0),112,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/D),-17.2,.9),(0,0,-.10),56)
    else:                                                 # 예고 : 10 ℃씩 올리면
        u=t-s0(6)+.3; g5_shop(t,zf,.9); K=[C5('다음 시간')+.75+.55*i for i in range(3)]; n=sum(ease(t,k,k+.25) for k in K); gl=clear((.93,.98,1),.34); x=-1.9; z0=zf+.75
        ob('tb',lathe([(.34,z0),(.34,z0+5.5)]+[(.34*math.cos(q),z0+5.5+.34*math.sin(q)) for q in np.linspace(0,1.57,10)],gl,40),(x,0,0)); ball((x,0,z0-.1),.58,M((.9,.03,.02),.15,0,.5)); hh=1.1+1.05*n; cyl((x,0,z0),(x,0,z0+hh),.17,M((.9,.03,.02),.15,0,.9))
        for i in range(21):
            z=z0+.05+i*.2625; 
            if z>z0+.9: box((.30 if i%4==0 else .17,.03,.035),(x+.52,-.1,z),M('#f4efe2',.5,0,.8),.005)
        for i in range(4):
            on=n>=i-.3; tag('%d ℃'%(20+10*i),(x+1.62,-.3,z0+1.1+1.05*i),66,'#ffd60a' if on else '#8d97a3',1 if on else .55)
        z=zf+.02; X=2.35; ob('fl',lathe(g5_cr([(1.05,.0),(1.30,.22),(1.28,.7),(.75,1.7),(.34,2.35),(.34,3.1)],8),gl,56),(X,0,z)); cyl((X,0,z+3.0),(X,0,z+3.28),.37,M('#3a2a22',.7)); rg=random.Random(2)
        for i in range(8):
            q=u*(1.2+.5*n)*.9+i*2.1; p=(X+.72*math.sin(q*1.3+i),-.1,z+.75+.42*math.sin(q*1.7+i*1.9)); (jball(p,.20,t*2.5,0) if i==0 else ball(p,.14,M('#ffe08a',.3,0,.9)))
        k_=pop(t,C5('부피는 *얼마')+.1)
        if k_: tag('?',(X,-.6,z+4.55),210,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/3.6),-17.2,.7),(0,0,.05),56)
def g5_box(key,n,w,hf,vf,T,seed):                          # 피스톤 상자 속 입자 : 벽, 피스톤, 입자끼리 부딪힘
    key=('bx',key)
    if key in _g5: return _g5[key]
    rg=np.random.default_rng(seed); r=.17; P=[]; h=hf(0)
    while len(P)<n:
        p=rg.uniform((-w/2+r,r),(w/2-r,h-r))
        if all(np.hypot(*(p-q))>2.3*r for q in P): P.append(p)
    P=np.array(P); a=rg.uniform(0,6.283,n); V=np.c_[np.cos(a),np.sin(a)]*rg.uniform(.7,1.3,n)[:,None]; out=[]; sub=14; dt=1/FPS/sub
    for f in range(int(T*FPS)+3):
        out.append((P.copy(),V*vf(f/FPS)))
        for s_ in range(sub):
            t=f/FPS+s_*dt; h=hf(t); P=P+V*vf(t)*dt
            for k,lo,hi in((0,-w/2+r,w/2-r),(1,r,h-r)): V[:,k]=np.where(P[:,k]<lo,np.abs(V[:,k]),np.where(P[:,k]>hi,-np.abs(V[:,k]),V[:,k])); P[:,k]=np.clip(P[:,k],lo,hi)
            for i in range(n):
                for j in range(i):
                    d=P[i]-P[j]; L=math.hypot(*d)
                    if L<2*r:
                        N=d/max(L,1e-6); k=(V[i]-V[j])@N; P[i]+=N*(2*r-L)/2; P[j]-=N*(2*r-L)/2
                        if k<0: V[i]=V[i]-k*N; V[j]=V[j]+k*N
    _g5[key]=out; return out
SC['gas5']=dict(f=gas5)
# <<< gas5
# >>> heat7
# ================= 열 7 열팽창 : 겨울과 여름의 바다 다리. PARKTICLE 은 다리 속 금속 입자 =================
def CH(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def _mx(a,b,u): return tuple(lerp(x,y,u) for x,y in zip(a,b))
def h7_world(t,w,zs=-3.3):                                 # w 0 겨울 → 1 여름 : 하늘, 바다, 산, 눈, 해
    w=round(w,3); bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(*_mx((.46,.54,.66),(.38,.60,.90),w),1); bg.inputs[1].default_value=.42
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[2],-4,42,0,1),((0,_mx((.50,.56,.64),(.62,.80,.88),w)),(.35,_mx((.26,.33,.44),(.15,.47,.80),w)),(1,_mx((.10,.15,.25),(.02,.17,.50),w)))); c=A('ShaderNodeVectorMath'); c.operation='MULTIPLY'; c.inputs[1].default_value=(.045,1,.13); L(g.outputs['Position'],c.inputs[0]); n=_mapr(A,L,_nz(A,L,c.outputs[0],1.5,8,.6),.50,.74,0,.55); m=A('ShaderNodeMix'); m.data_type='RGBA'; L(n,m.inputs[0]); L(r.outputs[0],m.inputs[6]); m.inputs[7].default_value=(*_mx((.52,.56,.62),(.92,.94,.96),w),1); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.85; L(m.outputs[2],e.inputs[0]); return e.outputs[0]
    quad([(-90,80,-20),(90,80,-20),(90,80,70),(-90,80,70)],emi(('h7s',w),f))
    m,n,b,A,L=nodes('h7w'); g=A('ShaderNodeNewGeometry'); no=A('ShaderNodeTexNoise'); no.noise_dimensions='4D'; no.inputs['Scale'].default_value=.9; no.inputs['Detail'].default_value=7; no.inputs['W'].default_value=t*.30; mp=A('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.8,.5,1); L(g.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],no.inputs['Vector']); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.35; L(no.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); b.inputs['Base Color'].default_value=(*_mx((.030,.065,.095),(.004,.13,.20),w),1); b.inputs['Roughness'].default_value=.10
    quad([(-95,-25,zs),(95,-25,zs),(95,79,zs),(-95,79,zs)],m)
    gr=mat('h7g',_mx((.62,.68,.76),(.07,.24,.06),w),.9)
    for y,h,ph in((66,9,0),(54,5.5,2.0)): grid(-80,80,[y,y+5,y+11],120,lambda X,Y,h=h,ph=ph,y=y:zs-1+np.where(Y<y+1,0,h*(.55+.30*np.sin(X*.11+ph)+.22*np.sin(X*.27+ph*3)+.06*np.sin(X*.9+ph))),gr)
    L_=bpy.data.lights.new('sn','SUN'); L_.energy=lerp(1.5,3.9,w); L_.angle=lerp(.5,.03,w); L_.color=_mx((.80,.88,1),(1,.90,.72),w); ob('sn',L_).rotation_euler=Vector((.55,.62,-.85)).to_track_quat('-Z','Y').to_euler()
    if w<.98:
        rg=random.Random(4); sn=M('#ffffff',.6,0,.9); k=1-w
        for i in range(110): x=rg.uniform(-6,6)+.3*math.sin(t*1.1+i); y=rg.uniform(-7,5); z=7.5-((rg.uniform(0,13)+t*rg.uniform(1.0,1.7))%13); ball((x,y,z),rg.choice((.03,.045,.06))*(1 if k>.5 else .5+k),sn) if rg.random()<k*1.3 else None
def h7_pier(x,zt,zs=-3.3,w=.9):
    c=T_('h7c','#8a8d90','#b7b8b6',2,.7,.9,0,.15); box((w,2.3,zt-zs+2.6),(x,0,(zt+zs-2.6)/2),c,.08); box((w+.35,2.7,.34),(x,0,zt-.17),c,.06)
def h7_road(x0,x1,zt,c=None,snow=0):                       # 길판 : 아스팔트와 난간
    L_=x1-x0; x=(x0+x1)/2; box((L_,2.5,.26),(x,0,zt-.13),c or T_('h7c','#8a8d90','#b7b8b6',2,.7,.9,0,.15),.03); box((L_-.02,2.1,.05),(x,0,zt+.02),T_('h7a','#22252a','#363a40',6,.8,.95,0,.2),.01)
    if snow>.03: box((L_-.06,2.3,.10*snow+.01),(x,.02,zt+.05+.05*snow),M('#f4f8ff',.8),.03)
def h7_bridge(x0,L_,zt,snow=0,u=0,rail=True):             # 쇠다리 : 모든 부재가 같은 비율로 늘어난다
    st=T_('h7st','#b23a22','#d65a36',3,.32,.5,.35,.06); rv=M('#e9dfd2',.4,.6); h=1.35; n=7
    h7_road(x0,x0+L_,zt,st,snow)
    for y in(-1.15,1.15):
        for z in(zt-.36,zt-.30-h): box((L_,.20,.20),(x0+L_/2,y,z),st,.02)
        for i in range(n+1):
            x=x0+.1+(L_-.2)*i/n; box((.15,.16,h),(x,y,zt-.33-h/2),st,.015)
            if i<n: a=(x,y,zt-.36) if i%2==0 else (x,y,zt-.30-h); x2=x0+.1+(L_-.2)*(i+1)/n; b=(x2,y,zt-.30-h) if i%2==0 else (x2,y,zt-.36); cyl(a,b,.065,st,n=10)
            if y<0: [ball((x,y-.11,z),.05,rv) for z in(zt-.36,zt-.30-h)]
        if rail:
            for z in(.28,.52): cyl((x0+.03,y,zt+z),(x0+L_-.03,y,zt+z),.028,M('#e7ecf0',.35,.3),n=8)
            for i in range(13): x=x0+.05+(L_-.1)*i/12; cyl((x,y,zt),(x,y,zt+.54),.03,M('#e7ecf0',.35,.3),n=8)
def h7_atom(p,r,m,i,pk,spin=0):
    if i==pk: jball(p,r,spin,0); L=bpy.data.lights.new('pl','POINT'); L.energy=16*r/.4; L.color=(1,.4,.1); ob('pl',L,(p[0],p[1]-r-.9,p[2]))
    else: ball(p,r,m)
def h7_jig(i,t,a):                                         # 제자리에서 떨기
    q=lambda f,p:math.sin(t*f+p); return a*(.62*q(23+i%5,i*2.1)+.38*q(37+i%7,i*1.3)),a*(.62*q(25+i%4,i*3.7)+.38*q(33+i%6,i*.9))
def h7_therm(x,z,h,u):                                     # 작은 온도계
    gl=clear((.93,.98,1),.34); rd=M((.9,.03,.02),.15,0,.9); tube(z,z+h,.20,gl,x,-.6); ball((x,-.6,z-.12),.34,rd); cyl((x,-.6,z),(x,-.6,z+h*(.16+.70*u)),.11,rd)
    for i in range(9): box((.16,.03,.03),(x-.34,-.6,z+h*(.12+.095*i)),M('#f4efe2',.5,0,.8),.004)
def heat7(t):
    yl='#ffd60a'; YM=M((1,.72,.03),.4,0,1.5)
    if t<s0(3)-.2 and t<s0(2)-.2:                         # 겨울 → 여름 : 다리가 길어진다 (눈에 보이게 키움)
        w=ease(t,1.05,2.0); E=ease(t,1.35,2.45); zt=-.35; x0=-3.75; L0=6.55; L_=L0+.95*E; h7_world(t,w); sn=1-w
        h7_pier(x0+.1,zt-1.72); h7_pier(3.25,zt-1.72); h7_road(-12,x0-.06,zt,snow=sn); box((2.2,2.5,8),(-4.95-1.0,0,zt-4.1),T_('h7c','#8a8d90','#b7b8b6',2,.7,.9,0,.15),.05); h7_road(4.25,12,zt,snow=sn); box((6,2.5,8),(7.35,0,zt-4.1),T_('h7c','#8a8d90','#b7b8b6',2,.7,.9,0,.15),.05)
        h7_bridge(x0,L_,zt,sn); T1=.90; tg=(-.55,-.9,zt+.34); q=opening(t,(-2.35,-6,2.52),.0128,tg,T1,.30)
        if q: jball(q[0],q[1],q[2],0)
        else:
            v=ease(t,T1+.05,T1+.5); jball((tg[0]+.02,lerp(-.9,-1.32,v),lerp(zt+.34,zt-.36,v)),.27,0,0); puff((tg[0],-1.3,zt-.3),.5,(t-T1-.25)/.4)
        if t>1.35:                                         # 겨울 때의 끝
            for i in range(11): box((.055,.05,.20),(x0+L0,-1.45,zt-1.75+i*.33),M('#ffffff',.5,0,1.6),.01)
        k_=pop(t,.25)
        if k_ and t<1.5: tag('겨울',(-3.3,-1,1.25),104,'#bfe3ff',min(1,k_)*(1-ease(t,1.38,1.5)),max(.05,k_))
        k_=pop(t,1.5)
        if k_: tag('여름',(-3.3,-1,1.25),104,'#ffb37a',min(1,k_),max(.05,k_))
        if E>.35: arrow((x0+L0+.06,-1.55,zt-2.15),(x0+L_,-1.55,zt-2.15),YM,.07)
        k_=pop(t,CH('겨울보다')+.45)
        if k_: tag('길어졌다!',(2.85,-1.5,1.25),96,yl,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(t/5),-17.2,1.1),(0,0,.15),56)
    elif t<s0(4)-.2:                                      # 쇠 속 : 떨림이 커지고, 사이가 멀어진다
        a=s0(2)-.2; u=t-a; TH=CH('온도가'); TS=CH('그러면서'); TZ=CH('입자가 커진'); h=ease(t,TH,TH+2.2); g=ease(t,TS+.1,TS+2.0); nolink((.02,.025,.04)); hq=round(h,2)
        def f(A,L):
            tc=A('ShaderNodeNewGeometry'); d=A('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(0,6,-.2); L(tc.outputs['Position'],d.inputs[0]); e=A('ShaderNodeEmission'); L(ramp(A,L,_mapr(A,L,d.outputs['Value'],0,11,0,1),((0,_mx((.03,.13,.30),(.20,.035,.022),hq)),(1,_mx((.004,.012,.04),(.030,.005,.006),hq)))).outputs[0],e.inputs[0]); return e.outputs[0]
        quad([(-20,6,-20),(20,6,-20),(20,6,20),(-20,6,20)],emi(('h7b',hq),f)); area((-6,-8,7),4,620,_mx((.85,.93,1),(1,.84,.66),h),(0,0,0)); area((7,-7,-2),4,260,_mx((.45,.65,1),(1,.45,.2),h),(0,0,0))
        m=T_('h7at','#b9c4cf','#e6edf3',2,.22,.36,.35,.03); nx,nz=6,5; d=1.24*(1+.15*g); r=.47; A_=.028+.088*h; cz=-.15; zoom=ease(u,0,.55)
        for i in range(nx*nz):
            c,q=i%nx,i//nx; jx,jz=h7_jig(i,t,A_); p=((c-(nx-1)/2)*d+jx,0,cz+(q-(nz-1)/2)*d+jz); h7_atom(p,r,m,i,15,t*.6)
            if h>.25:                                      # 떨림 표시
                for s_ in(-1,1): curve([(p[0]-jx+(r+.10)*math.cos(b),-.1,p[2]-jz+(r+.10)*math.sin(b)) for b in np.linspace(-.34,.34,7)+(0 if s_>0 else math.pi)],.016,M((1,.80,.45),.4,0,round(1.4*h,1)))
        if g>.02:                                          # 처음 크기
            X,Z=(nx-1)/2*1.24+.56,(nz-1)/2*1.24+.56
            for s_ in(-1,1):
                for i in range(18): x=-X+2*X*(i+.5)/18; box((.20,.04,.05),(x,-.55,cz+s_*Z),M('#ffffff',.5,0,1.3),.01); 
                for i in range(15): z=-Z+2*Z*(i+.5)/15; box((.05,.04,.20),(s_*X,-.55,cz+z),M('#ffffff',.5,0,1.3),.01)
        k_=pop(t,TH+.1)
        if k_ and t<TS: tag('온도 ↑',(0,-.6,4.35),112,'#ffb37a',min(1,k_)*(1-ease(t,TS-.15,TS)),max(.05,k_))
        k_=pop(t,TS+.75)
        if k_ and t<TZ: tag('사이가 멀어져!',(0,-.6,4.35),108,yl,min(1,k_)*(1-ease(t,TZ-.15,TZ)),max(.05,k_))
        k_=pop(t,TZ+.1)
        if k_: tag('입자 크기는 그대로!',(0,-.6,4.35),104,'#ffffff',min(1,k_),max(.05,k_))
        if t<TH and u>.35: tag('쇠 입자',(0,-.6,4.35),96,'#dfe9f5',ease(u,.35,.6))
        cam((-.3+.6*sm(u/9),-17.6+(-6*(1-zoom) if False else 4.5*(1-zoom)),.3),(0,0,.05),56)
    elif t<s0(5)-.25:                                     # 조금씩, 조금씩 → 전체가 길어진다
        a=s0(4)-.2; u=t-a; h7_world(t,.95); TL=CH('전체가'); TE=CH('이게 *열'); m=T_('h7at','#b9c4cf','#e6edf3',2,.22,.36,.35,.03); n=10; r=.315; d0=.70; g=ease(t,CH('사이가')+.1,TL+.6); gl=clear((.93,.96,1),.5,.12,(.8,.9,1)); xs=-4.35
        for z,w,nm,c in((1.35,0,'겨울','#bfe3ff'),(-1.45,1,'여름','#ffb37a')):
            d=d0*(1+.175*g*w); L_=d*n; x0=xs
            box((L_+.10,.95,1.18),(x0+L_/2,.25,z),gl,.06); e=M((.55,.80,1) if not w else (1,.55,.25),.3,0,1.0); [curve([(x0-.05,-.25,z+s_*.59),(x0+L_+.05,-.25,z+s_*.59)],.026,e) for s_ in(-1,1)]; [curve([(x,-.25,z-.59),(x,-.25,z+.59)],.026,e) for x in(x0-.05,x0+L_+.05)]
            for i in range(n):
                jx,jz=h7_jig(i,t,.014 if not w else .014+.05*g); h7_atom((x0+d*(i+.5)+jx,0,z+jz),r,m,i,4 if w else -1,t*.6)
                if w and g>.15 and i: box((.05,.04,.40),(x0+d*i,-.5,z),YM,.01)
            tag(nm,(x0+.55,-.6,z+1.12),80,c)
        xe=xs+d0*n
        for i in range(12): box((.05,.05,.17),(xe+.05,-.6,2.0-i*.37),M('#ffffff',.5,0,1.6),.01)
        if g>.3: arrow((xe+.08,-.6,-2.45),(xs+d0*n*(1+.175*g)+.05,-.6,-2.45),YM,.08)
        k_=pop(t,TL+.15)
        if k_: tag('늘어난 길이',(3.1,-.6,-3.1),76,yl,min(1,k_),max(.05,k_))
        k_=pop(t,TE)
        if k_: tag('열팽창',(0,-.6,4.2),150,yl,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/4),-17.3,.9),(0,0,.15),56)
    elif t<s0(6)-.25:                                     # 톱니 모양 이음매 : 겨울엔 틈이 넓고, 여름엔 좁다
        a=s0(5)-.25; u=t-a; TJ=CH('톱니'); TB=CH('늘어날'); w=ease(t,TB,TB+1.2); h7_world(t,w,-7.5); st=T_('h7j','#8c949c','#c4ccd2',4,.25,.42,.85,.06); dk=M('#07090c',.9); gap=lerp(1.30,.35,w); z=0; n=6; W_=1.45; tl=1.75
        asp=T_('h7a2','#2b2e33','#454a50',7,.8,.95,0,.3); con=T_('h7c','#8a8d90','#b7b8b6',2,.7,.9,0,.15); box((11,7,.3),(0,0,-1.5),dk,.01)
        for sg in(-1,1):                                   # 아래(-y) 쪽 판이 고정, 위쪽 판이 늘어난다
            ye=sg*(gap/2+tl/2) if False else (-(tl+1.3)/2 if sg<0 else -(tl+1.3)/2+tl+gap)
            box((10.6,9,.5),(0,ye+sg*4.5,-.25),asp,.03); box((10.6,.55,.54),(0,ye+sg*.28,-.25),st,.02)
            for i in range(n):
                x=(i-(n-1)/2)*W_+(-.36 if sg<0 else .36); pts=[(x-.33,0),(x+.33,0),(x+.24,1),(x-.24,1)]; vs=[(px,ye-sg*py*tl,zz) for zz in(-.45,.02) for px,py in pts]; me=bpy.data.meshes.new('tt'); me.from_pydata(vs,[],[(0,1,2,3),(4,5,6,7)]+[(k,(k+1)%4,4+(k+1)%4,4+k) for k in range(4)]); me.update(); ob('tt',me,m=st); [cyl((x+q,ye+sg*.28,.02),(x+q,ye+sg*.28,.06),.07,M('#5b636b',.3,.9),n=6) for q in(-.18,.18)]
            for s_ in(-1,1): box((.16,9,.02),(s_*4.75,ye+sg*4.9,.012),M('#e8ebee',.6,0,.1),.002)
            if sg>0:
                for i in range(4): box((.16,1.1,.02),(0,ye+1.5+i*1.9,.012),M((1,.66,.05),.6,0,.1),.002)
                xj=(3-(n-1)/2)*W_+.36; jball((xj,ye-.55,.16),.24,.4,0); L=bpy.data.lights.new('pl','POINT'); L.energy=14; L.color=(1,.4,.1); ob('pl',L,(xj,ye-.9,1.2))
                if w>.03: arrow((-3.55,ye+2.75,.3),(-3.55,ye+1.25,.3),YM,.12)
        if w<.95: pass
        k_=pop(t,TJ+.1)
        if k_ and t<TB+.1: tag('이음매',(0,-.2,.6),124,yl,min(1,k_)*(1-ease(t,TB-.05,TB+.1)),max(.05,k_))
        tag('겨울',(-3.6,5.4,.3),96,'#bfe3ff',1-ease(t,TB+.3,TB+.5)); k_=pop(t,TB+.5)
        if k_: tag('여름',(-3.6,5.4,.3),96,'#ffb37a',min(1,k_),max(.05,k_))
        k_=pop(t,TB+.15)
        if k_ and t<TB+.95: tag('비워 둔 자리',(0,-.3,.6),96,yl,min(1,k_)*(1-ease(t,TB+.8,TB+.95)),max(.05,k_))
        k_=pop(t,TB+1.1)
        if k_: tag('늘어나도 괜찮아!',(0,-3.2,.5),96,yl,min(1,k_),max(.05,k_))
        an=math.radians(58); D=15.8; cam((-.3+.6*sm(u/5),.5-D*math.cos(an),D*math.sin(an)),(0,.5,0),46)
    else:                                                 # 예고 : 겨울밤 우리 집의 열
        u=t-s0(6)+.25; zf=-3.6; h3_night(t,zf,False); wl=T_('h7h','#c9b290','#e6d3b4',2,.7,.85,0,.15); rf=T_('h7r','#3a2a33','#5b4450',4,.6,.8,0,.3); x=.35; box((5.0,3.2,3.3),(x,1.6,zf+1.65),wl,.04); y0=-.02
        for s_ in(-1,1): o=box((3.75,4.0,.22),(x+s_*1.48,1.5,zf+4.25),rf,.04,rot=(0,s_*.62,0)); o=box((3.6,3.9,.12),(x+s_*1.50,1.5,zf+4.43),M('#eef4ff',.8),.05,rot=(0,s_*.62,0))
        me=bpy.data.meshes.new('gb'); me.from_pydata([(x-2.5,y0,zf+3.3),(x+2.5,y0,zf+3.3),(x,y0,zf+5.05)],[],[(0,1,2)]); ob('gb',me,m=wl); win=M((1,.56,.16),.4,0,2.6); fr=M('#5a3a22',.6)
        for dx in(-1.35,1.35): box((1.25,.10,1.25),(x+dx,y0,zf+1.95),win,.02); box((.08,.16,1.3),(x+dx,y0-.04,zf+1.95),fr,.01); box((1.3,.16,.08),(x+dx,y0-.04,zf+1.95),fr,.01); box((1.5,.30,.12),(x+dx,y0-.10,zf+1.27),fr,.02)
        box((.85,.12,1.75),(x,y0,zf+.9),T_('h7d','#6b2f1c','#8f4a2c',3,.5,.7,0,.1),.03); ball((x+.28,y0-.1,zf+.9),.06,M('#e0b04a',.25,.9)); box((.6,.6,1.3),(x+1.5,1.5,zf+5.0),T_('h7k','#7a3a28','#9c5238',4,.7,.9,0,.3),.03); area((x,-3,zf+2.2),2,70,(1,.55,.2),(x,-1,zf))
        hot=lambda al:M((1,.36,.06),.4,0,round(2.4*al,1))
        for (px,pz),(dx,dz) in(((-2.3,-1.65),(-1,.12)),((3.0,-1.65),(1,.12)),((-1.5,1.0),(-.55,.85)),((2.1,1.0),(.55,.85)),((.35,1.75),(0,1))):   # 새어 나가는 열
            q=(t*.75+px*.37)%1; L_=[]
            for i in range(22): s_=i/21*1.25; o=.13*math.sin(s_*9-t*7); L_.append((px+dx*(s_+.25*q)-dz*o,-.6,pz+dz*(s_+.25*q)+dx*o))
            al=ease(u,.5,1.0); 
            if al>.05: curve(L_,.065*al,hot(1)); a_,b_=Vector(L_[-3]),Vector(L_[-1]); d=(b_-a_).normalized(); cyl(b_,b_+Vector((dx,0,dz))*.34,.17*al,hot(1),.001)
        X=roll(-6.2,-3.3,u,.1,1.5,.42); jball((X[0],-2.2,zf+.42),.42,X[1],0); k_=pop(t,CH('어떻게 하면')+.5)
        if k_: tag('?',(-3.3,-2,1.0),210,yl,min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/3.6),-17.2,.9),(0,0,.25),56)
SC['heat7']=dict(f=heat7)
# <<< heat7
# >>> life6
# ================= 생물 6 생물의 5계 : 비 갠 가을 숲. PARKTICLE 은 표고버섯 =================
L6Y='#ffd60a'
def l6_wood(t,zf=-3.6,k=1.0):                              # 숲 : 안개 낀 나무, 낙엽, 이끼
    nolink((.10,.13,.085))
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[2],-6,17,0,1),((0,(.055,.065,.022)),(.45,(.30,.30,.10)),(.75,(.42,.40,.17)),(1,(.13,.17,.07)))); c=A('ShaderNodeVectorMath'); c.operation='SCALE'; c.inputs['Scale'].default_value=.22; L(g.outputs['Position'],c.inputs[0]); n=_mapr(A,L,_nz(A,L,c.outputs[0],2.4,6,.6),.35,.68,.35,1.35); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); L(_mth(A,L,'MULTIPLY',n,k),e.inputs[1]); return e.outputs[0]
    quad([(-30,26,-12),(30,26,-12),(30,26,30),(-30,26,30)],emi(('l6s',k),f)); rg=random.Random(6); bk=[T_('l6b%d'%i,a,b,2.2,.8,.95,0,.9,9,None,(1.6,1.6,.25)) for i,(a,b) in enumerate((('#1d140d','#4b3826'),('#3a3524','#6d6548'),('#575639','#86835a')))]
    for d,y,n,w in((2,20,11,.55),(1,13,7,.62),(0,7.5,4,.72)):
        for i in range(n):
            x=(-1)**i*(2.6+ (i//2)*(3.0 if d<2 else 2.0))+rg.uniform(-.8,.8)+(1.2 if d==1 else 0); cyl((x,y,zf-.5),(x+rg.uniform(-.5,.5),y,zf+48),w*rg.uniform(.8,1.3),bk[d],w*.6,n=18); [cyl((x,y,zf+.9),(x+q*w*2.1,y-.5,zf-.25),w*.45,bk[d],w*.18,n=12) for q in(-1,1)]
    grid(-16,16,np.linspace(-17,24,90),120,lambda X,Y:zf-.10+.10*np.sin(X*1.1+Y*.7)+.07*np.sin(X*2.3-Y*1.7),T_('l6g','#1c1409','#3f3a17',1.6,.8,.98,0,.7,9,fine=8))
    if 'l6lf' not in _s:                                   # 낙엽 수백 장
        C=('#9c3d12','#c8741c','#d8a32a','#6f3a16','#7d7a26'); n=1150; rr=np.random.default_rng(3)
        V=[];F=[];I=[]
        for i in range(n):
            x,y=rr.uniform(-8,8),-11+21.5*rr.random(); a=rr.uniform(0,6.28); s_=rr.uniform(.13,.30); tl=rr.uniform(-.5,.5,2); o=len(V); sh=((-1,0),(-.45,.42),(.25,.40),(1,0),(.25,-.40),(-.45,-.42))
            for u,v in sh: X=s_*(u*math.cos(a)-v*math.sin(a)); Y=s_*(u*math.sin(a)+v*math.cos(a)); V.append((x+X,y+Y,zf+.05+rr.uniform(0,.01)+abs(X*tl[0]+Y*tl[1])+.10*s_*abs(v)))
            F.append(tuple(range(o,o+6))); I.append(int(rr.integers(5)))
        me=bpy.data.meshes.new('lv'); me.from_pydata([tuple(map(float,v)) for v in V],[],F); [me.materials.append(M(c,.6)) for c in C]; me.polygons.foreach_set('material_index',I); me.use_fake_user=True; _s['l6lf']=me
    ob('lv',_s['l6lf'])
    for i in range(7):                                     # 떨어지는 잎
        q=(t*.11+i*.143)%1; x=-4.6+i*1.5+.7*math.sin(t*1.1+i*2); z=zf+.3+(1-q)*11; o=quad([(-.16,0,-.09),(.05,-.02,-.12),(.17,0,.03),(-.03,.03,.12)],M(('#d8a32a','#c8741c','#9c3d12')[i%3],.6)); o.location=(x,2.4+.4*i,z); o.rotation_euler=(t*2+i,t*1.3+i,t*.7)
    area((-6,-8,9),4,760*k,(1,.93,.74),(0,0,-1)); area((7,-7,2),4,260*k,(.72,.90,1),(0,0,-1)); area((2,11,19),5,1500*k,(1,.86,.42),(0,0,-2))
def l6_shaft(t,k=1.0):                                     # 나무 사이로 드는 햇살
    for i,(x,w) in enumerate(((-3.4,1.3),(-.6,1.7),(2.9,1.1))):
        def f(A,L,i=i):
            uv=A('ShaderNodeUVMap'); s=A('ShaderNodeSeparateXYZ'); L(uv.outputs[0],s.inputs[0]); a=_mth(A,L,'SUBTRACT',1,_mapr(A,L,_mth(A,L,'ABSOLUTE',_mth(A,L,'SUBTRACT',s.outputs[0],.5),0),0,.5,0,1)); e=A('ShaderNodeEmission'); e.inputs[0].default_value=(1,.90,.55,1); L(_mth(A,L,'MULTIPLY',a,_mth(A,L,'MULTIPLY',_mapr(A,L,s.outputs[1],0,1,0,1),.15*k)),e.inputs[1]); ad=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); return ad.outputs[0]
        quad([(x-w*1.5-2.2,4,-4.5),(x+w*1.5-2.2,4,-4.5),(x+w+2.4,4,13),(x-w+2.4,4,13)],emi(('l6r',i,round(k,2)),f))
def l6_log(x,y,z,L_,r,rot=.0,moss=True):                   # 쓰러진 통나무
    bk=T_('l6k','#2a1b10','#6a4a2e',3,.8,.95,0,1.0,9,None,(.35,2.2,2.2)); e=bpy.data.objects.new('lg',None); S.collection.objects.link(e); e.location=(x,y,z); e.rotation_euler=(0,0,rot); cyl((-L_/2,0,0),(L_/2,0,0),r,bk).parent=e
    for s_ in(-1,1):
        cyl((s_*L_/2,0,0),(s_*(L_/2+.02),0,0),r*.90,T_('l6e','#a97a47','#d2a86c',6,.7,.9,0,.1)).parent=e
        for q in(.3,.5,.7): curve([(s_*(L_/2+.025),r*q*math.cos(a),r*q*math.sin(a)) for a in np.linspace(0,6.28,33)[:-1]],.012,M('#6b4522',.8),True,e)
    if moss:
        rg=random.Random(9); ms=T_('l6m','#31491a','#71902e',9,.85,.98,0,.8)
        for i in range(26): a=rg.uniform(-.7,.9); ob('ms',sph(rg.uniform(.10,.26),ms,(1.6,1,.45)),(rg.uniform(-L_/2+.2,L_/2-.2),-r*math.sin(a),r*math.cos(a)),parent=e).rotation_euler=(a,0,0)
def l6_shroom(p,s=1,u=1,mark=0,rot=(0,0,0),seed=0,g=1):    # 표고버섯 (밑동이 p). u : 0 주황 공 → 1 버섯. mark : PARKTICLE
    e=bpy.data.objects.new('mu',None); S.collection.objects.link(e); e.location=p; e.scale=(s*g,)*3; e.rotation_euler=rot; w=sm(u); h=1.02*w; cm=T_('l6st','#c9b08a','#f0e2c6',5,.7,.9,0,.25,8,None,(2,2,.4)) 
    if w>.1: ob('ms',lathe(g5_cr([(.001,-.02),(.30,-.02),(.25,.25),(.23,.55),(.27,1.0)],6),cm,40),parent=e).scale=(1,1,w)
    P=g5_cr([(.001,.70),(.30,.68),(.62,.55),(.88,.30),(1.0,.05),(.985,-.07),(.90,-.12)],7)
    if u<1: m=mat('l6c%d'%seed,_mx((.95,.155,.012),hx('#6a3818'),w),lerp(.2,.5,w),0,(1,.13,.01),.30*(1-w)); P=[(lerp(.42*math.sin(q),a,w),lerp(.42*math.cos(q),b,w)) for (a,b),q in zip(P,np.linspace(.002,math.pi-.01,len(P)))]
    else: m=T_('l6c','#4a2410','#9a5c2c',2.6,.42,.68,0,.55,9,fine=4)
    c=bpy.data.objects.new('cp',None); S.collection.objects.link(c); c.parent=e; c.location=(0,0,h); ob('cp',lathe(P,m,72),parent=c)
    if w>.6:
        gl=M('#f3e6cb',.7); [curve([(.27*math.cos(a),.27*math.sin(a),-.03),(.60*math.cos(a),.60*math.sin(a),-.02),(.93*math.cos(a),.93*math.sin(a),-.10)],.014,gl,parent=c) for a in np.linspace(0,6.283,49)[:-1]]; ob('gu',lathe([(.2,.0),(.95,-.07)],M('#d9c49c',.8),48),parent=c); rg=random.Random(seed+2)
        for i in range(34):                                # 갓의 흰 비늘
            a=rg.uniform(0,6.28); r=rg.uniform(.35,.93)**.8; z=float(np.interp(r,[q[0] for q in P[:36]],[q[1] for q in P[:36]])); 
            if mark and math.sin(a)<-.45 and abs(math.cos(a))<.50 and r<.9: continue
            o=ob('sc',sph(rg.uniform(.03,.065),M('#ead9b8',.8),(1.5,.8,.35)),(r*math.cos(a),r*math.sin(a),z),parent=c); o.rotation_euler=Vector((r*math.cos(a),r*math.sin(a),.25+z*.9)).to_track_quat('Z','Y').to_euler()
    if mark:
        R_=max(q[0] for q in P); zl=next(b for a,b in P if a==R_); curve([(R_*1.006*math.cos(a),R_*1.006*math.sin(a),zl) for a in np.linspace(0,6.2832,97)[:-1]],.030,M((1,.34,.05),.4,0,3.4),True,c); X=[q[0] for q in P]; Z=[q[1] for q in P]; k=int(np.argmax(X)); 
        def f(a,b): z=lerp(.30,.36,w)+b*.80; r=float(np.interp(z,Z[:k+1][::-1],X[:k+1][::-1]))*1.02+.008; q=a/max(r,.25); return (r*math.sin(q),-r*math.cos(q),z+.01)
        n=engrave(c,.56,f); mm=n.data.materials[0].copy(); b=mm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(1,.45,.12,1); b.inputs['Emission Color'].default_value=(1,.42,.10,1); b.inputs['Emission Strength'].default_value=2.2; n.data.materials[0]=mm
    return e
def l6_leaf(a,b,w,m,lift=.25,parent=None):                 # 넓은 잎 하나 (a 에서 b 로)
    a,b=Vector(a),Vector(b); d=b-a; sd=d.cross(Vector((0,0,1))); sd=sd.normalized() if sd.length>1e-4 else Vector((0,1,0)); up=sd.cross(d).normalized(); n=14; vs=[]
    for j in range(n+1): v=j/n; c=a+d*v+up*lift*d.length*math.sin(v*math.pi)*.8; q=w*math.sin(math.pi*min(1,.03+.97*v)**.85); vs+=[tuple(c-sd*q+up*q*.35),tuple(c),tuple(c+sd*q+up*q*.35)]
    me=bpy.data.meshes.new('lf'); me.from_pydata(vs,[],[(j*3+k,j*3+k+1,j*3+k+4,j*3+k+3) for j in range(n) for k in(0,1)]); me.shade_smooth(); ob('lf',me,m=m,parent=parent); curve([vs[j*3+1] for j in range(n+1)],.014*d.length,M('#cfe89a',.5),parent=parent)
def l6_sprout(p,s=1,t=0):                                  # 식물 : 줄기와 잎
    x,y,z=p; g=T_('l6p','#1f6a1c','#4fae36',3,.35,.5,0,.1); sw=.05*math.sin(t*1.3)*s; pt=lambda q:(x+sw*q*q,y,z+2.5*s*q); curve([pt(q) for q in np.linspace(0,1,14)],.07*s,M('#4f9a35',.5))
    for q,a,L_ in((.30,2.75,1.25),(.34,.45,1.3),(.56,3.5,1.15),(.60,-.35,1.15),(.80,2.5,.85),(.84,.75,.85),(1.0,1.57,.6)):
        b=pt(q); l6_leaf(b,(b[0]+L_*s*math.cos(a),b[1]-.30*s*abs(math.sin(a*2)),b[2]+L_*s*(.42 if q<1 else .9)),.30*s*L_,g)
def l6_rabbit(p,s=1,t=0):                                  # 동물 : 토끼
    x,y,z=p; f=T_('l6f','#b9a184','#e9dcc6',9,.8,.95,0,.35); P=lambda a,b,c:(x+a*s,y+b*s,z+c*s); ball(P(0,.25,.62),.62*s,f,(1,.95,1)); ball(P(0,-.20,1.42),.46*s,f); hp=.04*math.sin(t*5)
    for a in(-1,1):
        o=ball(P(a*.20,-.02,2.18),.30*s,f,(.42,.30,1.5)); o.rotation_euler=(0,a*(.16+hp),0); o=ball(P(a*.20,-.10,2.18),.24*s,M('#eeb0a4',.7),(.34,.18,1.45)); o.rotation_euler=(0,a*(.16+hp),0); ball(P(a*.19,-.60,1.50),.060*s,M('#15100e',.1)); ball(P(a*.205,-.65,1.525),.018*s,M('#ffffff',.2,0,1)); ball(P(a*.36,-.28,.16),.20*s,f,(1,1.3,.8)); ball(P(a*.24,-.52,1.27),.10*s,M('#f0c0b0',.7),(1,.5,.8))
    ball(P(0,-.645,1.36),.045*s,M('#d9786c',.4)); ball(P(0,.85,.50),.20*s,M('#fffaf0',.9))
def l6_bact(p,s=1,t=0):                                    # 원핵생물 : 막대 모양 세균 (핵이 없다)
    x,y,z=p; m=gelm((.20,.85,.62),.30,1.0,.35)
    for i,(a,b,r) in enumerate(((-.50,1.55,.5),(.45,1.15,-.35),(-.20,.50,.15))):
        w=r+.12*math.sin(t*2+i); c=(x+a*s+.05*math.sin(t*1.7+i),y-.1*i,z+b*s); d=Vector((math.cos(w),0,math.sin(w)))*.38*s; A=Vector(c)-d; B=Vector(c)+d; e=ob('bc',lathe([(.001,-.60),(.10,-.585),(.17,-.53),(.20,-.45)]+[(.20,.45),(.17,.53),(.10,.585),(.001,.60)],m,32),c); e.scale=(s*1.05,)*3; e.rotation_euler=(d).to_track_quat('Z','Y').to_euler()
        curve([tuple(Vector(c)+d*(.9*math.cos(q)*.8)+Vector((-d.z,0,d.x))*.20*math.sin(q*3)) for q in np.linspace(0,6.2,40)],.016*s,M((.95,.85,.25),.4,0,1.4))
def l6_kelp(p,s=1,t=0):                                    # 원생생물 : 미역
    x,y,z=p; m=T_('l6w','#3b3a10','#7c7a24',4,.2,.4,0,.15); n=26
    for a,h,ph in((0,2.35,0),(-.55,1.75,1.5),(.55,1.9,3)):
        vs=[]
        for j in range(n+1): v=j/n; c=x+a*s*(.3+.9*v)+.16*s*math.sin(v*5+t*1.6+ph)*v; w=.36*s*(math.sin(math.pi*min(1,.12+.88*v))**.6)*(1+.13*math.sin(j*1.15+ph)); vs+=[(c-w,y-.12*s*math.sin(j*1.3),z+h*s*v),(c,y,z+h*s*v),(c+w,y+.12*s*math.sin(j*1.3+1),z+h*s*v)]
        me=bpy.data.meshes.new('kp'); me.from_pydata(vs,[],[(j*3+k,j*3+k+1,j*3+k+4,j*3+k+3) for j in range(n) for k in(0,1)]); me.shade_smooth(); ob('kp',me,m=m); curve([vs[j*3+1] for j in range(n+1)],.040*s,M('#9a8f33',.3))
def l6_myc(t,a,x0,y0,z0,w,d,n=11,seed=5,pk=1.0):          # 땅속(나무속) 균사 그물과, 타고 올라오는 양분
    rg=random.Random(seed); hy=M('#fff3d8',.5,0,.9); dot=M((.16,.80,.08),.4,0,1.2)
    for i in range(n):
        q=(i+.5)/n*2-1; ex=x0+q*w+rg.uniform(-.2,.2); ez=z0-d*rg.uniform(.45,1); k=14; ph=rg.uniform(0,6); L_=[(lerp(x0+q*.18,ex,v**.8)+.13*math.sin(v*7+ph)*v,y0,lerp(z0,ez,v)+.10*math.sin(v*9+ph)*v) for v in np.linspace(0,1,k*2)]; g=max(.05,min(1,ease(t,a+i*.03,a+.9+i*.03))); m_=max(2,int(len(L_)*g)); curve(L_[:m_],.030,hy)
        for b in(.45,.7):
            j=int(len(L_)*b)
            if j<m_: p=L_[j]; s_=1 if rg.random()>.5 else -1; curve([(p[0]+s_*.55*v*w/3.4+.05*math.sin(v*9),y0,p[2]-.45*v*d/2+.05*math.sin(v*7+ph)) for v in np.linspace(0,g,9)],.019,hy)
        if pk>.05:
            for z_ in range(2): v=1-((t*.38+i*.17+z_*.5)%1); p=L_[int(v*(len(L_)-1))]; ball((p[0],y0-.06,p[2]),.075*pk,dot)
def l6_bread(x,y,z,s=1,g=1):                               # 곰팡이 핀 식빵
    pr=[(-1.25,0),(1.25,0),(1.28,1.45),(1.5,1.75),(1.42,2.2),(1.0,2.42),(0,2.5),(-1.0,2.42),(-1.42,2.2),(-1.5,1.75),(-1.28,1.45)]; o=slab([(x+a*s,z+b*s) for a,b in pr],y,.55*s,T_('l6br','#a35a22','#cf8a44',5,.7,.9,0,.3)); slab([(x+a*s*.91,z+.10*s+b*s*.92) for a,b in pr],y-.03-.02*s,.56*s,T_('l6bw','#e7cf9d','#fbeecb',7,.85,.98,0,.6)); rg=random.Random(12)
    for cx,cz,r,c in((-.45,1.45,.62,('#2f6e62','#8fb7a2')),(.62,.80,.45,('#4b6a3a','#a5b98a')),(.55,1.95,.30,('#2f6e62','#8fb7a2'))):
        ms=[T_('l6mo'+c[0]+str(i),*q,9,.9,.98,0,.6) for i,q in enumerate((c,('#d9e0d2','#f6f7f0')))]
        for i in range(int(150*r/.62)): a=rg.uniform(0,6.28); q=r*g*math.sqrt(rg.random()); ball((x+(cx+q*math.cos(a))*s,y-.33*s,z+(cz+q*math.sin(a))*s),round(rg.uniform(.05,.11),2)*s,ms[q>r*g*.72])
def l6_ped(x,y,z,w,on,c=(1,.72,.03)):                      # 같은 높이의 받침 (위아래가 없는 다섯 무리)
    cyl((x,y,z-.22),(x,y,z),w,T_('l6pd','#2b3444','#3c485c',3,.4,.6,0,.05),n=56); curve([(x+w*math.cos(a),y+w*math.sin(a),z) for a in np.linspace(0,6.2832,65)[:-1]],.030+.02*on,M(tuple(round(lerp(.35,v,on),2) for v in c),.4,0,round(.5+2.2*on,1)),True)
def l6_five(t,on,gone=None):
    nm=('원핵생물계','원생생물계','균계','식물계','동물계'); P=((-2.75,1.35),(2.75,1.35),(0,-.62) if False else (-3.45,-2.95),(0,-2.95),(3.45,-2.95)); dr=(l6_bact,l6_kelp,None,l6_sprout,l6_rabbit)
    for i,(x,z) in enumerate(P):
        o=on[i]; s=.88+.08*o; l6_ped(x,0,z,1.42,o)
        if i==2: l6_shroom((x,0,z),1.12*s,1,1); l6_shroom((x+.85,.55,z),.55*s,1,0,(0,.2,0),3)
        elif gone!=i: dr[i]((x,0,z),s*(.92 if i!=0 else 1.0),t)
        tag(nm[i],(x,-1.5,z-.72),64,L6Y if o>.5 else '#ffffff')
def l6_night(t):                                           # 다섯 무리를 세우는 어두운 전시실
    nolink((.02,.028,.035))
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); d=A('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(0,7,0); L(g.outputs['Position'],d.inputs[0]); e=A('ShaderNodeEmission'); L(ramp(A,L,_mapr(A,L,d.outputs['Value'],0,13,0,1),((0,(.035,.16,.12)),(1,(.004,.018,.022)))).outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-20,7,-20),(20,7,-20),(20,7,20),(-20,7,20)],emi(('l6n',),f)); area((-6,-9,8),4,820,(1,.95,.86),(0,0,0)); area((7,-8,2),4,360,(.66,.85,1),(0,0,0)); area((0,5,9),4,420,(.75,1,.8),(0,0,0))
def CL(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def life6(t):
    zf=-3.6
    if t<s0(2)-.2:                                        # 땅에서 솟은 버섯, 식물이 아니라고?
        l6_wood(t,zf); l6_shaft(t); T1=.86; p=(-.05,-1.2,zf+.02); s=2.0; u=ease(t,T1,T1+.5); q=opening(t,(-2.35,-6,2.30),.0128,(p[0],p[1],p[2]+.84),T1,.84); gr=1+.10*math.sin(min(1,max(0,t-T1-.45)/.35)*math.pi)
        if q: jball(q[0],q[1],q[2],0)
        else: l6_shroom(p,s*(lerp(1.0,1,u)),max(.02,u),1,(0,.03*math.sin(t*1.2)*u,0),0,gr); puff((p[0],p[1]-.2,p[2]+1.2),1.0,(t-T1)/.45)
        for i,(x,y,k_,r_) in enumerate(((1.95,-.2,.95,.10),(2.75,-1.0,.55,.18),(-2.35,.3,.80,-.12),(-3.05,-.9,.45,-.2))): g=ease(t,1.15+i*.10,1.5+i*.10); (l6_shroom((x,y,zf+.02),k_,1,0,(0,r_,0),i+3,g) if g>.03 else None)
        TN=CL('버섯은/')+.55; k_=pop(t,1.35)
        if k_ and t<TN: tag('식물?',(0,-1.5,.55+.35),118,'#b9f08c',min(1,k_)*(1-ease(t,TN-.1,TN)),max(.05,k_))
        k_=pop(t,TN)
        if k_ and t<s0(1)+.1: tag('식물 아님!',(0,-1.5,.9),124,'#ff8a78',min(1,k_)*(1-ease(t,s0(1),s0(1)+.1)),max(.05,k_))
        k_=pop(t,s0(1)+.35)
        if k_: tag('누구 편?',(0,-1.5,.9),124,L6Y,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(t/5),-17.2,.3),(0,0,-.25),56)
    elif t<s0(3)-.2:                                      # 식물 : 빛을 받아 스스로 양분을 만든다
        u=t-s0(2)+.2; l6_wood(t,zf); l6_shaft(t,1.5); x=.35; l6_sprout((x,-1,zf+.25),2.05,t); ob('so',sph(1.1,T_('l6g','#1c1409','#3f3a17',1.6,.8,.98,0,.7,9,fine=8),(1.5,1,.35)),(x,-1,zf+.05)); sy=M((1,.86,.15),.4,0,2.4)
        for i in range(5):                                 # 빛
            a=(-4.3+i*.75,-1.8,4.6-.10*i); b=(-1.25+i*.52,-1.6,1.35-.28*abs(i-2)+.25*i); g=ease(u,.1+i*.06,.7+i*.06); n=9
            for j in range(n):
                v=(j/n+t*.55)%1
                if v<g: A_=[lerp(p,q,v) for p,q in zip(a,b)]; B_=[lerp(p,q,min(1,v+.06)) for p,q in zip(a,b)]; cyl(A_,B_,.05,sy,n=10)
        tag('빛',(-3.9,-1.8,2.2),110,'#ffe56b',ease(u,.25,.45)); TY=CL('*스스로*')
        for i in range(14):                                # 잎에서 만들어져 줄기로 내려가는 양분
            q=(t*.42+i/14)%1; al=ease(t,TY+.1,TY+.5)
            if al>.1: sd=-1 if i%2 else 1; l=(x+sd*(1.9-.35*(i%3)),-1.35,zf+2.1+.95*(i%3)); z_=min(1,q*1.6); px=lerp(l[0],x,z_); pz=lerp(l[2],zf+1.6+.9*(i%3),z_)-max(0,q-.62)*3.4; ball((px,-1.45,max(pz,zf+.5)),.13*al,M((.16,.80,.08),.4,0,1.2))
        k_=pop(t,TY+.35)
        if k_: tag('양분',(3.15,-1.6,-1.15),104,'#a8f58a',min(1,k_),max(.05,k_))
        k_=pop(t,CL('바로 *광'))
        if k_: tag('광합성',(0.3,-1.6,4.35),150,L6Y,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/4),-17.2,.6),(0,0,.0),56)
    elif t<s0(4)-.25:                                     # 버섯 : 죽은 나무를 분해해서 흡수한다
        u=t-s0(3)+.2; l6_wood(t,zf); l6_shaft(t,.8); l6_log(0,-.6,-1.75,9.6,1.35); TD=CL('죽은 나무'); TA=CL('양분을 *흡'); zt=-.52; l6_shroom((-.15,-1.05,zt),1.55,1,1,(.10,0,0)); l6_shroom((1.85,-.8,zt+.02),.85,1,0,(.05,.18,0),3); l6_shroom((-2.1,-.8,zt),.70,1,0,(.05,-.2,0),4)
        g=ease(t,TD-.15,TD+.35)                             # 통나무 속을 들여다보는 창
        if g>.03:
            slab(rrect(0,-1.92,7.4*g,2.15*g,.35*g),-2.05,.05,M((.050,.022,.010),.9),.005); P=rrect(0,-1.92,7.4*g,2.15*g,.35*g); curve([(a,-2.10,b) for a,b in P],.035,M('#ffdf9a',.5,0,1.1),True)
            if g>.9: l6_myc(t,TD+.1,-.15,-2.13,-.93,3.2,1.85,13,5,ease(t,TA-.5,TA))
        k_=pop(t,CL('그런데')+.9)
        if k_ and t<TD: tag('광합성 안 함',(-.1,-1.6,3.35),112,'#ff8a78',min(1,k_)*(1-ease(t,TD-.12,TD)),max(.05,k_))
        k_=pop(t,TD+.55)
        if k_ and t<TA: tag('분해',(-.1,-1.6,3.35),140,L6Y,min(1,k_)*(1-ease(t,TA-.12,TA)),max(.05,k_))
        k_=pop(t,TA)
        if k_:
            tag('양분 흡수',(-.1,-1.6,3.35),124,'#a8f58a',min(1,k_),max(.05,k_))
            for dx in(-.9,.9): arrow((-.15+dx,-2.4,-1.35),(-.15+dx*.72,-2.4,-.20),M((.16,.85,.10),.4,0,1.2),.10)
        cam((-.25+.5*sm(u/5),-17.2,.9),(0,0,.1),56)
    elif t<s0(5)-.25:                                     # 균사 → 곰팡이 → 둘 다 균계
        u=t-s0(4)+.25; TG=CL('*곰팡이*'); TB=CL('그래서 둘')
        if t<TG-.1:
            def f(A,L):
                g=A('ShaderNodeNewGeometry'); d=A('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(0,7,.5); L(g.outputs['Position'],d.inputs[0]); e=A('ShaderNodeEmission'); L(ramp(A,L,_mapr(A,L,d.outputs['Value'],0,12,0,1),((0,(.16,.085,.030)),(1,(.016,.007,.004)))).outputs[0],e.inputs[0]); return e.outputs[0]
            nolink((.03,.02,.012)); quad([(-20,7,-20),(20,7,-20),(20,7,20),(-20,7,20)],emi(('l6h',),f)); area((-5,-8,8),4,520,(1,.94,.82),(0,0,0)); area((6,-6,-3),4,260,(1,.7,.4),(0,0,0)); rg=random.Random(21); hy=gelm((1,.90,.68),.28,1.15,.40); hb=M((.30,.16,.07),.6,0,.35); g=ease(u,.0,.55)
            for i in range(9): z=-3.4+i*1.0; ph=rg.uniform(0,6); curve([(x,3.2+(i%3),z+.5*math.sin(x*.6+ph)+.03*math.sin(t+ph)) for x in np.linspace(-9,9,40)],.13,hb)
            for i,(z,am,ph,y) in enumerate(((2.5,.55,.3,.5),(-.35,.60,2.1,-.3),(-2.75,.40,4.0,.3))):
                fz=lambda x:z+am*math.sin(x*.55+ph+.12*math.sin(t*.8))+.10*math.sin(x*1.7+ph); curve([(x,y,fz(x)) for x in np.linspace(-8,lerp(-5,8,min(1,u/.9+.3)),70)],.40,hy)
                for x in np.arange(-6.6,7,2.2): curve([(x+.02+.33*0,y-.36*math.cos(b),fz(x)+.36*math.sin(b)) for b in np.linspace(-1.5,1.5,9)],.035,M((1,.88,.62),.5,0,1.2))
                for x in np.arange(-5.5,7,2.2): ball((x+.15*math.sin(t+x),y-.10,fz(x+.15*math.sin(t+x))),.15,M((.85,.38,.85),.4,0,1.0))
                bx=(-2.1,1.2,-.2)[i]; sg=(-1,1,1)[i]; curve([(bx+1.9*v,y,fz(bx+1.9*v*.3)+sg*2.0*v**.8) for v in np.linspace(0,min(1,max(.1,u/1.6)),20)],.27,hy)
            k_=pop(t,CL('실처럼')+.55)
            if k_: tag('균사',(0,-1.2,4.35),150,L6Y,min(1,k_),max(.05,k_))
            cam((-.2+.4*sm(u/3),-17.2+2.0*(1-ease(u,0,.6)),.5),(0,0,.1),56)
        else:
            v=t-TG+.1; l6_night(t); w=.35; 
            for x in(-2.55,2.55): l6_ped(x,0,-2.35,2.15,ease(t,TB,TB+.3))
            l6_shroom((-2.55,0,-2.35),1.85,1,1); l6_bread(2.55,.1,-2.33,1.18,ease(v,-.1,.7)); tag('버섯',(-2.55,-1.5,-3.20),92); tag('곰팡이',(2.55,-1.5,-3.20),92); k_=pop(t,TB+.55)
            if k_: tag('둘 다 균계!',(0,-1.2,3.35),146,L6Y,min(1,k_),max(.05,k_))
            cam((-.2+.4*sm(v/3),-17.2,1.2),(0,0,.15),56)
    elif t<s0(6)-.3:                                      # 다섯 무리
        u=t-s0(5)+.25; l6_night(t); a=CL('*원핵'); b=CL('*균계,'); K=(a,a+.85,b,b+.55,b+1.05); l6_five(t,[max(0,ease(t,k,k+.15)) for k in K]); tag('생물의 5계',(0,-1.2,5.0),96,'#ffffff',ease(u,.1,.4)); cam((-.25+.5*sm(u/5),-17.4,1.0),(0,0,.25),55)
    else:                                                 # 예고 : 한 종류가 사라지면
        u=t-s0(6)+.3; l6_wood(t,zf); l6_shaft(t); TX=CL('한 종류가')+.45; l6_sprout((-3.35,-.4,zf),1.25,t); l6_sprout((-4.35,1.0,zf),1.0,t+1); l6_shroom((-1.0,-1.4,zf+.02),.95,1,1); l6_shroom((3.55,-.2,zf),1.05,1,0,(0,.12,0),3); g=1-ease(t,TX,TX+.22)
        if g>.03: l6_rabbit((1.5,-.9,zf+.02),1.12*g,t)
        puff((1.5,-1.2,zf+1.2),.9,(t-TX)/.5)
        if t>TX+.15:                                       # 빈자리
            O=[(.62,.1),(.66,.7),(.44,1.2),(.48,1.75),(.42,2.75),(.18,2.85),(0,1.95)]; O=[(a,b) for a,b in O]+[(-a,b) for a,b in O[-2::-1]]; W_=M('#ffffff',.5,0,1.5); O=g5_cr(O,5)
            for i in range(0,len(O)-1,2): cyl((1.5+O[i][0]*1.12,-1.0,zf+O[i][1]*1.12),(1.5+O[i+1][0]*1.12,-1.0,zf+O[i+1][1]*1.12),.035,W_,n=8)
        k_=pop(t,TX+.3)
        if k_: tag('?',(1.5,-1.4,1.15),210,L6Y,min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/3.6),-17.2,.6),(0,0,-.05),56)
SC['life6']=dict(f=life6)
# <<< life6
# >>> solar8
# ================= 태양계 8 일식과 월식 : 한낮이 밤이 되는 들판 → 우주. PARKTICLE 은 달 =================
S8Y='#ffd60a'
def CS(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def s8_land(t,d):                                          # d 0 한낮 → 1 개기 일식의 어둠. 지평선 둘레만 노을빛
    d=round(d,3); bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(*_mx((.40,.60,.92),(.010,.014,.035),d),1); bg.inputs[1].default_value=lerp(.45,.35,d)
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[2],-7,34,0,1),((0,_mx((.62,.82,.95),(.95,.34,.10),d)),(.17,_mx((.36,.64,.93),(.20,.085,.12),d)),(.38,_mx((.13,.42,.85),(.016,.020,.055),d)),(1,_mx((.03,.20,.62),(.004,.006,.020),d)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.9; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,60,-20),(60,60,-20),(60,60,50),(-60,60,50)],emi(('s8k',d),f)); zf=-3.9; gr=mat('s8g',_mx((.10,.30,.05),(.010,.018,.012),d),.9)
    grid(-45,45,np.linspace(-14,40,60),110,lambda X,Y:zf+.5*np.sin(X*.19+1)*np.clip((Y+4)/20,0,1)+.10*np.sin(X*.8+Y*.5)+1.5*np.clip((Y-22)/16,0,1)*(1+.5*np.sin(X*.23)),gr)
    g=grass(-9,9,-11,9,zf+.02,42000,4); g.data.materials.clear(); g.data.materials.append(mat('s8h',_mx((.16,.42,.06),(.015,.028,.018),d),.7))
    rg=random.Random(3); tr=mat('s8t',_mx((.030,.13,.025),(.004,.008,.006),d),.9)
    for i in range(30): x=rg.uniform(-16,16); y=rg.uniform(17,24); r=rg.uniform(.8,1.7); [ball((x+rg.uniform(-.6,.6)*r,y,zf+.5+r*rg.uniform(.3,1.5)),round(r*rg.uniform(.5,.85),1),tr) for _ in range(4)]
    L=bpy.data.lights.new('sn','SUN'); L.energy=lerp(3.4,.05,d); L.angle=.03; L.color=(1,.93,.80); ob('sn',L).rotation_euler=Vector((.10,-.60,-.75)).to_track_quat('-Z','Y').to_euler(); area((-6,-9,6),5,lerp(260,150,d),_mx((1,.95,.85),(.45,.55,1),d),(0,0,-2))
    if d>.55:                                              # 낮인데 별이 보인다
        rs=random.Random(11); k=(d-.55)/.45
        for i in range(110): ball((rs.uniform(-22,22),55,rs.uniform(1,40)),rs.choice((.05,.07,.10)),M('#ffffff',.5,0,round(k*rs.choice((1.5,3)),1)))
def s8_kid(x,y,z,s=1,c='#3a6fb0',hc='#2a1c14',look=0):     # 뒤돌아 하늘을 보는 아이 (보호 안경 끈)
    P=lambda a,b,d:(x+a*s,y+b*s,z+d*s); sk=M('#e8b48c',.6); cl=M(c,.7); ball(P(0,0,1.55),.36*s,sk); ob('hr',sph(.385*s,M(hc,.6),(1,1,1)),P(0,-.045,1.60)); ob('bd',lathe(g5_cr([(.001,1.25),(.20,1.22),(.34,1.05),(.38,.55),(.40,.42),(.001,.42)],5),cl,32),(x,y,z)).scale=(s,)*3
    for a in(-1,1): cyl(P(a*.16,0,0),P(a*.16,0,.5),.12*s,M('#2b3240',.8)); cyl(P(a*.34,0,1.08),P(a*.50,.10,.62),.095*s,cl); ball(P(a*.51,.10,.56),.10*s,sk); ball(P(a*.16,.05,.05),.14*s,M('#e9e4da',.6),(1,1.3,.6))
    curve([P(.395*math.cos(a),-.045+.395*math.sin(a),1.62) for a in np.linspace(0,6.283,33)[:-1]],.028*s,M('#d4452e',.5),True)
def s8_disk(p,r,mark=1,gl=1.0,col=(.003,.003,.006)):       # PARKTICLE 의 역할 : 달 (해를 등진 어두운 쪽)
    e=bpy.data.objects.new('md',None); S.collection.objects.link(e); e.location=p; ob('md',sph(r,mat('s8m',col,1)),parent=e)
    if mark: curve([(r*1.004*math.cos(a),r*.02,r*1.004*math.sin(a)) for a in np.linspace(0,6.2832,129)[:-1]],r*.016,M((1,.30,.04),.4,0,round(2.6*gl,1)),True,e); engrave(e,r*.95,onball(r,0.10))
    return e
def s8_cone(x0,x1,z,r0,r1,col,al,y=.2):                    # 그림자 (옆에서 본 단면)
    def f(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); mx=A('ShaderNodeMixShader'); mx.inputs[0].default_value=al; L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    return quad([(x0,y,z-r0),(x1,y,z-r1),(x1,y,z+r1),(x0,y,z+r0)],emi(('s8c',col,al),f))
def s8_rays(x0,x1,z,hs,t,y=.35):
    for h in hs:
        for j in range(7): v=(j/7+t*.28)%1; a=lerp(x0,x1,v); cyl((a,y,z+h),(min(x1,a+.28),y,z+h),.022,M((1,.80,.22),.4,0,1.6),n=8)
def s8_eclmat(cx,cz,R,r,red):                              # 지구 그림자가 들어온 보름달. (cx,cz) : 그림자 가운데
    cx,cz,red=round(cx,2),round(cz,2),round(red,2)
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); V=tc.outputs['Generated']; H=ramp(A,L,_nz(A,L,V,2.6,8,.6),((.40,(.20,.20,.22)),(.50,(.48,.47,.46)),(.62,(.86,.84,.78)))).outputs[0]; d=A('ShaderNodeVectorMath'); d.operation='DISTANCE'; m=A('ShaderNodeVectorMath'); m.operation='MULTIPLY'; m.inputs[1].default_value=(1,0,1); L(tc.outputs['Object'],m.inputs[0]); L(m.outputs[0],d.inputs[0]); d.inputs[1].default_value=(cx,0,cz); q=_mapr(A,L,d.outputs['Value'],R-.10*r,R+.10*r,1,0)
        t=A('ShaderNodeMix'); t.data_type='RGBA'; t.blend_type='MULTIPLY'; t.inputs[0].default_value=1; L(H,t.inputs[6]); t.inputs[7].default_value=(*_mx((.035,.030,.040),(1.05,.17,.045),red),1); x=A('ShaderNodeMix'); x.data_type='RGBA'; L(q,x.inputs[0]); L(H,x.inputs[6]); L(t.outputs[2],x.inputs[7]); e=A('ShaderNodeEmission'); L(x.outputs[2],e.inputs[0]); lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; L(_mapr(A,L,lw.outputs['Facing'],.2,1,1.15,.55),e.inputs[1]); return e.outputs[0]
    return emi(('s8e',cx,cz,round(R,2),red),f)
def solar8(t):
    if t<s0(2)-.2:                                        # 달이 태양을 꿀꺽
        T1=.66; TE=CS('*꿀꺽*')+.95; v=ease(t,.72,TE); q_=lerp(3.7,0,v); d=ease(t,TE-.42,TE+.12); s8_land(t,d); c=(0,14,1.75); R_=2.15; tot=ease(t,TE-.05,TE+.15)
        n0={o.name for o in bpy.data.objects}
        if tot<1: sunball(c,R_,t,0,lerp(1.25,1,d))
        mr=R_*1.045*(11.9+17.2)/(14+17.2); mz=c[2]-.02; sx=(11.9+17.2)/(14+17.2)
        mp=(q_*1.28*sx,11.9,(mz-.3)*sx+.3+.0); q=opening(t,(-2.35,-6,2.30),.0128,(mp[0]*.38,-6,1.0),T1,.72)
        if q: jball(q[0],q[1],q[2],0)
        elif t<T1+.16: w=(t-T1)/.16; jball((lerp(1.55,mp[0],w),lerp(-6,11.9,w),lerp(1.0,mp[2],w)),lerp(.72,mr,w),0,0)
        else: s8_disk(mp,mr,1,lerp(.55,1,d)); puff(mp,mr*.8,(t-T1-.16)/.3)
        if tot>0: corona((c[0],c[1]+.4,c[2]),[(0,0,5.6,1.4*tot)]+[(x,z,4.7,.5*tot) for x,z in((-1.7,.5),(1.6,-.6),(.7,1.5),(-.6,-1.6))],'s8co')
        for o in bpy.data.objects:
            if o.name not in n0: o.visible_shadow=False
        for i,(x,y,s,c_,h) in enumerate(((-2.3,-3.2,1.0,'#c94b3a','#2a1c14'),(-.9,-3.6,.82,'#e3a72f','#1a1410'),(2.1,-3.0,1.08,'#3a6fb0','#3a2416'))): s8_kid(x,y,-3.86+.10*abs(math.sin(t*5+i))*(t>TE and t<TE+1.2),s,c_,h)
        k_=pop(t,CS('*꿀꺽*')+.12)
        if k_ and t<s0(1): tag('꿀꺽!',(2.9,-2,-1.05),124,S8Y,min(1,k_)*(1-ease(t,s0(1)-.12,s0(1))),max(.05,k_))
        k_=pop(t,CS('어떻게 태양을'))
        if k_: tag('이렇게 딱 맞게?',(0,-2,-1.35),92,S8Y,min(1,k_),max(.05,k_))
        cam((-.15+.3*sm(t/6),-17.2,.3),(0,0,.3),56)
    elif t<s0(3)-.2:                                      # 400배 크고, 400배 멀다 → 크기가 비슷해 보인다
        u=t-s0(2)+.2; stars(t); z=-1.55; xe,xm,xs=-4.15,-2.35,3.35; rs=1.62; rm=rs*(xm-xe)/(xs-xe)*.98; T2=CS('약 *400배* 멀'); T3=CS('그래서 크기'); g=ease(u,.1,.7)
        earth((xe-.15,0,z),.30,(1,0,0),t); s8_disk((xm,0,z),rm*ease(u,0,.25)+.001,1,1,(.10,.10,.11)); sunball((xs,0,z),rs*ease(u,.05,.4)+.01,t,0,.8); k=rs/(xs-xe)
        for s_ in(-1,1): cyl((xe+.15,.3,z+s_*k*.15),(lerp(xe+.15,xs,g),.3,z+s_*k*lerp(.15,xs-xe,g)),.016,M(S8Y,.5,0,1.3),n=8)
        tag('지구',(xe-.15,-.5,z-.75),58); tag('달',(xm,-.5,z-1.0),66); tag('태양',(xs,-.5,z-2.15),66,'#ffb37a'); k_=pop(t,CS('태양은 달')+.75)
        if k_ and t<T3+.1: tag('약 400배 크고',(1.15,-.6,3.9),92,S8Y,min(1,k_)*(1-ease(t,T3-.05,T3+.1)),max(.05,k_))
        k_=pop(t,T2+.15)
        if k_ and t<T3+.1:
            tag('약 400배 멀리',(1.15,-.6,2.75),92,'#8fd0ff',min(1,k_)*(1-ease(t,T3-.05,T3+.1)),max(.05,k_)); a=min(1,k_); arrow((xe,-.4,z+1.95),(lerp(xe,xs,a),-.4,z+1.95),M((.10,.52,1),.4,0,1.5),.07)
        k_=pop(t,T3+.1)
        if k_:
            w=min(1,k_); tag('하늘에서 보면',(-.1,-.6,3.05),74,'#ffffff',w,max(.05,k_)); n0={o.name for o in bpy.data.objects}; sunball((-1.5,-.5,1.45),.92*w,t,0,.55); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name not in n0 and o.name.startswith('q')]; s8_disk((1.35,-.5,1.45),.92*w,1,1,(.10,.10,.11))
            for s_ in(-1,1): [box((.20,.03,.03),(-3.0+i*.42,-.6,1.45+s_*.94),M(S8Y,.5,0,1.3),.005) for i in range(15)]
            k2=pop(t,T3+.7)
            if k2: tag('거의 같다!',(0,-.6,-.05+.12),84,S8Y,min(1,k2),max(.05,k2))
        cam((-.15+.3*sm(u/5),-17.2,.5),(0,0,.35),56)
    elif t<s0(4)-.25:                                     # 태양 - 달 - 지구
        u=t-s0(3)+.2; stars(t); z=-.35; T2=CS('달이 태양을 가'); T3=CS('이게 *일식'); g=ease(t,T2-.3,T2+.4); xm=.25; xe=3.35; zm=z+2.1*(1-g); sunball((-4.35,1.0,z),1.85,t,0,.9); earth((xe,0,z),1.20,(-1,0,0),t); s8_rays(-2.5,xm-.4 if g>.9 else 2.0,z,(-.36,0,.36),t); s8_rays(-2.5,2.1,z,(-1.0,1.0),t)
        rm=.40; ob('mo',sph(rm,sunmat('moon',(-1,0,0),1.1,.03,rm)),(xm,0,zm)); curve([(xm+rm*1.06*math.cos(a),-.02,zm+rm*1.06*math.sin(a)) for a in np.linspace(0,6.2832,65)[:-1]],.022,M((1,.30,.04),.4,0,2.8),True)
        if g>.6: k=(g-.6)/.4; s8_cone(xm,lerp(xm,xe-1.1,k),z,rm,lerp(rm,.13,k),(.005,.006,.015),.88,-.05); s8_cone(xm,lerp(xm,xe-.95,k),z,rm,lerp(rm,.74,k),(.02,.025,.06),.45,-.02); ob('sp',sph(.20,M((.002,.002,.004),1),(.45,1,1)),(xe-1.13,-.28,z)) if k>.95 else None
        for i,(nm,x,zz,c) in enumerate((('태양',-3.9,z-2.35,'#ffb37a'),('달',xm,(zm if g<1 else z)-.95,'#ffffff'),('지구',xe,z-1.75,'#9fdcff'))):
            k_=pop(t,s0(3)+.05+i*.33)
            if k_: tag(nm,(x,-.7,zz),82,c,min(1,k_),max(.05,k_))
        k_=pop(t,T3)
        if k_: tag('일식',(0,-.7,4.0),170,S8Y,min(1,k_),max(.05,k_))
        cam((-.15+.3*sm(u/5),-17.2,.6),(0,0,.35),56)
    elif t<s0(5)-.3:                                      # 그림자가 닿는 좁은 곳
        u=t-s0(4)+.25; D=s0(5)-s0(4); stars(t); c=Vector((.25,0,-.75)); R_=3.05; earth(tuple(c),R_,(-.35,-1,.25),t*.3); TN=CS('*좁은 곳*'); th=lerp(-.62,.50,sm(u/D*1.05)); P=lambda a,el,r: c+Vector((math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el)))*r; el=lambda a:.30-.16*a
        def spot(a,rr,al,rad):                             # 땅 위의 그림자
            n=P(a,el(a),1)-c; o=ob('sp',lathe([(.0001,0)]+[(rr*v,-(R_-math.sqrt(R_*R_-(rr*v)**2))) for v in(.25,.5,.75,1)],s8_shade(al),48),tuple(P(a,el(a),rad))); o.rotation_euler=n.to_track_quat('Z','Y').to_euler()
        spot(th,1.05,.42,R_*1.060); spot(th,.27,.93,R_*1.066)
        for i in range(26):                                # 그림자가 지나간 띠
            a=-.66+i*.05
            if a<th-.13 and i%2==0: p=P(a,el(a),R_*1.062); ball(tuple(p),.055,M(S8Y,.5,0,1.6))
        mp=(lerp(-3.1,-1.6,sm(u/D)),-3.4,3.15); ob('mo',sph(.62,sunmat('moon',(-.5,.8,.3),1.1,.05,.62)),mp); curve([(mp[0]+.655*math.cos(a),mp[1],mp[2]+.655*math.sin(a)) for a in np.linspace(0,6.2832,65)[:-1]],.028,M((1,.30,.04),.4,0,2.8),True); tag('달',(mp[0]-1.1,mp[1],mp[2]),76); k_=pop(t,TN)
        if k_: q=P(th,el(th),R_*1.2); tag('여기에서만!',(1.6,-3.9,2.55),100,S8Y,min(1,k_),max(.05,k_)); LEAD.append(((1.35,-3.9,2.10),(q[0]+.18,-3.9,q[2]+.35),S8Y,min(1,k_)))
        cam((-.15+.3*sm(u/3),-17.2,.6),(0,0,.25),56)
    elif t<s0(6)-.3:                                      # 태양 - 지구 - 달 : 월식
        u=t-s0(5)+.3; stars(t); z=-2.35; TI=CS('달이 지구 그림자'); TL=CS('이건 *월식'); TR=CS('달이 *붉'); xe=-.35; xm=3.35; re=.98; rm=.36; g=ease(t,TI-.1,TI+1.5); red=ease(t,TR-.35,TR+.35); sunball((-4.45,1.0,z),1.6,t,0,.8); earth((xe,0,z),re,(-1,0,0),t); s8_rays(-2.7,xe-1.0,z,(-.7,-.25,.25,.7),t)
        s8_cone(xe,5.9,z,re,.66,(.004,.005,.014),.80,.25); s8_cone(xe,5.9,z,re,1.75,(.020,.026,.065),.40,.30); zm=z-1.22*(1-g); wm=1-ease(t,TI+.55,TI+1.45); rr=rm*(1+.0); ob('mo',sph(rr,s8_eclmat(0,(z-zm)*1.0,.74,rr,red)),(xm,0,zm)).data.materials[0]; curve([(xm+rr*1.08*math.cos(a),-.05,zm+rr*1.08*math.sin(a)) for a in np.linspace(0,6.2832,65)[:-1]],.022,M((1,.30,.04),.4,0,2.8),True)
        for i,(nm,x,zz,c) in enumerate((('태양',-3.95,z-2.0 if False else z+2.05,'#ffb37a'),('지구',xe,z+1.45,'#9fdcff'),('달',xm,z+1.45,'#ffffff'))):
            k_=pop(t,CS('반대로')+.55+i*.33)
            if k_: tag(nm,(x,-.7,zz),76,c,min(1,k_),max(.05,k_))
        a_=ease(t,TI-.1,TI+.2)                              # 지구에서 본 달
        if a_>.03: R2=1.62*a_; gx=lerp(-(2.6+1.15)*1.62,0,ease(t,TI,TI+1.75)); ob('m2',sph(R2,s8_eclmat(gx,-.25*(1-g),2.6*1.62,R2,red)),(-.9,-.5,2.15)); tag('지구에서 본 달',(2.75,-.7,1.25),58,'#ffffff',a_)
        k_=pop(t,TL)
        if k_: tag('월식',(2.75,-.7,2.6),150,S8Y if red<.5 else '#ff9a80',min(1,k_),max(.05,k_))
        cam((-.15+.3*sm(u/6),-17.2,.6),(0,0,.35),56)
    else:                                                 # 예고 : 망원경
        u=t-s0(6)+.3; stars(t); zf=-3.9; gr=T_('s8n','#0a1410','#16271c',2,.8,.98,0,.5); grid(-30,30,np.linspace(-14,28,50),100,lambda X,Y:zf-.1+.5*np.sin(X*.25+.6)*np.clip((Y+2)/12,0,1)+.06*np.sin(X*1.3+Y),gr); g=grass(-8,8,-11,6,zf,30000,7); g.data.materials.clear(); g.data.materials.append(M('#3d6b48',.8)); area((-6,-8,6),4,620,(.70,.82,1),(0,0,-1)); area((5,-6,1),3,150,(1,.66,.36),(0,0,-2)); wh=M('#eef1f4',.22,.1); dk=M('#1c222b',.35,.4); rd=M('#d4452e',.35); b=Vector((.3,-1,-1.15)); d=Vector((.55,.25,.80)).normalized(); cyl(b-d*1.35,b+d*1.75,.44,wh); cyl(b+d*1.70,b+d*2.25,.53,dk); cyl(b+d*1.45,b+d*1.60,.465,rd); cyl(b-d*1.75,b-d*1.30,.20,dk); cyl(b-d*1.05,b-d*.90,.465,rd); cyl(b+d*.2+Vector((-.45,-.1,.18)),b-d*.9+Vector((-.45,-.1,.18)),.10,dk)
        for a in(.3,2.4,4.5): cyl(b-Vector((0,0,.35)),(b[0]+1.25*math.cos(a),b[1]+.9*math.sin(a),zf),.075,M('#8a6a45',.6))
        ball(tuple(b-Vector((0,0,.38))),.24,dk); X=roll(-6.0,-1.75,u,.1,1.5,.50); jball((X[0],-1.7,zf+.50),.50,X[1],0); k_=pop(t,CS('태양계는')+.5)
        for i in range(9): v=(i/9+t*.25)%1; p=b+d*(2.4+v*5); ball(tuple(p),.035,M((.6,.85,1),.5,0,round(2*(1-v),1)))
        if k_: tag('?',(3.0,-.6,4.1),210,S8Y,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/3.6),-17.2,.6),(0,0,.25),56)
def s8_shade(al):
    def f(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(.002,.003,.010,1); mx=A('ShaderNodeMixShader'); mx.inputs[0].default_value=al; L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    return emi(('s8sh',al),f)
SC['solar8']=dict(f=solar8)
# <<< solar8
# >>> state2
# ================= 상태변화 2 확산 : 창문 닫힌 점심시간 교실. PARKTICLE 은 냄새 입자 =================
T2Y='#ffd60a'; _t2={}
def CT(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def t2_sm(): return M((.50,.78,.05),.35,0,.55)             # 냄새 입자
def t2_air(): return M((.30,.42,.56),.35,0,.12)            # 공기 입자
def t2_room(t,zf=-3.9):
    nolink((.30,.30,.30)); box((40,40,.3),(0,0,zf-.15),T_('t2f','#8a5a33','#bb8450',1.2,.35,.55,0,.12,8,None,(3,.35,1)),.01); wl=T_('t2w','#cfd9cf','#e6ece0',1,.8,.95,0,.06); box((40,.3,22),(0,11.2,zf+11),wl,.02)
    box((40,.34,3.0),(0,11.1,zf+1.5),T_('t2w2','#5f8f86','#78a79c',1,.6,.8,0,.05),.02); box((40,.4,.16),(0,11.0,zf+3.05),M('#f2efe6',.6),.02); wd1=T_('t2d','#9a6332','#c88f52',2,.4,.6,0,.1,7,None,(.3,2,2))
    box((7.0,.2,3.6),(-3.3,10.95,zf+6.4),wd1,.05); box((6.6,.24,3.2),(-3.3,10.92,zf+6.4),T_('t2g','#2e6b46','#3f8259',5,.85,.95,0,.2),.02); rg=random.Random(5)
    for i in range(8): box((rg.uniform(.9,1.3),.05,rg.uniform(.9,1.25)),(-5.8+(i%4)*1.65,10.78,zf+(7.2 if i<4 else 5.6)),M(('#fff3c9','#ffd0c2','#cfe8ff','#d9f2c4')[i%4],.8,0,.05),.01,rot=(0,rg.uniform(-.08,.08),0))
    for x in(3.2,7.0):                                     # 닫힌 창문
        box((3.4,.22,4.4),(x,10.95,zf+6.6),M('#f4f4ef',.5),.05); box((1.45,.26,4.0),(x-.80,10.90,zf+6.6),M((.42,.72,.96),.1,0,.75),.02); box((1.45,.26,4.0),(x+.80,10.90,zf+6.6),M((.42,.72,.96),.1,0,.75),.02); box((.14,.1,.34),(x,10.74,zf+6.5),M('#8c949c',.3,.8),.03)
    cyl((-7.6,10.9,zf+8.9),(-7.6,10.7,zf+8.9),.75,M('#f8f8f4',.5)); area((7,-9,10),5,900,(1,.95,.86),(0,0,-2)); area((-8,-8,7),6,480,(.82,.91,1),(0,0,-2)); area((0,6,12),7,520,(1,1,.96),(0,6,-4))
T2C=('#d9503f','#3b78c2','#e8ab31','#4c9a63','#8a62b8','#e07f9c','#2f9a9a','#c46f33','#5b6fd0'); T2H=('#2a1c14','#15110f','#4a2e1c','#2a1c14','#1b1512')
def t2_kid(x,y,zf,s=1,i=0,mood=0,hand=0,t=0):              # 앞을 보고 앉은 학생. mood 0 눈 감음, 1 으악, 2 시치미
    P=lambda a,b,d:(x+a*s,y+b*s,zf+d*s); sk=M('#efbf98',.6) if mood!=1 else M('#d6d08c',.6); cl=M(T2C[i%9],.75); ink=M('#241b18',.4); z=1.95; R_=.47; wd1=T_('t2d','#9a6332','#c88f52',2,.4,.6,0,.1,7,None,(.3,2,2)); gy=M('#8c98a3',.35,.6)
    box((1.55*s,.85*s,.09*s),P(0,-.85,1.02),wd1,.03*s); [cyl(P(a*.68,-.85+b*.32,0),P(a*.68,-.85+b*.32,1.0),.035*s,gy,n=8) for a in(-1,1) for b in(-1,1)]; box((.85*s,.08*s,.75*s),P(0,.45,1.15),wd1,.04*s); box((.85*s,.8*s,.08*s),P(0,.1,.62),wd1,.03*s)
    bd=ob('bd',lathe(g5_cr([(.001,1.62),(.18,1.60),(.36,1.42),(.43,1.0),(.42,.66),(.001,.64)],5),cl,32),(x,y,zf)); bd.scale=(s,)*3; ball(P(0,0,z),round(R_*s,3),sk); ob('hr',sph(R_*1.05*s,M(T2H[i%5],.6)),P(0,.085,z+.085)); [ball(P(a*R_*.98,.0,z-.05),.085*s,sk) for a in(-1,1)]
    if i%3==1: [ball(P(a*.50,.12,z+.12),.17*s,M(T2H[i%5],.6)) for a in(-1,1)]
    yf=-R_*.90
    for a in(-1,1):
        if mood==1: [curve([P(a*.17+b*.075,yf-.02,z+.055),P(a*.17-b*.075,yf-.02,z-.055+.02)],.019*s,ink) for b in(-1,1)]
        elif mood==2: ball(P(a*.17+.05,yf+.0,z+.02),.052*s,ink)
        else: curve([P(a*.17+.085*math.cos(q),yf-.015,z+.02-.05*math.sin(q)) for q in np.linspace(.2,math.pi-.2,9)],.017*s,ink)
        if mood!=1: ball(P(a*.29,yf+.10,z-.13),.075*s,M('#f09a86' if mood!=2 else '#f0705c',.6),(1,.4,.65))
    if mood==1: curve([P(-.14+.28*k/12,yf+.01,z-.20+.035*math.sin(k*1.6)) for k in range(13)],.018*s,ink)
    elif mood==2: curve([P(.03+.055*math.cos(q),yf-.0,z-.18+.055*math.sin(q)) for q in np.linspace(0,6.28,17)[:-1]],.016*s,M('#a8402f',.4),True)
    else: curve([P(.09*math.cos(q),yf+.01,z-.13+.07*math.sin(q)) for q in np.linspace(math.pi+.3,2*math.pi-.3,9)],.016*s,ink)
    for a in(-1,1):
        if a>0 and hand>.02: h=P(lerp(.55,.62,hand),-.10,lerp(1.05,2.75,hand)); cyl(P(.38,0,1.38),h,.10*s,cl); ball(h,.135*s,sk)
        elif mood==1 and a<0: h=P(-.05,yf-.14,z-.08); cyl(P(-.40,-.05,1.34),P(-.50,-.42,1.45),.10*s,cl); cyl(P(-.50,-.42,1.45),h,.09*s,cl); ball(h,.125*s,sk)
        else: h=P(a*.34,-.72,1.12); cyl(P(a*.38,-.05,1.36),h,.10*s,cl); ball(h,.115*s,sk)
def t2_walk(key,n,T,src,lo,hi,sd,seed,dr=(0,0,0)):        # 아무 방향으로나 조금씩 움직이는 입자 (3차원)
    if key in _t2: return _t2[key]
    rg=np.random.default_rng(seed); N=int(T*FPS)+3; P=np.array(src,float)+rg.normal(0,.12,(n,3)); V=rg.normal(0,1,(n,3)); out=[]
    for f in range(N):
        out.append(P.copy())
        for _ in range(3): V=V*.80+rg.normal(0,.60,(n,3)); P=P+V*sd/FPS/3+np.array(dr)/FPS/3; P=np.where(P<lo,2*np.array(lo)-P,P); P=np.where(P>hi,2*np.array(hi)-P,P)
    _t2[key]=out; return out
def t2_gas(key,ns,na,w,h,T,sp,seed,clus=None,r=.17):       # 상자 속 냄새 입자(앞쪽 ns 개)와 공기 입자 : 모두 탄성 충돌
    if key in _t2: return _t2[key]
    rg=np.random.default_rng(seed); P=[]; k=0
    while len(P)<ns+na:
        k+=1; i=len(P); p=rg.uniform((-w/2+r,-h/2+r),(w/2-r,h/2-r))
        if clus:
            d=math.hypot(p[0]-clus[0],p[1]-clus[1])
            if (i<ns and d>clus[2]) or (i>=ns and d<clus[2]+.25): continue
        if all(np.hypot(*(p-q))>(2.12 if k<60000 else 2.0)*r for q in P): P.append(p)
    P=np.array(P); n=len(P); a=rg.uniform(0,6.283,n); V=np.c_[np.cos(a),np.sin(a)]*sp; out=[]; sub=12; dt=1/FPS/sub; iu=np.triu_indices(n,1)
    for f in range(int(T*FPS)+3):
        out.append(P.copy())
        for _ in range(sub):
            P=P+V*dt
            for c,L_ in((0,w/2-r),(1,h/2-r)): V[:,c]=np.where(P[:,c]>L_,-np.abs(V[:,c]),np.where(P[:,c]<-L_,np.abs(V[:,c]),V[:,c])); P[:,c]=np.clip(P[:,c],-L_,L_)
            D=P[iu[0]]-P[iu[1]]; R_=np.hypot(D[:,0],D[:,1])
            for q in np.nonzero(R_<2*r)[0]:
                i,j=iu[0][q],iu[1][q]; N=D[q]/max(R_[q],1e-6); kk=(V[i]-V[j])@N; o=(2*r-R_[q])/2; P[i]+=N*o; P[j]-=N*o
                if kk<0: V[i]=V[i]-kk*N; V[j]=V[j]+kk*N
    _t2[key]=out; return out
def t2_micro(w,h,z):                                        # 공기 속을 들여다보는 밝은 창
    nolink((.20,.27,.33))
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); d=A('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(0,6,z); L(g.outputs['Position'],d.inputs[0]); e=A('ShaderNodeEmission'); L(ramp(A,L,_mapr(A,L,d.outputs['Value'],0,14,0,1),((0,(.17,.46,.46)),(1,(.015,.09,.13)))).outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-20,6,-20),(20,6,-20),(20,6,20),(-20,6,20)],emi(('t2m',z),f)); box((w+.2,.08,h+.2),(0,.5,z),M((.010,.045,.060),.4,.1),.06); P=rrect(0,z,w+.2,h+.2,.15); curve([(a,-.35,b) for a,b in P],.05,M((.65,.95,.92),.3,0,1.1),True); area((-6,-8,8),4,560,(1,.97,.9),(0,0,0)); area((7,-7,-1),4,260,(.7,.9,1),(0,0,0))
def t2_lamp(p): L=bpy.data.lights.new('pl','POINT'); L.energy=5; L.color=(1,.4,.1); ob('pl',L,(p[0],p[1]-.8,p[2]))
def state2(t):
    zf=-3.9; fps=lambda S_,u:S_[min(len(S_)-1,max(0,int(round(u*FPS))))]
    if t<s0(2)-.2:                                        # 뿡! 냄새가 여기까지
        t2_room(t,zf); T1=.90; B=(-2.75,5.6); TN=CT('*바람도')+1.55; pos=((-2.75,5.6),(0,5.6),(2.75,5.6),(-3.0,1.0),(0,1.0),(3.0,1.0),(1.55,-4.0))
        for i,(x,y) in enumerate(pos): hit=t>TN and i==6; t2_kid(x,y,zf+(.06*abs(math.sin(t*11)) if hit and t<TN+.8 else 0),1.28 if i<6 else 1.38,i,2 if i==0 and t>T1 else 1 if hit or (t>TN-1.1+.18*i and i in(3,1,4)) else 0,0,t)
        src=(B[0]+.95,B[1]-.1,zf+1.3); q=opening(t,(-2.35,-6,2.52),.0128,src,T1,.20)
        if q: jball(q[0],q[1],q[2],0)
        u=t-T1; W_=t2_walk('a',46,5.6,src,(-5.2,-5,zf+.3),(5.2,8,zf+6.5),2.9,8,(.28,-1.35,.10))
        if u>0:
            g=min(1,u/.4)
            for p in fps(W_,u): ball(tuple(p),.105,t2_sm())
            if u<.9:                                       # 방귀 구름
                for i in range(12): a=i*.55; d=.35+1.25*sm(u/.8)*(.6+.4*math.sin(i*2.3)); ball((src[0]+d*math.cos(a),src[1]-.3,src[2]+.35+d*.75*math.sin(a)),round(.30*(1-u/.9)*(.7+.3*math.sin(i))+.02,2),M((.62,.80,.22),.8,0,.25))
            tg=(1.55,-4.0-.62-.25,zf+1.92*1.38); v=min(1,u/(TN-T1)); K=[src,(-.4,4.4,-.9),(-1.9,2.6,.6),(.6,1.6,1.9),(-.5,-.6,.2),(1.9,-1.6,1.3),(.6,-3.2,.2),tg]; C=_cr(K,16); k=sm(v)*(len(C)-1); i=int(k); p=C[i]+(C[min(i+1,len(C)-1)]-C[i])*(k-i); p=(p[0]+.05*math.sin(t*9),p[1]-.25*v,p[2]+.05*math.sin(t*8)); jball(tuple(p),lerp(.20,.24,v),t*4,0); t2_lamp(p)
            if i>2: curve([tuple(c) for c in C[max(0,i-26):i+1]]+[p],.022,M(T2Y,.5,0,1.3))
        k_=pop(t,T1+.02)
        if k_ and t<T1+1.0: tag('뿡!',(-.85,3,.95+.35),150,'#d8f25a',min(1,k_)*(1-ease(t,T1+.85,T1+1.0)),max(.05,k_))
        k_=pop(t,CT('*바람도')+.15)
        if k_ and t<s0(1): tag('창문 닫힘, 바람 없음',(1.7,2,3.3),66,'#ffffff',min(1,k_)*(1-ease(t,s0(1)-.1,s0(1))),max(.05,k_))
        k_=pop(t,TN+.02)
        if k_: tag('으악!',(-1.05,-4.5,-.55),116,'#ff8a78',min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(t/6),-17.6,3.5),(0,0,-.15),55)
    elif t<s0(3)-.25:                                     # 공기 입자와 부딪히며 방향이 바뀐다
        u=t-s0(2)+.2; w,h,z=9.4,7.0,.55; t2_micro(w,h,z); S_=t2_gas('b',7,38,w,h,5.3,2.7,104); P=fps(S_,u); f=min(len(S_)-1,int(round(u*FPS))); tr=[S_[i][0] for i in range(0,f+1)]
        for i,p in enumerate(P):
            q=(p[0],0,z+p[1])
            if i==0: jball(q,.20,t*3,0); t2_lamp(q)
            else: ball(q,.17,t2_sm() if i<7 else t2_air())
        if len(tr)>2 and t>CT('*스스로*')-.3: a=max(0,int((CT('*스스로*')-.3-s0(2)+.2)*FPS)); L_=[(p[0],.18,z+p[1]) for p in tr[a:]]; curve(L_,.035,M(T2Y,.5,0,1.5)) if len(L_)>2 else None
        TB=CT('공기 입자와'); e=1-ease(t,TB-.15,TB)
        ball((-2.9,-.6,-3.72),.20,t2_sm()); tag('냄새 입자',(-1.55,-.6,-3.72),58,'#d8f25a'); ball((1.05,-.6,-3.72),.20,t2_air()); tag('공기 입자',(2.40,-.6,-3.72),58,'#b9cfe6')
        k_=pop(t,CT('*스스로*')+.05)
        if k_ and e>.02: tag('스스로 움직여!',(0,-.6,4.95),104,T2Y,min(1,k_)*e,max(.05,k_))
        k_=pop(t,TB+.35)
        if k_: tag('부딪히면 방향이 휙!',(0,-.6,4.95),92,T2Y,min(1,k_),max(.05,k_))
        cam((-.2+.4*sm(u/5),-17.4+2.5*(1-ease(u,0,.5)),.9),(0,0,.25),56)
    elif t<s0(4)-.25:                                     # 사방으로 퍼져 나간다
        u=t-s0(3)+.25; w,h,z=9.4,7.0,.55; t2_micro(w,h,z); S_=t2_gas('c',19,44,w,h,5.2,3.3,12,(0,0,1.15)); P=fps(S_,max(0,u-.25)); TS=CT('*사방으로*'); TD=CT('이게 *확산')
        for i,p in enumerate(P):
            q=(p[0],0,z+p[1])
            if i==0: jball(q,.20,t*3,0); t2_lamp(q)
            else: ball(q,.17,t2_sm() if i<19 else t2_air())
        g=ease(t,TS-.3,TS+.5)*(1-ease(t,TD-.2,TD))
        if g>.03:
            for i in range(8): a=i*math.pi/4; c,s=math.cos(a),math.sin(a); arrow((.9*c,-.5,z+.9*s),((.9+1.7*g)*c,-.5,z+(.9+1.7*g)*s),M((1,.72,.03),.4,0,1.4),.07)
        k_=pop(t,TS)
        if k_ and t<TD: tag('사방으로!',(0,-.6,4.95),108,T2Y,min(1,k_)*(1-ease(t,TD-.12,TD)),max(.05,k_))
        k_=pop(t,TD+.05)
        if k_: tag('확산',(0,-.6,5.0),165,T2Y,min(1,k_),max(.05,k_))
        cam((-.2+.4*sm(u/4),-17.4,.9),(0,0,.25),56)
    elif t<s0(5)-.25:                                     # 가까운 사람부터 차례로 손을 든다 (위에서 본 교실)
        u=t-s0(4)+.25; t2_room(t,zf); pos=[(x,y) for y in(5.4,1.2,-3.0) for x in(-3.5,-1.17,1.17,3.5)]; B=(-3.5,5.4); od=sorted(range(1,12),key=lambda i:math.hypot(pos[i][0]-B[0],pos[i][1]-B[1])); T0=.55; W_=t2_walk('d',120,4.2,(B[0],B[1],zf+2.3),(-5.4,-6,zf+1.6),(5.4,7.5,zf+3.6),6.6,4,(1.25,-1.9,0))
        for i,(x,y) in enumerate(pos):
            n=od.index(i) if i else -1; th=T0+.10+.20*n; h=ease(u,th,th+.18) if i else 0; t2_kid(x,y,zf,1.02,i,2 if i==0 else (1 if h>.5 else 0),h,t); k_=pop(u,th+.05)
            if i and k_: tag(str(n+1),(x-.1,y,zf+3.55),86,T2Y,min(1,k_),max(.05,k_))
        for p in fps(W_,max(0,u-.15)): ball(tuple(p),.10,t2_sm())
        p=fps(W_,max(0,u-.15))[3]; jball((p[0],p[1],zf+3.3),.22,t*3,0); tag('뿡',(B[0]-.35,B[1],zf+3.5),80,'#d8f25a',1-ease(u,1.2,1.5)); k_=pop(t,CT('그래서 *가까')+.35)
        if k_: tag('가까운 순서대로!',(0,9.0,zf+3.2),96,'#ffffff',min(1,k_),max(.05,k_))
        an=math.radians(50); D=17.6; cam((-.2+.4*sm(u/3),.6-D*math.cos(an),-2.6+D*math.sin(an)),(0,.6,-2.6),49)
    elif t<s0(6)-.3:                                      # 물속의 잉크
        u=t-s0(5)+.25; t2_room(t,zf-.0); TD=CT('잉크를')+.45; TS=CT('*젓지'); wd1=T_('t2d2','#9a6332','#c88f52',1.2,.35,.55,0,.1,7,None,(.3,2,2)); box((13,7,.4),(0,-1,-3.55),wd1,.06); box((12.6,.3,6),(0,-4.1,-6.6),wd1,.05); x,y=.1,-1.6; z0=-3.33; R_=2.35; H=4.6; lv=z0+3.9; gl=clear((.95,.98,1),.34); v=max(0,t-TD-.28); tt=ease(v,.1,2.1)
        ob('bk',lathe([(.001,z0),(R_-.2,z0),(R_,z0+.2),(R_,z0+H),(R_+.14,z0+H+.10)],gl,72),(x,y,0)); ob('wa',lathe([(.001,z0+.08),(R_-.22,z0+.08),(R_-.06,z0+.25),(R_-.06,lv)],clear((lerp(.90,.50,round(tt,2)),lerp(.97,.58,round(tt,2)),1.0),.22),72),(x,y,0)); cyl((x,y,lv-.02),(x,y,lv),R_-.07,clear((lerp(.86,.55,round(tt,2)),.95,1),.5)); curve([(x+(R_-.05)*math.cos(a),y+(R_-.05)*math.sin(a),lv) for a in np.linspace(0,6.2832,97)[:-1]],.022,M('#dff4ff',.2,0,.8),True)
        ik=M((.030,.035,.55),.4,0,.35); dz=ease(t,s0(5)+.5,TD-.1); up=ease(t,TD+.5,TD+1.1); dx,dzz=x,lerp(8.4,lv+1.15,dz)+10*up; cyl((dx,y,dzz),(dx,y,dzz+.9),.045,clear((.93,.98,1),.5),.16); cyl((dx,y,dzz+.9),(dx,y,dzz+2.3),.16,clear((.93,.98,1),.45)); cyl((dx,y,dzz+.55),(dx,y,dzz+1.7),.11,ik); ob('bu',sph(.34,M('#c8392c',.5),(.8,.8,1.5)),(dx,y,dzz+2.75))
        if TD-.25<t<TD+.28: q=max(0,t-TD)/.28; ball((x,y,lerp(dzz-.10,lv,q*q)),.13,ik,(1,1,1.2))
        if v>0:                                            # 잉크 입자가 물 입자 사이로 퍼진다
            key='ink'
            if key not in _t2:
                rg=np.random.default_rng(3); n=420; Pp=np.array((0,0,lv-.25))+rg.normal(0,.13,(n,3)); Vv=rg.normal(0,1,(n,3)); out=[]
                for f in range(int(4.2*FPS)):
                    out.append(Pp.copy())
                    for _ in range(3):
                        Vv=Vv*.82+rg.normal(0,.57,(n,3)); Pp=Pp+Vv*3.3/FPS/3; Pp[:,2]-=.55/FPS/3; r=np.hypot(Pp[:,0],Pp[:,1]); m=r>R_-.2; Pp[m,:2]*=((R_-.2)*2/r[m]-1)[:,None]; Pp[:,2]=np.where(Pp[:,2]>lv-.08,2*(lv-.08)-Pp[:,2],Pp[:,2]); Pp[:,2]=np.where(Pp[:,2]<z0+.2,2*(z0+.2)-Pp[:,2],Pp[:,2])
                _t2[key]=out
            for p in fps(_t2[key],v): ball((x+p[0],y+p[1],p[2]),.065,ik)
            if v<.35: [curve([(x+(.25+r_*v*4)*math.cos(a),y+(.25+r_*v*4)*math.sin(a),lv+.02) for a in np.linspace(0,6.28,49)[:-1]],.02,M('#ffffff',.3,0,1),True) for r_ in(.6,1.1)]
        jball((-3.55,-2.6,z0+.45),.45,.25*math.sin(t*2),0); k_=pop(t,s0(5)+.15)
        if k_ and t<TS: tag('물속에서도',(0,-2,5.0),108,'#8fd0ff',min(1,k_)*(1-ease(t,TS-.12,TS)),max(.05,k_))
        k_=pop(t,TS+.1)
        if k_: tag('젓지 않아도!',(0,-2,5.0),112,T2Y,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/5),-17.2,1.3),(0,0,.25),56)
    else:                                                 # 예고 : 얼음 속
        u=t-s0(6)+.3; nolink((.42,.56,.72))
        def f(A,L):
            g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); e=A('ShaderNodeEmission'); L(ramp(A,L,_mapr(A,L,s.outputs[2],-6,14,0,1),((0,(.62,.80,.95)),(.5,(.22,.48,.80)),(1,(.05,.17,.45)))).outputs[0],e.inputs[0]); return e.outputs[0]
        quad([(-30,20,-16),(30,20,-16),(30,20,30),(-30,20,30)],emi(('t2i',),f)); sn=T_('t2s','#c9dcef','#f4f9ff',1.5,.7,.9,0,.3); grid(-20,20,np.linspace(-14,20,50),90,lambda X,Y:-3.7+.16*np.sin(X*.6+Y*.4)+.9*np.clip((Y-7)/9,0,1)*(1+.6*np.sin(X*.33)),sn); area((-6,-9,9),4,760,(1,.96,.90),(0,0,-1)); area((7,-7,2),4,330,(.55,.78,1),(0,0,-1)); area((0,5,8),4,520,(.8,.92,1),(0,0,-1)); rg=random.Random(4)
        for i in range(70): x=rg.uniform(-6,6)+.3*math.sin(t*1.1+i); ball((x,rg.uniform(-6,6),8-((rg.uniform(0,13)+t*rg.uniform(1,1.6))%13)),rg.choice((.03,.045,.06)),M('#ffffff',.6,0,.9))
        S_=3.9; c=(0,0,-1.55); o=box((S_,S_*.8,S_),c,clear((.80,.93,1),.50,.10,(.75,.92,1)),.38,rot=(0,0,.38+.10*sm(u/3.6)))
        for i in range(26): a,b,d=rg.uniform(-1.5,1.5),rg.uniform(-1,1),rg.uniform(-1.5,1.5); ball((c[0]+a,c[1]+b,c[2]+d),rg.choice((.03,.05,.08)),clear((1,1,1),.6,.30,(1,1,1)))
        for i in range(5): a=rg.uniform(-1.3,1.3); z=rg.uniform(-1.2,1.0); curve([(c[0]+a+.35*k*math.cos(i*2)+.08*math.sin(k*7),c[1]-.9,c[2]+z+.30*k) for k in np.linspace(0,1.8,9)],.012,M('#ffffff',.4,0,.7))
        jball(c,.72,.15,0); L=bpy.data.lights.new('pl','POINT'); L.energy=70; L.color=(1,.5,.2); ob('pl',L,(0,-1.2,c[2]+.8)); k_=pop(t,CT('가만히')+.35)
        if k_: tag('?',(0,-.6,3.1),230,T2Y,min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/3.6),-17.2,1.1),(0,0,.1),56)
SC['state2']=dict(f=state2)
# <<< state2
# >>> elec2
# ================= 전기 2 정전기 유도 : 꼬마전구 걸린 파티 방. PARKTICLE 은 캔 속의 전자 =================
E2Y='#ffd60a'; E2R=(1,.10,.10); E2B=(.03,.22,1)
def CE(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def e2_room(t,zf=-3.5,k=1.0,tb=True):                              # 파티 방 : 벽, 깃발 줄, 꼬마전구, 식탁보
    nolink((.055,.030,.065)); box((44,.3,34),(0,8,6),T_('e2w','#5a2f63','#74407a',.6,.8,.95,0,.08),.02)
    if tb: box((44,9,.5),(0,1.0,zf-.25),T_('e2t','#f0dcc0','#fff3df',2,.6,.85,0,.08),.10); box((44,.3,9),(0,-3.45,zf-4.8),T_('e2t2','#d9b894','#eed3b2',1.2,.7,.9,0,.12,6,None,(2.2,1,.3)),.06); box((44,.34,.28),(0,-3.5,zf-.75),M('#e0563f',.6),.04)
    else: box((44,30,.3),(0,-3,-7.2),T_('e2f','#6a3a2a','#94563c',1,.4,.6,0,.1,7,None,(.3,2,2)),.02)
    cs=('#ff6b57','#ffd23e','#49c6b7','#7c9bff','#ff9bc2')
    for r,(z0,sg,y) in enumerate(((7.2,1.2,7.0),(3.6,1.0,7.4))):
        f=lambda x,z0=z0,sg=sg:z0-sg*math.cos(x*.42+r*1.4)*.6-.02*x*x*.5; curve([(x,y,f(x)) for x in np.linspace(-10,10,70)],.035,M('#f4ead8',.6))
        for i in range(21):
            x=-9.6+i*.96
            if r==0: a=.36; me=bpy.data.meshes.new('fl'); w=.06*math.sin(t*1.6+i); me.from_pydata([(x-a,y,f(x-a)),(x+a,y,f(x+a)),(x,y-.1+w,f(x)-.95)],[],[(0,1,2)]); ob('fl',me,m=M(cs[i%5],.7))
            else: c=((1,.55,.18),(1,.80,.35),(1,.42,.30))[i%3]; cyl((x,y,f(x)),(x,y,f(x)-.16),.06,M('#2a2030',.5),n=10); ball((x,y,f(x)-.30),.16,M(c,.3,0,round(5*k*(.8+.2*math.sin(t*2+i*1.7)),1)),(.9,.9,1.2))
    for x,z,c,s in((-6.1,-.9,'#49c6b7',1.15),(6.4,1.5,'#ff6b57',1.2),(5.3,.1,'#7c9bff',1.1)): o=ob('bb',sph(s,M(c,.25),(1,1,1.14)),(x,6.6,z+.10*math.sin(t*.9+x)))
    area((-6,-9,8),5,820*k,(1,.93,.84),(0,0,-1)); area((7,-7,4),4,330*k,(.80,.74,1),(0,0,-1)); area((0,5,9),5,420*k,(1,.66,.50),(0,2,-1))
def e2_sign(p,s,r,es=2.2,c=(1,1,1)):                       # + 또는 − 표시
    m=M(c,.4,0,es); box((r*1.1,.05,r*.30),p,m,.01)
    if s>0: box((r*.30,.05,r*1.1),p,m,.01)
def e2_el(p,r=.18,pk=False,t=0):                           # 전자
    if pk: jball(p,r*1.55,0,0); L=bpy.data.lights.new('pl','POINT'); L.energy=5; L.color=(1,.4,.1); ob('pl',L,(p[0],p[1]-.9,p[2])); e2_sign((p[0],p[1]-r*1.65,p[2]-r*.62),-1,r*.9,3)
    else: ball(p,r,M(E2B,.3,0,.75)); e2_sign((p[0],p[1]-r*1.02,p[2]),-1,r)
def e2_nu(p,r=.29,g=0): ball(p,r,M(E2R,.3,0,round(.45+1.2*g,1))); e2_sign((p[0],p[1]-r*1.02,p[2]),1,r)
def e2_balloon(p,s=1,tilt=0,q=0,stick=(0,0,-1),L_=3.2,t=0): # 노란 풍선과 막대. q : (−) 표시
    m,n,b,A,L=nodes('e2b'); b.inputs['Base Color'].default_value=(.98,.60,.02,1); b.inputs['Roughness'].default_value=.14; b.inputs['Coat Weight'].default_value=.6; b.inputs['Subsurface Weight'].default_value=.2; e=bpy.data.objects.new('bl',None); S.collection.objects.link(e); e.location=p; e.scale=(s,)*3; e.rotation_euler=(0,tilt,0)
    pr=[(.001,-1.62),(.10,-1.60),(.16,-1.55),(.07,-1.46),(.10,-1.40)]+[(1.25*math.sin(a)**(1.0 if a<1.57 else .88),1.35*-math.cos(a) if a>1.57 else -1.40*math.cos(a)) for a in np.linspace(.12,math.pi-.001,40)]; ob('ba',lathe(pr,m,64),parent=e); cyl((0,0,-1.55),(0,0,-1.55-L_),.075,M('#ffffff',.4)).parent=e
    if q>.03:
        for a,z in((-.95,.55),(-.35,.85),(.35,.80),(.95,.45),(-1.05,-.20),(-.40,.10),(.30,.05),(.95,-.35),(-.55,-.65),(.20,-.75)):
            r=1.25*math.sqrt(max(0,1-(z/1.37)**2)); x=r*math.sin(a); y=-r*math.cos(a)
            o=ball((x,y-.02,z),.155,M(E2B,.3,0,.8)); o.parent=e; o.scale=(min(1,q),)*3
            if q>.5: o=box((.18,.05,.05),(x,y-.19,z),M((1,1,1),.4,0,2.2),.01); o.parent=e
    return e
def e2_can(p,r,L_,rot=0,yaw=0,g=0):                        # 알루미늄 캔. 축은 y 방향 (앞이 윗면). rot : 구른 각
    e=bpy.data.objects.new('cn',None); S.collection.objects.link(e); from mathutils import Matrix; e.matrix_world=Matrix.Translation(p)@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(rot,4,'Y')@Matrix.Rotation(math.pi/2,4,'X'); al=T_('e2al','#b9c0c7','#e4e9ed',6,.20,.32,.92,.02); h=L_/2; k=r
    ob('c1',lathe([(.001,-h+.10*k),(.62*k,-h+.10*k),(.72*k,-h),(.80*k,-h),(.97*k,-h+.18*k),(k,-h+.30*k),(k,h-.36*k),(.80*k,h-.08*k),(.80*k,h),(.75*k,h),(.72*k,h-.07*k),(.001,h-.07*k)],al,72),parent=e); ob('c2',lathe([(k*1.004,-h+.42*k),(k*1.004,h-.48*k)],M('#1f8f86',.28,.35),72),parent=e)
    ob('c3',lathe([(k*1.008,-h*.25),(k*1.008,h*.20)],M('#f6f2e6',.35),72),parent=e)
    for h_,c in((.34,'#ffd23e'),(-.40,'#ffd23e')): ob('c4',lathe([(k*1.012,h*h_-.05*k),(k*1.012,h*h_+.05*k)],M(c,.35),72),parent=e)
    o=ob('tb',lathe([(.10*k,0),(.10*k,.03*k),(.22*k,.03*k),(.22*k,0)],M('#d7dce0',.2,.95),32),(0,.20*k,h-.05*k),parent=e); o.scale=(1,1.5,1); o=ob('hl',lathe([(.001,0),(.26*k,0)],M('#15171a',.6),32),(0,-.34*k,h-.062*k),parent=e); o.scale=(1,1.15,1); return e
def e2_xray(x,z,t,mv,gp=0,lt=1,W_=6.3,H_=3.9,hi=0):        # 캔 속 : 원자핵은 제자리, 전자만 움직인다 (같은 수)
    P=rrect(x,z,W_,H_,.55); slab(P,.45,.05,M((.035,.050,.070),.35,.3),.01); curve([(a,-.35,b) for a,b in P],.085,T_('e2al','#b9c0c7','#e4e9ed',6,.20,.32,.92,.02),True); curve([(a,-.44,b) for a,b in P],.025,M((.70,.88,1),.3,0,1.2),True); nx,nz=6,3; dx=1.0; dz=1.14
    if hi>.02:
        for sg,c in((1,(1,.06,.05)),(-1,(.02,.16,1))): slab(rrect(x+sg*W_*.335,z,W_*.25,H_-.45,.3),.36,.02,M(tuple(round(.05+v*.55*hi,2) for v in c),.5,0,round(.5*hi,1)),.005)
    for i in range(nx*nz):
        c,q=i%nx,i//nx; X=(c-(nx-1)/2)*dx; Z=(q-1)*dz; e2_nu((x+X,.05,z+Z),.27,gp*(.5+.5*math.sin(t*9))); u=(c+.5)/nx; u2=u*(.50+.28*u); xe=lerp(X+.40,-W_/2+.25+u2*(W_-.4),mv); ze=Z+lerp(-.40,-.40+.26*((c*2+q)%3-1)*.5,mv); xe+=.065*math.sin(t*(4+i%3)+i*2.1); ze+=.065*math.cos(t*(4.5+i%4)+i*1.3); e2_el((x+min(W_/2-.3,xe),-.34,z+max(-H_/2+.28,ze)),.17,i==9,t)
def e2_kid(x,y,z,s,t,u):                                   # 풍선에 문지른 머리카락
    P=lambda a,b,d:(x+a*s,y+b*s,z+d*s); sk=M('#efbf98',.6); ink=M('#241b18',.4); hr=M('#2a1c14',.6); ball(P(0,0,0),round(1.15*s,3),sk); ob('hr',sph(1.20*s,hr),P(0,.20,.20)); [ball(P(a*1.12,.05,-.12),.20*s,sk) for a in(-1,1)]; ob('bd',lathe(g5_cr([(.001,-1.0),(.40,-1.02),(.80,-1.30),(1.0,-2.0),(1.25,-3.2),(1.3,-5.2)],6),M('#49a79b',.75),40),(x,y,z)).scale=(s,)*3
    for a in(-1,1): curve([P(a*.40+.17*math.cos(q),-1.06,.02+.11*math.sin(q)) for q in np.linspace(.2,math.pi-.2,12)],.035*s,ink); ball(P(a*.66,-.92,-.30),.17*s,M('#f09a86',.6),(1,.4,.65))
    curve([P(.24*math.cos(q),-1.10,-.36+.18*math.sin(q)) for q in np.linspace(math.pi+.2,2*math.pi-.2,12)],.035*s,ink); rg=random.Random(2)
    for i in range(46):                                    # 풍선 쪽으로 곤두선 머리카락
        a=lerp(-1.35,1.25,rg.random()); b=rg.uniform(-.5,.7); r=Vector((math.sin(a),b*.6,math.cos(a)*.95)).normalized()*1.18; r=Vector((r.x,r.y+.2,r.z+.2)); d=(Vector((2.3,0,2.9))-r).normalized(); n=r.normalized(); l=rg.uniform(.45,.95)*u; curve([P(*(r+n*(l*v*(1-v*.5))+d*(l*v*v*.8)+Vector((.05*math.sin(t*7+i)*v,0,0)))) for v in np.linspace(0,1,8)],.020*s,hr)
def e2_bolt(a,b,t,k):                                      # 전자가 옮겨 가는 길
    for j in range(5): v=(t*1.1+j/5)%1; p=[lerp(c,d,v) for c,d in zip(a,b)]; e2_el((p[0]+.25*math.sin(v*3.1+j),p[1],p[2]),.13*k)
def elec2(t):
    zf=-3.5
    if t<s0(2)-.2:                                        # 빈 캔이 풍선에게 스르륵
        e2_room(t,zf); R_=1.02; T1=.84; TG=CE('풍선한테')+.05; x0=-2.9; g=max(0,t-TG); xc=x0+(.5*1.25*min(g,1.15)**2+1.25*1.15*max(0,g-1.15))*.98; xc=min(xc,x0+4.15-.0); bx=lerp(8.2,.55,ease(t,.55,TG+.02)) ; bx=max(bx,xc+2.95) if t>TG else bx; c=(xc,-.9,zf+R_); e2_can(c,R_,2.5,(xc-x0)/R_,-.42); e2_balloon((bx,-1.0,zf+2.25+.05*math.sin(t*3)),1.0,-.55,0,L_=4.0)
        q=opening(t,(-2.35,-6,2.52),.0128,(c[0]+.1,c[1]-.6,c[2]+.95),T1,.30)
        if q: jball(q[0],q[1],q[2],0)
        elif t<T1+.35: v=(t-T1)/.35; jball((c[0]+.1,c[1]-.6-.5*v,c[2]+.95-.6*v),.30*(1-v)+.02,v*4,0)
        puff((c[0],c[1]-1.2,c[2]+.3),.75,(t-T1-.05)/.5)
        if t>T1+.3: L=bpy.data.lights.new('pl','POINT'); L.energy=16*(.7+.3*math.sin(t*6)); L.color=(1,.42,.1); ob('pl',L,(c[0]-.2,c[1]-1.8,c[2]+.1))
        if g>.15:
            for i in range(3): z_=c[2]-.35+i*.42; a=min(1,g*2); box((.75*a,.04,.05),(xc-1.55-.18*(i%2)-.37*a,-1.2,z_),M((1,1,1),.5,0,1.2),.01)
        k_=pop(t,TG+.45)
        if k_ and t<s0(1)+.2: tag('스르륵~',(xc-.2,-1.2,zf+3.35),112,E2Y,min(1,k_)*(1-ease(t,s0(1)+.08,s0(1)+.2)),max(.05,k_))
        k_=pop(t,1.0)
        if k_ and t<TG+.4: tag('빈 캔',(x0+.1,-1.2,zf+2.75),84,'#ffffff',min(1,k_)*(1-ease(t,TG+.25,TG+.4)),max(.05,k_))
        k_=pop(t,CE('손도 안')+.75)
        if k_: tag('누가?',(xc-.1,-1.2,zf+3.3),130,E2Y,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(t/5),-17.0,3.3),(0,0,-.35),56)
    elif t<s0(3)-.2:                                      # 머리카락에 문질러 (−)전기
        u=t-s0(2)+.2; e2_room(t,zf,1,False); TM_=CE('*(−)전기*'); rb=1-ease(t,TM_-.25,TM_+.25); up=1-rb; w=math.sin(u*13)*rb; bx=-.55+1.0*w+2.9*up; bz=.98+.10*abs(w)+1.25*up; e2_kid(-.75,0,-2.0,1.12,t,.25+.75*up); e2_balloon((bx,-.3,bz),1.22,lerp(-1.40,-.55,up),ease(u,.2,2.2),L_=3.4)
        if .15<u and rb>.3: e2_bolt((-1.25,-1.9,-.95),(bx-.2,-1.9,bz+.2),t,1.0); tag('전자',(-3.35,-1.9,-.35),80,'#8fb8ff',ease(u,.3,.5)*rb); arrow((-2.35,-1.9,-.55),(-2.35,-1.9,.75),M(E2B,.4,0,1.0),.08)
        k_=pop(t,TM_+.1)
        if k_: tag('풍선은 (−)',(-2.05,-2,4.55),112,'#8fb8ff',min(1,k_),max(.05,k_))
        cam((-.2+.4*sm(u/4),-17.2,.9),(0,0,.1),56)
    elif t<s0(5)-.25:                                     # 캔 속을 들여다보면 : 전자가 먼 쪽으로
        u=t-s0(3)+.2; e2_room(t,-4.0,.55); TM_=CE('캔 속 *전자'); TN=CE('원자핵은'); TA=s0(4); TI=CE('이게 *정'); mv=ease(t,TM_+.1,CE('*먼 쪽*으로')+.75); gp=ease(t,TN,TN+.2)*(1-ease(t,TA-.35,TA-.05)); near=ease(t,TA-.05,TA+.25); far=ease(t,CE('먼 쪽은 *(')-.05,CE('먼 쪽은 *(')+.2); cx,cz=-1.50,-.15
        bx=lerp(8.0,3.72,ease(t,s0(3)-.05,s0(3)+1.05)); e2_xray(cx,cz,t,mv,gp,1,hi=min(near,1)*.5+far*.5); e2_balloon((bx,-.2,cz+.15+.04*math.sin(t*2.4)),1.20,0,1,L_=2.2)
        if mv>.03 and t<TN: arrow((cx+1.3,-.9,cz+2.55),(cx+1.3-2.8*min(1,mv*1.3),-.9,cz+2.55),M(E2B,.4,0,1.1),.11)
        for nm,T,T_e,c,s_ in(('캔 속 전자',s0(3)+.35,TM_,'#ffffff',100),('전자가 먼 쪽으로!',TM_+.25,TN,E2Y,100),('원자핵은 제자리',TN+.05,TA-.1,'#ff9a8f',104),('정전기 유도',TI+.05,99,E2Y,140)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(0,-1,4.55),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        k_=pop(t,TA+.35)
        if k_: tag('가까운 쪽',(cx+2.0,-1,cz+2.55),66,'#ffb3ab',min(1,k_),max(.05,k_)); tag('(+)',(cx+2.0,-1,cz-2.65),110,'#ff8a78',min(1,k_),max(.05,k_))
        k_=pop(t,CE('먼 쪽은 *(')+.1)
        if k_: tag('먼 쪽',(cx-2.1,-1,cz+2.55),66,'#b3ccff',min(1,k_),max(.05,k_)); tag('(−)',(cx-2.1,-1,cz-2.65),110,'#8fb8ff',min(1,k_),max(.05,k_))
        if t>TA-.1: cz_=.0
        tag('풍선',(3.75,-1.5,cz+2.25),62,'#ffe08a',ease(u,.9,1.2)*(1-ease(t,TA-.1,TA+.1)*0)); cam((-.2+.4*sm(u/10),-17.3,.9),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 당기는 힘 > 미는 힘
        u=t-s0(5)+.25; e2_room(t,zf); TP=CE('먼 쪽을 미는'); TB=TP+.75; TR=CE('캔이 *끌'); R_=1.72; g=max(0,t-TR+.1); dx=min(2.1,.5*2.3*g*g); xc=-2.0+dx; bx=3.0+max(0,dx-.95); c=(xc,-.6,zf+R_); th=dx/R_; cyl((xc,.9,c[2]),(xc,-.55,c[2]),R_,T_('e2al','#b9c0c7','#e4e9ed',6,.20,.32,.92,.02),n=80); cyl((xc,-.55,c[2]),(xc,-.60,c[2]),R_*.93,M((.045,.060,.085),.35,.3),n=80)
        curve([(xc+R_*.97*math.cos(a),-.62,c[2]+R_*.97*math.sin(a)) for a in np.linspace(0,6.2832,97)[:-1]],.07,T_('e2al','#b9c0c7','#e4e9ed',6,.20,.32,.92,.02),True); [ball((xc+R_*.97*math.cos(a-th),-.68,c[2]+R_*.97*math.sin(a-th)),.085,M('#1f8f86',.3,.2)) for a in np.linspace(0,6.2832,13)[:-1]]
        for i,(a,b) in enumerate(((1.28,0),(1.02,.72),(1.02,-.72),(.50,.34),(.50,-.38),(-.18,.05),(-.15,.88),(-.15,-.85))): e2_nu((xc+a,-.78,c[2]+b),.20)
        for i,(a,b) in enumerate(((-1.28,.18),(-1.25,-.32),(-.98,.72),(-.98,-.78),(-.72,.12),(-.70,-.36),(-.50,.52),(-.48,1.12))): e2_el((xc+a+.03*math.sin(t*5+i),-.86,c[2]+b+.03*math.cos(t*4+i*2)),.155,i==0,t)
        e2_balloon((bx,-.7,c[2]+.55+.04*math.sin(t*2.4)),1.18,-.35,1,L_=3.4); fr=M((.95,.030,.018),.4,0,1.2); a1=ease(t,s0(5)+.05,s0(5)+.45); a2=ease(t,TP-.02,TP+.3); pl=1+.10*math.sin(t*9)*(t>TB)
        if a1>.03: arrow((xc+.45,-1.3,c[2]+R_+.55),(xc+.45+2.55*a1*pl,-1.3,c[2]+R_+.55),fr,.17); tag('당기는 힘',(xc+1.55,-1.4,c[2]+R_+1.45),92,'#ff8a78',a1)
        if a2>.03: arrow((xc-.55,-1.3,c[2]+R_+.55),(xc-.55-1.15*a2,-1.3,c[2]+R_+.55),fr,.10); tag('미는 힘',(xc-1.45 if dx<.2 else xc-1.45,-1.4,c[2]+R_+1.30),66,'#ffb3ab',a2)
        k_=pop(t,TB)
        if k_ and t<TR: tag('당기는 힘이 더 커!',(0,-1.2,4.65),104,E2Y,min(1,k_)*(1-ease(t,TR-.12,TR)),max(.05,k_))
        k_=pop(t,TR+.1)
        if k_: tag('끌려온다!',(0,-1.2,4.65),130,E2Y,min(1,k_),max(.05,k_))
        cam((-.2+.4*sm(u/5),-17.2,1.0),(0,0,.1),56)
    else:                                                 # 예고 : 끊긴 전선과 꺼진 전구
        u=t-s0(6)+.3; e2_room(t,zf,.50); x=.0; bulb((0,-.8,-.05),.0,1.5,sock=True); wr=M('#d8433a',.4); cu=M('#d98a4a',.25,.95); base=(0,-.8,-1.0); L1=[(-.35,-.8,-1.0),(-1.9,-.9,-1.7),(-3.0,-1.4,zf+.35),(-2.6,-1.9,zf+.12),(-1.55,-2.1,zf+.12)]; 
        for sg in(-1,1): C=_cr([(sg*-a if sg>0 else a,b,c) for a,b,c in L1],12); curve([tuple(p) for p in C],.085,wr if sg<0 else M('#2f63c9',.4)); p=C[-1]; cyl(tuple(p),(p[0]-sg*.36,p[1],p[2]),.050,cu)
        Cn=_cr(L1,12); v=min(1,ease(u,.5,2.1)); i=v*(len(Cn)-1)*.96; j=int(i); p=Cn[j]+(Cn[min(j+1,len(Cn)-1)]-Cn[j])*(i-j); jball((p[0],p[1]-.05,p[2]+.30),.27,i*.5,0); L=bpy.data.lights.new('pl','POINT'); L.energy=14; L.color=(1,.42,.1); ob('pl',L,(p[0],p[1]-1,p[2]+.6)); k_=pop(t,CE('*어떻게* 해야')+.2)
        if k_: tag('?',(0,-2.4,zf+1.15),190,E2Y,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/3.6),-17.2,1.3),(0,0,-.05),56)
SC['elec2']=dict(f=elec2)
# <<< elec2
# >>> light7
# ================= 빛과 파동 7 파동의 발생과 전달 : 해 질 녘 바다. PARKTICLE 은 물 위에 뜬 공 =================
L7Y='#ffd60a'
def CW(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def l7_sky(zh=-1.0,k=1.0,sun=(2.3,2.0)):                   # 노을
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.50,.34,.42,1); bg.inputs[1].default_value=.38*k
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[2],zh-1,zh+30,0,1),((0,(1,.48,.16)),(.14,(.95,.30,.16)),(.36,(.40,.13,.28)),(.70,(.08,.055,.22)),(1,(.03,.03,.13)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.72*k; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-90,62,-30),(90,62,-30),(90,62,60),(-90,62,60)],emi(('l7sky',k),f)); o=ball((sun[0]*4.3,58,zh+sun[1]*4.0),5.2,M((1,.72,.34),.5,0,round(2.6*k,1)),(1,.05,1)); o.visible_shadow=False
    rg=random.Random(4)
    for i in range(11): x=rg.uniform(-34,34); z=zh+rg.uniform(11,27); o=ball((x,56,z),1,M((.95,.42,.34),.8,0,round(.50*k,2))); o.scale=(rg.uniform(4,9),.1,rg.uniform(.22,.55)); o.visible_shadow=False
    area((7,-5,8),5,620*k,(1,.70,.46),(0,-2,-1)); area((-7,-10,5),5,520*k,(.80,.80,1),(0,-2,-1))
def l7_sea(h,zs,t,yf=-2.4,yb=56,lit=0):                    # 물결 + 앞쪽 단면. h(x,y)
    m,n,b,A,L=nodes('l7s%s'%lit); g=A('ShaderNodeNewGeometry'); no=A('ShaderNodeTexNoise'); no.noise_dimensions='4D'; no.inputs['Scale'].default_value=1.3; no.inputs['Detail'].default_value=6; no.inputs['W'].default_value=t*.35; mp=A('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.5,1); L(g.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],no.inputs['Vector']); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.2; L(no.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); b.inputs['Base Color'].default_value=(.008,.085,.15,1); b.inputs['Roughness'].default_value=.12; b.inputs['Specular IOR Level'].default_value=.8
    ys=np.r_[np.linspace(yf,4,44),np.geomspace(4.3,yb,46)]; grid(-46,46,ys,360,lambda x,y:zs+h(x,y),m).visible_shadow=False
    xs=np.linspace(-9,9,220); zt=zs+h(xs,np.full_like(xs,yf)); q=len(xs); vs=[(x,yf,zs-12) for x in xs]+[(x,yf,z) for x,z in zip(xs,zt)]
    def fr(A,L): r=ramp(A,L,zfac(A,L,zs-6.5,zs+.6),((0,(.003,.016,.05)),(.5,(.006,.07,.15)),(1,(.02,.27,.38)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.85+lit; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    me=bpy.data.meshes.new('fr'); me.from_pydata(vs,[],[(i,i+1,q+i+1,q+i) for i in range(q-1)]); ob('fr',me,m=emi(('l7f',lit),fr)).visible_shadow=False
    curve([(x,yf-.02,z) for x,z in zip(xs,zt)],.045,M((.72,.95,1),.3,0,1.3))
def l7_dash(x,y,z0,z1,c=(1,1,1),r=.028):                   # 처음 자리 점선
    for i in range(int((z1-z0)/.34)): cyl((x,y,z0+i*.34),(x,y,z0+i*.34+.19),r,M(c,.5,0,1.6),n=8)
def l7_ud(x,y,z,l,c,k=1):                                  # 위아래 화살표
    m=M(c,.4,0,1.2); arrow((x,y,z),(x,y,z+l*k),m,.10); arrow((x,y,z),(x,y,z-l*k),m,.10)
def l7_boat(p,s,a,t):                                      # 작은 고깃배
    e=bpy.data.objects.new('bt',None); S.collection.objects.link(e); e.location=p; e.scale=(s,)*3; e.rotation_euler=(0,a,0); n=18; vs=[]
    for j in range(n+1):
        v=j/n*2-1; w=.62*max(.02,1-abs(v)**2.6); x=1.9*v; zt=.55+.28*v*v
        vs+=[(x,-w,zt),(x*.90,-w*.72,-.05),(x*.82,0,-.28),(x*.90,w*.72,-.05),(x,w,zt)]
    me=bpy.data.meshes.new('hl'); me.from_pydata(vs,[],[(j*5+q,j*5+q+1,j*5+q+6,j*5+q+5) for j in range(n) for q in range(4)]+[(j*5,j*5+5,j*5+9,j*5+4) for j in range(n)]); ob('hl',me,m=M('#e9e4d8',.5),parent=e); curve([(1.91*v,-.63*max(.02,1-abs(v)**2.6)-.02,.55+.28*v*v) for v in np.linspace(-1,1,40)],.06,M('#d8452f',.4)).parent=e
    for bx,p_,m in(((1.15,.72,.85),(.35,0,.92),M('#f4f1ea',.5)),((1.35,.90,.10),(.35,0,1.38),M('#2d6f8e',.5)),((.34,.03,.34),(.10,-.37,1.02),M((1,.80,.40),.3,0,2.2)),((.34,.03,.34),(.60,-.37,1.02),M((1,.80,.40),.3,0,2.2))): box(bx,p_,m,.04).parent=e
    cyl((-.75,0,.5),(-.75,0,2.1),.045,M('#6b4a30',.6)).parent=e; cyl((-.75,0,2.05),(.35,0,1.45),.018,M('#333333',.6)).parent=e; ball((-.75,0,2.15),.09,M((1,.25,.15),.3,0,3.5)).parent=e; return e
def l7_house(x,y,z,s,a,c1,c2,lit=1):                       # 집
    e=bpy.data.objects.new('hs',None); S.collection.objects.link(e); e.location=(x,y,z); e.rotation_euler=(0,a,0); e.scale=(s,)*3; box((1.5,1.3,1.25),(0,0,.625),M(c1,.7),.04).parent=e; me=bpy.data.meshes.new('rf'); me.from_pydata([(-.95,-.8,1.2),(.95,-.8,1.2),(.95,.8,1.2),(-.95,.8,1.2),(0,-.8,2.05),(0,.8,2.05)],[],[(0,1,4),(2,3,5),(1,2,5,4),(3,0,4,5),(0,3,2,1)]); ob('rf',me,m=M(c2,.6),parent=e)
    for q in(-.38,.38): box((.36,.04,.38),(q,-.66,.78),M((1,.78,.38),.3,0,1.8),.02).parent=e
    return e
def light7(t):
    KX=2*math.pi/5.4; OM=2*math.pi/1.75; rip=lambda x,y:.03*np.sin(x*2.3+t*2.1+y*.8)+.022*np.sin(y*2.1+t*1.7+x*.5)
    if t<s0(2)-.2:                                        # 파도는 오는데 공은 제자리
        zs=-1.55; T1=.84; h=lambda x,y:.52*np.sin(KX*x+OM*t+.10*y)*np.exp(-np.maximum(0,np.asarray(y)-6)/26)+rip(x,y); R_=.56; bx,by=.55,-1.3; z=zs+float(h(bx,by))+.16; l7_sky(zs); l7_sea(h,zs,t); q=opening(t,(-2.35,-6,2.52),.0128,(bx,by,z),T1,R_)
        if q: jball(q[0],q[1],q[2],0)
        else: f=t-T1; z-=.45*math.exp(-3.5*f)*math.sin(min(f*9,3.14*3)); jball((bx,by,z),R_,.14*math.sin(OM*t),0)
        puff((bx,by-.7,zs+.2),.9,(t-T1)/.5)
        for i in(-1,0,1,2):                               # 마루를 따라가는 화살표
            xc=((math.pi/2-OM*t+.24)/KX+8.1)%16.2-8.1+i*5.4; xc=(xc+8.1)%16.2-8.1
            if abs(xc)<5.6 and t>.5: arrow((xc+.55,-2.6,zs+1.02),(xc-.55,-2.6,zs+1.02),M((.25,.75,1),.4,0,1.3),.09)
        TP=CW('물에 뜬'); g=ease(t,TP-.05,TP+.3)
        if g>.03: l7_dash(bx,by+.75,zs-.1,zs-.1+2.5*g,(1,.84,.04))
        for nm,T,T_e,c,s_ in(('제자리!',TP+.75,s0(1)+.15,L7Y,128),('왜 안 가지?',s0(1)+.95,99,L7Y,120)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(bx,-2.5,zs+3.15),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.35+.7*sm(t/5),-17.0,1.6),(0,0,-.2),56)
    elif t<s0(3)-.2:                                      # 옆에서 : 물결은 옆으로, 공은 위아래로
        u=t-s0(2)+.2; zs=-.75; A_=.80; h=lambda x,y:A_*np.sin(KX*x+OM*.72*t)*np.exp(-np.maximum(0,np.asarray(y)-5)/20)+.5*rip(x,y); bx,by=.9,-2.50; z=zs+float(h(bx,-2.4)); l7_sky(zs,.9); l7_sea(h,zs,t); TW=CW('물결은'); TB=CW('공은 *위'); l7_dash(bx,-2.46,zs-1.9,zs+2.1,(1,.84,.04)); jball((bx,by,z),.58,0,0); g=ease(t,TW,TW+.3); b_=ease(t,TB,TB+.3)
        xc=((math.pi/2-OM*.72*t)/KX+8.1)%16.2-8.1
        if g>.03:
            for i in range(3):
                x=(xc+i*5.4+8.1)%16.2-8.1
                if abs(x)<5.2: ball((x,-2.55,zs+A_+.05),.13,M((.30,.80,1),.3,0,2)); arrow((x+.75*g,-2.6,zs+A_+.50),(x-.75*g,-2.6,zs+A_+.50),M((.25,.75,1),.4,0,1.3),.11)
        k_=pop(t,TW+.1)
        if k_: tag('물결은 옆으로',(-2.15,-2.6,4.45),92,'#7fd0ff',min(1,k_),max(.05,k_))
        if b_>.03: l7_ud(bx+1.05,-2.9,zs,1.15,(1,.55,.04),b_)
        k_=pop(t,TB+.35)
        if k_: tag('공은 위아래로',(2.25,-2.6,3.25),92,L7Y,min(1,k_),max(.05,k_))
        cam((-.2+.4*sm(u/5),-17.0,1.5),(0,0,.0),56)
    elif t<s0(5)-.25:                                     # 물방울도 제자리, 진동만 퍼져 나간다
        u=t-s0(3)+.2; zs=.35; A_=.62; w=OM*.85; T0=s0(3)+.1; V=w/KX; TP=CW('그 *진동'); TI=CW('이게 *파'); TM_=CW('*매질'); lit=round(.45*ease(t,s0(4)+.1,s0(4)+.5),2)
        def h1(x):
            x=np.asarray(x,float); a=np.abs(x); d=V*np.maximum(0,t-T0)-a; e=np.clip(d/1.6,0,1); return A_*np.sin(KX*np.maximum(0,d))*e*e*(3-2*e)*np.exp(-a*.035)
        h=lambda x,y:h1(np.sqrt(np.asarray(x)**2+(np.asarray(y)+2.4)**2))+.35*rip(x,y); l7_sky(zs,.85); l7_sea(h,zs,t,lit=lit); hz=lambda x:float(h1(x)); jball((0,-2.50,zs+hz(0)),.46,0,0)
        for r in range(4):
            dz=.75+.86*r
            for c in range(-7,8):
                x=c*.74; z=zs-dz+hz(x)*math.exp(-dz*.22); hi=abs(c)==4
                if c==0 and r==0: z-=.10
                ball((x,-2.52,z),.17,M((1,.62,.03),.3,0,.9) if hi else M((.25,.72,.95),.3,0,.55))
        for c in(-4,4): l7_dash(c*.74,-2.47,zs-4.0,zs+1.0,(1,.84,.04),.022)
        g=ease(t,TP,TP+.5)
        if g>.03:
            for sg in(-1,1): arrow((sg*1.1,-2.7,zs+1.55),(sg*(1.1+2.9*g),-2.7,zs+1.55),M((.25,.75,1),.4,0,1.3),.12)
        for nm,T,T_e,c,s_ in(('물은 제자리',s0(3)+.35,TP,L7Y,104),('진동만 퍼진다!',TP+.1,TI,'#7fd0ff',104),('파동',TI+.05,s0(4),L7Y,160),('물 = 매질',TM_+.05,99,L7Y,140)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(0,-2.6,4.35),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.2+.4*sm(u/8),-17.0,1.9),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 지진 : 땅은 제자리에서 흔들리고 흔들림만 간다
        u=t-s0(5)+.25; zs=.15; T0=s0(5)+.55; V=1.95; ex=-3.9; w=2*math.pi/.62; l7_sky(-.4,.55,(-9,9)); TF=CW('그 *흔')
        def g1(x,d=0):
            x=np.asarray(x,float); s_=V*np.maximum(0,t-T0)-np.sqrt((x-ex)**2+(d-2.2)**2)+2.2; e=np.clip(s_/.9,0,1); return .15*np.sin(w*np.maximum(0,s_)/V)*e
        xs=np.linspace(-9,9,260)
        for i,(d0,d1,c) in enumerate(((0,.34,'#5f8a3c'),(.34,1.35,'#9a683f'),(1.35,2.6,'#7d5233'),(2.6,15,'#5b4134'))):
            a=zs-d0+g1(xs,d0); b=zs-d1+(g1(xs,d1) if d1<9 else 0*xs); q=len(xs); me=bpy.data.meshes.new('gr'); me.from_pydata([(x,-2.4,z) for x,z in zip(xs,b)]+[(x,-2.4,z) for x,z in zip(xs,a)],[],[(j,j+1,q+j+1,q+j) for j in range(q-1)]); ob('gr',me,m=T_('l7g%d'%i,c,c,2,.8,.95,0,.3,8))
        grid(-30,30,np.linspace(-2.4,40,60),200,lambda x,y:zs+g1(x)*np.exp(-np.maximum(0,y)/12),T_('l7gt','#4c7a35','#79a447',1.6,.8,.95,0,.4,8))
        rg=random.Random(9)
        for i in range(44): x=rg.uniform(-5.6,5.6); d=rg.uniform(.6,3.7); o=ball((x,-2.44,zs-d+float(g1(x,d))),rg.uniform(.07,.17),M(('#c49a6c','#4a3327','#b38a63')[i%3],.8)); o.scale=(1.3,.5,.9)
        for x,c1,c2,s_ in((-2.75,'#f1e3c8','#c9503b',1.0),(3.35,'#dfe8ee','#3f6f9e',1.0)): a=(float(g1(x+.3))-float(g1(x-.3)))/.6; l7_house(x,-.9,zs+float(g1(x)),s_,-a*.45,c1,c2)
        for x in(-.9,1.1): z=zs+float(g1(x)); cyl((x,1.2,z),(x,1.2,z+.9),.09,M('#6b4a30',.7)); ball((x,1.2,z+1.45),.72,M('#4f7f3b',.8),(1,1,1.1))
        px=.35; jball((px,-2.72,zs-1.0+float(g1(px,1.0))),.34,0,0); l7_dash(px,-2.5,zs-1.75,zs-.2,(1,.84,.04),.024)
        z0=zs-2.2; v=ease(t,T0-.3,T0); star=ball((ex,-2.5,z0),.30*max(.01,v)*(1+.12*math.sin(t*16)),M((1,.16,.04),.4,0,3))
        if v: tag('지진',(ex+.15,-2.7,z0-.75),84,'#ff8a78',v,1)
        for i in range(4):
            r=V*(t-T0)-i*V*.62
            if .2<r<11:
                C=[(ex+r*math.cos(a),-2.5,z0+r*math.sin(a)) for a in np.linspace(-1.5,1.6,70)]; C=[c for c in C if c[2]<zs-.25 and c[2]>zs-4.1 and c[0]<6]
                if len(C)>3: curve(C,.035,M((1,.55,.20),.4,0,1.5))
        g=ease(t,TF,TF+1.3)
        if g>.03: arrow((-2.4,-2.9,zs+3.0),(-2.4+5.0*g,-2.9,zs+3.0),M((1,.50,.10),.4,0,1.3),.13)
        for nm,T,T_e,c,s_ in(('땅은 제자리',CW('땅은')+.05,TF,L7Y,104),('흔들림만 간다!',TF+.05,99,'#ffb060',110)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(0,-2.6,4.45),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.2+.4*sm(u/5),-17.0,1.9),(0,0,.1),56)
    else:                                                 # 예고 : 물결이 닿은 배
        u=t-s0(6)+.3; zs=-1.4; T0=s0(6)-.1; V=3.0; bx=.2
        def h1(x): x=np.asarray(x,float); d=V*max(0,t-T0)-(7-x); e=np.clip(d/2,0,1); return .42*np.sin(KX*np.maximum(0,d))*e
        h=lambda x,y:h1(x)+rip(x,y); l7_sky(zs,.50,(-2.0,1.6)); l7_sea(h,zs,t); z=zs+float(h1(bx)); a=-math.atan2(float(h1(bx+.9))-float(h1(bx-.9)),1.8); l7_boat((bx,-1.2,z+.12),1.30,a*.6,t); jball((bx-1.5*math.cos(a*.6),-1.5,z+1.28+1.5*math.sin(a*.6)),.30,0,0); k_=pop(t,CW('*무엇*')+.15); g=ease(t,T0+.2,T0+.9)
        xc=7-V*max(0,t-T0)+5.4/4
        if g>.03 and xc>2.9: arrow((xc+.8,-2.7,zs+1.0),(xc-.8,-2.7,zs+1.0),M((.25,.75,1),.4,0,1.3),.11)
        if k_: tag('?',(bx+.2,-2.4,zs+4.0),190,L7Y,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/3.6),-17.0,1.5),(0,0,-.05),56)
SC['light7']=dict(f=light7)
# <<< light7
# >>> prop1
# ================= 물질 1 밀도 : 민트 타일 욕실의 유리 수조. PARKTICLE 은 물에 넣은 쇠구슬 =================
P1Y='#ffd60a'
def CP(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def d1_room(k=1.0,zf=-3.4):                                # 타일 벽, 동그란 창, 수건
    nolink((.20,.34,.34)); box((44,.3,40),(0,7.5,4),T_('p1t','#4fa79f','#68bdb2',.5,.18,.30,0,.04),.02); g=M('#a9dcd2',.6)
    for i in range(-9,10): box((.05,.06,40),(i*1.35,7.33,4),g,.0)
    for i in range(-8,13): box((44,.06,.05),(0,7.33,i*1.35),g,.0)
    box((44,12,.4),(0,2.2,zf-.2),T_('p1f','#e9efe9','#ffffff',1.2,.25,.4,0,.05),.05); box((44,.3,14),(0,-3.9,zf-7.1),T_('p1g','#5fae a5'.replace(' ',''),'#77c2b8',1,.5,.7,0,.06),.05)
    cyl((2.6,7.0,4.4),(5.6,7.0,4.4),.07,M('#d9dde0',.2,.9)); box((1.5,.16,2.3),(4.1,6.85,3.3),T_('p1w','#f29a8c','#ffb9a8',6,.9,1,0,.5),.07); box((1.5,.18,.22),(4.1,6.82,2.6),M('#ffffff',.9),.03)
    area((-6,-9,8),5,780*k,(1,.97,.92),(0,0,-1)); area((7,-7,5),4,400*k,(.86,.95,1),(0,0,-1)); area((0,4,9),5,380*k,(1,1,1),(0,2,-1))
def d1_tank(t,x0,x1,z0,zs,y0=-2.2,y1=1.8,dh=lambda x:0*x):  # 유리 수조와 물
    def bk(A,L): r=ramp(A,L,zfac(A,L,z0,zs),((0,(.004,.13,.30)),(.6,(.01,.33,.52)),(1,(.06,.56,.70)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.95; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    b_=emi('p1b',bk); quad([(x0,y1,z0),(x1,y1,z0),(x1,y1,zs),(x0,y1,zs)],b_)
    for x in(x0,x1): quad([(x,y0,z0),(x,y1,z0),(x,y1,zs),(x,y0,zs)],b_)
    box((x1-x0,y1-y0,.16),((x0+x1)/2,(y0+y1)/2,z0),M('#bfe6ee',.3),.02)
    def sf(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(.30,.82,.92,1); e.inputs[1].default_value=.85; mx=A('ShaderNodeMixShader'); mx.inputs[0].default_value=.55; L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    wv=lambda x,y:zs+.035*np.sin(x*1.9+t*2.1+y)+.025*np.sin(x*3.3-t*2.7)+dh(x); grid(x0,x1,np.linspace(y0,y1,14),120,wv,emi('p1s',sf)).visible_shadow=False
    def fr(A,L): tr=A('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.66,.90,.95,1); return tr.outputs[0]
    xs=np.linspace(x0,x1,100); zt=wv(xs,y0); q=len(xs); me=bpy.data.meshes.new('fr'); me.from_pydata([(x,y0,z0) for x in xs]+[(x,y0,z) for x,z in zip(xs,zt)],[],[(i,i+1,q+i+1,q+i) for i in range(q-1)]); ob('fr',me,m=emi('p1fr',fr)).visible_shadow=False; curve([(x,y0-.01,z) for x,z in zip(xs,zt)],.030,M((.75,.98,1),.3,0,1.1))
    gl=M((.80,.97,1),.15,0,.55); zt_=zs+1.0
    for x in(x0,x1): cyl((x,y0,z0),(x,y0,zt_),.06,gl); cyl((x,y1,zs),(x,y1,zt_),.045,gl)
    for y in(y0,y1): cyl((x0,y,zt_),(x1,y,zt_),.055,gl)
    for x in(x0,x1): cyl((x,y0,zt_),(x,y1,zt_),.055,gl)
    cyl((x0,y0,z0),(x1,y0,z0),.08,gl)
def d1_log(p,r,l,roll=0,yaw=0,pit=0):                       # 통나무
    from mathutils import Matrix; e=bpy.data.objects.new('lg',None); S.collection.objects.link(e); e.matrix_world=Matrix.Translation(p)@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(pit+math.pi/2,4,'Y')@Matrix.Rotation(roll,4,'Z'); n=72; rg=random.Random(3); ph=[rg.uniform(0,6.28) for _ in range(6)]; vs=[]; R=lambda a,v:r*(1+.030*math.sin(a*9+ph[0]+v*2)+.022*math.sin(a*17+ph[1]-v*3)+.03*math.sin(a*2+ph[2]))
    for j in range(15):
        v=j/14-.5
        vs+=[(R(a,v)*math.cos(a),R(a,v)*math.sin(a),v*l) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
    me=bpy.data.meshes.new('lg'); me.from_pydata(vs,[],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(14) for i in range(n)]); me.shade_smooth(); ob('lg',me,m=T_('p1bk','#4a2c17','#8a5a34',2.2,.8,.95,0,.9,8,None,(2.5,2.5,.35),6),parent=e)
    for sg in(-1,1):
        o=ob('en',lathe([(.001,0),(r*.93,0),(r*.97,-.04)],M('#e0b27a',.75),64),(0,0,sg*(l/2+.012)),parent=e); o.rotation_euler=(0 if sg>0 else math.pi,0,0)
        for q in(.22,.42,.60,.78): curve([(r*q*(1+.04*math.sin(3*a+q*9))*math.cos(a),r*q*math.sin(a),sg*(l/2+.02)) for a in np.linspace(0,6.2832,60)[:-1]],.014,M('#a56f3c',.8),True).parent=e
    return e
def d1_cube(p,s,kind,rot=0,al=1):                           # 같은 부피 조각
    m=dict(wood=T_('p1cw','#b07a44','#dfae72',1.6,.6,.8,0,.12,7,None,(.4,2.2,2.2)),iron=T_('p1ci','#7d838a','#a4abb2',5,.28,.45,.35,.04),water=M((.10,.60,.86),.08,0,.35))[kind]; return box((s,s,s),p,m,.07,rot=(0,rot,0))
def d1_scale(x,y,z,txt,c,k,w=2.5):                          # 전자저울
    box((w,1.9,.62),(x,y,z+.31),M('#f4f6f8',.35),.12); box((w*.86,1.6,.10),(x,y,z+.70),M('#aab3bb',.25,.85),.03); box((w*.82,.06,.44),(x,y-.96,z+.31),M((.02,.05,.06),.3,0),.03)
def d1_sky():                                              # 하늘
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.45,.66,.92,1); bg.inputs[1].default_value=.55
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[2],-22,24,0,1),((0,(.62,.86,.97)),(.45,(.20,.55,.88)),(1,(.03,.17,.52)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.80; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,40,-40),(60,40,-40),(60,40,40),(-60,40,40)],emi('p1sky',f)); area((7,-8,10),5,950,(1,.95,.85),(0,0,0)); area((-7,-9,0),5,300,(.8,.9,1),(0,0,0))
def d1_cloud(x,y,z,s,sd): rg=random.Random(sd); [ball((x+s*(i-3)*.55,y+rg.uniform(-.3,.3),z+s*rg.uniform(-.05,.30)*(1 if 0<i<6 else 0)),s*(.45+.40*math.sin(math.pi*(i+.6)/7.2)),M((.97,.98,1),.95,0,.16)) for i in range(7)]
def prop1(t):
    zs=.10; z0=-3.05
    if t<s0(2)-.2:                                        # 통나무는 뜨고 쇠구슬은 가라앉는다
        T1=.84; d1_room(); R_=.30; TL=CP('커다란'); TB=CP('조그만'); bob=.05*math.sin(t*2.2); dh=lambda x:0*x; d1_tank(t,-4.45,4.45,z0,zs); d1_log((-.15,-.1,zs+.02+bob),.98,5.7,.10*math.sin(t*1.3),.26,.015*math.sin(t*1.7)); bx=2.25
        hp=(2.15,-1.2,zs+1.22); q=opening(t,(-2.35,-6,2.72),.0128,hp,T1,R_)
        if q: jball(q[0],q[1],q[2],0)
        else:                                             # 통나무 위에 있다가 굴러 물에 빠진다
            f=t-TB+.05
            if f<0: jball(hp,R_,0,0)
            else:
                u=min(1,f/.35); zb=z0+.10+R_
                if u<1: jball((hp[0]+.35*u,hp[1]-.50*u,hp[2]+.35*math.sin(math.pi*u)*1.0-1.70*u*u),R_,u*3,0)
                else: v=min(1,(f-.35)/.95); z=lerp(hp[2]-1.70,zb,v*v*(3-2*v)*.35+v*.65); jball((hp[0]+.35,hp[1]-.50,z),R_,3+v,0)
                if 0<f-.35<1.6:
                    for i in range(7): w=f-.35-.07*i; zz=zb+.3+i*.33+w*1.5; (ball((hp[0]+.35+.16*math.sin(i*2+w*5),hp[1]-.4,zz),.05+.02*(i%3),M((.8,1,1),.1,0,.7)) if 0<w and zz<zs-.05 else None)
                if .35<f<.95: w=(f-.35)/.6; [ball((hp[0]+.35+math.cos(a)*(.2+.8*w),hp[1]-.5+math.sin(a)*.3,zs+1.5*w*(1-w)*3*.6),.06*(1-w)+.01,M((.7,.95,1),.1,0,.6)) for a in np.linspace(0,6.28,10)[:-1]]
        puff((hp[0],hp[1]-.4,hp[2]),.6,(t-T1)/.5); TM_=s0(1)+.25
        for nm,T,T_e,x,z,c,s_ in(('둥둥~',TL+.95,TM_-.05,-1.7,zs+1.75,'#ffffff',112),('꼬르륵',TB+.75,TM_-.05,.75,z0+.95,P1Y,112),('통나무 30 kg',TM_,99,-1.35,zs+1.75,'#ffffff',96),('쇠구슬 30 g',TM_+.4,99,.0,z0+.95,P1Y,88)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.5,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.3+.6*sm(t/5.5),-17.0,2.2),(0,0,-.25),56)
    elif t<s0(4)-.2:                                      # 같은 부피끼리 재 본다
        u=t-s0(2)+.2; d1_room(); zt=-2.55; T=[CP('나무는 *0'),CP('물은 *1'),CP('쇠는 *7')]; TD=CP('이렇게/'); TN=CP('*밀도*라고'); box((12,3.4,.35),(0,-.6,zt-.175),T_('p1tb','#c99a63','#e6bd88',1,.4,.6,0,.1,7,None,(.3,2,2)),.08); box((11,2.8,1.6),(0,-.5,zt-1.15),M('#ffffff',.5),.08)
        for i,(k,nm,v,c) in enumerate((('wood','나무','0.5 g','#ffd9a0'),('water','물','1 g','#7fe0ff'),('iron','쇠','7.9 g','#ffffff'))):
            x=(i-1)*3.05; d1_scale(x,-.9,zt,'',c,1); a=ease(t,T[i]-.45,T[i]-.05); dz=1.5*(1-a)+.0; ps=pop(t,T[i]+.25); z=zt+.75+.72; d1_cube((x,-.9,z+dz),1.40,k); tag(nm,(x,-2.0,z+1.18+dz),92,c,ease(u,.15+.1*i,.4+.1*i))
            tag(v if ps else '0 g',(x,-2.3,zt+.33),(74 if ps else 60),'#8dffb0' if ps else '#6a9a7c',1,max(.05,ps) if ps else 1)
        for nm,Ta,T_e,c,s_ in(('모두 1 cm³씩!',s0(2)+.75,TD,'#ffffff',112),('1 cm³마다 질량',TD+.1,TN,'#ffffff',112),('밀도 = 질량 ÷ 부피',TN+.05,99,P1Y,110)):
            k_=pop(t,Ta)
            if k_ and t<T_e: tag(nm,(0,-2,3.15),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        j=3.05*ease(t,T[0]-.3,T[0])+3.05*ease(t,T[1]-.45,T[1]-.05)+0; jx=lerp(-4.5,-4.5,0)+ease(u,.2,.9)*0; k_=pop(t,T[2]+.1); hx=1.53+.0; jball((1.53,-2.05,zt+.30+.25*max(0,math.sin((t-T[2]-.3)*9))*math.exp(-2*max(0,t-T[2]-.3))*(t>T[2]+.3)),.30,0,0)
        cam((-.25+.5*sm(u/10),-17.2,1.6),(0,0,-.15),56)
    elif t<s0(5)-.25:                                     # 물보다 작으면 뜨고 크면 가라앉는다
        u=t-s0(4)+.2; d1_room(); TA=CP('*작으면*'  ) if any(c.startswith('*작으면*') for c,a,b in TM['C']) else s0(4)+.55; TB=CP('물보다 *크')-.25; d1_tank(t,-4.45,4.45,z0,zs); s_=1.55
        f=t-TA; zw=zs+3.0 if f<0 else (zs+3.0-.5*16*f*f if f<.56 else zs+.0-.62*math.exp(-2.6*(f-.56))*math.sin(6.5*(f-.56))+.03*math.sin(t*2)); zw=max(zw,zs-.7); d1_cube((-2.1,-.6,zw),s_,'wood',.06*math.sin(t*2.1)); g=t-TB; zb=z0+.08+s_/2; zi=zs+3.0 if g<0 else (zs+3.0-.5*16*g*g if g<.5 else max(zb,zs+1.0-5.0*(g-.5))); d1_cube((2.1,-.6,zi),s_,'iron'); R_=.34; jz=zs+4.2 if g<.1 else (zs+3.4-.5*16*(g-.1)**2 if g<.65 else max(z0+.08+R_,zs+.9-5.2*(g-.65))); jball((.55,-1.3,min(jz,zs+3.4)),R_,0,0)
        for x,T_0 in((-2.1,TA+.5),(2.1,TB+.52)):
            w=(t-T_0)/.6
            if 0<w<1: [ball((x+math.cos(a)*(.7+.9*w),-.6+math.sin(a)*.5,zs+2.6*w*(1-w)),.08*(1-w)+.01,M((.7,.95,1),.1,0,.6)) for a in np.linspace(0,6.28,13)[:-1]]
        tag('물 1 g/cm³',(-.1,-2.5,z0+1.7) if t<TA-.1 else (-2.55,-2.5,z0+.75),76,'#bff2ff',ease(u,.1,.35))
        for nm,T,x,z,c,sz in(('나무 0.5',TA+.75,-2.1,zs+1.75,'#ffd9a0',88),('쇠 7.9',TB+.95,2.1,z0+2.35,'#ffffff',88),('작으면 뜬다',TA+.95,-2.15,3.75,P1Y,96),('크면 가라앉는다',TB+.75,2.2,2.65,P1Y,80)):
            k_=pop(t,T)
            if k_: tag(nm,(x,-2.5,z),sz,c,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/5),-17.0,2.2),(0,0,-.25),56)
    elif t<s0(6)-.3:                                      # 헬륨 비행선
        u=t-s0(5)+.25; d1_sky(); TH=CP('공기보다'); TU=CP('하늘에'); up=.9*ease(t,TU-.2,TU+1.0); x=-.6+.9*sm(u/5); z=.55+.10*math.sin(t*1.5)+up; [d1_cloud(a+.25*u*b,c,d,e_,f_) for a,b,c,d,e_,f_ in((-5.5,.5,14,6.6,1.7,1),(4.5,.6,16,-4.3,2.0,2),(-4.2,.9,5,-4.9,1.5,3),(5.0,1.0,7,4.9,1.1,4))]
        m=T_('p1as','#f3f5f7','#ffffff',1,.3,.45,0,.03); e=bpy.data.objects.new('as',None); S.collection.objects.link(e); e.location=(x,0,z); e.rotation_euler=(0,-.05,0); o=ob('hull',lathe(g5_cr([(.001,-3.5),(.75,-3.15),(1.38,-1.9),(1.55,-.2),(1.25,1.6),(.55,3.1),(.001,3.6)],10),m,72),parent=e); o.rotation_euler=(0,-math.pi/2,0)
        for a in np.linspace(0,2*math.pi,9)[:-1]: curve([(-v,(r_+.01)*math.cos(a),(r_+.01)*math.sin(a)) for r_,v in g5_cr([(.05,-3.48),(.75,-3.15),(1.38,-1.9),(1.55,-.2),(1.25,1.6),(.55,3.1)],6)],.022,M('#c8ced6',.5)).parent=e
        rd=M('#ef5a43',.4)
        for a in(0,math.pi/2,math.pi,-math.pi/2):
            c_,s2=math.cos(a),math.sin(a); P=[(-1.9,.9),(-3.2,.35),(-3.75,.9),(-3.7,1.75),(-2.9,1.75)]; me=bpy.data.meshes.new('fn'); V=[(px,-.06*c_*sd_+rr*s2,rr*c_+.06*s2*sd_) for sd_ in(-1,1) for px,rr in P]; me.from_pydata(V,[],[(0,1,2,3,4),(9,8,7,6,5)]+[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]); ob('fn',me,m=rd,parent=e)
        box((1.9,.8,.62),(.25,0,-1.85),M('#f7c948',.4),.18).parent=e
        for i in range(3): box((.34,.05,.28),(-.3+i*.55,-.41,-1.80),M((.25,.55,.80),.2,0,.5),.03).parent=e
        jball((x+1.45,-.35,z-1.72+.05),.30,0,0)
        for i in range(3): box((.9,.04,.05),(x-4.9-.25*(i%2),-.5,z-.5+i*.5),M((1,1,1),.5,0,1),.01)
        k_=pop(t,TH+.1)
        if k_: tag('헬륨',(x+.15,-2.4,z+.05),150,'#2f7fe0' if False else P1Y,min(1,k_),max(.05,k_)); tag('공기',(3.5,-2.4,3.3),96,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,TH+.75)
        if k_: tag('헬륨 밀도 < 공기 밀도',(0,-2.4,-3.35),92,'#ffffff',min(1,k_),max(.05,k_))
        if up>.05: [arrow((a,-2,-2.1),(a,-2,-2.1+1.5*up),M((1,.84,.04),.4,0,1.2),.11) for a in(-3.6,3.6)]
        cam((-.25+.5*sm(u/5),-17.0,.2),(0,0,.0),56)
    else:                                                 # 예고 : 물에 설탕을 계속 넣으면
        u=t-s0(6)+.3; d1_room(.75); zt=-2.95; box((12,3.4,.35),(0,-.6,zt-.175),T_('p1tb','#c99a63','#e6bd88',1,.4,.6,0,.1,7,None,(.3,2,2)),.08); box((11,2.8,1.4),(0,-.5,zt-1.0),M('#ffffff',.5),.08); x0,x1=-1.55,1.55; H_=3.0; zw=zt+2.35
        d1_tank(t,x0,x1,zt+.10,zw,-1.9,.6); rg=random.Random(5); h_=.75*ease(u,.8,3.0)
        if h_>.03: ob('sg',lathe([(.001,h_),(.45,h_*.72),(.95,h_*.28),(1.40,0)],M((.96,.97,1),.8,0,.12),48),(0,-.75,zt+.18)).scale=(1,.75,1)
        for i in range(70):
            v=(u*1.15+rg.random())%1; z=lerp(zt+4.75,zt+.3+h_*.6,v); xx=.10*math.sin(i*2.3)*(1 if z>zw else 3.2); 
            if u*1.9>rg.random()+v*.9: box((.085,.085,.085),(xx+rg.uniform(-.1,.1),-.9+rg.uniform(-.2,.2),z),M((1,1,1),.5,0,.5),.01)
        e=bpy.data.objects.new('sp',None); S.collection.objects.link(e); e.location=(.15,-.9,zt+5.05); e.rotation_euler=(0,-.55-.06*math.sin(t*9),0); ob('sb',sph(.62,M('#d5dade',.2,.9),(1,.7,.35)),parent=e); cyl((.5,0,.05),(3.4,0,.35),.09,M('#d5dade',.2,.9)).parent=e; ball((0,0,.16),.52,M((1,1,1),.8,0,.2),(1,.68,.35)).parent=e
        jball((-2.55,-1.7,zt+.36),.36,0,0); k_=pop(t,CP('*끝없이*')+.15); tag('설탕',(-2.05,-2.2,zt+5.2),90,'#ffffff',ease(u,.3,.55))
        if k_: tag('?',(2.75,-2.4,zt+2.3),190,P1Y,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/3.6),-17.2,1.6),(0,0,-.15),56)
SC['prop1']=dict(f=prop1)
# <<< prop1
# >>> anim2
# ================= 동물 2 침과 소화 : 밥상과 입속. PARKTICLE 은 녹말 사슬의 포도당 =================
A2Y='#ffd60a'
def CQ(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def a2_room(zf=-3.2,k=1.0):                                # 따뜻한 부엌
    nolink((.27,.27,.20)); box((44,.3,40),(0,8,6),T_('a2w','#7fa68c','#98bda2',.7,.75,.9,0,.06),.02); box((44,6.5,.5),(0,-.2,zf-.25),T_('a2t','#7c4524','#ab6a3a',1.1,.35,.55,0,.10,8,None,(.25,2.2,1)),.10); box((44,.3,14),(0,-3.1,zf-7.4),T_('a2u','#5c321a','#7d4828',1,.5,.7,0,.1,6,None,(1.6,1,.25)),.05)
    box((44,.5,.22),(0,7.3,5.0),M('#7a4526',.5),.04)
    for i,(c,h) in enumerate((('#f4efe4',1.2),('#4f8f83',.9),('#d8553f',1.4),('#f4efe4',.8),('#e9b949',1.1),('#4f8f83',1.3),('#d8553f',.9),('#f4efe4',1.2))): x=-6.6+i*1.9; ob('jr',lathe([(.001,0),(.42,0),(.55,h*.45),(.45,h*.85),(.30,h*.9),(.34,h),(.001,h)],M(c,.3),40),(x,7.2,5.11))
    area((-6,-9,9),5,800*k,(1,.92,.80),(0,0,-1)); area((7,-7,4),4,330*k,(1,.85,.74),(0,0,-1)); area((0,5,9),5,380*k,(1,.78,.55),(0,2,-1))
def a2_bowl(x,y,z,s,t,rice=1):                             # 밥그릇
    o=ob('bw',lathe([(.001,0),(.62,0),(.66,.14),(1.10,.46),(1.42,1.05),(1.48,1.32),(1.38,1.32),(1.30,1.0),(.001,.55)],M('#f6f8fa',.16),72),(x,y,z)); o.scale=(s,)*3; o=ob('bl',lathe([(1.437,1.07),(1.475,1.20)],M('#2f6fae',.25),72),(x,y,z)); o.scale=(s*1.004,s*1.004,s)
    if rice:
        ball((x,y,z+1.10*s),1.0,M('#f3efe2',.7)).scale=(1.33*s,1.33*s,.62*s); rg=random.Random(7); m=M('#fffdf4',.45)
        for i in range(230):
            a=rg.uniform(0,6.283); r=1.30*math.sqrt(rg.random()); zz=.62*math.sqrt(max(0,1-(r/1.33)**2)); o=ball((x+r*s*math.cos(a),y+r*s*math.sin(a),z+(1.11+zz)*s),.1,m); o.scale=(.17*s,.072*s,.072*s); o.rotation_euler=(rg.uniform(-.5,.5),rg.uniform(-.7,.7),rg.uniform(0,3.14))
def a2_steam(x,y,z,t,k=1,h=1.7):
    for j in range(3): C=[(x+(j-1)*.55+.17*math.sin(v*5+t*2.2+j*2),y,z+v*h) for v in np.linspace(0,1,16)]; curve(C,.045*k,M((1,1,1),.9,0,.35))
def a2_mouth():                                            # 입속 배경
    nolink((.40,.14,.16))
    def f(A,L): r=ramp(A,L,zfac(A,L,-9,9),((0,(.16,.018,.035)),(.5,(.52,.095,.12)),(1,(.20,.022,.045)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.75; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-30,7,-20),(30,7,-20),(30,7,20),(-30,7,20)],emi('a2m',f))
    area((-5,-9,7),5,640,(1,.94,.90),(0,0,0)); area((6,-8,-3),4,260,(1,.75,.75),(0,0,0))
def a2_enz(p,s,o,t):                                       # 아밀레이스 : 벌어졌다 다물리는 덩어리
    m=T_('a2e','#1fa37f','#45cfa2',1.5,.3,.5,0,.15); e=bpy.data.objects.new('ez',None); S.collection.objects.link(e); e.location=p; e.scale=(s,)*3
    for sg in(-1,1):
        q=bpy.data.objects.new('hf',None); S.collection.objects.link(q); q.parent=e; q.rotation_euler=(0,sg*(.10+.34*o),0)
        for x,z,r in((.05,.72,.52),(.62,.60,.40),(-.55,.56,.44),(-.95,.16,.38),(.30,1.02,.34),(1.0,.42,.20)): b=ball((x,0,sg*z),r,m); b.parent=q
def a2_tube(x,z,c,lv,t,lab):                               # 시험관
    gl=M((.85,.96,1),.1,0,.45); r=.62; pr=[(r*math.sin(a),-r*math.cos(a)) for a in np.linspace(0,math.pi/2,12)]; pr[0]=(.001,-r); m=M(c,.25,0,.28); ob('lq',lathe([(a*.90,b*.90) for a,b in pr]+[(r*.90,lv),(.001,lv)],m,48),(x,-.6,z)); curve([(x+a,-.6,z+b) for a,b in [(-r,3.4)]+[(-a_,b_) for a_,b_ in pr[::-1]]+pr[1:]+[(r,3.4)]],.045,gl); o=ob('rm',lathe([(r-.04,3.36),(r+.06,3.36),(r+.06,3.46),(r-.04,3.46)],gl,48),(x,-.6,z))
def anim2(t):
    zf=-3.2
    if t<s0(2)-.2:                                        # 밥을 오래 씹었더니 단맛
        T1=.84; a2_room(zf); TS=CQ('설탕도')+.75; e2_kid(0,.9,1.05,1.30,t,.05); ch=max(0,math.sin(t*8.5))*(1-ease(t,s0(1)-.05,s0(1)+.2)); sk=M('#efbf98',.6)
        for a in(-1,1): ball((a*.95,-.02,.62),.50+.10*ch,sk)
        a2_bowl(0,-1.6,zf,1.22,t); a2_steam(0,-1.2,zf+2.35,t,.8,.62); bx,by,bz=.35,-2.55,zf+2.02; q=opening(t,(-2.35,-6,2.72),.0128,(bx,by,bz),T1,.30)
        if q: jball(q[0],q[1],q[2],0)
        else: f=t-T1; jball((bx,by,bz+.35*abs(math.sin(f*7))*math.exp(-3*f)),.30,0,0)
        puff((bx,by-.3,bz),.55,(t-T1)/.5); cyl((2.4,-1.9,zf+.12),(4.3,-1.5,zf+.20),.07,M('#cfd5da',.2,.9)); ball((2.15,-1.95,zf+.14),.42,M('#cfd5da',.2,.9),(1,.72,.22))
        for nm,T,T_e,x,z,c,s_ in(('냠냠',1.0,TS-.1,-2.75,1.9,'#ffffff',112),('달다!',TS,s0(1)+.1,2.75,2.0,A2Y,140),('설탕 없음',TS-.45,99,-3.0,-1.35,'#ffffff',76),('누가?',s0(1)+.55,99,2.8,2.0,A2Y,130)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.6,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.3+.6*sm(t/5),-17.0,1.6),(0,0,-.1),56)
    elif t<s0(5)-.25:                                     # 녹말 사슬을 아밀레이스가 둘씩 끊는다
        u=t-s0(2)+.2; a2_mouth(); TG=CQ('*포도당*이'); TE=s0(3)+.1; TC=CQ('녹말을 *엿'); n=24; dt=min(.34,(s0(4)+.9-TC)/12); R_=.36; pos=[]
        for r,sg in((0,1),(1,-1),(2,1)):
            for c in range(8): pos.append((sg*(c-3.5)*1.12,1.95-1.72*r+.16*math.sin(c*1.3+r)))
        cen=lambda i,w:(pos[i][0]+.05*math.sin(t*2+i),-.3,pos[i][1]+.06*math.sin(t*2.4+i*.8)); amb=M((1,.60,.06),.35,0,.55); crm=M('#f2e3c2',.45); P=[]
        for i in range(n):
            k=i//2; f=t-(TC+k*dt); p=cen(i,0)
            if f>0:
                mx=(pos[2*k][0]+pos[2*k+1][0])/2; mz=(pos[2*k][1]+pos[2*k+1][1])/2; g=1-math.exp(-1.5*f); rg=random.Random(k*7+1); a=rg.uniform(-.9,.9)*g+.10*math.sin(t*1.6+k); dx=rg.uniform(-.30,.30)*g+.10*math.sin(t*1.1+k*2); dz=rg.uniform(-.42,.42)*g+.10*math.sin(t*1.4+k); sg=-1 if i%2==0 else 1
                if pos[2*k][0]>pos[2*k+1][0]: sg=-sg
                if abs(pos[2*k+1][1]-pos[2*k][1])>1: sg=-1 if i%2==0 else 1
                h=.40; p=(mx+dx+sg*h*math.cos(a),-.3,mz+dz+sg*h*math.sin(a))
            P.append((p,f>0))
        for i in range(n-1):
            if i%2==0 or not P[i][1]: cyl(P[i][0],P[i+1][0],.10,M((1,.80,.35),.4,0,.4) if P[i][1] else M('#d7bd8c',.5),n=14)
        for i,(p,cut) in enumerate(P):
            if i==9: jball((p[0],p[1]-.05,p[2]),R_*1.12,0,0)
            else:
                o=ob('gl',lathe([(.001,-.24),(R_*.72,-.24),(R_,-.10),(R_,.10),(R_*.72,.24),(.001,.24)],amb if cut else crm,6),p); o.rotation_euler=(math.pi/2,0,.0)
        if t>TE-.1:                                       # 효소
            k=(t-TC)/dt; j=max(0,min(11,int(k))); c0=lambda q:(sum(pos[2*q+b][0] for b in(0,1))/2,sum(pos[2*q+b][1] for b in(0,1))/2)
            if k<0: a=ease(t,TE-.1,TC); q=c0(0); ex=(lerp(-7.5,q[0]-.55,a),q[1])
            elif k<11: v=sm(k-j); a_,b_=c0(j),c0(j+1); ex=(lerp(a_[0],b_[0],v)-.0,lerp(a_[1],b_[1],v))
            else: a=ease(t,TC+11*dt,TC+11*dt+1.3); q=c0(11); ex=(q[0]+a*.0,lerp(q[1],-3.0,a)) if False else (lerp(q[0],8,a),q[1])
            a2_enz((ex[0],-1.15,ex[1]),.78,.5+.5*math.cos(2*math.pi*max(0,k)) if k<11 else .6,t)
            if t<TC+.45: tag('아밀레이스',(max(-3.1,ex[0]+.9),-2.6,ex[1]+1.55),84,'#8ff0cf',ease(t,TE+.25,TE+.5)*(1-ease(t,TC+.25,TC+.43)))
        for nm,T,T_e,c,s_ in(('녹말',s0(2)+.55,CQ('단맛은 *거'),'#ffffff',150),('단맛 거의 없음',CQ('단맛은 *거')+.05,TE,'#ffffff',104),('엿당',TC+.45,CQ('엿당은'),A2Y,150),('엿당 = 단맛!',CQ('엿당은')+.05,s0(4),A2Y,120),('소화',CQ('*소화*')+.05,99,A2Y,160)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(0,-2.4,4.35),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        k_=pop(t,s0(4)+.15); T_e=CQ('*소화*')
        if k_ and t<T_e: tag('큰 영양소 → 작은 영양소',(0,-2.4,4.35),84,'#ffffff',min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        k_=pop(t,TG+.15)
        if k_ and t<TE: p=P[9][0]; tag('포도당 하나',(p[0]-.3,-2.4,p[2]-.85),72,'#ffb27a',min(1,k_)*(1-ease(t,TE-.15,TE)),max(.05,k_))
        cam((-.2+.4*sm(u/11),-17.0,.6),(0,0,.15),56)
    elif t<s0(6)-.3:                                      # 같은 녹말 용액에 물과 침
        u=t-s0(5)+.25; a2_room(zf); TW=CQ('*물*과'); TR=CQ('*침*을 넣은'); zt=zf+.95; rk=T_('a2r','#b98652','#dcae78',1.2,.5,.7,0,.1,7,None,(.3,2,2)); box((6.6,1.9,.28),(0,-.6,zf+.14),rk,.05)
        for a in(-3.05,3.05): box((.28,1.7,2.9),(a,-.6,zf+1.6),rk,.05)
        box((6.3,1.7,.2),(0,-.3,zf+2.75),rk,.05) if False else None
        mk=(.86,.84,.78); bl=(.05,.25,.80); og=(.92,.24,.03); d=ease(t,TW+.1,TW+.6); cb=ease(t,TR-.35,TR-.05); co=ease(t,TR+.35,TR+1.15); mix=lambda a,b,v:tuple(round(lerp(p,q,v),2) for p,q in zip(a,b)); lv=round(1.15+.55*d+.12*cb,3)
        for x,fn in((-1.45,mix(mk,bl,cb)),(1.45,mix(mix(mk,bl,cb),og,co))): a2_tube(x,zt,fn,lv,t,'')
        for x,c in((-1.45,M((.55,.85,1),.1,0,.4)),(1.45,M((.96,.96,.90),.1,0,.4))): # 스포이트 : 양쪽에 똑같이 한 번씩
            up=3.2*(1-ease(t,TW-.45,TW-.05))+3.6*ease(t,TW+.65,TW+1.0)
            if up<3.5: cyl((x,-.6,zt+3.7+up),(x,-.6,zt+4.5+up),.05,M((.85,.96,1),.1,0,.4)); cyl((x,-.6,zt+4.5+up),(x,-.6,zt+5.3+up),.13,c); ball((x,-.6,zt+5.6+up),.27,M('#d8452f',.5),(1,1,1.5))
            for i in range(3):
                v=(t-TW-.05-i*.17)/.3
                if 0<v<1: ball((x,-.6,lerp(zt+3.6,zt+lv,v*v)),.10,c)
        jball((3.95,-1.9,zf+.36),.36,0,0)
        for nm,T,T_e,x,z,c,s_ in(('녹말 용액',s0(5)+.1,TW-.1,-1.5,zf+.0,'#ffffff',66),('녹말 용액',s0(5)+.1,TW-.1,1.5,zf+.0,'#ffffff',66),('+ 물',TW,99,-1.5,zf+.0,'#9fdcff',96),('+ 침',TW+.3,99,1.5,zf+.0,A2Y,96),('당 없음',TR+1.0,99,-2.0,zf+5.2,'#9fc4ff',96),('당 생김!',TR+1.0,99,2.0,zf+5.2,'#ffb060',108)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.6,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        for nm,T,T_e in(('양도 온도도 똑같이',s0(5)+.45,TR-.4),('당 검출 반응을 하면',TR-.35,99)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(0,-2.6,4.35),88,'#ffffff',min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.25+.5*sm(u/5),-17.0,1.5),(0,0,.05),56)
    else:                                                 # 예고 : 닭다리 속 단백질
        u=t-s0(6)+.3; a2_room(zf,.8); ob('pl',lathe([(.001,.06),(1.9,.06),(2.5,.30),(2.58,.30),(2.0,-.02),(.001,-.02)],M('#f6f8fa',.16),72),(0,-1.0,zf+.04)); e=bpy.data.objects.new('dk',None); S.collection.objects.link(e); e.location=(.1,-1.0,zf+1.10); e.rotation_euler=(0,.95+.03*math.sin(t*2),.12); e.scale=(1.18,)*3
        ob('mt',lathe(g5_cr([(.001,-1.35),(.55,-1.25),(.92,-.75),(.95,-.2),(.66,.45),(.34,.95),(.22,1.12)],8),T_('a2c','#8f3f12','#d0752a',3.2,.35,.55,0,.5,8),56),parent=e); cyl((0,0,1.0),(0,0,1.85),.13,M('#f6ecd8',.5)).parent=e
        for a in(-1,1): ball((a*.12,0,1.92),.17,M('#f6ecd8',.5)).parent=e
        for i,a in enumerate((-.5,.1,.7)): ball((-1.75+i*.1,-1.9+.1*i,zf+.38+.16*i),.30,M('#3f8f3a',.6),(1.1,.9,.5))
        a2_steam(.1,-.9,zf+2.6,t,.8); v=ease(u,.3,1.2); jball((lerp(-5.5,-2.95,v),-2.2,zf+.36),.36,lerp(-7,0,v),0); k_=pop(t,s0(6)+.55); k2=pop(t,CQ('어디에서')+.55)
        if k_: tag('단백질',(-1.9,-2.6,zf+4.3),110,'#ffffff',min(1,k_),max(.05,k_))
        if k2: tag('?',(1.9,-2.6,zf+4.3),190,A2Y,min(1,k2),max(.05,k2))
        cam((-.3+.6*sm(u/3.6),-17.0,1.9),(0,0,-.1),56)
SC['anim2']=dict(f=anim2)
# <<< anim2
# >>> plant3
# ================= 식물 3 식물의 호흡 : 밤의 유리 온실. PARKTICLE 은 식물이 쓰는 산소 =================
B3Y='#ffd60a'; B3O=(.16,.62,1); B3C=(.62,.44,.80)
def CR(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def b3_sky(k,key):                                         # 밤 0 ~ 낮 1
    k=round(k,2); mx=lambda a,b:tuple(lerp(p,q,k) for p,q in zip(a,b))
    def f(A,L): r=ramp(A,L,zfac(A,L,-6,12),((0,mx((.035,.085,.16),(.62,.86,.95))),(.5,mx((.014,.035,.11),(.28,.62,.92))),(1,mx((.005,.010,.05),(.08,.33,.74))))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.9; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,24,-30),(60,24,-30),(60,24,40),(-60,24,40)],emi('%s%.2f'%(key,k),f))
def b3_room(t,zf=-3.2,k=1.0,day=0):                        # 온실 : 창틀, 밤하늘, 화분, 나무 탁자
    nolink((.05,.09,.13) if day<.5 else (.30,.42,.46)); b3_sky(day,'b3sky'); fr=M('#20433f' if day<.5 else '#4f8a80',.5)
    for x in(-7.5,-4.5,-1.5,1.5,4.5,7.5): box((.14,.16,22),(x,8,4),fr,.02)
    for z in(-1.0,2.4,5.8,9.2): box((20,.16,.12),(0,8,z),fr,.02)
    if day<.5:
        ball((9.0,20,6.0),1.0,M((1,.95,.78),.5,0,1.5)); rg=random.Random(6); [ball((rg.uniform(-11,11),22,rg.uniform(-1,13)),rg.uniform(.03,.075),M((1,1,.95),.5,0,2.2)) for _ in range(70)]
    gr=T_('b3l','#123a22','#256a38',2.5,.5,.7,0,.2)
    for i,(x,h) in enumerate(((-7.0,3.0),(-5.6,2.0),(5.9,2.3),(7.2,3.2))):
        for j in range(9): a=j*.7+i; l6_leaf((x,6.8,zf+.2),(x+1.5*math.cos(a),6.8,zf+.2+h*(.55+.45*abs(math.sin(a*1.7)))),.30,gr)
    box((44,9,.5),(0,2.4,zf-.25),T_('b3t','#5c3d27','#86603f',1.1,.4,.6,0,.10,8,None,(.25,2.2,1)),.08); box((44,.3,14),(0,-2.05,zf-7.4),T_('b3u','#33241a','#4a3424',1,.5,.7,0,.1,6,None,(1.6,1,.25)),.05)
    area((-6,-9,8),5,(360+420*day)*k,(1,.93,.84),(0,0,-1)); area((7,-6,6),5,(260+120*day)*k,(.62,.76,1),(0,0,-1)); area((0,5,8),5,300*k,(.55,.78,1) if day<.5 else (1,1,.9),(0,1,-1))
def b3_pot(p,s,t,flower=0):                                # 화분에 심은 식물
    x,y,z=p; ob('pt',lathe([(.001,0),(.62,0),(.82,.98),(.94,.98),(.94,1.20),(.82,1.20),(.80,1.05),(.001,1.05)],T_('b3p','#a9512c','#cf7444',2,.7,.85,0,.1),48),p).scale=(s,)*3; ball((x,y,z+1.05*s),1,T_('b3s','#2f1d12','#553722',6,.9,1,0,.6)).scale=(.80*s,.80*s,.10*s); l6_sprout((x,y,z+1.05*s),s,t)
    if flower: b3_flower((x+.05*math.sin(t*1.3)*s,y-.1,z+3.85*s),.55*s)
def b3_flower(p,s):
    for i in range(8): a=i*math.pi/4; o=ball((p[0]+.55*s*math.cos(a),p[1],p[2]+.55*s*math.sin(a)),1,M('#ff8fb8',.5)); o.scale=(.42*s,.12*s,.24*s); o.rotation_euler=(0,-a,0)
    ball((p[0],p[1]-.08*s,p[2]),.32*s,M('#ffd23e',.6),(1,.6,1))
def b3_jar(x,y,z,r,h):                                     # 밀폐 유리 종
    gl=M((.70,.92,1),.1,0,.55); cyl((x,y,z),(x,y,z+.16),r*1.10,M('#cdd6dc',.3,.6),n=72); top=[(r*math.cos(a),h-r*.55+r*.55*math.sin(a)) for a in np.linspace(0,math.pi,40)]
    curve([(x+r,y,z+.16)]+[(x+a,y,z+b) for a,b in top]+[(x-r,y,z+.16)],.05,gl); curve([(x+r*math.cos(a),y+r*math.sin(a),z+.20) for a in np.linspace(0,6.2832,60)[:-1]],.04,gl,True); ball((x,y,z+h+.16),.17,gl); curve([(x-r*.78,y-.5*r,z+h*.35),(x-r*.80,y-.5*r,z+h*.55),(x-r*.74,y-.5*r,z+h*.74)],.035,M((1,1,1),.2,0,.8))
def b3_gas(p,r,k): ball(p,r,M(B3O if k=='o' else B3C,.25,0,.75 if k=='o' else .55))
def b3_bar(x,y,z,h,v,c):                                   # 산소 막대
    box((.62,.12,h+.14),(x,y,z+h/2),M('#0c1a26',.5),.04); box((.46,.10,max(.02,h*v)),(x,y-.08,z+h*v/2),M(c,.4,0,1.1),.01)
def b3_flask(x,y,z,t,live,T_):                             # 보온병 단면 : 콩
    st=M('#aeb9c4',.25,.85); P=[(-1.15,0),(-1.15,2.9),(-.75,3.4),(-.75,3.8)]; Q=[(-.95,.20),(-.95,2.85),(-.58,3.3),(-.58,3.8)]
    slab([(x+a,z+b) for a,b in [(-1.15,0),(1.15,0),(1.15,2.9),(.75,3.4),(.75,3.8),(-.75,3.8),(-.75,3.4),(-1.15,2.9)]],y+.55,.08,M((.06,.10,.14),.5),.01)
    for sg in(-1,1): curve([(x+sg*-a,y,z+b) for a,b in P],.075,st); curve([(x+sg*-a,y,z+b) for a,b in Q],.045,st)
    curve([(x-1.15,y,z),(x+1.15,y,z)],.075,st); curve([(x-.95,y,z+.20),(x+.95,y,z+.20)],.045,st); ball((x,y,z+3.85),.62,M('#e9eef2',.9),(1,.8,.42)); rg=random.Random(4); n=0
    for r in range(5):
        for c in range(5 if r%2 else 4):
            px=x+(c-(2 if r%2 else 1.5))*.40; pz=z+.45+r*.34; o=ball((px,y+.05*rg.uniform(-1,1),pz),.20,M('#d9b45a' if live else '#a98a5c',.5),(1.1,.9,.9)); n+=1
            if live: w=.05*math.sin(t*3+n); curve([(px+.1,y-.12,pz+.1),(px+.24+w,y-.16,pz+.17),(px+.25+w,y-.16,pz+.32)],.035,M('#f2f5d8',.5))
    gl=M((.85,.95,1),.15,0,.4); cyl((x,y-.28,z+2.0),(x,y-.28,z+5.3),.11,gl); ball((x,y-.30,z+2.0),.19,M((1,.10,.06),.3,0,.9)); cyl((x,y-.33,z+2.0),(x,y-.33,z+4.1+1.0*T_),.075,M((1,.10,.06),.3,0,.9))
def plant3(t):
    zf=-3.2
    if t<s0(2)-.2:                                        # 빛 없는 상자 : 식물이 든 병과 빈 병
        T1=.84; b3_room(t,zf,.95); TD=CR('*산소*가'); d=ease(t,TD-.1,s0(1)+.9); rg=random.Random(2); xs=(-2.25,2.25); R_=.19
        for j,x in enumerate(xs): b3_jar(x,-.3,zf,1.85,4.75)
        b3_pot((xs[0],-.3,zf+.16),.98,t); tgt=(xs[0]+.95,-1.5,zf+3.0); q=opening(t,(-2.35,-6,2.72),.0128,tgt,T1,.27)
        for j,x in enumerate(xs):
            for i in range(20):
                a=rg.uniform(-1.45,1.45); b=rg.uniform(.6,4.0); ph=rg.uniform(0,6.28); px=x+a*.95+.16*math.sin(t*1.5+ph); pz=zf+b+.16*math.cos(t*1.3+ph*2); pz=min(pz,zf+4.1-.25*abs(a)); py=-1.35
                if j==0 and i<12:                         # 차례로 잎으로 들어가 줄어든다
                    v=max(0,min(1,(d*1.25-i/12)/.25)); lx,lz=xs[0]+(.5 if a>0 else -.5),zf+2.3+.25*(i%3); px,pz=lerp(px,lx,v),lerp(pz,lz,v)
                    if v>=.98: continue
                    b3_gas((px,py,pz),R_*(1-.7*v),'o')
                else: b3_gas((px,py,pz),R_,'o')
        if q: jball(q[0],q[1],q[2],0)
        else: f=t-T1; jball((tgt[0]+.12*math.sin(f*1.7),tgt[1]-.25,tgt[2]+.14*math.sin(f*2.1)),.27,0,0)
        puff((tgt[0],tgt[1]-.4,tgt[2]),.5,(t-T1)/.5)
        for x,v,nm in((xs[0],1-.58*d,'식물'),(xs[1],1,'빈 병')):
            b3_bar(x+(-1.55 if x<0 else 1.55)*.0+(-2.35 if x<0 else 2.35)*.0,-3.0,zf-.0,0.01,0,B3O) if False else None
            tag(nm,(x,-2.6,zf+.22),72,'#ffffff',ease(t,.5,.8)); tag('산소 %s'%('↓' if x<0 else '그대로'),(x,-2.6,zf+5.45),92,'#8fd0ff' if x>0 else B3Y,ease(t,TD+.35,TD+.6))
        k_=pop(t,s0(1)+.45)
        if k_: tag('누가?',(0,-2.8,zf+2.3),130,B3Y,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(t/5.5),-17.0,1.6),(0,0,-.1),56)
    elif t<s0(3)-.2:                                      # 식물이 산소를 받아들이고 이산화 탄소를 내보낸다
        u=t-s0(2)+.2; b3_room(t,zf,1.0); TO=CR('*산소*를 받'); TC=CR('*이산화'); TB=CR('식물도 *숨'); br=1+.018*math.sin(t*3.4)*(t>TB-.2); b3_pot((0,0,zf),1.52*br,t); L_=[(-1.55,zf+3.1),(1.60,zf+3.1),(-1.3,zf+4.2),(1.35,zf+4.1)]
        for k,T0,n in(('o',TO-.35,10),('c',TC-.1,9)):
            for i in range(n):
                lx,lz=L_[i%4]; sg=-1 if lx<0 else 1; per=2.3; f=t-T0-i*.23; 
                if f<0: continue
                v=(f%per)/per; far=(sg*(4.9+.3*(i%3)),lz+((i*37)%7-3)*.28+(.7 if k=='o' else -.5)); near=(lx,lz); a,b=(far,near) if k=='o' else (near,far); w=v if k=='c' else v; px,pz=lerp(a[0],b[0],w),lerp(a[1],b[1],w)+.18*math.sin(v*6+i); s_=min(1,(1-v)*5,v*5+.1)
                if k=='o' and i==1: jball((px,-1.9,pz),.30*max(.1,s_),f*3,0)
                else: b3_gas((px,-1.5,pz),.20*max(.05,s_),k)
        for nm,T,T_e,x,z,c,s_ in(('범인은 식물!',s0(2)+.15,TO-.05,0,4.45,B3Y,124),('산소',TO+.1,99,-3.4,zf+6.1,'#8fd0ff',100),('이산화 탄소',TC+.1,99,3.05,zf+1.55,'#d9b8ff',84),('식물의 호흡',TB+.25,99,0,4.45,B3Y,124)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.6,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.25+.5*sm(u/6),-17.0,1.4),(0,0,.1),56)
    elif t<s0(4)-.2:                                      # 세포 속 마이토콘드리아
        u=t-s0(3)+.2; nolink((.10,.22,.16)); TS=CR('*산소*로'); TE=CR('살아갈'); TH=CR('이게 *호')
        def f(A,L): r=ramp(A,L,zfac(A,L,-9,9),((0,(.010,.070,.050)),(.5,(.035,.25,.15)),(1,(.010,.085,.065)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.85; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
        quad([(-30,7,-20),(30,7,-20),(30,7,20),(-30,7,20)],emi('b3c',f)); wl=M('#9fd45a',.5,0,.25); curve([(a,3.0,b) for a,b in rrect(0,.25,9.6,8.0,1.1)],.17,wl,True); ball((-3.2,2.2,2.9),.95,M('#7f6fc4',.5,0,.15),(1,.5,1)); rg=random.Random(8)
        for x,z in((3.3,3.0),(3.6,-2.6),(-3.5,-2.7)): ball((x,2.3,z),.72,M('#3f9a3a',.5,0,.12),(1.2,.4,.7))
        cx,cz=0,.25; a_,b_=2.75,1.55; E_=[(cx+a_*math.cos(a),cz+b_*math.sin(a)) for a in np.linspace(0,2*math.pi,73)[:-1]]; slab(E_,.5,.10,M((.62,.20,.10),.5,0,.10),.03); curve([(a,-.05,b) for a,b in E_],.13,M('#ff9a6b',.4,0,.2),True)
        for i in range(5): x=cx-1.8+i*.9; h=b_*math.sqrt(max(0,1-((x-cx)/a_)**2)); sg=1 if i%2 else -1; curve([(x-.16,-.05,cz+sg*h*.97),(x-.16,-.05,cz-sg*h*.30),(x,-.05,cz-sg*h*.50),(x+.16,-.05,cz-sg*h*.30),(x+.16,-.05,cz+sg*h*.97)],.06,M('#ff9a6b',.4,0,.2))
        go=ease(t,TS-.1,TE-.1); ox=lerp(-5.9,cx-.55,go); oz=cz+.15+.9*math.sin(go*3.1); 
        if t<TE+.1: jball((ox,-1.1,oz),.36*(1-ease(t,TE-.05,TE+.1)),go*6,0)
        for i in range(5): v=go-.12*(i+1); (b3_gas((lerp(-5.9,cx-.6+.2*i,max(0,v)),-.9,cz+.15+.9*math.sin(max(0,v)*3.1+.2*i)-.3+.16*i),.20*(1-ease(t,TE-.05,TE+.1)),'o') if v>0 and t<TE+.1 else None)
        gx=lerp(5.9,cx+.65,go); br=ease(t,TE-.1,TE+.35)
        for i in range(6):                                # 포도당 : 여섯 조각이 분해된다
            a=i*math.pi/3+.5; r=.48+1.6*br; s_=1-br
            if s_>.05: ball((gx+r*math.cos(a),-1.0,cz-.15+r*math.sin(a)),.25*s_,M('#f6ead0',.4,0,.25))
        if br<.9: curve([(gx+.48*math.cos(i*math.pi/3+.5),-.95,cz-.15+.48*math.sin(i*math.pi/3+.5)) for i in range(6)],.07*(1-br)+.002,M('#d7bd8c',.5),True)
        if t>TE:
            f=t-TE
            for i in range(12):                           # 이산화 탄소와 물이 나간다
                v=((f-i*.16)/1.9) if f>i*.16 else -1
                if v<0: continue
                v%=1; sg=1 if i%2 else -1; px=cx+sg*(.6+5.0*v); pz=cz+(-1.0 if i%4<2 else 1.0)*v*1.6; (b3_gas((px,-1.0,pz),.19,'c') if i%2 else ball((px,-1.0,pz),.17,M((.10,.75,.95),.15,0,.5)))
            g=.75+.25*math.sin(t*7); ball((cx,-.9,cz),.50*ease(f,0,.3)*(1+.10*math.sin(t*9)),M((1,.78,.10),.4,0,3))
            for i in range(12): a=i*math.pi/6+t*.5; r0,r1=.75,1.05+.28*g*(1+(i%2)); curve([(cx+r0*math.cos(a),-.9,cz+r0*math.sin(a)),(cx+r1*math.cos(a),-.9,cz+r1*math.sin(a))],.04,M((1,.82,.20),.4,0,2.2))
            plight((cx,-3,cz),90*ease(f,0,.3),(1,.75,.3))
        k_=ease(t,TS+.15,TS+.4)*(1-ease(t,TE-.25,TE-.1)); 
        if k_>.03: tag('산소',(max(-3.9,ox),-2.4,cz-1.15),84,'#8fd0ff',k_); tag('양분',(min(3.9,gx),-2.4,cz-1.15),84,'#f6ead0',k_)
        for nm,T,T_e,x,z,c,s_ in(('세포 속',s0(3)+.1,TS,0,4.35+.35,'#ffffff',110),('에너지!',TE+.15,TH,0,4.7,B3Y,140),('이산화 탄소',TE+.6,99,2.9,-2.35,'#d9b8ff',72),('물',TE+.6,99,-2.9,-2.35,'#8fe6ff',80),('호흡',TH+.05,99,0,4.7,B3Y,160)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.4,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.2+.4*sm(u/5),-17.0,.6),(0,0,.1),56)
    elif t<s0(5)-.25:                                     # 뿌리도 꽃도, 낮에도 밤에도
        u=t-s0(4)+.2; TR=CR('*뿌리*도'); TD=CR('*낮*에도'); day=1-ease(t,TD+.45,TD+1.05); nolink((.30,.42,.50) if day>.5 else (.06,.10,.17)); b3_sky(day,'b3s2'); sx=lerp(3.2,7.5,1-day); ball((sx,20,8.0+2*day-1),1.3,M((1,.85,.35),.5,0,2.2)) if day>.02 else None
        if day<.98: ball((lerp(-7,3.2,1-day),20,8.0),1.05,M((1,.95,.78),.5,0,1.5)); rg=random.Random(6); [ball((rg.uniform(-11,11),22,rg.uniform(1,13)),rg.uniform(.03,.075)*(1-day),M((1,1,.95),.5,0,2.2)) for _ in range(60)]
        zg=-.85; so=T_('b3e','#4a2e1b','#6f4a2e',2.5,.85,.95,0,.4,8); box((44,4,14),(0,1.0,zg-7),so,.02); grid(-30,30,np.linspace(-1,22,40),120,lambda x,y:zg+.03+np.clip((np.asarray(y)+1)/4,0,1)*(.06*np.sin(x*1.3+y)+.10*np.sin(y*.6)),T_('b3g','#3f7a2c','#6da83e',1.6,.8,.95,0,.4,8)); rg=random.Random(3)
        for i in range(34): o=ball((rg.uniform(-5.6,5.6),-1.03,rg.uniform(-4.0,zg-.3)),rg.uniform(.06,.16),M(('#8a6a4c','#38241a','#a07c5a')[i%3],.8)); o.scale=(1.3,.5,.9)
        l6_sprout((0,-.9,zg),1.45,t); b3_flower((.05*math.sin(t*1.3)*1.45,-1.25,zg+4.25),.80); rt=M('#e6d3a8',.6)
        for a,l in((-1.25,2.6),(-.75,2.9),(-.25,2.9),(.25,3.0),(.75,2.9),(1.25,2.6)):
            C=[(a*1.5*v+.12*math.sin(v*7+a*3),-1.12,zg-l*v*(1-.12*abs(a))) for v in np.linspace(0,1,16)]; curve(C,.075,rt)
            for v in(5,8,11): p=C[v]; sg=1 if a>0 else -1; curve([p,(p[0]+sg*.28,p[1],p[2]-.20),(p[0]+sg*.42,p[1],p[2]-.50)],.032,rt)
        area((-6,-9,8),5,330+450*day,(1,.95,.86),(0,0,-1)); area((7,-7,5),5,260,(.70,.82,1),(0,0,-1))
        spots=[((-1.0,zg+1.75),s0(4)+.1),((1.0,zg-1.5),TR+.0),((.0,zg+4.25),TR+.30)]
        for j,((px,pz),T) in enumerate(spots):
            if t<T: continue
            sg=-1 if j==0 else 1
            for i in range(4):
                v=((t-T)/1.3+i/4)%1; x0=px+sg*(2.7-2.2*v); zz=pz+.10*math.sin(v*6+i); s_=min(1,v*5,(1-v)*5)
                if j==1 and i==0: jball((x0,-1.9,zz+.18),.27*max(.1,s_),v*6,0)
                else: b3_gas((x0,-1.8,zz+.18),.17*max(.1,s_),'o')
                x1=px+sg*(.5+2.2*v); b3_gas((x1,-1.8,zz-.32),.14*max(.1,s_),'c')
        for nm,T,x,z,c,s_ in(('잎',s0(4)+.1,-2.9,zg+2.55,'#ffffff',100),('뿌리',TR,3.1,zg-.65,'#ffffff',100),('꽃',TR+.3,-1.7,zg+4.6,'#ffffff',100)):
            k_=pop(t,T)
            if k_: tag(nm,(x,-2.4,z),s_,c,min(1,k_),max(.05,k_))
        k_=pop(t,TD)
        if k_: tag('낮에도',(-2.2,-2.4,5.15),112,B3Y,min(1,k_),max(.05,k_))
        k_=pop(t,TD+.5)
        if k_: tag('밤에도',(2.2,-2.4,5.15),112,'#a9c4ff',min(1,k_),max(.05,k_))
        cam((-.2+.4*sm(u/4),-17.0,1.2),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 싹 트는 콩과 삶은 콩
        u=t-s0(5)+.25; b3_room(t,zf,1.1); TW=CR('점점 *따'); w=ease(t,TW-.9,TW+.9); b3_flask(-2.3,-.8,zf,t,1,w); b3_flask(2.3,-.8,zf,t,0,0)
        if w>.1:
            for i in range(3): x=-3.15+i*.85; curve([(x+.12*math.sin(v*6+t*3+i),-2.0,zf+4.5+v*1.0*w) for v in np.linspace(0,1,14)],.04,M((1,.45,.12),.4,0,1.6)) if i!=1 else None
            plight((-2.3,-2.4,zf+1.4),34*w,(1,.5,.15))
        jball((0,-2.0,zf+.34),.34,0,0)
        for nm,T,x,z,c,s_ in(('싹 트는 콩',s0(5)+.15,-2.3,zf+.02,'#ffffff',76),('삶은 콩',s0(5)+.35,2.3,zf+.02,'#ffffff',76),('온도 ↑',TW+.1,-2.3,zf+6.3,'#ffa060',112),('그대로',TW+.3,2.3,zf+6.3,'#b8d4e8',96)):
            k_=pop(t,T)
            if k_: tag(nm,(x,-2.6,z),s_,c,min(1,k_),max(.05,k_))
        k_=pop(t,TW+.75)
        if k_: tag('에너지 일부가 열로!',(0,-2.6,zf+7.75),92,B3Y,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/4),-17.0,1.6),(0,0,.0),56)
    else:                                                 # 예고 : 낮의 식물, 기체는 어느 쪽으로
        u=t-s0(6)+.3; b3_room(t,zf,.9,1); ball((-8.2,20,5.6),1.4,M((1,.84,.32),.5,0,2.4)); b3_pot((0,0,zf),1.45,t); TQ=CR('기체는'); k_=ease(t,TQ-.1,TQ+.2); mo=M(B3O,.4,0,1.0); mc=M(B3C,.4,0,.9); sw=.5+.5*math.sin(t*4)
        for sg in(-1,1):
            for z,m,d in((zf+4.3,mo,1),(zf+2.5,mc,-1)):
                if k_>.03: a,b=sg*2.2,sg*(2.2+1.7*k_); arrow((a,-1.8,z),(b,-1.8,z),m,.12); arrow((b,-1.8,z),(a,-1.8,z),m,.12)
        v=ease(u,.3,1.4); jball((lerp(-5.6,-2.1,v),-2.3,zf+.34),.34,lerp(-9,0,v),0); tag('광합성 + 호흡',(0,-2.5,4.7),104,'#ffffff',ease(u,1.3,1.6)); k_=pop(t,TQ+.35)
        if k_: tag('?',(2.2,-2.5,zf+1.1),190,B3Y,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/4.5),-17.0,1.6),(0,0,.0),56)
SC['plant3']=dict(f=plant3)
# <<< plant3
# >>> star5
# ================= 별과 우주 5 태양계가 있는 우리은하 : 사막의 밤 → 우리은하 모형. PARKTICLE 은 태양 =================
W5Y='#ffd60a'
def CW5(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def w5_pts(P,r,m,nm='pt'):                                 # 별 여러 개를 한 덩어리로
    P=np.asarray(P,float); n=len(P); r=np.broadcast_to(np.asarray(r,float),(n,))
    if n==0: return
    q=7; D=np.array([(math.cos(i*2*math.pi/q),0,math.sin(i*2*math.pi/q)) for i in range(q)]+[(0,-.5,0)]); V=(P[:,None,:]+D[None]*r[:,None,None]).reshape(-1,3); F=np.array([(i,(i+1)%q,q) for i in range(q)]); I=(F[None]+(q+1)*np.arange(n)[:,None,None]).reshape(-1); k=q*n
    me=bpy.data.meshes.new(nm); me.vertices.add((q+1)*n); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(3*k); me.loops.foreach_set('vertex_index',I.astype(np.int32)); me.polygons.add(k); me.polygons.foreach_set('loop_start',np.arange(0,3*k,3)); me.polygons.foreach_set('loop_total',np.full(k,3)); me.update(); o=ob(nm,me,m=m); o.visible_shadow=False; return o
def w5_cols(k=1.0): return [M((.80,.88,1),.5,0,round(3.2*k,1)),M((1,.86,.62),.5,0,round(2.8*k,1)),M((.50,.66,1),.5,0,round(2.6*k,1))]
def w5_stars(P,r,k=1.0):                                   # 세 가지 빛깔
    P=np.asarray(P); r=np.broadcast_to(r,(len(P),))
    for i,m in enumerate(w5_cols(k)): w5_pts(P[i::3],r[i::3],m)
def w5_haze(p,L_,H_,s0_,s1_,b0,b1,rot=0,k=1.0,key='a'):    # 뿌연 띠. 왼쪽 끝에서 오른쪽 끝으로 폭 s0→s1, 밝기 b0→b1
    k=round(k,2)
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); s=A('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],s.inputs[0]); sc=A('ShaderNodeVectorMath'); sc.operation='SCALE'; sc.inputs['Scale'].default_value=1/max(s0_,s1_); L(tc.outputs['Object'],sc.inputs[0]); V=sc.outputs[0]
        w=_mapr(A,L,s.outputs[0],-L_,L_,s0_,s1_); n=_nz(A,L,V,1.1,8,.62); z=_mth(A,L,'ADD',s.outputs[2],_mth(A,L,'MULTIPLY',_mth(A,L,'SUBTRACT',n,.5),_mth(A,L,'MULTIPLY',w,1.1)))
        q=_mth(A,L,'DIVIDE',_mth(A,L,'ABSOLUTE',z,0),w); g=_mth(A,L,'POWER',_mapr(A,L,q,0,1,1,0),1.5); lane=_mapr(A,L,_mth(A,L,'ADD',_mth(A,L,'MULTIPLY',q,1.7),_mth(A,L,'MULTIPLY',_nz(A,L,V,2.4,9,.66),1.0)),.50,.95,.25,1)
        c=ramp(A,L,_nz(A,L,V,.7,3),((.3,(.42,.54,1)),(.52,(.86,.80,.95)),(.72,(1,.76,.56)))); e=A('ShaderNodeEmission'); L(c.outputs[0],e.inputs[0]); L(_mth(A,L,'MULTIPLY',_mth(A,L,'MULTIPLY',g,lane),_mapr(A,L,s.outputs[0],-L_,L_,b0*k,b1*k)),e.inputs[1]); a=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],a.inputs[0]); L(e.outputs[0],a.inputs[1]); return a.outputs[0]
    o=quad([(-L_,0,-H_),(L_,0,-H_),(L_,0,H_),(-L_,0,H_)],emi(('w5h',key,s0_,s1_,b0,b1,k),f)); o.location=p; o.rotation_euler=(0,-rot,0); return o
def w5_space(k=1.0,seed=3):                                # 까만 우주와 먼 별
    nolink((.004,.006,.014))
    def f(A,L): r=ramp(A,L,zfac(A,L,-16,18),((0,(.004,.006,.020)),(.55,(.012,.016,.055)),(1,(.006,.006,.026)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-50,30,-40),(50,30,-40),(50,30,40),(-50,30,40)],emi('w5s',f)); rg=np.random.default_rng(seed); n=170; w5_stars(np.c_[rg.uniform(-17,17,n),np.full(n,28.),rg.uniform(-24,24,n)],rg.choice((.03,.045,.07),n),.55*k)
_g5=None
def w5_gal():                                              # 위에서 본 우리은하 : 막대 + 나선팔 (반지름 1)
    global _g5
    if _g5 is None:
        rg=np.random.default_rng(5); P=[]; n=2600; a=np.clip(rg.normal(0,.13,n),-.33,.33); P.append(np.c_[a,rg.normal(0,.050,n),rg.normal(0,.050,n)*np.exp(-(a/.24)**2)])
        for j in range(4):
            n=2500 if j%2==0 else 1500; u=rg.random(n)**.85; r=.27+.73*u; th=j*math.pi/2+1.02*math.pi*np.log(r/.27)/np.log(1/.27)*1.25; s=.020+.050*r; P.append(np.c_[r*np.cos(th)+rg.normal(0,s,n),r*np.sin(th)+rg.normal(0,s,n),rg.normal(0,.013,n)])
        n=2300; r=np.sqrt(rg.random(n))*.97; a=rg.uniform(0,6.2832,n); P.append(np.c_[r*np.cos(a),r*np.sin(a),rg.normal(0,.014,n)]); n=900; q=rg.normal(0,1,(n,3)); P.append(q*np.array([.105,.085,.062])); P=np.concatenate(P); rg.shuffle(P); _g5=(P,rg.choice((.0034,.0046,.0066),len(P)),np.linalg.norm(P[:,:2],axis=1))
    return _g5
def w5_sun():                                              # 태양의 자리 : 나선팔 위, 중심에서 8,500/15,000
    r=8.5/15; th=3*math.pi/2+1.02*math.pi*math.log(r/.27)/math.log(1/.27)*1.25; return np.array([r*math.cos(th),r*math.sin(th),0])
def w5_rot(tilt,spin):                                     # tilt 0 위에서, 90도 옆에서
    cs,sn=math.cos(spin),math.sin(spin); ct,st=math.cos(tilt),math.sin(tilt); R1=np.array([[cs,-sn,0],[sn,cs,0],[0,0,1]]); R2=np.array([[1,0,0],[0,st,-ct],[0,ct,st]]); return R2@R1     # 위에서 볼 때 원반의 y 가 화면의 위쪽
def w5_draw(c,R,tilt,spin,k=1.0):
    P,r,d=w5_gal(); Q=(w5_rot(tilt,spin)@P.T).T*R*np.array([1,.15,1])+np.array(c); i=d<.24; n=np.arange(len(P)); w5_pts(Q[i],r[i]*R,M((1,.80,.50),.5,0,round(1.1*k,1)))
    for j,m in enumerate(w5_cols(.42*k)): q=(~i)&(n%3==j); w5_pts(Q[q],r[q]*R,m)
    halo((c[0],c[1]+.5,c[2]),R*.52,(1,.62,.30),.75*k,'w5c'); halo((c[0],c[1]+.8,c[2]),R*1.25,(.30,.42,1),.16*k*max(.25,math.cos(tilt)),'w5d')
    return lambda p:tuple((w5_rot(tilt,spin)@np.asarray(p,float))*R*np.array([1,.15,1])+np.array(c))
def w5_sunball(p,r,t): jball(p,r,t*.9,0); halo((p[0],p[1]+.25,p[2]),r*3.2,(1,.46,.10),1.1,'w5u')
def w5_win(x,z,w,h,c,s,b,n,seed,k=1.0,key='p',t=0):        # 지구에서 본 하늘 한 칸 : 띠의 폭 s, 밝기 b, 별의 수 n
    if k<.03: return
    y=-1.0; quad([(x-w/2,y+.3,z-h/2),(x+w/2,y+.3,z-h/2),(x+w/2,y+.3,z+h/2),(x-w/2,y+.3,z+h/2)],M((.004,.007,.022),1,0,1)); w5_haze((x,y+.1,z),w/2,h/2,s,s,b,b,0,k,key); rg=np.random.default_rng(seed)
    a=rg.uniform(-w/2+.08,w/2-.08,n); d=np.clip(rg.normal(0,s*.40,n),-h/2+.08,h/2-.08); w5_stars(np.c_[a,np.full(n,y),d]+np.array([x,0,z]),rg.choice((.012,.018,.026),n)*k,1.0); m=46; w5_stars(np.c_[rg.uniform(-w/2+.1,w/2-.1,m),np.full(m,y),rg.uniform(-h/2+.1,h/2-.1,m)]+np.array([x,0,z]),.016*k,.8)
    curve([(a_,y-.05,b_) for a_,b_ in rrect(x,z,w,h,.22)],.055,M(c,.5,0,1.0),True)
def w5_desert(t,zf,B=1.0):                                 # 사막의 밤하늘과 은하수
    nolink((.020,.030,.070))
    def f(A,L): r=ramp(A,L,zfac(A,L,-8,44),((0,(.10,.085,.16)),(.20,(.045,.065,.19)),(.45,(.014,.024,.095)),(1,(.005,.008,.040)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-70,46,-30),(70,46,-30),(70,46,70),(-70,46,70)],emi('w5k',f)); rot=math.radians(-52); c=np.array([1.5,40.,11.5]); w5_haze(tuple(c),42,16,5.6,9.6,.42,.95,rot,B,'sky'); rg=np.random.default_rng(8); n=2600; a=rg.uniform(-34,34,n); s=5.6+(a+42)/84*4; d=rg.normal(0,1,n)*s*.36; cs,sn=math.cos(rot),math.sin(rot); w5_stars(np.c_[a*cs-d*sn,np.zeros(n),a*sn+d*cs]+c,rg.choice((.035,.05,.075),n),.8); n=420; w5_stars(np.c_[rg.uniform(-26,26,n),np.full(n,42.),rg.uniform(-6,46,n)],rg.choice((.05,.07,.12),n)*(1+.15*math.sin(t*3)),1.1)
    sd=T_('w5d','#6e5238','#a07c52',1.2,.8,.95,0,.18,8,None,(1,.25,1)); grid(-34,34,np.linspace(-15,34,90),150,lambda X,Y:zf+.9*np.clip((Y-1)/10,0,1)*(1+np.sin(X*.24+Y*.13+.6))+1.0*np.clip((Y-12)/12,0,1)*(1+np.sin(X*.17-1.2))+.035*np.sin(Y*5+1.2*np.sin(X*.7))*np.clip((9-Y)/6,0,1),sd)
    area((-6,-9,8),6,420,(.66,.76,1),(0,0,-2)); area((6,5,9),6,520,(.55,.68,1),(0,0,-2)); plight((3.4,-4,zf+2.4),60,(1,.72,.42))
def w5_scope(x,y,z,s=1):                                   # 망원경
    P=lambda a,b,d:(x+a*s,y+b*s,z+d*s); lg=M('#8a5a34',.6); wt=M('#eef1f5',.35); dk=M('#2c3644',.4,.3)
    for a,b in((-.75,-.3),(.75,-.3),(0,.7)): cyl(P(0,0,1.75),P(a,b,0),.065*s,lg)
    cyl(P(-.85,-.1,1.55),P(1.05,.1,2.85),.27*s,wt); cyl(P(.92,.09,2.76),P(1.25,.12,2.99),.33*s,dk); cyl(P(-1.05,-.12,1.41),P(-.82,-.1,1.57),.17*s,dk); ball(P(0,0,1.80),.17*s,dk)
def star5(t):
    zf=-3.1
    if t<s0(2)-.2:                                        # 사막의 밤, 하늘을 가로지르는 띠
        T1=.84; w5_desert(t,zf,1.0); s8_kid(-1.55,-1.5,zf,1.25,'#d4553c'); w5_scope(1.15,-1.2,zf,1.15); tgt=(3.45,-2.4,zf+.42); q=opening(t,(-2.35,-6,2.72),.0128,tgt,T1,.40)
        if q: jball(q[0],q[1],q[2],0)
        else: f=t-T1; jball((tgt[0],tgt[1],tgt[2]+.35*abs(math.sin(f*5))*math.exp(-f*2.2)),.40,0,0)
        puff((tgt[0],tgt[1]-.4,tgt[2]),.5,(t-T1)/.5); k_=pop(t,CW5('바로 *은')+.15)
        if k_ and t<s0(1)+.1: tag('은하수',(-.3,-2.8,zf+5.8),150,W5Y,min(1,k_)*(1-ease(t,s0(1)-.1,s0(1)+.1)),max(.05,k_))
        k_=pop(t,s0(1)+.3)
        if k_: tag('구름?',(-.3,-2.8,zf+5.8),140,'#ffffff',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(t/5.5),-17.0,1.4),(0,0,.1),56)
    elif t<s0(3)-.2:                                      # 망원경으로 크게 보면 전부 별
        u=t-s0(2)+.2; w5_space(.5); TF=CW5('멀리 있는'); TH=CW5('*뿌옇게*'); z=lerp(1,6.5,ease(t,s0(2)+.25,s0(2)+1.35)); z=lerp(z,1,ease(t,TF+.1,TH+.15)); cx,cz=0,1.0; R_=4.35; H_=ease(z,3.4,1.0)
        w5_haze((cx,4,cz),11,9,2.3,2.3,.95,.95,.55,max(.01,H_),'tel'); rg=np.random.default_rng(12); n=5200; a=rg.uniform(-7,7,n); d=rg.normal(0,.95,n); P=np.c_[a*math.cos(.55)-d*math.sin(.55),a*math.sin(.55)+d*math.cos(.55)]*z; r=rg.choice((.020,.028,.040,.060),n,p=(.45,.32,.17,.06))*(1+.42*(z-1)); ok=np.hypot(P[:,0],P[:,1])<R_*1.25+.3; P=P[ok]; w5_stars(np.c_[P[:,0]+cx,np.full(len(P),3.),P[:,1]+cz],r[ok],1.0)
        th=np.linspace(0,2*math.pi,97); m=M((.010,.018,.040),1,0,1); vs=[(cx+q*math.cos(a),-.2,cz+q*math.sin(a)) for q in(R_,40) for a in th]; me=bpy.data.meshes.new('mk'); me.from_pydata(vs,[],[(i,i+1,97+i+1,97+i) for i in range(96)]); ob('mk',me,m=m).visible_shadow=False
        curve([(cx+(R_+.10)*math.cos(a),-.35,cz+(R_+.10)*math.sin(a)) for a in th[:-1]],.17,M('#c9d2dd',.3,.6),True); area((-5,-9,8),5,380,(1,.97,.92),(0,0,0)); g=.95-.09*u; jball((cx+(R_+.62)*math.cos(g),-.5,cz+(R_+.62)*math.sin(g)),.36,-u*1.2,0)
        for nm,T,T_e,x,zz,c,s_ in(('전부 별!',s0(2)+1.15,TF-.05,0,cz,W5Y,160),('멀리서 보면 겹친다',TF+.35,TH-.05,0,cz,'#ffffff',104),('뿌연 띠',TH+.15,99,0,cz-2.9,W5Y,130)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.4,zz),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((0,-17.0,.5),(0,0,.1),56)
    elif t<s0(4)-.2:                                      # 우리은하 : 위에서, 옆에서, 태양의 자리
        u=t-s0(3)+.2; w5_space(); TD=CW5('별이 모인'); TN=CW5('태양계는'); TA=CW5('*나선팔*'); k=ease(t,TD+.05,TD+.85)*(1-ease(t,TN-.35,TN+.35)); tl=lerp(math.radians(32),math.radians(88),k); sp=.55+.10*u; P=w5_draw((0,0,.75),4.45,tl,sp); s_p=P(w5_sun()); v=ease(t,TN-.1,TN+.3); cp=(0,-1.2,.75)
        if v>.02:
            hop=ease(t,TA-.25,TA+.25); q=[lerp(cp[i],(s_p[0],s_p[1]-1.2,s_p[2])[i],hop) for i in range(3)]; q[2]+=1.1*math.sin(hop*math.pi); w5_sunball(tuple(q),.36*v,t)
        for nm,T,T_e,x,z,c,s_ in(('우리은하',s0(3)+.1,TD-.05,0,4.95,W5Y,136),('옆에서 보면 납작',TD+.55,TN-.25,0,3.6,'#ffffff',112),('지름 약 30,000 pc',TD+.95,TN-.25,0,-1.7,'#a9c4ff',92),('한가운데?',TN+.45,TA-.2,0,4.95,'#ffffff',116),('나선팔에 있다!',TA+.25,99,0,4.95,W5Y,124)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.6,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        k_=pop(t,TA+.3)
        if k_: tag('태양계',(s_p[0]+.0,-2.6,s_p[2]-.95),92,'#ffb27a',min(1,k_),max(.05,k_))
        if TD+.95<t<TN-.25:
            k_=ease(t,TD+.95,TD+1.3); arrow((0,-2,-.9),(-4.4*k_,-2,-.9),M('#a9c4ff',.5,0,.7),.06); arrow((0,-2,-.9),(4.4*k_,-2,-.9),M('#a9c4ff',.5,0,.7),.06)
        cam((-.2+.4*sm(u/5),-17.0,.9),(0,0,.1),56)
    elif t<s0(5)-.25:                                     # 안에서 보기 : 원반을 따라 / 위아래
        u=t-s0(4)+.2; w5_space(.7); TB=CW5('별이 겹쳐서'); TI=CW5('은하수는/'); a_=.0; sp=math.pi-math.atan2(w5_sun()[1],w5_sun()[0]); P=w5_draw((0,0,2.75),4.9,math.radians(87),sp); s_p=P(w5_sun()); S_=(s_p[0],-1.2,s_p[2]); w5_sunball(S_,.30,t); T0=CW5('그 안에서'); v=ease(t,T0+.45,T0+1.0); my=M(W5Y,.4,0,1.2); mb=M('#7fb4ff',.4,0,1.0)
        if v>.03: arrow((S_[0]-.42,-1.5,S_[2]),(S_[0]-.42-1.35*v,-1.5,S_[2]),my,.085); arrow((S_[0]+.42,-1.5,S_[2]),(S_[0]+.42+4.6*v,-1.5,S_[2]),my,.085)
        v2=ease(t,T0+.95,T0+1.35)
        if v2>.03: arrow((S_[0],-1.5,S_[2]+.42),(S_[0],-1.5,S_[2]+.42+1.25*v2),mb,.085); arrow((S_[0],-1.5,S_[2]-.42),(S_[0],-1.5,S_[2]-.42-.85*v2),mb,.085)
        w5_win(0,-1.0,9.8,2.9,'#8fa6cc',.95,.95,2600,4,ease(t,TB-.15,TB+.3),'in')
        for nm,T,T_e,x,z,c,s_ in(('별이 많이 겹친다',T0+.75,99,2.1,3.75,W5Y,92),('별이 적다',T0+1.15,99,S_[0]+1.75,4.75,'#a9c8ff',84),('태양계',T0+.1,99,S_[0]-1.2,1.95,'#ffb27a',80),('지구에서 본 하늘',TB+.1,TI+.0,0,.95,'#ffffff',84),('안에서 본 우리은하!',TI+.35,99,0,.95,W5Y,104)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.6,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((0,-17.0,.9),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 중심 쪽과 반대쪽
        u=t-s0(5)+.25; w5_space(.7); sp=math.pi-math.atan2(w5_sun()[1],w5_sun()[0]); P=w5_draw((0,0,2.75),3.7,math.radians(40),sp); s_p=P(w5_sun()); S_=(s_p[0],s_p[1]-1.2,s_p[2]); w5_sunball(S_,.27,t); T0=CW5('*중심 쪽*'); TB=CW5('별이 더 많이'); TS=CW5('*여름'); v=ease(t,T0+.1,T0+.6); v2=ease(t,T0+.65,T0+1.05)
        def fan(a0,a1,L_,c,k):
            def f(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=.9; mx=A('ShaderNodeMixShader'); mx.inputs[0].default_value=.26; L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
            vs=[P(w5_sun())]+[P(w5_sun()+np.array([L_*k*math.cos(a),L_*k*math.sin(a),0])) for a in np.linspace(a0,a1,13)]; vs=[(a,b-.9,c_) for a,b,c_ in vs]; me=bpy.data.meshes.new('fn'); me.from_pydata(vs,[],[(0,i,i+1) for i in range(1,13)]); ob('fn',me,m=emi(('w5f',c),f)).visible_shadow=False
        b0=math.atan2(-w5_sun()[1],-w5_sun()[0]); w_=.30
        if v>.03: fan(b0-w_,b0+w_,1.52,(1,.66,.03),v)
        if v2>.03: fan(b0+math.pi-w_,b0+math.pi+w_,.43,(.25,.55,1),v2)
        kw=ease(t,TB-.35,TB+.1); kb=ease(t,TB-.05,TB+.35); w5_win(2.55,-1.7,4.75,2.9,W5Y,1.2,1.1,2600,4,kw,'w'); w5_win(-2.55,-1.7,4.75,2.9,'#7fb4ff',.62,.42,420,6,kb,'b')
        for nm,T,T_e,x,z,c,s_ in(('중심 쪽',T0+.35,99,3.5,5.0,W5Y,104),('반대쪽',T0+.85,99,-3.9,4.5,'#a9c8ff',84),('태양계',s0(5)-.1,99,S_[0]+.1,S_[2]-.85,'#ffb27a',74),('넓고 밝다',TB+.5,TS-.05,2.7,.18,W5Y,92),('좁고 흐리다',TB+.8,TS-.05,-2.7,.18,'#a9c8ff',84),('여름 밤',TS+.05,99,2.7,.18,W5Y,104),('겨울 밤',TS+.35,99,-2.7,.18,'#a9c8ff',92)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.6,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((0,-17.0,.9),(0,0,.1),56)
    else:                                                 # 예고 : 별과 별 사이
        u=t-s0(6)+.3; w5_space(.8,9); star((3.1,0,2.3),.95,2.6,t,0,1.0,1.1); w5_sunball((-3.1,-.3,.6),.75,t*.4); TQ=CW5('*텅*'); k=ease(t,CW5('다음')+.45,CW5('다음')+.95); m=M('#a9c4ff',.5,0,.8); a=np.array((-3.1,-.5,.6)); b=np.array((3.1,-.5,2.3)); d=(b-a)/np.linalg.norm(b-a); c=(a+b)/2
        if k>.05: L_=1.75*k; arrow(tuple(c-d*.05),tuple(c-d*L_),m,.07); arrow(tuple(c+d*.05),tuple(c+d*L_),m,.07)
        for nm,T,x,z,c_,s_ in(('별',s0(6)+.1,3.1,3.95,'#ffffff',92),('별',s0(6)+.1,-3.1,2.0,'#ffffff',92),('?',TQ+.2,0,3.3,W5Y,230)):
            k_=pop(t,T)
            if k_: tag(nm,(x,-2.4,z),s_,c_,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/3),-17.0,1.2),(0,0,.1),56)
SC['star5']=dict(f=star5)
# <<< star5
# >>> crust9
# ================= 지권 9 흔들리는 땅의 지도 : 오래된 지도 방의 지구본 (실제 기록). PARKTICLE 은 판 경계의 진원 =================
# 자료 : 지진 USGS(2007~2016년, 규모 5.5 이상), 화산 스미스소니언 GVP, 판 경계 P. Bird(2003), 해안선 Natural Earth
C9Y='#ffd60a'; C9R='#ff5a36'
def CC9(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
_c9=None
def c9_geo():
    global _c9
    if _c9 is None: g=json.load(open(ROOT+'crust9/geo.json')); _c9=dict(q=np.array(g['q']),v=np.array(g['v']),b=[np.array(x) for x in g['b']])
    return _c9
def c9_pos(ll,c,R,lon,lat,k=1.0):                          # 경도·위도 → 화면 속 자리. (lon,lat) 이 앞을 본다
    ll=np.atleast_2d(np.asarray(ll,float)); a=np.radians(ll[:,0]-lon); b=np.radians(ll[:,1]); x=np.cos(b)*np.sin(a); y=-np.cos(b)*np.cos(a); z=np.sin(b); f=math.radians(lat); return np.c_[x,y*math.cos(f)-z*math.sin(f)*1.0,y*math.sin(f)+z*math.cos(f)]*R*k+np.array(c)
def c9_mat():
    k=('c9earth',)
    if k in _m: return _m[k]
    m,n,b,A,L=nodes('c9earth'); i=A('ShaderNodeTexImage'); i.image=bpy.data.images.load(ROOT+'crust9/earth.jpg',check_existing=True); i.interpolation='Cubic'; L(i.outputs[0],b.inputs['Base Color']); L(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.42; b.inputs['Roughness'].default_value=.95; _m[k]=m; return m
def c9_globe(c,R,lon,lat,rng=180):                         # 지구본 (실제 해안선)
    nx,ny=(145,73) if rng>=180 else (97,97); lo=np.linspace(lon-min(rng,105),lon+min(rng,105),nx); la=np.linspace(max(-90,lat-rng),min(90,lat+rng),ny); X,Y=np.meshgrid(lo,la); V=c9_pos(np.c_[X.ravel(),Y.ravel()],c,R,lon,lat); i=np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1].ravel(); F=np.c_[i,i+1,i+nx+1,i+nx]
    me=bpy.data.meshes.new('gb'); me.from_pydata(V.tolist(),[],F.tolist()); me.shade_smooth(); u=me.uv_layers.new(); idx=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',idx); uv=np.c_[(X.ravel()+180)/360,(Y.ravel()+90)/180][idx]; u.data.foreach_set('uv',uv.astype(np.float32).ravel()); return ob('gb',me,m=c9_mat())
def c9_dots(ll,r,c,R,lon,lat,m,tri=0):
    if len(ll)==0: return
    P=c9_pos(ll,c,R,lon,lat,1.008); ok=P[:,1]<c[1]-R*.16; r=np.broadcast_to(r,(len(P),))[ok]; P=P[ok]
    if not tri: w5_pts(P,r,m,'q'); return
    if len(P)==0: return
    V=(P[:,None,:]+np.array([(-1,-.3,-.75),(1,-.3,-.75),(0,-.3,1.1)])[None]*r[:,None,None]).reshape(-1,3); me=bpy.data.meshes.new('vt'); me.from_pydata(V.tolist(),[],np.arange(len(V)).reshape(-1,3).tolist()); ob('vt',me,m=m).visible_shadow=False
def c9_lines(c,R,lon,lat,r,m,k=1.0):                       # 판의 경계. k : 왼쪽부터 드러난다
    for b in c9_geo()['b']:
        x=b[:,0].copy(); x=np.rad2deg(np.unwrap(np.deg2rad(x))); P=[]
        for i in range(len(x)-1): n=max(1,int(math.hypot(x[i+1]-x[i],b[i+1,1]-b[i,1])/3)); P+=[(lerp(x[i],x[i+1],j/n),lerp(b[i,1],b[i+1,1],j/n)) for j in range(n)]
        P=c9_pos(P+[(x[-1],b[-1,1])],c,R,lon,lat,1.006); run=[]
        for p in P:
            if p[1]<c[1]-R*.05 and p[0]<c[0]-R+2*R*k: run.append(tuple(p))
            else:
                if len(run)>1: curve(run,r,m)
                run=[]
        if len(run)>1: curve(run,r,m)
def c9_shelf(t,dim=1.0):                                   # 오래된 지도 방 : 책장, 등불
    nolink((.045,.028,.018)); wd_=T_('c9w','#3a2115','#6a4128',1.4,.35,.6,0,.10,8,None,(1,1,.12)); quad([(-30,8,-34),(30,8,-34),(30,8,16),(-30,8,16)],M('#2a1710',.9)); rg=random.Random(4); cs=('#7a2f2a','#2f5a52','#8a6a34','#33476b','#5a3550','#9a7a4a','#40603a')
    for z in(-15.1,-11.8,-8.5,-5.2,-1.9,1.4,4.7,8.0,11.3): box((22,1.6,.22),(0,7,z),wd_,.03)
    for x in(-10.2,-3.4,3.4,10.2): box((.28,1.7,34),(x,6.9,-3),wd_,.03)
    for z in(-15.0,-11.7,-8.4,-5.1,-1.8,1.5,4.8,8.1):
        x=-10
        while x<10:
            w=rg.uniform(.22,.52); h=rg.uniform(1.9,2.8)
            if rg.random()<.90 and min(abs(x-a) for a in(-10.2,-3.4,3.4,10.2))>.5: box((w*.92,1.1,h),(x,6.9,z+h/2+.1),M(cs[rg.randrange(7)],.7),.03)
            x+=w
    area((-6,-9,8),5,480*dim,(1,.90,.76),(0,0,0)); area((7,-6,5),4,260*dim,(1,.70,.42),(0,0,0)); area((0,4,9),5,240*dim,(1,.72,.42),(0,7,0))
def c9_stand(c,R,zf):                                      # 놋쇠 받침
    br=M('#c08a3a',.28,.9); wd_=T_('c9t','#4a2a18','#7c4d2c',1.3,.3,.55,0,.08,8,None,(.2,1,1)); th=np.linspace(0,2*math.pi,97)[:-1]; curve([(c[0]+(R+.30)*math.cos(a),c[1]+.1,c[2]+(R+.30)*math.sin(a)) for a in th],.085,br,True)
    z0=c[2]-R-.35; 
    if zf<z0: ob('st',lathe([(.001,0),(1.35,0),(1.38,.10),(.9,.20),(.30,.36),(.20,max(.5,z0-zf)),(.001,max(.5,z0-zf))],br,64),(c[0],c[1]+.1,zf))
    box((44,8,.5),(0,2.0,zf-.25),wd_,.08); box((44,.3,14),(0,-2.05,zf-7.4),T_('c9u','#2e1a10','#4c2e1c',1,.5,.7,0,.1,6,None,(1.6,1,.25)),.05)
def c9_ring(p,r,u,c='#ffb080'):                            # 퍼져 나가는 흔들림
    if 0<u<1: curve([(p[0]+r*(.2+.8*u)*math.cos(a),p[1]-.25,p[2]+r*(.2+.8*u)*math.sin(a)) for a in np.linspace(0,6.2832,49)[:-1]],.045*(1-u)+.004,M(c,.5,0,1.6),True)
def c9_qk(f,c,R,lon,lat,r,t,t0,t1):                        # 일어난 순서대로 f 만큼. 방금 찍힌 것은 크게
    q=c9_geo()['q']; n=int(len(q)*max(0,min(1,f))); m=M((1,.13,.035),.5,0,1.5)
    if n<=0: return n
    a=np.arange(n)/len(q); T=t0+(t1-t0)*a; s=1+1.6*np.clip(1-(t-T)/.16,0,1); hot=(t-T)<.16; c9_dots(q[:n][~hot],r,c,R,lon,lat,m); c9_dots(q[:n][hot],(r*s)[hot],c,R,lon,lat,M((1,.62,.20),.5,0,3)); return n
def crust9(t):
    if t<s0(2)-.2:                                        # 지구본에 지진을 콕콕
        T1=.84; zf=-3.55; c=(0,0,.95); R=3.55; lon=lerp(148,182,sm(t/5.6)); lat=14; c9_shelf(t); c9_stand(c,R,zf); c9_globe(c,R,lon,lat); TB=CC9('*띠*가'); n=c9_qk((t-.95)/(TB+.15-.95),c,R,lon,lat,.034,t,.95,TB+.15); tp=c9_pos((143,38),c,R,lon,lat,1.06)[0]; q=opening(t,(-2.35,-6,2.72),.0128,(tp[0],tp[1]-.1,tp[2]),T1,.28)
        if q: jball(q[0],q[1],q[2],0)
        else:
            f=t-T1; jball((tp[0]+.03*math.sin(t*50)*math.exp(-(f%1.1)*4),tp[1]-.1,tp[2]),.28,0,0)
            for i in range(2): c9_ring(tp,1.15,((f-i*.28)%1.1)/.8 if f>i*.28 else -1)
        puff((tp[0],tp[1]-.5,tp[2]),.5,(t-T1)/.5)
        if t>.95: tag('{:,}번'.format(n),(3.3,-2.8,zf+1.05),100,'#ff9a78',ease(t,.95,1.2)); tag('규모 5.5 이상',(-3.55,-2.8,zf+1.05),62,'#ffffff',ease(t,.95,1.2))
        for nm,T,T_e,c_,s_ in(('띠 모양!',TB+.2,s0(1)-.02,C9Y,140),('왜 거기만?',s0(1)+.35,99,'#ffffff',140)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(.75,-3.8,.95),s_,c_,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.3+.6*sm(t/5.8),-17.0,1.5),(0,0,.1),56)
    elif t<s0(4)-.2:                                      # 화산 겹치기 → 판의 경계 드러내기
        c9_shelf(t,.55); zf=-3.9; c=(0,0,.72); R=4.0; TO=CC9('지진이 자주'); TB=CC9('이 띠를'); TL=CC9('지구의 겉은'); TP=CC9('이 조각이'); TM_=CC9('1년에'); lon=lerp(172,186,sm((t-s0(2))/5.5))+lerp(0,-36,ease(t,TL-.4,TL+1.2)); lat=6; c9_stand(c,R,-3.9) if False else curve([(c[0]+(R+.28)*math.cos(a),c[1]+.1,c[2]+(R+.28)*math.sin(a)) for a in np.linspace(0,6.2832,97)[:-1]],.085,M('#c08a3a',.28,.9),True); c9_globe(c,R,lon,lat); g=c9_geo(); fd=ease(t,TP-.1,TP+.4); c9_dots(g['q'],.032*(1-.35*fd),c,R,lon,lat,M((1,.13,.035),.5,0,1.5))
        nv=int(len(g['v'])*ease(t,s0(2)+.15,TO-.1)); o=np.random.default_rng(1).permutation(len(g['v'])); c9_dots(g['v'][o[:nv]],.085*(1-.45*fd),c,R,lon,lat,M((1,.74,.06),.5,0,1.7),1); kl=ease(t,TL+.15,TL+1.5)
        if kl>.01: c9_lines(c,R,lon,lat,.055,M((.30,.85,1),.4,0,1.8),kl)
        jp=c9_pos((143,38),c,R,lon,lat,1.06)[0]; jball(tuple(jp+np.array([0,-.15,0])),.26,0,0); c9_ring(jp,1.0,((t-s0(2))%1.3)/.8)
        PL=(((171,6),(-1,.45)),((131,-27),(.35,1)),((112,44),(1,-.25)))
        for i,(ll,d) in enumerate(PL):
            p=c9_pos(ll,c,R,lon,lat,1.03)[0]; k_=pop(t,TP+.1+.14*i)
            if k_: tag('판',(p[0],-4.6,p[2]*.98+.02),112 if i==0 else 88,'#ffffff',min(1,k_),max(.05,k_))
            v=ease(t,TM_+.05+.1*i,TM_+.6+.1*i)
            if v>.03: n=math.hypot(*d); h=.75+.10*math.sin(t*3); a0=np.array([p[0]+d[0]/n*.50,-4.9,p[2]+d[1]/n*.62]); a1=a0+np.array([d[0]/n,0,d[1]/n])*h*v*(1.3 if i==0 else .9); arrow(tuple(a0),tuple(a1),M('#7fe3ff',.4,0,1.3),.075)
        if s0(2)+.3<t<TL-.25: quad([(2.25,-2.6,4.92),(2.8,-2.6,4.92),(2.525,-2.6,5.42),(2.52,-2.6,5.42)],M((1,.74,.06),.5,0,1.7))
        for nm,T,T_e,x,z,c_,s_ in(('● 지진',s0(2)-.1,TL-.3,-3.3,5.25,'#ff8a6a',88),('화산',s0(2)+.3,TL-.3,3.75,5.25,C9Y,88),('거의 겹친다!',TO+.75,TB-.05,0,-2.55,'#ffffff',120),('지진대 · 화산대',TB+.25,TL-.3,0,-2.55,C9Y,120),('판의 경계',TL+1.1,TM_-.05,0,-2.75,'#8fe6ff',112),('1년에 몇 cm',TM_+.15,99,0,-2.75,C9Y,120)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.8,z),s_,c_,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.2+.4*sm((t-s0(2))/12),-17.0,.9),(0,0,.1),56)
    elif t<s0(5)-.25:                                     # 두 판이 만나는 경계를 잘라 본 모습
        u=t-s0(4)+.2; TE=CC9('*지진*과'); TS=CC9('그래서 판과')
        nolink((.20,.28,.38))
        def f(A,L): r=ramp(A,L,zfac(A,L,-2,15),((0,(1.0,.62,.34)),(.30,(.72,.42,.42)),(.65,(.20,.22,.46)),(1,(.05,.08,.26)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.85; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
        quad([(-40,24,-20),(40,24,-20),(40,24,40),(-40,24,40)],emi('c9k',f)); sh=.05*math.sin(t*55)*max(0,1-((t-TE)%1.15)/.7)*(t>TE); mv=.10*u
        mn=T_('c9m','#7a2c12','#b04a1c',.9,.8,.95,0,.3,6); slab([(-12,-34),(12,-34),(12,-.6),(-12,-.6)],3.2,.4,mn,.02); oc=T_('c9o','#2f3a46','#55636f',1.6,.7,.9,0,.45,8,None,(1,1,3)); ct=T_('c9c','#6e5138','#a5805a',1.5,.75,.95,0,.45,8,None,(.6,1,3))
        top=[(-9+18*i/40,0) for i in range(41)]; ZO=lambda x:.35 if x<-1.2 else .35-.62*(x+1.2)-.05*(x+1.2)**2; th=1.65
        xs=np.linspace(-9,4.6,60); A_=[(x,ZO(x)+0) for x in xs]; B_=[]
        for x in xs[::-1]: d=-.62-.10*(x+1.2) if x>-1.2 else 0; n=math.hypot(1,d); B_.append((x+th*d/n*-1*-1,ZO(x)-th/n))
        slab([(x+sh*.3,z) for x,z in A_+B_],1.0,3.2,oc,.05)
        gz=lambda x:.95+.35*sm((x+.6)/2.2)+1.9*math.exp(-((x-2.5)/.72)**2)*(1-.14*math.exp(-((x-2.5)/.22)**2)); xl=np.linspace(-.95,9,90); slab([(x+sh,gz(x)) for x in xl]+[(9,-1.5),(3.6,-1.55)]+[(x+sh,ZO(x)+.10) for x in np.linspace(2.6,-.95,14)],1.0,3.4,ct,.05); curve([(x+sh,-.80,gz(x)+.05) for x in xl if x<1.35 or x>3.65],.10,M('#6f9a45',.8))
        sea=clear((.45,.78,.95),.3,.55,(.10,.42,.72)); box((9.0,3.0,.95),(-5.0,1.0,.90),sea,.01)
        # 마그마 길과 화산 활동
        lv=M((1,.24,.02),.4,0,2.6); curve([(2.5+sh+.10*math.sin(z*3),-.95,z) for z in np.linspace(-1.35,3.02,22)],.12,lv); ball((2.5+sh,-.85,-1.35),.46,lv,(1.5,.4,.75)); k=ease(t,TE+.35,TE+.9); rg=random.Random(5)
        if k>.02:
            plight((2.5,-1.5,3.7),120*k,(1,.45,.12))
            for i in range(26): v=((t-TE)*.55+i/26)%1; a=rg.uniform(-1,1); ball((2.5+a*1.3*v,-.6+rg.uniform(-.4,.4),3.05+2.9*v*k*(1-.35*abs(a))-1.2*v*v),.085*(1-.5*v),lv)
            for i in range(11): v=((t*.22)+i/11)%1; ball((2.5+.55*v+rg.uniform(-.35,.35)*(.4+v),.9,3.2+2.0*v*k),(.24+.55*v)*k,M('#6a5a58',.95))
        for sx,vv in((-1,1),(1,1)):
            k_=ease(t,TS+.35,TS+.85)
            if k_>.03: (arrow((-3.5+mv,-1.4,-.50),(-3.5+mv+2.0*k_,-1.4,-.50),M('#7fe3ff',.4,0,1.2),.13) if sx<0 else arrow((4.95-mv*.4,-1.4,.42),(4.95-mv*.4-1.35*k_,-1.4,.42),M('#ffd9a0',.4,0,1.1),.13))
        p=(.55,-1.5,ZO(.55)-.02); g_=1+.12*math.sin(t*9); jball((p[0]+sh,p[1],p[2]),.36*g_,0,0); plight((p[0],-2.6,p[2]),30,(1,.4,.1))
        if t>TE-.1:
            for i in range(3): c9_ring((p[0],p[1]+.1,p[2]),2.5,(((t-TE)/1.15+i/3)%1))
        for x,z_ in((4.6,0),(5.35,0)): box((.5,.5,.45),(x+sh,-.2,gz(x)+.28),M('#f2e6d2',.7),.02); o=box((.62,.62,.10),(x+sh,-.2,gz(x)+.56),M('#b8452e',.6),.02)
        for nm,T,x,z,c_,s_ in(('판',s0(4)+.1,-4.2,-.45,'#ffffff',120),('판',s0(4)+.2,4.2,-.75,'#ffffff',120),('경계',CC9('그래서 판과')+1.15,-.55,2.35,'#8fe6ff',124),('지진',TE+.05,.5,-2.35,'#ff8a6a',124),('화산 활동',TE+.55,2.0,5.0,C9Y,124)):
            k_=pop(t,T)
            if k_: tag(nm,(x,-2.6,z),s_,c_,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/4.5),-17.0,1.6),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 같은 크기의 동그라미로 일본과 우리나라 비교
        u=t-s0(5)+.25; nolink((.05,.09,.16)); TK=CC9('*우리나라*'); TR=CC9('훨씬'); c=(0,21.0,.7); R=22.0; lon=lerp(133.9,133.1,sm(u/6)); lat=36.0; area((-6,-12,9),7,900,(1,.96,.90),(0,0,1)); area((7,-9,3),6,420,(.7,.82,1),(0,0,0)); c9_globe(c,R,lon,lat,48)
        g=c9_geo(); c9_dots(g['q'],.050,c,R,lon,lat,M((1,.13,.035),.5,0,1.5)); c9_lines(c,R,lon,lat,.065,M((.30,.85,1),.4,0,1.8),ease(t,s0(5)+.1,s0(5)+1.1))
        def rim(ll,col,k):                                # 둘레 300 km
            if k<.03: return
            d=300/6371; la,lo=math.radians(ll[1]),math.radians(ll[0]); P=[]
            for a in np.linspace(0,2*math.pi,73)[:-1]: b=math.asin(math.sin(la)*math.cos(d*k)+math.cos(la)*math.sin(d*k)*math.cos(a)); P.append((math.degrees(lo+math.atan2(math.sin(a)*math.sin(d*k)*math.cos(la),math.cos(d*k)-math.sin(la)*math.sin(b))),math.degrees(b)))
            curve([tuple(p) for p in c9_pos(P,c,R,lon,lat,1.014)],.075,M(col,.4,0,1.5),True)
        J=(139,36.5); K=(127.8,36.3); rim(J,'#ffffff',ease(t,s0(5)+.5,s0(5)+.9)); rim(K,'#ffffff',ease(t,TK-.05,TK+.35)); j_=c9_pos((143,38),c,R,lon,lat,1.0)[0]; f_=t-s0(5); pj=(j_[0],j_[1]-.45,j_[2]+.05); jball(pj,.30,0,0); c9_ring(pj,1.2,(f_%1.2)/.8)
        pj_=c9_pos(J,c,R,lon,lat)[0]; pk=c9_pos(K,c,R,lon,lat)[0]; nj=int(171*ease(t,s0(5)+.8,s0(5)+1.9))
        for nm,T,x,z,c_,s_ in(('일본',s0(5)+.55,pj_[0]+.25,pj_[2]+1.6,'#ffffff',100),('우리나라',TK,pk[0]-.05,pk[2]+1.6,'#ffffff',100),('%d번'%nj,s0(5)+.8,pj_[0]+.2,pj_[2]-1.75,'#ff8a6a',132),('0번',TR+.05,pk[0],pk[2]-1.75,'#8fe6ff',132),('둘레 300 km, 2007~2016년',s0(5)+.3,0,5.1,'#ffffff',78),('규모 5.5 이상인 지진',s0(5)+.3,0,4.45,'#ffb59c',72)):
            k_=pop(t,T)
            if k_: tag(nm,(x,-2.6,z),s_,c_,min(1,k_),max(.05,k_) if '번' not in nm or nj in(0,171) else 1)
        cam((0,-17.0,1.0),(0,0,.1),56)
    else:                                                 # 예고 : 바위에 남은 이야기
        u=t-s0(6)+.3; nolink((.30,.44,.60)); zf=-3.0
        def f(A,L): r=ramp(A,L,zfac(A,L,-4,16),((0,(.72,.88,.98)),(.5,(.34,.62,.94)),(1,(.10,.34,.78)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.85; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
        quad([(-40,24,-20),(40,24,-20),(40,24,40),(-40,24,40)],emi('c9d',f)); area((-6,-9,8),5,560,(1,.95,.86),(0,0,1)); area((7,-7,4),5,240,(.72,.84,1),(0,0,0)); TQ=CC9('*어떤'); LY=((-3.3,-1.75,'#8c6a4a','#b08a62'),(-1.75,-.55,'#5c5a58','#7d7a76'),(-.55,1.15,'#c9a878','#e4c898'),(1.15,2.2,'#7a4632','#a2654a'),(2.2,3.9,'#b7a58c','#d8c8ae')); w=lambda x,i:.22*math.sin(x*.55+i*.5)+.07*math.sin(x*1.9+i*2)
        for i,(a,b,c1,c2) in enumerate(LY): X=np.linspace(-7.5,7.5,50); slab([(x,a+w(x,i)*(i>0)) for x in X]+[(x,b+w(x,i+1)) for x in X[::-1]],1.6-.12*(i%2),2.2,T_('c9l%d'%i,c1,c2,1.8,.8,.95,0,.5,9,None,(.5,1,2.5)),.05)
        box((44,5,16),(0,-1.5,zf-8.3),T_('c9gr','#4c6b2c','#7c9a48',2.2,.85,.95,0,.4,8),.05); am=M('#6e5236',.55); sp=[]
        for i in range(90): a=i*.21; r=.07*math.exp(.128*a); sp.append((-1.9+r*math.cos(a),.36,.35+r*math.sin(a)))
        for i in range(8,90,2): ball(sp[i],.045+.15*math.hypot(sp[i][0]+1.9,sp[i][2]-.35),am)
        fn=M('#3b2c20',.7); cx,cz=2.5,-1.15; curve([(cx-1.4+.28*i,.28,cz+.10*math.sin(i*.5)) for i in range(11)],.05,fn)
        for i in range(10):
            for sg in(-1,1): x=cx-1.35+.28*i; h=.48*(1-.07*i); curve([(x,.28,cz+.10*math.sin(i*.5)),(x+.24,.26,cz+sg*h)],.055,fn)
        jball((3.6,-2.2,zf+.10),.40,0,0); k_=pop(t,TQ+.15)
        if k_: tag('?',(0,-2.6,3.1),230,C9Y,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/3),-17.0,1.2),(0,0,.1),56)
SC['crust9']=dict(f=crust9)
# <<< crust9
# >>> elem6
# ================= 물질의 구성 6 닮은 원소 찾기 : 과학 실험 쇼 무대. PARKTICLE 은 나트륨 원자 =================
N6Y='#ffd60a'
def CN6(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def n6_stage(t,zf=-3.3,k=1.0,c=('#5a1f7a','#3b1258')):      # 커튼이 드리운 실험 무대
    nolink((.045,.025,.075)); cu=mat('n6cu',hx(c[0]),.75); xs=np.linspace(-16,16,260); ys=np.linspace(-14,18,4); V=[(x,7+.55*math.sin(x*2.6)+.16*math.sin(x*6.1),z) for z in ys for x in xs]; n=len(xs); me=bpy.data.meshes.new('cu'); me.from_pydata(V,[],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(3) for i in range(n-1)]); me.shade_smooth(); ob('cu',me,m=cu)
    for i in range(13): x=-9+1.5*i; ball((x,5.6,9.0+.0*i),.20,M((1,.80,.42),.4,0,3.5))
    box((44,7,.5),(0,1.4,zf-.25),T_('n6t','#3a3f52','#565d75',1.2,.25,.45,.1,.04),.06); box((44,.3,16),(0,-2.1,zf-8.4),T_('n6u','#1d2030','#2c3046',1.2,.5,.7,0,.05),.05)
    area((-6,-9,8),5,520*k,(1,.93,.84),(0,0,-1)); area((7,-6,6),4,380*k,(.66,.60,1),(0,0,-1)); area((0,2,11),4,520*k,(1,.62,.95),(0,6.5,1)); 
def n6_lump(p,r,rot=0,c='#c9ced6',seed=1,flat=.72):        # 금속 조각
    rg=np.random.default_rng(seed); nn,mm=20,12; V=[];F=[]; ph=rg.uniform(0,6.28,6)
    for j in range(mm+1):
        b=-math.pi/2+math.pi*j/mm
        for i in range(nn):
            a=2*math.pi*i/nn; d=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); q=1/max(abs(d[0]),abs(d[1])*1.0,abs(d[2])*1.15); q=min(q,1.28)*(1+.05*math.sin(3*a+ph[0])+.05*math.sin(2*b*2+ph[1]+a)); V.append(tuple(d*q*r*np.array([1,.9,flat])))
    F=[(j*nn+i,j*nn+(i+1)%nn,(j+1)*nn+(i+1)%nn,(j+1)*nn+i) for j in range(mm) for i in range(nn)]; me=bpy.data.meshes.new('lp'); me.from_pydata(V,[],F); me.shade_smooth(); o=ob('lp',me,p,T_('n6m'+c,c,'#eef1f5',3,.30,.5,.45,.25)); o.rotation_euler=(0,rot,.3); return o
def n6_h2(p,r,a=0):                                        # 수소 분자
    m=M('#f4f7ff',.3,0,.25); d=np.array([math.cos(a),0,math.sin(a)])*r*.62; ball(tuple(np.array(p)-d),r,m); ball(tuple(np.array(p)+d),r,m)
def n6_bub(p,r,a=0,h=1):                                   # 수소 기체가 든 방울
    if r<.03: return
    curve([(p[0]+r*math.cos(b),p[1],p[2]+r*math.sin(b)) for b in np.linspace(0,6.2832,33)[:-1]],.022+.02*r,M((.80,.97,1),.2,0,1.0),True); ball((p[0]-r*.45,p[1]-.02,p[2]+r*.5),r*.13,M((1,1,1),.2,0,1.6))
    if h: n6_h2((p[0],p[1]+.02,p[2]),r*.34,a)
def n6_beaker(x,y,z,r,h,lv,t,c=(.20,.62,.80),wob=0):         # 비커와 물
    gl=M((.80,.95,1),.1,0,.55); cs=M(c,.25,0,.35)
    for zz,rr in((z+.03,r),(z+h,r*1.05)): curve([(x+rr*math.cos(a),y+rr*.55*math.sin(a),zz) for a in np.linspace(0,6.2832,65)[:-1]],.045,gl,True)
    for s_ in(-1,1): curve([(x+s_*r,y,z+.03),(x+s_*r,y,z+h-.15),(x+s_*r*1.05,y,z+h)],.045,gl)
    k=('n6w',c)
    def f(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=.75; mx=A('ShaderNodeMixShader'); mx.inputs[0].default_value=.62; L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    xs=np.linspace(x-r*.97,x+r*.97,30); top=[z+lv+.03*math.sin(a*6+t*6)*(1+wob) for a in xs]; me=bpy.data.meshes.new('wt'); n=len(xs); me.from_pydata([(a,y+.05,z+.05) for a in xs]+[(a,y+.05,b) for a,b in zip(xs,top)],[],[(i,i+1,n+i+1,n+i) for i in range(n-1)]); ob('wt',me,m=emi(k,f)).visible_shadow=False; curve([(a,y-.02,b) for a,b in zip(xs,top)],.03,M((.85,1,1),.3,0,1.0))
def elem6(t):
    zf=-3.3; wy=-.35
    if t<s0(2)-.2:                                        # 퐁당, 펑!
        T1=.72; TD=CN6('물에 퐁당')+.10; TB=CN6('*펑!*')+.02; b=t-TB; n6_stage(t,zf,1.0 if b<0 else 1+.6*math.exp(-b*5)); x0,x1=-3.5,3.5; zs=zf+2.5
        d1_tank(t,x0,x1,zf+.10,zs,dh=(lambda x:0*x) if t<TD+.35 else (lambda x:(.10+.30*math.exp(-max(0,b)*3)*(b>0))*np.sin(x*3-t*13)*np.exp(-np.abs(x)*.35))); em=M('#e7f3f6',.3,0,.5)
        for x in(x0,x1): cyl((x,-2.2,zf),(x,-2.2,zf+4.0),.07,em)
        cyl((x0,-2.2,zf+4.0),(x1,-2.2,zf+4.0),.07,em); cyl((x0,-2.2,zf+.05),(x1,-2.2,zf+.05),.07,em)
        u=max(0,min(1,(t-TD)/.38)); zl=lerp(3.0,zs+.02,u*u); xl=.0; hold=t<TD
        if b<0:
            if t>.12: n6_lump((xl,-1.0,zl),.62*min(1,(t-.12)/.25),.2*u+.05*math.sin(t*7)*(u>=1),seed=3)
            if hold or u<.3: tx=1.4*min(1,u*3.3); [curve([(xl+s_*(.60+tx*.3),-1.0,zl+.05+tx),(xl+s_*.72,-1.0,zl+.9+tx),(xl+s_*.16+1.4,-1.0,zl+3.2+tx),(xl+2.6,-1.0,zl+5.2+tx)],.065,M('#aeb8c4',.25,.85)) for s_ in(-1,1)]
        tp=(xl+.05,-1.75,zl+.02); q=opening(t,(-2.35,-6,2.72),.0128,tp,T1,.30)
        if q: jball(q[0],q[1],q[2],0)
        elif b<0: jball(tp,.30,u*2,0)
        else: f=min(b,1.1); pz=zs+.4+7.2*f-6.6*f*f if b<1.1 else zs+.05; pz=max(pz,zs+.10+.05*math.sin(t*4)); jball((xl+1.7*min(1,b/1.1),-2.0,pz),.34,b*5*max(0,1-b/2),0)
        puff((tp[0],tp[1]-.4,tp[2]),.5,(t-T1)/.5)
        if TD+.38<t<TB+.1:
            for i in range(10): v=((t-TD)*3+i*.31)%1; ball((xl+.9*math.sin(i*2.4),-1.6,zs-.05+.3*v),.07*(1-v),M((.9,1,1),.2,0,.8))
        if 0<=b<2.6:
            e=math.exp(-b*3.2); rg=random.Random(7); plight((xl,-3,zs+1.5),2600*math.exp(-b*9)+120*e,(1,.72,.30))
            if b<.45: r=.5+5.0*b; halo((xl,-2.6,zs+1.0),r*1.5,(1,.72,.25),2.6*(1-b/.45),'n6h'); [curve([(xl+(r*.45)*math.cos(a),-2.3,zs+.9+(r*.45)*math.sin(a)),(xl+(r*(1.0+.35*(i%2)))*math.cos(a),-2.3,zs+.9+(r*(1.0+.35*(i%2)))*math.sin(a))],.09*(1-b/.45)+.005,M((1,.88,.35),.4,0,3)) for i,a in enumerate(np.linspace(0,math.pi*2,17)[:-1])]
            for i in range(46):                           # 튀는 물과 불꽃
                a=rg.uniform(.25,math.pi-.25); v=rg.uniform(3.5,9.5); x=xl+v*math.cos(a)*b*.75; z=zs+v*math.sin(a)*b-6.5*b*b
                if z>zs-.1: ball((x,-1.6+rg.uniform(-.5,.5),z),rg.uniform(.05,.13)*(1-.3*b),M((1,.78,.22),.4,0,2.6) if i%3==0 and b<.9 else M((.62,.92,1),.15,0,.6))
            for i in range(14): a=rg.uniform(0,6.28); r=rg.uniform(.2,1.2); g=min(1,b*2.2); ball((xl+r*math.cos(a)*(.5+g),.2+rg.uniform(-.4,.4),zs+.5+1.5*g+.55*b+r*abs(math.sin(a))),(.28+.42*g)*max(0,1-b/2.4),M('#cfc8da',.95,0,.06))
        k_=pop(t,TB,.22)
        if k_ and b<.72: tag('펑!',(0,-3.6,zf+5.7),250,N6Y,min(1,k_)*(1-ease(b,.56,.72)),max(.05,k_)*(1+.10*math.exp(-b*6)))
        if TD+.3<t<TB: tag('나트륨',(0,-2.6,zs+1.35),104,'#ffffff',ease(t,TD+.3,TD+.45)*(1-ease(t,TB-.1,TB)))
        k_=pop(t,s0(1)+.35)
        if k_: tag('금속인데?',(0,-3.6,zf+5.7),140,'#ffffff',min(1,k_),max(.05,k_))
        sk=.10*math.exp(-b*5) if b>0 else 0; cam((-.25+.5*sm(t/4)+sk*math.sin(t*70),-17.0,1.5+sk*math.cos(t*61)),(0,0,0),56)
    elif t<s0(3)-.2:                                      # 나트륨 조각과 수소 기체
        u=t-s0(2)+.2; n6_stage(t,-4.2,.45); TR=CN6('*활발하게'); TH=CN6('*수소 기체*'); z0,zs=-3.15,2.6; d1_tank(t,-5.6,5.6,z0,zs,dh=lambda x:.07*np.sin(x*4-t*11)*np.exp(-np.abs(x)*.3)*(t>TR-.2)); c=np.array([0,-1.4,zs-.55]); g=M('#c9cfd8',.32,.30); bob=.07*math.sin(t*3.2)
        for j,(dx,dz) in enumerate([(a*.86+(.43 if b%2 else 0),b*.74) for b in range(-2,2) for a in(-2,-1,0,1)]+[(2*.86,-.74*2)]):
            p=c+np.array([dx,0,dz*-1-.38+bob])
            if j==9: jball((p[0],p[1]-.35,p[2]),.50,0,0); ps=p
            else: ball(tuple(p+np.array([.02*math.sin(t*9+j),.1,.02*math.cos(t*8+j)])),.46,g)
        kr=ease(t,TR-.25,TR+.3); rg=random.Random(4)
        for i in range(26):
            f=(t-TR+.25)*.62-i*.07
            if f<0: continue
            v=f%1; a=rg.uniform(-2.3,2.3); z=lerp(zs-2.9-rg.uniform(0,.5),zs+.05,min(1,v*1.6)); up=max(0,v-.62)/.38; n6_bub((a+.25*math.sin(v*7+i)+a*.35*up,-2.35-.01*i,z+1.9*up),(.17+.15*rg.random())*min(1,v*6)*(1-.0*up)*(1-ease(v,.92,1)),i+t,i%2==0)
        for nm,T,T_e,x,z,c_,s_ in(('나트륨 조각',s0(2)+.15,TH-.05,0,5.0,'#ffffff',108),('수소 기체',TH+.05,99,0,5.0,N6Y,140)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.8,z),s_,c_,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        k_=pop(t,s0(2)+.5)
        if k_: tag('물',(-4.3,-2.8,-2.2),100,'#bff0ff',min(1,k_),max(.05,k_))
        cam((-.2+.4*sm(u/4),-17.0,1.0),(0,0,.1),56)
    elif t<s0(4)-.2:                                      # 리튬, 나트륨, 칼륨 : 같은 비커, 같은 물, 같은 크기
        u=t-s0(3)+.2; n6_stage(t,zf,1.0); TL=CN6('*리튬*도'); TW=CN6('물과 반응해서/'); TH=TW+.75; XS=(-3.5,0,3.5); L_=((XS[1],s0(3)+.1),(XS[0],TL),(XS[2],TL+.42)); names={XS[0]:'리튬',XS[1]:'나트륨',XS[2]:'칼륨'}; lv=1.75
        for i,(x,T) in enumerate(L_):
            n6_beaker(x,-.4,zf+.02,1.48,2.9,lv,t); d=ease(t,TW-.15,TW+.15); z=lerp(zf+4.35,zf+lv+.08,d*d); wob=.05*math.sin(t*9+i)*(d>=1); n6_lump((x+wob,-.9,z),.42,.1+wob*2,seed=3)
            if x==0: jball((x+wob,-1.45,z),.22,0,0)
            if t>TW+.12:
                rg=random.Random(21)
                for j in range(13):
                    f=(t-TW-.12)*.75-j*.07
                    if f<0: continue
                    v=f%1; a=rg.uniform(-.85,.85); n6_bub((x+a,-1.3-.01*j,zf+lerp(lv-.75,lv+1.9,v)),(.11+.07*rg.random())*min(1,v*6)*(1-ease(v,.88,1)),j,j%2==0)
            k_=pop(t,T+.05)
            if k_: tag(names[x],(x,-2.6,zf+5.45),100,'#ffb27a' if x==0 else '#ffffff',min(1,k_),max(.05,k_))
            k_=pop(t,TH+.14*i)
            if k_: tag('수소',(x,-2.6,zf+.72),92,N6Y,min(1,k_),max(.05,k_))
        k_=pop(t,TH+.5)
        if k_: tag('셋 다 수소가 생긴다!',(0,-2.6,zf+7.6),100,N6Y,min(1,k_),max(.05,k_))
        cam((-.2+.4*sm(u/4),-17.0,1.5),(0,0,0),56)
    elif t<s0(5)-.25:                                     # 주기율표
        u=t-s0(4)+.2; nolink((.030,.040,.085)); area((-5,-9,8),6,520,(1,.96,.92),(0,0,1)); area((6,-7,4),5,260,(.66,.76,1),(0,0,0)); TC=CN6('셋이 *같은'); TS=CN6('같은 세로줄 원소'); z_=ease(t,TC-.45,TC+.25); s=lerp(.575,1.62,z_); ox=lerp(-8.5*.575,-3.15,z_); oz=lerp(2.9,4.35,z_)
        def f(A,L): r=ramp(A,L,zfac(A,L,-14,14),((0,(.008,.012,.040)),(.55,(.020,.040,.12)),(1,(.010,.014,.05)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); return e.outputs[0]
        quad([(-40,9,-30),(40,9,-30),(40,9,30),(-40,9,30)],emi('n6b',f)); hi=ease(t,TC+.25,TC+.7); CL=lambda g:'#d8883a' if g==1 else '#c9a441' if g==2 else '#4c6fb0' if g<13 else '#4f9a80' if g<18 else '#9a63b8'
        for p in range(1,8):
            for g in range(1,19):
                if (p==1 and g not in(1,18)) or (p in(2,3) and 2<g<13): continue
                x=ox+(g-1)*s; z=oz-(p-1)*s*1.06
                if x>7 or z<-7: continue
                me_=(g==1 and p in(2,3,4)); c_='#8a93a5' if (g,p)==(1,1) else CL(g); y=-.45*hi if me_ else .35*z_*(0 if g==1 else 1); dm=M(c_,.45,0,.9 if me_ and hi>.5 else .10) if not(z_>.5 and g>1) else M(c_,.6); box((s*.92,.30,s*.98),(x,y,z),dm,.05*s)
        for nm,p in(('H',1),('Li',2),('Na',3),('K',4)):
            z=oz-(p-1)*s*1.06; tag(nm,(ox,-.9,z+.04),round(66*s),'#dfe6f2' if p==1 else '#ffffff',ease(t,s0(4)-.1,s0(4)+.2))
        if hi>.02:
            zc=oz-2*s*1.06; curve([(a,-.75,b) for a,b in rrect(ox,zc,s*1.08,s*3.26,.16)],.07,M(N6Y,.4,0,1.8),True); jball((ox+s*.95,-1.3,oz-2*s*1.06),.36*hi,0,0)
        for nm,T,p,c_ in(('리튬',TC+.45,2,'#ffffff'),('나트륨',TC+.60,3,'#ffb27a'),('칼륨',TC+.75,4,'#ffffff')):
            k_=pop(t,T)
            if k_: tag(nm,(ox+s*.95+(2.05 if p==3 else 1.45),-2.0,oz-(p-1)*s*1.06),108,c_,min(1,k_),max(.05,k_))
        k_=pop(t,TC+1.05)
        if k_: tag('수소는 예외',(ox+s*.95+1.35,-2.0,oz),76,'#b9c6da',min(1,k_),max(.05,k_))
        for nm,T,T_e,x,z,c_,s_ in(('주기율표',s0(4)+.15,TC-.3,0,4.6,'#ffffff',124),('성질이 비슷!',TS+.75,99,1.95,-2.35,N6Y,132)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.6,z),s_,c_,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.2+.4*sm(u/5),-17.0,.9),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 석유 속에 보관
        u=t-s0(5)+.25; n6_stage(t,zf,1.0,('#1f4f5a','#123540')); TA=CN6('공기와 물이'); TO=CN6('*석유 속*'); rg=random.Random(9)
        for i,(x,nm) in enumerate(((-2.45,'나트륨'),(2.45,'칼륨'))):
            n6_beaker(x,-.5,zf+.02,1.75,3.7,2.9,t*.25,(.95,.62,.16)); cyl((x,-.5,zf+3.72),(x,-.5,zf+4.30),1.55,M('#39424f',.4,.5)); cyl((x,-.5,zf+3.70),(x,-.5,zf+3.84),1.70,M('#39424f',.4,.5))
            for j,(a,b) in enumerate(((-.62,.45),(.60,.42),(.02,1.10))): n6_lump((x+a,-.75,zf+b),.50,.3*j,seed=3+j)
            if i==0: jball((x+.02,-1.45,zf+1.10),.27,0,0)
            k_=pop(t,s0(5)+.15+.2*i)
            if k_: tag(nm,(x,-2.6,zf+5.15),104,'#ffb27a' if i==0 else '#ffffff',min(1,k_),max(.05,k_))
            k_=pop(t,TO+.05+.15*i)
            if k_: tag('석유',(x,-2.6,zf+2.35),104,N6Y,min(1,k_),max(.05,k_))
        if t>TA-.1:                                       # 공기와 물방울은 병 밖에서 튕긴다
            for i in range(14):
                x=(-2.45,2.45)[i%2]; sd=(-1,1)[(i//2)%2]; v=((t-TA)*.9+i*.17)%1; d=abs(v-.5)*2; px=x+sd*(1.98+1.1*d); px=px if abs(px)<5.3 else math.copysign(5.3,px); ball((px,-1.6,zf+.7+(i*.47)%2.9+.25*d),.13,M('#9ccfff',.3,0,.7) if i%3 else M((.25,.75,1),.1,0,.5))
            k_=pop(t,TA+.15)
            if k_: tag('공기와 물이 닿지 않게',(0,-2.6,zf+7.3),96,'#bfe4ff',min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/4),-17.0,1.5),(0,0,0),56)
    else:                                                 # 예고 : 산소 원자
        u=t-s0(6)+.3; nolink((.05,.10,.20)); area((-5,-9,8),6,520,(1,.96,.92),(0,0,1)); area((6,-7,4),5,300,(.66,.80,1),(0,0,0)); TQ=CN6('*하나씩')
        def f(A,L): r=ramp(A,L,zfac(A,L,-14,14),((0,(.02,.09,.22)),(.5,(.05,.22,.42)),(1,(.02,.08,.24)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); return e.outputs[0]
        quad([(-40,9,-30),(40,9,-30),(40,9,30),(-40,9,30)],emi('n6o',f)); rd=M('#e23b3b',.3,0,.12)
        for i,(x,z) in enumerate(((-3.6,3.4),(3.4,3.0),(-3.5,-1.6),(3.7,-1.3),(-1.3,-2.1),(1.2,4.3),(-4.2,.9),(4.3,.9))): a=t*.9+i*1.7; ball((x+.35*math.cos(a),.6*(i%3-1),z+.30*math.sin(a*1.2)),.52,rd)
        jball((0,-1.0,.2+.12*math.sin(t*2)),.85,t*.6,0); k_=pop(t,s0(6)+.2)
        if k_: tag('산소 원자',(0,-2.6,-1.25),96,'#ffb9b0',min(1,k_),max(.05,k_))
        k_=pop(t,TQ+.25)
        if k_: tag('?',(0,-2.6,2.6),240,N6Y,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/3),-17.0,1.0),(0,0,.1),56)
SC['elem6']=dict(f=elem6)
# <<< elem6
# >>> work4
# ================= 운동과 에너지 4 물체에 한 일 : 아침 골목의 벽돌담 → 창고. 힘은 빨강, 이동은 파랑. PARKTICLE 은 밀려 가는 상자에 탄 공 =================
K4Y='#ffd60a'; K4F='#ff5a48'; K4B='#4fb4ff'
def CK4(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def k4_man(x,zf,s,t,hands,lean=.5,walk=0,ph=0,c='#2f7fd0',y=-.6,puffy=0): # 옆에서 본 사람 (오른쪽을 봄). hands : 두 손 자리
    sk=M('#e8b48c',.6); cl=M(c,.7); pt=M('#2b3240',.8); sh_=M('#f0ebe2',.6); hp=np.array([x,y,zf+1.05*s]); up=np.array([math.sin(lean),0,math.cos(lean)]); sd=hp+up*1.02*s; hd=sd+(up*.62+np.array([.10,0,.05]))*s
    def limb(a,b,bend,r,m):                              # 두 마디
        a,b=np.array(a,float),np.array(b,float); q=(a+b)/2+np.array(bend)*s; cyl(tuple(a),tuple(q),r*s,m); cyl(tuple(q),tuple(b),r*.92*s,m); ball(tuple(q),r*s,m); ball(tuple(a),r*1.02*s,m)
    for k,sg in enumerate((-1,1)):
        if walk: a=math.sin(ph+k*math.pi); ft=np.array([x+.48*s*a,y+.16*sg*s,zf+.10*s+.16*s*max(0,math.cos(ph+k*math.pi))]); bd=(.14,0,.02)
        else: ft=np.array([x+(-.95 if k==0 else -.20)*s,y+.16*sg*s,zf+.10*s]); bd=(.16,0,.06)
        limb(hp+np.array([0,.14*sg*s,0]),ft+np.array([-.04*s,0,.08*s]),bd,.155,pt); ob('sh',sph(.17*s,sh_,(1.45,.85,.62)),(ft[0]+.08*s,ft[1],ft[2]))
    o=ob('bd',sph(1,cl,(.36,.34,.66)),tuple((hp+sd)/2)); o.scale=(s,)*3; o.rotation_euler=(0,lean,0)
    for k,(h,sg) in enumerate(zip(hands,(1,-1))): h=np.array(h,float); limb(sd+np.array([.02,.30*sg*s,-.08*s]),h,(0,0,-.20),.115,cl); ball(tuple(h),.135*s,sk)
    cyl(tuple(sd-up*.12*s),tuple(hd),.15*s,sk); ball(tuple(hd),.42*s,sk); ob('hr',sph(.445*s,M('#33211a',.6),(1,1,1)),tuple(hd+np.array([-.10,.06,.09])*s)); ball(tuple(hd+np.array([.40,-.06,-.04])*s),.075*s,sk)
    ball(tuple(hd+np.array([.27,-.345,.03])*s),.045*s,M('#1c1512',.3)); curve([tuple(hd+np.array([.15+.18*v,-.37,.16-.06*v])*s) for v in np.linspace(0,1,5)],.020*s,M('#33211a',.6))
    if puffy:                                             # 힘껏 : 땀방울
        for i in range(4): v=(t*1.4+i/4)%1; a=2.1+.45*i; ball(tuple(hd+np.array([math.cos(a)*(.55+.55*v),-.3,math.sin(a)*(.55+.5*v)-.25*v*v])*s),.075*s*(1-v*.7),M('#9fe0ff',.15,0,.7))
    return hd
def k4_alley(t,zf,dx=0):                                   # 아침 골목
    nolink((.34,.46,.58))
    def f(A,L): r=ramp(A,L,zfac(A,L,-4,24),((0,(1.0,.76,.52)),(.35,(.66,.80,.90)),(1,(.16,.46,.86)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.88; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,34,-20),(60,34,-20),(60,34,50),(-60,34,50)],emi('k4k',f)); rg=random.Random(8); cs=('#d99a78','#c7b28a','#8fa9b8','#c98f8f','#a9b894')
    for i in range(9):
        x=-15+3.9*i; h=rg.uniform(4.5,9.5); box((3.5,3,h),(x,17,zf+h/2),M(cs[i%5],.85),.05)
        for a in range(3):
            for b in range(int(h/1.5)): box((.62,.1,.85),(x-1.05+a*1.05,15.42,zf+1.0+b*1.5),M('#33465a' if (a+b+i)%3 else '#ffe3a0',.3,0,0 if (a+b+i)%3 else .5),.02)
    box((60,22,.5),(0,6,zf-.25),T_('k4g','#8a8a88','#b2b0aa',1.1,.8,.95,0,.15),.03); box((60,.4,16),(0,-3.2,zf-8.3),T_('k4h','#5c5a5a','#7b7876',1,.8,.95,0,.2),.05)
    for x in(-9,0,9): box((18,.5,.30),(x,9.5,zf+.1),M('#d8d4ca',.8),.04)
    area((-6,-9,9),5,640,(1,.92,.80),(0,0,0)); area((7,-7,5),5,280,(.72,.85,1),(0,0,0))
def k4_wall(x,zf,h=7.2):                                   # 벽돌담 (옆에서 본 두꺼운 담)
    box((3.6,2.6,h),(x+1.8,.2,zf+h/2),M('#d9cbb8',.95),.03); br=[T_('k4b%d'%i,a,b,3,.8,.95,0,.3) for i,(a,b) in enumerate((('#98432c','#bd6142'),('#a65138','#cc7350'),('#85382a','#ab5239')))]; rg=random.Random(2)
    for j in range(int(h/.46)):
        for i in range(5):
            x0=x+(i-.5*(j%2))*.92; a=max(x-.02,x0+.03); b=min(x+3.62,x0+.89)
            if b-a>.12: box((b-a,2.72,.40),((a+b)/2,.2,zf+.25+j*.46),br[rg.randrange(3)],.03)
def k4_store(t,zf):                                        # 창고
    nolink((.16,.15,.15)); quad([(-30,11,-30),(30,11,-30),(30,11,30),(-30,11,30)],T_('k4w','#56656b','#74868c',.7,.8,.95,0,.10)); mt=M('#d08a2c',.4,.4); rg=random.Random(6); cs=('#b98652','#a8743f','#c79a68')
    for z in(zf+2.9,zf+6.0,zf+9.1): box((26,2.2,.16),(0,8.6,z),mt,.02)
    for x in(-7.6,-2.5,2.5,7.6): box((.18,.18,14),(x,7.5,zf+7),mt,.02)
    for z in(zf,zf+3.0,zf+6.1):
        x=-9.5
        while x<9.5:
            w=rg.uniform(1.0,1.9); h=rg.uniform(1.0,2.2)
            if rg.random()<.8: box((w*.94,1.6,h),(x+w/2,8.7,z+h/2+.08),M(cs[rg.randrange(3)],.85),.04); box((.16,.02,h),(x+w/2,7.88,z+h/2+.08),M('#e6d3a8',.7),.0)
            x+=w+.1
    box((60,22,.5),(0,6,zf-.25),T_('k4s','#6f7478','#90969a',.9,.35,.6,0,.05),.03); box((60,.4,16),(0,-3.2,zf-8.3),T_('k4t','#3c4145','#555b60',1,.8,.95,0,.2),.05)
    area((-6,-9,9),5,640,(1,.94,.84),(0,0,0)); area((7,-7,5),5,300,(.74,.85,1),(0,0,0)); area((0,4,10),5,480,(1,.88,.70),(0,8,2))
def k4_box(x,zf,a,t,ride=1,lab=None):                       # 상자와 그 위에 탄 PARKTICLE
    c=T_('k4x','#b27a42','#d29c60',1.6,.7,.9,0,.12,8,None,(1,1,4)); box((a,a*.9,a),(x,-.5,zf+a/2),c,.05); box((a*.18,a*.92,a*1.01),(x,-.5,zf+a/2),M('#ecd9ac',.6),.01)
    if ride: jball((x,-.6,zf+a+.36),.36,0,0)
def k4_tags(t,L_,y=-2.6):
    for nm,T,T_e,x,z,c,s_ in L_:
        k_=pop(t,T)
        if k_ and t<T_e: tag(nm,(x,y,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
def work4(t):
    zf=-3.2; rd=M(K4F,.4,0,.9); bl=M(K4B,.4,0,.9); sk=.025*math.sin(t*44)
    if t<s0(3)-.2:                                        # 벽 밀기
        s=1.35; wx=.95; k4_alley(t,zf); k4_wall(wx,zf); T1=.84; slip=.10*((t*.9)%1)*(t>1); lean=.72+.04*math.sin(t*5); man=-1.75-slip; hz=zf+2.25
        k4_man(man,zf,s,t,((wx-.10+sk*.3,-.95,hz+.15),(wx-.10+sk*.3,-.25,hz-.05)),lean,puffy=1); tgt=(wx-.55 if t<0 else -4.0,-2.0,zf+.42); q=opening(t,(-2.35,-6,2.72),.0128,tgt,T1,.40) if t<s0(2)-.2 else None
        if q: jball(q[0],q[1],q[2],0)
        elif t<s0(2)-.2: f=t-T1; jball((tgt[0],tgt[1],tgt[2]+.35*abs(math.sin(f*5))*math.exp(-f*2.2)),.40,0,0)
        else: jball((-4.0,-2.0,zf+.42),.40,0,0)
        if t<2: puff((tgt[0],tgt[1]-.4,tgt[2]),.5,(t-T1)/.5)
        if t<s0(2)-.2:
            TZ=CK4('과학에서는'); k4_tags(t,(('끙차!',.95,TZ+.35,-3.3,zf+4.75,'#ffffff',112),('한 일 = 0',TZ+.55,s0(1)-.02,-2.2,zf+5.15,K4Y,140),('왜 0?',s0(1)+.35,99,-2.2,zf+5.15,'#ffffff',150)))
            cam((-.25+.5*sm(t/5),-17.0,1.5),(0,0,.1),56)
        else:
            u=t-s0(2)+.2; TM4=CK4('*일*을 했'); TN=CK4('벽은/'); v=ease(t,s0(2)+.1,s0(2)+.5); arrow((-.55-1.9*0,-2.3,zf+4.35),(-.55+1.45*v,-2.3,zf+4.35),rd,.13) if v>.03 else None
            k4_tags(t,(('힘',s0(2)+.3,99,-.05,zf+5.05,K4F,120),('일 = 힘의 방향으로 이동!',s0(2)+.85,TN-.05,0,4.75,'#ffffff',100),('이동한 거리 0',TN+.35,99,2.75,zf+6.3,K4B,92),('한 일 = 0',TN+.95,99,0,4.75,K4Y,140)))
            if t>TN+.3: k=ease(t,TN+.3,TN+.5); curve([(wx,-1.35,zf+.05),(wx,-1.35,zf+5.2*k)],.045,M(K4B,.4,0,1.4))
            cam((-.15+.5*sm(u/5),-17.0,1.5),(0,0,.1),56)
    elif t<s0(5)-.25:                                     # 상자 밀기 → 일의 양
        k4_store(t,zf); a=2.0; s=1.35; TP=CK4('*힘의 방향*'); TW=CK4('*일을 한*'); TE=s0(4); TN=CK4('*10 N*'); TJ=CK4('*20 J!*')
        if t<TE-.2: p=ease(t,TP-.35,TW+1.0); x=lerp(-.6,2.3,min(1,max(0,(t-TP+.35)/(TW+1.35-TP)))); mv=TP-.35<t<TW+1.0; ruler=0
        else: p=min(1,max(0,(t-TN-.1)/(TJ-.1-TN))); x=-1.0+3.4*p; mv=0<p<1; ruler=1
        xm=x-a/2-1.95; hz=zf+1.55; ph=t*6.5 if mv else 0; k4_man(xm,zf,s,t,((x-a/2-.08,-.95,hz+.12),(x-a/2-.08,-.20,hz-.08)),.62+.02*math.sin(t*6),walk=1 if mv else 0,ph=ph); k4_box(x,zf,a,t)
        f0=(x-a/2+.05,-1.95,zf+1.30); arrow(f0,(f0[0]+1.45,-1.95,f0[2]),rd,.13)
        if not ruler:
            if p>.02: arrow((-.6,-2.1,zf+4.35),(x+.35,-2.1,zf+4.35),bl,.10)
            k4_tags(t,(('힘',s0(3)+.25,99,f0[0]+.55,zf+1.92,K4F,100),('이동',TP+.15,99,lerp(-.6,x,.5),zf+5.05,K4B,108),('힘의 방향 = 이동 방향',TP+.55,TW-.02,0,4.75,'#ffffff',104),('일을 했다!',TW+.1,99,0,4.75,K4Y,150)))
        else:
            k_=ease(t,TE,TE+.3); x0=-1.0-a/2
            for i in range(3): X=x0+1.7*i; cyl((X,-2.3,zf-.05),(X,-2.3,zf-.05+.50*k_),.035,M('#ffffff',.4,0,1)); tag('%d m'%i,(X,-2.5,zf+.80),60,'#ffffff',k_)
            cyl((x0,-2.3,zf-.02),(x0+3.4*k_+.01,-2.3,zf-.02),.035,M('#ffffff',.4,0,1))
            if p>.02: arrow((x0,-2.35,zf+.32),(x0+3.4*p+.05,-2.35,zf+.32),bl,.09)
            k4_tags(t,(('일의 양 = 힘 × 이동 거리',TE+.25,TN-.02,0,4.75,'#ffffff',104),('10 N',TN+.05,99,f0[0]+.55,zf+1.96,K4F,104),('10 N × 2 m',TN+.45,99,0,4.85,'#ffffff',120),('= 20 J',TJ+.05,99,0,3.55,K4Y,160)))
        cam((-.25+.5*sm((t-s0(3))/10),-17.0,1.5),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 가방 들고 옆으로 걷기
        u=t-s0(5)+.25; k4_alley(t,zf); s=1.5; TU=CK4('드는 힘은'); TZ=CK4('드는 힘이 한'); x=lerp(-2.9,1.6,min(1,u/5.3)); bob=.03*math.sin(t*12); hz=zf+1.42+bob; hx_=x+.62
        k4_man(x,zf,s,t,((hx_,-1.15,hz),(x-.35-.2*math.sin(t*6),-.1,zf+1.75)),.06,walk=1,ph=t*6,c='#e08a2e'); bg=T_('k4bg','#2f7a5a','#45a077',3,.6,.85,0,.2); box((1.45,.55,.95),(hx_,-1.2,hz-.68),bg,.16); curve([(hx_-.34,-1.2,hz-.25),(hx_-.22,-1.2,hz-.02),(hx_+.22,-1.2,hz-.02),(hx_+.34,-1.2,hz-.25)],.05,M('#1f4f3c',.6)); jball((hx_,-1.62,hz-.66),.28,0,0)
        v=ease(t,TU,TU+.35); w=ease(t,TU+.95,TU+1.3)
        if v>.03: arrow((hx_+.95,-2.2,hz-.55),(hx_+.95,-2.2,hz-.55+1.9*v),rd,.12)
        if w>.03: arrow((hx_+.95,-2.2,hz-.55),(hx_+.95+1.75*w,-2.2,hz-.55),bl,.12)
        if w>.9: q=.32; curve([(hx_+.95+.14,-2.25,hz-.55+q+.14),(hx_+.95+q+.14,-2.25,hz-.55+q+.14),(hx_+.95+q+.14,-2.25,hz-.55+.14)],.035,M('#ffffff',.4,0,1.2))
        k4_tags(t,(('드는 힘',TU+.15,99,min(hx_+.95,3.9),hz+1.85,K4F,104),('이동',TU+1.1,99,min(hx_+2.1,4.4),hz-1.15,K4B,104),('힘과 이동이 수직!',TU+1.45,TZ-.02,0,4.75,'#ffffff',116),('드는 힘이 한 일 = 0',TZ+.35,99,0,4.75,K4Y,120)))
        cam((-.25+.5*sm(u/6),-17.0,1.5),(0,0,.1),56)
    else:                                                 # 예고 : 높이 들어 올린 추와 말뚝
        u=t-s0(6)+.3; k4_alley(t,zf); TQ=CK4('*에너지*를'); st=M('#e0a02c',.4,.4); h=zf+2.1+2.5*sm(u/1.6)
        for x in(-2.3,2.3): cyl((x,.3,zf),(x*.55,.3,zf+8.2),.13,st)
        cyl((-1.3,.3,zf+8.15),(1.3,.3,zf+8.15),.15,st); cyl((0,.3,h+1.5),(0,.3,zf+8.1),.04,M('#3a3f46',.5,.5)); ob('wt',lathe([(.001,0),(.95,0),(.98,.08),(.98,1.28),(.9,1.38),(.22,1.42),(.16,1.62),(.001,1.62)],M('#59636f',.35,.7),48),(0,-.2,h)); jball((0,-1.35,h+.68),.40,0,0); cyl((0,-.2,zf-.1),(0,-.2,zf+1.25),.30,T_('k4p','#8a5f38','#b28452',2,.7,.9,0,.2,8,None,(1,1,.2)))
        arrow((1.75,-1.2,zf+1.3),(1.75,-1.2,h+.1),bl,.09); k4_tags(t,(('높이',s0(6)+.35,99,2.75,lerp(zf+1.3,h,.5),K4B,112),('에너지는?',TQ+.1,99,-3.1,2.3,K4Y,112)))
        cam((-.25+.5*sm(u/3),-17.0,1.5),(0,0,.1),56)
SC['work4']=dict(f=work4)
# <<< work4
# >>> react5
# ================= 화학 반응 5 보존되는 질량 : 청록 타일 실험실. 강철 솜과 종이를 저울 위에서 태운다. PARKTICLE 은 철에 붙는 산소 원자 =================
R5Y='#ffd60a'; R5O='#ff8a7a'
def CR5(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def r5_lab(t,zf):                                          # 타일 벽과 흰 탁자
    nolink((.10,.13,.14)); a=T_('r5a','#0f4a52','#1b6670',1.2,.18,.34,0,.06); b=T_('r5b','#13545c','#22757f',1.2,.18,.34,0,.06); box((40,.3,40),(0,7.3,4),M('#0a2c31',.9),.02)
    for j in range(13):
        for i in range(15): box((1.52,.2,1.52),(-11.2+i*1.6,7.05,zf-1+j*1.6),a if (i*7+j*3)%5 else b,.05)
    box((30,6.4,.5),(0,2.4,zf-.25),T_('r5t','#cfd3d2','#e9ece9',1.0,.3,.5,0,.04),.06); box((30,.5,20),(0,-.5,zf-10.4),T_('r5u','#123a40','#1a4d55',1,.7,.9,0,.1),.04)
    area((-6,-8,9),5,560,(1,.94,.84),(0,0,0)); area((7,-7,5),5,260,(.72,.90,1),(0,0,0)); area((0,3,10),5,260,(.6,.95,1),(0,7,2))
def r5_scale(x,zf,val,w=4.2,c='#7dffb0'):                   # 전자저울과 숫자
    box((w,2.5,.95),(x,0,zf+.475),T_('r5s','#e4e7ea','#f6f7f8',5,.3,.45,.1,.03),.16); box((w*.90,2.3,.16),(x,0,zf+1.05),M('#aab4bd',.25,.9),.05); box((w*.66,.06,.70),(x,-1.25,zf+.47),M('#04140c',.3),.04); tag(val,(x,-1.75,zf+.47),(84 if len(val)<7 else 72) if w<4.5 else 100,c)
def r5_wool(x,y,z,p,s=1,hot=1):                            # 강철 솜. p 0 은회색 → 1 검푸르게 다 탐
    rg=random.Random(12); cs=(M('#a9b1ba',.32,.55),M((1,.30,.05),.5,0,5.5*hot+.01),M('#2c3038',.6,.3))
    for i in range(105):
        a0=rg.uniform(0,6.28); ax=rg.uniform(-1,1); r=rg.uniform(.5,1.0); cx,cy,cz=[rg.uniform(-.35,.35) for _ in '123']; f=rg.choice((2,3)); ph=rg.uniform(0,6.28); q=[]
        for k in range(22): a=a0+k/22*6.283; R_=r*(1+.16*math.sin(f*a+ph)); q.append((x+s*1.35*(R_*math.cos(a)*math.cos(ax)+cx),y+s*.75*(R_*math.sin(a)+cy),z+s*(.72+.62*(R_*math.cos(a)*math.sin(ax)*.9+.45*math.sin(a+ph)+cz))))
        b=rg.uniform(0,.80); m=cs[0 if p<b else (1 if p<b+.16 else 2)]; curve([(u,v,max(z+.04,w_)) for u,v,w_ in q],.019*s,m,True)
def r5_paper(x,y,z,p,s=1):                                 # 구긴 종이. 위에서부터 타서 재만 조금 남는다
    nx,nz=18,15; rg=random.Random(4); H=[[(rg.uniform(-.05,.05),rg.uniform(-.14,.14),rg.uniform(-.04,.04)) for i in range(nx+1)] for j in range(nz+1)]; G={'w':[],'e':[],'a':[]}
    def P(i,j,k=1): u=i/nx-.5; v=j/nz; h=H[j][i]; return (x+s*(2.3*u+h[0]),y+s*(.35*math.sin(u*7)+h[1]),z+s*(.05+1.95*v*k+h[2]*k))
    for j in range(nz):
        for i in range(nx):
            b=1-(j+.5)/nz*.82+.10*math.sin(i*1.3+j*.4)+.05*math.sin(i*2.9); b=.03+.90*max(0,min(1,b)); k='w' if p<b else ('e' if p<b+.07 else 'a')
            if k=='a':
                if (i*5+j*11)%7==0 : xx=x+s*(2.0*(i/nx-.5)); zz=z+.04+.10*s*((i*3+j)%3)/3; d=.10*s; G['a'].append([(xx-d,y-.25+.05*(j%5),zz),(xx+d,y-.25+.05*(j%5),zz+.02),(xx+d*.7,y-.2+.05*(j%5),zz+d),(xx-d*.8,y-.2+.05*(j%5),zz+d*.8)])
            else: G[k].append([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)])
    for k,m in(('w',M('#f3ead8',.8)),('e',M((1,.34,.05),.5,0,5)),('a',M('#33302e',.95))):
        if G[k]:
            me=bpy.data.meshes.new('pp'); me.from_pydata([v for q in G[k] for v in q],[],[tuple(range(4*i,4*i+4)) for i in range(len(G[k]))]); me.materials.append(m); ob('pp',me)
def r5_burn(t,p): return .5+.5*math.sin(t*9)*.1 if 0<p<1 else 0
def r5_gas(x,y,z,t,T0,rate=.20,n=9,top=6.5,big=1,box_=None):    # 날아가는 이산화 탄소와 수증기
    for i in range(n):
        q=t-T0-i*rate
        if q<0: continue
        rg=random.Random(40+i); v=q*1.7+.1
        if box_ is None:
            px,pz=x+(-.8,.8,-.2,.5,-.5)[i%5]*big+.25*math.sin(q*1.7+i)+(-.95,.95,-.25,.5,-.6)[i%5]*q,z+v
            if pz>top: continue
        else:
            bw,z0,z1=box_; u=q*.55+rg.random(); tri=lambda w:abs((w%2)-1)*2-1; px=x+bw*tri(u*1.1+rg.random()*2); pz=lerp(z+min(1,q)*.5,lerp(z0,z1,(tri(u*.8+rg.random()*2)+1)/2),min(1,q))
        a=q*1.2+i; s=.42*big*min(1,q/.25); py=y-.6
        if i%2==0: o=.93*s; ball((px,py,pz),.60*s,M('#3a4049',.3,0,.35)); [ball((px+k*o*math.cos(a),py,pz+k*o*math.sin(a)),.58*s,M(OC,.2,0,.35)) for k in(-1,1)]
        else: ball((px,py,pz),.58*s,M(OC,.2,0,.35)); [ball((px+.70*s*math.cos(a+k*.91),py-.1,pz+.70*s*math.sin(a+k*.91)),.38*s,M('#f4f6f8',.3,0,.3)) for k in(-1,1)]
def r5_lid(x,z,w,h,k=1):                                   # 꼭 닫은 투명 뚜껑
    gl=M((.75,.95,1),.1,0,.9); q=[(x-w,-1.0,z),(x-w,-1.0,z+h-.55)]+[(x-w+.55-.55*math.cos(a),-1.0,z+h-.55+.55*math.sin(a)) for a in np.linspace(0,1.57,7)]+[(x+w-.55+.55*math.sin(a),-1.0,z+h-.55+.55*math.cos(a)) for a in np.linspace(0,1.57,7)]+[(x+w,-1.0,z)]
    curve(q,.055,gl,True); ball((x,-1.0,z+h+.2),.20,gl)
    def f(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(.55,.9,1,1); e.inputs[1].default_value=.055; a=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],a.inputs[0]); L(e.outputs[0],a.inputs[1]); return a.outputs[0]
    quad([(x-w,-.95,z),(x+w,-.95,z),(x+w,-.95,z+h),(x-w,-.95,z+h)],emi('r5g',f))
def r5_num(p,a,b): return '%.1f g'%lerp(a,b,min(1,max(0,p)))
def react5(t):
    zf=-3.55; TM_=CR5('저울 숫자가'); TK=CR5('종이는 타면')
    if t<s0(1)-.15:                                       # 강철 솜이 타며 저울 숫자가 커진다
        zf=-2.75; r5_lab(t,zf); p=min(1,max(0,(t-.85)/1.75)); zt=zf+1.14; r5_wool(0,0,zt,p,1.35); r5_scale(0,zf,r5_num(p,10,12),5.6)
        if 0<p<1:
            for i,(x,w) in enumerate(((-.7,.55),(.1,.75),(.8,.5))): flame(x,.1,zt+.5,w,1.25+.3*math.sin(t*9+i*2),t,i)
            L_=bpy.data.lights.new('fl','POINT'); L_.energy=170; L_.color=(1,.45,.12); ob('fl',L_,(0,-1.2,zt+1.6))
        tgt=(-3.55,-1.6,zf+.42); q=opening(t,(-2.35,-6,2.72),.0128,tgt,.84,.40)
        if q: jball(q[0],q[1],q[2],0)
        else: f=t-.84; jball((tgt[0],tgt[1],tgt[2]+.35*abs(math.sin(f*5))*math.exp(-f*2.2)),.40,0,0); puff((tgt[0],tgt[1]-.4,tgt[2]),.5,f/.5)
        k4_tags(t,(('강철 솜',.55,TM_+.3,0,zt+2.9,'#ffffff',100),('↑',TM_+.35,99,2.55,zf+2.35,R5Y,170),('늘었다!',TM_+.45,99,0,zt+3.0,R5Y,140)))
        cam((-.25+.5*sm(t/3),-17.0,1.2),(0,0,0),56)
    elif t<s0(2)-.2:                                      # 나란히 : 강철 솜과 종이
        u=t-s0(1)+.15; r5_lab(t,zf); p=min(1,max(0,(t-TK-.1)/1.25)); zt=zf+1.14; r5_wool(-2.65,0,zt,p,1.0); r5_paper(2.65,0,zt,p); r5_scale(-2.65,zf,r5_num(p,10,12)); r5_scale(2.65,zf,r5_num(p,10,1),c='#7fd0ff')
        if 0<p<1:
            for i,(x,h) in enumerate(((-3.0,1.1),(-2.3,1.2),(2.2,3.3*(1-p*.7)),(3.05,3.0*(1-p*.7)))): flame(x,-.1,zt+.35,.55,h*(1+.1*math.sin(t*9+i)),t,i)
        k4_tags(t,(('강철 솜',s0(1)-.1,99,-2.65,zt+2.55,'#ffffff',92),('종이',s0(1)-.1,99,2.65,zt+2.75,'#ffffff',92),('↑',TK+.5,99,-2.65,zt+3.75,R5Y,150),('↓',TK+.5,99,2.65,zt+3.9,'#7fd0ff',150)))
        jball((0,-1.7,zf+.36),.36,0,0); cam((-.2+.4*sm(u/3),-17.0,1.2),(0,0,0),56)
    elif t<s0(3)-.25:                                     # 철에 달라붙는 산소
        u=t-s0(2)+.2; TO=CR5('공기 속 *산소*'); TW=CR5('*붙은 산소*')
        def f(A,L): r=ramp(A,L,zfac(A,L,-10,14),((0,(.05,.10,.16)),(1,(.10,.34,.44)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.7; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
        nolink((.16,.19,.22)); quad([(-30,12,-30),(30,12,-30),(30,12,30),(-30,12,30)],emi('r5k',f)); area((-5,-9,8),5,560,(1,.95,.88),(0,0,0)); area((6,-7,-2),5,240,(.6,.85,1),(0,0,0)); fe=M('#a7b0bb',.3,.45)
        for j in range(4):
            for i in range(9): ball((-5.2+1.3*i+.65*(j%2),.35*(j%2),-1.55-.98*j),.66,fe)
        n=6; don=0; rg=random.Random(3); S_=[-4.55,-3.25,-1.95,-.65,.65,1.95,3.25,4.55]
        pair=((3,4),(1,2),(5,6),(0,7)); P_J=None
        for k,(a,b) in enumerate(pair):
            T0=TO+.05+.42*k; v=ease(t,T0,T0+.75); w=ease(t,T0+.45,T0+.95); cx=(S_[a]+S_[b])/2 if k<3 else (-2.6 if 0 else 0); cz=2.5+.35*math.sin(t*1.5+k*2)+(.3 if k%2 else 0); hx=cx+.35*math.sin(t*1.1+k*1.7) if k else 0
            if k==3: cz+=.85
            an=.35*math.sin(t+k)
            for s_,g in((-1,a),(1,b)):
                st=(hx+s_*.50*math.cos(an),-.3,cz+s_*.50*math.sin(an)); en=(S_[g],0,-.52); mid=lerp(st[2],en[2],v**1.6); q=(lerp(st[0],en[0],v),lerp(st[1],en[1],v),mid+.25*math.sin(math.pi*v)); don+=v>=1
                j=(k==0 and s_==1); r6_atom(q,'O',1.0,1 if j else 0,.25)
        nm=10+2*ease(t,TO+.5,TW+.9); k4_tags(t,(('산소',s0(2)+.35,TO+.1,-3.6,3.7,R5O,110),('철',s0(2)+.2,99,-4.25,-2.55,'#ffffff',112),('산소가 철에 착!',TO+1.0,TW-.05,0,4.45,R5O,124),('붙은 산소만큼 무거워졌다!',TW+.1,99,0,3.6,R5Y,104)))
        if t>TW+.15: tag('%.1f g ↑'%(10+2*ease(t,TW+.2,TW+1.1)),(0,-2.6,1.7),140,'#7dffb0',ease(t,TW+.15,TW+.35))
        cam((-.3+.6*sm(u/5.5),-17.0,.9),(0,0,0),56)
    elif t<s0(4)-.25:                                     # 종이 : 기체가 날아간다
        u=t-s0(3)+.25; r5_lab(t,zf); TG=CR5('*이산화 탄소*'); TF=CR5('공기 속으로'); TL=CR5('그래서 *가벼'); zt=zf+1.14; p=min(1,max(0,(t-s0(3)-.1)/(TL-.5-s0(3)))); r5_paper(0,0,zt,p,1.25); r5_scale(0,zf,r5_num(p,10,1),5.6,'#7fd0ff')
        if 0<p<1:
            for i,x in enumerate((-.8,.1,.9)): flame(x,-.5,zt+.3,.80,(4.0*(1-p*.7))*(1+.1*math.sin(t*9+i*2)),t,i)
        r5_gas(0,-.4,zt+1.3,t,TG-.2,.26,13,7.6,1.25); jball((-3.7,-1.6,zf+.40),.40,0,0)
        k4_tags(t,(('이산화 탄소',TG+.05,TL-.05,-2.55,4.45,'#ffffff',96),('수증기',TG+.95,TL-.05,2.75,4.45,'#bfe8ff',96),('가벼워졌다!',TL+.1,99,0,2.2,'#7fd0ff',140)))
        cam((-.25+.5*sm(u/5),-17.0,1.2),(0,0,0),56)
    elif t<s0(6)-.3:                                      # 뚜껑 닫고 태우기 → 질량 보존 법칙
        u=t-s0(4)+.25; r5_lab(t,zf); TC=CR5('아무것도'); TS=CR5('둘 다'); TL=CR5('이게 바로'); zt=zf+1.14; p=min(1,max(0,(t-s0(4)-1.15)/(TS+.3-s0(4)-1.15))); k_=sm((t-s0(4)-.25)/.5); law=ease(t,s0(5)-.1,s0(5)+.25)
        r5_wool(-2.65,0,zt,p,.95); r5_paper(2.65,0,zt,p,.95)
        for x in(-2.65,2.65): r5_lid(x,zt+(1-k_)*3.2,1.95,3.35); r5_scale(x,zf,'200.0 g')
        if 0<p<1:
            for i,(x,h) in enumerate(((-3.0,1.0),(-2.3,1.05),(2.25,1.9*(1-p*.7)),(3.0,1.8*(1-p*.7)))): flame(x,-.1,zt+.3,.48,h*(1+.1*math.sin(t*9+i)),t,i)
        g0=s0(4)+1.4; r5_gas(2.65,-.3,zt+.8,t,g0,.28,6,9,.72,(1.25,zt+.9,zt+2.75))
        nO=6                                              # 강철 솜 쪽 : 안에 있던 산소가 철에 붙는다
        for i in range(nO):
            rg=random.Random(70+i); tri=lambda w:abs((w%2)-1)*2-1; a=t*.5+i; x=-2.65+1.3*tri(t*.33+rg.random()*2); z=zt+1.75+.75*tri(t*.27+rg.random()*2); v=ease(p,.08+.13*i,.22+.13*i); en=(-2.65+(-1.0+.4*i),-1.05,zt+.75+.25*(i%2)); q=(lerp(x,en[0],v),-.95,lerp(z,en[2],v)); s_=.42*k_
            if s_>.05:
                for d in(-1,1): w=(q[0]+d*.5*s_*math.cos(a),q[1],q[2]+d*.5*s_*math.sin(a)); r6_atom(w,'O',s_*.95,1 if (i==2 and d==1) else 0,.2)
        k4_tags(t,(('뚜껑을 꼭!',s0(4)+.5,TC-.05,0,3.2,'#ffffff',120),('드나들지 못한다',TC+.1,TS-.05,0,3.2,'#ffffff',120),('둘 다 그대로!',TS+.1,s0(5)-.05,0,3.2,'#7dffb0',140),('반응 전 질량 = 반응 후 질량',s0(5)+.15,TL-.05,0,3.2,'#ffffff',100),('질량 보존 법칙',TL+.1,99,0,3.4,R5Y,156)))
        cam((-.25+.5*sm(u/10),-17.0,1.2),(0,0,0),56)
    else:                                                 # 예고
        u=t-s0(6)+.3; TQ=CR5('질량은 왜')
        def f(A,L): r=ramp(A,L,zfac(A,L,-10,14),((0,(.05,.10,.16)),(1,(.10,.34,.44)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.7; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
        nolink((.16,.19,.22)); quad([(-30,12,-30),(30,12,-30),(30,12,30),(-30,12,30)],emi('r5k',f)); area((-5,-9,8),5,560,(1,.95,.88),(0,0,0)); area((6,-7,-2),5,240,(.6,.85,1),(0,0,0))
        v=ease(t,s0(6)+.55,s0(6)+1.25); C0=(0,0,1.1); w=.06*math.sin(t*3); r6_atom((lerp(-3.3,C0[0],v),0,lerp(1.1,C0[2],v)+w),'C',1.5,0,.1)
        for d in(-1,1): r6_atom((lerp(2.6+d*.72,C0[0]+d*1.42,v),-.05,1.1+.35*math.sin(math.pi*v)*d+w),'O',1.5,1 if d==-1 else 0,.2)
        k4_tags(t,(('반응 전',s0(6)+.2,s0(6)+.75,0,3.5,'#ffffff',110),('반응 후',s0(6)+1.1,99,0,3.5,'#ffffff',110),('?',TQ+.1,99,0,-1.5,R5Y,240)))
        cam((-.25+.5*sm(u/3),-17.0,.9),(0,0,0),56)
SC['react5']=dict(f=react5)
# <<< react5
# >>> air7
# ================= 날씨 7 이슬점 : 여름 한옥 마루, 차가운 컵과 미지근한 컵. PARKTICLE 은 공기 속 수증기 → 물방울 =================
Y7Y='#ffd60a'; Y7B='#8fdcff'; Y7O='#ffb38a'
def CY7(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def y7_room(t,zf):                                         # 마루와 여름 마당
    nolink((.34,.42,.40))
    def f(A,L): r=ramp(A,L,zfac(A,L,-4,16),((0,(.72,.90,.80)),(.4,(.42,.78,.90)),(1,(.12,.46,.80)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.9; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,34,-30),(60,34,-30),(60,34,40),(-60,34,40)],emi('y7k',f)); rg=random.Random(5)
    for i in range(46):                                    # 나무
        x=rg.uniform(-15,15); ball((x,rg.uniform(20,26),zf+rg.uniform(.6,4.6)),rg.uniform(1.1,2.1),T_('y7t%d'%(i%3),*(('#2f6b2c','#5b9c3f'),('#3a7a30','#79b34c'),('#27602f','#4c8f45'))[i%3],2,.8,.95,0,.4))
    box((60,16,.3),(0,17,zf-.6),T_('y7g','#4f8a35','#8abb55',1,.8,.95,0,.3),.02)
    for x in(-5.35,5.35): box((.62,.62,16),(x,5.4,zf+7.6),T_('y7p','#6a3c1e','#9a6234',2,.5,.75,0,.2,8,None,(3,3,.3)),.06)
    box((30,.70,.62),(0,5.3,zf+9.4),T_('y7p','#6a3c1e','#9a6234',2,.5,.75,0,.2,8,None,(3,3,.3)),.06)
    W_=[T_('y7w%d'%i,a,b,1.4,.32,.55,0,.10,8,None,(3,.35,3)) for i,(a,b) in enumerate((('#8a5228','#b87a42'),('#94592d','#c28449'),('#7f4a24','#ae7039')))]
    for i in range(17): box((1.16,9.4,.34),(-9.6+1.2*i,1.4,zf-.17),W_[i*5%3],.03); box((1.16,.3,18),(-9.6+1.2*i,-3.2,zf-9.4),T_('y7q%d'%(i%2),*(('#5e3519','#774623'),('#673b1d','#814d28'))[i%2],1.2,.55,.8,0,.1,8,None,(3,3,.25)),.03)
    box((40,.2,30),(0,-2.9,zf-15.4),M('#2a170b',.9),.01)
    area((-6,-8,9),5,600,(1,.94,.82),(0,0,0)); area((7,-7,5),5,280,(.74,.92,1),(0,0,0)); area((2,9,9),5,420,(1,.92,.70),(0,0,0))
def y7_R(v,r): return r*(.80+.20*v)                         # 위로 갈수록 넓은 컵
def y7_dew(x,y,z,r,h,lv,n,g,seed=3,rm=.078,skip=0):         # 컵 겉면 물방울 (g 0~1 로 자란다)
    if g<=0: return
    rg=random.Random(seed); m=M('#8fc9ea',.03,0,.16)
    for i in range(n):
        a=rg.uniform(-1.45,1.45); v=rg.uniform(.05,lv); q=max(0,min(1,(g*1.5-rg.random()*.5))); s_=rm*rg.uniform(.45,1.15)*q
        if s_<.008: continue
        R_=y7_R(v,r)+.03; sl=.35*max(0,g-.75)*(i%7==0); ball((x+R_*math.sin(a),y-R_*math.cos(a),z+.1+(v-sl*v)*h),s_,m,(1,.7,1.18))
def y7_cup(x,y,z,r,h,t,ice=1):                             # 유리컵
    gl=M((.86,.96,1),.08,0,.75); wc=(.25,.72,.95) if ice else (.60,.84,.90); lv=.80
    ob('cw',lathe([(.001,.14),(y7_R(.05,r)*.93,.14)]+[(y7_R(v,r)*.93,.1+v*h) for v in np.linspace(.05,lv,8)]+[(.001,.1+lv*h)],clear((.55,.86,1) if ice else (.84,.95,.97),.30,.34,wc),48),(x,y,z))
    ob('cg',lathe([(.001,0),(y7_R(0,r),0)]+[(y7_R(v,r),.06+v*h) for v in np.linspace(0,1,9)]+[(y7_R(1,r)*.95,.06+h)]+[(y7_R(v,r)*.95,.06+v*h) for v in np.linspace(1,.04,9)]+[(.001,.12)],clear((.93,.98,1),.38),56),(x,y,z))
    for v,w in((0,.05),(1,.055)): curve([(x+y7_R(v,r)*math.cos(a),y+y7_R(v,r)*math.sin(a),z+.05+v*h) for a in np.linspace(0,6.2832,65)[:-1]],w,gl,True)
    for s_ in(-1,1): curve([(x+s_*y7_R(0,r),y,z+.05),(x+s_*y7_R(1,r),y,z+.05+h)],.030,gl)
    if ice:
        for i,(a,b,c_,ro) in enumerate(((-.42,-.25,.78,.3),(.40,-.1,.74,.9),(-.02,.3,.80,.5),(-.25,-.35,.50,1.2),(.36,-.3,.46,.2))): box((.62*r,.62*r,.62*r),(x+a*r,y+b*r,z+.1+c_*h+.03*math.sin(t*1.5+i)),clear((.92,.98,1),.45,.25,(.85,.96,1)),.10,None,(ro,ro*.6,ro*1.3))
def y7_air(t):                                             # 컵 벽 바로 옆 공기 (왼쪽이 차가운 컵)
    nolink((.14,.17,.20))
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[0],-5,9,0,1),((0,(.10,.36,.74)),(.35,(.20,.42,.62)),(1,(.62,.36,.22)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.62; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-30,10,-30),(30,10,-30),(30,10,30),(-30,10,30)],emi('y7a',f)); box((3.4,.5,40),(-5.4,-1.2,0),clear((.80,.95,1),.40,.55,(.62,.88,1)),.10); cyl((-3.70,-1.5,-30),(-3.70,-1.5,30),.05,M((.9,.98,1),.1,0,1.4))
    area((-5,-9,8),5,520,(1,.95,.88),(0,0,0)); area((6,-7,-2),5,260,(1,.80,.62),(0,0,0))
def y7_grass(t,zf):                                        # 새벽 풀밭
    nolink((.13,.17,.24))
    def f(A,L): r=ramp(A,L,zfac(A,L,-4,13),((0,(.98,.62,.42)),(.30,(.62,.50,.62)),(1,(.10,.16,.42)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.75; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,34,-30),(60,34,-30),(60,34,40),(-60,34,40)],emi('y7d',f)); box((60,30,.3),(0,12,zf-.15),T_('y7e','#1d4a22','#3a7434',1,.8,.95,0,.3),.02); box((60,.3,20),(0,-3,zf-10.2),T_('y7f','#3a2a1c','#5a4430',1,.8,.95,0,.3),.02); grass(-9,9,-2.6,10,zf,30000); area((-6,-8,8),5,460,(.80,.88,1),(0,0,0)); area((5,8,6),5,620,(1,.66,.42),(0,0,0)); area((6,-7,3),4,200,(1,.84,.70),(0,0,0))
Y7L=[((-3.0,-3.2),(-.4,2.6),.34),((.4,-3.2),(3.3,1.9),.32),((-3.9,-3.2),(-4.4,1.3),.28),((2.6,-3.2),(4.6,.6),.27),((-1.2,-3.2),(-2.5,.9),.26)]
def y7_blade(j,zf,t):                                      # 풀잎 하나 → 가운데 줄 좌표
    (x0,z0),(x1,z1),w=Y7L[j]; P=[]; sw=.06*math.sin(t*1.3+j)
    for v in np.linspace(0,1,15): P.append((lerp(x0,x1,v**1.7)+sw*v*v,-1.0-.25*j,lerp(z0,z1,math.sin(v*1.50)/math.sin(1.50))-.55*v**5))
    vs=[];fs=[]
    for i,v in enumerate(np.linspace(0,1,15)):
        k=w*(1-v**3)*(.75+.5*math.sin(v*2.6)); p=P[i]; q=P[min(14,i+1)] if i<14 else P[i]; o=P[max(0,i-1)]; d=np.array([q[0]-o[0],0,q[2]-o[2]]); d/=np.linalg.norm(d)+1e-6; n=(-d[2],0,d[0]); vs+=[(p[0]+n[0]*k,p[1]+.06,p[2]+n[2]*k),(p[0],p[1]-.07,p[2]),(p[0]-n[0]*k,p[1]+.06,p[2]-n[2]*k)]
    for i in range(14): a=3*i; fs+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
    me=bpy.data.meshes.new('bl'); me.from_pydata(vs,[],fs); me.shade_smooth(); me.materials.append(T_('y7l%d'%(j%2),*(('#2f8a34','#63bb4c'),('#3a9a3a','#7ccb5a'))[j%2],3,.45,.7,0,.15)); ob('bl',me); return P
def air7(t):
    zf=-3.2
    if t<s0(2)-.2:                                        # 차가운 컵에 물방울
        y7_room(t,zf); r=1.75; h=4.0; y7_cup(0,-.4,zf,r,h,t); T1=.84; TA=CY7('아무도'); g=min(1,max(0,(t-.15)/2.7)); y7_dew(0,-.4,zf,r,h,.84,230,g); a0=.38; v0=.52; R_=y7_R(v0,r)+.16; tgt=(R_*math.sin(a0),-.4-R_*math.cos(a0)-.15,zf+.1+v0*h); q=opening(t,(-2.35,-6,2.72),.0128,tgt,T1,.34)
        if q: jball(q[0],q[1],q[2],0)
        else:
            u=ease(t,T1+.1,T1+.8); w8_jvap(tgt,.34,u); puff((tgt[0],tgt[1]-.4,tgt[2]),.5,(t-T1)/.5)
        for i,(sx,sz) in enumerate(((-1,2.2),(1,3.0),(-1,1.0))):   # 안에서 밖으로? (궁금)
            T0=s0(1)+.35+.18*i; k=ease(t,T0,T0+.35)
            if k>.03: b=sx*y7_R(.5,r); arrow((b-sx*.35,-2.35,zf+sz),(b+sx*(-.35+1.35*k)+sx*.1,-2.35,zf+sz),M('#4fb4ff',.4,0,.9),.10)
        k4_tags(t,(('송골송골!',1.5,TA-.05,-3.2,1.55,Y7B,104),('누가 부었지?',TA+.15,s0(1)-.05,0,1.95,'#ffffff',116),('새어 나왔을까?',s0(1)+.3,99,0,1.95,Y7Y,124)))
        cam((-.25+.5*sm(t/5),-17.0,1.3),(0,0,.1),56)
    elif t<s0(3)-.25:                                     # 미지근한 컵과 비교
        u=t-s0(2)+.2; TP=CY7('*뽀송'); TN=CY7('새어 나온 게'); y7_room(t,zf); r=1.45; h=3.5; k_=sm((t-s0(2)-.05)/.5)
        y7_cup(-2.5,-.4,zf,r,h,t); y7_dew(-2.5,-.4,zf,r,h,.84,200,1); y7_cup(lerp(8,2.5,k_),-.4,zf,r,h,t,0); w8_jvap((-2.0,-2.15,zf+1.9),.28,1)
        k4_tags(t,(('차가운 물',s0(2)+.1,99,-2.5,zf+4.35,Y7B,104),('미지근한 물',s0(2)+.6,99,2.5,zf+4.35,Y7O,104),('뽀송뽀송!',TP+.1,99,2.5,zf+2.0,'#ffffff',104),('같은 컵, 같은 양',s0(2)+1.2,TN-.05,0,3.2,'#ffffff',104),('새어 나온 물이 아니다!',TN+.15,99,0,3.2,Y7Y,120)))
        cam((-.2+.4*sm(u/5),-17.0,1.3),(0,0,.1),56)
    elif t<s0(4)-.25:                                     # 공기 속 수증기가 보인다
        u=t-s0(3)+.25; TE=CY7('눈에 *안'); y7_room(t,zf); r=1.45; h=3.5; y7_cup(0,-.4,zf,r,h,t); y7_dew(0,-.4,zf,r,h,.84,200,1); k_=ease(t,s0(3)+.5,s0(3)+1.1); rg=random.Random(9)
        for i in range(46):
            a,b,c_=rg.uniform(-5.2,5.2),rg.uniform(-2.6,1.6),rg.uniform(zf+.5,4.3); p_=rg.uniform(0,6.28); x=a+.30*math.sin(t*1.4+p_); z=c_+.28*math.cos(t*1.1+p_*2)
            if abs(x)<1.9 and z<zf+4.0: x+=3.0*(1 if x>0 else -1)
            kk=k_*ease(t,s0(3)+.4+.02*i,s0(3)+.8+.02*i)
            if kk>.05: w8_vap((x,b,z),.135*kk,1.4)
        if k_>.05: w8_jvap((3.1+.25*math.sin(t*1.2),-2.2,.5+.2*math.cos(t*1.5)),.42*k_,0)
        k4_tags(t,(('공기 속 수증기',s0(3)+.85,99,0,4.5,Y7B,140),('눈에는 안 보인다',TE+.15,99,0,3.35,'#ffffff',100)))
        cam((-.25+.5*sm(u/4),-17.0,1.3),(0,0,.1),56)
    elif t<CY7('새벽 풀잎')-.15:                           # 컵 벽 옆 : 식는다 → 포화 → 응결
        u=t-s0(4)+.25; TF=CY7('*포화*'); TC=CY7('이게 *응결*'); TI=s0(5); TD=CY7('*이슬점*'); y7_air(t); rg=random.Random(14); n=34; T_c=lerp(30,15,min(1,max(0,(t-s0(4)-.35)/(TF+.15-s0(4)-.35))))
        for i in range(n):
            bx,bz=rg.uniform(-2.9,5.3),rg.uniform(-3.3,3.0); p_=rg.uniform(0,6.28); by=rg.uniform(-1.2,1.2); x=bx+.45*math.sin(t*1.3+p_); z=bz+.45*math.cos(t*1.05+1.7*p_); j=(i==7)
            if j: x,z,by=-.9+.35*math.sin(t*1.3),.95+.3*math.cos(t*1.1),-2.0
            g=(i%3==1) or j
            if g:                                          # 벽에서 물방울이 되는 수증기
                T0=TF+.35+.055*i; v=sm((t-T0)/.9); dz=[-2.7,-1.75,-.8,.15,1.05,2.0][(i//3)%6]; en=(-3.35,-1.4,dz) if not j else (-3.28,-2.1,.62); x=lerp(x,en[0],v); z=lerp(z,en[2],v); by=lerp(by,en[1],v)
                if j: w8_jvap((x,by,z),.40+.05*v,v); continue
                if v>.97: continue
            w8_vap((x,by,z),.17,1.4)
        for q_,dz in enumerate((-2.7,-1.75,-.8,.15,1.05,2.0)):
            gr=sm((t-TF-.9-.12*q_)/1.6)
            if gr>.03 and not(q_==3 and 0): s_=.44*gr*(1 if q_%2 else .8); ball((-3.66+s_*.55,-1.6,dz),s_,M('#4fb0f0',.04,0,.35),(.85,.8,1.15))
        sat=t>TF+.05; tag('%d ℃'%round(T_c),(3.15,-2.4,3.55),130,Y7B if T_c<22 else Y7O,ease(t,s0(4)+.05,s0(4)+.3)*(1-ease(t,TD-.1,TD)))
        k4_tags(t,(('차가운 컵',s0(4)+.1,TF-.02,-2.15,4.55,Y7B,92),('공기가 식는다',s0(4)+.9,TF-.02,1.6,2.35,'#ffffff',104),('포화!',TF+.1,TC-.05,1.6,2.05,Y7Y,150),('응결 : 수증기 → 물방울',TC+.1,TI-.05,.75,2.2,Y7Y,100),('응결이 시작!',TI+.25,TD-.05,1.6,2.25,'#ffffff',116),('이슬점 15 ℃',TD+.05,99,1.4,2.9,Y7Y,150)))
        cam((-.25+.5*sm(u/9),-17.0,0),(0,0,-.1),56)
    elif t<s0(6)-.3:                                      # 새벽 풀잎의 이슬
        u=t-CY7('새벽 풀잎')+.15; y7_grass(t,zf); rg=random.Random(3)
        for j in range(5):
            P=y7_blade(j,zf,t)
            for i in range(9):
                v=rg.uniform(.25,.93); p=P[int(v*14)]; s_=rg.uniform(.07,.17)*sm((u-.05*i)/.7)
                if s_>.01: ball((p[0]+rg.uniform(-.10,.10),p[1]-.12,p[2]),s_,M('#a9dcf5',.03,0,.22),(1,.8,1))
            if j==0: p=P[12]; w8_jvap((p[0]-.05,p[1]-.45,p[2]-.25),.44*max(.05,sm(u/.7)),1)
        k4_tags(t,(('이슬',CY7('새벽 풀잎')+.35,99,0,4.3,Y7B,170),)); cam((-.25+.5*sm(u/2.5),-17.0,1.0),(0,0,.1),56)
    else:                                                 # 예고 : 구름
        u=t-s0(6)+.3; w8_sky(); k4_cl=(.97,.98,1); rg=random.Random(6)
        for i in range(34): a=rg.uniform(0,6.28); q=rg.random()**.6; ball((3.3*q*math.cos(a),4+rg.uniform(-1,1),1.7+1.15*q*abs(math.sin(a))*1.3-.25),rg.uniform(.65,1.15),M(k4_cl,.9,0,.30))
        w8_jvap((.2*math.sin(t*1.5),-2.0,lerp(-3.0,-1.0,sm(u/2.2))),.46,0); k4_tags(t,(('?',CY7('*어떻게*')+.1,99,0,2.0,Y7Y,250),)); cam((-.25+.5*sm(u/2.8),-17.0,.9),(0,0,0),56)
SC['air7']=dict(f=air7)
# <<< air7
# >>> sea5
# ================= 수권 5 염류와 염분 : 사해. 누워서 책 읽는 사람, 같은 양의 물 속 염류 알갱이. PARKTICLE 은 염류 알갱이 =================
V5Y='#ffd60a'; V5B='#8fdcff'; V5S='#ffffff'
def CV5(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def v5_wave(t,zs,a=1.0): return lambda x,y:zs+a*(.05*np.sin(x*1.3+t*1.8+y*.5)+.03*np.sin(x*2.7-t*2.3+y*.9))
def v5_sky(t,zs):                                          # 사해 : 모래빛 산과 하늘
    nolink((.40,.44,.46))
    def f(A,L): r=ramp(A,L,zfac(A,L,-2,17),((0,(1.0,.86,.66)),(.30,(.62,.84,.92)),(1,(.10,.42,.80)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.9; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-80,60,-40),(80,60,-40),(80,60,50),(-80,60,50)],emi('v5k',f)); rg=random.Random(4); xs=np.linspace(-44,44,150)
    for j,(y,h,c1,c2) in enumerate(((52,7.0,'#b98a72','#d3a98c'),(44,4.6,'#a9694a','#c98c62'))):
        H=lambda x:zs-.3+h*(.62+.20*np.sin(x*.16+j*2)+.13*np.sin(x*.41+j)+.05*np.sin(x*1.1+j*3)); vs=[(x,y,zs-3) for x in xs]+[(x,y+2,float(H(x))) for x in xs]; q=len(xs); me=bpy.data.meshes.new('mt'); me.from_pydata(vs,[],[(i,i+1,q+i+1,q+i) for i in range(q-1)]); ob('mt',me,m=T_('v5m%d'%j,c1,c2,.35,.85,.95,0,.5))
    area((-6,-8,10),5,780,(1,.94,.82),(0,0,0)); area((7,-7,5),5,320,(.74,.90,1),(0,0,0)); area((2,12,9),6,500,(1,.90,.72),(0,0,0))
def v5_sea(t,zs,x0=-16,x1=16,c=((.02,.26,.34),(.05,.50,.58),(.22,.76,.78)),yf=-2.4,yb=40,top=True,nm='d',zb=-30):   # 물 : 표면과 비치는 앞쪽 단면
    wv=v5_wave(t,zs); xs=np.linspace(x0,x1,max(40,int((x1-x0)*8))); q=len(xs)
    if top:
        m,n,b,A,L=nodes('v5w'); no=A('ShaderNodeTexNoise'); no.noise_dimensions='4D'; no.inputs['Scale'].default_value=1.4; no.inputs['Detail'].default_value=5; no.inputs['W'].default_value=t*.35; g=A('ShaderNodeNewGeometry'); mp=A('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.5,1); L(g.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],no.inputs['Vector']); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.4; bp.inputs['Distance'].default_value=.2; L(no.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); b.inputs['Base Color'].default_value=(.02,.30,.36,1); b.inputs['Roughness'].default_value=.10
        ys=np.r_[np.linspace(yf,4,36),np.geomspace(4.3,yb,34)]; grid(-46,46,ys,260,wv,m).visible_shadow=False
    zt=wv(xs,yf); vs=[(x,yf,zb) for x in xs]+[(x,yf,float(z)) for x,z in zip(xs,zt)]
    def fr(A,L): r=ramp(A,L,zfac(A,L,zs-6.5,zs+.3),((0,c[0]),(.5,c[1]),(1,c[2]))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.80; L(r.outputs[0],e.inputs[0]); mx=A('ShaderNodeMixShader'); mx.inputs[0].default_value=.72 if top else .60; L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    me=bpy.data.meshes.new('fr'); me.from_pydata(vs,[],[(i,i+1,q+i+1,q+i) for i in range(q-1)]); ob('fr',me,m=emi(('v5f',nm,round(zs,2),top),fr)).visible_shadow=False
    curve([(x,yf-.02,float(z)) for x,z in zip(xs,zt)],.045,M((.85,1,1),.2,0,1.2))
def v5_man(x,y,z,s,t,book=1,c='#e8503a'):                  # 물 위에 누운 사람 (머리는 왼쪽)
    sk=M('#e3ab80',.6); sw=M(c,.7); P=lambda a,b,d:(x+a*s,y+b*s,z+d*s)
    o=ob('by',sph(1,sk,(1.02,.46,.40)),P(0,0,0)); o.scale=(s,)*3; o=ob('bs',sph(1,sw,(.58,.49,.43)),P(.88,0,-.01)); o.scale=(s,)*3
    for k in(-1,1):
        kn=.20 if k>0 else .02; w=.05*math.sin(t*1.6+k); cyl(P(1.05,.2*k,0),P(1.95,.24*k,kn),.20*s,sk); cyl(P(1.95,.24*k,kn),P(2.85,.24*k,.08+w),.16*s,sk); ball(P(1.95,.24*k,kn),.19*s,sk); ob('ft',sph(.19*s,sk,(.62,.75,1.35)),P(2.95,.24*k,.22+w))
    hd=P(-1.42,0,.20); cyl(P(-.85,0,.06),hd,.19*s,sk); ball(hd,.46*s,sk); ob('hr',sph(.49*s,M('#3a2418',.7),(1,1,1)),P(-1.52,.05,.15)); ball(P(-1.12,0,.62),.07*s,sk)
    cyl(P(-1.30,-.44,.44),P(-1.02,-.44,.56),.13*s,M('#15181d',.2,.2)); curve([P(-1.30,-.44,.44),P(-1.62,-.40,.24)],.030*s,M('#15181d',.3)); curve([P(-1.06,-.40,.20),P(-1.00,-.42,.28),P(-.98,-.42,.38)],.030*s,M('#8a3a2a',.6))
    if book:
        for k in(-1,1): el=P(-.55,.42*k,.72); ha=P(-.78,.26*k,1.32); cyl(P(-.62,.42*k,.18),el,.125*s,sk); cyl(el,ha,.11*s,sk); ball(el,.125*s,sk); ball(ha,.14*s,sk)
        for k in(-1,1): box((.07*s,.62*s,.86*s),P(-.80+.05,.30*k,1.62),M('#2f6fd0',.6),.02,None,(0,-.42,.28*k)); box((.07*s,.56*s,.80*s),P(-.86+.05,.29*k,1.60),M('#fbf7ea',.7),.01,None,(0,-.42,.28*k))
    else:
        for k in(-1,1): cyl(P(-.45,.42*k,.10),P(.65,.56*k,.06),.13*s,sk); ball(P(.70,.56*k,.06),.14*s,sk)
def v5_grain(p,r,i=0): box((r*1.5,)*3,p,M('#ffffff',.25,0,.55),r*.18,None,(i*.7,i*1.3,i*.4))
def v5_tank(x,zf,w,h,t,n,k=1,seed=1,nm='a',jk=-1,lv=.86,r=.085,c=((.03,.30,.52),(.08,.48,.70),(.30,.74,.86)),show=1):   # 같은 크기 물통에 염류 알갱이 n 개
    gl=M((.84,.96,1),.1,0,.8); zs=zf+h*lv
    for X in(-w,w): cyl((x+X,-1.5,zf),(x+X,-1.5,zf+h),.06,gl); cyl((x+X,1.0,zf),(x+X,1.0,zf+h),.04,gl)
    for z in(zf,zf+h):
        cyl((x-w,1.0,z),(x+w,1.0,z),.04,gl); cyl((x-w,-1.5,z),(x+w,-1.5,z),.06,gl)
        for X in(-w,w): cyl((x+X,-1.5,z),(x+X,1.0,z),.04,gl)
    quad([(x-w,1.0,zf),(x+w,1.0,zf),(x+w,1.0,zs),(x-w,1.0,zs)],M(c[1],.5,0,.55)); v5_sea(t,zs,x-w,x+w,c,-1.45,1,False,nm,zf)
    rg=random.Random(seed); pos=[]
    nx=max(3,int(math.sqrt(n*w*2/(h*lv)))); nz=-(-n//nx)
    for i in range(n):
        a=(i%nx+.5+rg.uniform(-.38,.38))/nx; b=(i//nx+.5+rg.uniform(-.38,.38))/nz; px=x-w+.15+(2*w-.3)*a+.05*math.sin(t*1.2+i); pz=zf+.15+(h*lv-.35)*b+.05*math.cos(t*1.0+i*1.7); py=rg.uniform(-1.9,-1.5); q=min(1,max(0,show*1.6-.6*(i%13)/13))
        if q<=.02: continue
        if i==jk: continue
        v5_grain((px,py,pz),r*q,i)
def v5_lab(t,zf):                                          # 물통을 놓은 사해 물가 (소금 바위)
    v5_sky(t,zf+1.0); m,n,b,A,L=nodes('v5x'); b.inputs['Base Color'].default_value=(.05,.42,.48,1); b.inputs['Roughness'].default_value=.12; quad([(-60,7,zf+.1),(60,7,zf+.1),(60,58,zf+.1),(-60,58,zf+.1)],m); box((60,11,.5),(0,2.6,zf-.25),T_('v5s','#d9cdb4','#f6efe0',1.5,.7,.9,0,.5),.06); box((60,.4,20),(0,-3.0,zf-10.3),T_('v5t','#7d654c','#a08564',1,.8,.95,0,.3),.04); rg=random.Random(2)
    for i in range(30): ob('sr',sph(rg.uniform(.15,.5),M('#fbf8f0',.6),(1.3,.9,.6)),(rg.uniform(-9,9),rg.uniform(5.2,7.8),zf+.05))
def sea5(t):
    if t<s0(2)-.2:                                        # 누워서 책 읽기
        zs=-1.9; v5_sky(t,zs); bob=.07*math.sin(t*1.8); tl=.03*math.sin(t*1.5); v5_man(-.35,-1.1,zs+.18+bob,1.22,t); v5_sea(t,zs); quad([(-20,1.5,-40),(20,1.5,-40),(20,1.5,zs-.15),(-20,1.5,zs-.15)],M((.02,.36,.44),.6,0,.5)); T1=.84; TB=CV5('누워서'); tgt=(.55,-1.5,zs+1.0+bob)
        rg=random.Random(7)
        for i in range(16): x=rg.choice((-1,1))*rg.uniform(3.4,9); ob('sr',sph(rg.uniform(.2,.6),M('#fbf8f0',.6),(1.4,.9,.5)),(x,rg.uniform(7,15),zs+.05))
        q=opening(t,(-2.35,-6,2.72),.0128,tgt,T1,.36)
        if q: jball(q[0],q[1],q[2],0)
        else: f=t-T1; jball((tgt[0]+.06*math.sin(t*1.5),tgt[1],tgt[2]+.35*abs(math.sin(f*5))*math.exp(-f*2.2)),.36,.12*math.sin(t*1.5),0); puff((tgt[0],tgt[1]-.4,tgt[2]),.5,f/.5)
        k4_tags(t,(('둥둥~',.95,TB-.05,2.9,.45,V5B,124),('왜 뜰까?',s0(1)+.35,99,0,2.05,V5Y,140)))
        cam((-.25+.5*sm(t/5),-17.0,1.2),(0,0,.1),56)
    elif t<s0(4)-.25:                                     # 1000 g 속 알갱이 : 35 → 사해는 300 넘게
        zf=-3.1; u=t-s0(2)+.2; TB=CV5('보통 바닷물'); TN=CV5('이 숫자가'); TD=s0(3); T3=CV5('*300 g*'); v5_lab(t,zf); k_=ease(t,TD-.15,TD+.4); x=lerp(0,-2.65,k_); w=lerp(2.5,2.15,k_); sh=ease(t,s0(2)+.25,TB+1.2)
        v5_tank(x,zf,w,4.3,t,35,seed=3,nm='o',jk=17,show=sh)
        jx=(x+.4+.1*math.sin(t*1.3),-2.1,zf+1.9+.1*math.cos(t*1.1)); jball(jx,.30,t*.3,0)
        if k_>.05: v5_tank(lerp(8,2.65,k_),zf,2.15,4.3,t,340,seed=5,nm='d',show=ease(t,T3-.1,T3+.9),r=.080)
        k4_tags(t,(('염류',s0(2)+.45,TB-.05,0,2.9,V5Y,160),('바닷물 1000 g',TB+.15,TD-.2,0,1.85,V5B,104),('염류 약 35 g',TB+1.2,TN-.05,0,3.2,V5S,130),('염분 약 35 psu',TN+.2,TD-.2,0,3.2,V5Y,130),('보통 바다',TD+.25,99,-2.65,1.85,V5B,96),('사해',TD+.35,99,2.65,1.85,'#ffcf9a',110),('35 g',TD+.5,99,-2.65,3.0,V5S,130),('300 g 넘게!',T3+.3,99,2.45,3.0,V5Y,112)))
        cam((-.25+.5*sm(u/9),-17.0,1.2),(0,0,.1),56)
    elif t<s0(5)-.25:                                     # 나가는 강이 없다 → 물만 증발
        u=t-s0(4)+.25; TE=CV5('햇볕에'); TS=CV5('*염류*는'); TZ=CV5('아주 *짜진'); z0=1.0; zs=lerp(.35,-1.15,sm((t-TE)/(TZ+.5-TE))); v5_sky(t,z0); xs=np.linspace(-9,9,160); basin=lambda x:z0+.15*np.sin(x*.8)-4.3*np.exp(-(np.abs(x)/3.4)**4); vs=[(x,-1.2,-30) for x in xs]+[(x,-1.2,float(basin(x))) for x in xs]+[(x,7,float(basin(x))+.1) for x in xs]; q=len(xs); me=bpy.data.meshes.new('bs'); me.from_pydata(vs,[],[(i,i+1,q+i+1,q+i) for i in range(q-1)]+[(q+i,q+i+1,2*q+i+1,2*q+i) for i in range(q-1)]); ob('bs',me,m=T_('v5e','#8a5f3e','#bb8a5c',.8,.8,.95,0,.35))
        curve([(x,-1.25,float(basin(x))+.02) for x in xs],.05,M('#f1dfbd',.7)); xw=[x for x in xs if basin(x)<zs]; xa,xb=xw[0],xw[-1]; vs=[(x,-1.15,float(basin(x))) for x in xw]+[(x,-1.15,zs+.04*math.sin(x*2+t*2)) for x in xw]; q=len(xw); me=bpy.data.meshes.new('wt'); me.from_pydata(vs,[],[(i,i+1,q+i+1,q+i) for i in range(q-1)]); ob('wt',me,m=M((.06,.46,.60),.15,0,.55)); curve([(x,-1.3,zs+.04*math.sin(x*2+t*2)) for x in xw],.045,M((.85,1,1),.2,0,1.2)); quad([(xa,-1.1,zs),(xb,-1.1,zs),(xb,6.5,zs),(xa,6.5,zs)],M((.06,.46,.56),.10,0,.25))
        rg=random.Random(8); n=70
        for i in range(n):                                 # 알갱이 수는 그대로
            a=rg.uniform(-.93,.93); b=rg.uniform(.06,.93); d=rg.uniform(-1.7,-1.35); xx=a*min(-xa,xb)*(1-.28*(1-b)); lo=float(basin(xx))+.15; zz=lo+(zs-.18-lo)*b
            if zz>lo-.02: v5_grain((xx+.04*math.sin(t+i),d,zz+.04*math.cos(t*1.1+i)),.082,i)
        jball((.35+.1*math.sin(t*1.2),-1.9,lerp(-1.3,-2.0,(0.35-zs)/1.5)),.30,t*.3,0); k_=ease(t,TE-.1,TE+.3)
        sp=(3.4,8,6.1-.0); ball((3.5,10,5.0),.95,M((1,.80,.28),.5,0,2.4)); halo((3.5,10.4,5.0),3.0,(1,.72,.25),1.1,'v5h')
        if t>TE: 
            for i in range(20):                            # 수증기
                v=((t-TE)*.42+i*.137)%1
                if (t-TE)*.42+i*.137<1 and i*.137>(t-TE)*.42+.3: continue
                x=-2.4+4.8*((i*.618)%1)+.15*math.sin(t*2+i); ball((x,-1.5,zs+.1+3.2*v),.12*math.sin(math.pi*min(1,v*1.0))**.5+.005,M('#9bdcff',.2,0,.9))
        if t<TE+.1:                                        # 나가는 강 없음
            k2=ease(t,s0(4)+.45,s0(4)+.8)*(1-ease(t,TE-.1,TE+.1))
            if k2>.03: arrow((2.9,-2.1,2.0),(2.9+1.7*k2,-2.1,2.0),M('#4fb4ff',.4,0,.8),.11); rx=M('#ff3b30',.4,0,1.3); cyl((3.25,-2.4,1.6),(3.25+.8*k2,-2.4,1.6+.8*k2),.08,rx); cyl((3.25,-2.4,2.4),(3.25+.8*k2,-2.4,2.4-.8*k2),.08,rx)
        k4_tags(t,(('나가는 강이 없다',s0(4)+.6,TE-.05,0,3.3,V5S,120),('물만 증발!',TE+.15,TS-.05,-.9,3.3,V5B,130),('염류는 그대로',TS+.15,TZ-.02,-1.0,3.3,V5S,112),('점점 짜진다!',TZ+.1,99,-.9,3.3,V5Y,136)))
        cam((-.25+.5*sm(u/6),-17.0,1.0),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 같은 사람, 다른 물
        u=t-s0(5)+.25; zf=-3.1; TR=CV5('물의 *밀도*'); TU=CV5('몸이'); v5_lab(t,zf); h=3.7; lv=.80; zs=zf+h*lv
        for x,d,n,nm,sd in((-2.65,-.22,30,'o',3),(2.65,-.02,300,'d',5)):
            b=.05*math.sin(t*1.8+x); v5_man(x-.42,-.5,zs+d+b,.60,t,1,'#e8503a'); v5_tank(x,zf,2.15,h,t,n,seed=sd,nm=nm+'f',lv=lv,r=.078)
        jball((3.9,-2.2,zs+.05),.30,t*.3,0)
        k4_tags(t,(('보통 바다',s0(5)+.1,99,-2.65,zf+.55,V5B,104),('사해',s0(5)+.15,99,2.65,zf+.55,'#ffcf9a',116),('염류가 많이 녹을수록',s0(5)+.35,TR-.05,0,4.0,V5S,112),('물의 밀도가 크다',TR+.1,TU-.05,0,4.0,V5S,124),('더 잘 뜬다!',TU+.1,99,0,4.0,V5Y,150)))
        if t>TU: k=ease(t,TU+.1,TU+.5); arrow((2.0,-2.6,zs+1.25),(2.0,-2.6,zs+1.25+1.0*k),M('#ffd60a',.4,0,.9),.11)
        cam((-.25+.5*sm(u/4),-17.0,1.2),(0,0,.1),56)
    else:                                                 # 예고 : 동해와 황해
        u=t-s0(6)+.3; zf=-2.4; v5_lab(t,zf); TQ=CV5('어느 바다가')
        v5_tank(-2.65,zf,2.1,3.6,t,0+1,seed=3,nm='e',jk=0,c=((.01,.10,.34),(.03,.22,.55),(.16,.52,.80))); v5_tank(2.65,zf,2.1,3.6,t,1,seed=5,nm='y',jk=0,c=((.16,.30,.28),(.34,.50,.40),(.58,.72,.56)))
        k4_tags(t,(('동해',s0(6)+.35,99,-2.65,zf+1.6,V5S,136),('황해',s0(6)+.75,99,2.65,zf+1.6,V5S,136),('?',TQ+.1,99,0,3.2,V5Y,250))); jball((0,-2.0,zf+.36),.36,0,0); cam((-.25+.5*sm(u/2.8),-17.0,1.2),(0,0,.1),56)
SC['sea5']=dict(f=sea5)
# <<< sea5
def _cuts():
    if EP=='elec6': return [6.7,15.2,22.1,26.55,31.4]
    if EP=='force6': return [s0(2)-.2,s0(5)-.25,s0(6)-.25,s0(8)-.35]
    if EP=='gas3': return [s0(2)-.2,s0(4)-.35,s0(7)-.3,s0(8)-.35]
    if EP=='heat3': return [s0(2)-.2,s0(6)-.35,s0(7)-.35]
    if EP=='life2': return [s0(2)-.2,s0(4)-.3,s0(5)-.1,s0(6)-.3,s0(7)-.35]
    if EP=='solar7': return [s0(2)-.2,s0(3)-.25,s0(4)-.25,s0(6)-.3,s0(7)-.35]
    if EP in('prop3','anim6'): return [s0(2)-.2,s0(4)-.3,s0(5)-.3,s0(6)-.3,s0(7)-.3]
    if EP=='plant1': return [s0(2)-.2,s0(3)-.2,s0(6)-.3,s0(7)-.3]
    if EP=='star4': return [s0(2)-.2,s0(3)-.25,s0(4)-.3,s0(5)-.3,s0(6)-.3]
    if EP=='crust6': return [s0(2)-.2,s0(3)-.25,s0(4)-.25,s0(5)-.25,s0(6)-.25,s0(7)-.25,s0(8)-.3]
    if EP=='elem4': return [s0(2)-.2,s0(3)-.3,s0(4)-.25,s0(6)-.3,s0(7)-.3]
    if EP in('motion3','react6','cloud8','ocean7','gene9','reflex8'): return [s0(2)-.2,s0(3)-.3,s0(4)-.3,s0(5)-.3,s0(6)-.3]
    if EP=='gas5': return [s0(2)-.2,s0(3)-.2,s0(4)-.25,s0(5)-.25,s0(6)-.3]
    if EP=='heat7': return [s0(2)-.2,s0(4)-.2,s0(5)-.25,s0(6)-.25]
    if EP=='life6': return [s0(2)-.2,s0(3)-.2,s0(4)-.25,CL('*곰팡이*')-.1,s0(5)-.25,s0(6)-.3]
    if EP=='solar8': return [s0(2)-.2,s0(3)-.2,s0(4)-.25,s0(5)-.3,s0(6)-.3]
    if EP=='state2': return [s0(2)-.2,s0(3)-.25,s0(4)-.25,s0(5)-.25,s0(6)-.3]
    if EP=='elec2': return [s0(2)-.2,s0(3)-.2,s0(5)-.25,s0(6)-.3]
    if EP=='light7': return [s0(2)-.2,s0(3)-.2,s0(5)-.25,s0(6)-.3]
    if EP=='prop1': return [s0(2)-.2,s0(4)-.2,s0(5)-.25,s0(6)-.3]
    if EP=='anim2': return [s0(2)-.2,s0(5)-.25,s0(6)-.3]
    if EP=='plant3': return [s0(2)-.2,s0(3)-.2,s0(4)-.2,s0(5)-.25,s0(6)-.3]
    if EP=='star5': return [s0(2)-.2,s0(3)-.2,s0(4)-.2,s0(5)-.25,s0(6)-.3]
    if EP=='crust9': return [s0(2)-.2,s0(4)-.2,s0(5)-.25,s0(6)-.3]
    if EP=='elem6': return [s0(2)-.2,s0(3)-.2,s0(4)-.2,s0(5)-.25,s0(6)-.3]
    if EP=='work4': return [s0(2)-.2,s0(3)-.2,s0(4)-.2,s0(5)-.25,s0(6)-.3]
    if EP=='react5': return [s0(1)-.15,s0(2)-.2,s0(3)-.25,s0(4)-.25,s0(6)-.3]
    if EP=='air7': return [s0(2)-.2,s0(3)-.25,s0(4)-.25,next(a for c,a,b in TM['C'] if c.startswith('새벽 풀잎'))-.15,s0(6)-.3]
    if EP=='sea5': return [s0(2)-.2,s0(4)-.25,s0(5)-.25,s0(6)-.3]
    if EP=='force7': return [s0(2)-.2,s0(3)-.3,s0(4)-.3,C7('*관람차*')-.1,s0(5)-.3,s0(6)-.3]
    if EP=='light5': return [s0(2)-.2,s0(5)-.35,s0(6)-.3,s0(7)-.35]
    assert EP=='state5',EP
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
_ov={}; BL=1 if EP in('heat3','solar7','force6','gas3','elec6','state5') else .16; LOGO=ROOT+'brand/'
def overlay(n,w,h):
    if n not in _ov: _ov[n]=fit(px((LOGO if n.startswith(('logo','with')) else ROOT+EP+'/text/')+n+'.png'),w,h)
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
    if PVM: a=paint(a)
    if TAGS or RINGS or LEAD: a=marks(np.ascontiguousarray(a))
    if t>=TEND: a=endtext(a,t-TEND)
    for n,t0,t1 in CAP:
        if n=='logo1' and OPEN: t0=max(t0,1.12)
        if t0<=t<t1:
            o=overlay(n,w,h)
            if n=='logo2' and EP=='anim6': o=np.roll(o,-round(.305*w),1)      # 사람 머리와 폐를 피해 왼쪽 위로
            al=o[...,3:]*min(1,(t-t0)/.10+.25); a=a*(1-al)+o[...,:3]*al
    im=bpy.data.images.new('o',w,h); im.colorspace_settings.name='Non-Color'; f=np.ones((h,w,4),np.float32); f[...,:3]=a; im.pixels.foreach_set(f.ravel()); im.filepath_raw=out; im.file_format='PNG'; im.save(); bpy.data.images.remove(im)
def flat(out,t0,t):                                # 뮤즈와 같은 엔딩 : 로고·슬로건·도장 (3D 없이 바로)
    h=W*16//9; o=fit(px(LOGO+'end.png'),W,h)[...,:3]; bg=np.array([11,17,32],np.float32)/255; u=sm((t-t0)/.25); a=bg+(o-bg)*u
    im=bpy.data.images.new('o',W,h); im.colorspace_settings.name='Non-Color'; f=np.ones((h,W,4),np.float32); f[...,:3]=a; im.pixels.foreach_set(f.ravel()); im.filepath_raw=out; im.file_format='PNG'; im.save(); bpy.data.images.remove(im)
# ---------- 재국님 표시 : 소개영상의 주황색 공. 굴러 나와 실험에 끼고, 마지막에 jaeverse 과학 옆에 멈춘다 ----------
def engrave(e,size,f,lit=1):                         # p⃗ 각인 : 어떤 겉면에든 감아 붙인다. f(가로,세로)->자리
    k=('eng',round(lit,2))
    if k not in _m:
        m=bpy.data.materials.new('eng'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; tx=n.nodes.new('ShaderNodeTexImage'); tx.image=bpy.data.images.load(LOGO+'p.png',check_existing=True); tx.extension='CLIP'; tx.interpolation='Cubic'
        b.inputs['Base Color'].default_value=(1,.80,.60,1); b.inputs['Roughness'].default_value=.35; b.inputs['Emission Color'].default_value=(1,.66,.38,1); b.inputs['Emission Strength'].default_value=2.0*lit; n.links.new(tx.outputs['Alpha'],b.inputs['Alpha']); _m[k]=m
    n_=17; vs=[tuple(f((i/(n_-1)-.5)*size,(j/(n_-1)-.5)*size)) for j in range(n_) for i in range(n_)]; me=bpy.data.meshes.new('en'); me.from_pydata(vs,[],[(j*n_+i,j*n_+i+1,(j+1)*n_+i+1,(j+1)*n_+i) for j in range(n_-1) for i in range(n_-1)]); uv=me.uv_layers.new()
    for l in me.loops: uv.data[l.index].uv=((l.vertex_index%n_)/(n_-1),(l.vertex_index//n_)/(n_-1))
    me.shade_smooth(); o=ob('en',me,m=_m[k],parent=e); o.visible_shadow=False; return o
def onball(r,el=.62):                              # 공 겉면 (앞쪽 위)
    def f(a,b):
        t=el+b/r; q=a/r; return (r*1.006*math.sin(q),-r*1.006*math.cos(q)*math.cos(t),r*1.006*math.cos(q)*math.sin(t))
    return f
def jball(p,r,spin=0,az=0,tilt=.35,parent=None):
    e=bpy.data.objects.new('jb',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=(0,spin,az)
    if parent: e.parent=parent
    k=('jball',)
    if k not in _m:
        m=mat('jball',(.95,.155,.012),.20,0,(1,.13,.01),.30); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value=.8; b.inputs['Coat Roughness'].default_value=.05; _m[k]=m
    ob('jb',sph(r,_m[k]),parent=e); q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+tilt,.25,0); curve([(r*1.004*math.cos(a),r*1.004*math.sin(a),0) for a in np.linspace(0,2*math.pi,73)[:-1]],r*.026,M((1,.72,.45),.4,0,4.2),True,q); engrave(e,r*1.05,onball(r)); return e
def roll(x0,x1,t,a,b,r):                           # 굴러와 멈춤 : 위치와 구른 각도
    u=max(0,min(1,(t-a)/(b-a))); e=1-(1-u)**2.2; x=x0+(x1-x0)*e; return x,(x-x0)/r
AU=8                                               # 화살표와 p 사이 틈
EL=5.2                                             # 엔딩 길이(초)
P_PATH="M37.8 -49Q35.4 -49 32.45 -45.7Q29.5 -42.4 26.5 -36.8Q23.5 -31.2 20.8 -24.1Q18.1 -17 16.3 -9.4L18.1 -20Q22.1 -31.9 25.8 -39.1Q29.5 -46.3 33.4 -49.6Q37.3 -52.9 41.6 -52.9Q46.7 -52.9 49.65 -49.25Q52.6 -45.6 52.6 -38.4Q52.6 -33.8 51.35 -28.45Q50.1 -23.1 47.65 -17.85Q45.2 -12.6 41.6 -8.2Q38 -3.8 33.4 -1.2Q28.8 1.4 23.1 1.4Q20.1 1.4 17.65 -0.2Q15.2 -1.8 14.2 -4.7L15 -6.6Q16.3 -3.6 17.95 -2.35Q19.6 -1.1 21.8 -1.1Q25 -1.1 28 -3.65Q31 -6.2 33.55 -10.5Q36.1 -14.8 38.05 -20Q40 -25.2 41 -30.5Q42 -35.8 42 -40.4Q42 -45 40.9 -47Q39.8 -49 37.8 -49ZM22.1 -66.4Q25.1 -66.6 27.9 -67Q30.7 -67.4 33.2 -68.3L11.3 8.4Q10 12.9 12.3 14.45Q14.6 16 19.3 16L18.7 18.1Q16.6 18 12.7 17.85Q8.8 17.7 4.5 17.7Q1.1 17.7 -2.4 17.85Q-5.9 18 -7.6 18.1L-7 16Q-3.4 16 -1.8 14.65Q-0.2 13.3 0.8 9.8ZM1.8 -35.5Q5.6 -39.3 8.95 -43.1Q12.3 -46.9 15.45 -52.1Q18.6 -57.3 21.8 -65.3L22.1 -63.7Q20 -56.8 17 -51.65Q14 -46.5 10.45 -42.3Q6.9 -38.1 2.9 -34.2Z"
def pvec(loc,s,m1=None,m2=None,flat=False,parent=None,dp=5,gl=1.0):  # 로고 p⃗ (원본 벡터) 를 3D 로
    e=bpy.data.objects.new('pv',None); S.collection.objects.link(e); e.location=loc; e.scale=(s,)*3; e.rotation_euler=(0 if flat else math.pi/2,0,0)
    import re
    c=bpy.data.curves.new('p','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=dp; c.bevel_depth=.6; c.bevel_resolution=2; c.resolution_u=5
    for sub in P_PATH.split('Z'):
        if not sub.strip(): continue
        n=[float(v) for v in re.findall(r'-?\d+\.?\d*',re.sub('[MLQ]',' ',sub))]; tk=re.findall(r'([MLQ])([^MLQ]*)',sub); pts=[]; cur=None
        for k,a in tk:
            v=[float(q) for q in re.findall(r'-?\d+\.?\d*',a)]
            if k in 'ML': cur=(v[0],-v[1]); pts.append(cur)
            else:
                for z in range(0,len(v),4):
                    q=(v[z],-v[z+1]); b=(v[z+2],-v[z+3]); pts+=[tuple((1-u)**2*cur[w]+2*u*(1-u)*q[w]+u*u*b[w] for w in(0,1)) for u in(.25,.5,.75,1)]; cur=b
        if math.dist(pts[0],pts[-1])<.05: pts=pts[:-1]
        sp=c.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=True
        for o_,q in zip(sp.points,pts): o_.co=(q[0]-25,q[1]-30,0,1)
    c.materials.append(m1 or M('#f1f5f9',.4,0,.85*gl)); o=bpy.data.objects.new('p',c); S.collection.objects.link(o); o.parent=e
    def f_(A,L): z=A('ShaderNodeEmission'); z.inputs[0].default_value=(0,.17,.85,1); z.inputs[1].default_value=.75; return z.outputs[0]
    b=emi('arrow',f_); bpy.context.view_layer.update(); PVM.append((loc,s,flat,dp)); o=ob('sh',boxmesh(52,6,2*dp,.8),(15.5-25,76.8+AU-30,0),b,e)
    vs=[(x-25,y-30,z) for z in(-dp,dp) for x,y in((60.6,76.8+AU),(35.6,86.4+AU),(35.6,67.2+AU))]; me=bpy.data.meshes.new('hd'); me.from_pydata(vs,[],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)]); ob('hd',me,m=b,parent=e); return e
PVM=[]; PVB=[]; BLUE_=np.array([56,189,248],np.float32)/255          # 정해진 로고 파랑 #38BDF8
def paint(a,fl=0):                                 # 3D 색 보정이 바꾸지 못하게, 다 그린 뒤 화살표 앞면에 정확한 색을 입힌다 (a: 아래가 먼저)
    from bpy_extras.object_utils import world_to_camera_view as wc
    h,w=a.shape[:2]; bpy.context.view_layer.update(); P2=lambda p:(lambda v:np.array([v.x*w,v.y*h]))(wc(S,S.camera,Vector(p)))
    for loc,s,flat,dp in PVM:
        if s<.002: continue
        q=lambda x,y:P2((loc[0]+(x-25)*s,loc[1]+(y-30)*s,loc[2]+dp*s) if flat else (loc[0]+(x-25)*s,loc[1]-dp*s,loc[2]+(y-30)*s)); m=np.zeros((h,w),np.float32); Y,X=np.mgrid[0:h,0:w].astype(np.float32)+.5
        for poly in([(-10.2,73.8+AU),(37,73.8+AU),(37,79.8+AU),(-10.2,79.8+AU)],[(35.6,67.2+AU),(60.6,76.8+AU),(35.6,86.4+AU)]):
            V=[q(*p) for p in poly]; c=np.full((h,w),9.,np.float32)
            for i in range(len(V)):
                A_,B_=V[i],V[(i+1)%len(V)]; d=B_-A_; c=np.minimum(c,((X-A_[0])*-d[1]+(Y-A_[1])*d[0])/max(1e-6,np.hypot(*d)))
            m=np.maximum(m,np.clip(c+.5,0,1))
        for p,r in PVB:
            C=P2(p); E_=P2(Vector(p)+S.camera.matrix_world.to_quaternion()@Vector((r,0,0))); rr=np.hypot(*(E_-C)); m*=np.clip(np.hypot(X-C[0],Y-C[1])-rr+.5,0,1)
        a=a*(1-m[...,None])+(BLUE_+(1-BLUE_)*.22*fl)*m[...,None]
    return a
PV=lambda loc,s,x,r,flat=False: (loc[0]+(x-25)*s,loc[1]+((46.8+AU)*s if flat else 0),loc[2]+((5*s+r) if flat else ((46.8+AU)+3)*s+r))     # 화살표 위의 점
def sq_(P,n,cyl_=False):                              # 공 → 네모 / 원통 으로 이어지는 모양
    P=P/np.linalg.norm(P,axis=1,keepdims=True); A_=np.abs(P)+1e-9
    d=((np.hypot(P[:,0],P[:,1]))**n+A_[:,2]**n)**(1/n) if cyl_ else (A_**n).sum(1)**(1/n); return P/d[:,None]
def morph(p,sz,u,c2,metal=.95,rough=.32,cyl_=False,rot=(0,0,0),line=1):   # u : 0 공 → 1 변신한 물건 (빛나는 줄은 남는다)
    import bmesh
    u=max(0,min(1,u)); n=2+u*u*22; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1); me=bpy.data.meshes.new('mo'); bm.to_mesh(me); bm.free(); k=len(me.vertices); V=np.empty(k*3,np.float32); me.vertices.foreach_get('co',V); V=sq_(V.reshape(k,3).astype(float),n,cyl_)*np.array(sz); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.shade_smooth(); me.update()
    a=np.array((.95,.155,.012)); b=np.array(hx(c2)); w=sm(u*1.15); g=math.exp(-((u-.5)/.28)**2); m=mat('mo',tuple(a+(b-a)*w),.2+(rough-.2)*w,metal*w,(1,.16,.015),.75*(1-w)+.45*g*(0<u<1)); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.8*(1-w)
    e=bpy.data.objects.new('mo',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=rot; ob('mo',me,m=m,parent=e)
    if line: glowline(e,sz,n,cyl_)
    if u<.45: engrave(e,sz[0]*1.05,onball(sz[0]),1-u*2)
    elif not cyl_: engrave(e,sz[0]*.62,lambda a,b:(a,-sz[1]*1.012,b+sz[2]*.44),1)
    return e
def glowline(e,sz,n,cyl_=False,z=0,r=None):
    A_=np.linspace(0,2*math.pi,97)[:-1]; q=np.c_[np.cos(A_),np.sin(A_),0*A_]; d=1 if cyl_ else (np.abs(q)**n+1e-12).sum(1)**(1/n); q=q/np.reshape(d,(-1,1))*np.array(sz)*1.006
    curve([(a,b,z) for a,b,_ in q],r or max(sz)*.026,M((1,.62,.32),.4,0,4.2),True,e)
def puff(p,r,u):                                   # 변신할 때 번쩍
    if 0<u<1:
        def f(A,L):
            lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; s_=A('ShaderNodeMath'); s_.operation='SUBTRACT'; s_.inputs[0].default_value=1; L(lw.outputs['Facing'],s_.inputs[1]); q=A('ShaderNodeMath'); q.operation='POWER'; q.inputs[1].default_value=2; L(s_.outputs[0],q.inputs[0]); z=A('ShaderNodeMath'); z.operation='MULTIPLY'; z.inputs[1].default_value=1.0*(1-u)**1.5; L(q.outputs[0],z.inputs[0]); e=A('ShaderNodeEmission'); e.inputs[0].default_value=(1,.42,.12,1); L(z.outputs[0],e.inputs[1]); a=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],a.inputs[0]); L(e.outputs[0],a.inputs[1]); return a.outputs[0]
        o=ob('pf',sph(r*(.7+1.1*u**.6),emi('pf%.3f'%u,f)),p); o.visible_shadow=False
        L_=bpy.data.lights.new('pl','POINT'); L_.energy=160*r*r*(1-u)**2; L_.color=(1,.45,.15); ob('pl',L_,(p[0],p[1]-r*1.5,p[2]))
def ride(x,r):                                     # 화살표 윤곽을 타는 공의 중심 높이 (화살대 3, 화살촉 9.6→0)
    X_=np.linspace(max(-10.2,x-r),min(60.6,x+r),241); h=np.where(X_<35.6,3.0,9.6*(60.6-X_)/25.0); return float((h+np.sqrt(np.maximum(0,r*r-(X_-x)**2))).max())
IT=.42                                             # 화살표를 떠나는 때
def opening(t,loc,s,tgt,tl,r1):                    # p⃗ 화살표에서 굴러 나와 떨어진다 → (자리, 크기, 구른 각도)
    r0=10.5*s; k=sm((t-1.0)/.25)
    if t<1.25: pvec((loc[0],loc[1],loc[2]+.25*k),s*(1-k)+1e-4,gl=1.0+.8*math.exp(-t*5))
    if t<IT: u=t/IT; x=-9+69*u**1.15; k_=min(1,.15+t/.10); return (loc[0]+(x-25)*s,loc[1],loc[2]+((46.8+AU)+ride(x,10.5*k_))*s),r0*k_,(x+9)*s/r0
    if t<tl:
        u=(t-IT)/(tl-IT); a=(loc[0]+35*s,loc[1],loc[2]+((46.8+AU)+ride(60,10.5))*s); z=a[2]+(tgt[2]-a[2])*u**1.9+.22*4*u*(1-u)*(1-u); v=max(0,(u-.16)/.84); return (a[0]+(tgt[0]-a[0])*sm(v)+26*s*(1-(1-min(1,u*2.6))**2)*(1-sm(v)),a[1]+(tgt[1]-a[1])*sm(v),z),r0+(r1-r0)*sm(v),69*s/r0+5*u
    return None
HIT=2.80
def tilefloor(t,z,x0,x1,y0,y1,c,p=.62):            # 검은 타일 바닥 : 공이 떨어지면 물결처럼 들썩인다
    random.seed(7); me=boxmesh(p*.93,p*.93,.3,.05,2); y=y0; u=t-HIT
    while y<y1:
        x=x0
        while x<x1:
            h=random.choice([0,0,0,.03,-.04,.07]); d=math.hypot(x-c[0],y-c[1]); w=math.exp(-((d-8*u)/.8)**2)*math.exp(-1.7*u) if u>0 else 0
            o=ob('t',me,(x,y,z-.15+h+.42*w),TILE); o.rotation_euler=(.35*w*(y-c[1])/(d+.3),-.35*w*(x-c[0])/(d+.3),0); x+=p
        y+=p
    m=bpy.data.meshes.new('gl'); m.from_pydata([(x0,y0,z-.28),(x1,y0,z-.28),(x1,y1,z-.28),(x0,y1,z-.28)],[],[(0,1,2,3)]); ob('gl',m,m=mat('gl',(0,0,0),1,0,(1,.25,.04),2.4+3*math.exp(-6*u)*(u>0)))
TILT=.30                                           # 글자판을 보는 쪽으로 살짝 세운다
def key(x,y,w,a,b,sz,t,t0,m=None,m2=None,sink=False):   # 뒤집히는 글자판 : 앞 a → 뒤 b
    u=max(0,min(1,(t-t0)/.42)); r=math.pi*sm(u); k=sm((t-t0-.34)/.36) if sink else 0; e=bpy.data.objects.new('k',None); S.collection.objects.link(e)
    e.location=(x,y,.40+1.0*math.sin(math.pi*u)-.62*k); e.rotation_euler=(TILT*(1-k)-r,0,0); box((w,w,.5),(0,0,0),(m2 if m2 and u>.5 else m) or DARK,.09,e)
    for ch,sg in((a,1),(b,-1)):
        if ch: q=text(ch,sz,(0,.02*sg,.26*sg),WHITE,.02,(0 if sg>0 else math.pi,0,0)); q.parent=e
def herm(t,K):                                     # (시각, 위치, 빠르기) 를 매끄럽게 잇기
    if t<=K[0][0]: return K[0][1]+K[0][2]*(t-K[0][0])
    for (a,x,v),(b,y,w) in zip(K,K[1:]):
        if t<=b: h=b-a; u=(t-a)/h; return (2*u**3-3*u*u+1)*x+(u**3-2*u*u+u)*h*v+(3*u*u-2*u**3)*y+(u**3-u*u)*h*w
    return K[-1][1]
# 화살대를 굴러 → 화살촉 턱을 낑낑 올라 → 꼭대기에서 넘어갈 듯 말 듯 → 넘어가 빗면을 타고 → 끝에서 뚝
ROLL=[(.14,-6,48),(.74,25.4,44),(1.10,34.3,9),(1.24,35.1,0),(1.44,32.4,0),(1.68,35.7,14),(2.25,64.3,54)]
def endball(t,loc,s,r):
    R_=r/s; at=lambda x:(loc[0]+(x-25)*s,loc[1],loc[2]+(46.8+AU+ride(x,R_))*s); T=HIT-2.25; a=at(64.3); b=at(63.8); vx=54*s; vz=(a[2]-b[2])/(.5/54); land=.72+r; g=2*(a[2]+vz*T-land)/T**2; c=(a[0]+vx*T,.10)
    if t<.14: p=at(-6); q=t/.14; return (p[0]-.35*(1-q),p[1],p[2]+1.5*(1-q*q)),-6*s/r,c
    if t<2.25: x=herm(t,ROLL); return at(x),x*s/r,c
    if t<HIT: q=t-2.25; return (a[0]+vx*q,a[1]+(c[1]-a[1])*(q/T)**1.3,a[2]+vz*q-.5*g*q*q),64.3*s/r+5*q,c
    P=[(c[0],c[1],land),(c[0]-.05,-1.0,.07+r),(c[0]-.12,-1.45,.07+r),(c[0]-.16,-1.62,.07+r)]; t0=HIT; sp=64.3*s/r+5*T
    for (A_,B_,d,h) in((P[0],P[1],.46,1.25),(P[1],P[2],.24,.30),(P[2],P[3],.30,0)):
        if t<t0+d: q=(t-t0)/d; return (A_[0]+(B_[0]-A_[0])*q,A_[1]+(B_[1]-A_[1])*q,A_[2]+(B_[2]-A_[2])*q+4*h*q*(1-q)),sp+1.2*q,c
        t0+=d; sp+=1.2
    return P[-1],sp,c
def ending(t):                                     # 세워 둔 p⃗ 화살표에서 공이 떨어져 빈 타일을 치면 → jaeverse
    s=.050; r=.50; loc=(-.80,3.1,.55+(30-(-18.10))*s); P,sp,c=endball(t,loc,s,r); tilefloor(t,0,-13,13,-9,34,c); yA,yB,yC=1.32,.10,-1.18; dl=lambda x,y:HIT+.055*math.hypot(x-c[0],y-c[1]); tk=HIT+.42; on=sm((t-tk)/.12); fl=1+2.0*math.exp(-max(0,t-tk)*6)*(t>tk)
    for i,ch in enumerate('jaeverse'): x=(i-3.5)*1.02; key(x,yB,.95,'',ch,.78,t,dl(x,yB)+.05)       # 빈 타일이 차례로 뒤집힌다
    og=mat('or',(.35+.65*on,.08+.15*on,.01+.02*on),.4,0,(1,.2,.02),.03+.36*on*fl)
    for i,ch in enumerate('과학'): x=(i-.5)*1.22; key(x,yC,1.15,'',ch,.85,t,HIT+.16+.07*(1-i),DARK,og)
    pvec(loc,s,dp=8); jball(P,r,sp,0); PVB.append((P,r*1.03)); L=bpy.data.lights.new('jl','POINT'); L.energy=70; L.color=(1,.35,.08); L.shadow_soft_size=.4; ob('jl',L,(P[0],P[1]-1.0,P[2]+.9))
    puff((c[0],c[1],.7),.55,(t-HIT)/.35); area((-4,-5,9),4,420,(.6,.72,1),(0,1,1)); area((3,6,9),3,260,(1,.6,.35),(0,1,2))
    k=sm((t-1.9)/1.5); el=math.radians(27+17*k); D=13.6+1.7*k-.35*sm(t/1.6)*(1-k); sh=.10*math.exp(-9*(t-HIT))*math.sin(60*(t-HIT)) if t>HIT else 0; g=(0,1.3-.5*k,2.35-1.15*k); cam((g[0],g[1]-D*math.cos(el),g[2]+D*math.sin(el)+sh),(g[0],g[1],g[2]+sh),50)
OPEN=EP in('force6','gas3','heat3','life2','elec6','solar7','state5','light5','prop3','anim6','plant1','star4','crust6','elem4','motion3','react6','cloud8','ocean7','gene9','reflex8','force7','gas5','heat7','life6','solar8','state2','elec2','light7','prop1','anim2','plant3','prop1','anim2','star5','crust9','elem6','work4','react5','air7','elem6','sea5')
def fit2(a,w,h):                                    # 부드러운 확대
    H,W_=a.shape[:2]; yi=np.clip((np.arange(h)+.5)*H/h-.5,0,H-1); xi=np.clip((np.arange(w)+.5)*W_/w-.5,0,W_-1); y0=yi.astype(int); x0=xi.astype(int); y1=np.minimum(y0+1,H-1); x1=np.minimum(x0+1,W_-1); fy=(yi-y0)[:,None,None]; fx=(xi-x0)[None,:,None]
    return ((a[y0][:,x0]*(1-fx)+a[y0][:,x1]*fx)*(1-fy)+(a[y1][:,x0]*(1-fx)+a[y1][:,x1]*fx)*fy).astype(np.float32)
def endtext(a,u):                                  # 궁금하게 · 이해하게 · 자기 것으로 (도·미·솔) + 도장
    h,w=a.shape[:2]; q=w/1080; o=fit(px(LOGO+'end.png'),w,h)[::-1,:,:3]; bg=np.array([11,17,32],np.float32)/255; a=np.ascontiguousarray(a[::-1]); y=lambda v:int(v*q)
    dk=np.clip((np.arange(h)/q-1130)/220,0,1); a*=(1-.62*dk*dk*(3-2*dk))[:,None,None]*1.0
    def put_(sy0,sy1,x0,x1,dy,v,z=1.27,g=1.05):
        s=o[y(sy0):y(sy1),y(x0):y(x1)]; s=fit2(s,int(s.shape[1]*z),int(s.shape[0]*z)); x0=540+(x0-540)*z if z>1 and sy0<1100 else x0-(x1-x0)*(z-1); m=np.clip(((s-bg).max(2,keepdims=True))/(1-bg.max())*g,0,1)*v; Y0=y(sy0+dy); d=a[Y0:Y0+s.shape[0],y(x0):y(x0)+s.shape[1]]; sh=1-.55*blur(m,4*q) if v>0 else 1; d[:]=d*sh*(1-m)+np.clip(s*(1.02 if g<2 else 1.5),0,1)*m
    for k,(x0,x1) in enumerate(((180,392),(392,606),(606,900))):
        v=sm((u-3.40-.28*k)/.18); 
        if v>0: put_(985,1075,x0,x1,262+16*(1-v),v)
    v=sm((u-4.24)/.20); wi=overlay('with',w,h)[::-1]; al=wi[...,3:]*v; a=a*(1-al)+wi[...,:3]*al
    if v>0: put_(1480,1580,730,1010,0,v,1.12,2.2)
    return a[::-1]
def gpu():
    p=bpy.context.preferences.addons.get('cycles')
    if not p: return 'CPU'
    p=p.preferences
    for k in('OPTIX','CUDA','HIP','ONEAPI','METAL'):
        try:
            p.compute_device_type=k; p.get_devices(); d=[x for x in p.devices if x.type==k]
            if d:
                for x in p.devices: x.use=(x.type==k)
                S.cycles.device='GPU'; S.cycles.denoising_use_gpu=True; return k+' '+d[0].name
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
        SH=0 if t<CUTS[0] or t>=TEND else -.105
        for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
        fil.clear(); _m.clear(); _s.clear(); PVM.clear(); PVB.clear(); TAGS.clear(); RINGS.clear(); LEAD.clear(); [setattr(x,'use_fake_user',False) for x in list(bpy.data.materials)+list(bpy.data.meshes) if x.name not in KEEP]
        bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
        bg=wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(.004,.006,.013,1); bg.inputs[1].default_value=1
        if t>=TEND:
            for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
            bg.inputs[0].default_value=(.004,.006,.013,1); bg.inputs[1].default_value=1; ending(t-TEND)
        else: SC[EP]['f'](t)
        raw=os.path.join(OUTD,'raw_%04d.png'%i); R.filepath=raw; bpy.ops.render.render(write_still=True)
        finish(raw,t,out+'.tmp.png'); os.replace(out+'.tmp.png',out); os.remove(raw); print('FRAME',i,round(time.time()-t0,1),flush=True)
KEEP={x.name for x in list(bpy.data.materials)+list(bpy.data.meshes)}
if __name__=='__main__': main()
