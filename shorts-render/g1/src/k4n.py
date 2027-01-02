# ================= 운동과 에너지 4 물체에 한 일 : 아침 골목의 벽돌담 → 창고. 힘은 빨강, 이동은 파랑. PARKTICLE 은 밀려 가는 상자에 탄 공 =================
K4Y='#ffd60a'; K4F='#ff5a48'; K4B='#4fb4ff'
def CK4(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def k4_man(x,zf,s,t,hands,lean=.5,walk=0,ph=0,c='#2f7fd0',y=-.6,puffy=0): # 옆에서 본 사람 (오른쪽을 봄). hands : 두 손 자리
    sk=M('#e8b48c',.6); cl=M(c,.7); pt=M('#2b3240',.8); sh_=M('#f0ebe2',.6); hp=np.array([x,y,zf+1.05*s]); up=np.array([math.sin(lean),0,math.cos(lean)]); sd=hp+up*1.02*s; hd=sd+(up*.62+np.array([.10,0,.05]))*s
    def limb(a,b,bend,r,m):                              # 두 마디
        a,b=np.array(a,float),np.array(b,float); q=(a+b)/2+np.array(bend)*s; cyl(tuple(a),tuple(q),r*s,m); cyl(tuple(q),tuple(b),r*.92*s,m); ball(tuple(q),r*s,m); ball(tuple(a),r*1.02*s,m)
    for k,sg in enumerate((-1,1)):
        if walk: a=math.sin(ph+k*math.pi); ft=np.array([x+.48*s*a,y+.16*sg*s,zf+.10*s+.16*s*max(0,math.cos(ph+k*math.pi))]); bd=(.14,0,.02)
        else: ft=np.array([x+(-.95 if k==0 else -.20)*s,y+.16*sg*s,zf+.10*s]); bd=(.16,0,.06)
        limb(hp+np.array([0,.14*sg*s,0]),ft+np.array([-.04*s,0,.08*s]),bd,.155,pt); ob('sh',sph(.17*s,sh_,(1.45,.85,.62)),(ft[0]+.08*s,ft[1],ft[2]))
    o=ob('bd',sph(1,cl,(.36,.34,.66)),tuple((hp+sd)/2)); o.scale=(s,)*3; o.rotation_euler=(0,lean,0)
    for k,(h,sg) in enumerate(zip(hands,(1,-1))): h=np.array(h,float); limb(sd+np.array([.02,.30*sg*s,-.08*s]),h,(0,0,-.20),.115,cl); ball(tuple(h),.135*s,sk)
    cyl(tuple(sd-up*.12*s),tuple(hd),.15*s,sk); ball(tuple(hd),.42*s,sk); ob('hr',sph(.445*s,M('#33211a',.6),(1,1,1)),tuple(hd+np.array([-.10,.06,.09])*s)); ball(tuple(hd+np.array([.40,-.06,-.04])*s),.075*s,sk)
    ball(tuple(hd+np.array([.27,-.345,.03])*s),.045*s,M('#1c1512',.3)); curve([tuple(hd+np.array([.15+.18*v,-.37,.16-.06*v])*s) for v in np.linspace(0,1,5)],.020*s,M('#33211a',.6))
    if puffy:                                             # 힘껏 : 땀방울
        for i in range(4): v=(t*1.4+i/4)%1; a=2.1+.45*i; ball(tuple(hd+np.array([math.cos(a)*(.55+.55*v),-.3,math.sin(a)*(.55+.5*v)-.25*v*v])*s),.075*s*(1-v*.7),M('#9fe0ff',.15,0,.7))
    return hd
def k4_alley(t,zf,dx=0):                                   # 아침 골목
    nolink((.34,.46,.58))
    def f(A,L): r=ramp(A,L,zfac(A,L,-4,24),((0,(1.0,.76,.52)),(.35,(.66,.80,.90)),(1,(.16,.46,.86)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.88; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,34,-20),(60,34,-20),(60,34,50),(-60,34,50)],emi('k4k',f)); rg=random.Random(8); cs=('#d99a78','#c7b28a','#8fa9b8','#c98f8f','#a9b894')
    for i in range(9):
        x=-15+3.9*i; h=rg.uniform(4.5,9.5); box((3.5,3,h),(x,17,zf+h/2),M(cs[i%5],.85),.05)
        for a in range(3):
            for b in range(int(h/1.5)): box((.62,.1,.85),(x-1.05+a*1.05,15.42,zf+1.0+b*1.5),M('#33465a' if (a+b+i)%3 else '#ffe3a0',.3,0,0 if (a+b+i)%3 else .5),.02)
    box((60,22,.5),(0,6,zf-.25),T_('k4g','#8a8a88','#b2b0aa',1.1,.8,.95,0,.15),.03); box((60,.4,16),(0,-3.2,zf-8.3),T_('k4h','#5c5a5a','#7b7876',1,.8,.95,0,.2),.05)
    for x in(-9,0,9): box((18,.5,.30),(x,9.5,zf+.1),M('#d8d4ca',.8),.04)
    area((-6,-9,9),5,640,(1,.92,.80),(0,0,0)); area((7,-7,5),5,280,(.72,.85,1),(0,0,0))
def k4_wall(x,zf,h=7.2):                                   # 벽돌담 (옆에서 본 두꺼운 담)
    box((3.6,2.6,h),(x+1.8,.2,zf+h/2),M('#d9cbb8',.95),.03); br=[T_('k4b%d'%i,a,b,3,.8,.95,0,.3) for i,(a,b) in enumerate((('#98432c','#bd6142'),('#a65138','#cc7350'),('#85382a','#ab5239')))]; rg=random.Random(2)
    for j in range(int(h/.46)):
        for i in range(5):
            x0=x+(i-.5*(j%2))*.92; a=max(x-.02,x0+.03); b=min(x+3.62,x0+.89)
            if b-a>.12: box((b-a,2.72,.40),((a+b)/2,.2,zf+.25+j*.46),br[rg.randrange(3)],.03)
def k4_store(t,zf):                                        # 창고
    nolink((.16,.15,.15)); quad([(-30,11,-30),(30,11,-30),(30,11,30),(-30,11,30)],T_('k4w','#56656b','#74868c',.7,.8,.95,0,.10)); mt=M('#d08a2c',.4,.4); rg=random.Random(6); cs=('#b98652','#a8743f','#c79a68')
    for z in(zf+2.9,zf+6.0,zf+9.1): box((26,2.2,.16),(0,8.6,z),mt,.02)
    for x in(-7.6,-2.5,2.5,7.6): box((.18,.18,14),(x,7.5,zf+7),mt,.02)
    for z in(zf,zf+3.0,zf+6.1):
        x=-9.5
        while x<9.5:
            w=rg.uniform(1.0,1.9); h=rg.uniform(1.0,2.2)
            if rg.random()<.8: box((w*.94,1.6,h),(x+w/2,8.7,z+h/2+.08),M(cs[rg.randrange(3)],.85),.04); box((.16,.02,h),(x+w/2,7.88,z+h/2+.08),M('#e6d3a8',.7),.0)
            x+=w+.1
    box((60,22,.5),(0,6,zf-.25),T_('k4s','#6f7478','#90969a',.9,.35,.6,0,.05),.03); box((60,.4,16),(0,-3.2,zf-8.3),T_('k4t','#3c4145','#555b60',1,.8,.95,0,.2),.05)
    area((-6,-9,9),5,640,(1,.94,.84),(0,0,0)); area((7,-7,5),5,300,(.74,.85,1),(0,0,0)); area((0,4,10),5,480,(1,.88,.70),(0,8,2))
def k4_box(x,zf,a,t,ride=1,lab=None):                       # 상자와 그 위에 탄 PARKTICLE
    c=T_('k4x','#b27a42','#d29c60',1.6,.7,.9,0,.12,8,None,(1,1,4)); box((a,a*.9,a),(x,-.5,zf+a/2),c,.05); box((a*.18,a*.92,a*1.01),(x,-.5,zf+a/2),M('#ecd9ac',.6),.01)
    if ride: jball((x,-.6,zf+a+.36),.36,0,0)
def k4_tags(t,L_,y=-2.6):
    for nm,T,T_e,x,z,c,s_ in L_:
        k_=pop(t,T)
        if k_ and t<T_e: tag(nm,(x,y,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
def work4(t):
    zf=-3.2; rd=M(K4F,.4,0,.9); bl=M(K4B,.4,0,.9); sk=.025*math.sin(t*44)
    if t<s0(3)-.2:                                        # 벽 밀기
        s=1.35; wx=.95; k4_alley(t,zf); k4_wall(wx,zf); T1=.84; slip=.10*((t*.9)%1)*(t>1); lean=.72+.04*math.sin(t*5); man=-1.75-slip; hz=zf+2.25
        k4_man(man,zf,s,t,((wx-.10+sk*.3,-.95,hz+.15),(wx-.10+sk*.3,-.25,hz-.05)),lean,puffy=1); tgt=(wx-.55 if t<0 else -4.0,-2.0,zf+.42); q=opening(t,(-2.35,-6,2.72),.0128,tgt,T1,.40) if t<s0(2)-.2 else None
        if q: jball(q[0],q[1],q[2],0)
        elif t<s0(2)-.2: f=t-T1; jball((tgt[0],tgt[1],tgt[2]+.35*abs(math.sin(f*5))*math.exp(-f*2.2)),.40,0,0)
        else: jball((-4.0,-2.0,zf+.42),.40,0,0)
        if t<2: puff((tgt[0],tgt[1]-.4,tgt[2]),.5,(t-T1)/.5)
        if t<s0(2)-.2:
            TZ=CK4('과학에서는'); k4_tags(t,(('끙차!',.95,TZ+.35,-3.3,zf+4.75,'#ffffff',112),('한 일 = 0',TZ+.55,s0(1)-.02,-2.2,zf+5.15,K4Y,140),('왜 0?',s0(1)+.35,99,-2.2,zf+5.15,'#ffffff',150)))
            cam((-.25+.5*sm(t/5),-17.0,1.5),(0,0,.1),56)
        else:
            u=t-s0(2)+.2; TM4=CK4('*일*을 했'); TN=CK4('벽은/'); v=ease(t,s0(2)+.1,s0(2)+.5); arrow((-.55-1.9*0,-2.3,zf+4.35),(-.55+1.45*v,-2.3,zf+4.35),rd,.13) if v>.03 else None
            k4_tags(t,(('힘',s0(2)+.3,99,-.05,zf+5.05,K4F,120),('일 = 힘의 방향으로 이동!',s0(2)+.85,TN-.05,0,4.75,'#ffffff',100),('이동한 거리 0',TN+.35,99,2.75,zf+6.3,K4B,92),('한 일 = 0',TN+.95,99,0,4.75,K4Y,140)))
            if t>TN+.3: k=ease(t,TN+.3,TN+.5); curve([(wx,-1.35,zf+.05),(wx,-1.35,zf+5.2*k)],.045,M(K4B,.4,0,1.4))
            cam((-.15+.5*sm(u/5),-17.0,1.5),(0,0,.1),56)
    elif t<s0(5)-.25:                                     # 상자 밀기 → 일의 양
        k4_store(t,zf); a=2.0; s=1.35; TP=CK4('*힘의 방향*'); TW=CK4('*일을 한*'); TE=s0(4); TN=CK4('*10 N*'); TJ=CK4('*20 J!*')
        if t<TE-.2: p=ease(t,TP-.35,TW+1.0); x=lerp(-.6,2.3,min(1,max(0,(t-TP+.35)/(TW+1.35-TP)))); mv=TP-.35<t<TW+1.0; ruler=0
        else: p=min(1,max(0,(t-TN-.1)/(TJ-.1-TN))); x=-1.0+3.4*p; mv=0<p<1; ruler=1
        xm=x-a/2-1.95; hz=zf+1.55; ph=t*6.5 if mv else 0; k4_man(xm,zf,s,t,((x-a/2-.08,-.95,hz+.12),(x-a/2-.08,-.20,hz-.08)),.62+.02*math.sin(t*6),walk=1 if mv else 0,ph=ph); k4_box(x,zf,a,t)
        f0=(x-a/2+.05,-1.95,zf+1.30); arrow(f0,(f0[0]+1.45,-1.95,f0[2]),rd,.13)
        if not ruler:
            if p>.02: arrow((-.6,-2.1,zf+4.35),(x+.35,-2.1,zf+4.35),bl,.10)
            k4_tags(t,(('힘',s0(3)+.25,99,f0[0]+.55,zf+1.92,K4F,100),('이동',TP+.15,99,lerp(-.6,x,.5),zf+5.05,K4B,108),('힘의 방향 = 이동 방향',TP+.55,TW-.02,0,4.75,'#ffffff',104),('일을 했다!',TW+.1,99,0,4.75,K4Y,150)))
        else:
            k_=ease(t,TE,TE+.3); x0=-1.0-a/2
            for i in range(3): X=x0+1.7*i; cyl((X,-2.3,zf-.05),(X,-2.3,zf-.05+.50*k_),.035,M('#ffffff',.4,0,1)); tag('%d m'%i,(X,-2.5,zf+.80),60,'#ffffff',k_)
            cyl((x0,-2.3,zf-.02),(x0+3.4*k_+.01,-2.3,zf-.02),.035,M('#ffffff',.4,0,1))
            if p>.02: arrow((x0,-2.35,zf+.32),(x0+3.4*p+.05,-2.35,zf+.32),bl,.09)
            k4_tags(t,(('일의 양 = 힘 × 이동 거리',TE+.25,TN-.02,0,4.75,'#ffffff',104),('10 N',TN+.05,99,f0[0]+.55,zf+1.96,K4F,104),('10 N × 2 m',TN+.45,99,0,4.85,'#ffffff',120),('= 20 J',TJ+.05,99,0,3.55,K4Y,160)))
        cam((-.25+.5*sm((t-s0(3))/10),-17.0,1.5),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 가방 들고 옆으로 걷기
        u=t-s0(5)+.25; k4_alley(t,zf); s=1.5; TU=CK4('드는 힘은'); TZ=CK4('드는 힘이 한'); x=lerp(-2.9,1.6,min(1,u/5.3)); bob=.03*math.sin(t*12); hz=zf+1.42+bob; hx_=x+.62
        k4_man(x,zf,s,t,((hx_,-1.15,hz),(x-.35-.2*math.sin(t*6),-.1,zf+1.75)),.06,walk=1,ph=t*6,c='#e08a2e'); bg=T_('k4bg','#2f7a5a','#45a077',3,.6,.85,0,.2); box((1.45,.55,.95),(hx_,-1.2,hz-.68),bg,.16); curve([(hx_-.34,-1.2,hz-.25),(hx_-.22,-1.2,hz-.02),(hx_+.22,-1.2,hz-.02),(hx_+.34,-1.2,hz-.25)],.05,M('#1f4f3c',.6)); jball((hx_,-1.62,hz-.66),.28,0,0)
        v=ease(t,TU,TU+.35); w=ease(t,TU+.95,TU+1.3)
        if v>.03: arrow((hx_+.95,-2.2,hz-.55),(hx_+.95,-2.2,hz-.55+1.9*v),rd,.12)
        if w>.03: arrow((hx_+.95,-2.2,hz-.55),(hx_+.95+1.75*w,-2.2,hz-.55),bl,.12)
        if w>.9: q=.32; curve([(hx_+.95+.14,-2.25,hz-.55+q+.14),(hx_+.95+q+.14,-2.25,hz-.55+q+.14),(hx_+.95+q+.14,-2.25,hz-.55+.14)],.035,M('#ffffff',.4,0,1.2))
        k4_tags(t,(('드는 힘',TU+.15,99,min(hx_+.95,3.9),hz+1.85,K4F,104),('이동',TU+1.1,99,min(hx_+2.1,4.4),hz-1.15,K4B,104),('힘과 이동이 수직!',TU+1.45,TZ-.02,0,4.75,'#ffffff',116),('드는 힘이 한 일 = 0',TZ+.35,99,0,4.75,K4Y,120)))
        cam((-.25+.5*sm(u/6),-17.0,1.5),(0,0,.1),56)
    else:                                                 # 예고 : 높이 들어 올린 추와 말뚝
        u=t-s0(6)+.3; k4_alley(t,zf); TQ=CK4('*에너지*를'); st=M('#e0a02c',.4,.4); h=zf+2.1+2.5*sm(u/1.6)
        for x in(-2.3,2.3): cyl((x,.3,zf),(x*.55,.3,zf+8.2),.13,st)
        cyl((-1.3,.3,zf+8.15),(1.3,.3,zf+8.15),.15,st); cyl((0,.3,h+1.5),(0,.3,zf+8.1),.04,M('#3a3f46',.5,.5)); ob('wt',lathe([(.001,0),(.95,0),(.98,.08),(.98,1.28),(.9,1.38),(.22,1.42),(.16,1.62),(.001,1.62)],M('#59636f',.35,.7),48),(0,-.2,h)); jball((0,-1.35,h+.68),.40,0,0); cyl((0,-.2,zf-.1),(0,-.2,zf+1.25),.30,T_('k4p','#8a5f38','#b28452',2,.7,.9,0,.2,8,None,(1,1,.2)))
        arrow((1.75,-1.2,zf+1.3),(1.75,-1.2,h+.1),bl,.09); k4_tags(t,(('높이',s0(6)+.35,99,2.75,lerp(zf+1.3,h,.5),K4B,112),('에너지는?',TQ+.1,99,-3.1,2.3,K4Y,112)))
        cam((-.25+.5*sm(u/3),-17.0,1.5),(0,0,.1),56)
SC['work4']=dict(f=work4)
