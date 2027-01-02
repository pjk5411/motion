# ================= 전기 2 정전기 유도 : 꼬마전구 걸린 파티 방. PARKTICLE 은 캔 속의 전자 =================
E2Y='#ffd60a'; E2R=(1,.10,.10); E2B=(.03,.22,1)
def CE(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def e2_room(t,zf=-3.5,k=1.0,tb=True):                              # 파티 방 : 벽, 깃발 줄, 꼬마전구, 식탁보
    nolink((.055,.030,.065)); box((44,.3,34),(0,8,6),T_('e2w','#5a2f63','#74407a',.6,.8,.95,0,.08),.02)
    if tb: box((44,9,.5),(0,1.0,zf-.25),T_('e2t','#f0dcc0','#fff3df',2,.6,.85,0,.08),.10); box((44,.3,9),(0,-3.45,zf-4.8),T_('e2t2','#d9b894','#eed3b2',1.2,.7,.9,0,.12,6,None,(2.2,1,.3)),.06); box((44,.34,.28),(0,-3.5,zf-.75),M('#e0563f',.6),.04)
    else: box((44,30,.3),(0,-3,-7.2),T_('e2f','#6a3a2a','#94563c',1,.4,.6,0,.1,7,None,(.3,2,2)),.02)
    cs=('#ff6b57','#ffd23e','#49c6b7','#7c9bff','#ff9bc2')
    for r,(z0,sg,y) in enumerate(((7.2,1.2,7.0),(3.6,1.0,7.4))):
        f=lambda x,z0=z0,sg=sg:z0-sg*math.cos(x*.42+r*1.4)*.6-.02*x*x*.5; curve([(x,y,f(x)) for x in np.linspace(-10,10,70)],.035,M('#f4ead8',.6))
        for i in range(21):
            x=-9.6+i*.96
            if r==0: a=.36; me=bpy.data.meshes.new('fl'); w=.06*math.sin(t*1.6+i); me.from_pydata([(x-a,y,f(x-a)),(x+a,y,f(x+a)),(x,y-.1+w,f(x)-.95)],[],[(0,1,2)]); ob('fl',me,m=M(cs[i%5],.7))
            else: c=((1,.55,.18),(1,.80,.35),(1,.42,.30))[i%3]; cyl((x,y,f(x)),(x,y,f(x)-.16),.06,M('#2a2030',.5),n=10); ball((x,y,f(x)-.30),.16,M(c,.3,0,round(5*k*(.8+.2*math.sin(t*2+i*1.7)),1)),(.9,.9,1.2))
    for x,z,c,s in((-6.1,-.9,'#49c6b7',1.15),(6.4,1.5,'#ff6b57',1.2),(5.3,.1,'#7c9bff',1.1)): o=ob('bb',sph(s,M(c,.25),(1,1,1.14)),(x,6.6,z+.10*math.sin(t*.9+x)))
    area((-6,-9,8),5,820*k,(1,.93,.84),(0,0,-1)); area((7,-7,4),4,330*k,(.80,.74,1),(0,0,-1)); area((0,5,9),5,420*k,(1,.66,.50),(0,2,-1))
def e2_sign(p,s,r,es=2.2,c=(1,1,1)):                       # + 또는 − 표시
    m=M(c,.4,0,es); box((r*1.1,.05,r*.30),p,m,.01)
    if s>0: box((r*.30,.05,r*1.1),p,m,.01)
def e2_el(p,r=.18,pk=False,t=0):                           # 전자
    if pk: jball(p,r*1.55,0,0); L=bpy.data.lights.new('pl','POINT'); L.energy=5; L.color=(1,.4,.1); ob('pl',L,(p[0],p[1]-.9,p[2])); e2_sign((p[0],p[1]-r*1.65,p[2]-r*.62),-1,r*.9,3)
    else: ball(p,r,M(E2B,.3,0,.75)); e2_sign((p[0],p[1]-r*1.02,p[2]),-1,r)
def e2_nu(p,r=.29,g=0): ball(p,r,M(E2R,.3,0,round(.45+1.2*g,1))); e2_sign((p[0],p[1]-r*1.02,p[2]),1,r)
def e2_balloon(p,s=1,tilt=0,q=0,stick=(0,0,-1),L_=3.2,t=0): # 노란 풍선과 막대. q : (−) 표시
    m,n,b,A,L=nodes('e2b'); b.inputs['Base Color'].default_value=(.98,.60,.02,1); b.inputs['Roughness'].default_value=.14; b.inputs['Coat Weight'].default_value=.6; b.inputs['Subsurface Weight'].default_value=.2; e=bpy.data.objects.new('bl',None); S.collection.objects.link(e); e.location=p; e.scale=(s,)*3; e.rotation_euler=(0,tilt,0)
    pr=[(.001,-1.62),(.10,-1.60),(.16,-1.55),(.07,-1.46),(.10,-1.40)]+[(1.25*math.sin(a)**(1.0 if a<1.57 else .88),1.35*-math.cos(a) if a>1.57 else -1.40*math.cos(a)) for a in np.linspace(.12,math.pi-.001,40)]; ob('ba',lathe(pr,m,64),parent=e); cyl((0,0,-1.55),(0,0,-1.55-L_),.075,M('#ffffff',.4)).parent=e
    if q>.03:
        for a,z in((-.95,.55),(-.35,.85),(.35,.80),(.95,.45),(-1.05,-.20),(-.40,.10),(.30,.05),(.95,-.35),(-.55,-.65),(.20,-.75)):
            r=1.25*math.sqrt(max(0,1-(z/1.37)**2)); x=r*math.sin(a); y=-r*math.cos(a)
            o=ball((x,y-.02,z),.155,M(E2B,.3,0,.8)); o.parent=e; o.scale=(min(1,q),)*3
            if q>.5: o=box((.18,.05,.05),(x,y-.19,z),M((1,1,1),.4,0,2.2),.01); o.parent=e
    return e
def e2_can(p,r,L_,rot=0,yaw=0,g=0):                        # 알루미늄 캔. 축은 y 방향 (앞이 윗면). rot : 구른 각
    e=bpy.data.objects.new('cn',None); S.collection.objects.link(e); from mathutils import Matrix; e.matrix_world=Matrix.Translation(p)@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(rot,4,'Y')@Matrix.Rotation(math.pi/2,4,'X'); al=T_('e2al','#b9c0c7','#e4e9ed',6,.20,.32,.92,.02); h=L_/2; k=r
    ob('c1',lathe([(.001,-h+.10*k),(.62*k,-h+.10*k),(.72*k,-h),(.80*k,-h),(.97*k,-h+.18*k),(k,-h+.30*k),(k,h-.36*k),(.80*k,h-.08*k),(.80*k,h),(.75*k,h),(.72*k,h-.07*k),(.001,h-.07*k)],al,72),parent=e); ob('c2',lathe([(k*1.004,-h+.42*k),(k*1.004,h-.48*k)],M('#1f8f86',.28,.35),72),parent=e)
    ob('c3',lathe([(k*1.008,-h*.25),(k*1.008,h*.20)],M('#f6f2e6',.35),72),parent=e)
    for h_,c in((.34,'#ffd23e'),(-.40,'#ffd23e')): ob('c4',lathe([(k*1.012,h*h_-.05*k),(k*1.012,h*h_+.05*k)],M(c,.35),72),parent=e)
    o=ob('tb',lathe([(.10*k,0),(.10*k,.03*k),(.22*k,.03*k),(.22*k,0)],M('#d7dce0',.2,.95),32),(0,.20*k,h-.05*k),parent=e); o.scale=(1,1.5,1); o=ob('hl',lathe([(.001,0),(.26*k,0)],M('#15171a',.6),32),(0,-.34*k,h-.062*k),parent=e); o.scale=(1,1.15,1); return e
def e2_xray(x,z,t,mv,gp=0,lt=1,W_=6.3,H_=3.9,hi=0):        # 캔 속 : 원자핵은 제자리, 전자만 움직인다 (같은 수)
    P=rrect(x,z,W_,H_,.55); slab(P,.45,.05,M((.035,.050,.070),.35,.3),.01); curve([(a,-.35,b) for a,b in P],.085,T_('e2al','#b9c0c7','#e4e9ed',6,.20,.32,.92,.02),True); curve([(a,-.44,b) for a,b in P],.025,M((.70,.88,1),.3,0,1.2),True); nx,nz=6,3; dx=1.0; dz=1.14
    if hi>.02:
        for sg,c in((1,(1,.06,.05)),(-1,(.02,.16,1))): slab(rrect(x+sg*W_*.335,z,W_*.25,H_-.45,.3),.36,.02,M(tuple(round(.05+v*.55*hi,2) for v in c),.5,0,round(.5*hi,1)),.005)
    for i in range(nx*nz):
        c,q=i%nx,i//nx; X=(c-(nx-1)/2)*dx; Z=(q-1)*dz; e2_nu((x+X,.05,z+Z),.27,gp*(.5+.5*math.sin(t*9))); u=(c+.5)/nx; u2=u*(.50+.28*u); xe=lerp(X+.40,-W_/2+.25+u2*(W_-.4),mv); ze=Z+lerp(-.40,-.40+.26*((c*2+q)%3-1)*.5,mv); xe+=.065*math.sin(t*(4+i%3)+i*2.1); ze+=.065*math.cos(t*(4.5+i%4)+i*1.3); e2_el((x+min(W_/2-.3,xe),-.34,z+max(-H_/2+.28,ze)),.17,i==9,t)
def e2_kid(x,y,z,s,t,u):                                   # 풍선에 문지른 머리카락
    P=lambda a,b,d:(x+a*s,y+b*s,z+d*s); sk=M('#efbf98',.6); ink=M('#241b18',.4); hr=M('#2a1c14',.6); ball(P(0,0,0),round(1.15*s,3),sk); ob('hr',sph(1.20*s,hr),P(0,.20,.20)); [ball(P(a*1.12,.05,-.12),.20*s,sk) for a in(-1,1)]; ob('bd',lathe(g5_cr([(.001,-1.0),(.40,-1.02),(.80,-1.30),(1.0,-2.0),(1.25,-3.2),(1.3,-5.2)],6),M('#49a79b',.75),40),(x,y,z)).scale=(s,)*3
    for a in(-1,1): curve([P(a*.40+.17*math.cos(q),-1.06,.02+.11*math.sin(q)) for q in np.linspace(.2,math.pi-.2,12)],.035*s,ink); ball(P(a*.66,-.92,-.30),.17*s,M('#f09a86',.6),(1,.4,.65))
    curve([P(.24*math.cos(q),-1.10,-.36+.18*math.sin(q)) for q in np.linspace(math.pi+.2,2*math.pi-.2,12)],.035*s,ink); rg=random.Random(2)
    for i in range(46):                                    # 풍선 쪽으로 곤두선 머리카락
        a=lerp(-1.35,1.25,rg.random()); b=rg.uniform(-.5,.7); r=Vector((math.sin(a),b*.6,math.cos(a)*.95)).normalized()*1.18; r=Vector((r.x,r.y+.2,r.z+.2)); d=(Vector((2.3,0,2.9))-r).normalized(); n=r.normalized(); l=rg.uniform(.45,.95)*u; curve([P(*(r+n*(l*v*(1-v*.5))+d*(l*v*v*.8)+Vector((.05*math.sin(t*7+i)*v,0,0)))) for v in np.linspace(0,1,8)],.020*s,hr)
def e2_bolt(a,b,t,k):                                      # 전자가 옮겨 가는 길
    for j in range(5): v=(t*1.1+j/5)%1; p=[lerp(c,d,v) for c,d in zip(a,b)]; e2_el((p[0]+.25*math.sin(v*3.1+j),p[1],p[2]),.13*k)
def elec2(t):
    zf=-3.5
    if t<s0(2)-.2:                                        # 빈 캔이 풍선에게 스르륵
        e2_room(t,zf); R_=1.02; T1=.84; TG=CE('풍선한테')+.05; x0=-2.9; g=max(0,t-TG); xc=x0+(.5*1.25*min(g,1.15)**2+1.25*1.15*max(0,g-1.15))*.98; xc=min(xc,x0+4.15-.0); bx=lerp(8.2,.55,ease(t,.55,TG+.02)) ; bx=max(bx,xc+2.95) if t>TG else bx; c=(xc,-.9,zf+R_); e2_can(c,R_,2.5,(xc-x0)/R_,-.42); e2_balloon((bx,-1.0,zf+2.25+.05*math.sin(t*3)),1.0,-.55,0,L_=4.0)
        q=opening(t,(-2.35,-6,2.52),.0128,(c[0]+.1,c[1]-.6,c[2]+.95),T1,.30)
        if q: jball(q[0],q[1],q[2],0)
        elif t<T1+.35: v=(t-T1)/.35; jball((c[0]+.1,c[1]-.6-.5*v,c[2]+.95-.6*v),.30*(1-v)+.02,v*4,0)
        puff((c[0],c[1]-1.2,c[2]+.3),.75,(t-T1-.05)/.5)
        if t>T1+.3: L=bpy.data.lights.new('pl','POINT'); L.energy=16*(.7+.3*math.sin(t*6)); L.color=(1,.42,.1); ob('pl',L,(c[0]-.2,c[1]-1.8,c[2]+.1))
        if g>.15:
            for i in range(3): z_=c[2]-.35+i*.42; a=min(1,g*2); box((.75*a,.04,.05),(xc-1.55-.18*(i%2)-.37*a,-1.2,z_),M((1,1,1),.5,0,1.2),.01)
        k_=pop(t,TG+.45)
        if k_ and t<s0(1)+.2: tag('스르륵~',(xc-.2,-1.2,zf+3.35),112,E2Y,min(1,k_)*(1-ease(t,s0(1)+.08,s0(1)+.2)),max(.05,k_))
        k_=pop(t,1.0)
        if k_ and t<TG+.4: tag('빈 캔',(x0+.1,-1.2,zf+2.75),84,'#ffffff',min(1,k_)*(1-ease(t,TG+.25,TG+.4)),max(.05,k_))
        k_=pop(t,CE('손도 안')+.75)
        if k_: tag('누가?',(xc-.1,-1.2,zf+3.3),130,E2Y,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(t/5),-17.0,3.3),(0,0,-.35),56)
    elif t<s0(3)-.2:                                      # 머리카락에 문질러 (−)전기
        u=t-s0(2)+.2; e2_room(t,zf,1,False); TM_=CE('*(−)전기*'); rb=1-ease(t,TM_-.25,TM_+.25); up=1-rb; w=math.sin(u*13)*rb; bx=-.55+1.0*w+2.9*up; bz=.98+.10*abs(w)+1.25*up; e2_kid(-.75,0,-2.0,1.12,t,.25+.75*up); e2_balloon((bx,-.3,bz),1.22,lerp(-1.40,-.55,up),ease(u,.2,2.2),L_=3.4)
        if .15<u and rb>.3: e2_bolt((-1.25,-1.9,-.95),(bx-.2,-1.9,bz+.2),t,1.0); tag('전자',(-3.35,-1.9,-.35),80,'#8fb8ff',ease(u,.3,.5)*rb); arrow((-2.35,-1.9,-.55),(-2.35,-1.9,.75),M(E2B,.4,0,1.0),.08)
        k_=pop(t,TM_+.1)
        if k_: tag('풍선은 (−)',(-2.05,-2,4.55),112,'#8fb8ff',min(1,k_),max(.05,k_))
        cam((-.2+.4*sm(u/4),-17.2,.9),(0,0,.1),56)
    elif t<s0(5)-.25:                                     # 캔 속을 들여다보면 : 전자가 먼 쪽으로
        u=t-s0(3)+.2; e2_room(t,-4.0,.55); TM_=CE('캔 속 *전자'); TN=CE('원자핵은'); TA=s0(4); TI=CE('이게 *정'); mv=ease(t,TM_+.1,CE('*먼 쪽*으로')+.75); gp=ease(t,TN,TN+.2)*(1-ease(t,TA-.35,TA-.05)); near=ease(t,TA-.05,TA+.25); far=ease(t,CE('먼 쪽은 *(')-.05,CE('먼 쪽은 *(')+.2); cx,cz=-1.50,-.15
        bx=lerp(8.0,3.72,ease(t,s0(3)-.05,s0(3)+1.05)); e2_xray(cx,cz,t,mv,gp,1,hi=min(near,1)*.5+far*.5); e2_balloon((bx,-.2,cz+.15+.04*math.sin(t*2.4)),1.20,0,1,L_=2.2)
        if mv>.03 and t<TN: arrow((cx+1.3,-.9,cz+2.55),(cx+1.3-2.8*min(1,mv*1.3),-.9,cz+2.55),M(E2B,.4,0,1.1),.11)
        for nm,T,T_e,c,s_ in(('캔 속 전자',s0(3)+.35,TM_,'#ffffff',100),('전자가 먼 쪽으로!',TM_+.25,TN,E2Y,100),('원자핵은 제자리',TN+.05,TA-.1,'#ff9a8f',104),('정전기 유도',TI+.05,99,E2Y,140)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(0,-1,4.55),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        k_=pop(t,TA+.35)
        if k_: tag('가까운 쪽',(cx+2.0,-1,cz+2.55),66,'#ffb3ab',min(1,k_),max(.05,k_)); tag('(+)',(cx+2.0,-1,cz-2.65),110,'#ff8a78',min(1,k_),max(.05,k_))
        k_=pop(t,CE('먼 쪽은 *(')+.1)
        if k_: tag('먼 쪽',(cx-2.1,-1,cz+2.55),66,'#b3ccff',min(1,k_),max(.05,k_)); tag('(−)',(cx-2.1,-1,cz-2.65),110,'#8fb8ff',min(1,k_),max(.05,k_))
        if t>TA-.1: cz_=.0
        tag('풍선',(3.75,-1.5,cz+2.25),62,'#ffe08a',ease(u,.9,1.2)*(1-ease(t,TA-.1,TA+.1)*0)); cam((-.2+.4*sm(u/10),-17.3,.9),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 당기는 힘 > 미는 힘
        u=t-s0(5)+.25; e2_room(t,zf); TP=CE('먼 쪽을 미는'); TB=TP+.75; TR=CE('캔이 *끌'); R_=1.72; g=max(0,t-TR+.1); dx=min(2.1,.5*2.3*g*g); xc=-2.0+dx; bx=3.0+max(0,dx-.95); c=(xc,-.6,zf+R_); th=dx/R_; cyl((xc,.9,c[2]),(xc,-.55,c[2]),R_,T_('e2al','#b9c0c7','#e4e9ed',6,.20,.32,.92,.02),n=80); cyl((xc,-.55,c[2]),(xc,-.60,c[2]),R_*.93,M((.045,.060,.085),.35,.3),n=80)
        curve([(xc+R_*.97*math.cos(a),-.62,c[2]+R_*.97*math.sin(a)) for a in np.linspace(0,6.2832,97)[:-1]],.07,T_('e2al','#b9c0c7','#e4e9ed',6,.20,.32,.92,.02),True); [ball((xc+R_*.97*math.cos(a-th),-.68,c[2]+R_*.97*math.sin(a-th)),.085,M('#1f8f86',.3,.2)) for a in np.linspace(0,6.2832,13)[:-1]]
        for i,(a,b) in enumerate(((1.28,0),(1.02,.72),(1.02,-.72),(.50,.34),(.50,-.38),(-.18,.05),(-.15,.88),(-.15,-.85))): e2_nu((xc+a,-.78,c[2]+b),.20)
        for i,(a,b) in enumerate(((-1.28,.18),(-1.25,-.32),(-.98,.72),(-.98,-.78),(-.72,.12),(-.70,-.36),(-.50,.52),(-.48,1.12))): e2_el((xc+a+.03*math.sin(t*5+i),-.86,c[2]+b+.03*math.cos(t*4+i*2)),.155,i==0,t)
        e2_balloon((bx,-.7,c[2]+.55+.04*math.sin(t*2.4)),1.18,-.35,1,L_=3.4); fr=M((.95,.030,.018),.4,0,1.2); a1=ease(t,s0(5)+.05,s0(5)+.45); a2=ease(t,TP-.02,TP+.3); pl=1+.10*math.sin(t*9)*(t>TB)
        if a1>.03: arrow((xc+.45,-1.3,c[2]+R_+.55),(xc+.45+2.55*a1*pl,-1.3,c[2]+R_+.55),fr,.17); tag('당기는 힘',(xc+1.55,-1.4,c[2]+R_+1.45),92,'#ff8a78',a1)
        if a2>.03: arrow((xc-.55,-1.3,c[2]+R_+.55),(xc-.55-1.15*a2,-1.3,c[2]+R_+.55),fr,.10); tag('미는 힘',(xc-1.45 if dx<.2 else xc-1.45,-1.4,c[2]+R_+1.30),66,'#ffb3ab',a2)
        k_=pop(t,TB)
        if k_ and t<TR: tag('당기는 힘이 더 커!',(0,-1.2,4.65),104,E2Y,min(1,k_)*(1-ease(t,TR-.12,TR)),max(.05,k_))
        k_=pop(t,TR+.1)
        if k_: tag('끌려온다!',(0,-1.2,4.65),130,E2Y,min(1,k_),max(.05,k_))
        cam((-.2+.4*sm(u/5),-17.2,1.0),(0,0,.1),56)
    else:                                                 # 예고 : 끊긴 전선과 꺼진 전구
        u=t-s0(6)+.3; e2_room(t,zf,.50); x=.0; bulb((0,-.8,-.05),.0,1.5,sock=True); wr=M('#d8433a',.4); cu=M('#d98a4a',.25,.95); base=(0,-.8,-1.0); L1=[(-.35,-.8,-1.0),(-1.9,-.9,-1.7),(-3.0,-1.4,zf+.35),(-2.6,-1.9,zf+.12),(-1.55,-2.1,zf+.12)]; 
        for sg in(-1,1): C=_cr([(sg*-a if sg>0 else a,b,c) for a,b,c in L1],12); curve([tuple(p) for p in C],.085,wr if sg<0 else M('#2f63c9',.4)); p=C[-1]; cyl(tuple(p),(p[0]-sg*.36,p[1],p[2]),.050,cu)
        Cn=_cr(L1,12); v=min(1,ease(u,.5,2.1)); i=v*(len(Cn)-1)*.96; j=int(i); p=Cn[j]+(Cn[min(j+1,len(Cn)-1)]-Cn[j])*(i-j); jball((p[0],p[1]-.05,p[2]+.30),.27,i*.5,0); L=bpy.data.lights.new('pl','POINT'); L.energy=14; L.color=(1,.42,.1); ob('pl',L,(p[0],p[1]-1,p[2]+.6)); k_=pop(t,CE('*어떻게* 해야')+.2)
        if k_: tag('?',(0,-2.4,zf+1.15),190,E2Y,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/3.6),-17.2,1.3),(0,0,-.05),56)
SC['elec2']=dict(f=elec2)
