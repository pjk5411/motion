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
