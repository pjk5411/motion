# ================= 물질 1 밀도 : 민트 타일 욕실의 유리 수조. PARKTICLE 은 물에 넣은 쇠구슬 =================
P1Y='#ffd60a'
def CP(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def d1_room(k=1.0,zf=-3.4):                                # 타일 벽, 동그란 창, 수건
    nolink((.20,.34,.34)); box((44,.3,40),(0,7.5,4),T_('p1t','#4fa79f','#68bdb2',.5,.18,.30,0,.04),.02); g=M('#a9dcd2',.6)
    for i in range(-9,10): box((.05,.06,40),(i*1.35,7.33,4),g,.0)
    for i in range(-8,13): box((44,.06,.05),(0,7.33,i*1.35),g,.0)
    box((44,12,.4),(0,2.2,zf-.2),T_('p1f','#e9efe9','#ffffff',1.2,.25,.4,0,.05),.05); box((44,.3,14),(0,-3.9,zf-7.1),T_('p1g','#5fae a5'.replace(' ',''),'#77c2b8',1,.5,.7,0,.06),.05)
    cyl((2.6,7.0,4.4),(5.6,7.0,4.4),.07,M('#d9dde0',.2,.9)); box((1.5,.16,2.3),(4.1,6.85,3.3),T_('p1w','#f29a8c','#ffb9a8',6,.9,1,0,.5),.07); box((1.5,.18,.22),(4.1,6.82,2.6),M('#ffffff',.9),.03)
    area((-6,-9,8),5,780*k,(1,.97,.92),(0,0,-1)); area((7,-7,5),4,400*k,(.86,.95,1),(0,0,-1)); area((0,4,9),5,380*k,(1,1,1),(0,2,-1))
def d1_tank(t,x0,x1,z0,zs,y0=-2.2,y1=1.8,dh=lambda x:0*x):  # 유리 수조와 물
    def bk(A,L): r=ramp(A,L,zfac(A,L,z0,zs),((0,(.004,.13,.30)),(.6,(.01,.33,.52)),(1,(.06,.56,.70)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.95; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    b_=emi('p1b',bk); quad([(x0,y1,z0),(x1,y1,z0),(x1,y1,zs),(x0,y1,zs)],b_)
    for x in(x0,x1): quad([(x,y0,z0),(x,y1,z0),(x,y1,zs),(x,y0,zs)],b_)
    box((x1-x0,y1-y0,.16),((x0+x1)/2,(y0+y1)/2,z0),M('#bfe6ee',.3),.02)
    def sf(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(.30,.82,.92,1); e.inputs[1].default_value=.85; mx=A('ShaderNodeMixShader'); mx.inputs[0].default_value=.55; L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    wv=lambda x,y:zs+.035*np.sin(x*1.9+t*2.1+y)+.025*np.sin(x*3.3-t*2.7)+dh(x); grid(x0,x1,np.linspace(y0,y1,14),120,wv,emi('p1s',sf)).visible_shadow=False
    def fr(A,L): tr=A('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.66,.90,.95,1); return tr.outputs[0]
    xs=np.linspace(x0,x1,100); zt=wv(xs,y0); q=len(xs); me=bpy.data.meshes.new('fr'); me.from_pydata([(x,y0,z0) for x in xs]+[(x,y0,z) for x,z in zip(xs,zt)],[],[(i,i+1,q+i+1,q+i) for i in range(q-1)]); ob('fr',me,m=emi('p1fr',fr)).visible_shadow=False; curve([(x,y0-.01,z) for x,z in zip(xs,zt)],.030,M((.75,.98,1),.3,0,1.1))
    gl=M((.80,.97,1),.15,0,.55); zt_=zs+1.0
    for x in(x0,x1): cyl((x,y0,z0),(x,y0,zt_),.06,gl); cyl((x,y1,zs),(x,y1,zt_),.045,gl)
    for y in(y0,y1): cyl((x0,y,zt_),(x1,y,zt_),.055,gl)
    for x in(x0,x1): cyl((x,y0,zt_),(x,y1,zt_),.055,gl)
    cyl((x0,y0,z0),(x1,y0,z0),.08,gl)
def d1_log(p,r,l,roll=0,yaw=0,pit=0):                       # 통나무
    from mathutils import Matrix; e=bpy.data.objects.new('lg',None); S.collection.objects.link(e); e.matrix_world=Matrix.Translation(p)@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(pit+math.pi/2,4,'Y')@Matrix.Rotation(roll,4,'Z'); n=72; rg=random.Random(3); ph=[rg.uniform(0,6.28) for _ in range(6)]; vs=[]; R=lambda a,v:r*(1+.030*math.sin(a*9+ph[0]+v*2)+.022*math.sin(a*17+ph[1]-v*3)+.03*math.sin(a*2+ph[2]))
    for j in range(15):
        v=j/14-.5
        vs+=[(R(a,v)*math.cos(a),R(a,v)*math.sin(a),v*l) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
    me=bpy.data.meshes.new('lg'); me.from_pydata(vs,[],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(14) for i in range(n)]); me.shade_smooth(); ob('lg',me,m=T_('p1bk','#4a2c17','#8a5a34',2.2,.8,.95,0,.9,8,None,(2.5,2.5,.35),6),parent=e)
    for sg in(-1,1):
        o=ob('en',lathe([(.001,0),(r*.93,0),(r*.97,-.04)],M('#e0b27a',.75),64),(0,0,sg*(l/2+.012)),parent=e); o.rotation_euler=(0 if sg>0 else math.pi,0,0)
        for q in(.22,.42,.60,.78): curve([(r*q*(1+.04*math.sin(3*a+q*9))*math.cos(a),r*q*math.sin(a),sg*(l/2+.02)) for a in np.linspace(0,6.2832,60)[:-1]],.014,M('#a56f3c',.8),True).parent=e
    return e
def d1_cube(p,s,kind,rot=0,al=1):                           # 같은 부피 조각
    m=dict(wood=T_('p1cw','#b07a44','#dfae72',1.6,.6,.8,0,.12,7,None,(.4,2.2,2.2)),iron=T_('p1ci','#7d838a','#a4abb2',5,.28,.45,.35,.04),water=M((.10,.60,.86),.08,0,.35))[kind]; return box((s,s,s),p,m,.07,rot=(0,rot,0))
def d1_scale(x,y,z,txt,c,k,w=2.5):                          # 전자저울
    box((w,1.9,.62),(x,y,z+.31),M('#f4f6f8',.35),.12); box((w*.86,1.6,.10),(x,y,z+.70),M('#aab3bb',.25,.85),.03); box((w*.82,.06,.44),(x,y-.96,z+.31),M((.02,.05,.06),.3,0),.03)
def d1_sky():                                              # 하늘
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.45,.66,.92,1); bg.inputs[1].default_value=.55
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[2],-22,24,0,1),((0,(.62,.86,.97)),(.45,(.20,.55,.88)),(1,(.03,.17,.52)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.80; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,40,-40),(60,40,-40),(60,40,40),(-60,40,40)],emi('p1sky',f)); area((7,-8,10),5,950,(1,.95,.85),(0,0,0)); area((-7,-9,0),5,300,(.8,.9,1),(0,0,0))
def d1_cloud(x,y,z,s,sd): rg=random.Random(sd); [ball((x+s*(i-3)*.55,y+rg.uniform(-.3,.3),z+s*rg.uniform(-.05,.30)*(1 if 0<i<6 else 0)),s*(.45+.40*math.sin(math.pi*(i+.6)/7.2)),M((.97,.98,1),.95,0,.16)) for i in range(7)]
def prop1(t):
    zs=.10; z0=-3.05
    if t<s0(2)-.2:                                        # 통나무는 뜨고 쇠구슬은 가라앉는다
        T1=.84; d1_room(); R_=.30; TL=CP('커다란'); TB=CP('조그만'); bob=.05*math.sin(t*2.2); dh=lambda x:0*x; d1_tank(t,-4.45,4.45,z0,zs); d1_log((-.15,-.1,zs+.02+bob),.98,5.7,.10*math.sin(t*1.3),.26,.015*math.sin(t*1.7)); bx=2.25
        hp=(2.15,-1.2,zs+1.22); q=opening(t,(-2.35,-6,2.72),.0128,hp,T1,R_)
        if q: jball(q[0],q[1],q[2],0)
        else:                                             # 통나무 위에 있다가 굴러 물에 빠진다
            f=t-TB+.05
            if f<0: jball(hp,R_,0,0)
            else:
                u=min(1,f/.35); zb=z0+.10+R_
                if u<1: jball((hp[0]+.35*u,hp[1]-.50*u,hp[2]+.35*math.sin(math.pi*u)*1.0-1.70*u*u),R_,u*3,0)
                else: v=min(1,(f-.35)/.95); z=lerp(hp[2]-1.70,zb,v*v*(3-2*v)*.35+v*.65); jball((hp[0]+.35,hp[1]-.50,z),R_,3+v,0)
                if 0<f-.35<1.6:
                    for i in range(7): w=f-.35-.07*i; zz=zb+.3+i*.33+w*1.5; (ball((hp[0]+.35+.16*math.sin(i*2+w*5),hp[1]-.4,zz),.05+.02*(i%3),M((.8,1,1),.1,0,.7)) if 0<w and zz<zs-.05 else None)
                if .35<f<.95: w=(f-.35)/.6; [ball((hp[0]+.35+math.cos(a)*(.2+.8*w),hp[1]-.5+math.sin(a)*.3,zs+1.5*w*(1-w)*3*.6),.06*(1-w)+.01,M((.7,.95,1),.1,0,.6)) for a in np.linspace(0,6.28,10)[:-1]]
        puff((hp[0],hp[1]-.4,hp[2]),.6,(t-T1)/.5); TM_=s0(1)+.25
        for nm,T,T_e,x,z,c,s_ in(('둥둥~',TL+.95,TM_-.05,-1.7,zs+1.75,'#ffffff',112),('꼬르륵',TB+.75,TM_-.05,.75,z0+.95,P1Y,112),('통나무 30 kg',TM_,99,-1.35,zs+1.75,'#ffffff',96),('쇠구슬 30 g',TM_+.4,99,.0,z0+.95,P1Y,88)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.5,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.3+.6*sm(t/5.5),-17.0,2.2),(0,0,-.25),56)
    elif t<s0(4)-.2:                                      # 같은 부피끼리 재 본다
        u=t-s0(2)+.2; d1_room(); zt=-2.55; T=[CP('나무는 *0'),CP('물은 *1'),CP('쇠는 *7')]; TD=CP('이렇게/'); TN=CP('*밀도*라고'); box((12,3.4,.35),(0,-.6,zt-.175),T_('p1tb','#c99a63','#e6bd88',1,.4,.6,0,.1,7,None,(.3,2,2)),.08); box((11,2.8,1.6),(0,-.5,zt-1.15),M('#ffffff',.5),.08)
        for i,(k,nm,v,c) in enumerate((('wood','나무','0.5 g','#ffd9a0'),('water','물','1 g','#7fe0ff'),('iron','쇠','7.9 g','#ffffff'))):
            x=(i-1)*3.05; d1_scale(x,-.9,zt,'',c,1); a=ease(t,T[i]-.45,T[i]-.05); dz=1.5*(1-a)+.0; ps=pop(t,T[i]+.25); z=zt+.75+.72; d1_cube((x,-.9,z+dz),1.40,k); tag(nm,(x,-2.0,z+1.18+dz),92,c,ease(u,.15+.1*i,.4+.1*i))
            tag(v if ps else '0 g',(x,-2.3,zt+.33),(74 if ps else 60),'#8dffb0' if ps else '#6a9a7c',1,max(.05,ps) if ps else 1)
        for nm,Ta,T_e,c,s_ in(('모두 1 cm³씩!',s0(2)+.75,TD,'#ffffff',112),('1 cm³마다 질량',TD+.1,TN,'#ffffff',112),('밀도 = 질량 ÷ 부피',TN+.05,99,P1Y,110)):
            k_=pop(t,Ta)
            if k_ and t<T_e: tag(nm,(0,-2,3.15),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        j=3.05*ease(t,T[0]-.3,T[0])+3.05*ease(t,T[1]-.45,T[1]-.05)+0; jx=lerp(-4.5,-4.5,0)+ease(u,.2,.9)*0; k_=pop(t,T[2]+.1); hx=1.53+.0; jball((1.53,-2.05,zt+.30+.25*max(0,math.sin((t-T[2]-.3)*9))*math.exp(-2*max(0,t-T[2]-.3))*(t>T[2]+.3)),.30,0,0)
        cam((-.25+.5*sm(u/10),-17.2,1.6),(0,0,-.15),56)
    elif t<s0(5)-.25:                                     # 물보다 작으면 뜨고 크면 가라앉는다
        u=t-s0(4)+.2; d1_room(); TA=CP('*작으면*'  ) if any(c.startswith('*작으면*') for c,a,b in TM['C']) else s0(4)+.55; TB=CP('물보다 *크')-.25; d1_tank(t,-4.45,4.45,z0,zs); s_=1.55
        f=t-TA; zw=zs+3.0 if f<0 else (zs+3.0-.5*16*f*f if f<.56 else zs+.0-.62*math.exp(-2.6*(f-.56))*math.sin(6.5*(f-.56))+.03*math.sin(t*2)); zw=max(zw,zs-.7); d1_cube((-2.1,-.6,zw),s_,'wood',.06*math.sin(t*2.1)); g=t-TB; zb=z0+.08+s_/2; zi=zs+3.0 if g<0 else (zs+3.0-.5*16*g*g if g<.5 else max(zb,zs+1.0-5.0*(g-.5))); d1_cube((2.1,-.6,zi),s_,'iron'); R_=.34; jz=zs+4.2 if g<.1 else (zs+3.4-.5*16*(g-.1)**2 if g<.65 else max(z0+.08+R_,zs+.9-5.2*(g-.65))); jball((.55,-1.3,min(jz,zs+3.4)),R_,0,0)
        for x,T_0 in((-2.1,TA+.5),(2.1,TB+.52)):
            w=(t-T_0)/.6
            if 0<w<1: [ball((x+math.cos(a)*(.7+.9*w),-.6+math.sin(a)*.5,zs+2.6*w*(1-w)),.08*(1-w)+.01,M((.7,.95,1),.1,0,.6)) for a in np.linspace(0,6.28,13)[:-1]]
        tag('물 1 g/cm³',(-.1,-2.5,z0+1.7) if t<TA-.1 else (-2.55,-2.5,z0+.75),76,'#bff2ff',ease(u,.1,.35))
        for nm,T,x,z,c,sz in(('나무 0.5',TA+.75,-2.1,zs+1.75,'#ffd9a0',88),('쇠 7.9',TB+.95,2.1,z0+2.35,'#ffffff',88),('작으면 뜬다',TA+.95,-2.15,3.75,P1Y,96),('크면 가라앉는다',TB+.75,2.2,2.65,P1Y,80)):
            k_=pop(t,T)
            if k_: tag(nm,(x,-2.5,z),sz,c,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/5),-17.0,2.2),(0,0,-.25),56)
    elif t<s0(6)-.3:                                      # 헬륨 비행선
        u=t-s0(5)+.25; d1_sky(); TH=CP('공기보다'); TU=CP('하늘에'); up=.9*ease(t,TU-.2,TU+1.0); x=-.6+.9*sm(u/5); z=.55+.10*math.sin(t*1.5)+up; [d1_cloud(a+.25*u*b,c,d,e_,f_) for a,b,c,d,e_,f_ in((-5.5,.5,14,6.6,1.7,1),(4.5,.6,16,-4.3,2.0,2),(-4.2,.9,5,-4.9,1.5,3),(5.0,1.0,7,4.9,1.1,4))]
        m=T_('p1as','#f3f5f7','#ffffff',1,.3,.45,0,.03); e=bpy.data.objects.new('as',None); S.collection.objects.link(e); e.location=(x,0,z); e.rotation_euler=(0,-.05,0); o=ob('hull',lathe(g5_cr([(.001,-3.5),(.75,-3.15),(1.38,-1.9),(1.55,-.2),(1.25,1.6),(.55,3.1),(.001,3.6)],10),m,72),parent=e); o.rotation_euler=(0,-math.pi/2,0)
        for a in np.linspace(0,2*math.pi,9)[:-1]: curve([(-v,(r_+.01)*math.cos(a),(r_+.01)*math.sin(a)) for r_,v in g5_cr([(.05,-3.48),(.75,-3.15),(1.38,-1.9),(1.55,-.2),(1.25,1.6),(.55,3.1)],6)],.022,M('#c8ced6',.5)).parent=e
        rd=M('#ef5a43',.4)
        for a in(0,math.pi/2,math.pi,-math.pi/2):
            c_,s2=math.cos(a),math.sin(a); P=[(-1.9,.9),(-3.2,.35),(-3.75,.9),(-3.7,1.75),(-2.9,1.75)]; me=bpy.data.meshes.new('fn'); V=[(px,-.06*c_*sd_+rr*s2,rr*c_+.06*s2*sd_) for sd_ in(-1,1) for px,rr in P]; me.from_pydata(V,[],[(0,1,2,3,4),(9,8,7,6,5)]+[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]); ob('fn',me,m=rd,parent=e)
        box((1.9,.8,.62),(.25,0,-1.85),M('#f7c948',.4),.18).parent=e
        for i in range(3): box((.34,.05,.28),(-.3+i*.55,-.41,-1.80),M((.25,.55,.80),.2,0,.5),.03).parent=e
        jball((x+1.45,-.35,z-1.72+.05),.30,0,0)
        for i in range(3): box((.9,.04,.05),(x-4.9-.25*(i%2),-.5,z-.5+i*.5),M((1,1,1),.5,0,1),.01)
        k_=pop(t,TH+.1)
        if k_: tag('헬륨',(x+.15,-2.4,z+.05),150,'#2f7fe0' if False else P1Y,min(1,k_),max(.05,k_)); tag('공기',(3.5,-2.4,3.3),96,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,TH+.75)
        if k_: tag('헬륨 밀도 < 공기 밀도',(0,-2.4,-3.35),92,'#ffffff',min(1,k_),max(.05,k_))
        if up>.05: [arrow((a,-2,-2.1),(a,-2,-2.1+1.5*up),M((1,.84,.04),.4,0,1.2),.11) for a in(-3.6,3.6)]
        cam((-.25+.5*sm(u/5),-17.0,.2),(0,0,.0),56)
    else:                                                 # 예고 : 물에 설탕을 계속 넣으면
        u=t-s0(6)+.3; d1_room(.75); zt=-2.95; box((12,3.4,.35),(0,-.6,zt-.175),T_('p1tb','#c99a63','#e6bd88',1,.4,.6,0,.1,7,None,(.3,2,2)),.08); box((11,2.8,1.4),(0,-.5,zt-1.0),M('#ffffff',.5),.08); x0,x1=-1.55,1.55; H_=3.0; zw=zt+2.35
        d1_tank(t,x0,x1,zt+.10,zw,-1.9,.6); rg=random.Random(5); h_=.75*ease(u,.8,3.0)
        if h_>.03: ob('sg',lathe([(.001,h_),(.45,h_*.72),(.95,h_*.28),(1.40,0)],M((.96,.97,1),.8,0,.12),48),(0,-.75,zt+.18)).scale=(1,.75,1)
        for i in range(70):
            v=(u*1.15+rg.random())%1; z=lerp(zt+4.75,zt+.3+h_*.6,v); xx=.10*math.sin(i*2.3)*(1 if z>zw else 3.2); 
            if u*1.9>rg.random()+v*.9: box((.085,.085,.085),(xx+rg.uniform(-.1,.1),-.9+rg.uniform(-.2,.2),z),M((1,1,1),.5,0,.5),.01)
        e=bpy.data.objects.new('sp',None); S.collection.objects.link(e); e.location=(.15,-.9,zt+5.05); e.rotation_euler=(0,-.55-.06*math.sin(t*9),0); ob('sb',sph(.62,M('#d5dade',.2,.9),(1,.7,.35)),parent=e); cyl((.5,0,.05),(3.4,0,.35),.09,M('#d5dade',.2,.9)).parent=e; ball((0,0,.16),.52,M((1,1,1),.8,0,.2),(1,.68,.35)).parent=e
        jball((-2.55,-1.7,zt+.36),.36,0,0); k_=pop(t,CP('*끝없이*')+.15); tag('설탕',(-2.05,-2.2,zt+5.2),90,'#ffffff',ease(u,.3,.55))
        if k_: tag('?',(2.75,-2.4,zt+2.3),190,P1Y,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/3.6),-17.2,1.6),(0,0,-.15),56)
SC['prop1']=dict(f=prop1)
