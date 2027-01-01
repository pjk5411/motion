# ================= 운동 3 자유 낙하 : 커다란 진공 실험실 =================
def v3_hall(t,zf=-3.2,sc=0,air=0,floor_=True,warm=1.0):    # 강철 갈비가 둘러싼 진공 실험실. sc : 떨어지는 만큼 벽이 위로 흐른다
    nolink((.010,.012,.018)); W_=T_('v3w','#2b333d','#4a5663',1.6,.35,.6,.75,.10,6); G_=M('#8a96a4',.28,.9); r=11.5
    arc=lambda z,rr=r:[(rr*math.sin(a),2+rr*math.cos(a)*.95,z) for a in np.linspace(-1.35,1.35,44)]
    n=44; A_=np.linspace(-1.45,1.45,n); vs=[(12*math.sin(a),2+12*math.cos(a)*.95,z) for z in(-16,18) for a in A_]; me=bpy.data.meshes.new('vw'); me.from_pydata(vs,[],[(i,i+1,n+i+1,n+i) for i in range(n-1)]); me.shade_smooth(); ob('vw',me,m=W_)
    st=2.15
    for i in range(-8,9):
        z=(i*st+sc)%(17*st)-8.5*st
        if floor_ and z<zf-.5: continue
        k=int(round((z-sc)/st))%2
        curve(arc(z),.26,G_)
        if k: curve(arc(z+st/2,11.35),.055,M((1,.50,.16),.4,0,round(6.5*warm,1)))
    for a in(-1.0,-.5,0,.5,1.0): curve([(11.2*math.sin(a),2+11.2*math.cos(a)*.95,z) for z in(-16,18)],.16,G_)
    if floor_:
        box((60,60,.4),(0,6,zf-.2),T_('v3f','#1b2129','#333d48',1.1,.12,.32,.6,.05,6),.02)
        for rr in(3.2,6.0): curve([(rr*math.cos(a),1.2+rr*math.sin(a),zf+.02) for a in np.linspace(0,6.2832,80)],.035,M((1,.50,.16),.4,0,3.2),True)
    if air>.02:
        rg=random.Random(5)
        for i in range(int(150*air)):
            x,y,z=rg.uniform(-5.6,5.6),rg.uniform(-2.6,4),rg.uniform(-9,9); z=(z+sc+.25*math.sin(t*1.3+i)+9)%18-9
            if not floor_ or z>zf+.1: ball((x+.25*math.sin(t*1.1+i*2),y,z),.052,M((.45,.78,1),.4,0,2.4))
    area((-6,-9,8),5,900,(.90,.95,1),(0,0,-.5)); area((6.5,-7,4),3.5,420,(1,.74,.48),(0,0,-.5)); area((0,5,9),5,700,(.55,.75,1),(0,1,-2))
def v3_feather(p,s=1.0,rot=(0,0,0),k=1.0):                 # 깃털 : 깃대와 가는 깃가지
    if 'v3fe' not in _s:
        V=[];F=[];rg=np.random.default_rng(4); n=120; sp=lambda u:np.array((lerp(-1.25,1.25,u),0,.26*(u-.45)**2-.06))
        for sd in(-1,1):
            for i in range(n):
                u=.14+.85*i/n; a=sp(u); L=(.74 if sd<0 else .60)*math.sin(min(1,(1-u)*2.6+.10)*math.pi/2)*min(1,(u-.08)/.16)*(1+.05*rg.normal()); th=lerp(1.0,.42,u)
                L*=(1-.35*math.exp(-((u-.42-.18*sd)/.016)**2)-.3*math.exp(-((u-.70+.05*sd)/.014)**2))
                pts=[a+np.array((math.cos(th-.35*q)*L*q,-.10*q*q,sd*math.sin(th-.35*q)*L*q)) for q in(0,.35,.7,1.0)]; w=np.array((.0085,0,0)); b=len(V)
                for j,q in enumerate(pts): h=1-.55*j/3; V+= [tuple(q-w*h),tuple(q+w*h)]
                F+=[(b+2*j,b+2*j+1,b+2*j+3,b+2*j+2) for j in range(3)]
        me=bpy.data.meshes.new('fe'); me.from_pydata(V,[],F); _s['v3fe']=me; me.use_fake_user=True; _s['v3sp']=sp
    e=bpy.data.objects.new('fe',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=rot; e.scale=(s,s,s); o=ob('fe',_s['v3fe'],parent=e); o.data.materials.clear(); o.data.materials.append(M((.93,.95,1.0),.75,0,round(.30*k,2)))
    sp=_s['v3sp']; curve([tuple(sp(u)) for u in np.linspace(-.10,1,16)],.022,M('#fff3dc',.5,0,.25),False,e); return e
def v3_iron(p,r,u=1,spin=0,az=0):                          # PARKTICLE 의 역할 : 쇠공 (u : 0 주황 공 → 1 쇠공)
    u=round(u*20)/20; c=tuple(round(lerp(a,b,u),3) for a,b in zip((.95,.155,.012),(.44,.48,.54))); e=bpy.data.objects.new('ir',None); S.collection.objects.link(e); e.location=p; e.rotation_euler=(0,spin,az)
    ob('ib',sph(r,mat('ib%.2f'%u,c,lerp(.20,.27,u),u,(1,.13,.01),.30*(1-u))),parent=e); q=ob('jr',None,parent=e); q.rotation_euler=(math.pi/2+.35,.25,0); curve([(r*1.004*math.cos(a),r*1.004*math.sin(a),0) for a in np.linspace(0,6.2832,73)[:-1]],r*.028,M((1,.52,.18),.4,0,4.4),True,q); engrave(e,r*1.05,onball(r)); return e
def v3_mag(x,z,on=1):                                      # 천장에서 내려온 전자석
    cyl((x,0,z+.42),(x,0,14),.10,M('#8a96a4',.3,.9)); cyl((x,0,z),(x,0,z+.50),.52,M('#b8292a',.35,.2)); cyl((x,0,z-.12),(x,0,z+.02),.56,M('#c4ccd6',.22,1))
    for i in range(4): curve([(x+.545*math.cos(a),.545*math.sin(a),z+.10+i*.10) for a in np.linspace(0,6.2832,40)],.035,M('#d07a2e',.3,.9),True)
    ball((x+.30,-.44,z+.42),.075,M((.2,1,.4) if on else (1,.12,.05),.4,0,6))
def v3_grip(x,z,op=0):                                     # 깃털 집게
    cyl((x,0,z+.40),(x,0,14),.08,M('#8a96a4',.3,.9)); box((.50,.34,.30),(x,0,z+.42),M('#4d5a68',.35,.6),.06)
    for s_ in(-1,1): box((.07,.20,.46),(x+s_*(.05+.20*op),0,z+.10),M('#c4ccd6',.25,1),.02,rot=(0,-s_*.35*op,0))
def v3_flut(t,z0,v): return .55*math.sin(t*3.6),z0-v*t+.10*math.cos(t*7.2),.42*math.sin(t*3.6+.6)      # 팔랑거림
def motion3(t):
    zf=-3.2; Z0=2.15; R_=.62
    if t<s0(2)-.2:
        T1=.80; b=s0(1)-.12; vac=ease(t,b,b+1.0); v3_hall(t,zf,0,1-vac); p0=(-1.55,-.2,zf+R_)
        r1=1.95; r2=b+1.45; q=opening(t,(-2.75,-6,1.15),.0128,p0,T1,R_); XB,XF=-1.55,1.55; top=Z0-.12-R_
        lift=ease(t,1.10,1.60); lift2=ease(t,b+.15,b+1.0); back=t>b
        if q: jball(q[0],q[1],q[2],0)
        else:
            if t<r1: h=abs(math.sin((t-T1)*7))*.22*math.exp(-4*(t-T1)); z=lerp(p0[2]+h,top,lift**2); u=ease(t,T1,T1+.35)
            elif not back: z=max(p0[2],top-16*(t-r1)**2); u=1; k=t-r1-math.sqrt((top-p0[2])/16); z+=(.16*abs(math.sin(k*9))*math.exp(-5*k) if k>0 else 0)
            elif t<r2: z=lerp(p0[2],top,lift2); u=1
            else: z=max(p0[2],top-9*(t-r2)**2); u=1; k=t-r2-math.sqrt((top-p0[2])/9); z+=(.12*abs(math.sin(k*9))*math.exp(-5*k) if k>0 else 0)
            v3_iron((XB,-.2,z),R_,u); puff((XB,-.2,z),R_*1.3,(t-T1)/.4)
            if back and t>r2: tr=t-r2
        FZ=top-.02; fzf=zf+.42
        if t<r1: v3_feather((XF,-.2,FZ),1.0,(0,.10,0)); fx=0
        elif not back: dx,z,ro=v3_flut(t-r1,FZ,1.05); v3_feather((XF+dx*.6,-.2,z),1.0,(0,ro,0))
        elif t<r2: d,z,ro=v3_flut(b-r1,FZ,1.05); v3_feather((lerp(XF+d*.6,XF,lift2),-.2,lerp(z,FZ,lift2)),1.0,(0,lerp(ro,.10,lift2),0))
        else: v3_feather((XF,-.2,max(fzf,FZ-9*(t-r2)**2)),1.0,(0,.10,0))
        v3_mag(XB,Z0,not(r1<t<b or t>r2)); v3_grip(XF,Z0-.55,1 if(r1<t<b+.6 or t>r2) else 0)
        k_=pop(t,b+.55)
        if k_: tag('공기 없음',(0,-2.4,3.05),92,'#8fe0ff',min(1,k_),max(.05,k_))
        k_=pop(t,r2+.80)
        if k_: tag('동시에!',(0,-2.4,-1.0),124,'#ffd60a',min(1,k_),max(.05,k_))
        elif r1+.45<t<b: k_=pop(t,r1+.45); tag('먼저!',(XB,-2.4,-1.35),92,'#ffd60a',min(1,k_),max(.05,k_))
        u=sm(t/s0(2)); cam((-.5+1.0*u,-17.2,.2),(0,0,-.30),52,.6)
    elif t<s0(3)-.3:                                     # 공기 중 : 공기 저항은 떨어지는 반대쪽으로
        a=s0(2); w=t-a+.2; v3_hall(t,0,0,0,False,.8); XB,XF=-2.0,2.0; zb=1.05+.05*math.sin(t*2); ro=.30*math.sin(t*3.2); zz=1.05+.10*math.cos(t*6.4)
        box((.10,.5,30),(0,.4,0),M('#6b7785',.3,.9),.02); rg=random.Random(8)
        for i in range(150):                              # 떨어지는 만큼 공기가 위로 스친다 : 쇠공 쪽은 빠르게, 깃털 쪽은 천천히
            L_=i%2; x=rg.uniform(.35,4.6)*(-1 if L_ else 1); y=rg.uniform(-1.2,3); z0_=rg.uniform(0,18); vv=(8.5 if L_ else 1.6); z=(z0_+vv*w)%18-9; c=XB if L_ else XF; dx=x-c; rr=math.hypot(dx,z-1.05)
            if rr<1.25: x=c+math.copysign(max(abs(dx),1.0*math.sqrt(max(0,1-((z-1.05)/1.25)**2))+.1),dx)
            m=M((.45,.78,1),.4,0,2.2)
            cyl((x,y,z-(.42 if L_ else .10)),(x,y,z),.030,m,n=6)
        v3_iron((XB,0,zb),.95,1,0); v3_feather((XF+.18*math.sin(t*3.2),0,zz),1.15,(0,ro,0))
        g=ease(t,a+.25,a+.65); g2=ease(t,a+1.55,a+2.1); RD=M((.95,.030,.018),.4,0,1.1); OR=M((1,.80,.10),.4,0,.9)
        if g>.03: arrow((XB,-1.15,zb-.75),(XB,-1.15,zb-.75-2.55*g),RD,.15); arrow((XF,-1.15,zz-.35),(XF,-1.15,zz-.35-1.10*g),RD,.11)
        if g2>.03: arrow((XB,-1.15,zb+.90),(XB,-1.15,zb+.90+.62*g2),OR,.11); arrow((XF,-1.15,zz+.40),(XF,-1.15,zz+.40+1.02*g2),OR,.11)
        k_=pop(t,a+.55); al=1-ease(t,a+4.2,a+4.35)
        if k_: tag('중력',(XB,-2.4,-3.05),92,'#ff8a78',min(1,k_),max(.05,k_)); tag('중력',(XF,-2.4,-1.35),92,'#ff8a78',min(1,k_),max(.05,k_))
        k_=pop(t,a+2.0)
        if k_: tag('공기 저항',(0,-2.4,3.75),112,'#ffd60a',min(1,k_),max(.05,k_))
        k_=pop(t,a+5.2)
        if k_: tag('천천히',(XF,-2.4,-2.75),92,'#ffffff',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/6.8),-17.2,.4),(0,0,.0),52,.6)
    elif t<s0(4)-.3:                                     # 진공 : 중력만 받아 함께 떨어진다
        a=s0(3); w=t-a+.3; v3_hall(t,0,1.9*w*w,0,False); XB,XF=-1.75,1.75; z=1.15+.06*math.sin(t*1.7); v3_iron((XB,0,z),.95,1,0); v3_feather((XF,0,z),1.15,(0,.08,0)); g=ease(t,a+1.0,a+1.45); RD=M((.95,.030,.018),.4,0,1.1); rg=random.Random(4)
        if g>.03: arrow((XB,-1.15,z-.75),(XB,-1.15,z-.75-2.55*g),RD,.15); arrow((XF,-1.15,z-.35),(XF,-1.15,z-.35-1.10*g),RD,.11)
        k_=pop(t,a+.15)
        if k_: tag('진공',(0,-2.4,3.75),112,'#8fe0ff',min(1,k_)*(1-ease(t,a+2.45,a+2.6)),max(.05,k_))
        k_=pop(t,a+1.35)
        if k_: tag('중력',(XB,-2.4,-2.95),92,'#ff8a78',min(1,k_),max(.05,k_)); tag('중력',(XF,-2.4,-1.35),92,'#ff8a78',min(1,k_),max(.05,k_))
        k_=pop(t,a+2.70)
        if k_: tag('자유 낙하',(0,-2.4,3.75),130,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/4.3),-17.2,.4),(0,0,.0),52,.6)
    elif t<s0(5)-.3:                                     # 1초마다 9.8 m/s 씩
        a=s0(4); w=t-a+.3; v3_hall(t,-9,0,0,False,.8); n=max(0,min(3,(w-.25)/.92)); X=-2.55; Z=lambda s:3.95-7.0*(s/3)**2; r=.38; BL=M((1,.42,.01),.45,0,.75)
        box((.12,.12,8.6),(-3.55,.4,.35),M('#c4ccd6',.3,.8),.02)
        for i in range(4):
            box((.42,.10,.05),(-3.40,.2,Z(i)),M('#ffffff',.4,0,1.0),.01)
            if n>=i-.02:
                if n>i+.12 or i==3 and n>=3:
                    ob('gh',sph(r,clear((.62,.70,.80),.5,.10,(.6,.75,1))),(X,.3,Z(i)))
                k_=min(1,max(0,(n-i)*4)) if i<3 else pop(w,.25+.92*3)
                if k_>.05: tag(('0 m/s','9.8 m/s','19.6 m/s','29.4 m/s')[i],(X+(1.85 if i==0 else 2.35),-1.2,Z(i)),78,'#9fd3ff' if i else '#ffffff',min(1,k_),1); tag('%d초'%i,(-4.32,-1.2,Z(i)),66,'#ffffff',min(1,k_),1)
        for i in range(3):                                   # 공과 공 사이 : 1초 동안 떨어진 거리. 점점 길어진다
            if n>i+.02: cyl((X,.3,Z(i)-.02),(X,.3,Z(min(n,i+1))+.02),.085,BL); cyl((X-.20,.3,Z(i)),(X+.20,.3,Z(i)),.045,BL)
        v3_iron((X,-.2,Z(n)),r,1,0)
        k_=pop(t,a+1.55)
        if k_: tag('1초마다 +9.8 m/s',(1.45,-2.0,-1.35),92,'#ffd60a',min(1,k_),max(.05,k_))
        cam((.25*math.sin(t*.5),-17.2,.4),(0,0,.0),52,.7)
    elif t<s0(6)-.3:                                     # 무거워도 가벼워도 동시에
        a=s0(5); w=t-a+.3; v3_hall(t,zf,0,0); r0=a+1.15; X=(-2.55,0,2.55); top=2.55; f=lambda h:max(h,top-8.2*max(0,t-r0)**2); v3_iron((X[0],-.2,f(zf+.66)),.66,1,0); T_('v3wd','#7a4a20','#c08a4a',3,.4,.7,0,.25,8,None,(1,1,5)); ball((X[1],-.2,f(zf+.66)),.66,_m[('T','v3wd')]); v3_feather((X[2],-.2,f(zf+.40)),.95,(0,.08,0))
        hit=r0+math.sqrt((top-zf-.6)/8.2)
        for x in X:
            u=(t-hit)/.6
            if 0<u<1: curve([(x+(.5+1.2*u)*math.cos(b),-.2+(.5+1.2*u)*math.sin(b),zf+.05) for b in np.linspace(0,6.2832,48)],.05*(1-u)+.004,M((1,.62,.2),.4,0,round(6*(1-u),1)),True)
        v3_mag(X[0],top+.78,t<r0); v3_grip(X[1],top+.72,t>r0); v3_grip(X[2],top-.42,t>r0)
        for x,n,c in zip(X,('쇠공','나무공','깃털'),('#ffffff',)*3): tag(n,(x,-2.0,-.55 if t<r0 else 3.95),76,c,ease(t,a-.1,a+.1) if t<r0 else 0)
        k_=pop(t,hit+.12)
        if k_: tag('동시에 도착!',(0,-2.4,.55),124,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(w/3.6),-17.2,.4),(0,0,-.05),52,.6)
    else:                                                # 예고 : 가방을 들고 가만히
        u=t-s0(6)+.3; v3_hall(t,zf,0,0,True,.8); s_=.012*math.sin(t*2.4); x=.55; C=T_('v3bg','#1c4a8c','#2d6fc0',5,.6,.85,0,.3,8); C2=M('#14305c',.7); z=-1.05+s_
        box((2.7,1.25,2.35),(x,0,z),C,.42); box((2.0,.42,1.15),(x,-.70,z-.45),C,.22); box((1.9,.04,.07),(x,-.925,z-.02),M('#e8b04a',.3,.9),.01); box((2.72,1.27,.10),(x,0,z+.45),C2,.04)
        curve([(x+.86*(1 if math.cos(b)>0 else -1)*abs(math.cos(b))**.5,0,z+1.12+.62*abs(math.sin(b))**.5) for b in np.linspace(0,math.pi,48)],.10,C2)   # 위가 납작한 손잡이
        K=19.0                                            # 손잡이를 감아쥔 오른손 (사람 모형)
        if 'v3h' not in _s: _s['v3h']=hu_pose({'upperarm01.R':(.10,.10,-1),'lowerarm01.R':(-.06,.03,-1)},{'R':((0,0,-1),(.15,-1,.12))},{'R':((1.2,1.15,1.1,1.08),0,1)})
        Y_,J_=_s['v3h']; g_=np.mean([J_('finger%d-%d.R'%(a,b)) for a in(3,4) for b in(1,2,3)]+[J_('finger%d-3.R'%a,1) for a in(3,4)],0)*K; o_=np.array([x+.08,0,z+1.74])-g_; hu_mesh(Y_,hu_skin(),o_,K,hu_part(),1); hu_sleeve(J_('wrist.R')*K+o_,J_('lowerarm01.R')*K+o_,T_('v3sl','#6b2f3a','#8c4250',7,.8,.95,0,.4),.72)
        X=roll(-6.2,-2.65,u,.1,1.5,.62); jball((X[0],-1.3,zf+.62),.62,X[1],0); k_=pop(u,.3+3.0)
        if k_: tag('일?',(-2.35,-2.0,.95),190,'#ffd60a',min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/4.5),-17.2,.2),(0,0,-.05),52,.6)
SC['motion3']=dict(f=motion3)
