# ================= 빛 5 물체의 색 : 밤의 극장 무대 (조명 색이 바뀌면 실제로 그 빛만으로 다시 계산된다) =================
WH=(1,.96,.90); GR=(0,1,.0); RD=(1,.02,.0); BL_=(.02,.10,1)
def mixc(a,b,u): return tuple(x+(y-x)*sm(u) for x,y in zip(a,b))
L5A=Vector((-4.4,3.0,9.0))                        # 빛줄기가 나오는 왼쪽 조명
def l5_stage(c,t,k=1.0,beam=1.0,zf=-3.6,tx=0,aim=None):     # 무대 : 모든 조명이 색 c 하나뿐이다
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(c[0]*.006,c[1]*.006,c[2]*.006,1); bg.inputs[1].default_value=1
    box((44,30,.4),(0,3,zf-.2),T_('stg','#6b4a2e','#a9794c',1.2,.28,.55,0,.12,8,stretch=(.25,2.2,1),fine=6),.02)
    for i in range(24): box((.02,30,.02),(-13.2+i*1.15,3,zf+.004),M('#1b1008',.9),.004)
    cu=T_('cur','#b9b2ab','#efe9e2',1.6,.75,.95,0,.10,6)                          # 막 : 흰 천이라 조명 색을 그대로 띤다
    grid(-16,16,np.linspace(0,26,60),420,lambda X_,Y_:0*X_,cu); o=S.collection.objects[-1]; V=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); x,z=V[:,0].copy(),V[:,1].copy(); V[:,2]=zf+z; V[:,1]=9.5+.45*np.sin(x*3.1+.6*np.sin(x*.7))+.10*np.sin(x*7.3+z*.15); o.data.vertices.foreach_set('co',V.ravel()); o.data.update()
    up=0 if t<s0(2)-.2 else 2.0; bl=M('#0b0c10',.35,.6); cyl((-12,3.2,7.6+up),(12,3.2,7.6+up),.13,bl)
    for i,x in enumerate((-4.4,-1.5,1.5,4.4)):                                     # 무대 조명
        a=Vector((x,3.0,7.0+up)); d=((aim if aim and i==0 else Vector((tx*.8,0,-1.2)))-a).normalized(); cyl(a-d*.55,a+d*.55,.34,bl,.46); cyl(a+d*.53,a+d*.56,.42,M(tuple(max(.02,v) for v in c),.4,0,5)); cyl((x,3.2,7.6+up),(x,3.0,7.0+up),.05,bl)
        if beam:
            def f(A,L):
                g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); L(_mth(A,L,'MULTIPLY',_mapr(A,L,s.outputs[2],zf,7,.0,.075*beam),_mapr(A,L,lw.outputs['Facing'],.15,.95,1,0)),e.inputs[1]); ad=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); return ad.outputs[0]
            o=cyl(a+d*.6,a+d*11,.42,emi(('bm',tuple(round(v,2) for v in c),round(beam,2)),f),2.1); o.visible_shadow=False
    for p,sz,e in(((-5,-7,8),2.2,900),((5,-6,7),2.2,620),((0,5,8.5),4,900),((-3,-9,1),3,120)): area(p,sz,e*k,c,(tx,0,-1.5)); S.collection.objects[-1].visible_glossy=p[2]>5
BER=((0,-1.12),(.16,-1.05),(.36,-.84),(.60,-.50),(.80,-.12),(.92,.24),(.93,.50),(.80,.72),(.54,.84),(.22,.86),(0,.84))
def berry(p,R,u=1,rot=(0,0,0),dark=0):              # PARKTICLE 의 역할 : 딸기. 줄과 p⃗ 는 스스로 빛나지 않는 흰 칠이다
    u=max(0,min(1,u)); e=bpy.data.objects.new('be',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=rot; q=np.linspace(0,1,61); bz=np.array(BER); ti=np.linspace(0,1,len(bz)); w=sm(u)
    def cr(y): 
        out=[]
        for v in q:
            i=min(len(y)-2,int(v*(len(y)-1))); f=v*(len(y)-1)-i; a,b,c,d=y[max(0,i-1)],y[i],y[i+1],y[min(len(y)-1,i+2)]; out.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
        return np.array(out)
    r=(np.sin(q*math.pi)*(1-w)+np.maximum(0,cr(bz[:,0]))*w)*R; z=(-np.cos(q*math.pi)*(1-w)+cr(bz[:,1])*w)*R; r[0]=r[-1]=1e-4
    if u<1: m=mat('bem',mixc((.95,.155,.012),(.80,.010,.008),w),.24,0,(1,.13,.01),.30*(1-w))
    else: m=_m.setdefault(('ber',),mat('ber',(.80,.0035,.004),.26))
    m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.35; ob('be',lathe(list(zip(r,z)),m,72),parent=e)
    rad=lambda zz:float(np.interp(zz,z,r)); wh=M('#fff6ea',.5) if u>=1 else M((1,.72,.45),.4,0,4.2*(1-w)+.0)
    zl=.18*R*w; rr=rad(zl)*1.006; curve([(rr*math.cos(a),rr*math.sin(a),zl) for a in np.linspace(0,2*math.pi,97)[:-1]],R*.026,wh,True,e)
    def f(a,b): zz=.50*R*w+(1-w)*.45*R+b; rq=rad(zz)*1.012; qn=a/max(.2*R,rq); return (rq*math.sin(qn),-rq*math.cos(qn),zz)
    engrave(e,R*.62,f,1-w)
    if u>.55:
        g=ease(u,.55,1); sd=M('#e8c25a',.45); 
        for i in range(120):                                                       # 씨
            zz=(-1.0+1.72*(i+.5)/120)*R; a=i*2.39996; rq=rad(zz)
            if abs(zz-zl)<.075*R or (zz>.12*R and math.cos(a+math.pi/2)>.86 and zz<.86*R): continue
            o=ob('sd',sph(.034*R*g,sd,(1,.5,1.7)),(rq*math.cos(a)*1.0,rq*math.sin(a)*1.0,zz),parent=e); o.rotation_euler=(0,0,a+math.pi/2)
        lf=T_('leaf5','#0d5a12','#2c9a2a',5,.45,.65,0,.25)
        for i in range(9):
            a=i*2*math.pi/9; n=9; vs=[]; 
            for j in range(n+1): v=j/n; L_=.78*R*g*v; h=.86*R+.16*R*math.sin(v*2.6)-.30*R*v**2.2; wd_=.17*R*g*math.sin(math.pi*min(1,.12+.88*v)**.8); vs+=[(L_,-wd_,h),(L_,0,h+.03*R),(L_,wd_,h)]
            me=bpy.data.meshes.new('lf'); me.from_pydata(vs,[],[(j*3+k,j*3+k+1,j*3+k+4,j*3+k+3) for j in range(n) for k in(0,1)]); me.shade_smooth(); ob('lf',me,m=lf,parent=e).rotation_euler=(0,0,a)
        curve([(0,0,.84*R),(.03*R,0,1.05*R),(.12*R,0,1.24*R*g+.0)],.055*R,lf,parent=e)
    return e
def cup(x,y,z,s=1):                                 # 흰 컵
    m=T_('por','#f1efeb','#fbfaf7',2,.16,.24,0,.0); ob('cu',lathe([(.0001,.05),(.52,.05),(.58,0),(.64,.04),(.86,.55),(.95,1.25),(.97,1.62),(.92,1.64),(.89,1.60),(.86,1.2),(.76,.55),(.5,.18),(.0001,.16)],m,72),(x,y,z)).scale=(s,)*3; curve([(x+s*(.90+.52*math.sin(a)),y,z+s*(.92+.46*math.cos(a))) for a in np.linspace(.15,2.95,24)],.085*s,m)
def cactus(x,y,z,s=1):                              # 초록 선인장과 파란 화분 (수업자료 물체)
    ob('po',lathe([(.0001,0),(.55,0),(.72,.85),(.80,.85),(.80,1.05),(.68,1.05),(.66,.9),(.0001,.9)],mat('pot5',(.004,.05,.62),.35),56),(x,y,z)).scale=(s,)*3; gm=mat('cac5',(.006,.33,.012),.55); n=14
    for dx,dz,h,r in((0,.9,1.9,.46),(-.62,1.75,.8,.22),(.62,1.45,.95,.22)):
        vs=[];fs=[];K=18;m=n*6
        for j in range(K+1):
            v=j/K; rr=r*min(1,math.sqrt(max(0,1-max(0,(v-.72)/.28)**2))+.001)
            for i in range(m): a=2*math.pi*i/m; q=rr*(1+.09*math.cos(n*a)); vs.append((q*math.cos(a),q*math.sin(a),h*v))
        fs=[(j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i) for j in range(K) for i in range(m)]; me=bpy.data.meshes.new('ca'); me.from_pydata(vs,[],fs); me.shade_smooth(); ob('ca',me,(x+dx*s,y,z+dz*s),gm).scale=(s,)*3
        if dx: curve([(x,y,z+(dz+.12)*s),(x+dx*s*.8,y,z+(dz-.02)*s),(x+dx*s,y,z+(dz+.12)*s)],.17*s,gm)
def table(z=-2.55,w=4.6):
    m=T_('tb5','#cfc8bf','#efeae3',2,.20,.35,0,.03); ob('tb',lathe([(.0001,-.26),(w*.96,-.26),(w,-.20),(w,-.05),(w*.985,0),(.0001,0)],m,120),(0,.4,z)); cyl((0,.4,z-1.2),(0,.4,z-.26),.42,M('#1a1b20',.3,.8))
def beamray(a,b,c,t,k=1,n=7,r=.05,cut=1.0):         # 빛 한 줄기 : 흐르는 점선 (빛 자체이므로 조명과 관계없이 제 색)
    a,b=Vector(a),Vector(b); D=(b-a).length; cyl(a,a+(b-a)*cut,r*.45,M(c,.4,0,.55*k)).visible_shadow=False
    for i in range(n):
        v=(t*.75+i/n)%1; e=min(cut,v+.45/n)
        if v<cut and e>v: cyl(a+(b-a)*v,a+(b-a)*e,r,M(c,.4,0,2.0*k)).visible_shadow=False
def eye(p,r=.72,look=(-1,0,0)):
    q=(Vector(look)).to_track_quat('Z','Y').to_euler(); e=bpy.data.objects.new('ey',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=q; ob('ey',sph(r,mat('eye5',(.92,.90,.88),.12)),parent=e)
    for rr,h,c in((.46,.012,(.10,.045,.015)),(.22,.03,(.002,.002,.002))): z=math.sqrt(1-rr*rr)*r; ob('ir',lathe([(.0001,r*1.0+h-.02),(rr*r*.6,r*.955+h),(rr*r,z+h)],mat('ir5%.2f'%rr,c,.08),48),parent=e)
def l5(t):
    G0=1.20; G1=s0(1)+1.75
    if t<s0(2)-.2:                                        # 공 → 딸기 → 조명만 바꿨는데 까맣게
        u=ease(t,G0,G0+.14)*(1-ease(t,G1,G1+.5)); c=mixc(WH,GR,u); l5_stage(c,t); table(); cactus(-2.55,.7,-2.55,.92); cup(2.35,.3,-2.55,1.0); T1=.85; p0=(-.05,-.55,-1.12)
        cyl((p0[0],p0[1],-2.55),(p0[0],p0[1],-2.36),.52,T_('por','#f1efeb','#fbfaf7',2,.16,.24,0,.0),.80)
        q=opening(t,(-2.35,-6,1.72),.0128,p0,T1,.70)
        if q: p,r_,sp=q; mu=(t-.48)/.34; (berry(p,r_+(1.12-r_)*sm(mu),mu,(0,sp*(1-sm(mu)),0)) if mu>0 else jball(p,r_,sp,0)); puff(p,.9,(t-.56)/.35)
        else: berry(p0,1.12,1,(0,.05*math.exp(-6*(t-T1))*math.sin(26*(t-T1)),.0))
        v=sm(t/s0(2)); cam((-.35+.7*v,-17.2+1.5*v,.9),(0,0,-.35),56,.35)
    elif t<s0(6)-.3:                                      # 흰빛 속 여러 색 → 빨강만 반사 → 눈 ; 초록 조명에는 빨강이 없다
        gn=t>=s0(5)-.35; c=GR if gn else WH; l5_stage(c,t,.42 if not gn else .60,.25,aim=Vector((-1.10,-1.5,-1.15))); table(-3.0,3.2); p0=(-1.55,-.5,-1.62); R=1.05; berry(p0,R,1,(0,0,0)); cyl((p0[0],p0[1],-3.0),(p0[0],p0[1],-2.76),.52,T_('por','#f1efeb','#fbfaf7',2,.16,.24,0,.0),.80); y=-1.5; hit=Vector((-1.10,y,-1.15)); src=L5A+(hit-L5A).normalized()*.58; nrm=Vector((.80,0,1.0)).normalized()*.23; side=Vector((.9,0,.38)).normalized()*.36
        cs=((RD,-1),(GR,0),(BL_,1)); ey=Vector((3.15,y,1.65)); eye(ey,.80,(hit-ey).normalized()+Vector((0,-.75,0)))
        if not gn:
            a=ease(t,s0(2)-.1,s0(2)+.7); ab=ease(t,s0(3)+1.35,s0(3)+1.9); rf=max(0,min(1,(t-s0(3)-.35)/.80)); fl_=max(0,math.sin((t-s0(4)-.15)*7.5)) if s0(4)+.15<t<s0(4)+1.80 else 0; go=ease(t,s0(4)-.1,s0(4)+.7)
            for c_,i in cs: beamray(src+side*i*.62,hit+side*i*.75,c_,t,1,11,.060,a*(1 if i==-1 or ab<=0 else 1))
            if t>s0(2)+.3: tag('하얀 빛',(-1.35,y,4.35),84,'#ffffff',ease(t,s0(2)+.3,s0(2)+.5))
            if rf>0:
                s_=hit-side*.75; beamray(s_,ey-Vector((.62,0,.42)),RD,t,1.1+1.6*fl_,8,.070+.030*fl_,rf); tag('반사',(1.05,y,-.75),84,'#ff6a55',ease(rf,.4,.8))
                for z_ in(.15,.75,1.35):                      # 눈에 들어오는 순간 반짝
                    v_=(t-s0(4)-z_)/.60
                    if 0<v_<1: RINGS.append((tuple(ey-Vector((.55,.35,.36))),.42,v_))
            if ab>0:
                tag('흡수',(-3.42,y,-1.55),84,'#ffffff',ab); LEAD.append(((-2.86,y,-1.55),(-2.18,y,-1.50),'#ffffff',ab))
                for c_,i in cs[1:]: w_=((t-s0(3)-1.35)*1.4)%1; q_=hit+side*i*.75+Vector((-.20,.0,-.45))*w_; ball((q_[0],y-.02,q_[2]),.12*(1-w_)+.01,M(c_,.4,0,1.6*(1-w_)))
            if go>.6: tag('빨갛게 보여!',(1.70,y,3.05),80,'#ff6a55',ease(go,.6,1))
        else:
            u=t-s0(5)+.35; beamray(src,hit,GR,t,1,11,.075,ease(u,.1,.7)); k_=pop(u,1.9)
            if k_: tag('빨간빛 없음',(1.55,y,-.55),84,'#ff6a55',min(1,k_),max(.05,k_))
            tag('초록 조명',(-1.25,y,4.35),80,'#7cf29a',ease(u,.2,.4)); w_=(u*1.4)%1; ball((hit[0]-.2*w_,y-.02,hit[2]-.45*w_),.12*(1-w_)+.01,M(GR,.4,0,1.6*(1-w_)))
            k2=pop(u,3.0)
            if k2: tag('까맣게!',(1.70,y,3.05),92,'#ffd60a',min(1,k2),max(.05,k2))
        v=sm((t-s0(2))/(s0(6)-s0(2))); cam((-.3+.6*v,-17.2+.5*v,.75),(0,0,.05),56,.45)
    elif t<s0(7)-.35:                                     # 흰 컵은 조명 색 그대로
        u=t-s0(6)+.3; l5_stage(GR,t); table(); cactus(-2.75,1.0,-2.55,.86); berry((-.55,.1,-1.45),.88); cyl((-.55,.1,-2.55),(-.55,.1,-2.38),.42,T_('por','#f1efeb','#fbfaf7',2,.16,.24,0,.0),.66); cup(1.75,-.7,-2.55,1.25)
        k_=pop(u,.8)
        if k_: tag('흰 컵',(1.75,-1.6,.15),84,'#ffffff',min(1,k_),max(.05,k_)); LEAD.append(((1.75,-1.6,-.22),(1.75,-1.6,-1.05),'#ffffff',min(1,k_)))
        view(u,s0(7)-s0(6),-.35,16.6,.35,1.6,x=.25*sm(u/2),h=1.0)
    else:                                                 # 예고 : 빨강, 초록, 파랑 전구뿐인 화면에 노란 바나나?
        u=t-s0(7)+.35; l5_stage((.62,.72,1),t,.20,0); table(-3.0,3.6); box((5.9,.35,4.1),(0,.6,.35),M('#0b0c10',.25,.5),.18); box((5.5,.06,3.7),(0,.40,.35),M((1,.62,.0),.4,0,.95),.04); cyl((0,.8,-3.0),(0,.8,-1.7),.25,M('#0b0c10',.3,.6)); box((2.2,1.2,.12),(0,.7,-2.94),M('#0b0c10',.3,.6),.05); area((0,-.6,.35),3,90,(1,.62,.05),(0,-5,-2))
        for i,(c_,nm) in enumerate(((RD,'빨강'),(GR,'초록'),(BL_,'파랑'))): q_=pop(u,.9+.22*i); x=-1.5+1.5*i; (ball((x,-1.2,-1.95),.36*q_,M(c_,.25,0,1.7)) if q_>.02 else None)
        q_=pop(u,2.5)
        if q_: tag('노란색?',(0,-.2,.45),130,'#ffffff',min(1,q_),max(.05,q_))
        e_=1-math.exp(-1.6*max(0,u-.3)); jball((-5.6+2.75*e_,-1.9,-3.0+.52),.50,(2.75*e_)/.50,0); view(u,4.2,-.2,17.2,.35,.8,h=.9)
SC['light5']=dict(f=l5)
