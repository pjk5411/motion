# ================= 물질의 구성 6 닮은 원소 찾기 : 과학 실험 쇼 무대. PARKTICLE 은 나트륨 원자 =================
N6Y='#ffd60a'
def CN6(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def n6_stage(t,zf=-3.3,k=1.0,c=('#5a1f7a','#3b1258')):      # 커튼이 드리운 실험 무대
    nolink((.045,.025,.075)); cu=mat('n6cu',hx(c[0]),.75); xs=np.linspace(-16,16,260); ys=np.linspace(-14,18,4); V=[(x,7+.55*math.sin(x*2.6)+.16*math.sin(x*6.1),z) for z in ys for x in xs]; n=len(xs); me=bpy.data.meshes.new('cu'); me.from_pydata(V,[],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(3) for i in range(n-1)]); me.shade_smooth(); ob('cu',me,m=cu)
    for i in range(13): x=-9+1.5*i; ball((x,5.6,9.0+.0*i),.20,M((1,.80,.42),.4,0,3.5))
    box((44,7,.5),(0,1.4,zf-.25),T_('n6t','#3a3f52','#565d75',1.2,.25,.45,.1,.04),.06); box((44,.3,16),(0,-2.1,zf-8.4),T_('n6u','#1d2030','#2c3046',1.2,.5,.7,0,.05),.05)
    area((-6,-9,8),5,520*k,(1,.93,.84),(0,0,-1)); area((7,-6,6),4,380*k,(.66,.60,1),(0,0,-1)); area((0,2,11),4,520*k,(1,.62,.95),(0,6.5,1)); 
def n6_lump(p,r,rot=0,c='#c9ced6',seed=1,flat=.72):        # 금속 조각
    rg=np.random.default_rng(seed); nn,mm=20,12; V=[];F=[]; ph=rg.uniform(0,6.28,6)
    for j in range(mm+1):
        b=-math.pi/2+math.pi*j/mm
        for i in range(nn):
            a=2*math.pi*i/nn; d=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); q=1/max(abs(d[0]),abs(d[1])*1.0,abs(d[2])*1.15); q=min(q,1.28)*(1+.05*math.sin(3*a+ph[0])+.05*math.sin(2*b*2+ph[1]+a)); V.append(tuple(d*q*r*np.array([1,.9,flat])))
    F=[(j*nn+i,j*nn+(i+1)%nn,(j+1)*nn+(i+1)%nn,(j+1)*nn+i) for j in range(mm) for i in range(nn)]; me=bpy.data.meshes.new('lp'); me.from_pydata(V,[],F); me.shade_smooth(); o=ob('lp',me,p,T_('n6m'+c,c,'#eef1f5',3,.30,.5,.45,.25)); o.rotation_euler=(0,rot,.3); return o
def n6_h2(p,r,a=0):                                        # 수소 분자
    m=M('#f4f7ff',.3,0,.25); d=np.array([math.cos(a),0,math.sin(a)])*r*.62; ball(tuple(np.array(p)-d),r,m); ball(tuple(np.array(p)+d),r,m)
def n6_bub(p,r,a=0,h=1):                                   # 수소 기체가 든 방울
    if r<.03: return
    curve([(p[0]+r*math.cos(b),p[1],p[2]+r*math.sin(b)) for b in np.linspace(0,6.2832,33)[:-1]],.022+.02*r,M((.80,.97,1),.2,0,1.0),True); ball((p[0]-r*.45,p[1]-.02,p[2]+r*.5),r*.13,M((1,1,1),.2,0,1.6))
    if h: n6_h2((p[0],p[1]+.02,p[2]),r*.34,a)
def n6_beaker(x,y,z,r,h,lv,t,c=(.20,.62,.80),wob=0):         # 비커와 물
    gl=M((.80,.95,1),.1,0,.55); cs=M(c,.25,0,.35)
    for zz,rr in((z+.03,r),(z+h,r*1.05)): curve([(x+rr*math.cos(a),y+rr*.55*math.sin(a),zz) for a in np.linspace(0,6.2832,65)[:-1]],.045,gl,True)
    for s_ in(-1,1): curve([(x+s_*r,y,z+.03),(x+s_*r,y,z+h-.15),(x+s_*r*1.05,y,z+h)],.045,gl)
    k=('n6w',c)
    def f(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=.75; mx=A('ShaderNodeMixShader'); mx.inputs[0].default_value=.62; L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    xs=np.linspace(x-r*.97,x+r*.97,30); top=[z+lv+.03*math.sin(a*6+t*6)*(1+wob) for a in xs]; me=bpy.data.meshes.new('wt'); n=len(xs); me.from_pydata([(a,y+.05,z+.05) for a in xs]+[(a,y+.05,b) for a,b in zip(xs,top)],[],[(i,i+1,n+i+1,n+i) for i in range(n-1)]); ob('wt',me,m=emi(k,f)).visible_shadow=False; curve([(a,y-.02,b) for a,b in zip(xs,top)],.03,M((.85,1,1),.3,0,1.0))
def elem6(t):
    zf=-3.3; wy=-.35
    if t<s0(2)-.2:                                        # 퐁당, 펑!
        T1=.72; TD=CN6('물에 퐁당')+.10; TB=CN6('*펑!*')+.02; b=t-TB; n6_stage(t,zf,1.0 if b<0 else 1+.6*math.exp(-b*5)); x0,x1=-3.5,3.5; zs=zf+2.5
        d1_tank(t,x0,x1,zf+.10,zs,dh=(lambda x:0*x) if t<TD+.35 else (lambda x:(.10+.30*math.exp(-max(0,b)*3)*(b>0))*np.sin(x*3-t*13)*np.exp(-np.abs(x)*.35))); em=M('#e7f3f6',.3,0,.5)
        for x in(x0,x1): cyl((x,-2.2,zf),(x,-2.2,zf+4.0),.07,em)
        cyl((x0,-2.2,zf+4.0),(x1,-2.2,zf+4.0),.07,em); cyl((x0,-2.2,zf+.05),(x1,-2.2,zf+.05),.07,em)
        u=max(0,min(1,(t-TD)/.38)); zl=lerp(3.0,zs+.02,u*u); xl=.0; hold=t<TD
        if b<0:
            if t>.12: n6_lump((xl,-1.0,zl),.62*min(1,(t-.12)/.25),.2*u+.05*math.sin(t*7)*(u>=1),seed=3)
            if hold or u<.3: tx=1.4*min(1,u*3.3); [curve([(xl+s_*(.60+tx*.3),-1.0,zl+.05+tx),(xl+s_*.72,-1.0,zl+.9+tx),(xl+s_*.16+1.4,-1.0,zl+3.2+tx),(xl+2.6,-1.0,zl+5.2+tx)],.065,M('#aeb8c4',.25,.85)) for s_ in(-1,1)]
        tp=(xl+.05,-1.75,zl+.02); q=opening(t,(-2.35,-6,2.72),.0128,tp,T1,.30)
        if q: jball(q[0],q[1],q[2],0)
        elif b<0: jball(tp,.30,u*2,0)
        else: f=min(b,1.1); pz=zs+.4+7.2*f-6.6*f*f if b<1.1 else zs+.05; pz=max(pz,zs+.10+.05*math.sin(t*4)); jball((xl+1.7*min(1,b/1.1),-2.0,pz),.34,b*5*max(0,1-b/2),0)
        puff((tp[0],tp[1]-.4,tp[2]),.5,(t-T1)/.5)
        if TD+.38<t<TB+.1:
            for i in range(10): v=((t-TD)*3+i*.31)%1; ball((xl+.9*math.sin(i*2.4),-1.6,zs-.05+.3*v),.07*(1-v),M((.9,1,1),.2,0,.8))
        if 0<=b<2.6:
            e=math.exp(-b*3.2); rg=random.Random(7); plight((xl,-3,zs+1.5),2600*math.exp(-b*9)+120*e,(1,.72,.30))
            if b<.45: r=.5+5.0*b; halo((xl,-2.6,zs+1.0),r*1.5,(1,.72,.25),2.6*(1-b/.45),'n6h'); [curve([(xl+(r*.45)*math.cos(a),-2.3,zs+.9+(r*.45)*math.sin(a)),(xl+(r*(1.0+.35*(i%2)))*math.cos(a),-2.3,zs+.9+(r*(1.0+.35*(i%2)))*math.sin(a))],.09*(1-b/.45)+.005,M((1,.88,.35),.4,0,3)) for i,a in enumerate(np.linspace(0,math.pi*2,17)[:-1])]
            for i in range(46):                           # 튀는 물과 불꽃
                a=rg.uniform(.25,math.pi-.25); v=rg.uniform(3.5,9.5); x=xl+v*math.cos(a)*b*.75; z=zs+v*math.sin(a)*b-6.5*b*b
                if z>zs-.1: ball((x,-1.6+rg.uniform(-.5,.5),z),rg.uniform(.05,.13)*(1-.3*b),M((1,.78,.22),.4,0,2.6) if i%3==0 and b<.9 else M((.62,.92,1),.15,0,.6))
            for i in range(14): a=rg.uniform(0,6.28); r=rg.uniform(.2,1.2); g=min(1,b*2.2); ball((xl+r*math.cos(a)*(.5+g),.2+rg.uniform(-.4,.4),zs+.5+1.5*g+.55*b+r*abs(math.sin(a))),(.28+.42*g)*max(0,1-b/2.4),M('#cfc8da',.95,0,.06))
        k_=pop(t,TB,.22)
        if k_ and b<1.15: tag('펑!',(0,-3.6,zf+5.7),250,N6Y,min(1,k_)*(1-ease(b,.95,1.15)),max(.05,k_)*(1+.10*math.exp(-b*6)))
        if TD+.3<t<TB: tag('나트륨',(0,-2.6,zs+1.35),104,'#ffffff',ease(t,TD+.3,TD+.45)*(1-ease(t,TB-.1,TB)))
        k_=pop(t,s0(1)+.35)
        if k_: tag('금속인데?',(0,-3.6,zf+5.7),140,'#ffffff',min(1,k_),max(.05,k_))
        sk=.10*math.exp(-b*5) if b>0 else 0; cam((-.25+.5*sm(t/4)+sk*math.sin(t*70),-17.0,1.5+sk*math.cos(t*61)),(0,0,0),56)
    elif t<s0(3)-.2:                                      # 나트륨 조각과 수소 기체
        u=t-s0(2)+.2; n6_stage(t,-4.2,.45); TR=CN6('*활발하게'); TH=CN6('*수소 기체*'); z0,zs=-3.15,2.6; d1_tank(t,-5.6,5.6,z0,zs,dh=lambda x:.07*np.sin(x*4-t*11)*np.exp(-np.abs(x)*.3)*(t>TR-.2)); c=np.array([0,-1.4,zs-.55]); g=M('#c9cfd8',.32,.30); bob=.07*math.sin(t*3.2)
        for j,(dx,dz) in enumerate([(a*.86+(.43 if b%2 else 0),b*.74) for b in range(-2,2) for a in(-2,-1,0,1)]+[(2*.86,-.74*2)]):
            p=c+np.array([dx,0,dz*-1-.38+bob])
            if j==9: jball((p[0],p[1]-.35,p[2]),.50,0,0); ps=p
            else: ball(tuple(p+np.array([.02*math.sin(t*9+j),.1,.02*math.cos(t*8+j)])),.46,g)
        kr=ease(t,TR-.25,TR+.3); rg=random.Random(4)
        for i in range(26):
            f=(t-TR+.25)*.62-i*.07
            if f<0: continue
            v=f%1; a=rg.uniform(-2.3,2.3); z=lerp(zs-2.9-rg.uniform(0,.5),zs+.05,min(1,v*1.6)); up=max(0,v-.62)/.38; n6_bub((a+.25*math.sin(v*7+i)+a*.35*up,-2.35-.01*i,z+1.9*up),(.17+.15*rg.random())*min(1,v*6)*(1-.0*up)*(1-ease(v,.92,1)),i+t,i%2==0)
        for nm,T,T_e,x,z,c_,s_ in(('나트륨 조각',s0(2)+.15,TH-.05,0,5.0,'#ffffff',108),('수소 기체',TH+.05,99,0,5.0,N6Y,140)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.8,z),s_,c_,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        k_=pop(t,s0(2)+.5)
        if k_: tag('물',(-4.3,-2.8,-2.2),100,'#bff0ff',min(1,k_),max(.05,k_))
        cam((-.2+.4*sm(u/4),-17.0,1.0),(0,0,.1),56)
    elif t<s0(4)-.2:                                      # 리튬, 나트륨, 칼륨 : 같은 비커, 같은 물, 같은 크기
        u=t-s0(3)+.2; n6_stage(t,zf,1.0); TL=CN6('*리튬*도'); TW=CN6('물과 반응해서/'); TH=TW+.75; XS=(-3.5,0,3.5); L_=((XS[1],s0(3)+.1),(XS[0],TL),(XS[2],TL+.42)); names={XS[0]:'리튬',XS[1]:'나트륨',XS[2]:'칼륨'}; lv=1.75
        for i,(x,T) in enumerate(L_):
            n6_beaker(x,-.4,zf+.02,1.48,2.9,lv,t); d=ease(t,TW-.15,TW+.15); z=lerp(zf+4.35,zf+lv+.08,d*d); wob=.05*math.sin(t*9+i)*(d>=1); n6_lump((x+wob,-.9,z),.42,.1+wob*2,seed=3)
            if x==0: jball((x+wob,-1.45,z),.22,0,0)
            if t>TW+.12:
                rg=random.Random(21)
                for j in range(13):
                    f=(t-TW-.12)*.75-j*.07
                    if f<0: continue
                    v=f%1; a=rg.uniform(-.85,.85); n6_bub((x+a,-1.3-.01*j,zf+lerp(lv-.75,lv+1.9,v)),(.11+.07*rg.random())*min(1,v*6)*(1-ease(v,.88,1)),j,j%2==0)
            k_=pop(t,T+.05)
            if k_: tag(names[x],(x,-2.6,zf+5.45),100,'#ffb27a' if x==0 else '#ffffff',min(1,k_),max(.05,k_))
            k_=pop(t,TH+.14*i)
            if k_: tag('수소',(x,-2.6,zf+.72),92,N6Y,min(1,k_),max(.05,k_))
        k_=pop(t,TH+.5)
        if k_: tag('셋 다 수소가 생긴다!',(0,-2.6,zf+7.6),100,N6Y,min(1,k_),max(.05,k_))
        cam((-.2+.4*sm(u/4),-17.0,1.5),(0,0,0),56)
    elif t<s0(5)-.25:                                     # 주기율표
        u=t-s0(4)+.2; nolink((.030,.040,.085)); area((-5,-9,8),6,520,(1,.96,.92),(0,0,1)); area((6,-7,4),5,260,(.66,.76,1),(0,0,0)); TC=CN6('셋이 *같은'); TS=CN6('같은 세로줄 원소'); z_=ease(t,TC-.45,TC+.25); s=lerp(.575,1.62,z_); ox=lerp(-8.5*.575,-3.15,z_); oz=lerp(2.9,4.35,z_)
        def f(A,L): r=ramp(A,L,zfac(A,L,-14,14),((0,(.008,.012,.040)),(.55,(.020,.040,.12)),(1,(.010,.014,.05)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); return e.outputs[0]
        quad([(-40,9,-30),(40,9,-30),(40,9,30),(-40,9,30)],emi('n6b',f)); hi=ease(t,TC+.25,TC+.7); CL=lambda g:'#d8883a' if g==1 else '#c9a441' if g==2 else '#4c6fb0' if g<13 else '#4f9a80' if g<18 else '#9a63b8'
        for p in range(1,8):
            for g in range(1,19):
                if (p==1 and g not in(1,18)) or (p in(2,3) and 2<g<13): continue
                x=ox+(g-1)*s; z=oz-(p-1)*s*1.06
                if x>7 or z<-7: continue
                me_=(g==1 and p in(2,3,4)); c_='#8a93a5' if (g,p)==(1,1) else CL(g); y=-.45*hi if me_ else .35*z_*(0 if g==1 else 1); dm=M(c_,.45,0,.9 if me_ and hi>.5 else .10) if not(z_>.5 and g>1) else M(c_,.6); box((s*.92,.30,s*.98),(x,y,z),dm,.05*s)
        for nm,p in(('H',1),('Li',2),('Na',3),('K',4)):
            z=oz-(p-1)*s*1.06; tag(nm,(ox,-.9,z+.04),round(66*s),'#dfe6f2' if p==1 else '#ffffff',ease(t,s0(4)-.1,s0(4)+.2))
        if hi>.02:
            zc=oz-2*s*1.06; curve([(a,-.75,b) for a,b in rrect(ox,zc,s*1.08,s*3.26,.16)],.07,M(N6Y,.4,0,1.8),True); jball((ox+s*.95,-1.3,oz-2*s*1.06),.36*hi,0,0)
        for nm,T,p,c_ in(('리튬',TC+.45,2,'#ffffff'),('나트륨',TC+.60,3,'#ffb27a'),('칼륨',TC+.75,4,'#ffffff')):
            k_=pop(t,T)
            if k_: tag(nm,(ox+s*.95+(2.05 if p==3 else 1.45),-2.0,oz-(p-1)*s*1.06),108,c_,min(1,k_),max(.05,k_))
        k_=pop(t,TC+1.05)
        if k_: tag('수소는 예외',(ox+s*.95+1.35,-2.0,oz),76,'#b9c6da',min(1,k_),max(.05,k_))
        for nm,T,T_e,x,z,c_,s_ in(('주기율표',s0(4)+.15,TC-.3,0,4.6,'#ffffff',124),('성질이 비슷!',TS+.75,99,1.95,-2.35,N6Y,132)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.6,z),s_,c_,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.2+.4*sm(u/5),-17.0,.9),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 석유 속에 보관
        u=t-s0(5)+.25; n6_stage(t,zf,1.0,('#1f4f5a','#123540')); TA=CN6('공기와 물이'); TO=CN6('*석유 속*'); rg=random.Random(9)
        for i,(x,nm) in enumerate(((-2.45,'나트륨'),(2.45,'칼륨'))):
            n6_beaker(x,-.5,zf+.02,1.75,3.7,2.9,t*.25,(.95,.62,.16)); cyl((x,-.5,zf+3.72),(x,-.5,zf+4.30),1.55,M('#39424f',.4,.5)); cyl((x,-.5,zf+3.70),(x,-.5,zf+3.84),1.70,M('#39424f',.4,.5))
            for j,(a,b) in enumerate(((-.62,.45),(.60,.42),(.02,1.10))): n6_lump((x+a,-.75,zf+b),.50,.3*j,seed=3+j)
            if i==0: jball((x+.02,-1.45,zf+1.10),.27,0,0)
            k_=pop(t,s0(5)+.15+.2*i)
            if k_: tag(nm,(x,-2.6,zf+5.15),104,'#ffb27a' if i==0 else '#ffffff',min(1,k_),max(.05,k_))
            k_=pop(t,TO+.05+.15*i)
            if k_: tag('석유',(x,-2.6,zf+2.35),104,N6Y,min(1,k_),max(.05,k_))
        if t>TA-.1:                                       # 공기와 물방울은 병 밖에서 튕긴다
            for i in range(14):
                x=(-2.45,2.45)[i%2]; sd=(-1,1)[(i//2)%2]; v=((t-TA)*.9+i*.17)%1; d=abs(v-.5)*2; px=x+sd*(1.98+1.1*d); px=px if abs(px)<5.3 else math.copysign(5.3,px); ball((px,-1.6,zf+.7+(i*.47)%2.9+.25*d),.13,M('#9ccfff',.3,0,.7) if i%3 else M((.25,.75,1),.1,0,.5))
            k_=pop(t,TA+.15)
            if k_: tag('공기와 물이 닿지 않게',(0,-2.6,zf+7.3),96,'#bfe4ff',min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/4),-17.0,1.5),(0,0,0),56)
    else:                                                 # 예고 : 산소 원자
        u=t-s0(6)+.3; nolink((.05,.10,.20)); area((-5,-9,8),6,520,(1,.96,.92),(0,0,1)); area((6,-7,4),5,300,(.66,.80,1),(0,0,0)); TQ=CN6('*하나씩')
        def f(A,L): r=ramp(A,L,zfac(A,L,-14,14),((0,(.02,.09,.22)),(.5,(.05,.22,.42)),(1,(.02,.08,.24)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); return e.outputs[0]
        quad([(-40,9,-30),(40,9,-30),(40,9,30),(-40,9,30)],emi('n6o',f)); rd=M('#e23b3b',.3,0,.12)
        for i,(x,z) in enumerate(((-3.6,3.4),(3.4,3.0),(-3.5,-1.6),(3.7,-1.3),(-1.3,-2.1),(1.2,4.3),(-4.2,.9),(4.3,.9))): a=t*.9+i*1.7; ball((x+.35*math.cos(a),.6*(i%3-1),z+.30*math.sin(a*1.2)),.52,rd)
        jball((0,-1.0,.2+.12*math.sin(t*2)),.85,t*.6,0); k_=pop(t,s0(6)+.2)
        if k_: tag('산소 원자',(0,-2.6,-1.25),96,'#ffb9b0',min(1,k_),max(.05,k_))
        k_=pop(t,TQ+.25)
        if k_: tag('?',(0,-2.6,2.6),240,N6Y,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/3),-17.0,1.0),(0,0,.1),56)
SC['elem6']=dict(f=elem6)
