# ================= 빛과 파동 7 파동의 발생과 전달 : 해 질 녘 바다. PARKTICLE 은 물 위에 뜬 공 =================
L7Y='#ffd60a'
def CW(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def l7_sky(zh=-1.0,k=1.0,sun=(2.3,2.0)):                   # 노을
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.50,.34,.42,1); bg.inputs[1].default_value=.38*k
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[2],zh-1,zh+30,0,1),((0,(1,.48,.16)),(.14,(.95,.30,.16)),(.36,(.40,.13,.28)),(.70,(.08,.055,.22)),(1,(.03,.03,.13)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.72*k; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-90,62,-30),(90,62,-30),(90,62,60),(-90,62,60)],emi(('l7sky',k),f)); o=ball((sun[0]*4.3,58,zh+sun[1]*4.0),5.2,M((1,.72,.34),.5,0,round(2.6*k,1)),(1,.05,1)); o.visible_shadow=False
    rg=random.Random(4)
    for i in range(11): x=rg.uniform(-34,34); z=zh+rg.uniform(11,27); o=ball((x,56,z),1,M((.95,.42,.34),.8,0,round(.50*k,2))); o.scale=(rg.uniform(4,9),.1,rg.uniform(.22,.55)); o.visible_shadow=False
    area((7,-5,8),5,620*k,(1,.70,.46),(0,-2,-1)); area((-7,-10,5),5,520*k,(.80,.80,1),(0,-2,-1))
def l7_sea(h,zs,t,yf=-2.4,yb=56,lit=0):                    # 물결 + 앞쪽 단면. h(x,y)
    m,n,b,A,L=nodes('l7s%s'%lit); g=A('ShaderNodeNewGeometry'); no=A('ShaderNodeTexNoise'); no.noise_dimensions='4D'; no.inputs['Scale'].default_value=1.3; no.inputs['Detail'].default_value=6; no.inputs['W'].default_value=t*.35; mp=A('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.5,1); L(g.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],no.inputs['Vector']); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.2; L(no.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); b.inputs['Base Color'].default_value=(.008,.085,.15,1); b.inputs['Roughness'].default_value=.12; b.inputs['Specular IOR Level'].default_value=.8
    ys=np.r_[np.linspace(yf,4,44),np.geomspace(4.3,yb,46)]; grid(-46,46,ys,360,lambda x,y:zs+h(x,y),m).visible_shadow=False
    xs=np.linspace(-9,9,220); zt=zs+h(xs,np.full_like(xs,yf)); q=len(xs); vs=[(x,yf,zs-12) for x in xs]+[(x,yf,z) for x,z in zip(xs,zt)]
    def fr(A,L): r=ramp(A,L,zfac(A,L,zs-6.5,zs+.6),((0,(.003,.016,.05)),(.5,(.006,.07,.15)),(1,(.02,.27,.38)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.85+lit; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    me=bpy.data.meshes.new('fr'); me.from_pydata(vs,[],[(i,i+1,q+i+1,q+i) for i in range(q-1)]); ob('fr',me,m=emi(('l7f',lit),fr)).visible_shadow=False
    curve([(x,yf-.02,z) for x,z in zip(xs,zt)],.045,M((.72,.95,1),.3,0,1.3))
def l7_dash(x,y,z0,z1,c=(1,1,1),r=.028):                   # 처음 자리 점선
    for i in range(int((z1-z0)/.34)): cyl((x,y,z0+i*.34),(x,y,z0+i*.34+.19),r,M(c,.5,0,1.6),n=8)
def l7_ud(x,y,z,l,c,k=1):                                  # 위아래 화살표
    m=M(c,.4,0,1.2); arrow((x,y,z),(x,y,z+l*k),m,.10); arrow((x,y,z),(x,y,z-l*k),m,.10)
def l7_boat(p,s,a,t):                                      # 작은 고깃배
    e=bpy.data.objects.new('bt',None); S.collection.objects.link(e); e.location=p; e.scale=(s,)*3; e.rotation_euler=(0,a,0); n=18; vs=[]
    for j in range(n+1):
        v=j/n*2-1; w=.62*max(.02,1-abs(v)**2.6); x=1.9*v; zt=.55+.28*v*v
        vs+=[(x,-w,zt),(x*.90,-w*.72,-.05),(x*.82,0,-.28),(x*.90,w*.72,-.05),(x,w,zt)]
    me=bpy.data.meshes.new('hl'); me.from_pydata(vs,[],[(j*5+q,j*5+q+1,j*5+q+6,j*5+q+5) for j in range(n) for q in range(4)]+[(j*5,j*5+5,j*5+9,j*5+4) for j in range(n)]); ob('hl',me,m=M('#e9e4d8',.5),parent=e); curve([(1.91*v,-.63*max(.02,1-abs(v)**2.6)-.02,.55+.28*v*v) for v in np.linspace(-1,1,40)],.06,M('#d8452f',.4)).parent=e
    for bx,p_,m in(((1.15,.72,.85),(.35,0,.92),M('#f4f1ea',.5)),((1.35,.90,.10),(.35,0,1.38),M('#2d6f8e',.5)),((.34,.03,.34),(.10,-.37,1.02),M((1,.80,.40),.3,0,2.2)),((.34,.03,.34),(.60,-.37,1.02),M((1,.80,.40),.3,0,2.2))): box(bx,p_,m,.04).parent=e
    cyl((-.75,0,.5),(-.75,0,2.1),.045,M('#6b4a30',.6)).parent=e; cyl((-.75,0,2.05),(.35,0,1.45),.018,M('#333333',.6)).parent=e; ball((-.75,0,2.15),.09,M((1,.25,.15),.3,0,3.5)).parent=e; return e
def l7_house(x,y,z,s,a,c1,c2,lit=1):                       # 집
    e=bpy.data.objects.new('hs',None); S.collection.objects.link(e); e.location=(x,y,z); e.rotation_euler=(0,a,0); e.scale=(s,)*3; box((1.5,1.3,1.25),(0,0,.625),M(c1,.7),.04).parent=e; me=bpy.data.meshes.new('rf'); me.from_pydata([(-.95,-.8,1.2),(.95,-.8,1.2),(.95,.8,1.2),(-.95,.8,1.2),(0,-.8,2.05),(0,.8,2.05)],[],[(0,1,4),(2,3,5),(1,2,5,4),(3,0,4,5),(0,3,2,1)]); ob('rf',me,m=M(c2,.6),parent=e)
    for q in(-.38,.38): box((.36,.04,.38),(q,-.66,.78),M((1,.78,.38),.3,0,1.8),.02).parent=e
    return e
def light7(t):
    KX=2*math.pi/5.4; OM=2*math.pi/1.75; rip=lambda x,y:.03*np.sin(x*2.3+t*2.1+y*.8)+.022*np.sin(y*2.1+t*1.7+x*.5)
    if t<s0(2)-.2:                                        # 파도는 오는데 공은 제자리
        zs=-1.55; T1=.84; h=lambda x,y:.52*np.sin(KX*x+OM*t+.10*y)*np.exp(-np.maximum(0,np.asarray(y)-6)/26)+rip(x,y); R_=.56; bx,by=.55,-1.3; z=zs+float(h(bx,by))+.16; l7_sky(zs); l7_sea(h,zs,t); q=opening(t,(-2.35,-6,2.52),.0128,(bx,by,z),T1,R_)
        if q: jball(q[0],q[1],q[2],0)
        else: f=t-T1; z-=.45*math.exp(-3.5*f)*math.sin(min(f*9,3.14*3)); jball((bx,by,z),R_,.14*math.sin(OM*t),0)
        puff((bx,by-.7,zs+.2),.9,(t-T1)/.5)
        for i in(-1,0,1,2):                               # 마루를 따라가는 화살표
            xc=((math.pi/2-OM*t+.24)/KX+8.1)%16.2-8.1+i*5.4; xc=(xc+8.1)%16.2-8.1
            if abs(xc)<5.6 and t>.5: arrow((xc+.55,-2.6,zs+1.02),(xc-.55,-2.6,zs+1.02),M((.25,.75,1),.4,0,1.3),.09)
        TP=CW('물에 뜬'); g=ease(t,TP-.05,TP+.3)
        if g>.03: l7_dash(bx,by+.75,zs-.1,zs-.1+2.5*g,(1,.84,.04))
        for nm,T,T_e,c,s_ in(('제자리!',TP+.75,s0(1)+.15,L7Y,128),('왜 안 가지?',s0(1)+.95,99,L7Y,120)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(bx,-2.5,zs+3.15),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.35+.7*sm(t/5),-17.0,1.6),(0,0,-.2),56)
    elif t<s0(3)-.2:                                      # 옆에서 : 물결은 옆으로, 공은 위아래로
        u=t-s0(2)+.2; zs=-.75; A_=.80; h=lambda x,y:A_*np.sin(KX*x+OM*.72*t)*np.exp(-np.maximum(0,np.asarray(y)-5)/20)+.5*rip(x,y); bx,by=.9,-2.50; z=zs+float(h(bx,-2.4)); l7_sky(zs,.9); l7_sea(h,zs,t); TW=CW('물결은'); TB=CW('공은 *위'); l7_dash(bx,-2.46,zs-1.9,zs+2.1,(1,.84,.04)); jball((bx,by,z),.58,0,0); g=ease(t,TW,TW+.3); b_=ease(t,TB,TB+.3)
        xc=((math.pi/2-OM*.72*t)/KX+8.1)%16.2-8.1
        if g>.03:
            for i in range(3):
                x=(xc+i*5.4+8.1)%16.2-8.1
                if abs(x)<5.2: ball((x,-2.55,zs+A_+.05),.13,M((.30,.80,1),.3,0,2)); arrow((x+.75*g,-2.6,zs+A_+.50),(x-.75*g,-2.6,zs+A_+.50),M((.25,.75,1),.4,0,1.3),.11)
        k_=pop(t,TW+.1)
        if k_: tag('물결은 옆으로',(-2.15,-2.6,4.45),92,'#7fd0ff',min(1,k_),max(.05,k_))
        if b_>.03: l7_ud(bx+1.05,-2.9,zs,1.15,(1,.55,.04),b_)
        k_=pop(t,TB+.35)
        if k_: tag('공은 위아래로',(2.25,-2.6,3.25),92,L7Y,min(1,k_),max(.05,k_))
        cam((-.2+.4*sm(u/5),-17.0,1.5),(0,0,.0),56)
    elif t<s0(5)-.25:                                     # 물방울도 제자리, 진동만 퍼져 나간다
        u=t-s0(3)+.2; zs=.35; A_=.62; w=OM*.85; T0=s0(3)+.1; V=w/KX; TP=CW('그 *진동'); TI=CW('이게 *파'); TM_=CW('*매질'); lit=round(.45*ease(t,s0(4)+.1,s0(4)+.5),2)
        def h1(x):
            x=np.asarray(x,float); a=np.abs(x); d=V*np.maximum(0,t-T0)-a; e=np.clip(d/1.6,0,1); return A_*np.sin(KX*np.maximum(0,d))*e*e*(3-2*e)*np.exp(-a*.035)
        h=lambda x,y:h1(np.sqrt(np.asarray(x)**2+(np.asarray(y)+2.4)**2))+.35*rip(x,y); l7_sky(zs,.85); l7_sea(h,zs,t,lit=lit); hz=lambda x:float(h1(x)); jball((0,-2.50,zs+hz(0)),.46,0,0)
        for r in range(4):
            dz=.75+.86*r
            for c in range(-7,8):
                x=c*.74; z=zs-dz+hz(x)*math.exp(-dz*.22); hi=abs(c)==4
                if c==0 and r==0: z-=.10
                ball((x,-2.52,z),.17,M((1,.62,.03),.3,0,.9) if hi else M((.25,.72,.95),.3,0,.55))
        for c in(-4,4): l7_dash(c*.74,-2.47,zs-4.0,zs+1.0,(1,.84,.04),.022)
        g=ease(t,TP,TP+.5)
        if g>.03:
            for sg in(-1,1): arrow((sg*1.1,-2.7,zs+1.55),(sg*(1.1+2.9*g),-2.7,zs+1.55),M((.25,.75,1),.4,0,1.3),.12)
        for nm,T,T_e,c,s_ in(('물은 제자리',s0(3)+.35,TP,L7Y,104),('진동만 퍼진다!',TP+.1,TI,'#7fd0ff',104),('파동',TI+.05,s0(4),L7Y,160),('물 = 매질',TM_+.05,99,L7Y,140)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(0,-2.6,4.35),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.2+.4*sm(u/8),-17.0,1.9),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 지진 : 땅은 제자리에서 흔들리고 흔들림만 간다
        u=t-s0(5)+.25; zs=.15; T0=s0(5)+.55; V=1.95; ex=-3.9; w=2*math.pi/.62; l7_sky(-.4,.55,(-9,9)); TF=CW('그 *흔')
        def g1(x,d=0):
            x=np.asarray(x,float); s_=V*np.maximum(0,t-T0)-np.sqrt((x-ex)**2+(d-2.2)**2)+2.2; e=np.clip(s_/.9,0,1); return .15*np.sin(w*np.maximum(0,s_)/V)*e
        xs=np.linspace(-9,9,260)
        for i,(d0,d1,c) in enumerate(((0,.34,'#5f8a3c'),(.34,1.35,'#9a683f'),(1.35,2.6,'#7d5233'),(2.6,15,'#5b4134'))):
            a=zs-d0+g1(xs,d0); b=zs-d1+(g1(xs,d1) if d1<9 else 0*xs); q=len(xs); me=bpy.data.meshes.new('gr'); me.from_pydata([(x,-2.4,z) for x,z in zip(xs,b)]+[(x,-2.4,z) for x,z in zip(xs,a)],[],[(j,j+1,q+j+1,q+j) for j in range(q-1)]); ob('gr',me,m=T_('l7g%d'%i,c,c,2,.8,.95,0,.3,8))
        grid(-30,30,np.linspace(-2.4,40,60),200,lambda x,y:zs+g1(x)*np.exp(-np.maximum(0,y)/12),T_('l7gt','#4c7a35','#79a447',1.6,.8,.95,0,.4,8))
        rg=random.Random(9)
        for i in range(44): x=rg.uniform(-5.6,5.6); d=rg.uniform(.6,3.7); o=ball((x,-2.44,zs-d+float(g1(x,d))),rg.uniform(.07,.17),M(('#c49a6c','#4a3327','#b38a63')[i%3],.8)); o.scale=(1.3,.5,.9)
        for x,c1,c2,s_ in((-2.75,'#f1e3c8','#c9503b',1.0),(3.35,'#dfe8ee','#3f6f9e',1.0)): a=(float(g1(x+.3))-float(g1(x-.3)))/.6; l7_house(x,-.9,zs+float(g1(x)),s_,-a*.45,c1,c2)
        for x in(-.9,1.1): z=zs+float(g1(x)); cyl((x,1.2,z),(x,1.2,z+.9),.09,M('#6b4a30',.7)); ball((x,1.2,z+1.45),.72,M('#4f7f3b',.8),(1,1,1.1))
        px=.35; jball((px,-2.72,zs-1.0+float(g1(px,1.0))),.34,0,0); l7_dash(px,-2.5,zs-1.75,zs-.2,(1,.84,.04),.024)
        z0=zs-2.2; v=ease(t,T0-.3,T0); star=ball((ex,-2.5,z0),.30*max(.01,v)*(1+.12*math.sin(t*16)),M((1,.16,.04),.4,0,3))
        if v: tag('지진',(ex+.15,-2.7,z0-.75),84,'#ff8a78',v,1)
        for i in range(4):
            r=V*(t-T0)-i*V*.62
            if .2<r<11:
                C=[(ex+r*math.cos(a),-2.5,z0+r*math.sin(a)) for a in np.linspace(-1.5,1.6,70)]; C=[c for c in C if c[2]<zs-.25 and c[2]>zs-4.1 and c[0]<6]
                if len(C)>3: curve(C,.035,M((1,.55,.20),.4,0,1.5))
        g=ease(t,TF,TF+1.3)
        if g>.03: arrow((-2.4,-2.9,zs+3.0),(-2.4+5.0*g,-2.9,zs+3.0),M((1,.50,.10),.4,0,1.3),.13)
        for nm,T,T_e,c,s_ in(('땅은 제자리',CW('땅은')+.05,TF,L7Y,104),('흔들림만 간다!',TF+.05,99,'#ffb060',110)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(0,-2.6,4.45),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.2+.4*sm(u/5),-17.0,1.9),(0,0,.1),56)
    else:                                                 # 예고 : 물결이 닿은 배
        u=t-s0(6)+.3; zs=-1.4; T0=s0(6)-.1; V=3.0; bx=.2
        def h1(x): x=np.asarray(x,float); d=V*max(0,t-T0)-(7-x); e=np.clip(d/2,0,1); return .42*np.sin(KX*np.maximum(0,d))*e
        h=lambda x,y:h1(x)+rip(x,y); l7_sky(zs,.50,(-2.0,1.6)); l7_sea(h,zs,t); z=zs+float(h1(bx)); a=-math.atan2(float(h1(bx+.9))-float(h1(bx-.9)),1.8); l7_boat((bx,-1.2,z+.12),1.30,a*.6,t); jball((bx-1.5*math.cos(a*.6),-1.5,z+1.28+1.5*math.sin(a*.6)),.30,0,0); k_=pop(t,CW('*무엇*')+.15); g=ease(t,T0+.2,T0+.9)
        xc=7-V*max(0,t-T0)+5.4/4
        if g>.03 and xc>2.9: arrow((xc+.8,-2.7,zs+1.0),(xc-.8,-2.7,zs+1.0),M((.25,.75,1),.4,0,1.3),.11)
        if k_: tag('?',(bx+.2,-2.4,zs+4.0),190,L7Y,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/3.6),-17.0,1.5),(0,0,-.05),56)
SC['light7']=dict(f=light7)
