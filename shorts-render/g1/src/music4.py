# 배경음악 3안: 줄 튕김(Karplus-Strong), FM 전자피아노, 마림바 등 실제 악기에 가까운 합성
import numpy as np,sys
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
from scipy.io import wavfile
SR=48000; LEN=float(sys.argv[2])+5.2; N=int(SR*LEN); rng=np.random.default_rng(3); T0=2.0
src=open('../short6/music2.py').read(); exec(src[src.index('t_=lambda'):src.index("drum=np.zeros")].replace('T0','T0'))  # 공통 효과음 도구
def ks(m,d,bright=.5,damp=.996):
    f=hz(m); L=int(SR/f-.5); n=int(SR*d); x=np.zeros(n); b=rng.uniform(-1,1,L); b=flt(np.tile(b,3),1500+6500*bright)[L:2*L]; x[:L]=b
    a=np.zeros(L+2); a[0]=1; a[L]=-damp*.5; a[L+1]=-damp*.5
    return fade(lfilter([1],a,x)/2.2,.001,.05)
def mar(m,d=.7): t=t_(d); f=hz(m); return fade(np.sin(2*np.pi*f*t)*np.exp(-7*t)+.28*np.sin(2*np.pi*3.93*f*t)*np.exp(-22*t)+.09*np.sin(2*np.pi*9.2*f*t)*np.exp(-55*t)+.05*flt(rng.normal(size=len(t)),2500)*np.exp(-150*t),.0008)
def ep(m,d,v=1): t=t_(d); f=hz(m); i=1.5*v*np.exp(-4*t)+.25; return fade((np.sin(2*np.pi*f*t+i*np.sin(2*np.pi*f*t))+.12*np.sin(2*np.pi*f*14*t)*np.exp(-30*t))*np.exp(-1.5*t)*(1+.12*np.sin(2*np.pi*5*t)),.002,.12)
def ub(m,d): t=t_(d); f=hz(m); return fade((np.sin(2*np.pi*f*t)+.45*np.sin(4*np.pi*f*t)*np.exp(-6*t)+.18*np.sin(6*np.pi*f*t)*np.exp(-10*t))*np.exp(-2.8*t),.004,.05)
def skick(): t=t_(.28); return fade(np.sin(2*np.pi*(50*t+(75/32)*(1-np.exp(-32*t))))*np.exp(-13*t),.001)
def snap(): t=t_(.12); return fade(flt(rng.normal(size=len(t)),[1500,3600],'band')*np.exp(-55*t)*1.8,.0005,.01)
def brush(): t=t_(.18); return fade(flt(rng.normal(size=len(t)),[1200,7000],'band')*np.exp(-20*t),.003,.02)
def shk(g=1): t=t_(.07); return fade(flt(rng.normal(size=len(t)),[5000,11000],'band')*np.sin(np.pi*t/.07)**2,.001,.005)
def wood(): t=t_(.08); return fade(np.sin(2*np.pi*950*t)*np.exp(-70*t)+.5*np.sin(2*np.pi*1480*t)*np.exp(-90*t),.0005,.01)
def strs(ms,d,a=.5): t=t_(d); x=sum(saw(hz(m)*(1+q),t+.0012*np.sin(2*np.pi*5.2*t+q*900),10) for m in ms for q in(-.003,0,.003)); return fade(flt(x,2000),a,.6)/len(ms)/2
_hz=hz
def hz(q): return _hz(q+int(sys.argv[5]))
drum=np.zeros((N,2));mus=np.zeros((N,2));fx=np.zeros((N,2)); END=float(sys.argv[2])-.2; TR=int(sys.argv[5])
hum_t=t_(.6); put(fx,fade(flt(np.sign(np.sin(2*np.pi*60*hum_t))*.5+np.sin(2*np.pi*120*hum_t),900),.03,.005),0,.08)
w=sys.argv[1]
def jig(): return rng.uniform(-.006,.006)
if w=='1':   # 통통 튀는: 마림바+핑거스냅+콘트라베이스, 다장조, 스윙
    B=60/108; sw=.62; bar=4*B; b=0
    CH=[(36,[64,67,72,76]),(33,[64,69,72,76]),(38,[65,69,74,77]),(43,[65,67,71,74])]
    RI=[(0,3),(.5,2),(1.5,1),(2,2),(2.5,3),(3.5,0)]; R2=[(0,1),(1,2),(1.5,3),(2.5,2),(3,1),(3.5,2)]
    while T0+b*bar<END-.5:
        s=T0+b*bar; r,c=CH[b%4]
        for q,off in((0,0),(1.5,7),(2,12),(3,7),(3.5,5)): put(mus,ub(r+off if q else r,.5),s+(int(q)+(sw if q%1 else 0))*B+jig(),.34)
        for q,k in(RI if b%2==0 else R2): put(mus,mar(c[k]+(12 if b%8>=4 and q in(0,2.5) else 0)),s+(int(q)+(sw if q%1 else 0))*B+jig(),.17,(-.35,.35)[k%2])
        if b>=2:
            for q in(1,3): put(mus,sum(ks(m,.35,.55,.985) for m in c[:3])/3,s+(q-1+sw)*B,.22,.45)
        for q in range(4):
            if q%2==0: put(drum,skick(),s+q*B,.5)
            else: put(drum,snap(),s+q*B,.34,.1)
            put(drum,shk(),s+(q+sw)*B,.16,-.3); put(drum,shk(),s+q*B,.07,-.3)
        if b%4==3: put(drum,wood(),s+3.0*B,.16,.4); put(drum,wood(),s+(3+sw)*B,.2,-.4)
        b+=1
    e=T0+b*bar; [put(mus,mar(m,1.2),e+i*.07,.2) for i,m in enumerate((60,64,67,72,76))]; put(mus,ub(36,1.4),e,.4)
elif w=='2':  # 편안한 로파이: 전자피아노 7화음+브러시
    B=60/86; sw=.58; bar=4*B; b=0
    CH=[(41,[57,60,64,67]),(40,[55,59,62,67]),(38,[57,60,65,69]),(43,[57,59,65,69])]
    ML=[[(0.5,76),(1.5,74),(2.5,72)],[(0,71),(1.5,74),(3,67)],[(.5,72),(1,74),(2.5,77)],[(0,76),(1.5,74),(2.5,71)]]
    while T0+b*bar<END-.8:
        s=T0+b*bar; r,c=CH[b%4]
        for i,m in enumerate(c): put(mus,ep(m,2.0*B,.7),s+i*.014,.105,-.25+.17*i); put(mus,ep(m,1.3*B,.5),s+(2+sw)*B+i*.012,.075,-.25+.17*i)
        put(mus,ub(r,1.2),s,.40); put(mus,ub(r+(7 if b%2 else 12),.6),s+(2+sw)*B,.27)
        if b>=1:
            for q,m in ML[b%4]: put(mus,ks(m,1.2,.35,.996),s+(int(q)+(sw if q%1 else 0))*B+jig(),.26,.3)
        for q in(0,2+sw): put(drum,skick(),s+q*B,.48)
        for q in(1,3): put(drum,brush(),s+q*B+.012,.30)
        for q in range(4): put(drum,shk(),s+q*B,.10,.25); put(drum,shk(),s+(q+sw)*B,.14,.25)
        b+=1
    e=T0+b*bar; [put(mus,ep(m,2.2,.6),e+i*.05,.13) for i,m in enumerate((53,57,60,64,67))]; put(mus,ub(41,1.6),e,.4)
    cr=(rng.random(N)<7/SR)*rng.normal(size=N); cr=flt(cr,[1500,8000],'band'); drum+=cr[:,None]*.12
elif w=='4':  # 재국 취향: 잔잔하고 발랄 (112, 다장조 C-Am-F-G 펼침화음, 말랑한 건반)
    B=60/112; bar=4*B; b=0
    def soft(m,d=.62,g=1): t=t_(d); f=hz(m); return fade((np.sin(2*np.pi*f*t)*np.exp(-5.2*t)+.20*np.sin(4*np.pi*f*t)*np.exp(-9*t)+.07*np.sin(2*np.pi*3.93*f*t)*np.exp(-26*t))*g,.004,.06)
    def pad(ms,d): t=t_(d); x=sum(np.sin(2*np.pi*hz(m)*(1+q)*t+.3*np.sin(2*np.pi*.3*t)) for m in ms for q in(-.002,.002)); return fade(x/len(ms)/2,.5,.6)
    CH=[(36,[60,64,67]),(33,[57,60,64]),(41,[53,57,60]),(43,[55,59,62])]
    PT=[[0,1,2,1,0,2,1,2],[0,1,2,1,0,2,1,2],[0,1,2,1,0,2,1,2],[0,1,2,1,0,1,2,2]]
    ML=[[(0,76),(1.5,79),(2.5,76)],[(0,72),(1.5,76),(3,74)],[(0,69),(1,72),(2.5,77)],[(0,74),(1.5,71),(2.5,74),(3.5,79)]]
    while T0+b*bar<END-.6:
        s=T0+b*bar; r,c=CH[b%4]; sec=b//4
        for i,k in enumerate(PT[b%4]): put(mus,soft(c[k]+12),s+i*B/2+jig()*.6,(.23 if i%2==0 else .17),(-.28,.0,.28)[k])
        for q in range(4): put(mus,ub(r+(12 if r<40 else 0),.42),s+q*B,(.36 if q%2==0 else .24))
        put(mus,pad([m for m in c],bar+.5),s,.10)
        if sec>=1:
            for q in range(8): put(drum,shk(),s+q*B/2,(.05,.11)[q%2],.3)
            for q in(1,3): put(drum,snap(),s+q*B,.11,-.15)
        if sec%2==1 or b>=12:
            for q,m in ML[b%4]: put(mus,mar(m+0,.9),s+q*B+jig()*.6,.11,.35)
        if b%4==3 and sec>=1: put(drum,wood(),s+3.5*B,.08,-.4)
        b+=1
    e=T0+b*bar; put(mus,ub(36,1.2),e,.34); put(mus,soft(60,1.2)+soft(67,1.2),e,.12); E_=float(sys.argv[2])
    g=max(.8,E_+3.9-e); put(mus,pad([60,64,67],g),e,.15); put(mus,pad([48,55],g),e,.08); n=4      # 끝 화음부터 맺음 종소리까지 잔잔히 이어 준다
    while e+n*B/2<E_+2.5: put(mus,soft((72,76,79,76)[n//2%4],.9),e+n*B/2,.13,(-.25,.25)[n//2%2]); n+=2
    for i,m in enumerate((72,76,79)): put(mus,soft(m,1.1)+.6*mar(m,1.1),E_+3.40+.28*i,.27,(-.3,0,.3)[i])
    [put(mus,soft(m,.9),E_+4.24+.02*i,.15) for i,m in enumerate((60,67,76,84))]
else:          # 수수께끼: 피치카토 현+시계 똑딱+현악 깔림, 단조에서 풀릴 때 장조
    B=60/118; bar=4*B; b=0
    CH=[(38,[62,65,69]),(38,[62,65,70]),(43,[62,67,70]),(45,[61,64,69])]; CJ=[(38,[62,66,69]),(43,[62,67,71]),(45,[61,64,69]),(38,[62,66,69])]
    PT=[0,2,1,2,0,2,1,2]
    while T0+b*bar<END-.4:
        s=T0+b*bar; bright=s>=float(sys.argv[2])*.45; r,c=(CJ if bright else CH)[b%4]
        for i,k in enumerate(PT):
            if not(i==7 and b%2): put(mus,ks(c[k]+(12 if i in(3,6) else 0),.42,.45,.982),s+i*B/2+jig(),.30 if i%4==0 else .21,(-.4,.4)[i%2])
        for q in((0,2) if b%2==0 else(0,1.5,3)): put(mus,ks(r,.9,.3,.99),s+q*B,.50)
        put(mus,strs([m-(0 if not bright else 0) for m in c],bar+.5,.35),s,.13 if not bright else .17)
        if bright and b%2==0: put(mus,mar(c[2]+12),s,.12); put(mus,mar(c[1]+12),s+1.5*B,.10); put(mus,mar(c[0]+24),s+3*B,.10)
        for q in range(8): put(drum,wood(),s+q*B/2,(.13,.06)[q%2],(-.5,.5)[q%2])
        put(drum,skick(),s,.62)
        if b>=2: put(drum,skick(),s+2.5*B,.4); put(drum,brush(),s+2*B,.16)
        b+=1
    e=T0+b*bar; put(mus,strs([50,62,66,69],2.6,.05),e,.22); put(mus,ks(38,2,.4,.997),e,.6); put(mus,ks(74,1.6,.6,.997),e,.35)
import json; EV=json.load(open(sys.argv[3]))
S=dict(pop=pop,down=down,whoosh=whoosh,ding=ding,click=click,buzz=buzz)
for a,k,g in EV: put(fx,S[k](),a,g)
def room(x,d,k,pre=.012):
    n=int(d*SR); ir=rng.normal(size=(n,2))*np.exp(-np.arange(n)/SR*k)[:,None]; ir=flt(ir.T,6000).T; ir/=np.sqrt((ir**2).sum(0)); p=int(pre*SR)
    o=np.zeros_like(x)
    for c in(0,1): o[p:,c]=fftconvolve(flt(x[:,c],220,'high'),ir[:,c])[:N-p]
    return o
x=drum*.8+mus+room(mus+.35*drum,1.3,5)*.22+fx+room(fx,.8,7)*.10
f=int(.6*SR); x[-f:]*=np.linspace(1,0,f)[:,None]; x=x/np.percentile(np.abs(x),99.97)*.72; x=np.tanh(x)
wavfile.write(sys.argv[4],SR,(x/np.abs(x).max()*.9*32767).astype(np.int16)); print(w,b)
