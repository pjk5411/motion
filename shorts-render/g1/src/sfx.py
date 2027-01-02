# 배경음악과 효과음, 목소리 섞기. 사용 : python sfx.py <편> <작업 폴더> (txt.py 다음)
# 예전 작업실의 music2.py 가 저장소에 없어, music4.py 가 쓰던 소리 도구를 여기서 다시 만든다. 곡(4번)은 그대로다.
import sys,os,json,subprocess
H=os.path.dirname(os.path.abspath(__file__)); G=H+'/../'; k,W=sys.argv[1:3]; W=os.path.abspath(W)
TOOL='''t_=lambda d:np.arange(int(SR*d))/SR
def hz(m): return 440*2**((m-69)/12)
def fade(x,a=.002,b=.02):
    x=np.array(x,float); i=max(1,int(a*SR)); j=max(1,int(b*SR)); x[:i]*=np.linspace(0,1,i); x[-j:]*=np.linspace(1,0,j); return x
def flt(x,f,kind='low'): return sosfilt(butter(2,f,kind,fs=SR,output='sos'),x)
def saw(f,t,n=10): return sum(np.sin(2*np.pi*f*q*t)/q for q in range(1,n+1))*.6
def put(b,x,t,g=1,pan=0):
    i=int(t*SR)
    if i<0 or i>=len(b): return
    x=x[:len(b)-i]; b[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.414; b[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.414
def pop(): t=t_(.16); return fade(np.sin(2*np.pi*(320*t+2600*t*t))*np.exp(-26*t),.001,.02)
def down(): t=t_(.3); return fade(np.sin(2*np.pi*(620*t-700*t*t))*np.exp(-9*t),.002,.03)
def whoosh(): t=t_(.45); return fade(flt(rng.normal(size=len(t)),[500,3200],'band')*np.sin(np.pi*t/.45)**2*1.6,.02,.05)
def ding(): t=t_(1.0); return fade((np.sin(2*np.pi*1318.5*t)+.4*np.sin(2*np.pi*2637*t)*np.exp(-6*t)+.25*np.sin(2*np.pi*1975.5*t))*np.exp(-5*t),.001,.05)
def click(): t=t_(.06); return fade((np.sin(2*np.pi*1700*t)+.6*flt(rng.normal(size=len(t)),[1500,7000],'band'))*np.exp(-95*t),.0005,.01)
def buzz(): t=t_(.5); return fade(flt(np.sign(np.sin(2*np.pi*110*t)),1400)*.5,.01,.05)
'''
d=json.load(open(G+k+'/time.json')); s=[x[0] for x in d['S']]; E=d['end']; c={a:b for a,b,_ in d['C']}; C=lambda p:next(b for a,b in c.items() if a.startswith(p))
CUT=dict(force7=lambda:[s[2]-.2,s[3]-.3,s[4]-.3,C('*관람차*')-.1,s[5]-.3,s[6]-.3])[k]()
EVT=dict(force7=lambda:[[.42,'click',.25],[.62,'pop',.35],[.82,'pop',.4],[1.45,'pop',.2],[2.42,'pop',.25],[s[1]-.06,'click',.5],[s[1]-.02,'pop',.65],[s[1]+1.03,'ding',.18],
  [s[2]+.15,'pop',.25],[s[2]+.55,'pop',.5],[C('거기에'),'pop',.25],[C('*비스듬히* 가는')+.2,'ding',.18],[s[3]+.15,'whoosh',.10],[C('점점 *빨라')-.05,'pop',.3],[C('반대')-.1,'whoosh',.10],[C('점점 *느려')-.05,'pop',.3],
  [s[4]+.5,'pop',.25],[C('속력은'),'pop',.3],[C('운동 *방향만*'),'ding',.18],[s[5],'whoosh',.14],[C('속력과'),'ding',.18],[C('*힘*이'),'ding',.15]])[k]()
V=[[max(0,x-.12),'whoosh',.14] for x in CUT]+EVT+[[E+.14,'click',.30],[E+.76,'click',.22],[E+1.30,'click',.10],[E+2.25,'whoosh',.10],[E+2.80,'pop',.60],[E+3.26,'pop',.22]]+[[E+2.92+.06*i,'click',.22] for i in range(6)]
D=W+'/'+k; json.dump(sorted(V),open(D+'/ev.json','w')); m=open(H+'/music4.py').read(); a=m.index("src=open("); b=m.index('\n',a); open(D+'/m.py','w').write(m[:a]+TOOL+m[b:])
subprocess.run([sys.executable,D+'/m.py','4',str(E),D+'/ev.json',D+'/bg.wav','0'],check=True)
f="[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=7,asplit[v][k];[1:a]volume=-8dB[m];[m][k]sidechaincompress=threshold=.04:ratio=4:attack=15:release=350[d];[v][d]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-16:TP=-1.5[o]"
subprocess.run(['ffmpeg','-v','error','-y','-i',D+'/voice.wav','-i',D+'/bg.wav','-filter_complex',f,'-map','[o]','-ar','48000','-t',str(E+5.2),'-b:a','192k',G+k+'/sound.mp3'],check=True); print(k,round(E+5.2,2))
