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
