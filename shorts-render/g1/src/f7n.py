# ================= 힘 7 힘과 운동 : 저녁의 실내 체육관. PARKTICLE 은 굴러가는 축구공 =================
def f7_fr(): return M((.95,.030,.018),.4,0,1.1)            # 힘 = 빨강
def f7_mv(): return M((.015,.16,1),.4,0,.75)                # 운동 = 파랑
def f7_hall(t,k=1.0,line=True):                            # 나무 마루, 흰 선, 벽의 나무 창살과 불빛 띠
    nolink((.012,.014,.022)); key=('T','f7fl')
    if key not in _m:
        m,n,b,A,L=nodes('f7fl'); g=A('ShaderNodeNewGeometry'); mp=A('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.pi/2); L(g.outputs['Position'],mp.inputs[0])
        br=A('ShaderNodeTexBrick'); br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=4.2; br.inputs['Row Height'].default_value=.42; br.inputs['Mortar Size'].default_value=.008; br.inputs['Color1'].default_value=(*hx('#43311f'),1); br.inputs['Color2'].default_value=(*hx('#624833'),1); br.inputs['Mortar'].default_value=(.010,.006,.004,1); L(mp.outputs[0],br.inputs['Vector'])
        m2=A('ShaderNodeMapping'); m2.inputs['Scale'].default_value=(9,.55,1); L(g.outputs['Position'],m2.inputs[0]); gr=_nz(A,L,m2.outputs[0],1.2,8,.65); mx=A('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; L(br.outputs['Color'],mx.inputs[6]); L(ramp(A,L,gr,((.30,(.50,.46,.42)),(.70,(1.15,1.12,1.08)))).outputs[0],mx.inputs[7]); L(mx.outputs[2],b.inputs['Base Color'])
        L(_mapr(A,L,gr,.3,.7,.20,.34),b.inputs['Roughness']); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.02; L(br.outputs['Fac'],bp.inputs['Height']); bp.invert=True; L(bp.outputs[0],b.inputs['Normal']); _m[key]=m
    quad([(-45,-45,0),(45,-45,0),(45,45,0),(-45,45,0)],_m[key]).visible_shadow=True
    if line:
        W_=M('#dfe6ea',.5,0,.10)
        for x in(-5.6,5.6): box((.14,60,.012),(x,0,.006),W_,.002)
        box((40,.14,.012),(0,5.6,.006),W_,.002)
        for r in(2.95,3.09): pass
        n=96; vs=[(r*math.cos(a),5.6+r*math.sin(a),.014) for r in(2.95,3.09) for a in np.linspace(0,2*math.pi,n+1)[:-1]]; me=bpy.data.meshes.new('ci'); me.from_pydata(vs,[],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]); ob('ci',me,m=W_)
    WL=T_('f7w','#171d2b','#28324a',1.2,.6,.8,0,.15,6); box((70,.4,22),(0,24,11),WL,.02); wd1=T_('f7wd','#6b4424','#93643a',3,.4,.6,0,.15,7,None,(1,1,.2))
    for i in range(-16,17): box((.22,.30,5.2),(i*1.2,23.6,2.6),wd1,.03)
    for z,c,e in((5.5,(1,.52,.18),5.5),(12.5,(.35,.60,1),2.2)): box((60,.12,.14),(0,23.5,z),M(c,.4,0,round(e*k,1)),.02)
    for i in(-2,-1,0,1,2): box((4.6,.10,3.6),(i*6.2,23.7,9.0),M((.04,.08,.20),.25,0,.16),.03); box((.14,.2,3.6),(i*6.2,23.55,9.0),M('#0d1118',.5),.02)
    for i in(-1.5,-.5,.5,1.5):                             # 천장 등 (가운데 로고 자리는 비운다)
        box((1.1,7,.14),(i*7,8,15.2),M((.95,.97,1),.4,0,.8),.03)
    n0={o.name for o in bpy.data.objects}; area((-7,-9,11),5,1150*k,(1,.93,.82),(0,0,0)); area((8,-6,9),5,620*k,(.72,.84,1),(0,0,0)); area((0,13,10),6,900*k,(1,.72,.45),(0,2,0))
    for o in bpy.data.objects:
        if o.name not in n0: o.visible_glossy=False      # 바닥에 조명이 하얗게 비치지 않게
def f7_poly():                                             # 축구공 : 오각형 12 + 육각형 20, 이음매가 살짝 파인 겉면 (반지름 1)
    if 'f7b' in _s: return _s['f7b']
    g=(1+5**.5)/2; P=np.array([v for a in(-1,1) for b in(-g,g) for v in((0,a,b),(a,b,0),(b,0,a))],float); P/=np.linalg.norm(P[0]); D=P@P.T; near=[[j for j in range(12) if j!=i and D[i,j]>.4] for i in range(12)]; faces=[]
    def order(c,Q): c=_unit(c); a=_unit(np.cross(c,(.3,.5,.81))); b=np.cross(c,a); return sorted(Q,key=lambda q:math.atan2(q@b,q@a))
    for i in range(12): faces.append((1,order(P[i],[P[i]*2/3+P[j]/3 for j in near[i]])))
    for i in range(12):
        for j in near[i]:
            for k in near[i]:
                if i<j<k and k in near[j]: T=(i,j,k); faces.append((0,order(P[i]+P[j]+P[k],[P[a]*2/3+P[b]/3 for a in T for b in T if a!=b])))
    white=next(f for f in faces if f[0]==0); c=_unit(sum(white[1])); Rm=_turn(c,_unit((0,-math.cos(.62),math.sin(.62))))      # 흰 육각형이 p⃗ 자리에 오게
    V=[];F=[];I=[]; S_=np.r_[np.linspace(0,.86,8)[1:],.92,.96,.985,1.0]; E_=7
    for pen,Q in faces:
        c=sum(Q)/len(Q); B=[Q[i]+(Q[(i+1)%len(Q)]-Q[i])*u/E_ for i in range(len(Q)) for u in range(E_)]; n=len(B); o=len(V); V.append(Rm@_unit(c))
        for s_ in S_: V+=[Rm@_unit(c+(q-c)*s_)*(1-.030*max(0,(s_-.90)/.10)**2) for q in B]
        F+=[(o,o+1+i,o+1+(i+1)%n) for i in range(n)]; I+=[pen]*n
        for r in range(len(S_)-1): a=o+1+r*n; F+=[(a+i,a+n+i,a+n+(i+1)%n,a+(i+1)%n) for i in range(n)]; I+=[pen]*n
    me=bpy.data.meshes.new('f7b'); me.from_pydata([tuple(v) for v in V],[],F); me.materials.append(None); me.materials.append(None); me.polygons.foreach_set('material_index',I); me.shade_smooth(); me.use_fake_user=True; _s['f7b']=me; return me
def f7_roll(*legs):                                        # (dx,dy) 를 차례로 구른 뒤의 방향 (반지름 1 기준)
    from mathutils import Matrix
    q=Matrix.Identity(3)
    for dx,dy in legs:
        d=math.hypot(dx,dy)
        if d>1e-6: q=Matrix.Rotation(d,3,Vector((-dy/d,dx/d,0)))@q
    return q
def f7_ball(p,r,Q=None,u=1,mark=1,pre=0):                  # PARKTICLE 의 역할 : 축구공 (u : 0 주황 공 → 1 축구공). mark 0 은 보통 축구공
    from mathutils import Matrix
    u=round(u*16)/16; O=(.95,.155,.012); mk_=lambda c,n:mat(n,tuple(lerp(a,b,u) for a,b in zip(O,c)),lerp(.20,.34,u),0,(1,.13,.01),.30*(1-u)); k=('f7m',u)
    if k not in _m: _m[k]=(mk_((.86,.87,.88),'f7a'),mk_((.014,.016,.022),'f7p'))
    e=bpy.data.objects.new('fb',None); S.collection.objects.link(e); R_=(Q or Matrix.Identity(3))@Matrix.Rotation(pre,3,'X'); e.matrix_world=Matrix.Translation(p)@R_.to_4x4(); o=ob('fb',f7_poly(),parent=e); o.scale=(r,)*3
    for i in(0,1): o.material_slots[i].link='OBJECT'; o.material_slots[i].material=_m[k][i]
    if mark:
        q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.006*math.cos(a),r*1.006*math.sin(a),0) for a in np.linspace(0,6.2832,97)[:-1]],r*.030,M((1,.34,.05),.4,0,2.6),True,q); n=engrave(e,r*1.05,onball(r)); 
        if u>.5:
            m=n.data.materials[0].copy(); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(1,.22,.02,1); b.inputs['Emission Color'].default_value=(1,.20,.015,1); b.inputs['Emission Strength'].default_value=.9; n.data.materials[0]=m
    return e
def f7_dot(x,y,u=1,col=(.10,.42,1),r=.15): 
    if u>.03: cyl((x,y,.012),(x,y,.035),r*min(1.15,u),M(col,.5,0,1.5),n=24)
def f7_dash(a,b,col='#f4f7fa',es=.9,w=.07,L_=.34,gap=.26,u=1):      # 바닥 점선
    a,b=np.array(a,float),np.array(b,float); D=np.linalg.norm(b-a); d=(b-a)/D; x=0
    while x<D*u:
        y=min(D*u,x+L_); c=(a+d*(x+y)/2); o=box((y-x,w,.014),(c[0],c[1],.016),M(col,.5,0,es),.002,rot=(0,0,math.atan2(d[1],d[0]))); x+=L_+gap
def f7_punch(x,y,R_,T,t,sl=0):                                  # 옆에서 툭 : 용수철이 달린 빨간 고무판 (T 에 닿는다). x : 공 왼쪽 끝
    e=0 if t<T-.10 else (t-T+.10)/.10 if t<T else 1+.10*math.sin(min(1,(t-T)/.08)*math.pi) if t<T+.08 else 1-ease(t,T+.08,T+.55); X0=x-1.15; X=lerp(X0,x,e); z=R_; X-=sl; X0-=sl; bx=X0-.85
    box((1.15,1.25,1.15),(bx-.2,y,.62),M('#2a3342',.35,.5),.10); box((.10,1.0,.9),(bx+.38,y,z),M('#c4ccd6',.25,1),.03); box((1.17,1.27,.10),(bx-.2,y,1.02),M((1,.52,.18),.4,0,1.6),.02)
    n=90; curve([(lerp(bx+.42,X-.16,i/n),y+.20*math.cos(i/n*6*6.2832),z+.20*math.sin(i/n*6*6.2832)) for i in range(n+1)],.035,M('#d5dde6',.22,1)); cyl((X-.20,y,z),(X-.10,y,z),.40,M('#c4ccd6',.25,1)); cyl((X-.10,y,z),(X,y,z),.44,M('#d4261c',.45,0,.12))
def f7_hit(p,u,R_=.7):                                     # 맞는 순간 퍼지는 고리
    if 0<u<1: curve([(p[0]+.02,p[1]+(R_*.5+1.0*u)*math.cos(a),p[2]+(R_*.5+1.0*u)*math.sin(a)) for a in np.linspace(0,6.2832,49)[:-1]],.05*(1-u)+.004,M((1,.68,.05),.4,0,round(6*(1-u),1)),True)
def f7_wheel(t,w):                                         # 밤의 관람차 : 가운데를 향한 힘, 접선 방향의 운동
    dusk(.55); c=(0,0,4.9); R_=3.25; n=10; st=M('#cfd8e4',.3,.7,.05); box((90,90,.3),(0,20,-.15),T_('soil2','#0b1a0a','#16300f',2,.8,.95,0,.4),.02)
    harbour(0,40); W_=.62
    for y in(-.45,.45):
        curve([(R_*math.cos(a),y,c[2]+R_*math.sin(a)) for a in np.linspace(0,6.2832,97)[:-1]],.065,st,True); curve([(R_*.62*math.cos(a),y,c[2]+R_*.62*math.sin(a)) for a in np.linspace(0,6.2832,73)[:-1]],.04,st,True)
        for i in range(n): a=w*W_+i*6.2832/n; cyl((0,y,c[2]),(R_*math.cos(a),y,c[2]+R_*math.sin(a)),.035,st,n=10)
        for s_ in(-1,1): cyl((s_*2.0,y*2.2,0),(0,y*1.5,c[2]),.11,M('#8494ab',.4,.6))
    cyl((0,-.75,c[2]),(0,.75,c[2]),.34,M((1,.60,.20),.4,0,1.8)); CC=('#d8456a','#f0c929','#3a9ad9','#4db06a','#a865c9')
    for i in range(40): a=w*W_+i*6.2832/40; ball((R_*math.cos(a),-.52,c[2]+R_*math.sin(a)),.055,M(((1,.72,.30),(.45,.75,1))[i%2],.4,0,7))
    for i in range(n):
        a=w*W_+i*6.2832/n; x,z=R_*math.cos(a),c[2]+R_*math.sin(a); m=M('#ff7a2b' if i==2 else CC[i%5],.4,0,.10); cyl((x,-.5,z),(x,.5,z),.06,st); cyl((x,0,z),(x,0,z-.25),.04,st); box((.80,.80,.10),(x,0,z-.28),m,.03); box((.80,.80,.34),(x,0,z-.88),m,.07)
        for dx in(-.36,.36):
            for dy in(-.36,.36): cyl((x+dx,dy,z-.75),(x+dx,dy,z-.28),.025,st,n=8)
        if i==2: f7_ball((x,-.05,z-.58),.31,None,1)
    a=w*W_+2*6.2832/n; x,z=R_*math.cos(a),c[2]+R_*math.sin(a); d=(math.cos(a),math.sin(a)); arrow((x-1.15*d[0],-1.0,z-1.15*d[1]),(x-2.55*d[0],-1.0,z-2.55*d[1]),f7_fr(),.14); arrow((x-.35*d[1],-1.0,z+.35*d[0]),(x-1.95*d[1],-1.0,z+1.95*d[0]),f7_mv(),.10)
    tag('힘',(x-1.85*d[0]+.66,-1.0,z-1.85*d[1]-.1),84,'#ff8a78',1); tag('운동 방향',(x-1.6*d[1]-.1,-1.0,z+1.6*d[0]+.75),76,'#8fc8ff',1)
    area((-6,-9,8),5,800,(1,.85,.66),(0,0,4)); area((6,-8,4),5,420,(.62,.76,1),(0,0,4))
def force7(t):
    R_=.72
    def vcam(tx,ty,pitch,D,lens=40,z=0): a=math.radians(pitch); cam((tx,ty-D*math.cos(a),z+D*math.sin(a)),(tx,ty,z),lens)
    if t<s0(2)-.2:                                        # 굴러가는 공을 옆에서 툭
        f7_hall(t); T1=.80; TT=s0(1)-.02; VY=1.62; VX=1.55; x0=-.85; y0=-5.1; p0=(x0,y0,R_); pc=33; D=16.0; a=math.radians(pc); C=Vector((0,-1.3-D*math.cos(a),D*math.sin(a))); fw=Vector((0,math.cos(a),-math.sin(a))); up=Vector((0,math.sin(a),math.cos(a))); lo=C+fw*11.2+up*(.35)+Vector((-1.75,0,0))
        q=opening(t,tuple(lo),.0128,p0,T1,R_); yT=y0+VY*(TT-T1)
        f7_punch(x0-R_,yT,R_,TT,t,5*(1-ease(t,1.05,1.65)))
        if q: jball(q[0],q[1],q[2],0)
        else:
            d1=VY*(min(t,TT)-T1); d2=max(0,t-TT); h=abs(math.sin((t-T1)*7))*.20*math.exp(-4.5*(t-T1)); p=(x0+VX*d2,y0+d1+VY*d2,R_+h); f7_ball(p,R_,f7_roll((0,d1/R_),(VX*d2/R_,VY*d2/R_)),ease(t,T1,T1+.4),pre=-(VY*(TT-T1)/R_-.25)*0); puff(p,R_*1.3,(t-T1)/.4)
            for i in range(1,14):                          # 같은 시간마다 바닥에 점
                T=T1+.42*i
                if t>T+.25: b=max(0,T-TT); f7_dot(x0+VX*b,y0+VY*(T-T1),ease(t,T+.25,T+.4))
        v=ease(t,1.35,2.1)*(1-ease(t,TT+.5,TT+.9)*.0); 
        if v>.02: f7_dash((x0,yT+1.0),(x0,yT+5.2),u=v)
        v=ease(t,2.30,2.75)
        if v>.02: f7_dash((x0+1.1,yT),(x0+4.5,yT),'#ffd60a',1.1,u=v)
        k_=pop(t,2.42)
        if k_ and t<TT+.25: tag('이쪽?',(x0+3.1,yT,.55),96,'#ffd60a',min(1,k_)*(1-ease(t,TT+.1,TT+.25)),max(.05,k_))
        k_=pop(t,1.45)
        if k_ and t<TT: tag('굴러가던 길',(x0+.1,yT+4.2,.6),66,'#ffffff',min(1,k_),max(.05,k_))
        f7_hit((x0-R_,yT,R_),(t-TT)/.45); k_=pop(t,TT-.02)
        if k_ and t<TT+1.1: tag('툭!',(x0-2.2,yT,2.2),112,'#ff8a78',min(1,k_)*(1-ease(t,TT+.95,TT+1.1)),max(.05,k_))
        k_=pop(t,TT+1.05)
        if k_: tag('비스듬히!',(x0+2.7,yT-2.1,.1),112,'#ffd60a',min(1,k_),max(.05,k_))
        vcam(0,-1.3,pc,D,47)
    elif t<s0(3)-.3:                                      # 앞으로 + 옆으로 = 비스듬히
        a=s0(2); w=t-a+.2; f7_hall(t); TT=a+.55; VY=.92; VX=.70; x0=-2.05; yT=-3.25; r=.66; f7_punch(x0-r,yT,r,TT,t); b=t-TT; d2=max(0,b); x,y=x0+VX*d2,yT+VY*b; f7_ball((x,y,r),r,f7_roll((0,VY*min(0,b)/r),(VX*d2/r,VY*d2/r))); f7_hit((x0-r,yT,r),b/.45)
        for i in range(-2,9):
            T=TT+.62*i
            if t>T+.50 and T>a-1: q=max(0,.62*i); f7_dot(x0+VX*q,yT+VY*.62*i,ease(t,T+.5,T+.7))
        f7_dash((x0,yT+.9),(x0,yT+7.6))
        Z=r; A1=2.15; A2=A1*VX/VY; g=ease(t,a-.1,a+.3); arrow((x,y+.62,Z),(x,y+.62+A1*g,Z),f7_mv(),.11)
        k_=pop(t,a+.15)
        if k_: tag('앞으로',(x-1.75,y+2.1,Z),88,'#8fc8ff',min(1,k_)*(1-ease(t,C7('*비스듬히* 가는')-.1,C7('*비스듬히* 가는')+.05)),max(.05,k_))
        g=ease(t,TT,TT+.25)
        if g>.03: arrow((x+.62,y,Z),(x+.62+A2*g,y,Z),f7_mv(),.11)
        k_=pop(t,C7('거기에'))
        if k_: tag('옆으로',(x+1.75,y-1.0,Z),88,'#8fc8ff',min(1,k_)*(1-ease(t,C7('*비스듬히* 가는')-.1,C7('*비스듬히* 가는')+.05)),max(.05,k_))
        T=C7('*비스듬히* 가는'); g=ease(t,T-.05,T+.35)
        if g>.03: l_=math.hypot(VX,VY); c=(VX/l_,VY/l_); arrow((x+.62*c[0],y+.62*c[1],Z+.02),(x+(.62+3.0*g)*c[0],y+(.62+3.0*g)*c[1],Z+.02),M((1,.62,.03),.4,0,1.5),.15)
        k_=pop(t,T+.2)
        if k_: tag('비스듬히!',(x+1.75,y+3.6,Z),112,'#ffd60a',min(1,k_),max(.05,k_))
        vcam(.1,-.3,52,15.6,43)
    elif t<s0(4)-.3:                                      # 나란한 방향 : 빨라지고, 느려지고
        a=s0(3); f7_hall(t,line=False); V0=1.95; AC=.68; r=.60; T2=C7('반대')-.1
        for x,T0,sg,lbl,Tl in((-2.3,a+.15,1,'빨라져!',C7('점점 *빨라')),(2.3,T2,-1,'느려져!',C7('점점 *느려'))):
            w=max(0,min(9 if sg>0 else 2.8,t-T0)); f=lambda q:-4.55+V0*q+sg*.5*AC*q*q; y=f(w); on=t>T0
            f7_dash((x,-4.5),(x,3.6),es=.35); f7_ball((x,y,r),r,f7_roll((0,(y+4.55)/r)),1,mark=(sg>0) if t<T2-.02 else (sg<0))
            for i in range(0,8):
                q=.36*i
                if w>q+.28: f7_dot(x,f(q),ease(w,q+.28,q+.42))
            if on:
                g=ease(t,T0,T0+.25)*(1-ease(w,2.55,2.75) if sg>0 else 1); Z=r
                ty=y-1.45*sg
                if g<.03: pass
                elif sg>0: arrow((x,y-.66-1.25*g,Z),(x,y-.66,Z),f7_fr(),.15); ty=y-1.45
                else: arrow((x,y+.66+1.25*g,Z),(x,y+.66,Z),f7_fr(),.15); ty=y+1.45
                tag('힘',(x-.85*sg,ty,Z),84,'#ff8a78',g); v=(V0+sg*AC*w)*(g if sg>0 and w>1 else 1); arrow((x+sg*.95,y-.2,Z),(x+sg*.95,y-.2+v*.72,Z),f7_mv(),min(.10,.13*v*.72))
            k_=pop(t,Tl-.05)
            if k_: tag(lbl,(x*1.16,5.9,.4),100,'#ffd60a',min(1,k_),max(.05,k_))
            tag('같은 방향' if sg>0 else '반대 방향',(x,-5.45,.1),72,'#ffffff',ease(t,a-.1,a+.1) if sg>0 else ease(t,T2-.1,T2+.1))
        vcam(0,-.55,52,17.0,46)
    elif t<C7('*관람차*')-.1:                             # 계속 수직으로 : 방향만 바뀐다
        a=s0(4); f7_hall(t,line=False); w=t-a+.3; W_=1.42; Rc=2.65; cy=-.4; th=lambda q:-2.2+W_*q; A=th(w); r=.60; x,y=Rc*math.cos(A),cy+Rc*math.sin(A); d=(math.cos(A),math.sin(A)); tn=(-d[1],d[0])
        from mathutils import Matrix
        Q=Matrix.Rotation(W_*w,3,'Z')@f7_roll((Rc*W_*w/r*math.cos(-2.2+math.pi/2),Rc*W_*w/r*math.sin(-2.2+math.pi/2)))
        f7_ball((x,y,r),r,Q); cyl((0,cy,0),(0,cy,.95),.13,M('#c4ccd6',.25,1)); ball((0,cy,1.0),.21,M((1,.55,.2),.4,0,1.6)); cyl((0,cy,0),(0,cy,.06),.55,M('#2a3342',.35,.5)); cyl((0,cy,r),(x-d[0]*r,y-d[1]*r,r),.035,M('#e8dcc2',.7,0,.1),n=10)
        for i in range(0,40):
            q=.30*i
            if w>q+.26 and w-q<4.1: f7_dot(Rc*math.cos(th(q)),cy+Rc*math.sin(th(q)),ease(w,q+.26,q+.4)*(1-ease(w,q+3.8,q+4.1)),r=.13)
        arrow((x-d[0]*.64,y-d[1]*.64,r+.12),(x-d[0]*1.95,y-d[1]*1.95,r+.12),f7_fr(),.14); arrow((x+tn[0]*.64,y+tn[1]*.64,r),(x+tn[0]*2.45,y+tn[1]*2.45,r),f7_mv(),.12); k_=pop(t,a+.5)
        s_=.34; c1=(x-d[0]*.78,y-d[1]*.78)                # 직각 표시
        if k_: tag('수직',(0,4.15,.4),112,'#ffffff',min(1,k_)*(1-ease(t,C7('속력은')-.25,C7('속력은')-.1)),max(.05,k_)); tag('힘',(x-d[0]*1.35+tn[0]*-.80,y-d[1]*1.35+tn[1]*-.80,r),80,'#ff8a78',min(1,k_),max(.05,k_))
        T=C7('운동 *방향만*'); k_=pop(t,C7('속력은'))
        if k_: tag('속력 그대로',(0,4.15,.4),108,'#8fc8ff',min(1,k_)*(1-ease(t,T-.12,T)),max(.05,k_))
        k_=pop(t,T)
        if k_: tag('방향만 바뀜!',(0,4.15,.4),112,'#ffd60a',min(1,k_),max(.05,k_))
        vcam(0,-.1,52,16.4,54)
    elif t<s0(5)-.3: w=t-C7('*관람차*')+.1; f7_wheel(t,w); cam((-.3+.6*sm(w/1.6),-17.6,4.6),(0,0,4.35),46)
    elif t<s0(6)-.3:                                      # 비스듬한 방향 : 던져 올린 공
        a=s0(5); f7_hall(t); w=max(0,t-a+.1); TF=3.95; q=min(w,TF); r=.60; f=lambda s_:(-3.15+6.3*s_/TF,1.75+4*2.55*(s_/TF)*(1-s_/TF)); x,z=f(q); f7_ball((x,-2.0,z),r,f7_roll((q*1.1,0)))
        for i in range(0,15):
            s_=.30*i
            if q>s_+.22: ball((f(s_)[0],-2.0,f(s_)[1]),.10*ease(q,s_+.22,s_+.36)+.001,M((.10,.42,1),.5,0,1.8))
        g=ease(t,a+.05,a+.4); vx=6.3/TF; vz=4*2.55/TF*(1-2*q/TF); K=.80; l_=math.hypot(vx,vz)
        if g>.03: arrow((x,-2.75,z-.5),(x,-2.75,z-.5-1.30*g),f7_fr(),.14); arrow((x+vx/l_*.64,-2.0,z+vz/l_*.64),(x+vx/l_*(.64+l_*K*g),-2.0,z+vz/l_*(.64+l_*K*g)),f7_mv(),.12); tag('중력',(x-1.12,-2.75,z-1.25),84,'#ff8a78',g)
        k_=pop(t,C7('속력과'))
        if k_: tag('속력도 방향도!',(0,-2.4,6.15),112,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/4),-17.6,4.1),(0,0,3.1),46)
    else:                                                 # 예고 : 가만히 떠 있는 풍선
        u=t-s0(6)+.3; f7_hall(t,.85); c=(.75,-1.6,3.85); m,n,b,A,L=nodes('bal'); b.inputs['Base Color'].default_value=(.80,.03,.05,1); b.inputs['Roughness'].default_value=.16; b.inputs['Coat Weight'].default_value=.6; b.inputs['Subsurface Weight'].default_value=.25
        pr=[(.001,-1.62),(.10,-1.60),(.16,-1.55),(.07,-1.46),(.10,-1.40)]+[(1.25*math.sin(q)**(1.0 if q<1.57 else .88),1.35*-math.cos(q) if q>1.57 else -1.40*math.cos(q)) for q in np.linspace(.12,math.pi-.001,40)]; ob('ba',lathe(pr,m,64),c)
        curve([(c[0]+.05*math.sin(i*.45),c[1],c[2]-1.6-i*.075) for i in range(20)],.018,M('#f2ead8',.7)); X=roll(-6.0,-2.05,u,.1,1.6,.68); f7_ball((X[0],-2.4,.68),.68,f7_roll((X[1],0)),pre=0)
        k_=pop(t,C7('*힘*이'))
        if k_: tag('힘?',(-1.95,-2.4,3.1),190,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/3.6),-17.6,3.3),(0,0,2.55),46)
def C7(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))      # 자막이 시작하는 때
SC['force7']=dict(f=force7)
