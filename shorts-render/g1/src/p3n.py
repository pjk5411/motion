# ================= 특성 3 기체의 용해도 : 한여름 바닷가, 똑같은 콜라 두 병 =================
COLA=(.055,.012,.004); FOAM=(.95,.80,.60)
def p3_beach(zf=-3.2,t=0,k=1.0,sun=True):
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.32,.55,.85,1); bg.inputs[1].default_value=.42*k
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[2],-1.2,17,0,1),((0,(.55,.80,.92)),(.22,(.16,.47,.80)),(1,(.015,.12,.42)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.80*k; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,60,-20),(60,60,-20),(60,60,50),(-60,60,50)],emi(('p3sky',k),f))
    sea=T_('sea3','#07587a','#16a3b4',.55,.08,.22,0,.22,8,stretch=(.35,1.6,1)); box((140,44,.2),(0,36,zf-1.35),sea,.0)
    fo=M((.9,.97,1),.6,0,.35)
    for j in range(3): curve([(x,14.6+j*1.5+.35*math.sin(x*.7+j*2+t*.6),zf-1.22) for x in np.linspace(-22,22,80)],.07-.015*j,fo)
    sand=T_('snd3','#b88a55','#e6c692',1.3,.85,.98,0,.30,9,fine=9); box((80,18,.3),(0,6,zf-1.45),sand,.0)
    wood=T_('wd3','#8a552a','#c98a4c',1.1,.38,.62,0,.14,8,stretch=(.22,2.4,1),fine=6)
    for i in range(4): box((26,1.42,.26),(0,-2.35+i*1.48,zf-.13),wood,.04)
    [box((26,.24,1.36),(0,-3.10,zf-.70-1.38*i),wood,.03) for i in range(8)]; box((26,.1,14),(0,-2.92,zf-7.2),M('#5a3217',.7),.0)
    for x,y,h,l in((-6.6,11,10.5,1.3),(7.4,13,12.0,-1.5)):                          # 야자수
        P=[(x+l*(v**2),y,zf-1.3+h*v) for v in np.linspace(0,1,12)]; curve(P,.20,T_('tr3','#4b3420','#7e5c3a',5,.8,.95,0,.3)); lf=mat('pl3',(.02,.17,.035),.5)
        for i in range(9):
            a=i*2*math.pi/9+.3; L_=3.4; n=10; vs=[]
            for j in range(n+1): v=j/n; d=L_*v; w=.42*math.sin(math.pi*min(1,.08+.92*v)**.8); c_=(P[-1][0]+d*math.cos(a),y+d*math.sin(a),P[-1][2]+.75*math.sin(v*2.2)-1.9*v*v+.03*math.sin(t*1.3+i)); vs+=[(c_[0]-w*math.sin(a),c_[1]+w*math.cos(a),c_[2]-.18*w),c_,(c_[0]+w*math.sin(a),c_[1]-w*math.cos(a),c_[2]-.18*w)]
            me=bpy.data.meshes.new('pf'); me.from_pydata(vs,[],[(j*3+q,j*3+q+1,j*3+q+4,j*3+q+3) for j in range(n) for q in(0,1)]); me.shade_smooth(); ob('pf',me,m=lf)
    if sun:
        L=bpy.data.lights.new('sun','SUN'); L.energy=2.7*k; L.angle=.03; L.color=(1,.93,.80); o=ob('sun',L,(0,0,10)); o.rotation_euler=(Vector((.55,.75,-1.0))).to_track_quat('-Z','Y').to_euler()
    area((-5,-9,5),5,330*k,(.95,.97,1),(0,0,-1))
BOT=((.0001,0),(.56,0),(.64,.06),(.67,.20),(.66,1.0),(.67,1.9),(.62,2.25),(.44,2.65),(.27,2.98),(.225,3.25),(.225,3.52),(.265,3.55),(.265,3.66),(.215,3.68))
def spl(P,n=70):                                     # 매끈한 병 윤곽
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(np.array(P),axis=0).T))]; q=np.linspace(0,d[-1],n); return [(float(np.interp(v,d,[p[0] for p in P])),float(np.interp(v,d,[p[1] for p in P]))) for v in q]
def bottle(x,y,z,t,lv=2.75,cap=1,bub=0,s=1.0,cold=False,seed=1):
    pr=spl(BOT); ob('bo',lathe(pr,clear((.93,.99,.97),.42),72),(x,y,z)).scale=(s,)*3
    li=[(max(.0001,r-.035),zz+.03) for r,zz in pr if zz<lv]; li.append((li[-1][0],lv)); li.append((.0001,lv)); ob('li',lathe(li,mat('cola',COLA,.10,0,(.42,.10,.02),.10),72),(x,y,z)).scale=(s,)*3
    curve([(x+s*(li[-2][0])*math.cos(a),y+s*(li[-2][0])*math.sin(a),z+s*lv) for a in np.linspace(0,6.2832,40)],.018*s,M((.75,.36,.12),.3,0,.4))
    lb=mat('lb3',(.95,.93,.88),.45); ob('lb',lathe([(.676,.92),(.686,.94),(.686,1.72),(.676,1.74)],lb,72),(x,y,z)).scale=(s,)*3
    for zz in(1.0,1.66): curve([(x+s*.69*math.cos(a),y+s*.69*math.sin(a),z+s*zz) for a in np.linspace(0,6.2832,60)],.016*s,M((.02,.30,.62),.4,0,.15))
    tx=text('콜라',.46*s,(x,y-.70*s,z+1.31*s),mat('lt3',(.55,.02,.01),.4),.004)
    if cap: capat((x,y,z+3.70*s),s)
    rg=random.Random(seed)
    for i in range(bub):                                                            # 병 속에서 올라오는 기포
        a=rg.uniform(-1.25,1.25); v=(rg.random()+t*rg.uniform(.35,.75))%1; zz=.1+(lv-.12)*v; r=float(np.interp(zz,[p[1] for p in pr[:60]],[p[0] for p in pr[:60]]))+.004
        if .90<zz<1.76: continue
        ball((x+s*r*math.sin(a),y-s*r*math.cos(a),z+s*zz),s*rg.uniform(.018,.040),M((1,.86,.66),.2,0,.45))
    if cold:
        for i in range(70): a=rg.uniform(-1.5,1.5); zz=rg.uniform(.1,3.0); r=float(np.interp(zz,[p[1] for p in pr[:60]],[p[0] for p in pr[:60]]))+.004; ball((x+s*r*math.sin(a),y-s*r*math.cos(a),z+s*zz),s*rg.uniform(.012,.030),clear((.97,.99,1),.55,.12,(.8,.95,1)),(1,.6,1.2))
def capat(p,s=1,rot=(0,0,0)):
    n=84; pr=((.0001,.11),(.20,.11),(.27,.07),(.31,-.09)); vs=[]
    for j,(r,z) in enumerate(pr):
        for i in range(n): a=2*math.pi*i/n; q=r*(1+(.05*math.cos(21*a) if j==3 else 0)); vs.append((q*math.cos(a),q*math.sin(a),z))
    me=bpy.data.meshes.new('cp'); me.from_pydata(vs,[],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(3) for i in range(n)]); me.shade_smooth(); o=ob('cp',me,p,mat('cap3',(.02,.32,.62),.25,.75)); o.scale=(s*1.02,)*3; o.rotation_euler=rot
def gush(x,y,z,u,s=1.0,k=1.0,seed=5):                # 넘치는 거품 : 위로 솟는 덩어리 + 병을 타고 흐르는 거품
    if u<=0: return
    rg=random.Random(seed); m=mat('foam3',FOAM,.42,0,(1,.75,.48),.10); top=z+3.68*s; h=k*2.1*min(1,u*3.2)*(.80+.20*math.exp(-u*.5)+.05*math.sin(u*13)); n=46
    pr=[]; 
    for j in range(n+1):
        v=j/n; r=(.21+.30*v**1.4*(1+.10*math.sin(9*v-u*14)))*(1 if v<.86 else math.sqrt(max(0,1-((v-.86)/.14)**2))+.001); pr.append((r*s,h*v))
    o=ob('gu',lathe(pr,m,48),(x,y,top-.05)); me=o.data; V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); a=np.arctan2(V[:,1],V[:,0]); q=1+.13*np.sin(3*a+V[:,2]*5-u*17)+.08*np.sin(7*a-V[:,2]*9+u*23); V[:,:2]*=q[:,None]; me.vertices.foreach_set('co',V.ravel()); me.update()
    for i in range(int(230*k)):                                                     # 튀는 거품 방울
        life=rg.uniform(.75,1.25); ph=(u*1.05+i/230*3)%life if u>life else u*1.05-rg.random()*.5
        if ph<0: continue
        a=rg.uniform(0,6.283); vh=rg.uniform(.25,1.5)*s; v0=rg.uniform(4.2,7.4)*math.sqrt(k); zz=top+v0*ph-6.2*ph*ph; X=x+vh*ph*math.cos(a)+.2*s*math.cos(a); Y=y+vh*ph*math.sin(a)*.7
        if zz<z+.06 or (Y<y and abs(X-x)<.74*s and .84*s<zz-z<1.82*s): continue
        ball((X,Y,zz),s*rg.uniform(.035,.135)*(1-.35*ph),m)
    d=min(1,max(0,(u-.18)/.75)); pb=spl(BOT); zt=3.60; zb=zt*(1-d)
    if d>0:                                                                           # 병 겉을 타고 내려오는 거품
        for i in range(int(420*k)):
            a=rg.uniform(-2.0,2.0); st=rg.uniform(.55,1.0); lo=zt*(1-d*st); zz=rg.uniform(lo,zt); r=float(np.interp(zz,[p[1] for p in pb[:62]],[p[0] for p in pb[:62]]))+.03
            q_=rg.uniform(.04,.105)
            if .84<zz<1.82 and abs(a)<1.35: continue
            ball((x+s*r*math.sin(a),y-s*r*math.cos(a),z+s*zz),s*q_,m)
    if d>=1:
        g=min(1,(u-.93)/1.6)
        for i in range(int(190*g)): a=rg.uniform(0,6.283); R_=(.62+1.15*g*rg.random()**.6)*s; ball((x+R_*math.cos(a)*1.15,y+R_*math.sin(a)*.75,z+.02),s*rg.uniform(.05,.14),m,(1,1,.5))
def icebox(x,y,z,s=1.0,h=1.55,n=26,seed=2):          # 얼음 통
    ob('ib',lathe([(.0001,0),(1.08*s,0),(1.22*s,h*s),(1.27*s,h*s),(1.25*s,(h+.05)*s)],clear((.90,.97,1),.36),64),(x,y,z)); curve([(x+1.25*s*math.cos(a),y+1.25*s*math.sin(a),z+h*s) for a in np.linspace(0,6.2832,60)],.035*s,M((.75,.90,1),.15,0,.4),True); rg=random.Random(seed); m=gelm((.70,.90,1),.24,.95,.45)
    for i in range(n):
        a=i*2.39996; zz=.22+(h+.02)*(i/n); R_=.88+.10*zz/h; o=box((.36*s,)*3,(x+s*R_*math.cos(a),y+s*R_*math.sin(a),z+s*zz),m,.05*s); o.rotation_euler=(rg.random()*3,rg.random()*3,rg.random()*3)
def _esc(n,w,lv,top,v,pe,T,seed,r=.17,mark=3):       # 물속 이산화 탄소 입자 : 물 표면에 닿으면 확률 pe 로 빠져나간다
    rg=np.random.default_rng(seed); P=[]
    while len(P)<n:
        p=np.array([rg.uniform(-w/2+r,w/2-r),rg.uniform(r,lv-r)])
        if all(np.hypot(*(p-q))>2.3*r for q in P): P.append(p)
    P=np.array(P); a=rg.uniform(0,6.283,n); V=v*np.c_[np.cos(a),np.sin(a)]; O=np.zeros(n,bool); out=[]; sb=8; dt=1/FPS/sb
    for f in range(int(T*FPS)+2):
        out.append((P.copy(),O.copy()))
        for _ in range(sb):
            P=P+V*dt; o=np.abs(P[:,0])>w/2-r; V[o,0]=-np.sign(P[o,0])*np.abs(V[o,0]); P[o,0]=np.sign(P[o,0])*(w/2-r); o=P[:,1]<r; V[o,1]=np.abs(V[o,1]); P[o,1]=r
            for i in np.where(~O&(P[:,1]>lv-r)&(V[:,1]>0))[0]:
                if rg.random()<pe and f>8: O[i]=True; V[i]=[V[i,0]*.35,max(1.6,abs(V[i,1]))]
                else: V[i,1]=-abs(V[i,1]); P[i,1]=lv-r
            for i in range(n):
                for j in range(i+1,n):
                    if O[i] or O[j]: continue
                    d=P[j]-P[i]; q=np.hypot(*d)
                    if 1e-6<q<2*r:
                        u=d/q; rv=(V[i]-V[j])@u
                        if rv>0: V[i]-=rv*u; V[j]+=rv*u
                        P[i]-=u*(2*r-q)/2; P[j]+=u*(2*r-q)/2
    return out
_p3={}
def p3(t):
    zf=-3.2
    if t<s0(2)-.2:                                          # 공이 쿵 → 두 병이 동시에 열린다 : 미지근한 쪽만 넘친다
        p3_beach(zf,t); T1=.85; p0=(0,-1.55,zf+.50); u=t-T1; bx=1.95
        for x,cold in((-bx,0),(bx,1)):
            bottle(x,0,zf+(.12 if cold else 0),t,2.75 if cold or u<0 else max(2.0,2.75-.35*u),u<0,(10 if cold else 34) if u>0 else 3,1.0,cold,3+cold)
            if u>=0:
                w=u; zz=zf+3.7+6.0*w-5.2*w*w; X=x+(-1.0 if x<0 else .9)*w
                if w<1.35: capat((X,-.6*w,zz),1,(7*w,5*w,0))
        icebox(bx,0,zf); gush(-bx,0,zf,u)
        if u>.05:                                          # 차가운 쪽 : 살짝 올라오는 기포뿐
            rg=random.Random(8)
            for i in range(9): v=(u*.9+i/9)%1; ball((bx+rg.uniform(-.13,.13),-.05,zf+.12+3.55+.42*v),.035*(1-v)+.008,M((1,.9,.75),.2,0,.5))
        q=opening(t,(-2.35,-6,2.10),.0128,p0,T1,.50)
        if q: jball(q[0],q[1],q[2],0)
        else: b=abs(math.sin(u*7))*math.exp(-3.5*u)*.45; jball((p0[0],p0[1],p0[2]+b),.50,.6*(1-math.exp(-2*u)),0)
        a=ease(t,1.25,1.5); tag('미지근한 콜라',(-bx,-1.9,zf-.30),58,'#ff9a6b',a); tag('차가운 콜라',(bx,-1.9,zf-.30),58,'#8fe0ff',a)
        view(t,s0(2),-.45,17.4,.35,1.2,h=1.3)
    elif t<s0(4)-.3:                                        # 크게 본 병 속 : 녹아 있던 기체가 기포로
        p3_beach(-6.2,t,.62); S_=3.1; bz=-6.2; u=t-s0(3)-.75; lv=2.62; y=0; pr=spl(BOT)
        ob('bo',lathe(pr,clear((.93,.99,.97),.42),96),(0,y,bz)).scale=(S_,)*3; li=[(max(.0001,r-.03),zz) for r,zz in pr if zz<lv]; li+=[(li[-1][0],lv),(.0001,lv)]; o=ob('li',lathe(li,mat('colb',(.13,.030,.008),.12,0,(.42,.12,.03),.22),96),(0,y,bz)); o.scale=(S_,S_*.25,S_)
        R_=lambda z:float(np.interp((z-bz)/S_,[p[1] for p in pr[:62]],[p[0] for p in pr[:62]]))*S_
        if 'D' not in _p3:
            rg=np.random.default_rng(5); P=[]
            while len(P)<26:
                z=rg.uniform(-2.9,1.75); x=rg.uniform(-1,1)*(R_(z)-.35)
                if all(math.hypot(x-a,z-b)>.52 for a,b in P): P.append((x,z))
            i0=min(range(26),key=lambda i:math.hypot(P[i][0]+.35,P[i][1]+.55)); C=[(-.95,-1.9),(.85,-1.3),(-.30,-.5),(.55,.55),(-.6,.9)]; _p3['D']=(P,i0,C)
        P,i0,C=_p3['D']; pc=M((.80,.90,1),.25,0,.55); ys=-.9
        own=[min(range(5),key=lambda c:math.hypot(P[i][0]-C[c][0],P[i][1]-C[c][1])) for i in range(26)]; cnt={}
        for i,(x,z) in enumerate(P):
            c=own[i]; k_=cnt.get(c,0); cnt[c]=k_+1; ph=t*2.2+i*1.7; X,Z=x+.07*math.sin(ph),z+.07*math.cos(ph*.8); g=ease(u,.15+.16*(4-c),.75+.16*(4-c)) if k_<4 else 0; ub=max(0,u-(.75+.16*(4-c))); cz=C[c][1]+.35*ub+1.05*ub*ub; cx=C[c][0]*(1-min(1,ub*.45))
            a=k_*1.571+t*1.5; ov_=max(0,cz-4.75); cz=min(cz,4.75)+.38*math.tanh(ov_/.38); X=lerp(X,cx+.20*math.cos(a)+(1 if (k_+c)%2 else -1)*ov_*(.75+.22*k_),g); dr=ov_*(.10+.26*((k_+c*1.7)%4)); Z=lerp(Z,cz+.20*math.sin(a)*math.exp(-ov_)-(dr if (k_+c)%2 else min(dr,.42)),g)
            if abs(X)>5.6: continue
            if i==i0: jball((X,ys-.12,Z),.23,t*1.5,0); L=bpy.data.lights.new('pl','POINT'); L.energy=5; L.color=(1,.4,.1); ob('pl',L,(X,ys-1.0,Z))
            else: ball((X,ys,Z),.155,pc)
        for c in range(5):
            tb=.45+.16*(4-c); g=ease(u,tb,tb+.35); ub=max(0,u-(.75+.16*(4-c)))
            if g>0: cz=C[c][1]+.35*ub+1.05*ub*ub; cx=C[c][0]*(1-min(1,ub*.45)); po_=1-sm((cz-4.70)/.45); po_>.02 and ball((cx,ys-.02,min(cz,5.0)),.52*g*(1+.06*ub)*po_,clear((.99,.99,1),.62,.07,(.9,.96,1)))
        if u>0:
            rg=random.Random(4)
            for i in range(34):
                v=(u*rg.uniform(.45,.8)-rg.random()*.8)
                if v>0: v%=1; z=-4.6+6.4*v; x=rg.uniform(-.85,.85)*(R_(z)-.15); ball((x,ys+.2,z),.03+.05*v,clear((1,.97,.92),.6,.25,(1,.9,.75)))
        w=max(0,u); zz=bz+3.70*S_+.9*w-5.5*w*w; capat((-8*w,0,zz),S_,(0,-1.5*w,0)) if w<.85 else None
        if t<s0(3)-.1: tag('이산화 탄소',(0,-1.6,-3.55),84,'#ffffff',ease(t,s0(2)+.5,s0(2)+.8)); LEAD.append(((.25,-1.6,-3.15),(P[i0][0]*.6,-1.3,P[i0][1]-.75),'#ffffff',ease(t,s0(2)+.6,s0(2)+.9)))
        k_=pop(u,.60)
        if k_: tag('압력 낮아짐',(-2.45,-1.6,3.65),72,'#8fe0ff',min(1,k_),max(.05,k_))
        k2=pop(u,1.9)
        if k2: tag('기포',(2.35,-1.6,.6),92,'#ffd60a',min(1,k2),max(.05,k2))
        view(t-s0(2),s0(4)-s0(2),-.35,17.2,.3,.6,h=.7)
    elif t<s0(5)-.3:                                        # 입자 : 차가움과 따뜻함 (같은 수 16개에서 시작)
        p3_beach(-4.4,t,.55); u=t-s0(4)+.3; W_,lv=3.45,3.55; z0=-2.95; H_=5.9
        for x,nm,v,pe,sd,col,hx_ in((-2.12,'차가운 콜라',.75,.07,11,(.20,.62,1),'#8fe0ff'),(2.12,'따뜻한 콜라',2.5,.42,11,(1,.36,.08),'#ff9a6b')):
            if nm not in _p3: _p3[nm]=_esc(16,W_,lv,H_,v,pe,s0(5)-s0(4)+.6,sd)
            P,O=_p3[nm][min(len(_p3[nm])-1,int(u*FPS))]
            box((W_+.35,.4,H_+.35),(x,.6,z0+H_/2),M('#101a28',.4,.3),.14); box((W_,.06,H_),(x,.37,z0+H_/2),M('#3d6684',.6),.02); box((W_,.05,lv),(x,.31,z0+lv/2),mat('lq3',(.10,.026,.008),.3,0,(.42,.12,.03),.30),.0); curve([(x-W_/2,.22,z0+lv),(x+W_/2,.22,z0+lv)],.035,M((1,.70,.38),.4,0,1.2)); curve([(x-W_/2,.22,z0+H_),(x-W_/2,.22,z0),(x+W_/2,.22,z0),(x+W_/2,.22,z0+H_)],.045,M(col,.4,0,1.3))
            hot=_p3[nm]; te=[next((f for f,q in enumerate(hot) if q[1][i]),9999)/FPS for i in range(16)]; mk=min(range(16),key=lambda i:abs(te[i]-3.3)) if x>0 else -1
            for i in range(16):
                p=P[i]
                f_=1-sm((p[1]-H_-.35)/.45)
                if f_<.03: continue
                c=(x+p[0],0,z0+p[1])
                if i==mk: jball(c,.23*f_,u*2,0)
                else: ball(c,.17*f_,M((.80,.90,1),.25,0,.55))
            tag(nm,(x,-.5,z0-.52),68,hx_)
        k_=pop(u,2.9)
        if k_: tag('더 많이 빠져나가!',(1.55,-.9,z0+H_+1.42),70,'#ffd60a',min(1,k_),max(.05,k_))
        view(u,s0(5)-s0(4),-.15,17.2,.25,.5,h=.7)
    elif t<s0(6)-.3:                                        # 녹는 양 막대 (물 100 g, 1기압 : 0℃ 0.34 / 20℃ 0.17 / 60℃ 0.06 g)
        p3_beach(zf,t,.62); u=t-s0(5)+.3; M_=lerp(s0(5),s1(5),.60)
        A_=t<M_; bars=((-2.35,.34,'0℃',(.05,.45,1)),(0,.17,'20℃',(.85,.55,.10)),(2.35,.06,'60℃',(1,.13,.03))) if A_ else ((-1.6,.17,'1기압',(.85,.55,.10)),(1.6,.34,'2기압',(.10,.75,.35))); v=u if A_ else t-M_
        for i,(x,a,nm,c) in enumerate(bars):
            h=max(.03,a*13.6*ease(v,.15+.22*i,.65+.22*i)); cyl((x,0,zf),(x,0,zf+.10),.98,M('#e9eef4',.3,.2)); cyl((x,0,zf+.10),(x,0,zf+.10+h),.76,mat('bar%s'%nm,c,.22,0,c,.30)); tube(zf+.1,zf+5.2,.80,clear((.95,.99,1),.30),x)
            tag(nm,(x,-1.7,zf-.55),76)
        tag('녹는 양 (이산화 탄소)',(0,-1.0,zf+6.35),66); k_=pop(v,1.35)
        if k_: tag('뜨거울수록 적게' if A_ else '세게 누를수록 많이',(0.9 if A_ else -1.0,-1.6,zf+4.65),72,'#ffd60a',min(1,k_),max(.05,k_))
        jball((3.7 if A_ else 3.6,-1.5,zf+.42),.42,-t*.4,0); view(u,s0(6)-s0(5),-.35,17.4,.3,.6,h=1.1)
    elif t<s0(7)-.3:                                        # 차가운 콜라 : 녹아 있는 이산화 탄소가 많다
        p3_beach(zf,t); u=t-s0(6)+.3; icebox(0,0,zf,1.35); bottle(0,0,zf+.15,t,2.75,u<.55,16,1.32,True,4); w=u-.55
        if 0<=w<1.2: capat((.9*w,-.5*w,zf+.15+3.7*1.32+5.6*w-5.2*w*w),1.32,(6*w,4*w,0))
        if w>0:
            rg=random.Random(3)
            for i in range(46):
                ph=(w*1.1+i/46)%1; a=rg.uniform(-1,1); X=a*(.10+.75*ph); ball((X,-.1,zf+5.0+1.25*ph*(1-.5*abs(a))),.045*(1-ph)+.006,M((1,.95,.85),.2,0,.9))
        k_=pop(u,1.35)
        if k_: tag('톡!',(1.75,-1.4,2.75),130,'#ffd60a',min(1,k_),max(.05,k_))
        jball((-2.55,-1.2,zf+.62+.35*abs(math.sin(u*5))*math.exp(-u*.7)),.62,.3*u,0); view(u,s0(7)-s0(6),-.25,17.0,.4,.9,h=1.1)
    else:                                                   # 예고 : 얼음 하나와 얼음 산, 녹는 온도는?
        p3_beach(zf,t); u=t-s0(7)+.3; m=gelm((.70,.90,1),.24,.95,.45); rg=random.Random(6)
        ob('pt',lathe([(.0001,0),(.9,0),(1.2,.12),(1.22,.16),(.0001,.10)],M('#f3f5f8',.2),64),(-2.4,0,zf)); ob('pt',lathe([(.0001,0),(1.5,0),(2.05,.14),(2.08,.18),(.0001,.10)],M('#f3f5f8',.2),64),(1.65,0,zf)); box((.85,)*3,(-2.4,0,zf+.55),m,.10).rotation_euler=(0,0,.5)
        for lay,(n,R_) in enumerate(((9,1.15),(6,.75),(3,.38),(1,0))):
            for i in range(n): a=i*2*math.pi/n+lay*.5; box((.80,)*3,(1.65+R_*math.cos(a),R_*math.sin(a),zf+.52+lay*.72),m,.10).rotation_euler=(rg.random()*.3,rg.random()*.3,rg.random()*3)
        for x,z in((-2.4,2.0),(1.65,4.35)): k_=pop(u,1.5+(x>0)*.3); (tag('? ℃',(x,-1.2,zf+z),110,'#ffd60a',min(1,k_),max(.05,k_)) if k_ else None)
        e_=1-math.exp(-1.6*max(0,u-.3)); jball((-5.8+4.7*e_,-1.75,zf+.45),.45,(4.7*e_)/.45,0); view(u,4,-.3,17.2,.35,.8,h=1.1)
SC['prop3']=dict(f=p3)
