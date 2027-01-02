# ================= 식물 3 식물의 호흡 : 밤의 유리 온실. PARKTICLE 은 식물이 쓰는 산소 =================
B3Y='#ffd60a'; B3O=(.16,.62,1); B3C=(.62,.44,.80)
def CR(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def b3_sky(k,key):                                         # 밤 0 ~ 낮 1
    k=round(k,2); mx=lambda a,b:tuple(lerp(p,q,k) for p,q in zip(a,b))
    def f(A,L): r=ramp(A,L,zfac(A,L,-6,12),((0,mx((.035,.085,.16),(.62,.86,.95))),(.5,mx((.014,.035,.11),(.28,.62,.92))),(1,mx((.005,.010,.05),(.08,.33,.74))))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.9; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,24,-30),(60,24,-30),(60,24,40),(-60,24,40)],emi('%s%.2f'%(key,k),f))
def b3_room(t,zf=-3.2,k=1.0,day=0):                        # 온실 : 창틀, 밤하늘, 화분, 나무 탁자
    nolink((.05,.09,.13) if day<.5 else (.30,.42,.46)); b3_sky(day,'b3sky'); fr=M('#20433f' if day<.5 else '#4f8a80',.5)
    for x in(-7.5,-4.5,-1.5,1.5,4.5,7.5): box((.14,.16,22),(x,8,4),fr,.02)
    for z in(-1.0,2.4,5.8,9.2): box((20,.16,.12),(0,8,z),fr,.02)
    if day<.5:
        ball((9.0,20,6.0),1.0,M((1,.95,.78),.5,0,1.5)); rg=random.Random(6); [ball((rg.uniform(-11,11),22,rg.uniform(-1,13)),rg.uniform(.03,.075),M((1,1,.95),.5,0,2.2)) for _ in range(70)]
    gr=T_('b3l','#123a22','#256a38',2.5,.5,.7,0,.2)
    for i,(x,h) in enumerate(((-7.0,3.0),(-5.6,2.0),(5.9,2.3),(7.2,3.2))):
        for j in range(9): a=j*.7+i; l6_leaf((x,6.8,zf+.2),(x+1.5*math.cos(a),6.8,zf+.2+h*(.55+.45*abs(math.sin(a*1.7)))),.30,gr)
    box((44,9,.5),(0,2.4,zf-.25),T_('b3t','#5c3d27','#86603f',1.1,.4,.6,0,.10,8,None,(.25,2.2,1)),.08); box((44,.3,14),(0,-2.05,zf-7.4),T_('b3u','#33241a','#4a3424',1,.5,.7,0,.1,6,None,(1.6,1,.25)),.05)
    area((-6,-9,8),5,(360+420*day)*k,(1,.93,.84),(0,0,-1)); area((7,-6,6),5,(260+120*day)*k,(.62,.76,1),(0,0,-1)); area((0,5,8),5,300*k,(.55,.78,1) if day<.5 else (1,1,.9),(0,1,-1))
def b3_pot(p,s,t,flower=0):                                # 화분에 심은 식물
    x,y,z=p; ob('pt',lathe([(.001,0),(.62,0),(.82,.98),(.94,.98),(.94,1.20),(.82,1.20),(.80,1.05),(.001,1.05)],T_('b3p','#a9512c','#cf7444',2,.7,.85,0,.1),48),p).scale=(s,)*3; ball((x,y,z+1.05*s),1,T_('b3s','#2f1d12','#553722',6,.9,1,0,.6)).scale=(.80*s,.80*s,.10*s); l6_sprout((x,y,z+1.05*s),s,t)
    if flower: b3_flower((x+.05*math.sin(t*1.3)*s,y-.1,z+3.85*s),.55*s)
def b3_flower(p,s):
    for i in range(8): a=i*math.pi/4; o=ball((p[0]+.55*s*math.cos(a),p[1],p[2]+.55*s*math.sin(a)),1,M('#ff8fb8',.5)); o.scale=(.42*s,.12*s,.24*s); o.rotation_euler=(0,-a,0)
    ball((p[0],p[1]-.08*s,p[2]),.32*s,M('#ffd23e',.6),(1,.6,1))
def b3_jar(x,y,z,r,h):                                     # 밀폐 유리 종
    gl=M((.70,.92,1),.1,0,.55); cyl((x,y,z),(x,y,z+.16),r*1.10,M('#cdd6dc',.3,.6),n=72); top=[(r*math.cos(a),h-r*.55+r*.55*math.sin(a)) for a in np.linspace(0,math.pi,40)]
    curve([(x+r,y,z+.16)]+[(x+a,y,z+b) for a,b in top]+[(x-r,y,z+.16)],.05,gl); curve([(x+r*math.cos(a),y+r*math.sin(a),z+.20) for a in np.linspace(0,6.2832,60)[:-1]],.04,gl,True); ball((x,y,z+h+.16),.17,gl); curve([(x-r*.78,y-.5*r,z+h*.35),(x-r*.80,y-.5*r,z+h*.55),(x-r*.74,y-.5*r,z+h*.74)],.035,M((1,1,1),.2,0,.8))
def b3_gas(p,r,k): ball(p,r,M(B3O if k=='o' else B3C,.25,0,.75 if k=='o' else .55))
def b3_bar(x,y,z,h,v,c):                                   # 산소 막대
    box((.62,.12,h+.14),(x,y,z+h/2),M('#0c1a26',.5),.04); box((.46,.10,max(.02,h*v)),(x,y-.08,z+h*v/2),M(c,.4,0,1.1),.01)
def b3_flask(x,y,z,t,live,T_):                             # 보온병 단면 : 콩
    st=M('#aeb9c4',.25,.85); P=[(-1.15,0),(-1.15,2.9),(-.75,3.4),(-.75,3.8)]; Q=[(-.95,.20),(-.95,2.85),(-.58,3.3),(-.58,3.8)]
    slab([(x+a,z+b) for a,b in [(-1.15,0),(1.15,0),(1.15,2.9),(.75,3.4),(.75,3.8),(-.75,3.8),(-.75,3.4),(-1.15,2.9)]],y+.55,.08,M((.06,.10,.14),.5),.01)
    for sg in(-1,1): curve([(x+sg*-a,y,z+b) for a,b in P],.075,st); curve([(x+sg*-a,y,z+b) for a,b in Q],.045,st)
    curve([(x-1.15,y,z),(x+1.15,y,z)],.075,st); curve([(x-.95,y,z+.20),(x+.95,y,z+.20)],.045,st); ball((x,y,z+3.85),.62,M('#e9eef2',.9),(1,.8,.42)); rg=random.Random(4); n=0
    for r in range(5):
        for c in range(5 if r%2 else 4):
            px=x+(c-(2 if r%2 else 1.5))*.40; pz=z+.45+r*.34; o=ball((px,y+.05*rg.uniform(-1,1),pz),.20,M('#d9b45a' if live else '#a98a5c',.5),(1.1,.9,.9)); n+=1
            if live: w=.05*math.sin(t*3+n); curve([(px+.1,y-.12,pz+.1),(px+.24+w,y-.16,pz+.17),(px+.25+w,y-.16,pz+.32)],.035,M('#f2f5d8',.5))
    gl=M((.85,.95,1),.15,0,.4); cyl((x,y-.28,z+2.0),(x,y-.28,z+5.3),.11,gl); ball((x,y-.30,z+2.0),.19,M((1,.10,.06),.3,0,.9)); cyl((x,y-.33,z+2.0),(x,y-.33,z+4.1+1.0*T_),.075,M((1,.10,.06),.3,0,.9))
def plant3(t):
    zf=-3.2
    if t<s0(2)-.2:                                        # 빛 없는 상자 : 식물이 든 병과 빈 병
        T1=.84; b3_room(t,zf,.95); TD=CR('*산소*가'); d=ease(t,TD-.1,s0(1)+.9); rg=random.Random(2); xs=(-2.25,2.25); R_=.19
        for j,x in enumerate(xs): b3_jar(x,-.3,zf,1.85,4.75)
        b3_pot((xs[0],-.3,zf+.16),.98,t); tgt=(xs[0]+.95,-1.5,zf+3.0); q=opening(t,(-2.35,-6,2.72),.0128,tgt,T1,.27)
        for j,x in enumerate(xs):
            for i in range(20):
                a=rg.uniform(-1.45,1.45); b=rg.uniform(.6,4.0); ph=rg.uniform(0,6.28); px=x+a*.95+.16*math.sin(t*1.5+ph); pz=zf+b+.16*math.cos(t*1.3+ph*2); pz=min(pz,zf+4.1-.25*abs(a)); py=-1.35
                if j==0 and i<12:                         # 차례로 잎으로 들어가 줄어든다
                    v=max(0,min(1,(d*1.25-i/12)/.25)); lx,lz=xs[0]+(.5 if a>0 else -.5),zf+2.3+.25*(i%3); px,pz=lerp(px,lx,v),lerp(pz,lz,v)
                    if v>=.98: continue
                    b3_gas((px,py,pz),R_*(1-.7*v),'o')
                else: b3_gas((px,py,pz),R_,'o')
        if q: jball(q[0],q[1],q[2],0)
        else: f=t-T1; jball((tgt[0]+.12*math.sin(f*1.7),tgt[1]-.25,tgt[2]+.14*math.sin(f*2.1)),.27,0,0)
        puff((tgt[0],tgt[1]-.4,tgt[2]),.5,(t-T1)/.5)
        for x,v,nm in((xs[0],1-.58*d,'식물'),(xs[1],1,'빈 병')):
            b3_bar(x+(-1.55 if x<0 else 1.55)*.0+(-2.35 if x<0 else 2.35)*.0,-3.0,zf-.0,0.01,0,B3O) if False else None
            tag(nm,(x,-2.6,zf+.22),72,'#ffffff',ease(t,.5,.8)); tag('산소 %s'%('↓' if x<0 else '그대로'),(x,-2.6,zf+5.45),92,'#8fd0ff' if x>0 else B3Y,ease(t,TD+.35,TD+.6))
        k_=pop(t,s0(1)+.45)
        if k_: tag('누가?',(0,-2.8,zf+2.3),130,B3Y,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(t/5.5),-17.0,1.6),(0,0,-.1),56)
    elif t<s0(3)-.2:                                      # 식물이 산소를 받아들이고 이산화 탄소를 내보낸다
        u=t-s0(2)+.2; b3_room(t,zf,1.0); TO=CR('*산소*를 받'); TC=CR('*이산화'); TB=CR('식물도 *숨'); br=1+.018*math.sin(t*3.4)*(t>TB-.2); b3_pot((0,0,zf),1.52*br,t); L_=[(-1.55,zf+3.1),(1.60,zf+3.1),(-1.3,zf+4.2),(1.35,zf+4.1)]
        for k,T0,n in(('o',TO-.35,10),('c',TC-.1,9)):
            for i in range(n):
                lx,lz=L_[i%4]; sg=-1 if lx<0 else 1; per=2.3; f=t-T0-i*.23; 
                if f<0: continue
                v=(f%per)/per; far=(sg*(4.9+.3*(i%3)),lz+((i*37)%7-3)*.28+(.7 if k=='o' else -.5)); near=(lx,lz); a,b=(far,near) if k=='o' else (near,far); w=v if k=='c' else v; px,pz=lerp(a[0],b[0],w),lerp(a[1],b[1],w)+.18*math.sin(v*6+i); s_=min(1,(1-v)*5,v*5+.1)
                if k=='o' and i==1: jball((px,-1.9,pz),.30*max(.1,s_),f*3,0)
                else: b3_gas((px,-1.5,pz),.20*max(.05,s_),k)
        for nm,T,T_e,x,z,c,s_ in(('범인은 식물!',s0(2)+.15,TO-.05,0,4.45,B3Y,124),('산소',TO+.1,99,-3.4,zf+6.1,'#8fd0ff',100),('이산화 탄소',TC+.1,99,3.05,zf+1.55,'#d9b8ff',84),('식물의 호흡',TB+.25,99,0,4.45,B3Y,124)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.6,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.25+.5*sm(u/6),-17.0,1.4),(0,0,.1),56)
    elif t<s0(4)-.2:                                      # 세포 속 마이토콘드리아
        u=t-s0(3)+.2; nolink((.10,.22,.16)); TS=CR('*산소*로'); TE=CR('살아갈'); TH=CR('이게 *호')
        def f(A,L): r=ramp(A,L,zfac(A,L,-9,9),((0,(.010,.070,.050)),(.5,(.035,.25,.15)),(1,(.010,.085,.065)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.85; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
        quad([(-30,7,-20),(30,7,-20),(30,7,20),(-30,7,20)],emi('b3c',f)); wl=M('#9fd45a',.5,0,.25); curve([(a,3.0,b) for a,b in rrect(0,.25,9.6,8.0,1.1)],.17,wl,True); ball((-3.2,2.2,2.9),.95,M('#7f6fc4',.5,0,.15),(1,.5,1)); rg=random.Random(8)
        for x,z in((3.3,3.0),(3.6,-2.6),(-3.5,-2.7)): ball((x,2.3,z),.72,M('#3f9a3a',.5,0,.12),(1.2,.4,.7))
        cx,cz=0,.25; a_,b_=2.75,1.55; E_=[(cx+a_*math.cos(a),cz+b_*math.sin(a)) for a in np.linspace(0,2*math.pi,73)[:-1]]; slab(E_,.5,.10,M((.62,.20,.10),.5,0,.10),.03); curve([(a,-.05,b) for a,b in E_],.13,M('#ff9a6b',.4,0,.2),True)
        for i in range(5): x=cx-1.8+i*.9; h=b_*math.sqrt(max(0,1-((x-cx)/a_)**2)); sg=1 if i%2 else -1; curve([(x-.16,-.05,cz+sg*h*.97),(x-.16,-.05,cz-sg*h*.30),(x,-.05,cz-sg*h*.50),(x+.16,-.05,cz-sg*h*.30),(x+.16,-.05,cz+sg*h*.97)],.06,M('#ff9a6b',.4,0,.2))
        go=ease(t,TS-.1,TE-.1); ox=lerp(-5.9,cx-.55,go); oz=cz+.15+.9*math.sin(go*3.1); 
        if t<TE+.1: jball((ox,-1.1,oz),.36*(1-ease(t,TE-.05,TE+.1)),go*6,0)
        for i in range(5): v=go-.12*(i+1); (b3_gas((lerp(-5.9,cx-.6+.2*i,max(0,v)),-.9,cz+.15+.9*math.sin(max(0,v)*3.1+.2*i)-.3+.16*i),.20*(1-ease(t,TE-.05,TE+.1)),'o') if v>0 and t<TE+.1 else None)
        gx=lerp(5.9,cx+.65,go); br=ease(t,TE-.1,TE+.35)
        for i in range(6):                                # 포도당 : 여섯 조각이 분해된다
            a=i*math.pi/3+.5; r=.48+1.6*br; s_=1-br
            if s_>.05: ball((gx+r*math.cos(a),-1.0,cz-.15+r*math.sin(a)),.25*s_,M('#f6ead0',.4,0,.25))
        if br<.9: curve([(gx+.48*math.cos(i*math.pi/3+.5),-.95,cz-.15+.48*math.sin(i*math.pi/3+.5)) for i in range(6)],.07*(1-br)+.002,M('#d7bd8c',.5),True)
        if t>TE:
            f=t-TE
            for i in range(12):                           # 이산화 탄소와 물이 나간다
                v=((f-i*.16)/1.9) if f>i*.16 else -1
                if v<0: continue
                v%=1; sg=1 if i%2 else -1; px=cx+sg*(.6+5.0*v); pz=cz+(-1.0 if i%4<2 else 1.0)*v*1.6; (b3_gas((px,-1.0,pz),.19,'c') if i%2 else ball((px,-1.0,pz),.17,M((.10,.75,.95),.15,0,.5)))
            g=.75+.25*math.sin(t*7); ball((cx,-.9,cz),.50*ease(f,0,.3)*(1+.10*math.sin(t*9)),M((1,.78,.10),.4,0,3))
            for i in range(12): a=i*math.pi/6+t*.5; r0,r1=.75,1.05+.28*g*(1+(i%2)); curve([(cx+r0*math.cos(a),-.9,cz+r0*math.sin(a)),(cx+r1*math.cos(a),-.9,cz+r1*math.sin(a))],.04,M((1,.82,.20),.4,0,2.2))
            plight((cx,-3,cz),90*ease(f,0,.3),(1,.75,.3))
        k_=ease(t,TS+.15,TS+.4)*(1-ease(t,TE-.25,TE-.1)); 
        if k_>.03: tag('산소',(max(-3.9,ox),-2.4,cz-1.15),84,'#8fd0ff',k_); tag('양분',(min(3.9,gx),-2.4,cz-1.15),84,'#f6ead0',k_)
        for nm,T,T_e,x,z,c,s_ in(('세포 속',s0(3)+.1,TS,0,4.35+.35,'#ffffff',110),('에너지!',TE+.15,TH,0,4.7,B3Y,140),('이산화 탄소',TE+.6,99,2.9,-2.35,'#d9b8ff',72),('물',TE+.6,99,-2.9,-2.35,'#8fe6ff',80),('호흡',TH+.05,99,0,4.7,B3Y,160)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.4,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.2+.4*sm(u/5),-17.0,.6),(0,0,.1),56)
    elif t<s0(5)-.25:                                     # 뿌리도 꽃도, 낮에도 밤에도
        u=t-s0(4)+.2; TR=CR('*뿌리*도'); TD=CR('*낮*에도'); day=1-ease(t,TD+.45,TD+1.05); nolink((.30,.42,.50) if day>.5 else (.06,.10,.17)); b3_sky(day,'b3s2'); sx=lerp(3.2,7.5,1-day); ball((sx,20,8.0+2*day-1),1.3,M((1,.85,.35),.5,0,2.2)) if day>.02 else None
        if day<.98: ball((lerp(-7,3.2,1-day),20,8.0),1.05,M((1,.95,.78),.5,0,1.5)); rg=random.Random(6); [ball((rg.uniform(-11,11),22,rg.uniform(1,13)),rg.uniform(.03,.075)*(1-day),M((1,1,.95),.5,0,2.2)) for _ in range(60)]
        zg=-.85; so=T_('b3e','#4a2e1b','#6f4a2e',2.5,.85,.95,0,.4,8); box((44,4,14),(0,1.0,zg-7),so,.02); grid(-30,30,np.linspace(-1,22,40),120,lambda x,y:zg+.03+np.clip((np.asarray(y)+1)/4,0,1)*(.06*np.sin(x*1.3+y)+.10*np.sin(y*.6)),T_('b3g','#3f7a2c','#6da83e',1.6,.8,.95,0,.4,8)); rg=random.Random(3)
        for i in range(34): o=ball((rg.uniform(-5.6,5.6),-1.03,rg.uniform(-4.0,zg-.3)),rg.uniform(.06,.16),M(('#8a6a4c','#38241a','#a07c5a')[i%3],.8)); o.scale=(1.3,.5,.9)
        l6_sprout((0,-.9,zg),1.45,t); b3_flower((.05*math.sin(t*1.3)*1.45,-1.25,zg+4.25),.80); rt=M('#e6d3a8',.6)
        for a,l in((-1.25,2.6),(-.75,2.9),(-.25,2.9),(.25,3.0),(.75,2.9),(1.25,2.6)):
            C=[(a*1.5*v+.12*math.sin(v*7+a*3),-1.12,zg-l*v*(1-.12*abs(a))) for v in np.linspace(0,1,16)]; curve(C,.075,rt)
            for v in(5,8,11): p=C[v]; sg=1 if a>0 else -1; curve([p,(p[0]+sg*.28,p[1],p[2]-.20),(p[0]+sg*.42,p[1],p[2]-.50)],.032,rt)
        area((-6,-9,8),5,330+450*day,(1,.95,.86),(0,0,-1)); area((7,-7,5),5,260,(.70,.82,1),(0,0,-1))
        spots=[((-1.0,zg+1.75),s0(4)+.1),((1.0,zg-1.5),TR+.0),((.0,zg+4.25),TR+.30)]
        for j,((px,pz),T) in enumerate(spots):
            if t<T: continue
            sg=-1 if j==0 else 1
            for i in range(4):
                v=((t-T)/1.3+i/4)%1; x0=px+sg*(2.7-2.2*v); zz=pz+.10*math.sin(v*6+i); s_=min(1,v*5,(1-v)*5)
                if j==1 and i==0: jball((x0,-1.9,zz+.18),.27*max(.1,s_),v*6,0)
                else: b3_gas((x0,-1.8,zz+.18),.17*max(.1,s_),'o')
                x1=px+sg*(.5+2.2*v); b3_gas((x1,-1.8,zz-.32),.14*max(.1,s_),'c')
        for nm,T,x,z,c,s_ in(('잎',s0(4)+.1,-2.9,zg+2.55,'#ffffff',100),('뿌리',TR,3.1,zg-.65,'#ffffff',100),('꽃',TR+.3,-1.7,zg+4.6,'#ffffff',100)):
            k_=pop(t,T)
            if k_: tag(nm,(x,-2.4,z),s_,c,min(1,k_),max(.05,k_))
        k_=pop(t,TD)
        if k_: tag('낮에도',(-2.2,-2.4,5.15),112,B3Y,min(1,k_),max(.05,k_))
        k_=pop(t,TD+.5)
        if k_: tag('밤에도',(2.2,-2.4,5.15),112,'#a9c4ff',min(1,k_),max(.05,k_))
        cam((-.2+.4*sm(u/4),-17.0,1.2),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 싹 트는 콩과 삶은 콩
        u=t-s0(5)+.25; b3_room(t,zf,1.1); TW=CR('점점 *따'); w=ease(t,TW-.9,TW+.9); b3_flask(-2.3,-.8,zf,t,1,w); b3_flask(2.3,-.8,zf,t,0,0)
        if w>.1:
            for i in range(3): x=-3.15+i*.85; curve([(x+.12*math.sin(v*6+t*3+i),-2.0,zf+4.5+v*1.0*w) for v in np.linspace(0,1,14)],.04,M((1,.45,.12),.4,0,1.6)) if i!=1 else None
            plight((-2.3,-2.4,zf+1.4),34*w,(1,.5,.15))
        jball((0,-2.0,zf+.34),.34,0,0)
        for nm,T,x,z,c,s_ in(('싹 트는 콩',s0(5)+.15,-2.3,zf+.02,'#ffffff',76),('삶은 콩',s0(5)+.35,2.3,zf+.02,'#ffffff',76),('온도 ↑',TW+.1,-2.3,zf+6.3,'#ffa060',112),('그대로',TW+.3,2.3,zf+6.3,'#b8d4e8',96)):
            k_=pop(t,T)
            if k_: tag(nm,(x,-2.6,z),s_,c,min(1,k_),max(.05,k_))
        k_=pop(t,TW+.75)
        if k_: tag('에너지 일부가 열로!',(0,-2.6,zf+7.75),92,B3Y,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/4),-17.0,1.6),(0,0,.0),56)
    else:                                                 # 예고 : 낮의 식물, 기체는 어느 쪽으로
        u=t-s0(6)+.3; b3_room(t,zf,.9,1); ball((-8.2,20,5.6),1.4,M((1,.84,.32),.5,0,2.4)); b3_pot((0,0,zf),1.45,t); TQ=CR('기체는'); k_=ease(t,TQ-.1,TQ+.2); mo=M(B3O,.4,0,1.0); mc=M(B3C,.4,0,.9); sw=.5+.5*math.sin(t*4)
        for sg in(-1,1):
            for z,m,d in((zf+4.3,mo,1),(zf+2.5,mc,-1)):
                if k_>.03: a,b=sg*2.2,sg*(2.2+1.7*k_); arrow((a,-1.8,z),(b,-1.8,z),m,.12); arrow((b,-1.8,z),(a,-1.8,z),m,.12)
        v=ease(u,.3,1.4); jball((lerp(-5.6,-2.1,v),-2.3,zf+.34),.34,lerp(-9,0,v),0); tag('광합성 + 호흡',(0,-2.5,4.7),104,'#ffffff',ease(u,1.3,1.6)); k_=pop(t,TQ+.35)
        if k_: tag('?',(2.2,-2.5,zf+1.1),190,B3Y,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/4.5),-17.0,1.6),(0,0,.0),56)
SC['plant3']=dict(f=plant3)
