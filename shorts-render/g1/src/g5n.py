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
