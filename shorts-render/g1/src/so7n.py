def _mapr(A,L,x,a,b,c,d):
    q=A('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; [q.inputs[i+1].__setattr__('default_value',v) for i,v in enumerate((a,b,c,d))]; L(x,q.inputs[0]); return q.outputs[0]
def _nz(A,L,v,s,d=7,r=.55):
    n=A('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; L(v,n.inputs['Vector']); return n.outputs[0]
def _mth(A,L,op,a,b):
    m=A('ShaderNodeMath'); m.operation=op
    for i,x in enumerate((a,b)): m.inputs[i].__setattr__('default_value',x) if isinstance(x,(int,float)) else L(x,m.inputs[i])
    return m.outputs[0]
def sunmat(kind,Ld,k=1.0,amb=.012,r=1.0):          # 햇빛은 계산으로 : 해 쪽 반구만 밝다. 크레이터는 밝고 어두운 경계에서 도드라진다
    Ld=Vector(Ld).normalized()
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); g=A('ShaderNodeNewGeometry'); v=A('ShaderNodeVectorMath'); v.operation='DOT_PRODUCT'; v.inputs[1].default_value=Ld; V=tc.outputs['Generated']
        if kind=='moon':
            H=None
            for s,w,x0 in((3.2,1.0,.25),(7.5,.55,.40),(17,.26,.45),(40,.10,.5)):
                vo=A('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=s; L(V,vo.inputs['Vector']); d=vo.outputs['Distance']; bowl=_mapr(A,L,d,.10,.30,-1.0,.55); out=_mapr(A,L,d,.30,.48,0,-.55); h=_mth(A,L,'ADD',bowl,out); sp=A('ShaderNodeSeparateColor'); L(vo.outputs['Color'],sp.inputs[0]); on=_mapr(A,L,sp.outputs[0],x0,x0+.15,0,w); h=_mth(A,L,'MULTIPLY',h,on); H=h if H is None else _mth(A,L,'ADD',H,h)
            H=_mth(A,L,'ADD',H,_mth(A,L,'MULTIPLY',_nz(A,L,V,14),.5)); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.045*r; L(H,bp.inputs['Height']); L(bp.outputs['Normal'],v.inputs[0])
            col=ramp(A,L,_nz(A,L,V,2.6,8,.6),((.40,(.17,.17,.19)),(.50,(.42,.41,.41)),(.62,(.80,.78,.73)))).outputs[0]
        else:
            L(g.outputs['Normal'],v.inputs[0]); land=ramp(A,L,_nz(A,L,V,2.7,9,.6),((.49,(.010,.07,.30)),(.515,(.06,.22,.05)),(.60,(.30,.24,.10)),(.70,(.55,.48,.36)))).outputs[0]; mx=A('ShaderNodeMix'); mx.data_type='RGBA'; L(_mapr(A,L,_nz(A,L,V,4.5,10,.68),.50,.66,0,.9),mx.inputs[0]); L(land,mx.inputs[6]); mx.inputs[7].default_value=(.95,.97,1,1); col=mx.outputs[2]
        e=A('ShaderNodeEmission'); L(col,e.inputs[0]); L(_mapr(A,L,v.outputs['Value'],-.03,.42,amb,1.5*k),e.inputs[1]); return e.outputs[0]
    return emi(('sl',kind,tuple(round(x,3) for x in Ld),round(k,3),round(amb,3),round(r,2)),f)
def stars(t=0,dim=1):                              # 은하수가 흐르는 밤하늘
    b=wd.node_tree.nodes['Background']; b.inputs[0].default_value=(.002,.004,.012,1)
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); q=_mth(A,L,'ADD',_mth(A,L,'MULTIPLY',s.outputs[0],.80),_mth(A,L,'MULTIPLY',s.outputs[2],-.60)); sc=A('ShaderNodeVectorMath'); sc.operation='SCALE'; sc.inputs['Scale'].default_value=.1; L(g.outputs['Position'],sc.inputs[0]); V=sc.outputs[0]
        n=_nz(A,L,V,1.6,9,.62); q=_mth(A,L,'ADD',q,_mth(A,L,'MULTIPLY',_mth(A,L,'SUBTRACT',n,.5),14)); band=_mth(A,L,'SUBTRACT',1,_mapr(A,L,_mth(A,L,'ABSOLUTE',q,0),0,8.5,0,1)); dust=_mapr(A,L,_nz(A,L,V,3.4,9,.65),.38,.62,.15,1); c=ramp(A,L,_nz(A,L,V,.9,3),((.3,(.10,.16,.55)),(.55,(.32,.18,.50)),(.75,(.60,.36,.30)))); e=A('ShaderNodeEmission'); L(c.outputs[0],e.inputs[0]); L(_mth(A,L,'MULTIPLY',_mth(A,L,'MULTIPLY',band,dust),.17*dim),e.inputs[1]); return e.outputs[0]
    quad([(-30,30,-34),(30,30,-34),(30,30,34),(-30,30,34)],emi(('mw',dim),f)); rg=random.Random(11)
    for i in range(330): x,z=rg.uniform(-17,17),rg.uniform(-23,24); ball((x,24,z),rg.choice((.018,.022,.03,.045)),M(rg.choice(('#ffffff','#bcd4ff','#ffe3b8')),.5,0,rg.choice((1.2,2.5,5))*(.75+.25*math.sin(t*3+i))))
def halo(p,r,col,k,name='h',ext=1):                       # 둘레로 번지는 빛
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); d=A('ShaderNodeVectorMath'); d.operation='LENGTH'; L(tc.outputs['Object'],d.inputs[0]); e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); L(_mth(A,L,'MULTIPLY',_mth(A,L,'POWER',_mapr(A,L,d.outputs['Value'],0,r,1,0),2.2),k),e.inputs[1]); ad=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); return ad.outputs[0]
    q=r*ext; o=quad([(-q,0,-q),(q,0,-q),(q,0,q),(-q,0,q)],emi((name,round(r,2),round(k,3),col),f)); o.location=p; return o
def corona(p,G,name='cor'):                        # 여러 빛무리를 화면보다 큰 판 한 장에 (판의 경계가 보이지 않게)
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); T=None
        for x,z,r,k in G:
            d=A('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(x,0,z); L(tc.outputs['Object'],d.inputs[0]); v=_mth(A,L,'MULTIPLY',_mth(A,L,'POWER',_mapr(A,L,d.outputs['Value'],0,r,1,0),2.2),k); T=v if T is None else _mth(A,L,'ADD',T,v)
        e=A('ShaderNodeEmission'); e.inputs[0].default_value=(.73,.85,1,1); L(T,e.inputs[1]); ad=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); return ad.outputs[0]
    o=quad([(-22,0,-22),(22,0,-22),(22,0,22),(-22,0,22)],emi((name,tuple(round(g[3],3) for g in G)),f)); o.location=p; return o
def sunball(p,r,t,mark=1,ext=1):                          # PARKTICLE 의 역할 : 태양
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); V=tc.outputs['Generated']; lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.4; c=ramp(A,L,_nz(A,L,V,7,9,.65),((.35,(.95,.13,.005)),(.52,(1,.30,.02)),(.68,(1,.62,.12)))); e=A('ShaderNodeEmission'); L(c.outputs[0],e.inputs[0]); L(_mapr(A,L,lw.outputs['Facing'],.1,1,1.55,.75),e.inputs[1]); return e.outputs[0]
    e=bpy.data.objects.new('sn',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=(0,.12*math.sin(t),0); ob('su',sph(r,emi(('sun',),f)),parent=e); halo((p[0],p[1]+r*.2,p[2]),r*2.3,(1,.36,.06),.9,ext=ext)
    if mark: glowline(e,(r,r,r),2); engrave(e,r,onball(r),1)
def earth(p,r,Ld,t):
    ob('ea',sph(r,sunmat('earth',Ld,1.1,.02,r)),p).rotation_euler=(0,-t*.35,0); ob('at',sph(r*1.05,gelm((.25,.55,1),0,.55,.25)),p)
def moon(p,r,a,k=1,amb=.012):                       # a : 해에서 잰 달의 공전각(도). 0 삭, 90 상현, 180 보름, 270 하현 (지구 북반구에서 본 모습)
    a=math.radians(a); return ob('mo',sph(r,sunmat('moon',(math.sin(a),math.cos(a),0),k,amb,r)),p)
PHN=((45,'초승달'),(90,'상현달'),(180,'보름달'),(270,'하현달'),(315,'그믐달'))
def word_t(i,c,nw): return lerp(s0(i),s1(i),c/nw)
SY='#ffd60a'
def sunrays(xs,zs,u,y=-.4,n=2,stop=None):             # 흘러오는 햇빛
    a,b=xs
    for z in zs:
        for j in range(n):
            v=((u*.55+j/n)%1); x=a+(b-a)*v; e=stop(z) if stop else b
            if x-.7<e: continue
            arrow((x,y,z),(x-.7,y,z),M((1,.50,.02),.4,0,.9),.055)
def so7(t):
    if t<s0(2)-.2:                                        # 공이 우리 등 뒤로 날아가 태양이 되고, 보름달이 켜진다 → 한 입씩
        stars(t); T1=.62; p0=(-.75,-6,-.55); q=opening(t,(-2.35,-6,2.52),.0128,p0,T1,.40); li=ease(t,.80,.98); st=[1.18,1.45,1.72,1.99]; k=sum(sm((t-a)/.13) for a in st); e=moon((0,0,.05),2.75,180+k*32,.10+.90*li); e.scale=(1+.03*sum(math.exp(-9*(t-a))*(t>a) for a in st),)*3; e.rotation_euler=(.1,0,.5+t*.02)
        if t<.95: area((-4,-13,6),3,900,(1,.95,.9),(-1,-6,0)); area((4,-11,1),3,350,(.6,.75,1),(-1,-6,0))
        if q: p,r_,sp=q; jball(p,r_,sp,0)
        elif t<.90: v=((t-T1)/.28)**1.6; jball((p0[0]+3.0*v,p0[1]-10.5*v,p0[2]-1.2*v+1.0*math.sin(math.pi*v)),.40,v*7,0)
        view(t,s0(2),.35,17,.3,1.0,h=0)
    elif t<s0(3)-.25:                                     # 햇빛을 받는 반쪽은 늘 밝다
        stars(t); u=t-s0(2)+.2; ob('mo',sph(2.1,sunmat('moon',(1,-.30,.05),1,.012,2.1)),(-1.75,0,.0)).rotation_euler=(.1,0,.5+u*.45); sunball((4.35,1.5,.0),1.75,t)
        sunrays((3.0,-.2),[(i-2)*.95 for i in range(5)],u,stop=lambda z:-1.75+math.sqrt(max(0,2.1**2-z*z))+.15)
        tag('햇빛',(1.7,-.8,2.75),80,SY); tag('태양',(3.35,-.8,2.25),64)
        if t>s0(2)+1.4: a_=ease(t,s0(2)+1.4,s0(2)+1.65); tag('밝은 반쪽',(-.95,-2.2,-2.75),76,SY,a_); LEAD.append(((-.95,-2.2,-2.40),(-.75,-2.0,-1.15),SY,a_))
        view(u,s0(3)-s0(2),.2,17,.35,.7,h=0)
    elif t<s0(4)-.25:                                     # 위(북극 쪽)에서 본 공전 + 지구에서 본 모습
        stars(t); u=t-s0(3)+.25; D=s0(4)-s0(3); a=20+255*ease(u,.3,D-.1); R0=2.0; c=(-.75,-1.10)
        earth((c[0],0,c[1]),.66,(1,0,0),t); curve([(c[0]+R0*math.cos(q),0,c[1]+R0*math.sin(q)) for q in np.linspace(0,6.28,80)],.018,M('#8fa6c8',.5,0,.7),True); sunball((5.35,0,c[1]),1.75,t,0)
        q=math.radians(a); p=(c[0]+R0*math.cos(q),0,c[1]+R0*math.sin(q)); ob('mo',sph(.42,sunmat('moon',(1,0,0),1.1,.02,.42)),p); d=Vector((math.cos(q),0,math.sin(q))); curve([Vector((c[0],-.2,c[1]))+d*x for x in(.80,R0-.55)],.024,M(SY,.5,0,1.2))
        sunrays((3.4,2.0),[c[1]+(i-1)*1.05 for i in range(3)],u,-.6,2)
        w_=sm((a-115)/50)*math.pi/2; tag('지구',(c[0]+1.02,-.9,c[1]-.72),56); tag('달',(p[0]-.80*math.sin(w_),-.9,p[2]-.72*math.cos(w_)),56); tag('태양',(3.65,-.9,c[1]+2.1),60,SY)
        ob('fr',lathe([(1.42,-.05),(1.5,0),(1.42,.05)],M('#dfe7ee',.4,0,.8),64),(-1.2,-.3,2.95)).rotation_euler=(math.pi/2,0,0); ob('bk',lathe([(.0001,0),(1.42,0)],M('#03060f',.9),64),(-1.2,.9,2.95)).rotation_euler=(math.pi/2,0,0)
        moon((-1.2,0,2.95),1.12,a); tag('지구에서',(1.85,-.3,3.30),76); tag('본 모습',(1.85,-.3,2.50),76); cam((0,-17.2,.35),(0,0,.35),56)
    elif t<s0(6)-.3:                                      # 차오르고 줄어드는 순서
        stars(t); L5=len('그다음엔오른쪽부터줄어서하현달그믐달'); L4=len('오른쪽부터차올라서초승달상현달보름달')
        K=[(s0(4)-.25,2),(word_t(4,9.2,L4),45),(word_t(4,12.2,L4),90),(word_t(4,15.2,L4),180),(s0(5)+.2,180),(word_t(5,12.2,L5),270),(word_t(5,15.4,L5),315),(s0(6),330)]; a=K[-1][1]
        for (x,v),(y,w) in zip(K,K[1:]):
            if x<=t<y: a=lerp(v,w,sm((t-x)/(y-x)*1.25)); break
        moon((0,0,1.0),2.35,a).rotation_euler=(.1,0,.5)
        for i,(g,nm) in enumerate(PHN):
            if a>=g-1.5: on=abs(a-g)<12; moon((-3.5+i*1.75,-.2,-2.75),.52*(1.15 if on else 1),g); tag(nm,(-3.5+i*1.75,-.6,-3.62),56,SY if on else '#ffffff')
        cam((0,-17.2,.2),(0,0,.2),56)
    elif t<s0(7)-.35:                                     # 약 한 달 주기
        stars(t); u=t-s0(6)+.3; D=s0(7)-s0(6); h=(u/D*8.4)%8; nm=('삭','초승달','상현달','','보름달','','하현달','그믐달')
        for i in range(8):
            q=math.pi/2-i*math.pi/4; p=(3.1*math.cos(q),0,.35+3.1*math.sin(q)); on=max(0,1-min(abs(h-i),8-abs(h-i))); moon(p,.62*(1+.32*on),i*45,1,.03 if i==0 else .012)
            if i==0: rr=.62*(1+.32*on); curve([(p[0]+rr*math.cos(w_),-.1,p[2]+rr*math.sin(w_)) for w_ in np.linspace(0,6.28,40)],.016,M('#8fa6c8',.5,0,.8),True)
            if nm[i]: tag(nm[i],(p[0],-.9,p[2]-1.08),54,SY if on>.4 else '#ffffff')
        tag('약 한 달',(0,-.5,.35),84,SY); cam((0,-17.2+.5*sm(u/D),.2),(0,0,.2),56)
    else:                                                 # 예고 : 달이 해를 가린다 (북반구에서 남쪽 하늘을 보면 오른쪽=서쪽에서 들어온다)
        u=t-s0(7)+.35; v=ease(u,.3,2.35); tot=sm((v-.90)/.10); stars(t,.3+.7*tot); sunball((0,3,.6),2.2,t,1,4); q=lerp(4.7,0,v); ob('bl',lathe([(max(.0001,2.03*math.sin(b)),-2.03*math.cos(b)) for b in np.linspace(0,math.pi,97)],mat('blk',(.002,.002,.004),1),192),(q,0,.6*.98+.0))
        if tot>0: corona((0,3.4,.6),[(0,0,5.6,1.5*tot)]+[(x,z,4.6,.55*tot) for x,z in((-1.7,.5),(1.6,-.6),(.7,1.5),(-.6,-1.6))])
        k_=pop(u,1.5)
        if k_: tag('?',(3.0,-.6,3.6),200,SY,min(1,k_),max(.05,k_))
        view(u,3.4,.0,17,.0,.6,h=0)
