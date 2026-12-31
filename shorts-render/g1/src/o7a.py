# ================= 수권 7 해류 : 진짜 해안선으로 만든 태평양과 바다 =================
# 육지 윤곽 : Natural Earth 1:110m (퍼블릭 도메인)
O7T=math.radians(38); O7K=.0675; O7KY=.098; O7Z=.75
def o7p(lon,lat,h=0):                                      # 경도·위도·높이 → 비스듬히 세운 지도 위의 자리
    v=(lat-30)*O7KY; return ((lon-185)*O7K,v*math.sin(O7T)-h*math.cos(O7T),O7Z+v*math.cos(O7T)+h*math.sin(O7T))
def o7_map(t,k=1.0):
    from mathutils import Matrix
    nolink((.10,.16,.24)); mt=Matrix(((1,0,0,0),(0,math.sin(O7T),-math.cos(O7T),0),(0,math.cos(O7T),math.sin(O7T),O7Z),(0,0,0,1)))
    m,n,b,A,L=nodes('o7s'); g=A('ShaderNodeTexCoord'); no=A('ShaderNodeTexNoise'); no.noise_dimensions='4D'; no.inputs['Scale'].default_value=5.5; no.inputs['Detail'].default_value=6; no.inputs['W'].default_value=t*.5; L(g.outputs['Object'],no.inputs['Vector']); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.45; bp.inputs['Distance'].default_value=.10; L(no.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    n2=A('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=.55; n2.inputs['Detail'].default_value=5; L(g.outputs['Object'],n2.inputs['Vector']); r=ramp(A,L,n2.outputs[0],((.35,(.004,.075,.20)),(.65,(.010,.175,.33)))); L(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.18
    me=bpy.data.meshes.new('os'); me.from_pydata([(-40,-26,0),(40,-26,0),(40,45,0),(-40,45,0)],[],[(0,1,2,3)]); ob('os',me,m=m).matrix_world=mt
    if 'o7m' not in _s:
        from mathutils.geometry import tessellate_polygon
        def land(d,h0,h1):
            V=[];F=[]
            for P in O7L:
                Q=[P[i] for i in range(len(P)) if P[i]!=P[i-1]]
                if len(Q)<3: continue
                q=np.array([((x-185)*O7K,(y-30)*O7KY) for x,y in Q]); a=((q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]).sum())
                if a<0: q=q[::-1]
                if d: e=np.roll(q,-1,0)-np.roll(q,1,0); e/=np.linalg.norm(e,axis=1)[:,None]+1e-9; q=q+np.c_[e[:,1],-e[:,0]]*d
                b=len(V); n=len(q); V+=[(x,y,h1) for x,y in q]+[(x,y,h0) for x,y in q]; F+=[tuple(b+k for k in f) for f in tessellate_polygon([[Vector((x,y,0)) for x,y in q]])]; F+=[(b+k,b+n+k,b+n+(k+1)%n,b+(k+1)%n) for k in range(n)]
            me=bpy.data.meshes.new('ld'); me.from_pydata(V,[],F); me.update(); me.use_fake_user=True; return me
        _s['o7m']=(land(0,-.02,.15),land(.055,-.02,.016))
    for me,mm in zip(_s['o7m'],(T_('o7l','#5d7a35','#b59a5c',.9,.8,.95,0,.9,9,fine=5),M((.10,.62,.66),.4,0,.25))): o=ob('ld',me); o.data.materials.clear(); o.data.materials.append(mm); o.matrix_world=mt
    area((-6,-10,9),5,1150*k,(1,.96,.88),(0,0,.5)); area((6,-8,3),5,420*k,(.70,.86,1),(0,0,.5)); area((0,6,11),4,380*k,(1,.92,.8),(0,1,1)); S.collection.objects[-1].visible_glossy=False
O7C=[[(244,15),(228,13.5),(210,13),(190,13),(170,13),(152,13.5),(136,14),(127,15.5)],[(127,15.5),(123.5,19.5),(122.6,23.5),(124.5,26.5),(128.5,29.2),(132.5,31.6),(136.5,33.0),(139.8,34.0),(143,35.8)],[(143,35.8),(152,38.3),(165,40.3),(180,41.6),(196,42.4),(212,42.8),(226,43.2),(232,43.8)],[(232,43.8),(233.6,40),(236,36),(239.4,32),(243.5,27),(247,22.5),(246.6,18.5),(244,15)]]
_o7={}
def o7_way(P,n=600):                                       # 길이를 고르게 나눈 길
    k=(len(P),P[0],P[-1])
    if k not in _o7:
        Q=np.array(P,float); D=np.r_[0,np.cumsum(np.hypot(*(np.diff(Q,axis=0)*[1,1.3]).T))]; u=np.linspace(0,D[-1],n); W_=np.c_[np.interp(u,D,Q[:,0]),np.interp(u,D,Q[:,1])]
        for _ in range(14): W_[1:-1]=(W_[:-2]+2*W_[1:-1]+W_[2:])/4
        _o7[k]=W_
    return _o7[k]
def o7_at(W_,u): x=max(0,min(1,u))*(len(W_)-1); i=min(len(W_)-2,int(x)); return tuple(W_[i]+(W_[i+1]-W_[i])*(x-i))
def o7_loop(): return o7_way([q for c in O7C for q in c[:-1]]+[O7C[0][0]],900)
def o7_ball(p,r,spin=0): jball(p,r,spin,0)
def o7_wind(P,t,m,r=.05,n=5,hd=.0):                        # 바람 : 흘러가는 화살표 줄
    W_=o7_way(P)
    for i in range(n):
        ph=(t*.32+i/n)%1; a,b=max(0,ph-.10),min(1,ph+.06)
        if b-a>.05: q=[o7p(*o7_at(W_,u),.42) for u in np.linspace(a,b,7)]; f=min(1,ph/.12,(1-ph)/.12); curve(q[:-1],r*max(.1,f),m); cyl(q[-2],q[-1],r*2.8*max(.1,f),m,.001)
def o7_flow(t,u0=0,u1=1,al=1.0,n=46,v=.055,r=.050):        # 해류 : 시계 방향으로 이어지는 흐름
    W_=o7_loop(); m=M((.55,.95,1),.4,0,2.2)
    for i in range(n):
        ph=(i/n+t*v)%1
        if u0<=ph<=u1: b=min(1,ph+.013); curve([o7p(*o7_at(W_,q),.07) for q in np.linspace(ph,b,4)],r,m)
    for i in range(8):
        ph=(i/8+t*v)%1
        if u0<=ph<=u1-.02: cyl(o7p(*o7_at(W_,ph),.09),o7p(*o7_at(W_,min(1,ph+.018)),.09),.19,M((1,.80,.10),.4,0,.9),.001)
def o7_pet(p,s,rot,c=(.55,.85,1)):                         # 페트병
    o=ob('pt',lathe([(.001,0),(.24,.01),(.25,.08),(.23,.30),(.25,.45),(.25,.72),(.11,.95),(.10,1.02),(.10,1.08)],clear((.86,.94,.97),.5,.12,c),24),p); o.scale=(s,)*3; o.rotation_euler=rot; q=ob('cp',lathe([(.001,0),(.125,0),(.125,.13),(.001,.13)],M(c,.4),20),(0,0,1.06),parent=o)
def o7_day(k=1.0): w8_sky(.15,k); w8_puffs('e',[((-9,46,6.0),(5,2,1.6)),((8,50,7.5),(6,2,2.0)),((1,56,5.2),(5,2,1.2))],420,w8_cm(),.35,1.1)
def ocean7(t):
    if t<s0(2)-.2:                                       # 태평양 지도 : 일본 앞바다에 띄운 공
        T1=.80; R_=.46; o7_map(t); J=(146,33.5); p0=o7p(*J,R_*.72); q=opening(t,(-2.35,-6,2.05),.0128,p0,T1,R_)
        if q: jball(q[0],q[1],q[2],0)
        else: h=abs(math.sin((t-T1)*6))*.30*math.exp(-3*(t-T1)); jball((p0[0],p0[1],p0[2]+h+.03*math.sin(t*3)),R_,0,0)
        for i in range(3):
            u=(t-T1-.16*i)/1.0
            if 0<u<1: curve([tuple(np.array(o7p(*J,.03))+np.array(((.4+1.1*u)*math.cos(a),(.4+1.1*u)*math.sin(a)*math.sin(O7T),(.4+1.1*u)*math.sin(a)*math.cos(O7T)))) for a in np.linspace(0,6.2832,44)[:-1]],.03*(1-u)+.003,M((.7,.97,1),.4,0,1.6),True)
        k_=pop(t,1.0)
        if k_: tag('일본',(-3.35,-2.4,2.30),84,'#ffffff',min(1,k_),max(.05,k_))
        W_=o7_way(O7C[2]); g=ease(t,1.75,3.0)
        for i in range(22):
            u=.10+.90*i/21
            if u<=.10+.92*g: x=o7p(*o7_at(W_,u),.12); ball((x[0],x[1],x[2]-.35+.75*math.sin(u*3.14)),.075,M((1,.80,.08),.4,0,1.6))
        k_=pop(t,2.75)
        if k_: tag('북아메리카',(3.15,-2.4,2.45),84,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,s0(1)+1.15)
        if k_: tag('누가 옮겼지?',(0,-2.4,-.55),124,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.5+1.0*u,-17.2,.6),(0,0,.1),52,1.2)
    elif t<s0(3)-.3:                                     # 바람이 수면을 민다
        a=s0(2); w=t-a+.2; o7_day(); zs,zb=.35,-3.9; wv=sea(zs,zb,t,amp=1.5); v=ease(t,a+.9,a+2.6); x=-3.0+.95*max(0,w-1.0)*v; x=min(x,2.9); z=float(wv(np.array(x),np.array(-.9)))+.28; jball((x,-.9,z),.66,.10*math.sin(t*2.2)+x*.25,0); m=M('#ffffff',.5,0,1.5); g=ease(t,a+.05,a+.6); rg=random.Random(6)
        for i in range(15):                                # 바람 줄기
            y,zz=rg.uniform(-1,2.5),rg.uniform(1.0,4.3); ph=(t*(.42+.12*rg.random())+rg.random())%1; X=-8+16*ph; Q=[(X+1.9*s_,y,zz+.13*math.sin((X+1.9*s_)*1.3+i)) for s_ in np.linspace(0,1,12)]; curve(Q,.026*g+.001,m)
        g2=ease(t,a+3.7,a+4.5)
        if g2>.03:
            for i in range(3):
                for j in range(4): X=((-6+3.2*j+1.5*(i%2)+t*(1.7-.45*i)+7)%13)-6.8; L_=(1.35-.35*i)*g2; arrow((X,-2.0,-.30-.72*i),(X+L_,-2.0,-.30-.72*i),M((.35,.90,1),.4,0,round(1.6-.4*i,1)),.085)
        k_=pop(t,a+.35)
        if k_: tag('바람',(0,-2.4,3.75),124,'#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,a+4.55)
        if k_: tag('해류',(0,-3.2,-2.50),130,'#8fe0ff',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/6),-17.2,.75),(0,0,.15),52,.9)
    elif t<s0(4)-.3:                                     # 무역풍과 편서풍
        a=s0(3); w=t-a+.3; o7_map(t); WH=M('#ffffff',.4,0,1.6); YL=M((1,.80,.10),.4,0,1.3); W0=o7_way([(104,0),(268,0)],60)
        for i in range(30): ball(o7p(106+5.6*i,0,.10),.035,M('#ff8a5c',.4,0,1.5))
        tag('적도',o7p(253,-4.2,.3),58,'#ffb08a',1)
        if t>a+.05: [o7_wind([(238,y),(190,y-1),(136,y+1)],t+.17*i,YL,.075) for i,y in enumerate((9,16,23))]
        if t>a+2.25: [o7_wind([(146,y),(190,y+2),(228,y+1)],t+.21*i,WH,.075) for i,y in enumerate((36,42,48))]
        k_=pop(t,a+1.0)
        if k_: tag('무역풍',o7p(185,-9,.3),104,'#ffd60a',min(1,k_),max(.05,k_))
        k_=pop(t,a+2.75)
        if k_: tag('편서풍',(0,-2.4,3.45),104,'#ffffff',min(1,k_),max(.05,k_))
        o7_ball(o7p(149,30.5,.33),.40); cam((-.3+.6*sm(w/5),-17.2,.6),(0,0,.1),52,1.2)
    elif t<s0(5)-.3:                                     # 육지에 막혀 방향이 바뀌고, 시계 방향으로 돈다
        a=s0(4); w=t-a+.3; o7_map(t); g=ease(t,a-.1,a+3.6); o7_flow(t,0,g)
        for (lo,la),T0 in(((124.5,20),a+1.1),((235.5,41),a+2.3)):
            u=(t-T0)/.8
            if 0<u<1: c=np.array(o7p(lo,la,.12)); curve([tuple(c+np.array(((.3+.8*u)*math.cos(b),0,(.3+.8*u)*math.sin(b)))) for b in np.linspace(0,6.2832,40)[:-1]],.05*(1-u)+.004,M((1,.35,.15),.4,0,3),True)
        k_=pop(t,a+1.15); al=1-ease(t,a+2.75,a+2.9)
        if k_ and al>0: tag('육지를 만나면 꺾여!',(0,-2.4,.72),88,'#ffb08a',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+4.35)
        if k_:
            tag('시계 방향',(.45,-2.4,.62),108,'#ffd60a',min(1,k_),max(.05,k_))
        o7_ball(o7p(149,30.5,.33),.40); cam((-.3+.6*sm(w/6.5),-17.2,.6),(0,0,.1),52,1.2)
    elif t<s0(6)-.3:                                     # 해류를 타고 태평양을 건넌다
        a=s0(5); w=t-a+.3; o7_map(t); o7_flow(t); W_=o7_way(O7C[2]); u=sm((t-a-.05)/2.0)*.97; q=o7p(*o7_at(W_,u),.33); f=lambda s:o7p(*o7_at(W_,s),.12); u_=max(.012,u)
        if u>.03: curve([f(s) for s in np.linspace(0,u,30)],.10,M((1,.20,.02),.4,0,.9))
        jball((q[0],q[1]-.05,q[2]+.03*math.sin(t*5)),.46,u*9,0); k_=pop(t,a+1.95)
        if k_: tag('건넜다!',(1.2,-2.4,3.55),124,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/3),-17.2,.6),(0,0,.1),52,1.2)
    else:                                                # 예고 : 한곳에 모이는 바다 쓰레기
        u=t-s0(6)+.3; o7_day(.9); zs,zb=.35,-3.9; wv=sea(zs,zb,t,amp=1.5); g=ease(u,.0,2.2); rg=random.Random(3); CC_=((.55,.85,1),(1,.45,.35),(.45,.85,.45),(1,.82,.30))
        for i in range(17):
            x1=rg.uniform(-2.5,2.5); y=rg.uniform(-1.9,2.4); x=x1+(1-g)*(7 if i%2 else -7)*rg.uniform(.7,1.3); z=float(wv(np.array(x),np.array(y)))
            if i%4==3: ob('bg',lathe([(.001,-.25),(.28,-.16),(.34,.10),(.20,.30),(.10,.36),(.24,.55)],clear((.96,.97,1),.55,.30,(.95,.97,1)),26),(x,y,z)).rotation_euler=(.4*math.sin(t+i),.5,i)
            else: o7_pet((x,y,z+.05),1.55,(1.45+.12*math.sin(t*1.7+i),.10*math.cos(t*1.3+i),i*1.7),CC_[i%4])
        x=0; jball((-3.3+1.2*g,-1.9,float(wv(np.array(-2.1),np.array(-1.9)))+.30),.62,.1*math.sin(t*2),0); k_=pop(u,1.75)
        if k_: tag('왜 모일까?',(0,-2.4,3.35),128,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/3),-16.4,5.2),(0,0,.10),52,.9)
SC['ocean7']=dict(f=ocean7)
