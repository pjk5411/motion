def e6s(t):                                        # 전기 6 첫 장면 : 공이 화살표에서 나와 장식 줄 전구를 톡 쳐서 뺀다
    pull=t-.85
    # pull<0 전부 켜짐 / 0~ 전구 빠짐 → 줄만 꺼짐
    X=lambda x:(x-560)/100; Z=lambda y:(400-y)/100
    TH=4.12; TJ=3.62; off=pull>0; g=0 if off else 1
    floor(-4.3,-9,9,-13,3.2,glow=2.2)
    box((40,.3,30),(0,3.2,6),mat('wall',(.03,.045,.09),.8),.02)
    # 간판
    box((7.5,.35,3.35),(0,.5,Z(241)),mat('sg',(.04,.09,.16),.35,.3),.16)
    fr=[(-3.72,.28,Z(241)-1.64),(3.72,.28,Z(241)-1.64),(3.72,.28,Z(241)+1.64),(-3.72,.28,Z(241)+1.64)]
    curve(fr,.055,RIM,True)
    for i in range(2):
        for k in range(5):
            if (i,k)!=(1,1) or t<TH: bulb((X(300+k*130),.22,Z(180+i*120)-.36),1,.92,sock=False)
            else:                                     # 간판에서도 하나 빠진다 : 나머지 아홉 개는 그대로 (병렬)
                L0=(X(430),.22,.64); ob('sock',SOCK,(L0[0],.22,.64)).scale=(.92,)*3; f=t-TH; G_=16; zr=-4.02-L0[2]; tf=(1.2+math.sqrt(1.44-2*G_*zr))/G_
                if f<tf: dz=1.2*f-.5*G_*f*f
                else:
                    g_=f-tf; v=G_*tf-1.2; dz=zr
                    for c_ in(.30,.12):
                        v*=c_; d_=2*v/G_
                        if g_<d_: dz=zr+v*g_-.5*G_*g_*g_; break
                        g_-=d_
                r1=f if f<tf else tf+(1-math.exp(-2.2*(f-tf)))/2.2; u=sm(f/tf); bulb(L0,0,.92,sock=False,out=((.75*r1,-3.0*min(f,tf)-.8*max(0,r1-tf),dz),(math.pi/2-.22+(-math.pi/2+.22)*(1-u),1.6*r1,.6*u+.4*r1))); area((L0[0]+.75*r1+1.6,-6.5,-1.5),.8,45*sm(f/.4),(.75,.87,1),(L0[0]+.75*r1,-2.8,L0[2]+dz),.4)
    # 장식 줄
    pts=[(X(60+k*25),-.6,Z(530+math.sin(math.pi*(60+k*25-100)/920)*34)) for k in range(-6,48)]
    curve(pts,.05,DARK if off else DARK)
    for k in range(9):
        x=X(100+k*115); z=Z(560+math.sin(math.pi*k/8)*34)+.32
        out=None
        if k==4 and pull>0:
            p1=sm(pull/.28); f=max(0,pull-.28); zr=-4.0-(z-.35); h0=-.42*p1; H=h0-zr       # H: 바닥까지 높이
            G_=17; tf=math.sqrt(2*H/G_); v=G_*tf
            if f<tf: dz=h0-.5*G_*f*f
            else:
                g_=f-tf; dz=zr
                for k_ in (.36,.15):
                    v*=k_ if k_==.36 else .42; d_=2*v/G_
                    if g_<d_: dz=zr+v*g_-.5*G_*g_*g_; break
                    g_-=d_
            roll=1-math.exp(-1.1*max(0,f-tf*.6)); u=sm(f/(tf+.25))
            px,py=.10*p1+1.15*roll,-.35*p1-.35*u
            out=((px,py,dz),(math.pi+(math.pi/2-.22)*u,2.2*roll,.5*u+.5*roll)); area((x+px+2.2,py-3.6,1.2),.6,60*sm(pull/.5),(.75,.87,1),(x+px,py-.6,z-.35+dz),.35)
        b=bulb((x,-.6,z-.35),(g if k!=4 else (0 if pull>0 else 1)),.86,(math.pi,0,0),out)
    area((-5,-9,6),6,420,(.45,.6,1),(0,0,0)); area((6,-7,-1),5,110,(1,.5,.25),(0,0,-3))
    p0=(.02,-1.75,-.62); q_=opening(t,(-2.72,-6,1.98),.0120,p0,.85,.36); r=.36; zf=-4.3+.02+r
    if q_: p,r_,sp=q_; jball(p,r_,sp,0)
    else:                                             # 튕겨 나와 바닥에 떨어져 구른다
        def ground(t):
            u=t-.85; vx,vy,vz=-1.55,-.75,1.7; g_=15; T_f=(vz+math.sqrt(vz*vz+2*g_*(p0[2]-zf)))/g_
            if u<T_f: p=(p0[0]+vx*u,p0[1]+vy*u,p0[2]+vz*u-.5*g_*u*u)
            else:
                w_=u-T_f; h=0; v_=3.0; z0=w_
                for _ in range(3):
                    d_=2*v_/g_
                    if z0<d_: h=v_*z0-.5*g_*z0*z0; break
                    z0-=d_; v_*=.42
                e_=(1-math.exp(-1.5*w_))/1.5; p=(p0[0]+vx*(T_f+e_),p0[1]+vy*(T_f+e_*.6),zf+h)
            return p
        if t<TJ: p=ground(t)
        else:                                         # 다시 뛰어올라 간판 전구 하나를 톡
            A_=ground(TJ); B_=(X(430)-.12,-.52,1.02); D_=TH-TJ; g_=15
            if t<TH: w_=(t-TJ)/D_; p=tuple(A_[i]+(B_[i]-A_[i])*w_ for i in(0,1))+(A_[2]+(B_[2]-A_[2])*w_+.5*g_*D_*D_*w_*(1-w_),)
            else:
                w_=t-TH; vz=1.6; T2=(vz+math.sqrt(vz*vz+2*g_*(B_[2]-zf)))/g_
                if w_<T2: r1=w_; h=B_[2]+vz*w_-.5*g_*w_*w_
                else:
                    z0=w_-T2; h=zf; v_=3.4; r1=T2+(1-math.exp(-1.5*z0))/1.5
                    for _ in range(3):
                        d_=2*v_/g_
                        if z0<d_: h=zf+v_*z0-.5*g_*z0*z0; break
                        z0-=d_; v_*=.42
                p=(B_[0]-1.35*r1,B_[1]-.75*r1,h)
        jball(p,r,p[0]/r,0); L=bpy.data.lights.new('jl','POINT'); L.energy=30; L.color=(1,.38,.10); L.shadow_soft_size=.3; ob('jl',L,(p[0],p[1]-.9,p[2]+.8))
    puff((.02,-1.0,-.70),.45,(t-.85)/.25); puff((X(430),-.4,1.05),.45,(t-TH)/.25)
    q=sm((t-3.3)/2.6); w=sm(t/3.3); cam((.35*q,-17.6+.9*w+1.5*q,1.6+.5*q),(0,0,-.75+.75*q),56)
SC['elec6']=dict(f=lambda t:e6s(t))
