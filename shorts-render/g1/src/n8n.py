# ================= 자극 8 무조건반사 : 저녁 부엌 → 몸속 신경의 길 =================
def n8_hand(x,z,y=-.5,cur=0,s=1.0,mir=1):                  # 옆에서 본 손 (손가락이 -x 쪽을 향한다). cur : 오므림
    K=M('#e8b48e',.55); e=bpy.data.objects.new('hd',None); S.collection.objects.link(e); e.location=(x,y,z); e.scale=(s*mir,s,s); B=lambda p,r,sc=(1,1,1):setattr(ball(p,r,K,sc),'parent',e); C_=lambda P,r:setattr(curve(P,r,K) or S.collection.objects[-1],'parent',e)
    meta_=[(1.55,0,.0,.62,.34,.52),(1.10,0,.02,.40,.32,.50)]
    B((1.35,0,0),.62,(1.15,.55,.86))
    for i,(dy,L) in enumerate(((-.24,1.15),(-.08,1.32),(.09,1.24),(.25,.98))):
        q=.10*i; P=[(.95,dy,.10-q*.3),(.45,dy,.14-q*.3+.10*cur),(.45-L*.42*(1-.4*cur),dy,.10-q*.3-.10*cur),(.45-L*.80*(1-.55*cur),dy,-.02-q*.3-.55*cur)]; P=[(a,b,c+.0) for a,b,c in P]; o=curve(P,.135-.008*i,K); o=S.collection.objects[-1]; o.parent=e
    curve([(1.45,-.28,-.30),(1.00,-.36,-.55),(.62,-.34,-.62+.2*cur)],.15,K); S.collection.objects[-1].parent=e
    cy=cyl((1.7,0,.0),(2.7,0,.05),.40,K,.42); cy.parent=e; cy=cyl((2.45,0,.04),(9,0,.35),.62,T_('n8sl','#23508a','#3d74b8',6,.75,.95,0,.35),.95); cy.parent=e; return e
def n8_kitchen(t,zf=-3.0,k=1.0):
    nolink((.03,.02,.015)); box((30,.4,30),(0,6.5,6),M('#c9b89c',.8),.02); rg=random.Random(4)
    for j in range(9):
        for i in range(17): box((1.62,.14,1.12),(-13.9+i*1.72+(j%2)*.86,6.25,zf+.9+j*1.20),T_('n8b%d'%rg.randrange(3),*(('#2d6a72','#3f8a90'),('#357a80','#4b9a9c'),('#2a5f6a','#3a7f88'))[rg.randrange(3)],2,.10,.25,0,.05),.05)
    box((28,5.6,.55),(0,2.4,zf-.27),T_('n8c','#3a3d42','#6a6e74',3.0,.12,.30,.1,.05),.06); [box((4.0,.35,8.5),(-12.4+4.14*i,-.1,zf-4.8),T_('n8w','#5a3218','#8a5630',1.4,.4,.65,0,.2,8,None,(3,3,.4)),.08) for i in range(7)]; [cyl((-12.4+4.14*i-1.0,-.42,zf-1.5),(-12.4+4.14*i+1.0,-.42,zf-1.5),.07,BRASS) for i in range(7)]
    curve([(-9,5.9,5.0),(9,5.9,5.0)],.07,STEEL)
    for i,(x,r) in enumerate(((-4.2,.8),(-1.9,.62),(3.0,.75),(5.0,.6))): cyl((x,5.7,5.0),(x,5.7,3.9),.05,STEEL); ball((x,5.6,3.9-r*.8),r,M('#c8743a',.25,1) if i%2 else STEEL,(1,.35,1))
    area((-6,-9,8),5,700*k,(1,.90,.76),(0,0,-.5)); area((6,-7,5),4,380*k,(.78,.88,1),(0,0,-.5)); area((0,3,9),4,420*k,(1,.76,.48),(0,3,-2))
def n8_pot(x,z,t,s=1.0,hot=1.0):                           # 뜨거운 냄비
    m=T_('n8p','#8f1d16','#c23a26',2,.15,.28,.2,.03); ob('po',lathe([(.001,.02),(1.35*s,.02),(1.55*s,.16*s),(1.60*s,1.75*s),(1.68*s,1.82*s)],m,60),(x,.4,z)); ob('ld',lathe([(1.66*s,1.82*s),(1.60*s,1.98*s),(.9*s,2.28*s),(.001,2.38*s)],m,60),(x,.4,z)); ball((x,.4,z+2.56*s),.22*s,M('#20242a',.4)); curve([(x+1.62*s*math.cos(a),.4+1.62*s*math.sin(a),z+.10*s) for a in np.linspace(0,6.2832,60)[:-1]],.05*s,M((1,.22,.04),.4,0,3*hot),True)
    for i in range(16): a=i*.3927; [ball((x+1.35*s*math.cos(a),.4+1.35*s*math.sin(a),z-.10*s),.10*s,M((.08,.35,1),.4,0,4),(.7,.7,1.8))]
    def st_(A,L):
        uv=A('ShaderNodeUVMap'); mp=A('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.1,1); mp.inputs['Location'].default_value=(0,-t*.55,t*.12); L(uv.outputs[0],mp.inputs[0]); n=_nz(A,L,mp.outputs[0],2.0,5,.6); s_=A('ShaderNodeSeparateXYZ'); L(uv.outputs[0],s_.inputs[0]); r1=ramp(A,L,n,((.46,(0,0,0)),(.72,(1,1,1)))); r2=ramp(A,L,s_.outputs[0],((0,(0,0,0)),(.5,(1,1,1)),(1,(0,0,0)))); r3=ramp(A,L,s_.outputs[1],((0,(1,1,1)),(1,(0,0,0)))); q=A('ShaderNodeMath'); q.operation='MULTIPLY'; L(r1.outputs[0],q.inputs[0]); L(r2.outputs[0],q.inputs[1]); p=A('ShaderNodeMath'); p.operation='MULTIPLY'; L(q.outputs[0],p.inputs[0]); L(r3.outputs[0],p.inputs[1]); g=A('ShaderNodeMath'); g.operation='MULTIPLY'; g.inputs[1].default_value=.42; L(p.outputs[0],g.inputs[0]); e=A('ShaderNodeEmission'); mx=A('ShaderNodeMixShader'); L(g.outputs[0],mx.inputs[0]); L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    quad([(x-1.7*s,.2,z+2.2*s),(x+1.7*s,.2,z+2.2*s),(x+2.1*s,.2,z+5.6*s),(x-2.1*s,.2,z+5.6*s)],emi('n8st',st_))
def n8_sig(p,r,t,u=1):                                     # PARKTICLE 의 역할 : 신경을 달리는 전기 신호. u 0 공 → 1 찌릿한 불꽃
    w=sm(u); k=round(w*10)/10
    if k<.05: jball(p,r,0,0); return
    halo((p[0],p[1]+.05,p[2]),r*2.6,(1,.62,.12),round(.20*k,2),'n8h')
    def f(A,L):
        lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.45; c=ramp(A,L,lw.outputs['Facing'],((0,tuple(lerp(a,b,k) for a,b in zip((.95,.20,.02),(.95,.16,.005)))),(.55,tuple(lerp(a,b,k) for a,b in zip((.95,.155,.012),(1,.20,.008)))),(1,tuple(lerp(a,b,k) for a,b in zip((.80,.10,.01),(1,.62,.10)))))); e=A('ShaderNodeEmission'); L(c.outputs[0],e.inputs[0]); e.inputs[1].default_value=lerp(.8,.85,k); return e.outputs[0]
    e=bpy.data.objects.new('sg',None); S.collection.objects.link(e); e.location=p; ob('sg',sph(r*.86,emi(('n8s',k),f)),parent=e); engrave(e,r*1.0,onball(r*.88),1); rg=random.Random(int(t*12)); m=M((1,.86,.30),.3,0,5)
    for i in range(7):                                       # 사방으로 튀는 번개 줄기 (1초에 12번 모양이 바뀐다)
        a=i*2*math.pi/7+rg.uniform(-.25,.25); l=r*rg.uniform(1.55,2.15)*w; P=[]
        for q in range(5): v=q/4; d=r*.80+(l-r*.80)*v; o=(rg.uniform(-.20,.20)*r if 0<q<4 else 0); P.append((d*math.cos(a)-o*math.sin(a),-.05,d*math.sin(a)+o*math.cos(a)))
        if l>r*.95:
            for b,c in zip(P,P[1:]): cyl(b,c,r*.055,m,n=8).parent=e
N8B=[(1.35,0,3.15,.98,.85,1.12),(1.42,0,1.95,.45,.45,.7),(1.45,0,.75,1.55,.8,.85),(1.45,0,-.6,1.38,.8,1.2),(1.45,0,-2.1,1.30,.8,1.3),(1.45,0,-3.6,1.38,.8,1.3),(1.45,0,-5.1,1.42,.8,1.25)]+[(1.45+q*(.80-.03*i),0,-6.7-1.35*i,.76-.04*i,.7,1.08) for q in(-1,1) for i in range(7)]+[(1.45+q*.68,-.4,-15.7,.62,.95,.42) for q in(-1,1)]+[(.35-.52*i,0,.72-.12*i,.52,.50,.48-.012*i) for i in range(8)]+[(2.75+.10*i,0,.45-.72*i,.46,.5,.62) for i in range(7)]+[(-3.75,0,-.22,.42,.34,.34)]+[(-4.10-.18*(j%3),0,-.08-.13*j,.36,.2,.105) for j in range(4)]+[(-3.70,-.1,-.62,.13,.15,.34)]
N8TH=[0]                                                   # 팔을 든 각도 (어깨를 축으로 팔, 손, 신경이 함께 돈다)
def n8_ps(x,z):
    w=sm(max(0,min(1,(1.0-x)/1.3))) if z>-1.5 else 0; a=N8TH[0]*w; dx,dz=x-.95,z-.50; return .95+dx*math.cos(a)+dz*math.sin(a),.50+dz*math.cos(a)-dx*math.sin(a)
N8C=(1.45,.55)                                             # 척수에서 팔 신경이 만나는 곳
N8S=[(-4.35,-.28),(-3.2,-.42),(-1.8,-.10),(-.4,.12),(.6,.32),(1.45,.55)]; N8U=[(1.45,.55),(1.44,1.4),(1.40,2.3),(1.30,3.05)]; N8D=[(1.30,3.05),(1.62,2.3),(1.66,1.4),(1.62,.72)]; N8M=[(1.45,.80),(.6,.84),(-.4,.66),(-1.5,.42),(-2.3,.22)]
def n8_at(P,u,o=(0,0),s=1.0,y=-1.05):
    k=('n8',P[0],P[-1])
    if k not in _s:
        Q=np.array(P,float); D=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; v=np.linspace(0,D[-1],80); W_=np.c_[np.interp(v,D,Q[:,0]),np.interp(v,D,Q[:,1])]
        for _ in range(60): W_[1:-1]=(W_[:-2]+2*W_[1:-1]+W_[2:])/4
        _s[k]=W_
    W_=_s[k]; x=max(0,min(1,u))*79; i=min(78,int(x)); q=W_[i]+(W_[i+1]-W_[i])*(x-i); q=n8_ps(float(q[0]),float(q[1])); return (o[0]+s*q[0],y,o[1]+s*q[1])
def n8_len(P): return sum(math.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(P,P[1:]))
def n8_dark(t):
    nolink((.004,.006,.016)); atombg(t*.6,k=.75)
def n8_body(t,o=(0,0),s=1.0,brain=.25,cord=.25,hs=.12,hm=.12,key='n8'):      # 비치는 몸, 뇌, 척수, 팔의 두 신경
    th_=round(N8TH[0]*50)/50; B_=[((*((lambda c:(c[0],b[1],c[1]))(n8_ps(b[0],b[2]))),*b[3:]) if b[0]<1.0 and b[2]>-1.5 else b) for b in N8B]; meta(key+'%.2f'%th_,B_,rimm((.25,.55,1.0),.55),.16,(o[0],0,o[1]),s); pk=round(brain*10)/10; c=(.95,.40,.46); m=T_('n8br%.1f'%pk,'#b04a5c','#f09aa4',7,.35,.5,0,.9,3); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.32,.36,1); b.inputs['Emission Strength'].default_value=.12+1.1*pk; P_=lambda x,y,z:(o[0]+s*x,y*s,o[1]+s*z)
    ob('br',sph(.80*s,m,(1.04,.80,.80)),P_(1.32,-.25,3.30)); ob('ce',sph(.34*s,m,(1.1,.9,.75)),P_(1.95,-.22,2.72)); cg=round(cord*10)/10; CM=mat('n8c%.1f'%cg,(.95,.70,.25),.35,0,(1,.62,.12),.25+1.6*cg)
    curve([P_(1.50+.06*math.sin(u*3),-.35,2.85-u*6.4) for u in np.linspace(0,1,24)],.17*s,CM)
    for i in range(10): z=2.0-.56*i; [curve([P_(1.50,-.35,z),P_(1.50+q*.45,-.35,z-.16),P_(1.50+q*.85,-.30,z-.42)],.035*s,CM) for q in(-1,1)]
    for P,c,h in((N8S,(.05,.50,1),hs),(N8M,(1,.20,.05),hm)): curve([n8_at(P,u,o,s,-.75) for u in np.linspace(0,1,40)],.055*s,M(c,.4,0,round(.5+2.2*h,1)))
def n8_run(t,T0,seq,v,o=(0,0),s=1.0,r=.36,show=True):       # 이어진 길을 같은 빠르기로 달린다 → (구간, 진행)
    d=(t-T0)*v; k=0
    for i,P in enumerate(seq):
        L=n8_len(P)
        if d<L or i==len(seq)-1: u=max(0,min(1,d/L)); break
        d-=L
    if show and t>T0-.4:
        p=n8_at(P,u,o,s)
        for j in range(1,7):
            q=d-j*.13
            if q>0: a=n8_at(P,q/L,o,s,-1.0); ball(a,r*(1-j/7.5)*.62,M((1,.42,.05),.4,0,2.4))
        n8_sig(p,r,t)
    return i,u
def n8_cup(x,z,s=1.0,m=1): ob('cu',lathe([(.001,0),(.42*s,0),(.50*s,.10*s),(.55*s,1.05*s),(.50*s,1.05*s),(.46*s,.12*s),(.001,.10*s)],M('#e8eef6',.25),40),(x,-.1,z)); curve([(x-m*.52*s,-.1,z+.85*s),(x-m*.95*s,-.1,z+.75*s),(x-m*.95*s,-.1,z+.35*s),(x-m*.50*s,-.1,z+.25*s)],.075*s,M('#e8eef6',.25))
def n8_hot(x,z,s=1.0,t=0):                                 # 손끝에 닿은 뜨거운 냄비
    ob('hp',lathe([(.001,0),(.80*s,0),(.95*s,.14*s),(.98*s,1.15*s),(.90*s,1.15*s),(.001,1.1*s)],M((.95,.07,.02),.3,.1,round(.7+.25*math.sin(t*5),1)),44),(x,-.1,z)); halo((x,.6,z+.6*s),1.9*s,(1,.25,.05),.40,'n8hot')
def reflex8(t):
    if t<s0(2)-.2:                                       # 뜨거운 냄비에 손이 닿는 순간
        zf=-3.0; T1=.80; R_=.55; n8_kitchen(t,zf); X=-1.05; n8_pot(X,zf+.28,t,1.05); th=1.45; go=ease(t,.55,th); bk=ease(t,1.82,2.05); hx_=lerp(4.6,X+1.72,go)+3.0*bk; hz=-1.55+1.35*bk+.06*math.sin(t*3); n8_hand(hx_,hz,-.35,bk*.55,1.05)
        p0=(3.4,-2.2,zf+R_); pL=(-3.85,-1.6,zf+R_); q=opening(t,(-2.35,-6,2.05),.0128,pL,T1,R_); tip=(hx_-.75,-1.35,hz+.10)
        if q: jball(q[0],q[1],q[2],0)
        elif t<th+.02: h=abs(math.sin((t-T1)*6))*.30*math.exp(-3*(t-T1)); v=ease(t,T1+.12,th); jball((lerp(pL[0],tip[0],v),lerp(pL[1],tip[1],v),lerp(pL[2]+h,tip[2],v)+1.9*math.sin(v*math.pi)),lerp(R_,.36,v),v*5,0)
        else: u=ease(t,th+.02,1.95); g=ease(t,s0(1)+.1,s0(1)+1.0); p=(hx_-.75+1.9*u+.9*g,-1.35,hz+.10+.02*u); n8_sig(p,.38,t,ease(t,th+.02,th+.25))
        v=(t-th)/.55
        if 0<v<1: [cyl((X+1.75+.2*math.cos(b)+1.0*v*math.cos(b),-1.2,-1.45+(.2+1.0*v)*math.sin(b)),(X+1.75+(.55+1.3*v)*math.cos(b),-1.2,-1.45+(.55+1.3*v)*math.sin(b)),.05*(1-v)+.004,M((1,.75,.12),.4,0,4),n=8) for b in np.linspace(0,6.2832,11)[:-1]]
        k_=pop(t,th+.04); al=1-ease(t,2.5,2.65)
        if k_ and al>0: tag('앗!',(1.35,-2.4,.55),130,'#ff8a5c',min(1,k_)*al,max(.05,k_))
        k_=pop(t,2.72)
        if k_: tag('손이 먼저!',(.3,-2.4,1.95),108,'#ffffff',min(1,k_)*(1-ease(t,s0(1)-.1,s0(1)+.05)),max(.05,k_))
        k_=pop(t,s0(1)+.35)
        if k_: tag('누가 명령?',(.3,-2.4,1.95),124,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.5+1.0*u,-17.2,.45),(0,0,-.2),52,.7)
    elif t<s0(3)-.3:                                     # 의식적 반응 : 대뇌까지 갔다가 내려온다
        a=s0(2); w=t-a+.2; n8_dark(t); up=ease(t,a+4.45,a+4.95); N8TH[0]=.24*up; i,u=n8_run(t,a+.55,[N8S,N8U,N8D,N8M],3.9); br=max(0,1-abs((t-a-2.75)/.8)); n8_body(t,brain=br,cord=.8*(i in(1,2)),hs=.8*(i==0),hm=.8*(i==3)); hc=n8_ps(-4.02,-.36); n8_cup(hc[0]-.86,hc[1]-.52,.95,-1)
        for s_,p,T0,z in(('척수',(3.35,-2.0,-1.05),a+1.75,88),('대뇌',(3.55,-2.0,3.25),a+2.55,100)):
            k_=pop(t,T0)
            if k_: tag(s_,p,z,'#ffd60a' if s_=='대뇌' else '#ffffff',min(1,k_),max(.05,k_))
        k_=pop(t,a+4.55)
        if k_: tag('의식적 반응',(-2.55,-2.4,-2.95),116,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/6),-17.2,.6),(0,0,.05),52,.7)
    elif t<s0(4)-.3:                                     # 무조건반사 : 척수가 바로 명령
        a=s0(3); w=t-a+.3; n8_dark(t); tm=a+.75+(n8_len(N8S)+n8_len(N8M))/3.9; N8TH[0]=.34*ease(t,tm-.06,tm+.28); i,u=n8_run(t,a+.75,[N8S,N8M],3.9); hit=ease(t,a+2.15,a+2.3)*(1-ease(t,a+3.3,a+3.7)); n8_hot(-4.35,-1.85,.95,t); n8_body(t,brain=0,cord=max(.1,hit),hs=.8*(i==0),hm=.8*(i==1))
        k_=pop(t,a+2.15)
        if k_: tag('척수',(3.35,-2.0,-1.05),100,'#ffd60a',min(1,k_),max(.05,k_))
        k_=pop(t,a+2.35); al=1-ease(t,a+4.9,a+5.05)
        if k_ and al>0: tag('바로 명령!',(-2.55,-2.4,-2.95),108,'#ffffff',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+5.05)
        if k_: tag('무조건반사',(-2.55,-2.4,-2.95),124,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/6),-17.2,.6),(0,0,.05),52,.7)
    elif t<s0(5)-.3:                                     # 같은 빠르기로 달려도 길이 짧으면 먼저
        a=s0(4); w=t-a+.3; N8TH[0]=0; n8_dark(t); s_=.58; T0=a+.25; O1,O2=(-1.95,.55),(2.52,.55); A1=n8_run(t,T0,[N8S,N8U,N8D,N8M],5.4,O1,s_,.27); A2=n8_run(t,T0,[N8S,N8M],5.4,O2,s_,.27)
        n8_body(t,O1,s_,.6*(A1[0] in(1,2)),.4,.5,.5); 
        n8_body(t,O2,s_,0,.4,.5,.5); n=T0+(n8_len(N8S)+n8_len(N8M))/5.4; tag('의식적 반응',(-2.15,-2.4,3.60),72,'#ffffff',ease(w,.1,.35)); tag('무조건반사',(2.55,-2.4,3.60),72,'#ffffff',ease(w,.1,.35)); k_=pop(t,n)
        if k_: tag('먼저!',(1.75,-2.8,-2.35),112,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/4.4),-17.2,.6),(0,0,.05),52,.9)
    elif t<s0(6)-.3:                                     # 대뇌에도 전달된다
        a=s0(5); w=t-a+.3; N8TH[0]=.34; n8_dark(t); i,u=n8_run(t,a-.1,[N8U],1.75,r=.40); g=ease(t,a+1.15,a+1.45)*(.75+.25*math.sin(t*9)); n8_hot(-4.35,-1.85,.95,t); n8_body(t,brain=g,cord=.6*(1-ease(t,a+1.1,a+1.4)),hs=.5)
        k_=pop(t,a+.45)
        if k_: tag('대뇌에도 전달',(-2.65,-2.4,3.45),88,'#ffffff',min(1,k_)*(1-ease(t,a+1.6,a+1.75)),max(.05,k_))
        k_=pop(t,a+1.80)
        if k_: tag('앗, 뜨거워!',(-2.65,-2.4,3.45),104,'#ff8a5c',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/3.4),-17.2,.6),(0,0,.05),52,.7)
    else:                                                # 예고 : 키가 자라는 몸
        u=t-s0(6)+.3; n8_dark(t); zf=-2.85; box((40,8,.3),(0,2,zf-.15),T_('n8f','#10162a','#1c2742',2,.25,.45,.2,.05),.02); g=ease(u,.35,3.1); s_=lerp(.225,.365,g); FB=[(0,0,3.3,1.0,.8,1.25),(0,0,1.9,.55,.5,.8),(0,0,.6,1.95,.85,.9),(0,0,-1.0,1.70,.85,1.5),(0,0,-3.0,1.55,.85,1.5),(0,0,-4.4,1.65,.85,1.2)]+[(q*.95,0,-5.6-1.35*i,.78-.03*i,.7,1.1) for q in(-1,1) for i in range(6)]+[(q*(2.15+.22*i),0,.3-1.15*i,.55,.6,.95) for q in(-1,1) for i in range(6)]+[(q*1.05,-.4,-13.0,.75,1.0,.42) for q in(-1,1)]
        meta('n8g',FB,rimm((.25,.60,1.0),.80),.22,(.35,0,zf+13.4*s_),s_); x=3.35; box((.34,.16,6.9),(x,.2,zf+3.45),M('#e8b04a',.5),.03)
        for i in range(24): box((.20 if i%4 else .34,.04,.035),(x-.02,.09,zf+.28*i+.14),M('#2a1c08',.6),.005)
        zt=zf+(13.4+4.45)*s_; cyl((-.9,-.2,zt),(x,-.2,zt),.04,M((1,.80,.08),.4,0,2)); R_=.52; X=roll(-6.2,-2.75,u,.05,1.4,R_); jball((X[0],-1.3,zf+R_),R_,X[1],0); arrow((-1.75,-.3,-1.1),(-1.75,-.3,-1.1+2.5*max(.05,g)),M((.45,1,.35),.4,0,.9),.13)
        k_=pop(u,3.05)
        if k_: tag('무엇이 조절할까?',(0,-2.4,-2.10) if 0 else (0,-2.4,4.55),104,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/4.6),-17.2,.6),(0,0,.05),52,.8)
SC['reflex8']=dict(f=reflex8)
