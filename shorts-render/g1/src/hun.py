# ================= 사람 : MakeHuman 기본 몸 (CC0, 자유 사용). 관절을 돌려 자세를 잡는다 =================
HU={}
def hu_():
    if not HU:
        d=np.load(ROOT+'hu/hu.npz'); HU.update(V=d['V'].astype(float),F=[tuple(dict.fromkeys(f)) for f in d['F'].tolist()],H=d['H'].astype(float),T=d['T'].astype(float),P=d['P'],B={b:i for i,b in enumerate(d['B'].tolist())},I=d['I'],W=d['W'].astype(float))
    return HU
def _unit(v): v=np.asarray(v,float); return v/max(1e-9,np.linalg.norm(v))
def _rot(a,ang): a=_unit(a); K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]); return np.eye(3)+math.sin(ang)*K+(1-math.cos(ang))*K@K
def _turn(a,b):                                            # a 방향을 b 방향으로 돌리는 가장 짧은 회전
    a,b=_unit(a),_unit(b); c=float(a@b); x=np.cross(a,b)
    return np.eye(3) if np.linalg.norm(x)<1e-7 else _rot(x,math.acos(max(-1,min(1,c))))
def _frame(d,up): d=_unit(d); s=_unit(np.cross(d,up)); return np.array([d,s,np.cross(s,d)]).T
def hu_pose(aim={},hand={},curl={}):                       # aim 뼈 : 향할 방향 / hand 'R' : (손끝 방향, 손등 방향) / curl 'R' : (네 손가락, 엄지) 굽힘
    h=hu_(); B,H,T,P=h['B'],h['H'],h['T'],h['P']; n=len(P); R=[None]*n; O=np.zeros((n,3)); NM={i:b for b,i in B.items()}; TO={'upperarm01':'lowerarm01','lowerarm01':'wrist','upperleg01':'lowerleg01'}
    def rest(s): w,f3,f2,f5=(H[B[k+'.'+s]] for k in('wrist','finger3-1','finger2-1','finger5-1')); d=_unit(f3-w); l=f2-f5; u=np.cross(l,d) if s=='L' else np.cross(d,l); return d,_unit(u),_unit(l)   # 손끝, 손등, 새끼→검지
    for i in range(n):
        p=P[i]; Rp=R[p] if p>=0 else np.eye(3); O[i]=O[p]+Rp@(H[i]-H[p]) if p>=0 else H[i]; R[i]=Rp; b=NM[i]; k,_,s=b.partition('.')
        if b in aim: R[i]=_turn(Rp@(H[B[TO[k]+'.'+s]]-H[i]),aim[b])@Rp
        if k=='lowerarm02' and s in hand:                 # 팔뚝이 손목 쪽으로 절반쯤 비틀린다
            d,u,l=rest(s); ax=_unit(H[B['wrist.'+s]]-H[B['lowerarm01.'+s]]); Ra=Rp; w_=Ra@u; t_=np.asarray(hand[s][1],float); a_=Ra@ax; w_=_unit(w_-a_*(w_@a_)); t_=_unit(t_-a_*(t_@a_)); g=math.atan2(float(np.cross(w_,t_)@a_),float(w_@t_)); R[i]=_rot(a_,g*.55)@Rp
        if k=='wrist' and s in hand: d,u,l=rest(s); R[i]=_frame(*hand[s])@_frame(d,u).T
        if s in curl and k[:6]=='finger':
            d,u,l=rest(s); c=curl[s][1] if k[6]=='1' else curl[s][0]; c=c if not hasattr(c,'__len__') else c[int(k[6])-2]; ax=R[B['wrist.'+s]]@(l if s=='R' else -l)*(1 if s=='R' else 1)
            if k[6]=='1': ax=_unit(ax*.25+R[B['wrist.'+s]]@u*(.9 if s=='R' else -.9))
            fit=len(curl[s])>2 and k[6]!='1'; Rq=Rp             # 셋째 값이 있으면 네 손가락을 가지런히 모은 뒤 굽힌다
            if fit and k[8]=='1':
                Rw=R[B['wrist.'+s]]; D_,U_,L_=Rw@d,Rw@u,Rw@l; f_=Rp@(H[B['%s-2.%s'%(k[:7],s)]]-H[i]); f_=_unit(f_-U_*(f_@U_)); g_=D_+L_*(-.12,-.05,0,.03)[int(k[6])-2]; g_=_unit(g_-U_*(g_@U_)); Rq=_rot(U_,math.atan2(float(np.cross(f_,g_)@U_),float(f_@g_)))@Rp
            R[i]=_rot(ax,c*{'1':.9,'2':1.25 if fit else 1.1,'3':.75}[k[8]]*HU.get('sg',1))@Rq
    A=np.array(R); t_=O-np.einsum('nij,nj->ni',A,H); V=h['V']; X=np.einsum('vkij,vj->vki',A[h['I']],V)+t_[h['I']]; X=(X*h['W'][...,None]).sum(1); return X,(lambda b,e=0:(O[B[b]]+A[B[b]]@((T if e else H)[B[b]]-H[B[b]])))
def hu_part(s='R'):                                        # 손과 팔뚝만
    if 'prt' not in HU:
        h=hu_(); ok=np.array([any(x in b for x in('wrist','metacarpal','finger','lowerarm')) and b.endswith('.R') for b in h['B']]); w=(ok[h['I']]*h['W']).sum(1); HU['prt']=[f for f in h['F'] if min(w[list(f)])>.5]
    return HU['prt']
def hu_mesh(X,m,loc=(0,0,0),s=1.0,F=None,sub=0):
    me=bpy.data.meshes.new('hu'); F=F or hu_()['F']; u=sorted({i for f in F for i in f}) if F is not hu_()['F'] else None
    if u is not None: q={i:j for j,i in enumerate(u)}; X=X[u]; F=[tuple(q[i] for i in f) for f in F]
    me.from_pydata((X*s+np.array(loc)).tolist(),[],F); me.shade_smooth(); o=ob('hu',me,m=m)
    if sub: z=o.modifiers.new('s','SUBSURF'); z.levels=z.render_levels=sub
    return o
def hu_skin():                                             # 살갗 : 속이 비치는 부드러운 색과 아주 얕은 결
    k='huskin'
    m=T_(k,'#d99a78','#eebb9b',3.0,.42,.58,0,.10,7); b=m.node_tree.nodes['Principled BSDF']
    for a,v in(('Subsurface Weight',.18),('Subsurface Scale',.12)): b.inputs[a].default_value=v
    b.inputs['Subsurface Radius'].default_value=(1,.35,.2); return m
def hu_sleeve(w,e,m,k=1.0,off=.62,seed=6):                 # 손목 w 에서 팔꿈치 e 쪽으로 이어지는 소매
    d=_unit(np.array(e)-np.array(w)); a=np.array(w)+d*off*k; n1=_unit(np.cross(d,(0,1,.01))); n2=np.cross(d,n1); rg=np.random.default_rng(seed); ph=rg.uniform(0,6,(3,4)); V=[]; Q=56; L_=np.r_[np.linspace(0,.5,9),np.linspace(.6,9,70)]
    for l in L_:
        r=.64+.045*l+(.045 if l<.42 else 0)+(.02 if .36<l<.44 else 0)
        for b in np.linspace(0,6.2832,Q+1)[:-1]: f=0 if l<.45 else min(1,(l-.45)/.5)*(.040*math.sin(2.6*l+2*math.cos(b+ph[0,0])+ph[0,1])+.026*math.sin(4.3*l-3*b+ph[1,1])+.016*math.sin(7*l+2*b+ph[2,2])); g=r*(1+f)*k; V.append(a+d*l*k+n1*g*math.cos(b)+n2*g*math.sin(b)*.92)
    F=[(i*Q+j,i*Q+(j+1)%Q,(i+1)*Q+(j+1)%Q,(i+1)*Q+j) for i in range(len(L_)-1) for j in range(Q)]; n=len(V); V+=[a+d*.5*k+(n1*.52*math.cos(b)+n2*.48*math.sin(b))*k for b in np.linspace(0,6.2832,Q+1)[:-1]]
    F+=[(j,n+j,n+(j+1)%Q,(j+1)%Q) for j in range(Q)]; me=bpy.data.meshes.new('sl'); me.from_pydata([tuple(v) for v in V],[],F); me.shade_smooth(); ob('sl',me,m=m)
