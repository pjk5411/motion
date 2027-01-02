# 전기 6차시 배경음악 + 효과음 (모두 코드 합성, 외부 음원 없음)
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000; LEN=36.5; N=int(SR*LEN); rng=np.random.default_rng(6)
BPM=112; B=60/BPM; T0=2.0           # 비트 시작
t_=lambda d:np.arange(int(SR*d))/SR
hz=lambda m:440*2**((m-69)/12)
def flt(x,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
def put(bus,x,at,g=1,pan=0):
    i=int(at*SR)
    if i>=N or i<0:return
    x=x[:N-i]; bus[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4)*1.414; bus[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)*1.414
def fade(x,a=.004,r=.02):
    a=int(a*SR);r=int(r*SR);x=x.copy();x[:a]*=np.linspace(0,1,a);x[-r:]*=np.linspace(1,0,r);return x
def kick(): t=t_(.32); return fade(np.sin(2*np.pi*(46*t+(120/28)*(1-np.exp(-28*t))))*np.exp(-9*t),.001)
def clap(): t=t_(.22); return fade(flt(rng.normal(size=len(t)),[900,5200],'band')*(np.exp(-22*t)+.5*np.exp(-160*np.abs(t-.012))),.001)
def hat(d=.05): t=t_(d); return fade(flt(rng.normal(size=len(t)),7500,'high')*np.exp(-t*70),.001,.005)
def saw(f,t,n=14): return sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,n) if f*k<9000)
def bass(m,d): t=t_(d); f=hz(m); return fade(np.tanh(1.4*(np.sin(2*np.pi*f*t)+.35*saw(f,t,7)))*np.exp(-2.2*t),.006,.03)
def pluck(m,d=.5): t=t_(d); f=hz(m); return fade(sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(6+4*k))/k for k in(1,2,3,4)),.003)
def pad(ms,d):
    t=t_(d); x=sum(saw(hz(m)*q,t,9) for m in ms for q in(.996,1.004)); return fade(flt(x,1100),.25,.35)/len(ms)
def pop(): t=t_(.16); return fade(np.sin(2*np.pi*(420*t+700*t*t*4))*np.exp(-26*t),.001)
def click(): t=t_(.05); return fade(flt(rng.normal(size=len(t)),[1800,6500],'band')*np.exp(-120*t)+.6*np.sin(2*np.pi*2300*t)*np.exp(-150*t),.0005,.005)
def down(): # 전기가 나가는 소리
    t=t_(1.0); f=55+330*np.exp(-5*t); p=2*np.pi*np.cumsum(f)/SR; return fade(np.tanh(np.sin(p)+.4*np.sin(2*p)+.2*np.sin(3*p))*np.exp(-3*t),.002,.2)
def whoosh(d=.55): t=t_(d); n=rng.normal(size=len(t)); return fade(flt(n,[500,3800],'band')*np.sin(np.pi*t/d)**2,.02,.05)
def buzz(d=1.1): t=t_(d); return fade(flt(np.sign(np.sin(2*np.pi*120*t))*(.6+.4*np.sign(np.sin(2*np.pi*9*t))),2200),.02,.1)
def ding(): t=t_(.9); return fade(sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,k in((1318.5,5),(1975.5,7),(2637,10)))/2,.002,.1)
drum=np.zeros((N,2)); mus=np.zeros((N,2)); fx=np.zeros((N,2))
CH=[(38,[62,65,69]),(34,[58,62,65]),(41,[60,65,69]),(36,[60,64,67])]   # Dm Bb F C
bar=4*B; nb=int((LEN-3-T0)/bar)+1; END=T0+(nb)*bar
duck=np.ones(N)
for b in range(nb):
    s=T0+b*bar; r,c=CH[b%4]; br=(b in(7,8))      # 멀티탭 위험 구간 전 한 번 비우기
    put(mus,pad([m for m in c]+[c[0]-12],bar+.3),s,.10)
    for i,st in enumerate((0,.75,1.5,2.5,3.25)): put(mus,bass(r,.42),s+st*B,.30)
    arp=[c[0],c[2],c[1]+12,c[2],c[0]+12,c[2],c[1],c[2]]
    for i,m in enumerate(arp):
        if b>=2 or i%2==0: put(mus,pluck(m+12),s+i*B/2,.085,(-.5,.5)[i%2]); put(mus,pluck(m+12),s+i*B/2+.75*B,.03,(.6,-.6)[i%2])
    for q in range(4):
        if not(br and b==7 and q>1):
            put(drum,kick(),s+q*B,.62); i=int((s+q*B)*SR); n=int(.22*SR); 
            if i+n<N: duck[i:i+n]=np.minimum(duck[i:i+n],np.linspace(.45,1,n))
        if q%2: put(drum,clap(),s+q*B,.26)
        for h in(0,.5): put(drum,hat(),s+(q+h)*B,.13 if h else .07,.2)
mus*=duck[:,None]
if END<LEN: put(mus,pad([50,62,65,69],LEN-END),END,.13); put(drum,kick(),END,.7); put(mus,pluck(74,1.2),END,.16)
# 도입: 전기 흐르는 소리(0~0.6) → 뽁 → 푸슉(전기 나감) → 정적 → 비트
t=t_(.6); hum=flt(np.sign(np.sin(2*np.pi*60*t))*.5+np.sin(2*np.pi*120*t),900); put(fx,fade(hum,.03,.005),0,.10)
EV=[(.6,pop(),.55),(.63,down(),.42),(1.55,whoosh(.45),.22)]
np.save('ev.npy',0)
def save(name,ev):
    f=fx.copy()
    for a,x,g in ev: put(f,x,a,g)
    x=drum*.8+mus+f
    ir=rng.normal(size=(int(.9*SR),2))*np.exp(-np.arange(int(.9*SR))/SR*6)[:,None]; ir/=np.sqrt((ir**2).sum(0))
    wet=np.stack([fftconvolve(flt((mus+f)[:,c],300,'high'),ir[:,c])[:N] for c in(0,1)],1)
    x=x+.16*wet; x[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))[:,None]
    x=np.tanh(x*1.1); x=x/np.abs(x).max()*.89; wavfile.write(name,SR,(x*32767).astype(np.int16))
# 예상 장면 시각(나레이션 녹음 후 다시 맞춤)
EV2=[(.6,pop(),.55),(.63,down(),.42),(1.55,whoosh(.45),.18)]
save('bgm_v.wav',EV2+[(6.8,whoosh(),.2),(12.3,pop(),.5),(12.33,down(),.34),(14.3,ding(),.12),(15.2,whoosh(),.2),(19.4,pop(),.5),(21.0,ding(),.12),(27.3,click(),.5),(27.9,click(),.5),(28.5,click(),.5),(28.9,buzz(),.12),(31.5,whoosh(),.2)])
save('hook.wav',EV)
