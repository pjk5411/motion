# MakeHuman 기본 몸(CC0)에서 필요한 것만 뽑아 가볍게 저장
import json,sys,re,numpy as np
D='/home/user/makehumancommunity/makehuman/makehuman/data/'; V=[];G={};g=None
for l in open(D+'3dobjs/base.obj'):
    if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('g '): g=l.split()[1]
    elif l.startswith('f '): G.setdefault(g,[]).append([int(x.split('/')[0])-1 for x in l.split()[1:]])
V=np.array(V)
def T(f,k):
    for l in open(D+'targets/'+f):
        if l[0]!='#' and l.strip(): a=l.split(); V[int(a[0])]+=k*np.array([float(x) for x in a[1:4]])
T('macrodetails/asian-male-young.target',.5); T('macrodetails/asian-female-young.target',.5)
T('macrodetails/universal-male-young-averagemuscle-averageweight.target',.6); T('macrodetails/universal-female-young-averagemuscle-averageweight.target',.4)
F=G['body']; n=max(max(f) for f in F)+1
S=json.load(open(D+'rigs/default.mhskel')); W=json.load(open(D+'rigs/default_weights.mhw'))['weights']
B=[]; 
def add(b):
    if b in B: return
    p=S['bones'][b]['parent']
    if p: add(p)
    B.append(b)
[add(b) for b in S['bones']]
J=lambda k: V[S['joints'][k]].mean(0)
H=np.array([J(S['bones'][b]['head']) for b in B]); Tl=np.array([J(S['bones'][b]['tail']) for b in B]); P=np.array([B.index(S['bones'][b]['parent']) if S['bones'][b]['parent'] else -1 for b in B])
w=np.zeros((n,len(B)))
for b,L in W.items():
    if b in B:
        for i,x in L:
            if i<n: w[i,B.index(b)]+=x
w/=np.maximum(w.sum(1),1e-9)[:,None]; I=np.argsort(-w,1)[:,:6]; X=np.take_along_axis(w,I,1); X/=X.sum(1)[:,None]
c=lambda a:np.c_[a[:,0],-a[:,2],a[:,1]]     # 블렌더 축 : 앞이 -y, 위가 +z
V=c(V[:n]); H=c(H); Tl=c(Tl); z0=V[:,2].min(); h=V[:,2].max()-z0
for a in(V,H,Tl): a[:,2]-=z0; a/=h          # 키 1, 발바닥 0
# SMOOTH
E=[set() for _ in range(n)]
for f in F:
    for a,b in zip(f,f[1:]+f[:1]): E[a].add(b); E[b].add(a)
g=lambda x,c_,r:np.clip(1.5-abs(x-c_)/r,0,1)
m1=g(V[:,2],.72,.09)*(V[:,1]<.0)*g(V[:,0],0,.11); m2=g(V[:,2],.50,.045)*g(V[:,0],0,.045); m3=g(V[:,2],.928,.030)*(V[:,1]<-.035)*g(V[:,0],0,.05)
k_=max(len(e) for e in E); N_=np.array([(list(e)+[i]*k_)[:k_] for i,e in enumerate(E)])
for it in range(420): V=V+(V[N_].mean(1)-V)*.6*(m1+m3+(m2 if it<30 else 0)).clip(0,1)[:,None]
np.savez_compressed('hu.npz',V=V.astype('f4'),F=np.array([(f+[f[-1]])[:4] for f in F],'i4'),H=H.astype('f4'),T=Tl.astype('f4'),P=P.astype('i2'),B=np.array(B),I=I.astype('i2'),W=X.astype('f4'))
print(n,len(F),len(B)); 
for b in('head','neck01','spine01','spine05','shoulder01.R','upperarm01.R','lowerarm01.R','wrist.R','finger2-1.R','finger2-3.R','finger1-1.R'): print(b,H[B.index(b)].round(3),Tl[B.index(b)].round(3))
