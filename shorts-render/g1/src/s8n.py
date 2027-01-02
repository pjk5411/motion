# ================= 태양계 8 일식과 월식 : 한낮이 밤이 되는 들판 → 우주. PARKTICLE 은 달 =================
S8Y='#ffd60a'
def CS(s_): return next(a for c,a,b in TM['C'] if c.startswith(s_))
def s8_land(t,d):                                          # d 0 한낮 → 1 개기 일식의 어둠. 지평선 둘레만 노을빛
    d=round(d,3); bg=wd.node_tree.nodes['Background']
    for l in list(bg.inputs[0].links): wd.node_tree.links.remove(l)
    bg.inputs[0].default_value=(*_mx((.40,.60,.92),(.010,.014,.035),d),1); bg.inputs[1].default_value=lerp(.45,.35,d)
    def f(A,L):
        g=A('ShaderNodeNewGeometry'); s=A('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0]); r=ramp(A,L,_mapr(A,L,s.outputs[2],-7,34,0,1),((0,_mx((.62,.82,.95),(.95,.34,.10),d)),(.17,_mx((.36,.64,.93),(.20,.085,.12),d)),(.38,_mx((.13,.42,.85),(.016,.020,.055),d)),(1,_mx((.03,.20,.62),(.004,.006,.020),d)))); e=A('ShaderNodeEmission'); e.inputs[1].default_value=.9; L(r.outputs[0],e.inputs[0]); return e.outputs[0]
    quad([(-60,60,-20),(60,60,-20),(60,60,50),(-60,60,50)],emi(('s8k',d),f)); zf=-3.9; gr=mat('s8g',_mx((.10,.30,.05),(.010,.018,.012),d),.9)
    grid(-45,45,np.linspace(-14,40,60),110,lambda X,Y:zf+.5*np.sin(X*.19+1)*np.clip((Y+4)/20,0,1)+.10*np.sin(X*.8+Y*.5)+1.5*np.clip((Y-22)/16,0,1)*(1+.5*np.sin(X*.23)),gr)
    g=grass(-9,9,-11,9,zf+.02,42000,4); g.data.materials.clear(); g.data.materials.append(mat('s8h',_mx((.16,.42,.06),(.015,.028,.018),d),.7))
    rg=random.Random(3); tr=mat('s8t',_mx((.030,.13,.025),(.004,.008,.006),d),.9)
    for i in range(30): x=rg.uniform(-16,16); y=rg.uniform(17,24); r=rg.uniform(.8,1.7); [ball((x+rg.uniform(-.6,.6)*r,y,zf+.5+r*rg.uniform(.3,1.5)),round(r*rg.uniform(.5,.85),1),tr) for _ in range(4)]
    L=bpy.data.lights.new('sn','SUN'); L.energy=lerp(3.4,.05,d); L.angle=.03; L.color=(1,.93,.80); ob('sn',L).rotation_euler=Vector((.10,-.60,-.75)).to_track_quat('-Z','Y').to_euler(); area((-6,-9,6),5,lerp(260,150,d),_mx((1,.95,.85),(.45,.55,1),d),(0,0,-2))
    if d>.55:                                              # 낮인데 별이 보인다
        rs=random.Random(11); k=(d-.55)/.45
        for i in range(110): ball((rs.uniform(-22,22),55,rs.uniform(1,40)),rs.choice((.05,.07,.10)),M('#ffffff',.5,0,round(k*rs.choice((1.5,3)),1)))
def s8_kid(x,y,z,s=1,c='#3a6fb0',hc='#2a1c14',look=0):     # 뒤돌아 하늘을 보는 아이 (보호 안경 끈)
    P=lambda a,b,d:(x+a*s,y+b*s,z+d*s); sk=M('#e8b48c',.6); cl=M(c,.7); ball(P(0,0,1.55),.36*s,sk); ob('hr',sph(.385*s,M(hc,.6),(1,1,1)),P(0,-.045,1.60)); ob('bd',lathe(g5_cr([(.001,1.25),(.20,1.22),(.34,1.05),(.38,.55),(.40,.42),(.001,.42)],5),cl,32),(x,y,z)).scale=(s,)*3
    for a in(-1,1): cyl(P(a*.16,0,0),P(a*.16,0,.5),.12*s,M('#2b3240',.8)); cyl(P(a*.34,0,1.08),P(a*.50,.10,.62),.095*s,cl); ball(P(a*.51,.10,.56),.10*s,sk); ball(P(a*.16,.05,.05),.14*s,M('#e9e4da',.6),(1,1.3,.6))
    curve([P(.395*math.cos(a),-.045+.395*math.sin(a),1.62) for a in np.linspace(0,6.283,33)[:-1]],.028*s,M('#d4452e',.5),True)
def s8_disk(p,r,mark=1,gl=1.0,col=(.003,.003,.006)):       # PARKTICLE 의 역할 : 달 (해를 등진 어두운 쪽)
    e=bpy.data.objects.new('md',None); S.collection.objects.link(e); e.location=p; ob('md',sph(r,mat('s8m',col,1)),parent=e)
    if mark: curve([(r*1.004*math.cos(a),r*.02,r*1.004*math.sin(a)) for a in np.linspace(0,6.2832,129)[:-1]],r*.016,M((1,.30,.04),.4,0,round(2.6*gl,1)),True,e); engrave(e,r*.95,onball(r,0.10))
    return e
def s8_cone(x0,x1,z,r0,r1,col,al,y=.2):                    # 그림자 (옆에서 본 단면)
    def f(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); mx=A('ShaderNodeMixShader'); mx.inputs[0].default_value=al; L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    return quad([(x0,y,z-r0),(x1,y,z-r1),(x1,y,z+r1),(x0,y,z+r0)],emi(('s8c',col,al),f))
def s8_rays(x0,x1,z,hs,t,y=.35):
    for h in hs:
        for j in range(7): v=(j/7+t*.28)%1; a=lerp(x0,x1,v); cyl((a,y,z+h),(min(x1,a+.28),y,z+h),.022,M((1,.80,.22),.4,0,1.6),n=8)
def s8_eclmat(cx,cz,R,r,red):                              # 지구 그림자가 들어온 보름달. (cx,cz) : 그림자 가운데
    cx,cz,red=round(cx,2),round(cz,2),round(red,2)
    def f(A,L):
        tc=A('ShaderNodeTexCoord'); V=tc.outputs['Generated']; H=ramp(A,L,_nz(A,L,V,2.6,8,.6),((.40,(.20,.20,.22)),(.50,(.48,.47,.46)),(.62,(.86,.84,.78)))).outputs[0]; d=A('ShaderNodeVectorMath'); d.operation='DISTANCE'; m=A('ShaderNodeVectorMath'); m.operation='MULTIPLY'; m.inputs[1].default_value=(1,0,1); L(tc.outputs['Object'],m.inputs[0]); L(m.outputs[0],d.inputs[0]); d.inputs[1].default_value=(cx,0,cz); q=_mapr(A,L,d.outputs['Value'],R-.10*r,R+.10*r,1,0)
        t=A('ShaderNodeMix'); t.data_type='RGBA'; t.blend_type='MULTIPLY'; t.inputs[0].default_value=1; L(H,t.inputs[6]); t.inputs[7].default_value=(*_mx((.035,.030,.040),(1.05,.17,.045),red),1); x=A('ShaderNodeMix'); x.data_type='RGBA'; L(q,x.inputs[0]); L(H,x.inputs[6]); L(t.outputs[2],x.inputs[7]); e=A('ShaderNodeEmission'); L(x.outputs[2],e.inputs[0]); lw=A('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35; L(_mapr(A,L,lw.outputs['Facing'],.2,1,1.15,.55),e.inputs[1]); return e.outputs[0]
    return emi(('s8e',cx,cz,round(R,2),red),f)
def solar8(t):
    if t<s0(2)-.2:                                        # 달이 태양을 꿀꺽
        T1=.66; TE=CS('*꿀꺽*')+.95; v=ease(t,.72,TE); q_=lerp(3.7,0,v); d=ease(t,TE-.42,TE+.12); s8_land(t,d); c=(0,14,1.75); R_=2.15; tot=ease(t,TE-.05,TE+.15)
        n0={o.name for o in bpy.data.objects}
        if tot<1: sunball(c,R_,t,0,lerp(1.25,1,d))
        mr=R_*1.045*(11.9+17.2)/(14+17.2); mz=c[2]-.02; sx=(11.9+17.2)/(14+17.2)
        mp=(q_*1.28*sx,11.9,(mz-.3)*sx+.3+.0); q=opening(t,(-2.35,-6,2.30),.0128,(mp[0]*.38,-6,1.0),T1,.72)
        if q: jball(q[0],q[1],q[2],0)
        elif t<T1+.16: w=(t-T1)/.16; jball((lerp(1.55,mp[0],w),lerp(-6,11.9,w),lerp(1.0,mp[2],w)),lerp(.72,mr,w),0,0)
        else: s8_disk(mp,mr,1,lerp(.55,1,d)); puff(mp,mr*.8,(t-T1-.16)/.3)
        if tot>0: corona((c[0],c[1]+.4,c[2]),[(0,0,5.6,1.4*tot)]+[(x,z,4.7,.5*tot) for x,z in((-1.7,.5),(1.6,-.6),(.7,1.5),(-.6,-1.6))],'s8co')
        for o in bpy.data.objects:
            if o.name not in n0: o.visible_shadow=False
        for i,(x,y,s,c_,h) in enumerate(((-2.3,-3.2,1.0,'#c94b3a','#2a1c14'),(-.9,-3.6,.82,'#e3a72f','#1a1410'),(2.1,-3.0,1.08,'#3a6fb0','#3a2416'))): s8_kid(x,y,-3.86+.10*abs(math.sin(t*5+i))*(t>TE and t<TE+1.2),s,c_,h)
        k_=pop(t,CS('*꿀꺽*')+.12)
        if k_ and t<s0(1): tag('꿀꺽!',(2.9,-2,-1.05),124,S8Y,min(1,k_)*(1-ease(t,s0(1)-.12,s0(1))),max(.05,k_))
        k_=pop(t,CS('어떻게 태양을'))
        if k_: tag('이렇게 딱 맞게?',(0,-2,-1.35),92,S8Y,min(1,k_),max(.05,k_))
        cam((-.15+.3*sm(t/6),-17.2,.3),(0,0,.3),56)
    elif t<s0(3)-.2:                                      # 400배 크고, 400배 멀다 → 크기가 비슷해 보인다
        u=t-s0(2)+.2; stars(t); z=-1.55; xe,xm,xs=-4.15,-2.35,3.35; rs=1.62; rm=rs*(xm-xe)/(xs-xe)*.98; T2=CS('약 *400배* 멀'); T3=CS('그래서 크기'); g=ease(u,.1,.7)
        earth((xe-.15,0,z),.30,(1,0,0),t); s8_disk((xm,0,z),rm*ease(u,0,.25)+.001,1,1,(.10,.10,.11)); sunball((xs,0,z),rs*ease(u,.05,.4)+.01,t,0,.8); k=rs/(xs-xe)
        for s_ in(-1,1): cyl((xe+.15,.3,z+s_*k*.15),(lerp(xe+.15,xs,g),.3,z+s_*k*lerp(.15,xs-xe,g)),.016,M(S8Y,.5,0,1.3),n=8)
        tag('지구',(xe-.15,-.5,z-.75),58); tag('달',(xm,-.5,z-1.0),66); tag('태양',(xs,-.5,z-2.15),66,'#ffb37a'); k_=pop(t,CS('태양은 달')+.75)
        if k_ and t<T3+.1: tag('약 400배 크고',(1.15,-.6,3.9),92,S8Y,min(1,k_)*(1-ease(t,T3-.05,T3+.1)),max(.05,k_))
        k_=pop(t,T2+.15)
        if k_ and t<T3+.1:
            tag('약 400배 멀리',(1.15,-.6,2.75),92,'#8fd0ff',min(1,k_)*(1-ease(t,T3-.05,T3+.1)),max(.05,k_)); a=min(1,k_); arrow((xe,-.4,z+1.95),(lerp(xe,xs,a),-.4,z+1.95),M((.10,.52,1),.4,0,1.5),.07)
        k_=pop(t,T3+.1)
        if k_:
            w=min(1,k_); tag('하늘에서 보면',(-.1,-.6,3.05),74,'#ffffff',w,max(.05,k_)); n0={o.name for o in bpy.data.objects}; sunball((-1.5,-.5,1.45),.92*w,t,0,.55); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name not in n0 and o.name.startswith('q')]; s8_disk((1.35,-.5,1.45),.92*w,1,1,(.10,.10,.11))
            for s_ in(-1,1): [box((.20,.03,.03),(-3.0+i*.42,-.6,1.45+s_*.94),M(S8Y,.5,0,1.3),.005) for i in range(15)]
            k2=pop(t,T3+.7)
            if k2: tag('거의 같다!',(0,-.6,-.05+.12),84,S8Y,min(1,k2),max(.05,k2))
        cam((-.15+.3*sm(u/5),-17.2,.5),(0,0,.35),56)
    elif t<s0(4)-.25:                                     # 태양 - 달 - 지구
        u=t-s0(3)+.2; stars(t); z=-.35; T2=CS('달이 태양을 가'); T3=CS('이게 *일식'); g=ease(t,T2-.3,T2+.4); xm=.25; xe=3.35; zm=z+2.1*(1-g); sunball((-4.35,1.0,z),1.85,t,0,.9); earth((xe,0,z),1.20,(-1,0,0),t); s8_rays(-2.5,xm-.4 if g>.9 else 2.0,z,(-.36,0,.36),t); s8_rays(-2.5,2.1,z,(-1.0,1.0),t)
        rm=.40; ob('mo',sph(rm,sunmat('moon',(-1,0,0),1.1,.03,rm)),(xm,0,zm)); curve([(xm+rm*1.06*math.cos(a),-.02,zm+rm*1.06*math.sin(a)) for a in np.linspace(0,6.2832,65)[:-1]],.022,M((1,.30,.04),.4,0,2.8),True)
        if g>.6: k=(g-.6)/.4; s8_cone(xm,lerp(xm,xe-1.1,k),z,rm,lerp(rm,.13,k),(.005,.006,.015),.88,-.05); s8_cone(xm,lerp(xm,xe-.95,k),z,rm,lerp(rm,.74,k),(.02,.025,.06),.45,-.02); ob('sp',sph(.20,M((.002,.002,.004),1),(.45,1,1)),(xe-1.13,-.28,z)) if k>.95 else None
        for i,(nm,x,zz,c) in enumerate((('태양',-3.9,z-2.35,'#ffb37a'),('달',xm,(zm if g<1 else z)-.95,'#ffffff'),('지구',xe,z-1.75,'#9fdcff'))):
            k_=pop(t,s0(3)+.05+i*.33)
            if k_: tag(nm,(x,-.7,zz),82,c,min(1,k_),max(.05,k_))
        k_=pop(t,T3)
        if k_: tag('일식',(0,-.7,4.0),170,S8Y,min(1,k_),max(.05,k_))
        cam((-.15+.3*sm(u/5),-17.2,.6),(0,0,.35),56)
    elif t<s0(5)-.3:                                      # 그림자가 닿는 좁은 곳
        u=t-s0(4)+.25; D=s0(5)-s0(4); stars(t); c=Vector((.25,0,-.75)); R_=3.05; earth(tuple(c),R_,(-.35,-1,.25),t*.3); TN=CS('*좁은 곳*'); th=lerp(-.62,.50,sm(u/D*1.05)); P=lambda a,el,r: c+Vector((math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el)))*r; el=lambda a:.30-.16*a
        def spot(a,rr,al,rad):                             # 땅 위의 그림자
            n=P(a,el(a),1)-c; o=ob('sp',lathe([(.0001,0)]+[(rr*v,-(R_-math.sqrt(R_*R_-(rr*v)**2))) for v in(.25,.5,.75,1)],s8_shade(al),48),tuple(P(a,el(a),rad))); o.rotation_euler=n.to_track_quat('Z','Y').to_euler()
        spot(th,1.05,.42,R_*1.060); spot(th,.27,.93,R_*1.066)
        for i in range(26):                                # 그림자가 지나간 띠
            a=-.66+i*.05
            if a<th-.13 and i%2==0: p=P(a,el(a),R_*1.062); ball(tuple(p),.055,M(S8Y,.5,0,1.6))
        mp=(lerp(-3.1,-1.6,sm(u/D)),-3.4,3.15); ob('mo',sph(.62,sunmat('moon',(-.5,.8,.3),1.1,.05,.62)),mp); curve([(mp[0]+.655*math.cos(a),mp[1],mp[2]+.655*math.sin(a)) for a in np.linspace(0,6.2832,65)[:-1]],.028,M((1,.30,.04),.4,0,2.8),True); tag('달',(mp[0]-1.1,mp[1],mp[2]),76); k_=pop(t,TN)
        if k_: q=P(th,el(th),R_*1.2); tag('여기에서만!',(1.6,-3.9,2.55),100,S8Y,min(1,k_),max(.05,k_)); LEAD.append(((1.35,-3.9,2.10),(q[0]+.18,-3.9,q[2]+.35),S8Y,min(1,k_)))
        cam((-.15+.3*sm(u/3),-17.2,.6),(0,0,.25),56)
    elif t<s0(6)-.3:                                      # 태양 - 지구 - 달 : 월식
        u=t-s0(5)+.3; stars(t); z=-2.35; TI=CS('달이 지구 그림자'); TL=CS('이건 *월식'); TR=CS('달이 *붉'); xe=-.35; xm=3.35; re=.98; rm=.36; g=ease(t,TI-.1,TI+1.5); red=ease(t,TR-.35,TR+.35); sunball((-4.45,1.0,z),1.6,t,0,.8); earth((xe,0,z),re,(-1,0,0),t); s8_rays(-2.7,xe-1.0,z,(-.7,-.25,.25,.7),t)
        s8_cone(xe,5.9,z,re,.66,(.004,.005,.014),.80,.25); s8_cone(xe,5.9,z,re,1.75,(.020,.026,.065),.40,.30); zm=z-1.22*(1-g); wm=1-ease(t,TI+.55,TI+1.45); rr=rm*(1+.0); ob('mo',sph(rr,s8_eclmat(0,(z-zm)*1.0,.74,rr,red)),(xm,0,zm)).data.materials[0]; curve([(xm+rr*1.08*math.cos(a),-.05,zm+rr*1.08*math.sin(a)) for a in np.linspace(0,6.2832,65)[:-1]],.022,M((1,.30,.04),.4,0,2.8),True)
        for i,(nm,x,zz,c) in enumerate((('태양',-3.95,z-2.0 if False else z+2.05,'#ffb37a'),('지구',xe,z+1.45,'#9fdcff'),('달',xm,z+1.45,'#ffffff'))):
            k_=pop(t,CS('반대로')+.55+i*.33)
            if k_: tag(nm,(x,-.7,zz),76,c,min(1,k_),max(.05,k_))
        a_=ease(t,TI-.1,TI+.2)                              # 지구에서 본 달
        if a_>.03: R2=1.62*a_; gx=lerp(-(2.6+1.15)*1.62,0,ease(t,TI,TI+1.75)); ob('m2',sph(R2,s8_eclmat(gx,-.25*(1-g),2.6*1.62,R2,red)),(-.9,-.5,2.15)); tag('지구에서 본 달',(2.75,-.7,1.25),58,'#ffffff',a_)
        k_=pop(t,TL)
        if k_: tag('월식',(2.75,-.7,2.6),150,S8Y if red<.5 else '#ff9a80',min(1,k_),max(.05,k_))
        cam((-.15+.3*sm(u/6),-17.2,.6),(0,0,.35),56)
    else:                                                 # 예고 : 망원경
        u=t-s0(6)+.3; stars(t); zf=-3.9; gr=T_('s8n','#0a1410','#16271c',2,.8,.98,0,.5); grid(-30,30,np.linspace(-14,28,50),100,lambda X,Y:zf-.1+.5*np.sin(X*.25+.6)*np.clip((Y+2)/12,0,1)+.06*np.sin(X*1.3+Y),gr); g=grass(-8,8,-11,6,zf,30000,7); g.data.materials.clear(); g.data.materials.append(M('#3d6b48',.8)); area((-6,-8,6),4,620,(.70,.82,1),(0,0,-1)); area((5,-6,1),3,150,(1,.66,.36),(0,0,-2)); wh=M('#eef1f4',.22,.1); dk=M('#1c222b',.35,.4); rd=M('#d4452e',.35); b=Vector((.3,-1,-1.15)); d=Vector((.55,.25,.80)).normalized(); cyl(b-d*1.35,b+d*1.75,.44,wh); cyl(b+d*1.70,b+d*2.25,.53,dk); cyl(b+d*1.45,b+d*1.60,.465,rd); cyl(b-d*1.75,b-d*1.30,.20,dk); cyl(b-d*1.05,b-d*.90,.465,rd); cyl(b+d*.2+Vector((-.45,-.1,.18)),b-d*.9+Vector((-.45,-.1,.18)),.10,dk)
        for a in(.3,2.4,4.5): cyl(b-Vector((0,0,.35)),(b[0]+1.25*math.cos(a),b[1]+.9*math.sin(a),zf),.075,M('#8a6a45',.6))
        ball(tuple(b-Vector((0,0,.38))),.24,dk); X=roll(-6.0,-1.75,u,.1,1.5,.50); jball((X[0],-1.7,zf+.50),.50,X[1],0); k_=pop(t,CS('태양계는')+.5)
        for i in range(9): v=(i/9+t*.25)%1; p=b+d*(2.4+v*5); ball(tuple(p),.035,M((.6,.85,1),.5,0,round(2*(1-v),1)))
        if k_: tag('?',(3.0,-.6,4.1),210,S8Y,min(1,k_),max(.05,k_))
        cam((-.3+.6*sm(u/3.6),-17.2,.6),(0,0,.25),56)
def s8_shade(al):
    def f(A,L): e=A('ShaderNodeEmission'); e.inputs[0].default_value=(.002,.003,.010,1); mx=A('ShaderNodeMixShader'); mx.inputs[0].default_value=al; L(A('ShaderNodeBsdfTransparent').outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); return mx.outputs[0]
    return emi(('s8sh',al),f)
SC['solar8']=dict(f=solar8)
