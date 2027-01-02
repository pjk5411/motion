# ================= 화학 반응 5 보존되는 질량 : 청록 타일 실험실. 강철 솜과 종이를 저울 위에서 태운다. PARKTICLE 은 철에 붙는 산소 원자 =================
R5Y='#ffd60a'; R5O='#ff8a7a'
def CR5(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def r5_lab(t,zf):                                          # 타일 벽과 흰 탁자
    nolink((.10,.13,.14)); a=T_('r5a','#0f4a52','#1b6670',1.2,.18,.34,0,.06); b=T_('r5b','#13545c','#22757f',1.2,.18,.34,0,.06); box((40,.3,40),(0,7.3,4),M('#0a2c31',.9),.02)
    for j in range(13):
        for i in range(15): box((1.52,.2,1.52),(-11.2+i*1.6,7.05,zf-1+j*1.6),a if (i*7+j*3)%5 else b,.05)
    box((30,6.4,.5),(0,2.4,zf-.25),T_('r5t','#cfd3d2','#e9ece9',1.0,.3,.5,0,.04),.06); box((30,.5,20),(0,-.5,zf-10.4),T_('r5u','#123a40','#1a4d55',1,.7,.9,0,.1),.04)
    area((-6,-8,9),5,560,(1,.94,.84),(0,0,0)); area((7,-7,5),5,260,(.72,.90,1),(0,0,0)); area((0,3,10),5,260,(.6,.95,1),(0,7,2))
def r5_scale(x,zf,val,w=4.2,c='#7dffb0'):                   # 전자저울과 숫자
    box((w,2.5,.95),(x,0,zf+.475),T_('r5s','#e4e7ea','#f6f7f8',5,.3,.45,.1,.03),.16); box((w*.90,2.3,.16),(x,0,zf+1.05),M('#aab4bd',.25,.9),.05); box((w*.66,.06,.70),(x,-1.25,zf+.47),M('#04140c',.3),.04); tag(val,(x,-1.75,zf+.47),(84 if len(val)<7 else 72) if w<4.5 else 100,c)
def r5_wool(x,y,z,p,s=1,hot=1):                            # 강철 솜. p 0 은회색 → 1 검푸르게 다 탐
    rg=random.Random(12); cs=(M('#a9b1ba',.32,.55),M((1,.30,.05),.5,0,5.5*hot+.01),M('#2c3038',.6,.3))
    for i in range(105):
        a0=rg.uniform(0,6.28); ax=rg.uniform(-1,1); r=rg.uniform(.5,1.0); cx,cy,cz=[rg.uniform(-.35,.35) for _ in '123']; f=rg.choice((2,3)); ph=rg.uniform(0,6.28); q=[]
        for k in range(22): a=a0+k/22*6.283; R_=r*(1+.16*math.sin(f*a+ph)); q.append((x+s*1.35*(R_*math.cos(a)*math.cos(ax)+cx),y+s*.75*(R_*math.sin(a)+cy),z+s*(.72+.62*(R_*math.cos(a)*math.sin(ax)*.9+.45*math.sin(a+ph)+cz))))
        b=rg.uniform(0,.80); m=cs[0 if p<b else (1 if p<b+.16 else 2)]; curve([(u,v,max(z+.04,w_)) for u,v,w_ in q],.019*s,m,True)
def r5_paper(x,y,z,p,s=1):                                 # 구긴 종이. 위에서부터 타서 재만 조금 남는다
    nx,nz=18,15; rg=random.Random(4); H=[[(rg.uniform(-.05,.05),rg.uniform(-.14,.14),rg.uniform(-.04,.04)) for i in range(nx+1)] for j in range(nz+1)]; G={'w':[],'e':[],'a':[]}
    def P(i,j,k=1): u=i/nx-.5; v=j/nz; h=H[j][i]; return (x+s*(2.3*u+h[0]),y+s*(.35*math.sin(u*7)+h[1]),z+s*(.05+1.95*v*k+h[2]*k))
    for j in range(nz):
        for i in range(nx):
            b=1-(j+.5)/nz*.82+.10*math.sin(i*1.3+j*.4)+.05*math.sin(i*2.9); b=.03+.90*max(0,min(1,b)); k='w' if p<b else ('e' if p<b+.07 else 'a')
            if k=='a':
                if (i*5+j*11)%7==0 : xx=x+s*(2.0*(i/nx-.5)); zz=z+.04+.10*s*((i*3+j)%3)/3; d=.10*s; G['a'].append([(xx-d,y-.25+.05*(j%5),zz),(xx+d,y-.25+.05*(j%5),zz+.02),(xx+d*.7,y-.2+.05*(j%5),zz+d),(xx-d*.8,y-.2+.05*(j%5),zz+d*.8)])
            else: G[k].append([P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)])
    for k,m in(('w',M('#f3ead8',.8)),('e',M((1,.34,.05),.5,0,5)),('a',M('#33302e',.95))):
        if G[k]:
            me=bpy.data.meshes.new('pp'); me.from_pydata([v for q in G[k] for v in q],[],[tuple(range(4*i,4*i+4)) for i in range(len(G[k]))]); me.materials.append(m); ob('pp',me)
def r5_burn(t,p): return .5+.5*math.sin(t*9)*.1 if 0<p<1 else 0
def r5_gas(x,y,z,t,T0,rate=.20,n=9,top=6.5,big=1,box_=None):    # 날아가는 이산화 탄소와 수증기
    for i in range(n):
        q=t-T0-i*rate
        if q<0: continue
        rg=random.Random(40+i); v=q*1.7+.1
        if box_ is None:
            px,pz=x+(-.8,.8,-.2,.5,-.5)[i%5]*big+.25*math.sin(q*1.7+i)+(-.95,.95,-.25,.5,-.6)[i%5]*q,z+v
            if pz>top: continue
        else:
            bw,z0,z1=box_; u=q*.55+rg.random(); tri=lambda w:abs((w%2)-1)*2-1; px=x+bw*tri(u*1.1+rg.random()*2); pz=lerp(z+min(1,q)*.5,lerp(z0,z1,(tri(u*.8+rg.random()*2)+1)/2),min(1,q))
        a=q*1.2+i; s=.42*big*min(1,q/.25); py=y-.6
        if i%2==0: o=.93*s; ball((px,py,pz),.60*s,M('#3a4049',.3,0,.35)); [ball((px+k*o*math.cos(a),py,pz+k*o*math.sin(a)),.58*s,M(OC,.2,0,.35)) for k in(-1,1)]
        else: ball((px,py,pz),.58*s,M(OC,.2,0,.35)); [ball((px+.70*s*math.cos(a+k*.91),py-.1,pz+.70*s*math.sin(a+k*.91)),.38*s,M('#f4f6f8',.3,0,.3)) for k in(-1,1)]
def r5_lid(x,z,w,h,k=1):                                   # 꼭 닫은 투명 뚜껑
    gl=M((.75,.95,1),.1,0,.9); q=[(x-w,-1.0,z),(x-w,-1.0,z+h-.55)]+[(x-w+.55-.55*math.cos(a),-1.0,z+h-.55+.55*math.sin(a)) for a in np.linspace(0,1.57,7)]+[(x+w-.55+.55*math.sin(a),-1.0,z+h-.55+.55*math.cos(a)) for a in np.linspace(0,1.57,7)]+[(x+w,-1.0,z)]
    curve(q,.055,gl,True); ball((x,-1.0,z+h+.2),.20,gl)
    def f(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(.55,.9,1,1); e.inputs[1].default_value=.055; a=A('ShaderNodeAddShader'); L(A('ShaderNodeBsdfTransparent').outputs[0],a.inputs[0]); L(e.outputs[0],a.inputs[1]); return a.outputs[0]
    quad([(x-w,-.95,z),(x+w,-.95,z),(x+w,-.95,z+h),(x-w,-.95,z+h)],emi('r5g',f))
def r5_num(p,a,b): return '%.1f g'%lerp(a,b,min(1,max(0,p)))
def react5(t):
    zf=-3.55; TM_=CR5('저울 숫자가'); TK=CR5('종이는 타면')
    if t<s0(1)-.15:                                       # 강철 솜이 타며 저울 숫자가 커진다
        zf=-2.75; r5_lab(t,zf); p=min(1,max(0,(t-.85)/1.75)); zt=zf+1.14; r5_wool(0,0,zt,p,1.35); r5_scale(0,zf,r5_num(p,10,12),5.6)
        if 0<p<1:
            for i,(x,w) in enumerate(((-.7,.55),(.1,.75),(.8,.5))): flame(x,.1,zt+.5,w,1.25+.3*math.sin(t*9+i*2),t,i)
            L_=bpy.data.lights.new('fl','POINT'); L_.energy=170; L_.color=(1,.45,.12); ob('fl',L_,(0,-1.2,zt+1.6))
        tgt=(-3.55,-1.6,zf+.42); q=opening(t,(-2.35,-6,2.72),.0128,tgt,.84,.40)
        if q: jball(q[0],q[1],q[2],0)
        else: f=t-.84; jball((tgt[0],tgt[1],tgt[2]+.35*abs(math.sin(f*5))*math.exp(-f*2.2)),.40,0,0); puff((tgt[0],tgt[1]-.4,tgt[2]),.5,f/.5)
        k4_tags(t,(('강철 솜',.55,TM_+.3,0,zt+2.9,'#ffffff',100),('↑',TM_+.35,99,2.55,zf+2.35,R5Y,170),('늘었다!',TM_+.45,99,0,zt+3.0,R5Y,140)))
        cam((-.25+.5*sm(t/3),-17.0,1.2),(0,0,0),56)
    elif t<s0(2)-.2:                                      # 나란히 : 강철 솜과 종이
        u=t-s0(1)+.15; r5_lab(t,zf); p=min(1,max(0,(t-TK-.1)/1.25)); zt=zf+1.14; r5_wool(-2.65,0,zt,p,1.0); r5_paper(2.65,0,zt,p); r5_scale(-2.65,zf,r5_num(p,10,12)); r5_scale(2.65,zf,r5_num(p,10,1),c='#7fd0ff')
        if 0<p<1:
            for i,(x,h) in enumerate(((-3.0,1.1),(-2.3,1.2),(2.2,3.3*(1-p*.7)),(3.05,3.0*(1-p*.7)))): flame(x,-.1,zt+.35,.55,h*(1+.1*math.sin(t*9+i)),t,i)
        k4_tags(t,(('강철 솜',s0(1)-.1,99,-2.65,zt+2.55,'#ffffff',92),('종이',s0(1)-.1,99,2.65,zt+2.75,'#ffffff',92),('↑',TK+.5,99,-2.65,zt+3.75,R5Y,150),('↓',TK+.5,99,2.65,zt+3.9,'#7fd0ff',150)))
        jball((0,-1.7,zf+.36),.36,0,0); cam((-.2+.4*sm(u/3),-17.0,1.2),(0,0,0),56)
    elif t<s0(3)-.25:                                     # 철에 달라붙는 산소
        u=t-s0(2)+.2; TO=CR5('공기 속 *산소*'); TW=CR5('*붙은 산소*')
        def f(A,L): r=ramp(A,L,zfac(A,L,-10,14),((0,(.05,.10,.16)),(1,(.10,.34,.44)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.7; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
        nolink((.16,.19,.22)); quad([(-30,12,-30),(30,12,-30),(30,12,30),(-30,12,30)],emi('r5k',f)); area((-5,-9,8),5,560,(1,.95,.88),(0,0,0)); area((6,-7,-2),5,240,(.6,.85,1),(0,0,0)); fe=M('#a7b0bb',.3,.45)
        for j in range(4):
            for i in range(9): ball((-5.2+1.3*i+.65*(j%2),.35*(j%2),-1.55-.98*j),.66,fe)
        n=6; don=0; rg=random.Random(3); S_=[-4.55,-3.25,-1.95,-.65,.65,1.95,3.25,4.55]
        pair=((3,4),(1,2),(5,6),(0,7)); P_J=None
        for k,(a,b) in enumerate(pair):
            T0=TO+.05+.42*k; v=ease(t,T0,T0+.75); w=ease(t,T0+.45,T0+.95); cx=(S_[a]+S_[b])/2 if k<3 else (-2.6 if 0 else 0); cz=2.5+.35*math.sin(t*1.5+k*2)+(.3 if k%2 else 0); hx=cx+.35*math.sin(t*1.1+k*1.7) if k else 0
            if k==3: cz+=.85
            an=.35*math.sin(t+k)
            for s_,g in((-1,a),(1,b)):
                st=(hx+s_*.50*math.cos(an),-.3,cz+s_*.50*math.sin(an)); en=(S_[g],0,-.52); mid=lerp(st[2],en[2],v**1.6); q=(lerp(st[0],en[0],v),lerp(st[1],en[1],v),mid+.25*math.sin(math.pi*v)); don+=v>=1
                j=(k==0 and s_==1); r6_atom(q,'O',1.0,1 if j else 0,.25)
        nm=10+2*ease(t,TO+.5,TW+.9); k4_tags(t,(('산소',s0(2)+.35,TO+.1,-3.6,3.7,R5O,110),('철',s0(2)+.2,99,-4.25,-2.55,'#ffffff',112),('산소가 철에 착!',TO+1.0,TW-.05,0,4.45,R5O,124),('붙은 산소만큼 무거워졌다!',TW+.1,99,0,3.6,R5Y,104)))
        if t>TW+.15: tag('%.1f g ↑'%(10+2*ease(t,TW+.2,TW+1.1)),(0,-2.6,1.7),140,'#7dffb0',ease(t,TW+.15,TW+.35))
        cam((-.3+.6*sm(u/5.5),-17.0,.9),(0,0,0),56)
    elif t<s0(4)-.25:                                     # 종이 : 기체가 날아간다
        u=t-s0(3)+.25; r5_lab(t,zf); TG=CR5('*이산화 탄소*'); TF=CR5('공기 속으로'); TL=CR5('그래서 *가벼'); zt=zf+1.14; p=min(1,max(0,(t-s0(3)-.1)/(TL-.5-s0(3)))); r5_paper(0,0,zt,p,1.25); r5_scale(0,zf,r5_num(p,10,1),5.6,'#7fd0ff')
        if 0<p<1:
            for i,x in enumerate((-.8,.1,.9)): flame(x,-.5,zt+.3,.80,(4.0*(1-p*.7))*(1+.1*math.sin(t*9+i*2)),t,i)
        r5_gas(0,-.4,zt+1.3,t,TG-.2,.26,13,7.6,1.25); jball((-3.7,-1.6,zf+.40),.40,0,0)
        k4_tags(t,(('이산화 탄소',TG+.05,TL-.05,-2.55,4.45,'#ffffff',96),('수증기',TG+.95,TL-.05,2.75,4.45,'#bfe8ff',96),('가벼워졌다!',TL+.1,99,0,2.2,'#7fd0ff',140)))
        cam((-.25+.5*sm(u/5),-17.0,1.2),(0,0,0),56)
    elif t<s0(6)-.3:                                      # 뚜껑 닫고 태우기 → 질량 보존 법칙
        u=t-s0(4)+.25; r5_lab(t,zf); TC=CR5('아무것도'); TS=CR5('둘 다'); TL=CR5('이게 바로'); zt=zf+1.14; p=min(1,max(0,(t-s0(4)-1.15)/(TS+.3-s0(4)-1.15))); k_=sm((t-s0(4)-.25)/.5); law=ease(t,s0(5)-.1,s0(5)+.25)
        r5_wool(-2.65,0,zt,p,.95); r5_paper(2.65,0,zt,p,.95)
        for x in(-2.65,2.65): r5_lid(x,zt+(1-k_)*3.2,1.95,3.35); r5_scale(x,zf,'200.0 g')
        if 0<p<1:
            for i,(x,h) in enumerate(((-3.0,1.0),(-2.3,1.05),(2.25,1.9*(1-p*.7)),(3.0,1.8*(1-p*.7)))): flame(x,-.1,zt+.3,.48,h*(1+.1*math.sin(t*9+i)),t,i)
        g0=s0(4)+1.4; r5_gas(2.65,-.3,zt+.8,t,g0,.28,6,9,.72,(1.25,zt+.9,zt+2.75))
        nO=6                                              # 강철 솜 쪽 : 안에 있던 산소가 철에 붙는다
        for i in range(nO):
            rg=random.Random(70+i); tri=lambda w:abs((w%2)-1)*2-1; a=t*.5+i; x=-2.65+1.3*tri(t*.33+rg.random()*2); z=zt+1.75+.75*tri(t*.27+rg.random()*2); v=ease(p,.08+.13*i,.22+.13*i); en=(-2.65+(-1.0+.4*i),-1.05,zt+.75+.25*(i%2)); q=(lerp(x,en[0],v),-.95,lerp(z,en[2],v)); s_=.42*k_
            if s_>.05:
                for d in(-1,1): w=(q[0]+d*.5*s_*math.cos(a),q[1],q[2]+d*.5*s_*math.sin(a)); r6_atom(w,'O',s_*.95,1 if (i==2 and d==1) else 0,.2)
        k4_tags(t,(('뚜껑을 꼭!',s0(4)+.5,TC-.05,0,3.2,'#ffffff',120),('드나들지 못한다',TC+.1,TS-.05,0,3.2,'#ffffff',120),('둘 다 그대로!',TS+.1,s0(5)-.05,0,3.2,'#7dffb0',140),('반응 전 질량 = 반응 후 질량',s0(5)+.15,TL-.05,0,3.2,'#ffffff',100),('질량 보존 법칙',TL+.1,99,0,3.4,R5Y,156)))
        cam((-.25+.5*sm(u/10),-17.0,1.2),(0,0,0),56)
    else:                                                 # 예고
        u=t-s0(6)+.3; TQ=CR5('질량은 왜')
        def f(A,L): r=ramp(A,L,zfac(A,L,-10,14),((0,(.05,.10,.16)),(1,(.10,.34,.44)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.7; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
        nolink((.16,.19,.22)); quad([(-30,12,-30),(30,12,-30),(30,12,30),(-30,12,30)],emi('r5k',f)); area((-5,-9,8),5,560,(1,.95,.88),(0,0,0)); area((6,-7,-2),5,240,(.6,.85,1),(0,0,0))
        v=ease(t,s0(6)+.55,s0(6)+1.25); C0=(0,0,1.1); w=.06*math.sin(t*3); r6_atom((lerp(-3.3,C0[0],v),0,lerp(1.1,C0[2],v)+w),'C',1.5,0,.1)
        for d in(-1,1): r6_atom((lerp(2.6+d*.72,C0[0]+d*1.42,v),-.05,1.1+.35*math.sin(math.pi*v)*d+w),'O',1.5,1 if d==-1 else 0,.2)
        k4_tags(t,(('반응 전',s0(6)+.2,s0(6)+.75,0,3.5,'#ffffff',110),('반응 후',s0(6)+1.1,99,0,3.5,'#ffffff',110),('?',TQ+.1,99,0,-1.5,R5Y,240)))
        cam((-.25+.5*sm(u/3),-17.0,.9),(0,0,0),56)
SC['react5']=dict(f=react5)
