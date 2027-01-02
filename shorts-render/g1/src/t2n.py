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
