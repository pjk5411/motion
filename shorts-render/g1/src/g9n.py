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
