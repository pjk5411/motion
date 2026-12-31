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
