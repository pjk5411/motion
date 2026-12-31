def s5_lab(zf=-3.95,dim=1.0):                      # 얼음 창고 같은 어두운 실험실 : 뒤에서 비추는 푸른 빛, 성에 낀 금속 탁자
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.010,.024,.040,1); bg.inputs[1].default_value=.7
    box((40,13,.5),(0,2.2,zf-.25),T_('fr5','#5f7f92','#c4dbe6',2.4,.22,.55,.55,.10,8,fine=6),.05); curve([(-20,-4.3,zf-.06),(20,-4.3,zf-.06)],.03,M((.35,.80,1),.4,0,1.6)); box((40,.4,12),(0,-4.0,zf-6.6),T_('mt5','#0b141c','#1b2b38',1.5,.3,.6,.4,.10,6),.03)
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); d=A('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(0,12,1.0); L(g.outputs['Position'],d.inputs[0]); r=ramp(A,L,_mapr(A,L,d.outputs['Value'],0,13,0,1),((0,(.05,.36,.58)),(.40,(.015,.12,.24)),(1,(.002,.012,.030)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=dim; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-30,12,-16),(30,12,-16),(30,12,24),(-30,12,24)],emi(('s5bg',dim),f))
    for i in range(9):                                      # 성에 낀 창고 벽 : 세로 골과 고드름
        x=-8.8+i*2.2; box((.10,.3,26),(x,11.6,4),M('#0a1a26',.5,.4),.02)
    rg=random.Random(3); ice=clear((.85,.96,1),.5,.18,(.45,.80,1)); box((24,.5,.5),(0,9.5,8.3),M('#0a1a26',.4,.5),.06)
    for i in range(34): x=-8.5+i*.52+rg.uniform(-.15,.15); h=rg.uniform(.5,2.0); ob('ic',lathe([(.0001,-h),(.05,-h*.75),(.12,-h*.25),(.17,0),(.0001,0)],ice,14),(x,9.3,8.1))
    area((0,9,4),7,1500*dim,(.35,.78,1),(0,0,-1)); area((-5,-8,7),4,900*dim,(.75,.88,1),(0,0,-1)); area((6.5,3,5),3,900*dim,(.45,.80,1),(0,0,-1)); area((3.8,-7,3),2.2,330*dim,(1,.66,.40),(0,0,-.8)); S.collection.objects[-1].visible_glossy=False
def mist(t,zf,h=1.5,k=.55):                         # 드라이아이스 연기 : 실험대 위를 낮게 흐른다
    for i,y in enumerate((-3.4,-2.0,1.9,3.6)):
        def f(A,L,i=i):
            g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); mp=A('ShaderNodeVectorMath'); mp.operation='MULTIPLY_ADD'; mp.inputs[1].default_value=(.42,.42,.95); mp.inputs[2].default_value=(t*(.16+.05*i)*(1 if i%2 else -1)+i*3.7,t*.05,-t*.06); L(g.outputs['Position'],mp.inputs[0])
            n=_mapr(A,L,_nz(A,L,mp.outputs[0],1.5,6,.58),.40,.72,0,1); u=_mapr(A,L,s.outputs[2],zf,zf+h*(.75+.12*i),1,0); al=_mth(A,L,'MULTIPLY',_mth(A,L,'MULTIPLY',n,u),k); e=A('ShaderNodeEmission'); e.inputs[0].default_value=(.52,.70,.95,1); e.inputs[1].default_value=.50; mx=A('ShaderNodeMixShader'); L(al,mx.inputs[0]); L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
        o=quad([(-9,y,zf+.01),(9,y,zf+.01),(9,y,zf+h*1.3),(-9,y,zf+h*1.3)],emi(('mist',i),f)); o.visible_shadow=False
def pillow(w,h,th,z,m):
    n=64; vs=[];fs=[]
    for sg in(-1,1):
        for j in range(n+1):
            for i in range(n+1): a,b=i/n*2-1,j/n*2-1; q=((1-abs(a)**3.2)*(1-abs(b)**3.2))**.55; e_=1-q; wr=.05*math.sin(13*a+2*math.sin(4*b))*e_*q*4+.035*math.sin(11*b+3*a)*e_*q*4+.02*math.sin(23*a-17*b)*(1-min(1,th))*q; pf=min(1,max(0,th-.38)); a_=a*(1-.13*pf*(1-b*b)*a*a*0-.10*pf*abs(b)**4); vs.append((w/2*a_*(1-.05*q),sg*(th*q+wr),z+h/2+h/2*b*(1-.03*q)*(1-.10*pf*abs(a)**4)))
    m_=(n+1)**2
    for j in range(n):
        for i in range(n): k=j*(n+1)+i; fs+=[(k,k+1,k+n+2,k+n+1),(m_+k,m_+k+n+1,m_+k+n+2,m_+k+1)]
    me=bpy.data.meshes.new('pl'); me.from_pydata(vs,[],fs); me.shade_smooth(); o=ob('pl',me,m=m); o.visible_shadow=False; return o
def dryice(p,ic,u=1,rot=(0,0,0)):                   # PARKTICLE 의 역할 : 드라이아이스 조각
    e=morph(p,(.62*ic,.52*ic,.55*ic),u,'#eaf4ff',0,.55,False,rot)
    if u>=1 and ic>.3: engrave(e,.55*ic,lambda a,b:(a*ic if False else a,-.53*ic,b),.8*ic)
def s5_scale(u,ic,g=0,z=-3.95,clip=1,num='61.7 g',ice=True):
    st=T_('st3','#98a1ab','#d2d9e0',5,.18,.32,.60,.03); box((5.6,2.6,1.25),(0,0,z+.72),T_('sc5','#141a24','#222c3c',4,.25,.45,.4,.04),.2); box((5.2,2.4,.2),(0,0,z+1.52),st,.08); box((3.1,.1,.90),(0,-1.31,z+.72),M('#04120b',.2),.05)
    curve([(a*1.48,-1.37,z+.72+b*.40) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],.018,M((.15,1,.45),.4,0,.9+1.5*g),True); tag(num,(0,-1.42,z+.72),78,'#7cf29a',1,1+.10*g)
    zz=z+1.64; w=3.2+1.9*u; h=2.5+2.6*u; pillow(w,h,.38+1.0*u,zz,gelm((.62,.88,1),.07,.62,.42))
    if clip>0: box((w*.62,.18,.24),(0,0,zz+h-.02+1.2*(1-clip)),M((.95,.16,.03),.3,0,.25),.06)
    if ice and ic>.10: dryice((0,0,zz+.12+.55*ic),ic)
    return zz+h
_s5={}
def s5(t):
    if t<s0(2)-.35:                                       # 공이 드라이아이스가 되어 봉지로 쏙 → 집게 → 빵빵
        zf=-3.95; s5_lab(zf); mist(t,zf); T1=.85; zz=zf+1.64; p0=(0,0,zz+.67); v=max(0,t-1.10); u=min(1,1.02*(1-math.exp(-2.4*v))); q=ease(t,s0(1)+.75,s0(1)+1.6); op=opening(t,(-2.35,-6,1.95),.0128,p0,T1,.62)
        if op: p,r_,sp=op; mu=(t-.50)/.32; (dryice(p,1,mu,(0,sp*(1-sm(mu)),0)) if mu>0 else jball(p,r_,sp,0)); puff(p,.95,(t-.58)/.35)
        s5_scale(u,1-u,g=1.0*q*(.5+.5*math.sin(t*9)),clip=ease(t,.88,1.08),num='61.7 g' if t>.95 else '- - -',ice=not op)
        cam((0,-17.3+1.9*q,.25-.3*q),(0,0,-.40-.25*q),56,.35)
    elif t<s0(4)-.35:                                     # 입자 36개 : 고체 → 기체, 그중 하나가 PARKTICLE
        s5_lab(-4.6,.40); a=s0(3)+1.95; r=.20; sp=.46; BW,BH=8.0,6.0; zc=-.15
        box((8.7,.4,6.7),(0,.6,zc),T_('sc5','#141a24','#222c3c',4,.25,.45,.4,.04),.2); box((8.0,.06,6.0),(0,.37,zc),M('#04101d',.35,.2),.02); rel=t-a
        if 'P' not in _s5: _s5['P']=discs(36,r,BW,BH,3.3,9,4,pos=[((k%6-2.5)*sp,-BH/2+r+.02+(k//6)*sp) for k in range(36)])
        PP,HH=_s5['P']; f=0 if rel<0 else min(len(PP)-1,int(rel*FPS)); P=PP[f]; am=.022*(rel<0)
        for i,p in enumerate(P):
            c=(p[0]+am*math.sin(t*31+i*2.1),0,zc+p[1]+am*math.cos(t*27+i*1.3)+(.03 if rel<0 else 0))
            if i==20: jball(c,r,max(0,rel)*2.5,0); L=bpy.data.lights.new('pl','POINT'); L.energy=6; L.color=(1,.4,.1); ob('pl',L,(c[0],-.8,c[2]))
            else: ball(c,r,M('#8fd0ff',.25,0,.50))
            if rel>.8 and i<len(HH[f][1]):
                dt=f/FPS-HH[f][1][i]
                if 0<=dt<.30: hp=HH[f][2][i]; RINGS.append(((hp[0],-.1,zc+hp[1]),r,dt/.30))
        w=ease(rel,-.05,.8); x=lerp(1.72,BW/2+.05,w); z1=lerp(zc-BH/2+3.1,zc+BH/2+.05,w)
        if rel>=0: mx=np.array([(max(abs(q[0]) for q in Q),max(q[1] for q in Q)) for Q in PP[:f+1]]).max(0); x=min(BW/2+.05,max(x,mx[0]+r+.06)); z1=min(zc+BH/2+.05,max(z1,zc+mx[1]+r+.06))      # 테두리는 늘 입자보다 바깥
        z0_=zc-BH/2-.05; curve([(-x,-.25,z0_),(x,-.25,z0_),(x,-.25,z1),(-x,-.25,z1)],.045,M((.35,.78,1),.3,0,1.3),True)
        tag('고체' if rel<.15 else '기체',(-2.5,-.5,3.75),88,'#ffd60a',1,1+.2*math.exp(-6*max(0,rel-.15))*(rel>.15)); tag('입자 36개',(1.7,-.5,3.75),80)
        area((-2,-7,3),4,150,(.7,.85,1),(0,0,-1)); view(t-s0(2),s0(4)-s0(2),.0,17.2,.3,.5,h=.7)
    elif t<s0(5)-.35:                                     # 부피는 달라지고 질량은 그대로
        s5_lab(); mist(t,-3.95,1.1,.35); u=t-s0(4)+.35; s5_scale(1,0,g=.8*(.5+.5*math.sin(t*7)) if u>1.9 else 0); q=pop(u,.9); v=pop(u,2.3)
        if q:
            for s in(-1,1): arrow((s*1.0,-1.6,.15),(s*2.35*min(1,q),-1.6,.15),M((.01,.16,1),.4,0,.8),.11)
            tag('부피 커짐',(0,-1.8,1.15),88,'#ffffff',min(1,q),max(.05,q))
        if v: tag('그대로!',(2.95,-1.8,-2.45),80,'#ffd60a',min(1,v),max(.05,v)); LEAD.append(((2.6,-1.8,-2.75),(1.75,-1.5,-3.10),'#ffd60a',min(1,v)))
        view(u,s0(5)-s0(4),-.55,17.2,.35,.7,h=.9)
    elif t<s0(7)-.4:
        if t<s0(6)-.2:                                      # 얼 때 : 대부분 줄고, 물은 커진다 (원본 눈금 물 30→얼음 33칸)
            s5_lab(); mist(t,-3.95,.9,.30); u=t-s0(5)+.35; a=s0(5)+1.0; b=s0(5)+2.7
            for x,nm,k,tt,c0,c1 in((-2.2,'다른 물질',.90,a,(.95,.36,.03),(1,.62,.30)),(2.2,'물',1.10,b,(.03,.34,.95),(.74,.90,1))):
                w=ease(t,tt,tt+.8); H=3.6*lerp(1,k,w); zb=-3.65; tube(zb,zb+5.0,1.45,clear((.96,.99,1),.30),x); curve([(x+1.45*math.cos(q),1.45*math.sin(q),zb+5.0) for q in np.linspace(0,6.2832,60)],.05,M((.55,.80,.92),.15,0,.5),True); cyl((x,0,zb-.28),(x,0,zb),1.75,T_('br3','#b9853a','#e0b05a',3,.18,.34,.95,.02))
                c=tuple(lerp(p,q,w) for p,q in zip(c0,c1)); cyl((x,0,zb+.02),(x,0,zb+H),1.38,mat('fr%d%.2f'%(k>1,w),c,lerp(.08,.55,w),0,c,.25)); curve([(x+1.5*math.cos(q),1.5*math.sin(q),zb+3.6) for q in np.linspace(0,6.28,50)],.035,M('#ffd60a',.5,0,1.6),True)
                tag(nm,(x,-1.7,zb+6.05),76)
                if w>.3: z=zb+3.6; arrow((x,-1.7,z),(x,-1.7,z+(.95 if k>1 else -.95)),M((.01,.16,1),.4,0,.8),.12); tag('얼면 커짐' if k>1 else '얼면 줄어듦',(x,-1.75,z+(1.35 if k>1 else -1.40)),68,'#ffd60a',ease(w,.3,.6))
            view(u,s0(6)-s0(5),.0,17.2,.35,.6,h=.9)
        else:                                               # 물 : 촘촘 / 얼음 : 빈 곳이 많은 구조 (같은 입자 36개)
            s5_lab(-4.6,.40); r=.245; s=.56; Hc=[((i-2.5)*s*1.02+(j%2)*.27-.13,(j-2.5)*s*.92) for j in range(6) for i in range(6)]
            a=.62; hexp=[((i-2.5)*a*3**.5/2,(q-2.5)*a*1.5+a/4*(1 if (i+q)%2 else -1)) for q in range(6) for i in range(6)]      # 이웃 거리가 모두 a 인 벌집 배열 36개
            for x,zc,nm,P,w,h in((-2.35,.1,'물',Hc,3.95,4.0),(2.35,.1,'얼음',hexp,3.6,5.9)):
                box((w+.25,.4,h+.25),(x,.6,zc),T_('sc5','#141a24','#222c3c',4,.25,.45,.4,.04),.15); box((w,.06,h),(x,.37,zc),M('#04101d',.35,.2),.02); curve([(x+a_*w/2,.30,zc+b_*h/2) for a_,b_ in((-1,-1),(1,-1),(1,1),(-1,1))],.025,M((.35,.78,1),.3,0,1.2),True)
                for i,p in enumerate(P):
                    ph=t*8+i*1.9; c=(x+p[0]+.018*math.sin(ph),0,zc+p[1]+.018*math.cos(ph*.9))
                    if i==14: jball(c,r,.3*math.sin(t*2),0)
                    else: ball(c,r,M('#9fdcff' if nm=='얼음' else '#3f9dff',.25,0,.55))
                tag(nm,(x,-.5,zc+h/2+.55),84,'#ffd60a')
            area((-2,-7,3),4,170,(.7,.85,1),(0,0,-1)); view(t-s0(6),s0(7)-s0(6),.0,17.2,.25,.5,h=.7)
    else:                                                 # 예고 : 얼음이 녹는데 온도계가 멈춘다
        u=t-s0(7)+.4; zf=-3.95; s5_lab(zf); mist(t,zf,.8,.25); k=1-.10*u; zb=zf+.05; tube(zb,zb+3.9,2.1,clear((.95,.98,1),.34),-.5); curve([(-.5+2.1*math.cos(q),2.1*math.sin(q),zb+3.9) for q in np.linspace(0,6.2832,60)],.05,M((.55,.80,.92),.15,0,.6),True); cyl((-.5,0,zb+.02),(-.5,0,zb+.5+.35*u),2.02,clear((.60,.86,1),.2,.16,(.10,.45,.95))); random.seed(6)
        for i in range(9): x,y=-.5+random.uniform(-1.15,1.15),random.uniform(-.8,.8); o=box((1.0*k,1.0*k,1.0*k),(x,y,zb+.6+(i//3)*.85*k),gelm((.80,.95,1),.22,.90,.45),.12); o.rotation_euler=(random.random(),random.random(),random.random()*3)
        x=.35; tube(zb+1.2,zb+7.2,.20,clear((.97,.98,1),.5),x,-1.0); ball((x,-1.0,zb+1.1),.33,M((1,.06,.03),.25,0,.9)); cyl((x,-1.0,zb+1.2),(x,-1.0,zb+4.3),.11,M((1,.06,.03),.4,0,1.2)); [box((.22,.03,.035),(x+.36,-1.05,zb+2.2+i*.38),M((.9,.95,1),.5,0,1.2),.005) for i in range(13)]
        e_=1-math.exp(-1.8*max(0,u-.2)); jball((5.6-2.75*e_,-1.2,zf+.02+.55),.55,-(2.75*e_)/.55,0)
        q=pop(u,1.7)
        if q: tag('멈춤?',(-1.75,-1.2,2.35),100,'#ffd60a',min(1,q),max(.05,q)); LEAD.append(((-1.0,-1.2,2.1),(x-.15,-1.1,zb+4.3),'#ffd60a',min(1,q)))
        view(u,3.8,.0,17.2,.35,.8,h=.9)
