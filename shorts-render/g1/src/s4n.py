# ================= 별 4 별의 색 : 산꼭대기 천문대의 밤 → 대장간 → 별 =================
STC=((0,(1,.075,.012)),(.5,(1,.27,.03)),(1,(1,.60,.09)),(1.5,(1,.84,.45)),(2,(.92,.95,1)),(2.5,(.42,.62,1)),(3,(.10,.27,1)))
def stc(u):                                           # 0 적색 · 1 황색 · 2 백색 · 3 청색
    u=max(0,min(3,u))
    for (a,c),(b,d) in zip(STC,STC[1:]):
        if u<=b: v=(u-a)/(b-a); return tuple(round(lerp(x,y,v),2) for x,y in zip(c,d))
def star(p,r,u,t,mark=0,k=1.0,h=1.0,sp=0):             # 별 : 끓는 듯한 겉면 + 가장자리 + 번지는 빛
    u=round(u*20)/20; c=stc(u); q=.62 if u<1.3 else .86 if u<2.4 else .55
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); V=tc.outputs['Generated']; lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.38; d=tuple(v*q*(.55 if i and u<2 else 1) for i,v in enumerate(c)); b=tuple(min(1,v*1.10+.05) for v in c); cr=ramp(A,L,_nz(A,L,V,7.5,9,.66),((.34,d),(.52,c),(.70,b))); e=A('ShaderNodeEmission'); L(cr.outputs[0],e.inputs[0]); L(_mapr(A,L,lw.outputs['Facing'],.1,1,1.30*k,.70*k),e.inputs[1]); return e.outputs[0]
    e=bpy.data.objects.new('st',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=(0,sp+.10*math.sin(t*.8),0); ob('sb',sph(r,emi(('star',u,round(k,2)),f)),parent=e); halo((p[0],p[1]+r*.25,p[2]),r*2.5*h,c,1.0*k*h,'hs')
    if mark:
        w=math.exp(-((u-1.7)/.75)**2); mc=(1,round(lerp(.86,.10,w),2),round(lerp(.70,.004,w),2)); o=engrave(e,r*1.02,onball(r),1.03); b=o.data.materials[0].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*mc,1); b.inputs['Emission Color'].default_value=(*mc,1); b.inputs['Emission Strength'].default_value=lerp(2.6,1.0,w)
        q_=ob('jr',None,parent=e); q_.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.004*math.cos(a),r*1.004*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.026,M(mc,.4,0,lerp(4.0,1.2,w)),True,q_)
    return e
def peak(zf,t,k=1.0):                                 # 산꼭대기 : 바위 능선과 천문대
    rk=T_('pk1','#0d1220','#2b3550',.8,.85,.98,0,.6,9,fine=6)
    grid(-34,34,np.linspace(-15,20,90),170,lambda X,Y:zf-.10+.22*np.sin(X*.9+.4)*np.cos(Y*.7)+.12*np.sin(X*2.3+Y*1.9)+.05*np.sin(X*6.1-Y*5.3)-np.maximum(0,Y-7)*.16-np.maximum(0,np.abs(X)-6)*.05,rk)
    for y,h,c1,c2,ph in((26,3.4,'#0a1430','#16244a',.4),(23,2.2,'#070d20','#0f1a36',2.2)): grid(-40,40,[y,y+3,y+6],170,lambda X,Y,h=h,ph=ph,y=y:zf-2.2+h*(.5+.5*np.sin(X*.21+ph))+.5*np.abs(np.sin(X*.83+ph*3))+.22*np.abs(np.sin(X*2.1+ph))-np.where(Y>y+1,0,4),T_('rg%d'%y,c1,c2,.5,.9,1,0,0))
    for x,y,s in((3.5,5.5,1.0),(-4.6,9,.72)):                                          # 천문대 : 원통 + 열린 지붕
        w=T_('dm','#8f9ab4','#dfe6f4',1.4,.45,.6,0,.08); R=1.45*s; z0=zf-.35; cyl((x,y,z0),(x,y,z0+1.15*s),R,w); curve([(x+R*1.02*math.cos(a),y+R*1.02*math.sin(a),z0+1.15*s) for a in np.linspace(0,6.2832,60)],.06*s,M('#4a5672',.35,.7),True)
        ob('dc',lathe([(R*math.cos(a),R*math.sin(a)*1.02) for a in np.linspace(0,math.pi/2-.001,18)],w,56),(x,y,z0+1.18*s)); P=[(x-.30*s+R*1.015*math.cos(a)*-.34,y-R*1.02*math.cos(a)*.94,z0+1.18*s+R*1.03*math.sin(a)) for a in np.linspace(.18,1.45,20)]
        for a,b in zip(P,P[1:]): cyl(a,b,.20*s,M((1,.42,.12),.6,0,.9),n=12)
        for j in(-1,0,1): box((.20*s,.05,.34*s),(x+j*.62*s,y-math.sqrt(R*R-(j*.62*s)**2)-.01,z0+.58*s),M((1,.70,.32),.5,0,4.5*k),.01)
        L=bpy.data.lights.new('wl','POINT'); L.energy=26*s; L.color=(1,.62,.25); ob('wl',L,(x,y-2.0*s,zf+.7))
    area((-6,-9,8),5,420*k,(.45,.60,1),(0,0,-2)); area((7,7,8),4,620*k,(.40,.55,1),(0,3,-3))
ORI=dict(be=(-1.55,2.05),bl=(1.02,1.82),a1=(-.42,.02),a2=(-.05,.20),a3=(.32,.40),sa=(-1.02,-1.72),ri=(1.55,-1.45)); OLN=(('be','bl'),('be','a1'),('bl','a3'),('a1','a2'),('a2','a3'),('a1','sa'),('a3','ri'),('sa','ri'))
def anvil(x,y,z):                                     # 모루와 통나무
    m=T_('anv','#1c2026','#4a525c',3,.28,.5,.85,.18); wd_=T_('stp','#2a180c','#6b4424',3,.7,.9,0,.5,8,stretch=(3,3,.4)); cyl((x,y,z),(x,y,z+1.25),1.15,wd_); [curve([(x+1.17*math.cos(a),y+1.17*math.sin(a),z+h) for a in np.linspace(0,6.2832,60)],.045,M('#3a4048',.4,.9),True) for h in(.25,1.0)]
    box((1.7,1.1,.24),(x,y,z+1.37),m,.05); box((.85,.75,.46),(x,y,z+1.70),m,.10); box((2.5,1.15,.46),(x,y,z+2.12),m,.05); ob('hn',lathe([(.0001,1.25),(.10,1.0),(.30,.35),(.42,0)],m,32),(x+1.22,y,z+2.14)).rotation_euler=(0,math.pi/2-.10,0); return z+2.35
def smithy(t,heat):                                   # 어두운 대장간
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.030,.022,.020,1); bg.inputs[1].default_value=1; zf=-3.9
    box((30,.4,26),(0,6.2,4),T_('brk4','#2c1c17','#6a4232',1.1,.75,.95,0,.5,8,fine=5),0); [box((30,.06,.07),(0,5.97,zf+.62*j),M('#120c0a',.95),0) for j in range(26)]; [box((.07,.06,.56),(-13+1.4*i+(j%2)*.7,5.97,zf+.31+.62*j),M('#120c0a',.95),0) for j in range(22) for i in range(20) if abs(-13+1.4*i)<8]
    box((40,40,.3),(0,-4,zf-.15),T_('flr4','#17120f','#4b3a2c',.8,.6,.9,0,.5,9,fine=6),0)
    for x in(-2.9,2.9): box((1.1,1.5,3.6),(x,5.2,zf+1.8),T_('stn','#3a3533','#837a72',1.6,.8,.95,0,.6),.10)          # 화로
    box((7.2,1.7,.8),(0,5.15,zf+3.95),T_('stn','#3a3533','#837a72',1.6,.8,.95,0,.6),.10); box((4.8,1.2,.9),(0,5.2,zf+.45),T_('stn','#3a3533','#837a72',1.6,.8,.95,0,.6),.05); rg=random.Random(2)
    for i in range(80): x=rg.uniform(-2.1,2.1); y=rg.uniform(4.7,5.6); g=rg.random()*(.6+.4*math.sin(t*3+i)); ball((x,y,zf+.95+rg.uniform(0,.25)),rg.uniform(.10,.19),M((round(.25+.75*max(0,g),1),round(.10+.12*max(0,g),2),.01),.8,0,round(3.6*max(0,g),1)))
    for i,x in enumerate((-1.4,-.5,.45,1.35)): flame(x,5.0-.1*(i%2),zf+1.0,1.25,1.5+.5*(i%2)+.25*math.sin(t*5+i*2),t,i)
    hd=M('#8a5a30',.6); st=M('#6b7480',.3,.9)
    for i,x in enumerate((-4.0,-3.45,3.5,4.05)): curve([(x,5.85,1.7),(x,5.85,3.1)],.05,hd); box((.52,.24,.26),(x,5.80,3.15),st,.04)
    L=bpy.data.lights.new('hr','POINT'); L.energy=780+80*math.sin(t*11)+30*math.sin(t*23); L.color=(1,.42,.12); L.shadow_soft_size=.6; ob('hr',L,(0,4.0,zf+1.9)); area((-5,-7,6),4,640,(.55,.68,1),(0,0,-1)); area((5,-7,3),3,380,(1,.72,.45),(0,0,-1))
IRK=((0,(.17,.18,.20),0),(500,(.17,.17,.18),0),(700,(.45,.022,.006),.9),(900,(.85,.060,.010),2.0),(1100,(1,.24,.02),3.0),(1200,(1,.52,.08),3.8),(1400,(1,.86,.52),5.0))
def ironball(p,r,T,t):                                # PARKTICLE 의 역할 : 달군 쇠공
    for (a,c,e),(b,d,f) in zip(IRK,IRK[1:]):
        if T<=b: v=(T-a)/(b-a); col=tuple(round(lerp(x,y,v),2) for x,y in zip(c,d)); es=round(lerp(e,f,v),1); break
    m=mat('ib%s%.1f'%(col,es),col,.34,.9 if T<500 else .2,col,es*.62); e=bpy.data.objects.new('ib',None); S.collection.objects.link(e); e.location=p; ob('ibb',sph(r,m),parent=e); w=sm((T-950)/350); mc=(1,round(lerp(.80,.07,w),2),round(lerp(.62,.004,w),2)); o=engrave(e,r*1.02,onball(r),1.04); b=o.data.materials[0].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*mc,1); b.inputs['Emission Color'].default_value=(*mc,1); b.inputs['Emission Strength'].default_value=lerp(2.4,.8,w)
    q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.004*math.cos(a),r*1.004*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.026,M(mc,.4,0,lerp(4.0,1.0,w)),True,q)
    if T>500: halo((p[0],p[1]+r*.3,p[2]),r*2.6,col,.16*es,'hi'); L=bpy.data.lights.new('ig','POINT'); L.energy=26*es; L.color=tuple(max(.04,v) for v in col); L.shadow_soft_size=r; ob('ig',L,(p[0],p[1]-1.4,p[2]+.5))
def tscale(t,u,al,z=-3.15):                            # 온도 막대 : 색이 이어지는 띠와 손잡이
    n=48; W_=6.4
    for i in range(n): x=-W_/2+W_*(i+.5)/n; box((W_/n*1.02,.10,.26),(x,-1.2,z),M(stc(3*(i+.5)/n),.5,0,1.1),0)
    x=-W_/2+W_*u/3; ball((x,-1.42,z),.27,M('#ffffff',.3,0,1.3)); tag('낮은 온도',(-2.45,-1.3,z-.50),58,'#ffffff',al); tag('높은 온도',(2.45,-1.3,z-.50),58,'#ffffff',al)
def s4(t):
    zf=-3.55
    if t<s0(2)-.2:                                    # 천문대 밤하늘 : 공이 하늘에 걸려 빨간 별이 된다
        T1=.80; p0=(-1.75,-1.2,.35); stars(t,1.25); peak(zf,t); q=opening(t,(-2.35,-6,2.05),.0128,p0,T1,.62); v=ease(t,T1-.05,T1+.35); b=ease(t,.35,.75)
        if q: jball(q[0],q[1],q[2],0)
        else: star(p0,.62+.36*v,0,t,1,.9+.5*math.exp(-6*(t-T1)),max(.02,v)); L=bpy.data.lights.new('l1','POINT'); L.energy=130*v; L.color=(1,.16,.05); ob('l1',L,(-1.75,-1.0,-1.1))
        star((1.75,-1.0,.35),.98,3,t,0,1.0,1); L=bpy.data.lights.new('l2','POINT'); L.energy=130; L.color=(.2,.4,1); ob('l2',L,(1.75,-1.0,-1.1))
        k_=pop(t,1.30); 
        if k_: tag('빨간 별',(-1.75,-2.2,-1.35),74,'#ff8a70',min(1,k_),max(.05,k_)); tag('파란 별',(1.75,-2.2,-1.35),74,'#9cc4ff',min(1,k_),max(.05,k_))
        k_=pop(t,s0(0)+2.25)
        if k_: tag('더 뜨거워!',(1.75,-2.2,2.00),84,'#ffd60a',min(1,k_),max(.05,k_))
        k_=pop(t,s0(1)+1.7)
        if k_: tag('왜?',(-1.75,-2.2,2.05),120,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.35+.7*u,-17.4+.6*u,.35),(0,0,-.30),52,.5)
    elif t<s0(3)-.25:                                 # 대장간 : 쇠공이 빨강 → 노랑 → 하양에 가깝게
        T=float(np.interp(t,(s0(2)+.3,7.69,8.9,9.5,10.2,10.9),(150,520,900,1080,1230,1400))); smithy(t,T); top=anvil(0,0,-3.9); r=1.12; ironball((0,-.05,top+r),r,T,t); rg=random.Random(6)
        for i in range(int(46*sm((T-600)/600))): v=(t*rg.uniform(.35,.7)+rg.random())%1; ball((rg.uniform(-1.6,1.6)+.4*math.sin(t*2+i),rg.uniform(-.8,.6),top+.2+4.6*v),.030*(1-v)+.006,M((1,.45,.08),.5,0,6))
        nm,c=('700 ℃','#ff6a4a') if T<800 else ('900 ℃','#ff7a50') if T<1000 else ('1,100 ℃','#ffa24a') if T<1160 else ('1,200 ℃','#ffd23c') if T<1320 else ('1,400 ℃','#fff6c8')
        if T>=640: tag('약 '+nm,(0,-1.4,2.95),96,c,ease(T,640,720))
        k_=pop(t,7.75); al=1-ease(t,9.35,9.5)
        if k_ and al>0: tag('붉은색',(2.65,-1.4,.75),80,'#ff7a5c',min(1,k_)*al,max(.05,k_))
        k_=pop(t,10.0); al=1-ease(t,10.75,10.9)
        if k_ and al>0: tag('노란색',(2.65,-1.4,.75),80,'#ffd23c',min(1,k_)*al,max(.05,k_))
        k_=pop(t,10.95)
        if k_: tag('거의 흰색',(2.60,-1.4,.75),80,'#fff6dc',min(1,k_),max(.05,k_))
        z=ease(t,s0(2)-.2,s0(3)); cam((-.3+.6*z,-17.0+1.5*z,.75),(0,0,-.35),52,.5)
    elif t<s0(4)-.3:                                  # 같은 공이 별로 : 표면 온도에 따라 적 → 황 → 백 → 청
        a=s0(3); u=float(np.interp(t,(a+1.0,15.05,15.42,15.68,15.95,16.18,16.55),(0,0,1,1,2,2,3))); w=t-a+.25; stars(t,1.1); g=ease(w,0,.7); star((0,0,.45),lerp(1.12,1.95,g),u,t,1,1.0,.75)
        nm=(('적색','약 3,300 ℃','#ff8a70'),('황색','약 5,500 ℃','#ffd76a'),('백색','약 9,700 ℃','#ffffff'),('청색','약 30,000 ℃','#8fb8ff'))[int(u+.5)]; al=ease(t,a+.95,a+1.2); tag(nm[0],(0,-2.2,4.15),112,nm[2],al); tag(nm[1],(0,-2.2,3.25),74,'#ffffff',al)
        k_=pop(t,a+.15); al2=1-ease(t,a+.8,a+.95)
        if k_ and al2>0: tag('별',(0,-2.2,3.7),120,'#ffd60a',min(1,k_)*al2,max(.05,k_))
        tscale(t,u,ease(t,a+.5,a+.9),-3.0); cam((.3*math.sin(t*.4),-17.2,.55),(0,0,.0),52,.5)
    elif t<s0(5)-.3:                                  # 우리 태양은 황색 별
        a=s0(4); w=t-a+.3; stars(t,1.1); R=((-3.10,.68,0,'적색'),(-1.08,.92,1,'황색'),(1.15,.85,2,'백색'),(3.10,.84,3,'청색')); f_=ease(t,a+.7,a+1.1)
        for i,(x,r,u,nm) in enumerate(R): v=pop(w,.05+.10*i); star((x,.12*i,.35),r*max(.05,v)*(1+.22*f_*(i==1)),u,t,i==1,1 if i==1 else 1-.45*f_,.55+.15*(i==1)*f_); tag(nm,(x,-1.6,-1.45),70,'#ffffff',min(1,v)*(1 if i==1 else 1-.35*f_))
        k_=pop(t,a+.75)
        if k_: tag('태양',(-1.08,-1.6,2.75),104,'#ffd60a',min(1,k_),max(.05,k_))
        k_=pop(t,a+1.35)
        if k_: tag('표면 약 5,500 ℃',(-.35,-1.6,-2.75),82,'#ffd76a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/3),-17.2+.4*sm(w/3),.55),(0,0,.05),52,.5)
    elif t<s0(6)-.3:                                  # 오리온자리 : 가지 않고도 비교한다
        a=s0(5); w=t-a+.3; stars(t,1.0); peak(zf,t); P={k:(x*1.12,3,z*1.08+1.75) for k,(x,z) in ORI.items()}; g=ease(w,.2,1.0)
        for i,(p,q) in enumerate(OLN): curve([P[p],tuple(lerp(P[p][j],P[q][j],max(.01,g)) for j in range(3))],.016,M((.45,.62,1),.5,0,.9))
        for k,p in P.items():
            if k=='be': star(p,.42,0,t,1,1.1,1.25)
            elif k=='ri': star(p,.36,2.6,t,0,1.2,1.25)
            else: star(p,.13,2.4,t,0,1.3,1.5)
        k_=pop(w,.75)
        if k_: tag('베텔게우스',(-1.55,1.5,4.80),64,'#ff8a70',min(1,k_),max(.05,k_)); tag('리겔',(2.95,1.5,.35),64,'#a9caff',min(1,k_),max(.05,k_))
        k_=pop(t,a+2.35)
        if k_: tag('더 뜨거운 별',(1.75,1.5,-.85),84,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/4),-17.4,.45),(0,0,.0),52,.5)
    else:                                             # 예고 : 하늘을 가로지르는 뿌연 띠
        u=t-s0(6)+.3; stars(t,2.0+4.2*ease(u,.2,1.4)); peak(zf,t); e_=1-math.exp(-1.6*max(0,u-.2)); jball((-5.6+3.75*e_,-1.2,zf+.62),.55,3.75*e_/.55,0); L=bpy.data.lights.new('jl','POINT'); L.energy=40; L.color=(1,.45,.15); ob('jl',L,(-1.85,-3,zf+1.6)); k_=pop(u,1.75)
        if k_: tag('?',(1.2,-1.2,1.9),260,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/4),-17.4,.45),(0,0,.0),52,.5)
SC['star4']=dict(f=s4)
