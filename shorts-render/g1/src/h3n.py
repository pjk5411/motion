def heatcol(u):
    K=((0,(.05,.16,.50)),(.35,(.45,.10,.45)),(.65,(.95,.20,.05)),(1,(1,.72,.16))); u=max(0,min(1,u))
    for (a,c),(b,d) in zip(K,K[1:]):
        if u<=b: v=(u-a)/(b-a); return tuple(round(x+(y-x)*v,2) for x,y in zip(c,d))
    return K[-1][1]
def rod(a,b,r,f,n=36,base=(.32,.35,.40)):          # 달궈지는 쇠막대 : 차가운 곳은 쇠빛, 뜨거운 곳은 붉게 빛남
    a,b=Vector(a),Vector(b)
    for i in range(n):
        u=max(0,min(1,f((i+.5)/n))); q=sm(u*1.6); c=tuple(round(x+(y-x)*q,2) for x,y in zip(base,(1,.22+.45*u*u,.03+.20*u**3))); cyl(a+(b-a)*(i/n),a+(b-a)*((i+1)/n+.002),r,M(c,.32,round(.9*(1-q),1),round(3.2*max(0,u-.12)**1.4,1),(1,.20+.40*u*u,.02)),n=28)
def flame(x,y,z,w,h,t,sd=0):                       # 불꽃 : 위로 흐르는 무늬로 만든 진짜 같은 불
    def f(A,L):
        uv=A('ShaderNodeUVMap'); sp=A('ShaderNodeSeparateXYZ'); L(uv.outputs[0],sp.inputs[0])
        def ma(op,a,b=None):
            q=A('ShaderNodeMath'); q.operation=op
            for i,v in enumerate((a,b)):
                if v is None: continue
                if isinstance(v,(int,float)): q.inputs[i].default_value=v
                else: L(v,q.inputs[i])
            return q.outputs[0]
        U,V=sp.outputs[0],sp.outputs[1]; cb=A('ShaderNodeCombineXYZ'); L(ma('MULTIPLY',U,2.4),cb.inputs[0]); L(ma('SUBTRACT',ma('MULTIPLY',V,2.0),t*2.3),cb.inputs[1]); cb.inputs[2].default_value=sd*7.3+t*.5
        no=A('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.0; no.inputs['Detail'].default_value=5; no.inputs['Distortion'].default_value=.7; L(cb.outputs[0],no.inputs['Vector']); n=ma('SUBTRACT',no.outputs[0],.5)
        x_=ma('ABSOLUTE',ma('ADD',ma('MULTIPLY',ma('SUBTRACT',U,.5),2),ma('MULTIPLY',ma('MULTIPLY',n,V),1.5))); wd_=ma('MULTIPLY',ma('POWER',ma('SUBTRACT',1,V),.75),ma('MINIMUM',1,ma('ADD',.55,ma('MULTIPLY',V,3))))
        d=ma('ADD',ma('SUBTRACT',wd_,x_),ma('MULTIPLY',n,.9)); r=ramp(A,L,d,((.02,(0,0,0)),(.16,(.75,.05,.004)),(.42,(1,.24,.02)),(.75,(1,.58,.10)),(1,(1,.86,.45)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=3.4; L(r.outputs[0],e.inputs[0]); a=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],a.inputs[0]); L(e.outputs[0],a.inputs[1]); return a.outputs[0]
    quad([(x-w,y,z),(x+w,y,z),(x+w,y,z+h),(x-w,y,z+h)],emi(('fl',x,y,sd),f))
def h3_fire(x,z,t,s=1,y=0):
    bk=T_('bark','#1a100a','#4a2c18',4,.7,.95,0,.9,9,stretch=(1,1,1),fine=4); random.seed(2)
    for i in range(6):
        a=i*1.05+.3; p=Vector((math.cos(a)*1.05*s,math.sin(a)*.95*s,0)); cyl(Vector((x,y,z+.72*s))-p*.10,Vector((x,y,z+.10*s))+p,.145*s,bk)
    for i in range(26): a=random.uniform(0,6.28); q=random.random()**.6*.62*s; ball((x+q*math.cos(a),y+q*math.sin(a),z+.10*s),.09*s,M(random.choice(((1,.16,.02),(1,.35,.05),(.30,.04,.01))),.8,0,random.choice((.6,2.5,5))),(1,1,.7))
    for i in range(11): a=i*.571; ball((x+1.30*s*math.cos(a),y+1.15*s*math.sin(a),z+.10*s),.24*s,T_('stn','#23262c','#5a606a',3,.7,.95,0,.6),(1.1,1,.75))
    flame(x,y+.25,z+.10*s,1.05*s,3.0*s,t,1); flame(x-.12*s,y-.10,z+.05*s,.80*s,2.3*s,t*1.1,2); flame(x+.18*s,y-.35,z,.62*s,1.6*s,t*1.2,3)
    for i in range(16):                                                           # 불티
        ph=(t*.55+i*.137)%1; ball((x+.5*s*math.sin(i*2.1)+.35*math.sin(t*2+i)*ph,y-.3+.4*math.cos(i*1.7),z+.8*s+ph*4.2*s),.028*(1-ph*.6),M((1,.45,.08),.5,0,9))
    L=bpy.data.lights.new('f','POINT'); L.energy=(520+60*math.sin(t*17)+40*math.sin(t*29))*s*s; L.color=(1,.42,.12); L.shadow_soft_size=.45; o=ob('f',L,(x,y-.9,z+1.5*s)); o.visible_glossy=False
def pine(x,y,z,h,sd):                              # 눈 쌓인 전나무
    k=('pine',sd%4)
    if k not in _s:
        rg=np.random.default_rng(sd%4+3); vs=[];fs=[]; n=34
        for q in range(9):
            r=.30*(1-q/9.6)**.9; z0=.10+q*.098; z1=z0+.19; b=len(vs); vs.append((0,0,z1))
            for i in range(n): a=2*math.pi*i/n+q*.4; rr=r*(1 if i%2 else .62)*rg.uniform(.82,1.12); vs.append((rr*math.cos(a),rr*math.sin(a),z0-.030*(i%2)+rg.uniform(-.012,.012)))
            fs+=[(b,b+1+i,b+1+(i+1)%n) for i in range(n)]
        me=bpy.data.meshes.new('pn'); me.from_pydata(vs,[],fs); me.materials.append(T_('pn1','#061512','#12332a',9,.8,.95,0,.5)); me.materials.append(T_('pn2','#8fa6cc','#dfe9ff',5,.6,.9,0,.4))
        for p in me.polygons: p.material_index=1 if rg.random()<.42 else 0
        _s[k]=me
    o=ob('pn',_s[k],(x,y,z)); o.scale=(h,)*3; o.rotation_euler=(0,0,sd*1.3); cyl((x,y,z-.2),(x,y,z+h*.16),h*.025,M('#1a100a',.9))
def h3_night(t,zf=-3.6,tent=True):                 # 눈 내리는 밤 캠핑장
    bg=wd.node_tree.nodes['Background']; A=wd.node_tree.nodes.new; L=wd.node_tree.links.new
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(.012,.022,.060,1); bg.inputs[1].default_value=.55
    def sky(A,L): r=ramp(A,L,zfac(A,L,zf,zf+30),((0,(.050,.10,.24)),(.35,(.012,.030,.10)),(1,(.002,.005,.022)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,45,zf-8),(60,45,zf-8),(60,45,60),(-60,45,60)],emi('nsky',sky)); rg=random.Random(4)
    for i in range(130): ball((rg.uniform(-22,22),44,rg.uniform(3,30)),rg.choice((.03,.045,.07)),M((.85,.92,1),.5,0,rg.choice((3,6,12))))
    ball((11.5,43,27.2) if t<s0(2)-.2 else (9.5,43,19.5),1.5,M((.95,.97,1),.5,0,2.6))
    sn=T_('snow','#9fb4d8','#eaf1ff',1.2,.45,.75,0,.35,9,fine=14)
    grid(-32,32,np.linspace(-16,44,136),150,lambda X_,Y_:zf+.16*np.sin(X_*.55+.6)*np.cos(Y_*.42)+.07*np.sin(X_*1.7+Y_*1.1)+.030*np.sin(X_*4.1-Y_*2.7)+np.maximum(0,Y_-9)*.05-.10*np.exp(-(X_**2+Y_**2)/9),sn)
    for i,(x,y,h) in enumerate(((-6.4,12,9.5),(-3.4,16,8.5),(6.6,13,10.5),(3.4,18,8),(-10,17,12),(10.5,19,12),(-.4,24,9),(-6.5,25,12),(6.5,27,13),(13,26,13),(-14,24,14))): pine(x,y,zf+max(0,y-9)*.05-.1,h,i)
    if tent:                                                                      # 불 켜진 텐트
        tx,ty=4.3,8.5; me=bpy.data.meshes.new('tent'); me.from_pydata([(-1.9,-1.4,0),(1.9,-1.4,0),(0,-1.4,2.5),(-1.9,2,0),(1.9,2,0),(0,2,2.5)],[],[(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2)]); o=ob('tent',me,(tx,ty,zf),m=T_('tnt','#a8481a','#e0782e',3,.6,.8,0,.2)); q=me.materials[0].node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(1,.32,.06,1); q.inputs['Emission Strength'].default_value=.75; curve([(tx-1.9,ty-1.42,zf),(tx,ty-1.42,zf+2.5),(tx+1.9,ty-1.42,zf)],.05,M('#2a1408',.7)); curve([(tx,ty-1.43,zf),(tx,ty-1.43,zf+2.4)],.035,M((1,.75,.35),.5,0,4))
    for i in range(110):                                                          # 내리는 눈
        z=9-((t*.85+i*.373)%13); y=(-3.5,3,6,9)[i%4]+(i*.71%2); 
        if z>zf: ball((((i*2.917)%17)-8.5+.30*math.sin(t*1.1+i),y,z),.030+.018*(i%3),M('#ffffff',.6,0,.55))
    area((-6,-8,9),5,420,(.42,.60,1),(0,0,-1)); area((7,8,7),5,520,(.45,.62,1),(0,0,-1))
def h3(t):
    if t<s0(2)-.2:                                        # 공이 화살표에서 나와 손잡이가 된다 → 끝만 불에 닿았는데 손잡이까지 뜨거워짐
        h3_night(t); h3_fire(-2.45,-3.6,t,1.15,.2); T1=.85; w=ease(t,-.4,1.9); a,b=Vector((-2.45,-.1,-1.55)),Vector((1.75,-.1,.10)); d=(b-a).normalized(); e=b+d*.55; k=1-.9*math.exp(-max(0,t-T1)*9)*(0<t-T1); 
        dz=.10*math.exp(-6*max(0,t-T1))*math.sin(26*(t-T1)) if t>T1 else 0; b=b+Vector((0,0,dz)); e=e+Vector((0,0,dz)); rod(a,b,.115,lambda x:max(0,min(1,1.25*w-x*(1.45-.80*w))))
        for x_ in(1.05,): cyl((x_-.45,.25,-3.7),(x_+.06,0,-.05),.085,T_('bark','#1a100a','#4a2c18',4,.7,.95,0,.9,9,fine=4)); cyl((x_+.55,-.35,-3.7),(x_-.04,-.05,.0),.085,T_('bark','#1a100a','#4a2c18',4,.7,.95,0,.9,9,fine=4))
        q=opening(t,(-2.35,-6,2.52),.0128,tuple(e),T1,.62); hot=ease(t,1.5,2.5)
        if q: p,r_,sp=q; mu=(t-.50)/.32; morph(p,(r_,)*3,mu,'#8a5a34',0,.55,rot=(0,sp*(1-sm(mu)),0)) if mu>0 else jball(p,r_,sp,0); puff(p,.95,(t-.58)/.35)
        else:
            c=tuple(lerp(x,y,hot) for x,y in zip(hx('#8a5a34'),(1,.13,.03))); m=mat('hd',c,.5,0,(1,.14,.02),1.9*hot); g=bpy.data.objects.new('h',None); S.collection.objects.link(g); g.location=e; ob('hb',sph(.62,m),parent=g); glowline(g,(.62,.62,.62),2); engrave(g,.62,onball(.62),1)
        if hot>.1:
            for i in range(4):
                X=e.x-.45+i*.30; curve([(X+.10*math.sin(j*.55+t*7+i),e.y-.1,e.z+.80+j*.075) for j in range(int(15*hot))] if hot>.2 else [(X,0,e.z+.8),(X,0,e.z+.82)],.028,M((1,.35,.18),.5,0,1.5*hot))
            L=bpy.data.lights.new('hl','POINT'); L.energy=70*hot; L.color=(1,.25,.06); ob('hl',L,(e.x,-1.6,e.z+.5))
        u=sm(t/s0(2)); cam((-.35+.7*u,-17.3+1.1*u,1.0),(0,0,-.1),56,.32)
    elif t<s0(6)-.35:                                     # 막대 속 : 제자리에서 흔들림만 전해진다
        u=t-s0(2)+.2; h3_night(t,-4.7,False); nx,nz,sp=10,6,.90; zc=.35; h3_fire(-4.05,-4.60,t,.74,-.2)
        box((9.7,.25,6.15),(0,.75,zc),M((.012,.022,.045),.25,.3),.18); ed=lambda c,k_:M(c,.3,0,k_)
        for i in range(24): U=i/24; T_e=sm(((t-s0(2)-1.2)*2.05-U*9.5)/2.2)*(1-.4*U); c=tuple(round(x+(y-x)*T_e,2) for x,y in zip((.25,.60,1),(1,.25,.10))); [curve([(-4.8+9.6*U,.1,zc+q*3.0),(-4.8+9.6*(U+1/24),.1,zc+q*3.0)],.045,ed(c,1.6)) for q in(-1,1)]
        a=s0(2)+1.2; w=(t-a)*2.05
        for i in range(nx):
            T_h=sm((w-i*.95)/2.2)*(1-.045*i)
            for j in range(nz):
                ph=i*2.1+j*1.7; am=.030+.140*T_h; f1=9+(i*7+j*3)%5; x=(i-4.5)*sp+am*math.sin(f1*1.9*t+ph); z=zc+(j-2.5)*sp+am*math.cos(f1*1.7*t+ph*1.3); me_=(i==3 and j==3)
                if me_:
                    jball((x,-.08,z),.265,.5*math.sin(f1*1.9*t+ph)*T_h,0)
                    if t>s0(4)-.15: c=((i-4.5)*sp,zc+(j-2.5)*sp); k_=pop(t,s0(4)-.15); curve([(c[0]+.50*k_*math.cos(q),-.45,c[1]+.50*k_*math.sin(q)) for q in np.linspace(0,6.28,48)],.030,M((1,.84,.04),.4,0,3),True); tag('제자리에서 흔들흔들',(c[0]+.4,-.45,zc+3.75),66,'#ffd60a',min(1,k_),max(.05,k_)); LEAD.append(((c[0]+.2,-.45,zc+3.40),(c[0]+.06,-.45,c[1]+.60),'#ffd60a',min(1,k_)))
                else: c=tuple(round(p+(q-p)*T_h,2) for p,q in zip((.07,.30,.95),(.95,.05,.16))); ball((x,-.05,z),.265,M(c,.25,0,round(.30+.55*T_h,1)))
        v=sm(u/(s0(6)-s0(2))); area((0,-8,4),4,240,(.75,.85,1),(0,0,0)); S.collection.objects[-1].visible_glossy=False; cam((-.35+.7*v,-17.3+.8*v,.9),(0,0,.05),56,.45)
    elif t<s0(7)-.35:                                     # 구리·철·유리 : 실제 열확산율, 30배 빠르게. 촛농으로 붙인 구슬이 녹아 떨어진다
        U=max(0,t-s0(6)+.05); u=U*30; h3_night(t,-4.6,False); X0,X1=-2.35,4.0; bx=.40; fr=(bx-X0)/(X1-X0)
        for k,(n,al,c,bs) in enumerate((('구리',1.11e-4,'#ff9a5c',(.72,.30,.13)),('철',2.3e-5,'#dfe6ee',(.40,.43,.48)),('유리',3.4e-7,'#9fe6f5',(.35,.62,.68)))):
            z=2.75-k*2.35; box((9.0,.25,1.95),(0,.9,z-.12),M((.012,.020,.038),.25,.3),.14); ht=lambda x,al=al,u_=u:math.erfc(x*.20/(2*math.sqrt(al*max(u_,1e-3)))); rod((X0,-.1,z+.25),(X1,-.1,z+.25),.24,ht,44,bs); tag(n,(-3.55,-.1,z+.25),84,c)
            tm=next((q/20 for q in range(400) if ht(fr,al,q/20*30)>.34),99); fall=U-tm; r=.30; z0=z+.25-.24-.10-r; zb=z-.92+r
            if fall<0: P=(bx,-.12,z0); cyl((bx,-.12,z0+r-.06),(bx,-.12,z+.06),.13,M((.95,.90,.75),.5,0,.15))
            else:
                g=9; T_f=math.sqrt(2*max(.02,z0-zb)/g); P=(bx+.30*min(1,max(0,fall-T_f)*2),-.12,z0-.5*g*fall*fall if fall<T_f else zb+.16*abs(math.sin(9*(fall-T_f)))*math.exp(-5*(fall-T_f)))
            jball(P,r,(P[0]-bx)/r,0) if k==0 else ball(P,r,T_('st3','#98a1ab','#d2d9e0',5,.18,.32,.60,.03))
        flame(-2.75,-.35,-3.2,.70,7.2,t,5); L=bpy.data.lights.new('f','POINT'); L.energy=260; L.color=(1,.42,.12); ob('f',L,(-2.8,-1.8,0)).visible_glossy=False
        tag('실제보다 30배 빠르게',(0,-.3,-3.72),48,'#cfd9e8'); area((0,-8,5),4,300,(.8,.88,1),(0,0,0)); S.collection.objects[-1].visible_glossy=False; v=sm(U/(s0(7)-s0(6))); cam((-.35+.7*v,-17.3+.7*v,.7),(0,0,.0),56,.45)
    else:                                                 # 예고 : 불에 닿지 않은 눈사람이 녹는다. 공이 굴러와 구경한다
        u=t-s0(7)+.35; h3_night(t); h3_fire(-2.45,-3.6,t,1.35,.2); wh=T_('snow','#9fb4d8','#eaf1ff',1.2,.45,.75,0,.35,9,fine=14); x=2.0; s=1-.03*u; ck=M('#14161c',.4)
        for z,r in((-2.55,1.15*s),(-1.05,.82*s),(.12,.60*s)): ball((x,0,z-.05*u),r,wh)
        for a in(-.2,.2): ball((x+a-.14,-.55,.27-.05*u),.07,ck)
        for a in(-.5,-.05,.4): ball((x-.10,-.80+.05*a,-1.05+a*.9-.05*u),.065,ck)
        cyl((x-.1,-.5,.05-.05*u),(x-.62,-.95,.0-.05*u),.10,M('#ff8a2a',.6),.01); cyl((x,0,.55-.05*u),(x,0,.62-.05*u),.72,T_('felt','#0c0d11','#23262e',12,.85,.98,0,.3)); cyl((x,0,.6-.05*u),(x,0,1.3-.05*u),.45,T_('felt','#0c0d11','#23262e',12,.85,.98,0,.3)); cyl((x,0,.62-.05*u),(x,0,.80-.05*u),.465,M('#b3261e',.8))
        curve([(x+.62*math.cos(a),.62*math.sin(a),-.42-.05*u) for a in np.linspace(0,6.28,30)],.13,T_('scf','#8d1712','#d8352b',14,.85,.98,0,.5),True)
        for sg in(-1,1): curve([(x+sg*.70,-.1,-1.0-.05*u),(x+sg*1.25,-.3,-.55-.05*u),(x+sg*1.65,-.35,-.40-.05*u),(x+sg*1.85,-.4,-.10-.05*u)],.045,T_('bark','#1a100a','#4a2c18',4,.7,.95,0,.9,9,fine=4))
        for i in range(5): v=(u*.8+i*.27)%1; ball((x-1.0+.42*i,-1.0,-1.4-2.0*v*v),.06,M('#9fd8ff',.08,0,.6),(1,1,1.5))
        X=-.95+1.05*(1-math.exp(-1.1*u)); r=.42; jball((X,-2.2,-3.62+r),r,(X+1)/r,0); L=bpy.data.lights.new('pl','POINT'); L.energy=22; L.color=(1,.4,.1); ob('pl',L,(X,-3.4,-2.7))
        v=sm(u/3); cam((-.35+.7*v,-17.2+.8*v,.95),(0,0,-.15),56,.30)
