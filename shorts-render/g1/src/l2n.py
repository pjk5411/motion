def gelm(col,core,rim,p_=.35):                     # 속이 비치고 가장자리가 빛나는 젤리 같은 막
    def f(A,L):
        e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=1.0; lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=p_; q=A('ShaderNodeMapRange'); q.inputs[1].default_value=.05; q.inputs[2].default_value=.95; q.inputs[3].default_value=core; q.inputs[4].default_value=rim; L(lw.outputs['Facing'],q.inputs[0])
        g=A('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.16; g.inputs[0].default_value=(1,1,1,1); m0=A('ShaderNodeMixShader'); m0.inputs[0].default_value=.10; L(A('ShaderNodeBsdfTransparent').outputs[0],m0.inputs[1]); L(g.outputs[0],m0.inputs[2]); mx=A('ShaderNodeMixShader'); L(q.outputs[0],mx.inputs[0]); L(m0.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    return emi(('gel',tuple(round(v,2) for v in col),round(core,2),round(rim,2),p_),f)
def gel(P,th,m,y=0,ex=2.2,parent=None):            # 윤곽을 부풀려 통통하게
    P=np.array(P); c=P.mean(0); n=len(P); K=12; vs=[]; fs=[]
    for sg in(-1,1):
        for k in range(K+1): s=math.sin(math.pi/2*(1-k/K)) if k<K else .0005; h=th*(1-s**ex)**(1/ex) if s<1 else 0; vs+=[(c[0]+(a-c[0])*s,y+sg*h,c[1]+(b-c[1])*s) for a,b in P]
    for q in(0,1):
        o=q*(K+1)*n
        for k in range(K):
            for i in range(n): j=(i+1)%n; f=(o+k*n+i,o+k*n+j,o+(k+1)*n+j,o+(k+1)*n+i); fs.append(f if q else f[::-1])
    me=bpy.data.meshes.new('gel'); me.from_pydata(vs,[],fs); me.shade_smooth(); o=ob('gel',me,m=m,parent=parent); o.visible_shadow=False; return o
def micro(t,c=(.02,.30,.34),c2=(.10,.75,.80),cells=1):     # 현미경으로 들여다본 어두운 물속
    bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(c[0]*.10,c[1]*.10,c[2]*.12,1); bg.inputs[1].default_value=1
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); d=A('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(0,20,1.5); L(g.outputs['Position'],d.inputs[0]); q=A('ShaderNodeMapRange'); q.inputs[1].default_value=0; q.inputs[2].default_value=17; L(d.outputs['Value'],q.inputs[0]); r=ramp(A,L,q.outputs[0],((0,tuple(v*.62 for v in c)),(.45,tuple(v*.22 for v in c)),(1,tuple(v*.03 for v in c)))); e=A('ShaderNodeEmission'); L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-40,20,-40),(40,20,-40),(40,20,40),(-40,20,40)],emi(('mbg',c),f)); rg=random.Random(6)
    for i,(x,z,y,s) in enumerate(((-6.2,4.6,9,2.6),(5.8,5.6,11,3.0),(7.0,-3.6,8,2.4),(-7.4,-3.2,11,3.0),(.6,8.2,13,2.6),(1.2,-7.8,9,2.8)) if cells else ()):
        x+=.35*math.sin(t*.35+i); z+=.30*math.cos(t*.3+i*2); gel(blob(x,z,s,s*.9),s*.45,gelm(c2,.02,.30),y); ball((x-.2*s,y,z+.1*s),s*.24,gelm(tuple(min(1,v*1.1) for v in c2),.10,.35))
    for i in range(70): x,y,z=rg.uniform(-8,8),rg.uniform(-5,9),rg.uniform(-8,8); ball((x+.4*math.sin(t*.5+i),y,z+.35*math.sin(t*.4+i*1.7)),rg.choice((.018,.03,.05)),M(tuple(min(1,.35+v) for v in c2),.5,0,rg.choice((.8,1.6,3))))
    area((-5,-7,7),4,520,(.72,.92,1),(0,0,0)); area((6,5,5),4,600,(.45,1,.90),(0,0,0)); area((3,-8,-4),3,140,(1,.72,.80),(0,0,0)); S.collection.objects[-1].visible_glossy=False
def org(x,z,a,m,sy,rot,y=-.10,rib=None):
    o=ob('or',sph(1,m,(1,.62,sy)),(x,y,z)); o.scale=(a,a,a); o.rotation_euler=(0,rot,0)
    if rib=='mi': curve([(-.72+i*.18,-.57*(1-.25*abs(i-4)/4),(-1 if i%2 else 1)*sy*.45) for i in range(9)],.06,M((1,.78,.70),.5,0,1.2),parent=o)
    if rib=='ch':
        for i in(-1,0,1):
            for j in(-1,0,1): p=Vector((i*.42,-.55+.10*abs(i),j*.24)); cyl(p-Vector((0,0,.07)),p+Vector((0,0,.07)),.15,M((.10,.42,.10),.5,0,.25)).parent=o
    return o
def nuc(x,z,r,g=0,u=1,rot=0):                      # 핵 : 화살표에서 나온 공이 둘로 갈라져 하나씩 된다 (빛나는 줄이 남는다)
    if u<=0: return
    c=tuple(a+(b-a)*sm(u) for a,b in zip((.95,.155,.012),(.42,.22,.85))); e=bpy.data.objects.new('nc',None); S.collection.objects.link(e); e.location=(x,-.16,z); e.rotation_euler=(0,rot,0); ob('nu',sph(r,mat('nuc%.2f'%u,c,.28,0,c,.45+1.3*g)),parent=e); glowline(e,(r,r,r),2); engrave(e,r*1.0,onball(r),1)
def animal(cx,cz,r,sx=1,sz=1,hl='',nu=1):
    P=blob(cx,cz,r*sx,r*sz); gl=hl=='mem'; gel(P,.62,gelm((1,.42,.55),.16,.95)); curve([(a,0,b) for a,b in P],.045+(.055 if gl else 0),M((1,.25,.42),.35,0,1.0+3.2*gl),True)
    nuc(cx+AN_[0]*r*sx,cz-AN_[1]*r*sz,r*.25*(1.2 if hl=='nu' else 1),1.0*(hl=='nu'),nu); [org(cx+a*r*sx,cz-b*r*sz,r*.16*(1.3 if hl=='mi' else 1),M((.95,.22,.20),.3,0,1.5 if hl=='mi' else .30),.52,q,rib='mi') for a,b,q in AM]
    rg=random.Random(2); [ball((cx+rg.uniform(-.65,.65)*r*sx,rg.uniform(-.25,.2),cz+rg.uniform(-.65,.65)*r*sz),.028,M((1,.70,.78),.5,0,1.2)) for _ in range(26)]
def plant(cx,cz,w,h,hl='',tw=None,nu=1,ch=1):
    k=min(w,h); t=tw or k*.075; g=hl=='wall'; O=rrect(cx,cz,w-t,h-t,k*.12); I=rrect(cx,cz,w-2*t,h-2*t,k*.09); m=T_('wal%d'%g,'#4f7a1e','#a9d14a',5,.45,.7,0,.5,9,fine=4)
    if g: q=m.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(.75,1,.12,1); q.inputs['Emission Strength'].default_value=1.1
    for y in(-.30,0,.30): curve([(a,y,b) for a,b in O],t*.56,m,True)
    curve([(a,-.30-t*.55,b) for a,b in O],.022,M((.80,1,.35),.4,0,1.6+3*g),True)
    gel(I,.50,gelm((.35,.95,.55),.10,.70),ex=5); f=hl=='mem'; curve([(a,-.12,b) for a,b in I],.035+(.055 if f else 0),M((1,.25,.42),.35,0,1.0+3.2*f),True); X=lambda p:cx-w/2+p*w; Z=lambda p:cz+h/2-p*h
    nuc(X(PNU[0]),Z(PNU[1]),k*.125*(1.2 if hl=='nu' else 1),1.0*(hl=='nu'),nu); [org(X(a),Z(b),k*.080*(1.3 if hl=='mi' else 1),M((.95,.22,.20),.3,0,1.5 if hl=='mi' else .30),.52,q,rib='mi') for a,b,q in PMI]
    [org(X(a),Z(b),k*.076*(1.22 if hl=='chl' else 1),M((.13,.62,.10),.3,0,1.3 if hl=='chl' else .22),.58,q,rib='ch') for a,b,q in PCH]
def press(t,f,zb=-3.0,k=1,arrow_=True,nu=1):       # 원본 : 입안 상피세포 -46 %, 잎의 세포 -6 %
    gl=clear((.90,.98,1),.45,.10,(.35,.80,.95)); ed=M((.45,.90,1),.3,0,2.0); H=4.0*k; ha,hp=H*(1-.46*f),H*(1-.06*f); wa=1+.34*f
    def plate(x,z,w): box((w,2.0,.24),(x,0,z),gl,.05); [curve([(x-w/2,-1.0,z+a),(x+w/2,-1.0,z+a)],.020,ed) for a in(-.11,.11)]
    plate(0,zb-.13,9.4); animal(-2.25,zb+ha/2+.02,H/2/1.02*.94,wa*.90,ha/H,nu=nu); plant(2.25,zb+hp/2+.02,H*.93*(1+.03*f),hp-.1,nu=nu)
    for x,h in((-2.25,ha),(2.25,hp)):
        z=zb+h; plate(x,z+.17,4.1)
        if arrow_: garrow((x,-.2,z+1.75+.35*(1-f)),(x,-.2,z+.36+.35*(1-f)),.15)
def l2(t):
    if t<s0(2)-.2:
        micro(t); T1=.62; q=opening(t,(-2.35,-6,2.52),.0128,(0,-1.2,.55),T1,.40); v=ease(t,T1,1.0); f=ease(t,1.05,1.65)*(1-ease(t,s0(1)+.9,s0(1)+1.7)); press(t,f+.03*math.sin(t*22)*math.exp(-4*max(0,t-1.65))*(t>1.65),zb=-3.3,k=.92,nu=ease(t,.92,1.25) if t>.98 else 0)
        if q: p,r_,sp=q; jball(p,r_,sp,0)
        elif t<=.98:                                      # 공이 둘로 갈라져 각 세포 속으로
            for x,z in((-2.60,-1.15),(1.45,-.70)): p=(x*v,-1.2+1.05*v,.55+(z-.55)*v+.9*4*v*(1-v)*.5); jball(p,.40+.05*v,v*4*(1 if x>0 else -1),0)
        puff((0,-1.2,.55),.8,(t-T1)/.3)
        if 1.05<t<s0(1)+.6: tag('같은 힘',(0,-.4,1.75),76,'#ffffff',ease(t,1.05,1.2))
        u=sm(t/s0(2)); cam((-.35+.7*u,-17.3+.9*u,.6),(0,0,-.15),56,.5)
    elif t<s0(4)-.3:
        micro(t); u=t-s0(3); hl='' if u<0 else 'nu' if u<.6 else 'mem' if u<1.35 else 'mi'; b=.06*math.sin(t*2); animal(-2.3,-.6+b,1.95,1,1.12,hl); plant(2.3,-.6-b,3.7,4.5,hl)
        tag('입안 상피세포',(-2.3,-.5,2.30),64); tag('잎의 세포',(2.3,-.5,2.30),64)
        if hl: k_=pop(t,s0(3)+(0 if hl=='nu' else .6 if hl=='mem' else 1.35),.2); tag(dict(nu='핵',mem='세포막',mi='마이토콘드리아')[hl],(0,-.9,3.55),96,'#ffd60a',1,max(.05,k_))
        v=sm((t-s0(2))/(s0(4)-s0(2))); cam((-.35+.7*v,-17.3+.7*v,.6),(0,0,.05),56,.5)
    elif t<s0(6)-.3:
        u=t-s0(4)+.3; micro(t)
        if t<s0(5)-.1:
            plant(0,-.15,5.4,6.2,'wall' if u>1.2 and int(u*3)%4 else ''); k_=pop(u,1.5)
            if k_: tag('단단한 벽',(1.15,-1.0,3.85),84,'#ffd60a',min(1,k_),max(.05,k_)); LEAD.append(((1.6,-1.0,3.50),(2.35,-.8,2.35),'#ffd60a',min(1,k_)))
        else: v=t-s0(5); press(t,ease(v,.0,.6)*(1-ease(v,1.9,2.4)))
        cam((.35*math.sin(t*.5),-17+.5*sm(u/6),.6),(0,0,.1),56,.5)
    elif t<s0(7)-.35:
        u=t-s0(6)+.3; micro(t,(.05,.30,.16),(.30,.85,.40)); plant(0,-.1,6.2,6.5,'chl' if u>.3 else ''); k_=pop(u,2.2); z=ease(u,.1,1.2)
        if u>1.2:                                         # 햇빛 줄기
            a=ease(u,1.2,1.9)
            def f_(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(1,.80,.30,1); g=A('ShaderNodeNewGeometry'); sp=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],sp.inputs[0]); L(_mapr(A,L,sp.outputs[2],-5.0,3.5,0,.026*a),e.inputs[1]); ad=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],ad.inputs[0]); L(e.outputs[0],ad.inputs[1]); return ad.outputs[0]
            for i in range(4):
                for j in range(7): x=-5.2+i*1.7; C_=lambda z:x+.4+3.55*(6.5-z)/9.9; W_=lambda z:(.4+.25*(6.5-z)/9.9)*(1-.13*j); y_=-1.3-i*.02-j*.002; quad([(C_(13)-W_(13),y_,13),(C_(13)+W_(13),y_,13),(C_(-13)+W_(-13),y_,-13),(C_(-13)-W_(-13),y_,-13)],emi(('ray%.2f'%a,),f_))
        if k_: tag('엽록체',(.25,-1.0,-.45),104,'#ffd60a',min(1,k_),max(.05,k_))
        cam((0,-17.4+1.0*z,.7),(0,0,.1),56,.5)
    else:                                                 # 예고 : 근육세포 더미 위로 공이 통통
        u=t-s0(7)+.35; micro(t,(.30,.05,.05),(.90,.25,.22)); random.seed(8); mm=[gelm(c,.42,1.0) for c in((.85,.13,.10),(1,.26,.20))]
        for i in range(26):
            u0=u-.054*i+.4
            if u0<0: continue
            r,c=i//5,i%5; z=-3.75+r*.72+(max(0,2.2-7*u0*u0) if u0<.6 else 0); x=(c-2+(r%2)*.5-.25)*1.72; y=random.uniform(-.4,.4); o=ob('ms',lathe([(.0001,-1.02),(.10,-.75),(.25,-.30),(.31,0),(.25,.30),(.10,.75),(.0001,1.02)],mm[(r+c)%2],24),(x,y,z)); o.rotation_euler=(0,math.pi/2+random.uniform(-.08,.08),0); ball((x,y-.06,z),.13,M((.42,.22,.85),.3,0,.7),(1.4,.8,.9))
        top=-3.75+4*.72+.31+.55; v=max(0,u-1.35); hh=abs(math.cos(4.3*v))*math.exp(-1.0*v)*2.6; jball((-1.6+.42*v,-.5,top+hh),.55,v*1.2,0) if u>1.0 else None
        k_=pop(u,1.6)
        if k_: tag('?',(1.5,-.6,2.3),230,'#ffd60a',min(1,k_),max(.05,k_))
        v=sm(u/3); cam((-.35+.7*v,-17.3+.7*v,.7),(0,0,.0),56,.5)
