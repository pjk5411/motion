# ================= 날씨 7 이슬점 : 여름 한옥 마루, 차가운 컵과 미지근한 컵. PARKTICLE 은 공기 속 수증기 → 물방울 =================
Y7Y='#ffd60a'; Y7B='#8fdcff'; Y7O='#ffb38a'
def CY7(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def y7_room(t,zf):                                         # 마루와 여름 마당
    nolink((.34,.42,.40))
    def f(A,L): r=ramp(A,L,zfac(A,L,-4,16),((0,(.72,.90,.80)),(.4,(.42,.78,.90)),(1,(.12,.46,.80)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.9; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,34,-30),(60,34,-30),(60,34,40),(-60,34,40)],emi('y7k',f)); rg=random.Random(5)
    for i in range(46):                                    # 나무
        x=rg.uniform(-15,15); ball((x,rg.uniform(20,26),zf+rg.uniform(.6,4.6)),rg.uniform(1.1,2.1),T_('y7t%d'%(i%3),*(('#2f6b2c','#5b9c3f'),('#3a7a30','#79b34c'),('#27602f','#4c8f45'))[i%3],2,.8,.95,0,.4))
    box((60,16,.3),(0,17,zf-.6),T_('y7g','#4f8a35','#8abb55',1,.8,.95,0,.3),.02)
    for x in(-5.35,5.35): box((.62,.62,16),(x,5.4,zf+7.6),T_('y7p','#6a3c1e','#9a6234',2,.5,.75,0,.2,8,None,(3,3,.3)),.06)
    box((30,.70,.62),(0,5.3,zf+9.4),T_('y7p','#6a3c1e','#9a6234',2,.5,.75,0,.2,8,None,(3,3,.3)),.06)
    W_=[T_('y7w%d'%i,a,b,1.4,.32,.55,0,.10,8,None,(3,.35,3)) for i,(a,b) in enumerate((('#8a5228','#b87a42'),('#94592d','#c28449'),('#7f4a24','#ae7039')))]
    for i in range(17): box((1.16,9.4,.34),(-9.6+1.2*i,1.4,zf-.17),W_[i*5%3],.03); box((1.16,.3,18),(-9.6+1.2*i,-3.2,zf-9.4),T_('y7q%d'%(i%2),*(('#5e3519','#774623'),('#673b1d','#814d28'))[i%2],1.2,.55,.8,0,.1,8,None,(3,3,.25)),.03)
    box((40,.2,30),(0,-2.9,zf-15.4),M('#2a170b',.9),.01)
    area((-6,-8,9),5,600,(1,.94,.82),(0,0,0)); area((7,-7,5),5,280,(.74,.92,1),(0,0,0)); area((2,9,9),5,420,(1,.92,.70),(0,0,0))
def y7_R(v,r): return r*(.80+.20*v)                         # 위로 갈수록 넓은 컵
def y7_dew(x,y,z,r,h,lv,n,g,seed=3,rm=.078,skip=0):         # 컵 겉면 물방울 (g 0~1 로 자란다)
    if g<=0: return
    rg=random.Random(seed); m=M('#8fc9ea',.03,0,.16)
    for i in range(n):
        a=rg.uniform(-1.45,1.45); v=rg.uniform(.05,lv); q=max(0,min(1,(g*1.5-rg.random()*.5))); s_=rm*rg.uniform(.45,1.15)*q
        if s_<.008: continue
        R_=y7_R(v,r)+.03; sl=.35*max(0,g-.75)*(i%7==0); ball((x+R_*math.sin(a),y-R_*math.cos(a),z+.1+(v-sl*v)*h),s_,m,(1,.7,1.18))
def y7_cup(x,y,z,r,h,t,ice=1):                             # 유리컵
    gl=M((.86,.96,1),.08,0,.75); wc=(.25,.72,.95) if ice else (.60,.84,.90); lv=.80
    ob('cw',lathe([(.001,.14),(y7_R(.05,r)*.93,.14)]+[(y7_R(v,r)*.93,.1+v*h) for v in np.linspace(.05,lv,8)]+[(.001,.1+lv*h)],clear((.55,.86,1) if ice else (.84,.95,.97),.30,.34,wc),48),(x,y,z))
    ob('cg',lathe([(.001,0),(y7_R(0,r),0)]+[(y7_R(v,r),.06+v*h) for v in np.linspace(0,1,9)]+[(y7_R(1,r)*.95,.06+h)]+[(y7_R(v,r)*.95,.06+v*h) for v in np.linspace(1,.04,9)]+[(.001,.12)],clear((.93,.98,1),.38),56),(x,y,z))
    for v,w in((0,.05),(1,.055)): curve([(x+y7_R(v,r)*math.cos(a),y+y7_R(v,r)*math.sin(a),z+.05+v*h) for a in np.linspace(0,6.2832,65)[:-1]],w,gl,True)
    for s_ in(-1,1): curve([(x+s_*y7_R(0,r),y,z+.05),(x+s_*y7_R(1,r),y,z+.05+h)],.030,gl)
    if ice:
        for i,(a,b,c_,ro) in enumerate(((-.42,-.25,.78,.3),(.40,-.1,.74,.9),(-.02,.3,.80,.5),(-.25,-.35,.50,1.2),(.36,-.3,.46,.2))): box((.62*r,.62*r,.62*r),(x+a*r,y+b*r,z+.1+c_*h+.03*math.sin(t*1.5+i)),clear((.92,.98,1),.45,.25,(.85,.96,1)),.10,None,(ro,ro*.6,ro*1.3))
def y7_air(t):                                             # 컵 벽 바로 옆 공기 (왼쪽이 차가운 컵)
    nolink((.14,.17,.20))
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[0],-5,9,0,1),((0,(.10,.36,.74)),(.35,(.20,.42,.62)),(1,(.62,.36,.22)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.62; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-30,10,-30),(30,10,-30),(30,10,30),(-30,10,30)],emi('y7a',f)); box((3.4,.5,40),(-5.4,-1.2,0),clear((.80,.95,1),.40,.55,(.62,.88,1)),.10); cyl((-3.70,-1.5,-30),(-3.70,-1.5,30),.05,M((.9,.98,1),.1,0,1.4))
    area((-5,-9,8),5,520,(1,.95,.88),(0,0,0)); area((6,-7,-2),5,260,(1,.80,.62),(0,0,0))
def y7_grass(t,zf):                                        # 새벽 풀밭
    nolink((.13,.17,.24))
    def f(A,L): r=ramp(A,L,zfac(A,L,-4,13),((0,(.98,.62,.42)),(.30,(.62,.50,.62)),(1,(.10,.16,.42)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.75; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,34,-30),(60,34,-30),(60,34,40),(-60,34,40)],emi('y7d',f)); box((60,30,.3),(0,12,zf-.15),T_('y7e','#1d4a22','#3a7434',1,.8,.95,0,.3),.02); box((60,.3,20),(0,-3,zf-10.2),T_('y7f','#3a2a1c','#5a4430',1,.8,.95,0,.3),.02); grass(-9,9,-2.6,10,zf,30000); area((-6,-8,8),5,460,(.80,.88,1),(0,0,0)); area((5,8,6),5,620,(1,.66,.42),(0,0,0)); area((6,-7,3),4,200,(1,.84,.70),(0,0,0))
Y7L=[((-3.0,-3.2),(-.4,2.6),.34),((.4,-3.2),(3.3,1.9),.32),((-3.9,-3.2),(-4.4,1.3),.28),((2.6,-3.2),(4.6,.6),.27),((-1.2,-3.2),(-2.5,.9),.26)]
def y7_blade(j,zf,t):                                      # 풀잎 하나 → 가운데 줄 좌표
    (x0,z0),(x1,z1),w=Y7L[j]; P=[]; sw=.06*math.sin(t*1.3+j)
    for v in np.linspace(0,1,15): P.append((lerp(x0,x1,v**1.7)+sw*v*v,-1.0-.25*j,lerp(z0,z1,math.sin(v*1.50)/math.sin(1.50))-.55*v**5))
    vs=[];fs=[]
    for i,v in enumerate(np.linspace(0,1,15)):
        k=w*(1-v**3)*(.75+.5*math.sin(v*2.6)); p=P[i]; q=P[min(14,i+1)] if i<14 else P[i]; o=P[max(0,i-1)]; d=np.array([q[0]-o[0],0,q[2]-o[2]]); d/=np.linalg.norm(d)+1e-6; n=(-d[2],0,d[0]); vs+=[(p[0]+n[0]*k,p[1]+.06,p[2]+n[2]*k),(p[0],p[1]-.07,p[2]),(p[0]-n[0]*k,p[1]+.06,p[2]-n[2]*k)]
    for i in range(14): a=3*i; fs+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
    me=bpy.data.meshes.new('bl'); me.from_pydata(vs,[],fs); me.shade_smooth(); me.materials.append(T_('y7l%d'%(j%2),*(('#2f8a34','#63bb4c'),('#3a9a3a','#7ccb5a'))[j%2],3,.45,.7,0,.15)); ob('bl',me); return P
def air7(t):
    zf=-3.2
    if t<s0(2)-.2:                                        # 차가운 컵에 물방울
        y7_room(t,zf); r=1.75; h=4.0; y7_cup(0,-.4,zf,r,h,t); T1=.84; TA=CY7('아무도'); g=min(1,max(0,(t-.15)/2.7)); y7_dew(0,-.4,zf,r,h,.84,230,g); a0=.38; v0=.52; R_=y7_R(v0,r)+.16; tgt=(R_*math.sin(a0),-.4-R_*math.cos(a0)-.15,zf+.1+v0*h); q=opening(t,(-2.35,-6,2.72),.0128,tgt,T1,.34)
        if q: jball(q[0],q[1],q[2],0)
        else:
            u=ease(t,T1+.1,T1+.8); w8_jvap(tgt,.34,u); puff((tgt[0],tgt[1]-.4,tgt[2]),.5,(t-T1)/.5)
        for i,(sx,sz) in enumerate(((-1,2.2),(1,3.0),(-1,1.0))):   # 안에서 밖으로? (궁금)
            T0=s0(1)+.35+.18*i; k=ease(t,T0,T0+.35)
            if k>.03: b=sx*y7_R(.5,r); arrow((b-sx*.35,-2.35,zf+sz),(b+sx*(-.35+1.35*k)+sx*.1,-2.35,zf+sz),M('#4fb4ff',.4,0,.9),.10)
        k4_tags(t,(('송골송골!',1.5,TA-.05,-3.2,1.55,Y7B,104),('누가 부었지?',TA+.15,s0(1)-.05,0,1.95,'#ffffff',116),('새어 나왔을까?',s0(1)+.3,99,0,1.95,Y7Y,124)))
        cam((-.25+.5*sm(t/5),-17.0,1.3),(0,0,.1),56)
    elif t<s0(3)-.25:                                     # 미지근한 컵과 비교
        u=t-s0(2)+.2; TP=CY7('*뽀송'); TN=CY7('새어 나온 게'); y7_room(t,zf); r=1.45; h=3.5; k_=sm((t-s0(2)-.05)/.5)
        y7_cup(-2.5,-.4,zf,r,h,t); y7_dew(-2.5,-.4,zf,r,h,.84,200,1); y7_cup(lerp(8,2.5,k_),-.4,zf,r,h,t,0); w8_jvap((-2.0,-2.15,zf+1.9),.28,1)
        k4_tags(t,(('차가운 물',s0(2)+.1,99,-2.5,zf+4.35,Y7B,104),('미지근한 물',s0(2)+.6,99,2.5,zf+4.35,Y7O,104),('뽀송뽀송!',TP+.1,99,2.5,zf+2.0,'#ffffff',104),('같은 컵, 같은 양',s0(2)+1.2,TN-.05,0,3.2,'#ffffff',104),('새어 나온 물이 아니다!',TN+.15,99,0,3.2,Y7Y,120)))
        cam((-.2+.4*sm(u/5),-17.0,1.3),(0,0,.1),56)
    elif t<s0(4)-.25:                                     # 공기 속 수증기가 보인다
        u=t-s0(3)+.25; TE=CY7('눈에 *안'); y7_room(t,zf); r=1.45; h=3.5; y7_cup(0,-.4,zf,r,h,t); y7_dew(0,-.4,zf,r,h,.84,200,1); k_=ease(t,s0(3)+.5,s0(3)+1.1); rg=random.Random(9)
        for i in range(46):
            a,b,c_=rg.uniform(-5.2,5.2),rg.uniform(-2.6,1.6),rg.uniform(zf+.5,4.3); p_=rg.uniform(0,6.28); x=a+.30*math.sin(t*1.4+p_); z=c_+.28*math.cos(t*1.1+p_*2)
            if abs(x)<1.9 and z<zf+4.0: x+=3.0*(1 if x>0 else -1)
            kk=k_*ease(t,s0(3)+.4+.02*i,s0(3)+.8+.02*i)
            if kk>.05: w8_vap((x,b,z),.135*kk,1.4)
        if k_>.05: w8_jvap((3.1+.25*math.sin(t*1.2),-2.2,.5+.2*math.cos(t*1.5)),.42*k_,0)
        k4_tags(t,(('공기 속 수증기',s0(3)+.85,99,0,4.5,Y7B,140),('눈에는 안 보인다',TE+.15,99,0,3.35,'#ffffff',100)))
        cam((-.25+.5*sm(u/4),-17.0,1.3),(0,0,.1),56)
    elif t<CY7('새벽 풀잎')-.15:                           # 컵 벽 옆 : 식는다 → 포화 → 응결
        u=t-s0(4)+.25; TF=CY7('*포화*'); TC=CY7('이게 *응결*'); TI=s0(5); TD=CY7('*이슬점*'); y7_air(t); rg=random.Random(14); n=34; T_c=lerp(30,15,min(1,max(0,(t-s0(4)-.35)/(TF+.15-s0(4)-.35))))
        for i in range(n):
            bx,bz=rg.uniform(-2.9,5.3),rg.uniform(-3.3,3.0); p_=rg.uniform(0,6.28); by=rg.uniform(-1.2,1.2); x=bx+.45*math.sin(t*1.3+p_); z=bz+.45*math.cos(t*1.05+1.7*p_); j=(i==7)
            if j: x,z,by=-.9+.35*math.sin(t*1.3),.95+.3*math.cos(t*1.1),-2.0
            g=(i%3==1) or j
            if g:                                          # 벽에서 물방울이 되는 수증기
                T0=TF+.35+.055*i; v=sm((t-T0)/.9); dz=[-2.7,-1.75,-.8,.15,1.05,2.0][(i//3)%6]; en=(-3.35,-1.4,dz) if not j else (-3.28,-2.1,.62); x=lerp(x,en[0],v); z=lerp(z,en[2],v); by=lerp(by,en[1],v)
                if j: w8_jvap((x,by,z),.40+.05*v,v); continue
                if v>.97: continue
            w8_vap((x,by,z),.17,1.4)
        for q_,dz in enumerate((-2.7,-1.75,-.8,.15,1.05,2.0)):
            gr=sm((t-TF-.9-.12*q_)/1.6)
            if gr>.03 and not(q_==3 and 0): s_=.44*gr*(1 if q_%2 else .8); ball((-3.66+s_*.55,-1.6,dz),s_,M('#4fb0f0',.04,0,.35),(.85,.8,1.15))
        sat=t>TF+.05; tag('%d ℃'%round(T_c),(3.15,-2.4,3.55),130,Y7B if T_c<22 else Y7O,ease(t,s0(4)+.05,s0(4)+.3)*(1-ease(t,TD-.1,TD)))
        k4_tags(t,(('차가운 컵',s0(4)+.1,TF-.02,-2.15,4.55,Y7B,92),('공기가 식는다',s0(4)+.9,TF-.02,1.6,2.35,'#ffffff',104),('포화!',TF+.1,TC-.05,1.6,2.05,Y7Y,150),('응결 : 수증기 → 물방울',TC+.1,TI-.05,.75,2.2,Y7Y,100),('응결이 시작!',TI+.25,TD-.05,1.6,2.25,'#ffffff',116),('이슬점 15 ℃',TD+.05,99,1.4,2.9,Y7Y,150)))
        cam((-.25+.5*sm(u/9),-17.0,0),(0,0,-.1),56)
    elif t<s0(6)-.3:                                      # 새벽 풀잎의 이슬
        u=t-CY7('새벽 풀잎')+.15; y7_grass(t,zf); rg=random.Random(3)
        for j in range(5):
            P=y7_blade(j,zf,t)
            for i in range(9):
                v=rg.uniform(.25,.93); p=P[int(v*14)]; s_=rg.uniform(.07,.17)*sm((u-.05*i)/.7)
                if s_>.01: ball((p[0]+rg.uniform(-.10,.10),p[1]-.12,p[2]),s_,M('#a9dcf5',.03,0,.22),(1,.8,1))
            if j==0: p=P[12]; w8_jvap((p[0]-.05,p[1]-.45,p[2]-.25),.44*max(.05,sm(u/.7)),1)
        k4_tags(t,(('이슬',CY7('새벽 풀잎')+.35,99,0,4.3,Y7B,170),)); cam((-.25+.5*sm(u/2.5),-17.0,1.0),(0,0,.1),56)
    else:                                                 # 예고 : 구름
        u=t-s0(6)+.3; w8_sky(); k4_cl=(.97,.98,1); rg=random.Random(6)
        for i in range(34): a=rg.uniform(0,6.28); q=rg.random()**.6; ball((3.3*q*math.cos(a),4+rg.uniform(-1,1),1.7+1.15*q*abs(math.sin(a))*1.3-.25),rg.uniform(.65,1.15),M(k4_cl,.9,0,.30))
        w8_jvap((.2*math.sin(t*1.5),-2.0,lerp(-3.0,-1.0,sm(u/2.2))),.46,0); k4_tags(t,(('?',CY7('*어떻게*')+.1,99,0,2.0,Y7Y,250),)); cam((-.25+.5*sm(u/2.8),-17.0,.9),(0,0,0),56)
SC['air7']=dict(f=air7)
