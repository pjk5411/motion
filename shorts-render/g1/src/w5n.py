# ================= 별과 우주 5 태양계가 있는 우리은하 : 사막의 밤 → 우리은하 모형. PARKTICLE 은 태양 =================
W5Y='#ffd60a'
def CW5(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def w5_pts(P,r,m,nm='pt'):                                 # 별 여러 개를 한 덩어리로
    P=np.asarray(P,float); n=len(P); r=np.broadcast_to(np.asarray(r,float),(n,))
    if n==0: return
    q=7; D=np.array([(math.cos(i*2*math.pi/q),0,math.sin(i*2*math.pi/q)) for i in range(q)]+[(0,-.5,0)]); V=(P[:,None,:]+D[None]*r[:,None,None]).reshape(-1,3); F=np.array([(i,(i+1)%q,q) for i in range(q)]); I=(F[None]+(q+1)*np.arange(n)[:,None,None]).reshape(-1); k=q*n
    me=bpy.data.meshes.new(nm); me.vertices.add((q+1)*n); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(3*k); me.loops.foreach_set('vertex_index',I.astype(np.int32)); me.polygons.add(k); me.polygons.foreach_set('loop_start',np.arange(0,3*k,3)); me.polygons.foreach_set('loop_total',np.full(k,3)); me.update(); o=ob(nm,me,m=m); o.visible_shadow=False; return o
def w5_cols(k=1.0): return [M((.80,.88,1),.5,0,round(3.2*k,1)),M((1,.86,.62),.5,0,round(2.8*k,1)),M((.50,.66,1),.5,0,round(2.6*k,1))]
def w5_stars(P,r,k=1.0):                                   # 세 가지 빛깔
    P=np.asarray(P); r=np.broadcast_to(r,(len(P),))
    for i,m in enumerate(w5_cols(k)): w5_pts(P[i::3],r[i::3],m)
def w5_haze(p,L_,H_,s0_,s1_,b0,b1,rot=0,k=1.0,key='a'):    # 뿌연 띠. 왼쪽 끝에서 오른쪽 끝으로 폭 s0→s1, 밝기 b0→b1
    k=round(k,2)
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); s=A('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],s.inputs[0]); sc=A('ShaderNodeVectorMath'); sc.operation='SCALE'; sc.inputs['Scale'].default_value=1/max(s0_,s1_); L(tc.outputs['Object'],sc.inputs[0]); V=sc.outputs[0]
        w=_mapr(A,L,s.outputs[0],-L_,L_,s0_,s1_); n=_nz(A,L,V,1.1,8,.62); z=_mth(A,L,'ADD',s.outputs[2],_mth(A,L,'MULTIPLY',_mth(A,L,'SUBTRACT',n,.5),_mth(A,L,'MULTIPLY',w,1.1)))
        q=_mth(A,L,'DIVIDE',_mth(A,L,'ABSOLUTE',z,0),w); g=_mth(A,L,'POWER',_mapr(A,L,q,0,1,1,0),1.5); lane=_mapr(A,L,_mth(A,L,'ADD',_mth(A,L,'MULTIPLY',q,1.7),_mth(A,L,'MULTIPLY',_nz(A,L,V,2.4,9,.66),1.0)),.50,.95,.25,1)
        c=ramp(A,L,_nz(A,L,V,.7,3),((.3,(.42,.54,1)),(.52,(.86,.80,.95)),(.72,(1,.76,.56)))); e=A('ShaderNodeEmission'); L(c.outputs[0],e.inputs[0]); L(_mth(A,L,'MULTIPLY',_mth(A,L,'MULTIPLY',g,lane),_mapr(A,L,s.outputs[0],-L_,L_,b0*k,b1*k)),e.inputs[1]); a=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],a.inputs[0]); L(e.outputs[0],a.inputs[1]); return a.outputs[0]
    o=quad([(-L_,0,-H_),(L_,0,-H_),(L_,0,H_),(-L_,0,H_)],emi(('w5h',key,s0_,s1_,b0,b1,k),f)); o.location=p; o.rotation_euler=(0,-rot,0); return o
def w5_space(k=1.0,seed=3):                                # 까만 우주와 먼 별
    nolink((.004,.006,.014))
    def f(A,L): r=ramp(A,L,zfac(A,L,-16,18),((0,(.004,.006,.020)),(.55,(.012,.016,.055)),(1,(.006,.006,.026)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-50,30,-40),(50,30,-40),(50,30,40),(-50,30,40)],emi('w5s',f)); rg=np.random.default_rng(seed); n=170; w5_stars(np.c_[rg.uniform(-17,17,n),np.full(n,28.),rg.uniform(-24,24,n)],rg.choice((.03,.045,.07),n),.55*k)
_g5=None
def w5_gal():                                              # 위에서 본 우리은하 : 막대 + 나선팔 (반지름 1)
    global _g5
    if _g5 is None:
        rg=np.random.default_rng(5); P=[]; n=2600; a=np.clip(rg.normal(0,.13,n),-.33,.33); P.append(np.c_[a,rg.normal(0,.050,n),rg.normal(0,.050,n)*np.exp(-(a/.24)**2)])
        for j in range(4):
            n=2500 if j%2==0 else 1500; u=rg.random(n)**.85; r=.27+.73*u; th=j*math.pi/2+1.02*math.pi*np.log(r/.27)/np.log(1/.27)*1.25; s=.020+.050*r; P.append(np.c_[r*np.cos(th)+rg.normal(0,s,n),r*np.sin(th)+rg.normal(0,s,n),rg.normal(0,.013,n)])
        n=2300; r=np.sqrt(rg.random(n))*.97; a=rg.uniform(0,6.2832,n); P.append(np.c_[r*np.cos(a),r*np.sin(a),rg.normal(0,.014,n)]); n=900; q=rg.normal(0,1,(n,3)); P.append(q*np.array([.105,.085,.062])); P=np.concatenate(P); rg.shuffle(P); _g5=(P,rg.choice((.0034,.0046,.0066),len(P)),np.linalg.norm(P[:,:2],axis=1))
    return _g5
def w5_sun():                                              # 태양의 자리 : 나선팔 위, 중심에서 8,500/15,000
    r=8.5/15; th=3*math.pi/2+1.02*math.pi*math.log(r/.27)/math.log(1/.27)*1.25; return np.array([r*math.cos(th),r*math.sin(th),0])
def w5_rot(tilt,spin):                                     # tilt 0 위에서, 90도 옆에서
    cs,sn=math.cos(spin),math.sin(spin); ct,st=math.cos(tilt),math.sin(tilt); R1=np.array([[cs,-sn,0],[sn,cs,0],[0,0,1]]); R2=np.array([[1,0,0],[0,st,-ct],[0,ct,st]]); return R2@R1     # 위에서 볼 때 원반의 y 가 화면의 위쪽
def w5_draw(c,R,tilt,spin,k=1.0):
    P,r,d=w5_gal(); Q=(w5_rot(tilt,spin)@P.T).T*R*np.array([1,.15,1])+np.array(c); i=d<.24; n=np.arange(len(P)); w5_pts(Q[i],r[i]*R,M((1,.80,.50),.5,0,round(1.1*k,1)))
    for j,m in enumerate(w5_cols(.42*k)): q=(~i)&(n%3==j); w5_pts(Q[q],r[q]*R,m)
    halo((c[0],c[1]+.5,c[2]),R*.52,(1,.62,.30),.75*k,'w5c'); halo((c[0],c[1]+.8,c[2]),R*1.25,(.30,.42,1),.16*k*max(.25,math.cos(tilt)),'w5d')
    return lambda p:tuple((w5_rot(tilt,spin)@np.asarray(p,float))*R*np.array([1,.15,1])+np.array(c))
def w5_sunball(p,r,t): jball(p,r,t*.9,0); halo((p[0],p[1]+.25,p[2]),r*3.2,(1,.46,.10),1.1,'w5u')
def w5_win(x,z,w,h,c,s,b,n,seed,k=1.0,key='p',t=0):        # 지구에서 본 하늘 한 칸 : 띠의 폭 s, 밝기 b, 별의 수 n
    if k<.03: return
    y=-1.0; quad([(x-w/2,y+.3,z-h/2),(x+w/2,y+.3,z-h/2),(x+w/2,y+.3,z+h/2),(x-w/2,y+.3,z+h/2)],M((.004,.007,.022),1,0,1)); w5_haze((x,y+.1,z),w/2,h/2,s,s,b,b,0,k,key); rg=np.random.default_rng(seed)
    a=rg.uniform(-w/2+.08,w/2-.08,n); d=np.clip(rg.normal(0,s*.40,n),-h/2+.08,h/2-.08); w5_stars(np.c_[a,np.full(n,y),d]+np.array([x,0,z]),rg.choice((.012,.018,.026),n)*k,1.0); m=46; w5_stars(np.c_[rg.uniform(-w/2+.1,w/2-.1,m),np.full(m,y),rg.uniform(-h/2+.1,h/2-.1,m)]+np.array([x,0,z]),.016*k,.8)
    curve([(a_,y-.05,b_) for a_,b_ in rrect(x,z,w,h,.22)],.055,M(c,.5,0,1.0),True)
def w5_desert(t,zf,B=1.0):                                 # 사막의 밤하늘과 은하수
    nolink((.020,.030,.070))
    def f(A,L): r=ramp(A,L,zfac(A,L,-8,44),((0,(.10,.085,.16)),(.20,(.045,.065,.19)),(.45,(.014,.024,.095)),(1,(.005,.008,.040)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-70,46,-30),(70,46,-30),(70,46,70),(-70,46,70)],emi('w5k',f)); rot=math.radians(-52); c=np.array([1.5,40.,11.5]); w5_haze(tuple(c),42,16,5.6,9.6,.42,.95,rot,B,'sky'); rg=np.random.default_rng(8); n=2600; a=rg.uniform(-34,34,n); s=5.6+(a+42)/84*4; d=rg.normal(0,1,n)*s*.36; cs,sn=math.cos(rot),math.sin(rot); w5_stars(np.c_[a*cs-d*sn,np.zeros(n),a*sn+d*cs]+c,rg.choice((.035,.05,.075),n),.8); n=420; w5_stars(np.c_[rg.uniform(-26,26,n),np.full(n,42.),rg.uniform(-6,46,n)],rg.choice((.05,.07,.12),n)*(1+.15*math.sin(t*3)),1.1)
    sd=T_('w5d','#6e5238','#a07c52',1.2,.8,.95,0,.18,8,None,(1,.25,1)); grid(-34,34,np.linspace(-15,34,90),150,lambda X,Y:zf+.9*np.clip((Y-1)/10,0,1)*(1+np.sin(X*.24+Y*.13+.6))+1.0*np.clip((Y-12)/12,0,1)*(1+np.sin(X*.17-1.2))+.035*np.sin(Y*5+1.2*np.sin(X*.7))*np.clip((9-Y)/6,0,1),sd)
    area((-6,-9,8),6,420,(.66,.76,1),(0,0,-2)); area((6,5,9),6,520,(.55,.68,1),(0,0,-2)); plight((3.4,-4,zf+2.4),60,(1,.72,.42))
def w5_scope(x,y,z,s=1):                                   # 망원경
    P=lambda a,b,d:(x+a*s,y+b*s,z+d*s); lg=M('#8a5a34',.6); wt=M('#eef1f5',.35); dk=M('#2c3644',.4,.3)
    for a,b in((-.75,-.3),(.75,-.3),(0,.7)): cyl(P(0,0,1.75),P(a,b,0),.065*s,lg)
    cyl(P(-.85,-.1,1.55),P(1.05,.1,2.85),.27*s,wt); cyl(P(.92,.09,2.76),P(1.25,.12,2.99),.33*s,dk); cyl(P(-1.05,-.12,1.41),P(-.82,-.1,1.57),.17*s,dk); ball(P(0,0,1.80),.17*s,dk)
def star5(t):
    zf=-3.1
    if t<s0(2)-.2:                                        # 사막의 밤, 하늘을 가로지르는 띠
        T1=.84; w5_desert(t,zf,1.0); s8_kid(-1.55,-1.5,zf,1.25,'#d4553c'); w5_scope(1.15,-1.2,zf,1.15); tgt=(3.45,-2.4,zf+.42); q=opening(t,(-2.35,-6,2.72),.0128,tgt,T1,.40)
        if q: jball(q[0],q[1],q[2],0)
        else: f=t-T1; jball((tgt[0],tgt[1],tgt[2]+.35*abs(math.sin(f*5))*math.exp(-f*2.2)),.40,0,0)
        puff((tgt[0],tgt[1]-.4,tgt[2]),.5,(t-T1)/.5); k_=pop(t,CW5('바로 *은')+.15)
        if k_ and t<s0(1)+.1: tag('은하수',(-.3,-2.8,zf+5.8),150,W5Y,min(1,k_)*(1-ease(t,s0(1)-.1,s0(1)+.1)),max(.05,k_))
        k_=pop(t,s0(1)+.3)
        if k_: tag('구름?',(-.3,-2.8,zf+5.8),140,'#ffffff',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(t/5.5),-17.0,1.4),(0,0,.1),56)
    elif t<s0(3)-.2:                                      # 망원경으로 크게 보면 전부 별
        u=t-s0(2)+.2; w5_space(.5); TF=CW5('멀리 있는'); TH=CW5('*뿌옇게*'); z=lerp(1,6.5,ease(t,s0(2)+.25,s0(2)+1.35)); z=lerp(z,1,ease(t,TF+.1,TH+.15)); cx,cz=0,1.0; R_=4.35; H_=ease(z,3.4,1.0)
        w5_haze((cx,4,cz),11,9,2.3,2.3,.95,.95,.55,max(.01,H_),'tel'); rg=np.random.default_rng(12); n=5200; a=rg.uniform(-7,7,n); d=rg.normal(0,.95,n); P=np.c_[a*math.cos(.55)-d*math.sin(.55),a*math.sin(.55)+d*math.cos(.55)]*z; r=rg.choice((.020,.028,.040,.060),n,p=(.45,.32,.17,.06))*(1+.42*(z-1)); ok=np.hypot(P[:,0],P[:,1])<R_*1.25+.3; P=P[ok]; w5_stars(np.c_[P[:,0]+cx,np.full(len(P),3.),P[:,1]+cz],r[ok],1.0)
        th=np.linspace(0,2*math.pi,97); m=M((.010,.018,.040),1,0,1); vs=[(cx+q*math.cos(a),-.2,cz+q*math.sin(a)) for q in(R_,40) for a in th]; me=bpy.data.meshes.new('mk'); me.from_pydata(vs,[],[(i,i+1,97+i+1,97+i) for i in range(96)]); ob('mk',me,m=m).visible_shadow=False
        curve([(cx+(R_+.10)*math.cos(a),-.35,cz+(R_+.10)*math.sin(a)) for a in th[:-1]],.17,M('#c9d2dd',.3,.6),True); area((-5,-9,8),5,380,(1,.97,.92),(0,0,0)); g=.95-.09*u; jball((cx+(R_+.62)*math.cos(g),-.5,cz+(R_+.62)*math.sin(g)),.36,-u*1.2,0)
        for nm,T,T_e,x,zz,c,s_ in(('전부 별!',s0(2)+1.15,TF-.05,0,cz,W5Y,160),('멀리서 보면 겹친다',TF+.35,TH-.05,0,cz,'#ffffff',104),('뿌연 띠',TH+.15,99,0,cz-2.9,W5Y,130)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.4,zz),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((0,-17.0,.5),(0,0,.1),56)
    elif t<s0(4)-.2:                                      # 우리은하 : 위에서, 옆에서, 태양의 자리
        u=t-s0(3)+.2; w5_space(); TD=CW5('별이 모인'); TN=CW5('태양계는'); TA=CW5('*나선팔*'); k=ease(t,TD+.05,TD+.85)*(1-ease(t,TN-.35,TN+.35)); tl=lerp(math.radians(32),math.radians(88),k); sp=.55+.10*u; P=w5_draw((0,0,.75),4.45,tl,sp); s_p=P(w5_sun()); v=ease(t,TN-.1,TN+.3); cp=(0,-1.2,.75)
        if v>.02:
            hop=ease(t,TA-.25,TA+.25); q=[lerp(cp[i],(s_p[0],s_p[1]-1.2,s_p[2])[i],hop) for i in range(3)]; q[2]+=1.1*math.sin(hop*math.pi); w5_sunball(tuple(q),.36*v,t)
        for nm,T,T_e,x,z,c,s_ in(('우리은하',s0(3)+.1,TD-.05,0,4.95,W5Y,136),('옆에서 보면 납작',TD+.55,TN-.25,0,3.6,'#ffffff',112),('지름 약 30,000 pc',TD+.95,TN-.25,0,-1.7,'#a9c4ff',92),('한가운데?',TN+.45,TA-.2,0,4.95,'#ffffff',116),('나선팔에 있다!',TA+.25,99,0,4.95,W5Y,124)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.6,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        k_=pop(t,TA+.3)
        if k_: tag('태양계',(s_p[0]+.0,-2.6,s_p[2]-.95),92,'#ffb27a',min(1,k_),max(.05,k_))
        if TD+.95<t<TN-.25:
            k_=ease(t,TD+.95,TD+1.3); arrow((0,-2,-.9),(-4.4*k_,-2,-.9),M('#a9c4ff',.5,0,.7),.06); arrow((0,-2,-.9),(4.4*k_,-2,-.9),M('#a9c4ff',.5,0,.7),.06)
        cam((-.2+.4*sm(u/5),-17.0,.9),(0,0,.1),56)
    elif t<s0(5)-.25:                                     # 안에서 보기 : 원반을 따라 / 위아래
        u=t-s0(4)+.2; w5_space(.7); TB=CW5('별이 겹쳐서'); TI=CW5('은하수는/'); a_=.0; sp=math.pi-math.atan2(w5_sun()[1],w5_sun()[0]); P=w5_draw((0,0,2.75),4.9,math.radians(87),sp); s_p=P(w5_sun()); S_=(s_p[0],-1.2,s_p[2]); w5_sunball(S_,.30,t); T0=CW5('그 안에서'); v=ease(t,T0+.45,T0+1.0); my=M(W5Y,.4,0,1.2); mb=M('#7fb4ff',.4,0,1.0)
        if v>.03: arrow((S_[0]-.42,-1.5,S_[2]),(S_[0]-.42-1.35*v,-1.5,S_[2]),my,.085); arrow((S_[0]+.42,-1.5,S_[2]),(S_[0]+.42+4.6*v,-1.5,S_[2]),my,.085)
        v2=ease(t,T0+.95,T0+1.35)
        if v2>.03: arrow((S_[0],-1.5,S_[2]+.42),(S_[0],-1.5,S_[2]+.42+1.25*v2),mb,.085); arrow((S_[0],-1.5,S_[2]-.42),(S_[0],-1.5,S_[2]-.42-.85*v2),mb,.085)
        w5_win(0,-1.0,9.8,2.9,'#8fa6cc',.95,.95,2600,4,ease(t,TB-.15,TB+.3),'in')
        for nm,T,T_e,x,z,c,s_ in(('별이 많이 겹친다',T0+.75,99,2.1,3.75,W5Y,92),('별이 적다',T0+1.15,99,S_[0]+1.75,4.75,'#a9c8ff',84),('태양계',T0+.1,99,S_[0]-1.2,1.95,'#ffb27a',80),('지구에서 본 하늘',TB+.1,TI+.0,0,.95,'#ffffff',84),('안에서 본 우리은하!',TI+.35,99,0,.95,W5Y,104)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.6,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((0,-17.0,.9),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 중심 쪽과 반대쪽
        u=t-s0(5)+.25; w5_space(.7); sp=math.pi-math.atan2(w5_sun()[1],w5_sun()[0]); P=w5_draw((0,0,2.75),3.7,math.radians(40),sp); s_p=P(w5_sun()); S_=(s_p[0],s_p[1]-1.2,s_p[2]); w5_sunball(S_,.27,t); T0=CW5('*중심 쪽*'); TB=CW5('별이 더 많이'); TS=CW5('*여름'); v=ease(t,T0+.1,T0+.6); v2=ease(t,T0+.65,T0+1.05)
        def fan(a0,a1,L_,c,k):
            def f(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=.9; mx=A('ShaderNodeMixShader'); mx.inputs[0].default_value=.26; L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
            vs=[P(w5_sun())]+[P(w5_sun()+np.array([L_*k*math.cos(a),L_*k*math.sin(a),0])) for a in np.linspace(a0,a1,13)]; vs=[(a,b-.9,c_) for a,b,c_ in vs]; me=bpy.data.meshes.new('fn'); me.from_pydata(vs,[],[(0,i,i+1) for i in range(1,13)]); ob('fn',me,m=emi(('w5f',c),f)).visible_shadow=False
        b0=math.atan2(-w5_sun()[1],-w5_sun()[0]); w_=.30
        if v>.03: fan(b0-w_,b0+w_,1.52,(1,.66,.03),v)
        if v2>.03: fan(b0+math.pi-w_,b0+math.pi+w_,.43,(.25,.55,1),v2)
        kw=ease(t,TB-.35,TB+.1); kb=ease(t,TB-.05,TB+.35); w5_win(2.55,-1.7,4.75,2.9,W5Y,1.2,1.1,2600,4,kw,'w'); w5_win(-2.55,-1.7,4.75,2.9,'#7fb4ff',.62,.42,420,6,kb,'b')
        for nm,T,T_e,x,z,c,s_ in(('중심 쪽',T0+.35,99,3.5,5.0,W5Y,104),('반대쪽',T0+.85,99,-3.9,4.5,'#a9c8ff',84),('태양계',s0(5)-.1,99,S_[0]+.1,S_[2]-.85,'#ffb27a',74),('넓고 밝다',TB+.5,TS-.05,2.7,.18,W5Y,92),('좁고 흐리다',TB+.8,TS-.05,-2.7,.18,'#a9c8ff',84),('여름 밤',TS+.05,99,2.7,.18,W5Y,104),('겨울 밤',TS+.35,99,-2.7,.18,'#a9c8ff',92)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.6,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((0,-17.0,.9),(0,0,.1),56)
    else:                                                 # 예고 : 별과 별 사이
        u=t-s0(6)+.3; w5_space(.8,9); star((3.1,0,2.3),.95,2.6,t,0,1.0,1.1); w5_sunball((-3.1,-.3,.6),.75,t*.4); TQ=CW5('*텅*'); k=ease(t,CW5('다음')+.45,CW5('다음')+.95); m=M('#a9c4ff',.5,0,.8); a=np.array((-3.1,-.5,.6)); b=np.array((3.1,-.5,2.3)); d=(b-a)/np.linalg.norm(b-a); c=(a+b)/2
        if k>.05: L_=1.75*k; arrow(tuple(c-d*.05),tuple(c-d*L_),m,.07); arrow(tuple(c+d*.05),tuple(c+d*L_),m,.07)
        for nm,T,x,z,c_,s_ in(('별',s0(6)+.1,3.1,3.95,'#ffffff',92),('별',s0(6)+.1,-3.1,2.0,'#ffffff',92),('?',TQ+.2,0,3.3,W5Y,230)):
            k_=pop(t,T)
            if k_: tag(nm,(x,-2.4,z),s_,c_,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/3),-17.0,1.2),(0,0,.1),56)
SC['star5']=dict(f=star5)
