# ================= 식물 1 광합성 : 아침 햇살 드는 들판의 버드나무 → 잎의 구멍 → 엽록체 속 =================
_p1={}
OC=(.80,.030,.018); HC=(.92,.95,1.0); CC=(.045,.050,.060)          # 산소 빨강, 수소 하양, 탄소 검정 (모형 색)
def p1_sky(k=1.0):
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.62,.70,.86,1); bg.inputs[1].default_value=.50*k
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[2],-3,26,0,1),((0,(1.0,.80,.50)),(.20,(.92,.74,.60)),(.48,(.36,.60,.82)),(1,(.07,.26,.58)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.74*k; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-70,60,-20),(70,60,-20),(70,60,60),(-70,60,60)],emi(('p1sky',k),f))
def p1_field(zf=-3.3,t=0,k=1.0,n=150000):              # 들판 : 풀잎, 언덕, 먼 숲, 울타리
    p1_sky(k); box((90,60,.3),(0,14,zf-.15),T_('soil1','#1f3d12','#4d7a22',.9,.8,.98,0,.3,8),0); g=grass(-11,11,-14.5,18,zf,n,3); g.data.materials.clear(); g.data.materials.append(T_('gr1','#2f6a14','#8fbf3a',.55,.5,.7,0,0,4))
    for y,h,c1,c2,ph in((44,5.2,'#6f9a86','#9dbf9a',0),(34,3.7,'#4b7d45','#83ab55',1.7),(26,2.1,'#2f6a2a','#76a83c',3.1)): grid(-60,60,[y,y+7,y+14],90,lambda X,Y,h=h,ph=ph,y=y:zf-1.5+h*(.55+.45*np.sin(X*.13+ph)*np.cos(X*.05+ph*2))*np.where(Y<y+1,0,1)**1*1.0+np.where(Y<y+1,-3,1.0),T_('hl%d'%y,c1,c2,.25,.8,.95,0,.2))
    rg=random.Random(5); lf=[mat('fo%d'%i,c,.7) for i,c in enumerate(((.035,.17,.030),(.075,.27,.040),(.13,.34,.05)))]
    for i in range(26): x=rg.uniform(-17,17); y=rg.uniform(19,24); r=rg.uniform(.9,1.7); [ball((x+rg.uniform(-.7,.7)*r,y,zf+.5+r*rg.uniform(.4,1.5)),r*rg.uniform(.55,.85),lf[rg.randrange(3)]) for _ in range(4)]
    wd_=T_('fn1','#a8875e','#e5cfa5',2,.6,.85,0,.25,stretch=(.4,3,1))
    for i in range(15): x=-12.6+i*1.8; box((.20,.16,1.5),(x,11,zf+.72),wd_,.04)
    for z in(.55,1.10): box((27,.10,.17),(0,10.88,zf+z),wd_,.03)
    fl=[M(c,.5,0,.15) for c in((1,1,.96),(1,.78,.10),(1,.45,.55))]
    for i in range(70): x,y=rg.uniform(-6,6),rg.uniform(-6,9); (None if math.hypot(x,y)<1.9 else ball((x,y,zf+.24),.055,fl[i%3],(1,1,.6)))
    L=bpy.data.lights.new('sun1','SUN'); L.energy=3.5*k; L.angle=.04; L.color=(1,.83,.60); ob('sun1',L,(0,0,10)).rotation_euler=(Vector((-.75,.55,-.85))).to_track_quat('-Z','Y').to_euler(); area((-6,-8,5),5,260*k,(.80,.90,1),(0,0,-.5))
def leaves(P,D,S_,m,seed=1):                          # 버들잎 수천 장을 한 덩어리로 : 자리 P, 뻗는 쪽 D, 길이 S_
    n=len(P); rg=np.random.default_rng(seed); P=np.array(P); D=np.array(D); D/=np.linalg.norm(D,axis=1)[:,None]; U=rg.normal(0,1,(n,3)); W=np.cross(D,U); W/=np.linalg.norm(W,axis=1)[:,None]; S_=np.array(S_)[:,None]; N=np.cross(D,W)
    V=np.empty((n*6,3)); V[0::6]=P; V[1::6]=P+D*S_*.33+W*S_*.15+N*S_*.05; V[2::6]=P+D*S_*.33-W*S_*.15+N*S_*.05; V[3::6]=P+D*S_*.70+W*S_*.11; V[4::6]=P+D*S_*.70-W*S_*.11; V[5::6]=P+D*S_-N*S_*.10; b=np.arange(n)*6
    F=np.concatenate([np.c_[b,b+1,b+2,b+2],np.c_[b+1,b+3,b+4,b+2],np.c_[b+3,b+5,b+4,b+4]]); me=bpy.data.meshes.new('lv'); me.from_pydata(V.tolist(),[],[f[:3] if f[3]==f[2] else f for f in F.tolist()]); return ob('lv',me,m=m)
def willow(x,y,z,g,t=0,H=5.3,seed=4,dens=1.0):        # 버드나무 : g=0 어린 묘목 → 1 다 자란 나무
    bark=T_('brk','#4a3420','#8b6a44',4,.75,.95,0,.55,9,stretch=(2.5,2.5,.6)); q=lerp(.24,1,g); h=H*q; rg=random.Random(seed); P=[];D=[];Z=[]
    tw=[(x+.13*q*math.sin(v*4.1)*(1+v),y,z+h*.62*v) for v in np.linspace(0,1,14)]; r0=lerp(.05,.34,g**1.2)
    for a,b,i in zip(tw,tw[1:],range(13)): curve([a,b],r0*(1-.045*i),bark)
    [curve([(x+.18*r0*3*math.cos(a),y+.18*r0*3*math.sin(a),z+.35*r0*3),(x+r0*2.0*math.cos(a),y+r0*2.0*math.sin(a),z-.02)],r0*.42,bark) for a in np.linspace(0,6.28,7)[:-1]] if g>.3 else None
    top=Vector(tw[-1]); nb=int(lerp(5,26,g))
    for i in range(nb):
        a=i*2.39996+.4; e=lerp(1.45,.15,(i/nb)**.8)+rg.uniform(-.1,.1); L_=h*rg.uniform(.30,.40); st=Vector(tw[rg.randrange(9,14)]) if i>4 else top; dr=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e)*.8,math.sin(e))); sw=.05*math.sin(t*1.4+i)
        B=[st+dr*L_*v+Vector((sw*v*v,0,-.18*L_*v*v)) for v in np.linspace(0,1,8)]; o=curve([tuple(p) for p in B],r0*.34,bark); [setattr(p,'radius',1-.93*j/7) for j,p in enumerate(o.data.splines[0].points)]
        for j in range(int(lerp(4,12,g)*dens)):                                       # 늘어지는 가는 가지와 잎
            v=rg.uniform(.25,1); p=st+dr*L_*v+Vector((0,0,-.18*L_*v*v)); w=Vector((rg.uniform(-1,1),rg.uniform(-1,1),0))*.30*h/H; dl=h*rg.uniform(.12,.42); C=[p+w*u+Vector((.07*math.sin(t*1.6+i+j+u*2)*u,0,.10*dl*math.sin(math.pi*u)-dl*u*u)) for u in np.linspace(0,1,9)]; curve([tuple(c) for c in C],.010*q+.003,bark)
            m_=int(26*dens)
            for k in range(m_): u=(k+rg.random())/m_; f=u*8; i0=min(7,int(f)); c=C[i0].lerp(C[i0+1],f-i0); P.append(tuple(c)); D.append((rg.uniform(-.7,.7),rg.uniform(-.7,.7),rg.uniform(-1.1,.05))); Z.append(rg.uniform(.16,.30)*lerp(.8,1,g))
    leaves(P,D,Z,T_('wl1','#4f8f1c','#b9dd4e',1.6,.42,.62,0,0,4),seed)
def barrel(x,y,z,r=1.22,h=1.25):                      # 나무통 화분과 흙
    wd_=T_('br1','#7a4a22','#c08a4c',2.2,.45,.7,0,.35,8,stretch=(3,3,.35)); n=22
    for i in range(n): a=i*2*math.pi/n; o=box((r*2*math.pi/n*.97,.12,h),(x+r*math.sin(a),y-r*math.cos(a),z+h/2),wd_,.025); o.rotation_euler=(0,0,a)
    for zz in(.20,.80): curve([(x+(r+.075)*math.cos(a),y+(r+.075)*math.sin(a),z+h*zz) for a in np.linspace(0,6.2832,70)[:-1]],.045,M('#5d646c',.32,.9),True)
    ob('so',lathe([(.0001,.10),(r*.5,.06),(r*.93,0),(r*.93,-.4)],T_('dirt','#2a180c','#5e3c20',7,.9,1,0,.8,9),40),(x,y,z+h-.12))
def jcarb(p,r,u=1,spin=0):                             # PARKTICLE 의 역할 : 탄소. 다른 탄소와 같은 검은색에 가는 주황 줄과 p⃗ 만 남는다 (u 0 공 → 1 탄소)
    k=round(sm(u)*12)/12
    if k<=0: return jball(p,r*1.15,spin,0)
    c=tuple(lerp(a,b,k) for a,b in zip((.95,.155,.012),CC)); g=lerp(.30,0,k); r=r*lerp(1.15,1,k); e=bpy.data.objects.new('jk',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=(0,spin*(1-k),0); ob('jk',sph(r,mat('jk%.2f'%k,c,.22,0,(1,.13,.01),g)),parent=e)
    q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.004*math.cos(a),r*1.004*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.036,M((1,.34,.05),.4,0,3.4),True,q); engrave(e,r*1.10,onball(r),.8); return e
def mol(p,kind,s=1,rot=0,jack=False,tl=0):            # 입자 모형 : 이산화 탄소, 물, 산소
    R=lambda a,b:(p[0]+s*(a*math.cos(rot)-b*math.sin(rot)),p[1],p[2]+s*(a*math.sin(rot)+b*math.cos(rot))); O=mat('mO',OC,.22,0,OC,.35); H=mat('mH',HC,.25,0,HC,.25); C=mat('mC',CC,.22)
    if kind=='co2': [ball(R(a,0),.17*s,O) for a in(-.30,.30)]; (jcarb(R(0,0),.20*s,1 if jack is True else jack,0) if jack else ball(R(0,0),.20*s,C))
    elif kind=='h2o': ball(R(0,0),.19*s,O); [ball(R(a,-.15),.115*s,H) for a in(-.18,.18)]
    elif kind=='o2': [ball(R(a,0),.18*s,O) for a in(-.145,.145)]
def glucose(p,s=1,rot=0,jack=True,al=1):              # 포도당 : 탄소 5 + 산소 1 고리에 탄소 하나가 달림 (p⃗ 가 새겨진 탄소가 PARKTICLE)
    O=mat('mO',OC,.22,0,OC,.35); C=mat('mC',CC,.22); H=mat('mH',HC,.25,0,HC,.25); bd=M('#c9d2da',.3,0,.1); Q=[]
    for i in range(6): a=rot+math.pi/6+i*math.pi/3; Q.append((p[0]+.62*s*math.cos(a),p[1]+.10*s*(-1)**i,p[2]+.62*s*math.sin(a)))
    a=rot+math.pi/6+math.pi/3; six=(p[0]+1.20*s*math.cos(a),p[1],p[2]+1.20*s*math.sin(a))
    for i in range(6): curve([Q[i],Q[(i+1)%6]],.055*s,bd)
    curve([Q[1],six],.055*s,bd)
    for i,q in enumerate(Q):
        if i==0: ball(q,.21*s,O)
        elif i==4 and jack: jcarb((q[0],q[1]-.02,q[2]),.22*s)
        else: ball(q,.22*s,C)
        if i in(2,3,4,5): b=rot+math.pi/6+i*math.pi/3; e=(p[0]+1.08*s*math.cos(b),q[1],p[2]+1.08*s*math.sin(b)); curve([q,e],.045*s,bd); ball(e,.16*s,O); ball((e[0]+.17*s*math.cos(b+.5),e[1]-.03,e[2]+.17*s*math.sin(b+.5)),.095*s,H)
    ball(six,.22*s,C); e=(six[0]+.42*s*math.cos(a-.9),six[1],six[2]+.42*s*math.sin(a-.9)); curve([six,e],.045*s,bd); ball(e,.16*s,O)
def leafskin(open_=1.0,t=0):                          # 잎 뒷면 : 퍼즐처럼 맞물린 세포와 공변세포, 기공
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.30,.46,.30,1); bg.inputs[1].default_value=.45
    if 'skin' not in _m:
        m,nn,b,A,L=nodes('skin'); g=A('ShaderNodeNewGeometry'); ns=A('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.5; L(g.outputs['Position'],ns.inputs['Vector']); mv=A('ShaderNodeVectorMath'); mv.operation='MULTIPLY_ADD'; mv.inputs[1].default_value=(.75,0,.75); L(ns.outputs['Color'],mv.inputs[0]); L(g.outputs['Position'],mv.inputs[2]); v=A('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=.62; L(mv.outputs[0],v.inputs['Vector'])
        r=ramp(A,L,v.outputs['Distance'],((0,(.27,.56,.14)),(.022,(.22,.50,.11)),(.055,(.100,.34,.055)),(.6,(.14,.44,.080)))); L(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.38; bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.35; r2=ramp(A,L,v.outputs['Distance'],((0,(0,0,0)),(.22,(1,1,1)))); L(r2.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); _m['skin']=m
    gc=T_('gd1','#4f9a22','#a5d84c',2.2,.30,.5,0,.15); dk=mat('hole',(.004,.012,.004),.9); chl=mat('gch',(.05,.36,.03),.35,0,(.10,.60,.04),.18)
    for i,(cx,cz,s) in enumerate(((0,-.55,1.55),(-3.3,2.5,.85),(3.2,3.2,.80),(3.3,-3.4,.85),(-3.1,-3.9,.80))):
        o_=open_*(1 if i==0 else .8); ball((cx,.62,cz),1,dk,(.62*s*o_+.04,.10,1.02*s))
        for sg in(-1,1):
            Pn=[(cx+sg*s*((.22+.40*o_)*math.cos(q)+.16),.36,cz+s*1.22*math.sin(q)) for q in np.linspace(-1.38,1.38,22)]
            o=curve(Pn,s*.40,gc)
            for j,p in enumerate(o.data.splines[0].points): p.radius=.62+.38*math.cos((j-10.5)/8.2)
            [ball(Pn[j],s*.40*(.62+.38*math.cos((j-10.5)/8.2)),gc) for j in(0,-1)]
            for j in(3,7,11,15,18): a=Pn[j]; ball((a[0]+sg*.03,a[1]-.29*s,a[2]),.095*s,chl,(1,.6,1))
    if 'plate' not in _p1:                              # 구멍 난 겉면
        _p1['plate']=1
    n=230; X=np.linspace(-14,14,n); Zz=np.linspace(-14,14,n); XX,ZZ=np.meshgrid(X,Zz); Y=np.full_like(XX,.55)+.05*np.sin(XX*1.3)*np.cos(ZZ*1.1); vs=np.c_[XX.ravel(),Y.ravel(),ZZ.ravel()]; ok=np.ones(n*n,bool)
    for cx,cz,s in((0,-.55,1.55),(-3.3,2.5,.85),(3.2,3.2,.80),(3.3,-3.4,.85),(-3.1,-3.9,.80)): ok&=((vs[:,0]-cx)/(.80*s))**2+((vs[:,2]-cz)/(1.25*s))**2>1
    i=np.arange((n-1)*n).reshape(n-1,n)[:,:-1].ravel(); F=np.c_[i,i+1,i+n+1,i+n]; F=F[ok[F].all(1)]; me=bpy.data.meshes.new('sk'); me.from_pydata(vs.tolist(),[],F.tolist()); me.shade_smooth(); ob('sk',me,m=_m['skin']); box((40,.1,40),(0,1.5,0),dk,0)
    area((-5,-7,6),4,620,(1,.95,.82),(0,0,0)); area((5,-6,-4),4,130,(.70,1,.75),(0,0,0))
def chloro(t,lit,pulse=0):                            # 잎 세포 속 엽록체 : 겉막과 동전처럼 쌓인 초록 원반
    micro(t,(.10,.32,.05),(.42,.90,.25),0); wl=T_('wal0','#4f7a1e','#a9d14a',5,.45,.7,0,.5,9,fine=4)      # 여기는 잎 세포 하나의 안쪽 : 세포벽과 여러 엽록체
    for d_,r_,m_ in((0,.52,wl),(.75,.09,M((.75,1,.40),.4,0,1.0))): curve([(a_,6.0,b_) for a_,b_ in rrect(0,-1.2,11.9-2*d_,17.2-2*d_,2.6)],r_,m_,True)
    dm=mat('thyb',(.02,.20,.012),.4,0,(.20,1,.05),.05+.10*round(lit,1)) if lit in(0,1) else mat('thyb%.1f'%lit,(.02,.20,.012),.4,0,(.20,1,.05),.05+.10*round(lit,1))
    for i,(x,z,y,a,k) in enumerate(((-3.7,4.5,5.4,.35,.62),(3.6,4.9,5.8,-.30,.60),(-4.1,.9,6.4,1.35,.55),(4.3,.9,6.2,1.75,.55),(-3.2,-4.1,5.6,-.25,.60),(3.7,-3.6,5.4,.30,.62))):
        x+=.10*math.sin(t*.4+i*2); z+=.10*math.cos(t*.35+i); e=bpy.data.objects.new('bc',None); S.collection.objects.link(e); e.location=(x,y,z); e.rotation_euler=(0,a,0); e.scale=(k,k,k); o=ob('bc',sph(1,gelm((.45,1,.25),.05,.70)),parent=e); o.scale=(2.7,1.2,1.65); o.visible_shadow=False
        for u_,v_ in((-1.55,0),(-.55,.55),(-.45,-.55),(.60,.5),(.55,-.6),(1.55,0)):
            for j in range(3): ob('bt',lathe([(.0001,-.06),(.34,-.06),(.40,0),(.34,.06),(.0001,.06)],dm,24),(u_,-.9,v_+(j-1)*.17),parent=e)
    ob('ch',sph(1,gelm((.45,1,.25),.03,.85),),(0,.35,-.35)).scale=(3.15,1.35,2.35)
    c=(.025,.26,.015); m=mat('thy%.1f'%lit,c,.32,0,(.20,1,.05),.05+.38*lit)
    for i,(x,z,k) in enumerate(((-2.0,.35,4),(-1.15,1.10,4),(1.15,1.15,4),(2.05,.30,4),(1.55,-1.25,4),(-1.55,-1.30,4),(0,1.45,3))):
        for j in range(k): b=.03*math.sin(t*2+i+j); ob('th',lathe([(.0001,-.06),(.34,-.06),(.40,0),(.34,.06),(.0001,.06)],m,28),(x+b*.4,-.55,z*.92-.30+(j-k/2)*.165+b*.4))
def sunray(t,a):
    if a<=0: return
    def f_(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(1,.84,.36,1); g=A('ShaderNodeNewGeometry'); sp=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sp.inputs[0]); L(_mapr(A,L,sp.outputs[2],-1.5,5.5,0,.034*a),e.inputs[1]); ad=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); return ad.outputs[0]
    m=emi(('sr%.2f'%a,),f_)
    for i in range(4):
        for j in range(7): x=-4.6+i*1.55; C_=lambda z:x+.4+.36*(6.5-z); W_=lambda z:(.36+.025*(6.5-z))*(1-.13*j); y_=-1.35-i*.02-j*.002; quad([(C_(13)-W_(13),y_,13),(C_(13)+W_(13),y_,13),(C_(-13)+W_(-13),y_,-13),(C_(-13)-W_(-13),y_,-13)],m)
def drift(a,b,u,w=.0): u=sm(u); return (lerp(a[0],b[0],u)+w*math.sin(u*7),lerp(a[1],b[1],u),lerp(a[2],b[2],u)+w*math.cos(u*5))
def pl1(t):
    zf=-3.3
    if t<s0(2)-.2:                                    # 5년 : 묘목이 큰 나무로. 흙은 그대로
        T1=.80; p0=(1.95,-2.2,zf+.46); g=sm((t-T1)/(2.75-T1)); p1_field(zf,t); barrel(0,0,zf); willow(0,0,zf+1.12,g,t)
        q=opening(t,(-2.35,-6,2.05),.0128,p0,T1,.46)
        if q: jball(q[0],q[1],q[2],0)
        else: u=t-T1; jball((p0[0],p0[1],p0[2]+abs(math.sin(u*7))*math.exp(-3.5*u)*.45),.46,.5*(1-math.exp(-2*u)),0)
        if T1<t<s0(1)-.05: n=1+min(4,int((t-T1)/(2.75-T1)*5)); tag('%d년'%n,(-2.75,-1.5,-.55),110,'#ffd60a',ease(t,T1,T1+.15))
        k_=pop(t,s0(1)+.15)
        if k_: tag('나무',(-2.93,-1.4,.60),64,'#ffffff',min(1,k_),max(.05,k_)); tag('2.2 → 76.7 kg',(-2.93,-1.4,.02),48,'#b9f06a',min(1,k_),max(.05,k_))
        k_=pop(t,s0(1)+1.75)
        if k_: tag('흙',(-2.93,-1.4,-1.05),64,'#ffffff',min(1,k_),max(.05,k_)); tag('90.7 → 90.6 kg',(-2.93,-1.4,-1.62),48,'#ffb35c',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.4+.8*u,-17.5+.5*u,.55),(0,0,-.35),52,.5)
    elif t<s0(3)-.2:                                  # 잎 뒷면의 구멍으로 이산화 탄소가 쏙
        a=s0(2); u=t-a+.2; op=.25+.75*ease(u,.3,1.3); leafskin(op,t); rg=random.Random(3); T2=s1(2)-.45
        for i in range(9):
            st=(rg.uniform(-3.4,3.4),rg.uniform(-2.6,-1.4),rg.uniform(-2.6,3.6)); w=(u*rg.uniform(.35,.5)+rg.random())%1.25; inn=i%3==0
            if inn and w>.45: v=(w-.45)/.7; p=drift(st,(.02,1.0,-.55+rg.uniform(-.5,.5)),v); s=.95*(1-.35*sm(v)); (mol(p,'co2',s,t*.8+i) if v<.93 else None)
            else: mol((st[0]+.25*math.sin(t*.7+i),st[1],st[2]+.22*math.cos(t*.6+i*2)),'co2',.95*min(1,w*6,(1.25-w)*6) if inn else .95,t*.35+i)
        v=min(1,max(0,(t-(T2-.9))/1.1)); p=drift((-1.9+.10*math.sin(t*1.5),-3.0,1.55),(0,.95,-.55),v,.0); s=lerp(1.75,1.0,sm(v)); cu=ease(u,.45,1.05); ro=.35*math.sin(t*.9)*(1-v)+v*1.2; ox_=ease(u,.95,1.35)
        if ox_<1: jcarb(p,.20*s*lerp(1.5,1,cu),cu); [ball((p[0]+q_*s*lerp(1.5,.30,ox_)*math.cos(ro),p[1],p[2]+q_*s*lerp(1.5,.30,ox_)*math.sin(ro)),.17*s*max(.03,ox_),mat('mO',OC,.22,0,OC,.35)) for q_ in(-1,1)] if ox_>0 else None
        else: mol(p,'co2',s,ro,True)
        al=ease(u,1.25,1.5)*(1-ease(t,T2-.75,T2-.5)); 
        if al>0: tag('이산화 탄소',(-1.75,-3.0,2.55),84,'#ffffff',al)
        k_=pop(u,1.9); 
        if k_: tag('잎의 구멍 (기공)',(1.35,-1.2,-3.15),76,'#ffd60a',min(1,k_),max(.05,k_))
        z=ease(t,T2-.5,s0(3)-.2); cam((.25*math.sin(t*.6),-17+3.8*z,.5-.6*z),(0,0,-.05-.45*z),53,.5)
    elif t<s0(6)-.3:                                  # 엽록체 속 : 물이 오고, 빛을 받아 포도당과 산소
        a=s0(3); b=s0(4); lit=ease(t,b+.05,b+.7); R0=b+1.75; R1=b+2.45; chloro(t,lit); sunray(t,lit); c0=(0,-1.45,-.45)
        tb=[(-4.9,-.2,-6),(-3.9,-.2,-3.6),(-3.0,-.4,-2.3),(-2.1,-.7,-1.5)]; W=_p1.setdefault('w',Way(tb)); curve([W(q) for q in np.linspace(0,1,30)],.40,clear((.88,.95,1),.42,.06,(.30,.65,1))); fl=max(0,1-abs(t-R1)/.35)
        for i in range(6):                                                                # 물 6, 이산화 탄소 6
            an=i*math.pi/3+t*.5; h=(c0[0]-1.25+.42*math.cos(an)*1.5,c0[1],c0[2]-.25+.75*math.sin(an)); u=min(1,max(0,(t-a-.05-i*.16)/1.35)); g=sm((t-R0)/(R1-R0)); p=W(u*1.0) if u<1 else None; q=drift(W(1),h,(t-a-1.4-i*.16)/.6) if u>=1 else p; q=(lerp(q[0],c0[0],g),lerp(q[1],c0[1],g),lerp(q[2],c0[2],g))
            if t<R1: mol(q,'h2o',.98*(1-.55*g),t*.8+i)
            an=i*math.pi/3-t*.45; st=(4.6+.2*i,-1.4,2.6-.55*i); h=(c0[0]+1.35+.62*math.cos(an),c0[1],c0[2]+.20+.92*math.sin(an)); q=drift(st,h,(t-a+.55-i*.13)/1.5); q=(lerp(q[0],c0[0],g),lerp(q[1],c0[1],g),lerp(q[2],c0[2],g))
            if t<R1: mol((q[0],q[1]-(.30 if i==0 else 0),q[2]),'co2',(1.12 if i==0 else .86)*(1-.55*g),t*.5+i,i==0)
        if fl>0: ball((0,-1.5,-.45),.35+1.0*(1-fl),emi(('fl%.1f'%fl,),lambda A,L:(lambda e:(e.inputs[0].__setattr__('default_value',(1,.86,.35,1)),e.inputs[1].__setattr__('default_value',5*fl),(lambda mx:(mx.inputs[0].__setattr__('default_value',.65*fl),L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]),L(e.outputs[0],mx.inputs[2]),mx.outputs[0])[-1])(A('ShaderNodeMixShader')))[-1])(A('ShaderNodeEmission'))))
        if t>=R1-.05:
            v=pop(t,R1-.05,.35); glucose((-.05,-1.75,-.62),1.16*max(.05,v),.10*math.sin(t*.9)); 
            for i in range(6): w=max(0,(t-R1-.10*i)/2.4); q=drift((.4,-1.5,.2),(2.3+.38*i,-1.7,3.3+.62*(i%3)),w,.12); (mol(q,'o2',.92*min(1,w*8),t*.9+i) if 0<w<1 else None)
        k_=pop(t,a+.75); al=1-ease(t,R0-.2,R0)
        if k_ and al>0: tag('물',(-3.0,-1.5,-.95),92,'#8fd0ff',min(1,k_)*al,max(.05,k_)); tag('이산화 탄소',(2.15,-1.6,1.42),64,'#ffffff',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+.25); al=1-ease(t,R1-.25,R1-.05)
        if k_ and al>0: tag('엽록체',(0,-2,-2.62),100,'#b9f06a',min(1,k_)*al,max(.05,k_))
        k_=pop(t,a+.05); al=1-ease(t,b+.05,b+.25)
        if k_ and al>0: tag('잎 세포',(0,-1.6,3.30),92,'#ffffff',min(1,k_)*al,max(.05,k_))
        k_=pop(t,b+.35); al=1-ease(t,R1-.1,R1+.1)
        if k_ and al>0: tag('빛',(-2.1,-1.6,3.55),100,'#ffd60a',min(1,k_)*al,max(.05,k_))
        k_=pop(t,R1+.05); al=1-ease(t,s0(5)-.15,s0(5)+.05)
        if k_: tag('포도당',(0,-2,-2.45),92,'#ffd60a',min(1,k_),max(.05,k_))
        k_=pop(t,b+3.75)
        if k_ and al>0: tag('산소',(3.35,-1.8,.72),92,'#ff9a8a',min(1,k_)*al,max(.05,k_))
        k_=pop(t,s0(5)+.1)
        if k_: tag('광합성',(0,-1.9,3.35),150,'#ffd60a',min(1,k_),max(.05,k_))
        cam((.3*math.sin(t*.45),-17.2+.5*sm((t-a)/6),.55),(0,0,-.05),53,.5)
    elif t<s0(7)-.3:                                  # 공기와 물이 나무의 몸이 된다 : 줄기 속에서 빛나는 공
        a=s0(6); u=t-a+.3; p1_field(zf,t); barrel(0,0,zf); willow(0,0,zf+1.12,1,t)
        for i in range(12): v=(u*.42+i/12)%1; s_=-1 if i%2 else 1; st=(s_*(3.6+.3*(i%3)),-1.9,2.6-.45*i%3.6-.2); q=drift(st,(s_*.5,-1.5,.9+.12*i),v,.10); mol(q,'co2',.66*min(1,v*7,(1-v)*7)+.001,t+i)
        for i in range(7): v=(u*.5+i/7)%1; ball((.16*math.sin(i*2+v*5),-.55,zf+1.1+2.7*v),.085,M((.35,.72,1),.15,0,1.2),(1,.7,1.3))
        jcarb((.02,-.62,zf+2.35+.05*math.sin(t*3)),.35,1-ease(t,a+1.55,a+2.15),.15*math.sin(t*1.4)); L=bpy.data.lights.new('jl','POINT'); L.energy=8+18*ease(t,a+1.55,a+2.15); L.color=(1,.45,.12); ob('jl',L,(0,-1.6,zf+2.35))
        k_=pop(t,a+1.05)
        if k_: tag('이산화 탄소',(-2.75,-1.6,-.95),68,'#ffffff',min(1,k_),max(.05,k_)); tag('물',(1.95,-1.6,-1.75),92,'#8fd0ff',min(1,k_),max(.05,k_)); LEAD.append(((1.55,-1.5,-1.8),(.35,-.8,-1.55),'#8fd0ff',min(1,k_)))
        w=sm(u/3); cam((.4-.8*w,-17.2+.7*w,.55),(0,0,-.25),52,.5)
    else:                                             # 예고 : 등불이 하나씩 켜진다
        u=t-s0(7)+.3; p1_field(zf,t,.16,90000); barrel(0,0,zf); willow(0,0,zf+1.12,.42,t); n=0
        for i,x in enumerate((-2.0,0,2.0)):
            on=ease(u,.55+.5*i,.70+.5*i); curve([(x,0,9),(x,0,4.05)],.025,M('#22262c',.5,.5)); ob('sh',lathe([(.10,.55),(.18,.45),(.62,0),(.58,0),(.15,.42)],M('#2b5d4a',.35,.5),40),(x,0,3.55)); ball((x,0,3.62),.22,M((1,.86,.52),.3,0,.2+9*on)); 
            if on>0: L=bpy.data.lights.new('lp','SPOT'); L.energy=900*on; L.color=(1,.84,.55); L.spot_size=1.25; L.spot_blend=.6; L.shadow_soft_size=.15; ob('lp',L,(x,-.4,3.45)).rotation_euler=(Vector((-x*.35,.25,-3))).to_track_quat('-Z','Y').to_euler()
        e_=1-math.exp(-1.6*max(0,u-.2)); jball((-5.6+3.65*e_,-2.1,zf+.46),.46,3.65*e_/.46,0); k_=pop(u,1.95)
        if k_: tag('?',(2.45,-1.4,.1),230,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/4),-17.3,.6),(0,0,-.1),52,.5)
SC['plant1']=dict(f=pl1)
