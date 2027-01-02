# ================= 수권 5 염류와 염분 : 사해. 누워서 책 읽는 사람, 같은 양의 물 속 염류 알갱이. PARKTICLE 은 염류 알갱이 =================
V5Y='#ffd60a'; V5B='#8fdcff'; V5S='#ffffff'
def CV5(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def v5_wave(t,zs,a=1.0): return lambda x,y:zs+a*(.05*np.sin(x*1.3+t*1.8+y*.5)+.03*np.sin(x*2.7-t*2.3+y*.9))
def v5_sky(t,zs):                                          # 사해 : 모래빛 산과 하늘
    nolink((.40,.44,.46))
    def f(A,L): r=ramp(A,L,zfac(A,L,-2,17),((0,(1.0,.86,.66)),(.30,(.62,.84,.92)),(1,(.10,.42,.80)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.9; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-80,60,-40),(80,60,-40),(80,60,50),(-80,60,50)],emi('v5k',f)); rg=random.Random(4); xs=np.linspace(-44,44,150)
    for j,(y,h,c1,c2) in enumerate(((52,7.0,'#b98a72','#d3a98c'),(44,4.6,'#a9694a','#c98c62'))):
        H=lambda x:zs-.3+h*(.62+.20*np.sin(x*.16+j*2)+.13*np.sin(x*.41+j)+.05*np.sin(x*1.1+j*3)); vs=[(x,y,zs-3) for x in xs]+[(x,y+2,float(H(x))) for x in xs]; q=len(xs); me=bpy.data.meshes.new('mt'); me.from_pydata(vs,[],[(i,i+1,q+i+1,q+i) for i in range(q-1)]); ob('mt',me,m=T_('v5m%d'%j,c1,c2,.35,.85,.95,0,.5))
    area((-6,-8,10),5,780,(1,.94,.82),(0,0,0)); area((7,-7,5),5,320,(.74,.90,1),(0,0,0)); area((2,12,9),6,500,(1,.90,.72),(0,0,0))
def v5_sea(t,zs,x0=-16,x1=16,c=((.02,.26,.34),(.05,.50,.58),(.22,.76,.78)),yf=-2.4,yb=40,top=True,nm='d',zb=-30):   # 물 : 표면과 비치는 앞쪽 단면
    wv=v5_wave(t,zs); xs=np.linspace(x0,x1,max(40,int((x1-x0)*8))); q=len(xs)
    if top:
        m,n,b,A,L=nodes('v5w'); no=A('ShaderNodeTexNoise'); no.noise_dimensions='4D'; no.inputs['Scale'].default_value=1.4; no.inputs['Detail'].default_value=5; no.inputs['W'].default_value=t*.35; g=A('ShaderNodeNewGeometry'); mp=A('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.5,1); L(g.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],no.inputs['Vector']); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.4; bp.inputs['Distance'].default_value=.2; L(no.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); b.inputs['Base Color'].default_value=(.02,.30,.36,1); b.inputs['Roughness'].default_value=.10
        ys=np.r_[np.linspace(yf,4,36),np.geomspace(4.3,yb,34)]; grid(-46,46,ys,260,wv,m).visible_shadow=False
    zt=wv(xs,yf); vs=[(x,yf,zb) for x in xs]+[(x,yf,float(z)) for x,z in zip(xs,zt)]
    def fr(A,L): r=ramp(A,L,zfac(A,L,zs-6.5,zs+.3),((0,c[0]),(.5,c[1]),(1,c[2]))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.80; L(r.outputs[0],e.inputs[0]); mx=A('ShaderNodeMixShader'); mx.inputs[0].default_value=.72 if top else .60; L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    me=bpy.data.meshes.new('fr'); me.from_pydata(vs,[],[(i,i+1,q+i+1,q+i) for i in range(q-1)]); ob('fr',me,m=emi(('v5f',nm,round(zs,2),top),fr)).visible_shadow=False
    curve([(x,yf-.02,float(z)) for x,z in zip(xs,zt)],.045,M((.85,1,1),.2,0,1.2))
def v5_man(x,y,z,s,t,book=1,c='#e8503a'):                  # 물 위에 누운 사람 (머리는 왼쪽)
    sk=M('#e3ab80',.6); sw=M(c,.7); P=lambda a,b,d:(x+a*s,y+b*s,z+d*s)
    o=ob('by',sph(1,sk,(1.02,.46,.40)),P(0,0,0)); o.scale=(s,)*3; o=ob('bs',sph(1,sw,(.58,.49,.43)),P(.88,0,-.01)); o.scale=(s,)*3
    for k in(-1,1):
        kn=.20 if k>0 else .02; w=.05*math.sin(t*1.6+k); cyl(P(1.05,.2*k,0),P(1.95,.24*k,kn),.20*s,sk); cyl(P(1.95,.24*k,kn),P(2.85,.24*k,.08+w),.16*s,sk); ball(P(1.95,.24*k,kn),.19*s,sk); ob('ft',sph(.19*s,sk,(.62,.75,1.35)),P(2.95,.24*k,.22+w))
    hd=P(-1.42,0,.20); cyl(P(-.85,0,.06),hd,.19*s,sk); ball(hd,.46*s,sk); ob('hr',sph(.49*s,M('#3a2418',.7),(1,1,1)),P(-1.52,.05,.15)); ball(P(-1.12,0,.62),.07*s,sk)
    cyl(P(-1.30,-.44,.44),P(-1.02,-.44,.56),.13*s,M('#15181d',.2,.2)); curve([P(-1.30,-.44,.44),P(-1.62,-.40,.24)],.030*s,M('#15181d',.3)); curve([P(-1.06,-.40,.20),P(-1.00,-.42,.28),P(-.98,-.42,.38)],.030*s,M('#8a3a2a',.6))
    if book:
        for k in(-1,1): el=P(-.55,.42*k,.72); ha=P(-.78,.26*k,1.32); cyl(P(-.62,.42*k,.18),el,.125*s,sk); cyl(el,ha,.11*s,sk); ball(el,.125*s,sk); ball(ha,.14*s,sk)
        for k in(-1,1): box((.07*s,.62*s,.86*s),P(-.80+.05,.30*k,1.62),M('#2f6fd0',.6),.02,None,(0,-.42,.28*k)); box((.07*s,.56*s,.80*s),P(-.86+.05,.29*k,1.60),M('#fbf7ea',.7),.01,None,(0,-.42,.28*k))
    else:
        for k in(-1,1): cyl(P(-.45,.42*k,.10),P(.65,.56*k,.06),.13*s,sk); ball(P(.70,.56*k,.06),.14*s,sk)
def v5_grain(p,r,i=0): box((r*1.5,)*3,p,M('#ffffff',.25,0,.55),r*.18,None,(i*.7,i*1.3,i*.4))
def v5_tank(x,zf,w,h,t,n,k=1,seed=1,nm='a',jk=-1,lv=.86,r=.085,c=((.03,.30,.52),(.08,.48,.70),(.30,.74,.86)),show=1):   # 같은 크기 물통에 염류 알갱이 n 개
    gl=M((.84,.96,1),.1,0,.8); zs=zf+h*lv
    for X in(-w,w): cyl((x+X,-1.5,zf),(x+X,-1.5,zf+h),.06,gl); cyl((x+X,1.0,zf),(x+X,1.0,zf+h),.04,gl)
    for z in(zf,zf+h):
        cyl((x-w,1.0,z),(x+w,1.0,z),.04,gl); cyl((x-w,-1.5,z),(x+w,-1.5,z),.06,gl)
        for X in(-w,w): cyl((x+X,-1.5,z),(x+X,1.0,z),.04,gl)
    quad([(x-w,1.0,zf),(x+w,1.0,zf),(x+w,1.0,zs),(x-w,1.0,zs)],M(c[1],.5,0,.55)); v5_sea(t,zs,x-w,x+w,c,-1.45,1,False,nm,zf)
    rg=random.Random(seed); pos=[]
    nx=max(3,int(math.sqrt(n*w*2/(h*lv)))); nz=-(-n//nx)
    for i in range(n):
        a=(i%nx+.5+rg.uniform(-.38,.38))/nx; b=(i//nx+.5+rg.uniform(-.38,.38))/nz; px=x-w+.15+(2*w-.3)*a+.05*math.sin(t*1.2+i); pz=zf+.15+(h*lv-.35)*b+.05*math.cos(t*1.0+i*1.7); py=rg.uniform(-1.9,-1.5); q=min(1,max(0,show*1.6-.6*(i%13)/13))
        if q<=.02: continue
        if i==jk: continue
        v5_grain((px,py,pz),r*q,i)
def v5_lab(t,zf):                                          # 물통을 놓은 사해 물가 (소금 바위)
    v5_sky(t,zf+1.0); m,n,b,A,L=nodes('v5x'); b.inputs['Base Color'].default_value=(.05,.42,.48,1); b.inputs['Roughness'].default_value=.12; quad([(-60,7,zf+.1),(60,7,zf+.1),(60,58,zf+.1),(-60,58,zf+.1)],m); box((60,11,.5),(0,2.6,zf-.25),T_('v5s','#d9cdb4','#f6efe0',1.5,.7,.9,0,.5),.06); box((60,.4,20),(0,-3.0,zf-10.3),T_('v5t','#7d654c','#a08564',1,.8,.95,0,.3),.04); rg=random.Random(2)
    for i in range(30): ob('sr',sph(rg.uniform(.15,.5),M('#fbf8f0',.6),(1.3,.9,.6)),(rg.uniform(-9,9),rg.uniform(5.2,7.8),zf+.05))
def sea5(t):
    if t<s0(2)-.2:                                        # 누워서 책 읽기
        zs=-1.9; v5_sky(t,zs); bob=.07*math.sin(t*1.8); tl=.03*math.sin(t*1.5); v5_man(-.35,-1.1,zs+.18+bob,1.22,t); v5_sea(t,zs); quad([(-20,1.5,-40),(20,1.5,-40),(20,1.5,zs-.15),(-20,1.5,zs-.15)],M((.02,.36,.44),.6,0,.5)); T1=.84; TB=CV5('누워서'); tgt=(.55,-1.5,zs+1.0+bob)
        rg=random.Random(7)
        for i in range(16): x=rg.choice((-1,1))*rg.uniform(3.4,9); ob('sr',sph(rg.uniform(.2,.6),M('#fbf8f0',.6),(1.4,.9,.5)),(x,rg.uniform(7,15),zs+.05))
        q=opening(t,(-2.35,-6,2.72),.0128,tgt,T1,.36)
        if q: jball(q[0],q[1],q[2],0)
        else: f=t-T1; jball((tgt[0]+.06*math.sin(t*1.5),tgt[1],tgt[2]+.35*abs(math.sin(f*5))*math.exp(-f*2.2)),.36,.12*math.sin(t*1.5),0); puff((tgt[0],tgt[1]-.4,tgt[2]),.5,f/.5)
        k4_tags(t,(('둥둥~',.95,TB-.05,2.9,.45,V5B,124),('왜 뜰까?',s0(1)+.35,99,0,2.05,V5Y,140)))
        cam((-.25+.5*sm(t/5),-17.0,1.2),(0,0,.1),56)
    elif t<s0(4)-.25:                                     # 1000 g 속 알갱이 : 35 → 사해는 300 넘게
        zf=-3.1; u=t-s0(2)+.2; TB=CV5('보통 바닷물'); TN=CV5('이 숫자가'); TD=s0(3); T3=CV5('*300 g*'); v5_lab(t,zf); k_=ease(t,TD-.15,TD+.4); x=lerp(0,-2.65,k_); w=lerp(2.5,2.15,k_); sh=ease(t,s0(2)+.25,TB+1.2)
        v5_tank(x,zf,w,4.3,t,35,seed=3,nm='o',jk=17,show=sh)
        jx=(x+.4+.1*math.sin(t*1.3),-2.1,zf+1.9+.1*math.cos(t*1.1)); jball(jx,.30,t*.3,0)
        if k_>.05: v5_tank(lerp(8,2.65,k_),zf,2.15,4.3,t,340,seed=5,nm='d',show=ease(t,T3-.1,T3+.9),r=.080)
        k4_tags(t,(('염류',s0(2)+.45,TB-.05,0,2.9,V5Y,160),('바닷물 1000 g',TB+.15,TD-.2,0,1.85,V5B,104),('염류 약 35 g',TB+1.2,TN-.05,0,3.2,V5S,130),('염분 약 35 psu',TN+.2,TD-.2,0,3.2,V5Y,130),('보통 바다',TD+.25,99,-2.65,1.85,V5B,96),('사해',TD+.35,99,2.65,1.85,'#ffcf9a',110),('35 g',TD+.5,99,-2.65,3.0,V5S,130),('300 g 넘게!',T3+.3,99,2.45,3.0,V5Y,112)))
        cam((-.25+.5*sm(u/9),-17.0,1.2),(0,0,.1),56)
    elif t<s0(5)-.25:                                     # 나가는 강이 없다 → 물만 증발
        u=t-s0(4)+.25; TE=CV5('햇볕에'); TS=CV5('*염류*는'); TZ=CV5('아주 *짜진'); z0=1.0; zs=lerp(.35,-1.15,sm((t-TE)/(TZ+.5-TE))); v5_sky(t,z0); xs=np.linspace(-9,9,160); basin=lambda x:z0+.15*np.sin(x*.8)-4.3*np.exp(-(np.abs(x)/3.4)**4); vs=[(x,-1.2,-30) for x in xs]+[(x,-1.2,float(basin(x))) for x in xs]+[(x,7,float(basin(x))+.1) for x in xs]; q=len(xs); me=bpy.data.meshes.new('bs'); me.from_pydata(vs,[],[(i,i+1,q+i+1,q+i) for i in range(q-1)]+[(q+i,q+i+1,2*q+i+1,2*q+i) for i in range(q-1)]); ob('bs',me,m=T_('v5e','#8a5f3e','#bb8a5c',.8,.8,.95,0,.35))
        curve([(x,-1.25,float(basin(x))+.02) for x in xs],.05,M('#f1dfbd',.7)); xw=[x for x in xs if basin(x)<zs]; xa,xb=xw[0],xw[-1]; vs=[(x,-1.15,float(basin(x))) for x in xw]+[(x,-1.15,zs+.04*math.sin(x*2+t*2)) for x in xw]; q=len(xw); me=bpy.data.meshes.new('wt'); me.from_pydata(vs,[],[(i,i+1,q+i+1,q+i) for i in range(q-1)]); ob('wt',me,m=M((.06,.46,.60),.15,0,.55)); curve([(x,-1.3,zs+.04*math.sin(x*2+t*2)) for x in xw],.045,M((.85,1,1),.2,0,1.2)); quad([(xa,-1.1,zs),(xb,-1.1,zs),(xb,6.5,zs),(xa,6.5,zs)],M((.06,.46,.56),.10,0,.25))
        rg=random.Random(8); n=70
        for i in range(n):                                 # 알갱이 수는 그대로
            a=rg.uniform(-.93,.93); b=rg.uniform(.06,.93); d=rg.uniform(-1.7,-1.35); xx=a*min(-xa,xb)*(1-.28*(1-b)); lo=float(basin(xx))+.15; zz=lo+(zs-.18-lo)*b
            if zz>lo-.02: v5_grain((xx+.04*math.sin(t+i),d,zz+.04*math.cos(t*1.1+i)),.082,i)
        jball((.35+.1*math.sin(t*1.2),-1.9,lerp(-1.3,-2.0,(0.35-zs)/1.5)),.30,t*.3,0); k_=ease(t,TE-.1,TE+.3)
        sp=(3.4,8,6.1-.0); ball((3.5,10,5.0),.95,M((1,.80,.28),.5,0,2.4)); halo((3.5,10.4,5.0),3.0,(1,.72,.25),1.1,'v5h')
        if t>TE: 
            for i in range(20):                            # 수증기
                v=((t-TE)*.42+i*.137)%1
                if (t-TE)*.42+i*.137<1 and i*.137>(t-TE)*.42+.3: continue
                x=-2.4+4.8*((i*.618)%1)+.15*math.sin(t*2+i); ball((x,-1.5,zs+.1+3.2*v),.12*math.sin(math.pi*min(1,v*1.0))**.5+.005,M('#9bdcff',.2,0,.9))
        if t<TE+.1:                                        # 나가는 강 없음
            k2=ease(t,s0(4)+.45,s0(4)+.8)*(1-ease(t,TE-.1,TE+.1))
            if k2>.03: arrow((2.9,-2.1,2.0),(2.9+1.7*k2,-2.1,2.0),M('#4fb4ff',.4,0,.8),.11); rx=M('#ff3b30',.4,0,1.3); cyl((3.25,-2.4,1.6),(3.25+.8*k2,-2.4,1.6+.8*k2),.08,rx); cyl((3.25,-2.4,2.4),(3.25+.8*k2,-2.4,2.4-.8*k2),.08,rx)
        k4_tags(t,(('나가는 강이 없다',s0(4)+.6,TE-.05,0,3.3,V5S,120),('물만 증발!',TE+.15,TS-.05,-.9,3.3,V5B,130),('염류는 그대로',TS+.15,TZ-.02,-1.0,3.3,V5S,112),('점점 짜진다!',TZ+.1,99,-.9,3.3,V5Y,136)))
        cam((-.25+.5*sm(u/6),-17.0,1.0),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 같은 사람, 다른 물
        u=t-s0(5)+.25; zf=-3.1; TR=CV5('물의 *밀도*'); TU=CV5('몸이'); v5_lab(t,zf); h=3.7; lv=.80; zs=zf+h*lv
        for x,d,n,nm,sd in((-2.65,-.22,30,'o',3),(2.65,-.02,300,'d',5)):
            b=.05*math.sin(t*1.8+x); v5_man(x-.42,-.5,zs+d+b,.60,t,1,'#e8503a'); v5_tank(x,zf,2.15,h,t,n,seed=sd,nm=nm+'f',lv=lv,r=.078)
        jball((3.9,-2.2,zs+.05),.30,t*.3,0)
        k4_tags(t,(('보통 바다',s0(5)+.1,99,-2.65,zf+.55,V5B,104),('사해',s0(5)+.15,99,2.65,zf+.55,'#ffcf9a',116),('염류가 많이 녹을수록',s0(5)+.35,TR-.05,0,4.0,V5S,112),('물의 밀도가 크다',TR+.1,TU-.05,0,4.0,V5S,124),('더 잘 뜬다!',TU+.1,99,0,4.0,V5Y,150)))
        if t>TU: k=ease(t,TU+.1,TU+.5); arrow((2.0,-2.6,zs+1.25),(2.0,-2.6,zs+1.25+1.0*k),M('#ffd60a',.4,0,.9),.11)
        cam((-.25+.5*sm(u/4),-17.0,1.2),(0,0,.1),56)
    else:                                                 # 예고 : 동해와 황해
        u=t-s0(6)+.3; zf=-2.4; v5_lab(t,zf); TQ=CV5('어느 바다가')
        v5_tank(-2.65,zf,2.1,3.6,t,0+1,seed=3,nm='e',jk=0,c=((.01,.10,.34),(.03,.22,.55),(.16,.52,.80))); v5_tank(2.65,zf,2.1,3.6,t,1,seed=5,nm='y',jk=0,c=((.16,.30,.28),(.34,.50,.40),(.58,.72,.56)))
        k4_tags(t,(('동해',s0(6)+.35,99,-2.65,zf+1.6,V5S,136),('황해',s0(6)+.75,99,2.65,zf+1.6,V5S,136),('?',TQ+.1,99,0,3.2,V5Y,250))); jball((0,-2.0,zf+.36),.36,0,0); cam((-.25+.5*sm(u/2.8),-17.0,1.2),(0,0,.1),56)
SC['sea5']=dict(f=sea5)
