def g3_lab(zf=-3.95,dim=1.0):                      # 밤의 과학실
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.010,.016,.034,1); bg.inputs[1].default_value=.7
    box((40,13,.5),(0,2.2,zf-.25),T_('rz','#07090d','#12171f',2.2,.12,.30,.1,.05),.05)
    curve([(-20,-4.3,zf-.06),(20,-4.3,zf-.06)],.035,M('#c98a45',.3,.9)); box((40,.4,12),(0,-4.0,zf-6.6),T_('wd','#1a0f08','#3a2212',1.5,.3,.6,0,.3,9,stretch=(1,1,.3),fine=5),.03)
    box((60,.3,34),(0,12.0,4),T_('wl','#10192a','#1b2740',.8,.6,.85,0,.10),.01)
    wx=-4.7; box((6.6,.3,8.2),(wx,11.8,4.3),M('#05070c',.5),.05)                # 창밖 : 달과 도시 불빛
    def sky(A,L): r=ramp(A,L,zfac(A,L,.2,8.4),((0,(.16,.20,.42)),(.45,(.030,.055,.17)),(1,(.006,.012,.05)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=1.5; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(wx-3.1,11.6,.4),(wx+3.1,11.6,.4),(wx+3.1,11.6,8.2),(wx-3.1,11.6,8.2)],emi('g3sky',sky)); rg=random.Random(5)
    ball((wx+1.2,11.4,6.6),.62,M((1,.96,.84),.5,0,5))
    for i in range(60): ball((wx+rg.uniform(-2.9,2.9),11.4,.6+2.0*rg.random()**2),.055,M(rg.choice(((1,.66,.30),(1,.85,.6),(.5,.75,1))),.5,0,rg.choice((3,6,10))))
    for x in(-1,1): box((.16,.25,8.0),(wx+x*3.2,11.3,4.3),M('#2a3344',.5),.03)
    box((.12,.2,7.8),(wx,11.3,4.3),M('#2a3344',.5),.02); box((6.5,.2,.12),(wx,11.3,4.0),M('#2a3344',.5),.02)
    for k,z in enumerate((1.6,4.9)):                                             # 선반과 빛나는 플라스크
        box((8.6,1.4,.16),(5.2,10.6,z),T_('sh','#2b190d','#54331a',2,.3,.6,0,.2,9,stretch=(.4,3,1)),.03)
        curve([(1.1,10.0,z-.12),(9.4,10.0,z-.12)],.035,M((1,.55,.2),.4,0,5))
        for i,c in enumerate(((.05,.75,.95),(1,.35,.06),(.25,.95,.35),(.65,.25,1),(1,.72,.10))[k:] ):
            x=2.0+i*1.55+.4*k; r=.46+.10*((i+k)%2); ob('fl',lathe([(.0001,0),(r,.05),(r*.98,.35),(.16,1.05),(.15,1.55),(.20,1.60)],clear((.9,.96,1),.35),40),(x,10.4,z+.09)); ob('lq',lathe([(.0001,.06),(r*.92,.08),(r*.90,.34),(r*.58,.62),(.0001,.62)],M(c,.25,0,1.5),40),(x,10.4,z+.09))
    area((-5,-8,7),4,1250*dim,(.66,.79,1),(0,0,-1)); area((6.5,5,5),3,1300*dim,(1,.56,.24),(0,0,-1)); area((-3.4,-2.5,1.5),2.2,170*dim,(.70,.88,1),(.3,0,-1)); S.collection.objects[-1].visible_glossy=True; area((0,-9,-7),4,240*dim,(1,.72,.45),(0,-4,-6)); area((3.5,-7,3),2,260*dim,(1,.78,.55),(0,0,-.5)); S.collection.objects[-1].visible_glossy=False
G3H=.165
def g3_iron(p,line=False,u=1,rot=(0,0,0)):         # 쇠추 (줄이 있으면 PARKTICLE)
    if not line: cyl((p[0],p[1],p[2]-.36),(p[0],p[1],p[2]+.36),.80,T_('ir3','#7d868f','#b9c1c9',3,.30,.5,.45,.08)); return
    m=max(0,min(1,u)); e=morph(p,(.62+.18*m,.62+.18*m,.62-.26*m),u,'#b4bcc4',.45,.36,True,rot)
    if u>=1: engrave(e,.60,lambda a,b:(.806*math.sin(a/.8),-.806*math.cos(a/.8),b),1)
def g3_cy(x,V,t,glow=0,zb=-3.3,r=1.30):            # 유리 실린더, 갇힌 공기, 피스톤
    H=V*G3H; g=clear((.96,.99,1),.28); br=T_('br3','#b9853a','#e0b05a',3,.18,.34,.95,.02); tube(zb,zb+4.35,r,g,x)
    for z in(zb+4.35,): curve([(x+r*math.cos(a),r*math.sin(a),z) for a in np.linspace(0,6.2832,60)],.05,M((.55,.80,.92),.15,0,.5),True)
    ob('bs',lathe([(.0001,-.62),(r+.45,-.62),(r+.45,-.50),(r+.12,-.30),(r+.12,.06),(r+.02,.06),(r+.02,0),(.0001,0)],br,64),(x,0,zb))
    o=ob('air',lathe([(.0001,.02),(r-.06,.02),(r-.06,H-.02),(.0001,H-.02)],clear((.95,.985,1),.02,.018+.10*glow,(.25,.65,1)),64),(x,0,zb)); o.visible_shadow=False
    st=T_('st3','#98a1ab','#d2d9e0',5,.18,.32,.60,.03); cyl((x,0,zb+H),(x,0,zb+H+.13),r-.02,M('#111317',.6)); cyl((x,0,zb+H+.13),(x,0,zb+H+.36),r-.05,st); cyl((x,0,zb+H+.36),(x,0,zb+H+1.05),.17,st); cyl((x,0,zb+H+1.05),(x,0,zb+H+1.22),1.02,st)
    for i in range(0,25):                                                         # 눈금
        z=zb+i*G3H; L_=.34 if i%5==0 else .17; a0=-math.pi/2-.62; curve([(x+(r+.012)*math.cos(a0+q*L_),(r+.012)*math.sin(a0+q*L_),z) for q in(0,.5,1)],.011 if i%5 else .017,M((.85,.95,1),.5,0,1.1))
    return zb+H+1.22
def g3_panel(x,y,z,w,h,c,k=1.2):
    box((w,.24,h),(x,y,z),M('#0a0d12',.25,.4),.12); curve([(x+a*(w/2-.10),y-.13,z+b*(h/2-.10)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],.018,M(c,.4,0,k),True)
def g3(t):
    if t<s0(2)-.2:                                        # 공이 화살표에서 나와 쇠추로 변해 피스톤 위에 툭
        g3_lab(); T1=.85; V=g3_V(t,T1,20,10); top=g3_cy(.55,V,t,math.exp(-max(0,t-T1)*2)*(t>T1)); p0=(.55,0,-3.3+20*G3H+1.22+.36)
        q=opening(t,(-2.35,-6,2.40),.0128,p0,T1,.62)
        if q: p,r_,sp=q; mu=(t-.50)/.32; (g3_iron(p,True,mu,(0,sp*(1-sm(mu)),0)) if mu>0 else morph(p,(r_,)*3,0,'#8d969e',cyl_=True,rot=(0,sp,0))); puff(p,.95,(t-.58)/.35)
        else: g3_iron((.55,0,top+.36),True,1)
        q=ease(t,s0(1)+.75,s0(1)+1.5)
        if q:
            u=.5+.5*math.sin(t*9); curve([(.55+1.62*math.cos(a),-1.62*math.sin(a) if False else -.05+1.62*math.sin(a),-3.36) for a in np.linspace(0,6.28,60)],.055,M((1,.10,.05),.4,0,1.5+2*u),True); k_=pop(t,s0(1)+1.05); LEAD.append(((-2.05,-1.6,-1.35),(-.62,-1.6,-3.30),'#ffd60a',min(1,k_))); tag('막힌 입구',(-2.25,-1.6,-1.0),76,'#ffd60a',min(1,k_),max(.05,k_))
        cam((.10*math.sin(t*.5),-17.3+3.0*q,.9-.3*q),(.25*q,0,.05-1.0*q),56,.30)
    elif t<s0(4)-.35:                                     # 압력 1 → 2 → 3 기압
        g3_lab(); a=s0(2)+1.0; b=s0(3)+.35; k=(t>=a)+(t>=b); V=g3_V(t,a,20,10) if t<b else g3_V(t,b,10,20/3); x=-1.75; top=g3_cy(x,V,t,math.exp(-(t-(b if t>=b else a))*2)*(k>0))
        for i in range(2):
            tt=(a,b)[i]; u=tt-t
            if u<=0: g3_iron((x,0,top+.36+i*.72),i==0)
            elif u<.5: g3_iron((x,0,top+.36+i*.72+3.0*(1-(1-u/.5)**2)),i==0)
        n=1+k; Vs=['20','10','6.7'][k]; f=1+1.6*math.exp(-5*(t-(b if t>=b else a)))*(k>0)
        for z,h,v,w,c in((1.75,'압력','%d'%n,'기압',(1,.30,.12)),(-1.15,'부피',Vs,'mL',(.12,.62,1))):
            g3_panel(2.15,-1.0,z,3.3,2.45,c); tag(h,(2.15,-1.14,z+.62),62); tag(v+' '+w if h=='부피' else v+w,(2.15,-1.14,z-.34),96,('#ff7a5c','#5cc8ff')[h=='부피'],1,1+.16*math.exp(-5*(t-(b if t>=b else a)))*(k>0))
        u=sm((t-s0(2))/(s0(4)-s0(2))); cam((-.4+.8*u,-17.3+.7*u,1.0),(0,0,.0),56,.30)
    elif t<s0(7)-.3:                                      # 속을 들여다보면 : 12개 중 하나가 PARKTICLE
        g3_lab(-4.6,.45); tt=t-s0(4)+.35
        if 'L' not in _g3: _g3['L']=discs(12,.17,3.5,5.2,2.6,14,G3SEED[0]); _g3['R']=discs(12,.17,3.5,2.6,2.6,14,G3SEED[1])
        f=int(round(tt*FPS)); c0=int(round((s0(5)-s0(4)+.35)*FPS)); zb=-3.05; fr=clear((.93,.98,1),.34); st=T_('st3','#98a1ab','#d2d9e0',5,.18,.32,.60,.03)
        for x,k,h,nm in((-2.15,'L',5.2,'처음'),(2.15,'R',2.6,'부피 절반')):
            P,Hh=_g3[k]; P=P[f]; cnt,last,hp=Hh[f]; box((3.62,.05,h+.05),(x,.42,zb+h/2),M('#06121f',.35,.2),.01)
            for a in(-1,1): box((.10,.9,h+.1),(x+a*1.81,0,zb+h/2),fr,.02); curve([(x+a*1.81,-.44,zb),(x+a*1.81,-.44,zb+h)],.028,M((.30,.75,1),.2,0,1.1))
            box((3.9,1.05,.22),(x,0,zb-.13),T_('br3','#b9853a','#e0b05a',3,.18,.34,.95,.02),.04); box((3.5,.9,.24),(x,0,zb+h+.13),st,.04); cyl((x,0,zb+h+.25),(x,0,zb+h+.85),.15,st)
            for i in range(12):
                p=(x+P[i][0],0,zb+h/2+P[i][1]); dt=f/FPS-last[i]
                if i==4: jball(p,.17,tt*2.5,0); L=bpy.data.lights.new('pl','POINT'); L.energy=5; L.color=(1,.4,.1); ob('pl',L,(p[0],-.7,p[2]))
                else: ball(p,.17,M('#3f9dff',.25,0,.55))
                if 0<=dt<.30: RINGS.append(((x+hp[i][0],-.1,zb+h/2+hp[i][1]),.17,dt/.30))
            tag(nm,(x,-.75,zb-.72),62)
            if f>=c0: tag('충돌 %d번'%(cnt-Hh[c0][0]),(x,-.5,zb+h+1.30),72,'#ffd60a')
        q=pop(t,s0(6)+.1)
        if q: garrow((2.15,-.9,zb+.45),(2.15,-.9,zb+.45+1.9*q),.13); garrow((-2.15,-.9,zb+3.75),(-2.15,-.9,zb+3.75+.95*q),.13)
        area((-2,-7,3),4,150,(.7,.85,1),(0,0,-1)); u=sm(tt/(s0(7)-s0(4))); cam((-.3+.6*u,-17.2+.5*u,.9),(0,0,-.15),56,.45)
    elif t<s0(8)-.35:                                     # 반비례 그래프 : 공이 곡선을 타고 내려간다
        u=t-s0(7)+.3; g3_lab(-4.9,.4); O=(-3.0,-2.75); sx,sz=1.55,.27; F=lambda p,v:(O[0]+p*sx,-.2,O[1]+v*sz); wh=M('#e6f0ff',.5,0,1.1); box((8.3,.16,7.9),(.15,.25,.35),M('#050a13',.22,.3),.12); gr=M((.10,.30,.55),.5,0,.35)
        for i in range(1,5): curve([F(i,0),F(i,21)],.010,gr); curve([F(0,i*5),F(4.3,i*5)],.010,gr)
        arrow(F(0,0),(4.0,-.2,O[1]),wh,.035); arrow(F(0,0),(O[0],-.2,3.65),wh,.035); tag('압력 (기압)',(2.55,-.2,O[1]-1.02),52); tag('부피 (mL)',(O[0]+1.35,-.2,3.80),52)
        e=1+3.0*ease(u,.5,2.4); c=(.10,.55,1)
        if e>1.01: curve([F(p,20/p) for p in np.linspace(1,e,70)],.055,M(c,.4,0,2.2))
        for i,(p,v,l) in enumerate(((1,20,'20'),(2,10,'10'),(3,20/3,'6.7'),(4,5,'5'))):
            tag(str(p),(O[0]+p*sx,-.2,O[1]-.40),50); curve([F(p,0),F(p,v)],.012,M((1,.5,.2),.5,0,.8*(e>=p-.01))) if e>=p-.01 else None
            if e>=p-.01: a_,b_,z=F(p,v); ball((a_,b_-.05,z),.11,M('#ffd60a',.4,0,2.2)); tag(l,(a_+(.62 if i<3 else .15),b_,z+(.50 if i<3 else 1.0)),60,'#ffd60a')
        x_,y_,z_=F(e,20/e); d=math.hypot(1*sx,20/e**2*sz); jball((x_+.30*20/e**2*sz/d,y_-.15,z_+.30*sx/d),.27,(e-1)*6,0); L=bpy.data.lights.new('pl','POINT'); L.energy=22; L.color=(1,.4,.1); ob('pl',L,(x_,-1.3,z_+.3))
        k=sm(u/(s0(8)-s0(7))); cam((-.35+.7*k,-17.3+.5*k,.8),(0,0,-.1),56,.45)
    else: g3_bag(t)
def g3_bag(t):                                     # 예고 : 새벽 산길, 공을 따라 오르는 과자 봉지
    u=t-s0(8)+.35; up=ease(u,.7,2.6); dusk(.8); zf=-3.7
    rk=T_('rk','#1d2433','#4a5468',.7,.7,.95,0,.9,10,fine=5); sn=T_('snw','#aebfe0','#eef4ff',1.4,.5,.8,0,.35)
    for i,(x,y,h,w) in enumerate(((5.6,17,11.5,8.5),(-7.0,20,9.0,8.0),(0,30,8.0,10))):
        def H(X_,Y_,x=x,y=y,h=h,w=w,i=i):
            a=np.arctan2(Y_-y,X_-x); d=np.hypot(X_-x,Y_-y)/w; return zf-1.2+h*np.maximum(0,1-d)**1.25*(1+.10*np.sin(a*5+i)+.07*np.sin(a*11+2*i+d*9))+.35*np.sin(X_*1.3+i)*np.sin(Y_*1.7)*np.minimum(1,d*2)*(d<1)
        o=grid(x-w,x+w,np.linspace(y-w,y+w,110),110,H,rk); me=o.data; me.materials.append(sn)
        for p in me.polygons: p.material_index=1 if p.center.z>zf-1.2+h*.50+.5*math.sin(p.center.x*2.3) and p.normal.z>.42 else 0
    grid(-14,14,np.linspace(-15.5,14,130),110,lambda X_,Y_:zf+.10*np.sin(X_*1.1+.4)*np.cos(Y_*.9)+.045*np.sin(X_*3.1+Y_*2.3)+.06*np.maximum(0,X_),T_('pth','#2b2620','#5a4c3c',2.2,.8,.95,0,.8,9,fine=6)); random.seed(8)
    for i in range(46): x=random.uniform(-6.5,6.5); y=random.uniform(-4.5,7); r=random.uniform(.05,.26); ball((x,y,zf+.06*max(0,x)+r*.3),r,rk,(1,.8,.7))
    rg=random.Random(21); [ball((x,y,zf+.06*max(0,x)+r*.3),r,rk,(1,.8,.7)) for x,y,r in((rg.uniform(-4.5,4.5),rg.uniform(-10.5,-4.5),rg.uniform(.04,.17)) for _ in range(26))]
    duskkey(); area((-5,-8,6),4,560,(.70,.80,1),(0,0,-1)); area((6,6,5),3,800,(1,.5,.2),(0,0,-1))
    e=bpy.data.objects.new('b',None); S.collection.objects.link(e); e.location=(.75,0,-.75+.55*up); e.rotation_euler=(0,.07*math.sin(u*5),.0); th=.50+.85*ease(u,1.2,2.8); n=44; vs=[];fs=[]
    for j in range(n+1):
        for i in range(n+1): a,b=i/n*2-1,j/n*2-1; q=((1-a**4)*(1-b**4))**.5; cr=.05*(1.6-th)*math.sin(a*9+b*5)*math.sin(b*8-a*3)*q; vs.append((1.75*a*(1-.05*q),0,2.30*b*(1-.04*q),q*th+cr))
    W_=[(x,-q,z) for x,_,z,q in vs]+[(x,q,z) for x,_,z,q in vs]; m=(n+1)**2
    for j in range(n):
        for i in range(n): k=j*(n+1)+i; fs+=[(k,k+1,k+n+2,k+n+1),(m+k,m+k+n+1,m+k+n+2,m+k+1)]
    me=bpy.data.meshes.new('bag'); me.from_pydata(W_,[],fs); me.shade_smooth(); ob('bag',me,m=T_('foil','#c02a0c','#f0501c',2,.20,.34,.75,.05),parent=e)
    for a in(-1,1): box((3.45,.05,.22),(0,0,a*2.22),M('#d8dde4',.25,.9),.02,e)
    o=text('과자',1.10,(0,-th-.06,.35),M('#ffe066',.4,0,1.2),.03); o.parent=e
    X=-3.1+1.15*min(u,2.4)*.9; r=.62; jball((X,-1.6,zf+r+.05),r,(X+3.1)/r,0); L=bpy.data.lights.new('pl','POINT'); L.energy=40; L.color=(1,.4,.1); ob('pl',L,(X,-2.9,zf+1.3))
    cam((-.2+.4*sm(u/3),-17.2+.6*sm(u/3),.9),(0,0,-.1),56,.25)
