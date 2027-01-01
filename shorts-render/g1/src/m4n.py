# ================= 물질의 구성 4 원자의 구조 : 밤의 축구 경기장 → 원자 속 =================
def pball(p,r,kind,al=1,glow=0):                       # 양성자 · 중성자 · 전자. 색과 함께 기호를 적는다
    c,sg={'p':((.86,.085,.045),'+'),'n':((.34,.38,.45),''),'e':((.030,.30,.85),'−')}[kind]; g=round(glow*10)/10
    ball(p,r,mat('pb%s%.1f'%(kind,g),c,.26,0,c,(.12 if kind!='e' else .35)+1.1*g))
    if sg: o=text(sg,r*1.55,(p[0],p[1]-r*.93,p[2]+(r*.03 if sg=='+' else 0)),M('#ffffff',.5,0,1.5),r*.05)
def elec(p,r,u=1,spin=0,back=0):                       # PARKTICLE 의 역할 : 전자 (u : 0 주황 공 → 1 파란 전자)
    u=round(u*20)/20; c=tuple(round(lerp(a,b,u),3) for a,b in zip((.95,.155,.012),(.030,.30,.85))); e=bpy.data.objects.new('el',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=(0,spin,0)
    ob('eb',sph(r,mat('eb%.2f'%u,c,.22,0,c,.30+.08*u)),parent=e); q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.004*math.cos(a),r*1.004*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.030,M((1,.50,.16),.4,0,4.2),True,q)
    if u<.55: engrave(e,r*1.05,onball(r)); return e
    f,f0=onball(r*1.01,.16),onball(r,.16); engrave(e,r*1.08,lambda a,b:f0(a-.22*r,b+.10*r)); curve([f(.44*r+j*.050*r,-.36*r) for j in range(-4,5)],r*.072,M((1,1,1),.4,0,2.2),parent=e) ; return e          # 전자 기호 (−) 를 p 옆에
def epos(i,t,R,c=(0,0,0)):                             # 정해진 고리를 돌지 않는다 : 원자핵 둘레를 이리저리
    a=3.1*t+i*2.1+.9*math.sin(t*1.7+i*1.3); b=1.05*math.sin(t*2.3+i*2.4); r=R*(.72+.24*math.sin(t*2.9+i*2.6)); return (c[0]+r*math.cos(a)*math.cos(b),c[1]+r*.8*math.sin(a)*math.cos(b),c[2]+r*math.sin(b))
def trail(f,t,r,n=9,dt=.016,col=(.10,.45,1)):
    for j in range(1,n): p=f(t-j*dt); ball(p,r*(1-j/n)*.80,emi(('tr',round(j/n,2),col),lambda A,L,j=j:gelmix(A,L,col,.15*(1-j/n))))
def nuc4(p,s,np_,nn,t,glow=0,cnt=None):                 # 원자핵 : 빽빽하게 뭉친 양성자와 중성자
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
        g=glow if P_ and (cnt is None or pr.index(i)<cnt) else 0; pball(q,r*(1+.10*g),'p' if P_ else 'n',1,g)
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
                def f(s): v=ease(s,t2+.1,t2+1.0); w=max(0,s-t2); o=(3.4*math.sin(2.2*w+3.9),3.2+3*math.sin(1.7*w),2.3+1.6*math.sin(3.1*w+.4)); return tuple(lerp(a,b,v) for a,b in zip(p0,o))
                trail(f,t,R*.8); elec(f(t),lerp(R,.54,u),u)
        for i in(1,2):                                                                 # 다른 전자들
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
        nuc4(c,s,3,4,t,ease(t,a+3.0,a+3.4)*(.6+.4*math.sin(t*7))); halo((0,2.5,.35),3.6*z+.6,(1,.30,.16),.35,'nh')
        for i in(0,1,2):
            R=lerp(1.2,6.8,z); f=lambda s,i=i:epos(i,s*.8,R,c)
            if i==0: trail(f,t,.30); elec(f(t),lerp(.10,.40,z),1)
            else: trail(f,t,.26); pball(f(t),lerp(.10,.40,z),'e')
        k_=pop(t,a+2.35); al=1-ease(t,a+3.75,a+3.9)
        if k_ and al>0: tag('(+)전하',(0,-2.4,3.75),104,'#ff9d8f',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+4.10)
        if k_: tag('원자핵',(0,-2.4,3.75),124,'#ffd60a',min(1,k_),max(.05,k_))
        cam((.35*math.sin(t*.5),-17.2,.55),(0,0,.0),52,.5)
    elif t<s0(4)-.25:                                 # 둘레의 전자, 나머지는 빈 공간
        a=s0(3); w=t-a+.3; atombg(t); z=ease(t,a-.3,a+.9); c=(0,0,.55); R=lerp(6.8,3.0,z); nuc4(c,lerp(1.95,.42,z),3,4,t); halo((0,2.5,.55),3.9,(.10,.35,1),.12*z*(1-ease(t,a+2.5,a+3.3)),'ec')
        for i in(1,2): f=lambda s,i=i:epos(i,s,R,c); trail(f,t,.27); pball(f(t),.40,'e')
        f=lambda s:epos(0,s,R,c); trail(f,t,.30); p=f(t); elec(p,.40,1)
        k_=pop(t,a+1.0); al=1-ease(t,a+3.0,a+3.15)
        if k_ and al>0: tag('전자 (-)',(0,-3.4,4.15),112,'#9fd3ff',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+3.35)
        if k_: tag('대부분 빈 공간',(0,-3.4,4.15),108,'#ffd60a',min(1,k_),max(.05,k_)); LEAD.append(((-.75,-3.4,3.75),(-1.45,0,1.75),'#ffd60a',min(1,k_)))
        cam((.35*math.sin(t*.5),-17.2,.55),(0,0,.0),52,.5)
    elif t<s0(6)-.3:                                  # 양성자 수가 원소를 정한다
        a=s0(4); w=t-a+.25; atombg(t); b=s0(5)
        for x,n,nn,nm,T0 in((-2.35,3,4,'리튬',a+.15),(2.35,4,5,'베릴륨',a+1.40)):
            v=max(.02,pop(w,.02+.12*(x>0))); c=(x,0,1.05); cn=int(max(0,min(n,(t-T0)/.17))); g=1 if t<b else .55+.45*math.sin((t-b)*7); nuc4(c,1.02*min(1,v),n,nn,t,g,cn); halo((x,2.5,1.05),2.35,(.10,.35,1),.30,'e2')
            for i in range(n):
                f=lambda s,i=i:epos(i+(x>0)*1.7,s*.85,2.0,c); trail(f,t,.20)
                if x<0 and i==0: elec(f(t),.31,1)
                else: pball(f(t),.31,'e')
            if cn: tag('양성자 %d개'%cn,(x,-2.2,-1.45),78,'#ff9d8f',1)
            k_=pop(t,T0+(.85 if n==3 else .70))
            if k_: tag(nm,(x,-2.2,3.75),100,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,b+1.40)
        if k_: tag('양성자 수가 정해!',(0,-2.2,-2.55),100,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/5.6),-17.2,.6),(0,0,.0),52,.5)
    elif t<s0(7)-.3:                                  # 전자 하나가 떠나도 여전히 리튬
        a=s0(6); w=t-a+.3; atombg(t); c=(0,0,.55); nuc4(c,1.40,3,4,t,.85*ease(t,a+1.3,a+1.6)); halo((0,2.5,.55),2.9,(.10,.35,1),.30,'e3')
        def ep_(i,s): q=epos(i,s,2.8,c); return (q[0],q[1],q[2] if q[2]>c[2] else c[2]-(c[2]-q[2])*.46)    # 아래 글자 자리는 비켜 돈다
        for i in(1,2): f=lambda s,i=i:ep_(i,s); trail(f,t,.27); pball(f(t),.42,'e')
        def f(s): v=ease(s,a+.35,a+1.35); q=ep_(0,s); e_=(3.5+.12*math.sin(s*3),-1.2,3.75+.12*math.cos(s*2.3)); return tuple(lerp(x,y,v) for x,y in zip(q,e_))
        trail(f,t,.30); elec(f(t),.42,1); k_=pop(t,a+1.25)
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
