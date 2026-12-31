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
