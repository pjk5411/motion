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
