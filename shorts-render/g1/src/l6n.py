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
