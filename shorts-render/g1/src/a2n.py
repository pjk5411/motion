# ================= 동물 2 침과 소화 : 밥상과 입속. PARKTICLE 은 녹말 사슬의 포도당 =================
A2Y='#ffd60a'
def CQ(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def a2_room(zf=-3.2,k=1.0):                                # 따뜻한 부엌
    nolink((.27,.27,.20)); box((44,.3,40),(0,8,6),T_('a2w','#7fa68c','#98bda2',.7,.75,.9,0,.06),.02); box((44,6.5,.5),(0,-.2,zf-.25),T_('a2t','#7c4524','#ab6a3a',1.1,.35,.55,0,.10,8,None,(.25,2.2,1)),.10); box((44,.3,14),(0,-3.1,zf-7.4),T_('a2u','#5c321a','#7d4828',1,.5,.7,0,.1,6,None,(1.6,1,.25)),.05)
    box((44,.5,.22),(0,7.3,5.0),M('#7a4526',.5),.04)
    for i,(c,h) in enumerate((('#f4efe4',1.2),('#4f8f83',.9),('#d8553f',1.4),('#f4efe4',.8),('#e9b949',1.1),('#4f8f83',1.3),('#d8553f',.9),('#f4efe4',1.2))): x=-6.6+i*1.9; ob('jr',lathe([(.001,0),(.42,0),(.55,h*.45),(.45,h*.85),(.30,h*.9),(.34,h),(.001,h)],M(c,.3),40),(x,7.2,5.11))
    area((-6,-9,9),5,800*k,(1,.92,.80),(0,0,-1)); area((7,-7,4),4,330*k,(1,.85,.74),(0,0,-1)); area((0,5,9),5,380*k,(1,.78,.55),(0,2,-1))
def a2_bowl(x,y,z,s,t,rice=1):                             # 밥그릇
    o=ob('bw',lathe([(.001,0),(.62,0),(.66,.14),(1.10,.46),(1.42,1.05),(1.48,1.32),(1.38,1.32),(1.30,1.0),(.001,.55)],M('#f6f8fa',.16),72),(x,y,z)); o.scale=(s,)*3; o=ob('bl',lathe([(1.437,1.07),(1.475,1.20)],M('#2f6fae',.25),72),(x,y,z)); o.scale=(s*1.004,s*1.004,s)
    if rice:
        ball((x,y,z+1.10*s),1.0,M('#f3efe2',.7)).scale=(1.33*s,1.33*s,.62*s); rg=random.Random(7); m=M('#fffdf4',.45)
        for i in range(230):
            a=rg.uniform(0,6.283); r=1.30*math.sqrt(rg.random()); zz=.62*math.sqrt(max(0,1-(r/1.33)**2)); o=ball((x+r*s*math.cos(a),y+r*s*math.sin(a),z+(1.11+zz)*s),.1,m); o.scale=(.17*s,.072*s,.072*s); o.rotation_euler=(rg.uniform(-.5,.5),rg.uniform(-.7,.7),rg.uniform(0,3.14))
def a2_steam(x,y,z,t,k=1,h=1.7):
    for j in range(3): C=[(x+(j-1)*.55+.17*math.sin(v*5+t*2.2+j*2),y,z+v*h) for v in np.linspace(0,1,16)]; curve(C,.045*k,M((1,1,1),.9,0,.35))
def a2_mouth():                                            # 입속 배경
    nolink((.40,.14,.16))
    def f(A,L): r=ramp(A,L,zfac(A,L,-9,9),((0,(.16,.018,.035)),(.5,(.52,.095,.12)),(1,(.20,.022,.045)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.75; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-30,7,-20),(30,7,-20),(30,7,20),(-30,7,20)],emi('a2m',f))
    area((-5,-9,7),5,640,(1,.94,.90),(0,0,0)); area((6,-8,-3),4,260,(1,.75,.75),(0,0,0))
def a2_enz(p,s,o,t):                                       # 아밀레이스 : 벌어졌다 다물리는 덩어리
    m=T_('a2e','#1fa37f','#45cfa2',1.5,.3,.5,0,.15); e=bpy.data.objects.new('ez',None); S.collection.objects.link(e); e.location=p; e.scale=(s,)*3
    for sg in(-1,1):
        q=bpy.data.objects.new('hf',None); S.collection.objects.link(q); q.parent=e; q.rotation_euler=(0,sg*(.10+.34*o),0)
        for x,z,r in((.05,.72,.52),(.62,.60,.40),(-.55,.56,.44),(-.95,.16,.38),(.30,1.02,.34),(1.0,.42,.20)): b=ball((x,0,sg*z),r,m); b.parent=q
def a2_tube(x,z,c,lv,t,lab):                               # 시험관
    gl=M((.85,.96,1),.1,0,.45); r=.62; pr=[(r*math.sin(a),-r*math.cos(a)) for a in np.linspace(0,math.pi/2,12)]; pr[0]=(.001,-r); m=M(c,.25,0,.28); ob('lq',lathe([(a*.90,b*.90) for a,b in pr]+[(r*.90,lv),(.001,lv)],m,48),(x,-.6,z)); curve([(x+a,-.6,z+b) for a,b in [(-r,3.4)]+[(-a_,b_) for a_,b_ in pr[::-1]]+pr[1:]+[(r,3.4)]],.045,gl); o=ob('rm',lathe([(r-.04,3.36),(r+.06,3.36),(r+.06,3.46),(r-.04,3.46)],gl,48),(x,-.6,z))
def anim2(t):
    zf=-3.2
    if t<s0(2)-.2:                                        # 밥을 오래 씹었더니 단맛
        T1=.84; a2_room(zf); TS=CQ('설탕도')+.75; e2_kid(0,.9,1.05,1.30,t,.05); ch=max(0,math.sin(t*8.5))*(1-ease(t,s0(1)-.05,s0(1)+.2)); sk=M('#efbf98',.6)
        for a in(-1,1): ball((a*.95,-.02,.62),.50+.10*ch,sk)
        a2_bowl(0,-1.6,zf,1.22,t); a2_steam(0,-1.2,zf+2.35,t,.8,.62); bx,by,bz=.35,-2.55,zf+2.02; q=opening(t,(-2.35,-6,2.72),.0128,(bx,by,bz),T1,.30)
        if q: jball(q[0],q[1],q[2],0)
        else: f=t-T1; jball((bx,by,bz+.35*abs(math.sin(f*7))*math.exp(-3*f)),.30,0,0)
        puff((bx,by-.3,bz),.55,(t-T1)/.5); cyl((2.4,-1.9,zf+.12),(4.3,-1.5,zf+.20),.07,M('#cfd5da',.2,.9)); ball((2.15,-1.95,zf+.14),.42,M('#cfd5da',.2,.9),(1,.72,.22))
        for nm,T,T_e,x,z,c,s_ in(('냠냠',1.0,TS-.1,-2.75,1.9,'#ffffff',112),('달다!',TS,s0(1)+.1,2.75,2.0,A2Y,140),('설탕 없음',TS-.45,99,-3.0,-1.35,'#ffffff',76),('누가?',s0(1)+.55,99,2.8,2.0,A2Y,130)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.6,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.3+.6*sm(t/5),-17.0,1.6),(0,0,-.1),56)
    elif t<s0(5)-.25:                                     # 녹말 사슬을 아밀레이스가 둘씩 끊는다
        u=t-s0(2)+.2; a2_mouth(); TG=CQ('*포도당*이'); TE=s0(3)+.1; TC=CQ('녹말을 *엿'); n=24; dt=min(.34,(s0(4)+.9-TC)/12); R_=.36; pos=[]
        for r,sg in((0,1),(1,-1),(2,1)):
            for c in range(8): pos.append((sg*(c-3.5)*1.12,1.95-1.72*r+.16*math.sin(c*1.3+r)))
        cen=lambda i,w:(pos[i][0]+.05*math.sin(t*2+i),-.3,pos[i][1]+.06*math.sin(t*2.4+i*.8)); amb=M((1,.60,.06),.35,0,.55); crm=M('#f2e3c2',.45); P=[]
        for i in range(n):
            k=i//2; f=t-(TC+k*dt); p=cen(i,0)
            if f>0:
                mx=(pos[2*k][0]+pos[2*k+1][0])/2; mz=(pos[2*k][1]+pos[2*k+1][1])/2; g=1-math.exp(-1.5*f); rg=random.Random(k*7+1); a=rg.uniform(-.9,.9)*g+.10*math.sin(t*1.6+k); dx=rg.uniform(-.30,.30)*g+.10*math.sin(t*1.1+k*2); dz=rg.uniform(-.42,.42)*g+.10*math.sin(t*1.4+k); sg=-1 if i%2==0 else 1
                if pos[2*k][0]>pos[2*k+1][0]: sg=-sg
                if abs(pos[2*k+1][1]-pos[2*k][1])>1: sg=-1 if i%2==0 else 1
                h=.40; p=(mx+dx+sg*h*math.cos(a),-.3,mz+dz+sg*h*math.sin(a))
            P.append((p,f>0))
        for i in range(n-1):
            if i%2==0 or not P[i][1]: cyl(P[i][0],P[i+1][0],.10,M((1,.80,.35),.4,0,.4) if P[i][1] else M('#d7bd8c',.5),n=14)
        for i,(p,cut) in enumerate(P):
            if i==9: jball((p[0],p[1]-.05,p[2]),R_*1.12,0,0)
            else:
                o=ob('gl',lathe([(.001,-.24),(R_*.72,-.24),(R_,-.10),(R_,.10),(R_*.72,.24),(.001,.24)],amb if cut else crm,6),p); o.rotation_euler=(math.pi/2,0,.0)
        if t>TE-.1:                                       # 효소
            k=(t-TC)/dt; j=max(0,min(11,int(k))); c0=lambda q:(sum(pos[2*q+b][0] for b in(0,1))/2,sum(pos[2*q+b][1] for b in(0,1))/2)
            if k<0: a=ease(t,TE-.1,TC); q=c0(0); ex=(lerp(-7.5,q[0]-.55,a),q[1])
            elif k<11: v=sm(k-j); a_,b_=c0(j),c0(j+1); ex=(lerp(a_[0],b_[0],v)-.0,lerp(a_[1],b_[1],v))
            else: a=ease(t,TC+11*dt,TC+11*dt+1.3); q=c0(11); ex=(q[0]+a*.0,lerp(q[1],-3.0,a)) if False else (lerp(q[0],8,a),q[1])
            a2_enz((ex[0],-1.15,ex[1]),.78,.5+.5*math.cos(2*math.pi*max(0,k)) if k<11 else .6,t)
            if t<TC+.45: tag('아밀레이스',(max(-3.1,ex[0]+.9),-2.6,ex[1]+1.55),84,'#8ff0cf',ease(t,TE+.25,TE+.5)*(1-ease(t,TC+.25,TC+.43)))
        for nm,T,T_e,c,s_ in(('녹말',s0(2)+.55,CQ('단맛은 *거'),'#ffffff',150),('단맛 거의 없음',CQ('단맛은 *거')+.05,TE,'#ffffff',104),('엿당',TC+.45,CQ('엿당은'),A2Y,150),('엿당 = 단맛!',CQ('엿당은')+.05,s0(4),A2Y,120),('소화',CQ('*소화*')+.05,99,A2Y,160)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(0,-2.4,4.35),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        k_=pop(t,s0(4)+.15); T_e=CQ('*소화*')
        if k_ and t<T_e: tag('큰 영양소 → 작은 영양소',(0,-2.4,4.35),84,'#ffffff',min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        k_=pop(t,TG+.15)
        if k_ and t<TE: p=P[9][0]; tag('포도당 하나',(p[0]-.3,-2.4,p[2]-.85),72,'#ffb27a',min(1,k_)*(1-ease(t,TE-.15,TE)),max(.05,k_))
        cam((-.2+.4*sm(u/11),-17.0,.6),(0,0,.15),56)
    elif t<s0(6)-.3:                                      # 같은 녹말 용액에 물과 침
        u=t-s0(5)+.25; a2_room(zf); TW=CQ('*물*과'); TR=CQ('*침*을 넣은'); zt=zf+.95; rk=T_('a2r','#b98652','#dcae78',1.2,.5,.7,0,.1,7,None,(.3,2,2)); box((6.6,1.9,.28),(0,-.6,zf+.14),rk,.05)
        for a in(-3.05,3.05): box((.28,1.7,2.9),(a,-.6,zf+1.6),rk,.05)
        box((6.3,1.7,.2),(0,-.3,zf+2.75),rk,.05) if False else None
        mk=(.86,.84,.78); bl=(.05,.25,.80); og=(.92,.24,.03); d=ease(t,TW+.1,TW+.6); cb=ease(t,TR-.35,TR-.05); co=ease(t,TR+.35,TR+1.15); mix=lambda a,b,v:tuple(round(lerp(p,q,v),2) for p,q in zip(a,b)); lv=round(1.15+.55*d+.12*cb,3)
        for x,fn in((-1.45,mix(mk,bl,cb)),(1.45,mix(mix(mk,bl,cb),og,co))): a2_tube(x,zt,fn,lv,t,'')
        for x,c in((-1.45,M((.55,.85,1),.1,0,.4)),(1.45,M((.96,.96,.90),.1,0,.4))): # 스포이트 : 양쪽에 똑같이 한 번씩
            up=3.2*(1-ease(t,TW-.45,TW-.05))+3.6*ease(t,TW+.65,TW+1.0)
            if up<3.5: cyl((x,-.6,zt+3.7+up),(x,-.6,zt+4.5+up),.05,M((.85,.96,1),.1,0,.4)); cyl((x,-.6,zt+4.5+up),(x,-.6,zt+5.3+up),.13,c); ball((x,-.6,zt+5.6+up),.27,M('#d8452f',.5),(1,1,1.5))
            for i in range(3):
                v=(t-TW-.05-i*.17)/.3
                if 0<v<1: ball((x,-.6,lerp(zt+3.6,zt+lv,v*v)),.10,c)
        jball((3.95,-1.9,zf+.36),.36,0,0)
        for nm,T,T_e,x,z,c,s_ in(('녹말 용액',s0(5)+.1,TW-.1,-1.5,zf+.0,'#ffffff',66),('녹말 용액',s0(5)+.1,TW-.1,1.5,zf+.0,'#ffffff',66),('+ 물',TW,99,-1.5,zf+.0,'#9fdcff',96),('+ 침',TW+.3,99,1.5,zf+.0,A2Y,96),('당 없음',TR+1.0,99,-2.0,zf+5.2,'#9fc4ff',96),('당 생김!',TR+1.0,99,2.0,zf+5.2,'#ffb060',108)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.6,z),s_,c,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        for nm,T,T_e in(('양도 온도도 똑같이',s0(5)+.45,TR-.4),('당 검출 용액을 넣으면',TR-.35,99)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(0,-2.6,4.35),88,'#ffffff',min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.25+.5*sm(u/5),-17.0,1.5),(0,0,.05),56)
    else:                                                 # 예고 : 닭다리 속 단백질
        u=t-s0(6)+.3; a2_room(zf,.8); ob('pl',lathe([(.001,.06),(1.9,.06),(2.5,.30),(2.58,.30),(2.0,-.02),(.001,-.02)],M('#f6f8fa',.16),72),(0,-1.0,zf+.04)); e=bpy.data.objects.new('dk',None); S.collection.objects.link(e); e.location=(.1,-1.0,zf+1.10); e.rotation_euler=(0,.95+.03*math.sin(t*2),.12); e.scale=(1.18,)*3
        ob('mt',lathe(g5_cr([(.001,-1.35),(.55,-1.25),(.92,-.75),(.95,-.2),(.66,.45),(.34,.95),(.22,1.12)],8),T_('a2c','#8f3f12','#d0752a',3.2,.35,.55,0,.5,8),56),parent=e); cyl((0,0,1.0),(0,0,1.85),.13,M('#f6ecd8',.5)).parent=e
        for a in(-1,1): ball((a*.12,0,1.92),.17,M('#f6ecd8',.5)).parent=e
        for i,a in enumerate((-.5,.1,.7)): ball((-1.75+i*.1,-1.9+.1*i,zf+.38+.16*i),.30,M('#3f8f3a',.6),(1.1,.9,.5))
        a2_steam(.1,-.9,zf+2.6,t,.8); v=ease(u,.3,1.2); jball((lerp(-5.5,-2.95,v),-2.2,zf+.36),.36,lerp(-7,0,v),0); k_=pop(t,s0(6)+.55); k2=pop(t,CQ('어디에서')+.55)
        if k_: tag('단백질',(-1.9,-2.6,zf+4.3),110,'#ffffff',min(1,k_),max(.05,k_))
        if k2: tag('?',(1.9,-2.6,zf+4.3),190,A2Y,min(1,k2),max(.05,k2))
        cam((-.3+.6*sm(u/3.6),-17.0,1.9),(0,0,-.1),56)
SC['anim2']=dict(f=anim2)
