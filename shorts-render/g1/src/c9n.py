# ================= 지권 9 흔들리는 땅의 지도 : 오래된 지도 방의 지구본 (실제 기록). PARKTICLE 은 판 경계의 진원 =================
# 자료 : 지진 USGS(2007~2016년, 규모 5.5 이상), 화산 스미스소니언 GVP, 판 경계 P. Bird(2003), 해안선 Natural Earth
C9Y='#ffd60a'; C9R='#ff5a36'
def CC9(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
_c9=None
def c9_geo():
    global _c9
    if _c9 is None: g=json.load(open(ROOT+'crust9/geo.json')); _c9=dict(q=np.array(g['q']),v=np.array(g['v']),b=[np.array(x) for x in g['b']])
    return _c9
def c9_pos(ll,c,R,lon,lat,k=1.0):                          # 경도·위도 → 화면 속 자리. (lon,lat) 이 앞을 본다
    ll=np.atleast_2d(np.asarray(ll,float)); a=np.radians(ll[:,0]-lon); b=np.radians(ll[:,1]); x=np.cos(b)*np.sin(a); y=-np.cos(b)*np.cos(a); z=np.sin(b); f=math.radians(lat); return np.c_[x,y*math.cos(f)-z*math.sin(f)*1.0,y*math.sin(f)+z*math.cos(f)]*R*k+np.array(c)
def c9_mat():
    k=('c9earth',)
    if k in _m: return _m[k]
    m,n,b,A,L=nodes('c9earth'); i=A('ShaderNodeTexImage'); i.image=bpy.data.images.load(ROOT+'crust9/earth.jpg',check_existing=True); i.interpolation='Cubic'; L(i.outputs[0],b.inputs['Base Color']); L(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.42; b.inputs['Roughness'].default_value=.95; _m[k]=m; return m
def c9_globe(c,R,lon,lat,rng=180):                         # 지구본 (실제 해안선)
    nx,ny=(145,73) if rng>=180 else (97,97); lo=np.linspace(lon-min(rng,105),lon+min(rng,105),nx); la=np.linspace(max(-90,lat-rng),min(90,lat+rng),ny); X,Y=np.meshgrid(lo,la); V=c9_pos(np.c_[X.ravel(),Y.ravel()],c,R,lon,lat); i=np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1].ravel(); F=np.c_[i,i+1,i+nx+1,i+nx]
    me=bpy.data.meshes.new('gb'); me.from_pydata(V.tolist(),[],F.tolist()); me.shade_smooth(); u=me.uv_layers.new(); idx=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',idx); uv=np.c_[(X.ravel()+180)/360,(Y.ravel()+90)/180][idx]; u.data.foreach_set('uv',uv.astype(np.float32).ravel()); return ob('gb',me,m=c9_mat())
def c9_dots(ll,r,c,R,lon,lat,m,tri=0):
    if len(ll)==0: return
    P=c9_pos(ll,c,R,lon,lat,1.008); ok=P[:,1]<c[1]-R*.16; r=np.broadcast_to(r,(len(P),))[ok]; P=P[ok]
    if not tri: w5_pts(P,r,m,'q'); return
    if len(P)==0: return
    V=(P[:,None,:]+np.array([(-1,-.3,-.75),(1,-.3,-.75),(0,-.3,1.1)])[None]*r[:,None,None]).reshape(-1,3); me=bpy.data.meshes.new('vt'); me.from_pydata(V.tolist(),[],np.arange(len(V)).reshape(-1,3).tolist()); ob('vt',me,m=m).visible_shadow=False
def c9_lines(c,R,lon,lat,r,m,k=1.0):                       # 판의 경계. k : 왼쪽부터 드러난다
    for b in c9_geo()['b']:
        x=b[:,0].copy(); x=np.rad2deg(np.unwrap(np.deg2rad(x))); P=[]
        for i in range(len(x)-1): n=max(1,int(math.hypot(x[i+1]-x[i],b[i+1,1]-b[i,1])/3)); P+=[(lerp(x[i],x[i+1],j/n),lerp(b[i,1],b[i+1,1],j/n)) for j in range(n)]
        P=c9_pos(P+[(x[-1],b[-1,1])],c,R,lon,lat,1.006); run=[]
        for p in P:
            if p[1]<c[1]-R*.05 and p[0]<c[0]-R+2*R*k: run.append(tuple(p))
            else:
                if len(run)>1: curve(run,r,m)
                run=[]
        if len(run)>1: curve(run,r,m)
def c9_shelf(t,dim=1.0):                                   # 오래된 지도 방 : 책장, 등불
    nolink((.045,.028,.018)); wd_=T_('c9w','#3a2115','#6a4128',1.4,.35,.6,0,.10,8,None,(1,1,.12)); quad([(-30,8,-34),(30,8,-34),(30,8,16),(-30,8,16)],M('#2a1710',.9)); rg=random.Random(4); cs=('#7a2f2a','#2f5a52','#8a6a34','#33476b','#5a3550','#9a7a4a','#40603a')
    for z in(-15.1,-11.8,-8.5,-5.2,-1.9,1.4,4.7,8.0,11.3): box((22,1.6,.22),(0,7,z),wd_,.03)
    for x in(-10.2,-3.4,3.4,10.2): box((.28,1.7,34),(x,6.9,-3),wd_,.03)
    for z in(-15.0,-11.7,-8.4,-5.1,-1.8,1.5,4.8,8.1):
        x=-10
        while x<10:
            w=rg.uniform(.22,.52); h=rg.uniform(1.9,2.8)
            if rg.random()<.90 and min(abs(x-a) for a in(-10.2,-3.4,3.4,10.2))>.5: box((w*.92,1.1,h),(x,6.9,z+h/2+.1),M(cs[rg.randrange(7)],.7),.03)
            x+=w
    area((-6,-9,8),5,480*dim,(1,.90,.76),(0,0,0)); area((7,-6,5),4,260*dim,(1,.70,.42),(0,0,0)); area((0,4,9),5,240*dim,(1,.72,.42),(0,7,0))
def c9_stand(c,R,zf):                                      # 놋쇠 받침
    br=M('#c08a3a',.28,.9); wd_=T_('c9t','#4a2a18','#7c4d2c',1.3,.3,.55,0,.08,8,None,(.2,1,1)); th=np.linspace(0,2*math.pi,97)[:-1]; curve([(c[0]+(R+.30)*math.cos(a),c[1]+.1,c[2]+(R+.30)*math.sin(a)) for a in th],.085,br,True)
    z0=c[2]-R-.35; 
    if zf<z0: ob('st',lathe([(.001,0),(1.35,0),(1.38,.10),(.9,.20),(.30,.36),(.20,max(.5,z0-zf)),(.001,max(.5,z0-zf))],br,64),(c[0],c[1]+.1,zf))
    box((44,8,.5),(0,2.0,zf-.25),wd_,.08); box((44,.3,14),(0,-2.05,zf-7.4),T_('c9u','#2e1a10','#4c2e1c',1,.5,.7,0,.1,6,None,(1.6,1,.25)),.05)
def c9_ring(p,r,u,c='#ffb080'):                            # 퍼져 나가는 흔들림
    if 0<u<1: curve([(p[0]+r*(.2+.8*u)*math.cos(a),p[1]-.25,p[2]+r*(.2+.8*u)*math.sin(a)) for a in np.linspace(0,6.2832,49)[:-1]],.045*(1-u)+.004,M(c,.5,0,1.6),True)
def c9_qk(f,c,R,lon,lat,r,t,t0,t1):                        # 일어난 순서대로 f 만큼. 방금 찍힌 것은 크게
    q=c9_geo()['q']; n=int(len(q)*max(0,min(1,f))); m=M((1,.13,.035),.5,0,1.5)
    if n<=0: return n
    a=np.arange(n)/len(q); T=t0+(t1-t0)*a; s=1+1.6*np.clip(1-(t-T)/.16,0,1); hot=(t-T)<.16; c9_dots(q[:n][~hot],r,c,R,lon,lat,m); c9_dots(q[:n][hot],(r*s)[hot],c,R,lon,lat,M((1,.62,.20),.5,0,3)); return n
def crust9(t):
    if t<s0(2)-.2:                                        # 지구본에 지진을 콕콕
        T1=.84; zf=-3.55; c=(0,0,.95); R=3.55; lon=lerp(148,182,sm(t/5.6)); lat=14; c9_shelf(t); c9_stand(c,R,zf); c9_globe(c,R,lon,lat); TB=CC9('*띠*가'); n=c9_qk((t-.95)/(TB+.15-.95),c,R,lon,lat,.034,t,.95,TB+.15); tp=c9_pos((143,38),c,R,lon,lat,1.06)[0]; q=opening(t,(-2.35,-6,2.72),.0128,(tp[0],tp[1]-.1,tp[2]),T1,.28)
        if q: jball(q[0],q[1],q[2],0)
        else:
            f=t-T1; jball((tp[0]+.03*math.sin(t*50)*math.exp(-(f%1.1)*4),tp[1]-.1,tp[2]),.28,0,0)
            for i in range(2): c9_ring(tp,1.15,((f-i*.28)%1.1)/.8 if f>i*.28 else -1)
        puff((tp[0],tp[1]-.5,tp[2]),.5,(t-T1)/.5)
        if t>.95: tag('{:,}번'.format(n),(3.3,-2.8,zf+1.05),100,'#ff9a78',ease(t,.95,1.2)); tag('규모 5.5 이상',(-3.55,-2.8,zf+1.05),62,'#ffffff',ease(t,.95,1.2))
        for nm,T,T_e,c_,s_ in(('띠 모양!',TB+.2,s0(1)-.02,C9Y,140),('왜 거기만?',s0(1)+.35,99,'#ffffff',140)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(.75,-3.8,.95),s_,c_,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.3+.6*sm(t/5.8),-17.0,1.5),(0,0,.1),56)
    elif t<s0(4)-.2:                                      # 화산 겹치기 → 판의 경계 드러내기
        c9_shelf(t,.55); zf=-3.9; c=(0,0,.72); R=4.0; TO=CC9('지진이 자주'); TB=CC9('이 띠를'); TL=CC9('지구의 겉은'); TP=CC9('이 조각이'); TM_=CC9('1년에'); lon=lerp(172,186,sm((t-s0(2))/5.5))+lerp(0,-36,ease(t,TL-.4,TL+1.2)); lat=6; c9_stand(c,R,-3.9) if False else curve([(c[0]+(R+.28)*math.cos(a),c[1]+.1,c[2]+(R+.28)*math.sin(a)) for a in np.linspace(0,6.2832,97)[:-1]],.085,M('#c08a3a',.28,.9),True); c9_globe(c,R,lon,lat); g=c9_geo(); fd=ease(t,TP-.1,TP+.4); c9_dots(g['q'],.032*(1-.35*fd),c,R,lon,lat,M((1,.13,.035),.5,0,1.5))
        nv=int(len(g['v'])*ease(t,s0(2)+.15,TO-.1)); o=np.random.default_rng(1).permutation(len(g['v'])); c9_dots(g['v'][o[:nv]],.085*(1-.45*fd),c,R,lon,lat,M((1,.74,.06),.5,0,1.7),1); kl=ease(t,TL+.15,TL+1.5)
        if kl>.01: c9_lines(c,R,lon,lat,.055,M((.30,.85,1),.4,0,1.8),kl)
        jp=c9_pos((143,38),c,R,lon,lat,1.06)[0]; jball(tuple(jp+np.array([0,-.15,0])),.26,0,0); c9_ring(jp,1.0,((t-s0(2))%1.3)/.8)
        PL=(((171,6),(-1,.45)),((131,-27),(.35,1)),((112,44),(1,-.25)))
        for i,(ll,d) in enumerate(PL):
            p=c9_pos(ll,c,R,lon,lat,1.03)[0]; k_=pop(t,TP+.1+.14*i)
            if k_: tag('판',(p[0],-4.6,p[2]*.98+.02),112 if i==0 else 88,'#ffffff',min(1,k_),max(.05,k_))
            v=ease(t,TM_+.05+.1*i,TM_+.6+.1*i)
            if v>.03: n=math.hypot(*d); h=.75+.10*math.sin(t*3); a0=np.array([p[0]+d[0]/n*.50,-4.9,p[2]+d[1]/n*.62]); a1=a0+np.array([d[0]/n,0,d[1]/n])*h*v*(1.3 if i==0 else .9); arrow(tuple(a0),tuple(a1),M('#7fe3ff',.4,0,1.3),.075)
        if s0(2)+.3<t<TL-.25: quad([(2.25,-2.6,4.92),(2.8,-2.6,4.92),(2.525,-2.6,5.42),(2.52,-2.6,5.42)],M((1,.74,.06),.5,0,1.7))
        for nm,T,T_e,x,z,c_,s_ in(('● 지진',s0(2)-.1,TL-.3,-3.3,5.25,'#ff8a6a',88),('화산',s0(2)+.3,TL-.3,3.75,5.25,C9Y,88),('거의 겹친다!',TO+.75,TB-.05,0,-2.55,'#ffffff',120),('지진대 · 화산대',TB+.25,TL-.3,0,-2.55,C9Y,120),('판의 경계',TL+1.1,TM_-.05,0,-2.75,'#8fe6ff',112),('1년에 몇 cm',TM_+.15,99,0,-2.75,C9Y,120)):
            k_=pop(t,T)
            if k_ and t<T_e: tag(nm,(x,-2.8,z),s_,c_,min(1,k_)*(1-ease(t,T_e-.12,T_e)),max(.05,k_))
        cam((-.2+.4*sm((t-s0(2))/12),-17.0,.9),(0,0,.1),56)
    elif t<s0(5)-.25:                                     # 두 판이 만나는 경계를 잘라 본 모습
        u=t-s0(4)+.2; TE=CC9('*지진*과'); TS=CC9('그래서 판과')
        nolink((.20,.28,.38))
        def f(A,L): r=ramp(A,L,zfac(A,L,-2,15),((0,(1.0,.62,.34)),(.30,(.72,.42,.42)),(.65,(.20,.22,.46)),(1,(.05,.08,.26)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.85; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
        quad([(-40,24,-20),(40,24,-20),(40,24,40),(-40,24,40)],emi('c9k',f)); sh=.05*math.sin(t*55)*max(0,1-((t-TE)%1.15)/.7)*(t>TE); mv=.10*u
        mn=T_('c9m','#7a2c12','#b04a1c',.9,.8,.95,0,.3,6); slab([(-12,-34),(12,-34),(12,-.6),(-12,-.6)],3.2,.4,mn,.02); oc=T_('c9o','#2f3a46','#55636f',1.6,.7,.9,0,.45,8,None,(1,1,3)); ct=T_('c9c','#6e5138','#a5805a',1.5,.75,.95,0,.45,8,None,(.6,1,3))
        top=[(-9+18*i/40,0) for i in range(41)]; ZO=lambda x:.35 if x<-1.2 else .35-.62*(x+1.2)-.05*(x+1.2)**2; th=1.65
        xs=np.linspace(-9,4.6,60); A_=[(x,ZO(x)+0) for x in xs]; B_=[]
        for x in xs[::-1]: d=-.62-.10*(x+1.2) if x>-1.2 else 0; n=math.hypot(1,d); B_.append((x+th*d/n*-1*-1,ZO(x)-th/n))
        slab([(x+sh*.3,z) for x,z in A_+B_],1.0,3.2,oc,.05)
        gz=lambda x:.95+.35*sm((x+.6)/2.2)+1.9*math.exp(-((x-2.5)/.72)**2)*(1-.14*math.exp(-((x-2.5)/.22)**2)); xl=np.linspace(-.95,9,90); slab([(x+sh,gz(x)) for x in xl]+[(9,-1.5),(3.6,-1.55)]+[(x+sh,ZO(x)+.10) for x in np.linspace(2.6,-.95,14)],1.0,3.4,ct,.05); curve([(x+sh,-.80,gz(x)+.05) for x in xl if x<1.35 or x>3.65],.10,M('#6f9a45',.8))
        sea=clear((.45,.78,.95),.3,.55,(.10,.42,.72)); box((9.0,3.0,.95),(-5.0,1.0,.90),sea,.01)
        # 마그마 길과 화산 활동
        lv=M((1,.24,.02),.4,0,2.6); curve([(2.5+sh+.10*math.sin(z*3),-.95,z) for z in np.linspace(-1.35,3.02,22)],.12,lv); ball((2.5+sh,-.85,-1.35),.46,lv,(1.5,.4,.75)); k=ease(t,TE+.35,TE+.9); rg=random.Random(5)
        if k>.02:
            plight((2.5,-1.5,3.7),120*k,(1,.45,.12))
            for i in range(26): v=((t-TE)*.55+i/26)%1; a=rg.uniform(-1,1); ball((2.5+a*1.3*v,-.6+rg.uniform(-.4,.4),3.05+2.9*v*k*(1-.35*abs(a))-1.2*v*v),.085*(1-.5*v),lv)
            for i in range(11): v=((t*.22)+i/11)%1; ball((2.5+.55*v+rg.uniform(-.35,.35)*(.4+v),.9,3.2+2.0*v*k),(.24+.55*v)*k,M('#6a5a58',.95))
        for sx,vv in((-1,1),(1,1)):
            k_=ease(t,TS+.35,TS+.85)
            if k_>.03: (arrow((-3.5+mv,-1.4,-.50),(-3.5+mv+2.0*k_,-1.4,-.50),M('#7fe3ff',.4,0,1.2),.13) if sx<0 else arrow((4.95-mv*.4,-1.4,.42),(4.95-mv*.4-1.35*k_,-1.4,.42),M('#ffd9a0',.4,0,1.1),.13))
        p=(.55,-1.5,ZO(.55)-.02); g_=1+.12*math.sin(t*9); jball((p[0]+sh,p[1],p[2]),.36*g_,0,0); plight((p[0],-2.6,p[2]),30,(1,.4,.1))
        if t>TE-.1:
            for i in range(3): c9_ring((p[0],p[1]+.1,p[2]),2.5,(((t-TE)/1.15+i/3)%1))
        for x,z_ in((4.6,0),(5.35,0)): box((.5,.5,.45),(x+sh,-.2,gz(x)+.28),M('#f2e6d2',.7),.02); o=box((.62,.62,.10),(x+sh,-.2,gz(x)+.56),M('#b8452e',.6),.02)
        for nm,T,x,z,c_,s_ in(('판',s0(4)+.1,-4.2,-.45,'#ffffff',120),('판',s0(4)+.2,4.2,-.75,'#ffffff',120),('경계',CC9('그래서 판과')+1.15,-.55,2.35,'#8fe6ff',124),('지진',TE+.05,.5,-2.35,'#ff8a6a',124),('화산 활동',TE+.55,2.0,5.0,C9Y,124)):
            k_=pop(t,T)
            if k_: tag(nm,(x,-2.6,z),s_,c_,min(1,k_),max(.05,k_))
        cam((-.25+.5*sm(u/4.5),-17.0,1.6),(0,0,.1),56)
    elif t<s0(6)-.3:                                      # 같은 크기의 동그라미로 일본과 우리나라 비교
        u=t-s0(5)+.25; nolink((.05,.09,.16)); TK=CC9('*우리나라*'); TR=CC9('훨씬'); c=(0,21.0,.7); R=22.0; lon=lerp(133.9,133.1,sm(u/6)); lat=36.0; area((-6,-12,9),7,900,(1,.96,.90),(0,0,1)); area((7,-9,3),6,420,(.7,.82,1),(0,0,0)); c9_globe(c,R,lon,lat,48)
        g=c9_geo(); c9_dots(g['q'],.050,c,R,lon,lat,M((1,.13,.035),.5,0,1.5)); c9_lines(c,R,lon,lat,.065,M((.30,.85,1),.4,0,1.8),ease(t,s0(5)+.1,s0(5)+1.1))
        def rim(ll,col,k):                                # 둘레 300 km
            if k<.03: return
            d=300/6371; la,lo=math.radians(ll[1]),math.radians(ll[0]); P=[]
            for a in np.linspace(0,2*math.pi,73)[:-1]: b=math.asin(math.sin(la)*math.cos(d*k)+math.cos(la)*math.sin(d*k)*math.cos(a)); P.append((math.degrees(lo+math.atan2(math.sin(a)*math.sin(d*k)*math.cos(la),math.cos(d*k)-math.sin(la)*math.sin(b))),math.degrees(b)))
            curve([tuple(p) for p in c9_pos(P,c,R,lon,lat,1.014)],.075,M(col,.4,0,1.5),True)
        J=(139,36.5); K=(127.8,36.3); rim(J,'#ffffff',ease(t,s0(5)+.5,s0(5)+.9)); rim(K,'#ffffff',ease(t,TK-.05,TK+.35)); j_=c9_pos((143,38),c,R,lon,lat,1.0)[0]; f_=t-s0(5); pj=(j_[0],j_[1]-.45,j_[2]+.05); jball(pj,.30,0,0); c9_ring(pj,1.2,(f_%1.2)/.8)
        pj_=c9_pos(J,c,R,lon,lat)[0]; pk=c9_pos(K,c,R,lon,lat)[0]; nj=int(171*ease(t,s0(5)+.8,s0(5)+1.9))
        for nm,T,x,z,c_,s_ in(('일본',s0(5)+.55,pj_[0]+.25,pj_[2]+1.6,'#ffffff',100),('우리나라',TK,pk[0]-.05,pk[2]+1.6,'#ffffff',100),('%d번'%nj,s0(5)+.8,pj_[0]+.2,pj_[2]-1.75,'#ff8a6a',132),('0번',TR+.05,pk[0],pk[2]-1.75,'#8fe6ff',132),('둘레 300 km, 2007~2016년',s0(5)+.3,0,5.1,'#ffffff',78),('규모 5.5 이상인 지진',s0(5)+.3,0,4.45,'#ffb59c',72)):
            k_=pop(t,T)
            if k_: tag(nm,(x,-2.6,z),s_,c_,min(1,k_),max(.05,k_) if '번' not in nm or nj in(0,171) else 1)
        cam((0,-17.0,1.0),(0,0,.1),56)
    else:                                                 # 예고 : 바위에 남은 이야기
        u=t-s0(6)+.3; nolink((.30,.44,.60)); zf=-3.0
        def f(A,L): r=ramp(A,L,zfac(A,L,-4,16),((0,(.72,.88,.98)),(.5,(.34,.62,.94)),(1,(.10,.34,.78)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.85; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
        quad([(-40,24,-20),(40,24,-20),(40,24,40),(-40,24,40)],emi('c9d',f)); area((-6,-9,8),5,560,(1,.95,.86),(0,0,1)); area((7,-7,4),5,240,(.72,.84,1),(0,0,0)); TQ=CC9('*어떤'); LY=((-3.3,-1.75,'#8c6a4a','#b08a62'),(-1.75,-.55,'#5c5a58','#7d7a76'),(-.55,1.15,'#c9a878','#e4c898'),(1.15,2.2,'#7a4632','#a2654a'),(2.2,3.9,'#b7a58c','#d8c8ae')); w=lambda x,i:.22*math.sin(x*.55+i*.5)+.07*math.sin(x*1.9+i*2)
        for i,(a,b,c1,c2) in enumerate(LY): X=np.linspace(-7.5,7.5,50); slab([(x,a+w(x,i)*(i>0)) for x in X]+[(x,b+w(x,i+1)) for x in X[::-1]],1.6-.12*(i%2),2.2,T_('c9l%d'%i,c1,c2,1.8,.8,.95,0,.5,9,None,(.5,1,2.5)),.05)
        box((44,5,16),(0,-1.5,zf-8.3),T_('c9gr','#4c6b2c','#7c9a48',2.2,.85,.95,0,.4,8),.05); am=M('#6e5236',.55); sp=[]
        for i in range(90): a=i*.21; r=.07*math.exp(.128*a); sp.append((-1.9+r*math.cos(a),.36,.35+r*math.sin(a)))
        for i in range(8,90,2): ball(sp[i],.045+.15*math.hypot(sp[i][0]+1.9,sp[i][2]-.35),am)
        fn=M('#3b2c20',.7); cx,cz=2.5,-1.15; curve([(cx-1.4+.28*i,.28,cz+.10*math.sin(i*.5)) for i in range(11)],.05,fn)
        for i in range(10):
            for sg in(-1,1): x=cx-1.35+.28*i; h=.48*(1-.07*i); curve([(x,.28,cz+.10*math.sin(i*.5)),(x+.24,.26,cz+sg*h)],.055,fn)
        jball((3.6,-2.2,zf+.10),.40,0,0); k_=pop(t,TQ+.15)
        if k_: tag('?',(0,-2.6,3.1),230,C9Y,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/3),-17.0,1.2),(0,0,.1),56)
SC['crust9']=dict(f=crust9)
