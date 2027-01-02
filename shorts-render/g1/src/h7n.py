# ================= 열 7 열팽창 : 겨울과 여름의 바다 다리. PARKTICLE 은 다리 속 금속 입자 =================
def CH(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def _mx(a,b,u): return tuple(lerp(x,y,u) for x,y in zip(a,b))
def h7_world(t,w,zs=-3.3):                                 # w 0 겨울 → 1 여름 : 하늘, 바다, 산, 눈, 해
    w=round(w,3); bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(*_mx((.46,.54,.66),(.38,.60,.90),w),1); bg.inputs[1].default_value=.42
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[2],-4,42,0,1),((0,_mx((.50,.56,.64),(.62,.80,.88),w)),(.35,_mx((.26,.33,.44),(.15,.47,.80),w)),(1,_mx((.10,.15,.25),(.02,.17,.50),w)))); c=A('ShaderNodeVectorMath'); c.operation='MULTIPLY'; c.inputs[1].default_value=(.045,1,.13); L(g.outputs['Position'],c.inputs[0]); n=_mapr(A,L,_nz(A,L,c.outputs[0],1.5,8,.6),.50,.74,0,.55); m=A('ShaderNodeMix'); m.data_type='RGBA'; L(n,m.inputs[0]); L(r.outputs[0],m.inputs[6]); m.inputs[7].default_value=(*_mx((.52,.56,.62),(.92,.94,.96),w),1); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.85; L(m.outputs[2],e.inputs[0]); return e.outputs[0]
    quad([(-90,80,-20),(90,80,-20),(90,80,70),(-90,80,70)],emi(('h7s',w),f))
    m,n,b,A,L=nodes('h7w'); g=A('ShaderNodeNewGeometry'); no=A('ShaderNodeTexNoise'); no.noise_dimensions='4D'; no.inputs['Scale'].default_value=.9; no.inputs['Detail'].default_value=7; no.inputs['W'].default_value=t*.30; mp=A('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.8,.5,1); L(g.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],no.inputs['Vector']); bp=A('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.35; L(no.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); b.inputs['Base Color'].default_value=(*_mx((.030,.065,.095),(.004,.13,.20),w),1); b.inputs['Roughness'].default_value=.10
    quad([(-95,-25,zs),(95,-25,zs),(95,79,zs),(-95,79,zs)],m)
    gr=mat('h7g',_mx((.62,.68,.76),(.07,.24,.06),w),.9)
    for y,h,ph in((66,9,0),(54,5.5,2.0)): grid(-80,80,[y,y+5,y+11],120,lambda X,Y,h=h,ph=ph,y=y:zs-1+np.where(Y<y+1,0,h*(.55+.30*np.sin(X*.11+ph)+.22*np.sin(X*.27+ph*3)+.06*np.sin(X*.9+ph))),gr)
    L_=bpy.data.lights.new('sn','SUN'); L_.energy=lerp(1.5,3.9,w); L_.angle=lerp(.5,.03,w); L_.color=_mx((.80,.88,1),(1,.90,.72),w); ob('sn',L_).rotation_euler=Vector((.55,.62,-.85)).to_track_quat('-Z','Y').to_euler()
    if w<.98:
        rg=random.Random(4); sn=M('#ffffff',.6,0,.9); k=1-w
        for i in range(110): x=rg.uniform(-6,6)+.3*math.sin(t*1.1+i); y=rg.uniform(-7,5); z=7.5-((rg.uniform(0,13)+t*rg.uniform(1.0,1.7))%13); ball((x,y,z),rg.choice((.03,.045,.06))*(1 if k>.5 else .5+k),sn) if rg.random()<k*1.3 else None
def h7_pier(x,zt,zs=-3.3,w=.9):
    c=T_('h7c','#8a8d90','#b7b8b6',2,.7,.9,0,.15); box((w,2.3,zt-zs+2.6),(x,0,(zt+zs-2.6)/2),c,.08); box((w+.35,2.7,.34),(x,0,zt-.17),c,.06)
def h7_road(x0,x1,zt,c=None,snow=0):                       # 길판 : 아스팔트와 난간
    L_=x1-x0; x=(x0+x1)/2; box((L_,2.5,.26),(x,0,zt-.13),c or T_('h7c','#8a8d90','#b7b8b6',2,.7,.9,0,.15),.03); box((L_-.02,2.1,.05),(x,0,zt+.02),T_('h7a','#22252a','#363a40',6,.8,.95,0,.2),.01)
    if snow>.03: box((L_-.06,2.3,.10*snow+.01),(x,.02,zt+.05+.05*snow),M('#f4f8ff',.8),.03)
def h7_bridge(x0,L_,zt,snow=0,u=0,rail=True):             # 쇠다리 : 모든 부재가 같은 비율로 늘어난다
    st=T_('h7st','#b23a22','#d65a36',3,.32,.5,.35,.06); rv=M('#e9dfd2',.4,.6); h=1.35; n=7
    h7_road(x0,x0+L_,zt,st,snow)
    for y in(-1.15,1.15):
        for z in(zt-.36,zt-.30-h): box((L_,.20,.20),(x0+L_/2,y,z),st,.02)
        for i in range(n+1):
            x=x0+.1+(L_-.2)*i/n; box((.15,.16,h),(x,y,zt-.33-h/2),st,.015)
            if i<n: a=(x,y,zt-.36) if i%2==0 else (x,y,zt-.30-h); x2=x0+.1+(L_-.2)*(i+1)/n; b=(x2,y,zt-.30-h) if i%2==0 else (x2,y,zt-.36); cyl(a,b,.065,st,n=10)
            if y<0: [ball((x,y-.11,z),.05,rv) for z in(zt-.36,zt-.30-h)]
        if rail:
            for z in(.28,.52): cyl((x0+.03,y,zt+z),(x0+L_-.03,y,zt+z),.028,M('#e7ecf0',.35,.3),n=8)
            for i in range(13): x=x0+.05+(L_-.1)*i/12; cyl((x,y,zt),(x,y,zt+.54),.03,M('#e7ecf0',.35,.3),n=8)
def h7_atom(p,r,m,i,pk,spin=0):
    if i==pk: jball(p,r,spin,0); L=bpy.data.lights.new('pl','POINT'); L.energy=16*r/.4; L.color=(1,.4,.1); ob('pl',L,(p[0],p[1]-r-.9,p[2]))
    else: ball(p,r,m)
def h7_jig(i,t,a):                                         # 제자리에서 떨기
    q=lambda f,p:math.sin(t*f+p); return a*(.62*q(23+i%5,i*2.1)+.38*q(37+i%7,i*1.3)),a*(.62*q(25+i%4,i*3.7)+.38*q(33+i%6,i*.9))
def h7_therm(x,z,h,u):                                     # 작은 온도계
    gl=clear((.93,.98,1),.34); rd=M((.9,.03,.02),.15,0,.9); tube(z,z+h,.20,gl,x,-.6); ball((x,-.6,z-.12),.34,rd); cyl((x,-.6,z),(x,-.6,z+h*(.16+.70*u)),.11,rd)
    for i in range(9): box((.16,.03,.03),(x-.34,-.6,z+h*(.12+.095*i)),M('#f4efe2',.5,0,.8),.004)
def heat7(t):
    yl='#ffd60a'; YM=M((1,.72,.03),.4,0,1.5)
    if t<s0(3)-.2 and t<s0(2)-.2:                         # 겨울 → 여름 : 다리가 길어진다 (눈에 보이게 키움)
        w=ease(t,1.05,2.0); E=ease(t,1.35,2.45); zt=-.35; x0=-3.75; L0=6.55; L_=L0+.95*E; h7_world(t,w); sn=1-w
        h7_pier(x0+.1,zt-1.72); h7_pier(3.25,zt-1.72); h7_road(-12,x0-.06,zt,snow=sn); box((2.2,2.5,8),(-4.95-1.0,0,zt-4.1),T_('h7c','#8a8d90','#b7b8b6',2,.7,.9,0,.15),.05); h7_road(4.25,12,zt,snow=sn); box((6,2.5,8),(7.35,0,zt-4.1),T_('h7c','#8a8d90','#b7b8b6',2,.7,.9,0,.15),.05)
        h7_bridge(x0,L_,zt,sn); T1=.90; tg=(-.55,-.9,zt+.34); q=opening(t,(-2.35,-6,2.52),.0128,tg,T1,.30)
        if q: jball(q[0],q[1],q[2],0)
        else:
            v=ease(t,T1+.05,T1+.5); jball((tg[0]+.02,lerp(-.9,-1.32,v),lerp(zt+.34,zt-.36,v)),.27,0,0); puff((tg[0],-1.3,zt-.3),.5,(t-T1-.25)/.4)
        if t>1.35:                                         # 겨울 때의 끝
            for i in range(11): box((.055,.05,.20),(x0+L0,-1.45,zt-1.75+i*.33),M('#ffffff',.5,0,1.6),.01)
        k_=pop(t,.25)
        if k_ and t<1.5: tag('겨울',(-3.3,-1,1.25),104,'#bfe3ff',min(1,k_)*(1-ease(t,1.38,1.5)),max(.05,k_))
        k_=pop(t,1.5)
        if k_: tag('여름',(-3.3,-1,1.25),104,'#ffb37a',min(1,k_),max(.05,k_))
        if E>.35: arrow((x0+L0+.06,-1.55,zt-2.15),(x0+L_,-1.55,zt-2.15),YM,.07)
        k_=pop(t,CH('겨울보다')+.45)
        if k_: tag('길어졌다!',(2.85,-1.5,1.25),96,yl,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(t/5),-17.2,1.1),(0,0,.15),56)
    elif t<s0(4)-.2:                                      # 쇠 속 : 떨림이 커지고, 사이가 멀어진다
        a=s0(2)-.2; u=t-a; TH=CH('온도가'); TS=CH('그러면서'); TZ=CH('입자가 커진'); h=ease(t,TH,TH+2.2); g=ease(t,TS+.1,TS+2.0); nolink((.02,.025,.04)); hq=round(h,2)
        def f(A,L):
            tc=A('ShaderNodeNewGeometry'); d=A('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(0,6,-.2); L(tc.outputs['Position'],d.inputs[0]); e=A('ShaderNodeEmission'); L(ramp(A,L,_mapr(A,L,d.outputs['Value'],0,11,0,1),((0,_mx((.03,.13,.30),(.20,.035,.022),hq)),(1,_mx((.004,.012,.04),(.030,.005,.006),hq)))).outputs[0],e.inputs[0]); return e.outputs[0]
        quad([(-20,6,-20),(20,6,-20),(20,6,20),(-20,6,20)],emi(('h7b',hq),f)); area((-6,-8,7),4,620,_mx((.85,.93,1),(1,.84,.66),h),(0,0,0)); area((7,-7,-2),4,260,_mx((.45,.65,1),(1,.45,.2),h),(0,0,0))
        m=T_('h7at','#b9c4cf','#e6edf3',2,.22,.36,.35,.03); nx,nz=6,5; d=1.24*(1+.15*g); r=.47; A_=.028+.088*h; cz=-.15; zoom=ease(u,0,.55)
        for i in range(nx*nz):
            c,q=i%nx,i//nx; jx,jz=h7_jig(i,t,A_); p=((c-(nx-1)/2)*d+jx,0,cz+(q-(nz-1)/2)*d+jz); h7_atom(p,r,m,i,15,t*.6)
            if h>.25:                                      # 떨림 표시
                for s_ in(-1,1): curve([(p[0]-jx+(r+.10)*math.cos(b),-.1,p[2]-jz+(r+.10)*math.sin(b)) for b in np.linspace(-.34,.34,7)+(0 if s_>0 else math.pi)],.016,M((1,.80,.45),.4,0,round(1.4*h,1)))
        if g>.02:                                          # 처음 크기
            X,Z=(nx-1)/2*1.24+.56,(nz-1)/2*1.24+.56
            for s_ in(-1,1):
                for i in range(18): x=-X+2*X*(i+.5)/18; box((.20,.04,.05),(x,-.55,cz+s_*Z),M('#ffffff',.5,0,1.3),.01); 
                for i in range(15): z=-Z+2*Z*(i+.5)/15; box((.05,.04,.20),(s_*X,-.55,cz+z),M('#ffffff',.5,0,1.3),.01)
        k_=pop(t,TH+.1)
        if k_ and t<TS: tag('온도 ↑',(0,-.6,4.35),112,'#ffb37a',min(1,k_)*(1-ease(t,TS-.15,TS)),max(.05,k_))
        k_=pop(t,TS+.75)
        if k_ and t<TZ: tag('사이가 멀어져!',(0,-.6,4.35),108,yl,min(1,k_)*(1-ease(t,TZ-.15,TZ)),max(.05,k_))
        k_=pop(t,TZ+.1)
        if k_: tag('입자 크기는 그대로!',(0,-.6,4.35),104,'#ffffff',min(1,k_),max(.05,k_))
        if t<TH and u>.35: tag('쇠 입자',(0,-.6,4.35),96,'#dfe9f5',ease(u,.35,.6))
        cam((-.3+.6*sm(u/9),-17.6+(-6*(1-zoom) if False else 4.5*(1-zoom)),.3),(0,0,.05),56)
    elif t<s0(5)-.25:                                     # 조금씩, 조금씩 → 전체가 길어진다
        a=s0(4)-.2; u=t-a; h7_world(t,.95); TL=CH('전체가'); TE=CH('이게 *열'); m=T_('h7at','#b9c4cf','#e6edf3',2,.22,.36,.35,.03); n=10; r=.315; d0=.70; g=ease(t,CH('사이가')+.1,TL+.6); gl=clear((.93,.96,1),.5,.12,(.8,.9,1)); xs=-4.35
        for z,w,nm,c in((1.35,0,'겨울','#bfe3ff'),(-1.45,1,'여름','#ffb37a')):
            d=d0*(1+.175*g*w); L_=d*n; x0=xs
            box((L_+.10,.95,1.18),(x0+L_/2,.25,z),gl,.06); e=M((.55,.80,1) if not w else (1,.55,.25),.3,0,1.0); [curve([(x0-.05,-.25,z+s_*.59),(x0+L_+.05,-.25,z+s_*.59)],.026,e) for s_ in(-1,1)]; [curve([(x,-.25,z-.59),(x,-.25,z+.59)],.026,e) for x in(x0-.05,x0+L_+.05)]
            for i in range(n):
                jx,jz=h7_jig(i,t,.014 if not w else .014+.05*g); h7_atom((x0+d*(i+.5)+jx,0,z+jz),r,m,i,4 if w else -1,t*.6)
                if w and g>.15 and i: box((.05,.04,.40),(x0+d*i,-.5,z),YM,.01)
            tag(nm,(x0+.55,-.6,z+1.12),80,c)
        xe=xs+d0*n
        for i in range(12): box((.05,.05,.17),(xe+.05,-.6,2.0-i*.37),M('#ffffff',.5,0,1.6),.01)
        if g>.3: arrow((xe+.08,-.6,-2.45),(xs+d0*n*(1+.175*g)+.05,-.6,-2.45),YM,.08)
        k_=pop(t,TL+.15)
        if k_: tag('늘어난 길이',(3.1,-.6,-3.1),76,yl,min(1,k_),max(.05,k_))
        k_=pop(t,TE)
        if k_: tag('열팽창',(0,-.6,4.2),150,yl,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/4),-17.3,.9),(0,0,.15),56)
    elif t<s0(6)-.25:                                     # 톱니 모양 이음매 : 겨울엔 틈이 넓고, 여름엔 좁다
        a=s0(5)-.25; u=t-a; TJ=CH('톱니'); TB=CH('늘어날'); w=ease(t,TB,TB+1.2); h7_world(t,w,-7.5); st=T_('h7j','#8c949c','#c4ccd2',4,.25,.42,.85,.06); dk=M('#07090c',.9); gap=lerp(1.30,.35,w); z=0; n=6; W_=1.45; tl=1.75
        asp=T_('h7a2','#2b2e33','#454a50',7,.8,.95,0,.3); con=T_('h7c','#8a8d90','#b7b8b6',2,.7,.9,0,.15); box((11,7,.3),(0,0,-1.5),dk,.01)
        for sg in(-1,1):                                   # 아래(-y) 쪽 판이 고정, 위쪽 판이 늘어난다
            ye=sg*(gap/2+tl/2) if False else (-(tl+1.3)/2 if sg<0 else -(tl+1.3)/2+tl+gap)
            box((10.6,9,.5),(0,ye+sg*4.5,-.25),asp,.03); box((10.6,.55,.54),(0,ye+sg*.28,-.25),st,.02)
            for i in range(n):
                x=(i-(n-1)/2)*W_+(-.36 if sg<0 else .36); pts=[(x-.33,0),(x+.33,0),(x+.24,1),(x-.24,1)]; vs=[(px,ye-sg*py*tl,zz) for zz in(-.45,.02) for px,py in pts]; me=bpy.data.meshes.new('tt'); me.from_pydata(vs,[],[(0,1,2,3),(4,5,6,7)]+[(k,(k+1)%4,4+(k+1)%4,4+k) for k in range(4)]); me.update(); ob('tt',me,m=st); [cyl((x+q,ye+sg*.28,.02),(x+q,ye+sg*.28,.06),.07,M('#5b636b',.3,.9),n=6) for q in(-.18,.18)]
            for s_ in(-1,1): box((.16,9,.02),(s_*4.75,ye+sg*4.9,.012),M('#e8ebee',.6,0,.1),.002)
            if sg>0:
                for i in range(4): box((.16,1.1,.02),(0,ye+1.5+i*1.9,.012),M((1,.66,.05),.6,0,.1),.002)
                xj=(3-(n-1)/2)*W_+.36; jball((xj,ye-.55,.16),.24,.4,0); L=bpy.data.lights.new('pl','POINT'); L.energy=14; L.color=(1,.4,.1); ob('pl',L,(xj,ye-.9,1.2))
                if w>.03: arrow((-3.55,ye+2.75,.3),(-3.55,ye+1.25,.3),YM,.12)
        if w<.95: pass
        k_=pop(t,TJ+.1)
        if k_ and t<TB+.1: tag('이음매',(0,-.2,.6),124,yl,min(1,k_)*(1-ease(t,TB-.05,TB+.1)),max(.05,k_))
        tag('겨울',(-3.6,5.4,.3),96,'#bfe3ff',1-ease(t,TB+.3,TB+.5)); k_=pop(t,TB+.5)
        if k_: tag('여름',(-3.6,5.4,.3),96,'#ffb37a',min(1,k_),max(.05,k_))
        k_=pop(t,TB+.15)
        if k_ and t<TB+.95: tag('비워 둔 자리',(0,-.3,.6),96,yl,min(1,k_)*(1-ease(t,TB+.8,TB+.95)),max(.05,k_))
        k_=pop(t,TB+1.1)
        if k_: tag('늘어나도 괜찮아!',(0,-3.2,.5),96,yl,min(1,k_),max(.05,k_))
        an=math.radians(58); D=15.8; cam((-.3+.6*sm(u/5),.5-D*math.cos(an),D*math.sin(an)),(0,.5,0),46)
    else:                                                 # 예고 : 겨울밤 우리 집의 열
        u=t-s0(6)+.25; zf=-3.6; h3_night(t,zf,False); wl=T_('h7h','#c9b290','#e6d3b4',2,.7,.85,0,.15); rf=T_('h7r','#3a2a33','#5b4450',4,.6,.8,0,.3); x=.35; box((5.0,3.2,3.3),(x,1.6,zf+1.65),wl,.04); y0=-.02
        for s_ in(-1,1): o=box((3.75,4.0,.22),(x+s_*1.48,1.5,zf+4.25),rf,.04,rot=(0,s_*.62,0)); o=box((3.6,3.9,.12),(x+s_*1.50,1.5,zf+4.43),M('#eef4ff',.8),.05,rot=(0,s_*.62,0))
        me=bpy.data.meshes.new('gb'); me.from_pydata([(x-2.5,y0,zf+3.3),(x+2.5,y0,zf+3.3),(x,y0,zf+5.05)],[],[(0,1,2)]); ob('gb',me,m=wl); win=M((1,.56,.16),.4,0,2.6); fr=M('#5a3a22',.6)
        for dx in(-1.35,1.35): box((1.25,.10,1.25),(x+dx,y0,zf+1.95),win,.02); box((.08,.16,1.3),(x+dx,y0-.04,zf+1.95),fr,.01); box((1.3,.16,.08),(x+dx,y0-.04,zf+1.95),fr,.01); box((1.5,.30,.12),(x+dx,y0-.10,zf+1.27),fr,.02)
        box((.85,.12,1.75),(x,y0,zf+.9),T_('h7d','#6b2f1c','#8f4a2c',3,.5,.7,0,.1),.03); ball((x+.28,y0-.1,zf+.9),.06,M('#e0b04a',.25,.9)); box((.6,.6,1.3),(x+1.5,1.5,zf+5.0),T_('h7k','#7a3a28','#9c5238',4,.7,.9,0,.3),.03); area((x,-3,zf+2.2),2,70,(1,.55,.2),(x,-1,zf))
        hot=lambda al:M((1,.36,.06),.4,0,round(2.4*al,1))
        for (px,pz),(dx,dz) in(((-2.3,-1.65),(-1,.12)),((3.0,-1.65),(1,.12)),((-1.5,1.0),(-.55,.85)),((2.1,1.0),(.55,.85)),((.35,1.75),(0,1))):   # 새어 나가는 열
            q=(t*.75+px*.37)%1; L_=[]
            for i in range(22): s_=i/21*1.25; o=.13*math.sin(s_*9-t*7); L_.append((px+dx*(s_+.25*q)-dz*o,-.6,pz+dz*(s_+.25*q)+dx*o))
            al=ease(u,.5,1.0); 
            if al>.05: curve(L_,.065*al,hot(1)); a_,b_=Vector(L_[-3]),Vector(L_[-1]); d=(b_-a_).normalized(); cyl(b_,b_+Vector((dx,0,dz))*.34,.17*al,hot(1),.001)
        X=roll(-6.2,-3.3,u,.1,1.5,.42); jball((X[0],-2.2,zf+.42),.42,X[1],0); k_=pop(t,CH('어떻게 하면')+.5)
        if k_: tag('?',(-3.3,-2,1.0),210,yl,min(1,k_),max(.05,k_))
        cam((-.35+.7*sm(u/3.6),-17.2,.9),(0,0,.25),56)
SC['heat7']=dict(f=heat7)
