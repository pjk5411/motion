# ================= 자극 8 무조건반사 : 저녁 부엌 → 몸속 신경의 길 =================
def n8_hand(x,z,y=-.5,cur=0,s=1.0):                        # 옆에서 본 오른손 (손끝이 -x 쪽). cur 0 짚음 → 1 움찔 오므림. (x,y,z) 는 집게손가락 끝
    K=24.0*s; X,J=hu_pose({'upperarm01.R':(-.3,0,-1),'lowerarm01.R':(-1,-.02,-.05-.10*cur)},{'R':((-1,-.10,-.10+.30*cur),(-.10,-.42,1))},{'R':((.10+.55*cur,.16+.60*cur,.24+.62*cur,.34+.62*cur),.10+.30*cur)}); q=J('finger2-3.R',1)*K; o=np.array([x,y,z])-q; hu_mesh(X,hu_skin(),o,K,hu_part(),1)
    w=J('wrist.R')*K+o; e=J('lowerarm01.R')*K+o; d=_unit(e-w); a=w+d*.62; n1=_unit(np.cross(d,(0,1,0))); n2=np.cross(d,n1); rg=np.random.default_rng(6); ph=rg.uniform(0,6,(3,4)); V=[]; Q=56; L_=np.r_[np.linspace(0,.5,9),np.linspace(.6,9,70)]
    for l in L_:                                           # 소매 : 접힌 단과 비스듬한 주름
        r=.64+.045*l+(.045 if l<.42 else 0)+(.02 if .36<l<.44 else 0)
        for b in np.linspace(0,6.2832,Q+1)[:-1]:
            f=0 if l<.45 else min(1,(l-.45)/.5)*(.040*math.sin(2.6*l+2*math.cos(b+ph[0,0])+ph[0,1])+.026*math.sin(4.3*l-3*b+ph[1,1])+.016*math.sin(7*l+2*b+ph[2,2])); g=r*(1+f); V.append(a+d*l+n1*g*math.cos(b)*1.0+n2*g*math.sin(b)*.92)
    F=[(i*Q+j,i*Q+(j+1)%Q,(i+1)*Q+(j+1)%Q,(i+1)*Q+j) for i in range(len(L_)-1) for j in range(Q)]; n=len(V)
    for b in np.linspace(0,6.2832,Q+1)[:-1]: V.append(a+d*.5+n1*.52*math.cos(b)+n2*.48*math.sin(b))
    F+=[(j,n+j,n+(j+1)%Q,(j+1)%Q) for j in range(Q)]; me=bpy.data.meshes.new('sl'); me.from_pydata([tuple(v) for v in V],[],F); me.shade_smooth(); ob('sl',me,m=T_('n8sl','#1f4b85','#386fae',9,.78,.95,0,.30,6))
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
N8K=15.2; N8X=2.20; N8Z=4.35-15.2                          # 키, 몸 가운데 x, 발바닥 높이
N8ARM=[0,0]                                                # 냄비에서 떼는 정도, 컵을 들어 올리는 정도
N8OL=(6.113,2.506,2.342,3.861)                             # 처음 대본에 맞춘 길이 (빠르기 환산용)
def n8_arm(o=(0,0),s=1.0,grip=0):                          # 오른팔 자세와 신경이 지나는 점들
    a,c=(round(v*40)/40 for v in N8ARM); k=('n8a',a,c,grip)
    if k not in _s:
        up=_unit((lerp(lerp(-.62,-.62,a),-.66,c),-.12,lerp(lerp(-.80,-.80,a),-.72,c))); fo=_unit((lerp(lerp(-1,-.72,a),-.98,c),lerp(-.20,-.30,a),lerp(lerp(-.10,.72,a),.16,c))); hd=(lerp(-1,-.86,a),-.14,lerp(-.34,.42,a)) if not grip else (-1,-.16,-.02)
        X,J=hu_pose({'upperarm01.R':up,'lowerarm01.R':fo,'upperarm01.L':(.20,0,-1),'lowerarm01.L':(.06,-.16,-1),'upperleg01.R':(-.07,0,-1),'upperleg01.L':(.07,0,-1)},{'R':(hd,(lerp(-.25,.30,a),-.35,1) if not grip else (-.1,-1,.15)),'L':((0,-.12,-1),(1,-.35,0))},{'R':((.95,1.0,1.05,1.05),.75) if grip else ((.18+.25*a,.22+.28*a,.28+.3*a,.34+.3*a),.15+.2*a),'L':((.30,.34,.38,.42),.25)})
        Y=lambda p,d=0:np.array([p[0]*N8K+N8X,p[1]*N8K-d,p[2]*N8K+N8Z]); ft=Y(J('finger2-3.R',.6),.10); w=Y(J('wrist.R'),.28); e=Y(J('lowerarm01.R'),.45); sh=Y(J('upperarm01.R'),.55); cz=Y((0,0,.795))[2]; cx=N8X; kn=Y(J('finger2-1.R'),.2)
        n_=lambda p,q:np.array([-(q-p)[2],0,(q-p)[0]])/max(1e-6,math.hypot(*(q-p)[[0,2]]))*-.17
        C=lambda z,x=0:np.array([cx+x,-.95,z]); u1=n_(sh,e); u2=n_(e,w); SN=[ft,kn,w-u2*.6,e-u2*.6,sh-u1*.6,C(cz-.28)]; MO=[C(cz+.14),sh+u1*1.1,e+u1*.9,e+(w-e)*.45+u2*1.2]
        T_0=Y((0,0,.945))[2]; _s[k]=(X,SN,[C(cz-.28),C(cz+.9),C(T_0-.55),C(T_0+.10)],[C(T_0+.10),C(T_0-.55),C(cz+.9),C(cz+.14)],MO,Y(J('finger2-1.R')),ft)
    return _s[k]
def n8_path(P):                                            # 부드러운 길 80점
    Q=np.array(P,float); D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; v=np.linspace(0,D[-1],80); W_=np.stack([np.interp(v,D,Q[:,i]) for i in range(3)],1)
    for _ in range(40): W_[1:-1]=(W_[:-2]+2*W_[1:-1]+W_[2:])/4
    return W_
def n8_at(W_,u,o=(0,0),s=1.0,dy=0):
    x=max(0,min(1,u))*79; i=min(78,int(x)); q=W_[i]+(W_[i+1]-W_[i])*(x-i); return (o[0]+s*q[0],s*q[1]-dy,o[1]+s*q[2])
def n8_len(W_): return float(np.linalg.norm(np.diff(W_,axis=0),axis=1).sum())
def n8_ways(grip=0): X,SN,UP,DN,MO,kn,ft=n8_arm(grip=grip); return [n8_path(P) for P in(SN,UP,DN,MO)]
def n8_dark(t):
    nolink((.004,.006,.016)); atombg(t*.6,k=.75)
def n8_body(t,o=(0,0),s=1.0,brain=.25,cord=.25,hs=.12,hm=.12,grip=0):        # 비치는 몸, 뇌, 척수, 팔의 두 신경
    X,SN,UP,DN,MO,kn,ft=n8_arm(grip=grip); P_=lambda x,y,z:(o[0]+s*x,y*s,o[1]+s*z); hu_mesh(X,rimm((.25,.55,1.0),.62),(o[0]+s*N8X,0,o[1]+s*N8Z),N8K*s)
    pk=round(brain*10)/10; m=T_('n8br%.1f'%pk,'#b04a5c','#f09aa4',9,.35,.5,0,.9,3); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.32,.36,1); b.inputs['Emission Strength'].default_value=.12+1.1*pk
    zb=N8Z+.957*N8K; ob('br',sph(.60*s,m,(1.0,.95,.76)),P_(N8X,-.10,zb)); ob('ce',sph(.27*s,m,(1.25,.9,.72)),P_(N8X+.02,.05,zb-.52)); cg=round(cord*10)/10; CM=mat('n8c%.1f'%cg,(.95,.70,.25),.35,0,(1,.62,.12),.25+1.6*cg)
    z1,z0=zb-.48,N8Z+.560*N8K; curve([P_(N8X,-.30-.10*math.sin(u*5),z1+(z0-z1)*u) for u in np.linspace(0,1,30)],.125*s,CM)
    for i in range(12): z=z1-.55-(z1-z0-.6)*i/12; w_=.34 if i<2 else .62; [curve([P_(N8X,-.35,z),P_(N8X+q*w_*.5,-.35,z-.10),P_(N8X+q*w_,-.30,z-.30)],.027*s,CM) for q in(-1,1)]
    W_=n8_ways(grip); [curve([n8_at(w,u,o,s) for u in np.linspace(0,1,48)],.050*s,M(c,.4,0,round(.5+2.2*h,1))) for w,c,h in((W_[0],(.05,.50,1),hs),(W_[3],(1,.20,.05),hm))]
def n8_v(v,seq='SM',grip=0):                                 # 대본의 시간에 맞는 빠르기
    L=[n8_len(w) for w in n8_ways(grip)]; k=[0,3] if seq=='SM' else [1]; return v*sum(L[i] for i in k)/sum(N8OL[i] for i in k)
def n8_run(t,T0,seq,v,o=(0,0),s=1.0,r=.36,show=True,grip=0): # 이어진 길(0 감각 1 척수→대뇌 2 대뇌→척수 3 운동)을 같은 빠르기로 달린다
    d=(t-T0)*v; A_=n8_ways(grip); seq=[A_[i] for i in seq]
    for i,P in enumerate(seq):
        L=n8_len(P)
        if d<L or i==len(seq)-1: u=max(0,min(1,d/L)); break
        d-=L
    if show and t>T0-.4:
        p=n8_at(P,u,o,s,.3)
        for j in range(1,7):
            q=d-j*.13
            if q>0: a=n8_at(P,q/L,o,s,.2); ball(a,r*(1-j/7.5)*.62,M((1,.42,.05),.4,0,2.4))
        n8_sig(p,r,t)
    return i,u
def n8_cup(x,z,s=1.0,m=1,y=-.1): ob('cu',lathe([(.001,0),(.42*s,0),(.50*s,.10*s),(.55*s,1.05*s),(.50*s,1.05*s),(.46*s,.12*s),(.001,.10*s)],M('#e8eef6',.25),40),(x,y,z)); curve([(x-m*.52*s,y,z+.85*s),(x-m*.95*s,y,z+.75*s),(x-m*.95*s,y,z+.35*s),(x-m*.50*s,y,z+.25*s)],.075*s,M('#e8eef6',.25))
def n8_hot(ft,t,k=.43):                                    # 손끝이 닿은 냄비 (부엌의 그 냄비)
    x,z=ft[0]-.36,ft[2]-2.10*k-.06; y=ft[1]-.4; n=len(S.collection.objects); n8_pot(x,z,t,k,1.0)
    for o in list(S.collection.objects)[n:]: o.location.y+=y
    halo((x,y+1.1,z+.6),2.0,(1,.25,.05),.36,'n8hot')
def reflex8(t):
    if t<s0(2)-.2:                                       # 뜨거운 냄비에 손이 닿는 순간
        zf=-3.0; T1=.80; R_=.55; n8_kitchen(t,zf); X=-1.05; n8_pot(X,zf+.28,t,1.05); th=1.45; go=ease(t,.55,th); bk=ease(t,1.82,2.05); hx_=lerp(5.0,X+1.56,go)+2.05*bk; hz=-1.55+1.35*bk+.05*math.sin(t*3); n8_hand(hx_,hz,-.40,bk*.75,1.0)
        p0=(3.4,-2.2,zf+R_); pL=(-3.85,-1.6,zf+R_); q=opening(t,(-2.35,-6,2.05),.0128,pL,T1,R_); tip=(hx_,-1.0,hz+.05)
        if q: jball(q[0],q[1],q[2],0)
        elif t<th+.02: h=abs(math.sin((t-T1)*6))*.30*math.exp(-3*(t-T1)); v=ease(t,T1+.12,th); jball((lerp(pL[0],tip[0],v),lerp(pL[1],tip[1],v),lerp(pL[2]+h,tip[2],v)+1.9*math.sin(v*math.pi)),lerp(R_,.36,v),v*5,0)
        else: u=ease(t,th+.02,1.95); g=ease(t,s0(1)+.1,s0(1)+1.0); p=(hx_+1.5*u+1.1*g,-1.35,hz+.10+.30*u+.05*g); n8_sig(p,.38,t,ease(t,th+.02,th+.25))
        v=(t-th)/.55
        if 0<v<1: [cyl((X+1.75+.2*math.cos(b)+1.0*v*math.cos(b),-1.2,-1.45+(.2+1.0*v)*math.sin(b)),(X+1.75+(.55+1.3*v)*math.cos(b),-1.2,-1.45+(.55+1.3*v)*math.sin(b)),.05*(1-v)+.004,M((1,.75,.12),.4,0,4),n=8) for b in np.linspace(0,6.2832,11)[:-1]]
        k_=pop(t,th+.04); al=1-ease(t,2.5,2.65)
        if k_ and al>0: tag('앗!',(.55,-2.4,.95),130,'#ff8a5c',min(1,k_)*al,max(.05,k_))
        k_=pop(t,2.72)
        if k_: tag('손이 먼저!',(.3,-2.4,1.95),108,'#ffffff',min(1,k_)*(1-ease(t,s0(1)-.1,s0(1)+.05)),max(.05,k_))
        k_=pop(t,s0(1)+.35)
        if k_: tag('누가 명령?',(.3,-2.4,1.95),124,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.5+1.0*u,-17.2,.45),(0,0,-.2),52,.7)
    elif t<s0(3)-.3:                                     # 의식적 반응 : 대뇌까지 갔다가 내려온다
        a=s0(2); w=t-a+.2; n8_dark(t); up=ease(t,a+4.45,a+4.95); N8ARM[:]=[0,0]; v_=n8_v(3.9,grip=1); N8ARM[:]=[0,up]; i,u=n8_run(t,a+.55,(0,1,2,3),v_,grip=1,r=.32); br=max(0,1-abs((t-a-2.75)/.8)); n8_body(t,brain=br,cord=.8*(i in(1,2)),hs=.8*(i==0),hm=.8*(i==3),grip=1); kn=n8_arm(grip=1)[5]; n8_cup(kn[0]-.66,kn[2]-.62,.85,-1,kn[1]-.10)
        for s_,p,T0,z in(('척수',(-.35,-2.0,-1.45),a+1.75,88),('대뇌',(3.55,-2.0,3.25),a+2.55,100)):
            k_=pop(t,T0)
            if k_:
                tag(s_,p,z,'#ffd60a' if s_=='대뇌' else '#ffffff',min(1,k_),max(.05,k_))
                if s_=='척수': LEAD.append(((.45,-2.0,-1.38),(2.02,-.5,-1.15),'#ffffff',min(1,k_)))
        k_=pop(t,a+4.55)
        if k_: tag('의식적 반응',(-2.55,-2.4,-3.20),116,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/6),-17.2,.6),(0,0,.05),52,.7)
    elif t<s0(4)-.3:                                     # 무조건반사 : 척수가 바로 명령
        a=s0(3); w=t-a+.3; n8_dark(t); N8ARM[:]=[0,0]; v_=n8_v(3.9); tm=a+.75+sum(n8_len(n8_ways()[q]) for q in(0,3))/v_; ft=n8_arm()[6]; N8ARM[:]=[ease(t,tm-.06,tm+.26),0]; i,u=n8_run(t,a+.75,(0,3),v_,r=.32); hit=ease(t,a+2.15,a+2.3)*(1-ease(t,a+3.3,a+3.7)); n8_hot(ft,t); n8_body(t,brain=0,cord=max(.1,hit),hs=.8*(i==0),hm=.8*(i==1))
        k_=pop(t,a+2.15)
        if k_: tag('척수',(-.35,-2.0,-1.45),100,'#ffd60a',min(1,k_),max(.05,k_)); LEAD.append(((.55,-2.0,-1.38),(2.02,-.5,-1.15),'#ffd60a',min(1,k_)))
        k_=pop(t,a+2.35); al=1-ease(t,a+4.9,a+5.05)
        if k_ and al>0: tag('바로 명령!',(-2.55,-2.4,-3.20),108,'#ffffff',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+5.05)
        if k_: tag('무조건반사',(-2.55,-2.4,-3.20),124,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/6),-17.2,.6),(0,0,.05),52,.7)
    elif t<s0(5)-.3:                                     # 같은 빠르기로 달려도 길이 짧으면 먼저
        a=s0(4); w=t-a+.3; N8ARM[:]=[0,0]; n8_dark(t); s_=.55; T0=a+.25; O1,O2=(-2.95,.35),(2.05,.35); v_=n8_v(5.4); A1=n8_run(t,T0,(0,1,2,3),v_,O1,s_,.25); A2=n8_run(t,T0,(0,3),v_,O2,s_,.25)
        n8_body(t,O1,s_,.6*(A1[0] in(1,2)),.4,.5,.5); 
        n8_body(t,O2,s_,0,.4,.5,.5); n=T0+sum(n8_len(n8_ways()[q]) for q in(0,3))/v_; tag('의식적 반응',(-1.95,-2.4,3.55),72,'#ffffff',ease(w,.1,.35)); tag('무조건반사',(2.95,-2.4,3.55),72,'#ffffff',ease(w,.1,.35)); k_=pop(t,n)
        if k_: tag('먼저!',(1.75,-2.8,-2.35),112,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/4.4),-17.2,.6),(0,0,.05),52,.9)
    elif t<s0(6)-.3:                                     # 대뇌에도 전달된다
        a=s0(5); w=t-a+.3; N8ARM[:]=[0,0]; ft=n8_arm()[6]; N8ARM[:]=[1,0]; n8_dark(t); i,u=n8_run(t,a-.1,(1,),n8_v(1.75,'U'),r=.34); g=ease(t,a+1.15,a+1.45)*(.75+.25*math.sin(t*9)); n8_hot(ft,t); n8_body(t,brain=g,cord=.6*(1-ease(t,a+1.1,a+1.4)),hs=.5)
        k_=pop(t,a+.45)
        if k_: tag('대뇌에도 전달',(-2.65,-2.4,3.45),88,'#ffffff',min(1,k_)*(1-ease(t,a+1.6,a+1.75)),max(.05,k_))
        k_=pop(t,a+1.80)
        if k_: tag('앗, 뜨거워!',(-2.65,-2.4,3.45),104,'#ff8a5c',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(w/3.4),-17.2,.6),(0,0,.05),52,.7)
    else:                                                # 예고 : 키가 자라는 몸
        u=t-s0(6)+.3; n8_dark(t); zf=-2.85; box((40,8,.3),(0,2,zf-.15),T_('n8f','#10162a','#1c2742',2,.25,.45,.2,.05),.02); g=ease(u,.35,3.1); H_=lerp(4.0,6.5,g); k=('n8g',)
        if k not in _s: _s[k]=hu_pose({'upperarm01.R':(-.17,0,-1),'lowerarm01.R':(-.05,-.15,-1),'upperarm01.L':(.17,0,-1),'lowerarm01.L':(.05,-.15,-1),'upperleg01.R':(-.07,0,-1),'upperleg01.L':(.07,0,-1)},{'R':((0,-.12,-1),(-1,-.35,0)),'L':((0,-.12,-1),(1,-.35,0))},{'R':((.3,.34,.38,.42),.25),'L':((.3,.34,.38,.42),.25)})[0]
        hu_mesh(_s[k],rimm((.25,.60,1.0),.80),(.35,0,zf),H_); x=3.35; box((.34,.16,6.9),(x,.2,zf+3.45),M('#e8b04a',.5),.03)
        for i in range(24): box((.20 if i%4 else .34,.04,.035),(x-.02,.09,zf+.28*i+.14),M('#2a1c08',.6),.005)
        zt=zf+H_; cyl((-.9,-.2,zt),(x,-.2,zt),.04,M((1,.80,.08),.4,0,2)); R_=.52; X=roll(-6.2,-2.75,u,.05,1.4,R_); jball((X[0],-1.3,zf+R_),R_,X[1],0); arrow((-1.75,-.3,-1.1),(-1.75,-.3,-1.1+2.5*max(.05,g)),M((.45,1,.35),.4,0,.9),.13)
        k_=pop(u,3.05)
        if k_: tag('무엇이 조절할까?',(0,-2.4,-2.10) if 0 else (0,-2.4,4.55),104,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/4.6),-17.2,.6),(0,0,.05),52,.8)
SC['reflex8']=dict(f=reflex8)
